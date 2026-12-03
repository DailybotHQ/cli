"""`kudos give --send-as-user`: give a kudos in another member's name (org admins only).

The wire field is `send_as_user` on POST /v1/kudos/, the same admin-only parameter
POST /v1/send-message/ has. HTTP is mocked at the call site.
"""

import json
from typing import Any
from unittest.mock import MagicMock, patch

import pytest
from click.testing import CliRunner, Result

from dailybot_cli.api_client import APIError, DailyBotClient
from dailybot_cli.main import cli

POST: str = "dailybot_cli.api_client.httpx.post"
GIVER: str = "11111111-2222-3333-4444-555555555555"
RECEIVER: str = "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"
CALLER: str = "99999999-8888-7777-6666-555555555555"


def _response(status: int, body: dict[str, Any]) -> MagicMock:
    response: MagicMock = MagicMock()
    response.status_code = status
    response.headers = {}
    response.json.return_value = body
    response.text = json.dumps(body)
    return response


@pytest.fixture
def client() -> MagicMock:
    with (
        patch("dailybot_cli.commands.public_api_helpers.get_agent_auth", return_value="tok"),
        patch("dailybot_cli.commands.public_api_helpers.DailyBotClient") as cls,
        patch("dailybot_cli.commands.kudos.get_current_user_uuid", return_value=CALLER),
    ):
        mock: MagicMock = cls.return_value
        mock.list_users.return_value = [
            {"uuid": RECEIVER, "full_name": "Jane Doe"},
            {"uuid": GIVER, "full_name": "Alex Admin"},
        ]
        mock.give_kudos.return_value = {
            "uuid": "kudos-uuid",
            "user": {"uuid": GIVER, "full_name": "Alex Admin"},
        }
        yield mock


def _give(*extra: str) -> Result:
    return CliRunner().invoke(
        cli, ["kudos", "give", "--to", "Jane Doe", "--message", "Thanks!", "--yes", *extra]
    )


class TestWire:
    def test_the_field_is_sent_only_when_set(self) -> None:
        api: DailyBotClient = DailyBotClient(api_url="https://api.example.com", token="tok")
        with patch(POST, return_value=_response(201, {"uuid": "k"})) as request:
            api.give_kudos(content="Hi", user_uuid_receivers=[RECEIVER])
            api.give_kudos(content="Hi", user_uuid_receivers=[RECEIVER], send_as_user=GIVER)
        first: dict[str, Any] = request.call_args_list[0].kwargs["json"]
        second: dict[str, Any] = request.call_args_list[1].kwargs["json"]
        assert "send_as_user" not in first
        assert second["send_as_user"] == GIVER


class TestCommand:
    def test_it_forwards_the_member(self, client: MagicMock) -> None:
        result: Result = _give("--send-as-user", GIVER)
        assert result.exit_code == 0, result.output
        assert client.give_kudos.call_args.kwargs["send_as_user"] == GIVER
        assert "Given in the name of: Alex Admin" in result.output

    def test_without_the_flag_the_call_is_unchanged(self, client: MagicMock) -> None:
        result: Result = _give()
        assert result.exit_code == 0, result.output
        assert "send_as_user" not in client.give_kudos.call_args.kwargs
        assert "Given in the name of" not in result.output

    def test_a_malformed_uuid_stops_before_any_call(self, client: MagicMock) -> None:
        result: Result = _give("--send-as-user", "not-a-uuid")
        assert result.exit_code == 2
        assert "Invalid UUID for --send-as-user." in result.output
        client.give_kudos.assert_not_called()

    def test_the_named_member_cannot_receive_their_own_kudos(self, client: MagicMock) -> None:
        client.list_users.return_value = [{"uuid": GIVER, "full_name": "Jane Doe"}]
        result: Result = _give("--send-as-user", GIVER)
        assert result.exit_code == 4
        assert "in their own name" in result.output
        client.give_kudos.assert_not_called()

    def test_the_own_name_check_ignores_uuid_case(self, client: MagicMock) -> None:
        client.list_users.return_value = [{"uuid": RECEIVER, "full_name": "Jane Doe"}]
        result: Result = _give("--send-as-user", RECEIVER.upper())
        assert result.exit_code == 4
        client.give_kudos.assert_not_called()

    def test_an_admin_may_give_the_caller_kudos_in_another_name(self, client: MagicMock) -> None:
        client.list_users.return_value = [{"uuid": CALLER, "full_name": "Jane Doe"}]
        result: Result = _give("--send-as-user", GIVER)
        assert result.exit_code == 0, result.output

    def test_the_confirmation_names_the_member(self, client: MagicMock) -> None:
        result: Result = CliRunner().invoke(
            cli,
            ["kudos", "give", "--to", "Jane Doe", "-m", "Thanks!", "--send-as-user", GIVER],
            input="n\n",
        )
        assert f"Given in the name of: Alex Admin ({GIVER})" in result.output
        client.give_kudos.assert_not_called()

    def test_the_confirmation_flags_a_member_missing_from_the_directory(
        self, client: MagicMock
    ) -> None:
        client.list_users.return_value = [{"uuid": RECEIVER, "full_name": "Jane Doe"}]
        result: Result = CliRunner().invoke(
            cli,
            ["kudos", "give", "--to", "Jane Doe", "-m", "Thanks!", "--send-as-user", GIVER],
            input="n\n",
        )
        assert f"{GIVER} (not found in your directory)" in " ".join(result.output.split())

    def test_an_unconfirmed_giver_warns_instead_of_claiming(self, client: MagicMock) -> None:
        client.give_kudos.return_value = {"uuid": "kudos-uuid"}
        result: Result = _give("--send-as-user", GIVER)
        assert result.exit_code == 0, result.output
        assert "Given in the name of" not in result.output
        assert "did not confirm the giver" in " ".join(result.output.split())

    def test_a_different_giver_warns(self, client: MagicMock) -> None:
        client.give_kudos.return_value = {"uuid": "kudos-uuid", "user": {"uuid": CALLER}}
        result: Result = _give("--send-as-user", GIVER)
        assert result.exit_code == 0, result.output
        assert "Given in the name of" not in result.output
        assert "different giver" in " ".join(result.output.split())


class TestRefusals:
    @pytest.mark.parametrize(
        ("status", "code", "expected", "exit_code"),
        [
            (403, "org_admin_required", "requires organization admin privileges", 4),
            (400, "send_as_user_invalid_uuid", "Invalid UUID for --send-as-user.", 2),
            (400, "send_as_user_not_found", "active member of your organization", 2),
            (400, "send_as_user_conflict", "always shows its sender", 2),
        ],
    )
    def test_each_code_has_a_clear_message(
        self, client: MagicMock, status: int, code: str, expected: str, exit_code: int
    ) -> None:
        client.give_kudos.side_effect = APIError(status, "server detail", code=code)
        result: Result = _give("--send-as-user", GIVER)
        assert result.exit_code == exit_code
        assert expected in " ".join(result.output.split())

    def test_json_mode_keeps_the_code(self, client: MagicMock) -> None:
        client.give_kudos.side_effect = APIError(
            403, "Only organization admins can do this.", code="org_admin_required"
        )
        result: Result = _give("--send-as-user", GIVER, "--json")
        assert result.exit_code != 0
        assert "org_admin_required" in result.output
