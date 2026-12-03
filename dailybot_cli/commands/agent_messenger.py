"""Agent messenger commands: an agent asks a person through Dailybot and reads the answers.

``dailybot agent connect`` (person door, needs ``dailybot login``) mints an agent
credential and stores it in ``messenger.json`` (0o600) under the agent profile slug.
``agent ask``, ``agent replies``, ``agent me`` and ``agent webhook set|show|remove``
then authenticate as the agent itself (``Authorization: Agent dbagt_…``) against
``/v1/messaging/agents/…``. The older ``agent message`` / ``agent webhook
register|unregister`` commands (org API key flow) are untouched.

The commands are registered on the ``agent`` group in ``commands/agent.py``.
"""

import re
import time
from typing import Any, NoReturn

import click

from dailybot_cli.api_client import (
    AGENT_CREDENTIAL_MODE,
    AGENT_TOKEN_PREFIX,
    MESSENGER_MAX_WAIT_SECS,
    APIError,
    DailyBotClient,
)
from dailybot_cli.commands.public_api_helpers import (
    EXIT_NOT_AUTHENTICATED,
    EXIT_NOT_FOUND,
    EXIT_PERMISSION_DENIED,
    EXIT_RATE_LIMITED,
    EXIT_USAGE_ERROR,
    emit_json,
)
from dailybot_cli.config import (
    MESSENGER_DEFAULT_PROFILE,
    RepoProfileError,
    get_api_url,
    get_default_profile,
    get_messenger_credential,
    get_person_token,
    load_repo_profile,
    save_messenger_credential,
    set_messenger_cursor,
)
from dailybot_cli.display import (
    print_error,
    print_info,
    print_messenger_agent,
    print_messenger_connected,
    print_messenger_question,
    print_messenger_replies,
    print_messenger_reply,
    print_messenger_webhook,
    print_success,
    print_warning,
)

# `agent ask --wait` gave up before anyone answered. Not 2: Click and this CLI use 2
# for usage errors, and an agent must never read a typo as "nobody answered yet".
# 124 is the exit status `timeout(1)` uses for the same condition.
EXIT_ASK_TIMED_OUT: int = 124
EXIT_GENERIC_ERROR: int = 1
# `agent reply`: the discussion no longer takes this agent's messages (24 hours
# after the mention, or its 3 replies are used). Its own code so an agent stops
# retrying instead of reading it as "not found".
EXIT_REPLY_WINDOW_CLOSED: int = 12

ASK_MIN_OPTIONS: int = 2
ASK_MAX_OPTIONS: int = 6
ASK_OPTION_MAX_LENGTH: int = 80
# A long-poll page that answered at once: drain at most this many pages per call.
REPLIES_MAX_DRAIN_PAGES: int = 50
# Between two follow polls when the server answered at once with nothing (no busy loop).
FOLLOW_IDLE_PAUSE_SECS: float = 1.0
DURATION_MAX_SECS: int = 7 * 24 * 60 * 60

_DURATION_UNITS: dict[str, int] = {"s": 1, "m": 60, "h": 3600, "d": 86400}
_DURATION_RE: re.Pattern[str] = re.compile(r"^(?:(\d+)([smhd]))+$")
_DURATION_PART_RE: re.Pattern[str] = re.compile(r"(\d+)([smhd])")

_FEATURE_DISABLED_CODE: str = "feature_disabled"
_REPLY_WINDOW_CLOSED_MESSAGE: str = (
    "This agent can no longer post there. A discussion mention allows at most 3 replies "
    "within 24 hours, and only in that discussion; a person's request is answered in "
    "the conversation it arrived in."
)
_NAME_TAKEN_CODE: str = "name_taken"
_NAME_TAKEN_MESSAGE: str = (
    "Another person already owns an agent with this name. Pick a different name "
    'for yours: dailybot agent connect "<another name>"'
)
_NOT_CONNECTED_MESSAGE: str = (
    "This agent is not connected to Dailybot yet. Run: "
    'dailybot agent connect "<agent name>" (after dailybot login)'
)
_MESSAGING_OFF_MESSAGE: str = (
    "Dailybot messaging is not available for this organization. Agents can message "
    "people only in organizations on the new Dailybot."
)


class DurationType(click.ParamType):
    """``30s``, ``10m``, ``1h30m``, ``2d`` or a bare number of seconds."""

    name = "duration"

    def convert(self, value: Any, param: click.Parameter | None, ctx: click.Context | None) -> int:
        if isinstance(value, int):
            return value
        text: str = str(value).strip().lower()
        seconds: int
        if text.isdigit():
            seconds = int(text)
        elif _DURATION_RE.fullmatch(text):
            seconds = sum(
                int(amount) * _DURATION_UNITS[unit]
                for amount, unit in _DURATION_PART_RE.findall(text)
            )
        else:
            self.fail(f"{value!r} is not a duration. Use e.g. 90s, 10m, 1h30m.", param, ctx)
        if seconds <= 0 or seconds > DURATION_MAX_SECS:
            self.fail("A duration must be between 1 second and 7 days.", param, ctx)
        return seconds


DURATION: DurationType = DurationType()


# --- context -----------------------------------------------------------------


def _profile_slug(ctx: click.Context, profile_flag: str | None) -> str:
    """Which stored credential to use.

    ``-p`` on the command, then ``-p`` on the ``agent`` group, then the repo's
    ``.dailybot/profile.json`` profile, then the agents.json default, then ``default``.
    """
    if profile_flag:
        return profile_flag
    group_profile: Any = (ctx.obj or {}).get("profile") if isinstance(ctx.obj, dict) else None
    if group_profile:
        return str(group_profile)
    try:
        repo: dict[str, Any] = load_repo_profile() or {}
    except RepoProfileError as exc:
        print_error(str(exc))
        raise SystemExit(EXIT_GENERIC_ERROR)
    if repo.get("profile"):
        return str(repo["profile"])
    default: dict[str, Any] | None = get_default_profile()
    if default and default.get("profile"):
        return str(default["profile"])
    return MESSENGER_DEFAULT_PROFILE


def _fail(message: str, exit_code: int, json_mode: bool, code: str | None = None) -> NoReturn:
    if json_mode:
        emit_json({"error": message, "code": code, "exit_code": exit_code})
    else:
        print_error(message)
    raise SystemExit(exit_code)


def _agent_context(profile: str, json_mode: bool) -> tuple[DailyBotClient, str]:
    """The client and the agent token for *profile*, bound to the host that minted it."""
    stored: dict[str, Any] | None = get_messenger_credential(profile)
    if not stored:
        _fail(_NOT_CONNECTED_MESSAGE, EXIT_NOT_AUTHENTICATED, json_mode, "not_connected")
    minted_on: str = str(stored.get("api_url") or "").rstrip("/")
    current: str = get_api_url().rstrip("/")
    if minted_on and minted_on != current:
        # Like the login session: a credential only travels to the API that issued it.
        _fail(
            f"The agent credential for profile '{profile}' belongs to {minted_on}, not "
            f"{current}. Run dailybot agent connect again against this API.",
            EXIT_NOT_AUTHENTICATED,
            json_mode,
            "credential_host_mismatch",
        )
    return DailyBotClient(api_url=minted_on or None), str(stored["token"])


def _exit_for_messenger_error(exc: APIError, json_mode: bool) -> NoReturn:
    """Map a messaging refusal to a message and the CLI's shared exit codes."""
    code: str | None = exc.code
    message: str = exc.detail or f"Request failed ({exc.status_code})."
    exit_code: int = EXIT_GENERIC_ERROR
    if exc.status_code == 401:
        exit_code = EXIT_NOT_AUTHENTICATED
        if exc.credential == AGENT_CREDENTIAL_MODE:
            message = (
                "The agent credential was refused (revoked or expired). Run "
                'dailybot agent connect "<agent name>" again.'
            )
        else:
            message = "Your Dailybot session has expired. Run: dailybot login"
    elif code == _NAME_TAKEN_CODE:
        # 409: the name belongs to someone else's agent — a conflict the caller fixes
        # by choosing another name, like a bad flag value.
        exit_code = EXIT_USAGE_ERROR
        message = _NAME_TAKEN_MESSAGE
    elif code == _FEATURE_DISABLED_CODE:
        exit_code = EXIT_PERMISSION_DENIED
        message = _MESSAGING_OFF_MESSAGE
    elif exc.status_code in (402, 403):
        exit_code = EXIT_PERMISSION_DENIED
    elif exc.status_code == 404:
        exit_code = EXIT_NOT_FOUND
    elif exc.status_code == 429:
        exit_code = EXIT_RATE_LIMITED
        if exc.retry_after:
            message = f"{message} Retry in about {int(exc.retry_after)} seconds."
    elif exc.status_code == 400:
        exit_code = EXIT_USAGE_ERROR
    _fail(message, exit_code, json_mode, code)


def _agent_summary(data: Any) -> dict[str, Any]:
    """Flatten the API's agent shape for display and storage.

    Both `connect`'s ``agent`` and ``GET /agents/me/`` are
    ``{agent: {participant: {id, display_name}, owner, claimed, is_active, …}, scopes}``.
    A flat ``{id, name}`` is accepted too, so a later shape change degrades softly.
    """
    if not isinstance(data, dict):
        return {}
    inner: Any = data.get("agent")
    agent: dict[str, Any] = inner if isinstance(inner, dict) else data
    participant: Any = agent.get("participant")
    person: dict[str, Any] = participant if isinstance(participant, dict) else agent
    owner: Any = agent.get("owner")
    summary: dict[str, Any] = {
        "id": person.get("id"),
        "name": person.get("display_name") or person.get("name"),
        "owner": owner.get("display_name") if isinstance(owner, dict) else None,
        "active": agent.get("is_active"),
        "scopes": data.get("scopes"),
    }
    return {key: value for key, value in summary.items() if value not in (None, "", [])}


def _results(page: dict[str, Any]) -> list[dict[str, Any]]:
    raw: Any = page.get("results")
    return [item for item in raw if isinstance(item, dict)] if isinstance(raw, list) else []


# --- connect / me --------------------------------------------------------------


@click.command(name="connect")
@click.argument("name")
@click.option("--description", default=None, help="What the agent does (shown to people).")
@click.option("--profile", "-p", default=None, help="Profile to store the credential under.")
@click.option("--json", "json_mode", is_flag=True, default=False, help="Machine-readable output.")
@click.pass_context
def agent_connect(
    ctx: click.Context,
    name: str,
    description: str | None,
    profile: str | None,
    json_mode: bool,
) -> None:
    """Connect this agent to Dailybot so it can message people.

    Needs `dailybot login`. The agent acts in your organization and you are its
    owner. Running it again with the same NAME reuses the agent and replaces the
    stored credential with a fresh one (an agent keeps at most 5 live credentials;
    the oldest is revoked). A name another person's agent already uses is refused
    (exit 2); a paused agent is refused (exit 4). The credential is saved with mode 600 and
    never printed; only its prefix is shown.

    \b
    Examples:
      dailybot agent connect "Release bot"
      dailybot agent connect "Release bot" --description "Ships the API" -p release
    """
    slug: str = _profile_slug(ctx, profile)
    if not get_person_token():
        _fail(
            "Connecting an agent needs a signed-in person. Run: dailybot login",
            EXIT_NOT_AUTHENTICATED,
            json_mode,
            "not_authenticated",
        )
    client: DailyBotClient = DailyBotClient(prefer_api_key=False)
    try:
        result: dict[str, Any] = client.messenger_connect(name, description)
    except APIError as exc:
        if exc.status_code == 404 and exc.code is None:
            _fail(
                "This Dailybot API does not offer agent messaging yet.",
                EXIT_NOT_FOUND,
                json_mode,
                "not_supported",
            )
        _exit_for_messenger_error(exc, json_mode)
    agent_data: Any = result.get("agent")
    credential: Any = result.get("credential")
    token: Any = credential.get("token") if isinstance(credential, dict) else None
    if (
        not isinstance(agent_data, dict)
        or not isinstance(credential, dict)
        or not isinstance(token, str)
        or not token.startswith(AGENT_TOKEN_PREFIX)
    ):
        _fail(
            "Dailybot answered without a usable agent credential. Try again.",
            EXIT_GENERIC_ERROR,
            json_mode,
            "invalid_response",
        )
    summary: dict[str, Any] = _agent_summary(agent_data)
    prefix: str = str(credential.get("prefix") or token[: len(AGENT_TOKEN_PREFIX) + 4])
    save_messenger_credential(
        slug,
        agent_id=str(summary.get("id") or ""),
        agent_name=str(summary.get("name") or name),
        token=token,
        prefix=prefix,
        credential_id=str(credential.get("id") or ""),
        api_url=client.api_url,
    )
    if json_mode:
        emit_json(
            {
                "agent": agent_data,
                "credential": {"id": credential.get("id"), "prefix": prefix},
                "profile": slug,
            }
        )
        return
    print_messenger_connected(summary, prefix, slug)
    print_info(f'Next: dailybot agent ask --to <email> "Your question" -p {slug}')


@click.command(name="me")
@click.option("--profile", "-p", default=None, help="Profile whose credential to use.")
@click.option("--json", "json_mode", is_flag=True, default=False, help="Machine-readable output.")
@click.pass_context
def agent_me(ctx: click.Context, profile: str | None, json_mode: bool) -> None:
    """Show the agent behind the stored credential (checks it still works)."""
    slug: str = _profile_slug(ctx, profile)
    client, token = _agent_context(slug, json_mode)
    try:
        agent_data: dict[str, Any] = client.messenger_me(token)
    except APIError as exc:
        _exit_for_messenger_error(exc, json_mode)
    if json_mode:
        emit_json(agent_data)
        return
    print_messenger_agent(_agent_summary(agent_data), slug)


# --- ask -------------------------------------------------------------------------


def _wait_for_answer(
    client: DailyBotClient,
    token: str,
    question_id: str,
    start_cursor: str | None,
    deadline: float,
) -> dict[str, Any] | None:
    """Long-poll replies until one answers *question_id* or the deadline passes.

    Reads from the profile's stored cursor without moving it, so `agent replies`
    still sees every answer (including this one).
    """
    cursor: str | None = start_cursor
    while True:
        remaining: float = deadline - time.monotonic()
        if remaining <= 0:
            return None
        page: dict[str, Any] = client.messenger_replies(token, after=cursor, wait=int(remaining))
        for reply in _results(page):
            if str(reply.get("question_id") or "") == question_id:
                return reply
        next_cursor: Any = page.get("next_cursor")
        if isinstance(next_cursor, str) and next_cursor:
            cursor = next_cursor
        if not _results(page) and remaining > 1:
            # The server answered early with nothing: do not spin.
            time.sleep(min(FOLLOW_IDLE_PAUSE_SECS, remaining))


@click.command(name="ask")
@click.argument("text")
@click.option("--to", "to", required=True, help="The person: their email or Dailybot id (usr_…).")
@click.option(
    "--option",
    "-o",
    "options",
    multiple=True,
    help=f"An answer button; repeat {ASK_MIN_OPTIONS}-{ASK_MAX_OPTIONS} times for a decision.",
)
@click.option(
    "--wait",
    "wait",
    type=DURATION,
    default=None,
    help="Wait this long for the answer (e.g. 90s, 30m, 2h).",
)
@click.option("--profile", "-p", default=None, help="Profile whose credential to use.")
@click.option("--json", "json_mode", is_flag=True, default=False, help="Machine-readable output.")
@click.pass_context
def agent_ask(
    ctx: click.Context,
    text: str,
    to: str,
    options: tuple[str, ...],
    wait: int | None,
    profile: str | None,
    json_mode: bool,
) -> None:
    """Ask a person a question through Dailybot.

    The person gets it in Dailybot (and their chat app) from this agent. With
    --option they answer with one tap. With --wait the command blocks until they
    answer or the time runs out.

    \b
    Exit codes:
      0    asked (and, with --wait, answered)
      124  --wait ran out before an answer (ask again later with `agent replies`)
      2    bad flags (or the server refused the question as invalid)
      3    not connected, or the agent credential was refused
      4    this organization cannot use agent messaging
      6    rate limited (a person gets at most 10 agent questions a day)

    \b
    Examples:
      dailybot agent ask --to me@example.com "Deploy to production now?" \\
        --option Yes --option "Not yet" --wait 30m
      dailybot agent ask --to me@example.com "Tests are green, PR is ready." --json
    """
    labels: list[str] = [label.strip() for label in options if label.strip()]
    if labels and not ASK_MIN_OPTIONS <= len(labels) <= ASK_MAX_OPTIONS:
        _fail(
            f"Give between {ASK_MIN_OPTIONS} and {ASK_MAX_OPTIONS} --option values, or none.",
            EXIT_USAGE_ERROR,
            json_mode,
            "invalid_options",
        )
    if any(len(label) > ASK_OPTION_MAX_LENGTH for label in labels) or len(
        {label.casefold() for label in labels}
    ) != len(labels):
        _fail(
            f"Each --option must be unique and at most {ASK_OPTION_MAX_LENGTH} characters.",
            EXIT_USAGE_ERROR,
            json_mode,
            "invalid_options",
        )
    slug: str = _profile_slug(ctx, profile)
    client, token = _agent_context(slug, json_mode)
    stored: dict[str, Any] = get_messenger_credential(slug) or {}
    start_cursor: str | None = stored.get("cursor") or None
    try:
        question: dict[str, Any] = client.messenger_ask(token, to, text, labels or None)
    except APIError as exc:
        _exit_for_messenger_error(exc, json_mode)
    question_id: str = str(question.get("question_id") or "")

    if wait is None:
        if json_mode:
            emit_json({"status": "asked", "question": question})
            return
        print_messenger_question(question, to)
        print_info(f"Read the answer with: dailybot agent replies --wait 10m -p {slug}")
        return

    if not json_mode:
        print_messenger_question(question, to)
        print_info("Waiting for the answer…")
    try:
        reply: dict[str, Any] | None = _wait_for_answer(
            client, token, question_id, start_cursor, time.monotonic() + wait
        )
    except APIError as exc:
        _exit_for_messenger_error(exc, json_mode)
    if reply is None:
        if json_mode:
            emit_json({"status": "timed_out", "question": question})
        else:
            print_warning(
                "No answer yet. It will still arrive: run `dailybot agent replies` later."
            )
        raise SystemExit(EXIT_ASK_TIMED_OUT)
    if json_mode:
        emit_json({"status": "answered", "question": question, "reply": reply})
        return
    print_messenger_reply(reply)


# --- replies -------------------------------------------------------------------


def _fetch_new(
    client: DailyBotClient, token: str, slug: str, cursor: str | None, wait: int
) -> tuple[list[dict[str, Any]], str | None]:
    """One long-poll, then drain what is already waiting; the cursor is saved per page."""
    collected: list[dict[str, Any]] = []
    current_wait: int = wait
    for _ in range(REPLIES_MAX_DRAIN_PAGES):
        page: dict[str, Any] = client.messenger_replies(token, after=cursor, wait=current_wait)
        results: list[dict[str, Any]] = _results(page)
        next_cursor: Any = page.get("next_cursor")
        if isinstance(next_cursor, str) and next_cursor and next_cursor != cursor:
            cursor = next_cursor
            set_messenger_cursor(slug, cursor)
        collected.extend(results)
        if not results:
            break
        current_wait = 0
    return collected, cursor


@click.command(name="replies")
@click.option(
    "--wait", "wait", type=DURATION, default=None, help="Wait up to this long for a reply."
)
@click.option(
    "--follow", "-f", is_flag=True, default=False, help="Keep printing replies until Ctrl-C."
)
@click.option("--profile", "-p", default=None, help="Profile whose credential to use.")
@click.option(
    "--json",
    "json_mode",
    is_flag=True,
    default=False,
    help="Machine-readable output (one JSON object per reply with --follow).",
)
@click.pass_context
def agent_replies(
    ctx: click.Context,
    wait: int | None,
    follow: bool,
    profile: str | None,
    json_mode: bool,
) -> None:
    """Show the answers people sent this agent since the last call.

    The position is remembered per profile, so each call returns only new
    replies; the very first call returns the last 7 days. Without --wait it
    returns at once. Rows have a kind: reply (an answer to `agent ask`),
    discussion_mention or person_request (answer those with `agent reply`);
    --wait wakes on any of them.

    \b
    Examples:
      dailybot agent replies
      dailybot agent replies --wait 10m --json
      dailybot agent replies --follow
    """
    slug: str = _profile_slug(ctx, profile)
    client, token = _agent_context(slug, json_mode)
    stored: dict[str, Any] = get_messenger_credential(slug) or {}
    cursor: str | None = stored.get("cursor") or None

    try:
        if follow:
            try:
                while True:
                    replies, cursor = _fetch_new(
                        client, token, slug, cursor, MESSENGER_MAX_WAIT_SECS
                    )
                    for reply in replies:
                        if json_mode:
                            emit_json(reply)
                        else:
                            print_messenger_reply(reply)
                    if not replies:
                        time.sleep(FOLLOW_IDLE_PAUSE_SECS)
            except KeyboardInterrupt:
                return

        deadline: float = time.monotonic() + (wait or 0)
        replies = []
        while True:
            remaining: int = max(0, int(deadline - time.monotonic()))
            replies, cursor = _fetch_new(client, token, slug, cursor, remaining)
            if replies or remaining <= 0:
                break
            if remaining > 1:
                time.sleep(min(FOLLOW_IDLE_PAUSE_SECS, remaining))
    except APIError as exc:
        _exit_for_messenger_error(exc, json_mode)

    if json_mode:
        emit_json({"results": replies, "next_cursor": cursor})
        return
    print_messenger_replies(replies)


# --- reply to a discussion mention ---------------------------------------------


@click.command(name="reply")
@click.argument("conversation_id")
@click.argument("text")
@click.option(
    "--reply-to",
    "reply_to",
    default=None,
    help="The message to answer (the mention's reply_to), as a thread reply.",
)
@click.option("--profile", "-p", default=None, help="Profile whose credential to use.")
@click.option("--json", "json_mode", is_flag=True, default=False, help="Machine-readable output.")
@click.pass_context
def agent_reply(
    ctx: click.Context,
    conversation_id: str,
    text: str,
    reply_to: str | None,
    profile: str | None,
    json_mode: bool,
) -> None:
    """Answer a discussion mention or a person's request (rows from `agent replies`).

    A discussion_mention: everyone who can see the item reads the answer; at most
    3 messages within 24 hours (`replies_left`, `reply_until`). A person_request:
    answer in its conversation before `reply_until`; Dailybot brings your first 3
    messages back to the chat the person asked from.

    \b
    Exit codes:
      0   posted
      12  the window is closed (24 hours passed, or the 3 replies are used)
      3   not connected, or the agent credential was refused

    \b
    Example:
      dailybot agent reply cnv_123 "ENG-142 is blocked on the API review." \\
        --reply-to msg_456
    """
    slug: str = _profile_slug(ctx, profile)
    client, token = _agent_context(slug, json_mode)
    try:
        message: dict[str, Any] = client.messenger_post(
            token, conversation_id, text, parent_message_id=reply_to
        )
    except APIError as exc:
        if exc.status_code == 404:
            _fail(
                _REPLY_WINDOW_CLOSED_MESSAGE,
                EXIT_REPLY_WINDOW_CLOSED,
                json_mode,
                exc.code or "not_found",
            )
        _exit_for_messenger_error(exc, json_mode)
    if json_mode:
        emit_json(message)
        return
    print_success("Reply posted.")


# --- webhook (agent credential) ------------------------------------------------


@click.command(name="set")
@click.argument("url")
@click.option("--profile", "-p", default=None, help="Profile whose credential to use.")
@click.option("--json", "json_mode", is_flag=True, default=False, help="Machine-readable output.")
@click.pass_context
def webhook_set(ctx: click.Context, url: str, profile: str | None, json_mode: bool) -> None:
    """Have Dailybot POST this agent's replies to URL (https only).

    Needs `dailybot agent connect`. The answer shows the signing secret once.
    Each delivery carries X-Dailybot-Signature: t=<unix>,v1=<hex>, the
    HMAC-SHA256 of "<t>.<raw body>" with the secret.
    """
    if not url.lower().startswith("https://"):
        _fail("The webhook URL must start with https://", EXIT_USAGE_ERROR, json_mode)
    slug: str = _profile_slug(ctx, profile)
    client, token = _agent_context(slug, json_mode)
    try:
        webhook: dict[str, Any] = client.messenger_webhook_set(token, url)
    except APIError as exc:
        _exit_for_messenger_error(exc, json_mode)
    if json_mode:
        emit_json(webhook)
        return
    print_messenger_webhook(webhook, title="Webhook set")


@click.command(name="show")
@click.option("--profile", "-p", default=None, help="Profile whose credential to use.")
@click.option("--json", "json_mode", is_flag=True, default=False, help="Machine-readable output.")
@click.pass_context
def webhook_show(ctx: click.Context, profile: str | None, json_mode: bool) -> None:
    """Show this agent's webhook (needs `dailybot agent connect`)."""
    slug: str = _profile_slug(ctx, profile)
    client, token = _agent_context(slug, json_mode)
    try:
        webhook: dict[str, Any] = client.messenger_webhook_get(token)
    except APIError as exc:
        if exc.status_code == 404:
            if json_mode:
                emit_json({"webhook": None})
            else:
                print_info("No webhook set. Replies wait for `dailybot agent replies`.")
            return
        _exit_for_messenger_error(exc, json_mode)
    if json_mode:
        emit_json(webhook)
        return
    print_messenger_webhook(webhook, title="Webhook")


@click.command(name="remove")
@click.option("--profile", "-p", default=None, help="Profile whose credential to use.")
@click.option("--json", "json_mode", is_flag=True, default=False, help="Machine-readable output.")
@click.pass_context
def webhook_remove(ctx: click.Context, profile: str | None, json_mode: bool) -> None:
    """Stop webhook deliveries for this agent (needs `dailybot agent connect`)."""
    slug: str = _profile_slug(ctx, profile)
    client, token = _agent_context(slug, json_mode)
    try:
        client.messenger_webhook_delete(token)
    except APIError as exc:
        _exit_for_messenger_error(exc, json_mode)
    if json_mode:
        emit_json({"removed": True})
        return
    print_success("Webhook removed. Replies wait for `dailybot agent replies`.")
