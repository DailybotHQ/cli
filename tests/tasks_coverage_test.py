"""Comprehensive coverage sweep for the Tasks surface (plan task 20).

This file closes the gaps *between* tasks — the interactions no single command
owns — and pins three things the registry names as blind spots: Click flag wiring,
`display.py` rendering asserted only indirectly, and shared-helper changes exercised
through one file.

Everything here is mocked (rule 7). The mocked-httpx tests ARE the contract tests
for every endpoint, which is why request-shape assertions matter as much as
response handling.
"""

import json
from typing import Any
from unittest.mock import MagicMock, patch

import click
import pytest
from click.testing import CliRunner

from dailybot_cli.api_client import (
    IDEMPOTENCY_KEY_HEADER,
    APIError,
    DailyBotClient,
    PaginatedResult,
)
from dailybot_cli.commands.public_api_helpers import ERROR_CODE_MESSAGES, TASKS_ERROR_CODES
from dailybot_cli.main import cli


@pytest.fixture
def runner() -> CliRunner:
    return CliRunner()


@pytest.fixture
def client() -> MagicMock:
    return MagicMock(spec=DailyBotClient)


def _page(rows: list[dict[str, Any]] | None = None) -> PaginatedResult:
    items = rows or []
    return PaginatedResult(results=items, count=len(items), next=None, previous=None)


# --- The 19 phase-1 capabilities -------------------------------------------
# Each row: capability number, command, the client method it must call.
CAPABILITIES: list[tuple[int, str, list[str], str]] = [
    (1, "tasks status", ["plan", "tasks", "status"], "get_tasks_pulse"),
    (2, "tasks changes", ["plan", "tasks", "changes", "b-1", "--cursor", "c"], "get_board_delta"),
    (3, "tasks search", ["plan", "tasks", "search", "-q", "x"], "search_tasks"),
    (4, "tasks inbox", ["plan", "tasks", "inbox"], "list_tasks_inbox"),
    (5, "task list", ["plan", "task", "list"], "list_tasks"),
    (6, "task get", ["plan", "task", "get", "t-1"], "get_task"),
    (7, "task create", ["plan", "task", "create", "--title", "x"], "create_task"),
    (8, "task update", ["plan", "task", "update", "t-1", "--title", "y"], "update_task"),
    (
        9,
        "task move",
        ["plan", "task", "move", "t-1", "--state", "00000000-0000-0000-0000-000000000005"],
        "move_task",
    ),
    (10, "task assign", ["plan", "task", "assign", "t-1", "--to", "u-1"], "update_task"),
    (11, "task comment", ["plan", "task", "comment", "t-1", "hi"], "comment_on_task"),
    (12, "task link", ["plan", "task", "link", "t-1", "t-2", "--type", "blocks"], "relate_tasks"),
    (13, "task archive", ["plan", "task", "archive", "t-1", "--dry-run"], "archive_task"),
    (14, "task bulk", [], "bulk_tasks"),  # exercised in task_commands_test (needs a file)
    (15, "board snapshot", ["plan", "board", "snapshot", "b-1"], "get_board_snapshot"),
    (16, "project get", ["plan", "project", "get", "p-1"], "get_project"),
    (
        17,
        "project update-post",
        ["plan", "project", "update-post", "p-1", "shipped"],
        "post_project_update",
    ),
    (18, "goal list", ["plan", "goal", "list"], "list_goals"),
    (
        19,
        "milestone complete",
        ["plan", "project", "milestone-complete", "p-1", "m-1", "--dry-run"],
        "complete_milestone",
    ),
]

_MODULE_FOR: dict[str, str] = {
    "tasks": "tasks",
    "task": "task",
    "board": "board",
    "project": "project",
    "goal": "goal",
}


def _default_return(method: str) -> Any:
    listy: set[str] = {
        "search_tasks",
        "list_tasks",
        "list_tasks_inbox",
        "list_goals",
        "list_boards",
        "list_projects",
        "list_project_updates",
        "list_milestones",
        "list_task_comments",
        "list_tasks_activity",
        "list_my_tasks",
    }
    if method in listy:
        return _page([{"uuid": "x-1", "key": "K-1", "title": "t", "name": "n"}])
    if method in {"archive_task", "complete_milestone"}:
        return {
            "operation": "x",
            "dry_run": True,
            "reversible": True,
            "consequence": "c",
            "_idempotency_replayed": False,
        }
    return {
        "uuid": "x-1",
        "key": "K-1",
        "title": "t",
        "name": "n",
        "delta_cursor": "c-2",
        "_idempotency_replayed": False,
    }


class TestEveryPhaseOneCapabilityIsReachable:
    @pytest.mark.parametrize(
        "num,label,args,method",
        [row for row in CAPABILITIES if row[2]],
        ids=[f"{row[0]:02d}-{row[1]}" for row in CAPABILITIES if row[2]],
    )
    def test_the_command_exists_and_calls_its_door(
        self,
        runner: CliRunner,
        client: MagicMock,
        num: int,
        label: str,
        args: list[str],
        method: str,
    ) -> None:
        getattr(client, method).return_value = _default_return(method)
        module: str = _MODULE_FOR[args[1]]
        with (
            patch(f"dailybot_cli.commands.{module}.require_auth", return_value=client),
            patch(
                f"dailybot_cli.commands.{module}.get_person_token", return_value="tok", create=True
            ),
        ):
            result = runner.invoke(cli, args)
        assert result.exit_code == 0, f"capability {num} ({label}) failed: {result.output}"
        assert getattr(client, method).called, f"capability {num} did not call {method}"


class TestEveryErrorCodeIsMapped:
    @pytest.mark.parametrize("code", sorted(TASKS_ERROR_CODES))
    def test_the_code_has_an_actionable_message(self, code: str) -> None:
        message: str = ERROR_CODE_MESSAGES[code]
        assert len(message) > 20, f"{code} has no actionable message"
        assert "DailyBot" not in message  # rule 13: legacy spelling


class TestFlagWiringRenders:
    """The registry's named blind spot: only a real render catches broken wiring."""

    @pytest.mark.parametrize("group", ["tasks", "task", "board", "project", "goal"])
    def test_every_subcommand_of_every_group_renders_help(
        self, runner: CliRunner, group: str
    ) -> None:
        subs = list(cli.get_command(click.Context(cli), "plan").commands[group].commands)  # type: ignore[attr-defined]
        assert subs, f"{group} has no subcommands"
        for sub in subs:
            result = runner.invoke(cli, ["plan", group, sub, "--help"])
            assert result.exit_code == 0, f"{group} {sub} --help failed"

    @pytest.mark.parametrize("group", ["tasks", "task", "board", "project", "goal"])
    def test_no_short_flag_is_declared_twice_anywhere(self, group: str) -> None:
        for sub, command in (
            cli.get_command(click.Context(cli), "plan").commands[group].commands.items()
        ):  # type: ignore[attr-defined]
            shorts: list[str] = [
                opt
                for param in command.params
                for opt in getattr(param, "opts", [])
                if opt.startswith("-") and not opt.startswith("--")
            ]
            assert len(shorts) == len(set(shorts)), f"{group} {sub}: duplicate shorts {shorts}"


# One table, so drift is caught once rather than per-command. Source of truth: the
# published contract's Idempotency-Key list (27 endpoints).
ACCEPTS: list[tuple[str, dict[str, Any]]] = [
    ("create_task", {"title": "x"}),
    ("update_task", {"task_uuid": "t-1", "title": "x"}),
    ("move_task", {"task_uuid": "t-1", "state": "done"}),
    ("archive_task", {"task_uuid": "t-1"}),
    ("restore_task", {"task_uuid": "t-1"}),
    ("comment_on_task", {"task_uuid": "t-1", "body": "b"}),
    ("relate_tasks", {"task_uuid": "t-1", "other": "t-2", "relation": "blocks"}),
    ("batch_task_labels", {"task_uuid": "t-1", "mode": "add", "labels": ["l"]}),
    ("add_task_participant", {"task_uuid": "t-1", "user_uuid": "u-1"}),
    ("duplicate_task", {"task_uuid": "t-1"}),
    ("bulk_tasks", {"operation": "archive", "items": [{"uuid": "t-1"}]}),
    ("create_board", {"name": "b"}),
    ("update_board", {"board_uuid": "b-1", "name": "x"}),
    ("create_board_state", {"board_uuid": "b-1", "name": "x", "category": "todo"}),
    ("add_board_member", {"board_uuid": "b-1", "user_uuid": "u-1"}),
    ("create_project", {"name": "p"}),
    ("update_project", {"project_uuid": "p-1", "name": "x"}),
    ("restore_project", {"project_uuid": "p-1"}),
    ("post_project_update", {"project_uuid": "p-1", "body": "b"}),
    ("complete_milestone", {"project_uuid": "p-1", "milestone_uuid": "m-1"}),
    ("reopen_milestone", {"project_uuid": "p-1", "milestone_uuid": "m-1"}),
    ("create_goal", {"name": "g"}),
]
IGNORES: list[tuple[str, dict[str, Any]]] = [
    ("subscribe_task", {"task_uuid": "t-1"}),
    ("move_task_to_board", {"task_uuid": "t-1", "board": "b-2"}),
    ("confirm_attachment", {"task_uuid": "t-1", "attachment_uuid": "a-1"}),
    ("archive_board_state", {"board_uuid": "b-1", "state_uuid": "s-1"}),
    ("restore_board_state", {"board_uuid": "b-1", "state_uuid": "s-1"}),
    ("reorder_board_states", {"board_uuid": "b-1", "order": ["s-1"]}),
    ("create_board_label", {"board_uuid": "b-1", "name": "bug"}),
    ("add_project_member", {"project_uuid": "p-1", "user_uuid": "u-1"}),
    ("create_milestone", {"project_uuid": "p-1", "name": "m", "date": "2026-11-01"}),
    ("restore_goal", {"goal_uuid": "g-1"}),
]


class TestIdempotencyPostureIsTableDriven:
    """Posture is a property of the door, taken from IDEMPOTENCY.md."""

    @pytest.mark.parametrize("method,kwargs", ACCEPTS, ids=[m for m, _ in ACCEPTS])
    def test_an_accepting_door_sends_the_header(self, method: str, kwargs: dict[str, Any]) -> None:
        client = DailyBotClient(api_url="http://t.example.com", token="t", api_key="k")
        mock: MagicMock = MagicMock()
        mock.status_code = 200
        mock.json.return_value = {}
        mock.headers = {}
        positional: list[Any] = []
        call_kwargs: dict[str, Any] = dict(kwargs)
        for name in ("task_uuid", "project_uuid", "milestone_uuid"):
            if name in call_kwargs:
                positional.append(call_kwargs.pop(name))
        with (
            patch("httpx.post", return_value=mock) as post,
            patch("httpx.patch", return_value=mock) as patch_m,
        ):
            getattr(client, method)(*positional, **call_kwargs)
        used = post if post.called else patch_m
        assert IDEMPOTENCY_KEY_HEADER in used.call_args[1]["headers"], method

    @pytest.mark.parametrize("method,kwargs", IGNORES, ids=[m for m, _ in IGNORES])
    def test_an_ignoring_door_does_not_send_the_header(
        self, method: str, kwargs: dict[str, Any]
    ) -> None:
        client = DailyBotClient(api_url="http://t.example.com", token="t", api_key="k")
        mock: MagicMock = MagicMock()
        mock.status_code = 200
        mock.json.return_value = {}
        mock.headers = {}
        positional: list[Any] = []
        call_kwargs: dict[str, Any] = dict(kwargs)
        for name in ("task_uuid", "project_uuid", "milestone_uuid"):
            if name in call_kwargs:
                positional.append(call_kwargs.pop(name))
        with patch("httpx.post", return_value=mock) as post:
            getattr(client, method)(*positional, **call_kwargs)
        assert IDEMPOTENCY_KEY_HEADER not in post.call_args[1]["headers"], method


class TestJsonModeShape:
    @pytest.mark.parametrize(
        "args,module,method",
        [
            (["plan", "task", "list", "--json"], "task", "list_tasks"),
            (["plan", "board", "list", "--json"], "board", "list_boards"),
            (["plan", "goal", "list", "--json"], "goal", "list_goals"),
            (["plan", "project", "list", "--json"], "project", "list_projects"),
        ],
    )
    def test_paginated_json_carries_the_envelope(
        self, runner: CliRunner, client: MagicMock, args: list[str], module: str, method: str
    ) -> None:
        getattr(client, method).return_value = _page([{"uuid": "x-1"}])
        with patch(f"dailybot_cli.commands.{module}.require_auth", return_value=client):
            result = runner.invoke(cli, args)
        body: dict[str, Any] = json.loads(result.output)
        for key in ("count", "next", "previous", "results"):
            assert key in body


class TestCrossCommandSequences:
    def test_snapshot_cursor_feeds_changes(self, runner: CliRunner, client: MagicMock) -> None:
        client.get_board_snapshot.return_value = {
            "delta_cursor": "2026-09-19T13:13:37Z",
            "groups": [],
        }
        client.get_board_delta.return_value = {"changed": [], "delta_cursor": "c-2"}
        with patch("dailybot_cli.commands.board.require_auth", return_value=client):
            snap = runner.invoke(cli, ["plan", "board", "snapshot", "b-1", "--json"])
        cursor: str = json.loads(snap.output)["delta_cursor"]
        with patch("dailybot_cli.commands.tasks.require_auth", return_value=client):
            delta = runner.invoke(
                cli, ["plan", "tasks", "changes", "b-1", "--cursor", cursor, "--json"]
            )
        assert delta.exit_code == 0
        assert client.get_board_delta.call_args[1]["updated_since"] == cursor

    def test_create_then_comment_then_archive(self, runner: CliRunner, client: MagicMock) -> None:
        client.create_task.return_value = {
            "uuid": "t-9",
            "key": "K-9",
            "title": "x",
            "_idempotency_replayed": False,
        }
        client.comment_on_task.return_value = {"uuid": "c-1", "_idempotency_replayed": False}
        client.archive_task.side_effect = [
            {
                "operation": "task.archive",
                "dry_run": True,
                "reversible": True,
                "consequence": "c",
                "_idempotency_replayed": False,
            },
            {"_idempotency_replayed": False},
        ]
        with patch("dailybot_cli.commands.task.require_auth", return_value=client):
            assert runner.invoke(cli, ["plan", "task", "create", "--title", "x"]).exit_code == 0
            assert runner.invoke(cli, ["plan", "task", "comment", "t-9", "done"]).exit_code == 0
            assert runner.invoke(cli, ["plan", "task", "archive", "t-9", "--yes"]).exit_code == 0

    def test_expired_cursor_leads_to_a_resync(self, runner: CliRunner, client: MagicMock) -> None:
        client.get_board_delta.side_effect = APIError(
            400, "expired", code="delta_window_expired", extra={"full_resync_required": True}
        )
        client.get_board_snapshot.return_value = {"delta_cursor": "fresh", "groups": []}
        with patch("dailybot_cli.commands.tasks.require_auth", return_value=client):
            result = runner.invoke(
                cli, ["plan", "tasks", "changes", "b-1", "--cursor", "old", "--resync"]
            )
        assert result.exit_code == 0
        client.get_board_snapshot.assert_called_once_with("b-1")


class TestNoTestReachesTheNetwork:
    def test_the_suite_patches_httpx_rather_than_calling_it(self) -> None:
        # Rule 7 is structural here: DailyBotClient only reaches the network through
        # httpx.<method>, and every test patches those. This asserts the property
        # rather than trusting the convention.
        import pathlib

        offenders: list[str] = []
        for path in pathlib.Path("tests").glob("*.py"):
            text: str = path.read_text()
            for line in text.splitlines():
                stripped: str = line.strip()
                if stripped.startswith("#"):
                    continue
                direct_call: bool = any(
                    m in stripped
                    for m in (
                        "httpx.get(",
                        "httpx.post(",
                        "httpx.patch(",
                        "httpx.put(",
                        "httpx.request(",
                    )
                )
                mocked: bool = "patch(" in stripped or "side_effect" in stripped
                if direct_call and not mocked:
                    offenders.append(f"{path}: {stripped}")
        assert offenders == [], f"tests appear to call httpx directly: {offenders}"


PLAN4_COMMANDS: list[tuple[str, ...]] = [
    ("tasks", "notifications", "catalog"),
    ("tasks", "notifications", "get"),
    ("tasks", "notifications", "set"),
    ("tasks", "channels", "search"),
    ("tasks", "routes", "list"),
    ("tasks", "routes", "get"),
    ("tasks", "routes", "create"),
    ("tasks", "routes", "update"),
    ("tasks", "routes", "delete"),
    ("tasks", "routes", "send-test"),
    ("tasks", "routes", "deliveries"),
    ("tasks", "reports", "list"),
    ("tasks", "reports", "get"),
    ("tasks", "reports", "create"),
    ("tasks", "reports", "update"),
    ("tasks", "reports", "delete"),
    ("tasks", "reports", "preview"),
    ("tasks", "reports", "send-test"),
    ("tasks", "reports", "runs"),
    ("tasks", "briefing", "get"),
    ("tasks", "briefing", "set"),
    ("tasks", "briefing", "preview"),
    ("tasks", "briefing", "send-test"),
]
OUTBOUND_SENDS: list[tuple[str, ...]] = [p for p in PLAN4_COMMANDS if p[-1] == "send-test"]


class TestNotificationSettingsSurface:
    """The PLAN_004 command surface: present, beta-marked, previewed before any real send."""

    @staticmethod
    def _resolve(path: tuple[str, ...]) -> Any:
        import click

        node: click.Command = cli
        for part in ("plan", *path):
            assert isinstance(node, click.Group), path
            node = node.commands[part]
        return node

    @pytest.mark.parametrize("path", PLAN4_COMMANDS, ids=[" ".join(p) for p in PLAN4_COMMANDS])
    def test_every_command_exists_with_json_and_an_example(self, path: tuple[str, ...]) -> None:
        command = self._resolve(path)
        assert "--json" in [opt for param in command.params for opt in getattr(param, "opts", [])]
        assert "Examples" in (command.help or "")

    @pytest.mark.parametrize(
        "group", ["notifications", "channels", "routes", "reports", "briefing"]
    )
    def test_every_group_carries_the_beta_notice(self, runner: CliRunner, group: str) -> None:
        assert "Beta" in runner.invoke(cli, ["plan", "tasks", group, "--help"]).output

    @pytest.mark.parametrize("path", OUTBOUND_SENDS, ids=[" ".join(p) for p in OUTBOUND_SENDS])
    def test_every_send_test_offers_dry_run_and_yes(self, path: tuple[str, ...]) -> None:
        opts: set[str] = {
            opt for param in self._resolve(path).params for opt in getattr(param, "opts", [])
        }
        assert {"--dry-run", "--yes"} <= opts

    def test_the_tasks_group_lists_every_new_group(self, runner: CliRunner) -> None:
        out: str = runner.invoke(cli, ["plan", "tasks", "--help"]).output
        for group in ("notifications", "channels", "routes", "reports", "briefing"):
            assert group in out

    def test_no_settings_write_stamps_the_agent_name(self) -> None:
        """Settings doors reject `agent_name` (400 unknown_field); the client never adds it there."""
        import inspect

        source: str = inspect.getsource(DailyBotClient)
        for name in (
            "put_my_notifications",
            "create_notification_route",
            "update_notification_route",
            "delete_notification_route",
            "send_route_test",
            "create_report",
            "update_report",
            "delete_report",
            "send_report_test",
            "put_my_briefing",
            "send_my_briefing_test",
        ):
            body: str = source.split(f"def {name}(")[1].split("\n    def ")[0]
            assert "stamp_agent=False" in body, name
