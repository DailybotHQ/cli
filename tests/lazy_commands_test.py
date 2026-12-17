"""Root commands load on demand, so a hook or `--version` never pays for the whole CLI.

Agent harnesses run `dailybot hook activity` after every file edit, so the root
group must not import httpx, questionary or rich until a command needs them.
"""

import json
import subprocess
import sys
from pathlib import Path

import click
import pytest
from click.testing import CliRunner

from dailybot_cli.main import LAZY_COMMANDS, cli

RELEASE_WORKFLOW: Path = (
    Path(__file__).resolve().parent.parent / ".github" / "workflows" / "release.yml"
)
COMMANDS_PACKAGE: str = "dailybot_cli.commands"

HEAVY_MODULES: tuple[str, ...] = ("httpx", "questionary", "prompt_toolkit", "rich")

EXPECTED_COMMANDS: frozenset[str] = frozenset(
    {
        "agent",
        "ask",
        "channels",
        "chat",
        "checkin",
        "config",
        "conversation",
        "env",
        "featured",
        "form",
        "hook",
        "interactive",
        "kudos",
        "label",
        "login",
        "logout",
        "me",
        "org",
        "plan",
        "status",
        "team",
        "uninstall",
        "update",
        "upgrade",
        "user",
        "version",
        "workflow",
    }
)


def _loaded_heavy_modules(code: str) -> list[str]:
    """Run ``code`` in a fresh interpreter and return the heavy modules it loaded."""
    probe: str = (
        f"{code}\nimport json, sys\n"
        f"print(json.dumps([m for m in {list(HEAVY_MODULES)!r} if m in sys.modules]))"
    )
    result: subprocess.CompletedProcess[str] = subprocess.run(
        [sys.executable, "-c", probe], capture_output=True, text=True, check=True
    )
    loaded: list[str] = json.loads(result.stdout.strip().splitlines()[-1])
    return loaded


class TestImportCost:
    def test_importing_the_root_group_loads_no_heavy_module(self) -> None:
        assert _loaded_heavy_modules("import dailybot_cli.main") == []

    def test_resolving_the_hook_group_loads_no_heavy_module(self) -> None:
        code: str = (
            "import click\n"
            "from dailybot_cli.main import cli\n"
            "cli.get_command(click.Context(cli), 'hook')"
        )
        assert _loaded_heavy_modules(code) == []

    def test_version_flag_loads_no_heavy_module(self) -> None:
        code: str = (
            "from dailybot_cli.main import cli\n"
            "try:\n"
            "    cli(['--version'], standalone_mode=False)\n"
            "except SystemExit:\n"
            "    pass"
        )
        assert _loaded_heavy_modules(code) == []


class TestRegistry:
    def test_lists_every_root_command(self) -> None:
        names: list[str] = cli.list_commands(click.Context(cli))
        assert set(names) == EXPECTED_COMMANDS
        assert names == sorted(names)

    @pytest.mark.parametrize("name", sorted(EXPECTED_COMMANDS))
    def test_each_entry_resolves_to_its_own_command(self, name: str) -> None:
        command: click.Command | None = cli.get_command(click.Context(cli), name)
        assert isinstance(command, click.Command)
        assert command.name == name

    def test_registry_and_expected_set_agree(self) -> None:
        assert set(LAZY_COMMANDS) == EXPECTED_COMMANDS

    def test_unknown_command_is_a_usage_error(self) -> None:
        result = CliRunner().invoke(cli, ["no-such-command"])
        assert result.exit_code == 2
        assert "No such command" in result.output

    def test_root_help_lists_every_command(self) -> None:
        result = CliRunner().invoke(cli, ["--help"])
        assert result.exit_code == 0
        for name in EXPECTED_COMMANDS:
            assert f"  {name} " in result.output


class TestFrozenBinary:
    """PyInstaller cannot see `importlib` imports; the build must collect them."""

    def test_release_build_collects_the_commands_package(self) -> None:
        workflow: str = RELEASE_WORKFLOW.read_text(encoding="utf-8")
        build_lines: list[str] = [
            line for line in workflow.splitlines() if "pyinstaller --onefile" in line
        ]
        assert build_lines, "release.yml no longer builds the Linux binary with PyInstaller"
        for line in build_lines:
            assert f"--collect-submodules {COMMANDS_PACKAGE}" in line

    @pytest.mark.parametrize("name", sorted(EXPECTED_COMMANDS))
    def test_every_command_lives_in_the_collected_package(self, name: str) -> None:
        module_name, _attribute = LAZY_COMMANDS[name]
        assert module_name.startswith(f"{COMMANDS_PACKAGE}.")
