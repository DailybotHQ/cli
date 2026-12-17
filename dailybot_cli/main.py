"""Dailybot CLI entry point."""

import importlib
import platform
import sys
from typing import Any, NoReturn

import click

from dailybot_cli import __version__
from dailybot_cli.config import (
    RepoEnvError,
    load_repo_env,
    set_agent_name_override,
    set_api_url_override,
    set_app_url_override,
)

# Root command name -> (module, attribute). Commands are imported on first use:
# importing them all up front pulls in httpx, rich and questionary (~280 ms) before
# any command runs, a cost an agent harness paid on every `dailybot hook activity`
# (one per file edit) and every `--version`. Add a new root command here.
LAZY_COMMANDS: dict[str, tuple[str, str]] = {
    "login": ("dailybot_cli.commands.auth", "login"),
    "logout": ("dailybot_cli.commands.auth", "logout"),
    "update": ("dailybot_cli.commands.update", "update"),
    "status": ("dailybot_cli.commands.status", "status"),
    "checkin": ("dailybot_cli.commands.checkin", "checkin"),
    "form": ("dailybot_cli.commands.form", "form"),
    "channels": ("dailybot_cli.commands.channels", "channels"),
    "kudos": ("dailybot_cli.commands.kudos", "kudos"),
    "team": ("dailybot_cli.commands.team", "team"),
    "user": ("dailybot_cli.commands.user", "user"),
    "me": ("dailybot_cli.commands.identity", "me"),
    "org": ("dailybot_cli.commands.identity", "org"),
    "workflow": ("dailybot_cli.commands.workflow", "workflow"),
    "plan": ("dailybot_cli.commands.plan", "plan"),
    "label": ("dailybot_cli.commands.label", "label"),
    "featured": ("dailybot_cli.commands.featured", "featured"),
    "agent": ("dailybot_cli.commands.agent", "agent"),
    "chat": ("dailybot_cli.commands.chat", "chat"),
    "conversation": ("dailybot_cli.commands.conversation", "conversation"),
    "ask": ("dailybot_cli.commands.ask", "ask"),
    "interactive": ("dailybot_cli.commands.interactive_chat", "interactive"),
    "config": ("dailybot_cli.commands.config", "config"),
    "env": ("dailybot_cli.commands.env", "env"),
    "hook": ("dailybot_cli.commands.hook", "hook"),
    "version": ("dailybot_cli.commands.version", "version"),
    "upgrade": ("dailybot_cli.commands.upgrade", "upgrade"),
    "uninstall": ("dailybot_cli.commands.uninstall", "uninstall"),
}


def _print_error(message: str) -> None:
    """`display.print_error`, imported only when there is an error to print."""
    from dailybot_cli.display import print_error

    print_error(message)


# Format used by `dailybot --version`. Single line so it's friendly to scripts
# parsing the output. The richer multi-line panel lives in `dailybot version`.
_VERSION_MESSAGE: str = f"dailybot {__version__} (Python {platform.python_version()})"


class _SafetyNetGroup(click.Group):
    """Root group that refuses to let an unexpected exception reach the user.

    `AGENTS.md` rule 10 and DON'T #8 forbid a naked `httpx` exception surfacing to
    a user, and `APIError` cannot carry a transport failure (it has no status code),
    so every `except APIError` in the command layer is structurally unable to catch
    one. This is the last-resort net.

    It is a **net, not a muffler**. `SystemExit`, Click's own `UsageError`/`Abort`
    and `KeyboardInterrupt` pass straight through: swallowing them would break exit
    codes, argument validation and Ctrl-C respectively. Only a genuinely unexpected
    exception is converted into a message plus a documented exit code.

    The `hook` group keeps its own contract (`docs/AGENT_HOOKS.md`: always exit 0,
    never break the agent harness); its callbacks already degrade to silence, and
    this net never turns a hook invocation non-zero.

    It also loads root commands on demand from ``LAZY_COMMANDS``.
    """

    def list_commands(self, ctx: click.Context) -> list[str]:
        return sorted({*self.commands, *LAZY_COMMANDS})

    def get_command(self, ctx: click.Context, cmd_name: str) -> click.Command | None:
        command: click.Command | None = self.commands.get(cmd_name)
        if command is None and cmd_name in LAZY_COMMANDS:
            module_name, attribute = LAZY_COMMANDS[cmd_name]
            command = getattr(importlib.import_module(module_name), attribute)
            self.add_command(command, cmd_name)
        return command

    @staticmethod
    def _wants_json() -> bool:
        """Did the invocation ask for machine-readable output?

        The net catches the exception above every command callback, so the leaf's
        ``json_mode`` parameter is out of reach. The flag is a literal in argv and
        is spelled one way across the whole CLI, so reading it there is exact —
        and the alternative is an empty stdout on the one exit an unattended
        caller is most likely to hit.
        """
        return "--json" in sys.argv[1:]

    def _fail(
        self,
        message: str,
        code: int,
        error_code: str,
        *,
        extra: dict[str, Any] | None = None,
    ) -> NoReturn:
        if self._wants_json():
            from dailybot_cli.commands.public_api_helpers import emit_json

            emit_json(
                {
                    "status": "error",
                    "code": error_code,
                    "detail": message,
                    "message": message,
                    **(extra or {}),
                }
            )
        else:
            _print_error(message)
        raise SystemExit(code)

    def invoke(self, ctx: click.Context) -> Any:
        try:
            return super().invoke(ctx)
        except (
            click.ClickException,
            click.Abort,
            click.exceptions.Exit,
            SystemExit,
            KeyboardInterrupt,
        ):
            raise
        except Exception as exc:
            # A TransportError can only be raised once api_client is loaded, so a
            # sys.modules lookup is exact and keeps httpx off the start-up path.
            api_client: Any = sys.modules.get("dailybot_cli.api_client")
            if api_client is None or not isinstance(exc, api_client.TransportError):
                self._fail(
                    f"Unexpected error: {type(exc).__name__}: {exc}. "
                    "This is a bug — please report it with the command you ran.",
                    1,
                    "unexpected_error",
                )
            message: str = str(exc)
            if exc.idempotency_key:
                # Without this the caller cannot perform the retry the write surface
                # documents: re-running mints a new key the server cannot replay.
                message += (
                    f" Retry with --idempotency-key {exc.idempotency_key} so the "
                    "write cannot be applied twice."
                )
            self._fail(
                message,
                api_client.EXIT_TRANSPORT_ERROR,
                "transport_error",
                extra={"idempotency_key": exc.idempotency_key} if exc.idempotency_key else None,
            )


@click.group(cls=_SafetyNetGroup, invoke_without_command=True)
@click.version_option(version=__version__, prog_name="dailybot", message=_VERSION_MESSAGE)
@click.option(
    "--api-url",
    default=None,
    envvar="DAILYBOT_API_URL",
    help="Override the API base URL (e.g. staging).",
)
@click.option(
    "--app-url",
    default=None,
    envvar="DAILYBOT_APP_URL",
    help="Override the webapp/dashboard base URL (default: https://app.dailybot.com).",
)
@click.option(
    "--agent-name",
    default=None,
    help=(
        "The agent acting for you. Tasks writes stay yours and show this agent "
        "as the one who executed them. Also read from DAILYBOT_AGENT_NAME."
    ),
)
@click.pass_context
def cli(
    ctx: click.Context, api_url: str | None, app_url: str | None, agent_name: str | None
) -> None:
    """Dailybot CLI - The command-line bridge between humans and agents.

    \b
    Quick start:
      dailybot login               # Authenticate with email OTP
      dailybot status              # View pending check-ins
      dailybot update "message"    # Submit a free-text update
      dailybot update --done "X" --doing "Y" --blocked "None"

    \b
    Agent mode (API key or login session):
      Progress updates, health reporting, and messaging.
      dailybot config key=<API_KEY>   # Store API key
      dailybot agent update "Deployed v2.1" --name "My Agent"
      dailybot agent --help

    \b
    No Dailybot account? Agents can register autonomously:
      dailybot agent register --org-name "My Org" --agent-name "My Agent"

    Run without arguments for interactive mode.
    """
    # Fatal safety check: if `.dailybot/env.json` exists in the current tree
    # AND it is tracked by git, refuse to run ANY command. Silently swallowing
    # this in `_safe_active_env_profile()` (as the resilient per-getter path
    # does) would mean the CLI happily continues with global auth while the
    # user's org API keys leak in git history — precisely the disaster the
    # gitignore + guard combo is meant to prevent. Blocking here is the
    # correct security posture: force the user to `git rm --cached` (and
    # rotate the exposed key) before the CLI does anything else.
    #
    # Single exemption: the `hook` group. Its contract (docs/AGENT_HOOKS.md)
    # is "always exit 0, never break the developer's agent harness, never
    # call the network" — hooks never consume env.json auth, so the guard
    # degrades to a stderr warning there instead of aborting every agent
    # session in the repo.
    try:
        load_repo_env()
    except RepoEnvError as exc:
        _print_error(str(exc))
        if ctx.invoked_subcommand != "hook":
            raise SystemExit(1) from exc

    if api_url:
        set_api_url_override(api_url)
    if app_url:
        set_app_url_override(app_url)
    if agent_name is not None:
        set_agent_name_override(agent_name)
    if ctx.invoked_subcommand is None:
        from dailybot_cli.commands.interactive import run_interactive

        run_interactive()


if __name__ == "__main__":
    cli()
