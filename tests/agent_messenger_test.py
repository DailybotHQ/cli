"""Agent messenger: `agent connect / me / ask / replies` and `agent webhook set|show|remove`."""

import json
import os
import stat
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import httpx
import pytest
from click.testing import CliRunner

from dailybot_cli.api_client import APIError, DailyBotClient
from dailybot_cli.commands.agent_messenger import EXIT_ASK_TIMED_OUT
from dailybot_cli.config import (
    get_messenger_credential,
    save_messenger_credential,
    set_messenger_cursor,
)
from dailybot_cli.main import cli

API: str = "https://api.dailybot.com"
TOKEN: str = "dbagt_" + "t" * 40
PREFIX: str = "dbagt_tttt"
MODULE: str = "dailybot_cli.commands.agent_messenger"


@pytest.fixture
def runner() -> CliRunner:
    return CliRunner()


@pytest.fixture(autouse=True)
def _default_api(monkeypatch: pytest.MonkeyPatch) -> None:
    """`--api-url` sets a module-level override; keep one test's choice out of the next."""
    monkeypatch.setattr("dailybot_cli.config._api_url_override", None)
    monkeypatch.delenv("DAILYBOT_API_URL", raising=False)


def _connected(profile: str = "default", cursor: str | None = None) -> None:
    save_messenger_credential(
        profile,
        agent_id="agt_1",
        agent_name="Release bot",
        token=TOKEN,
        prefix=PREFIX,
        credential_id="crd_1",
        api_url=API,
    )
    if cursor:
        set_messenger_cursor(profile, cursor)


def _response(status: int, body: Any = None, headers: dict[str, str] | None = None) -> MagicMock:
    response: MagicMock = MagicMock(spec=httpx.Response)
    response.status_code = status
    response.json.return_value = body if body is not None else {}
    response.headers = headers or {}
    response.text = json.dumps(body) if body is not None else ""
    return response


def _reply(question_id: str = "q_1", text: str = "Yes, ship it", index: int = 0) -> dict[str, Any]:
    return {
        "id": "r_1",
        "conversation_id": "cnv_1",
        "question_id": question_id,
        "from": {"id": "usr_1", "name": "Jane Doe", "email": "jane@example.com"},
        "text": text,
        "choice": {"index": index, "label": "Yes"},
        "created_at": "2026-12-03T10:00:00Z",
    }


# --- storage --------------------------------------------------------------------


class TestMessengerStore:
    def test_credential_file_is_private(self, tmp_path: Path) -> None:
        _connected()
        path: Path = tmp_path / "isolated-dailybot-config" / "messenger.json"
        assert stat.S_IMODE(os.stat(path).st_mode) == 0o600
        assert get_messenger_credential("default")["token"] == TOKEN  # type: ignore[index]

    def test_reconnect_same_agent_keeps_cursor(self) -> None:
        _connected(cursor="c_9")
        _connected()
        assert get_messenger_credential("default")["cursor"] == "c_9"  # type: ignore[index]

    def test_reconnect_on_equivalent_host_keeps_cursor(self) -> None:
        _connected(cursor="c_5")
        save_messenger_credential(
            "default",
            agent_id="agt_1",
            agent_name="Release bot",
            token=TOKEN,
            prefix=PREFIX,
            credential_id="crd_2",
            api_url="https://API.dailybot.com:443",
        )
        assert get_messenger_credential("default")["cursor"] == "c_5"  # type: ignore[index]

    def test_cursor_write_never_restores_a_replaced_token(self) -> None:
        _connected(cursor="c_0")
        save_messenger_credential(
            "default",
            agent_id="agt_1",
            agent_name="Release bot",
            token="dbagt_" + "n" * 40,
            prefix="dbagt_nnnn",
            credential_id="crd_2",
            api_url=API,
        )
        set_messenger_cursor("default", "c_9", token=TOKEN)
        stored = get_messenger_credential("default")
        assert stored is not None
        assert stored["token"] == "dbagt_" + "n" * 40
        assert stored["cursor"] == "c_0"

    def test_other_agent_resets_cursor(self) -> None:
        _connected(cursor="c_9")
        save_messenger_credential(
            "default",
            agent_id="agt_2",
            agent_name="Other",
            token=TOKEN,
            prefix=PREFIX,
            credential_id="crd_2",
            api_url=API,
        )
        assert get_messenger_credential("default")["cursor"] is None  # type: ignore[index]


# --- wire -------------------------------------------------------------------------


class TestMessengerWire:
    def test_agent_doors_send_agent_scheme_only(self) -> None:
        client: DailyBotClient = DailyBotClient(api_url=API, token="login", api_key="key")
        with patch("dailybot_cli.api_client.httpx.post") as post:
            post.return_value = _response(201, {"question_id": "q_1", "conversation_id": "c"})
            client.messenger_ask(TOKEN, "jane@example.com", "Ship?", ["Yes", "No"])
        url: str = post.call_args.args[0]
        kwargs: dict[str, Any] = post.call_args.kwargs
        assert url == f"{API}/v1/messaging/agents/me/ask/"
        assert kwargs["headers"]["Authorization"] == f"Agent {TOKEN}"
        assert "X-API-KEY" not in kwargs["headers"]
        assert kwargs["json"] == {
            "person": "jane@example.com",
            "text": "Ship?",
            "options": ["Yes", "No"],
        }

    def test_agent_refusal_does_not_fall_back(self) -> None:
        client: DailyBotClient = DailyBotClient(api_url=API, token="login", api_key="key")
        refused = _response(401, {"code": "unauthenticated", "message": "Sign in."})
        with (
            patch("dailybot_cli.api_client.httpx.get", return_value=refused) as get,
            pytest.raises(APIError) as caught,
        ):
            client.messenger_me(TOKEN)
        assert get.call_count == 1
        assert caught.value.credential == "agent"

    def test_replies_clamps_wait_and_extends_timeout(self) -> None:
        client: DailyBotClient = DailyBotClient(api_url=API, token=None, api_key=None)
        with patch("dailybot_cli.api_client.httpx.get") as get:
            get.return_value = _response(200, {"results": [], "next_cursor": "c_2"})
            client.messenger_replies(TOKEN, after="c_1", wait=600)
        kwargs: dict[str, Any] = get.call_args.kwargs
        assert kwargs["params"] == {"wait": 25, "limit": 50, "after": "c_1"}
        assert kwargs["timeout"] == client.timeout + 25

    def test_connect_uses_login_session_never_the_key(self) -> None:
        client: DailyBotClient = DailyBotClient(api_url=API, token="login", api_key="key")
        with patch("dailybot_cli.api_client.httpx.post") as post:
            post.return_value = _response(403, {"code": "feature_disabled", "message": "Off."})
            with pytest.raises(APIError) as caught:
                client.messenger_connect("Release bot", "Ships")
        assert post.call_count == 1  # no X-API-KEY retry
        kwargs: dict[str, Any] = post.call_args.kwargs
        assert kwargs["headers"]["Authorization"] == "Bearer login"
        assert kwargs["json"] == {"name": "Release bot", "description": "Ships"}
        assert caught.value.code == "feature_disabled"
        assert caught.value.detail == "Off."
        assert client.api_key == "key"

    def test_webhook_doors(self) -> None:
        client: DailyBotClient = DailyBotClient(api_url=API, token=None, api_key=None)
        with patch("dailybot_cli.api_client.httpx.put") as put:
            put.return_value = _response(200, {"url": "https://x.example.com", "secret": "s"})
            client.messenger_webhook_set(TOKEN, "https://x.example.com")
        assert put.call_args.args[0] == f"{API}/v1/messaging/agents/me/webhook/"
        assert put.call_args.kwargs["json"] == {"url": "https://x.example.com"}
        with patch("dailybot_cli.api_client.httpx.request") as request:
            request.return_value = _response(204)
            assert client.messenger_webhook_delete(TOKEN) == {}
        assert request.call_args.args[0] == "DELETE"

    def test_rate_limit_carries_retry_after(self) -> None:
        client: DailyBotClient = DailyBotClient(api_url=API, token=None, api_key=None)
        limited = _response(
            429, {"code": "rate_limited", "message": "Too many.", "retry_after": 60}
        )
        with (
            patch("dailybot_cli.api_client.httpx.post", return_value=limited),
            pytest.raises(APIError) as caught,
        ):
            client.messenger_ask(TOKEN, "jane@example.com", "Ship?")
        assert caught.value.status_code == 429
        assert caught.value.retry_after == 60.0


# --- commands ----------------------------------------------------------------------


def _client_mock() -> MagicMock:
    client: MagicMock = MagicMock()
    client.api_url = API
    return client


class TestConnect:
    def test_requires_login(self, runner: CliRunner) -> None:
        with patch(f"{MODULE}.get_person_token", return_value=None):
            result = runner.invoke(cli, ["agent", "connect", "Release bot"])
        assert result.exit_code == 3
        assert "dailybot login" in result.output

    def test_stores_token_and_never_prints_it(self, runner: CliRunner) -> None:
        client: MagicMock = _client_mock()
        client.messenger_connect.return_value = {
            "agent": {
                "agent": {
                    "participant": {"kind": "agent", "id": "agt_1", "display_name": "Release bot"},
                    "owner": {"kind": "person", "id": "usr_1", "display_name": "Jane Doe"},
                    "claimed": True,
                    "is_active": True,
                },
                "scopes": ["messaging:read", "messaging:write"],
            },
            "credential": {
                "id": "crd_1",
                "prefix": PREFIX,
                "token": TOKEN,
                "name": "cli",
                "created_at": "2026-12-03T10:00:00Z",
                "expires_at": None,
            },
        }
        with (
            patch(f"{MODULE}.get_person_token", return_value="login"),
            patch(f"{MODULE}.DailyBotClient", return_value=client),
        ):
            result = runner.invoke(cli, ["agent", "connect", "Release bot", "-p", "rel"])
            json_result = runner.invoke(cli, ["agent", "connect", "Release bot", "--json"])
        assert result.exit_code == 0, result.output
        assert TOKEN not in result.output
        assert PREFIX in result.output
        assert get_messenger_credential("rel")["token"] == TOKEN  # type: ignore[index]
        assert get_messenger_credential("rel")["agent_id"] == "agt_1"  # type: ignore[index]
        assert "agt_1" in result.output
        assert TOKEN not in json_result.output
        assert json.loads(json_result.output)["credential"] == {"id": "crd_1", "prefix": PREFIX}

    def test_not_v4_org(self, runner: CliRunner) -> None:
        client: MagicMock = _client_mock()
        client.messenger_connect.side_effect = APIError(
            403, "Off.", code="feature_disabled", credential="bearer"
        )
        with (
            patch(f"{MODULE}.get_person_token", return_value="login"),
            patch(f"{MODULE}.DailyBotClient", return_value=client),
        ):
            result = runner.invoke(cli, ["agent", "connect", "Bot", "--json"])
        assert result.exit_code == 4
        assert json.loads(result.output)["code"] == "feature_disabled"

    def test_name_taken_by_someone_else(self, runner: CliRunner) -> None:
        client: MagicMock = _client_mock()
        client.messenger_connect.side_effect = APIError(
            409, "Taken.", code="name_taken", credential="bearer"
        )
        with (
            patch(f"{MODULE}.get_person_token", return_value="login"),
            patch(f"{MODULE}.DailyBotClient", return_value=client),
        ):
            result = runner.invoke(cli, ["agent", "connect", "Bot"])
        assert result.exit_code == 2
        assert "different name" in " ".join(result.output.split())

    def test_paused_agent(self, runner: CliRunner) -> None:
        client: MagicMock = _client_mock()
        client.messenger_connect.side_effect = APIError(
            403, "This agent is paused.", code="forbidden", credential="bearer"
        )
        with (
            patch(f"{MODULE}.get_person_token", return_value="login"),
            patch(f"{MODULE}.DailyBotClient", return_value=client),
        ):
            result = runner.invoke(cli, ["agent", "connect", "Bot"])
        assert result.exit_code == 4
        assert "paused" in result.output

    def test_rejects_answer_without_agent_token(self, runner: CliRunner) -> None:
        client: MagicMock = _client_mock()
        client.messenger_connect.return_value = {
            "agent": {"id": "agt_1"},
            "credential": {"id": "c", "token": "nope"},
        }
        with (
            patch(f"{MODULE}.get_person_token", return_value="login"),
            patch(f"{MODULE}.DailyBotClient", return_value=client),
        ):
            result = runner.invoke(cli, ["agent", "connect", "Bot"])
        assert result.exit_code == 1
        assert get_messenger_credential("default") is None


class TestAsk:
    def test_not_connected(self, runner: CliRunner) -> None:
        result = runner.invoke(cli, ["agent", "ask", "--to", "jane@example.com", "Ship?"])
        assert result.exit_code == 3
        assert "agent connect" in result.output

    @pytest.mark.parametrize("options", [["Yes", "yes"], ["Yes", "x" * 81]])
    def test_options_unique_and_short(self, runner: CliRunner, options: list[str]) -> None:
        _connected()
        args: list[str] = ["agent", "ask", "--to", "j@e.com", "Ship?"]
        for label in options:
            args += ["--option", label]
        result = runner.invoke(cli, args)
        assert result.exit_code == 2

    def test_me_reads_nested_agent(self, runner: CliRunner) -> None:
        _connected()
        client: MagicMock = _client_mock()
        client.messenger_me.return_value = {
            "agent": {
                "participant": {"kind": "agent", "id": "agt_1", "display_name": "Release bot"},
                "is_active": True,
            },
            "scopes": ["messaging:read"],
        }
        with patch(f"{MODULE}.DailyBotClient", return_value=client):
            result = runner.invoke(cli, ["agent", "me"])
        assert result.exit_code == 0, result.output
        assert "Release bot" in result.output
        assert "agt_1" in result.output

    def test_one_option_is_a_usage_error(self, runner: CliRunner) -> None:
        _connected()
        result = runner.invoke(
            cli, ["agent", "ask", "--to", "jane@example.com", "Ship?", "--option", "Yes"]
        )
        assert result.exit_code == 2

    def test_credential_bound_to_its_host(self, runner: CliRunner) -> None:
        _connected()
        result = runner.invoke(
            cli,
            ["--api-url", "https://other.example.com", "agent", "ask", "--to", "j@e.com", "Hi"],
        )
        assert result.exit_code == 3
        assert "belongs to" in result.output

    def test_ask_without_wait(self, runner: CliRunner) -> None:
        _connected()
        client: MagicMock = _client_mock()
        client.messenger_ask.return_value = {
            "question_id": "q_1",
            "conversation_id": "cnv_1",
            "options": [{"index": 0, "label": "Yes"}, {"index": 1, "label": "No"}],
        }
        with patch(f"{MODULE}.DailyBotClient", return_value=client):
            result = runner.invoke(
                cli,
                ["agent", "ask", "--to", "jane@example.com", "Ship?", "-o", "Yes", "-o", "No"],
            )
        assert result.exit_code == 0, result.output
        client.messenger_ask.assert_called_once_with(
            TOKEN, "jane@example.com", "Ship?", ["Yes", "No"]
        )
        assert "q_1" in result.output
        client.messenger_replies.assert_not_called()

    def test_wait_returns_matching_answer(self, runner: CliRunner) -> None:
        _connected(cursor="c_0")
        client: MagicMock = _client_mock()
        client.messenger_ask.return_value = {"question_id": "q_1", "conversation_id": "cnv_1"}
        client.messenger_replies.side_effect = [
            # Before asking: catch up to the head (older replies are not this answer).
            {"results": [_reply(question_id="q_old")], "next_cursor": "c_1"},
            {"results": [], "next_cursor": "c_1"},
            # Waiting: a reply to another question, then ours.
            {"results": [_reply(question_id="q_other")], "next_cursor": "c_2"},
            {"results": [_reply()], "next_cursor": "c_3"},
        ]
        with patch(f"{MODULE}.DailyBotClient", return_value=client):
            result = runner.invoke(
                cli, ["agent", "ask", "--to", "j@e.com", "Ship?", "--wait", "5m", "--json"]
            )
        assert result.exit_code == 0, result.output
        out: dict[str, Any] = json.loads(result.output)
        assert out["status"] == "answered"
        assert out["reply"]["choice"]["label"] == "Yes"
        calls = client.messenger_replies.call_args_list
        assert calls[0].kwargs == {"after": "c_0", "wait": 0}
        assert calls[1].kwargs == {"after": "c_1", "wait": 0}
        assert calls[2].kwargs["after"] == "c_1"
        assert calls[3].kwargs["after"] == "c_2"
        # ask --wait never moves the stored cursor: `agent replies` still sees everything.
        assert get_messenger_credential("default")["cursor"] == "c_0"  # type: ignore[index]

    def test_wait_times_out(self, runner: CliRunner) -> None:
        _connected()
        client: MagicMock = _client_mock()
        client.messenger_ask.return_value = {"question_id": "q_1", "conversation_id": "cnv_1"}
        client.messenger_replies.return_value = {"results": [], "next_cursor": None}
        clock: list[float] = [0.0]

        def fake_monotonic() -> float:
            clock[0] += 30.0
            return clock[0]

        with (
            patch(f"{MODULE}.DailyBotClient", return_value=client),
            patch(f"{MODULE}.time.monotonic", side_effect=fake_monotonic),
            patch(f"{MODULE}.time.sleep"),
        ):
            result = runner.invoke(
                cli, ["agent", "ask", "--to", "j@e.com", "Ship?", "--wait", "90s", "--json"]
            )
        assert result.exit_code == EXIT_ASK_TIMED_OUT
        assert json.loads(result.output)["status"] == "timed_out"

    def test_wait_refuses_a_question_without_id(self, runner: CliRunner) -> None:
        _connected()
        client: MagicMock = _client_mock()
        client.messenger_ask.return_value = {"conversation_id": "cnv_1"}
        client.messenger_replies.return_value = {"results": [], "next_cursor": None}
        with patch(f"{MODULE}.DailyBotClient", return_value=client):
            result = runner.invoke(
                cli, ["agent", "ask", "--to", "j@e.com", "Ship?", "--wait", "5m", "--json"]
            )
        assert result.exit_code == 1
        assert json.loads(result.output)["code"] == "invalid_response"

    def test_wait_does_not_spin_on_a_repeated_page(self, runner: CliRunner) -> None:
        _connected(cursor="c_0")
        client: MagicMock = _client_mock()
        client.messenger_ask.return_value = {"question_id": "q_1"}
        stale: dict[str, Any] = {"results": [_reply(question_id="q_other")], "next_cursor": "c_0"}
        client.messenger_replies.return_value = stale
        clock: list[float] = [0.0]

        def fake_monotonic() -> float:
            clock[0] += 30.0
            return clock[0]

        with (
            patch(f"{MODULE}.DailyBotClient", return_value=client),
            patch(f"{MODULE}.time.monotonic", side_effect=fake_monotonic),
            patch(f"{MODULE}.time.sleep") as sleep,
        ):
            result = runner.invoke(
                cli, ["agent", "ask", "--to", "j@e.com", "Ship?", "--wait", "2m", "--json"]
            )
        assert result.exit_code == EXIT_ASK_TIMED_OUT
        # The head catch-up stopped after one non-moving page, and the wait paused.
        assert client.messenger_replies.call_args_list[1].kwargs["after"] == "c_0"
        assert sleep.called

    def test_credential_without_its_host_fails_closed(self, runner: CliRunner) -> None:
        _connected()
        from dailybot_cli.config import _save_messenger, load_messenger

        data = load_messenger()
        data["profiles"]["default"]["api_url"] = ""
        _save_messenger(data)
        result = runner.invoke(cli, ["agent", "ask", "--to", "j@e.com", "Hi", "--json"])
        assert result.exit_code == 3
        assert json.loads(result.output)["code"] == "credential_host_mismatch"

    def test_credential_matches_an_equivalent_host(self, runner: CliRunner) -> None:
        _connected()
        client: MagicMock = _client_mock()
        client.messenger_ask.return_value = {"question_id": "q_1"}
        with patch(f"{MODULE}.DailyBotClient", return_value=client):
            result = runner.invoke(
                cli,
                [
                    "--api-url",
                    "https://API.dailybot.com:443",
                    "agent",
                    "ask",
                    "--to",
                    "j@e.com",
                    "Hi",
                ],
            )
        assert result.exit_code == 0, result.output

    def test_daily_limit(self, runner: CliRunner) -> None:
        _connected()
        client: MagicMock = _client_mock()
        client.messenger_ask.side_effect = APIError(
            429,
            "This person already got 10 questions today.",
            code="rate_limited",
            retry_after=3600,
        )
        with patch(f"{MODULE}.DailyBotClient", return_value=client):
            result = runner.invoke(cli, ["agent", "ask", "--to", "j@e.com", "Ship?"])
        assert result.exit_code == 6
        assert "10 questions" in result.output

    def test_revoked_credential(self, runner: CliRunner) -> None:
        _connected()
        client: MagicMock = _client_mock()
        client.messenger_ask.side_effect = APIError(401, "x", credential="agent")
        with patch(f"{MODULE}.DailyBotClient", return_value=client):
            result = runner.invoke(cli, ["agent", "ask", "--to", "j@e.com", "Ship?"])
        assert result.exit_code == 3
        assert "agent connect" in " ".join(result.output.split())


class TestReplies:
    def test_returns_new_and_saves_cursor(self, runner: CliRunner) -> None:
        _connected(cursor="c_0")
        client: MagicMock = _client_mock()
        client.messenger_replies.side_effect = [
            {"results": [_reply()], "next_cursor": "c_1"},
            {"results": [], "next_cursor": "c_1"},
        ]
        with patch(f"{MODULE}.DailyBotClient", return_value=client):
            result = runner.invoke(cli, ["agent", "replies", "--json"])
        assert result.exit_code == 0, result.output
        out: dict[str, Any] = json.loads(result.output)
        assert len(out["results"]) == 1
        assert out["next_cursor"] == "c_1"
        assert client.messenger_replies.call_args_list[0].kwargs == {"after": "c_0", "wait": 0}
        assert get_messenger_credential("default")["cursor"] == "c_1"  # type: ignore[index]

    def test_reply_text_cannot_style_the_terminal(self, runner: CliRunner) -> None:
        _connected()
        client: MagicMock = _client_mock()
        client.messenger_replies.side_effect = [
            {"results": [_reply(text="[bold red]rm -rf[/bold red]\x1b[31m")], "next_cursor": "c"},
            {"results": [], "next_cursor": "c"},
        ]
        with patch(f"{MODULE}.DailyBotClient", return_value=client):
            result = runner.invoke(cli, ["agent", "replies"])
        assert result.exit_code == 0, result.output
        assert "[bold red]rm -rf[/bold red]" in result.output
        assert "\x1b[31m" not in result.output

    def test_repeated_page_is_not_replayed(self, runner: CliRunner) -> None:
        _connected(cursor="c_0")
        client: MagicMock = _client_mock()
        client.messenger_replies.return_value = {"results": [_reply()], "next_cursor": "c_0"}
        with patch(f"{MODULE}.DailyBotClient", return_value=client):
            result = runner.invoke(cli, ["agent", "replies", "--json"])
        assert result.exit_code == 0, result.output
        assert len(json.loads(result.output)["results"]) == 1
        assert client.messenger_replies.call_count == 1

    def test_follow_streams_saves_cursor_and_stops_on_ctrl_c(self, runner: CliRunner) -> None:
        _connected(cursor="c_0")
        client: MagicMock = _client_mock()
        client.messenger_replies.side_effect = [
            {"results": [_reply()], "next_cursor": "c_1"},
            {"results": [], "next_cursor": "c_1"},
            {"results": [], "next_cursor": "c_1"},
            KeyboardInterrupt(),
        ]
        with (
            patch(f"{MODULE}.DailyBotClient", return_value=client),
            patch(f"{MODULE}.time.sleep") as sleep,
        ):
            result = runner.invoke(cli, ["agent", "replies", "--follow", "--json"])
        assert result.exit_code == 0, result.output
        lines = [line for line in result.output.splitlines() if line.strip()]
        assert len(lines) == 1
        assert json.loads(lines[0])["question_id"] == "q_1"
        assert get_messenger_credential("default")["cursor"] == "c_1"  # type: ignore[index]
        assert sleep.called

    def test_replies_wait_never_sleeps_past_the_deadline(self, runner: CliRunner) -> None:
        _connected(cursor="c_0")
        client: MagicMock = _client_mock()
        client.messenger_replies.return_value = {"results": [], "next_cursor": "c_0"}
        clock: list[float] = [0.0]

        def fake_monotonic() -> float:
            clock[0] += 0.4
            return clock[0]

        with (
            patch(f"{MODULE}.DailyBotClient", return_value=client),
            patch(f"{MODULE}.time.monotonic", side_effect=fake_monotonic),
            patch(f"{MODULE}.time.sleep") as sleep,
        ):
            result = runner.invoke(cli, ["agent", "replies", "--wait", "2s", "--json"])
        assert result.exit_code == 0, result.output
        assert all(call.args[0] <= 2 for call in sleep.call_args_list)
        assert sleep.called

    def test_follow_and_wait_are_exclusive(self, runner: CliRunner) -> None:
        _connected()
        result = runner.invoke(cli, ["agent", "replies", "--follow", "--wait", "1m", "--json"])
        assert result.exit_code == 2
        assert json.loads(result.output)["code"] == "invalid_flags"

    def test_bad_repo_profile_still_answers_json(self, runner: CliRunner) -> None:
        from dailybot_cli.config import RepoProfileError

        with patch(f"{MODULE}.load_repo_profile", side_effect=RepoProfileError("bad profile.json")):
            result = runner.invoke(cli, ["agent", "replies", "--json"])
        assert result.exit_code == 1
        assert json.loads(result.output)["code"] == "repo_profile"

    def test_empty(self, runner: CliRunner) -> None:
        _connected()
        client: MagicMock = _client_mock()
        client.messenger_replies.return_value = {"results": [], "next_cursor": None}
        with patch(f"{MODULE}.DailyBotClient", return_value=client):
            result = runner.invoke(cli, ["agent", "replies"])
        assert result.exit_code == 0
        assert "No new replies" in result.output


class TestWebhook:
    def test_set_requires_https(self, runner: CliRunner) -> None:
        _connected()
        result = runner.invoke(cli, ["agent", "webhook", "set", "http://x.example.com"])
        assert result.exit_code == 2

    def test_set_shows_secret_once(self, runner: CliRunner) -> None:
        _connected()
        client: MagicMock = _client_mock()
        client.messenger_webhook_set.return_value = {
            "url": "https://x.example.com/hook",
            "secret": "whsec_example",
        }
        with patch(f"{MODULE}.DailyBotClient", return_value=client):
            result = runner.invoke(cli, ["agent", "webhook", "set", "https://x.example.com/hook"])
        assert result.exit_code == 0, result.output
        assert "whsec_example" in result.output
        assert "shown only now" in result.output

    def test_show_never_prints_a_secret(self, runner: CliRunner) -> None:
        _connected()
        client: MagicMock = _client_mock()
        client.messenger_webhook_get.return_value = {
            "url": "https://x.example.com/hook",
            "secret": "whsec_example",
        }
        with patch(f"{MODULE}.DailyBotClient", return_value=client):
            result = runner.invoke(cli, ["agent", "webhook", "show"])
        assert result.exit_code == 0, result.output
        assert "whsec_example" not in result.output
        assert "x.example.com" in result.output

    def test_show_none(self, runner: CliRunner) -> None:
        _connected()
        client: MagicMock = _client_mock()
        client.messenger_webhook_get.side_effect = APIError(404, "Not found.", code="not_found")
        with patch(f"{MODULE}.DailyBotClient", return_value=client):
            result = runner.invoke(cli, ["agent", "webhook", "show", "--json"])
        assert result.exit_code == 0
        assert json.loads(result.output) == {"webhook": None}

    def test_remove(self, runner: CliRunner) -> None:
        _connected()
        client: MagicMock = _client_mock()
        client.messenger_webhook_delete.return_value = {}
        with patch(f"{MODULE}.DailyBotClient", return_value=client):
            result = runner.invoke(cli, ["agent", "webhook", "remove"])
        assert result.exit_code == 0
        client.messenger_webhook_delete.assert_called_once_with(TOKEN)

    def test_old_register_still_there(self, runner: CliRunner) -> None:
        result = runner.invoke(cli, ["agent", "webhook", "register", "--help"])
        assert result.exit_code == 0
        assert "--url" in result.output


class TestDuration:
    @pytest.mark.parametrize(
        ("raw", "seconds"), [("90", 90), ("90s", 90), ("10m", 600), ("1h30m", 5400), ("2d", 172800)]
    )
    def test_parses(self, raw: str, seconds: int) -> None:
        from dailybot_cli.commands.agent_messenger import DURATION

        assert DURATION.convert(raw, None, None) == seconds

    @pytest.mark.parametrize("raw", ["0", "abc", "10x", "8d", 0, 8 * 86400])
    def test_refuses(self, raw: Any) -> None:
        import click

        from dailybot_cli.commands.agent_messenger import DURATION

        with pytest.raises(click.BadParameter):
            DURATION.convert(raw, None, None)
