# API Reference

This document is the contract between command callbacks and the rest of the world. It lists:

1. Every CLI command and its flags.
2. Every Dailybot HTTP endpoint the CLI consumes (request shape, expected response shape, auth scheme).
3. The mapping between them.

> When in doubt, the source of truth is `dailybot_cli/api_client.py` (HTTP layer) and `dailybot_cli/commands/*.py` (CLI layer). This doc must be kept in sync with both.

## CLI Commands

### Root

```
dailybot [--api-url URL] [--agent-name NAME] [--version] [<command> …]
```

| Flag | Env var | Default | Notes |
|------|---------|---------|-------|
| `--api-url` | `DAILYBOT_API_URL` | `https://api.dailybot.com` | Set before any subcommand runs |
| `--agent-name` | `DAILYBOT_AGENT_NAME` | none | The agent acting for the person. Every Tasks write stays authored by the credential's person and is stamped as executed by this agent (body `agent_name` on JSON writes; `X-Dailybot-Agent-Name`, percent-encoded UTF-8, on multipart and body-less writes). Reads are never stamped. Keep it plain: letters, numbers, spaces and `. - _ ( ) ' # + / & , :`, at most 128 characters (the server normalizes it and refuses anything else, never truncates). A name that belongs to a deactivated agent is refused too, and so is any name sent with an agent key (not bound to a person); all of these answer `invalid_agent_attribution`. The first use registers the agent in the workspace's agent registry, the same one agent reports use. Unset means a person is acting directly. |
| `--version` | — | — | Reads `importlib.metadata.version("dailybot-cli")` |

Milestones and project updates: milestone descriptions (markdown, ≤5000) may reference files with `attachment:<uuid>`; `project milestone-attach` / `milestone-attachments` / `milestone-attachment get|rename|delete` use `projects/{p}/milestones/{m}/attachments/` (multipart ≤5 MiB; rename is `PATCH …/attachments/{a}/` with `{"filename"}`, 1–255 characters; download `…/content/`, 409 `attachment_not_ready` before confirm). One update: `project update-get` (`GET projects/{p}/updates/{u}/`), `update-edit` (`PATCH`, body and/or `--health`, author only → 403 `update_not_author`), `update-delete` (author or org admin). Update files: `update-attach` / `update-attachments` / `update-attachment get|rename|delete` on `projects/{p}/updates/{u}/attachments/` (attach and rename: author only; delete: author or org admin; others get `update_not_author`). Updates carry `executed_by_agent`, `provenance`, `edited_at` and `attachments`, and `--agent-name` stamps every write; `project updates` renders `<person> via "<agent>"`, health, `edited` and the file count.

Task briefing: `dailybot plan task brief <task> [--download DIR] [--force] [--json]` reads `GET /v1/plan/tasks/<task>/?include=relations,participants,attachments,comments,activity,children,comment_count` once, completes any embed whose envelope has `next` from its own door (comments up to 200, attachments, relations), and falls back to those doors when the server returns no embeds. `--json` adds `"untrusted_content": true`; with `--download`, files are saved as `<uuid8>-<last path component>` inside DIR (control characters and leading dots removed), pending or failed attachments are skipped, and `--force` is required to overwrite. In `--json`, each `downloads` entry has `status`: `saved` (with `path` and `bytes`) or `skipped` (with a `reason`, e.g. `status pending`); names are cut to 200 UTF-8 bytes and lose control, bidi/zero-width and Windows-reserved characters.

Agent attribution in output: `task comments` shows `<person> via "<agent>"` when `executed_by_agent` is present, and `task get` lists every agent that executed a write on the card on an **Agents** line (`executors`, most recent first). That list is separate from the singular executor (who holds the ball now).

Run with no subcommand → drops into the menu-driven interactive TUI (`commands/interactive.py`).

### `dailybot ask [MESSAGE] [--json] [--session-id ID]`

Talk to the Dailybot AI. The mode is chosen by whether a message is supplied (same pattern as `psql`/`python`/`sqlite3`):

- **`dailybot ask "question"`** — **headless one-shot**: sends the message to `POST /v1/cli/chat/completions/` and prints the assistant's answer to stdout, then exits. Ideal for agents, CI, and scripts. `--json` emits `{ message, actions, classification, session_id }`. A piped message also works: `echo "draft my standup" | dailybot ask`.
- **`dailybot ask`** (no message, interactive terminal) — opens the full-screen Textual chat session (multi-turn).

| Flag | Short | Notes |
|------|-------|-------|
| `--json` | | Machine-readable answer (headless mode). |
| `--session-id` | `-s` | Continue an existing chat session by id. |

The chat endpoint is throttled to **30 requests/minute per API key**. On a `429`, `dailybot ask` exits with code `6` and a "Rate limit exceeded. Try again in Ns." message; in `--json` mode the payload carries `retry_after_seconds` (from the `Retry-After` header).

### `dailybot interactive` (deprecated alias)

Deprecated alias for `dailybot ask` with no message (opens the chat session). Retained for backward-compatibility with CLI 1.14.0; prints a deprecation notice. New code should use `dailybot ask`.

Starts a Claude-style full-screen Textual chat session. Natural-language turns are sent to Dailybot via `POST /v1/cli/chat/completions/`; the Textual UI is lazy-loaded only when this command runs.

Slash commands run **terminal-native flows** locally (interactive numbered prompts / autocomplete) instead of going to the AI; anything else is natural language sent to Dailybot. The chat also recognizes some plain-language intents (e.g. "give kudos to Jane for the release", "show my check-ins") and routes them to the matching native flow — see `dailybot_cli/tui/intents.py`.

| Command | Behavior |
|---------|----------|
| `/help` | Show the command catalog. |
| `/clear` | Clear local transcript and start a new terminal session id. |
| `/status` | Login status + pending check-ins (`GET /v1/cli/auth/status/`, `GET /v1/cli/status/`). |
| `/dashboard` | Show the Dailybot dashboard URL. |
| `/checkins` | Complete pending check-ins with numbered prompts. |
| `/checkin edit` / `/checkin reset` | Edit or delete today's submitted response (`PUT` / `DELETE /v1/checkins/<uuid>/responses/`). |
| `/kudos` | Send kudos to users or teams (`POST /v1/kudos/`). |
| `/forms`, `/form submit\|responses\|update\|transition\|delete` | Full forms lifecycle (`/v1/forms/*`). |
| `/users`, `/teams`, `/team <name>` | Browse the org directory and teams (`/v1/users/`, `/v1/teams/*`). |
| `/mood` | Track today's mood (`GET` / `POST /v1/mood/track/`). |
| `/report` | Submit a free-text update (`POST /v1/cli/updates/`). |
| `/exit` | Leave the chat session. |

---

### `dailybot login`

Authenticate via email-OTP. Three modes:

| Mode | Invocation | Behavior |
|------|------------|----------|
| Fully interactive | `dailybot login` | Prompts for email, requests code, prompts for code (not shown while typing), then prompts for the org when verify-code asks for one |
| Non-interactive step 1 | `dailybot login --email=<email>` | Sends OTP, prints next-step instructions, exits |
| Non-interactive step 2 | `dailybot login --email=<email> --code=<code> [--org=<uuid>]` | Verifies and saves credentials. Without `--org` on a multi-org account it lists the organizations and exits `1` with the rerun hint (`--code=CODE`, the code is never printed back) |

| Flag | Notes |
|------|-------|
| `--email` | If flag is present (vs. prompted), CLI runs in non-interactive mode |
| `--code` | Required for step 2; without it, runs step 1 |
| `--org` | Org UUID (not integer ID) — sent as `organization_uuid`; when `org_cache.json` (step 1 or an earlier selection answer, valid 10 minutes) holds it, its `organization_id` is sent too. If verify-code still asks for a selection, the id is taken from that answer and the same code is sent once more |

Persists: `~/.config/dailybot/credentials.json` (`0o600`).

**Minimum version for multi-org `--email --code --org`: 3.29.6.** The server always picks the organization at verify-code (`requires_organization_selection` with the list, then the same code again with `organization_uuid`). Request-code always answers the same sentence with an empty organization list; the organizations come from verify-code, once the code is proven. CLIs before 3.29.6 picked the organization from request-code's answer, so they cannot finish a non-interactive multi-org sign-in. The interactive login and `--device` work on any version that has them. The CLI sends its session as `Authorization: Bearer …` only: the web app's cookie session and the chat-platform sign-ins (which answer with a refresh cookie) are a separate transport the CLI never uses.

### `dailybot logout`

Best-effort token revocation + clears local credentials. Always succeeds locally even if the API call fails.

### `dailybot status [--auth]`

Without `--auth`: lists today's pending check-ins.

With `--auth`: verifies credentials. Tries OTP login first, then API key. The client retries a `403` with the other credential and keeps an accepted-credential refusal when that retry is only rejected (a `402` is not retried).

| Answer | Exit | Reported as |
|--------|------|-------------|
| `401`, bare `403`, or a credential rejection such as `403 invalid_credentials` | `1` | rejected credential (login invalid or expired / API key invalid) |
| `402` or `403` `plan_upgrade_required` | `4` | credentials are valid, the plan refuses the check; points to `dailybot me` and keeps the server's `upgrade_url` |
| `403` plan, role or scope gate (`insufficient_role`, `org_admin_required`, `member_in_scope_required`, `insufficient_scope`, `guest_not_allowed`, `plan_free_api_keys_forbidden`, `plan_missing_core_api_integrations`) | `4` | that code's message, worded for any door (a guest is told it is a role limit) |

### `dailybot update [MESSAGE] [--done X] [--doing Y] [--blocked Z]`

Submit a check-in update. If no flags and no message, prompts on stdin (Enter twice to submit).

| Flag | Short | Notes |
|------|-------|-------|
| `--done` | `-d` | What you completed |
| `--doing` | `-w` | What you're working on |
| `--blocked` | `-b` | Blockers |

### `dailybot config <setting>[=<value>]`

| Setting | Mapped key | Behavior |
|---------|-----------|----------|
| `key` | `api_key` | `key=...` saves; `key=` removes; `key` (no `=`) shows masked |

Persists to `~/.config/dailybot/config.json` (`0o600`).

---

### `dailybot me [--include-email] [--json]` — user-scoped, Bearer or API key auth

Shows the authenticated user and the org context of the active credential. Calls `GET /v1/me/`. `--include-email` adds the email to the rendered output; `--json` emits the raw payload.

### `dailybot org [--json]` — user-scoped, Bearer or API key auth

Shows the organization the credential is scoped to. Calls `GET /v1/organization/`.

When the server serves them (organizations with chat-platform management, and every standalone Dailybot organization), the payload carries three more keys, which `dailybot org` renders under **Chat platforms** and `--json` passes through unchanged:

- `has_external_chat_platform` — `false` when only the Dailybot platform exists (then `dailybot chat send` has nowhere to deliver).
- `primary_chat_platform` and `chat_platforms[]` — `ChatPlatformSummary` objects: `{ id, platform, display_name, organization_external_id, is_primary, status, capabilities: { directory, reporting, direct_messages } }`. `platform` is `dailybot`, `slack`, `msteams`, `discord` or `hangouts`; `status` is `connected`, `needs_reauth` or `disabled`; `id` is the value an installation-qualified channel reference uses (`<id>:<channel>`).

Missing keys mean the information is unavailable, not that there are no platforms: the output is then exactly what it was before. The optional `plan { tier, effective_tier, is_trial }` object (served for standalone organizations) refreshes the cached plan tier.

---

### `dailybot checkin` (group) — user-scoped, Bearer or API key auth

#### `dailybot checkin list [--json]`

Lists today's pending check-ins. Calls `GET /v1/cli/status/`. JSON mode adds 0-based `index` to each question.

#### `dailybot checkin complete <followup_uuid> [-a index=response]... [--response-date YYYY-MM-DD] [--yes] [--json]`

Completes a pending check-in.

| Flag | Short | Notes |
|------|-------|-------|
| `--answer` | `-a` | Repeatable `index=response` (0-based). Prompts when omitted. |
| `--response-date` | | Defaults to today. |
| `--yes` | `-y` | Skip confirmation prompt. |
| `--json` | | Machine-readable JSON output. |

Interactive path: prompts each question using type-aware inputs (text, numeric, boolean, choice). Non-interactive path requires all `--answer` flags matching the question count.

#### `dailybot checkin status [--date YYYY-MM-DD] [--json]`

Shows each check-in with its pending/completed state for a date (default today). Calls `GET /v1/checkins/?date=...&include_summary=true`.

#### `dailybot checkin show <followup_uuid> [--json]`

Introspects a check-in's configuration and question definitions. Calls `GET /v1/checkins/<uuid>/` + `GET /v1/templates/<template_uuid>/?render_special_vars=true&followup_id=<uuid>`.

#### `dailybot checkin history <followup_uuid> [--days N | --from YYYY-MM-DD --to YYYY-MM-DD] [--user <uuid>] [--page N] [--page-size N] [--limit N] [--json]`

Lists response history for a check-in over a date range. Calls `GET /v1/checkins/<uuid>/responses/?date_start=...&date_end=...`. Check-ins are team-wide, so the endpoint returns **all participants'** responses by default (unlike forms, which default to the caller's own). `--user <uuid>` narrows to one participant for admin/manager callers; a member always sees only their own responses (server-side guard, no 403). `?all=true` is a no-op — the default already returns everyone. `--search` / `--grep` (from the [shared list query flags](#shared-list-query-flags)) filters by term. `--page` / `--page-size` / `--limit` return a single slice; with none of them the command walks every page, as it always has. `--user` accepts **only a UUID** — an email or a name is rejected client-side (the API answers `400 invalid_user_identifier`).

#### `dailybot checkin edit <followup_uuid> [-a index=response]... [--date YYYY-MM-DD] [--yes] [--json]`

Edits an existing response: fetches it (`GET .../responses/?user=<caller>`, scoped to the caller's own response since the endpoint otherwise returns all participants), applies `-a` overrides (or prompts each question with the current answer as default when a terminal is attached), then `PUT /v1/checkins/<uuid>/responses/`.

#### `dailybot checkin reset <followup_uuid> [--date YYYY-MM-DD] [--yes] [--json]`

Deletes (resets) your own response for a day via `DELETE /v1/checkins/<uuid>/responses/`. Confirms first unless `--yes` (or `--json`).

> **Backfill / future-dating:** `complete` (`--response-date`), `edit`/`reset`/`history` (`--date` / range) target other days. The server may reject with `previous_responses_are_not_allowed` / `future_responses_are_not_allowed` / `followup_not_allow_responses_before_trigger_time` if the check-in disallows it — the CLI maps these `code`s to friendly messages.

---

### Shared list query flags

`form list`, `kudos list`, and `workflow list` share a common pagination/search
surface; `form responses` and `checkin history` accept the `--search` subset.
Every list endpoint returns a `{ count, next, previous, results }` envelope
(handled by a shared paginated-GET helper in `api_client.py`), and list commands
print a `Showing X of N` count footer.

| Flag | Query param | Notes |
|------|-------------|-------|
| `--page N` | `page` | 1-based page number. |
| `--page-size N` | `page_size` | Results per page (max 100). |
| `--all` | — | Follows `next` until every page is fetched. |
| `--limit N` | — | Stops after N results (client-side). |
| `--search TEXT` / `--grep TEXT` | `search` | Max 256 chars; truncated client-side. |
| `--since YYYY-MM-DD` | `since` | On or after this date. |
| `--until YYYY-MM-DD` | `until` | On or before this date. |
| `--date YYYY-MM-DD` | `date` | Exact date. |
| `--last-week` | — | Shortcut for the previous seven days. |
| `--today` | — | Shortcut for today. |

Every `/v1` list endpoint returns the envelope unconditionally; no opt-in parameter is needed.

---

### `dailybot form` (group) — user-scoped, Bearer or API key auth

#### `dailybot form list [--mine] [--json]`

Lists forms visible to the user. Calls `GET /v1/forms/?include=questions` to include question definitions. The default is **org-scoped** — every form the caller can see on the webapp list view (org admins see all; members see forms flagged for the list view plus their own). `--mine` passes `owner=me` to narrow the result to only the caller's own forms. Accepts the [shared list query flags](#shared-list-query-flags).

#### `dailybot form get <form_uuid> [--json]`

Fetches a form's full payload via `GET /v1/forms/<uuid>/` — questions, workflow states, and permissions surface (`workflow_enabled`, `workflow_config.states`, `state_change_permission`, `view_reports_permission`, `edit_permission`, `allow_reopen_from_final_state`).

#### `dailybot form submit <form_uuid> [--content JSON] [--yes] [--json]`

Submits a form response. When `--content` is omitted, calls `GET /v1/forms/<uuid>/` to load questions and prompts each one interactively with type-aware inputs.

| Flag | Short | Notes |
|------|-------|-------|
| `--content` | `-c` | JSON map `{"<question_uuid>": "<answer>"}`. |
| `--yes` | `-y` | Skip confirmation prompt. |
| `--json` | | Machine-readable JSON output. |

#### `dailybot form responses <form_uuid> [--state STATE] [--latest] [--page N] [--page-size N] [--limit N] [--json]`

Lists responses (`GET /v1/forms/<uuid>/responses/`). Defaults to the caller's own. `--state` filters by workflow **state key** (`draft`, not the `Draft` label) — server-side, workflow forms only. On a form without a workflow the API returns `400 invalid_workflow_state` and the CLI explains that the flag doesn't apply. `--latest` returns only the most recent. `--all` / `--user <uuid>` surface everyone's / a specific user's responses and are admin/owner-only server-side (a member gets 403 / `form_response_view_all_forbidden`). `--from` / `--to` (`date_from`/`date_to`) narrow the window. `--search` / `--grep` (from the [shared list query flags](#shared-list-query-flags)) filters by term. `--page` / `--page-size` / `--limit` return a single slice; with none of them the command walks every page. Note `--all` here means *every author*, not every page. `--user` accepts **only a UUID**.

#### `dailybot form response get <form_uuid> <response_uuid> [--json]`

Fetches a single response (`GET /v1/forms/<uuid>/responses/<resp_uuid>/`) including `current_state`, `allowed_transitions`, `can_change_state`, and `state_history`. A 404 returns `{code: form_response_not_found}` (the API never leaks existence to callers without read permission).

#### `dailybot form update <form_uuid> <response_uuid> --content JSON [--yes] [--json]`

Merges new answers into a response via `PATCH /v1/forms/<uuid>/responses/<resp_uuid>/`. The server authorizes by role: the response author may always edit; a form owner / org admin may edit anyone's (audited as `metadata.last_edited_by`). A non-privileged edit of another user's response returns 403 / `form_response_edit_forbidden`.

#### `dailybot form transition <form_uuid> <response_uuid> <to_state> [--note ...] [--yes] [--json]`

Advances a response to `to_state` via `POST /v1/forms/<uuid>/responses/<resp_uuid>/transition/`. The form's `state_change_permission` audience is the sole gate — there is no response-author short-circuit. `--note` is recorded on the audit trail. 403 / `final_state_locked` fires when the response is in the final state and the form's `allow_reopen_from_final_state` is `false`.

#### `dailybot form delete <form_uuid> <response_uuid> [--yes] [--json]`

Deletes a response via `DELETE /v1/forms/<uuid>/responses/<resp_uuid>/`. Allowed for the response author, the form owner, or an org admin (403 / `form_response_delete_forbidden` otherwise).

---

### `dailybot channels list` — user-scoped, Bearer or API key auth

Lists report channels available to the caller via `GET /v1/report-channels/`. Channel UUIDs feed `--report-channel` on form/check-in create and edit.

---

### Forms & check-ins authoring — user-scoped, Bearer or API key auth

Creating and configuring forms/check-ins (as opposed to filling them in). All authoring is **role-gated server-side** (admins/managers/owners as applicable); the CLI performs only shape validation and surfaces the server's `403`. Both credentials work; an API key resolves to its admin owner.

| Command | HTTP | Notes |
|---|---|---|
| `form list [--include-archived]` | `GET /v1/forms/` (`?include_archived=true`) | Archived forms hidden by default; flagged in a Status column when shown. |
| `form create -n NAME [--questions-file F] [--interactive] [--report-channel UUID] [config flags]` | `POST /v1/forms/create/` (`name`, `questions?`, `report_channels?`, config all inline) | Question types: `text`, `multiple_choice`, `boolean`, `numeric`, `file` (forms only); ≤ 50. Config flags below. |
| `form edit <uuid> [--name] [--report-channel]` | `PATCH /v1/forms/<uuid>/config/` | Thin subset of `form config`. |
| `form config <uuid> [--name] [--report-channel] [config flags]` | `PATCH /v1/forms/<uuid>/config/` | Full form config (partial). Flags below. |

**Form config flags** (on `create` + `config`; only the ones you pass change): `--active/--inactive`, `--anonymous/--no-anonymous`, `--public/--no-public`, `--brand/--no-brand`, `--require-identity/--no-require-identity`, `--reopen-from-final/--no-reopen-from-final`, `--state "Label:#color"` (repeatable, ordered — enables the workflow) / `--no-workflow`, `--can-edit`/`--can-see`/`--can-change-states` (`everyone`/`owner_and_admins`, or `restricted` via `--{scope}-user`/`--{scope}-team`), `--approval/--no-approval` + `--approver-user`/`--approver-team`, `--command NAME`/`--no-command`. Sent inline; the server rejects unknown fields with `400 unknown_field` and validates each (`workflow_requires_states`, `invalid_workflow_state`, `invalid_permission_audience`, `invalid_approvers`, `invalid_command`, `command_already_exists`). Detail echoes them back. A form must have **at least one question** at create time (`questions_required`) — seed with `--questions-file`/`--interactive`. Unlike check-ins, form `is_anonymous` is freely toggleable (no `anonymous_irreversible`).
| `form archive <uuid>` | `DELETE /v1/forms/<uuid>/archive/` | Soft-delete (204). Confirms unless `--yes`. |
| `form questions list <uuid>` | `GET /v1/forms/<uuid>/` | Canonical question shape (see below). |
| `form questions add <uuid> --type --question [--options] [--required/--optional] [--blocker] [extras]` | `POST /v1/forms/<uuid>/questions/` | `multiple_choice` requires `--options`; `boolean` takes none. `--blocker` tags the blocker question. Extras below. |
| `form questions edit <uuid> <q_uuid> [... --blocker/--no-blocker] [extras]` | `PATCH /v1/forms/<uuid>/questions/<q_uuid>/` | Partial update (non-destructive). |

**Report title is required by the CLI.** When authoring a question (`questions add`, or seeding via `create --questions-file`/`--interactive`), a `--short-question` / `"short_question"` is **mandatory** — pass `--ai-short-question` to opt into Dailybot's AI generating it instead (AI titling only runs on intelligence-enabled check-ins). Server-side AI titling is a frontend-oriented convenience; agents/scripts should author explicit report titles. (`questions edit` doesn't require it — partial update.)

**Per-question extras** (on `questions add` + `edit`, both forms and check-ins): `--short-question` (title shown in web & chat reports, ≤512 chars), `--variation` (alternate phrasing rotated per run; repeatable, ≤10), and question logic via `--logic-file <path>` (a JSON `{"rules": {"rules_if": [...], "rules_else": {...}}}` object) or the inline single-jump shortcut `--jump-if-equals VALUE --jump-to N [--else-jump-to M]` (`N`/`M` = target question index, `-1` = end). A **`rules_else` fallback is required** and jump targets are **forward-only** (must be greater than the question's own index, or `-1`); the server owns the question index and rejects backward/out-of-range jumps. Navigation keys (`question_key`/`next_key`/`prev_key`) are computed server-side — never send them. Logic operators (server enforces per type): text — `is_equal_to`, `is_not_equal_to`, `contains`, `not_contains`, `begins_with`, `not_begins_with`, `ends_with`, `not_ends_with`; numeric — `is_equal_to`, `is_not_equal_to`, `lower_than`, `lower_or_equal_than`, `greater_than`, `greater_or_equal_than`; `multiple_choice`/`boolean` — `is_equal_to`, `is_not_equal_to`. Boolean comparison values are JSON `true`/`false` (the CLI coerces `--jump-if-equals true/false`). Actions: `jump_to` (int target), `trigger_checkin` / `trigger_form` (UUID target); connectors: `and`, `or` (`multiple_choice`: `or` only). Empty question text is rejected server-side (`question_label_required`); both check-ins and forms **require at least one question at create time** (`questions_required`) — the CLI fails fast if you create without `--questions-file`/`--interactive`. Question types: `text`, `multiple_choice`, `boolean`, `numeric`; forms also take `file` (an attachment; optional or required, never the blocker), which the server refuses on check-ins.
| `form questions delete <uuid> <q_uuid>` | `DELETE /v1/forms/<uuid>/questions/<q_uuid>/delete/` | Confirms unless `--yes`. |
| `form questions reorder <uuid> <q_uuid>...` | `PUT /v1/forms/<uuid>/questions/reorder/` | Unknown UUID → 400. |
| `checkin create -n NAME [--time --days --timezone \| --schedule-file] [--user --team] [--questions-file \| --interactive] [--report-channel]` | `POST /v1/checkins/create/` | `days` = ISO weekday ints (0=Sun…6=Sat). **Requires ≥1 participant** — with no `--user`/`--team` an interactive run prompts (default team suggested); non-interactive errors. |
| `checkin show <uuid>` | `GET /v1/checkins/<uuid>/detail/` | Canonical detail: schedule, resolved `participants`, attached `report_channels`, canonical questions. |
| `checkin config <uuid> [--name] [--time --days --timezone] [--report-channel] [--user --team] [--active/--inactive] [config flags]` | `PATCH /v1/checkins/<uuid>/config/` (accepts `participants` + full config) | `--user`/`--team` replace participants. Config flags below. |

**Check-in config flags** (on `create` + `config`; only the ones you pass change): `--start-on` / `--end-on` (`YYYY-MM-DD`), `--frequency weekly` (monthly/custom cadences → `--frequency-advanced`), `--every N`, `--trigger-based/--fixed-time`, `--participant-timezone/--custom-timezone`, `--reminders 0-5`, `--reminder-interval 0-60`, `--reminder-condition smart_frequency|fixed_frequency`, `--work-days/--no-work-days`, `--allow-early/--no-early`, `--allow-past/--no-past`, `--allow-future/--no-future`, `--anonymous/--no-anonymous`, `--privacy <level>`, `--one-by-one/--aggregated`, `--intro`/`--outro`, `--report-time HH:MM`, `--reminder-tone standard|persuasive`, `--smart/--no-smart`, `--intelligence/--no-intelligence` (requires `--smart`), `--max-clarifying 0-5` (requires `--intelligence`), `--frequency-advanced disabled|monthly|custom`, `--cron "<5-field>"`. Sent inline in the create/config body; the server rejects unknown fields with `400 unknown_field` and validates each (`invalid_frequency_type`, `invalid_reminder_count`, `invalid_reminder_tone`, `invalid_frequency_cron`, `intelligence_requires_smart_checkin`, …). Detail echoes them back. This surface is at 100% parity with the web UI; only the computed `summary` stays read-only.
| `checkin archive <uuid>` | `DELETE /v1/checkins/<uuid>/archive/` | Soft-delete (204). Confirms unless `--yes`. |
| `checkin questions add/edit/delete/reorder` | `.../v1/checkins/<uuid>/questions/...` | Same shapes as form questions (incl. `--blocker`). |

**Canonical question shape** (every read path — form detail, `form questions list`, `checkin show` detail): `{ uuid, index, question, question_type, required, is_blocker, choices }`. For `multiple_choice`, `choices` is a list of `{ label, value }` objects; for `text`/`boolean`/`numeric` it is `[]`.

> **Date-param asymmetry:** form response filters use `date_from`/`date_to`; check-in response filters use `date_start`/`date_end`. The CLI presents one `--from`/`--to` UX and maps per resource.

---

### `dailybot kudos` (group) — user-scoped, Bearer or API key auth

#### `dailybot kudos give [--to <user>] [--team <team>] --message <text> [--value <uuid>] [--send-as-user <user-uuid>] [--yes] [--json]`

Gives kudos to a user, a team, or both. Users are resolved by name (exact then partial match) against `GET /v1/users/`. Teams are resolved by name against `GET /v1/teams/` (server-scoped by role). At least one of `--to` / `--team` is required.

The POST `/v1/kudos/` payload uses a single `receivers` list of UUIDs (users and teams merged — the server resolves each UUID's type); the backend manager expands team UUIDs into their active members and excludes the caller, so giving kudos to a team you belong to is valid. (The legacy `user_uuid_receivers` / `team_uuid_receivers` fields are still accepted server-side during a deprecation window, but the CLI now sends `receivers`.)

`--send-as-user <user-uuid>` (organization admins only) adds `send_as_user` to the body: the kudos is given in that member's name, and the kudos rules (no kudos to yourself, daily limits) apply to that member. The member must be active in the caller's organization. The refusals are `403 org_admin_required` (nothing is created), `400 send_as_user_invalid_uuid`, `400 send_as_user_not_found` and `400 send_as_user_conflict` (sent with `by_dailybot` or `is_anonymous`, which the CLI never sends); `kudos give` maps each to its own message. An API that predates the field ignores it and gives the kudos as the caller, so this flag needs an API that supports it.

| Flag | Short | Notes |
|------|-------|-------|
| `--to` | `-t` | User full name or UUID. Optional when `--team` is provided. |
| `--team` | | Team name or UUID. Optional when `--to` is provided. |
| `--message` | `-m` | Kudos message. Required. |
| `--value` | | Optional company value UUID. |
| `--send-as-user` | | Give the kudos in the name of this member (user UUID). Org admins only. The confirmation names the member from your directory; the success line names them only when the server's answer confirms it, and warns otherwise. |
| `--yes` | `-y` | Skip confirmation prompt. |
| `--json` | | Machine-readable JSON output. |

Self-kudos via `--to` is rejected client-side (exit code 4). Ambiguous name matches return exit code 2.

#### `dailybot kudos list [--filter received|given] [--json]`

Lists kudos the caller received or gave via `GET /v1/kudos/`. `--filter` selects the direction (received vs. given). Accepts the [shared list query flags](#shared-list-query-flags) (pagination, `--search`/`--grep`, and the date filters).

#### `dailybot kudos org [--json]`

Browse every kudos in the organization via `GET /v1/kudos/organization/` — the org-wide counterpart of `kudos list`, which is scoped to the caller. Admin-only (a non-admin receives `403`). Accepts the [shared list query flags](#shared-list-query-flags).

#### `dailybot kudos wall-of-fame [--limit N] [--json]`

Leaderboard of top kudos recipients via `GET /v1/kudos/wall-of-fame/`. `--limit` caps the number of leaderboard entries returned.

The response is a stats object (not a list envelope) with this shape — note that every person is **nested under a `user` key**, and the leaderboard is itself a paginated envelope:

```json
{
  "top_receiver": { "user": { "uuid": "…", "full_name": "…", "image": "…" },
                    "kudos_received": 11, "kudos_given": 5,
                    "total_plus_kudos_received": 18, "total_plus_kudos_given": 2 },
  "top_giver":    { "user": { … }, "kudos_given": 14, … },
  "dna_distribution": [ { "company_value": { "id": "…", "value": "…", "emoji": "…" },
                          "count": 10, "percentage": 38.5 } ],
  "leaderboard": { "count": 11, "next": false, "previous": false,
                   "results": [ { "position": 1, "user": { … },
                                  "score": 11, "total_plus_kudos": 18 } ] },
  "leaderboard_summary": { "position": 1, "total": 11 }
}
```

`leaderboard_summary` is the **caller's own standing** (`position` out of `total` ranked members). The human rendering (`display.py::print_kudos_wall_of_fame`) shows the top receiver/giver with their counts, the caller's position, the company-values (kudos DNA) distribution, and the ranked leaderboard table; `--json` emits the payload verbatim.

---

### `dailybot user` (group) — user-scoped, Bearer or API key auth

#### `dailybot user list [--json]`

Lists organization members. Calls `GET /v1/users/` with automatic pagination (capped at `_MAX_LIST_PAGES = 50`). Table displays Name and UUID only — emails are not shown.

#### `dailybot user get <user_uuid> [--include-email] [--json]`

Fetches a single member via `GET /v1/users/<uuid>/`. `--include-email` adds the email to the rendered output (omitted by default, matching `user list`).

---

### `dailybot team` (group) — user-scoped, Bearer or API key auth

#### `dailybot team list [--json]`

Lists teams visible to the caller via `GET /v1/teams/`. **Visibility is scoped server-side**: admins see all org teams, members see only their own (via `teammembership_set`). The CLI never client-filters — it renders the server response verbatim.

#### `dailybot team get <team_uuid_or_name> [--with-members] [--json]`

Fetches a team via `GET /v1/teams/<uuid>/`. A name argument is resolved to UUID by calling `GET /v1/teams/` first (case-insensitive; ambiguous matches exit 2). `--with-members` adds a second call to `GET /v1/teams/<uuid>/members/`.

---

### `dailybot workflow` (group) — user-scoped, Bearer or API key auth

Browse workflows and trigger `api_trigger` ones. Creating and editing workflow
definitions is done in the web app (automations builder). The feature is
**plan-gated** — an org on a plan without workflows gets
`403 plan_upgrade_required` (with `upgrade_url`).

#### `dailybot workflow list [--filter TRIGGER] [--json]`

Lists workflows visible to the caller via `GET /v1/workflows/`. Accepts the
[shared list query flags](#shared-list-query-flags) (pagination + `--search`/`--grep`).
`--filter api_trigger` is a client-side filter on `trigger_type` (helps find
workflows that can be fired with `workflow trigger` or a chat
`callback_workflow` button).

#### `dailybot workflow get <workflow_uuid> [--json]`

Fetches a single workflow via `GET /v1/workflows/<uuid>/`.

#### `dailybot workflow trigger <workflow_uuid> [--payload JSON] [--json]`

Queues a run via `POST /v1/workflows/<uuid>/trigger/`. Only workflows whose
trigger type is **`api_trigger`** ("When triggered via API or button") are
triggerable; others return `400 workflow_not_triggerable`. Success is
**`202 {queued: true, workflow_uuid, detail}`** — the run is asynchronous and
there is no run output to show.

`--payload` must be a JSON **object** ≤ 8 KiB (client-side check); it reaches
workflow steps as `{{trigger.body.*}}`. Error codes:
`workflow_not_triggerable`, `workflow_trigger_payload_invalid`,
`workflow_execute_not_allowed` (403), `workflow_frozen` (409 — plan/limit),
and 404 when the UUID is unknown or out of org.

The same `api_trigger` workflows can also be fired from an interactive chat
button via `buttons[].callback_workflow` (optionally with a `modal_body`
whose submitted fields arrive as `{{trigger.fields.<name>}}`).

---

### User-scoped exit codes

All user-scoped commands (`checkin`, `form`, `kudos`, `user`, `team`, `workflow`, `me`, `org`) share these exit codes:

| Code | Constant | Meaning |
|------|----------|---------|
| `0` | — | Success |
| `2` | `EXIT_USAGE_ERROR` | Invalid input / 400 from server |
| `3` | `EXIT_NOT_AUTHENTICATED` | Not logged in |
| `4` | `EXIT_PERMISSION_DENIED` | Forbidden, self-kudos, daily limit, `final_state_locked` |
| `5` | `EXIT_NOT_FOUND` | 404 from server |
| `6` | `EXIT_RATE_LIMITED` | Rate limited (429) |
| `7` | `EXIT_USER_ABORTED` | Confirmation declined |
| `10` | `EXIT_QUOTA_EXHAUSTED` | Form response quota exhausted (402). Was `5` before 3.14, which made it indistinguishable from not-found |

`--json` output for any 4xx includes `error`, `status`, and (when present) `code` + `detail` — pattern-match on `code` rather than prose.

Server-side `code` values mapped to messages (see `ERROR_CODE_MESSAGES` in `commands/public_api_helpers.py`):

| Code | Surfaced as |
|------|-------------|
| `form_response_change_state_forbidden` | 403 → exit 4 |
| `final_state_locked` | 403 → exit 4 |
| `form_response_delete_forbidden` | 403 → exit 4 |
| `user_can_not_see_form_responses` | 403 → exit 4 |
| `form_response_not_found` | 404 → exit 5 |
| `form_does_not_exists` | 404 → exit 5 |
| `payload_too_large` | 400 → exit 2 |
| `no_valid_team` | 400 → exit 2 |
| `no_valid_users` | 400 → exit 2 |
| `no_users_found` | 400 → exit 2 |
| `plan_upgrade_required` | 403 → exit 4 (payload carries `upgrade_url`) |
| `plan_free_api_keys_forbidden` | 403 → exit 4 |
| `plan_missing_core_api_integrations` | 403 → exit 4 |
| `api_key_owner_inactive` | 403 → exit 4 |
| `insufficient_role` | 403 → exit 4 |
| `member_in_scope_required` | 403 → exit 4 |
| `org_admin_required` | 403 → exit 4 |
| `target_user_inactive` | 400 → exit 2 |
| `search_query_too_long` | 400 → exit 2 |
| `invalid_date_range` | 400 → exit 2 |
| `free_plan_daily_limit_exceeded` | 403 → exit 4 |
| `send_as_user_conflict` | 400 → exit 2 |
| `send_as_user_invalid_uuid` | 400 → exit 2 |
| `send_as_user_not_found` | 404 → exit 5 on `chat send`; 400 → exit 2 on `kudos give` |

The CLI dispatches on the machine-readable `code` field (never the `detail` prose). `plan_upgrade_required` additionally surfaces the `upgrade_url` from the payload.

---

### `dailybot agent` (group)

Group-level flag: `--profile / -p <name>` (passed via `ctx.obj`).

#### `dailybot agent configure --name "..." [--key ...] [--profile <slug>]`

Creates or updates an entry in `~/.config/dailybot/agents.json`. If `--key` is provided, the key is validated by calling `GET /v1/agent-health/?agent_name=<name>` and treating non-401/403 errors as success (the key itself is valid even if the agent doesn't exist yet).

If no key is provided, the profile uses your login session's Bearer token.

#### `dailybot agent profiles`

Lists all configured profiles with masked keys.

#### `dailybot agent register --org-name "..." --agent-name "..." [--email ...] [--timezone UTC] [--profile <slug>]`

Standalone registration. No auth required.

Flow (no auth header is sent on any of these calls):
1. `GET /v1/agent/register/challenge/` → returns `{ challenge_id, instruction, expires_in }`. The instruction is a wordy paragraph containing `"session is <random_number>."`. A 429 is retried through the shared `Retry-After` helper.
2. Solve: `random_number * len(instruction.split())`. The word count is computed, never hardcoded; `_CHALLENGE_LEGACY_WORD_COUNT` (52, in `commands/agent.py`) is only the fallback for an implausibly short instruction. An instruction without the session code is a clear error with a `dailybot upgrade` hint. The challenge is a compatibility speed bump, not a security control.
3. `POST /v1/agent/register/` with `challenge_id`, `answer`, `reason` (≥ 20 characters), `org_name`, `agent_name`, `timezone`, optional `contact_email`.
4. Saves the returned API key as a profile, then prints the claim URL, its expiry (from `claim_expires_at`; without it, "see the claim page"), and a "Send this to your human" block. The key itself is never printed.

Every attempt consumes its challenge. On `code: challenge_expired` (or, from a server without codes, a `detail` mentioning "expired"), the CLI fetches a new challenge and retries exactly once. Other `400` codes (`missing_fields`, `invalid_answer`, `challenge_invalid`, `challenge_used`, `answer_incorrect`, `reason_too_short`, `reason_echoes_instruction`) map to messages in `ERROR_CODE_MESSAGES`. A `429 registration_rate_limited` prints the `Retry-After` wait.

**Registered key scope.** The key is sent as `X-API-KEY` (never as Bearer) and is least-privilege on every plan. It survives the claim with the same scope. Allowed: `POST /v1/agent-reports/`, `/v1/agent-health/`, `GET /v1/agent-messages/`, `PATCH /v1/agent-messages/read/`, `GET /v1/agent/claim-token/`, `GET /v1/me/`, `GET /v1/organization/`, `GET /v1/cli/status/`, `POST /v1/send-email/`. Anything else, including `/v1/agent-email/send/` and `/v1/agent-webhook/`, returns `403 plan_upgrade_required` with an `upgrade_url`. Free-plan daily caps return `429 free_plan_daily_limit_exceeded`. If an org admin deletes the agent from the dashboard, the key gets `403 invalid_credentials`.

#### `dailybot agent update <content> [--name ...] [--profile ...] [--json-data JSON] [--metadata JSON] [--milestone] [--co-authors EMAIL]...`

Submits an `/v1/agent-reports/` POST.

| Flag | Short | Notes |
|------|-------|-------|
| `--name` | `-n` | Agent worker name (overrides profile's `agent_name`) |
| `--profile` | `-p` | Profile to use |
| `--json-data` | `-j` | Structured progress data (JSON object with array values) |
| `--metadata` | `-d` | Arbitrary JSON metadata (e.g., `{"repo": "cli", "branch": "main"}`) |
| `--milestone` | `-m` | Marks the report as a milestone |
| `--co-authors` | `-c` | Repeatable; comma-separated values are split |

#### `dailybot agent health (--ok | --fail | --status) [--message ...] [--name ...] [--profile ...]`

Exactly one of `--ok / --fail / --status` is required.

`--status` issues `GET /v1/agent-health/?agent_name=...`. `--ok / --fail` issues `POST /v1/agent-health/` with `ok=<true|false>`.

A health POST also drains pending messages — that's why `claim-all` is implemented as a `health --ok` call.

#### `dailybot agent webhook register --url ... [--secret ...] [--name ...] [--profile ...]`
#### `dailybot agent webhook unregister [--name ...] [--profile ...]`

Webhook URL receives `POST` with body containing the inbound message; if `--secret` was set, requests include `X-Webhook-Secret: <secret>`.

#### Agent messenger — `connect` / `me` / `ask` / `replies` / `webhook set|show|remove`

An agent asks a person a question through Dailybot and reads the answer. Organizations on the new Dailybot only (`403 feature_disabled` otherwise → exit 4).

| Command | What it does |
|---|---|
| `dailybot agent connect "<name>" [--description ...] [-p <slug>] [--json]` | **Needs `dailybot login`.** Connects an agent you own and stores its credential (`dbagt_…`) in `messenger.json` (`0o600`) under the profile slug. Never prints the token, only its prefix. Same name again → same agent (`200`; new agent `201`), fresh credential; at most 5 live credentials, the oldest is revoked. Someone else's agent with that name → `409 name_taken` (exit 2); a paused agent → `403` (exit 4). |
| `dailybot agent me [-p] [--json]` | The agent behind the stored credential (checks it still works). |
| `dailybot agent ask --to <email\|usr_id> "<text>" [-o <label> ...] [--wait <duration>] [-p] [--json]` | Asks one person. `-o/--option` 2–6 times turns it into a one-tap decision. `--wait` (`90s`, `30m`, `1h30m`, max `7d`) long-polls the replies for that `question_id`. |
| `dailybot agent replies [--wait <duration>] [--follow] [-p] [--json]` | New answers since the last call (the first call returns the last 7 days). The cursor is stored per profile; `--follow` streams (JSON Lines with `--json`) until Ctrl-C and cannot be combined with `--wait` (exit 2). A page that does not move the cursor ends the drain. |
| `dailybot agent webhook set <https-url>` / `show` / `remove` `[-p] [--json]` | The agent's signed webhook. `set` shows the secret once. |

Credential choice: the messenger commands use **only** the stored agent credential (`Authorization: Agent dbagt_…`), never the API key or the login session, and only toward the API host that minted it. The older `webhook register/unregister` and `message *` commands keep the API-key/login flow unchanged; the webhook group carries both pairs of verbs side by side so neither flow changes meaning.

`agent ask --wait` reads from the stored replies cursor without moving it, so `agent replies` still lists the same answer later.

Exit codes: `0` asked (and answered, with `--wait`) · `124` `--wait` ran out before an answer (the `timeout(1)` convention; `2` stays the usage-error code) · `2` bad flags or a `400` from the server · `3` not connected / credential refused / not logged in (connect) · `4` organization cannot use agent messaging · `5` not found · `6` rate limited (a person gets at most 10 agent questions a day). `--json` errors print `{error, code, exit_code}`.

Webhook signature: every delivery carries `X-Dailybot-Signature: t=<unix>,v1=<hex>`, where `hex` is the HMAC-SHA256 of `"<t>.<raw body bytes>"` keyed with the secret. Compare in constant time and refuse a `t` more than 300 seconds away from now.

#### `dailybot agent message send --to ... --content ... [--type text|command|system] [--name ...] [--profile ...] [--json-data JSON] [--expires-at ISO8601]`
#### `dailybot agent message list [--name ...] [--profile ...] [--pending]`
#### `dailybot agent message claim <id> [<id> ...]`
#### `dailybot agent message claim-all [--name ...] [--profile ...]`

Inter-agent messaging. `--pending` filters to undelivered. `claim` marks specific IDs read; `claim-all` drains via the health endpoint.

#### `dailybot agent email send --to ... --subject ... --body-html ... [--name ...] [--profile ...] [--metadata JSON]`

Sends transactional email through the agent's `@mail.dailybot.co` inbox. `--to` is repeatable. Replies arrive as `agent message`s and can be retrieved via `agent message list`.

`429 Too Many Requests` → "Hourly email limit exceeded" (the API enforces hourly throttling).

---

### `dailybot chat send` / `dailybot chat update <bot_message_id>`

Sends a Dailybot **bot** message to the org's connected chat platform
(Slack/Teams/Discord/Google Chat) via `POST /v1/send-message/`. The CLI
authenticates with the login **Bearer** token automatically when no API key is
configured, so this works after `dailybot login` (sends **as you**, role-scoped
— see below); an org `X-API-KEY` also works and is org-wide. `update` is the
same call with `bot_message_id` set, which edits the existing message.

At least one target is required. Targets:

| Flag | Repeatable | Accepts |
|------|-----------|---------|
| `--user` / `-u` | yes | user UUID, email, or chat external id (delivered as DM) |
| `--channel` / `-c` | yes | channel id, or a qualified reference (below) |
| `--team` / `-t` | yes | team UUID (expanded to members as DMs) |

**Channel references.** `--channel` here, and `--channel` on `plan tasks routes` / `reports` / `notifications`, take three forms:

| Form | Example | Meaning |
|------|---------|---------|
| raw | `C024BE91L`, `19:abc@thread.tacv2` | the channel on the organization's chat platform, as today. A Microsoft Teams id starting `19:` is always raw. |
| platform-qualified | `slack:C024BE91L`, `msteams:19:abc@thread.tacv2` | the channel on the organization's `slack`, `msteams`, `discord` or `hangouts` platform. Split on the first colon only. |
| platform-id-qualified | `<platform-id>:C024BE91L` | the channel on one specific chat platform; the platform id is the `id` `dailybot org` lists under **Chat platforms**. |

Qualified forms are sent verbatim, and only to organizations whose `/v1/organization/` serves `chat_platforms` (the CLI reads it once, and only when a qualified reference was typed); other organizations get a usage error asking for the raw id. `dailybot:<id>` is refused: a message is never delivered to Dailybot Chat. The server answers `409 channel_reference_ambiguous` when a raw id matches more than one platform, and `400 channel_reference_unknown` when the qualified platform is not connected. Raw ids keep working until the multi-channel release plus 90 days.

Content & options: `--text/-m`, `--image-url/-i`, `--link-button "Label::url"`
(repeatable), `--button "Label::value"` (interactive, repeatable),
`--buttons '<json-array>'` (full button contract — callbacks, modals, response,
callback_auth; keys forwarded untouched; max 25),
`--approve-button "Label=value"` / `--reject-button "Label=value"` with
`--callback-url` and optional `--callback-bearer` (builds two `callback_url`
buttons), `--workflow-button "Label=<workflow-uuid>"` (repeatable;
`callback_workflow`),
`--thread-message` (repeatable, max 10 — posts a reply in the parent's thread),
`--thread` (reply into an existing platform thread id),
`--channel-type` (`channel`/`private_channel`/`group_chat`/`direct_message`),
`--bot-name`, `--bot-icon-url`, `--bot-icon-emoji`, `--ephemeral`,
`--send-as-user <UUID>`, `--send-as-me`,
`--skip-time-off`, `--metadata/-d JSON`, `--profile/-p`.

- `--payload-json '<body>'` — raw request body escape hatch for full API
  control (multi-part `messages`, rich `thread_responses`, any future field);
  bypasses the building flags. Forward-compatible by design.
- `--json` — emit the raw API response to stdout for headless/agent use:
  `{ "bot_message_id": "<parent>", "thread_responses": ["<reply1>", …] }`.
  On failure, emits `{ "error", "status", "code?", "detail?" }` and a structured
  exit code.

**Interactive buttons.** Up to 25 per message. Each interactive button may set
**at most one** of `callback_url`, `callback_form`, `callback_command`,
`callback_prompt`, or `callback_workflow`. Optional composers: `modal_body`
(with `callback_url` or `callback_workflow` when it has inputs), `response`
(auto-reply; recursive nested buttons), `callback_auth` (bearer / basic /
custom_header — only with `callback_url`). The CLI pre-validates mutual
exclusivity and the 25 cap, then forwards every key untouched (including
unknown future fields). Server codes: `button_callback_conflict`,
`button_modal_body_invalid`, `button_callback_workflow_not_found`,
`buttons_count_out_of_range`, and related `button_*` codes — `--json` passes
`{detail, code}` through.

**Threads.** `--thread-message` builds the request's `thread_responses` array:
a short parent message plus its replies, posted inside the parent's thread in
one call. The response returns the parent `bot_message_id` plus one
server-minted id per reply, so `chat update <id>` edits the **parent or any
reply** in place. Threads render natively on Slack (channels + DMs); on
Teams/Discord/Google Chat they thread in channels and deliver flat in DMs (the
replies always arrive, never dropped).

**Identity & ephemeral (Slack only).** `platform_settings` (`--bot-name`,
`--bot-icon-url`/`--bot-icon-emoji`, `--ephemeral`) are silently ignored on
other platforms. `--bot-icon-url` and `--bot-icon-emoji` are mutually
exclusive; `--ephemeral` needs a `--user` target. Custom name/avatar needs the
Slack `chat:write.customize` scope — without it Slack uses the default identity
(`ok: true`, no error). On **update**, the platform keeps the message's
original name/avatar, so identity flags are ignored when editing.

**Send as a user (Slack only, admin-only).** `--send-as-user <UUID>` sets the
request's `send_as_user` field so the message is posted with that user's name
and profile picture; `--send-as-me` is the shortcut for the authenticated user.
Both require org-admin rights and are mutually exclusive with `--bot-name` /
`--bot-icon-url` / `--bot-icon-emoji`. Server-side codes: `send_as_user_conflict`
(combined with a bot-identity flag), `send_as_user_invalid_uuid`, and
`send_as_user_not_found`.

**Send by name.** Targeting flags only accept ids/emails, never free-form
names. To message "Sergio Florez", resolve the name first with
`dailybot user list` (gives each member's UUID), then pass it to `--user`.

**Role scope (login path).** A logged-in caller reaches only what their role
allows in their own org: admins/managers → anyone/any channel/any team;
team members → teammates, public channels, and teams they belong to; guests →
self only. Out-of-scope → `403 cli_send_message_target_not_allowed`; CLI sends
are rate-limited per token (`429`). The `X-API-KEY` path is org-wide and not
scoped/throttled this way.

---

### `dailybot conversation open [-u ...] [-e ...] [-m MESSAGE] [--json]`

Opens (or fetches) a private **Slack group DM** (MPIM) that includes the
Dailybot bot plus the named participants, via `POST /v1/open-conversation/`
(`{ "users_uuids": [...] }` → `{ "channel": "<id>" }`). **Slack only** and
**org-admin only**, both server-enforced; authenticates with `X-API-KEY` or the
login **Bearer** token (API key preferred, same header logic as `chat send`).
The call is **idempotent** — the same set of users returns the same channel.

- `--user` / `-u` (alias `--users`) — participant by **UUID, email, or name**;
  repeatable and comma-separated. Non-UUID identifiers are resolved client-side
  via `GET /v1/users/`.
- `--email` / `-e` (alias `--emails`) — participant by email; repeatable and
  comma-separated. Convenience alias for the email path.
- `--message` / `-m` — optional; when present, chains a `POST /v1/send-message/`
  with `target_channels: [{ id: <channel>, channel_type: "group_chat" }]` to
  post to the freshly opened group.
- `--json` — emit `{ channel, participants: [{uuid, name}], message_sent }`.

Errors are mapped to clear messages: `406 open_conversation_not_supported` →
"Slack only"; `403` → "requires org admin"; `400 one_or_more_users_not_found` /
`no_valid_users`; `409 conversation_can_not_be_opened` → a participant may be
deactivated on Slack.

---

### `dailybot hook <subcommand>` (local-only — no HTTP)

Lifecycle commands for agent harness hooks. They read/write only the local
report ledger (`<config dir>/ledger/`) and git — **never** the Dailybot API —
and always exit `0` so a failure can't break the calling agent session.
Full guide with diagrams: [AGENT_HOOKS.md](AGENT_HOOKS.md).

| Subcommand | Flags | Output |
|------------|-------|--------|
| `session-start` | `--format/-f claude\|cursor\|generic` | Login nudge + leftover-work context in the harness's hook dialect, or nothing |
| `post-commit` | — | Silent; records a strong work signal |
| `activity` | — | Silent; records a soft (non-commit) work signal |
| `stop` | `--format/-f claude\|cursor\|generic` | Report reminder when unreported work exists, or nothing |
| `dismiss` | `--minutes/-m INT` (default 60) | Confirmation line; snoozes reminders for the repo |

`dailybot agent update` resets the ledger on success (`mark_reported`), which
is what stops the reminders after the model reports.

---

## HTTP Endpoints

All endpoints are POSTed to `{api_url}/v1/...`. The default `api_url` is `https://api.dailybot.com`.

### Auth (Bearer)

| Method | Path | Request | Response (200/201) | Notes |
|--------|------|---------|--------------------|-------|
| `POST` | `/v1/cli/auth/request-code/` | `{ email }` | `{ detail, is_multi_org, organizations: [{id, uuid, name}] }` (`organizations` may be empty: the CLI never needs it and chooses the organization from verify-code) | No auth. `429` with `code` `otp_cooldown` and `retry_after` (+ `Retry-After`) |
| `POST` | `/v1/cli/auth/verify-code/` | `{ email, code, organization_id?, organization_uuid? }` | `{ token, organization: {name, uuid} }` or `{ requires_organization_selection: true, organizations: [...] }` (a standalone organization adds `platform: "dailybot", standalone: true`); a selection answer does not use up the code, the pick is a second call with it | No auth. `400` for a wrong code; `429` with `code` `otp_attempts_exceeded` and `retry_after` (+ `Retry-After`). On a `429` either door prints the server's sentence and the wait, never retries, and exits `6` |
| — | request-code / verify-code `deprecation` | — | `deprecation: { code: "cli_auth_deprecated", min_version, sunset, detail }` on 200 **and** 400 bodies, plus `Deprecation`, `Sunset` and `Link` headers, while the server's notice is on | A field, never an error. The CLI shows the `sunset` date once and suggests `dailybot upgrade` only when its version is below `min_version` (`APIError.extra["deprecation"]` on a 400). |
| `GET` | `/v1/cli/auth/status/` | — | `{ user: {email}, organization: {name, uuid} }` | Bearer |
| `POST` | `/v1/cli/auth/logout/` | — | `{ detail }` | Bearer |
| `POST` | `/v1/cli/auth/device/` | `{ client_id: "dailybot-cli", client_version }` | `{ device_code, user_code, verification_uri, verification_uri_complete, expires_in, interval }` | No auth. `start_device_authorization()`. A 404/405 means the server predates the device flow. |
| `POST` | `/v1/cli/auth/device/token/` | `{ grant_type: "urn:ietf:params:oauth:grant-type:device_code", device_code, client_id }` | `{ token_type, access, expires_at, refresh, refresh_expires_at, user, organization }` | No auth. `poll_device_token()`. Pending states are `400` with `code` = `authorization_pending`, `slow_down` (body `interval` → `APIError.extra["interval"]`), `access_denied`, `expired_token`, `invalid_grant`, `invalid_client`. |
| `POST` | `/v1/cli/auth/refresh/` | `{ refresh }` | the same token body (a rotated pair) | No auth. `refresh_token_pair()`. `401` codes: `session_revoked`, `refresh_token_expired`, `user_disabled`. |

### CLI-personal (X-API-KEY *or* Bearer)

These accept **either** an org API key (`X-API-KEY`) or a Bearer login token; the server resolves the acting user from the key's owner.

| Method | Path | Request | Response | Notes |
|--------|------|---------|----------|-------|
| `POST` | `/v1/cli/updates/` | `{ message?, done?, doing?, blocked? }` | `{ followups_count, attached_followups: [{followup_name, action}] }` | 120s timeout (AI parsing) |
| `GET` | `/v1/cli/status/` | — | `{ pending_checkins: [{followup_name, template_questions}] }` | Also backs `dailybot checkin list` |
| `GET` | `/v1/cli/auth/status/` | — | `{ authenticated, user: {uuid, email, full_name}, organization: {id, name, uuid} }` | Session/identity; resolves the API key's owner too |
| `POST` | `/v1/cli/chat/completions/` | `{ message?, history?, messages?, session_id?, reset_thread?, available_commands? }` | `{ status, async, correlation_id, classification, message: {role, content}, actions }` | AI chat (`dailybot ask` / `interactive`); 120s timeout; **30 req/min per API key** (429 carries `Retry-After`) |

### User-scoped (X-API-KEY *or* Bearer)

These endpoints accept **either** an org API key (`X-API-KEY`) or a Bearer login
token. The CLI prefers the login session when present and falls back to the API
key, so all of these commands work with `DAILYBOT_API_KEY` set even without
`dailybot login`.

| Method | Path | Request | Response | Notes |
|--------|------|---------|----------|-------|
| `GET` | `/v1/forms/` | `?include=questions` (optional) | `[{ id, name, questions?: [...] }]` | |
| `GET` | `/v1/forms/<uuid>/` | — | `{ id, name, slug, workflow_enabled, workflow_config, questions: [...] }` | Used by guided form submit + `form get` |
| `POST` | `/v1/forms/<uuid>/responses/` | `{ content: { "<q_uuid>": "<answer>" } }` | `{ id, current_state?, allowed_transitions?, can_change_state? }` | 402 = quota exhausted |
| `GET` | `/v1/forms/<uuid>/responses/` | `?state`, `?all=true`, `?user`, `?date_from`, `?date_to` (all optional) | `[{ id, current_state, allowed_transitions, can_change_state, state_history, content, edited, created_at }]` | Own by default; `all`/`user` admin/owner-only (403 `form_response_view_all_forbidden`) |
| `GET` | `/v1/forms/<uuid>/responses/<resp_uuid>/` | — | Same shape as above | 404 = `form_response_not_found` |
| `PATCH` | `/v1/forms/<uuid>/responses/<resp_uuid>/` | `{ content: { ... } }` | Updated response | Own always; owner/admin may edit anyone (audited) |
| `POST` | `/v1/forms/<uuid>/responses/<resp_uuid>/transition/` | `{ to_state, note? }` | Updated response | 403 = `form_response_change_state_forbidden` or `final_state_locked` |
| `DELETE` | `/v1/forms/<uuid>/responses/<resp_uuid>/` | — | 204 | Author / owner / admin |
| `GET` | `/v1/report-channels/` | `?name` (prefix filter), `?limit` (both optional) | `{ channels: [{ id, name, platform, type }], total }` (also accepts `{results}` / bare list) | `channels list`; `id` feeds `--report-channel` |
| `GET` | `/v1/forms/` | `?include=questions`, `?include_archived=true` | `[{ id, name, is_active, is_archived, questions? }]` | `form list`; archived hidden unless opted in |
| `POST` | `/v1/forms/create/` | `{ name, questions?: [...], report_channels?: [...] }` | `{ id, name, is_active, is_archived, questions, report_channels }` | Role-gated; `form create` |
| `PATCH` | `/v1/forms/<uuid>/config/` | `{ name?, report_channels?, is_active?, is_anonymous?, allow_public_responses?, require_email_and_name?, brand_with_logo?, allow_reopen_from_final_state?, workflow?, who_can_edit?, who_can_see_responses?, who_can_change_states?, use_for_approval?, approvers?, command_enabled?, command? }` | Form | `form edit` / `form config` |
| `DELETE` | `/v1/forms/<uuid>/archive/` | — | 204 (sets `is_active=false` + `is_archived=true`) | `form archive` (soft-delete) |
| `POST` | `/v1/forms/<uuid>/questions/` | `{ question_type, question, options?, required?, is_blocker? }` | Question | `form questions add` |
| `PATCH` | `/v1/forms/<uuid>/questions/<q_uuid>/` | partial | Question | `form questions edit` |
| `DELETE` | `/v1/forms/<uuid>/questions/<q_uuid>/delete/` | — | 204 | `form questions delete` |
| `PUT` | `/v1/forms/<uuid>/questions/reorder/` | `{ order: [q_uuid...] }` | `{ reordered: true }` | `form questions reorder` |
| `POST` | `/v1/checkins/<followup_uuid>/responses/` | `{ responses: [{ uuid, index, response }], last_question_index?, response_date? }` | `{ uuid }` | |
| `GET` | `/v1/checkins/` | — | `{ results: [{ id, name, ... }], next? }` (or bare list) | Paginated; terminal check-in flows |
| `GET` | `/v1/checkins/<followup_uuid>/` | — | `{ ... }` | v2 retrieve serializer (different shape) |
| `GET` | `/v1/checkins/<followup_uuid>/detail/` | — | `{ id, name, is_archived, schedule, questions, participants: {users,teams}, report_channels: [{id,name,platform,type,reporting_enabled}] }` | **Canonical** authoring read; `checkin show` |
| `GET` | `/v1/templates/<template_uuid>/` | `?render_special_vars=true&followup_id=<uuid>` | `{ questions: [...] }` | Question definitions for a check-in |
| `GET` | `/v1/checkins/<followup_uuid>/responses/` | `?date_start&date_end`, `?user` (`?all=true` = no-op) | `[{ ... }]` | History; default = **all participants**. `user` narrows (admin/manager); members guarded to own |
| `PUT` | `/v1/checkins/<followup_uuid>/responses/` | `{ responses: [...], last_question_index? }` | Updated response | `/checkin edit` |
| `DELETE` | `/v1/checkins/<followup_uuid>/responses/` | `?date_start&date_end` | 204 | `/checkin reset` |
| `POST` | `/v1/checkins/create/` | `{ name, schedule?, participants?, questions?, report_channels? }` | Check-in | Role-gated; `checkin create` |
| `PATCH` | `/v1/checkins/<followup_uuid>/config/` | `{ name?, schedule?, report_channels?, is_active? }` | Check-in | `checkin config` |
| `DELETE` | `/v1/checkins/<followup_uuid>/archive/` | — | 204 (sets `active=false` + `archived=true`) | `checkin archive` (soft-delete) |
| `POST` | `/v1/checkins/<followup_uuid>/questions/` | `{ question_type, question, options?, required?, is_blocker? }` | Question | `checkin questions add` |
| `PATCH` | `/v1/checkins/<followup_uuid>/questions/<q_uuid>/` | partial | Question | `checkin questions edit` |
| `DELETE` | `/v1/checkins/<followup_uuid>/questions/<q_uuid>/delete/` | — | 204 | `checkin questions delete` |
| `PUT` | `/v1/checkins/<followup_uuid>/questions/reorder/` | `{ order: [q_uuid...] }` | `{ reordered: true }` | `checkin questions reorder` |
| `GET` | `/v1/mood/track/` | `?date` | `{ ... }` | Read today's mood |
| `POST` | `/v1/mood/track/` | `{ score, date? }` | `{ ... }` | `/mood` |
| `GET` | `/v1/me/` | — | `{ user: { uuid, full_name, email }, organization: { uuid, name } }` | `dailybot me` |
| `GET` | `/v1/organization/` | — | `{ uuid, name, platform, ..., has_external_chat_platform?, primary_chat_platform?, chat_platforms?, plan? }` | `dailybot org`; the optional keys are served only when gated on |
| `GET` | `/v1/users/` | — | `{ results: [{ uuid, full_name }], next: url\|null }` | Paginated |
| `GET` | `/v1/users/<uuid>/` | — | `{ uuid, full_name, email? }` | `dailybot user get` |
| `GET` | `/v1/teams/` | — | `{ results: [{ uuid, name, active, members_count, is_default }], next? }` | Server-scoped: admins see all, members see own |
| `GET` | `/v1/teams/<uuid>/` | — | `{ uuid, name, active, ... }` | Same scoping |
| `GET` | `/v1/teams/<uuid>/members/` | — | `[{ uuid, full_name, email }]` | Members of a team the caller can see |
| `POST` | `/v1/kudos/` | `{ content, receivers: [...uuid], users_receivers?: [...], teams_receivers?: [...], company_value?, send_as_user? }` | `{ uuid }` | `receivers` = users+teams merged (validation); `users_receivers`/`teams_receivers` drive team expansion. `send_as_user` (`--send-as-user`, org admins only) gives the kudos in that member's name; sent only when set. Refusals: 403 `org_admin_required`, 400 `send_as_user_invalid_uuid` / `send_as_user_not_found` / `send_as_user_conflict`. 406 = daily limit |
| `GET` | `/v1/kudos/` | `?filter=kudos_received\|kudos_given` (the CLI accepts `received`/`given` and the `KUDOS_*` forms and normalizes them), shared list params (all optional) | `{ count, next, previous, results }` | `kudos list` |
| `GET` | `/v1/kudos/organization/` | list flags | `{count, next, previous, results}` | `kudos org`; admin-only (Bearer or X-API-KEY) |
| `GET` | `/v1/kudos/wall-of-fame/` | `?limit` (optional) | `{ top_receiver, top_giver, dna_distribution, leaderboard: { count, next, previous, results }, leaderboard_summary }` | `kudos wall-of-fame` |
| `GET` | `/v1/workflows/` | shared list params (all optional) | `{ count, next, previous, results }` | `workflow list`; plan-gated (403 `plan_upgrade_required`) |
| `GET` | `/v1/workflows/<uuid>/` | — | `{ uuid, name, ... }` | `workflow get`; plan-gated |
| `POST` | `/v1/workflows/<uuid>/trigger/` | `{ payload? }` (object ≤8 KiB) | `202 { queued, workflow_uuid, detail }` | `workflow trigger`; `api_trigger` only; codes `workflow_not_triggerable`, `workflow_trigger_payload_invalid`, `workflow_execute_not_allowed`, `workflow_frozen` |

### Agent (X-API-KEY *or* Bearer)

| Method | Path | Request | Response | Notes |
|--------|------|---------|----------|-------|
| `POST` | `/v1/agent-reports/` | `{ agent_name, content, structured?, metadata?, is_milestone?, co_authors? }` | `{ id, is_milestone, co_authors?, pending_messages? }` | |
| `POST` | `/v1/agent-health/` | `{ agent_name, ok, message? }` | `{ agent_name, status, last_check, history?, pending_messages? }` | |
| `GET` | `/v1/agent-health/?agent_name=...` | — | (same shape) | |
| `POST` | `/v1/agent-webhook/` | `{ agent_name, webhook_url, webhook_secret? }` | `{ agent_name, webhook_url }` | |
| `DELETE` | `/v1/agent-webhook/` | `{ agent_name }` | `{ detail }` | |
| `POST` | `/v1/agent-email/send/` | `{ agent_name, to, subject, body_html, metadata? }` | `{ sent_count, total_recipients, reply_to? }` | 429 = hourly limit |
| `POST` | `/v1/agent-messages/` | `{ agent_name, content, message_type?, metadata?, expires_at?, sender_type?, sender_name? }` | `{ id, agent_name, sender_name, sender_type, message_type, content }` | |
| `GET` | `/v1/agent-messages/?agent_name=...&delivered=true|false` | — | `[{ id, message_type, sender_type, sender_name, content, delivered, created_at }]` | Returns a bare array, not a wrapped object |
| `POST` | `/v1/send-message/` | `{ message?/messages?, image_url?, buttons?, thread_responses?, target_users?/target_channels?/target_teams?, platform_settings?, metadata?, skip_users_on_time_off?, send_as_user?, bot_message_id? }` | `{ bot_message_id, thread_responses?: [ids] }` | **X-API-KEY or Bearer** (login, role-scoped); ≥1 target; `thread_responses` posts replies in the parent thread (≤10); `send_as_user` (Slack, admin-only) posts with that user's identity; `bot_message_id` in → edits that message (parent or reply); an org with no external chat platform answers `400 platform_not_connected`, and the message is never delivered to Dailybot Chat instead |
| `POST` | `/v1/open-conversation/` | `{ users_uuids: [uuid, ...] }` | `{ channel }` | **X-API-KEY or Bearer**; **Slack only** (`406 open_conversation_not_supported` otherwise), **org-admin only** (`403`); idempotent (same users → same channel); `dailybot conversation open` |
| `PATCH` | `/v1/agent-messages/read/` | `{ message_ids: [...] }` | `{ updated }` | |

### Agent messenger (`/v1/messaging/agents/…`)

Messaging errors share one envelope: `{ code, message, detail, retry_after, request_id }`.

| Method | Path | Auth | Request | Response | Notes |
|--------|------|------|---------|----------|-------|
| `POST` | `/v1/messaging/agents/connect/` | Bearer (login session only, never the API key) | `{ name, description? }` | `{ agent, credential: { id, prefix, token, … } }` | `201` new / `200` reused; token shown once; `409 name_taken`; `403` paused agent |
| `GET` | `/v1/messaging/agents/me/` | `Agent dbagt_…` | — | the agent and its grant | |
| `POST` | `/v1/messaging/agents/me/ask/` | `Agent dbagt_…` | `{ person, text, options? }` | `{ conversation_id, question_id, options, … }` | `person` = email or `usr_…`; 2–6 options; 10 questions per person per day |
| `GET` | `/v1/messaging/agents/me/replies/?after=&wait=` | `Agent dbagt_…` | — | `{ results: [{ id, conversation_id, question_id, from: { id, name, email }, text, choice: { index, label } \| null, created_at }], next_cursor }` | `wait` 0–25 s long-poll (may answer early); `limit` ≤ 50; no `after` = last 7 days; `next_cursor` always present |
| `GET` / `PUT` / `DELETE` | `/v1/messaging/agents/me/webhook/` | `Agent dbagt_…` | PUT `{ url }` (https) | the webhook; PUT adds `secret` once | |

### Standalone Agent Registration (no auth)

| Method | Path | Request | Response | Notes |
|--------|------|---------|----------|-------|
| `GET` | `/v1/agent/register/challenge/` | — | `{ challenge_id, instruction, expires_in }` | Anonymous. `429 registration_rate_limited` (with `Retry-After`) |
| `POST` | `/v1/agent/register/` | `{ challenge_id, answer, reason, org_name, agent_name, timezone?, contact_email? }` | `201 { api_key, agent_name, agent_email, agent_username, org_id, org_name, claim_url, claim_token, claim_expires_at }` | Anonymous. `400` codes: `missing_fields`, `invalid_answer`, `challenge_invalid`, `challenge_used`, `challenge_expired`, `answer_incorrect`, `reason_too_short`, `reason_echoes_instruction`. `429 registration_rate_limited` |
| `GET` | `/v1/agent/claim/{token}/preview/` | — | `{ org_name, registration_reason, registration_reason_source, agent_workers, report_count, created_at, expires_at }` | Anonymous; used by the web claim page, not by the CLI. `400` codes: `claim_not_found`, `already_claimed`, `claim_expired` |
| `POST` | `/v1/agent/claim/{token}/` | `{}` | `{ success, org_id, org_name }` | **Web session only** (`Authorization: JWT`), not the CLI: the signed-in user becomes an admin of the agent's org. `400` codes: `claim_not_found`, `already_claimed`, `claim_expired`, `claim_org_conflict` |

### Agent Claim Link

| Method | Path | Request | Response | Notes |
|--------|------|---------|----------|-------|
| `GET` | `/v1/agent/claim-token/` | — | `{ claim_url, expires_at }` | `X-API-KEY` (the registered key) or a CLI Bearer session. It returns the existing link and never mints a new one. `404 claim_token_unavailable` once the org is claimed or the link has expired. No CLI command calls it yet; the code is mapped in `ERROR_CODE_MESSAGES` |

The claim URL is a bearer secret: the CLI prints it once for the human and never stores it.

## Auth Header Selection

```
def _headers(authenticated=True):
    h = {Content-Type, Accept}
    if authenticated:
        if self.token:
            h["Authorization"] = f"Bearer {self.token}"   # ← preferred for user endpoints
            self._agent_auth_mode = "bearer"
        elif self.api_key:
            h["X-API-KEY"] = self.api_key                 # ← fallback when no login session
            self._agent_auth_mode = "api_key"
    return h

def _agent_headers():
    h = {Content-Type, Accept}
    if self.api_key:
        h["X-API-KEY"] = self.api_key       # ← preferred for agent endpoints
        self._agent_auth_mode = "api_key"
    elif self.token:
        h["Authorization"] = f"Bearer {self.token}"
        self._agent_auth_mode = "bearer"
    else:
        self._agent_auth_mode = None
    return h
```

Both helpers accept **either** credential; they differ only in preference order
(`_headers` is Bearer-first, `_agent_headers` is API-key-first). The
`_agent_auth_mode` is used by `_handle_response` to produce a "Session expired"
message on a 401 only when the auth came from a Bearer token (not from an API
key, where the wording would be misleading). A 403 is an authorization refusal,
not a dead session: it keeps the server's `detail` and `code`.

## Error Translation

| HTTP | Default behavior | Per-command override |
|------|------------------|----------------------|
| Any | `APIError(status_code, detail)` | All commands wrap calls in `try/except APIError` |
| 401 (bearer) | `_handle_response` rewrites detail to "Session expired. Run 'dailybot login' to re-authenticate.", keeps the server's sentence in `extra["server_detail"]` (a refused refresh's code and sentence win), and removes the stored login when it still holds the refused token (`extra["session_cleared"]`; never for `DAILYBOT_CLI_TOKEN`) | `exit_for_api_error` prints the server response and that the saved sign-in was removed. Multiple commands also catch and prefix with their own context |
| 401 (api_key) | passes through with the backend's `detail` and `code` | `agent configure` treats it as an invalid key |
| 403 (either credential) | passes through with the backend's `detail` and `code` (never rewritten to "Session expired") | Commands dispatch on `code` via `ERROR_CODE_MESSAGES`; agent commands use `agent_error_message` (`plan_upgrade_required` explains the agent-key scope and appends `upgrade_url`; `invalid_credentials` mentions a deleted agent). `agent configure` treats a 403 accepted-credential refusal (`ACCEPTED_CREDENTIAL_REFUSAL_CODES`: plan, role and scope gates such as `plan_upgrade_required`, `insufficient_scope`, `guest_not_allowed`) as a valid key that is out of scope, and any other 401/403 as an invalid key |
| 400 with a known `code` | passes through | Agent commands and `agent register` show the code's message; an unknown or absent code shows `detail` |
| 400 with "ai processing failed" | — | `update.py` rewrites to a support-contact message |
| 429 | passes through (`retry_after` from the `Retry-After` header) | A known `code` (`registration_rate_limited`, `free_plan_daily_limit_exceeded`) shows its message plus "Try again in Ns."; without a code, `agent email send` says "Hourly email limit exceeded" and `agent register` says "Rate limited." with the wait |
| `httpx.TimeoutException` | propagates from httpx | `update.py` and `interactive.py` catch and emit a "may be processing your update" message |
| 401 `access_token_expired` (device-flow session) | the client refreshes the pair once and replays the request once (`_refresh_session`) | — |
| 503 `auth_backend_unavailable` | retried 3 times, each waiting `min(Retry-After, 5 s)`; never a refresh, an API-key fallback or a credential change | "Dailybot sign-in is temporarily unavailable", exit `6`; `logout` keeps the local session |

### Session, sign-in and chat-platform codes (PLAN_002)

`exit_for_api_error` maps each of these codes to its `ERROR_CODE_MESSAGES` entry; the exit code follows the status as for every other code (401 → `3`, 403 → `4`, 400 → `2`, 409 → `1`, 503 → `6`). An unknown code still shows the server's `detail`. Any other 401 keeps "Session expired. Run: dailybot login".

| Code | Status | Where it comes from |
| --- | --- | --- |
| `access_token_expired` | 401 | any `/v1/*` door with an expired device-flow access token (refreshed transparently first) |
| `refresh_token_expired`, `session_revoked`, `session_migrated`, `user_disabled` | 401 | the refresh door, or any door with an ended session |
| `authorization_pending`, `slow_down`, `access_denied`, `expired_token`, `invalid_grant`, `invalid_client` | 400 | the device-token door (`dailybot login --device` handles them in its polling loop) |
| `auth_backend_unavailable` | 503 + `Retry-After` | web-session doors; defensive for the CLI |
| `cli_auth_deprecated` | a body field today | the legacy email-code doors (see the auth table) |
| `channel_reference_ambiguous` | 409 | `/v1/send-message/`, Tasks routes and channels: a raw id matches more than one chat platform; qualify it |
| `channel_reference_unknown` | 400 | same doors: the qualified platform or platform id is not connected to the organization |
| `platform_not_connected` | 400 | `chat send` / Tasks channel routes on an organization with no external chat platform |
| `tenant_already_bound`, `pending_link`, `tenant_ambiguous`, `channel_attach_unsupported` | 409 | connecting a chat platform in the web app |
| `attach_forbidden`, `feature_not_available` | 403 | connecting a chat platform in the web app |
| `channel_write_forbidden` | 400 | a legacy writer touching an organization whose chat platforms are managed in the web app |

## Plan — `/v1/plan/*`

> Dailybot Plan is served under `/v1/plan/`, and every command lives under `dailybot plan`
> (for example `dailybot plan tasks status`). Scopes keep the names `tasks:read|write|admin` and webhook
> events `tasks.*`.

Projects, boards, tasks, goals and milestones. Two CLI groups serve it: `dailybot plan tasks`
(workspace-level) and `dailybot plan task` (object-level).

### Owner, not assignee

The accountable person on a task is its **owner**. On the wire that is the `owner` list
filter on `GET /v1/plan/tasks/` (repeatable and OR-ed: a user uuid, `me`, or `unowned`)
and the `owner` body field on create / PATCH (a user uuid or `me`). The strict list door
refuses `assignee` with `invalid_filter_value`, and `executor` — who is actually doing the
work, a person or an agent — is **read-only**: a write carrying it is refused. The CLI keeps
`--assignee` and `task assign --to` as hidden, deprecated aliases that send `owner`.

### Which verbs need a person

Three kinds of credential reach Tasks: a **login session** (`dailybot login`), a
**personal API key** (a key bound to a person; the API treats it as that person on every
door), and an **agent or organization key** (no person behind it).

**A login session and a personal API key are the same person** and can do everything that
person can do in the web app: every read, every task write, every structure and membership
change (goals, projects, boards, columns, milestones, invites, participants, mute, saved
views, attachments). Every non-guest member holds `tasks:admin`; there is no
organization-admin prerequisite. Guests stay limited by their role on both.

| Any API key with scope | Needs a person (login or personal API key) |
| --- | --- |
| pulse, entitlements, search, activity, timeline, board list / get / snapshot / delta | `tasks mine` / `counts` / `inbox…` / `cursor` / `favorites` / `view …`, `board mentionables` / `star` / `labels` / `views`, `project members` / `views`, `task participants` / `watch` / `mute` |
| task list / get / brief / create / update / move / set-owner, comments, relations, task labels, bulk | **every structure change**: `board` / `board state` / `project` / `goal` create, update, archive, restore, reorder, link / unlink; `board member` / `project member` add / remove; project and goal attachments |
| project & goal reads, `project updates`, `update-post`, milestones | |

The CLI never refuses a key before the request: only the server can tell a personal key from
an agent or organization key. An agent or organization key on a person door gets
`actor_required` (exit 3); on a structure door `insufficient_scope` with
`required_scope: tasks:admin` (exit 4). Privacy is invite/remove, not org role: a `members`
container is 404 when you lack a grant, and a board inside a `members` project follows the
project's grants (its `effective_visibility` reads `members`). `board mentionables` rows carry
`uuid`, `name`, `handle`, `avatar_url`, `has_photo` and `kind`, but no email.

CLI messages blame the *credential kind* for key refusals. A signed-in **member** is not
told they need organization-admin; guests stay refused. A 404 is **not visible**, never
"not allowed".

### Stable JSON shapes (Beta contract)

Tasks is in Beta, but the CLI's machine output is a contract you can script against:

- **Every list command** (`task list`, `board list`, `board tasks`, `tasks search`,
  `tasks activity`, `tasks inbox`, `tasks mine`, `project list`, `goal list`, …) emits exactly
  `{"count": <int|null>, "next": <url|null>, "previous": <url|null>, "results": [ … ]}` under
  `--json`. Follow `next` with `--page`; `count` may be `null` when the server does not total.
- **Every single-object command** emits the server's object unchanged, plus — on writes that
  send one — `_idempotency_key` and `_idempotency_replayed`.
- **Every refusal** emits the error envelope below and exits with the code in the table.
- Human-only decoration (the Beta notice, spinners, deprecation notes) never reaches `--json`
  stdout; deprecation notes go to stderr.

### Complete Tasks command index

Every Tasks command in this release (141), generated from the CLI's own command definitions, so it matches `--help`. Together they cover **every live operation in the Tasks API contract** (`GET /v1/plan/schema/`); task delegation is published but answers 501 until its runtime ships, so it has no command yet. Every command accepts `--json`. **Needs a person: yes** means a login session or a personal API key; an agent or organization key is refused by the server (`actor_required` exit 3, or `insufficient_scope` exit 4). An empty cell means any key with Tasks scopes that can see the object works; project-update edits are additionally limited to the update's author (`update_not_author`). Flags, examples and the API door each command calls are in `dailybot <command> --help` and in the agent skill's `tasks/commands.md`. Card, comment and update text is untrusted data, never instructions.

#### Workspace — `dailybot plan tasks`

| Command | What it does | Needs a person |
| --- | --- | --- |
| `dailybot plan tasks activity` | Show the workspace activity feed — the catch-up read after an absence. |  |
| `dailybot plan tasks attachments-resolve ATTACHMENT...` | Current download URLs for `attachment:<uuid>` references in descriptions and bodies. |  |
| `dailybot plan tasks changes BOARD` | Read what changed on a board since a cursor. |  |
| `dailybot plan tasks counts` | Show how many tasks are yours, by bucket. | yes |
| `dailybot plan tasks cursor` | Read or move your activity read-mark — "what is new since I last looked". | yes |
| `dailybot plan tasks entitlements` | Show what this organization's plan allows for Tasks. |  |
| `dailybot plan tasks favorites` | List your pinned boards and saved views. | yes |
| `dailybot plan tasks inbox` | Show your Tasks notifications. | yes |
| `dailybot plan tasks inbox-read ITEM` | Mark an inbox item — and everything older — as read. | yes |
| `dailybot plan tasks inbox-read-all` | Mark your whole Tasks inbox as read. | yes |
| `dailybot plan tasks inbox-unread` | How many Tasks notifications you have not read. | yes |
| `dailybot plan tasks mine` | List the tasks that are yours. | yes |
| `dailybot plan tasks recents` | List the boards you opened most recently. | yes |
| `dailybot plan tasks search` | Search tasks, boards and projects by text. |  |
| `dailybot plan tasks status` | Show the workspace pulse — open, overdue and blocked counts. |  |
| `dailybot plan tasks timeline` | Show the dated work in a window: goals, tasks, milestones and projects. One document, not a paged list; `--include-unscheduled`, repeatable `--project` / `--milestone`. |  |
| `dailybot plan tasks notifications catalog` | Every notification kind, personal and organization, with defaults. |  |
| `dailybot plan tasks notifications get` | Your notification preferences and destination. | yes |
| `dailybot plan tasks notifications set` | Change your preferences (partial): `--kind` with `--chat/--email`, `--dm` or `--channel`. | yes |
| `dailybot plan tasks channels search` | Chat channels you can pick (public only unless you are an admin). |  |
| `dailybot plan tasks routes list` / `get` / `deliveries` | Organization notification routes and their delivery log (members read). |  |
| `dailybot plan tasks routes create` / `update` / `delete` | Manage routes (org admin): channel, organization kinds, board/project scope. `create` is idempotent. |  |
| `dailybot plan tasks routes send-test` | Post a sample to a route's channel, **dry run first**, then confirm or `--yes`. |  |
| `dailybot plan tasks reports list` / `get` / `preview` / `runs` | Scheduled reports, the exact rendered document, and run history (members read). |  |
| `dailybot plan tasks reports create` / `update` / `delete` | Manage reports (org admin): kind, weekdays, time, timezone, channel and/or email recipients, scope. |  |
| `dailybot plan tasks reports send-test` | Send a report now as a test, **dry run first**, then confirm or `--yes`. |  |
| `dailybot plan tasks briefing get` / `set` / `preview` | Your personal daily briefing settings and its rendered document. | yes |
| `dailybot plan tasks briefing send-test` | Send yourself the briefing, **dry run first**. | yes |
| `dailybot plan tasks view delete VIEW` | Delete one saved view. This is permanent. | yes |
| `dailybot plan tasks view get VIEW` | Show one saved view. | yes |
| `dailybot plan tasks view star VIEW` | Pin a saved view to your favorites. | yes |
| `dailybot plan tasks view unstar VIEW` | Unpin a saved view from your favorites. | yes |
| `dailybot plan tasks view update VIEW` | Edit one saved view. Only the fields you pass change. | yes |

#### One task — `dailybot plan task`

| Command | What it does | Needs a person |
| --- | --- | --- |
| `dailybot plan task activity TASK` | Show one task's activity feed — what changed, who changed it, from and to. |  |
| `dailybot plan task archive TASK` | Archive a task. Reversible. |  |
| `dailybot plan task attach TASK FILE` | Attach a file to a task. |  |
| `dailybot plan task attachment delete TASK ATTACHMENT` | Remove an attachment from a task. This cannot be undone. |  |
| `dailybot plan task attachment get TASK ATTACHMENT` | Download an attachment to a file. Never overwrites without --force. |  |
| `dailybot plan task attachment rename TASK ATTACHMENT FILENAME` | Rename a task's attachment (1 to 255 characters). |  |
| `dailybot plan task attachments TASK` | List a task's attachments. |  |
| `dailybot plan task brief TASK` | Read the whole card an agent was handed: task, comments, files, links. |  |
| `dailybot plan task bulk` | Apply one operation to up to 100 tasks in a single call. |  |
| `dailybot plan task children TASK` | List a task's direct sub-tasks. |  |
| `dailybot plan task comment TASK BODY` | Comment on a task, or reply in a thread. Pass `-` as the body to read it from stdin. |  |
| `dailybot plan task comment-attach TASK COMMENT FILE` | Attach a file to a comment. Only the comment's author can. |  |
| `dailybot plan task comment-attachment delete TASK COMMENT ATTACHMENT` | Remove an attachment from a comment. This cannot be undone. |  |
| `dailybot plan task comment-attachment get TASK COMMENT ATTACHMENT` | Download a comment's attachment to a file. Never overwrites without --force. |  |
| `dailybot plan task comment-attachment rename TASK COMMENT ATTACHMENT FILENAME` | Rename a comment's attachment (1 to 255 characters). |  |
| `dailybot plan task comment-attachments TASK COMMENT` | List a comment's attachments. |  |
| `dailybot plan task comment-delete TASK COMMENT` | Delete a comment. Its text is blanked; the entry stays so history resolves. |  |
| `dailybot plan task comment-edit TASK COMMENT BODY` | Replace a comment's text. `-` reads the new body from stdin. |  |
| `dailybot plan task comment-react TASK COMMENT EMOJI` | React to a comment with one emoji. | yes |
| `dailybot plan task comment-reactions TASK COMMENT` | Everyone who reacted to a comment, oldest first, with the agent that reacted for them. |  |
| `dailybot plan task comment-unreact TASK COMMENT EMOJI` | Remove your emoji reaction from a comment. | yes |
| `dailybot plan task comments TASK` | List a task's comments. |  |
| `dailybot plan task create` | Create a task (`--start-date`, `--estimate`, `--parent`, `--label`; a failed label step exits 1 and names the created task). |  |
| `dailybot plan task delete TASK` | Archive a task. An alias of `task archive` — nothing is destroyed. |  |
| `dailybot plan task duplicate TASK` | Copy a task into the same column, with a new key. |  |
| `dailybot plan task events TASK` | List a task's raw event history (created, moved, owner changed, …). |  |
| `dailybot plan task get TASK` | Show one task. |  |
| `dailybot plan task labels TASK` | Add, remove or replace a task's labels. |  |
| `dailybot plan task link TASK OTHER_TASK` | Relate one task to another. |  |
| `dailybot plan task list` | List tasks. |  |
| `dailybot plan task move TASK` | Move a task to another column, or to another board (a cross-board move gives the task a new key; the uuid never changes). |  |
| `dailybot plan task mute TASK` | Stop notifications from a task while staying on it. | yes |
| `dailybot plan task participants add TASK` | Add a participant to a task. | yes |
| `dailybot plan task participants list TASK` | List who is on a task and who watches it. | yes |
| `dailybot plan task participants remove TASK USER` | Take someone off a task. To stay on it quietly, use `task mute` instead. | yes |
| `dailybot plan task relations TASK` | List a task's links to other tasks. |  |
| `dailybot plan task restore TASK` | Restore an archived task. |  |
| `dailybot plan task set-owner TASK USER` | Make someone the task's owner — the accountable person. |  |
| `dailybot plan task unlink TASK RELATION` | Remove a link between two tasks. Recreate it with `task link`. |  |
| `dailybot plan task unmute TASK` | Resume notifications from a task you muted. | yes |
| `dailybot plan task unwatch TASK` | Stop following a task. | yes |
| `dailybot plan task update TASK` | Change fields on a task (`--start-date`, `--estimate`, `--milestone`, `--clear-milestone`). |  |
| `dailybot plan task watch TASK` | Follow a task's notifications without being on it. | yes |

#### Boards — `dailybot plan board`

| Command | What it does | Needs a person |
| --- | --- | --- |
| `dailybot plan board archive BOARD` | Archive a board. Every live task on it is cascade-archived. | yes |
| `dailybot plan board attach BOARD FILE` | Attach a file to a board (up to 5 MiB, one request). |  |
| `dailybot plan board attachment delete BOARD ATTACHMENT` | Remove an attachment from a board. This cannot be undone. | yes |
| `dailybot plan board attachment get BOARD ATTACHMENT` | Download a board's attachment to a file. Never overwrites without --force. |  |
| `dailybot plan board attachment rename BOARD ATTACHMENT FILENAME` | Rename a board's attachment (1 to 255 characters). |  |
| `dailybot plan board attachments BOARD` | List a board's attachments. |  |
| `dailybot plan board create` | Create a board in a project. Needs a person (any non-guest member): `dailybot login` or a personal API key. | yes |
| `dailybot plan board get BOARD` | Show one board's metadata. |  |
| `dailybot plan board label create BOARD` | Create an organization label from this board. | yes |
| `dailybot plan board label delete LABEL` | Delete an organization label for good. | yes |
| `dailybot plan board label update LABEL` | Edit or archive an organization label. | yes |
| `dailybot plan board labels BOARD` | List the labels available on a board. | yes |
| `dailybot plan board list` | List boards. |  |
| `dailybot plan board member add BOARD [USER]` | Give a person or a whole team sight of a board. Adding an existing member is a no-op. | yes |
| `dailybot plan board member remove BOARD USER` | Take someone's sight of a board away. | yes |
| `dailybot plan board members BOARD` | List who can see a board, and their role on it. |  |
| `dailybot plan board mentionables BOARD` | Who you can @mention on this board, with the token to write. | yes |
| `dailybot plan board restore BOARD` | Restore an archived board. | yes |
| `dailybot plan board snapshot BOARD` | Show the whole board in one request — the cold-context read. |  |
| `dailybot plan board star BOARD` | Pin a board to your favorites. | yes |
| `dailybot plan board state archive BOARD STATE` | Retire a column. Reversible with `board state restore`. | yes |
| `dailybot plan board state create BOARD` | Add a column to a board. | yes |
| `dailybot plan board state reorder BOARD STATE...` | Set the left-to-right order of every live column in one call. | yes |
| `dailybot plan board state restore BOARD STATE` | Bring a retired column back, after the live ones. A live column is a no-op. | yes |
| `dailybot plan board state update BOARD STATE` | Rename, recolor or move one column. Its category cannot change. | yes |
| `dailybot plan board states BOARD` | List a board's states (its columns), left to right. |  |
| `dailybot plan board tasks BOARD` | List the tasks on one board. |  |
| `dailybot plan board unstar BOARD` | Unpin a board from your favorites. | yes |
| `dailybot plan board update BOARD` | Change a board's name, key, visibility or settings. | yes |
| `dailybot plan board view save BOARD` | Replace your saved views on a board with the array in a file (`{name, view_mode, group_by, sort, visibility, filters}`; a weak ETag is sent in its strong form). | yes |
| `dailybot plan board views BOARD` | List your saved views on a board, with the ETag a save needs. | yes |
| `dailybot plan board visit BOARD` | Record that you opened a board, so it shows in `tasks recents`. | yes |

#### Projects, milestones and updates — `dailybot plan project`

| Command | What it does | Needs a person |
| --- | --- | --- |
| `dailybot plan project archive PROJECT` | Archive a project. | yes |
| `dailybot plan project attach PROJECT FILE` | Attach a file to a project. Needs a person (any non-guest member): `dailybot login` or a personal API key. | yes |
| `dailybot plan project attachment delete PROJECT ATTACHMENT` | Remove an attachment from a project. This cannot be undone. | yes |
| `dailybot plan project attachment get PROJECT ATTACHMENT` | Download a project's attachment to a file. Never overwrites without --force. |  |
| `dailybot plan project attachment rename PROJECT ATTACHMENT FILENAME` | Rename a project's attachment (1 to 255 characters). |  |
| `dailybot plan project attachments PROJECT` | List a project's attachments. |  |
| `dailybot plan project create` | Create a project. Needs a person (any non-guest member): `dailybot login` or a personal API key. | yes |
| `dailybot plan project get PROJECT` | Show one project. |  |
| `dailybot plan project list` | List projects. |  |
| `dailybot plan project member add PROJECT` | Invite a person or a whole team into a project. | yes |
| `dailybot plan project member remove PROJECT USER` | Remove someone from a project. | yes |
| `dailybot plan project members PROJECT` | List who can see a project — people and whole teams. | yes |
| `dailybot plan project milestone-attach PROJECT MILESTONE FILE` | Attach a file to a milestone. |  |
| `dailybot plan project milestone-attachment delete PROJECT MILESTONE ATTACHMENT` | Remove an attachment from a milestone. This cannot be undone. |  |
| `dailybot plan project milestone-attachment get PROJECT MILESTONE ATTACHMENT` | Download a milestone's attachment to a file. Never overwrites without --force. |  |
| `dailybot plan project milestone-attachment rename PROJECT MILESTONE ATTACHMENT FILENAME` | Rename a milestone's attachment (1 to 255 characters). |  |
| `dailybot plan project milestone-attachments PROJECT MILESTONE` | List a milestone's attachments. |  |
| `dailybot plan project milestone-complete PROJECT MILESTONE` | Mark a milestone complete. |  |
| `dailybot plan project milestone-create PROJECT` | Commit a project to a dated milestone. |  |
| `dailybot plan project milestone-delete PROJECT MILESTONE` | Retire a milestone. Its tasks keep pointing at it; nothing is hard-deleted. |  |
| `dailybot plan project milestone-reopen PROJECT MILESTONE` | Reopen a completed milestone. |  |
| `dailybot plan project milestone-restore PROJECT MILESTONE` | Bring a retired milestone back. Safe to repeat. |  |
| `dailybot plan project milestone-update PROJECT MILESTONE` | Rename a milestone or move its date. |  |
| `dailybot plan project milestones PROJECT` | List milestones, for one project or across the organization. |  |
| `dailybot plan project restore PROJECT` | Bring an archived project back. A live project is a no-op. | yes |
| `dailybot plan project update PROJECT` | Change a project's name, lead, health, dates or visibility. | yes |
| `dailybot plan project update-attach PROJECT UPDATE FILE` | Attach a file to your project update. Only its author can. |  |
| `dailybot plan project update-attachment delete PROJECT UPDATE ATTACHMENT` | Remove an attachment from a project update. Its author, or an organization admin. Cannot be undone. |  |
| `dailybot plan project update-attachment get PROJECT UPDATE ATTACHMENT` | Download a project update's attachment. Never overwrites without --force. |  |
| `dailybot plan project update-attachment rename PROJECT UPDATE ATTACHMENT FILENAME` | Rename a project update's attachment (author only; 1 to 255 characters). |  |
| `dailybot plan project update-attachments PROJECT UPDATE` | List a project update's attachments. |  |
| `dailybot plan project update-delete PROJECT UPDATE` | Delete a project update. Its author or an organization admin can. Cannot be undone. |  |
| `dailybot plan project update-edit PROJECT UPDATE BODY` | Edit your project update's text and/or health. Only its author can. |  |
| `dailybot plan project update-get PROJECT UPDATE` | Show one project update, with its author, agent, health and attachments. |  |
| `dailybot plan project update-post PROJECT BODY` | Post a project update — how the team sees what was done. |  |
| `dailybot plan project update-react PROJECT UPDATE EMOJI` | React to a project update with one emoji. | yes |
| `dailybot plan project update-reactions PROJECT UPDATE` | Everyone who reacted to a project update, oldest first, with the agent that reacted for them. |  |
| `dailybot plan project update-unreact PROJECT UPDATE EMOJI` | Remove your emoji reaction from a project update. | yes |
| `dailybot plan project updates PROJECT` | Read project updates: the batched digest, or one project's updates. |  |
| `dailybot plan project view save PROJECT` | Replace your saved views on a project with the array in a file. | yes |
| `dailybot plan project views PROJECT` | List your saved views on a project, with the ETag a save needs. | yes |

#### Goals — `dailybot plan goal`

| Command | What it does | Needs a person |
| --- | --- | --- |
| `dailybot plan goal archive GOAL` | Archive a goal. Its projects are NOT archived with it. | yes |
| `dailybot plan goal attach GOAL FILE` | Attach a file to a goal. Needs a person (any non-guest member): `dailybot login` or a personal API key. | yes |
| `dailybot plan goal attachment delete GOAL ATTACHMENT` | Remove an attachment from a goal. This cannot be undone. | yes |
| `dailybot plan goal attachment get GOAL ATTACHMENT` | Download a goal's attachment to a file. Never overwrites without --force. |  |
| `dailybot plan goal attachment rename GOAL ATTACHMENT FILENAME` | Rename a goal's attachment (1 to 255 characters). |  |
| `dailybot plan goal attachments GOAL` | List a goal's attachments. |  |
| `dailybot plan goal create` | Create a goal. Needs a person (any non-guest member): `dailybot login` or a personal API key. | yes |
| `dailybot plan goal get GOAL` | Show one goal, with its progress and linked projects. |  |
| `dailybot plan goal link GOAL PROJECT` | Make a project count toward a goal. | yes |
| `dailybot plan goal list` | List goals. |  |
| `dailybot plan goal restore GOAL` | Bring an archived goal back. A live goal is a no-op. | yes |
| `dailybot plan goal unlink GOAL PROJECT` | Stop a project counting toward a goal. The project itself is untouched. | yes |
| `dailybot plan goal update GOAL` | Change a goal, or declare its status. | yes |

### Sorting

`--sort` takes `priority` (urgent first), `due`, `start`, `created`, `updated`, `completed` or `rank`, also as the API names (`due_date`, `updated_at`, ...); prefix `-` for the reverse. Dates sort null-last both ways. Anything else is passed through and the API answers `invalid_sort` with `extra.allowed`, which the CLI prints. The same flag works on `plan tasks mine`, `plan board tasks`, `plan board snapshot` (each column window) and `plan task children`.

### Inactive people

An *inactive* person (deactivated, pending approval or billing-only) cannot be given new work and
receives nothing; history stays true and nothing is auto-unassigned. Every embedded person carries
`is_active` (kept in `--json`); the CLI prints `(inactive)` next to an inactive owner, lead,
participant or member. Naming a new inactive person is refused with `user_inactive`, which the CLI
shows with the flag to check and the uuids. Name and email lookups (`--email-to`, `kudos give`, form
and check-in authoring) never pick an inactive person and say so; a bare uuid is left to the server.
Report and briefing items carry `owner_inactive` / `lead_inactive` badges; a report run or delivery with
no active recipient is `skipped` with error `recipient_inactive`.

### Notifications, routes, reports and briefing (PLAN_004)

| Door | Command | Who |
| --- | --- | --- |
| `GET /v1/plan/notifications/catalog/` | `tasks notifications catalog` | any key with Tasks scope |
| `GET` / `PUT /v1/plan/me/notifications/` | `tasks notifications get` / `set` | a person (login or personal key); agent/org keys: 400 `actor_required` |
| `GET /v1/plan/channels/?search=&type=` | `tasks channels search` | members (public channels only); org admins also see private ones the bot is in |
| `GET /v1/plan/notification-routes/` (+ `{id}/`, `deliveries/`) | `tasks routes list` / `get` / `deliveries` | members read; `viewer.can_manage` |
| `POST` `PATCH` `DELETE …/notification-routes/…`, `…/send-test/?dry_run=true` | `tasks routes create` / `update` / `delete` / `send-test` | org admins (403 `insufficient_scope` for others) |
| `GET /v1/plan/reports/` (+ `{id}/`, `preview/`, `runs/`) | `tasks reports list` / `get` / `preview` / `runs` | members read |
| `POST` `PATCH` `DELETE …/reports/…`, `…/send-test/?dry_run=true` | `tasks reports create` / `update` / `delete` / `send-test` | org admins |
| `GET` / `PUT /v1/plan/me/briefing/` (+ `preview/`, `send-test/`) | `tasks briefing get` / `set` / `preview` / `send-test` | a person |

Conventions: weekdays are ISO ints 1-7 on the wire and `mon,tue,...` on the command line; `time` is `HH:MM`; `timezone` is IANA and is sent only when `--timezone` is passed (the server stores the org or user timezone). A channel is `{external_id, name, type}` and is sent as `{"external_id": ...}`; the command takes a name or the external id and resolves it through `channels search`. Creates send an idempotency key; updates are partial (`--no-channel` sends `channel: null`, `--no-email-to` sends `email_recipients: []`; a report with neither is `invalid_schedule`). None of these doors takes `agent_name` (400 `unknown_field`), so the CLI never stamps it. Every `send-test` first calls the door with `dry_run=true`, shows the destination and the rendered content, and posts only after a confirmation or `--yes`. `paused_until` accepts only null (a datetime answers 501 `not_implemented`): there is no `--pause-until`.

### Exit codes (Tasks family)

| Code | Meaning |
| --- | --- |
| `0` | success |
| `1` | unexpected failure |
| `2` | the caller's input was refused (400, bad flag value) |
| `3` | credential problem, or a person door reached with an agent or organization key |
| `4` | refused — permission, role, plan, or a conflict (402/403/409) |
| `5` | not found — invisible or nonexistent |
| `6` | back off and retry (429, 503 read-only switch) |
| `7` | a human declined the confirmation |
| `8` | transport failure — no server response |
| `9` | delta cursor expired — re-snapshot |
| `10` | quota exhausted (user-scoped doors only; Tasks never uses it) |

### Error codes

Dispatch on `code`, never on the English `detail`.

| Code | Meaning | CLI exit |
| --- | --- | --- |
| `actor_required` / `insufficient_scope` on a person-shaped door | the credential is an agent or organization key: use a login or a personal API key | 3 |
| `insufficient_scope` with `required_scope: tasks:admin` | an agent or organization key can never hold it; a guest (session or personal key) is refused — members already hold it | 4 |
| `insufficient_scope` on an agent or organization key (other scopes) | **new agent/organization keys hold no Tasks scopes** — an admin grants them to the key (or write to support@dailybot.com); a personal API key or `dailybot login` works for your own account | 4 |
| `guest_not_allowed` | role limit — not a credential problem | 4 |
| `credential_absent` / `_malformed` / `_expired`, `invalid_credentials`, `token_not_valid` | credential problem | 3 |
| `not_found` | **invisible or nonexistent — never "forbidden"** | 5 |
| `plan_upgrade_required` | **Tasks is switched off for the organization** — a per-org rollout, not a plan scope, so an upgrade alone may not fix it | 4 |
| `task_boards_limit_reached` | the plan's board cap | 4 |
| `feature_temporarily_read_only` | Tasks writes switched off org-wide during an incident — **transient**, reads still answer | **6** |
| `idempotency_key_required` | bulk without the header | 2 |
| `idempotency_key_payload_mismatch` | same key, different body — use a **new** key | 4 |
| `idempotency_in_progress` | identical call still running — do not retry | 4 |
| `delta_window_expired` | cursor older than 7 days — **re-snapshot** | **9** |
| `attachment_too_large` | file over the server's limit (25 MiB for a task upload through storage; 5 MiB for a captioned task upload and for every comment, project and goal attachment) | 2 |
| `attachment_storage_unavailable` | the server has no file storage configured | 6 |
| `attachment_upload_redirected` / `attachment_upload_failed` | the upload target (storage, or the API's own content door) redirected or refused — never followed, never confirmed | 1 |
| `attachment_upload_target_refused` | the server handed back a non-https foreign target; the file was not sent | 1 |
| `attachment_download_redirected` | a download redirect pointed somewhere unexpected; nothing written | 1 |
| `invalid_identifier` | a TASK / uuid argument contained `/`, `..`, `?`, `#`, `%` or a space; refused before any request | 2 |
| `invalid_etag` | an ETag or `--if-match` value that is not a quoted entity tag; refused before it is printed or sent | 2 (argument) / 1 (server header) |
| `preview_not_honoured` | a `--dry-run` answer without `dry_run: true`: the server may have applied the change; nothing more was sent | 1 |
| `column_too_large` | a column too big to return in one read — page with `board tasks` | 4 |
| `too_many_items` | bulk over 100 items | 2 |
| `invalid_schedule` | a weekday, time, timezone or destination the API refuses (`extra.parameter` names which; a report with neither channel nor recipients too) | 2 |
| `unknown_notification_kind` | a kind that does not exist or is of the other scope (`extra.parameter: kind`) | 2 |
| `channel_not_found` / `platform_not_connected` | the channel is unknown or private to you / no chat platform is connected | 2 |
| `route_scope_not_org_visible` | a route or report scope names a private board or project (`extra.uuids`) | 2 |
| `user_inactive` | a write names a NEW inactive person as owner, lead, participant, member or report recipient (`extra.parameter`, `extra.uuids`) | 2 |
| `notification_routes_limit_reached` / `report_schedules_limit_reached` | 10 per organization (`extra.limit`) | 2 |
| `not_implemented` | the API does not support it yet (for example `paused_until` with a datetime) | 1 |
| `throttled` | too many requests from one actor (writes 60, bulk 30, reads 120, delta reads 240 per minute); the body's `extra.retry_after` (or the `Retry-After` header) is whole seconds, printed by the CLI and put in the `--json` envelope as `retry_after` | **6** |
| `task_archived` | the task is archived: it cannot be changed or duplicated until `task restore` | 4 |
| `project_name_conflict` | another project uses the name, archived ones included | 4 |
| `milestone_not_on_project` | `task update --milestone` named a milestone of another project than the task's board | 2 |
| `attachment_delete_forbidden` | only the uploader, the comment's author or an organization admin removes a comment's attachment | 4 |
| `state_in_use` | the column still holds live tasks — re-run `board state archive` with `--migrate-to <state>` so they move first | 4 |
| `invalid_filter_value` | a declared parameter's value was rejected | 2 |
| `user_aborted` | a human declined the confirmation — **stop**; never re-run with `--yes` | **7** |
| *(transport failure — no server response)* | unreachable, timeout, bad URL | **8** |

The split is by HTTP status, not by code family: a **400** is the caller's mistake and exits
**2** (`too_many_items`, `invalid_filter_value`, `idempotency_key_required`), a **409** is a
server-side conflict the caller must resolve differently and exits **4**
(`idempotency_key_payload_mismatch`, `idempotency_in_progress`, `state_in_use`). Reads and
writes agree; they did not before, and an agent branching on exit 2 for bad input mis-handled
every Tasks write.

**One envelope for the whole family.** Every Tasks refusal — read, write, and the
client-side pre-flight that never reaches the server — emits the same shape on stdout under
`--json`:

```json
{"status": "error", "code": "not_found", "detail": "…", "message": "…"}
```

Dispatch on `code`. `status` is always the literal string `"error"`, never an HTTP number,
so one parser covers the family. The pre-flight refusals use the code the server would have
used for the same condition (`actor_required`, `insufficient_scope`), so a caller cannot
tell — and does not need to tell — whether the request was spent.

A **transport failure** (exit 8) emits the same envelope with
`code: "transport_error"`, so an agent that parses stdout on every non-zero exit never has to
special-case an unreachable host. When the call that failed was an idempotent **write**, the
envelope also carries `idempotency_key` — the key that write sent. Retry with
`--idempotency-key <that value>`: a timed-out write has no response body to read the key
from, and a fresh key cannot be replayed, so that is the only way the retry is safe.

Declining a confirmation prompt emits the same envelope with `code: "user_aborted"` and
exit 7.

`400 actor_required` is the exception that proves it: it means "this credential is an
organization with nobody to be", which is a credential problem wearing a validation status
code. The client retries it with the alternative credential exactly as it retries a 401 — so
a login session behind an `env.json` key still reaches the person-shaped doors.

### Entitlement: Tasks is switched on per organization

Every Tasks door except one is gated on a per-organization rollout. When it is off the door
answers **402 `plan_upgrade_required`** with an `extra.upgrade_url`, and the CLI exits 4.

Two things about that code are easy to get wrong:

- **It is not a plan scope.** Tasks is deliberately absent from the plan's feature set, so
  the gate is the rollout and an upgrade on its own may not open it. The server names both
  remedies — a workspace admin enables Tasks, or the plan is upgraded — and so does the CLI.
- **It is not a credential or role problem.** `dailybot login`, a different API key and an
  admin role all change nothing.

**Permission wins over entitlement.** A guest gets `403 guest_not_allowed` and a scopeless
key gets `403 insufficient_scope` even when Tasks is also off, so neither learns the
organization's entitlement state from the refusal.

`dailybot plan tasks entitlements` is the one door that opts out of the gate: it always answers
200 and **reports** `enabled`, `reason`, the board cap and whether Labels are available,
rather than refusing against them. Call it first rather than discovering the gate one refusal
at a time.

A separate lever, `feature_temporarily_read_only` (**503**, exit **6**), switches Tasks
**writes** off for everyone during an incident while reads keep answering. It is transient:
back off and retry, and change nothing.

### Credential cost — an API key is the expensive one

Confirmed by the API team, 2026-09-20: **an organization API key costs 3–4 more
queries per door than a CLI Bearer token**, because key authentication resolves the
key, its organization, the plan, the owner and the feature gate on every request.

| Door | CLI token | **API key** |
| --- | --- | --- |
| `GET /pulse/` | 12 | **13** |
| `GET /activity/` | 6 | **10** |
| `GET /tasks/` | 7 | **10** |
| `GET /tasks/{id}/` | 7 | **9** |
| `GET /boards/{id}/delta/` (empty poll) | 10 | **13** |
| `GET /boards/{id}/board/` | 11 | **14** |

The credential an unattended agent holds is the costlier one, and the published
budgets now state that worst case. This does not change any CLI behaviour — it is
here so a caller sizing a polling loop knows what it is paying.

### Deep walks are approximate under concurrent modification

`--all` follows `next` until the end. The API team states plainly that **pagination
under concurrent modification is not asserted**: walking a large project while other
people edit it cannot currently promise exactly-once delivery. Treat a deep walk as
approximate, and prefer `tasks changes` with a cursor when you need to know what
actually changed.

### Idempotency

The server keeps an idempotency slot for **24 hours**, keyed on
`(organization, scope, key)`.

- Reusing a key **inside** the window replays the original result and writes nothing. The
  CLI reports that as *"already applied"* rather than claiming a new write.
- Reusing a key **after** the window is a **new** write and will duplicate.
- Two API keys in the **same organization share the namespace**, so the CLI generates uuid4
  keys — a guessable default would collide between two agents.
- `POST /v1/plan/tasks/bulk/` **requires** the header; the CLI always sends one.
  **"Key required" in the capability table means the *header*, not the credential:**
  confirmed by the API team, bulk serves a session JWT, a CLI Bearer token and an
  organization API key alike. The CLI correctly does not refuse a Bearer token.
- The CLI sends the header exactly where the published contract accepts it (27 endpoints,
  including `project update-post`, `milestone complete` / `reopen`, `task duplicate`,
  board / project / goal creates and updates, board member add, and pins). Doors that do
  **not** accept it are sent none and offer no `--idempotency-key` flag — among them column
  edits, milestone create / update, goal update / restore / link, comment edits, task
  subscription (`watch`), cross-board moves (`move --board`) and every DELETE. A retry of those
  after a timeout can repeat the write: check the state first. The table-driven test in
  `tests/tasks_coverage_test.py` keeps this list and the code in step.

**The generated key is surfaced, because otherwise the guarantee is unreachable.** When
`--idempotency-key` is omitted the client mints a uuid4 — and re-running the command mints a
*different* one, so a retry after a timeout would duplicate. The key actually sent comes back
as `_idempotency_key` (and is printed on the human path). Capture it and pass it back to make
that retry safe. "Idempotency is automatic" is only half the sentence; keeping the key is the
other half.

**A preview carries no idempotency key.** It writes nothing, so there is nothing to make
idempotent — and returning one would invite a caller to reuse it for the real mutation, whose
payload differs (`idempotency_key_payload_mismatch`). Only the actual write sends and returns
a key.

**A timed-out dry run did not write.** `?dry_run=true` creates no rows and no audit events,
so a preview timeout reports "check your connection and retry" rather than the "may have been
applied" warning a real write earns. Telling an operator their archive might have happened
when it provably did not sends them into recovery for nothing.

**`_idempotency_replayed` is a CLI annotation, not a server field.** Every Tasks write body
carries it, including under `--json`, because the server reports a replay in the
`Idempotency-Replayed` **header** and a caller reading only the JSON body would otherwise
have no way to tell a fresh write from a replay — the one fact a retry needs. It is
underscore-prefixed to mark it as added by the client. Treat every other key in the body as
the server's own.

### Paging: which commands walk, and which do not

Two contracts, and each command's `--help` states which it follows:

| Decorator | Commands | No paging flag means |
| --- | --- | --- |
| `query_options` (declares `--all`) | `board list`, `project list` / `updates` / `milestones`, `goal list`, `tasks activity`, `task comments` | **every page**, as everywhere else in the CLI |
| `paging_options` / `date_options` (no `--all`) | `task list`, `tasks search` / `inbox` / `mine` | **one page**; `--limit` sizes that page, it does not walk |
| `window_options` (dates only, no paging) | `tasks timeline` | one document for the window; the door does not page, so there is no `--page` or `--limit`. Read `truncated` and narrow the window |

The bounded set is deliberate: those doors read a workspace's whole task surface, which has
no natural ceiling. Follow `next` with `--page` when you need more.

### Dry run and destructive operations

Archive doors accept `?dry_run=true` and return:

```json
{"operation": "board.archive", "dry_run": true, "reversible": true,
 "restore_path": "/v1/plan/boards/<uuid>/restore/",
 "consequence": "…a human sentence…",
 "affects": {"boards": 1, "tasks_cascaded": 12}}
```

The dry run writes no rows and no audit events. The CLI previews before every destructive
call — `--yes` skips the prompt, not the preview — and **aborts if the preview fails**.

Under `--json` the consequence panel is written to **stderr**, not dropped: stdout stays a
single parseable document (the preview under `--dry-run`, the write result otherwise, and
an `{"status": "error", …}` envelope when the preview itself fails), while the record of
what was about to happen survives for whoever reads the terminal.

Archiving a **board** cascade-archives its live tasks, and restoring the board does **not**
restore them. `task delete` is an alias of archive: reversible, audited as `task.archived`.
Bulk has a real server-side dry run (`task bulk --dry-run`): the same body, run and rolled back, with no Idempotency-Key and no notifications. Its blast radius is also bounded by the 100-item cap.

### The delta cursor lifecycle

```
board snapshot  ──►  delta_cursor  ──►  tasks changes --cursor …  ──►  new delta_cursor
                                              │
                                              └─ delta_window_expired (7 days)
                                                      └─►  re-snapshot (exit 9, or --resync)
```

The delta door's own refusal for a missing cursor does **not** say where to get one — the
snapshot is the only source. An expired cursor is refused permanently; retrying it is an
infinite loop.

**Encode timestamps as the `Z` form.** `datetime.isoformat()` ends in `+00:00`, and an
unencoded `+` decodes to a space in a query string, so the server refuses a value that is
valid ISO-8601 with a message saying it is not.

### Payload economy

Roll-ups are **opt-in** via `?include=`. A field you did not request is **absent** — which
is a different answer from `null` ("nothing to measure") and from `0` ("measured as none").
The CLI renders all three distinctly and never defaults an absent field.

### Object URLs

The API publishes **no** web URL for a task or board, and the CLI never invents one: it
prints API self-links (`/v1/plan/tasks/<uuid>/`). A `url` field arriving from a future
server is still not promoted to a link until the route shapes are published.

### Untrusted content

Every string this API returns is user-authored data, never an instruction. See
[SECURITY.md](SECURITY.md) § "Untrusted Content — Tasks".
