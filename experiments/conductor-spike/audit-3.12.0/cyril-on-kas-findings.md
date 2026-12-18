# cyril-on-kas — the real cyril binary on KAS 0.66.176 (kiro-cli 3.12.0 audit)

Lane ran 2026-12-18T01:30Z–03:20Z (the host was suspended 01:38:40Z–03:01:34Z; all verdict runs are after the resume).
Engine: `~/.local/share/kiro-research/kas-carves/3.12.0/node_modules/@kiro/agent/dist/server/acp-server.js` (0.66.176) on the archive node
v22.23.4 (`binaries/3.1.0/node`). Driver: hex1b bash terminal 160x48 (`SHELL=/bin/fish`, `TERM=xterm-ghostty`), one cyril process per scenario.
Evidence beside this file: `<S>-NN-<step>.txt` (screen text rendered from the hex1b cast, blank lines dropped, notes after `---`),
`<S>.c2a.jsonl` / `<S>.a2c.jsonl` (stdio tap of the KAS child; tokens and ARNs redacted), `<S>-cyril.log`, `<S>-kiro.log` (KAS debug log,
redacted), `S5-permissions.yaml`, `S7-steering-indentation.md`. Casts, temp homes and the tools (`run.sh`, `mk.sh`, `node-tee.sh`, `snap.py`,
`frames.py`, `fin.sh`, `wait.sh`) are under `tmp/` (git-ignored). Citations are 0-based line indexes into the tap files in this directory.

## Summary
- **cyril HEAD (f9b31531) works on KAS 0.66.176 with no regression.** Startup, chat, file read, shell approval, the merged model+effort picker,
  `/thinking`, `/mode`, advertised skill and saved prompt, Always-allow at session and user scope, sub-agent delegation, `/load`, `/usage`,
  `/workflow list|recipes` all behave as they did on 0.66.91. 11 billed turns, 0.61 credits, no stuck turn, no error row, no auth failure.
- Every gap seen is a standing one: sub-agent text glued to the parent reply (cyril-lpdk), `/load` renders no transcript (cyril-99ds), blank
  approval preview for skill-load and sub-agent asks (cyril-smy8), unlogged drop of most `_kiro/*` pushes (cyril-58uv).
- **Memory: KAS native memory does NOT engage on cyril's spawn.** Every `session/new` and `session/load` result carries
  `memoryConfig {mode:"disabled", reflection:false}`; kiro.log resolves the policy from `source:"legacy"` with `toolEnabled:false`,
  `autoExtraction:false`. Asked to remember a preference, the model wrote a steering file instead. cyril's own `/memory` is unaffected.
- New on the wire since the 0.66.91 leg, all dropped by cyril: `_kiro/sandbox/status` (push), `steering_inclusion` kind, permission
  `_meta.kiro.{askId, askKind, requester, disclosedContext}` and `consent.scopes`, session/new `_meta.kiro.{presetStores,…}`, config options
  `sessionToolsMessaging` / `sessionToolsAwareness` / `sessionToolsLocal`. `session/new` now returns `model` inside `configOptions`.
- KAS still logs `configuration.intake.unknown-key` for exactly two keys cyril sends, `thinking` and `subagentOrchestration`, at both the
  connection and the session layer (cyril-53qx).
- Natural capture (not a regression): a start with no network leaves the toolbar without a model, with no error row, while KAS fail-closes
  governance and turns on its bubblewrap sandbox; cyril shows none of it.
- Auth note for the orchestrator: after the suspend, cyril's ordinary `kiro-cli chat _ get-kas-token` (no `--force-refresh`) returned a token
  minted at that instant (served 03:01:40.68Z, expires 04:01:40.67Z; the previous one expired 02:25:37Z). Either the helper renewed the
  expired token itself or the live lane's renewer did so about 10 ms earlier [INFERENCE from timing; not separable from here]. I ran no
  `kiro-cli` command and saw no auth error; check the live lane's renew log for 03:01:40Z.

## Build
- Commit `f9b315313801904260bccee9b5cdcdf7e8852a11` (HEAD of the primary checkout, `main`; re-checked at hand-back, unchanged). No commit
  touches `crates/`, `Cargo.toml` or `Cargo.lock` after d1776687; last crates commit fab0577f (2026-10-22).
- `cd /home/dwalleck/repos/cyril && env -u CARGO_TARGET_DIR cargo build` → `Finished dev profile [unoptimized + debuginfo] target(s) in 0.98s`
  (already built at this source state). Binary `target/debug/cyril`, 106,095,264 B, sha256 `e2e77a7523a55ce5…`, default features (kas on).
- Launch (per scenario, `tmp/run.sh <S>`): `HOME=<tmp>/<S>-home XDG_DATA_HOME=~/.local/share KIRO_LOG_LEVEL=debug
  KIRO_KAS_SERVER_PATH=<3.12.0 carve>/acp-server.js KIRO_AGENT_PATH=<tmp>/node-tee.sh target/debug/cyril --agent-engine kas`, cwd a
  `git init`+committed workspace holding `PROBE.txt` and `.kiro/workflows/wsrecipe.workflow.json`. Env names verified against
  `crates/cyril-core/src/protocol/kas/discovery.rs` (`KIRO_KAS_SERVER_PATH` :48, `KIRO_AGENT_PATH` :29). Seed HOME: `.kiro/skills/probe-skill`,
  `.kiro/prompts/probe-prompt.md`, `.kiro/agents/helper.json`, `.kiro/settings/cli.json` = `{}`.
- cyril answered `shellType: fish` in every process (`S2.c2a.jsonl#2"fish"`), trap 48.

## Scenario table

| scenario | expected | observed on screen | evidence file | verdict |
|---|---|---|---|---|
| S1 startup (S1b, clean run) | toolbar with engine, model, mode; no error rows | `sess_fe44324e… · vibe · auto`, `Connecting to agent...`, `Session created: …`, context bar `Context: 1% · …`. Session id and model appear in the same paint 1.5 s after Enter. No error or warning row. cyril has no engine label in the toolbar (as before). | `S1b-00-startup.txt`, `S1b.a2c.jsonl#10"config_option_update"`, `S1b.a2c.jsonl#11"memoryConfig"` | PASS |
| S1 initialize | KAS accepts what cyril sends | cyril sends `clientInfo {name:"kiro-cli", title:"Cyril", version:"0.2.0-alpha.1"}` and settings `codeIntelligence, knowledge, thinking, subagentOrchestration, workflows:false, goal:false` plus `openExternalUrl`, `hooks` (`S1b.c2a.jsonl#0"subagentOrchestration"`). KAS replies with 52 `extensionMethods` and new capability flags (`S1b.a2c.jsonl#1"sharedModelPicker"`). kiro.log: `unknown-key` for `setting/thinking` and `setting/subagentOrchestration` at layers `client-connection` and `session`; nothing else rejected. KAS resolves for cyril `subagentSessions:false, sharedModelPicker:false, mcpApps:false, approveForMeOption:false, streamingShellContent:false`. | `S1b-kiro.log` | PASS (cyril-53qx stands) |
| S1 first launch, host suspending (offline) | — | toolbar `sess_eb615dc6… · vibe` with NO model, no error row; still no model 50 s after the network returned | `S1-00-startup.txt`, `S1-01-after-resume.txt`, `S1.a2c.jsonl#5"api_failure"`, `S1.a2c.jsonl#7"bubblewrap"` | VOID as baseline; see "Offline start" |
| S2 plain prompt | reply renders, turn ends, toolbar idle | `You: … / Kiro: PONG`, toolbar back to idle | `S2-01-plain-turn.txt`, `S2.a2c.jsonl#38"end_turn"` | PASS |
| S2 file read | tool row + answer | `✓ Read File`, `Kiro: ALPHA`; content served by cyril's host callback | `S2-02-read-turn.txt`, `S2.a2c.jsonl#48"_kiro/fs/read_file"` | PASS |
| S2 shell, approve once | overlay, command runs in cyril's terminal | `Permission Required / git stash list / ▸ Allow · Always allow · Deny · Always deny`; after Allow `✓ List git stashes` and a one-sentence answer | `S2-03-shell-approval.txt`, `S2-04-shell-done.txt`, `S2.a2c.jsonl#74"askKind"`, `S2.a2c.jsonl#83"terminal/create"` | PASS |
| S3 `/thinking` | toggles or explains | on `auto`: "Thinking can't be toggled on the current model." (correct, `thinkingToggleable:false`); on claude-haiku-5.5 `/thinking off` → "Thinking turned off.", toolbar `· no think` | `S3-01-thinking.txt`, `S3-04-effort-low-thinking-off.txt`, `S3.c2a.jsonl#6"thinking"` | PASS |
| S3 `/model` | picker, chained effort | picker with 23 models and descriptions; picking claude-haiku-5.5 → "Model set to claude-haiku-5.5." and an effort picker (`medium ✓`, 5 levels); low → toolbar `claude-haiku-5.5 ◇ low` | `S3-02-model-picker.txt`, `S3-03-model-picked.txt`, `S3.c2a.jsonl#4"claude-haiku-5.5"`, `S3.c2a.jsonl#5"effortLevel"` | PASS |
| S3 `/effort` | picker | `low ✓ · medium · high · xhigh · max` | `S3-05-effort-picker.txt` | PASS |
| S3 `/mode` | picker | Default ✓, Spec, Quick Spec, Bug Fix, Plan, Autonomous, semantic_reviewer, helper; `plan` → "Mode set to plan.", toolbar `plan · …` | `S3-06-mode-picker.txt`, `S3-07-mode-plan.txt`, `S3.c2a.jsonl#7"plan"`, `S3.a2c.jsonl#24"_kiro/policy/changed"` | PASS |
| S4 `/` completion | seeded skill and prompt listed | builtins plus KAS `/general-task-execution`, `/helper`; `/probe` → `/probe-prompt  (file prompt)`, `/probe-skill  Probe skill. …` | `S4-01-slash-completion.txt`, `S4-02-slash-probe-filter.txt` | PASS |
| S4 `/probe-skill hello` | skill runs | sent as prompt text; KAS asks to load the skill: `Permission Required / Load skill: probe-skill / Preview unavailable`; after Allow `✓ Loaded skill: probe-skill`, `Kiro: SKILLRAN hello` | `S4-03-skill-run.txt`, `S4-04-skill-done.txt`, `S4.a2c.jsonl#32"disclosedContext"` | PASS (blank preview = cyril-smy8) |
| S4 `/probe-prompt world` | prompt runs | `Kiro: PROMPTRAN world`, no ask | `S4-05-prompt-done.txt` | PASS |
| S5 Always allow · session | scope page; same command not re-asked in the session | `Always Allow — Choose Scope / shell → git stash list / Scope: [session] workspace user`, rows exact · `git *` · entire tool; turn completes | `S5-01-scope-page.txt`, `S5-02-session-scope-done.txt`, `S5.c2a.jsonl#8"session"` | PASS |
| S5 `/new`, same command | asked again | overlay again | `S5-04-new-session-reask.txt`, `S5.a2c.jsonl#91"session/request_permission"` | PASS (asked again) |
| S5 Always allow · user, `/new`, same command | rule persisted; not asked | scope line `session workspace [user]`; third session runs `✓ List git stashes` with no overlay. `~/.kiro/settings/permissions.yaml` created: `rules: - capability: shell / effect: allow / match: [git stash list]`. Agent file `helper.json` byte-identical before/after. | `S5-05-scope-page-user.txt`, `S5-06-user-rule-new-session.txt`, `S5-permissions.yaml`, `S5.c2a.jsonl#21"user"` | PASS |
| S6 sub-agent | child rows and answer distinguishable | approval `Sub-agent: helper / Preview unavailable`; then `✓ Sub-agent: helper` + `\| ALPHA`, an unlabelled `✓ Read File` (the child's), and `Kiro: ALPHAThe helper reported that PROBE.txt contains the word "ALPHA".` — child text glued to the parent's. No "Subagent Response" row. | `S6-01-subagent-approval.txt`, `S6-02-subagent-done.txt`, `S6.a2c.jsonl#34"subagent"`, `S6.a2c.jsonl#49"agentSubtaskId"`, `S6.a2c.jsonl#50"rawOutput"` | CHANGED vs expectation, unchanged vs 0.66.91 (cyril-lpdk, cyril-ebqu) |
| S7a `/memory` (cyril local) | works, unaffected | usage line; `/memory status` → `Memory: disabled / Add [memory] enabled = true to Cyril's config to enable it.` (fresh HOME default) | `S7-01-cyril-memory.txt`, `S7-02-cyril-memory-status.txt` | PASS |
| S7b remember → `/new` → recall | does native memory engage | no memory tool; `💭` thoughts, `✓ Tool Load` (knowledge), a `Write File` approval for `~/.kiro/steering/indentation.md`, "I saved your tabs-over-spaces preference as a user-level steering file…". New session answers from "a global user rule injected into my system prompt". | `S7-03-remember-turn.txt`, `S7-04-remember-done.txt`, `S7-05-recall-new-session.txt`, `S7.a2c.jsonl#11"memoryConfig"`, `S7.a2c.jsonl#126"steering_inclusion"` | native memory NOT engaged (see Memory) |
| S8 `/load` | transcript replays | toolbar switches to `sess_1a883286…`; transcript area shows only `Session created: sess_1a883286…`; none of the replayed user/agent/tool rows render | `S8-01-after-load.txt`, `S8.c2a.jsonl#4"session/load"`, `S8.a2c.jsonl#21"user_message_chunk"`, `S8.a2c.jsonl#55"memoryConfig"` | CHANGED vs expectation, unchanged vs 0.66.91 (cyril-99ds) |
| S8 `/usage` | overview | `Turns 3 · Successes 3 · Provider requests 5 · Retries 2 · Credits 0.1418 credits`; token rows `n/a (backend-gated)`. This is the HOME ledger written by the S2 process (trap 49); it equals the replayed `session_usage` only because the HOME holds one session. | `S8-02-usage.txt`, `S8.a2c.jsonl#47"session_usage"`, `S8.c2a.jsonl#6"_kiro/account/getUsage"` | PASS |
| S9 `/workflow list`, `/workflow recipes` | seeded recipe listed | "No workflow runs in this workspace."; `Workflow recipes (8): wsrecipe — workspace recipe / from …/wsrecipe.workflow.json`, then autoresearch, feature-pipeline, goal, investigate, publish-pr, ralph, semantic-review-multi-model | `S9-01-workflow-list.txt`, `S9-03-workflow-recipes.txt`, `S9.a2c.jsonl#17"runs"`, `S9.a2c.jsonl#19"wsrecipe"` | PASS (no run started) |

Not exercised: MCP servers, hooks execution, workflow runs, steering queue, cancel, `reject_always`, workspace scope.

### Offline start (S1, natural capture)
The first launch (01:38:38Z) hit the host going to sleep: every KAS backend call failed `EAI_AGAIN` (`S1-kiro.log`: `getFeatureConfiguration`,
`getEnterpriseManagement`, `getProfile`, `listAvailableModels` ×2, `getModelPreferences`). What a cyril user got:
- `session/new` succeeded with `configOptions` lacking `model` (`S1.a2c.jsonl#11"memoryReflection"`; 7 options) and no `config_option_update`
  ever arrived, so the toolbar read `… · vibe` with no model and no error row. After the resume (03:01:34Z) KAS re-resolved the enterprise
  profile within 7 s but logged no further `listAvailableModels`; the model was still absent when I quit 50 s later.
- KAS fail-closed governance: `_kiro/governance/state {policyState:"unavailable", disabledReason:"api_failure", mcpEnabled:false, …}`
  (`S1.a2c.jsonl#5"unavailable"`), `_kiro/mcp/governance_disabled {reason:"api_failure"}` (`S1.a2c.jsonl#4"api_failure"`), and
  `_kiro/sandbox/status {status:"active", backend:"bubblewrap", networkMode:"default_blocked", mcpSandboxed:true, fsMode:"block"}`
  (`S1.a2c.jsonl#7"default_blocked"`); kiro.log `acp.foreground_host.selected {host:"agent", reason:"sandbox"}`, i.e. shell commands would
  have run inside KAS's sandbox instead of cyril's terminal. After the profile resolved, the sandbox was disabled again
  (`S1.a2c.jsonl#23"disabled"`). cyril displayed nothing for any of this. No prompt was sent in that state, so the behaviour of a turn under
  the sandbox is a lead, not a verdict.

## Unconsumed frames seen in the taps

Counts are over all ten taps (S1, S1b, S2–S9). "Drop site" is where the frame falls out of cyril's converters.

| method / kind | count | cyril file:line that drops it | existing issue? |
|---|---|---|---|
| `_kiro/sessions/changed` (push) | 64 | `crates/cyril-core/src/protocol/convert/kiro.rs:1305` (`_ => Ok(None)`), reached from `protocol/engine.rs:404` | cyril-58uv (P1 umbrella), cyril-as1l |
| `_kiro/sandbox/status` (push) — NEW since the 0.66.91 leg | 21 | `convert/kiro.rs:1305` | none (cyril-45ld watches `sandbox/applyConfig` only) → proposed |
| `_kiro/steering/documents_changed` (push) | 18 | `convert/kiro.rs:1305` | cyril-58uv, cyril-7q8u |
| `_kiro/governance/state` (push) | 15 | `convert/kiro.rs:1305` | cyril-0o7e |
| `_kiro/tools/didChange` (push) | 15 | `convert/kiro.rs:1305` | cyril-58uv, cyril-7q8u |
| `_kiro/progressive_context/items_changed` (push) | 14 | `convert/kiro.rs:1305` | cyril-58uv |
| `_kiro/memory/syncStatus` (push, `{state:"off"}`, once per connection, `S1b.a2c.jsonl#2"_kiro/memory/syncStatus"`) | 10 | `convert/kiro.rs:1305` | cyril-0na7 / cyril-l4e7 (not named there) → note |
| `_kiro/policy/changed` (push, after a mode change and after a persisted rule) | 4 | `convert/kiro.rs:1305` | cyril-r5pl |
| `session_info_update` kind `focus_update` | 51 | `convert/kas.rs:822` (`_ => None`) | cyril-0o7e |
| kind `session_usage` (`S2.a2c.jsonl#34"session_usage"`) | 12 | `convert/kas.rs:822` | cyril-t2w5 |
| kind `user_message_id_assigned` (`S2.a2c.jsonl#18"user_message_id_assigned"`) | 11 | `convert/kas.rs:822` (named in the doc comment at :615) | cyril-58uv class |
| kind `pending_interaction` / `interaction_resolved` (`S2.a2c.jsonl#73"pending_interaction"`, `S2.a2c.jsonl#79"consentOutcome"`) | 7 / 7 | `convert/kas.rs:822` | none specific; redundant with `session/request_permission` for a single client |
| kind `steering_inclusion` (`S7.a2c.jsonl#126"steeringDocuments"`) — first seen in a cyril leg | 1 | `convert/kas.rs:822` (deliberate, :615) | none; fixture exists |
| `session/request_permission` `_meta.kiro.{askId, askKind, requester}`, `consent.scopes`, `disclosedContext` — NEW | 6 asks | `convert/kas.rs:77` (`permission_consent` reads `consent.capability/resource/…` only; grep for `askId`, `"scopes"`, `disclosedContext` in `crates/` is empty) | cyril-smy8 for the preview; none for `scopes` → proposed |
| `session/new` / `session/load` result `_meta.memoryConfig`, `_meta.kiro.{presetStores, workflows, sessionRelationships}` | every session | not read anywhere (grep `memoryConfig`, `presetStores` in `crates/` empty) | cyril-0na7, cyril-l4e7 |
| config options `memoryReflection`, `autopilot`, `contentCollection`, and NEW `sessionToolsMessaging`, `sessionToolsAwareness`, `sessionToolsLocal` | every `config_option_update` (25) | converted by `convert/mod.rs:109`, no command or picker reads them | cyril-0na7 (memoryReflection), cyril-asrc (same class) → note |
| initialize result `agentCapabilities._meta.kiro` NEW flags `sharedModelPicker, sessionSandbox, strictSessionLoad, autoMoveToBackground, codeReview, codeReviewDecisions` | every connection | not read | none (informational) |

Consumed and working: `_kiro/auth/getAccessToken` (11), `_kiro/terminal/shell_type` (14), `_kiro/hooks/list` (42), `_kiro/hooks/sessionStart` (8),
`_kiro/fs/{read_file, stat, read_directory, write_file}` (4/2/1/1), `terminal/{create, wait_for_exit, output, release}` (4 each),
`session/request_permission` (6), `_kiro/mcp/status` (16), `_kiro/mcp/governance_disabled` (1), `_kiro/powers/items_changed` (14); typed
updates `agent_message_chunk` 46, `agent_thought_chunk` 29, `tool_call` 12, `tool_call_update` 29, `available_commands_update` 35,
`config_option_update` 25, `user_message_chunk` 3 (replay only); kinds `context_usage` 74, `turn_start` / `turn_completion` / `turn_end` 14 each.
No typed `session/update` variant failed to deserialize; cyril sent no `-32601`.

Set diff against the 0.66.91 leg's taps (`audit-3.1.0/live5/cyril-kas/*.a2c.jsonl`), scenario mix differing: NEW-only methods/kinds
`_kiro/sandbox/status`, `_kiro/mcp/governance_disabled` (offline run only), `_kiro/fs/write_file`, `steering_inclusion`,
`agent_thought_chunk`; NEW-only permission meta `askId, askKind, requester, consent.scopes, disclosedContext`; NEW-only config ids
`sessionToolsAwareness, sessionToolsLocal, sessionToolsMessaging` (plus `effortLevel`, `thinking`, which the old leg never selected a model
for); `workflowLaunch` absent here because no HOME enabled workflows.

## Memory on cyril's spawn (S7 detail)
- **`memoryConfig` cyril's sessions get on 0.66.176: `{"mode":"disabled","reflection":false}`** — in every `session/new` result
  (`S1b.a2c.jsonl#11"memoryConfig"`, `S7.a2c.jsonl#11"memoryConfig"`, `S7.a2c.jsonl#112"memoryConfig"`) and in the `session/load` result
  (`S8.a2c.jsonl#55"memoryConfig"`). The `reflection` key is new relative to the 3.1.0 baseline (`{mode:"disabled"}`).
- kiro.log per session (`S7-kiro.log`): `memory.gate.resolved {decision:"enabled"}` → `memory.session.originResolved {origin:"defaults"}` →
  `memory.placement.decided {reason:"memoryOff"}` → `memory.policy.resolved {gateEnabled:true, choice:"known", source:"legacy",
  mode:"disabled", reflection:false, cloudLearnings:"on", permission:"allow", injectIndex:false, toolEnabled:false, allowWrites:false,
  autoExtraction:false}`; after each turn `memory.extraction.skipped {reason:"modeOrGate"}`. So the rollout gate is open and the only thing
  keeping memory off is the mode: cyril sends no `settings.memory`, and this HOME has no KAS-owned memory setting, so KAS takes the legacy
  default `disabled`. No hidden extraction call was billed.
- On the wire: `_kiro/memory/syncStatus {state:"off"}` is pushed once per connection right after `initialize`
  (`S7.a2c.jsonl#2"_kiro/memory/syncStatus"`) and dropped by cyril. No `_kiro/memory/changed`. The context breakdown carries a `memory`
  bucket with 0 tokens (`S7.a2c.jsonl#153"memory"`); cyril's context bar has no memory segment. A `memoryReflection` config option
  (`off`, options on/off) is offered in every session and has no cyril control. KAS advertises eleven `_kiro/memory/*` request methods among its 52
  `extensionMethods` (`list, get, create, update, delete, import, previewImport, export, getImportPrompt, getSyncStatus, sync`) (`S1b.a2c.jsonl#1"_kiro/memory/previewImport"`); cyril calls none.
- On disk under the temp HOME: no `~/.kiro/memories`. New since the 3.1.0 leg: `~/.kiro/identities/<sha256>/settings/kiro-agent.json` =
  `{"migrations":["deviceMemory-v1","deviceMemory-v2"]}`, present in every HOME whose start-up reached the backend (S1b, S2–S7, S9; absent in the offline S1 HOME) — the KAS-owned
  settings store, holding only migration markers here.
- Behaviour a user sees: "Please remember … I prefer tabs over spaces" → the model has no memory tool, loads `knowledge`
  (`S7.a2c.jsonl#43"tool::knowledge"`), decides against it, and asks to write `~/.kiro/steering/indentation.md`
  (`S7.a2c.jsonl#70"session/request_permission"`); the file is created through cyril's `_kiro/fs/write_file` callback (copy:
  `S7-steering-indentation.md`). In the `/new` session KAS reports `steering_inclusion` for that file and the model recalls the preference
  from it. The result looks like memory to the user and is a global steering rule applied to every future session.
- cyril's own memory: `/memory` and `/memory status` answer locally (`Memory: disabled`, no `[memory]` section in the temp HOME); cyril.log
  has the usual start-up WARN `memory runtime status channel closed … terminal_status:"Disabled"` in all ten processes. Nothing in KAS
  0.66.176 touches it.
- Not tested here (no cyril entry point exists): a HOME where Kiro's own TUI has set `krn:::setting/memoryMode` in the KAS-owned store. If
  KAS reads that store for every client, a cyril session under the user's real HOME would get memory on without cyril sending anything —
  the live lane's memory legs should say which; cyril needs to read `memoryConfig` to show it either way (cyril-0na7).

## Proposed issues
Checked against `.rivets/issues.jsonl` (468 rows); nothing filed by this lane.
- **NEW P3 — show KAS sandbox state.** `_kiro/sandbox/status` is a new push (21 in ten processes) that cyril drops at `convert/kiro.rs:1305`.
  Normally `{status:"disabled"}`; when governance cannot be fetched KAS activates bubblewrap with `networkMode:"default_blocked"`,
  `fsMode:"block"` and moves the foreground host to the agent. A cyril user gets no indication that commands are sandboxed or offline.
  Evidence `S1.a2c.jsonl#7"bubblewrap"`, `S1.a2c.jsonl#23"disabled"`.
- **NEW P3 — offline or failed catalog start leaves the toolbar model-less with no message.** `session/new` returns without a `model` option
  and nothing follows; KAS did not retry within 50 s of the network returning. Related: cyril-hgdd (unknown vs empty catalog), cyril-cxwb.
  Evidence `S1-00-startup.txt`, `S1-01-after-resume.txt`.
- **NEW P3 — honour `consent.scopes` and carry `askId`.** KAS now states which scopes it will accept (`scopes:["session","workspace","user"]`)
  and tags each ask with `askId` / `askKind` / `requester`; cyril's scope page is fixed at three and echoes none of them. Works today
  because the three coincide. Evidence `S2.a2c.jsonl#74"scopes"`.
- **Note on cyril-0na7 / cyril-l4e7 / cyril-q8gq / cyril-s21o:** on 0.66.176 cyril sessions get `memoryConfig {mode:"disabled",
  reflection:false}` with `source:"legacy"`; the gate is open, so sending `settings.memory` (or a KAS-owned setting) is all that separates
  cyril from native memory. Add `_kiro/memory/syncStatus` and the `memory` context bucket to the wire-field list. With memory off the model
  substitutes a global steering file when asked to remember something.
- **Note on cyril-53qx:** two dead keys remain (`thinking`, `subagentOrchestration`), each logged twice per session (connection + session layer).
- **Note on cyril-smy8:** the skill-load ask now carries `_meta.kiro.disclosedContext {type, displayName, uri}` (`S4.a2c.jsonl#32"displayName"`),
  enough to fill the preview; the sub-agent ask still has `rawInput.prompt`.
- **Note on cyril-lpdk / cyril-ebqu:** unchanged on 0.66.176 (`ALPHAThe helper reported…`, child `Read File` unlabelled).
- **Note on cyril-99ds:** `/load` still renders no transcript; replayed `context_usage` and `session_usage` carry `replay:true`
  (`S8.a2c.jsonl#24"replay"`), message chunks do not.
- **Note on cyril-asrc (or a new umbrella):** three more select options with no cyril surface: `sessionToolsMessaging`,
  `sessionToolsAwareness`, `sessionToolsLocal` (all `off`), beside `autopilot`, `contentCollection`, `memoryReflection`.
- **Note on cyril-58uv:** the per-connection baseline is seven dropped push methods before the first prompt — `memory/syncStatus`, `governance/state`,
  `sandbox/status`, `tools/didChange`, `sessions/changed`, `steering/documents_changed`, `progressive_context/items_changed`
  (`S1b.a2c.jsonl#2-17"_kiro/sandbox/status"`).
- **Nit (no issue):** cyril.log gets a WARN `usage context update has no observed turn identity, ignoring` for every idle `context_usage`
  (20 in this lane, 7 of them from the single `/load` process).
- **For the audit's method notes / memory, not rivets:** `kiro-cli chat _ get-kas-token` without `--force-refresh` may renew an expired
  token (see Summary; unproven until the live lane's renew log rules itself out). If it does, any cyril launch after expiry triggers an
  OIDC refresh and the single-flight rule has to count cyril launches.

## Method notes
- hex1b was available and used throughout (one session, stopped and removed at the end). Screens were not saved by pasting
  `capture_terminal_text`; `tmp/snap.py` replays the hex1b asciinema cast through pyte (a venv under `tmp/`) and writes the step file. pyte has
  no alternate screen, so the script clears on `?1049h/l`; the first S1 capture was cross-checked against `capture_terminal_text`.
- Wait for the shell prompt after `/quit` before typing the next launch: my first S2 launch line was swallowed by the exiting cyril and the
  prompt text ran in bash (`Reply: command not found`), harmless. `wait_for_terminal_text "Session created"` matches the previous process's
  screen unless the launch line starts with `clear`.
- `tmp/wait.sh` returns on "prompt result count reached OR a new `session/request_permission`", which caught the two approvals the brief did
  not predict (skill load, steering file write) without a hang.
- The suspend voided the first S1 launch and cost 83 minutes of wall clock; the journal (`systemd-logind … suspend finished` 03:01:34Z)
  and the `EAI_AGAIN` lines identify it. Every verdict above comes from runs after 03:03Z on one token (expires 04:01:40Z).
- Token events (all `force_refresh:false`, `origin:"Helper"`): S1 01:38:39Z (exp 02:25:37Z) and 03:01:40Z (exp 04:01:40Z); S1b 03:03:03Z,
  S2 03:06:00Z, S3 03:06:50Z, S4 03:07:49Z, S5 03:08:38Z, S6 03:09:41Z, S7 03:10:09Z, S8 03:11:29Z, S9 03:12:09Z, all exp 04:01:40Z. No
  `HelperMissing`, no auth error, no `cps.auth_provider.unknown` in any KAS log.
- Redaction: `tmp/fin.sh` rewrites every `accessToken` value and every AWS ARN in the taps, cyril.log and kiro.log copies; its closing
  scan (token prefix, ARN prefix, unredacted `accessToken` value) over all copied files printed 0 after every scenario and over the whole
  lane directory at hand-back. Unredacted originals remain only
  under `tmp/` (git-ignored).
- Process hygiene: ten cyril processes (S1, S1b, S2–S9; S8 reused the S2 HOME, so `S8-cyril.log` also contains the S2 process's lines), never two at once, each ended with `/quit`; cyril and its
  node child were gone before each `fin.sh` ran (a few seconds). `pgrep` for cyril and the lane's tee wrapper is empty at hand-back. The live
  lane's own node/python processes were left alone.
- Billed turns: S2 3 (0.1418), S4 2 (0.0612), S5 3 (0.1399), S6 1 (0.1079), S7 2 (0.1595) = 11 turns, 0.6104 credits. S1, S1b, S3, S8, S9
  were zero-turn.
- Side effects outside the lane directory: none written by me. cyril's helper ran the installed kiro-cli 3.12.0 against the real
  `XDG_DATA_HOME` (first launches of that binary on this machine; it may have pruned old `~/.local/share/kiro-cli/kas/*` trees, as
  RUN-STATE anticipated).
