# kiro-cli 3.12.0 wire audit — native memory is on by device choice, `_kiro/*` grows 137 → 178 (covers 3.2.0 – 3.12.0)

**Date:** 2026-12-17 · **Baseline:** [3.1.0 audit](kiro-3.1.0-wire-audit.md) (KAS 0.66.91) · **New:** kiro-cli 3.12.0 (KAS 0.66.176) ·
**cyril:** `f9b31531` (main)

Scope: 21 releases (3.2.0, 3.2.1, 3.3.0, 3.4.0, 3.5.0, 3.6.0, 3.6.1, 3.6.2, 3.7.0, 3.7.1, 3.8.0, 3.8.1, 3.8.2, 3.9.0, 3.10.0, 3.10.1,
3.10.2, 3.10.3, 3.11.0, 3.11.1, 3.12.0). Seven lanes: kas-core, kas-workflow, tui and host (static), live (raw JSON-RPC against the carved
KAS), cyril-on-kas (the real cyril binary against KAS 0.66.176) and v3-coverage (standing gaps). **V2 is out of scope**: it still ships and
Kiro says it is removed in January. Owner priorities for this audit: new ACP routes, changed request and response models, new environment
variables, and above all native memory.

Every row is marked **STATIC** (read from the bundle or binary) or **LIVE** (seen on the wire), and **HANDLED**, **DROPPED** or **NOT-SENT**
with the cyril line that decides it.

**Verdict: SAFE for cyril on the KAS path. No regression at `f9b31531`.** The cyril-on-kas lane ran scenarios S1 to S9 with the real
binary and all pass or are unchanged from 3.1.0 (11 billed turns, 0.61 credits). Every new agent-to-client method is additive and lands in
one of cyril's three default sinks (§2 "Where unknown input goes").

The three findings that matter most:

1. **Native Kiro memory is no longer a rollout: it follows the user's Kiro device choice, and cyril's bare handshake inherits it.** The
   backend gates `memory_internal_enabled` / `memory_external_enabled` were deleted in KAS 0.66.144 (3.7.0). A cyril session started on a
   machine whose Kiro settings turn memory on gets `{mode:"read_write", reflection:true}` without cyril sending anything
   (LIVE, kas-memory-device-import-3.12.0.jsonl#24"read_write"). With reflection on, KAS runs a hidden `memory-extraction` sub-agent about
   45 s after the last turn, on the session's own model, **billed and absent from `turn_completion` and `session_usage`** (LIVE: the
   account ledger moved +0.32 credits across an arm whose visible turns account for 0.173; one pass on `auto` ≈ 0.144 credits). cyril
   reads none of it and its toolbar chip "Memory: ready" describes cyril-memory, a different store. Full section: §2M.
2. **`_kiro/*` grows from 137 to 178 literals (+41, none removed), `extensionMethods` from 39 to 52.** The additions are background jobs
   (`_kiro/job/*`), compaction (`compaction_update`, `_kiro/compaction/select`), configuration (`_kiro/configuration/set` now writes
   memory settings), memory import and export, permission presets, code review, gateway keys and MCP apps. A job that ends injects
   `[JOB NOTIFICATION]` and **starts an agent-initiated turn** (`agentInitiatedReason: "job-end-wake"`, STATIC). Under cyril's handshake
   jobs are off (LIVE, kas-live-sweep-3.12.0.jsonl#247"Background jobs are not enabled"), so the wake is not reachable today.
3. **cyril bypasses the Rust relay that now does real work, and its settings marshal has drifted.** Since 3.5.0 the host relay applies the
   default agent and model after `session/new`, since 3.8.1 merges `cli.json` compaction and tool settings into `initialize`, since 3.9.0
   passes `--workspace-trust`, since 3.11.0 applies `sandbox.json`. cyril spawns `node acp-server.js` directly and gets none of it. The
   one with a price: cyril never sends `settings.compaction.autoCompactionThreshold`, so on a 1M-window model KAS compacts at its own
   default (40, 60 or 80 % = 400K to 800K tokens), every value above the 272K knee where GPT-5.6 requests bill double. The lever is the
   setting, not the env var (§4 "Environment").

Evidence: `experiments/conductor-spike/audit-3.12.0/` (`RUN-STATE.md`, per-lane `<lane>-findings.md`, `changelog-reconciliation.md`).
Captures cited by machine citation are the tree copies in `experiments/conductor-spike/`; captures named with a `live/` prefix exist only
in the lane directory and are cited by 0-based line index in prose.

---

## 1. Releases and artifacts

| ver | build (UTC) | `@kiro/agent` | `acp-server.js` bytes | TUI bytes | `kiro-cli` bytes |
|---|---|---|---|---|---|
| 3.1.0 (OLD) | 2026-11-05 | 0.66.91 | 16,099,406 | 14,291,547 | 220,246,888 |
| 3.2.0 | 2026-11-10 | 0.66.95 | 16,323,893 | 14,344,992 | 220,500,008 |
| 3.2.1 | 2026-11-11 | 0.66.102 | 16,533,385 | 14,870,895 | 221,755,976 |
| 3.3.0 | 2026-11-12 | 0.66.102 | = 3.2.1 | 14,950,779 | 221,875,784 |
| 3.4.0 | 2026-11-16 | 0.66.111 | 16,804,864 | 15,011,572 | 222,121,416 |
| 3.5.0 | 2026-11-17 | 0.66.119 | 16,936,980 | 15,148,533 | 222,495,944 |
| 3.6.0 | 2026-11-23 | 0.66.127 | 17,722,448 | 15,349,684 | 208,642,632 |
| 3.6.1 | 2026-11-25 | 0.66.127-hotfix.1 | 17,721,247 | = 3.6.0 | 208,659,144 |
| 3.6.2 | 2026-11-25 | 0.66.127-hotfix.1 | = 3.6.1 | 15,567,116 | 209,096,648 |
| 3.7.0 | 2026-11-27 | 0.66.144 | own class | 15,712,115 | 217,860,936 |
| 3.7.1 | 2026-11-28 | 0.66.145 | 18,094,045 | 15,728,096 | 217,868,360 |
| 3.8.0 | 2026-11-28 | 0.66.145 | = 3.7.1 | 15,730,028 | 217,884,744 |
| 3.8.1 | 2026-12-01 | 0.66.145 | = 3.7.1 | 15,743,859 | 217,936,968 |
| 3.8.2 | 2026-12-03 | 0.66.145 | = 3.7.1 | = 3.8.1 | 217,932,872 |
| 3.9.0 | 2026-12-07 | 0.66.153 | 18,301,394 | 15,833,645 | 218,335,944 |
| 3.10.0 | 2026-12-08 | 0.66.159 | 18,391,220 | 16,120,895 | 218,286,152 |
| 3.10.1 | 2026-12-09 | 0.66.159 | = 3.10.0 | 16,177,815 | 218,465,992 |
| 3.10.2 | 2026-12-10 | 0.66.159 | = 3.10.0 | 16,240,533 | 218,876,744 |
| 3.10.3 | 2026-12-14 | 0.66.168 | 18,662,973 | 7,115,088 | 216,815,176 |
| 3.11.0 | 2026-12-15 | 0.66.168 | = 3.10.3 | 7,174,546 | 217,326,280 |
| 3.11.1 | 2026-12-16 | 0.66.168 | = 3.10.3 | 7,218,868 | 217,826,632 |
| 3.12.0 (NEW) | 2026-12-17 | 0.66.176 | 18,837,306 | 7,306,903 | 218,048,328 |

Twelve distinct KAS builds: .91 → .95 → .102 → .111 → .119 → .127 → .127-hotfix.1 → .144 → .145 → .153 → .159 → .168 → .176. Notable
artifact shifts: the host ELF loses 14 MB at 3.6.0 (Classic deleted) and regrows at 3.7.0 (a Bun bytecode cache, `tui.js.jsc`); the TUI
bundle halves at 3.10.3. 3.x ships one binary, `kiro-cli`. Hashes and the full table are in `audit-3.12.0/RUN-STATE.md`.

### 1a. Changelog reconciliation

422 changelog lines across the 21 feeds, merged from the four static lanes' own tables by
`experiments/conductor-spike/reconcile-changelog-3.12.0.py` into `audit-3.12.0/changelog-reconciliation.md` (one row per line).
"Open" = a lane owns the line but recorded it as not traced, not located or unverified. "Not exercised" = every lane disclaimed the line
and none found a wire literal for it; these are KAS-internal behaviour or TUI presentation and are listed by name at the end of that file.

| ver | lines | placed | of which open | not exercised |
|---|---|---|---|---|
| 3.2.0 | 18 | 14 | 2 | 4 |
| 3.2.1 | 22 | 19 | 2 | 3 |
| 3.3.0 | 18 | 17 | 1 | 1 |
| 3.4.0 | 36 | 35 | 6 | 1 |
| 3.5.0 | 39 | 33 | 3 | 6 |
| 3.6.0 | 54 | 50 | 3 | 4 |
| 3.6.1 | 1 | 1 | 0 | 0 |
| 3.6.2 | 9 | 9 | 0 | 0 |
| 3.7.0 | 48 | 48 | 7 | 0 |
| 3.7.1 | 8 | 8 | 3 | 0 |
| 3.8.0 | 3 | 3 | 1 | 0 |
| 3.8.1 | 9 | 9 | 0 | 0 |
| 3.8.2 | 1 | 1 | 0 | 0 |
| 3.9.0 | 35 | 31 | 6 | 4 |
| 3.10.0 | 22 | 22 | 7 | 0 |
| 3.10.1 | 7 | 7 | 0 | 0 |
| 3.10.2 | 10 | 8 | 0 | 2 |
| 3.10.3 | 28 | 26 | 11 | 2 |
| 3.11.0 | 15 | 14 | 0 | 1 |
| 3.11.1 | 7 | 6 | 1 | 1 |
| 3.12.0 | 32 | 30 | 6 | 2 |
| **all** | **422** | **391** | **59** | **31** |

Caveat on "placed": much of the kas-core lane's placement is by keyword rule ("KAS-side MCP; not individually traced" covers 37 lines,
sandbox 18, tools 17, permissions 17). A placed row names the owning surface; it is a located code change only where the row cites a
section or a literal. The 59 open and 31 not-exercised lines are mostly sandbox hardening, search tools, Agent Plugins, spec mode and TUI
rendering. None of them names an ACP route or field that the route diff (§2) did not already find.

---

## 2. KAS 0.66.91 → 0.66.176

### Where unknown input goes in cyril (the reason the verdict is SAFE)

| input | cyril behaviour | line |
|---|---|---|
| unknown `_kiro/*` notification | dropped, `Ok(None)` | `crates/cyril-core/src/protocol/convert/kiro.rs:1305` |
| unknown `session_info_update` kind | dropped, `None` | `crates/cyril-core/src/protocol/convert/kas.rs:822` |
| unknown agent-to-client extension **request** | answered with JSON `null` (not `method_not_found`) | `crates/cyril-core/src/protocol/domain_mediator/host.rs:68`, `:248` |
| unknown typed `sessionUpdate` variant | hard deserialization failure before `convert/`; known-but-unmapped variants log and drop | `crates/cyril-core/src/protocol/convert/mod.rs:591` |
| `session/new` result `_meta` | not read: only `configOptions`, `modes`, `models` are lifted | `crates/cyril-core/src/protocol/domain_mediator/commands/session.rs:103-123` |

Correction to the static lanes: the notification drop is `convert/kiro.rs:1305` (kas-core wrote `:542`), and an unknown extension request
gets `null`, which a caller that expects an object may treat as an empty answer.

### Routes and models

| item | first KAS / release | gate | evidence | cyril | issue |
|---|---|---|---|---|---|
| `_kiro/*` literals 137 → 178, 0 removed | across range | — | STATIC | additive | — |
| `agentCapabilities._meta.kiro.extensionMethods` 39 → 52 | bisected live per carve | — | LIVE kas-live-sweep-3.12.0.jsonl#5"strictSessionLoad" | DROPPED (`fingerprint.rs:30` only tests that `kiro` is an object) | cyril-tikf |
| `agentCapabilities._meta.kiro` + `strictSessionLoad`, `autoMoveToBackground`, `sharedModelPicker`, `codeReview`, `codeReviewDecisions`, `sessionSandbox`, `autoCompactionThreshold {min:0,max:80,default:80}` | .144 – .176 | — | LIVE kas-leads-3.12.0.jsonl#5"autoCompactionThreshold" | DROPPED (same) | cyril-tikf |
| `protocolVersion` in the `initialize` reply | .168 / 3.10.3 | — | LIVE, see below | HANDLED (cyril sends 1, gets 1) | cyril-hg2x (note) |
| `_kiro/job/update` (A→C), `_kiro/job/{cancel,output,moveToBackground}` | .111 / 3.4.0 | background jobs off under cyril's handshake | LIVE kas-live-sweep-3.12.0.jsonl#247"Background jobs are not enabled"; enabled arm kas-leads-3.12.0.jsonl#159"universalBackgroundTool", kas-leads-3.12.0.jsonl#191"not_movable" | NOT-SENT; `update` would be DROPPED at `convert/kiro.rs:1305` | proposed cyril-dm08 |
| job end starts an agent-initiated turn (`agentInitiatedReason` `job-end-wake` .111, `event-wake` .176) | .111 | jobs enabled | STATIC | not reachable today; unlabelled turn if enabled | proposed cyril-dm08 |
| `sessionUpdate: compaction_update` | .168 / 3.10.3 | client declares `clientCapabilities.session.compaction` or `_meta.kiro.compactionUpdates:true` | STATIC | NOT-SENT (`engine.rs:121-163` declares neither). Declaring it without a typed variant would hard-fail the stream | proposed the compaction-capability guard (note on cyril-58uv) |
| A→C request `_kiro/compaction/select` → `decline \| select{decisions[{id, action: keep\|truncate\|drop}], kasSummary?, note?} \| summary` | .168 | client declares `compactionSelect` | STATIC; client-called it answers -32603 (kas-live-sweep-3.12.0.jsonl#223"no persistence classification") | NOT-SENT; would get `null` (`host.rs:68`) | proposed the compaction-capability guard (note on cyril-58uv) |
| `session_info_update` kind `session_index_update` | .153 | — | STATIC | DROPPED (`convert/kas.rs:822`) | cyril-58uv (note) |
| `_kiro/session/recap` → `{text}` (a hidden model call) | .95 | — | LIVE kas-leads-3.12.0.jsonl#266"recap" | NOT-SENT | cyril-5anx (note) |
| `_kiro/permissions/presets/{list,add,remove,stores}` | .127 | — | LIVE kas-leads-3.12.0.jsonl#79"_kiro/permissions/presets/stores" | NOT-SENT | proposed cyril-oak7 |
| `session/new` result `_meta.kiro` + `presetStores`, `sessionTools`, `sessionRelationships`, `workflows` | .127 – .168 | — | LIVE kas-live-sweep-3.12.0.jsonl#25"presetStores", kas-live-sweep-3.12.0.jsonl#484"sessionRelationships" | DROPPED (`commands/session.rs:103-123`) | proposed cyril-oak7 |
| configOptions + `sessionToolsMessaging`, `sessionToolsAwareness`, `sessionToolsLocal`, `memoryReflection` | .153 – .168 | — | LIVE kas-live-sweep-3.12.0.jsonl#25"sessionToolsAwareness" | carried as generic options (`convert/mod.rs:554`); no typed id (`types/kas_config.rs:20`) | cyril-0na7 |
| permission request `_meta.kiro` + `askId`, `askKind`, `requester{sessionId, launchingSessionId, rootSessionId, workflow}`, `consent.scopes`, `disclosedContext` | .102 – .159 | — | LIVE kas-live-sweep-3.12.0.jsonl#71"askKind" | DROPPED (`convert/kas.rs:77` reads consent rules only) | cyril-7c0s, proposed cyril-e3z0 |
| `interaction_resolved` + `consentOutcome {scope, applied}` (nested under a second `_meta.kiro`) | .145 | — | LIVE kas-live-sweep-3.12.0.jsonl#77"consentOutcome" | DROPPED | proposed cyril-bp65 |
| `_kiro/sandbox/status` push on every session | .111 | — | LIVE kas-live-sweep-3.12.0.jsonl#21"_kiro/sandbox/status" | DROPPED (`convert/kiro.rs:1305`) | proposed cyril-sesg |
| `_kiro/governance/state` + `gateway` | .144 / 3.7.0 | — | LIVE kas-live-sweep-3.12.0.jsonl#19"gateway" | DROPPED | cyril-0o7e (note) |
| `_kiro/codeReview/{get,list,changed}` | .144 / 3.7.0 | `codeReview` capability | STATIC | NOT-SENT | cyril-j4mt (note) |
| `_kiro/gateway/{setKey,removeKey}` | .144 / 3.7.0 | — | STATIC | NOT-SENT | — |
| `_kiro/mcp/{callTool, cancelCallTool, oauth/*, identityProvider/*, elicitation/{pending,respond}}` | .111 – .176 | `mcpApps` for callTool | LIVE kas-live-sweep-3.12.0.jsonl#229"mcpApps" | NOT-SENT | cyril-0yme, cyril-1nto (notes), proposed cyril-d4m1 |
| `_kiro/events/{status,unsubscribe}`, `_kiro/environment/*`, `_kiro/contentCollection/settings_changed` | .127 – .176 | — | STATIC | NOT-SENT / DROPPED | — |
| `_kiro/modelFallback/{get,set}` removed; state moves to `_kiro/configuration/getState {observer:"session"}` rows `krn:::setting/modelFallback/<id>` | .102 / 3.2.1 | — | LIVE: the old name now answers -32603 "no persistence classification" (kas-leads-3.12.0.jsonl#76"modelFallback/get") | NOT-SENT (cyril never called it) | cyril-aoby (note) |
| `_kiro/configuration/set {krn, value, layer}` accepts `memoryMode`, `memoryReflection`, `cloudMemory` | .111 / 3.4.0 | — | LIVE §2M | NOT-SENT | cyril-iq2c (note), cyril-0na7 |
| `session/new` result `welcomeMessage` removed | .127 | — | STATIC | cyril never read it | — |
| `AgentSettings` zod keys 61 → 74 | across range | — | STATIC | cyril still sends removed keys `thinking`, `subagentOrchestration` (`kas/settings.rs:91-96`); KAS logs them as unknown and continues (LIVE, cyril-on-kas) | cyril-53qx (note) |
| `session_usage` (per-turn credits) and `promptTurnSummaries` still arrive on every turn, shapes unchanged | — | — | LIVE kas-live-sweep-3.12.0.jsonl#56"session_usage", kas-live-sweep-3.12.0.jsonl#55"promptTurnSummaries" | unchanged from 3.1.0 | cyril-t2w5 (note) |

**`protocolVersion`, resolved.** The lanes disagreed (kas-core static: "echo, then constant"; v3-coverage: "1 on every carve";
RUN-STATE carried a "REFUTED" line). Reading the paired captures settles it: `live/kas-init-3.10.2-proto0.jsonl` sent 0 and got 0,
`live/kas-init-3.10.2-proto2.jsonl` sent 2 and got 2, so KAS 0.66.159 **echoes** the client's value; `live/kas-init-3.10.3-proto0.jsonl`
and `-proto2.jsonl` sent 0 and 2 and both got 1, as do the 3.12.0 pair, so KAS answers a **constant 1 from 0.66.168 (3.10.3)**. The
v3-coverage lane saw 1 everywhere because its captures all sent 1. kas-core and live are right. cyril sends 1, so nothing changes; this
is the changelog line "`kiro-cli acp` answers `initialize` correctly".

Client-called names that answer -32603 "no persistence classification", and are therefore agent-to-client or internal:
`_kiro/compaction/select`, `_kiro/toolbox/address`, `_kiro/events/status`, `_kiro/mcp/elicitation/{pending,respond}`,
`_kiro/session/notify`.

### Flags

KAS's own flag registry grows 40 → 48 (table in `audit-3.12.0/kas-core-findings.md`, "Flags"). Resolution order is
`["governance","env","client","session","experiment"]`. Removed in range: `memory_internal_enabled`, `memory_external_enabled`
(.144 / 3.7.0). `sandbox_unified_rules` defaults true from .144 / 3.7.0.

Correction applied throughout this document: rows the static lanes dated ".145 / 3.7.1" are **.144 / 3.7.0** (memory gate removal,
`_kiro/codeReview/get`, `_kiro/gateway/setKey`, `deviceMemory-v2`, `sandbox_unified_rules` default, the model-picker flag, the
`sharedModelPicker` capability). The 3.7.0 carve did not exist when those lanes ran; the orchestrator bisected it afterwards.

---

## 2M. Native memory (KAS 0.66.176)

### How a session's memory mode is chosen

`memory.gate.resolved {decision:"enabled"}` on every start: there is no rollout left. `chooseSessionMemory` then takes the first that
applies:

1. **Request**: `_meta.kiro.settings.memory {mode: "disabled" | "read_only" | "read_write", reflection: bool}` on `initialize` or
   `session/new`; `session/new` wins over `initialize`. The object is `.partial().strict()`.
2. **Client opt-out**: `userMemoryOptIn: {enabled:false}` → disabled.
3. **Device choice**: catalog settings `memoryMode` and `memoryReflection`.
4. **Default**: `{mode:"disabled", reflection:false}` (an internal cohort defaults to read_write with reflection; STATIC).

Read-back: `result._meta.memoryConfig {mode, reflection}` on `session/new` and on `session/load`, plus a `memoryReflection` configOption
(`on` / `off`, settable with `session/set_config_option`). There is no `memoryMode` configOption.

| route | result | evidence |
|---|---|---|
| bare handshake, empty HOME (cyril's case on a clean machine) | `{disabled, false}` | LIVE `live/kas-mem-place-3.12.0.jsonl` (index 23); cyril-on-kas S7, real binary |
| bare handshake, Kiro `cli.json` holds `memory.mode: read_write` + `memory.reflection: true`, or the older `memory.enabled: true` | `{read_write, true}` | LIVE kas-memory-device-import-3.12.0.jsonl#24"read_write" |
| request `settings.memory {read_write, true}` | `{read_write, true}` | LIVE kas-memory-override-3.12.0.jsonl#56"read_write" (mode alone ⇒ reflection false) |
| `_kiro/configuration/set {krn:"krn:::setting/memoryMode", value, layer:"user-local"}` | applies to later sessions, persists | LIVE kas-memory-flow-cfgset-3.12.0.jsonl#13"krn:::setting/memoryMode", kas-memory-flow-cfgset-3.12.0.jsonl#31"read_write", kas-memory-flow-cfgset-3.12.0.jsonl#361"read_write" |
| `_kiro/configuration/set {krn:"krn:::setting/memoryReflection", value:"on"\|"off", layer:"user-local"}` | same | LIVE, same capture |

The device route is a one-shot import: on first start KAS logs `configuration.import {migration:"deviceMemory-v1", outcome:"imported",
sources:["kiro-cli"]}` and writes `{"memoryMode":"read_write","memoryReflection":"on","migrations":["deviceMemory-v1"]}` to the
per-identity `settings/kiro-agent.json` under `$HOME/.kiro/identities/` (LIVE kas-memory-device-import-3.12.0.jsonl#206"deviceMemory-v1").
The marker is written even when nothing was found, so a later `cli.json` edit is probably not re-imported [INFERENCE]. `deviceMemory-v2`
(.144 / 3.7.0) also reads the IDE's `kiroAgent.memory` and takes the higher of the two (STATIC). On KAS 0.66.91 the same
`configuration/set` fails with -32602 `Unknown setting: memoryMode`.

Precedence and strictness (LIVE, kas-memory-override-3.12.0.jsonl):

- Request beats device in both directions.
- **An invalid `settings.memory` disables memory; it does not fall through to the device choice.** An extra key
  (kas-memory-override-3.12.0.jsonl#23"disabled") or an unknown mode (kas-memory-override-3.12.0.jsonl#89"disabled") both yield
  `{disabled, false}`, and the policy log in the capture's summary record reads `memory.session.originResolved {origin:"request"}` then
  `memory.policy.resolved {source:"explicit", mode:"disabled"}`. This supersedes the v3-coverage lane's row M8 ("falls through");
  verified against the capture for this fold.
- A bad `configuration/set` value is rejected: -32602 (kas-memory-override-3.12.0.jsonl#261"does not accept").

The opt-out is weaker than its name (LIVE, kas-memory-veto-3.12.0.jsonl): `settings.memory` on together with
`userMemoryOptIn:{enabled:false}` still yields `{read_write, true}` (kas-memory-veto-3.12.0.jsonl#23"read_write") and the memory tool
works. The opt-out vetoes only the device choice (kas-memory-veto-3.12.0.jsonl#94"disabled") and makes the session-less
`_kiro/memory/list {}` fail with -32602 (kas-memory-veto-3.12.0.jsonl#31"Memory is not enabled"). **The reliable off switch is
`settings.memory: {mode:"disabled", reflection:false}` on `session/new`.** Client CRUD keeps working when the session's mode is disabled.

### Routes and exact shapes

All client-to-agent unless marked. LIVE in kas-memory-flow-cfgset-3.12.0.jsonl unless marked STATIC.

| method | params | result | evidence |
|---|---|---|---|
| `_kiro/memory/create` | `{sessionId?, memoryType: "USER_PREFERENCE"\|"SEMANTIC", scopes: ["Global" \| "workspace:<name>" \| "repo:<provider>/<owner>/<name>"], title, summary, content, why?, howToApply?}` | `{id, memory}` (UUIDv7) | kas-memory-flow-cfgset-3.12.0.jsonl#38"_kiro/memory/create" |
| `_kiro/memory/list` | `{sessionId?, limit 1..1000 (default 100), cursor, memoryTypes[], scopes[], workspaceRoots[] (absolute, .168), sort: createdAt\|updatedAt\|accessCount\|useCount\|lastUseAt, sortDirection, query (≤200)}` | `{memories:[{id, memoryType, scopes, title, summary, createdAt, updatedAt, usage{accessCount, useCount, lastAccessAt?, lastUseAt?}, _meta?{kiro:{cloudState}}}], total, counts{byType, byScope}, nextCursor?, scopeLabel?}` | kas-memory-flow-cfgset-3.12.0.jsonl#52"nextCursor", kas-memory-flow-cfgset-3.12.0.jsonl#56"scopeLabel", kas-memory-flow-cfgset-3.12.0.jsonl#253"lastAccessAt" |
| `_kiro/memory/get` | `{id \| title}` | the record with `content` | kas-memory-flow-cfgset-3.12.0.jsonl#61"_kiro/memory/get" |
| `_kiro/memory/update` | `{id \| title, …fields}` | the record | kas-memory-flow-cfgset-3.12.0.jsonl#65"_kiro/memory/update" |
| `_kiro/memory/delete` | `{id \| title}` | `{id, title}` | kas-memory-flow-cfgset-3.12.0.jsonl#84"_kiro/memory/delete" |
| `_kiro/memory/changed` (A→C push) | `{total, counts, ids[]}` (`ids` is new) | — | kas-memory-flow-cfgset-3.12.0.jsonl#42"_kiro/memory/changed" |
| `_kiro/memory/export` | `{sessionId?}` | `{format:"jsonl", content, recordCount}`; lines `{id, memoryType, scope, scopes, title, summary, content, metadata, createdAt, updatedAt}` | kas-memory-flow-cfgset-3.12.0.jsonl#72"recordCount" |
| `_kiro/memory/previewImport` (.153), `_kiro/memory/import` (.102 / 3.3.0 TUI) | `{sessionId?, content}` (≤ 10 MiB, ≤ 5000 lines) | `{totalLines, added[], duplicates[{line, title, scope, duplicateOfId, duplicateOfTitle}], skipped[{line, reason: validation\|duplicate_in_file\|quota\|secret_blocked\|needs_repo_path\|unsupported_scope, detail}], failed[]}` | kas-memory-flow-cfgset-3.12.0.jsonl#76"duplicateOfId", kas-memory-flow-cfgset-3.12.0.jsonl#82"audit-import" |
| `_kiro/memory/getImportPrompt` | `{}` | `{prompt}` | kas-live-sweep-3.12.0.jsonl#205"prompt" |
| `_kiro/memory/getSyncStatus` | `{}` | `{state:"off"}`; union `notStarted\|resolving\|off\|unavailable{reason}\|suspended\|syncing\|synced\|failed` | LIVE `off`; union STATIC |
| `_kiro/memory/syncStatus` (A→C push) | after every `initialize` | — | LIVE; DROPPED at `convert/kiro.rs:1305` |
| `_kiro/memory/sync` | — | — | NOT called by any lane (it writes to the cloud) |

Two traps in the shapes, both LIVE in the cfgset capture and re-checked for this fold:

- **Filter names are plural.** `{memoryType:"SEMANTIC"}` and `{scope:"Global"}` are silently ignored and return everything
  (2 of 2); `{memoryTypes:["SEMANTIC"]}` and `{scopes:["Global"]}` filter (1 of 2). This supersedes v3-coverage row M19.
- **Import lines need the singular `scope`**, and only `Global` and `repo:` scopes import. A `workspace:` record exports but comes
  back `unsupported_scope`, so export → import is not a round trip.

### What the model sees, and storage

- Model tool `Memory` (`kind:"other"`, toolId `memory`, `rawInput {command: list | add | get}`), **no permission request**
  (kas-memory-flow-cfgset-3.12.0.jsonl#115"command"). `read_only` means index injection and `get`, no writes; a `cli.json`
  `memory.mode:"read_only"` imports as read_only with no reflection (kas-memory-device-import-3.12.0.jsonl#121"read_only"). With
  memory disabled the model has no memory tool (kas-memory-device-import-3.12.0.jsonl#171"NO-MEMORY-TOOL", the control arm).
- The memory index is injected at session creation only. It is not re-read on `session/load`, and the mode is recorded per session:
  a session created with memory on stays on after a reload (kas-memory-extraction-billing-3.12.0.jsonl#153"session/load").
- Storage: SQLite at `$HOME/.kiro/memories/memories.db` (tables `memories`, `memory_scopes`, `memory_quality`, `sync_state`; new
  columns `cloud_state`, `content_version`, `rev_number`). STATIC also shows a per-identity path under `identities/`. `KIRO_HOME`
  relocates it.
- `context_usage` carries a sixth bucket, `memory`. cyril reads five (`convert/kas.rs:1038-1046`), so the bucket is DROPPED and the
  breakdown under-counts when memory is on.

### Extraction: mechanics, model, billing

- A sub-agent named `memory-extraction`, spawned with the **parent's model** (`model: t.model`), `ownCallKind:"auxiliary"` (.119),
  `skipHooks`, at most 4 turns. Trigger: 10 new messages; each new turn supersedes a pending run; it fires about 45 s after the last
  turn (`KIRO_MEMORY_EXTRACTION_IDLE_DEBOUNCE_MS`). STATIC, timing LIVE.
- **No model can be picked for it.** No setting, env var or `krn` names a memory or extraction model. LIVE: on a Haiku session the
  pass ran on `claude-haiku-5.5`; on `auto` it ran on `auto` (`live/kas-mem-extract-nondefault-3.12.0.jsonl`).
- **It is billed and invisible.** LIVE, kas-memory-extraction-billing-3.12.0.jsonl: the account ledger read before
  (kas-memory-extraction-billing-3.12.0.jsonl#28"_kiro/account/getUsage") and after
  (kas-memory-extraction-billing-3.12.0.jsonl#133"_kiro/account/getUsage") differs by +0.32 credits with only the extraction pass in
  between the last visible turn and the second read. KAS's own debug log splits the arm as main 0.1730 + auxiliary 0.1460
  (kas-memory-extraction-billing-3.12.0.jsonl#374"auxiliaryPercent"). One pass on `auto` ≈ 0.144 credits, 83 % of what the six user
  turns cost; ≈ 0.018 on Haiku. Nothing in `turn_completion` or `session_usage` carries it. The only wire sign is
  `focus_update {in_progress, turnActive:false}` during the window, which cyril drops (cyril-otpi).
- Records written by extraction store `metadata: {client: "<clientInfo.name>", lastWriteSessionId}`
  (kas-memory-extraction-billing-3.12.0.jsonl#140"lastWriteSessionId"), so cyril-origin memories are attributable.

### Collision with cyril-memory

- The toolbar chip "Memory: starting / ready / degraded / failed" is cyril-memory's status
  (`crates/cyril-ui/src/widgets/toolbar.rs:178-183`). It says nothing about Kiro memory, which may be on at the same time.
- cyril prepends a `<CYRIL_LESSONS trust="user_explicit_instruction">` block to the first prompt
  (`crates/cyril-memory/src/lesson.rs:14`). With Kiro reflection on, the extractor reads that block as conversation. One sample
  showed it did **not** re-file the lesson as a Kiro memory (kas-memory-extraction-billing-3.12.0.jsonl#30"zebra_quokka" is the
  block; the after-state holds no such record). One sample is not a guarantee.
- `/memory` manages cyril memory only (unchanged, by the standing decision in CLAUDE.md).

### Minimal change set for cyril

a. **See it.** Read `_meta.memoryConfig` in `session_started_outcome` (`commands/session.rs:103`) and on load; label Kiro memory
   apart from cyril memory; notify on `_kiro/memory/changed`.
b. **Control it.** Send exactly the two-key `settings.memory` on `session/new` (`commands/session.rs:61-77` already carries
   `settings`), read `memoryConfig` back, add `MemoryReflection` to `KasConfigId` (`types/kas_config.rs:20`). Do not also send
   `userMemoryOptIn`: it does not veto a request and adds a second source of truth. Never send a malformed object, since that
   silently disables memory.
c. **Browse it.** `list` / `get` / `delete` and `export`, with plural filter names.

What TUI does instead (STATIC, 3.4.0 on): it deleted `settings.memory` and drives everything through
`_kiro/configuration/getState {observer:"connection"}` and `configuration/set`; cloud sync is `krn:::setting/cloudMemory` at layer
`user-synced`. It never calls `create`, `update` or `sync`.

---

## 3. Workflows (v3)

No `_kiro/workflow/*` route or event was added or removed (25 literals in every carve). Gates are unchanged and ADR-0013 needs no
change. The regression capture passes end to end (LIVE kas-live-workflow-gateon-3.12.0.jsonl#270"_kiro/workflow/run_complete").
The capture `kas-live-workflow-gateoff-3.12.0-VOID-suspend.jsonl` spans a host suspend and is not evidence for anything.

| delta | first | evidence | cyril | issue |
|---|---|---|---|---|
| `_kiro/workflow/new` result + `warnings?: string[]` | .95 / 3.2.0 | LIVE kas-live-workflow-gateon-3.12.0.jsonl#1605"warnings" | DROPPED (`convert/kas/workflow.rs:225` `WireStateReply` has no such field) | proposed cyril-cngd |
| kind-less `session_info_update` carrying `_meta.kiro.workflowPlanRejection` | .102 / 3.2.1 | STATIC | DROPPED (`convert/kas.rs:625-627` matches on `kind`) | proposed cyril-je4v |
| busy-parent notice: a `user` row with `source:"steer"` and `_meta.kiro.{notification, shownAfter}` | .144 / 3.7.0 | STATIC | not modelled | proposed cyril-je4v |
| step permission asks are mirrored on the parent session: 50 pending/resolved rows for 26 requests | .102 on | LIVE kas-live-workflow-gateon-3.12.0.jsonl#124"launchingSessionId" | cyril shows the step's own request; the parent mirror rows are dropped today, so no duplicate yet. Modelling `pending_interaction` without deduping on `askId` would double every ask | proposed cyril-e3z0 |
| step sessions inherit the memory config snapshotted at run creation (35 of 35 disabled under a bare client) | — | LIVE kas-live-workflow-gateon-3.12.0.jsonl#68"memoryConfig" | DROPPED | cyril-0na7 |
| snapshot + `sessionTools`, `notOfferedModelId`, `launchChain`, `markedDoneBy`, `stopNodeId`, `stopSiblingNodeIds`, `localSandbox` | .95 – .168 | STATIC | DROPPED (`convert/kas/workflow.rs:414`, `:444` list the fields read) | cyril-4u4a (note) |
| `SessionHeldElsewhereError` (-32000) | .95 | STATIC | surfaces as a generic error | — |
| recipe `onModelNotOffered: "inherit"`; relative `include` | .95; .176 / 3.12.0 | STATIC | authoring only | cyril-inwg (note) |
| `/goal` no longer needs workflows on | 3.4.0 (TUI) | STATIC | cyril sets `goal` = `workflows` (`kas/settings.rs:143-145`) | cyril-wu87, cyril-53qx (notes) |
| `_kiro/session/notify` `sender:"peer"` | .153 | STATIC | DROPPED with a warning (`convert/kas/notify.rs:73`) | cyril-fb1m (note) |

The kas-workflow lane numbers these D1 to D20; the eleven rows above are the ones with a cyril consequence. The rest are in
`audit-3.12.0/kas-workflow-findings.md`.

---

## 4. Host, launcher, rollout registry and environment

V2 engine detail is out of scope. This section is what the Rust host does on the v3 path that cyril's direct spawn does not.

### Relay behaviour cyril bypasses

cyril's argv is `node --experimental-wasm-modules <server> --transport=stdio --auth=acp-callback`
(`crates/cyril-core/src/protocol/kas/discovery.rs:363-369`). All rows STATIC (host binary) unless marked.

| relay behaviour | since | cyril | issue |
|---|---|---|---|
| applies the user's default agent and model after `session/new` | 3.5.0 | NOT-SENT | proposed cyril-fjn1 |
| upgrades V2 agent configs on the fly | 3.6.0 | NOT-SENT | — |
| merges `cli.json` settings (compaction, tool settings) into `initialize` | 3.8.1, 3.10.1 | partial: `kas/settings.rs:159-172` sends only `compaction {enabled, excludePercent, excludeMessages}` | proposed cyril-a4a9 |
| `acp --workspace-trust=trusted\|untrusted` (KAS argv from .127) | 3.9.0 | NOT-SENT. LIVE: the space-separated form hangs startup; only `=` works | cyril-mq15 (note) |
| applies `sandbox.json` | 3.11.0 | NOT-SENT. LIVE (cyril-on-kas): KAS still enables a bubblewrap sandbox by itself and pushes `_kiro/sandbox/status {status:"active", backend:"bubblewrap", networkMode:"default_blocked", fsMode:"block"}` | proposed cyril-sesg |
| sets `NODE_EXTRA_CA_CERTS` on the child | 3.10.3 | NOT-SENT | cyril-be7e (note) |
| `kiro-cli serve` removed | 3.6.0 | not used | — |
| KAS argv `--auth=host-callback`, `--host-control=ipc` | .145 | NOT-SENT (cyril stays on `acp-callback`, which still works: S1 to S9) | — |

### Auth

- `kiro-cli chat _ get-kas-token --help` is byte-identical to 3.1.0 (standing check: PASS).
- **LIVE: the plain `get-kas-token` (no `--force-refresh`) renews an expired stored token by itself on 3.12.0.** The cyril-on-kas lane's
  call at 03:01:40Z returned a token valid for an hour when the stored one had expired 36 minutes earlier; the live lane's auth log shows
  it did not renew at that time.
- **INFERRED, not tested: two processes crossing the hourly expiry together could both renew the single-use refresh token.** Every cyril
  start and every hourly re-fetch is therefore a possible renewer. What is already known, read for this fold:
  - Inside one cyril process, helper runs are serialized per resolved kiro-cli binary
    (`crates/cyril-core/src/protocol/kas/auth.rs:258-262`, gate at `:445`). Nothing serializes two cyril processes.
  - The host binary has a cross-process guard of its own. 3.12.0 contains `chat-cli-v2/src/auth/refresh_coordinator.rs`, a
    `.refresh.lock` file name, and the messages "could not determine data_local_dir for refresh lock" and "refresh lock timed out
    (peer wedged?)" (STATIC, `strings` on the 3.12.0 and 3.1.0 binaries; both carry them). cyril's own module comment relies on it
    (`auth.rs:12-14`).
  - Not established: that the plain `get-kas-token` path takes that lock, and what happens to the loser (re-read the fresh token, or
    fail). No test was run, by instruction: a failed race logs the user out.
- Proposed: a static trace of `get-kas-token` → `refresh_coordinator`, and a cross-process file lock in cyril only if that trace
  comes back negative (§8, cyril-4cxj).

### Environment

cyril sets no KAS environment of its own; the child inherits cyril's (`crates/cyril-core/src/types/spawn_environment.rs:20-24`,
`Inherit` is the default). A variable exported in the user's shell therefore reaches KAS. `kas/settings.rs:102` is a comment: cyril does
not read or set `KIRO_ENABLED_FEATURES`.

| variable | first KAS | effect | evidence |
|---|---|---|---|
| `KIRO_FEATURE_COMPACTION_1M_DEFAULT_PERCENT` | .176 | Accepts **40, 60 or 80 only**. Applies only when the model's `maxInputTokens` is exactly 1,000,000, and only when the client sent no explicit threshold. Sets the auto-compaction trigger to 40, 60 or 80 % of the 1M window = **400K, 600K or 800K tokens, all above the 272K knee** where GPT-5.6 long-context pricing doubles. It is the local override of the backend experiment `compaction_1m_default_percent`, not a pricing guard: the bundle has no 272K or pricing logic. **The lever for the pricing concern is `settings.compaction.autoCompactionThreshold`** (0 to 80, needs `compaction.enabled:true`; out-of-range is rejected with "compaction.autoCompactionThreshold must be a finite number from 0 through 80"); 27 on a 1M model is 270K. | LIVE: `context_usage._meta.kiro.modelCompactionDefault: 40` in `live/kas-env-3.12.0.jsonl` (index 259); cyril NOT-SENT (`kas/settings.rs:159-172`) |
| `KIRO_FEATURE_TURN_TIMESTAMPS` | .168 | `prepend` → `[Sent: <iso>Z, <weekday>]` before the user text; `wrap` → `<message sent_at=… weekday=…>` | STATIC |
| `KIRO_SESSION_AWARENESS_READS` | .95 | `direct`, anything else = `cached` | STATIC |
| `KIRO_MCP_IDLE_LIMIT_MS` | .176 | idle shutdown of MCP servers; defaults 300,000 ms (http) and 1,800,000 ms (stdio) | STATIC |
| `ACP_WS_AUTH_TOKEN` | .111 | bearer for the websocket transport; irrelevant on stdio | STATIC |
| `KIRO_FEATURE_MCP_OAUTH_KIRO_CALLBACK_ENABLED` | .168 | callback path `/kiro-mcp/oauth/callback` instead of `/oauth/callback` | STATIC |
| `KIRO_FEATURE_IN_APP_NOTIFICATIONS_ENABLED` | .153 | in-app notification rows | STATIC |
| `KIRO_FEATURE_MODEL_PICKER_ENABLED` | .144 | shared model picker | STATIC |
| `KIRO_FEATURE_SANDBOX_ORG_SETTINGS_ENABLED`, `KIRO_FEATURE_SANDBOX_UNIFIED_RULES_ENABLED` | .111 | sandbox policy sources; unified rules default true from .144 | STATIC |
| `KIRO_MEMORY_EXTRACTION_IDLE_DEBOUNCE_MS` | pre-range | extraction idle wait (§2M) | STATIC, used LIVE |

Ten variables were removed, among them `KIRO_FEATURE_MEMORY_EXTERNAL_ENABLED` and `KIRO_FEATURE_BACKGROUND_EXECUTION_ENABLED`. Related
compaction facts (STATIC): critical truncation at 95 %; setting schema `{enabled, autoCompactionThreshold 0..80, excludePercent,
excludeMessages, instructions ≤ 4000}`. The `autoCompactionThreshold` literal already exists in 0.66.91; the TUI surfaced it in 3.3.0
and the relay marshals it from 3.8.1.

**Workflow steps do not inherit the threshold (STATIC, added 2026-12-18).** A step is a server-created session whose settings are
built by `stepSessionSettings`: `{workflows, memory, sessionTools?, vibeToDefaultV2Routing?}`, with no `compaction` key. The
threshold resolver (`resolveSessionAutoCompactionThreshold`) reads only the session's own settings and returns nothing unless they
carry `compaction.enabled: true`, so every step compacts at the model default: 80 %, or the 40/60/80 rollout value on an exactly-1M
model. The one override path is a per-prompt `__autoCompactionThreshold` relayed into a step on the cloud-sandbox route, which
cyril's local spawn never takes. The disable switch differs: `resolveSessionDisableAutoCompaction` also takes the connection-level
`initialize` settings as an argument, so a disable probably reaches steps (signature read only, body not traced). Consequence for
cyril-a4a9: sending the threshold protects the main session from the 272K knee, not workflow workers. Not live-tested.

### Telemetry diversion and streaming speed (LIVE, added 2026-12-18)

Re-test of the [2.19.1](kiro-2.19.1-wire-audit.md) OTLP finding on 3.12.0, plus the first live capture of the ACP `throughput`
payload (cyril-8aor). Probe `experiments/conductor-spike/probe-kas-otel-3.12.0.py`; numbers in
`experiments/conductor-spike/otel-capture-summary-3.12.0.json` (raw OTLP bodies not committed: they carry machine and identity fields).

| arm | spawn | result |
|---|---|---|
| direct | `node acp-server.js --transport=stdio --auth=acp-callback` (cyril's) | 10 POSTs, 276 metric streams, 84 spans |
| launcher | `kiro-cli acp --agent-engine v3` | 9 POSTs, 335 streams, 97 spans |
| chat | `kiro-cli chat --no-interactive --agent-engine v3 <prompt>` | exports, 342 streams |
| control | launcher, variable unset | 0 POSTs |

- **`OTEL_EXPORTER_OTLP_ENDPOINT` still diverts Kiro's own telemetry** on every spawn shape tried: OTLP http/json to
  `<endpoint>/v1/metrics` and `/v1/traces`, one export every 5 s, plus an `x-kiro-machineid` request header. Nothing else is needed.
- **No token counts and no speed metric.** Zero occurrences of `inputTokens`, `outputTokens`, `cacheRead/WriteInputTokens`,
  `totalTokens`, `tokenUsage`, `gen_ai` in any body, on all three arms (unchanged from 2.19.1). The ACP `usage` slot on the
  `session/prompt` result is absent too.
- **Speed can be derived.** Per model call the `QApi.*` histograms give `outputSize` (characters), `duration` and
  `timeToFirstToken` (ms). `outputSize / ((duration - timeToFirstToken) / 1000)` gave 424.2 and 430.3 chars/s against KAS's own
  426.5 and 433.8, so within 1 % on a text-only turn. Divided by 4 that is 106 and 108 estimated tokens/s.
- **New since 2.19.1:** `QApi.meteringUsage` (credits per model call; it equals `turn_completion.promptTurnSummaries[].usage` for
  the main call and also shows the small pre-turn call, 0.0024 credits here), `AgentExecution.usageConsumed`, and
  `SessionCredits.sessionAuxiliaryCredits` / `sessionAuxiliaryCreditPercent`. The last pair is a candidate way to see the
  off-wire memory-extraction spend of §2M; not exercised with memory on.
- **ACP `throughput` captured live** with `_meta.kiro {perf:true}` on the prompt (the session-level
  `automaticTurnProfiling` was sent as well, so which of the two is sufficient was not isolated):
  `{firstChunkAt, lastChunkAt, streamingMs: 6188, activeStreamingMs: 6188, chunks: 190, chars: 2639, estimatedTokens: 660,
  charsPerSecond: 426.5, estimatedTokensPerSecond: 106.7, chunksPerSecond: 30.7, buckets[7], sayStreams: 1}`. It arrives through
  the `kiro-cli acp` relay unchanged. `ttft:true` produced no `turn_timing` frame in either ACP arm.

Not tested: the interactive `kiro-cli chat` TUI, tool-using turns, workflow steps and sub-agents, and whether Kiro's own
collector still receives anything while diverted (the resolver returns the env value in place of the Kiro endpoint, STATIC).

### Rollout registry: what is in rollout right now

The host's registry is compiled into the binary, so it can be read exactly (STATIC, 15 → 26 rows):

| feature | exposure | since |
|---|---|---|
| `memory_cloud_sync`, `memory_import` | 100 %, all | 3.8.0 |
| `code_review` | 100 %, all | 3.7.1 |
| `background_execution`, `shared_model_picker` | 100 %, all | 3.9.0 |
| `mcp_apps` | 100 %, all | 3.11.1 |
| `kmux` | 100 %, all | 3.12.0 |
| `last_line_verdict` | **50 %, all** (the only true partial rollout) | 3.12.0 |
| `session_awareness`, `themes_v2`, `kiro_voice` | 100 %, internal | — |
| `session_tools_settings`, `fullscreen_default` | 100 %, nightly | — |
| `v3_non_interactive` | 10 %, internal | — |
| `daemon`, `review`, `release_help_docs` | 0 %, internal / nightly | — |
| `managed_settings` | 0 % | — |
| removed (graduated at 3.2.0) | `memory`, `memory_controls`, `cloud_config`, `model_fallback_auto_refusal` | — |

This table governs the Kiro TUI. `kiro-cli acp` and cyril's direct spawn do not consult it.

The second layer cannot be read the same way. KAS fetches backend flags with `network.getFeatureConfiguration` at every start and
**does not log the response**. Only per-use decisions appear in `kiro.log`, for example
`experiment_gate.resolved {gate:"vibeToDefaultV2Routing", enabled:true, source:"experiment"}`,
`createResponseArm.pinned {arm:"create_response", source:"experiment"}` and `kiroAgent.validation.arm {arm:"control"}`. So for KAS the
answer to "which features are in rollout" is: the registry of 48 flags and their defaults is known (STATIC), the account's assignment is
visible only for the gates a session happens to evaluate.

---

## 5. What Kiro's own TUI now sends and consumes

All STATIC (bundle literals); the bundle is minified from 3.10.3, so later rows are literal counts, not read code.

| change | release | cyril |
|---|---|---|
| memory moves to `_kiro/configuration/getState` / `set` (`krn:::setting/memoryMode`, `cloudMemory`); `settings.memory` deleted | 3.4.0 | §2M |
| `_kiro/memory/import` + import prompt | 3.3.0 | NOT-SENT |
| `_kiro/modelFallback/get` dropped | 3.2.1 | never sent |
| `_kiro/job/update` consumed; background rows; `/jobs` | 3.4.0 – 3.9.0 | proposed cyril-dm08 |
| `inAppNotifications: true` declared | 3.11.0 | NOT-SENT; proposed cyril-axld |
| compaction threshold surfaced in `/settings` | 3.3.0 | proposed cyril-a4a9 |
| shared model picker | 3.7.0 – 3.9.0 | cyril-tikf (note) |
| skill load now asks (`disclose_context`) | 3.x | LIVE in cyril: the approval overlay shows a blank preview (cyril-smy8) |

---

## 6. Unannounced or dark features

| feature | state | evidence |
|---|---|---|
| `compaction_update` / `_kiro/compaction/select` (client-driven compaction) | shipped .168, capability-gated, no changelog line | STATIC |
| `event-wake` agent-initiated turns | .176, no changelog line | STATIC |
| `kmux` | host rollout 100 % at 3.12.0 | STATIC |
| `daemon`, `review`, `managed_settings` | present, 0 % | STATIC |
| `last_line_verdict` | 50 % | STATIC |
| `v3_non_interactive` | 10 % internal | STATIC |
| workflow deltas with no feed line (kas-workflow D1, D2, D4, D8, D9, D15, D16, D17) | shipped | STATIC |

The embedded doc-manifest delta is in `audit-3.12.0/host-findings.md`; it adds no unannounced feature beyond the rows above.

---

## 7. Live results

All captures are KAS 0.66.176 from the 3.12.0 carve under a temporary HOME unless a version is named.

| leg | what | result | capture |
|---|---|---|---|
| 0 | handshake bisect across carves | `extensionMethods` 39 → 52; `protocolVersion` echo → constant 1 at .168 | `live/kas-init-*-proto{0,2}.jsonl` |
| 1 | method sweep | new methods answer; jobs off; `_kiro/memory/sync` not called | kas-live-sweep-3.12.0.jsonl#205"prompt" |
| 2 | leads from the static lanes | presets, recap, model fallback move, job move outcomes, goal without workflows (kas-leads-3.12.0.jsonl#493"goal") | kas-leads-3.12.0.jsonl#287"sessionMessagingEnabled" |
| 3 | memory placement, device import, override, veto, CRUD, import/export | §2M | the five `kas-memory-*-3.12.0.jsonl` tree copies |
| 4 | extraction billing | billed, invisible (§2M) | kas-memory-extraction-billing-3.12.0.jsonl#374"auxiliaryPercent" |
| 5 | env | `modelCompactionDefault: 40` under the env override | `live/kas-env-3.12.0.jsonl` (index 259) |
| 6 | workflow regression, gate on | completes; asks mirrored; `warnings[]` | kas-live-workflow-gateon-3.12.0.jsonl#270"_kiro/workflow/run_complete" |
| cyril-on-kas | real cyril binary, S1 – S9 | all PASS or unchanged; 11 billed turns, 0.61 credits | `audit-3.12.0/cyril-on-kas/` |

Corrections made by the live lanes to static claims, all applied above: invalid `settings.memory` disables (M8); list filters are plural
(M19); `protocolVersion`; `--workspace-trust` needs `=`; unknown extension requests get `null`.

Other cyril-on-kas observations (LIVE): KAS logs unknown settings keys `thinking` and `subagentOrchestration`; an offline start leaves
the toolbar without a model; with Kiro memory off, a "remember this" request made the model write a steering file under
`~/.kiro/steering/` instead.

Not re-tested: cyril-w55l (always-allow loop on step approvals), which 3.1.0 leg 5 could no longer reproduce.

---

## 8. Issues

Filed 2026-12-17 with labels `kiro-3-12-0` + `kas` (+ `w1` for workflow rows) and `needs-triage`. Twelve new issues; 30 existing issues
received notes. No existing issue had its priority, status or title changed: the re-scope and priority proposals below are recorded as notes.

### New issues (filed)

| # | P | title | scope | evidence |
|---|---|---|---|---|
| cyril-4cxj | P2 | Token helper: prove kiro-cli's refresh lock covers plain `get-kas-token`, else add a cross-process single-flight | Static trace of `get-kas-token` → `refresh_coordinator.rs` in the host binary; only if negative, a file lock around cyril's helper. Risk is INFERRED; do not test by racing | §4 Auth; `kas/auth.rs:258-262`, `:445` |
| cyril-a4a9 | P2 | Send `settings.compaction.autoCompactionThreshold` from cyril config | One numeric key 0 – 80 beside the existing compaction marshal; show the effective threshold. Pricing: KAS's 1M default is 400K – 800K, above the 272K double-billing knee | §4 Environment; `kas/settings.rs:159-172`; cyril-6s21 is the adjacent P4 |
| cyril-dm08 | P2 | KAS background jobs: model `_kiro/job/update`, label job-end wakes | Off under cyril's handshake today. If enabled: job rows, cancel/output/move, and the agent-initiated turn labelled like workflow wakes | §2; kas-live-sweep-3.12.0.jsonl#247"Background jobs are not enabled"; relates cyril-7p7n, cyril-lki9, cyril-pd4b |
| cyril-je4v | P2 | Workflow parent rows: `workflowPlanRejection` and the busy-parent notice | Kind-less `session_info_update` and the `source:"steer"` user row; needs a live capture of the notice first | §3; `convert/kas.rs:625-627` |
| cyril-e3z0 | P2 | Dedupe mirrored step asks on `askId` before modelling `pending_interaction` | 50 rows for 26 requests; read `askId`, `askKind`, `requester` | §3; kas-live-workflow-gateon-3.12.0.jsonl#124"launchingSessionId"; relates cyril-7c0s |
| cyril-fjn1 | P3 | Default agent and model parity with the host relay | Apply the user's Kiro default agent/model after `session/new`, as `kiro-cli acp` does since 3.5.0 | §4; relates cyril-v2ol |
| cyril-bp65 | P3 | Read `consentOutcome {scope, applied}` back after an Always-allow | Confirms the grant persisted instead of assuming it | kas-live-sweep-3.12.0.jsonl#77"consentOutcome"; relates cyril-7c0s |
| cyril-cngd | P3 | Surface `_kiro/workflow/new` `warnings[]` | One optional field on `WireStateReply`, shown on launch | `convert/kas/workflow.rs:225`; kas-live-workflow-gateon-3.12.0.jsonl#1605"warnings" |
| cyril-oak7 | P3 | Permission presets: read `presetStores`, list presets | Read-only first | kas-live-sweep-3.12.0.jsonl#25"presetStores" |
| cyril-sesg | P3 | Show sandbox status; fix the model-less toolbar on an offline start | Consume `_kiro/sandbox/status` | kas-live-sweep-3.12.0.jsonl#21"_kiro/sandbox/status"; relates cyril-hgdd, cyril-cxwb |
| (note on cyril-58uv) | P3 | Guard: never declare compaction capabilities without a typed `compaction_update` variant | A test that `client_capabilities` omits them until the variant exists; or a note on cyril-58uv | `engine.rs:121-163` |
| (folded into cyril-0na7) | P2 | Tell Kiro memory apart from cyril memory in the UI | Could fold into the re-scoped cyril-0na7 (a) | `toolbar.rs:178-183` |
| cyril-axld | P3 | In-app notifications (`inAppNotifications`) | Decide declare-or-ignore | §5 |
| cyril-d4m1 | P4 | MCP apps (`_kiro/mcp/callTool`) and `KIRO_MCP_IDLE_LIMIT_MS` docs | Watch item plus one README line | §2, §4 |

### Notes appended to existing issues (re-scope / priority proposals are recorded as notes; the owner decides)

| id | now | proposal | why |
|---|---|---|---|
| cyril-0na7 | P2 | Keep P2; re-scope as the implementation issue with three slices: see (`memoryConfig`, `_kiro/memory/changed`), control (`settings.memory` on `session/new`, `MemoryReflection`), browse (list/get/delete/export) | The contract is now LIVE-proven end to end (§2M) |
| cyril-q8gq | P3 | Close or narrow | `userMemoryOptIn` does not veto a request and the TUI no longer sends `settings.memory`; the BOOL_MAP row is the wrong fix |
| cyril-l4e7 | P3 | Shrink to the `context_usage` `memory` bucket | `memoryConfig` moves to cyril-0na7 |
| cyril-s21o | P4 | Raise to P3 and retitle | "Dark" is false since .144 / 3.7.0; extraction is billed off-wire |
| cyril-6s21 | P4 | Link to cyril-a4a9 | Same surface |
| cyril-smy8 | P3 | Raise | Skill loads now always ask, so the blank preview is on the default path |
| cyril-53qx | P2 | Note | KAS logs `thinking` and `subagentOrchestration` as unknown; `goal` is decoupled from workflows |
| cyril-mq15 | P2 | Note | `--workspace-trust=` exists on KAS argv; the space form hangs |
| cyril-be7e | P2 | Note | `NODE_EXTRA_CA_CERTS` since 3.10.3 |
| cyril-hg2x | P1 | Note | `protocolVersion` is a constant 1 from .168 |
| cyril-tikf | P3 | Note | Seven new capability keys |
| cyril-aoby | P2 | Note | `_kiro/modelFallback/*` removed; state is in `configuration/getState` |
| cyril-iq2c | P3 | Note | `configuration/set` now writes memory settings; reply shape in §2M |
| cyril-7c0s | P2 | Note | `askId`, `askKind`, `requester`, `consent.scopes` |
| cyril-4u4a | P2 | Note | Seven new snapshot fields |
| cyril-fb1m | P2 | Note | `sender:"peer"` |
| cyril-58uv | P1 | Note | `session_index_update`, `_kiro/sandbox/status`, `_kiro/memory/syncStatus` join the dropped set |
| cyril-0o7e, cyril-otpi | P2, P3 | Note | `governance/state.gateway`; `focus_update` is the only wire sign of extraction |
| cyril-t2w5 | P2 | Note | Extraction credits are in neither `session_usage` nor `turn_completion` |
| cyril-5anx, cyril-j4mt, cyril-7p7n, cyril-wu87, cyril-inwg, cyril-0yme, cyril-1nto | — | Note | Recap is a hidden model call; `_kiro/codeReview/*`; jobs; `/goal`; recipe `onModelNotOffered` and relative `include`; MCP elicitation and OAuth routes |
| cyril-w55l | P1 | No change | Not re-tested this cycle |

---

## 9. Method notes for the next audit

- **Delete a partial tarball before re-running `acquire.sh`.** It reuses whatever is on disk; the origin cut three transfers (curl rc 18
  and 56) and the script carried on with truncated files.
- **Bisect every release before the static lanes start.** 3.6.1 and 3.7.0 were carved late, so four lanes dated .144 changes to .145.
- **`acp-server.js --help` is not a help surface. It starts the server.** The live lane ran it once with the real HOME. It left two log
  directories under `~/.kiro/logs/` and touched `session-relationships/.lock` and `enterprise-management`; nothing else. The owner had
  the two directories removed the same day.
- **Plain `get-kas-token` renews.** Treat every call as auth-touching; one lane at a time.
- **A host suspend voids any capture that spans it.** Two happened (01:38 – 03:01Z, 03:35 – 04:14Z); one capture is named `VOID`.
- **Concurrent billed lanes make ledger deltas unattributable.** The billing arm was run alone.
- **`check-citations.py` resolves only the doc's directory, its parent and `experiments/conductor-spike/`.** Captures in a sibling lane
  directory do not resolve; copy the ones a document cites into the tree under a stable name.
- **`unread-fields.py` takes captures before `--src`.**
- **Redaction grep false positives:** base64 pagination cursors (`nextCursor`) match the JWT prefix pattern.
- **Scrub before commit:** the hashed identity directory name (`identities/<sha256(userId)>`) appeared in 24 evidence files and was
  replaced with a placeholder. `_kiro/account/getUsage` replies (plan name, credit totals) are kept, as in earlier audits: they are the
  billing evidence.
- **`--workspace-trust untrusted` (space form) hangs KAS startup.** Use `=`.
