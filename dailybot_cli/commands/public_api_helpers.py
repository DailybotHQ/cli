"""Shared helpers for user-scoped public API commands."""

import json
import re
import time
from collections.abc import Callable
from typing import Any, NoReturn

import click
import questionary

from dailybot_cli.api_client import (
    AUTH_BACKEND_UNAVAILABLE_CODE,
    PLAN_UPGRADE_REQUIRED_CODE,
    APIError,
    DailyBotClient,
    TransportError,
)
from dailybot_cli.config import (
    get_agent_auth,
    get_org_plan,
    get_org_plan_refreshed_at,
    get_person_token,
    load_credentials,
    mark_org_plan_refreshed,
    save_org_plan,
    text_or_none,
)
from dailybot_cli.display import error_console, print_error, print_info, print_sign_in_ended

# Plan tiers the server treats as "free" (matched case-insensitively). Kept
# tolerant of naming so the client short-circuit activates once the API exposes
# the tier (see enforce_plan_access).
FREE_PLAN_TIERS: frozenset[str] = frozenset({"free", "free_plan", "freemium"})

# Action identifiers that remain usable under a free plan (the server's Bearer
# allowlist). A command whose action is in this set is NEVER short-circuited.
FREE_PLAN_ALLOWLIST: frozenset[str] = frozenset(
    {
        "agent_report",
        "agent_email",
        "agent_messages",
        "agent_health",
        "agent_register",
        "agent_claim",
        "me",
        "organization",
        "cli_status",
        "login",
        "logout",
    }
)

USER_SCOPED_MODEL_HELP: str = (
    "Acts as you. You can only see and act on what you could in the webapp."
)

EXIT_USAGE_ERROR: int = 2
EXIT_NOT_AUTHENTICATED: int = 3
EXIT_PERMISSION_DENIED: int = 4
EXIT_NOT_FOUND: int = 5
# Its own code: sharing 5 with EXIT_NOT_FOUND made "quota spent" indistinguishable
# from "no such object" for any caller branching on the exit status.
EXIT_QUOTA_EXHAUSTED: int = 10
EXIT_RATE_LIMITED: int = 6
EXIT_USER_ABORTED: int = 7

# Server-side error codes from {detail, code} responses. Kept here so command
# handlers and tests share a single source of truth.
ERROR_CODE_MESSAGES: dict[str, str] = {
    # --- Sessions (PLAN_002, CONTRACT_SESSION §7) -----------------------------
    AUTH_BACKEND_UNAVAILABLE_CODE: (
        "Dailybot sign-in is temporarily unavailable. Your session is fine; try again in a moment."
    ),
    "session_revoked": (
        "Your Dailybot session was signed out (a logout elsewhere, or it was revoked). "
        "Run `dailybot login` to sign in again."
    ),
    "session_migrated": (
        "Your Dailybot session was replaced by a newer sign-in. "
        "Run `dailybot login` to sign in again."
    ),
    "refresh_token_expired": (
        "Your Dailybot session has expired. Run `dailybot login` to sign in again."
    ),
    "access_token_expired": (
        "Your Dailybot session needs renewing. Run the command again, and "
        "`dailybot login` if it keeps failing."
    ),
    "user_disabled": (
        "This Dailybot account is deactivated. Ask an organization admin to reactivate it."
    ),
    # --- Browser (device-flow) sign-in, RFC 8628 ------------------------------
    "authorization_pending": "The sign-in has not been approved in the browser yet.",
    "slow_down": "The CLI checked for the approval too often; wait a few seconds and retry.",
    "access_denied": "The sign-in was denied in the browser.",
    "expired_token": (
        "The sign-in code expired before it was approved. Run `dailybot login --device` again."
    ),
    "invalid_grant": (
        "This sign-in request is no longer valid. Run `dailybot login --device` again."
    ),
    "invalid_client": (
        "The server refused this sign-in request. Update the Dailybot CLI with "
        "`dailybot upgrade` and try again."
    ),
    # --- Chat platforms: attach (web) and qualified channel references -------
    "tenant_already_bound": (
        "That chat workspace is already connected to another Dailybot organization. "
        "Disconnect it there first, from the Dailybot web app."
    ),
    "pending_link": (
        "This chat workspace is waiting for its connection to be confirmed in the Dailybot web app."
    ),
    "channel_write_forbidden": (
        "This organization's chat platforms are managed in the Dailybot web app; "
        "that change is not allowed here."
    ),
    "tenant_ambiguous": (
        "Dailybot could not tell which chat workspace to use. Connect it from the Dailybot web app."
    ),
    "channel_attach_unsupported": (
        "This organization cannot connect another chat platform. Manage its chat "
        "platforms in the Dailybot web app."
    ),
    "attach_forbidden": (
        "Only an organization admin can connect a chat platform, from the Dailybot web app."
    ),
    "channel_reference_ambiguous": (
        "More than one chat platform matches that channel. Qualify it with the platform "
        "(`slack:<id>`, `msteams:<id>`, `discord:<id>`, `hangouts:<id>`) or the platform "
        "id from `dailybot org` (`<platform-id>:<id>`)."
    ),
    "channel_reference_unknown": (
        "That chat platform is not connected to this organization. Run `dailybot org` "
        "to see the chat platforms you can use."
    ),
    # --- Email-code sign-in doors ---------------------------------------------
    # Fallback copy only: the server's own sentence is shown when it sends one.
    "otp_cooldown": (
        "A verification code was requested for this email moments ago. "
        "Check your inbox, or wait before asking for another one."
    ),
    "otp_attempts_exceeded": (
        "Sign-in with a verification code is paused for this email for a while. "
        "Wait, then request a new code."
    ),
    # Today a field on the legacy login doors; after the sunset, their error code.
    "cli_auth_deprecated": (
        "Email-code sign-in has been retired. Run `dailybot upgrade`, then sign in with "
        "`dailybot login --device`."
    ),
    # --- Tasks (/v1/plan/*) -------------------------------------------------
    # Written against what the server actually returned in the live probe
    # recorded in the plan's PERMISSION_MATRIX_OBSERVED.md, not against prose.
    #
    # Reactions and labels
    "reaction_invalid_emoji": (
        "A reaction must be one emoji (for example 👍 or 🚀), not text or a :shortcode:."
    ),
    "reaction_limit_reached": (
        "You already hold the most different emojis allowed on this comment or update. "
        "Remove one of yours (`dailybot plan task comment-unreact` or "
        "`dailybot plan project update-unreact`) before adding another; "
        "re-adding an emoji you already hold changes nothing."
    ),
    "invalid_schedule": ("That schedule is not valid: weekdays, time, timezone or destination."),
    "unknown_notification_kind": (
        "That notification kind does not exist, or does not apply to this setting. "
        "See the valid kinds with `dailybot plan tasks notifications catalog`."
    ),
    "channel_not_found": (
        "That channel was not found, or it is private and you cannot use it. "
        "List what you can pick with `dailybot plan tasks channels search`."
    ),
    "platform_not_connected": (
        "No chat platform is connected for this organization, so channels and messages "
        "are not available."
    ),
    "route_scope_not_org_visible": (
        "A route or report can only cover boards and projects that the whole organization can see."
    ),
    "notification_routes_limit_reached": "The organization already has the most routes allowed.",
    "report_schedules_limit_reached": "The organization already has the most scheduled reports allowed.",
    "not_implemented": "The API does not support that yet.",
    "throttled": ("You are sending requests faster than your account allows."),
    "task_archived": (
        "This task is archived, so it cannot be changed or duplicated. "
        "Bring it back with `dailybot plan task restore <task>` first."
    ),
    "project_name_conflict": (
        "Another project already uses that name, and archived projects keep theirs. "
        "Pick a different name, or restore the archived project with `dailybot plan project restore`."
    ),
    "milestone_not_on_project": (
        "That milestone belongs to a different project than this task's board. "
        "List the right ones with `dailybot plan project milestones <project>`."
    ),
    "label_in_use": (
        "This label is still in use, so it cannot be deleted. Archive it instead "
        "(`dailybot label archive <label>` for organization labels, or "
        "`dailybot plan board label update <label> --archive` for Tasks labels), or clear what "
        "still references it, then delete."
    ),
    # Project update authorship
    "update_not_author": (
        "Only the person who posted this project update can edit it or change its "
        "attachments (an organization admin can delete it). Post a new update instead."
    ),
    # Agent attribution (--agent-name / DAILYBOT_AGENT_NAME)
    "invalid_agent_attribution": (
        "The agent name was refused. Use a plain name of 128 characters or fewer: "
        "letters, numbers, spaces and . - _ ( ) ' # + / & , : only. The name must "
        "not belong to a deactivated agent, and it only works with a credential that "
        "belongs to a person (a login session or a personal API key), not an agent "
        "key. Fix --agent-name / DAILYBOT_AGENT_NAME, or drop it."
    ),
    # Auth taxonomy
    "credential_absent": (
        "No credential was sent. Run `dailybot login`, or set an API key with "
        "`dailybot config key=<your-api-key>`."
    ),
    "credential_malformed": (
        "The credential was rejected as malformed. Re-run `dailybot login`, or check the "
        "API key you configured."
    ),
    "credential_expired": "Your session expired. Run `dailybot login` to re-authenticate.",
    "invalid_credentials": (
        "This credential is not valid for this server. Check you are pointing at the right "
        "API URL (`dailybot env show`), then re-run `dailybot login` or rotate the API key."
    ),
    "token_not_valid": "Your session token is no longer valid. Run `dailybot login`.",
    "actor_required": (
        "This is a person-shaped door and this credential has nobody behind it (an agent "
        "or organization key). Run `dailybot login`, or use a personal API key that "
        "belongs to you, and retry."
    ),
    # Entitlement
    "task_boards_limit_reached": (
        "Your plan's board limit is already reached. Archive a board or upgrade the plan."
    ),
    # Idempotency
    "idempotency_key_required": (
        "This door requires an idempotency key so a retry cannot duplicate the write. "
        "Pass `--idempotency-key <value>`, or let the CLI generate one."
    ),
    "idempotency_key_payload_mismatch": (
        "That idempotency key was already used with a different body, and this body was "
        "not written. Use a new key — retrying with the same one cannot succeed."
    ),
    "idempotency_in_progress": (
        "An identical call is still running. Wait for it to finish and check the result "
        "before sending another; do not retry in a loop."
    ),
    # Validation and volume
    "insufficient_scope": ("Your credential does not hold the scope this action needs."),
    "invalid_filter_value": "A filter value was rejected by the server.",
    "invalid_identifier": (
        "Not a valid identifier. Pass a task key such as ENG-142 or a uuid; slashes, "
        "dots and query characters are not allowed."
    ),
    "invalid_etag": (
        "That ETag is not a valid entity tag. Use the exact value `views --etag` printed "
        '(quoted, e.g. "abc123"), or pass --fetch-etag.'
    ),
    "preview_not_honoured": (
        "The server answered with a result instead of a preview, so the change may "
        "already have been applied. Check the object's state before doing anything else."
    ),
    "too_many_items": (
        "Too many items in one call. The server caps a bulk payload at 100 items — "
        "split the batch and send it in chunks."
    ),
    "state_in_use": (
        # Two doors answer this code: retiring a column that still holds cards, and
        # restoring a task whose column was retired meanwhile. Name both remedies.
        "The column involved is in use or retired. To retire a column that still holds "
        "tasks, re-run `dailybot plan board state archive` with `--migrate-to <state-uuid>`; to "
        "restore a task whose column was retired, restore the column first with "
        "`dailybot plan board state restore`. `dailybot plan board states <board> --include-archived` "
        "lists the columns."
    ),
    # Attachments
    "attachment_too_large": (
        "That file is larger than this server accepts: 25 MiB for a task attachment with "
        "object storage, 5 MiB for a captioned task upload and for any comment, project "
        "or goal attachment. Compress or split it and attach again."
    ),
    "attachment_storage_unavailable": (
        "This server has no file storage configured, so it cannot accept attachments right "
        "now. Nothing was uploaded; try again later or attach from the web app."
    ),
    "attachment_upload_redirected": (
        "The upload target answered with a redirect, which this CLI never follows for an "
        "upload. Nothing was confirmed; run the command again for a fresh upload target."
    ),
    "attachment_upload_target_refused": (
        "The server returned an upload target that is not https, so the file was not sent. "
        "Nothing was confirmed; report this to support@dailybot.com."
    ),
    "attachment_upload_failed": (
        "Storage refused the upload, so the attachment was not confirmed. Run the command "
        "again; a new upload target is issued each time."
    ),
    "attachment_download_failed": (
        "Storage refused the download, so nothing was written. The signed link may have "
        "expired: run the command again for a fresh one."
    ),
    "attachment_download_redirected": (
        "The download pointed at an unexpected place, so it was not followed and nothing "
        "was written. Try again, or download it from the web app."
    ),
    "bulk_dry_run_unsupported": (
        "This server cannot preview a bulk call yet, so nothing was sent for real and "
        "nothing changed. Check the batch yourself and run it without --dry-run."
    ),
    "column_too_large": (
        "That column holds too many tasks to return in one read. List them page by page "
        "with `dailybot plan board tasks <board>`."
    ),
    # Delta
    "delta_window_expired": (
        "That cursor is older than the server's 7-day delta window and will never be "
        "accepted again. Read the board snapshot to get a fresh cursor and resume from "
        "there — do not send this one again."
    ),
    # Isolation: 404 for anything invisible, never 403. Saying "permission" here
    # would both mislead and disclose that the object exists. Membership-private
    # projects/boards report the same way — treat 404 as not visible, not not allowed.
    "not_found": (
        "Not found or not visible to you. Check the identifier, invite status, or it may "
        "belong to another organization."
    ),
    "form_response_change_state_forbidden": (
        "You don't have permission to change the state of this submission. "
        "The form's audience may restrict transitions to specific users / teams. "
        "Ask the form owner."
    ),
    "final_state_locked": (
        "This response is in the final workflow state and the form doesn't allow "
        "reopening. Ask the form owner to enable `allow_reopen_from_final_state`."
    ),
    "form_response_delete_forbidden": (
        "You can't delete this response (you're not the author, form owner, or org admin)."
    ),
    "user_can_not_see_form_responses": (
        "You don't have permission to read responses on this form."
    ),
    "form_response_not_found": "Response not found.",
    "form_does_not_exists": "Form not found.",
    "payload_too_large": "Payload too large.",
    "no_valid_team": "Team not found. Check `dailybot team list`.",
    "no_valid_users": (
        "Empty receiver set — `--to` or `--team` must resolve to at least one valid receiver."
    ),
    "no_users_found": "Some users not found or duplicated.",
    # Check-in response lifecycle
    "user_is_not_a_followup_member": "You're not a participant in this check-in.",
    "responses_not_allowed_on_inactive_followup": (
        "This check-in is inactive — responses aren't allowed."
    ),
    "previous_responses_are_not_allowed": (
        "Backfilling past responses is disabled for this check-in."
    ),
    "future_responses_are_not_allowed": ("Future-dated responses are disabled for this check-in."),
    "followup_not_allow_responses_before_trigger_time": (
        "It's too early — this check-in isn't open yet (before its trigger time)."
    ),
    "not_valid_followup_uuid": "Invalid check-in UUID.",
    "template_questions_version_conflict": (
        "The check-in's questions changed since you fetched them. Re-run and try again."
    ),
    "response_date_format_is_invalid": "Invalid date. Use YYYY-MM-DD.",
    # Forms & check-ins authoring (create/edit/questions/responses)
    "invalid_question_type": (
        "Invalid question type. Use one of: text, multiple_choice, boolean, numeric "
        "(forms also take file)."
    ),
    "multiple_choice_requires_options": (
        "Multiple-choice questions need at least one option (--options)."
    ),
    "question_label_required": "Question text is required.",
    "short_question_required": (
        'Each question needs a report title. Pass --short-question "<title>", or '
        "--ai-short-question to let Dailybot generate it."
    ),
    "questions_limit_exceeded": "Too many questions (the limit is 50).",
    "questions_required": (
        "At least one question is required. Seed questions with --questions-file or --interactive."
    ),
    "invalid_question_data": "A question payload is malformed. Check the question fields.",
    "form_name_required": "A name is required.",
    "invalid_schedule_days": ("Schedule days must be integers 0-6 (0=Sunday .. 6=Saturday)."),
    "invalid_schedule_time": "Schedule time must be in HH:MM format (e.g. 09:00).",
    "invalid_timezone": "Unknown timezone. Use an IANA name (e.g. America/New_York).",
    "checkin_permission_denied": (
        "Your role doesn't allow authoring check-ins. Ask an admin or manager. "
        "The CLI acts within your role and can't elevate."
    ),
    "paid_plan_required": "Organization Labels require a paid plan with Feature.LABELS enabled.",
    "feature_not_available": "Organization Labels are not available on this plan.",
    "feature_temporarily_read_only": (
        "Tasks writes are temporarily switched off for everyone while Dailybot works on "
        "something. Reads still answer. This is an incident lever, not your permissions "
        "or your plan — wait and retry rather than changing anything."
    ),
    "guest_not_allowed": "Guests cannot manage organization Labels.",
    "duplicate_name": "A label with this name already exists.",
    "archived_label_not_assignable": "This label is archived and cannot be assigned.",
    "permission_denied": "You don't have permission for this Labels action.",
    "form_edit_forbidden": (
        "You don't have permission to edit this form (you're not the owner or an admin). "
        "The CLI acts within your role and can't elevate."
    ),
    "form_response_view_all_forbidden": (
        "Only admins/owners can list everyone's responses (--all / --user). "
        "Without them you see only your own. The CLI acts within your role."
    ),
    "form_response_edit_forbidden": (
        "You can only edit your own response unless you're the form owner or an admin. "
        "The CLI acts within your role and can't elevate."
    ),
    "form_not_found": "Form not found.",
    "form_name_too_short": "Form name is too short (minimum 3 characters).",
    # Form configuration (workflow / permissions / approval / command)
    "workflow_requires_states": (
        'A workflow needs at least one state. Pass --state "Label:#color" (or '
        "--no-workflow to turn states off)."
    ),
    "invalid_workflow_state": (
        'Invalid workflow state. Use --state "Label:#color" with a non-empty label and a hex color.'
    ),
    "invalid_permission_audience": (
        "Invalid permission audience. Use everyone / owner_and_admins, or restricted "
        "with at least one user/team."
    ),
    "invalid_approvers": "Invalid approvers. Name at least one user or team to approve.",
    "invalid_command": (
        "Invalid --command. Use 1-31 chars: lowercase letters, digits, '-' or '_', "
        "starting with a letter or digit."
    ),
    "command_already_exists": (
        "That ChatOps command is already used by another form. Pick a different --command."
    ),
    "checkin_not_found": "Check-in not found.",
    "question_not_found": "Question not found on this form or check-in.",
    # Question reorder validation
    "question_uuids_required": "Reorder needs the list of question UUIDs to order.",
    "question_uuids_incomplete": (
        "Reorder must include ALL of the resource's question UUIDs, not a subset."
    ),
    "question_uuids_duplicate": "Reorder has a duplicate question UUID — list each one once.",
    "invalid_question_variations": (
        "Invalid question variations. Pass up to 10 non-empty alternate phrasings."
    ),
    # invalid_question_logic is intentionally NOT mapped: the server's detail names
    # the offending operator/target and lists the valid values for the question
    # type, which is more actionable than any generic message we could substitute.
    "anonymous_irreversible": (
        "An anonymous check-in cannot be made non-anonymous. Create a new check-in "
        "if you need non-anonymous responses."
    ),
    "report_channel_not_found": (
        "Report channel not found — run `dailybot channels list` to see the "
        "channels available in your organization."
    ),
    "too_many_report_channels": "Too many report channels — the limit is 3.",
    "checkin_requires_participant": (
        "A check-in must have at least one participant (a team or a person). "
        "Add --user and/or --team."
    ),
    # Check-in configuration validation
    "unknown_field": (
        "The server rejected an unrecognized field. Update the CLI "
        "(`dailybot upgrade`) — this build sent a field the API doesn't accept yet."
    ),
    "invalid_start_on": "Invalid start date. Use YYYY-MM-DD.",
    "invalid_end_on": "Invalid end date. Use YYYY-MM-DD.",
    "invalid_frequency_type": (
        "Invalid --frequency. Only 'weekly' is accepted; for monthly or custom "
        "cadences use --frequency-advanced (monthly / custom, with --cron for custom)."
    ),
    "invalid_frequency": "Invalid --every. Must be an integer >= 1.",
    "invalid_reminder_count": "Invalid --reminders. Must be an integer 0-5.",
    "invalid_reminder_interval": "Invalid --reminder-interval. Must be 0-60 minutes.",
    "invalid_reminder_condition": (
        "Invalid --reminder-condition. Use smart_frequency or fixed_frequency."
    ),
    "invalid_privacy": "Invalid --privacy value. See `dailybot checkin config --help`.",
    "invalid_time_for_report": "Invalid --report-time. Use HH:MM.",
    "invalid_reminder_tone": "Invalid --reminder-tone. Use standard or persuasive.",
    "invalid_max_clarifying_questions": "Invalid --max-clarifying. Must be an integer 0-5.",
    "intelligence_requires_smart_checkin": (
        "AI features need smart mode. Enable --smart before --intelligence, and "
        "--intelligence before --max-clarifying."
    ),
    "invalid_frequency_cron": (
        "Invalid --cron. Use a 5-field cron expression (e.g. '0 9 * * 1,3,5')."
    ),
    "invalid_frequency_advanced": (
        "Invalid --frequency-advanced. Use disabled, monthly, or custom."
    ),
    # Plan gating & capability (403) — dispatched on `code`, some augmented with
    # `extra` (upgrade_url, required/current role) in exit_for_api_error.
    "plan_upgrade_required": (
        "This action requires a paid Dailybot plan. On the free plan the CLI can "
        "only submit agent reports and emails, check agent messages and health, "
        "read your own profile, and view today's pending check-ins."
    ),
    "plan_free_api_keys_forbidden": (
        "API keys aren't available on the free plan. Run `dailybot login` to use a "
        "personal session instead, or upgrade your plan."
    ),
    "plan_missing_core_api_integrations": (
        "Your organization's plan doesn't include this API capability. Enable the "
        "required integration or upgrade your plan."
    ),
    "api_key_owner_inactive": (
        "The API key's owner account is inactive. Rotate the key or contact an org admin."
    ),
    "insufficient_role": "Your role doesn't allow this action.",
    "member_in_scope_required": (
        "This action needs a target user in your organization. Pick a valid member."
    ),
    # Validation (400)
    "target_user_inactive": "That user is inactive. Choose an active user.",
    "invalid_sort": "That sort is not one the API offers. Pick one of the allowed fields.",
    "user_inactive": (
        "That person is inactive in this organization and cannot be given new work. "
        "Choose an active person (history and existing assignments are kept)."
    ),
    "search_query_too_long": (
        "Search term is too long (maximum 256 characters). Shorten it and try again."
    ),
    "guest_user_required": (
        "This form requires guest submitter info. "
        "Add --guest-name and --guest-email to your command."
    ),
    "invalid_filter": "Unknown --filter value. Use: all, public, approval, workflow, archived.",
    "invalid_owner_user_id": "Invalid --owner UUID format.",
    "too_many_owner_user_ids": "Too many --owner UUIDs (max 50). Narrow your filter.",
    "invalid_order": "Unknown --order value. Use: alphabetical, recent, total (forms) or recent, oldest (responses).",
    "invalid_submission_sources": (
        "Unknown --source value. Use: member, anonymous, automation, public (comma-separated)."
    ),
    "invalid_submitter_user_id": "Invalid --submitter UUID format.",
    "too_many_submitter_user_ids": "Too many --submitter UUIDs (max 50).",
    "invalid_flow_status": "Unknown --flow-status value. Use: pending, approved, denied.",
    "invalid_date_range": (
        "Invalid date. Use YYYY-MM-DD, and make sure the start date is on or before the end date."
    ),
    "invalid_user_identifier": (
        "--user only accepts a user UUID, not an email or a name. "
        "Run 'dailybot user list' to find it."
    ),
    # Rate limiting (429)
    "free_plan_daily_limit_exceeded": (
        "You've reached today's free-plan limit for this action. Wait for it to reset "
        "or upgrade your plan."
    ),
    # Returned by every admin-only endpoint (kudos org, webhooks, team member
    # management, followup create, chat send-as-user). Keep it generic — a
    # command with a more specific hint overrides it (see chat send).
    "org_admin_required": (
        "This action requires organization admin privileges. Run it with an admin "
        "account, or set an org admin's API key with `dailybot config key=<API_KEY>`."
    ),
    "invalid_kudos_filter": (
        "Invalid --filter. Use `received` or `given` (KUDOS_RECEIVED / KUDOS_GIVEN also accepted)."
    ),
    "send_as_user_conflict": (
        "--send-as-user can't be combined with --bot-name / --bot-icon-url / --bot-icon-emoji."
    ),
    "send_as_user_invalid_uuid": "Invalid UUID for --send-as-user.",
    "send_as_user_not_found": "User not found in your organization (must be active).",
    # Interactive buttons (POST /v1/send-message/) — prefer server detail when
    # present; these are fallbacks for older backends that omit detail.
    "button_link_and_callback_conflict": (
        "A link button can't carry a callback. Use button_type=interactive for callbacks."
    ),
    "button_callback_conflict": (
        "An interactive button can set at most one of callback_url, callback_form, "
        "callback_command, callback_prompt, or callback_workflow."
    ),
    "button_callback_url_invalid": "Invalid callback_url (must be https, ≤2048 chars).",
    "button_modal_body_invalid": (
        "Invalid modal_body. Check block types, unique input names, size limits, "
        "and that input modals include callback_url or callback_workflow."
    ),
    "button_callback_form_not_found": (
        "callback_form did not resolve to a form in your organization."
    ),
    "button_callback_command_invalid": (
        "Invalid callback_command (≤200 chars; the legacy 'prompt:' prefix is rejected "
        "— use callback_prompt)."
    ),
    "button_callback_prompt_invalid": ("Invalid callback_prompt (required, ≤2000 chars)."),
    "button_callback_workflow_not_found": (
        "callback_workflow did not resolve to an active api_trigger workflow in your org."
    ),
    "button_response_invalid": (
        "Invalid button response (message ≤2000; nested buttons depth ≤3, ≤25/level)."
    ),
    "button_callback_auth_invalid": (
        "Invalid callback_auth (bearer / basic / custom_header; only with callback_url)."
    ),
    "buttons_count_out_of_range": "A message can carry at most 25 buttons.",
    # Workflow trigger (POST /v1/workflows/<uuid>/trigger/)
    "workflow_not_triggerable": (
        "This workflow's trigger type isn't 'api_trigger' (set it in the automations "
        'builder to "When triggered via API or button") or the workflow is inactive.'
    ),
    "workflow_trigger_payload_invalid": (
        "--payload must be a JSON object and serialize to at most 8 KiB."
    ),
    "workflow_execute_not_allowed": ("You don't have permission to execute this workflow."),
    "workflow_frozen": (
        "This workflow is frozen on your organization's plan. Upgrade or unfreeze it "
        "in the automations builder."
    ),
}


class InteractiveAbort(Exception):
    """Raised when the user cancels an interactive prompt (e.g. Esc)."""


UUID_PATTERN: re.Pattern[str] = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
    re.IGNORECASE,
)


def validate_user_filter(value: str | None) -> None:
    """Reject a non-UUID ``--user`` filter before it reaches the API.

    The response-listing endpoints accept only a UUID here. Checking locally
    turns a round-trip and a 400 into an immediate, actionable message.
    """
    if value is None:
        return
    if not UUID_PATTERN.match(value):
        print_error(ERROR_CODE_MESSAGES["invalid_user_identifier"])
        raise SystemExit(1)


def require_auth() -> DailyBotClient:
    """Ensure a login session or API key exists and return a client.

    User-scoped endpoints accept either a Bearer login token or an org API key,
    so this helper succeeds under either credential and only fails when neither
    is present.
    """
    if get_agent_auth() is None:
        print_error("Not authenticated. Run: dailybot login or set DAILYBOT_API_KEY")
        raise SystemExit(EXIT_NOT_AUTHENTICATED)
    return DailyBotClient()


def emit_json(data: Any) -> None:
    """Print machine-readable JSON to stdout."""
    click.echo(json.dumps(data))


def emit_json_error(message: str, status: int) -> None:
    """Print a machine-readable error object to stdout."""
    emit_json({"error": message, "status": status})


# Codes whose `extra.parameter` names what to fix, and how a parameter maps to a command-line flag.
_PARAMETER_CODES: frozenset[str] = frozenset(
    {"invalid_schedule", "unknown_notification_kind", "unknown_field", "channel_not_found"}
)
_PARAMETER_FLAGS: dict[str, str] = {
    "weekdays": "--weekdays",
    "weekday": "--weekdays",
    "time": "--time",
    "timezone": "--timezone",
    "channel": "--channel",
    "kind": "--kind",
    "scope": "--scope",
    "name": "--name",
    "email_recipients": "--email-to",
    "owner": "--owner",
    "lead": "--lead",
    "user": "--user",
    "collaborators": "--user",
    "participants": "--user",
}
_LIMIT_CODES: frozenset[str] = frozenset(
    {"notification_routes_limit_reached", "report_schedules_limit_reached"}
)
_MAX_UUIDS_SHOWN: int = 3


def _uuid_list(uuids: list[Any]) -> str:
    """The first few uuids, then how many more."""
    shown: str = ", ".join(str(u) for u in uuids[:_MAX_UUIDS_SHOWN])
    more: str = f" (+{len(uuids) - _MAX_UUIDS_SHOWN} more)" if len(uuids) > _MAX_UUIDS_SHOWN else ""
    return f"{shown}{more}"


def with_upgrade_url(message: str, extra: dict[str, Any]) -> str:
    """Append the server's ``upgrade_url`` (when it sent one) to a paywall message."""
    upgrade_url: Any = extra.get("upgrade_url")
    if isinstance(upgrade_url, str) and upgrade_url.strip():
        return f"{message} Upgrade at: {upgrade_url.strip()}"
    return message


def _augment_code_message(base: str, code: str, extra: dict[str, Any]) -> str:
    """Enrich a code's base message with machine-readable `extra` context."""
    if code == "plan_upgrade_required":
        return with_upgrade_url(base, extra)
    elif code == "insufficient_role":
        required: Any = extra.get("required_role")
        current: Any = extra.get("current_role")
        if required or current:
            detail_bits: str = ""
            if required:
                detail_bits += f" Required role: {required}."
            if current:
                detail_bits += f" Your role: {current}."
            return f"{base}{detail_bits}"
    elif code == "reaction_limit_reached":
        limit: Any = extra.get("limit")
        if isinstance(limit, int):
            return f"{base} The limit is {limit} different emojis per person."
    elif code in _LIMIT_CODES:
        org_limit: Any = extra.get("limit")
        if isinstance(org_limit, int):
            return f"{base} The limit is {org_limit}; delete one first."
    elif code in _PARAMETER_CODES:
        parameter: Any = extra.get("parameter")
        if isinstance(parameter, str) and parameter:
            flag: str | None = _PARAMETER_FLAGS.get(parameter)
            return f"{base} Check {flag}." if flag else f"{base} Field: {parameter!r}."
    elif code == "route_scope_not_org_visible":
        offenders: Any = extra.get("uuids")
        if isinstance(offenders, list) and offenders:
            return f"{base} Not visible to everyone ({len(offenders)}): {_uuid_list(offenders)}."
    elif code == "invalid_sort":
        allowed: Any = extra.get("allowed")
        if isinstance(allowed, list) and allowed:
            return (
                f"{base} Allowed: {', '.join(str(a) for a in allowed)} (prefix with - to reverse)."
            )
    elif code == "user_inactive":
        bits: list[str] = []
        named: Any = extra.get("parameter")
        if isinstance(named, str) and named:
            flag_used: str | None = _PARAMETER_FLAGS.get(named)
            bits.append(f"Check {flag_used}." if flag_used else f"Field: {named!r}.")
        inactive: Any = extra.get("uuids")
        if isinstance(inactive, list) and inactive:
            bits.append(f"Inactive ({len(inactive)}): {_uuid_list(inactive)}.")
        return " ".join([base, *bits])
    return base


# --- Tasks credential guidance ---------------------------------------------
#
# The six doors defined relative to *the calling user*. A bare organization API
# key is an organization with nobody to be, so none of them has an answer for it.
#
# Historically this refused in TWO shapes — `400 actor_required` from the service
# on `me/tasks/`, and `403 insufficient_scope` from the permission layer on the
# other five (AGENT_SURFACE.md D-1). The plan's live probe measured all six
# answering `403 insufficient_scope` uniformly, so the divergence appears fixed
# upstream. Both shapes are still handled: the CLI ships to users whose server we
# do not control, and a fix present on one instance may not be deployed on another.
PERSON_SHAPED_TASKS_DOORS: frozenset[str] = frozenset(
    {
        "me/tasks",
        "me/tasks/counts",
        "me/recents",
        "me/activity-cursor",
        "inbox",
        "inbox/unread-count",
        "me/notifications",
        "me/briefing",
    }
)

# The machine-readable vocabulary the Tasks family can return. Kept as an explicit
# set so a test can assert every one of them has a message, rather than trusting
# that nobody forgot one.
TASKS_ERROR_CODES: frozenset[str] = frozenset(
    {
        "invalid_schedule",
        "unknown_notification_kind",
        "unknown_field",
        "channel_not_found",
        "platform_not_connected",
        "route_scope_not_org_visible",
        "user_inactive",
        "invalid_sort",
        "notification_routes_limit_reached",
        "report_schedules_limit_reached",
        "not_implemented",
        "throttled",
        "task_archived",
        "project_name_conflict",
        "milestone_not_on_project",
        "credential_absent",
        "credential_malformed",
        "credential_expired",
        "invalid_credentials",
        "token_not_valid",
        "actor_required",
        "insufficient_scope",
        "guest_not_allowed",
        "plan_upgrade_required",
        "task_boards_limit_reached",
        "feature_temporarily_read_only",
        "idempotency_key_required",
        "idempotency_key_payload_mismatch",
        "idempotency_in_progress",
        "invalid_filter_value",
        "too_many_items",
        "state_in_use",
        "delta_window_expired",
        "not_found",
        "attachment_too_large",
        "attachment_storage_unavailable",
        "attachment_upload_redirected",
        "attachment_upload_target_refused",
        "attachment_upload_failed",
        "attachment_download_redirected",
        "attachment_download_failed",
        "column_too_large",
        "bulk_dry_run_unsupported",
    }
)

_PERSON_SHAPED_GUIDANCE: str = (
    "This door answers for a person, and this credential has nobody behind it (an "
    "agent or organization key). Run `dailybot login`, or use a personal API key "
    "that belongs to you, and retry."
)

# Every non-guest member holds `tasks:admin`, on a login session and on their own
# personal API key alike. Only a credential with nobody behind it (an agent or
# organization key) cannot — so the fix is a person, never an admin grant.
_ADMIN_SCOPE_GUIDANCE: str = (
    "This key cannot change Tasks structure. Either it is an agent or organization key, "
    "which can never hold `tasks:admin` (use `dailybot login` or a personal API key that "
    "belongs to you), or it is a personal key whose own scopes are narrower (for example "
    "read-only); widen or remove that key's Tasks scopes, or use `dailybot login`. Guests are "
    "refused either way; that is a role limit."
)


def is_person_shaped_refusal(exc: APIError, *, door: str | None = None) -> bool:
    """Is this refusal the "you are not a person" condition, in either shape?

    ``door`` is the Tasks door being called, without the ``/v1/plan/`` prefix.
    It is required to disambiguate: ``insufficient_scope`` on ``boards`` is a
    genuine scope problem, while the same code on ``inbox`` is this condition
    wearing the permission layer's clothes.
    """
    if exc.code == "actor_required":
        return True
    if exc.code == "insufficient_scope" and door is not None:
        return door.strip("/") in PERSON_SHAPED_TASKS_DOORS
    return False


# New organization API keys start with no Tasks scopes; they are granted to the key
# itself. Said once here so every Tasks refusal on a key reads the same.
_KEY_WITHOUT_TASKS_SCOPES_GUIDANCE: str = (
    "Refused{scope}. Either your role does not allow this action (some need an organization "
    "admin or manager, or a team admin, for example deleting a label), or the key is an agent "
    "or organization key without Tasks scopes (an organization admin grants them to the key, "
    "or write to support@dailybot.com). A personal API key acts as you and needs no grant; "
    "`dailybot login` works for your own account too."
)


def resolve_error_message(
    exc: APIError, *, door: str | None = None, tasks_surface: bool = False
) -> str:
    """The user-facing message for an ``APIError``, dispatched on ``code``.

    Never branches on the English ``detail`` (``AGENTS.md`` rule 10): prose is not
    a control surface. An unknown code falls back to the server's own detail,
    which is better than inventing a guess about what it meant.
    """
    if is_person_shaped_refusal(exc, door=door):
        return _PERSON_SHAPED_GUIDANCE
    if exc.code == "plan_upgrade_required" and (tasks_surface or door is not None):
        # Two things this must not get wrong. The shared message enumerates the
        # free-plan AGENT allowlist (reports, emails, health, pending check-ins) —
        # true, and about a different product surface. And the code says "upgrade",
        # but the gate is a per-organization **rollout**, not a plan scope: Tasks is
        # deliberately absent from the plan's feature set, so upgrading alone may
        # change nothing. The server names both remedies; so do we.
        upgrade: Any = (exc.extra or {}).get("upgrade_url")
        message: str = (
            "Dailybot Plan (Tasks) is not enabled for this organization. It is switched on per "
            "organization, so this is not a credential or role problem and signing in "
            "again will not change it: ask a workspace admin to enable Tasks, or upgrade "
            "the plan. `dailybot plan tasks entitlements` reports the current state and the "
            "reason without refusing."
        )
        return f"{message} Upgrade at: {upgrade}" if upgrade else message
    if exc.code == "guest_not_allowed":
        # The pre-existing message for this code is Labels-specific and stays as it
        # is; here the distinction that matters is WHICH fix applies. A scope
        # refusal is fixed by changing credential, this one only by changing role.
        return (
            "Guest accounts cannot use this door. This is a role limit, not a credential "
            "problem — ask an organization admin to change your role."
        )
    if exc.code == "insufficient_scope":
        required: Any = (exc.extra or {}).get("required_scope")
        if required == "tasks:admin":
            # Open-org Tasks: every non-guest member already holds tasks:admin.
            # A signed-in refusal is almost always a guest (or another role without
            # structure access) — never "ask an admin to grant admin". Keys still
            # cannot store the scope at all.
            if get_person_token() is not None:
                return (
                    "Your account cannot change Tasks structure. Guests are refused; every "
                    "non-guest member can create and manage goals, projects, boards and "
                    "memberships. This is a role limit, not a credential problem — signing "
                    "in again will not change it. If you are a guest, ask an organization "
                    "admin to change your role."
                )
            return _ADMIN_SCOPE_GUIDANCE
        if tasks_surface and get_person_token() is None:
            # No login session: a personal key refused for its person's role, or an
            # agent/organization key without Tasks scopes. The CLI cannot tell which.
            scope: str = f" (it needs `{required}`)" if required else ""
            return _KEY_WITHOUT_TASKS_SCOPES_GUIDANCE.format(scope=scope)
        if required:
            return (
                f"Your credential is missing the `{required}` scope. Scopes do not nest — "
                f"`tasks:write` alone cannot read. Use a credential that holds `{required}`."
            )
    base: str | None = ERROR_CODE_MESSAGES.get(exc.code) if exc.code else None
    if base is None:
        return exc.detail
    return _augment_code_message(base, exc.code or "", exc.extra or {})


# Status -> exit code for a Tasks write refusal. Extracted because the same
# literal `SystemExit(4 if status in (401, 403) else 1)` was copied into four
# command modules and disagreed with both `exit_for_api_error` and the exit table
# published in `docs/API_REFERENCE.md`: a 401 exited 4 (so an agent that re-logins
# on 3 saw a permission error), and a 404 exited 1 (so "invisible" became
# indistinguishable from a generic failure).
_TASKS_WRITE_EXIT_BY_STATUS: dict[int, int] = {
    # 400 is `too_many_items` / `invalid_filter_value`: the caller sent something
    # the door rejects. `exit_for_api_error` already returns 2 for a 400 on the
    # read path; leaving it unmapped here made the same refusal exit 1 on a write,
    # so an agent branching on 2 for bad input mis-handled every Tasks write.
    400: EXIT_USAGE_ERROR,
    401: EXIT_NOT_AUTHENTICATED,
    402: EXIT_PERMISSION_DENIED,
    403: EXIT_PERMISSION_DENIED,
    404: EXIT_NOT_FOUND,
    409: EXIT_PERMISSION_DENIED,
    # Saved-view saves: 412 means the views changed since the ETag was read (re-read,
    # then decide), 428 means no If-Match was sent (a malformed call).
    412: EXIT_PERMISSION_DENIED,
    428: EXIT_USAGE_ERROR,
    429: EXIT_RATE_LIMITED,
    # The writes kill switch. It is transient by design, so it shares the exit code
    # that already means "back off and retry" rather than the one that means
    # "refused, do not retry" — the `code` is what distinguishes the cause. Left
    # unmapped it exited 1, and an agent reading an unknown failure retries hard
    # against a system someone has deliberately put into read-only.
    503: EXIT_RATE_LIMITED,
}


def tasks_write_exit_code(exc: APIError) -> int:
    """Exit code for a Tasks write refusal, matching the documented table."""
    return _TASKS_WRITE_EXIT_BY_STATUS.get(exc.status_code, 1)


# Ceiling on a JSON input file (`-f` batch, views, filters). The largest real
# payload is a 100-item bulk batch, far below this; the cap exists so `-f /dev/zero`
# or a runaway pipe ends as an error instead of exhausting memory.
MAX_JSON_INPUT_CHARS: int = 5 * 1024 * 1024


def load_json_input(handle: Any) -> Any:
    """Parse a JSON input file, reading no more than `MAX_JSON_INPUT_CHARS`.

    Raises ``ValueError`` (the callers' existing JSON-error path) when the input
    is too large or not JSON.
    """
    text: str = handle.read(MAX_JSON_INPUT_CHARS + 1)
    if len(text) > MAX_JSON_INPUT_CHARS:
        raise ValueError(f"the input is larger than {MAX_JSON_INPUT_CHARS // (1024 * 1024)} MiB")
    return json.loads(text)


def rows_of(data: Any) -> list[dict[str, Any]]:
    """The rows of a Tasks collection, whether it arrives as a list or a paginated envelope."""
    if isinstance(data, list):
        return [row for row in data if isinstance(row, dict)]
    if isinstance(data, dict) and isinstance(data.get("results"), list):
        return [row for row in data["results"] if isinstance(row, dict)]
    return []


def retry_after_seconds(exc: APIError) -> int | None:
    """Whole seconds to wait after a 429: the body's `extra.retry_after`, else the header's."""
    if exc.status_code != 429:
        return None
    from_body: Any = (exc.extra or {}).get("retry_after")
    if isinstance(from_body, (int, float)) and not isinstance(from_body, bool):
        return max(int(from_body), 0)
    return max(int(exc.retry_after), 0) if exc.retry_after is not None else None


def _throttle_hint(exc: APIError, wait: int | None) -> str:
    """The one wait hint a 429 gets: the exact seconds when known, else a generic nudge."""
    if exc.status_code != 429:
        return ""
    return f" Try again in {wait}s." if wait is not None else " Wait a few seconds, then try again."


def exit_for_tasks_error(
    exc: APIError,
    json_mode: bool,
    *,
    door: str | None = None,
    envelope_extra: dict[str, Any] | None = None,
) -> NoReturn:
    """Surface a Tasks refusal and exit with the documented code.

    ``envelope_extra`` adds fields to the ``--json`` error envelope, for a refusal that
    happened after part of the command already succeeded (say what was left in place).

    Honours ``--json`` on every path: an agent parsing stdout must not get an
    empty stream with prose on stderr just because the failure was a refusal
    rather than a success.
    """
    # `tasks_surface=True` unconditionally: this function is only reachable from a
    # Tasks command module, and `door` is set by just the three person-shaped ones.
    message: str = resolve_error_message(exc, door=door, tasks_surface=True)
    code: int = (
        EXIT_NOT_AUTHENTICATED
        if is_person_shaped_refusal(exc, door=door)
        else tasks_write_exit_code(exc)
    )
    wait: int | None = retry_after_seconds(exc)
    if json_mode:
        emit_json(
            {
                "status": "error",
                "code": exc.code,
                "detail": exc.detail,
                "message": message,
                **({"extra": exc.extra} if exc.extra else {}),
                **({"retry_after": wait} if wait is not None else {}),
                **(envelope_extra or {}),
            }
        )
    else:
        print_error(f"{message}{_throttle_hint(exc, wait)}")
    raise SystemExit(code)


# Agent self-registration and claim (API contract rev 1). Scoped to agent commands
# (looked up only by `agent_error_message`), because generic names such as
# `missing_fields` or `invalid_answer` could mean something else on another surface.
# `challenge_expired` is retried once by `agent register` before it reaches the user.
REGISTRATION_CODE_MESSAGES: dict[str, str] = {
    "missing_fields": "The registration request was missing required fields. Run `dailybot upgrade`, then try again.",
    "invalid_answer": (
        "The registration challenge answer was not a number. This CLI may be too old for "
        "the server: run `dailybot upgrade`, then try again."
    ),
    "challenge_invalid": "The registration challenge was not recognized. Run the command again to get a new one.",
    "challenge_used": (
        "That registration challenge was already used (every attempt consumes it). Run the "
        "command again to get a new one."
    ),
    "challenge_expired": "The registration challenge expired. Run the command again to get a new one.",
    "answer_incorrect": (
        "The registration challenge answer was rejected. This CLI may be too old for the "
        "server: run `dailybot upgrade`, then try again."
    ),
    "reason_too_short": "The registration reason is too short (at least 20 characters).",
    "reason_echoes_instruction": (
        "The registration reason repeats the challenge instruction. Describe why the agent is registering."
    ),
    "registration_rate_limited": "Rate limited: too many registration attempts.",
    "claim_token_unavailable": (
        "No claim link is available: the organization was already claimed or the link "
        "expired. A new link cannot be issued yet."
    ),
}


# Agent commands run on agent keys, where these two codes mean something narrower than
# on a person's session (API contract rev 1: a self-registered key is least-privilege
# on every plan, and an org admin can delete the agent behind it).
_INVALID_CREDENTIALS_CODE: str = "invalid_credentials"
_API_KEY_CREDENTIAL: str = "api_key"
AGENT_CODE_MESSAGES: dict[str, str] = {
    "plan_upgrade_required": (
        "This credential is not allowed to do that. On the free plan, and with a "
        "self-registered agent key on any plan, agent commands are limited to agent "
        "reports, health and messages; `agent email` and `agent webhook` are not included."
    ),
    "invalid_credentials": (
        "This agent key was rejected. An org admin may have deleted the agent, or the "
        "key belongs to another server (`dailybot env show`). Rotate the key or run "
        "`dailybot login`."
    ),
}


def agent_error_message(exc: APIError) -> str:
    """The user-facing message for an agent command's ``APIError``.

    Dispatches on ``code`` (agent-specific copy first, then registration, then the
    shared map); an unknown or absent code falls back to the server's ``detail``. The
    agent-key copy for ``invalid_credentials`` is used only when the refused request
    carried an API key, never for a login session. A 429 gets the wait hint.
    """
    code: str | None = exc.code
    base: str | None = None
    if code:
        agent_copy: str | None = AGENT_CODE_MESSAGES.get(code)
        if code == _INVALID_CREDENTIALS_CODE and exc.credential != _API_KEY_CREDENTIAL:
            agent_copy = None
        base = agent_copy or REGISTRATION_CODE_MESSAGES.get(code) or ERROR_CODE_MESSAGES.get(code)
    message: str = (
        _augment_code_message(base, code, exc.extra or {}) if base and code else exc.detail
    )
    return f"{message}{_throttle_hint(exc, retry_after_seconds(exc))}"


# 401 codes of the device-flow session (DEVICE_FLOW_WIRE §4, CONTRACT_SESSION §7)
# whose message replaces the generic "Session expired" line.
SESSION_401_CODES: frozenset[str] = frozenset(
    {
        "session_revoked",
        "session_migrated",
        "refresh_token_expired",
        "access_token_expired",
        "user_disabled",
    }
)


def exit_for_api_error(
    exc: APIError,
    json_mode: bool,
    *,
    code_overrides: dict[str, str] | None = None,
) -> NoReturn:
    """Map API failures to user-facing messages and process exit codes.

    Dispatches strictly on the machine-readable ``code`` (never on ``detail``
    text); falls back to the status-code-based message when ``code`` is absent
    (older backends).

    ``code_overrides`` lets a command replace the shared message for a code the
    server reuses across surfaces. ``invalid_workflow_state`` means "malformed
    --state definition" when authoring a form and "this form has no workflow"
    when filtering its responses; only the calling command can tell them apart.
    """
    code: str | None = getattr(exc, "code", None)
    extra: dict[str, Any] = getattr(exc, "extra", {}) or {}
    if code == PAYWALL_CODE:
        # The server says the plan does not allow this: re-read the effective tier
        # so the cache matches (throttled; the local short-circuit just read it).
        refresh_cached_tier(_signed_in_org_uuid())
    mapped_message: str | None = ERROR_CODE_MESSAGES.get(code) if code else None
    if mapped_message and code:
        mapped_message = _augment_code_message(mapped_message, code, extra)
    if code and code_overrides and code in code_overrides:
        mapped_message = code_overrides[code]

    if exc.status_code == 401:
        # The session codes name why the session ended; any other 401 keeps today's text.
        message: str = (
            mapped_message
            if code in SESSION_401_CODES and mapped_message
            else "Session expired. Run: dailybot login"
        )
        exit_code: int = EXIT_NOT_AUTHENTICATED
        if not json_mode:
            print_error(message)
            print_sign_in_ended(
                text_or_none(extra.get("server_detail")),
                code,
                bool(extra.get("session_cleared")),
            )
            raise SystemExit(exit_code)
    elif exc.status_code == 403:
        message = mapped_message or exc.detail
        exit_code = EXIT_PERMISSION_DENIED
    elif exc.status_code == 404:
        message = mapped_message or exc.detail
        exit_code = EXIT_NOT_FOUND
    elif exc.status_code == 402:
        message = "Form response quota exhausted for your organization."
        exit_code = EXIT_QUOTA_EXHAUSTED
    elif exc.status_code == 406:
        message = "Daily kudos limit reached."
        exit_code = EXIT_PERMISSION_DENIED
    elif exc.status_code == 429:
        retry_after: float | None = getattr(exc, "retry_after", None)
        # A free-plan daily limit has its own code-specific copy; a generic 429
        # falls back to the retry-after message.
        if mapped_message:
            message = mapped_message
        elif retry_after:
            message = f"Rate limit exceeded. Try again in {int(retry_after)}s."
        else:
            message = "Rate limit exceeded. Wait a moment and try again."
        exit_code = EXIT_RATE_LIMITED
    elif exc.status_code == 400:
        message = mapped_message or exc.detail
        exit_code = EXIT_USAGE_ERROR
    elif code == AUTH_BACKEND_UNAVAILABLE_CODE:
        # Transient: the session is fine, the server's sign-in backend is not.
        message = mapped_message or exc.detail
        exit_code = EXIT_RATE_LIMITED
    else:
        message = mapped_message or exc.detail
        exit_code = 1

    if json_mode:
        payload: dict[str, Any] = {"error": message, "status": exc.status_code}
        if code:
            payload["code"] = code
        if exc.detail and exc.detail != message:
            payload["detail"] = exc.detail
        header_wait: float | None = getattr(exc, "retry_after", None)
        if exc.status_code == 429 and header_wait is not None:
            payload["retry_after_seconds"] = int(header_wait)
        if exc.status_code == 401:
            server_detail: str | None = text_or_none(extra.get("server_detail"))
            if server_detail:
                payload["server_detail"] = server_detail
            if extra.get("session_cleared"):
                payload["session_cleared"] = True
        emit_json(payload)
    else:
        print_error(message)
    raise SystemExit(exit_code)


# The cached tier is re-read from `/v1/organization/` at most this often per org, and
# only on a cached-free hit or a paywall code (L37) — never for a paid/unknown tier.
TIER_REFRESH_MIN_INTERVAL_SECS: float = 600.0
PAYWALL_CODE: str = PLAN_UPGRADE_REQUIRED_CODE


def remember_effective_tier(organization: dict[str, Any], org_uuid: str | None) -> str | None:
    """Cache ``plan.effective_tier`` from an organization payload; return it, or ``None``.

    Only a payload for ``org_uuid`` (the signed-in org) is cached: a repo API key may
    resolve to another org. An absent ``plan`` (L43, the field is switched off) leaves
    the cache untouched.
    """
    if not org_uuid or organization.get("uuid") != org_uuid:
        return None
    plan: Any = organization.get("plan")
    tier: Any = plan.get("effective_tier") or plan.get("tier") if isinstance(plan, dict) else None
    if not isinstance(tier, str) or not tier:
        return None
    save_org_plan(org_uuid, tier)
    return tier


def refresh_cached_tier(org_uuid: str | None) -> str | None:
    """Re-read the org's effective tier, within the throttle; ``None`` when unknown.

    Returns the cached tier when it was read recently or the server omits ``plan``,
    and ``None`` when the read fails: a refresh problem never blocks a command.
    """
    if not org_uuid:
        return None
    now: float = time.time()
    last: float | None = get_org_plan_refreshed_at(org_uuid)
    if last is not None and now - last < TIER_REFRESH_MIN_INTERVAL_SECS:
        return get_org_plan(org_uuid)
    try:
        organization: dict[str, Any] = DailyBotClient().get_organization()
    except (APIError, TransportError):
        return None
    mark_org_plan_refreshed(org_uuid, now)
    fresh: str | None = remember_effective_tier(organization, org_uuid)
    return fresh if fresh is not None else get_org_plan(org_uuid)


def _signed_in_org_uuid() -> str | None:
    creds: dict[str, Any] | None = load_credentials()
    value: Any = creds.get("organization_uuid") if creds else None
    return value if isinstance(value, str) and value else None


def refresh_signed_in_org_tier() -> str | None:
    """Re-read the signed-in organization's tier (throttled); ``None`` when unknown."""
    return refresh_cached_tier(_signed_in_org_uuid())


def enforce_plan_access(action: str, *, json_mode: bool = False) -> None:
    """Short-circuit a non-allowlisted command when the active org is known-free.

    Optimization only — it saves a guaranteed-403 roundtrip. The server remains
    the source of truth: when the plan tier is **unknown** (the API hasn't
    exposed it, or no cache yet) this is a no-op and the call proceeds, so a
    stale/absent cache can never *block* a command the server would allow.
    A cached free tier is re-read first (``refresh_cached_tier``): a trial's
    effective tier lets the command through, and a failed read never blocks.
    Allowlisted (agent-scoped / me / org / cli-status) actions never short-circuit.
    """
    if action in FREE_PLAN_ALLOWLIST:
        return
    org_uuid: str | None = _signed_in_org_uuid()
    tier: str | None = get_org_plan(org_uuid)
    if tier is None or tier.lower() not in FREE_PLAN_TIERS:
        return
    tier = refresh_cached_tier(org_uuid)
    if tier is not None and tier.lower() in FREE_PLAN_TIERS:
        # Reuse the Task 2 upgrade-message renderer + exit code (no second renderer).
        exit_for_api_error(
            APIError(403, "This action requires a paid plan.", code=PAYWALL_CODE),
            json_mode,
        )


def confirm_write(summary_lines: list[str], assume_yes: bool) -> None:
    """Prompt for confirmation before a team-visible write."""
    if assume_yes:
        return

    for line in summary_lines:
        error_console.print(line)

    if not click.confirm(
        "Proceed? This will be visible to your team.",
        default=False,
    ):
        error_console.print("[dim]Aborted.[/dim]")
        raise SystemExit(EXIT_USER_ABORTED)


def normalize_checkin_list_json(data: dict[str, Any]) -> dict[str, Any]:
    """Add derived 0-based question indexes for JSON consumers."""
    pending: list[dict[str, Any]] = []
    for checkin in data.get("pending_checkins", []):
        questions: list[dict[str, Any]] = []
        for index, question in enumerate(checkin.get("template_questions", [])):
            enriched: dict[str, Any] = dict(question)
            enriched["index"] = index
            questions.append(enriched)
        entry: dict[str, Any] = dict(checkin)
        entry["template_questions"] = questions
        pending.append(entry)
    return {"pending_checkins": pending, "count": data.get("count", len(pending))}


def normalize_checkin_entity_json(checkin: dict[str, Any]) -> dict[str, Any]:
    """Ensure authoring check-in payloads expose a stable ``uuid`` field.

    Create/config responses from ``/v1/checkins/`` historically return the
    follow-up id under ``id`` (not ``uuid``). Forms and Labels use ``uuid``
    everywhere, so scripting ``checkin create --json`` → ``label assign``
    was awkward. Copy ``id`` into ``uuid`` when missing; never overwrite an
    explicit ``uuid``.
    """
    enriched: dict[str, Any] = dict(checkin)
    if not enriched.get("uuid"):
        legacy_id: Any = enriched.get("id") or enriched.get("followup_uuid")
        if legacy_id:
            enriched["uuid"] = str(legacy_id)
    return enriched


def find_pending_checkin(
    pending_checkins: list[dict[str, Any]],
    followup_uuid: str,
) -> dict[str, Any] | None:
    """Return the pending check-in matching followup_uuid, if present."""
    for checkin in pending_checkins:
        if checkin.get("followup_uuid") == followup_uuid:
            return checkin
    return None


def parse_answer_flags(answers: tuple[str, ...]) -> dict[int, str]:
    """Parse repeatable ``index=response`` answer flags."""
    parsed: dict[int, str] = {}
    for raw in answers:
        if "=" not in raw:
            raise ValueError(f'Invalid answer format "{raw}". Use index=response (e.g. 0=Done).')
        index_str, response = raw.split("=", 1)
        try:
            index: int = int(index_str.strip())
        except ValueError as exc:
            raise ValueError(f'Invalid answer index "{index_str}".') from exc
        parsed[index] = response
    return parsed


def _is_active(user: dict[str, Any]) -> bool:
    """A directory row is active unless it says `is_active: false` (older rows carry no flag)."""
    return user.get("is_active") is not False


def _refuse_when_only_inactive(matches: list[dict[str, Any]]) -> None:
    """Say a person is inactive when that is the only thing the lookup found."""
    if matches and not any(_is_active(user) for user in matches):
        who: str = str(matches[0].get("full_name") or matches[0].get("email") or matches[0]["uuid"])
        raise ValueError(f"{who} is inactive in this organization and cannot be given new work.")


def resolve_user_by_name_or_uuid(
    users: list[dict[str, Any]],
    identifier: str,
) -> tuple[str, str]:
    """Resolve a user UUID and display name from a UUID, email, or name fragment.

    Inactive people (``is_active`` false) are never picked by name or email: when the only match is
    inactive, the error says so instead of treating it as "not found". An explicit UUID is left to
    the server, which refuses a new inactive target with ``user_inactive``.
    """
    if UUID_PATTERN.match(identifier):
        for user in users:
            if user.get("uuid") == identifier:
                name: str = str(user.get("full_name") or identifier)
                return identifier, name
        return identifier, identifier

    if "@" in identifier:
        email_matches: list[dict[str, Any]] = [
            user for user in users if str(user.get("email", "")).lower() == identifier.lower()
        ]
        _refuse_when_only_inactive(email_matches)
        email_matches = [user for user in email_matches if _is_active(user)]
        if len(email_matches) == 1:
            hit: dict[str, Any] = email_matches[0]
            return str(hit["uuid"]), str(hit.get("full_name") or hit.get("email") or hit["uuid"])
        if not email_matches:
            # The directory only exposes emails to admins/managers; if no user has
            # an email at all, the caller can't resolve by email — hint at that.
            if not any(user.get("email") for user in users):
                raise ValueError(
                    f'Cannot resolve "{identifier}" by email — email lookup needs '
                    "admin/manager permissions. Use the person's name or UUID instead."
                )
            raise ValueError(f'No user found with email "{identifier}".')

    exact_all: list[dict[str, Any]] = [
        user for user in users if str(user.get("full_name", "")).lower() == identifier.lower()
    ]
    exact_matches: list[dict[str, Any]] = [user for user in exact_all if _is_active(user)]
    if len(exact_matches) == 1:
        match: dict[str, Any] = exact_matches[0]
        return str(match["uuid"]), str(match.get("full_name") or match["uuid"])

    partial_all: list[dict[str, Any]] = [
        user for user in users if identifier.lower() in str(user.get("full_name", "")).lower()
    ]
    partial_matches: list[dict[str, Any]] = [user for user in partial_all if _is_active(user)]
    if len(partial_matches) == 1:
        match = partial_matches[0]
        return str(match["uuid"]), str(match.get("full_name") or match["uuid"])
    if len(partial_matches) > 1:
        names: str = ", ".join(str(user.get("full_name", "")) for user in partial_matches)
        raise ValueError(f'Ambiguous receiver "{identifier}". Matches: {names}')

    _refuse_when_only_inactive(exact_all or partial_all)
    raise ValueError(f'No user found matching "{identifier}".')


def resolve_team_by_name_or_uuid(
    teams: list[dict[str, Any]],
    identifier: str,
) -> tuple[str, str]:
    """Resolve a team UUID and name from a UUID or case-insensitive name match.

    The scoping is enforced server-side by GET /v1/teams/ — admins see all org
    teams, members see only their own. The CLI never client-filters.
    """
    if UUID_PATTERN.match(identifier):
        for team in teams:
            if str(team.get("uuid")) == identifier:
                name: str = str(team.get("name") or identifier)
                return identifier, name
        return identifier, identifier

    target: str = identifier.lower()
    exact_matches: list[dict[str, Any]] = [
        team for team in teams if str(team.get("name", "")).lower() == target
    ]
    if len(exact_matches) == 1:
        match: dict[str, Any] = exact_matches[0]
        return str(match["uuid"]), str(match.get("name") or match["uuid"])
    if len(exact_matches) > 1:
        names: str = ", ".join(str(team.get("name", "")) for team in exact_matches)
        raise ValueError(f'Ambiguous team "{identifier}". Matches: {names}')

    partial_matches: list[dict[str, Any]] = [
        team for team in teams if target in str(team.get("name", "")).lower()
    ]
    if len(partial_matches) == 1:
        match = partial_matches[0]
        return str(match["uuid"]), str(match.get("name") or match["uuid"])
    if len(partial_matches) > 1:
        names = ", ".join(str(team.get("name", "")) for team in partial_matches)
        raise ValueError(f'Ambiguous team "{identifier}". Matches: {names}')

    raise ValueError(
        f"No team named '{identifier}' visible to you. You may not be a member, "
        "or it doesn't exist. Org admins see all teams; members see only their "
        "own. Run `dailybot team list` to confirm."
    )


def get_current_user_uuid(client: DailyBotClient) -> str | None:
    """Return the authenticated user's UUID from auth status, if available.

    Reads the Bearer-only ``/v1/cli/auth/status/`` endpoint. Under API-key
    authentication that endpoint rejects the request, so this returns ``None``
    rather than propagating the error — callers treat an unknown current user as
    "skip the client-side self-check" and let the server enforce its own rules.
    """
    try:
        data: dict[str, Any] = client.auth_status()
    except APIError:
        return None
    user_raw: Any = data.get("user")
    if isinstance(user_raw, dict):
        uuid_value: Any = user_raw.get("uuid")
        if uuid_value:
            return str(uuid_value)
    return None


def pick_from_list(
    items: list[Any],
    prompt: str,
    label_fn: Callable[[Any], str],
    *,
    numbered_fallback: bool = True,
) -> Any | None:
    """Pick an item with questionary, falling back to a numbered list."""
    if not items:
        return None

    choices: list[questionary.Choice] = [
        questionary.Choice(title=label_fn(item), value=item) for item in items
    ]
    selected: Any | None = questionary.select(prompt, choices=choices).ask()
    if selected is not None:
        return selected
    if not numbered_fallback:
        return None

    print_info("Select by number:")
    for index, item in enumerate(items, start=1):
        click.echo(f"  {index}. {label_fn(item)}")

    while True:
        choice: int = click.prompt("Number", type=int)
        if 1 <= choice <= len(items):
            return items[choice - 1]
        print_error(f"Enter a number between 1 and {len(items)}.")
