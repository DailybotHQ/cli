# Performance

> Operational performance posture for `dailybot-cli` — what matters, how we measure it, and the budgets we enforce. This is a **library-distributable Python CLI**, not a server, so the relevant axes are *cold-start latency*, *HTTP I/O wisdom*, and *terminal rendering*.

## Why a CLI cares about performance

The CLI runs interactively, often in an agent's harness, often inside CI. The user-visible expectation for every invocation is:

- `dailybot --help` / `dailybot --version` — feels instantaneous (≤ 100 ms wall on a warm shell, single-digit-ms on a hot Python).
- `dailybot status` / `dailybot checkin list` / `dailybot form list` — a clear spinner within ~50 ms, network result within the HTTP budget below.
- `dailybot agent update "…"` — a clear spinner within ~50 ms; submission within the **submit timeout budget** below.
- Agent hooks (`dailybot hook session-start / activity / stop / dismiss`) — **must never block the harness**. Hard ceiling: 200 ms wall, and the implementation must guarantee that exception in the hook degrades to silent no-op (per `commands/hook.py::evaluate_*` contract).

Every degradation against those expectations is a perceptible regression, not a theoretical one — an agent that waits 2 s on `session-start` slows every developer turn.

---

## Budgets

These are the budgets we enforce. They live here so a PR reviewer can cite them.

### 1. Cold-start latency — `dailybot --version`

| Stage | Budget | Why |
|---|---|---|
| Python interpreter startup | not ours to optimize | bounded by the user's interpreter (~10–30 ms typical) |
| `dailybot_cli` import graph | **≤ 100 ms** cumulative | `main.py` imports only `click` and `config`; root commands load on first use from `main.LAZY_COMMANDS` (see §6) |
| Total wall (`time dailybot --version`) | **≤ 200 ms** on warm shell | what users notice |

Anti-patterns that break the budget:

- Importing `questionary` / `rich.Live` / `httpx.Client` at module top-level for a command that doesn't use them. Use **lazy imports inside the command callback**.
- Importing a command module (or `display`, which pulls `api_client` → `httpx`) from `main.py`. Register a root command in `main.LAZY_COMMANDS` instead; `tests/lazy_commands_test.py` fails if `import dailybot_cli.main`, `--version` or resolving `hook` loads `httpx`, `rich` or `questionary`.
- Performing **any** HTTP call from `main.py` or from a `Click` group's setup. Network only happens inside an explicit `command.callback`.
- Reading `~/.config/dailybot/agents.json` from `main.py`. Auth resolution belongs inside `_resolve_agent_context`.

### 2. HTTP I/O budgets — `api_client.py`

Two-tier read/submit budget. Defined as module-level constants (per AGENTS.md Rule 12 "No Magic Numbers").

| Class of call | Endpoints | Timeout | Where defined |
|---|---|---|---|
| **Read** (idempotent GET) | `/v1/cli/checkins/`, `/v1/forms/`, `/v1/teams/`, `/v1/users/`, `/v1/agent-messages/` | **`DEFAULT_TIMEOUT_SECS = 30.0`** | `api_client.py` |
| **Submit** (non-idempotent POST/PATCH; may trigger AI-processing server-side) | `/v1/agent-reports/`, `/v1/agent-email/send/`, `/v1/send-message/`, `/v1/cli/checkins/<id>/answer/` | **`LONG_TIMEOUT_SECS = 120.0`** | `api_client.py` |

Rules of thumb:

- **Never** hand-pick a timeout inline at the call site (`httpx.post(url, timeout=120.0)`). Always use one of the two named constants.
- A new endpoint goes in the **read tier by default**; only promote to the submit tier with an explicit comment justifying it (e.g. "endpoint runs AI summarisation server-side").
- Transport failures (`httpx.HTTPError` and its subclasses) are converted to `TransportError` at the dispatch boundary and are **never retried** — the bounded 429 backoff in `_send_with_retry` remains the only retry. Silently retrying a connection failure hides an outage from the caller and can double-post a non-idempotent write.
- Retries are intentionally **not** layered into `api_client.py`. The Dailybot API is idempotent only for the read tier; transparent retry of submits would risk double-posting. If a future read endpoint needs jittered retry, add it as an opt-in helper, not a default.

**Plan-tier re-read (PLAN_002, L37).** The free-plan short-circuit (`enforce_plan_access`) costs **zero** requests for a paid or unknown cached tier. On a cached *free* tier it re-reads `/v1/organization/` once before blocking, at most once per org every `TIER_REFRESH_MIN_INTERVAL_SECS = 600` s (a `plan_upgrade_required` answer shares the same throttle). The re-read replaces the guaranteed-403 roundtrip it used to save only while the throttle is cold; within the window the short-circuit is local again. The brief's "re-read on every command start" was narrowed to this to stay inside the HTTP budget.

### 3. Terminal rendering budget — `display.py` / `rich`

`rich` rendering itself is fast. The risk is **shelling spinners around fast operations** (e.g. wrapping a local file read in `console.status("…")` — flicker without value).

| Pattern | Budget / rule |
|---|---|
| `console.status("…")` for any HTTP call | **Always** — even the fastest read benefits visually |
| `console.status("…")` for local-only computation | Forbidden when the computation completes < 100 ms |
| Table rendering of large result sets (`form responses`, `checkin list`) | Acceptable up to ~500 rows; beyond that, paginate server-side, do not page in the client |

### 4. Hook budget — `commands/hook.py`

Hooks run on **every** Claude Code / Cursor lifecycle event (session-start, post-tool-use on file edits, end-of-turn stop). Latency here is *per turn × per file edit*, so it compounds fast.

| Hook | Budget (wall) | What it must NOT do |
|---|---|---|
| `hook session-start` | ≤ 100 ms | network calls, prompting, blocking I/O beyond reading the local ledger |
| `hook activity` | ≤ 50 ms | anything beyond appending a signal to the local ledger |
| `hook post-commit` | ≤ 200 ms (one `git log -1` allowed) | anything beyond reading the latest commit metadata |
| `hook stop` | ≤ 150 ms | network calls; the `decision:block` payload is just a JSON line, not an HTTP round-trip |
| `hook dismiss` | ≤ 50 ms | anything beyond writing the snooze marker to the ledger |

Every hook callback is wrapped in `try: ... except Exception: return` (degrade-to-silence) so a failing hook never breaks the developer's harness — but the wrapper is a safety net, not an excuse to do slow work.

---

### 5. Tasks surface — measured 2026-09-19

The Tasks work added **six** command groups (`tasks`, `task`, `board`, `project`, `goal`,
plus two shared helper modules) to a `main.py` that already imported 25 command modules at
top level. Measured on this repo, 12 runs each, reporting min / p50:

| Metric | Budget | Before (`d561210`) | After | Delta |
|---|---|---|---|---|
| `--version` wall | **≤ 200 ms** | 152 / 160 ms | 171 / 180 ms | **+19 / +20 ms** — inside budget |
| `dailybot_cli` import graph | **≤ 100 ms** | 120 / 123 ms | 133 / 139 ms | **+13 / +16 ms** — already over before |

**Per-module cost of everything this work added: ~4.4 ms**, measured directly:

```
commands.board        1.23 ms      commands.goal         1.06 ms
commands.task         0.67 ms      commands.tasks        0.59 ms
commands.project      0.50 ms      commands._destructive 0.21 ms
commands._rollups     0.17 ms
```

The end-to-end delta is larger than that sum because process-level measurement is noisy at
this scale; the per-module figures are the reliable number.

**The import budget was already exceeded before this work, and the cause is not Tasks.**
The dominant costs are pre-existing top-level imports:

```
commands.ask → commands.interactive_chat → questionary → prompt_toolkit   ~44 ms
api_client → httpx                                                        ~42 ms
```

`questionary` is imported at module top level for commands that do not use it — precisely
the anti-pattern §1 names. Moving it into the callbacks that need it is the single largest
available lever (~44 ms, which alone would bring the graph close to budget). **That is not
Tasks work and was deliberately not done here**: it touches the 25 pre-existing modules, and
a performance refactor of the interactive surface deserves its own change with its own
tests. Recorded so the next person does not have to re-measure to find it.

**Budget status:** the wall budget is met. The import budget is **not**, was not before this
work, and is not relaxed here — no CHANGELOG entry is warranted because no budget was
changed. The gap is recorded above with its cause and its fix.

**Server-side cost, confirmed by the API team (2026-09-20).** Query budgets are now
declared on the two hot paths the CLI polls — `boards/{id}/delta/` (13) and
`tasks/{id}/` (9) — and flatness is asserted between 2 and 40 tasks, including the
empty delta poll.

The finding that matters for us: **an organization API key costs 3–4 more queries
per door than a CLI Bearer token**, because key auth resolves the key, its
organization, the plan, the owner and the feature gate per request. The credential
an unattended agent holds is the expensive one. Nothing in the CLI changes — the
budgets are the server's — but a caller sizing a polling loop should know it, and
`docs/API_REFERENCE.md` carries the per-door table.

**Contract checks (asserted by tests, re-verified here):**

- every Tasks call sits in the **read tier**; `grep` for inline `timeout=` in
  `api_client.py` returns **0**;
- no Tasks list command sends a default `include` — verified live: `list_goals()` sends
  `{}`, `list_goals(include=["progress"])` sends `{"include": "progress"}`;
- no Tasks command adds a retry; the bounded 429 backoff remains the only one;
- `tasks changes` performs exactly one delta read per invocation (no `--follow`), so the
  published 240/min ceiling stays the caller's to manage.

### 6. Root commands load on demand — measured 2026-12-16

§5 recorded the import budget as exceeded by eager top-level imports. `main.py` imported
every command module (and through them `httpx`, `rich`, `questionary`) before any command
ran, so `--version` and every agent hook paid for the whole CLI. The root group now resolves
commands from `LAZY_COMMANDS` on first use; `main.py` itself imports only `click` and
`config`. Measured on Linux x86_64 (Python 3.11, uv tool install), 5 warm runs, mean:

| Metric | Budget | Before | After |
|---|---|---|---|
| `dailybot_cli.main` import graph | **≤ 100 ms** | ~330 ms | **~48 ms** |
| `dailybot --version` wall | **≤ 200 ms** | ~342 ms | **~83 ms** |
| `dailybot hook activity` wall | **≤ 200 ms** (§4) | ~365 ms | **~92 ms** |
| `dailybot hook session-start` wall | **≤ 200 ms** (§4) | ~347 ms | **~97 ms** |
| `--version`, PyInstaller binary | — | ~575 ms | **~216 ms** |
| `dailybot --help` wall | — | ~382 ms | ~374 ms (lists every command, so loads them all) |

Two consequences to keep:

- **The Linux binary must collect the package.** PyInstaller only follows static imports,
  so the build passes `--collect-submodules dailybot_cli.commands`; without it the binary
  answers `--version` and fails every command with `ModuleNotFoundError`.
  `tests/lazy_commands_test.py` guards the flag in `release.yml`.
- **A root command is reached through `cli.get_command(ctx, name)`**, not `cli.commands[name]`:
  the dict holds only the commands already loaded.

## How we measure

Cold-start and command latency are measured with `hyperfine` against an installed editable build:

```bash
pip install -e . hyperfine
hyperfine --warmup 3 'dailybot --version'
hyperfine --warmup 3 'dailybot --help'
hyperfine --warmup 3 'dailybot status' # auth required; runs against staging
```

HTTP timing is read off `httpx`'s `Response.elapsed` and logged on debug runs (`DAILYBOT_DEBUG=1`).

Hook latency is asserted in tests in `tests/hook_commands_test.py` — every hook subcommand has a "fast-exit when no signal" test that uses `subprocess.run(..., timeout=0.5)` as a soft bound.

There is **no production telemetry** — the CLI does not phone home with any timing data. Performance regressions are caught locally and in code review.

---

## When to relax a budget

A budget is not an end in itself. Relax it when (and only when) one of these is true:

1. **A new feature inherently needs more time** (e.g. the AI-processing submit budget was 30 s before agent reports moved to backend AI summarisation; the 120 s ceiling is a concession to that). Document the move in the constant's docstring.
2. **The user explicitly opts into a long-running operation** (e.g. a future `dailybot agent backfill --since 2026-01-01`). Such commands SHOULD print "this may take several minutes" before they spin.
3. **A platform constraint forces it** (e.g. Windows process startup is slower than POSIX; the 200 ms wall is for warm shell on POSIX, not for cold-boot on a CI runner).

Never relax a budget silently. Add a CHANGELOG entry and an updated row in this doc.

---

## Performance bug template

When you suspect a perf regression, file (or open a draft PR with) the following:

```
## Symptom
What command? What was slow? On what hardware / Python / OS?

## Repro
hyperfine --warmup 3 'dailybot <command>'

## Suspected cause
Module-level import? Synchronous wait? Lock contention? Unbounded result set?

## Budget breached
Which budget in docs/PERFORMANCE.md? By how much?

## Proposed fix
The smallest change that restores the budget.
```

See also: [`docs/ARCHITECTURE.md`](ARCHITECTURE.md) for the import graph and module boundaries, [`docs/DEVELOPMENT_COMMANDS.md`](DEVELOPMENT_COMMANDS.md) for the test+lint flow, and [`docs/AGENT_HOOKS.md`](AGENT_HOOKS.md) for the hook contract details.
