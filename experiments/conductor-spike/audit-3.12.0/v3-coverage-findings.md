# v3-coverage lane — standing KAS parity inventory (kiro-cli 3.12.0, KAS 0.66.176, TUI 3.12.0, cyril HEAD f9b31531)

STANDING inventory (Kiro's TUI x KAS x cyril), not a delta. Inputs: KAS carve
`~/.local/share/kiro-research/kas-carves/3.12.0/node_modules/@kiro/agent/dist/server/acp-server.js` (0.66.176), TUI
`~/.local/share/kiro-research/tui-bundles/kiro-tui-3.12.0.js`, cyril `crates/` at HEAD
`f9b315313801904260bccee9b5cdcdf7e8852a11` (`git rev-parse HEAD`). `git diff e3a3868d..HEAD -- crates` is EMPTY: no crate
file changed since the 3.1.0 inventory (`audit-3.1.0/v3-coverage-findings.md`), so every cyril `file:line` carried from that
file is still exact; the ones this lane re-opened are listed in Method notes. The four delta lanes (`../kas-core`,
`../kas-workflow`, `../tui`, `../host`) and the two in-flight live lanes (`../live`, `../cyril-on-kas`) were read and are
cited, not redone. Lane rows dated "0.66.145 / 3.7.1" are read as "0.66.144 / 3.7.0".

Evidence tags: **LIVE** = a capture row, cited `<capture>.jsonl#<N>"<expect>"` (0-based; the captures are the live lane's,
symlinked into this directory so the citations resolve); **STATIC** = bundle text read by this lane or a delta lane (a lead,
not a verdict); **cyril** = code opened at HEAD. This lane executed nothing from Kiro.

Verdicts: HANDLED / DROPPED (arrives, cyril discards) / NOT-SENT (cyril never sends or advertises) / NO-ROUTE (no cyril
caller). Class: BLOCKS (a default-path user is worse off today) / FOLLOW-UP (P2-P4).

Counts (this lane's scripts): `_kiro/*`+`_session/*` literals 188 (KAS 180, +41 vs 0.66.91, 0 removed; TUI 109; cyril names
46 in non-test code); `session_info_update` kinds 30 (+`session_index_update`), cyril handles 9; AgentSettings keys 61 -> 74
(kas-core); `extensionMethods` 39 -> 52 (live leg 0).

## Summary

1. **No new break on cyril's default path.** cyril-on-kas S1-S8 pass on 0.66.176 with the real binary; live leg 1 saw zero
   -32601 on anything cyril sends. What changed for a default user: skill dispatch now raises a permission request
   (`disclose_context`, `consent.capability:"skill"`, cyril-on-kas S4), and two settings keys cyril still sends are logged as
   unknown (`thinking`, `subagentOrchestration`; cyril-on-kas S1b).
2. **Memory is no longer dark, and cyril is blind to it.** The KAS rollout gate is gone (0.66.144); the choice is now a
   per-identity DEVICE setting that Kiro's `/memories` writes and that every client on the machine inherits. LIVE: a client
   that sends no memory key at all (cyril's exact shape) gets `memoryConfig {mode:"read_write", reflection:true}` when the
   user's Kiro choice is on (`kas-memory-device-import-3.12.0.jsonl#24"memoryConfig"`), the model gets a `Memory` tool that writes
   with no approval (`kas-memory-device-import-3.12.0.jsonl#43"project-codename-otter"`), and after 10 new messages plus a 45 s idle
   debounce a hidden extraction sub-agent runs on the session's model and files memories — visible on the wire only as
   `_kiro/memory/changed` pushes (`kas-mem-extract-nondefault-3.12.0.jsonl#261-264"_kiro/memory/changed"`), with no
   `turn_completion` and no movement in `session_usage` (Matrix 10 row M14). cyril reads none of it: `_meta.memoryConfig`,
   the `memoryReflection` option, `_kiro/memory/*` and `_kiro/configuration/*` are all DROPPED / NO-ROUTE, and its toolbar
   "Memory: ready" chip describes cyril-memory only.
3. **A model cannot be picked for memory.** Extraction always runs on the parent session's model: LIVE, with the session
   switched to `claude-haiku-5.5` the extraction dispatches name that model (KAS log, Matrix 10 row M13); there is no
   setting, krn, configOption or env var for it (STATIC, kas-core + this lane).
4. **Route surface grew by 41 literals; cyril calls none of the new ones.** The ones with a cyril-visible consequence:
   `_kiro/memory/{import,previewImport,export,getImportPrompt}`, `_kiro/session/recap`, `_kiro/job/moveToBackground`,
   `_kiro/permissions/presets/*`, `_kiro/codeReview/*`, `_kiro/mcp/{callTool,cancelCallTool,oauth/*,identityProvider/*}`,
   `_kiro/gateway/{setKey,removeKey}`. None is required for a default turn.
5. **Changed models cyril receives and drops:** `session/request_permission._meta.kiro` +`askId, askKind, requester,
   consent.scopes`; response-side `consentOutcome`; `session/new` result `_meta.kiro` +`presetStores, sessionTools,
   sessionRelationships, workflows`; configOptions +`sessionToolsMessaging, sessionToolsAwareness, sessionToolsLocal`;
   `_kiro/governance/state` +`gateway`; new `sessionUpdate` `compaction_update` (capability-gated, cyril never asks) and kind
   `session_index_update`.
6. **Env/argv:** cyril's argv is still `--experimental-wasm-modules <server> --transport=stdio --auth=acp-callback` and it
   sets no env var; the child inherits the user's environment. New levers a direct-spawn client can use:
   `--workspace-trust=trusted|untrusted`, `KIRO_MCP_IDLE_LIMIT_MS`, `KIRO_SESSION_AWARENESS_READS`,
   `KIRO_FEATURE_TURN_TIMESTAMPS`, `KIRO_FEATURE_COMPACTION_1M_DEFAULT_PERCENT`, five `KIRO_FEATURE_*_ENABLED` flags. The
   relay behaviours cyril bypasses grew: default agent/model, cli.json settings merge, sandbox.json, `NODE_EXTRA_CA_CERTS`.

## Matrix 10 — MEMORY, end to end

Vocabulary: **mode** `disabled | read_only | read_write`; **reflection** bool (auto-extraction; effective only with
`read_write`). Stores: `<KIRO_HOME>/memories/memories.db` (LIVE tree: `.kiro/memories/memories.db`); device choice
`<KIRO_HOME>/identities/<sha256(userId)>/settings/kiro-agent.json` (LIVE krn
`krn:user-local::file/identities/<hash>/settings/kiro-agent.json`, `kas-mem-place-3.12.0.jsonl#249"user-local"`).

cyril facts used in every row (opened at HEAD): settings marshal has no memory row
(`crates/cyril-core/src/protocol/kas/settings.rs:76-96`, `:143-202`); `session_started_outcome` reads `configOptions`,
`modes`, `models` and discards the result `_meta` (`crates/cyril-core/src/protocol/domain_mediator/commands/session.rs:103-123`);
`KasConfigId` is `{Model, Mode, Effort}` only (`crates/cyril-core/src/types/kas_config.rs:20-49`); unknown `_kiro/*`
notifications end at `_ => Ok(None)` (`crates/cyril-core/src/protocol/convert/kiro.rs:1305`); no `_kiro/memory` or
`_kiro/configuration` string exists in non-test `crates/` (`tmp/methods.json`, cyril hits 0).

### 10a. Which memory mode a session gets (resolution order) — LIVE on 0.66.176

| # | input | result | evidence | cyril today |
|---|---|---|---|---|
| M1 | nothing sent, no device choice (fresh identity) | `{mode:"disabled", reflection:false}`, `memoryReflection` off | `kas-mem-place-3.12.0.jsonl#23"memoryConfig"`; cyril-on-kas S7 (real cyril, fresh HOME) | this is cyril's shape; default user = no KAS memory |
| M2 | nothing sent, device choice ON (cli.json `memory.mode:"read_write"`, `memory.reflection:true`, imported once: KAS log `configuration.import {migration:"deviceMemory-v1", outcome:"imported", sources:["kiro-cli"]}`, origin `device`) | `read_write` + reflection on | `kas-memory-device-import-3.12.0.jsonl#24"memoryConfig"` | **cyril's shape again**: a user who turned memory on in Kiro gets it in cyril, unannounced |
| M3 | device choice set over the wire: `_kiro/configuration/set {krn:"krn:::setting/memoryMode", value, layer:"user-local"}` + `krn:::setting/memoryReflection` `on|off` | next `session/new` with no settings follows it | `kas-mem-place-3.12.0.jsonl#247"krn:::setting/memoryMode"`, `#265"memoryConfig"`; read_only: `kas-memory-override-3.12.0.jsonl#239"memoryConfig"` | NO-ROUTE |
| M4 | request `settings.memory:{mode,reflection}` on `session/new` | wins over the device choice both ways (off over device-on, on over device-off) | `kas-memory-override-3.12.0.jsonl#128"memoryConfig"`, `#167"memoryConfig"` | NOT-SENT |
| M5 | `settings.memory` on `initialize` only | applies to a later `session/new` that sends no settings; a `session/new` value overrides the `initialize` value | `kas-mem-place-3.12.0.jsonl#101"memoryConfig"`; `kas-memory-override-3.12.0.jsonl#200"memoryConfig"` | NOT-SENT (cyril sends the same settings object on both, `session.rs:61-77`) |
| M6 | `settings.userMemoryOptIn:{enabled:false}` alone | forces `disabled`, even over a device choice of `read_write` | `kas-mem-place-3.12.0.jsonl#382"memoryConfig"`, `#429"memoryConfig"` | NOT-SENT |
| M7 | `userMemoryOptIn:{enabled:false}` TOGETHER with `settings.memory:{read_write}` | **memory is ON** — the explicit `memory` object outranks the opt-out for the session; only the session-less `_kiro/memory/list {}` is refused | `kas-mem-place-3.12.0.jsonl#304"memoryConfig"`; `kas-memory-veto-3.12.0.jsonl#31"Memory is not enabled"`, `#44"project-codename-otter"` | n/a — but it fixes the order: request `memory` > `userMemoryOptIn` opt-out > device > default |
| M8 | malformed `settings.memory` (unknown extra key, or bad `mode`) | whole object rejected, falls to the next source (default here: disabled); `{mode}` without `reflection` = that mode with reflection off | `kas-memory-override-3.12.0.jsonl#23"memoryConfig"`, `#89"memoryConfig"`, `#56"memoryConfig"` | a cyril implementation must send exactly `{mode, reflection}` and read the result back |
| M9 | `_kiro/configuration/set` with a bad value | `-32602 "memoryMode does not accept ..."` | `kas-memory-override-3.12.0.jsonl#261"does not accept"` | NO-ROUTE |
| M10 | legacy `settings.memoryEnable:{enabled:true}` | not needed: same result with and without it | `kas-mem-place-3.12.0.jsonl#62"memoryConfig"` vs `#179"memoryConfig"` | never send it |

### 10b. Surfaces

| # | surface | KAS 0.66.176 | TUI 3.12.0 | cyril @HEAD | what a cyril user with Kiro memory ON experiences | issue | class |
|---|---|---|---|---|---|---|---|
| M11 | read-back `session/new` (and `session/load`) result `_meta.memoryConfig {mode, reflection}` | always present | read (status in `/memories`) | DROPPED (`session.rs:103-123`) | no indication which mode the session runs in | cyril-0na7, cyril-l4e7 | FOLLOW-UP P2 |
| M12 | configOption `memoryReflection` (`on|off`) in `session/new` result and every `config_option_update` | present in every session, value follows M1-M8 (`kas-mem-place-3.12.0.jsonl#22"memoryReflection"`) | `/memories` toggle via `session/set_config_option` | kept in the generic snapshot, not settable (`kas_config.rs:20-49`: `from_wire` returns None) and not rendered | cannot stop auto-extraction for a session | cyril-0na7 | FOLLOW-UP P2 |
| M13 | hidden extraction sub-agent (`memory-extraction`; STATIC: `model:t.model`, `ownCallKind:"auxiliary"`, `skipHooks`, max 4 turns, background presentation, built from the parent's messages) | LIVE: trigger = 10 new non-forced messages (`memory.extraction.skipped {newMessages:9, required:10}` then `start`), superseded/aborted by each new turn, runs after a 45 s idle debounce (`KIRO_MEMORY_EXTRACTION_IDLE_DEBOUNCE_MS`), 2 backend calls with `modelId:"claude-haiku-5.5"` = the model set at `kas-mem-extract-nondefault-3.12.0.jsonl#30"claude-haiku-5.5"`, 5 `tools.memory.invoke {command:"add"}`, `memory.extraction.complete {operationCount:5}` (KAS log in the probe HOME) | no UI for it | nothing arrives to handle except M15 | memories appear that the user never asked for, filed by the model they picked for the session; **no model can be chosen for it** | cyril-s21o | FOLLOW-UP P2 (visibility) |
| M14 | credit visibility of extraction | LIVE: no `turn_completion`, no `session_usage` for the extraction. `session_usage` was 0.027008 before it (`kas-mem-extract-nondefault-3.12.0.jsonl#254"session_usage"`) and 0.028366 after the next ordinary turn (`#276"session_usage"`), a difference equal to that turn's own 0.001359 (`#275"turn_completion"`). Account ledger `used` 1868.31 -> 1868.42 over the probe (`#37"usageBreakdowns"`, `#283"usageBreakdowns"`) — NOT attributable: other lanes billed the same account in that window | — | cyril's credit total is its own sum of `turn_completion` (cyril-t2w5) | extraction cost is invisible in cyril's footer and `/usage` session total, and in Kiro's own `session_usage` | cyril-s21o, cyril-t2w5 | FOLLOW-UP P3 (lead V1) |
| M15 | push `_kiro/memory/changed {total, counts{byType,byScope}, ids[]}` | on every write: tool, extraction, or `_kiro/memory/create` (`kas-memory-device-import-3.12.0.jsonl#48"_kiro/memory/changed"`); sent even to a session whose mode is disabled when a client creates a record (`kas-memory-veto-3.12.0.jsonl#266"_kiro/memory/changed"`) | consumed since 3.2.x (refreshes `/memories`) | DROPPED, unlogged (`kiro.rs:1305`) | the only wire trace of extraction is discarded | cyril-58uv, cyril-0na7 | FOLLOW-UP P2 |
| M16 | model-facing `Memory` tool | `tool_call` title `Memory`, `kind:"other"`, `rawInput {command:add|update|delete|get|list, memoryType, title, description, content}`, completed update carries `_meta.kiro.memories[]`; **no `session/request_permission`** (KAS log `memory.policy.resolved {permission:"allow"}`); `turn_completion.promptTurnSummaries[].usedTools:["memory"]` (`kas-memory-device-import-3.12.0.jsonl#43"Memory"`, `#45"memories"`, `#53"usedTools"`) | rendered | HANDLED generically: a `ToolKind::Other` row titled "Memory" (rendered by title, `crates/cyril-ui/src/widgets/chat.rs`); `_meta.kiro.memories` DROPPED | the user sees a bare "Memory" tool row and no approval prompt; what was stored is in `rawInput` only | cyril-0na7 | FOLLOW-UP P3 |
| M17 | memory index injected into the context at session start | KAS log `memory.injection.attempt {outcome:"empty"}` at `session/new`; a record created mid-session was not recalled in that session (seed at `kas-mem-extract-nondefault-3.12.0.jsonl#34"audit-plum"`, answer "I don't know the audit secret word") — the index is a session-start snapshot | — | n/a | Kiro's index and cyril's `<CYRIL_LESSONS>` block (10d) are both in the first turn | cyril-s21o | — |
| M18 | `context_usage` breakdown bucket `memory {tokens, percent}` | present in every breakdown (`kas-mem-extract-nondefault-3.12.0.jsonl#260"memory"`) | `/context` row | DROPPED: `parse_breakdown` reads five buckets (`crates/cyril-core/src/protocol/convert/kas.rs:1038-1046`) | context buckets do not sum to the total once memory is on | cyril-l4e7 | FOLLOW-UP P3 |
| M19 | `_kiro/memory/list {sessionId?, query?, sort?, sortDirection?, memoryType?, scope?, limit?, workspaceRoots?}` -> `{memories[{id, memoryType, scopes[], title, summary, createdAt, updatedAt, usage{accessCount,useCount}}], total, counts, scopeLabel?}` | works in every mode incl. disabled (`kas-mem-place-3.12.0.jsonl#31"byScope"`); `sort` in `createdAt, updatedAt, accessCount, useCount, lastUseAt` (`kas-mem-extract-nondefault-3.12.0.jsonl#293"sort must be one of"`); `query` filters (`#295"prefers-tabs-in-makefiles"`); session-less form refused only under an `initialize`-level `userMemoryOptIn:false` (M7) | `/memories` list, sort, search | NO-ROUTE | KAS memories cannot be listed from cyril | cyril-0na7 | FOLLOW-UP P3 |
| M20 | `_kiro/memory/get {id|title}`, `delete {id|title}`, `update`, `create {memoryType: USER_PREFERENCE|SEMANTIC, scopes[Global|workspace:<name>|repo:<provider>/<owner>/<name>], title, summary, content}` | implemented; errors are `-32603` with `data.details` text; `create` works in a disabled session (`kas-memory-veto-3.12.0.jsonl#257"audit-veto"`) | get/delete yes; never `create`/`update`/`sync` (tui lane) | NO-ROUTE | cannot inspect or delete what extraction filed | cyril-0na7 | FOLLOW-UP P3 |
| M21 | `_kiro/memory/{export, import, previewImport, getImportPrompt}` (NEW since 3.1.0) | `export` -> `{format:"jsonl", content, recordCount}` even when disabled (`kas-mem-place-3.12.0.jsonl#37"recordCount"`); `getImportPrompt` -> `{prompt}` (`kas-live-sweep-3.12.0.jsonl#205"prompt"`); `previewImport` needs `content` | `/memories` import/export (host rollout `memory_import` 100% since 3.8.0) | NO-ROUTE | no interop path between KAS memories and cyril-memory lessons | cyril-s21o | FOLLOW-UP P4 |
| M22 | `_kiro/memory/getSyncStatus`, `_kiro/memory/sync`, push `_kiro/memory/syncStatus {state}`; krn `krn:::setting/cloudMemory` (older `memorySync`), layer `user-synced` | `{state:"off"}` on this account (`kas-mem-place-3.12.0.jsonl#35"off"`); pushed after every `initialize` (`kas-init-3.12.0-callback.jsonl#5"_kiro/memory/syncStatus"`); the service layer already states `cloudMemory:"on"` as a ceiling (`kas-mem-place-3.12.0.jsonl#12"cloudMemory"`) yet placement is local (KAS log `memory.placement.decided {reason:"syncNotEnabled"}`) | cloud-sync toggle (host rollout `memory_cloud_sync` 100% since 3.8.0) | DROPPED / NO-ROUTE | cloud sync, if the user enabled it in Kiro, is invisible | cyril-0na7 | FOLLOW-UP P4 |
| M23 | `_kiro/configuration/{getState,set,state}` for `memoryMode`, `memoryReflection`, `cloudMemory` | `state` pushed only to a client that advertised `configurationState`; a session observer sees `memoryMode`/`memoryReflection` with their contributing layer (`kas-mem-place-3.12.0.jsonl#24"krn:::setting/memoryMode"`) | KAS-owned path: `getState {observer:"connection"}`, `set` user-local; it deletes `settings.memory`/`userMemoryOptIn` from its handshake | NOT-REQUESTED / NO-ROUTE (`engine.rs:121-163` sends no `configurationState`) | cyril cannot tell "device choice" from "default" | cyril-iq2c, cyril-0na7 | FOLLOW-UP P3 |
| M24 | sub-agents and workflow steps | sub-agents read the dispatcher's index; workflow step sessions inherit the parent's `memoryConfig` + `memoryConfigSource`, snapshotted at run creation (`origin:"parent"`, kas-core + kas-workflow, STATIC) | — | n/a | a cyril-launched `/workflow` or `/review` run carries the user's memory mode into every step session | cyril-4u4a | FOLLOW-UP P4 |
| M25 | session stays `in_progress` while extraction is pending | `focus_update {status:"in_progress", activity.turnActive:false}` after the turn, `idle` only when extraction completes (`kas-mem-extract-nondefault-3.12.0.jsonl#266"idle"`), ~54 s later | — | `focus_update` DROPPED | none today; anything cyril later builds on `focus_update`/`_kiro/sessions/changed` must not read "in_progress" as "turn running" | cyril-otpi, cyril-0o7e | note |

### 10c. cyril-memory vs KAS memory

| # | interaction | status |
|---|---|---|
| C1 | cyril `/memory status|teach|list|inspect|turns|inspect-turn` (`crates/cyril-core/src/commands/builtin.rs:210`) manages cyril's local store only; default `enabled = false` (`crates/cyril-memory/src/config.rs:28-35`) | LIVE cyril-on-kas S7: unaffected by 0.66.176 |
| C2 | the toolbar chip "Memory: starting/ready/degraded/failed" (`crates/cyril-ui/src/widgets/toolbar.rs:178-183`) is cyril-memory's status | **naming collision**: with Kiro memory on, the chip says nothing about KAS memory and reads as if it did |
| C3 | double injection: cyril prepends `<CYRIL_LESSONS trust="user_explicit_instruction">` as content block 0 of the first ordinary prompt (`crates/cyril-memory/src/lesson.rs:11-15`, `crates/cyril-core/src/types/source_turn.rs:11-41`, `crates/cyril/src/app.rs:580-612`); KAS injects its own index at session start (M17) | both present in turn 1 when both are on; no dedup on either side (STATIC) |
| C4 | re-filing: extraction is built from the parent's messages (M13), which include cyril's lessons block as user content | **STATIC INFERENCE, not live-proven**: KAS can file cyril's lessons as its own `USER_PREFERENCE` records, which then reach every Kiro client on the machine and come back through the index next session (lead V2) |
| C5 | "remember X" with KAS memory off | LIVE cyril-on-kas S7: no `memory` tool; the model wrote `~/.kiro/steering/indentation.md` through a Write File approval and recalled it next session as steering | a third "memory" a cyril user can end up with, outside both stores |

### 10d. Minimal change set for cyril

(a) **Show that KAS memory is active** — read `result._meta.memoryConfig` in `session_started_outcome`
(`session.rs:103-123`, new + load) into `SessionController`; render a label distinct from cyril-memory's chip (for example
"Kiro memory: read/write + auto" vs "Cyril memory: ready"); keep `memoryReflection` from the config snapshot as the live
value; turn `_kiro/memory/changed` into a notification ("Kiro saved N memories") instead of `kiro.rs:1305`. No new request.

(b) **Veto or set it per session** — send `_meta.kiro.settings.memory = {mode, reflection}` on `session/new` (M4; exactly
two keys, M8) from a cyril config value / `--kiro-memory <mode>`; read `memoryConfig` back because a rejected object falls
through silently. `userMemoryOptIn:{enabled:false}` is the blunt alternative (M6) but loses to an explicit `memory` object
(M7), so do not send both. Mid-session: add `MemoryReflection` to `KasConfigId` and send
`session/set_config_option {configId:"memoryReflection", value:"on"|"off"}`. Changing the user's DEVICE choice
(`_kiro/configuration/set`, M3) alters every Kiro client; offer it only as an explicit action, never as a side effect.

(c) **Browse and delete** — `_kiro/memory/list {sessionId}` (M19) + `get` + `delete {id}` (M20) behind a `/memory kiro ...`
subcommand or panel; refetch on `_kiro/memory/changed`. Works whatever the session's mode is. `export` (M21) is the cheap
interop hook for cyril-memory.

## Matrix 11 — env + argv for a direct-spawn client

cyril spawn: argv `--experimental-wasm-modules <server> --transport=stdio --auth=acp-callback`
(`crates/cyril-core/src/protocol/kas/discovery.rs:363-369`); cyril reads `KIRO_DATA_DIR` (`:446`), `KIRO_KAS_SERVER_PATH`
(`:448`), `KIRO_AGENT_PATH` (`:449`), `PATH` (`:450`), `KIRO_HOME` (settings + hooks resolver). It sets NO env var on the
child; `SpawnEnvironment::Inherit` is the default (`crates/cyril-core/src/types/spawn_environment.rs:19-43`), so whatever
the user exports reaches KAS. "inherited" below means: works if the user exports it, cyril neither sets nor documents it.

| lever | effect on KAS 0.66.176 (kas-core / host, STATIC unless tagged) | Kiro (`kiro-cli acp` relay / TUI spawn) | cyril | consequence | issue | class |
|---|---|---|---|---|---|---|
| argv `--auth=acp-callback` | token via `_kiro/auth/getAccessToken`; modes now `user, machine, acp-callback, host-callback` | relay uses `--auth=host-callback --host-control=ipc` | SENT | unchanged; helper `chat _ get-kas-token` byte-identical (host) | cyril-zbu7 (closed) | OK |
| argv `--workspace-trust=trusted|untrusted` (NEW 3.9.0, `readWorkspaceTrustCliArg`) | untrusted = workspace `.kiro` hooks, agents, MCP servers, recipes not loaded | relay passes the TUI's trust answer | NOT-SENT | every folder is implicitly trusted under cyril; this is the engine-side half of the trust prompt | cyril-mq15 | FOLLOW-UP P2 |
| sandbox argv / `sandbox.json` (3.11.0) + `_kiro/sandbox/status` | sandbox profile for agent-hosted tools; status pushed every session (`kas-live-sweep-3.12.0.jsonl#21"_kiro/sandbox/status"`) | relay marshals `sandbox.json`; `/sandbox` File mode | NOT-SENT; status DROPPED | no sandbox; cyril hosts terminals itself, so the agent-side profile would not cover cyril-run commands anyway | cyril-6vo6, cyril-be7e | FOLLOW-UP P3 |
| `NODE_EXTRA_CA_CERTS` (TUI sets it on Linux since 3.10.3) | node trust store for corporate TLS interception | set by the TUI spawn | inherited only | behind a TLS-inspecting proxy, Kiro works and cyril's KAS fails its backend calls unless the user exports it | cyril-be7e | FOLLOW-UP P3 |
| `NODE_USE_SYSTEM_CA`, `KIRO_CUSTOM_USER_AGENT`, `CLOUD_CONFIG_ENDPOINT`, `KIRO_TELEMETRY_IS_INTERNAL_AMAZON`, `KIRO_CLI_IS_CHILD_PROCESS` | system CA, UA, org cloud config, telemetry tags | set by the relay | inherited only | no org cloud config sync; generic UA | cyril-0b8t, cyril-be7e | FOLLOW-UP P2 (standing) |
| `KIRO_OWNED_KAS_DISPOSE_GRACE_MS`, `KIRO_COMPOSITE_LAUNCHER_PARENT` (TUI -> child) | owned-child teardown grace / launcher parent pid | set by the TUI | not set | cyril has no signal-driven teardown at all | cyril-qdcs | FOLLOW-UP P2 (standing) |
| `KIRO_MCP_IDLE_LIMIT_MS` (NEW) | idle shutdown of MCP servers; default http 300000 ms, stdio 1800000 ms | not set | inherited only | a stdio MCP server idle for 30 min is stopped and reloaded on next use (orphan "Tool Load" row) | NEW P4 | FOLLOW-UP P4 |
| `KIRO_SESSION_AWARENESS_READS` (NEW) | enables session-awareness reads (with configOption `sessionToolsAwareness`) | not set | inherited only | dark | cyril-fb1m | OK |
| `KIRO_FEATURE_TURN_TIMESTAMPS`, `KIRO_FEATURE_COMPACTION_1M_DEFAULT_PERCENT` (NEW) | per-turn timestamps; compaction default for 1M-context models | not set | inherited only | none by default | — | OK |
| `KIRO_FEATURE_{MCP_OAUTH_KIRO_CALLBACK, IN_APP_NOTIFICATIONS, MODEL_PICKER, SANDBOX_ORG_SETTINGS, SANDBOX_UNIFIED_RULES}_ENABLED` (NEW) | flag overrides (`sandbox_unified_rules` default true) | not set | inherited only | none by default | — | OK |
| `KIRO_FEATURE_MEMORY_SYNC_ENABLED`, `KIRO_MEMORY_EXTRACTION_IDLE_DEBOUNCE_MS` | memory cloud sync flag; extraction debounce (LIVE default ~45 s, M13) | not set | inherited only | a user can shorten or lengthen the hidden extraction delay; cyril has no knob | cyril-s21o | OK |
| `KIRO_FEATURE_MEMORY_{INTERNAL,EXTERNAL}_ENABLED` | REMOVED at 0.66.144 with the rollout gate | — | — | the env veto documented in cyril-s21o no longer exists | cyril-s21o | note |
| `KIRO_TRUST_CLASSIFIER_MODE` | approve-for-me classifier | launcher exports `enforce` | inherited only | classifier off under cyril | cyril-zfoo | FOLLOW-UP P3 |
| `KIRO_DISABLE_RECAP`, `KIRO_MACHINE_TOKEN`, `ACP_WS_AUTH_TOKEN` (NEW, websocket transport auth) | recap off / machine auth / ws auth | — | inherited only | none (cyril uses stdio + callback auth) | — | OK |
| `KIRO_HOME` | relocates agents, hooks, MCP config, sessions, memories.db and the identity settings file | honoured | honoured for cyril's own reads; inherited by the child | KAS memory store and device choice move with it | cyril-d7ve (closed) | OK |
| `KIRO_ENABLED_FEATURES` | TUI-side feature list | TUI | NOT read (the only hit is a comment, `kas/settings.rs:102`; the tui lane's "read at :102" is wrong) | none | — | OK |
| relay: default agent + default model (3.5.0, `kiro-cli-relay-` requests) | relay issues `set_config_option` after `session/new` from `chat.defaultAgent` / `chat.defaultModel` | relay | BYPASSED | cyril sessions start on KAS defaults, not the user's Kiro defaults | cyril-v2ol (related) | FOLLOW-UP P3 (NEW) |
| relay: cli.json settings merged into `initialize` (3.8.1 / 3.10.1) | relay injects the cli.json-derived settings object | relay | cyril has its own marshal (`kas/settings.rs:57-202`) which is behind the relay's (Matrix 1b) | drift is cyril's to maintain | cyril-53qx | FOLLOW-UP P2 (standing) |
| relay: V2 agent-config upgrade (3.6.0) | relay upgrades V2 agent JSON before KAS sees it | relay | BYPASSED | a V2-format agent file is read by KAS as-is | cyril-c6hv | FOLLOW-UP P3 |
| relay: routing by `clientInfo.name`, `cli_v2.enabled` | which engine `kiro-cli acp` hands out | relay | BYPASSED on the Free path | only the explicit wrapper path is affected | cyril-k3hf | FOLLOW-UP P2 (standing) |

## Matrices 1-9 — how to read them

Because no crate file changed since the 3.1.0 inventory, each matrix below gives (i) every row that is NEW or CHANGED at
3.12.0 / 0.66.176 in full, and (ii) a "carried" line naming the rows whose three columns are unchanged; their evidence and
anchors are the same-numbered matrix of `audit-3.1.0/v3-coverage-findings.md`. A carried row was not re-proven live here
unless a live lane is named.

## Matrix 1 — Handshake (`initialize.clientCapabilities`, `._meta.kiro`, `._meta.kiro.settings`)

cyril builder `crates/cyril-core/src/protocol/engine.rs:121-163`: `fs` + `fs._meta.kiro` + `terminal` (`:125-134`),
`settings` (`:138-139`), `openExternalUrl` (`:142-143`), `hooks {enabled}` (`:149`) or `{enabled, v2}` (`:153-156`).
Nothing else. `protocolVersion`: KAS answers `1` on every carve (live leg 0); cyril-hg2x stands.

### 1a. `_meta.kiro` keys — new / changed

| key | KAS 0.66.176 | TUI 3.12.0 | cyril | consequence | issue | class |
|---|---|---|---|---|---|---|
| `configurationState` | makes KAS push `_kiro/configuration/state` (20 pushes in the live sweep; connection + session observers) | **now SENT** (was not at 3.1.0); it is how the TUI reads memory mode, model fallback chains (`modelFallback/<id>` krns replaced `_kiro/modelFallback/*` at 3.2.1) | NOT-SENT | no provenance view; no way to see the device memory choice (M23) | cyril-iq2c | FOLLOW-UP P3 |
| `subagentSessions` | sub-agent session presentation (tui lane) | SENT (new) | NOT-SENT | cyril keeps the parent-stream sub-agent shape (cyril-on-kas S6: unchanged) | cyril-lpdk, cyril-ebqu | FOLLOW-UP P2 (standing) |
| `mcpApps` | MCP apps surface + `_kiro/mcp/{callTool,cancelCallTool}` (host rollout `mcp_apps` 100%) | SENT (new) | NOT-SENT | no MCP app UI | NEW P4 | FOLLOW-UP P4 |
| `inAppNotifications` | `_kiro/inAppNotifications/changed` | SENT (new) | NOT-SENT | none | — | OK |
| `sharedModelPicker` | shared model picker (host rollout 100%) | SENT (new) | NOT-SENT | cyril's own `/model` picker is unaffected (cyril-on-kas S3) | — | OK |
| `helpDocs` | help-docs tool | SENT (was not at 3.1.0) | NOT-SENT | none | — | OK |
| compaction updates capability | gates the new `sessionUpdate:"compaction_update"` (kas-core) | not established by this lane | NOT-SENT — correct: the pinned ACP crate has no such variant and would fail the whole frame (CLAUDE.md, `SessionUpdate` has no catch-all) | **never advertise before modelling** | NEW P3 | FOLLOW-UP P3 |
| `userInput`, `secretStorage`, `telemetry*`, `knowledge`, `streamingShellContent`, `terminalInput`, `diagrams`, spec keys | = 3.1.0 | = | NOT-SENT | = 3.1.0 | as 3.1.0 | carried |

### 1b. `_meta.kiro.settings` (AgentSettings, 74 keys) — new / changed

cyril marshal `crates/cyril-core/src/protocol/kas/settings.rs`: source `<KIRO_HOME>/settings/cli.json` (`:57-71`),
`BOOL_MAP` (`:76-86`), `DEFAULTS_ON` (`:91-96`), `workflows` + `goal` (`:143-145`), `toolSearch` (`:147-156`), compaction
excludes (`:159-172`), `knowledge` (`:179-202`); same object on `session/new` (`session.rs:61-77`).

| key | KAS 0.66.176 | TUI 3.12.0 | cyril | consequence | issue | class |
|---|---|---|---|---|---|---|
| `thinking` | **unknown key**, LIVE under real cyril: `configuration.intake.unknown-key setting/thinking` (cyril-on-kas S1b) | — | SENT (`:77`, default-on `:94`) | `chat.enableThinking:false` ignored at start; `/thinking` still works | cyril-53qx | FOLLOW-UP P2 (standing) |
| `subagentOrchestration` | **unknown key**, LIVE (same log) | not sent | SENT ALWAYS (`:95`) | dead key each handshake | cyril-53qx | FOLLOW-UP P2 |
| `todoList` | removed from the schema; not in the live unknown-key log (cyril sends it only when `chat.enableTodoList` is set) | not sent | SENT conditionally (`:80`) | dead key | cyril-53qx | FOLLOW-UP P3 |
| `goal {enabled}` | consumed | **unconditional `{enabled:true}` since 3.4.0** | SENT only as a mirror of `chat.enableWorkflows` (`:143-145`) | goal tooling off under cyril unless workflows are on | cyril-wu87, cyril-53qx | FOLLOW-UP P3 |
| `memory {mode, reflection}`, `userMemoryOptIn`, `memoryEnable` | Matrix 10a | KAS-owned path: deleted from the handshake, set through `_kiro/configuration/set`; legacy path still sends them | NOT-SENT | Matrix 10 | cyril-0na7, cyril-q8gq | FOLLOW-UP P2 |
| `sessionRecap` | recap at turn end; also on demand via `_kiro/session/recap` | `/recap` | NOT-SENT | no recap | cyril-5anx | FOLLOW-UP P3 |
| `universalBackgroundTool` / background execution | host rollout `background_execution` 100% since 3.9.0; `_kiro/job/{output,cancel,moveToBackground,update}`; without it `_kiro/job/output` answers "Background jobs are not enabled for this session" (`kas-live-sweep-3.12.0.jsonl#247"Background jobs are not enabled"`) | SENT; `/bg` | NOT-SENT | no background jobs; agent-side only, cyril hosts terminals | cyril-7p7n | FOLLOW-UP P3 |
| `sessionTools {awareness, messaging, local}` | now three configOptions (Matrix 6) + `session/new` `_meta.kiro.sessionTools` | not sent | NOT-SENT | off by default; if a user turns it on elsewhere, `_kiro/session/notify sender:"peer"` is dropped whole (`crates/cyril-core/src/protocol/convert/kas/notify.rs:73-79`) | cyril-fb1m | OK (off) |
| `compaction.autoCompactionThreshold` | = 3.1.0 | not sent | NOT-SENT | KAS default | cyril-6s21 | carried |
| the remaining new AgentSettings keys (61 -> 74; kas-core lists them) | see kas-core | not checked key by key here | NOT-SENT (cyril's marshal is the closed list above) | none sent, so none can be mis-sent | cyril-53qx | OK |
| `knowledge`, `codeIntelligence`, `checkpoint`, `tangentMode`, `disableAutoCompaction`, `_subagent`, `_delegate`, `toolSearch`, `workflows` | = 3.1.0 | = | SENT | = 3.1.0 | — | carried |

## Matrix 2 — Agent capabilities read

cyril reads one thing: whether `agentCapabilities._meta.kiro` is an object
(`crates/cyril-core/src/protocol/fingerprint.rs:28-34`). Everything else is DROPPED.

| key | KAS 0.66.176 (LIVE init result, `kas-mem-place-3.12.0.jsonl#5"extensionMethods"`) | TUI | cyril | consequence | issue | class |
|---|---|---|---|---|---|---|
| `extensionMethods` 39 -> 52 | +`_kiro/memory/{import,previewImport,export,getImportPrompt}`, `_kiro/session/recap`, `_kiro/job/*`, presets, codeReview, gateway (live leg 0 bisect table) | gates each feature | DROPPED | cyril cannot feature-detect; a future `/memory kiro` should gate on this list | cyril-tikf | FOLLOW-UP P3 |
| `sessionCapabilities {list, close, delete, fork{_meta.kiro.messageId}}` | = + `fork` meta | used | DROPPED | Matrix 9 | cyril-wigv, cyril-p9g4 | FOLLOW-UP P3 |
| `_meta.kiro.{checkpoints, sessionList, policyNotifications, strictSessionLoad, autoMoveToBackground, codeReview:false, codeReviewDecisions:true}` | not in the 3.1.0 inventory: `autoMoveToBackground`, `codeReview`, `codeReviewDecisions` | read | DROPPED | none by itself | NEW P4 (fold into cyril-tikf) | FOLLOW-UP P4 |
| `protocolVersion: 1` | LIVE on every carve | — | sent/accepted | — | cyril-hg2x | OK |
| `replayMarking`, `modelFallbackReporting`, `executionTargets`, `sourceProviders`, `sessionSources`, `sessionListScopes`, `autoCompactionThreshold`, `authMethods` | = 3.1.0 | = | DROPPED | = 3.1.0 | as 3.1.0 | carried |

## Matrix 3 — Client -> agent methods

cyril calls (unchanged set, 15 `_kiro/*` + 2 `_session/*`): `_kiro/account/getUsage`
(`crates/cyril-core/src/protocol/domain_mediator/commands/extensions.rs:262`); `_kiro/mcp/{resetServer,getPrompt,getResource}`
(`.../commands/mcp.rs:34,37,42`); `_kiro/workflow/{listRecipes,list,inspect,cancel,resume,retry,load,invoke,new}`
(`.../commands/kas.rs:308-350`); `_kiro/hooks/{list,setEnabled}` (kas-hooks mode); `_session/steer`, `_session/steer/clear`
(`.../commands/subagents.rs:115,139`); standard `initialize`, `session/new` (`session.rs:126`), `session/load` (`:184`),
`session/cancel` (`:282`), `session/set_mode` (`:304`), `session/set_config_option` (`:388`), `session/prompt` (`:475`).
LIVE: zero -32601 on any of them at 0.66.176 (live leg 1); `session/set_model` still -32603 (cyril does not send it on KAS).

### NEW client -> agent routes since 0.66.91 (all NO-ROUTE in cyril)

| route(s) | KAS 0.66.176 | TUI 3.12.0 | consequence for cyril | issue | class |
|---|---|---|---|---|---|
| `_kiro/memory/{import, previewImport, export, getImportPrompt}` | Matrix 10 M21 | import/export (not `previewImport`) | M21 | cyril-0na7, cyril-s21o | FOLLOW-UP P4 |
| `_kiro/session/recap` -> `{text}` | on-demand recap = a hidden model call (`kas-live-sweep-3.12.0.jsonl#239"text"`) | `/recap` | no `/recap` | cyril-5anx | FOLLOW-UP P3 |
| `_kiro/job/moveToBackground` (+ `output`, `cancel` since 3.1.0) | background jobs | `/bg` | none while the setting is not sent | cyril-7p7n | FOLLOW-UP P3 |
| `_kiro/permissions/presets/{add, list, remove, stores}` | permission preset stores (also `session/new` `_meta.kiro.presetStores`, `kas-live-sweep-3.12.0.jsonl#25"presetStores"`) | add/remove/stores | no preset UI; Always-allow echo path unchanged (cyril-on-kas S5 PASS, writes `~/.kiro/settings/permissions.yaml`) | cyril-r5pl, cyril-7c0s | FOLLOW-UP P3 |
| `_kiro/codeReview/{get, list}` (+ push `changed`) | KAS-native code review store (host rollout `code_review` 100%; capability `codeReview:false` on this account) | `/review`, `/diff` | cyril's `/review` is its own workflow pipeline; no collision on the wire, two features with one name | cyril-j4mt | FOLLOW-UP P3 |
| `_kiro/mcp/{callTool, cancelCallTool}` | client-initiated MCP tool call (MCP apps) | yes | none | NEW P4 | FOLLOW-UP P4 |
| `_kiro/mcp/oauth/{setClientSecret, clearClientSecret}`, `_kiro/mcp/identityProvider/{signIn, signOut}` | remote-MCP OAuth client secret / IdP sign-in | yes | a remote MCP server that needs a client secret or IdP sign-in cannot be completed from cyril | cyril-1nto, cyril-0yme | FOLLOW-UP P3 |
| `_kiro/gateway/{setKey, removeKey}` (+ `_kiro/governance/state.gateway`, `kas-live-sweep-3.12.0.jsonl#19"gateway"`) | model-gateway key management | yes | none unless the org uses a gateway; state push DROPPED | cyril-0o7e | FOLLOW-UP P4 |
| `_kiro/environment/{create,delete,resume,stop,update}_sandbox`, `_kiro/events/unsubscribe`, `_kiro/session/recordRelationship`, `_kiro/contentCollection/settings_changed`, `_kiro/codeReview/list`, `_kiro/permissions/presets/list` | cloud sandbox / event stream / session relationships | not called | none vs TUI | — | OK |
| `_kiro/configuration/{getState, set}` | now the TUI's main settings channel (memory, model fallback) | yes | Matrix 10 M3/M23 | cyril-iq2c | FOLLOW-UP P3 |
| `_kiro/workflow/update` | TUI newly calls it | yes | no route | cyril-2ibk | FOLLOW-UP P4 |

Carried NO-ROUTE (unchanged, = 3.1.0 Matrix 3): `session/fork`, `session/list`, `session/close`, `session/delete`,
`_kiro/session/{delete,rename,history,context,compact,export,list}`, `_kiro/config/template`, `_kiro/codeIntelligence*`,
`_kiro/knowledge`, `_kiro/memory/{list,get,create,update,delete,getSyncStatus,sync}`, `_kiro/permissions/{list,explain}`,
`_kiro/policy/*`, `_kiro/diagram/render`, `_kiro/sandbox/applyConfig`, `_kiro/spec/*`, `_kiro/powers/{list,refresh}`,
`_kiro/checkpoint/*`, `_kiro/workflow/{pause,delete,resumeAll,listWatchHandlers}`. Carried BROKEN-on-KAS: `/spawn`, `/kill`,
`/msg` send v2-only methods (cyril-a8se). `_kiro/modelFallback/{get,set}`: removed from the TUI at 3.2.1 (tui lane).

## Matrix 4 — Agent -> client

### 4a. `sessionUpdate` variants

| variant | KAS 0.66.176 | cyril | consequence | issue | class |
|---|---|---|---|---|---|
| **`compaction_update`** (NEW) | emitted only to a client that advertised the capability (kas-core) | NOT-REQUESTED; an unrequested arrival would fail deserialization of the frame | safe as long as cyril does not advertise it | NEW P3 | FOLLOW-UP P3 |
| `tool_call` for a skill load | now preceded by a permission request: `disclose_context`, `consent.capability:"skill"` (cyril-on-kas S4, LIVE under real cyril) | HANDLED (approval overlay) | one extra approval per skill use; the preview is blank for these calls | cyril-smy8 | FOLLOW-UP P3 (raise) |
| `tool_call` title `Memory` | Matrix 10 M16 | HANDLED generically | M16 | cyril-0na7 | FOLLOW-UP P3 |
| `agent_message_chunk` from a sub-agent | still on the parent session, glued to the parent reply; no "Subagent Response" orphan in this run (cyril-on-kas S6) | HANDLED without `agentSubtaskId` | child text reads as the main agent's | cyril-lpdk, cyril-ebqu | FOLLOW-UP P2 (standing) |
| `config_option_update` | +`sessionToolsMessaging`, `sessionToolsAwareness`, `sessionToolsLocal` (`kas-live-sweep-3.12.0.jsonl#25"sessionToolsAwareness"`) | HANDLED generically, not settable | none | — | OK |
| the rest | = 3.1.0 | = | = | — | carried |

### 4b. `session_info_update` kinds — 30; cyril handles 9

HANDLED (`crates/cyril-core/src/protocol/convert/kas.rs:625-627` dispatch): `display_error` (`:628`, MCP connection errors
only), `hook_update` (`:668`), `turn_completion` (`:687`), `turn_start` (`:694`), `turn_end` (`:695`), `context_usage`
(`:698`), `steering_queued` (`:761`), `steering_injected` (`:769`), `steering_cleared` (`:800`). Everything else falls to
`_ => None` (`:822`), unlogged (cyril-58uv).

| kind | KAS 0.66.176 | TUI 3.12.0 | cyril | consequence | issue | class |
|---|---|---|---|---|---|---|
| **`session_index_update`** (NEW) | 2 literals; session-index maintenance | 0 | DROPPED | none | — | OK |
| `session_usage` | still emitted after every turn (`kas-memory-device-import-3.12.0.jsonl#54"session_usage"`); excludes extraction (M14) | footer + `/usage` | DROPPED | session total restarts at 0 after `/load` (cyril-on-kas S8: unchanged) | cyril-t2w5 | FOLLOW-UP P2 (standing) |
| `model_fallback` / `model_routed` | = | fallback rendered | DROPPED | model can change with no UI trace | cyril-aoby, cyril-ojum | FOLLOW-UP P2 (standing) |
| `focus_update` | now also means "extraction pending" (M25) | 0 | DROPPED | M25 | cyril-otpi | note |
| `pending_interaction` / `interaction_resolved` | carry the new ask identity (`askId`) | yes | DROPPED | an approval answered elsewhere stays open in cyril | cyril-99ds | FOLLOW-UP P3 |
| `recap` | pushed when `sessionRecap` is on | yes | DROPPED | none until sent | cyril-5anx | FOLLOW-UP P3 |
| `summarization_*`, `summary_message`, `user_message_id_assigned`, `queued`, `steering_inclusion`, `checkpoint_restore_availability`, `repositories_update`, `turn_timing`, `suggested_prompts`, `network_configuration` | = 3.1.0 | = | DROPPED | = 3.1.0 (auto-compaction invisible is the user-facing one) | cyril-58uv | carried |

### 4c. `_kiro/*` notifications — new / changed

| notification | KAS 0.66.176 | TUI | cyril | consequence | issue | class |
|---|---|---|---|---|---|---|
| `_kiro/memory/changed`, `_kiro/memory/syncStatus` | Matrix 10 M15, M22 | **now consumed** | DROPPED (`kiro.rs:1305`) | M15 | cyril-0na7 | FOLLOW-UP P2 |
| `_kiro/configuration/state` | only with `configurationState` | **now consumed** | NOT-REQUESTED | M23 | cyril-iq2c | FOLLOW-UP P3 |
| `_kiro/sandbox/status` | every session (`kas-live-sweep-3.12.0.jsonl#21"_kiro/sandbox/status"`) | yes | DROPPED | none | cyril-6vo6 | OK |
| `_kiro/governance/state` +`gateway` | every session | yes | DROPPED | org flags invisible | cyril-0o7e | FOLLOW-UP P2 (standing) |
| `_kiro/codeReview/changed`, `_kiro/inAppNotifications/changed`, `_kiro/environment/changed`, `_kiro/events/status` (NEW) | gated by their capabilities | first two yes | DROPPED / not requested | none | — | OK |
| `_kiro/job/update`, `_kiro/session/notify` | TUI newly consumes both | yes | `notify` HANDLED for parent/step; `peer` dropped (`notify.rs:73-79`); `job/update` DROPPED | none while off | cyril-fb1m, cyril-7p7n | OK |
| `_kiro/workflow/*` | kas-workflow D1-D20: `workflowPlanRejection`, busy-parent notice, `warnings` | yes | 9 events HANDLED (`crates/cyril-core/src/protocol/convert/kas/workflow.rs:527-535`); new fields DROPPED | kas-workflow lane's proposals | cyril-4u4a, cyril-bgvj | FOLLOW-UP P2 |
| `_kiro/mcp/status`, `governance_disabled`, `powers/items_changed`, `error/rate_limit`, `system/notify`, hooks control | = | = | HANDLED (`convert/kas/mcp.rs:119`, `convert/kas/powers.rs:48`) | — | — | carried |
| `_kiro/tools/didChange`, `sessions/changed`, `steering/documents_changed`, `progressive_context/items_changed`, `policy/{changed,error}`, `customAgent/*`, `mcp/oauthCompleted`, spec, safety, knowledge indexing | = | = | DROPPED | = 3.1.0 | as 3.1.0 | carried |

## Matrix 5 — Host callbacks

Served kinds (`crates/cyril-core/src/protocol/kas/callbacks.rs:363-382`, census `:595-615`): `_kiro/auth/getAccessToken`
(`kas/auth.rs:37`), `_kiro/openExternalUrl`, `_kiro/mcp/elicitation`, `fs/*` x2, `_kiro/fs/*` x5 (`kas/kiro_fs.rs:85-89`),
`terminal/*` x5, `_kiro/terminal/shell_type` (`kas/terminal_io.rs:612`), `_kiro/hooks/{list,executeHook,sessionStart}` +
`cancel`/`didChange`. An extension request cyril does not know is answered JSON `null`
(`crates/cyril-core/src/protocol/domain_mediator/host.rs:56-71`, `:247-250`), not -32601 — kas-core's "method_not_found"
for this case is wrong (that path is the hooks-list-without-registry case).

| callback | KAS 0.66.176 | TUI | cyril | consequence | issue | class |
|---|---|---|---|---|---|---|
| `session/request_permission` request `_meta.kiro` +`askId`, `askKind`, `requester`, `consent.scopes` (`kas-live-sweep-3.12.0.jsonl#71"askKind"`) | new ask identity + offered scopes | renders scopes | HANDLED for the old keys; new keys DROPPED | cyril computes scope choices itself (`always_allow.rs`); `consent.scopes` is the engine's own list of what may be granted | cyril-7c0s, cyril-0ax4 | FOLLOW-UP P3 (NEW note) |
| permission response `consentOutcome` (`kas-live-sweep-3.12.0.jsonl#77"consentOutcome"`) | outcome record on the wire | — | DROPPED | none (Always-allow still persists, cyril-on-kas S5) | cyril-7c0s | OK |
| `_kiro/auth/getAccessToken` | unchanged; helper byte-identical (host: standing P1 check PASSES) | = | HANDLED | — | cyril-zbu7 (closed) | OK |
| hooks: new file triggers `PermissionRequest`, `SubagentStop`; `updatedInput` in hook output; `session_type` matcher (kas-core) | KAS-side v2 runtime | TUI sends `hooks.v2` | host mode maps five triggers only (`crates/cyril-core/src/protocol/kas/hooks.rs:638-647`): UserPromptSubmit, Stop, PreToolUse, PostToolUse, SessionStart | a user's `PermissionRequest` / `SubagentStop` hook never fires under cyril's default host mode; `updatedInput` is ignored | cyril-zmji, cyril-497j | FOLLOW-UP P3 (NEW note) |
| `_kiro/mcp/elicitation` (+ new literals `_kiro/mcp/elicitation/{pending,respond}`, direction not established) | unconditional | interactive | visible decline | MCP tools that elicit are declined | cyril-0yme | FOLLOW-UP P3 |
| `_kiro/compaction/select`, `_kiro/toolbox/address`, `_kiro/userInput/respond`, `_kiro/permission/respond` (new literals; direction not established by this lane — lead V5) | capability-gated | — | would be answered `null` if ever requested (`host.rs:68`, `:248`) | none while the capabilities are not advertised | — | OK |
| `terminal/*`, `fs/*`, `_kiro/fs/*`, `shell_type`, `openExternalUrl`, `_kiro/userInput`, `_kiro/secret/*`, `_kiro/terminal/write` | = 3.1.0 | = | = | = 3.1.0 | as 3.1.0 | carried |

## Matrix 6 — configOptions / modes / models / effort / session tools

LIVE `session/new` configOptions at 0.66.176: `mode`, `model`, `memoryReflection`, `autopilot`, `sessionToolsMessaging`,
`sessionToolsAwareness`, `sessionToolsLocal`, `contentCollection` (`kas-live-sweep-3.12.0.jsonl#25"sessionToolsAwareness"`);
after a model switch `effortLevel` and `thinking` appear in the reply
(`kas-mem-extract-nondefault-3.12.0.jsonl#33"effortLevel"`). Real cyril: 23 model options, pickers PASS (cyril-on-kas S1b, S3).

| option | KAS 0.66.176 | TUI | cyril (`kas_config.rs:20-49`: Model, Mode, Effort) | consequence | issue | class |
|---|---|---|---|---|---|---|
| `model`, `effortLevel`, `mode`, `thinking` | = ; effort/thinking echoed once a model is set | = | HANDLED (`/model`, `/effort`, `/mode`, `/thinking`) | — | cyril-vh69 (closed) | OK |
| `memoryReflection` | Matrix 10 M12 | `/memories` | not settable | M12 | cyril-0na7 | FOLLOW-UP P2 |
| `autopilot` | on | forced on after `session/new` | not settable | same default as Kiro | — | FOLLOW-UP P4 |
| `sessionToolsMessaging` / `Awareness` / `Local` (NEW) | off | settings | not settable | none while off | cyril-fb1m | OK |
| `contentCollection` | disabled | governance | not settable | none | — | OK |
| approve-for-me | `KIRO_TRUST_CLASSIFIER_MODE=enforce` on the child (Matrix 11) | `/permissions policies` | NOT-SENT | classifier off | cyril-zfoo | FOLLOW-UP P3 |
| default agent / default model | relay-applied (Matrix 11) | relay | BYPASSED | KAS defaults | NEW P3 | FOLLOW-UP P3 |
| `workflowLaunch`, `outputStyle`, sandbox triple | = 3.1.0 | = | NOT-SENT | = 3.1.0 | cyril-asrc, cyril-j66p, cyril-6vo6 | carried |

## Matrix 7 — Slash commands

The 3.12.0 command set was taken from the tui lane (registered definitions + effect table); this lane did not re-count the
literals. cyril builtins (`crates/cyril-core/src/commands/mod.rs:511-571`): `mcp` (`:516`), `hooks` in kas mode (`:520`),
`model effort mode` (`:532-534`), `workflow review` (`:539-540`), `answer` (`:544`), `help clear quit new load steer voice
theme usage powers memory thinking sessions spawn kill msg` (`:556-571`), plus every advertised skill / prompt / custom agent
as prompt text.

| TUI command | class / route | cyril | consequence | issue | class |
|---|---|---|---|---|---|
| **`/memories`** (list, detail, delete, sort/search, config: mode + reflection, import, export, cloud sync) | KAS: `_kiro/memory/*`, `_kiro/configuration/{getState,set}`, `set_config_option memoryReflection` | cyril `/memory` = cyril-memory (different store) | Matrix 10 | cyril-0na7 | FOLLOW-UP P2/P3 |
| **`/recap`** (NEW) | KAS `_kiro/session/recap` | missing | no recap | cyril-5anx | FOLLOW-UP P3 |
| **`/bg`** (NEW) | KAS `_kiro/job/moveToBackground` | missing | n/a (cyril hosts terminals) | cyril-7p7n | FOLLOW-UP P3 |
| **`/review`, `/diff`** (NEW in the TUI) | KAS `_kiro/codeReview/*` | cyril `/review` exists with a different engine (workflow pipeline) | same name, different feature | cyril-j4mt | FOLLOW-UP P3 |
| **`/diagram`**, **`/kmux`** (NEW) | KAS diagram IR / TUI-local multiplexer (host rollout `kmux` 100%) | missing | none | cyril-68ny | FOLLOW-UP P4 |
| `/mcp list` (NEW subcommand), `/sandbox` File mode (NEW) | TUI-local on `_kiro/mcp/status` / `sandbox.json` | `/mcp` panel HANDLED; sandbox missing | — | cyril-6vo6 | OK / FOLLOW-UP P3 |
| `/model fallback` | now `_kiro/configuration/set` on `modelFallback/<id>` krns (was `_kiro/modelFallback/*`, removed 3.2.1) | missing | no fallback chain control | cyril-aoby | FOLLOW-UP P3 |
| `/goal` | KAS goal tooling; setting unconditional since 3.4.0 | missing | — | cyril-wu87 | FOLLOW-UP P3 |
| `/permissions` (+ presets) | `_kiro/permissions/list`, presets | missing | no view of persisted grants | cyril-r5pl | FOLLOW-UP P3 |
| `/model`, `/effort`, `/agent`+`/plan` (cyril `/mode`), `/usage`, `/mcp`, `/hooks`, `/powers`, `/voice`, `/load`, `/help`, `/quit`, `/clear`, `/workflow*`, skills/prompts/custom agents | = 3.1.0 | HANDLED | — | — | carried |
| `/context`, `/compact`, `/tools`, `/knowledge`, `/code`, `/rewind`, `/chat`, `/sessions`, `/settings`, `/spec`, `/tangent`, `/prompts` | = 3.1.0 | missing | = 3.1.0 | cyril-1aq0 | carried (P2 for `/context`, `/compact`) |
| cyril-only: `/new`, `/steer`, `/memory`, `/answer`, `/thinking`; `/spawn`, `/kill`, `/msg`, `/sessions` (v2 methods, error on KAS) | — | builtins | last four broken on KAS | cyril-a8se | FOLLOW-UP P3 |

## Matrix 8 — v2 features lost on KAS

Unchanged from 3.1.0 Matrix 8 (the V2 engine still ships; removal announced for January). Lost for a KAS user: `/context`,
`/compact`, `/tools` via `kiro.dev/commands/*` (cyril-1aq0); crew model `/spawn /kill /msg /sessions` (cyril-a8se);
`kiro.dev/compaction/status` (auto-compaction now invisible, cyril-58uv); `kiro.dev/metadata` metering shape. Host lane
additions: `kiro-cli serve` removed (3.6.0); `cli_v2.enabled` setting; the relay upgrades V2 agent configs (3.6.0), which
cyril's direct spawn bypasses (Matrix 11).

## Matrix 9 — Session lifecycle

| step | KAS 0.66.176 | TUI | cyril | consequence | issue | class |
|---|---|---|---|---|---|---|
| `session/new` request | `_meta.kiro {settings, ...}` | settings minus memory keys on the KAS-owned path | `{cwd, mcpServers, _meta.kiro.settings}` (`session.rs:61-77`) | Matrix 1b | cyril-53qx | OK |
| `session/new` result | `configOptions` (8) + `modes` + `_meta {memoryConfig, ...}` + `_meta.kiro {presetStores, sessionTools, sessionRelationships, workflows}` (NEW, `kas-live-sweep-3.12.0.jsonl#25"sessionRelationships"`); `welcomeMessage` removed | read | `configOptions`, `modes`, `models` HANDLED (`session.rs:103-123`); every `_meta` key DROPPED | memory state, preset stores, relationships invisible | cyril-0na7, cyril-l4e7, cyril-cxwb | FOLLOW-UP P2 |
| `session/load` | replay unchanged; real cyril `/load` PASS (cyril-on-kas S8) | — | `load_session_request` sends no `_meta` (`session.rs:82`) | credits restart at 0; replay unmarked | cyril-t2w5, cyril-99ds | FOLLOW-UP P2 (standing) |
| recap | `_kiro/session/recap` on demand; `recap` kind at turn end when enabled | `/recap` | NO-ROUTE / DROPPED | — | cyril-5anx | FOLLOW-UP P3 |
| list / delete / rename / fork / close | `sessionCapabilities {list, close, delete, fork}`; `_kiro/session/{list,delete,rename}`; new `session_index_update`, `_kiro/session/recordRelationship` | session browser | NO-ROUTE (`/load <id>` only) | no session browser; sessions never closed | cyril-wigv, cyril-p9g4, cyril-nn85 | FOLLOW-UP P3 |
| idle after a turn | with memory on, `in_progress` persists until extraction ends (M25) | — | DROPPED | M25 | cyril-otpi | note |
| sub-agents / workflow steps | unchanged shapes; inherit memory config (M24) | — | cyril-on-kas S6 unchanged | — | cyril-lpdk, cyril-ebqu | FOLLOW-UP P2 (standing) |
| spawn, auth, turn terminals, cancel, auto-wake, shutdown | = 3.1.0 (host: `get-kas-token` byte-identical) | = | = | = 3.1.0 | cyril-qdcs, cyril-oswq, cyril-0b8t | carried |

## Ranked gaps

Entry point named first (trap 29); P1 = live-proven regression or billed/unsolicited work on the default path, P2 = dropped
field or missing route on the default engine, P3 = opt-in surface, P4 = cosmetic.

| rank | gap | cyril entry point | evidence | P | issue |
|---|---|---|---|---|---|
| 1 | `/review cancel` wake makes the main agent redo the review (billed) | `/review` then cancel | standing, not re-run this audit | P1 | cyril-oswq |
| 2 | KAS memory runs under cyril with no indication when the user's Kiro device choice is on: result `_meta.memoryConfig` dropped, `_kiro/memory/changed` dropped, hidden extraction on the session model | plain `cyril` start + any 10-message conversation, for a user who enabled memory in Kiro's `/memories` | LIVE M2, M13, M15 (probe client with cyril's settings shape; not yet run through the cyril binary with a device choice — lead V3) | P2 (not P1: the user turned the feature on in Kiro; cyril's fault is silence, not the spend) | cyril-0na7 (re-scope), cyril-s21o |
| 3 | no per-session veto/set for KAS memory; `memoryReflection` not settable | config / `/memory` | LIVE M4, M6, M12 | P2 | cyril-0na7 |
| 4 | cyril-memory chip reads as "memory status" while KAS memory is separate; lessons block may be re-filed by extraction | `[memory] enabled = true` + Kiro memory on | C2 cyril; C4 STATIC INFERENCE | P2 (C2) / P3 until proven (C4) | cyril-s21o |
| 5 | settings marshal drift: `thinking` and `subagentOrchestration` are unknown keys; `goal` tied to workflows | every start | LIVE cyril-on-kas S1b | P2 | cyril-53qx |
| 6 | `session_usage` dropped; credits restart on `/load`; `model_fallback` dropped; sub-agent text glued to parent; auto-compaction invisible; `/context` + `/compact` missing | default turns | standing; cyril-on-kas S6, S8 unchanged | P2 | cyril-t2w5, cyril-aoby, cyril-lpdk, cyril-58uv, cyril-1aq0 |
| 7 | `--workspace-trust` never passed: every folder trusted | plain start in an untrusted repo | STATIC kas-core/host | P2 | cyril-mq15 |
| 8 | relay behaviours bypassed: default agent/model, `NODE_EXTRA_CA_CERTS`, cloud config | plain start | STATIC host/tui | P3 (P2 for a TLS-inspecting network) | NEW, cyril-be7e, cyril-0b8t |
| 9 | skill load now needs an approval whose preview is blank | any skill command | LIVE cyril-on-kas S4 | P3 | cyril-smy8 |
| 10 | new permission meta (`askId`, `askKind`, `requester`, `consent.scopes`) dropped; presets have no route | any approval | LIVE live leg 1 | P3 | cyril-7c0s |
| 11 | new hook triggers `PermissionRequest`, `SubagentStop`, `updatedInput` not served in host mode | user hook files | STATIC kas-core; cyril `hooks.rs:638-647` | P3 | cyril-zmji |
| 12 | browse/delete/export KAS memories; context `memory` bucket | `/memory` | LIVE M18-M21 | P3 | cyril-0na7, cyril-l4e7 |
| 13 | `/recap`, `/bg`, MCP OAuth client secret / IdP sign-in, gateway keys, MCP apps, `KIRO_MCP_IDLE_LIMIT_MS` | opt-in | STATIC | P3/P4 | cyril-5anx, cyril-7p7n, cyril-1nto, NEW |

Nothing in this inventory BLOCKS the default path at 0.66.176: the two live lanes found no failed turn, no -32601 and no
stuck state under cyril's own traffic.

## Proposed issues and notes

Nothing filed or edited by this lane. `.rivets/issues.jsonl` was grepped by method and field name (468 issues).

**Memory re-scope (the four named issues)**

- **cyril-0na7 (P2, keep, becomes the implementation issue).** Replace the description's premise ("TUI sends
  `memory:{mode,reflection}` when rollout `memory_controls` is on"): at 3.12.0 the rollout gate is gone, the choice is a
  per-identity device setting, and Kiro's TUI sets it through `_kiro/configuration/set` and no longer sends the settings
  keys. New scope, three slices in order: (a) visibility — read `_meta.memoryConfig` on new + load, label it apart from
  cyril-memory, surface `_kiro/memory/changed`; (b) control — `settings.memory {mode, reflection}` on `session/new` with
  read-back, `memoryReflection` in `KasConfigId`; (c) browse — `_kiro/memory/{list,get,delete}` (+`export`). Acceptance
  evidence is Matrix 10 M1-M9, M11, M12, M15, M19, M20. State the ordering rule M7 in the issue.
- **cyril-q8gq (P3 -> close as superseded, or narrow).** Its target (a `memory.enabled -> userMemoryOptIn` BOOL_MAP row) no
  longer exists in the TUI, and `userMemoryOptIn` is no longer "the only lever": `settings.memory` outranks it (M7) and is
  the precise per-session control (M4). Move the one still-true sentence (opt-out alone forces disabled, M6) into
  cyril-0na7 and leave the rest of the BOOL_MAP drift to cyril-53qx.
- **cyril-l4e7 (P3, keep, shrink).** Item 2 (`memoryConfig` on `session/new`) moves to cyril-0na7(a). Keep item 1 — the
  `memory {tokens, percent}` bucket, still dropped by `parse_breakdown` (`kas.rs:1038-1046`), LIVE present at 0.66.176 — and
  items 3-4.
- **cyril-s21o (P4 -> P3, retitle).** "dark behind AB_MEMORY_EXTERNAL" is false now: no flag, no
  `KIRO_FEATURE_MEMORY_*_ENABLED` veto (removed 0.66.144), store is `memories.db` not `memories.jsonl`. New title along the
  lines of "KAS native memory is live: hidden extraction cost + cyril-memory positioning". Record the LIVE facts: trigger
  10 new messages, 45 s idle debounce, runs on the session model (no model choice), no `turn_completion`/`session_usage`,
  `Memory` tool writes without approval. Keep the open questions: C4 re-filing of `<CYRIL_LESSONS>` (lead V2) and credit
  attribution (lead V1). It stays the positioning/tracking issue; implementation lives in cyril-0na7.

**NEW**

- NEW P2 — "Distinguish Kiro memory from Cyril memory in the UI": the toolbar chip (`toolbar.rs:178-183`) and `/memory
  status` name only cyril-memory. Can be folded into cyril-0na7(a) if one PR does both.
- NEW P3 — "Apply the user's Kiro default agent and default model after `session/new`" (relay parity since 3.5.0; cyril's
  direct spawn bypasses it). Related cyril-v2ol.
- NEW P3 — "Never advertise the compaction-updates capability before modelling `compaction_update`" (guard note; the ACP
  crate would reject the frame). Could live as a note on cyril-58uv instead.
- NEW P4 — "Document `KIRO_MCP_IDLE_LIMIT_MS` (stdio MCP servers stop after 30 min idle) and the other inherited KAS env
  vars" — README/env reference only.
- NEW P4 — "MCP apps / `_kiro/mcp/{callTool,cancelCallTool}` and capability `mcpApps`" — watch item.

**Notes on existing issues**

- note-on cyril-53qx: LIVE under the cyril binary at 0.66.176 — unknown-key log for `setting/thinking` and
  `setting/subagentOrchestration`; `goal` is unconditional in the TUI since 3.4.0 while cyril mirrors `chat.enableWorkflows`
  (`settings.rs:143-145`); AgentSettings 61 -> 74.
- note-on cyril-mq15: the engine half exists since 3.9.0 — node argv `--workspace-trust=trusted|untrusted`; cyril's argv
  (`discovery.rs:363-369`) omits it.
- note-on cyril-be7e: add `NODE_EXTRA_CA_CERTS` (TUI sets it on Linux since 3.10.3), `KIRO_OWNED_KAS_DISPOSE_GRACE_MS`,
  `KIRO_COMPOSITE_LAUNCHER_PARENT`; cyril inherits env and sets none (`spawn_environment.rs:19-43`).
- note-on cyril-iq2c: `configurationState` is now sent by the TUI and is the read path for memory mode and model fallback
  chains; shape examples at `kas-mem-place-3.12.0.jsonl#24"krn:::setting/memoryMode"`.
- note-on cyril-aoby: `_kiro/modelFallback/*` left the TUI at 3.2.1; fallback is `_kiro/configuration/set` on
  `modelFallback/<id>` krns.
- note-on cyril-smy8: raise — at 0.66.176 every skill load asks (`disclose_context`, `consent.capability:"skill"`), so the
  blank preview is now on the default skill path (cyril-on-kas S4).
- note-on cyril-7c0s: request meta gains `askId`, `askKind`, `requester`, `consent.scopes`; response-side `consentOutcome`;
  preset stores (`_kiro/permissions/presets/*`, `session/new` `_meta.kiro.presetStores`); user-scope grants land in
  `~/.kiro/settings/permissions.yaml`.
- note-on cyril-zmji / cyril-497j: new hook triggers `PermissionRequest`, `SubagentStop`, `updatedInput`, `session_type`
  matcher; host mode maps five triggers (`hooks.rs:638-647`).
- note-on cyril-5anx: `_kiro/session/recap` returns `{text}` on demand (a hidden model call); TUI `/recap`.
- note-on cyril-7p7n: `background_execution` is 100% in the host rollout since 3.9.0; `_kiro/job/moveToBackground`, TUI
  `/bg`; without the setting `_kiro/job/output` answers "Background jobs are not enabled for this session".
- note-on cyril-j4mt: Kiro now has its own `/review` + `/diff` on `_kiro/codeReview/*`; name collision with cyril `/review`.
- note-on cyril-otpi / cyril-0o7e: `focus_update status:"in_progress"` with `turnActive:false` now also covers the memory
  extraction window (M25); `_kiro/governance/state` gains `gateway`.
- note-on cyril-t2w5: `session_usage` excludes memory extraction (M14), so adopting it does not close the extraction
  attribution gap.
- note-on cyril-4u4a: step sessions inherit the parent's memory config (M24); kas-workflow's own proposals stand.
- note-on cyril-tikf: `extensionMethods` 39 -> 52; new capability booleans `autoMoveToBackground`, `codeReview`,
  `codeReviewDecisions`.
- note-on cyril-1nto / cyril-0yme: `_kiro/mcp/oauth/{setClientSecret,clearClientSecret}`,
  `_kiro/mcp/identityProvider/{signIn,signOut}`, `_kiro/mcp/elicitation/{pending,respond}` literals.
- note-on cyril-w55l: not re-tested this audit; the 3.1.0 "propose close" stands unchanged.
- Corrections to sibling lanes (for the fold): kas-core cites `convert/kiro.rs:542` for the unknown-notification drop — the
  arm is `:1305`; kas-core says an unknown agent->client request gets `method_not_found` — cyril answers `null`
  (`host.rs:68`, `:248`); the tui lane says cyril reads `KIRO_ENABLED_FEATURES` at `kas/settings.rs:102` — that line is a
  comment; kas-core's STATIC "protocolVersion echoed before 0.66.168" is contradicted by live leg 0 (`1` on every carve).

## Leads for the live lane

- **V1 (credits of extraction).** Isolate the account ledger: run the extraction probe with no other lane billing, read
  `_kiro/account/getUsage` immediately before the idle window and after `memory.extraction.complete`. Question: are the two
  auxiliary calls billed, and to whom. Today's 1868.31 -> 1868.42 is confounded.
- **V2 (re-filing cyril's lessons).** Real cyril binary, `[memory] enabled = true`, one taught lesson, Kiro device choice
  `read_write` + reflection, 10+ messages, wait > 45 s; then `_kiro/memory/list` (or read `memories.db`) for a record whose
  text comes from the `<CYRIL_LESSONS>` block. Control: same run with cyril-memory disabled.
- **V3 (cyril under a device choice).** cyril-on-kas S7 ran in a fresh HOME (default disabled). Re-run S7 with cli.json
  `memory.mode:"read_write"` + `memory.reflection:true` in the probe HOME: expect a "Memory" tool row with no approval and
  no cyril indication; confirm nothing breaks (orphan updates, focus state).
- **V4 (`session/load` read-back).** Does `session/load` return `_meta.memoryConfig`, and does a session recorded with
  memory on keep its mode when the device choice has since been turned off (`memoryConfigSource`)?
- **V5 (direction of new literals).** `_kiro/compaction/select`, `_kiro/toolbox/address`, `_kiro/userInput/respond`,
  `_kiro/permission/respond`, `_kiro/mcp/elicitation/{pending,respond}`: which side sends each, under which capability.
- **V6 (`--workspace-trust=untrusted`).** Spawn with the flag in a folder holding `.kiro/hooks` + an agent + an MCP server;
  record which are skipped and what the client is told.
- **V7 (index refresh).** A memory created mid-session was not recalled in that session (M17). Is the index re-read on
  `session/load` or only on `session/new`?

## Method notes

- Scripts (new, this lane): `experiments/conductor-spike/static-v3cov-{ctx,methods,kinds,issues}-3.12.0.py`, run with
  `python3 -I`; outputs `tmp/methods.json`, `tmp/kinds.json`. The issues script was superseded by an inline grep of
  `.rivets/issues.jsonl` (same regex approach). `tmp/memsum.py` summarises a memory capture by row index.
- Live rows are the live lane's captures; this lane only read them. They are symlinked into this directory
  (`kas-mem-*-3.12.0.jsonl`, `kas-live-sweep-3.12.0.jsonl`, `kas-init-3.12.0-callback.jsonl`) because
  `check-citations.py` resolves a capture against the FINDINGS directory, its parent and `experiments/conductor-spike/`,
  not a sibling lane directory. The live lane had not written up its memory legs when this file was written; its own
  write-up is authoritative where the two differ.
- KAS log lines quoted in Matrix 10 (`memory.policy.resolved`, `memory.extraction.*`, `q.converse.dispatch`,
  `configuration.import`) come from `kiro.log` inside the live lane's probe HOMEs under `../live/tmp/`.
- cyril anchors re-opened at HEAD f9b31531 by this lane: `engine.rs:121-163`; `kas/settings.rs:57-71, 76-96, 102, 143-202`;
  `kas/discovery.rs:363-369, 446-450`; `types/spawn_environment.rs:19-43`; `convert/kiro.rs:1305`;
  `convert/kas.rs:625-822, 1038-1046`; `domain_mediator/commands/session.rs:61-123` and the method starts;
  `types/kas_config.rs:20-49`; `kas/callbacks.rs:363-382, 595-615`; `domain_mediator/host.rs:56-71, 247-250`;
  `kas/hooks.rs:638-647`; `convert/kas/notify.rs:73-79`; `fingerprint.rs:28-34`; `commands/mod.rs:511-571`;
  `commands/builtin.rs:210`; `cyril-memory/src/lesson.rs:11-15`, `config.rs:28-35`; `types/source_turn.rs:11-41`;
  `crates/cyril/src/app.rs:580-612`; `cyril-ui/src/widgets/toolbar.rs:178-183`. Anchors named only in "carried" rows were
  not re-opened; they are valid because `crates/` is byte-identical to the 3.1.0 inventory's HEAD.
- Not done: a literal re-count of the TUI 3.12.0 slash-command set (tui lane's census used); the covenant doc was not
  re-read this cycle; directions of six new literals (lead V5).
- Trap notes: 17 (HEAD recorded), 24/25 (static rows tagged STATIC; C4 marked as inference), 26 (citations in checkable
  form), 29 (entry point named before each rating; memory rated P2, not P1, because it needs the user's Kiro choice).
