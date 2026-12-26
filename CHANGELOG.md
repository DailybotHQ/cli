# Changelog

All notable changes to this project are documented in this file.

This file is generated automatically by
[python-semantic-release](https://python-semantic-release.readthedocs.io/) from
the `feat:` / `fix:` / `perf:` / `BREAKING CHANGE:` commit messages on `main`.
Do not edit it by hand — your edits will be overwritten on the next release.

<!-- version list -->

## v3.31.9 (2026-12-26)

### Bug Fixes

- **ci**: Attest runner environment from checkout credential store and process env
  ([`65b242a`](https://github.com/DailybotHQ/cli/commit/65b242a872381a19c48d82d0f382ce31dcfe9b27))


## v3.31.8 (2026-12-26)

### Continuous Integration

- Add runner environment attestation helper
  ([`fa7d712`](https://github.com/DailybotHQ/cli/commit/fa7d71234ca27f2dafb62bb29a321ca36f49c7d3))

- Include review-runner binding line in AI review summary
  ([`129e2a2`](https://github.com/DailybotHQ/cli/commit/129e2a201ef9d9b6a55f2086c7328d2ae71a8e9e))

- Run runner attestation during semantic-release
  ([`d9c00e6`](https://github.com/DailybotHQ/cli/commit/d9c00e6da4312951a81df4d52026adf67f2f5969))


## v3.31.7 (2026-12-17)

### Bug Fixes

- **display**: Wrap the install path in the version panel instead of truncating it
  ([`5dd3ccc`](https://github.com/DailybotHQ/cli/commit/5dd3ccc17baab4ecc7ea8087d2cabd550f9376ce))

- **release**: Update an existing Linux binary in place; keep installer tests offline
  ([`8f8be21`](https://github.com/DailybotHQ/cli/commit/8f8be212f8e99637d34911f7b26aad55c62450b2))

### Performance Improvements

- **cli**: Load root commands on demand
  ([`dff5c34`](https://github.com/DailybotHQ/cli/commit/dff5c3408a13ced1c517e726183040c78edad00a))

- **release**: Prefer uv or pipx over the Linux binary in install.sh
  ([`07328a0`](https://github.com/DailybotHQ/cli/commit/07328a065722d8ea27a76daa3dde08dcb278b76b))


## v3.31.6 (2026-12-07)

### Bug Fixes

- **review**: Name the 3.4.4 reviewer pin, the eighteen Dailybot capabilities and the current
  container pins ([#169](https://github.com/DailybotHQ/cli/pull/169),
  [`8cc930d`](https://github.com/DailybotHQ/cli/commit/8cc930daa0ed4239fab1c85e75765715e3b9990f))

### Chores

- Move to the DeepWorkPlan 8.1.5 ecosystem ([#169](https://github.com/DailybotHQ/cli/pull/169),
  [`8cc930d`](https://github.com/DailybotHQ/cli/commit/8cc930daa0ed4239fab1c85e75765715e3b9990f))


## v3.31.5 (2026-12-07)

### Chores

- Re-vendor the ecosystem at its latest releases (DeepWorkPlan 8.1.5, devcontainer-kit 1.5.1, latest
  addons) ([#168](https://github.com/DailybotHQ/cli/pull/168),
  [`c7ac2db`](https://github.com/DailybotHQ/cli/commit/c7ac2db69a14e1ce60248c1adf104c0f601bf27b))


## v3.31.4 (2026-12-07)

### Bug Fixes

- **auth**: Scope and guest gates are accepted credentials; agent configure shares the set
  ([#167](https://github.com/DailybotHQ/cli/pull/167),
  [`0d4d5e4`](https://github.com/DailybotHQ/cli/commit/0d4d5e42098aab9e53b296a05222093f7dcdc52e))

- **status**: Accepted gates use the door-agnostic message; guests hear about role, not Labels
  ([#167](https://github.com/DailybotHQ/cli/pull/167),
  [`0d4d5e4`](https://github.com/DailybotHQ/cli/commit/0d4d5e42098aab9e53b296a05222093f7dcdc52e))

### Testing

- **auth**: Lock configure and the client to one accepted-credential set
  ([#167](https://github.com/DailybotHQ/cli/pull/167),
  [`0d4d5e4`](https://github.com/DailybotHQ/cli/commit/0d4d5e42098aab9e53b296a05222093f7dcdc52e))


## v3.31.3 (2026-12-06)

### Bug Fixes

- **auth**: Document the hardened sign-in release; status --auth no longer calls a paid-plan refusal
  an expired session ([#166](https://github.com/DailybotHQ/cli/pull/166),
  [`dee677d`](https://github.com/DailybotHQ/cli/commit/dee677d3b6196913d0f6899f7a4adce231590549))


## v3.31.2 (2026-12-06)

### Chores

- Adopt the DWP ecosystem release wave (DeepWorkPlan 8.1.4, devcontainer-kit 1.5.0, latest addons)
  ([#165](https://github.com/DailybotHQ/cli/pull/165),
  [`fd5b409`](https://github.com/DailybotHQ/cli/commit/fd5b4091cfece554e4c2d63a81e15c3484558bfb))


## v3.31.1 (2026-12-03)

### Continuous Integration

- Pin AI Diff Reviewer v3.4.0 for the Action and the vendored skill
  ([#159](https://github.com/DailybotHQ/cli/pull/159),
  [`f053051`](https://github.com/DailybotHQ/cli/commit/f05305177c483da3e9c39cb5d1d24e938936f657))


## v3.31.0 (2026-12-03)

### Bug Fixes

- **agent**: Align the messenger with the shipped API contract
  ([#163](https://github.com/DailybotHQ/cli/pull/163),
  [`6d151cf`](https://github.com/DailybotHQ/cli/commit/6d151cf523762da7d2e2a6bdcbbe830f205e00a4))

- **agent**: Messenger cursor, host and JSON-mode fixes from review
  ([#163](https://github.com/DailybotHQ/cli/pull/163),
  [`6d151cf`](https://github.com/DailybotHQ/cli/commit/6d151cf523762da7d2e2a6bdcbbe830f205e00a4))

- **agent**: Messenger waits never spin or overshoot; secret only on webhook set
  ([#163](https://github.com/DailybotHQ/cli/pull/163),
  [`6d151cf`](https://github.com/DailybotHQ/cli/commit/6d151cf523762da7d2e2a6bdcbbe830f205e00a4))

- **agent**: Read the agent from the shipped connect and me shapes
  ([#163](https://github.com/DailybotHQ/cli/pull/163),
  [`6d151cf`](https://github.com/DailybotHQ/cli/commit/6d151cf523762da7d2e2a6bdcbbe830f205e00a4))

### Features

- **agent**: Message people as an agent — connect, ask, replies and a signed webhook
  ([#163](https://github.com/DailybotHQ/cli/pull/163),
  [`6d151cf`](https://github.com/DailybotHQ/cli/commit/6d151cf523762da7d2e2a6bdcbbe830f205e00a4))


## v3.30.1 (2026-12-03)

### Bug Fixes

- **chat**: Bot_message_id is update-only; never invent one
  ([#164](https://github.com/DailybotHQ/cli/pull/164),
  [`78f2cd6`](https://github.com/DailybotHQ/cli/commit/78f2cd615f00c19ffdd9ed32207d6d101f09fd76))

- **chat**: Refuse any bot_message_id key on send; README splits CLI vs API refusal
  ([#164](https://github.com/DailybotHQ/cli/pull/164),
  [`78f2cd6`](https://github.com/DailybotHQ/cli/commit/78f2cd615f00c19ffdd9ed32207d6d101f09fd76))


## v3.30.0 (2026-12-03)

### Bug Fixes

- **cli**: Compare the kudos giver UUID without case
  ([#158](https://github.com/DailybotHQ/cli/pull/158),
  [`c08b844`](https://github.com/DailybotHQ/cli/commit/c08b844403633b636e350c37dd6695a13cc22181))

- **cli**: Confirm the kudos giver before naming them
  ([#158](https://github.com/DailybotHQ/cli/pull/158),
  [`c08b844`](https://github.com/DailybotHQ/cli/commit/c08b844403633b636e350c37dd6695a13cc22181))

- **cli**: Send_as_user_conflict also covers anonymous kudos
  ([#158](https://github.com/DailybotHQ/cli/pull/158),
  [`c08b844`](https://github.com/DailybotHQ/cli/commit/c08b844403633b636e350c37dd6695a13cc22181))

### Documentation

- **cli**: Task delete help no longer says the API treats DELETE as an archive
  ([#158](https://github.com/DailybotHQ/cli/pull/158),
  [`c08b844`](https://github.com/DailybotHQ/cli/commit/c08b844403633b636e350c37dd6695a13cc22181))

### Features

- **cli**: Give kudos in another member's name with --send-as-user
  ([#158](https://github.com/DailybotHQ/cli/pull/158),
  [`c08b844`](https://github.com/DailybotHQ/cli/commit/c08b844403633b636e350c37dd6695a13cc22181))


## v3.29.6 (2026-11-25)

### Bug Fixes

- **auth**: Login robustness and clearer sign-in errors
  ([#157](https://github.com/DailybotHQ/cli/pull/157),
  [`718cd2c`](https://github.com/DailybotHQ/cli/commit/718cd2ccaa34648117c1c307b9199963a1ef45dc))

### Testing

- **auth**: Pin the confirmed sign-in answers ([#157](https://github.com/DailybotHQ/cli/pull/157),
  [`718cd2c`](https://github.com/DailybotHQ/cli/commit/718cd2ccaa34648117c1c307b9199963a1ef45dc))


## v3.29.5 (2026-11-24)

### Bug Fixes

- **cli**: Forms accept file questions (questions add, create)
  ([#156](https://github.com/DailybotHQ/cli/pull/156),
  [`ea0a059`](https://github.com/DailybotHQ/cli/commit/ea0a0596e123c89ea0838ae00dcfea1228fff601))


## v3.29.4 (2026-11-20)

### Bug Fixes

- **review**: Align version notes with the DeepWorkPlan 8.0.6 pins
  ([#152](https://github.com/DailybotHQ/cli/pull/152),
  [`9db00f7`](https://github.com/DailybotHQ/cli/commit/9db00f7b357e50fa1bc8e376f907a0543e67ea88))

### Chores

- Move to DeepWorkPlan 8.0.4, herdr-peers 2.2.1 and devcontainer-kit 1.4.3
  ([#152](https://github.com/DailybotHQ/cli/pull/152),
  [`9db00f7`](https://github.com/DailybotHQ/cli/commit/9db00f7b357e50fa1bc8e376f907a0543e67ea88))

- Move to DeepWorkPlan 8.0.6, herdr-peers 2.2.2 and devcontainer-kit 1.4.4
  ([#152](https://github.com/DailybotHQ/cli/pull/152),
  [`9db00f7`](https://github.com/DailybotHQ/cli/commit/9db00f7b357e50fa1bc8e376f907a0543e67ea88))

- **cli**: Upgrade the dev container to devcontainer-kit 1.4.1
  ([#152](https://github.com/DailybotHQ/cli/pull/152),
  [`9db00f7`](https://github.com/DailybotHQ/cli/commit/9db00f7b357e50fa1bc8e376f907a0543e67ea88))

- **dev**: Move the dev containers to devcontainer-kit 1.4.2
  ([#152](https://github.com/DailybotHQ/cli/pull/152),
  [`9db00f7`](https://github.com/DailybotHQ/cli/commit/9db00f7b357e50fa1bc8e376f907a0543e67ea88))

### Documentation

- Align version pins with the DeepWorkPlan 8 upgrade
  ([#152](https://github.com/DailybotHQ/cli/pull/152),
  [`9db00f7`](https://github.com/DailybotHQ/cli/commit/9db00f7b357e50fa1bc8e376f907a0543e67ea88))

- **cli**: Record the devcontainer-kit 1.4.1 re-render in the skills catalog
  ([#152](https://github.com/DailybotHQ/cli/pull/152),
  [`9db00f7`](https://github.com/DailybotHQ/cli/commit/9db00f7b357e50fa1bc8e376f907a0543e67ea88))

- **review**: Record deferred findings for the 8.0.6 upgrade
  ([#152](https://github.com/DailybotHQ/cli/pull/152),
  [`9db00f7`](https://github.com/DailybotHQ/cli/commit/9db00f7b357e50fa1bc8e376f907a0543e67ea88))


## v3.29.3 (2026-11-19)

### Chores

- Adopt DeepWorkPlan 7.12.1 (herdr-peers 1.3.1, ak 1.4.0 pins)
  ([#148](https://github.com/DailybotHQ/cli/pull/148),
  [`a432a35`](https://github.com/DailybotHQ/cli/commit/a432a35ae90fbd699723dbbd6272759f32e5cc0a))

- Adopt DeepWorkPlan 8.0.1 (herdr-peers 2.1.0, ak 1.5.0, vim 1.1.0 pins)
  ([#150](https://github.com/DailybotHQ/cli/pull/150),
  [`d1d956a`](https://github.com/DailybotHQ/cli/commit/d1d956a92d83c1f9a6923f5853fcf9d807b6e603))

- Adopt DeepWorkPlan 8.0.2 (herdr-peers 2.2.0, devcontainer-kit 1.4.0 pins)
  ([#151](https://github.com/DailybotHQ/cli/pull/151),
  [`71eb605`](https://github.com/DailybotHQ/cli/commit/71eb6052601443cf2d73168947ddd07d28b3f53b))

- Adopt DeepWorkPlan 8.0.3 (herdr-peers 2.2.1, devcontainer-kit 1.4.2 pins)
  ([#153](https://github.com/DailybotHQ/cli/pull/153),
  [`ef5a4e6`](https://github.com/DailybotHQ/cli/commit/ef5a4e602a3142ec70580ad315ce3078b09562b2))

- Adopt DeepWorkPlan 8.0.5 (coding-agents-kit 1.5.1, devcontainer-kit 1.4.3 pins)
  ([#154](https://github.com/DailybotHQ/cli/pull/154),
  [`13552b4`](https://github.com/DailybotHQ/cli/commit/13552b47e33082f83dbf12e43a8739835dba0b14))

- Adopt DeepWorkPlan 8.0.6 (devcontainer-kit 1.4.4 pin)
  ([#155](https://github.com/DailybotHQ/cli/pull/155),
  [`e8ffc4f`](https://github.com/DailybotHQ/cli/commit/e8ffc4f978e793c69d0545ec92f0019dc49739ad))

- Pin the dev.sh host install hint to herdr-peers v2.0.0
  ([#149](https://github.com/DailybotHQ/cli/pull/149),
  [`e6e37ed`](https://github.com/DailybotHQ/cli/commit/e6e37ed407de9a475c10c90bb83e91c014304bdd))


## v3.29.2 (2026-11-15)

### Chores

- Adopt DeepWorkPlan 7.10.1 (herdr-peers 1.2.1 pin)
  ([`353e827`](https://github.com/DailybotHQ/cli/commit/353e827d95e73d5d8f8c3ca4ab96396ef2a09388))


## v3.29.1 (2026-11-15)

### Testing

- **auth**: Pin a clean sign_in_method_not_allowed on every CLI sign-in path
  ([`b674573`](https://github.com/DailybotHQ/cli/commit/b6745737ccebfc38dbd96c9f0bcbb0220a43f99a))


## v3.29.0 (2026-11-13)

### Bug Fixes

- **auth**: Address AI review round 1 on the browser sign-in
  ([`f2c0f20`](https://github.com/DailybotHQ/cli/commit/f2c0f20dc85a1dca36b0c121d698552fc89f75c0))

- **client**: Refresh an expired browser session reached as the fallback credential
  ([`2524a69`](https://github.com/DailybotHQ/cli/commit/2524a699088ed3e864f8ad95b2965909c02961cf))

### Documentation

- Describe browser sign-in, standalone orgs and qualified channels
  ([`a92045b`](https://github.com/DailybotHQ/cli/commit/a92045bc49ec0822907ba81894ec878d2beaa950))

### Features

- **auth**: Add browser sign-in with `dailybot login --device`
  ([`185c6f6`](https://github.com/DailybotHQ/cli/commit/185c6f6feedfe1d2d02b8de3a9ad8eb0367925de))

- **auth**: Mark standalone Dailybot organizations in the login picker
  ([`35439de`](https://github.com/DailybotHQ/cli/commit/35439dec1c58974a15d436fe11b7053eb0358f4a))

- **auth**: Revoke the whole browser session on logout
  ([`38d8342`](https://github.com/DailybotHQ/cli/commit/38d8342162eac1de23d8213caad372256ffd03b0))

- **auth**: Show the cli_auth_deprecated notice on email-code sign-in
  ([`c81ab9d`](https://github.com/DailybotHQ/cli/commit/c81ab9d144850f3f8ae1b381ea87a102bb9842ab))

- **cli**: Accept qualified channel references
  ([`cd8c135`](https://github.com/DailybotHQ/cli/commit/cd8c135918cefc29c7d6b02128992241fc85e01b))

- **cli**: Add the session, sign-in and chat-platform error codes
  ([`19fe578`](https://github.com/DailybotHQ/cli/commit/19fe5783506103af49efb427a8ac841458f4cc30))

- **cli**: Refresh the cached plan tier from /v1/organization/
  ([`1561879`](https://github.com/DailybotHQ/cli/commit/1561879e81c90c0ffc78b8ad94659d7a2f3ee874))

- **cli**: Show the organization's chat platforms in `dailybot org`
  ([`7d30fbc`](https://github.com/DailybotHQ/cli/commit/7d30fbcc2593d769fe6d226d23defe0dc5c4e3e0))

- **client**: Add the device-flow and refresh doors to DailyBotClient
  ([`f69f7d1`](https://github.com/DailybotHQ/cli/commit/f69f7d1169b0b0528b7bff73b497955cfe2990a2))

- **client**: Refresh a browser session on 401 access_token_expired
  ([`f903b5f`](https://github.com/DailybotHQ/cli/commit/f903b5f4380d4704f98a55f9fddb7bfdbeb73e0b))

- **client**: Send the X-Dailybot-Client telemetry headers
  ([`2dda267`](https://github.com/DailybotHQ/cli/commit/2dda26739eb8cb38a3f1f536d90dbf049ea95e3f))

- **client**: Treat 503 auth_backend_unavailable as transient
  ([`58cb937`](https://github.com/DailybotHQ/cli/commit/58cb93748f92fa593b07ce22ec2e70b2a30d330c))

- **config**: Store the device-flow token pair additively in credentials.json
  ([`7f5cbe5`](https://github.com/DailybotHQ/cli/commit/7f5cbe58b953adc2e07e3c18d2b19afaf1f87486))

### Testing

- **tests**: Make the device-login deadline test cheap
  ([`c8c3cbd`](https://github.com/DailybotHQ/cli/commit/c8c3cbd1e4070c734a628e99108ac46f9ae832e5))

- **tests**: Pin platform_not_connected for chat send on Dailybot orgs
  ([`9379320`](https://github.com/DailybotHQ/cli/commit/9379320f24660337a945b9c476c71c2c398727b1))

- **tests**: Record the device-flow and standalone wire fixtures
  ([`43520d7`](https://github.com/DailybotHQ/cli/commit/43520d794346d06cb13600d2b7c29af758818182))


## v3.28.1 (2026-11-03)

### Chores

- Adopt DeepWorkPlan 7.10.0 and Dailybot skill 3.23.20
  ([`626f497`](https://github.com/DailybotHQ/cli/commit/626f497b16796d2281aff06ad9ef6dd9c0e91743))


## v3.28.0 (2026-10-30)

### Bug Fixes

- **agent**: A registered key stops when the agent is deleted, and read is PATCH
  ([`3b4546b`](https://github.com/DailybotHQ/cli/commit/3b4546bc246e20054892b5f79c2ffed9f904ab82))

- **agent**: Scope registration copy, credential-aware key message, stricter expiry match
  ([`db6b212`](https://github.com/DailybotHQ/cli/commit/db6b21231ee242b736d10fc22f39b96a59918b04))

- **config**: Create secret stores 0o600 from the first byte, config dir 0o700
  ([`98dbfd2`](https://github.com/DailybotHQ/cli/commit/98dbfd21194f73601f03dadf56fc9da9a1c9b10e))

- **config**: Tighten a pre-existing secret file before writing the secret
  ([`4b7d790`](https://github.com/DailybotHQ/cli/commit/4b7d790bb345cc07bad1ca81cfa51f4245293a95))

### Code Style

- Ruff format the registration error-code changes
  ([`ebb328b`](https://github.com/DailybotHQ/cli/commit/ebb328bbe2508109159faa7d50ca32ffc2011fc3))

### Documentation

- Show the first-byte 0o600 secret-file pattern
  ([`d9da1b8`](https://github.com/DailybotHQ/cli/commit/d9da1b833a5e9394ed1850212b75cb78434b7182))

- **agent**: Align registration and claim facts with API contract rev 1
  ([`fff45ef`](https://github.com/DailybotHQ/cli/commit/fff45efbf2c2bff2a502124e7b13095ddbb9ca11))

### Features

- **agent**: Map the registration and agent-key error codes from API contract rev 1
  ([`ccd3d72`](https://github.com/DailybotHQ/cli/commit/ccd3d72f27ee886f007c8df718438fcbfa3bb490))

- **agent**: Show the claim expiry from the server and a "Send this to your human" block
  ([`8f6dcc6`](https://github.com/DailybotHQ/cli/commit/8f6dcc637bf907f97ef771b0fea4dd5b8b3d094f))

- **agent**: Solve the registration challenge by word count, retry on challenge_expired
  ([`3f76e5c`](https://github.com/DailybotHQ/cli/commit/3f76e5ccba7a8632dc1e62ff3dc4748e40f195b5))

- **client**: Send a dailybot-cli User-Agent on every request
  ([`792ac3d`](https://github.com/DailybotHQ/cli/commit/792ac3dfd1a3c2b44b2358c338f115a8b9234608))

### Testing

- **agent**: A coded 429 on register without Retry-After still gives a wait hint
  ([`ba68d4a`](https://github.com/DailybotHQ/cli/commit/ba68d4abe6ba82bdbd60e98969953cc59b63d296))

- **agent**: Exercise register and agent-key errors on the exact rev-1 wire shapes
  ([`4902eef`](https://github.com/DailybotHQ/cli/commit/4902eef84312581d5730dac7037bb549bf7bf9cb))


## v3.27.13 (2026-10-25)

### Chores

- **skill**: Dogfood deepworkplan pack 7.9.0
  ([`7b0ccc9`](https://github.com/DailybotHQ/cli/commit/7b0ccc9084273302b31e9813a0131d7340d22ad2))


## v3.27.12 (2026-10-14)

### Chores

- DeepWorkPlan 7.8.1, AI Diff Reviewer 3.3.16, Dailybot skill 3.23.18
  ([`9506cbd`](https://github.com/DailybotHQ/cli/commit/9506cbd1d9ef9c8404c85882aed7a07ba09cd5af))


## v3.27.11 (2026-10-14)

### Chores

- **skill**: Dogfood deepworkplan pack 7.8.1 and agentkit 1.0.1
  ([`2206b70`](https://github.com/DailybotHQ/cli/commit/2206b70d88f2786755938b687e39e09cb08e7b64))


## v3.27.10 (2026-10-13)


## v3.27.9 (2026-10-13)


## v3.27.8 (2026-10-13)

### Bug Fixes

- **cli**: Share every CLI home with satellites, document the CLI choice
  ([`1fd25e9`](https://github.com/DailybotHQ/cli/commit/1fd25e9a4e13e11352ebb1ea2144eb1457f99d6c))

### Chores

- **cli**: Devcontainer-kit 1.0.0, every coding CLI wired
  ([`d0332c7`](https://github.com/DailybotHQ/cli/commit/d0332c780abe383404d68fd0ea3b1d58560cba65))


## v3.27.7 (2026-10-13)

### Chores

- **skill**: Dogfood deepworkplan pack 7.8.0 and the ecosystem 1.0 set
  ([`41b7dc2`](https://github.com/DailybotHQ/cli/commit/41b7dc22503d415f42cab5cec956977516600ebc))


## v3.27.6 (2026-10-13)

### Documentation

- **docs**: Add the Dailybot logo to the top of the README
  ([`3eb3d7c`](https://github.com/DailybotHQ/cli/commit/3eb3d7c3f6b2a2f247baa442a828616da3f2d5c8))


## v3.27.5 (2026-10-13)

### Chores

- **skill**: Dogfood deepworkplan pack 7.7.1
  ([`1ef7988`](https://github.com/DailybotHQ/cli/commit/1ef79882111d4f4ba5a60f9ddd8044a7975245ea))

### Documentation

- Distinguish host addon pins from container embeds
  ([`e608b43`](https://github.com/DailybotHQ/cli/commit/e608b43266149d798c2e203bbf04983ff5724afb))

- Reconcile vendored reviewer provenance
  ([`78a3640`](https://github.com/DailybotHQ/cli/commit/78a3640cc903cbcc783f729afaf30a9c7cf1d487))


## v3.27.4 (2026-10-12)

### Chores

- **skill**: Dogfood DeepWorkPlan 7.6.3 and dck 0.3.5
  ([#133](https://github.com/DailybotHQ/cli/pull/133),
  [`96bfbb1`](https://github.com/DailybotHQ/cli/commit/96bfbb1cd127adcda5f58822acc13ebf823b4abb))

### Documentation

- Align harness references with dogfood pins ([#133](https://github.com/DailybotHQ/cli/pull/133),
  [`96bfbb1`](https://github.com/DailybotHQ/cli/commit/96bfbb1cd127adcda5f58822acc13ebf823b4abb))


## v3.27.3 (2026-10-12)

### Build System

- **devcontainer**: Re-render with devcontainer-kit v0.3.1
  ([#132](https://github.com/DailybotHQ/cli/pull/132),
  [`1ee8791`](https://github.com/DailybotHQ/cli/commit/1ee879160f62683417b999e63b916ac4a16c9bc4))

### Chores

- DeepWorkPlan 7.6.1 and devcontainer-kit v0.3.1
  ([#132](https://github.com/DailybotHQ/cli/pull/132),
  [`1ee8791`](https://github.com/DailybotHQ/cli/commit/1ee879160f62683417b999e63b916ac4a16c9bc4))

- **skill**: Vendor DeepWorkPlan 7.6.1 ([#132](https://github.com/DailybotHQ/cli/pull/132),
  [`1ee8791`](https://github.com/DailybotHQ/cli/commit/1ee879160f62683417b999e63b916ac4a16c9bc4))


## v3.27.2 (2026-10-12)

### Bug Fixes

- **devcontainer**: Address the review of the devcontainer-kit migration
  ([#131](https://github.com/DailybotHQ/cli/pull/131),
  [`d4bdf7c`](https://github.com/DailybotHQ/cli/commit/d4bdf7c7ed5b92d93bd5cf1ca4fba58164913bb9))

### Build System

- **devcontainer**: Render the dev container with devcontainer-kit v0.3.0
  ([#131](https://github.com/DailybotHQ/cli/pull/131),
  [`d4bdf7c`](https://github.com/DailybotHQ/cli/commit/d4bdf7c7ed5b92d93bd5cf1ca4fba58164913bb9))

### Chores

- DeepWorkPlan 7.6.0 full stack and a devcontainer-kit dev container
  ([#131](https://github.com/DailybotHQ/cli/pull/131),
  [`d4bdf7c`](https://github.com/DailybotHQ/cli/commit/d4bdf7c7ed5b92d93bd5cf1ca4fba58164913bb9))

- **skill**: Upgrade DeepWorkPlan to 7.6.0 with its addon registry
  ([#131](https://github.com/DailybotHQ/cli/pull/131),
  [`d4bdf7c`](https://github.com/DailybotHQ/cli/commit/d4bdf7c7ed5b92d93bd5cf1ca4fba58164913bb9))

### Documentation

- Document the devcontainer-kit container and the DeepWorkPlan setup
  ([#131](https://github.com/DailybotHQ/cli/pull/131),
  [`d4bdf7c`](https://github.com/DailybotHQ/cli/commit/d4bdf7c7ed5b92d93bd5cf1ca4fba58164913bb9))


## v3.27.1 (2026-10-09)

### Chores

- **dev**: Install DeepWorkPlan Vim with the hosted installer
  ([#130](https://github.com/DailybotHQ/cli/pull/130),
  [`71b2a15`](https://github.com/DailybotHQ/cli/commit/71b2a15f6aaf162107614530e2080d895fb1f47e))


## v3.27.0 (2026-10-05)

### Bug Fixes

- **plan**: Pass fields to print_tasks_detail_panel on T5 leaves
  ([#129](https://github.com/DailybotHQ/cli/pull/129),
  [`edcf7e3`](https://github.com/DailybotHQ/cli/commit/edcf7e3e843a7507d4881a5c09d922860c5f7120))

### Code Style

- **plan**: Ruff format T5 leaf files for CI ([#129](https://github.com/DailybotHQ/cli/pull/129),
  [`edcf7e3`](https://github.com/DailybotHQ/cli/commit/edcf7e3e843a7507d4881a5c09d922860c5f7120))

### Documentation

- **skills**: Sync dailybot-tasks T5 loop-review polish
  ([#129](https://github.com/DailybotHQ/cli/pull/129),
  [`edcf7e3`](https://github.com/DailybotHQ/cli/commit/edcf7e3e843a7507d4881a5c09d922860c5f7120))

### Features

- **plan**: Add T5 agent-first x-cli-command leaves
  ([#129](https://github.com/DailybotHQ/cli/pull/129),
  [`edcf7e3`](https://github.com/DailybotHQ/cli/commit/edcf7e3e843a7507d4881a5c09d922860c5f7120))

- **plan**: Agent-first T5 leaves + parity (CLI_HANDOFF)
  ([#129](https://github.com/DailybotHQ/cli/pull/129),
  [`edcf7e3`](https://github.com/DailybotHQ/cli/commit/edcf7e3e843a7507d4881a5c09d922860c5f7120))


## v3.26.2 (2026-10-03)

### Bug Fixes

- **docker**: Pass DAILYBOT_WORKSPACE_ID into the cli container
  ([#128](https://github.com/DailybotHQ/cli/pull/128),
  [`1916164`](https://github.com/DailybotHQ/cli/commit/19161640f696d164d910eedaf71e6ce45a4f52f0))

- **docker**: Pass workspace id to the cli container
  ([#128](https://github.com/DailybotHQ/cli/pull/128),
  [`1916164`](https://github.com/DailybotHQ/cli/commit/19161640f696d164d910eedaf71e6ce45a4f52f0))

- **docker**: Sync dev.sh — harden the in-container rebuild request
  ([#128](https://github.com/DailybotHQ/cli/pull/128),
  [`1916164`](https://github.com/DailybotHQ/cli/commit/19161640f696d164d910eedaf71e6ce45a4f52f0))

### Chores

- **docker**: Sync dev.sh — note where the rebuild request is tested
  ([#128](https://github.com/DailybotHQ/cli/pull/128),
  [`1916164`](https://github.com/DailybotHQ/cli/commit/19161640f696d164d910eedaf71e6ce45a4f52f0))

- **docker**: Sync dev.sh — rebuild from inside a container
  ([#128](https://github.com/DailybotHQ/cli/pull/128),
  [`1916164`](https://github.com/DailybotHQ/cli/commit/19161640f696d164d910eedaf71e6ce45a4f52f0))

### Documentation

- **cli**: List the three workspace start forms ([#128](https://github.com/DailybotHQ/cli/pull/128),
  [`1916164`](https://github.com/DailybotHQ/cli/commit/19161640f696d164d910eedaf71e6ce45a4f52f0))

- **cli**: Note rebuild from inside a container ([#128](https://github.com/DailybotHQ/cli/pull/128),
  [`1916164`](https://github.com/DailybotHQ/cli/commit/19161640f696d164d910eedaf71e6ce45a4f52f0))

- **cli**: Note workspace name vs branch and same-workspace agents
  ([#128](https://github.com/DailybotHQ/cli/pull/128),
  [`1916164`](https://github.com/DailybotHQ/cli/commit/19161640f696d164d910eedaf71e6ce45a4f52f0))

- **cli**: Primary-stack peers and where the contract lives
  ([#128](https://github.com/DailybotHQ/cli/pull/128),
  [`1916164`](https://github.com/DailybotHQ/cli/commit/19161640f696d164d910eedaf71e6ce45a4f52f0))


## v3.26.1 (2026-10-01)

### Chores

- **deps**: Upgrade Dailybot agent-skill to 3.23.2 and CLI pin to >=3.25.2
  ([#126](https://github.com/DailybotHQ/cli/pull/126),
  [`11585a5`](https://github.com/DailybotHQ/cli/commit/11585a5af196e7d3ee4baf72dfba15da37669048))


## v3.26.0 (2026-10-01)

### Chores

- **dev**: Resync launcher dev.sh and ports helper from the hub canonical
  ([#127](https://github.com/DailybotHQ/cli/pull/127),
  [`b8a6f74`](https://github.com/DailybotHQ/cli/commit/b8a6f744557a664805bbe30313386b45eea47700))

- **dev**: Sync dev.sh and ports helper with the hub canonical
  ([#127](https://github.com/DailybotHQ/cli/pull/127),
  [`b8a6f74`](https://github.com/DailybotHQ/cli/commit/b8a6f744557a664805bbe30313386b45eea47700))

- **dev**: Sync launcher dev.sh and ports helper from the hub canonical
  ([#127](https://github.com/DailybotHQ/cli/pull/127),
  [`b8a6f74`](https://github.com/DailybotHQ/cli/commit/b8a6f744557a664805bbe30313386b45eea47700))

- **tooling**: Upgrade Deep Work Plan skill to v6.0.2
  ([#127](https://github.com/DailybotHQ/cli/pull/127),
  [`b8a6f74`](https://github.com/DailybotHQ/cli/commit/b8a6f744557a664805bbe30313386b45eea47700))

### Features

- Add workspace port inventory support ([#127](https://github.com/DailybotHQ/cli/pull/127),
  [`b8a6f74`](https://github.com/DailybotHQ/cli/commit/b8a6f744557a664805bbe30313386b45eea47700))

- **dev**: Add focus-aware workspace URLs ([#127](https://github.com/DailybotHQ/cli/pull/127),
  [`b8a6f74`](https://github.com/DailybotHQ/cli/commit/b8a6f744557a664805bbe30313386b45eea47700))

- **dev**: Add workspace port inventory command ([#127](https://github.com/DailybotHQ/cli/pull/127),
  [`b8a6f74`](https://github.com/DailybotHQ/cli/commit/b8a6f744557a664805bbe30313386b45eea47700))


## v3.25.2 (2026-09-30)

### Chores

- **skills**: Sync vendored dailybot skill pack to v3.23.2
  ([#125](https://github.com/DailybotHQ/cli/pull/125),
  [`e91dec4`](https://github.com/DailybotHQ/cli/commit/e91dec41c0656515825cadd093971fc6deb98f68))


## v3.25.1 (2026-09-30)

### Documentation

- **tasks**: Polish the Dailybot Plan docs and drop the rename and legacy wording
  ([#124](https://github.com/DailybotHQ/cli/pull/124),
  [`75071b0`](https://github.com/DailybotHQ/cli/commit/75071b0e15f5c43df5342c8e09d5a4f157a00a09))


## v3.25.0 (2026-09-30)

### Features

- **tasks**: Dailybot Plan commands, notifications, reports, inactive people and sorting
  ([#123](https://github.com/DailybotHQ/cli/pull/123),
  [`fb3d1ac`](https://github.com/DailybotHQ/cli/commit/fb3d1ac239680ee5bda5433522d131943a02c813))


## v3.24.0 (2026-09-30)

### Bug Fixes

- **tasks**: Address review round 1 on the roadmap gaps PR
  ([#121](https://github.com/DailybotHQ/cli/pull/121),
  [`4a5ec06`](https://github.com/DailybotHQ/cli/commit/4a5ec061d8a9ca5b7ea38b0891ffb8f3bbfbd6ab))

### Chores

- **skills**: Sync vendored dailybot skill pack to v3.21.1
  ([#120](https://github.com/DailybotHQ/cli/pull/120),
  [`6c48105`](https://github.com/DailybotHQ/cli/commit/6c48105707ec8d1f4496108703025745124d674c))

### Features

- **tasks**: Close the gaps found building a Q4 roadmap with the CLI
  ([#121](https://github.com/DailybotHQ/cli/pull/121),
  [`4a5ec06`](https://github.com/DailybotHQ/cli/commit/4a5ec061d8a9ca5b7ea38b0891ffb8f3bbfbd6ab))


## v3.23.1 (2026-09-29)

### Bug Fixes

- **tasks**: Explain the reaction limit ([#119](https://github.com/DailybotHQ/cli/pull/119),
  [`a7dab71`](https://github.com/DailybotHQ/cli/commit/a7dab71bddf11a275f5dfcd9e6245fc03b3184d4))

- **tasks**: Name the full unreact commands and the reaction limit
  ([#119](https://github.com/DailybotHQ/cli/pull/119),
  [`a7dab71`](https://github.com/DailybotHQ/cli/commit/a7dab71bddf11a275f5dfcd9e6245fc03b3184d4))

### Chores

- **skills**: Sync vendored dailybot skill pack to v3.21.0
  ([#118](https://github.com/DailybotHQ/cli/pull/118),
  [`813c0f5`](https://github.com/DailybotHQ/cli/commit/813c0f5f80b5330ce9196ef1103be2422c15f4dc))


## v3.23.0 (2026-09-29)

### Bug Fixes

- **tasks**: Reactor lists take paging only; dim the agent; count empty users
  ([#117](https://github.com/DailybotHQ/cli/pull/117),
  [`34bc29a`](https://github.com/DailybotHQ/cli/commit/34bc29a5b30ea6e4557269b041790d37b321d044))

### Chores

- **skills**: Sync vendored dailybot skill pack to v3.20.1
  ([#116](https://github.com/DailybotHQ/cli/pull/116),
  [`bef7a73`](https://github.com/DailybotHQ/cli/commit/bef7a735bed081adf140b9ebdacb26d5ea47d88e))

### Features

- **tasks**: Reactions on project updates and who reacted
  ([#117](https://github.com/DailybotHQ/cli/pull/117),
  [`34bc29a`](https://github.com/DailybotHQ/cli/commit/34bc29a5b30ea6e4557269b041790d37b321d044))


## v3.22.1 (2026-09-29)

### Bug Fixes

- **tasks**: Describe attachment urls as opaque, never stored
  ([#115](https://github.com/DailybotHQ/cli/pull/115),
  [`a19d518`](https://github.com/DailybotHQ/cli/commit/a19d518ff5322d809f6a3a7bd375cff46fb4997d))

### Chores

- **skills**: Sync vendored dailybot skill pack to v3.20.0
  ([#114](https://github.com/DailybotHQ/cli/pull/114),
  [`4b6aada`](https://github.com/DailybotHQ/cli/commit/4b6aada3fb59d1303fcf63aa3e1175f4772bdb16))


## v3.22.0 (2026-09-29)

### Features

- **tasks**: Full Tasks coverage, security hardening, skill pack v3.19.0
  ([#111](https://github.com/DailybotHQ/cli/pull/111),
  [`8d0330f`](https://github.com/DailybotHQ/cli/commit/8d0330f808da7366c59194af5c7643ac9b3da0d3))


## v3.21.1 (2026-09-29)

### Documentation

- **docs**: Complete Tasks command index and a coding-agent guide
  ([#112](https://github.com/DailybotHQ/cli/pull/112),
  [`a75debe`](https://github.com/DailybotHQ/cli/commit/a75debee62bf99bd13c976d7fa93f7e829fc02f6))

- **tasks**: Milestone-attach follows milestone rules, not the person rule
  ([#112](https://github.com/DailybotHQ/cli/pull/112),
  [`a75debe`](https://github.com/DailybotHQ/cli/commit/a75debee62bf99bd13c976d7fa93f7e829fc02f6))

- **tasks**: The index and --help say which commands need a person
  ([#112](https://github.com/DailybotHQ/cli/pull/112),
  [`a75debe`](https://github.com/DailybotHQ/cli/commit/a75debee62bf99bd13c976d7fa93f7e829fc02f6))


## v3.21.0 (2026-09-29)

### Chores

- **skills**: Sync vendored dailybot skill pack to v3.18.1
  ([#110](https://github.com/DailybotHQ/cli/pull/110),
  [`6c6bc0d`](https://github.com/DailybotHQ/cli/commit/6c6bc0d1739623b2ad44dd138a331a6495c152c1))

### Features

- **tasks**: Milestone attachments and project update edit, delete, files
  ([#109](https://github.com/DailybotHQ/cli/pull/109),
  [`84b1c75`](https://github.com/DailybotHQ/cli/commit/84b1c7568a6fd90e439fda9009d93ebb1a656764))


## v3.20.0 (2026-09-29)

### Features

- **tasks**: A personal API key can do everything its person can
  ([#108](https://github.com/DailybotHQ/cli/pull/108),
  [`4da7a2d`](https://github.com/DailybotHQ/cli/commit/4da7a2dff25b53a6d94020f55d3238f6d148e0aa))


## v3.19.1 (2026-09-29)

### Bug Fixes

- **tasks**: Explain every reason an agent name is refused
  ([#107](https://github.com/DailybotHQ/cli/pull/107),
  [`75553cc`](https://github.com/DailybotHQ/cli/commit/75553cc6d25eb00a009e6017e69b5a45571f5b3b))


## v3.19.0 (2026-09-29)

### Features

- **tasks**: Agents work Tasks cards as their person — attribution, task brief, personal keys, dual
  session ([#105](https://github.com/DailybotHQ/cli/pull/105),
  [`5ad7fbc`](https://github.com/DailybotHQ/cli/commit/5ad7fbc6d248757fd7f938ad3b9ff614ad45de4c))


## v3.18.1 (2026-09-29)

### Chores

- **skills**: Sync vendored dailybot skill pack to v3.17.0
  ([#104](https://github.com/DailybotHQ/cli/pull/104),
  [`6cce95b`](https://github.com/DailybotHQ/cli/commit/6cce95bac2bdfc5f7f40aba94473fbabafaffdb5))


## v3.18.0 (2026-09-29)

### Bug Fixes

- **dev**: Derive Herdr workspace peer aliases from the live Mac config
  ([#103](https://github.com/DailybotHQ/cli/pull/103),
  [`6505f55`](https://github.com/DailybotHQ/cli/commit/6505f5528bc0ae6728be1ef0a7cbfae2688f816f))

- **tasks**: Address open-org AI review warnings
  ([#103](https://github.com/DailybotHQ/cli/pull/103),
  [`6505f55`](https://github.com/DailybotHQ/cli/commit/6505f5528bc0ae6728be1ef0a7cbfae2688f816f))

- **tasks**: Open-org Tasks improvements and review follow-ups
  ([#103](https://github.com/DailybotHQ/cli/pull/103),
  [`6505f55`](https://github.com/DailybotHQ/cli/commit/6505f5528bc0ae6728be1ef0a7cbfae2688f816f))

### Features

- **tasks**: Open-org structure writes for non-guest members
  ([#103](https://github.com/DailybotHQ/cli/pull/103),
  [`6505f55`](https://github.com/DailybotHQ/cli/commit/6505f5528bc0ae6728be1ef0a7cbfae2688f816f))


## v3.17.1 (2026-09-29)

### Bug Fixes

- **tasks**: Address open-org AI review warnings
  ([#100](https://github.com/DailybotHQ/cli/pull/100),
  [`84987f9`](https://github.com/DailybotHQ/cli/commit/84987f940be6163cf7f5375465a91f384a7c9d8c))


## v3.17.0 (2026-09-29)

### Bug Fixes

- **dev**: Derive Herdr workspace peer aliases from the live Mac config
  ([#101](https://github.com/DailybotHQ/cli/pull/101),
  [`09c252b`](https://github.com/DailybotHQ/cli/commit/09c252bfe076596983d3b18ba70e852feb1be314))

- **tasks**: Address open-org AI review warnings
  ([#101](https://github.com/DailybotHQ/cli/pull/101),
  [`09c252b`](https://github.com/DailybotHQ/cli/commit/09c252bfe076596983d3b18ba70e852feb1be314))

- **tasks**: Open-org review follow-ups on tasks_final_improvements
  ([#101](https://github.com/DailybotHQ/cli/pull/101),
  [`09c252b`](https://github.com/DailybotHQ/cli/commit/09c252bfe076596983d3b18ba70e852feb1be314))

### Features

- **tasks**: Open-org structure writes for non-guest members
  ([#101](https://github.com/DailybotHQ/cli/pull/101),
  [`09c252b`](https://github.com/DailybotHQ/cli/commit/09c252bfe076596983d3b18ba70e852feb1be314))


## v3.16.0 (2026-09-28)

### Bug Fixes

- **dev**: Address AI review on contributor tooling
  ([#102](https://github.com/DailybotHQ/cli/pull/102),
  [`93e101a`](https://github.com/DailybotHQ/cli/commit/93e101aa39e1c033ef4dc156d4f9440f35b3b100))

- **dev**: Create missing .env files from .env.example
  ([#102](https://github.com/DailybotHQ/cli/pull/102),
  [`93e101a`](https://github.com/DailybotHQ/cli/commit/93e101aa39e1c033ef4dc156d4f9440f35b3b100))

- **dev**: Derive Herdr workspace peer aliases from the live Mac config
  ([#102](https://github.com/DailybotHQ/cli/pull/102),
  [`93e101a`](https://github.com/DailybotHQ/cli/commit/93e101aa39e1c033ef4dc156d4f9440f35b3b100))

- **dev**: Install DeepWorkPlan Vim in the container image
  ([#102](https://github.com/DailybotHQ/cli/pull/102),
  [`93e101a`](https://github.com/DailybotHQ/cli/commit/93e101aa39e1c033ef4dc156d4f9440f35b3b100))

- **dev**: Second-pass AI review on herdr-layout and Codex current
  ([#102](https://github.com/DailybotHQ/cli/pull/102),
  [`93e101a`](https://github.com/DailybotHQ/cli/commit/93e101aa39e1c033ef4dc156d4f9440f35b3b100))

### Features

- **dev**: Codex --no-daemon wrapper, herdr-layout, skill upgrades
  ([#102](https://github.com/DailybotHQ/cli/pull/102),
  [`93e101a`](https://github.com/DailybotHQ/cli/commit/93e101aa39e1c033ef4dc156d4f9440f35b3b100))


## v3.15.0 (2026-09-26)

### Bug Fixes

- **dev**: Derive Herdr workspace peer aliases from the live Mac config
  ([#99](https://github.com/DailybotHQ/cli/pull/99),
  [`c7ffc10`](https://github.com/DailybotHQ/cli/commit/c7ffc104a6a4d2dc4afbfb3fddfe40c30580a761))

### Features

- **tasks**: Open-org structure writes for non-guest members
  ([#99](https://github.com/DailybotHQ/cli/pull/99),
  [`c7ffc10`](https://github.com/DailybotHQ/cli/commit/c7ffc104a6a4d2dc4afbfb3fddfe40c30580a761))


## v3.14.3 (2026-09-26)

### Bug Fixes

- **docker**: Allow git in every container working directory
  ([#98](https://github.com/DailybotHQ/cli/pull/98),
  [`b2dda6f`](https://github.com/DailybotHQ/cli/commit/b2dda6f4bbf5acefc3511961c5c952f2ea14401a))

- **docker**: Write safe.directory once per container
  ([#98](https://github.com/DailybotHQ/cli/pull/98),
  [`b2dda6f`](https://github.com/DailybotHQ/cli/commit/b2dda6f4bbf5acefc3511961c5c952f2ea14401a))

### Chores

- **skills**: Upgrade DWP to v5.5.4 and AI Diff Reviewer to v3.1.1
  ([#98](https://github.com/DailybotHQ/cli/pull/98),
  [`b2dda6f`](https://github.com/DailybotHQ/cli/commit/b2dda6f4bbf5acefc3511961c5c952f2ea14401a))

### Continuous Integration

- **review**: Raise public_api_helpers.py to the critical risk tier
  ([#98](https://github.com/DailybotHQ/cli/pull/98),
  [`b2dda6f`](https://github.com/DailybotHQ/cli/commit/b2dda6f4bbf5acefc3511961c5c952f2ea14401a))

### Documentation

- Close the verifier fail-open sentence ([#98](https://github.com/DailybotHQ/cli/pull/98),
  [`b2dda6f`](https://github.com/DailybotHQ/cli/commit/b2dda6f4bbf5acefc3511961c5c952f2ea14401a))

- Document verifier fail-open and the address-review loop
  ([#98](https://github.com/DailybotHQ/cli/pull/98),
  [`b2dda6f`](https://github.com/DailybotHQ/cli/commit/b2dda6f4bbf5acefc3511961c5c952f2ea14401a))

- **review**: Defer three vendored-skill findings upstream
  ([#98](https://github.com/DailybotHQ/cli/pull/98),
  [`b2dda6f`](https://github.com/DailybotHQ/cli/commit/b2dda6f4bbf5acefc3511961c5c952f2ea14401a))


## v3.14.2 (2026-09-25)

### Bug Fixes

- **cli**: Board create takes --project and --key; refuse same-origin upload redirects
  ([#96](https://github.com/DailybotHQ/cli/pull/96),
  [`20167d8`](https://github.com/DailybotHQ/cli/commit/20167d8d68251de7cf647f7b180aae1359026b74))

- **cli**: Say 'upload target' for a redirected upload; pin one-shot same-origin upload
  ([#96](https://github.com/DailybotHQ/cli/pull/96),
  [`20167d8`](https://github.com/DailybotHQ/cli/commit/20167d8d68251de7cf647f7b180aae1359026b74))


## v3.14.1 (2026-09-25)

### Chores

- **skills**: Sync vendored dailybot skill pack to v3.15.0
  ([#95](https://github.com/DailybotHQ/cli/pull/95),
  [`f840937`](https://github.com/DailybotHQ/cli/commit/f8409377ade8c0f1868fd57177c3302925f14cec))


## v3.14.0 (2026-09-25)

### Bug Fixes

- **cli**: Address AI review round 1 on the Tasks PR
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **cli**: Address AI review round 2 on the Tasks PR
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **cli**: Address AI review round 3 on the Tasks PR
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **cli**: Harden Tasks against path injection, terminal escapes and key misuse
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **cli**: Recognize a Tasks preview only by dry_run: true
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **client**: Keep raw bodies free of the JSON Content-Type on the auth retry
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **tasks**: Activity filters the API declares; snapshot shows true totals; escape dry-run ids
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **tasks**: Correct five commands against the published write contract
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **tasks**: Owner filter token is `unowned`; hint when a key lacks Tasks scopes
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **tasks**: Progress reads as progress; goal and project detail show what matters
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **tasks**: Safe attachment downloads; accurate idempotency reference (Final Review)
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **tasks**: Tasks mine scopes and goal get match the API; activity --updated-since
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **tasks**: Write and filter by owner, never assignee or executor
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

### Chores

- **docker**: Share primary agent volumes and keep Codex on login PATH
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

### Code Style

- **tests**: Ruff format the AI review fixes test ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

### Documentation

- **security**: Attachment download boundary (exclusive create, no symlink follow, size cap)
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **tasks**: Destructive-door, idempotency and pin conventions for new Tasks commands
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

### Features

- **cli**: Attachments on comments, projects and goals
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **cli**: Board member add takes a whole team with --team
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **cli**: Filter the Tasks inbox by mentions and event type
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **display**: Show comment replies under their thread
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **tasks**: Board administration — columns, members, labels, saved views
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **tasks**: Board states, members, labels and views reads
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **tasks**: Board update ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **tasks**: Catch-up surface — pulse bands, inbox read, activity cursor, mentions
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **tasks**: Favorites and single saved views ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **tasks**: KEY-n addressing, --sort, board tasks and the Beta notice
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **tasks**: Projects and goals reach web parity ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **tasks**: Task attachments with a hard credential boundary
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **tasks**: Task bulk --dry-run, create --board, declared operations
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **tasks**: Task children, duplicate, events and per-task activity
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **tasks**: Task collaboration — comments, relations, participants, watch, mute
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **tasks**: Task duplicate sends an Idempotency-Key
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

- **tasks**: Tasks Beta — agent-first CLI parity with the web
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))

### Testing

- **tasks**: Enforce the Beta ergonomics bar on every Tasks command
  ([#94](https://github.com/DailybotHQ/cli/pull/94),
  [`bf676c1`](https://github.com/DailybotHQ/cli/commit/bf676c1c8ef40aaea584d52a7cff5994b3275e82))


## v3.13.0 (2026-09-24)

### Bug Fixes

- **devcontainer**: Ask each machine once and do not stamp a reply
  ([#87](https://github.com/DailybotHQ/cli/pull/87),
  [`6c532d0`](https://github.com/DailybotHQ/cli/commit/6c532d0daf6a90d158635226359483aabd7e5335))

- **devcontainer**: Drop the unreachable dbdev verb
  ([#87](https://github.com/DailybotHQ/cli/pull/87),
  [`6c532d0`](https://github.com/DailybotHQ/cli/commit/6c532d0daf6a90d158635226359483aabd7e5335))

- **devcontainer**: Give each CLI satellite its own Herdr port
  ([#87](https://github.com/DailybotHQ/cli/pull/87),
  [`6c532d0`](https://github.com/DailybotHQ/cli/commit/6c532d0daf6a90d158635226359483aabd7e5335))

- **devcontainer**: Install native CLIs as dev-user
  ([#87](https://github.com/DailybotHQ/cli/pull/87),
  [`6c532d0`](https://github.com/DailybotHQ/cli/commit/6c532d0daf6a90d158635226359483aabd7e5335))

- **devcontainer**: Keep an existing workspace folder on first use
  ([#87](https://github.com/DailybotHQ/cli/pull/87),
  [`6c532d0`](https://github.com/DailybotHQ/cli/commit/6c532d0daf6a90d158635226359483aabd7e5335))

- **devcontainer**: Link dbdev to the mounted workspace
  ([#87](https://github.com/DailybotHQ/cli/pull/87),
  [`6c532d0`](https://github.com/DailybotHQ/cli/commit/6c532d0daf6a90d158635226359483aabd7e5335))

- **devcontainer**: Link dbdev when the entrypoint is not root
  ([#87](https://github.com/DailybotHQ/cli/pull/87),
  [`6c532d0`](https://github.com/DailybotHQ/cli/commit/6c532d0daf6a90d158635226359483aabd7e5335))

- **devcontainer**: Mark a mesh answer as a reply ([#87](https://github.com/DailybotHQ/cli/pull/87),
  [`6c532d0`](https://github.com/DailybotHQ/cli/commit/6c532d0daf6a90d158635226359483aabd7e5335))

- **devcontainer**: Refresh the catalog before asking another agent
  ([#87](https://github.com/DailybotHQ/cli/pull/87),
  [`6c532d0`](https://github.com/DailybotHQ/cli/commit/6c532d0daf6a90d158635226359483aabd7e5335))

- **devcontainer**: Stop passing --json to herdr agent list
  ([#87](https://github.com/DailybotHQ/cli/pull/87),
  [`6c532d0`](https://github.com/DailybotHQ/cli/commit/6c532d0daf6a90d158635226359483aabd7e5335))

- **devcontainer**: Trust a new peer key before listing agents
  ([#87](https://github.com/DailybotHQ/cli/pull/87),
  [`6c532d0`](https://github.com/DailybotHQ/cli/commit/6c532d0daf6a90d158635226359483aabd7e5335))

- **devcontainer**: Trust Herdr peer host keys on container start
  ([#87](https://github.com/DailybotHQ/cli/pull/87),
  [`6c532d0`](https://github.com/DailybotHQ/cli/commit/6c532d0daf6a90d158635226359483aabd7e5335))

- **devcontainer**: Trust only the mesh ports, including the Mac
  ([#87](https://github.com/DailybotHQ/cli/pull/87),
  [`6c532d0`](https://github.com/DailybotHQ/cli/commit/6c532d0daf6a90d158635226359483aabd7e5335))

- **devcontainer**: Trust satellite Herdr ports from the CLI container
  ([#87](https://github.com/DailybotHQ/cli/pull/87),
  [`6c532d0`](https://github.com/DailybotHQ/cli/commit/6c532d0daf6a90d158635226359483aabd7e5335))

### Chores

- **devcontainer**: Pin mu-vim v0.7.0 ([#87](https://github.com/DailybotHQ/cli/pull/87),
  [`6c532d0`](https://github.com/DailybotHQ/cli/commit/6c532d0daf6a90d158635226359483aabd7e5335))

### Documentation

- Clarify Herdr layout boot path and start-panes wording
  ([#88](https://github.com/DailybotHQ/cli/pull/88),
  [`e0dff7e`](https://github.com/DailybotHQ/cli/commit/e0dff7e2334784edf03ecd9d248769cb72b77057))

- Document standard Herdr layout (Home · Editor · Development · Agents)
  ([#88](https://github.com/DailybotHQ/cli/pull/88),
  [`e0dff7e`](https://github.com/DailybotHQ/cli/commit/e0dff7e2334784edf03ecd9d248769cb72b77057))

- Reconcile Herdr layout section with SSH attach path
  ([#88](https://github.com/DailybotHQ/cli/pull/88),
  [`e0dff7e`](https://github.com/DailybotHQ/cli/commit/e0dff7e2334784edf03ecd9d248769cb72b77057))

- Standard Herdr layout (Home · Editor · Development · Agents)
  ([#88](https://github.com/DailybotHQ/cli/pull/88),
  [`e0dff7e`](https://github.com/DailybotHQ/cli/commit/e0dff7e2334784edf03ecd9d248769cb72b77057))

- **devcontainer**: Document dbdev agents inside every container
  ([#87](https://github.com/DailybotHQ/cli/pull/87),
  [`6c532d0`](https://github.com/DailybotHQ/cli/commit/6c532d0daf6a90d158635226359483aabd7e5335))

### Features

- Neovim 0.12.5 editor stack and workspace seed ([#87](https://github.com/DailybotHQ/cli/pull/87),
  [`6c532d0`](https://github.com/DailybotHQ/cli/commit/6c532d0daf6a90d158635226359483aabd7e5335))

- **dev**: Add rebuild with Docker cache and optional --no-cache
  ([#87](https://github.com/DailybotHQ/cli/pull/87),
  [`6c532d0`](https://github.com/DailybotHQ/cli/commit/6c532d0daf6a90d158635226359483aabd7e5335))

- **devcontainer**: Let agents ask each other from the agent list
  ([#87](https://github.com/DailybotHQ/cli/pull/87),
  [`6c532d0`](https://github.com/DailybotHQ/cli/commit/6c532d0daf6a90d158635226359483aabd7e5335))

- **devcontainer**: List live Herdr agents without shell injection
  ([#87](https://github.com/DailybotHQ/cli/pull/87),
  [`6c532d0`](https://github.com/DailybotHQ/cli/commit/6c532d0daf6a90d158635226359483aabd7e5335))

- **devcontainer**: Make dbdev agents work inside the container
  ([#87](https://github.com/DailybotHQ/cli/pull/87),
  [`6c532d0`](https://github.com/DailybotHQ/cli/commit/6c532d0daf6a90d158635226359483aabd7e5335))

- **devcontainer**: Mark this session in the agent list
  ([#87](https://github.com/DailybotHQ/cli/pull/87),
  [`6c532d0`](https://github.com/DailybotHQ/cli/commit/6c532d0daf6a90d158635226359483aabd7e5335))

- **devcontainer**: Pin Neovim 0.12.5 and seed without tmp
  ([#87](https://github.com/DailybotHQ/cli/pull/87),
  [`6c532d0`](https://github.com/DailybotHQ/cli/commit/6c532d0daf6a90d158635226359483aabd7e5335))

- **docker**: Add satellite.rebuild for workspace rebuild
  ([#87](https://github.com/DailybotHQ/cli/pull/87),
  [`6c532d0`](https://github.com/DailybotHQ/cli/commit/6c532d0daf6a90d158635226359483aabd7e5335))

- **docker**: Agent-workspace satellite (SSH-only)
  ([#87](https://github.com/DailybotHQ/cli/pull/87),
  [`6c532d0`](https://github.com/DailybotHQ/cli/commit/6c532d0daf6a90d158635226359483aabd7e5335))

- **docker**: Gate coding CLIs and install mu-vim ([#87](https://github.com/DailybotHQ/cli/pull/87),
  [`6c532d0`](https://github.com/DailybotHQ/cli/commit/6c532d0daf6a90d158635226359483aabd7e5335))


## v3.12.0 (2026-09-22)

### Bug Fixes

- **client**: Complete task 17 - surface transport failures as messages instead of tracebacks
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **client**: Keep the idempotency key on an unreadable 2xx too
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **client**: Keep transport failures catchable, and carry the key past a timeout
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: Address all 13 findings from the CI AI review
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: Address the second round of AI review findings
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: Build the idempotency help from IDEMPOTENCY_TTL_HOURS
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: Close the eight contract gaps from the fourth AI review
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: Diagnose the entitlement gate correctly, and map the kill switch
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: Finish the round-4 patterns and align the exit contract
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: Make the two paths agree, and finish the escape sweep
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: One error envelope, and --json on the client-side refusals
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: One write reporter, and make round 8's fixes actually fire
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: Refuse long search queries, and finish the round-9 helper
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: Surface the idempotency key and stop over-warning on previews
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

### Chores

- **skills**: Sync the vendored Dailybot pack to v3.14.0
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

### Code Style

- **tasks**: Apply ruff format to the Tasks surface
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

### Continuous Integration

- **review**: Switch the PR reviewer from cursor to grok
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

### Documentation

- **tasks**: Complete task 21 - document the Tasks command surface, credentials and contracts
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: Fold in the API team's measured answers
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: Give the declined-prompt exit a row agents can branch on
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

### Features

- **dev**: Add rebuild with Docker cache and optional --no-cache
  ([#86](https://github.com/DailybotHQ/cli/pull/86),
  [`f27f1d9`](https://github.com/DailybotHQ/cli/commit/f27f1d9ca956b8fe3e890e70e2c446a3a3511e76))

- **docker**: Add satellite.rebuild for workspace rebuild
  ([#86](https://github.com/DailybotHQ/cli/pull/86),
  [`f27f1d9`](https://github.com/DailybotHQ/cli/commit/f27f1d9ca956b8fe3e890e70e2c446a3a3511e76))

- **docker**: Agent-workspace satellite (SSH-only)
  ([#86](https://github.com/DailybotHQ/cli/pull/86),
  [`f27f1d9`](https://github.com/DailybotHQ/cli/commit/f27f1d9ca956b8fe3e890e70e2c446a3a3511e76))

- **docker**: Satellite.rebuild for agent workspaces
  ([#86](https://github.com/DailybotHQ/cli/pull/86),
  [`f27f1d9`](https://github.com/DailybotHQ/cli/commit/f27f1d9ca956b8fe3e890e70e2c446a3a3511e76))

- **tasks**: Complete task 10 - add project and goal read commands with explicit includes
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: Complete task 11 - add task create, update, move and assign with idempotent retries
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: Complete task 12 - add task collaboration commands (comments, relations, participants,
  labels) ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: Complete task 13 - add destructive task commands with server-previewed consequences
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: Complete task 14 - add task bulk with a required idempotency key and the item cap
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: Complete task 15 - add project update-post and the milestone complete verb
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: Complete task 16 - add board, project and goal container writes with scope-accurate
  refusals ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: Complete task 2 - add the Tasks HTTP foundation to the API client
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: Complete task 3 - dispatch the Tasks error taxonomy on machine-readable codes
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: Complete task 4 - add Tasks renderers and the untrusted-content boundary
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: Complete task 5 - add the tasks read group (status, entitlements, search, activity,
  timeline) ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: Complete task 6 - add tasks changes with cursor lifecycle and window-expiry handling
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: Complete task 7 - add the person-shaped Tasks surface with a single refusal message
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: Complete task 8 - add task list and task get
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: Complete task 9 - add board list, get and snapshot
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: Full Tasks support in the CLI — 43 commands, 19 capabilities
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

### Performance Improvements

- **tasks**: Complete task 19 - hold the Tasks surface to the documented budgets
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

### Testing

- **tasks**: Complete task 18 - harden and audit the Tasks surface
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))

- **tasks**: Complete task 20 - comprehensive coverage for the Tasks surface
  ([#85](https://github.com/DailybotHQ/cli/pull/85),
  [`b780762`](https://github.com/DailybotHQ/cli/commit/b780762183be4b6c9971ef293f1ea2c8aac654f8))


## v3.11.0 (2026-09-18)

### Bug Fixes

- Set shutdownAction in the tracked devcontainer example - Task 10 of PLAN_dev_stack_launcher
  ([#84](https://github.com/DailybotHQ/cli/pull/84),
  [`5a7a034`](https://github.com/DailybotHQ/cli/commit/5a7a034950c542303d3ea4ef6ac8c6dce5075635))

- **dev.sh**: Create env files private, not world-readable
  ([#84](https://github.com/DailybotHQ/cli/pull/84),
  [`5a7a034`](https://github.com/DailybotHQ/cli/commit/5a7a034950c542303d3ea4ef6ac8c6dce5075635))

- **dev.sh**: Do not double-prefix a mount source that is already qualified
  ([#84](https://github.com/DailybotHQ/cli/pull/84),
  [`5a7a034`](https://github.com/DailybotHQ/cli/commit/5a7a034950c542303d3ea4ef6ac8c6dce5075635))

- **dev.sh**: Refuse a temp override directory we do not own
  ([#84](https://github.com/DailybotHQ/cli/pull/84),
  [`5a7a034`](https://github.com/DailybotHQ/cli/commit/5a7a034950c542303d3ea4ef6ac8c6dce5075635))

- **dev.sh**: Resolve the compose project per repository in ls
  ([#84](https://github.com/DailybotHQ/cli/pull/84),
  [`5a7a034`](https://github.com/DailybotHQ/cli/commit/5a7a034950c542303d3ea4ef6ac8c6dce5075635))

- **docker**: Create the container env file 0600 from the first byte
  ([#84](https://github.com/DailybotHQ/cli/pull/84),
  [`5a7a034`](https://github.com/DailybotHQ/cli/commit/5a7a034950c542303d3ea4ef6ac8c6dce5075635))

- **docker**: Give Herdr shells the PATH and the environment they were missing
  ([#84](https://github.com/DailybotHQ/cli/pull/84),
  [`5a7a034`](https://github.com/DailybotHQ/cli/commit/5a7a034950c542303d3ea4ef6ac8c6dce5075635))

- **docker**: Keep the SSH host key in the volume, not in the image
  ([#84](https://github.com/DailybotHQ/cli/pull/84),
  [`5a7a034`](https://github.com/DailybotHQ/cli/commit/5a7a034950c542303d3ea4ef6ac8c6dce5075635))

- **docker**: Link the agent state volumes to the paths those CLIs write
  ([#84](https://github.com/DailybotHQ/cli/pull/84),
  [`5a7a034`](https://github.com/DailybotHQ/cli/commit/5a7a034950c542303d3ea4ef6ac8c6dce5075635))

- **docker**: Open Herdr panes in the project, not $HOME
  ([#84](https://github.com/DailybotHQ/cli/pull/84),
  [`5a7a034`](https://github.com/DailybotHQ/cli/commit/5a7a034950c542303d3ea4ef6ac8c6dce5075635))

- **docker**: Persist the Herdr session and give it its own volume
  ([#84](https://github.com/DailybotHQ/cli/pull/84),
  [`5a7a034`](https://github.com/DailybotHQ/cli/commit/5a7a034950c542303d3ea4ef6ac8c6dce5075635))

- **docker**: Restore the sshd hardening a missing && had silently dropped
  ([#84](https://github.com/DailybotHQ/cli/pull/84),
  [`5a7a034`](https://github.com/DailybotHQ/cli/commit/5a7a034950c542303d3ea4ef6ac8c6dce5075635))

- **docker**: Rewrite the Herdr [terminal] table instead of appending a second one
  ([#84](https://github.com/DailybotHQ/cli/pull/84),
  [`5a7a034`](https://github.com/DailybotHQ/cli/commit/5a7a034950c542303d3ea4ef6ac8c6dce5075635))

- **docker**: Seed shell_mode = login, the value the entrypoint repairs to
  ([#84](https://github.com/DailybotHQ/cli/pull/84),
  [`5a7a034`](https://github.com/DailybotHQ/cli/commit/5a7a034950c542303d3ea4ef6ac8c6dce5075635))

- **docker**: Stop leaving the Herdr config root-owned, and repair its bootstrap
  ([#84](https://github.com/DailybotHQ/cli/pull/84),
  [`5a7a034`](https://github.com/DailybotHQ/cli/commit/5a7a034950c542303d3ea4ef6ac8c6dce5075635))

### Chores

- Add root dev stack launcher for contributors - Task 9 of PLAN_dev_stack_launcher
  ([#84](https://github.com/DailybotHQ/cli/pull/84),
  [`5a7a034`](https://github.com/DailybotHQ/cli/commit/5a7a034950c542303d3ea4ef6ac8c6dce5075635))

- Re-sync dev.sh with the .env backup fix - Task 12 of PLAN_dev_stack_launcher
  ([#84](https://github.com/DailybotHQ/cli/pull/84),
  [`5a7a034`](https://github.com/DailybotHQ/cli/commit/5a7a034950c542303d3ea4ef6ac8c6dce5075635))

- Re-sync dev.sh with the ignore mechanism and the target fix
  ([#84](https://github.com/DailybotHQ/cli/pull/84),
  [`5a7a034`](https://github.com/DailybotHQ/cli/commit/5a7a034950c542303d3ea4ef6ac8c6dce5075635))

### Documentation

- Correct what this branch actually publishes, and de-duplicate the welcome
  ([#84](https://github.com/DailybotHQ/cli/pull/84),
  [`5a7a034`](https://github.com/DailybotHQ/cli/commit/5a7a034950c542303d3ea4ef6ac8c6dce5075635))

- Do not name an internal compose project in a public repo
  ([#84](https://github.com/DailybotHQ/cli/pull/84),
  [`5a7a034`](https://github.com/DailybotHQ/cli/commit/5a7a034950c542303d3ea4ef6ac8c6dce5075635))

- **docker**: Do not name a private sibling repository in a public one
  ([#84](https://github.com/DailybotHQ/cli/pull/84),
  [`5a7a034`](https://github.com/DailybotHQ/cli/commit/5a7a034950c542303d3ea4ef6ac8c6dce5075635))

### Features

- **docker**: Run every coding agent, Herdr and sshd in the dev container
  ([#84](https://github.com/DailybotHQ/cli/pull/84),
  [`5a7a034`](https://github.com/DailybotHQ/cli/commit/5a7a034950c542303d3ea4ef6ac8c6dce5075635))


## v3.10.0 (2026-09-18)

### Bug Fixes

- Set shutdownAction in the tracked devcontainer example - Task 10 of PLAN_dev_stack_launcher
  ([#82](https://github.com/DailybotHQ/cli/pull/82),
  [`5cd2408`](https://github.com/DailybotHQ/cli/commit/5cd2408e7097521670c46004a4eaef669b49e9be))

- **dev.sh**: Create env files private, not world-readable
  ([#82](https://github.com/DailybotHQ/cli/pull/82),
  [`5cd2408`](https://github.com/DailybotHQ/cli/commit/5cd2408e7097521670c46004a4eaef669b49e9be))

- **dev.sh**: Do not double-prefix a mount source that is already qualified
  ([#82](https://github.com/DailybotHQ/cli/pull/82),
  [`5cd2408`](https://github.com/DailybotHQ/cli/commit/5cd2408e7097521670c46004a4eaef669b49e9be))

- **dev.sh**: Refuse a temp override directory we do not own
  ([#82](https://github.com/DailybotHQ/cli/pull/82),
  [`5cd2408`](https://github.com/DailybotHQ/cli/commit/5cd2408e7097521670c46004a4eaef669b49e9be))

- **dev.sh**: Resolve the compose project per repository in ls
  ([#82](https://github.com/DailybotHQ/cli/pull/82),
  [`5cd2408`](https://github.com/DailybotHQ/cli/commit/5cd2408e7097521670c46004a4eaef669b49e9be))

- **docker**: Create the container env file 0600 from the first byte
  ([#82](https://github.com/DailybotHQ/cli/pull/82),
  [`5cd2408`](https://github.com/DailybotHQ/cli/commit/5cd2408e7097521670c46004a4eaef669b49e9be))

- **docker**: Give Herdr shells the PATH and the environment they were missing
  ([#82](https://github.com/DailybotHQ/cli/pull/82),
  [`5cd2408`](https://github.com/DailybotHQ/cli/commit/5cd2408e7097521670c46004a4eaef669b49e9be))

- **docker**: Open Herdr panes in the project, not $HOME
  ([#82](https://github.com/DailybotHQ/cli/pull/82),
  [`5cd2408`](https://github.com/DailybotHQ/cli/commit/5cd2408e7097521670c46004a4eaef669b49e9be))

- **docker**: Persist the Herdr session and give it its own volume
  ([#82](https://github.com/DailybotHQ/cli/pull/82),
  [`5cd2408`](https://github.com/DailybotHQ/cli/commit/5cd2408e7097521670c46004a4eaef669b49e9be))

- **docker**: Rewrite the Herdr [terminal] table instead of appending a second one
  ([#82](https://github.com/DailybotHQ/cli/pull/82),
  [`5cd2408`](https://github.com/DailybotHQ/cli/commit/5cd2408e7097521670c46004a4eaef669b49e9be))

- **docker**: Seed shell_mode = login, the value the entrypoint repairs to
  ([#82](https://github.com/DailybotHQ/cli/pull/82),
  [`5cd2408`](https://github.com/DailybotHQ/cli/commit/5cd2408e7097521670c46004a4eaef669b49e9be))

- **docker**: Stop leaving the Herdr config root-owned, and repair its bootstrap
  ([#82](https://github.com/DailybotHQ/cli/pull/82),
  [`5cd2408`](https://github.com/DailybotHQ/cli/commit/5cd2408e7097521670c46004a4eaef669b49e9be))

### Chores

- Add root dev stack launcher for contributors - Task 9 of PLAN_dev_stack_launcher
  ([#82](https://github.com/DailybotHQ/cli/pull/82),
  [`5cd2408`](https://github.com/DailybotHQ/cli/commit/5cd2408e7097521670c46004a4eaef669b49e9be))

- Re-sync dev.sh with the .env backup fix - Task 12 of PLAN_dev_stack_launcher
  ([#82](https://github.com/DailybotHQ/cli/pull/82),
  [`5cd2408`](https://github.com/DailybotHQ/cli/commit/5cd2408e7097521670c46004a4eaef669b49e9be))

- Re-sync dev.sh with the ignore mechanism and the target fix
  ([#82](https://github.com/DailybotHQ/cli/pull/82),
  [`5cd2408`](https://github.com/DailybotHQ/cli/commit/5cd2408e7097521670c46004a4eaef669b49e9be))

### Documentation

- Correct what this branch actually publishes, and de-duplicate the welcome
  ([#82](https://github.com/DailybotHQ/cli/pull/82),
  [`5cd2408`](https://github.com/DailybotHQ/cli/commit/5cd2408e7097521670c46004a4eaef669b49e9be))

- Do not name an internal compose project in a public repo
  ([#82](https://github.com/DailybotHQ/cli/pull/82),
  [`5cd2408`](https://github.com/DailybotHQ/cli/commit/5cd2408e7097521670c46004a4eaef669b49e9be))

- **docker**: Do not name a private sibling repository in a public one
  ([#82](https://github.com/DailybotHQ/cli/pull/82),
  [`5cd2408`](https://github.com/DailybotHQ/cli/commit/5cd2408e7097521670c46004a4eaef669b49e9be))

### Features

- **docker**: Run every coding agent, Herdr and sshd in the dev container
  ([#82](https://github.com/DailybotHQ/cli/pull/82),
  [`5cd2408`](https://github.com/DailybotHQ/cli/commit/5cd2408e7097521670c46004a4eaef669b49e9be))


## v3.9.1 (2026-09-14)

### Chores

- **agents**: Upgrade vendored DWP skill pack to v5.3.0
  ([#81](https://github.com/DailybotHQ/cli/pull/81),
  [`bb15345`](https://github.com/DailybotHQ/cli/commit/bb1534596ee5160e1a03247a4060a9d3344cd002))

- **skills**: Sync vendored dailybot skill pack to v3.13.0
  ([#80](https://github.com/DailybotHQ/cli/pull/80),
  [`f6fd985`](https://github.com/DailybotHQ/cli/commit/f6fd985638c6595ffe0c9bc74b3401a8e40dbb1b))


## v3.9.0 (2026-08-30)

### Bug Fixes

- **cli**: Format label assign commands for ruff
  ([`0dc1e64`](https://github.com/DailybotHQ/cli/commit/0dc1e646d9e6493ce1b5a141abeb6b35bd8313eb))

- **cli**: Satisfy ruff on label delete confirm and unused pytest import
  ([`b444cd3`](https://github.com/DailybotHQ/cli/commit/b444cd325c13d4762b169a4c15a5b86924320fdb))

- **release**: Pin PSR past GitPython 3.1.60 Actor.name_email_regex break
  ([#79](https://github.com/DailybotHQ/cli/pull/79),
  [`50bc734`](https://github.com/DailybotHQ/cli/commit/50bc734bed578eaada15b7454097b43bf5d1fcab))

- **tests**: Normalize output for profile checks in env commands tests
  ([`8eae337`](https://github.com/DailybotHQ/cli/commit/8eae33744ab3b391e6be93b1dcbc8c5dc7c6b315))

### Chores

- **skills**: Sync vendored dailybot skill pack to v3.11.0
  ([#77](https://github.com/DailybotHQ/cli/pull/77),
  [`e18e8cb`](https://github.com/DailybotHQ/cli/commit/e18e8cb20a217a006e3bc6c16cfaa0b0d2b1b2b3))

### Features

- **cli**: Add label and featured commands for CORE-2362
  ([`d9dd99c`](https://github.com/DailybotHQ/cli/commit/d9dd99c4055fea1614b0a42f43888e4f53834b0a))

- **cli**: Assign organization Labels on forms, check-ins, and workflows
  ([`44e7f8f`](https://github.com/DailybotHQ/cli/commit/44e7f8f08ffc97c5080fc2abec5d829871bf8701))

- **cli**: Forward Labels/Featured enrichment on list APIs
  ([`398257e`](https://github.com/DailybotHQ/cli/commit/398257e63057f6004e9d156c131f60cd2ad2a3e4))

### Refactoring

- **cli**: Streamline API request formatting and improve error handling in label commands
  ([`ea9fc9c`](https://github.com/DailybotHQ/cli/commit/ea9fc9c52a387b5bdaec0b2fc0fd93891426a3a2))


## v3.8.0 (2026-07-24)

### Bug Fixes

- **chat**: Address AI review findings on buttons/workflow trigger
  ([#76](https://github.com/DailybotHQ/cli/pull/76),
  [`dc87849`](https://github.com/DailybotHQ/cli/commit/dc8784945ea6edce5b7702cc4b45d1e2ffe52ae9))

### Code Style

- Apply ruff format to chat/workflow button changes
  ([#76](https://github.com/DailybotHQ/cli/pull/76),
  [`dc87849`](https://github.com/DailybotHQ/cli/commit/dc8784945ea6edce5b7702cc4b45d1e2ffe52ae9))

### Features

- **chat**: Interactive button contract + workflow trigger
  ([#76](https://github.com/DailybotHQ/cli/pull/76),
  [`dc87849`](https://github.com/DailybotHQ/cli/commit/dc8784945ea6edce5b7702cc4b45d1e2ffe52ae9))


## v3.7.4 (2026-07-17)

### Bug Fixes

- **ci**: PR-review follow-ups that missed the #73 merge window
  ([#74](https://github.com/DailybotHQ/cli/pull/74),
  [`f14e44e`](https://github.com/DailybotHQ/cli/commit/f14e44e2e469407290556ef429157b6fe2c4d857))

- **ci**: Run label bootstrap unconditionally to break the Ready chicken-and-egg
  ([#74](https://github.com/DailybotHQ/cli/pull/74),
  [`f14e44e`](https://github.com/DailybotHQ/cli/commit/f14e44e2e469407290556ef429157b6fe2c4d857))

- **ci**: Skip AI review gate on fork heads + pin action to v2.0.0
  ([#73](https://github.com/DailybotHQ/cli/pull/73),
  [`1b8127a`](https://github.com/DailybotHQ/cli/commit/1b8127a6b3ea02bd971bbf618591bccb7c583312))

- **tui**: Spell DAILYBOT correctly in the chat pixel logo
  ([#75](https://github.com/DailybotHQ/cli/pull/75),
  [`ef54dcf`](https://github.com/DailybotHQ/cli/commit/ef54dcfa286d284bf4cb33877a01b3028b519744))

### Chores

- **agents**: Upgrade DWP to 2.17.0 + AI Diff Reviewer Flow B [skip release]
  ([#73](https://github.com/DailybotHQ/cli/pull/73),
  [`1b8127a`](https://github.com/DailybotHQ/cli/commit/1b8127a6b3ea02bd971bbf618591bccb7c583312))

- **agents**: Upgrade DWP to 2.17.0 and add AI Diff Reviewer Flow B
  ([#73](https://github.com/DailybotHQ/cli/pull/73),
  [`1b8127a`](https://github.com/DailybotHQ/cli/commit/1b8127a6b3ea02bd971bbf618591bccb7c583312))

### Documentation

- **ci**: Address AI review findings — command delegators + label-gate caveats
  ([#73](https://github.com/DailybotHQ/cli/pull/73),
  [`1b8127a`](https://github.com/DailybotHQ/cli/commit/1b8127a6b3ea02bd971bbf618591bccb7c583312))

- **release**: Align RELEASE_AND_DISTRIBUTION.md with the two-case [skip release] policy
  ([#74](https://github.com/DailybotHQ/cli/pull/74),
  [`f14e44e`](https://github.com/DailybotHQ/cli/commit/f14e44e2e469407290556ef429157b6fe2c4d857))

- **release**: Codify the vendored agent-tooling [skip release] use case
  ([#73](https://github.com/DailybotHQ/cli/pull/73),
  [`1b8127a`](https://github.com/DailybotHQ/cli/commit/1b8127a6b3ea02bd971bbf618591bccb7c583312))


## v3.7.3 (2026-07-14)

### Chores

- **skills**: Sync vendored dailybot skill pack to v3.10.3
  ([#72](https://github.com/DailybotHQ/cli/pull/72),
  [`02c3938`](https://github.com/DailybotHQ/cli/commit/02c3938aa6c6803f787ae28cc98451afa90a3dec))


## v3.7.2 (2026-07-14)

### Bug Fixes

- **kudos**: Parse the real wall-of-fame payload and render the leaderboard
  ([#71](https://github.com/DailybotHQ/cli/pull/71),
  [`689dc49`](https://github.com/DailybotHQ/cli/commit/689dc490f76fda321ab719782de7cada496ec10e))


## v3.7.1 (2026-07-14)

### Chores

- **skills**: Sync vendored dailybot skill pack to v3.10.2
  ([#70](https://github.com/DailybotHQ/cli/pull/70),
  [`c1838dd`](https://github.com/DailybotHQ/cli/commit/c1838dd49f93c327383209fcdb79b646f8a04037))

### Documentation

- **env**: Genericize hostnames in the env.json example (rule 11.a)
  ([#70](https://github.com/DailybotHQ/cli/pull/70),
  [`c1838dd`](https://github.com/DailybotHQ/cli/commit/c1838dd49f93c327383209fcdb79b646f8a04037))

- **readme**: Raise version pin examples to the 3.7.0 baseline
  ([#70](https://github.com/DailybotHQ/cli/pull/70),
  [`c1838dd`](https://github.com/DailybotHQ/cli/commit/c1838dd49f93c327383209fcdb79b646f8a04037))

- **readme,skills**: 3.7.0 as the documented baseline + sync vendored skill pack to v3.10.2
  ([#70](https://github.com/DailybotHQ/cli/pull/70),
  [`c1838dd`](https://github.com/DailybotHQ/cli/commit/c1838dd49f93c327383209fcdb79b646f8a04037))


## v3.7.0 (2026-07-14)

### Bug Fixes

- **client**: Silent Bearer→API-key retry on 401/403 for env.json UX
  ([#69](https://github.com/DailybotHQ/cli/pull/69),
  [`b8ca2a3`](https://github.com/DailybotHQ/cli/commit/b8ca2a34482aa0e9f4aff4ac25b1d5af83fe862e))

- **env**: Fire refuse-if-tracked guard from root cli() + strict docs audit
  ([#69](https://github.com/DailybotHQ/cli/pull/69),
  [`b8ca2a3`](https://github.com/DailybotHQ/cli/commit/b8ca2a34482aa0e9f4aff4ac25b1d5af83fe862e))

- **env**: Make env.json precedence real on the wire + harden the guard
  ([#69](https://github.com/DailybotHQ/cli/pull/69),
  [`b8ca2a3`](https://github.com/DailybotHQ/cli/commit/b8ca2a34482aa0e9f4aff4ac25b1d5af83fe862e))

### Code Style

- **client,tests**: Apply `ruff format` to api_client + tests
  ([#69](https://github.com/DailybotHQ/cli/pull/69),
  [`b8ca2a3`](https://github.com/DailybotHQ/cli/commit/b8ca2a34482aa0e9f4aff4ac25b1d5af83fe862e))

### Features

- **env**: Add .dailybot/env.json per-repo API key override
  ([#69](https://github.com/DailybotHQ/cli/pull/69),
  [`b8ca2a3`](https://github.com/DailybotHQ/cli/commit/b8ca2a34482aa0e9f4aff4ac25b1d5af83fe862e))


## v3.6.1 (2026-07-13)

### Chores

- **skills**: Sync vendored dailybot skill pack to v3.9.0 + bump CLI pin
  ([#68](https://github.com/DailybotHQ/cli/pull/68),
  [`390e2fa`](https://github.com/DailybotHQ/cli/commit/390e2fad07d78bd29c60db612accda3e7b70a603))


## v3.6.0 (2026-07-13)

### Documentation

- **forms**: Update list visibility to reflect org-wide access
  ([#67](https://github.com/DailybotHQ/cli/pull/67),
  [`d241945`](https://github.com/DailybotHQ/cli/commit/d2419452ce81ded76b3aa8c451bc7e0323c3bab5))

### Features

- **form**: Add --owner filter, form owners picker, and migrate --mine to owner_user_ids
  ([#67](https://github.com/DailybotHQ/cli/pull/67),
  [`d241945`](https://github.com/DailybotHQ/cli/commit/d2419452ce81ded76b3aa8c451bc7e0323c3bab5))

- **form**: Owner filter, form owners picker, and org-wide list visibility
  ([#67](https://github.com/DailybotHQ/cli/pull/67),
  [`d241945`](https://github.com/DailybotHQ/cli/commit/d2419452ce81ded76b3aa8c451bc7e0323c3bab5))


## v3.5.2 (2026-07-13)

### Bug Fixes

- **tests**: Reset _app_url_override in test_get_app_url_default
  ([#66](https://github.com/DailybotHQ/cli/pull/66),
  [`b8e90c3`](https://github.com/DailybotHQ/cli/commit/b8e90c3dbd76c57a6a07ec794bbb7a916aaf630c))

### Chores

- **docker**: Bump devcontainer CLI pin to >= 3.5.1
  ([#66](https://github.com/DailybotHQ/cli/pull/66),
  [`b8e90c3`](https://github.com/DailybotHQ/cli/commit/b8e90c3dbd76c57a6a07ec794bbb7a916aaf630c))

- **skills**: Sync vendored dailybot skill pack to v3.7.1
  ([#66](https://github.com/DailybotHQ/cli/pull/66),
  [`b8e90c3`](https://github.com/DailybotHQ/cli/commit/b8e90c3dbd76c57a6a07ec794bbb7a916aaf630c))

- **skills**: Sync vendored skill pack v3.7.1 + bump devcontainer CLI pin
  ([#66](https://github.com/DailybotHQ/cli/pull/66),
  [`b8e90c3`](https://github.com/DailybotHQ/cli/commit/b8e90c3dbd76c57a6a07ec794bbb7a916aaf630c))


## v3.5.1 (2026-07-13)

### Bug Fixes

- **client**: Auto-retry agent requests with Bearer when API key is rejected
  ([#64](https://github.com/DailybotHQ/cli/pull/64),
  [`ff23b9e`](https://github.com/DailybotHQ/cli/commit/ff23b9e97f4783dfa5b6e4c128f523d42c66b86b))

### Code Style

- Apply ruff format ([#64](https://github.com/DailybotHQ/cli/pull/64),
  [`ff23b9e`](https://github.com/DailybotHQ/cli/commit/ff23b9e97f4783dfa5b6e4c128f523d42c66b86b))

- **tests**: Combine nested with statements (ruff SIM117)
  ([#64](https://github.com/DailybotHQ/cli/pull/64),
  [`ff23b9e`](https://github.com/DailybotHQ/cli/commit/ff23b9e97f4783dfa5b6e4c128f523d42c66b86b))

### Refactoring

- **client**: Unify auth priority — Bearer first everywhere
  ([#64](https://github.com/DailybotHQ/cli/pull/64),
  [`ff23b9e`](https://github.com/DailybotHQ/cli/commit/ff23b9e97f4783dfa5b6e4c128f523d42c66b86b))


## v3.5.0 (2026-07-12)

### Chores

- **skill**: Sync vendored forms skill with agent-skill v3.5.0
  ([#63](https://github.com/DailybotHQ/cli/pull/63),
  [`f4e7ddc`](https://github.com/DailybotHQ/cli/commit/f4e7ddcfa882981fa83ec8b1d373a7fbe7529757))

### Features

- **form**: Add --automation and --anonymous flags to form submit
  ([#63](https://github.com/DailybotHQ/cli/pull/63),
  [`f4e7ddc`](https://github.com/DailybotHQ/cli/commit/f4e7ddcfa882981fa83ec8b1d373a7fbe7529757))

- **form**: Add --guest-name, --guest-email, --source flags to form submit
  ([#63](https://github.com/DailybotHQ/cli/pull/63),
  [`f4e7ddc`](https://github.com/DailybotHQ/cli/commit/f4e7ddcfa882981fa83ec8b1d373a7fbe7529757))

- **form**: Add filtering, sorting, and source flags to form list and responses
  ([#63](https://github.com/DailybotHQ/cli/pull/63),
  [`f4e7ddc`](https://github.com/DailybotHQ/cli/commit/f4e7ddcfa882981fa83ec8b1d373a7fbe7529757))

- **form**: Full forms filtering, sorting, automation & guest identity
  ([#63](https://github.com/DailybotHQ/cli/pull/63),
  [`f4e7ddc`](https://github.com/DailybotHQ/cli/commit/f4e7ddcfa882981fa83ec8b1d373a7fbe7529757))


## v3.4.0 (2026-07-12)

### Features

- **cli**: Add --app-url flag, dashboard URL catalog, and skill pack sync
  ([#62](https://github.com/DailybotHQ/cli/pull/62),
  [`30c4979`](https://github.com/DailybotHQ/cli/commit/30c4979b2d10c4c0f411e536bc09a155ac2b6b80))


## v3.3.0 (2026-07-12)

### Bug Fixes

- **ci**: Resolve mypy unreachable error and fix display escaping test
  ([#60](https://github.com/DailybotHQ/cli/pull/60),
  [`bbf1106`](https://github.com/DailybotHQ/cli/commit/bbf11060163be15007617ba0983cfc054f9e72b8))

- **cli**: Add client-side search query length validation (CORE-2263)
  ([#60](https://github.com/DailybotHQ/cli/pull/60),
  [`bbf1106`](https://github.com/DailybotHQ/cli/commit/bbf11060163be15007617ba0983cfc054f9e72b8))

- **cli**: Resolve QA findings + conversation participant limit (CORE-2259)
  ([#60](https://github.com/DailybotHQ/cli/pull/60),
  [`bbf1106`](https://github.com/DailybotHQ/cli/commit/bbf11060163be15007617ba0983cfc054f9e72b8))

- **cli**: Resolve QA findings from CLI 3.2.x full-suite (CORE-2259)
  ([#60](https://github.com/DailybotHQ/cli/pull/60),
  [`bbf1106`](https://github.com/DailybotHQ/cli/commit/bbf11060163be15007617ba0983cfc054f9e72b8))

### Code Style

- **cli**: Apply ruff format to status, api_client_test, public_api_commands_test
  ([#60](https://github.com/DailybotHQ/cli/pull/60),
  [`bbf1106`](https://github.com/DailybotHQ/cli/commit/bbf11060163be15007617ba0983cfc054f9e72b8))

### Features

- **conversation**: Enforce Slack MPIM participant limit (max 7 + bot)
  ([#60](https://github.com/DailybotHQ/cli/pull/60),
  [`bbf1106`](https://github.com/DailybotHQ/cli/commit/bbf11060163be15007617ba0983cfc054f9e72b8))


## v3.2.2 (2026-07-11)

### Chores

- **ci**: Pin dev-container CLI floor to >=3.2.1 ([#58](https://github.com/DailybotHQ/cli/pull/58),
  [`844d37a`](https://github.com/DailybotHQ/cli/commit/844d37a1b09708d059b034a9114bbfefea80547d))

### Documentation

- **skill**: Sync vendored DeepWorkPlan skill to v2.16.0
  ([#59](https://github.com/DailybotHQ/cli/pull/59),
  [`df089ba`](https://github.com/DailybotHQ/cli/commit/df089ba6810d6bd74c4c3c0d0fcb52b77b9776c3))


## v3.2.1 (2026-07-11)

### Documentation

- **skill**: Sync vendored skill pack to v3.4.0 and pin dev container to CLI >= 3.2.0
  ([`d8d3bc4`](https://github.com/DailybotHQ/cli/commit/d8d3bc4c29afe4c997391fa6f374461efbbf5164))


## v3.2.0 (2026-07-11)

### Features

- **cli**: Org-scoped form list (--mine) and Slack group DM support (conversation open)
  ([`e8b4d06`](https://github.com/DailybotHQ/cli/commit/e8b4d0604f78e8b2cfb1de04d8825336ad88d179))


## v3.1.3 (2026-07-10)

### Documentation

- **skill**: Sync vendored skill pack to v3.3.0 and pin dev container to CLI >= 3.1.2
  ([`e73ce7c`](https://github.com/DailybotHQ/cli/commit/e73ce7ce8454947d3c060e1cd02917824b0c01be))


## v3.1.2 (2026-07-10)

### Bug Fixes

- **kudos**: Align with the API's role-audit fixes (org-admin code + kudos filter)
  ([`f21d980`](https://github.com/DailybotHQ/cli/commit/f21d980b92391179af0d3250252a952375d21835))


## v3.1.1 (2026-07-10)

### Documentation

- **skill**: Sync vendored Dailybot skill pack to v3.2.0
  ([`429e653`](https://github.com/DailybotHQ/cli/commit/429e653783e1a015010906fa7e3b27803b7e9203))


## v3.1.0 (2026-07-10)

### Features

- **cli**: Migrate to the always-paginated, uuid-keyed public API
  ([`3561f71`](https://github.com/DailybotHQ/cli/commit/3561f71427b59659e93f8d708818d815c18f8cf5))


## v3.0.2 (2026-07-10)

### Chores

- **docs**: Sync vendored Dailybot skill pack to v3.0.1
  ([`c33dde4`](https://github.com/DailybotHQ/cli/commit/c33dde492a47572799b7d6002b9db5f558ed5797))


## v3.0.1 (2026-07-10)

### Bug Fixes

- **docker**: Make the curl-pipe install fail loudly instead of silently skipping
  ([`23dbdd7`](https://github.com/DailybotHQ/cli/commit/23dbdd7b40acb0ef94f0bc28b98edb9c167b4096))


## v3.0.0 (2026-07-10)

### Features

- Align CLI major with the Dailybot agent skill pack (3.0)
  ([`b557979`](https://github.com/DailybotHQ/cli/commit/b557979adf9c7f3dce0dc0b6d1873ca555b57e08))

### Breaking Changes

- The CLI major version now tracks the Dailybot agent skill pack major line (3.x). No functional API
  change relative to 2.x.


## v2.0.1 (2026-07-10)

### Documentation

- **skill**: Sync vendored Dailybot skill pack to 3.0.0
  ([`9372cac`](https://github.com/DailybotHQ/cli/commit/9372cacb402c8bd5c122a1bbb84c3357e8cc415d))


## v2.0.0 (2026-07-10)

### Features

- Cut 2.0.0 and document the public-API-parity breaking changes
  ([`b423702`](https://github.com/DailybotHQ/cli/commit/b4237022740a87e984a48c8380779840cf4dbf5a))

### Breaking Changes

- List commands now return a paginated {count,next,previous,results} envelope and error handling
  dispatches on machine-readable codes. These consumer-visible contract changes shipped in 1.20.0
  and are now versioned as 2.0.0.


## v1.20.0 (2026-07-10)

### Chores

- **security**: Security review - Task 13 of PLAN_cli_full_public_api_support
  ([`33c96f8`](https://github.com/DailybotHQ/cli/commit/33c96f887725ac893b27a2af83ee20b744db16c6))

- **skills**: Skills & agents discovery - Task 14 of PLAN_cli_full_public_api_support
  ([`8a30f0f`](https://github.com/DailybotHQ/cli/commit/8a30f0f6cb49d7c16e4bdde954a1eb250b269444))

### Documentation

- **cli**: Document new commands, query flags, error codes - Task 10 of
  PLAN_cli_full_public_api_support
  ([`49a22e9`](https://github.com/DailybotHQ/cli/commit/49a22e930d81dd25fb3e0d9315b2b5a7b6a62eb1))

### Features

- **chat**: Add --send-as-user / --send-as-me identity - Task 12 of PLAN_cli_full_public_api_support
  ([`89a32bc`](https://github.com/DailybotHQ/cli/commit/89a32bc741c39c52514b77981bb1fafca4ad8925))

- **cli**: Add kudos list / org / wall-of-fame commands - Task 8 of PLAN_cli_full_public_api_support
  ([`e4bbdfa`](https://github.com/DailybotHQ/cli/commit/e4bbdfa3175639df292335021efbeb9277e23c70))

- **cli**: Add me / org / user get read-only commands - Task 7 of PLAN_cli_full_public_api_support
  ([`3361cc7`](https://github.com/DailybotHQ/cli/commit/3361cc70ba539f8ae12037d349cfb870b11efe54))

- **cli**: Add shared query-flags module - Task 5 of PLAN_cli_full_public_api_support
  ([`9be7f43`](https://github.com/DailybotHQ/cli/commit/9be7f433d92a63cdbe261e6296ed81ad69e247d9))

- **cli**: Add workflow list / get read commands - Task 9 of PLAN_cli_full_public_api_support
  ([`ed79cef`](https://github.com/DailybotHQ/cli/commit/ed79cef9711c382a786fc0036fa6efa90f37b22b))

- **cli**: Wire shared query flags into list commands - Task 6 of PLAN_cli_full_public_api_support
  ([`16a6f3d`](https://github.com/DailybotHQ/cli/commit/16a6f3ddb27ea51608a86a8a672cb6d0888197b1))

- **client**: Add shared paginated-GET helper - Task 1 of PLAN_cli_full_public_api_support
  ([`d603795`](https://github.com/DailybotHQ/cli/commit/d60379598f2e939084c65b85a90259c9b7c84f2e))

- **client**: Confirm API-key parity and keep logout Bearer-only - Task 4 of
  PLAN_cli_full_public_api_support
  ([`20abc57`](https://github.com/DailybotHQ/cli/commit/20abc57e61081d77630bbf1758a34b834dfc8891))

- **client**: Dispatch on error codes and handle rate limits - Task 2 of
  PLAN_cli_full_public_api_support
  ([`4a3e02b`](https://github.com/DailybotHQ/cli/commit/4a3e02b1c576fac9b0a528ce7368f4f6b49c064e))

- **config**: Free-plan awareness + allowlist short-circuit - Task 3 of
  PLAN_cli_full_public_api_support
  ([`123d157`](https://github.com/DailybotHQ/cli/commit/123d15717529f4ec1e51cf7798652b7cab0e3a4f))

### Testing

- **cli**: Comprehensive integration coverage of backend checklist - Task 11 of
  PLAN_cli_full_public_api_support
  ([`090597a`](https://github.com/DailybotHQ/cli/commit/090597a00febdd7eaf7521f9a25404024723788b))


## v1.19.2 (2026-07-08)

### Documentation

- **skill**: Sync vendored skill to 1.8.5 + resolve version-treadmill and config gaps
  ([`5f58e55`](https://github.com/DailybotHQ/cli/commit/5f58e55fc45f96e167e6a55ce94ba4b18f9e1f79))


## v1.19.1 (2026-07-08)

### Documentation

- **skill**: Sync vendored dailybot skill pack to 1.8.4
  ([`e93d3ea`](https://github.com/DailybotHQ/cli/commit/e93d3ea4230ae89932b95af16a5277eb7c8fd7e1))


## v1.19.0 (2026-07-08)

### Chores

- **config**: Enable continuous report mode for the cli repo
  ([`0d77060`](https://github.com/DailybotHQ/cli/commit/0d77060e0910c179fa8e8e5b7c7c698e85913748))

### Code Style

- **hooks**: Wrap long line in ledger to satisfy ruff format gate
  ([`68b6197`](https://github.com/DailybotHQ/cli/commit/68b619760155fd797af46ed8734dea885ccb6ac5))


## v1.18.2 (2026-07-07)

### Documentation

- **skill**: Sync vendored dailybot skill pack to 1.8.3
  ([`4d860e6`](https://github.com/DailybotHQ/cli/commit/4d860e6764275fdc09a192aa4d70f3dacd9e1d6d))


## v1.18.1 (2026-07-07)

### Documentation

- **docs**: Bump README install examples to 1.18.0
  ([`109bd20`](https://github.com/DailybotHQ/cli/commit/109bd20ad230ae7baa5b011f35005fc958a26520))


## v1.18.0 (2026-07-07)

### Features

- **checkin**: Align responses listing with restored all-participants default
  ([`407d3ee`](https://github.com/DailybotHQ/cli/commit/407d3ee67271d0a10d22e8f7f3e04b9ae2c9697b))


## v1.17.2 (2026-07-06)

### Documentation

- **skill**: Sync vendored skill to 1.8.1 + recommend the agent skill for AI agents
  ([`e8c9f30`](https://github.com/DailybotHQ/cli/commit/e8c9f303df56e0ead346f7fd56c5d32d8cf5877b))


## v1.17.1 (2026-07-06)

### Bug Fixes

- **forms,checkin**: Require at least one question at create (questions_required)
  ([`e29f25b`](https://github.com/DailybotHQ/cli/commit/e29f25b0114b1f8a18b7114065f099043719ab3c))


## v1.17.0 (2026-07-06)

### Bug Fixes

- **checkin**: Frequency_type is weekly-only; monthly/custom via frequency_advanced
  ([`c1d24ff`](https://github.com/DailybotHQ/cli/commit/c1d24ff1c2aca0480147e003849c56e2477c57c9))

- **checkin**: Friendly error for an unresolvable --user/--team participant
  ([`423668b`](https://github.com/DailybotHQ/cli/commit/423668bc201d670131176328bb6790f5b8f74a43))

- **cli**: Harden authoring validation and error mapping - Task 8 of
  PLAN_agent_forms_checkins_authoring
  ([`6c7f261`](https://github.com/DailybotHQ/cli/commit/6c7f261c38b8ea41a27691c516e851ca78489768))

- **client**: Question reorder sent the wrong field name (silent no-op)
  ([`218b4a6`](https://github.com/DailybotHQ/cli/commit/218b4a6d6fa932d3a11a2a007c2132b9361e2bb7))

- **client**: Unwrap {"channels": [...]} from the report-channels endpoint
  ([`0b0d20f`](https://github.com/DailybotHQ/cli/commit/0b0d20f083566a12aaee086a79e312a4eb9172f8))

- **forms,checkin**: Correct numeric logic operator spelling (_than suffix)
  ([`bdc0a7e`](https://github.com/DailybotHQ/cli/commit/bdc0a7e952732823f9714a61d901f645992cd49f))

### Chores

- **security**: Security review of authoring feature - Task 12 of
  PLAN_agent_forms_checkins_authoring
  ([`b734d22`](https://github.com/DailybotHQ/cli/commit/b734d226ae1ac069874ceb4cb7c26b4ac681aefe))

### Documentation

- Document forms/check-ins authoring commands - Task 10 of PLAN_agent_forms_checkins_authoring
  ([`ac03d08`](https://github.com/DailybotHQ/cli/commit/ac03d08dd7753a7de48ea23c0eba63db96766869))

- **skill**: Sync vendored dailybot skill with authoring - Task 11 of
  PLAN_agent_forms_checkins_authoring
  ([`c870893`](https://github.com/DailybotHQ/cli/commit/c870893bbcb2ee8ea29c018aa0c2f97e2fd928e4))

### Features

- **checkin**: Expose smart/AI, reminder tone & advanced cron config (100% web parity)
  ([`648311c`](https://github.com/DailybotHQ/cli/commit/648311c3af9a7c9aef236b2c5ca27c8fed1710e4))

- **checkin**: Full check-in configuration via create + config flags
  ([`68f7337`](https://github.com/DailybotHQ/cli/commit/68f7337a8a61f7a168d4aa1ba7eee595a8a4b9cb))

- **checkin**: Map server-side checkin_requires_participant error
  ([`a8eb201`](https://github.com/DailybotHQ/cli/commit/a8eb201a7c62df6e94c214ea4795d060ad2b3186))

- **checkin**: Require at least one participant; edit participants via config
  ([`a7ca34f`](https://github.com/DailybotHQ/cli/commit/a7ca34facb2bb0cfaf70b7a8d6cc9a1d266a9482))

- **cli**: Add channels list command - Task 4 of PLAN_agent_forms_checkins_authoring
  ([`d0628a7`](https://github.com/DailybotHQ/cli/commit/d0628a76747e86c40e1691d11f9b46e7f0662bc6))

- **cli**: Add check-in authoring commands - Task 6 of PLAN_agent_forms_checkins_authoring
  ([`5464066`](https://github.com/DailybotHQ/cli/commit/5464066af5532ea4980c69cfe32c46eeb4cadda8))

- **cli**: Add form authoring commands - Task 5 of PLAN_agent_forms_checkins_authoring
  ([`aaf4874`](https://github.com/DailybotHQ/cli/commit/aaf4874790c332bc061d35ea90bebac03e7bfb09))

- **cli**: Add forms/check-ins authoring helpers and display - Task 3 of
  PLAN_agent_forms_checkins_authoring
  ([`e7b2f18`](https://github.com/DailybotHQ/cli/commit/e7b2f18a374a79577fbdc32999552a9f8fbdad75))

- **cli**: Add interactive question builder - Task 7 of PLAN_agent_forms_checkins_authoring
  ([`db6dc41`](https://github.com/DailybotHQ/cli/commit/db6dc417995270e79c639f6c4f333862cc0b7aeb))

- **client**: Add check-ins authoring methods - Task 2 of PLAN_agent_forms_checkins_authoring
  ([`8aa8b75`](https://github.com/DailybotHQ/cli/commit/8aa8b757ab7c051c293075d62f8ee89946b15a2c))

- **client**: Add report-channel + forms authoring methods - Task 1 of
  PLAN_agent_forms_checkins_authoring
  ([`5b4e0b7`](https://github.com/DailybotHQ/cli/commit/5b4e0b7679cee33c45206eab0747149df0af143a))

- **client**: Request include_email so email resolution works (admin/manager)
  ([`3f9a2cd`](https://github.com/DailybotHQ/cli/commit/3f9a2cd702ef0b2158487cfdc917734c2638bb1c))

- **display**: Render report-channel names + map report_channel_not_found
  ([`3a76674`](https://github.com/DailybotHQ/cli/commit/3a766745670afd8a7be48415df9e05b7be11753f))

- **forms**: Align authoring surface to the finalized canonical contract
  ([`235ad93`](https://github.com/DailybotHQ/cli/commit/235ad93b9392f753808c5e2a763b56fe2cd4fc95))

- **forms**: Full form config authoring — workflow, permissions, approval, command
  ([`cf2f4d7`](https://github.com/DailybotHQ/cli/commit/cf2f4d7dc093786d6c98aa4e1d80661944583b9e))

- **forms,checkin**: Finalize question logic — required else, forward jumps, full operator set
  ([`1e95efe`](https://github.com/DailybotHQ/cli/commit/1e95efe4dca6ae5752d7c5d04b60cb0b22234e93))

- **forms,checkin**: Forward generate_short_question opt-in + map short_question_required
  ([`5bffa88`](https://github.com/DailybotHQ/cli/commit/5bffa88fcb655e3e42b1984dbaf744fcc87cca47))

- **forms,checkin**: Map reorder validation codes + explicit full-replace audiences
  ([`7c1ce87`](https://github.com/DailybotHQ/cli/commit/7c1ce87b706377adbe1dde620913831b428dd238))

- **forms,checkin**: Per-question extras (short title, variations, logic) + error mapping
  ([`c1d22dd`](https://github.com/DailybotHQ/cli/commit/c1d22dd1674970907a89e8bbcecc0881591ffefb))

- **forms,checkin**: Require an explicit short_question unless --ai-short-question
  ([`db869b1`](https://github.com/DailybotHQ/cli/commit/db869b10e12d25a3c32651f940402a80b17d8ebf))

- **forms,checkin**: Resolve users by email + --no-approvers to clear approvers
  ([`f894dd9`](https://github.com/DailybotHQ/cli/commit/f894dd944cea2c6d477327cc03e81c0ea3aaa55e))

- **forms,checkin**: Surface public_url + enforce the 3 report-channel cap
  ([`e23b06c`](https://github.com/DailybotHQ/cli/commit/e23b06cbd5811786b9d3a8c3fc1916a5b1da8f5d))

- **release**: Support minimum-version floor in installers
  ([`13d4a15`](https://github.com/DailybotHQ/cli/commit/13d4a156bb48a8417408a51f55e0682a7a39eeec))

### Refactoring

- **cli**: Attach report_channels inline on form create
  ([`128a821`](https://github.com/DailybotHQ/cli/commit/128a821db24989d9aaaef7757433baac5979c3bf))

- **display**: Drop question-shape fallbacks now the API contract is canonical
  ([`e8a13bb`](https://github.com/DailybotHQ/cli/commit/e8a13bb58ea458de452d557adb5c65afdb259eba))

### Testing

- **cli**: Add authoring lifecycle integration tests - Task 9 of PLAN_agent_forms_checkins_authoring
  ([`7bb74cf`](https://github.com/DailybotHQ/cli/commit/7bb74cf621c49221f6433e9fddeb56d4eb3acab4))


## v1.16.0 (2026-07-03)

### Features

- **release**: Let installers pin a specific CLI version
  ([`3d3d3fe`](https://github.com/DailybotHQ/cli/commit/3d3d3fe272f7299fb11175cbaf2f4f7000e204b0))


## v1.15.1 (2026-07-03)

### Bug Fixes

- **display**: Keep the report placement link on the "View:" line
  ([`b5cf145`](https://github.com/DailybotHQ/cli/commit/b5cf14504b4d40b92f5d2880d9b38c011e8aad03))

### Chores

- **agents**: Add Cursor hook config and pin repo report policy
  ([`257f432`](https://github.com/DailybotHQ/cli/commit/257f432dab350c3df5dfae887ddb60fb10be95c2))

- **skill**: Sync vendored Dailybot skill pack to latest
  ([`91e2230`](https://github.com/DailybotHQ/cli/commit/91e2230e16ac7def4507c615b2cd73ec7f4582c8))

### Code Style

- **tests**: Wrap long URL literal to satisfy ruff format
  ([`f5c5e63`](https://github.com/DailybotHQ/cli/commit/f5c5e637d2f82d974928324fa8520cb512756a74))


## v1.15.0 (2026-07-03)

### Bug Fixes

- **checkin**: Read template questions from the nested 'fields' object
  ([`e1d9262`](https://github.com/DailybotHQ/cli/commit/e1d9262420bb1d08e5239d5ffa12b951baa7be93))

- **interactive**: Satisfy mypy for form responses
  ([`e27cfc7`](https://github.com/DailybotHQ/cli/commit/e27cfc7a1256ffe935eec38dfe13a64186ce2fe8))

- **interactive**: Satisfy ruff format for terminal flows
  ([`776bd9d`](https://github.com/DailybotHQ/cli/commit/776bd9d9fce88441b7550cb328be2bded1960f23))

### Code Style

- Apply ruff format to check-in commands and helpers
  ([`cb8c339`](https://github.com/DailybotHQ/cli/commit/cb8c339b7133bc116f2ba28f5ea5e6a2f54071e4))

### Documentation

- **security**: Redact real internal identifiers + add open-source privacy rule
  ([`712362b`](https://github.com/DailybotHQ/cli/commit/712362b43205ef82ba91fed526c5b12569d83cd3))

### Features

- **ask**: Add headless `dailybot ask` AI command; deprecate `interactive`
  ([`abc64a7`](https://github.com/DailybotHQ/cli/commit/abc64a7a5b00b3210528782fd8b92aefd80b65fb))

- **ask**: Surface 429 rate-limit with Retry-After for AI chat
  ([`8dd24b4`](https://github.com/DailybotHQ/cli/commit/8dd24b4603c849a841cc5f0e7123d0e73ee52e76))

- **checkin**: Complete check-in lifecycle in the CLI (status/show/history/edit/reset)
  ([`4aeb9bf`](https://github.com/DailybotHQ/cli/commit/4aeb9bfa6759d1732ef67c059ae7337d357c2911))

- **cli**: Expand interactive terminal flows
  ([`6c1bf4d`](https://github.com/DailybotHQ/cli/commit/6c1bf4d7c37b7c15fa0c1a660796e01c9597701e))

- **interactive**: Add "Ask the Dailybot AI" menu entry that opens the chat
  ([`bf213a0`](https://github.com/DailybotHQ/cli/commit/bf213a0607e4e3e88dc2e0f7b53b3b331992ce59))

### Refactoring

- **tui**: Harden and polish Andrés's terminal flows
  ([`53355c9`](https://github.com/DailybotHQ/cli/commit/53355c993af1356b19acccf4f292dca6513fe4a1))


## v1.14.0 (2026-07-01)

### Bug Fixes

- **interactive**: Satisfy ruff format and mypy for chat TUI
  ([`92809c7`](https://github.com/DailybotHQ/cli/commit/92809c7e17b4a0f548c0b85e0e7b25ddbfbd24d5))

### Features

- **cli**: Add interactive chat TUI
  ([`a8a860d`](https://github.com/DailybotHQ/cli/commit/a8a860d4f051ed5322af07d475d65f6c75742054))


## v1.13.2 (2026-06-12)

### Chores

- **agents**: Adopt Deep Work Plan (deepworkplan-skill v2.12.0)
  ([`0151776`](https://github.com/DailybotHQ/cli/commit/01517763c1616c93308e2a9c71a43493cadff0d6))

- **agents**: Bump deepworkplan-skill vendored copy v2.12.0 → v2.15.0
  ([`e122d5e`](https://github.com/DailybotHQ/cli/commit/e122d5e692d1e89641c7aa96af8d02bd23f9725f))

- **skills**: Sync vendored dailybot pack to v1.7.1 (CLI 1.13.1 pin bump)
  ([`c19a20a`](https://github.com/DailybotHQ/cli/commit/c19a20a2210ad6d0a596b43b9e1eb1b57d3d0269))

### Documentation

- **design**: Adopt design-system addon — cli-output profile
  ([`f99e899`](https://github.com/DailybotHQ/cli/commit/f99e89925f578aae3a14ef6ca5935268a2d38f31))


## v1.13.1 (2026-06-12)

### Chores

- **skills**: Sync vendored dailybot pack to v1.7.0 (adds chat + teams)
  ([`3eece18`](https://github.com/DailybotHQ/cli/commit/3eece183be0bbe82768400d1bd41772c6a332a09))


## v1.13.0 (2026-06-12)

### Features

- **chat**: Add `dailybot chat send`/`update` for bot messages to chat platforms
  ([`f7ac99e`](https://github.com/DailybotHQ/cli/commit/f7ac99e8aefd7b786ca9d69d1b69e889d82a141d))

- **chat**: Thread replies, login auth, role scoping, reply editing
  ([`7f502b9`](https://github.com/DailybotHQ/cli/commit/7f502b94bf5ac14ed0e7dc70b216360659bd933c))


## v1.12.1 (2026-06-10)

### Chores

- **cli**: Enable autonomous Dailybot report hooks for this repo
  ([`4149810`](https://github.com/DailybotHQ/cli/commit/4149810f300dcff7411ba70e2736b0882ab3eddd))


## v1.12.0 (2026-06-10)

### Code Style

- **cli**: Apply ruff format to hook, ledger, and ledger tests
  ([`e33862f`](https://github.com/DailybotHQ/cli/commit/e33862fa4261c2513dd4bb986f929f6905dd62fd))

### Features

- **cli**: Add dailybot hook lifecycle commands and local report ledger
  ([`ca3efe9`](https://github.com/DailybotHQ/cli/commit/ca3efe9171f99346dae12acd7cbbe630e2b42137))


## v1.11.0 (2026-06-09)

### Features

- **agent**: Show report placement link after agent update
  ([`70c1c59`](https://github.com/DailybotHQ/cli/commit/70c1c591963f01c5c1e4454b4627a47793b41761))


## v1.10.1 (2026-05-26)

### Bug Fixes

- **user**: List active org members by default
  ([`2d9bc2c`](https://github.com/DailybotHQ/cli/commit/2d9bc2c43fa5b81d4b725454fd91fcedb97a9338))


## v1.10.0 (2026-05-26)

### Documentation

- Document forms lifecycle + teams + team-aware kudos surface
  ([`9e3e474`](https://github.com/DailybotHQ/cli/commit/9e3e47412922f6f4adf24bf84499863d4ddf06a6))

- **troubleshooting**: Document form-response Markdown subset
  ([`fa25062`](https://github.com/DailybotHQ/cli/commit/fa25062872bec82955271740e97e48a259159655))

### Features

- **form,team,kudos**: Forms lifecycle + team-aware kudos
  ([`4119e76`](https://github.com/DailybotHQ/cli/commit/4119e7614ebae063c339b64552948b116b900624))


## v1.9.0 (2026-05-22)

### Bug Fixes

- **codecheck**: Ruff format config.py valid keys line
  ([`446f6d9`](https://github.com/DailybotHQ/cli/commit/446f6d9239a0bbb43fbe9dc9fd1e59f38f50adc4))

### Chores

- **skills**: Replace dailybot-progress-report with full skill pack
  ([`0068638`](https://github.com/DailybotHQ/cli/commit/0068638a93170ec6d56291058da62a201fb59314))

### Documentation

- Document .dailybot_example template as best practice
  ([`ae61bce`](https://github.com/DailybotHQ/cli/commit/ae61bce0dbd00fde12fdc8aee8ba8e7a4a78dab0))

- Document vars key in repo profile
  ([`b71a00e`](https://github.com/DailybotHQ/cli/commit/b71a00ec581c481a3b6176bb4e66600c5deab8ab))

### Features

- **config**: Support `vars` key in .dailybot/profile.json and gitignore .dailybot/
  ([`21451ea`](https://github.com/DailybotHQ/cli/commit/21451eae0a4352b1224c447b08d25f0339a65ec8))


## v1.8.0 (2026-05-22)

### Bug Fixes

- **auth**: Improve multi-org selection in interactive login
  ([`0f25ff3`](https://github.com/DailybotHQ/cli/commit/0f25ff397facd119477871f74fde1d79bba40cb2))

- **codecheck**: Ruff format + fix isolated_global_agents test fixture
  ([`58fdcd8`](https://github.com/DailybotHQ/cli/commit/58fdcd81b4bb2c04fda0e494b0dc1656f45ea591))

- **codecheck**: Security hardening and linter cleanup for user-scoped API
  ([`8b9ef78`](https://github.com/DailybotHQ/cli/commit/8b9ef7890014aceb5bfe450a007083f23ff4dea5))

### Build System

- **docker**: Improve clitest with API env pinning and network
  ([`060b0b4`](https://github.com/DailybotHQ/cli/commit/060b0b40fb6523e18c46e4142d7fb559aaf62b5e))

### Documentation

- Update all docs for user-scoped commands (checkin, form, kudos, user)
  ([`066c195`](https://github.com/DailybotHQ/cli/commit/066c1951fe8298ef314b68bf6a720b46ceac1b8a))

- **readme**: Document user-scoped commands (checkin, form, kudos, user)
  ([`086381f`](https://github.com/DailybotHQ/cli/commit/086381ff3485e7eff8a53c2445eef4a3e2b579c3))

### Features

- **cli**: Add checkin, form, and kudos commands
  ([`9c2c278`](https://github.com/DailybotHQ/cli/commit/9c2c278e3d07d9311edda10a4fb6b131651af0a5))

- **client**: Add user-scoped public API methods
  ([`4598d3f`](https://github.com/DailybotHQ/cli/commit/4598d3f1a5fa8b96721595fd645d81840d963c7c))

- **config**: Honor DAILYBOT_CONFIG_DIR for sandbox isolation
  ([`b8b4277`](https://github.com/DailybotHQ/cli/commit/b8b42774215c518cbf8d298a5769c51cb6c26946))

- **interactive**: Expand menu with public API flows
  ([`00a46f3`](https://github.com/DailybotHQ/cli/commit/00a46f35086aff2e0c37937eae050fcb3995fbcb))

- **interactive**: Show API URL and handle login failures gracefully
  ([`380c37b`](https://github.com/DailybotHQ/cli/commit/380c37b301bd494fafff6a06ae4c923102269efd))

### Refactoring

- **cli**: Extract user_scoped_actions shared handlers
  ([`43e975f`](https://github.com/DailybotHQ/cli/commit/43e975fdf3129de6775e0d71dfbe4cc41e486602))

### Testing

- **cli**: Add coverage for checkin, form, and kudos commands
  ([`914d077`](https://github.com/DailybotHQ/cli/commit/914d0771e175c20b2d1e3bbb07bcba80e368d53e))

- **cli**: Cover user list and interactive kudos menu
  ([`bf5f7cf`](https://github.com/DailybotHQ/cli/commit/bf5f7cf7f1ba1a2a1417ff2ba0f172bfd5707870))


## v1.7.1 (2026-05-04)

### Bug Fixes

- **upgrade**: Pin version + verify post-install to prevent silent no-ops
  ([`5a26bbf`](https://github.com/DailybotHQ/cli/commit/5a26bbf8c0e68542750c6af4db8f192c202a51b0))


## v1.7.0 (2026-05-04)

### Features

- **agent**: Onboarding wizard, --repo flag, and first-run nudge
  ([`228f22d`](https://github.com/DailybotHQ/cli/commit/228f22dcd55eb88c7f5ab11bc4df1df276474d58))


## v1.6.1 (2026-05-03)


## v1.6.0 (2026-05-03)

### Features

- **cli**: Add `dailybot uninstall` command with install-method detection
  ([`4af6279`](https://github.com/DailybotHQ/cli/commit/4af62799719fa2c1afc3c40b91f7973d90ad2e96))


## v1.5.0 (2026-05-03)


## v1.4.1 (2026-05-03)

### Bug Fixes

- **ci**: Use PSR 10's PATCH level for default_bump_level
  ([`cbb375c`](https://github.com/DailybotHQ/cli/commit/cbb375c527949d4474fc0143d328963f477bf0c6))

### Continuous Integration

- Bump actions/checkout to v6 and setup-python to v6
  ([`7e9cbe6`](https://github.com/DailybotHQ/cli/commit/7e9cbe633e774c585dd99d5e8a79407f6a8b8f4b))


## v1.4.0 (2026-05-02)

### Features

- **cli**: Add `dailybot upgrade` command with install-method detection
  ([`8e8b9f9`](https://github.com/DailybotHQ/cli/commit/8e8b9f9bff37e06f6ee861a4ebcd1eb3c1544eb0))


## v1.3.0 (2026-05-02)

### Bug Fixes

- **ci**: Serialize auto-release.yml and sync-installer-checksums.yml
  ([`3a8947a`](https://github.com/DailybotHQ/cli/commit/3a8947a50a0ec74da01208e35df9ff458c0613be))

### Chores

- **installer**: Regenerate installer checksums [skip ci]
  ([`e1b37d7`](https://github.com/DailybotHQ/cli/commit/e1b37d7a83604bffa4bd85d870dbc785893cec63))

### Continuous Integration

- Trigger code_check.yml on PR (workflow event was missed on initial open)
  ([`d0cd262`](https://github.com/DailybotHQ/cli/commit/d0cd262348e8bf60f8bd0a87ec709dd0d7c54e01))

### Documentation

- **readme**: Position install.sh as the default for Windows users with WSL or Git Bash
  ([`95fd83a`](https://github.com/DailybotHQ/cli/commit/95fd83ad797a45bbd715f8bd4fb46689028371fb))

### Features

- **installer**: Add Windows PowerShell installer (install.ps1)
  ([`fa59958`](https://github.com/DailybotHQ/cli/commit/fa599588d0c202dfffbdc62da1a5accc5f87f984))


## v1.2.0 (2026-05-02)

### Features

- **installer**: Publish install.sh.sha256 and keep it in sync via CI
  ([`e0d5fa2`](https://github.com/DailybotHQ/cli/commit/e0d5fa233116684cc77597f483b21d5b9501560f))


## v1.1.0 (2026-05-02)

### Chores

- **release**: Attribute auto-release commits and tags to dailybotops
  ([`a3eff13`](https://github.com/DailybotHQ/cli/commit/a3eff13a9a45344bf70972ef747f919815b2284f))

- **release**: Use 'DailyBot Automations <automations@dailybot.com>' as commit author
  ([`1b937a8`](https://github.com/DailybotHQ/cli/commit/1b937a858d1b20edc92a40e9b9e31a2e476f5ce6))

- **release**: Use ops@dailybot.com as the auto-release commit email
  ([`b846ba8`](https://github.com/DailybotHQ/cli/commit/b846ba80a7be267356050f350c8f0f972cbc768d))

### Features

- **release**: Cut a release on every merge to main, regardless of prefix
  ([`f2893c4`](https://github.com/DailybotHQ/cli/commit/f2893c4781975ff1c5a46a6350b75dc4b0916de2))


## v1.0.1 (2026-05-02)

### Bug Fixes

- **ci**: Add workflow_dispatch to release.yml for stuck-tag recovery
  ([`f37fccb`](https://github.com/DailybotHQ/cli/commit/f37fccbc5f6bdd9aa96e779805a414631953ec38))

- **ci**: Explicitly dispatch release.yml after PSR pushes the tag
  ([`fb6ff63`](https://github.com/DailybotHQ/cli/commit/fb6ff6333f73e7a44fdb838d6050764ab37a9aa9))


## v1.0.0 (2026-05-02)

### Bug Fixes

- **ci**: Drop --strict=false flag (PSR 10 changed it to a boolean)
  ([`75dd382`](https://github.com/DailybotHQ/cli/commit/75dd382ba05c775418601376ba83a2132a78e552))

- **install**: Match actual Python check to MIN_PYTHON=3.10
  ([`6e17ef5`](https://github.com/DailybotHQ/cli/commit/6e17ef58cbc00146b99211a736cab02a6e5eb297))

- **release**: Sync Homebrew formula resources with requirements/base.txt
  ([`4867824`](https://github.com/DailybotHQ/cli/commit/48678243365275d9a9a918bf5a32492d97103d93))

- **version**: Show binary path in PyInstaller frozen builds
  ([`15f947e`](https://github.com/DailybotHQ/cli/commit/15f947e54f1b8a79d8d39c6f7cbaee5920b70ccf))

### Build System

- **deps**: Pin deps via pip-tools lock files and expand Docker context
  ([`f0c9b32`](https://github.com/DailybotHQ/cli/commit/f0c9b328a5a0aaf310c5f5ec652ad477e0f5b2cb))

### Chores

- Bump LICENSE year to 2026 and clean up .gitignore
  ([`a985757`](https://github.com/DailybotHQ/cli/commit/a985757a11b4f3b82490b28fd0b37134fff749a6))

- **deps**: Bump python-semantic-release 9 → 10 and isolate via pipx
  ([`c0de9d0`](https://github.com/DailybotHQ/cli/commit/c0de9d049ddff5ea88e399dc9a058dd99c646c25))

- **deps**: Pin all dependencies to exact versions in pyproject.toml
  ([`1311abc`](https://github.com/DailybotHQ/cli/commit/1311abc4a3764bc050575aff9f49b3a9becc2b57))

- **quality**: Wire ruff + mypy as dev deps with project-wide config
  ([`1b2b382`](https://github.com/DailybotHQ/cli/commit/1b2b382035aaac01de6c64cbc74c65c3801d6e6b))

- **repo**: Add tmp/ scratchpad with AGENTS.md rule
  ([`c51077e`](https://github.com/DailybotHQ/cli/commit/c51077e63e72e62a9d704e35858828261d9d520f))

### Continuous Integration

- Add code_check.yml as PR gate (ruff + mypy + pytest + build)
  ([`8c9bcff`](https://github.com/DailybotHQ/cli/commit/8c9bcff2d5441472518bf5789e8d929eccc45edc))

- **release**: Add fully automated release on PR merge to main
  ([`67b759d`](https://github.com/DailybotHQ/cli/commit/67b759db71773ee089e1df1caba48e3246b757ee))

### Documentation

- Correct stale claim about install.sh CDN deploy
  ([`862e34d`](https://github.com/DailybotHQ/cli/commit/862e34d62543295dfc9846b62e6c1efb78cb2c27))

- **agents**: Forbid direct push to main in Common Mistakes
  ([#22](https://github.com/DailybotHQ/cli/pull/22),
  [`8e64843`](https://github.com/DailybotHQ/cli/commit/8e648437508284ee75b14b226db0f9521ed34325))

- **readme**: Mention v1.0.0 in version examples and add bug-report tip
  ([`98943ec`](https://github.com/DailybotHQ/cli/commit/98943ec90062af210ecec65ca1aa75efae088c78))

- **release**: Document devcontainer env-var flow for .pypirc
  ([`fd3e9fc`](https://github.com/DailybotHQ/cli/commit/fd3e9fccb0c60d8a07ed2a2248e988faa988cfec))

### Features

- **build**: Add devcontainer setup with PyPI tokens via env vars
  ([`33b0ff2`](https://github.com/DailybotHQ/cli/commit/33b0ff244b2d4d6379dc4159be20780f37fb4af8))

- **cli**: Add `dailybot version` command and richer --version output
  ([`4b957a3`](https://github.com/DailybotHQ/cli/commit/4b957a3a1321f2257f88e342663d21d94284d51b))

- **deps**: Drop Python 3.9 support, modernize type hints (PEP 604)
  ([`693426e`](https://github.com/DailybotHQ/cli/commit/693426e339d78bd2cc5d016100c7190e0a3d1235))

- **devcontainer**: Add codecheck command for linters + tests
  ([`3471fa7`](https://github.com/DailybotHQ/cli/commit/3471fa7ec9768295c626ac9de14b25cb899300f1))

- **devcontainer**: Add pkg_test for end-to-end package smoke testing
  ([`a53db3f`](https://github.com/DailybotHQ/cli/commit/a53db3f7444ddecb244cd9c75bb7f2fd076de30c))

- **devcontainer**: Turn pkg_test into clitest sandbox manager
  ([`08daa1b`](https://github.com/DailybotHQ/cli/commit/08daa1b1d589ccfe78a631ca45fbb91e6954754c))

### Refactoring

- **build**: Copy any id_* SSH key from host into devcontainer
  ([`c629bfb`](https://github.com/DailybotHQ/cli/commit/c629bfbe3e6799ab1f9f96a2c34083ddf6b1a1cd))
