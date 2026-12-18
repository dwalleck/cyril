# LIVE lane — kiro-cli 3.1.0 → 3.12.0 wire audit (KAS 0.66.91 → 0.66.176)

> Read the **FINAL — structured report** section at the end first (Summary, Memory recipe, Deltas, NOT-RUN, Method notes); the progress log between here and there is the per-leg evidence.

Started 2026-12-18 01:25 UTC. Lane dir: `experiments/conductor-spike/audit-3.12.0/live/`. v3/KAS ONLY (no v2 legs).
All legs strictly serial; direct KAS carve spawns (`<node> --experimental-wasm-modules <acp-server.js> --transport=stdio --auth=acp-callback`),
fresh temp `HOME` per spawn under `live/tmp/`, real `XDG_DATA_HOME`, `KIRO_LOG_LEVEL=debug`.

Engines
- OLD = `~/.local/share/kiro-research/kas-carves/3.1.0/node_modules/@kiro/agent/dist/server/acp-server.js` (0.66.91)
- NEW = `~/.local/share/kiro-research/kas-carves/3.12.0/node_modules/@kiro/agent/dist/server/acp-server.js` (0.66.176)
- node = `~/.local/share/kiro-research/binaries/3.1.0/node` = v22.23.4, sha256 `94efd062ed066c1a…` = `binaries/3.12.0/elf/elf-4-94efd062.bin` (same bytes); both package.json `engines.node >=22.13.0`.

## Progress log (appended per leg; the structured sections are written at the end)

### Auth (01:25Z)
- Token row present; stored access token had expired at 01:23:28Z (store mtime 00:23:31Z = someone renewed one hour earlier).
- ONE renewer for this lane: `kiro-cli chat _ get-kas-token --force-refresh` (installed 3.12.0, real environment), wrapped by `live/renew.py`
  (flock, runs only when < 600 s left, prints no token). Every run is logged in `live/auth-log.txt`.
- 01:25:37Z first run: rc=0, 0.6 s, envelope `{kind:"getKasToken", data:{accessToken, expiresAt, profileArn, provider}}`, token good for 3599 s. This was also the
  first launch of the installed 3.12.0 binary.

### METHOD INCIDENT (01:26Z) — `--help` leg ran UNISOLATED once
- My first `--help` invocation of both carves ran with the REAL `HOME` (no temp HOME, stdin=/dev/null). `--help` is not a help surface: both engines
  START the server (`kas.server.starting`), with `Auth: default token file` (no `--auth` given), and exit when stdin closes.
- Effect on the user's real `~/.kiro`: two new log dirs `~/.kiro/logs/20261218T012634837-23831` (0.66.91) and `…012635637-23846` (0.66.176),
  `~/.kiro/session-relationships/.lock` touched, `~/.kiro/enterprise-management` touched. `~/.kiro/logs` holds 10 dirs afterwards, so KAS's log pruning
  may have removed up to two older log dirs (trap 7). No session, no prompt, no auth call, no memory store was created. I did not clean these up
  (outside my write scope). Every later spawn is isolated.

### Leg 0 — `--help` + initialize-only per carve (DONE 01:28–01:30Z, zero turns)
- `--help` (isolated re-run, `help-{3.1.0,3.12.0}.{out,err}`): no help surface on either engine; stdout empty, the server starts and exits on stdin EOF.
  NEW stderr adds `acp.workspace_trust.resolved {"workspaceTrusted":true}`, `sandbox.remote.call_payload.intake {"enabled":false}` and
  `kas.server.stdin_closed {"budgetMs":4500}` (a 4.5 s drain budget on stdin close; OLD has none of the three).
- `probe-acp-init-3.12.0.py` AUTH=callback on 3.1.0, 3.2.0, 3.2.1, 3.4.0, 3.5.0, 3.6.0, 3.6.2, 3.7.1, 3.9.0, 3.10.0, 3.10.3, 3.12.0 (3.6.1 / 3.7.0 carves absent);
  AUTH=none on 3.12.0. Captures `kas-init-<ver>-callback.jsonl`, `kas-init-3.12.0-none.jsonl`; machine diff `init-diff.txt` (`diff-init.py`).
- Unchanged 3.1.0 → 3.12.0: `protocolVersion 1`, `authMethods [aws-builder-id, aws-iam-identity-center]`, no `agentInfo`, `agentCapabilities`
  {loadSession, promptCapabilities{image,embeddedContext}, mcpCapabilities{http,sse}, sessionCapabilities{list,close,delete,fork{_meta.kiro.messageId}}}
  (kas-init-3.12.0-callback.jsonl#3"sessionCapabilities"); one `_kiro/auth/getAccessToken` before the result with `--auth=acp-callback`
  (kas-init-3.12.0-callback.jsonl#2"_kiro/auth/getAccessToken"), none without `--auth` (kas-init-3.12.0-none.jsonl#2"authMethods");
  `_kiro/memory/syncStatus {state:"off"}` after the result on every carve (kas-init-3.12.0-callback.jsonl#5"_kiro/memory/syncStatus").
- **`extensionMethods` bisect (39 → 52 advertised):**
  | first carve | KAS | added to `agentCapabilities._meta.kiro` |
  |---|---|---|
  | 3.2.0 | 0.66.95 | `_kiro/memory/export`, `_kiro/memory/import`, `_kiro/memory/getImportPrompt`, `_kiro/session/delete`, `_kiro/session/rename` (kas-init-3.2.0-callback.jsonl#3"_kiro/memory/getImportPrompt") |
  | 3.2.1 | 0.66.102 | `_kiro/permissions/presets/{add,list,remove}`, `_kiro/job/cancel`, `_kiro/job/output` (kas-init-3.2.1-callback.jsonl#3"_kiro/permissions/presets/add") |
  | 3.4.0 | 0.66.111 | `_kiro/permissions/presets/stores`; flag `strictSessionLoad:true` (kas-init-3.4.0-callback.jsonl#3"strictSessionLoad") |
  | 3.5.0 | 0.66.119 | `_kiro/job/moveToBackground`, `_kiro/session/recordRelationship`; a 4th `_kiro/configuration/state` push at connect (kas-init-3.5.0-callback.jsonl#3"_kiro/session/recordRelationship") |
  | 3.6.0 | 0.66.127 | `_kiro/session/recap`; flag `autoMoveToBackground:true` (kas-init-3.6.0-callback.jsonl#3"autoMoveToBackground") |
  | 3.6.2 | 0.66.127-hotfix.1 | none |
  | 3.7.1 | 0.66.145 | `_kiro/gateway/setKey`, `_kiro/gateway/removeKey`; flags `codeReview:false`, `sharedModelPicker:true` (kas-init-3.7.1-callback.jsonl#3"sharedModelPicker") |
  | 3.9.0 | 0.66.153 | `_kiro/memory/previewImport` (kas-init-3.9.0-callback.jsonl#3"_kiro/memory/previewImport") |
  | 3.10.0 | 0.66.159 | none |
  | 3.10.3 | 0.66.168 | flags `codeReviewDecisions:true`, `sessionSandbox:true` (kas-init-3.10.3-callback.jsonl#3"sessionSandbox") |
  | 3.12.0 | 0.66.176 | `_kiro/codeReview/get`, `_kiro/codeReview/list`, `_kiro/events/unsubscribe` (kas-init-3.12.0-callback.jsonl#3"_kiro/events/unsubscribe") |
  Nothing was removed from `extensionMethods` or from the capability flags in any step.
- STATIC lead (bundle vocabulary set-diff 0.66.91 vs 0.66.176, `_kiro/[A-Za-z_/]+`): 40 NEW-only tokens, 0 OLD-only. NEW-only tokens that are NOT advertised
  in `extensionMethods`: `_kiro/compaction/select`, `_kiro/contentCollection/settings_changed`, `_kiro/codeReview/changed`, `_kiro/environment/{changed,
  create_sandbox,delete_sandbox,resume_sandbox,stop_sandbox,update_sandbox}`, `_kiro/events/status`, `_kiro/inAppNotifications/changed`,
  `_kiro/mcp/{callTool,cancelCallTool,elicitation/pending,elicitation/respond,identityProvider/signIn,identityProvider/signOut,oauth/setClientSecret,
  oauth/clearClientSecret}`, `_kiro/toolbox/address` (notifications, agent→client requests, or handshake-gated methods; error-shape census in leg 1).
- STATIC lead (env vocabulary set-diff): NEW-only `KIRO_CONFINED, KIRO_CREW, KIRO_EXPLORE, KIRO_MCP_IDLE_LIMIT_MS, KIRO_SESSION_AWARENESS_READS,
  KIRO_SNAPSHOT_STORE, KIRO_STR_REPLACE, KIRO_TEXT_WINDOW, KIRO_VSCODE, KIRO_FEATURE_{COMPACTION_1M_DEFAULT_PERCENT, IN_APP_NOTIFICATIONS_ENABLED,
  MCP_OAUTH_KIRO_CALLBACK_ENABLED, MODEL_PICKER_ENABLED, SANDBOX_ORG_SETTINGS_ENABLED, SANDBOX_UNIFIED_RULES_ENABLED, TURN_TIMESTAMPS}`, `ACP_WS_AUTH_TOKEN`,
  `TMPDIR`; OLD-only (removed) `KIRO_C2S_TOOL_TIMEOUT_MS, KIRO_FEATURE_{BACKGROUND_EXECUTION_ENABLED, CONSOLIDATE_DISCLOSURES_ENABLED,
  MEMORY_EXTERNAL_ENABLED, MEMORY_QUALITY_ENABLED, SESSION_TITLE_LLM_ENABLED}`; AB flags NEW-only `AB_MEMORY_IMPORT_FEATURE_{EXTERNAL,INTERNAL},
  AB_MEMORY_MIGRATION_{EXTERNAL,INTERNAL_V2}, AB_COMPACTION_1M_DEFAULT_PERCENT, AB_GATEWAY_ATTESTATION, AB_MCP_OAUTH_KIRO_CALLBACK, AB_TURN_TIMESTAMPS`,
  OLD-only `AB_MEMORY_EXTERNAL, AB_MEMORY_INTERNAL, AB_CONSOLIDATE_DISCLOSURES, AB_SYSTEM_PROMPT_MIGRATION, AB_UNIFIED_AGENT`
  (memory is no longer behind an AB/feature flag in 0.66.176 — the gate is `userOptIn !== false`, see the memory legs).

### Leg 1 — paired sweep OLD → NEW (DONE 01:29–01:31Z, 5 billed turns each)
- `probe-kas-live-3.12.0.py SCENARIO=sweep`: `kas-live-sweep-3.1.0.jsonl` (454 records, 57.6 s) then `kas-live-sweep-3.12.0.jsonl` (497 records, 56.2 s); kiro.log
  extracts `kas-live-sweep-<ver>-kirolog.txt`; side-by-side `sweep-cmp.txt` (`cmp-summary.py`), structural diff `sweep-new-fields-diff-sweep.txt`.
  All five turns ended identically on both (`end_turn` ×4; p3 after a bogus model = -32000 `InvalidModelError` on both). 0 × -32601 on anything cyril sends.
- **Unchanged:** session/new result key set `[_meta, configOptions, modes, sessionId]`; `session_info_update` kinds and their key sets (turn_start,
  turn_completion, session_usage, turn_end, context_usage, user_message_id_assigned, pending_interaction, interaction_resolved, display_error) —
  kas-live-sweep-3.12.0.jsonl#55"promptTurnSummaries", kas-live-sweep-3.12.0.jsonl#56"session_usage", kas-live-sweep-3.12.0.jsonl#58"boundarySource";
  permission option list `[accept allow_once, always-accept allow_always, reject reject_once, always-reject reject_always]`; host callbacks
  (`_kiro/auth/getAccessToken`, `_kiro/terminal/shell_type`, `terminal/*`, `fs/*`); `session/set_model` still -32603; `session/load` result.
- **NEW on the wire (cyril receives these without asking):**
  - `session/request_permission._meta.kiro` gains `askId` (`pr-<uuid>`), `askKind:"tool_call_approval"`, `requester{sessionId}` and
    `consent.scopes` (`["session","workspace","user"]` for shell, `["session","user"]` for an out-of-workspace write) —
    kas-live-sweep-3.12.0.jsonl#71"askKind"; OLD has none of them (kas-live-sweep-3.1.0.jsonl#68"consentRound").
  - `pending_interaction` / `interaction_resolved` carry a nested `_meta.kiro` copy (`askId, askKind, requester`) and `interaction_resolved` adds
    `consentOutcome{scope:"invocation", applied:false}` for a plain allow-once — kas-live-sweep-3.12.0.jsonl#77"consentOutcome".
  - notification `_kiro/sandbox/status {sessionId, status:"disabled"}` on session/new, on a shell turn and on session/load —
    kas-live-sweep-3.12.0.jsonl#21"_kiro/sandbox/status".
  - `_kiro/governance/state` gains `gateway{state:"disabled"}` — kas-live-sweep-3.12.0.jsonl#19"gateway".
  - session/new (and `session/list`, `_kiro/sessions/changed.upserted[]`) `_meta.kiro` gains `presetStores[{scope,file|workspaceRoot,read{ok,presets}}]`,
    `sessionTools{awareness,messaging,local:{enabled}}`, `sessionRelationships`, `workflows{enabled}` — kas-live-sweep-3.12.0.jsonl#25"presetStores";
    `_kiro/policy/changed` also carries `presetStores` (kas-live-sweep-3.12.0.jsonl#364"presetStores").
  - three new session configOptions `sessionToolsMessaging`, `sessionToolsAwareness`, `sessionToolsLocal` (select on/off, default off; set + readback
    works) — kas-live-sweep-3.12.0.jsonl#25"sessionToolsAwareness". configOptions on NEW = [mode, model, memoryReflection, autopilot,
    sessionToolsMessaging, sessionToolsAwareness, sessionToolsLocal, contentCollection].
  - `_kiro/configuration/state` is pushed 20× in the sweep (4× on OLD) — every set_config_option now republishes the view.
- **Removed:** `_meta.kiro.welcomeMessage` on mode options / `modes.availableModes[]` (33 occurrences OLD, 0 NEW —
  kas-live-sweep-3.1.0.jsonl#28"welcomeMessage"); `agent_thought_chunk` count fell 17 → 11 on the same prompts (model-side, not a shape change).
- **Method census (NEW vs OLD -32603 "no persistence classification"):**
  | method (frame sent) | NEW result | cite |
  |---|---|---|
  | `_kiro/memory/getImportPrompt {}` | `{prompt:"I'm moving my memories into Kiro…"}` (static text, no model call) | kas-live-sweep-3.12.0.jsonl#205"prompt" |
  | `_kiro/memory/export {}` | `{format:"jsonl", content:"", recordCount:0}` (works even with memory disabled) | kas-live-sweep-3.12.0.jsonl#207"recordCount" |
  | `_kiro/memory/previewImport {}` | -32603 `import requires content: the .jsonl text.` | kas-live-sweep-3.12.0.jsonl#209"import requires content" |
  | `_kiro/permissions/presets/{list,stores} {sessionId}` | -32602 `sessionId is not a param of these methods` | kas-live-sweep-3.12.0.jsonl#213"sessionId is not a param" |
  | `_kiro/codeReview/list {sessionId}` | -32000 `The Kiro service endpoint is not configured for this agent.` `{reason:"BFF_UNAVAILABLE"}` | kas-live-sweep-3.12.0.jsonl#215"BFF_UNAVAILABLE" |
  | `_kiro/codeReview/get {sessionId}` | -32602 `reviewId is not a review id.` | kas-live-sweep-3.12.0.jsonl#217"reviewId" |
  | `_kiro/events/unsubscribe {}` | -32602 `takes a sessionId and the id of a subscription` | kas-live-sweep-3.12.0.jsonl#219"subscription" |
  | `_kiro/mcp/callTool {}` (unadvertised) | -32602 `the client did not declare mcpApps` `{errorType:"McpAppCallRefusedError", gate:"mcp-apps"}` | kas-live-sweep-3.12.0.jsonl#229"mcpApps" |
  | `_kiro/mcp/cancelCallTool {}` (unadvertised) | `{}` | kas-live-sweep-3.12.0.jsonl#231"result" |
  | `_kiro/job/moveToBackground {sessionId, jobId}` | -32602 `takes a sessionId and a toolCallId` | kas-live-sweep-3.12.0.jsonl#235"toolCallId" |
  | `_kiro/job/output {sessionId, jobId}` | -32602 `Background jobs are not enabled for this session.` (OLD: no classification) | kas-live-sweep-3.12.0.jsonl#247"Background jobs are not enabled" |
  | `_kiro/session/recordRelationship {}` | -32602 `A parent-link request needs valid parentSessionId and childSessionId and action 'enable' or 'disable'.` | kas-live-sweep-3.12.0.jsonl#237"parentSessionId" |
  | `_kiro/session/recap {sessionId}` | `{text:"We're testing your capabilities…"}` — a model-written recap on demand (hidden model call; TUI-L6 CONFIRMED) | kas-live-sweep-3.12.0.jsonl#239"text" |
  | `_kiro/compaction/select`, `_kiro/toolbox/address`, `_kiro/events/status`, `_kiro/mcp/elicitation/{pending,respond}` `{}` | -32603 no persistence classification on NEW too → not client→agent methods (agent→client requests / notifications) | kas-live-sweep-3.12.0.jsonl#223"no persistence classification" |
  `_kiro/memory/sync` was NOT called (trap 32). `_kiro/configuration/set {}` → -32602 `krn: Required` on both.

### Leg 2 — MEMORY (03:03Z–03:16Z; NEW 0.66.176, OLD 0.66.91 paired where the method exists)

Captures (all isolated temp HOME under `live/tmp/`, real XDG_DATA_HOME, cloud sync never touched):
`kas-mem-place-{3.12.0,3.1.0}.jsonl` (zero-turn placement arms), `kas-mem-shapes-{3.12.0,3.1.0}.jsonl`
(zero-turn param/error contract), `kas-mem-flow-legacy-3.12.0.jsonl`, `kas-mem-flow-cfgset-3.12.0.jsonl`,
`kas-mem-flow-legacy-3.1.0.jsonl` (billed CRUD + turns + reconnect), `kas-mem-device-3.12.0.jsonl` (m2),
`kas-mem-override-3.12.0.jsonl` (L2, zero-turn), `kas-mem-extract-nondefault-3.12.0.jsonl` (m3/m4),
`kas-mem-veto-3.12.0.jsonl`. Driver: `probe-kas-memory-3.12.0.py <place|shapes|flow|device|override|extract|veto>`.
The last record of each capture (`mem-result`) embeds the per-arm summary, the KAS debug-log events
(`$HOME/.kiro/logs`, KIRO_LOG_LEVEL=debug), the on-disk tree and a dump of `memories.db`.

**2.1 How a session gets memory on 0.66.176 (four routes, all LIVE).** `result._meta.memoryConfig` on
`session/new` is the read-back, plus the `memoryReflection` configOption.

| route | frame | 0.66.176 | 0.66.91 |
|---|---|---|---|
| nothing (cyril today) | bare handshake, empty HOME | `{mode:"disabled",reflection:false}` kas-mem-place-3.12.0.jsonl#23"memoryConfig" | same |
| request | `_meta.kiro.settings.memory:{mode:"read_write",reflection:true}` on initialize OR session/new (either alone is enough; `memoryEnable` is not needed) | `{read_write,true}` kas-mem-place-3.12.0.jsonl#62"read_write" | same (kas-mem-flow-legacy-3.1.0.jsonl result) |
| configuration RPC | `_kiro/configuration/set {krn:"krn:::setting/memoryMode", value:"read_write", layer:"user-local"}` + `{krn:"krn:::setting/memoryReflection", value:"on", layer:"user-local"}` before session/new, NO memory keys anywhere | reply `{setting:{krn,value,compose,assertions,contributions[{layer,readFrom{krn,uri},stated{value,used}}]}}` kas-mem-flow-cfgset-3.12.0.jsonl#13"krn:::setting/memoryMode"; next session/new `{read_write,true}` kas-mem-flow-cfgset-3.12.0.jsonl#31"read_write"; PERSISTS: a new process on the same HOME with a bare handshake still gets it kas-mem-flow-cfgset-3.12.0.jsonl#361"read_write" | -32602 `Unknown setting: memoryMode` kas-mem-place-3.1.0.jsonl#235"Unknown setting: memoryMode" |
| **device file (no client action at all)** | bare handshake, HOME has `.kiro/settings/cli.json` = `{"memory.mode":"read_write","memory.reflection":true}` (or just `{"memory.enabled":true}`) | **`{read_write,true}`**, memory tool in roster, model saved a memory kas-mem-device-3.12.0.jsonl#24"read_write", kas-mem-device-3.12.0.jsonl#43"project-codename-otter" | not tested (mechanism absent from the 0.66.91 bundle: STATIC) |

- The device route is a one-shot IMPORT: at startup KAS reads the kiro-cli settings
  (`fs.configuration.import.readClientSettings {client:"kiro-cli"}` → `configuration.import
  {migration:"deviceMemory-v1", outcome:"imported", sources:["kiro-cli"]}`) and writes
  `$HOME/.kiro/identities/<64-hex id>/settings/kiro-agent.json` =
  `{"memoryMode":"read_write","memoryReflection":"on","migrations":["deviceMemory-v1"]}`
  (kas-mem-device-3.12.0.jsonl#206"deviceMemory-v1"). `memory.enabled:true` alone imports as
  read_write + reflection on; `memory.mode:"read_only"` imports as read_only with no reflection row
  (kas-mem-device-3.12.0.jsonl#121"read_only"). Control (cli.json without memory keys):
  `outcome:"nothingFound"`, disabled, model answers NO-MEMORY-TOOL (kas-mem-device-3.12.0.jsonl#171"NO-MEMORY-TOOL").
  The migration marker is written even when nothing is found, so the import runs once per identity dir:
  a later edit of cli.json is NOT re-imported [INFERENCE from the marker; not re-probed].
  The importer looked under the probe's `$HOME/.kiro/settings/` (the seeded file was the only source).
- **cyril impact (the m2 question): YES.** cyril's exact handshake (no memory keys) gets native KAS
  memory ON whenever the user has enabled memory in the Kiro TUI/`kiro-cli settings` on that machine —
  index injection, the `memory` tool, model writes and the hidden extraction call (2.5) included.
  CLAUDE.md's "KAS memory default OFF" holds only for a user who never turned it on. cyril's own
  `/memory` lessons then overlap with native memory silently.
- Debug-log names for the decision: `memory.session.originResolved {origin: request|device|defaults}`
  and `memory.policy.resolved {mode, reflection, injectIndex, toolEnabled, allowWrites, autoExtraction,
  cloudLearnings}`; `memory.gate.resolved {decision:"enabled"}` on every arm that is not opted out. No
  AB flag is consulted any more (STATIC, consistent with every arm here).

**2.2 Precedence and strictness (zero-turn, kas-mem-override-3.12.0.jsonl; summary in #285).**
- Request beats device both ways: request `disabled` over device `read_write` → disabled; request
  `read_write` over device `disabled` → read_write (#285"ov_req_off_over_device_on").
- session/new beats initialize: init `read_write` + new `disabled` → disabled (#285"ov_init_on_new_off").
- `settings.memory:{mode:"read_write",reflection:true,bogus:1}` → **disabled**, and the log says
  `origin:"request"` — an invalid object is not ignored, it is an explicit request that resolves to
  off (kas-mem-override-3.12.0.jsonl#23"disabled"). Same for an unknown `mode` value
  (kas-mem-override-3.12.0.jsonl#89"disabled"). Whether it would also mask a device-on choice was not
  probed (NOT-RUN, one zero-turn arm).
- `{mode:"read_write"}` without `reflection` → `{read_write, reflection:false}`
  (kas-mem-override-3.12.0.jsonl#56"read_write").
- `_kiro/configuration/set` validates values: -32602 `memoryMode does not accept "sometimes" at user-local`
  (kas-mem-override-3.12.0.jsonl#261"does not accept").

**2.3 Veto (`userMemoryOptIn`) — weaker than its name (kas-mem-veto-3.12.0.jsonl, 1 billed turn per arm).**
- `settings.memory` ON + `userMemoryOptIn:{enabled:false}`: session/new still echoes `{read_write,true}`
  (#23"read_write") and the model's `memory` tool WORKS — it saved a memory (#34"MEMORY-SAVED" is the
  prompt text; the summary #284 records the `add` tool call). The opt-out only breaks session-less
  client calls: `_kiro/memory/list {}` → -32602 `Invalid params: Memory is not enabled.` (#31"Memory is not enabled").
  **A request-level `settings.memory` overrides the user opt-out.**
- device ON (configuration/set) + `userMemoryOptIn:{enabled:false}`: disabled, model has no tool
  (#94"disabled"). So the opt-out vetoes the DEVICE choice only.
- opt-out only / bare: disabled.
- **The reliable per-session veto for a client is `settings.memory:{mode:"disabled",reflection:false}`
  on session/new** (2.2: it beats the device choice). `userMemoryOptIn` is not needed for that.
- Client CRUD is not gated by the session's mode: `_kiro/memory/create {sessionId,…}` succeeded in the
  disabled, opt-out and bare arms (the store is per HOME, not per session).

**2.4 Client RPC contract (LIVE on 0.66.176; kas-mem-flow-cfgset-3.12.0.jsonl unless noted).**
- `_kiro/memory/create {sessionId?, memoryType: USER_PREFERENCE|SEMANTIC, scopes:[Global | workspace:<name> | repo:<provider>/<owner>/<name>], title, summary, content, why?, howToApply?}`
  → `{id, memory:{id,memoryType,scopes,title,summary,createdAt,updatedAt,content}}` (#38"_kiro/memory/create"). ids are UUIDv7.
- `_kiro/memory/list {sessionId?, limit?, cursor?, memoryTypes?:[…], scopes?:[…], workspaceRoots?:[abs], sort?, sortDirection?, query?}`
  → `{memories:[{id,memoryType,scopes,title,summary,createdAt,updatedAt,usage:{accessCount,useCount,lastAccessAt?,lastUseAt?}}], total, counts:{byType,byScope}, nextCursor?, scopeLabel?}`.
  `limit:1` → `nextCursor` (#52"nextCursor"); `scopes`/`workspaceRoots` add `scopeLabel:"Global"` (#56"scopeLabel");
  the working filter names are PLURAL (`memoryTypes`, `scopes`) — the singular `memoryType`/`scope` are
  silently ignored. `sort` ∈ createdAt|updatedAt|accessCount|useCount|lastUseAt, anything else is -32603
  `sort must be one of …` (kas-mem-extract-nondefault-3.12.0.jsonl#293"sort must be one of");
  `query:"Makefile"` returned the one matching record, `total:1` (kas-mem-extract-nondefault-3.12.0.jsonl#294"Makefile").
  `content` is NOT in list rows — `_kiro/memory/get {id|title}` returns it (#61"_kiro/memory/get").
  No `_meta.kiro.cloudState` on any row with sync off (the DB column `cloud_state` is `pending`).
- `_kiro/memory/update {id|title, …}` (#65"_kiro/memory/update"), `_kiro/memory/delete {id|title}` → `{id,title}` (#84"_kiro/memory/delete").
- Push `_kiro/memory/changed {total, counts:{byType,byScope}, ids:[…]}` after every client or model
  write and after background extraction (#42"_kiro/memory/changed"). `ids` is NEW; 0.66.91 sends only
  `{total,counts}` (kas-mem-flow-legacy-3.1.0.jsonl#32"_kiro/memory/changed").
- `_kiro/memory/export {sessionId?}` → `{format:"jsonl", content, recordCount}` (#72"recordCount"); each line
  `{id,memoryType,scope,scopes,title,summary,content,metadata,createdAt,updatedAt}`.
- `_kiro/memory/previewImport {content}` (dry run) and `_kiro/memory/import {sessionId?, content}` →
  `{totalLines, added:[{line,memoryType,scope,title,id?}], duplicates:[{line,title,scope,duplicateOfId,duplicateOfTitle}], skipped:[{line,reason,detail}], failed:[{line,reason,detail}]}`
  (#76"duplicateOfId", #82"audit-import"). An import line needs the SINGULAR `scope` (`scopes` alone →
  skipped `validation: scope: Required`); only `Global` or `repo:…` scopes import (`workspace:` →
  skipped `unsupported_scope`, so an export does not round-trip workspace memories). The one imported
  line was recalled by a later session ("OTTER/PLUM/HERON", #434"OTTER/PLUM/HERON").
  On 0.66.91 `import`/`previewImport` are -32603 "no persistence classification"
  (kas-mem-flow-legacy-3.1.0.jsonl#66"has no persistence classification"); `export`, `getImportPrompt` likewise absent (Leg 0 bisect: 3.2.0 / 3.9.0).
- `_kiro/memory/getImportPrompt {}` → static prompt text; `_kiro/memory/getSyncStatus {}` → `{state:"off"}`;
  push `_kiro/memory/syncStatus {state:"off"}` after initialize on every carve.
- `session/set_config_option {configId:"memoryReflection", value:"off"|"on"}` works and writes a
  `session`-layer row that shadows the device row (`used:false` on user-local) (#133"memoryReflection").
  There is no `memoryMode` configOption: mode is fixed at session/new.
- Model side: tool titled "Memory" (`kind:"other"`, toolId `memory`), `rawInput {command: list|add|get, …}`
  (#115"command"), `usedTools:["memory"]` in turn_completion (#124"usedTools"). Policy
  allows it with no permission request (`capability:"context"`, effect allow).
- Usage counters: `accessCount`/`lastAccessAt` bump when the model `get`s a record (#253"lastAccessAt");
  `useCount`/`lastUseAt` are set later by the background extraction pass, which reports which memories
  the conversation used (#335"lastUseAt"). 0.66.91 list rows have no `usage` at all
  (kas-mem-flow-legacy-3.1.0.jsonl#284"user-dev-environment-preferences").
- Recall: the index (titles + summaries) is injected at session start — a second session answered from
  it with zero or one `get` tool call. A memory created through the client RPC AFTER session/new is not
  visible to that already-open session (extract arm: the model searched the workspace instead).
- On disk: `$HOME/.kiro/memories/memories.db` (SQLite; tables `memories`, `memory_scopes`,
  `memory_quality`, `sync_state`; 0.66.176 adds `cloud_state`, `content_version`, `rev_number` columns
  and the `memory_quality` table is populated without any flag — on 0.66.91 the log says
  `memory.quality.gate.resolved {decision:"disabledByCohortOrChannel"}`).

**2.5 Hidden model calls and who pays (m3) — kas-mem-extract-nondefault-3.12.0.jsonl, summary #300.**
- With `reflection:true` KAS runs a background EXTRACTION model call. Trigger (debug log):
  `memory.extraction.skipped {newMessages, required:10}` until 10 new non-forced messages exist, then
  `memory.extraction.start`; each further turn supersedes and aborts the pending one; the surviving one
  dispatched 45 s after the last turn and finished with `memory.extraction.complete {operationCount:5}`
  (#300"memory.extraction.complete"). It wrote five memories with no user turn in flight; the client only
  sees `_kiro/memory/changed` pushes while idle (#300"idle_changed"). Same mechanism on 0.66.91
  (one `extraction.complete`, one new record).
- **Model: the session's model.** The session ran on `claude-haiku-5.5` (set via
  `session/set_config_option configId:"model"`); the extraction dispatches are
  `q.converse.dispatch {callPath:"auxiliary", modelId:"claude-haiku-5.5", agentMode:"vibe"}`. Nothing on
  the wire, in the settings rows, or in the bundle (grep for extractionModel / memoryModel /
  reflectionModel: no hit) lets a client or user pick a separate memory model. (The session-title call
  is the one auxiliary call with its own model: `modelId:"simple-task"`.)
- **Credits: billed, and invisible on the wire.** Debug log `session.creditSplit.reported`: before
  extraction `main 0.0270, auxiliary 0.0024`; after, `main 0.0270, auxiliary 0.0203, auxiliaryPercent 75`
  (#300"auxiliaryPercent"). The next turn's `session_usage` is 0.0284 = main only
  (#300"0.028366443781094524"). So extraction (≈0.018 credits on Haiku here, more on a larger model) and
  the session-title call are charged to the account but appear in no `turn_completion`, `session_usage`
  or other ACP frame. `_kiro/account/getUsage` moved 1868.31 → 1868.42 across the arm, but another
  lane's KAS process was running concurrently, so that delta is not attributable.

**2.6 OLD → NEW memory summary.** Unchanged: request route, `memoryConfig` echo, CRUD params, the tool,
extraction mechanics, store location. New on 0.66.176: configuration-RPC route and persisted device
choice; device import from kiro-cli settings; `export`/`import`/`previewImport`/`getImportPrompt`;
`changed.ids`; list `usage{}`, `sort`, `query`, `scopeLabel`; memory-quality tracking always on;
`memory_quality`/revision columns. Changed behaviour: with opt-out and no request setting,
`_kiro/memory/list {sessionId}` now answers (empty list) where 0.66.91 errors "Memory is not enabled"
(kas-mem-place-3.1.0.jsonl#368"Memory is not enabled").

**2.7 Follow-up leg (03:23Z–03:27Z, NO other lane running) — kas-mem-follow-3.12.0.jsonl, summary #374.**
- **V1 extraction billing — SETTLED: billed, off the wire.** One session on `auto`, request route,
  six short turns, then idle. `_kiro/account/getUsage` `usageBreakdowns[0].used`: 1869.28 before
  (kas-mem-follow-3.12.0.jsonl#28"_kiro/account/getUsage"), 1869.28 6 s and 18 s after the last turn (the
  ledger lags; #126, #128), **1869.60** after the extraction completed and again 20 s later
  (kas-mem-follow-3.12.0.jsonl#133"_kiro/account/getUsage", #135). Ledger delta 0.32 = debug-log
  `session.creditSplit.reported` main 0.1730 + auxiliary 0.1460 (kas-mem-follow-3.12.0.jsonl#374"auxiliaryPercent").
  The auxiliary bucket went 0.0023 (session title) → 0.1460 during the idle window, i.e. **one
  extraction pass on `auto` cost ≈0.144 credits — 83 % of what the six user turns cost together** —
  and the only wire trace is `_kiro/memory/changed`. The next turn's `session_usage` (0.2523) is
  main-only (0.1730 + that turn's 0.0793). cyril's credit display therefore under-reports a
  memory-on session, and `/usage` (ledger) is the only honest number.
- Extraction model on this arm: `q.converse.dispatch {callPath:"auxiliary", modelId:"auto", agentMode:"vibe"}`
  — again the session's own model selection (2.5 showed `claude-haiku-5.5` when the session ran Haiku).
- Extraction-written records carry `metadata:{client:"<clientInfo.name>", lastWriteSessionId}` in the
  export (kas-mem-follow-3.12.0.jsonl#140"lastWriteSessionId") — the client's name is stored in the user's memory store.
- **V2 cyril lesson block: not filed (one sample).** The first prompt carried cyril's real wrapper as
  block 0 (`<CYRIL_LESSONS trust="user_explicit_instruction">…- Always name temporary files with the
  prefix zebra_quokka_.…</CYRIL_LESSONS>`, kas-mem-follow-3.12.0.jsonl#30"zebra_quokka") plus user text.
  The extraction produced ONE record (the six stated preferences); neither `zebra` nor `CYRIL` appears in
  the list or export (#138, #140). Single run, one lesson, model `auto` — a negative on one sample, not
  a guarantee. The block IS replayed verbatim on `session/load` as a user chunk (#159"zebra_quokka").
- **V4 `session/load` returns `_meta.memoryConfig`** (`{read_write,true}`, plus the `memoryReflection`
  option "on") on a BARE handshake in a new process whose device choice was unset
  (kas-mem-follow-3.12.0.jsonl#153"session/load"; summary #374"load_bare"). The mode is recorded with the
  session: a device-route session loaded after the device choice was flipped to `disabled` still reports
  `{read_write,true}` (#286"session/load", #374"load_device_session_after_device_off"). So a loaded
  session can have memory on regardless of what the client sends at load time; whether a
  `settings.memory:{mode:"disabled"}` on session/load overrides the recorded mode was NOT probed.
- **V7 index is not re-read on load.** A memory created through the RPC after the session was opened
  was not known to that session after reload: "UNKNOWN", no tool calls (#210"UNKNOWN" is the prompt;
  summary #374"t_recall_after_load"). New sessions see it (2.4).

### Leg 0 addendum (03:17Z) — 3.6.1 / 3.7.0 carves and `protocolVersion`
- 3.6.1 initialize = 3.6.0 (no delta). **3.7.0 (KAS 0.66.144), not 3.7.1, is where
  `_kiro/gateway/setKey`, `_kiro/gateway/removeKey`, `codeReview:false` and `sharedModelPicker:true`
  first appear** (kas-init-3.7.0-callback.jsonl#3"sharedModelPicker") — corrects the Leg 0 bisect row.
- kas-core L8 CONFIRMED: 0.66.159 (3.10.2) echoes whatever `protocolVersion` the client sends (2 → 2,
  0 → 0; kas-init-3.10.2-proto2.jsonl#3"protocolVersion"); 0.66.168 (3.10.3) and 0.66.176 answer the
  constant 1 (kas-init-3.12.0-proto2.jsonl#3"protocolVersion"). No error either way. cyril sends 1: no impact.

### Leg 5 — orchestrator leads (03:18Z–03:20Z, NEW only) — kas-leads-3.12.0.jsonl, summary #493
Method: one arm per lead against a `base` arm (same handshake + `configurationState:true`); the arm
record lists what differs in agentCapabilities, session/new, commands, notification kinds, tool roster.
| lead | result |
|---|---|
| `settings.goal:{enabled:true}`, workflows off | `/goal` appears in `available_commands_update` (kas-leads-3.12.0.jsonl#493"goal"); base has only `general-task-execution`. |
| `settings.compaction:{enabled:true,autoCompactionThreshold:50}` | no observable difference zero-turn. `agentCapabilities._meta.kiro.autoCompactionThreshold {min:0,max:80,default:80}` is advertised unconditionally (kas-leads-3.12.0.jsonl#5"autoCompactionThreshold"). |
| jobs: caps `subagentSessions:true` + `settings.universalBackgroundTool:{enabled:true,autoMoveToBackground:true}` | session/new `_meta` gains `universalBackgroundTool`, `autoMoveToBackground` (kas-leads-3.12.0.jsonl#159"universalBackgroundTool"); model roster gains `send_message`. `_kiro/job/output` takes `{sessionId, jobId, lines?}` (#187"takes a sessionId, a jobId"), `_kiro/job/cancel` `{sessionId, jobId | all:true}` (#189"either a jobId or all"), `_kiro/job/moveToBackground {sessionId,toolCallId}` → `{outcome:"not_movable"}` (#191"not_movable"). No job was started (NOT-RUN: needs a long-running tool call). |
| caps `inAppNotifications:true` (also env `KIRO_FEATURE_IN_APP_NOTIFICATIONS_ENABLED=true`) | no `_kiro/inAppNotifications/changed`, no difference, zero-turn and one turn. |
| `settings.sessionRecap:{enabled:true}` | still pushes `session_info_update kind:"recap"` with `_meta.kiro.recap.text` after the turn (kas-leads-3.12.0.jsonl#266"recap"); `_kiro/session/recap {sessionId}` pull → `{text}` works without the setting. |
| `settings.sessionTools.messaging:{enabled:true}` | configOption `sessionToolsMessaging` "on", `_meta.sessionMessagingEnabled`, `_meta.kiro.sessionTools`, roster gains `send_message` (kas-leads-3.12.0.jsonl#287"sessionMessagingEnabled"). `_kiro/session/notify` is NOT a client→agent method: -32603 no persistence classification (#315"has no persistence classification") — it is agent→client only. |
| `_kiro/modelFallback/get` | GONE: -32603 no persistence classification (kas-leads-3.12.0.jsonl#76"modelFallback/get"). Replacement confirmed: `_kiro/configuration/getState {observer:"session",sessionId}` returns one row per model `krn:::setting/modelFallback/<modelId>` with `value:[fallback ids]`. Note the user's REAL account setting (`claude-sonnet-5 → [claude-haiku-4.5]`, layer `user-synced`) shows through in an isolated HOME: user-synced rows come from the service, not the disk. |
| `_kiro/permissions/presets/stores {workspaceRoots:[cwd]}` | `{stores:[{scope:"user", file:"$HOME/.kiro/settings/permissions.yaml", read:{ok,presets:[]}}, {scope:"workspace", workspaceRoot, file, read}]}` (kas-leads-3.12.0.jsonl#79"_kiro/permissions/presets/stores"); `presets/list {sessionId}` → -32602 `sessionId is not a param of these methods`. |
| caps `compactionUpdates:true`, `compactionSelect:true`, then prompt `/compact` | NOT reachable this way: the model answers "`/compact` is a client command" (kas-leads-3.12.0.jsonl#384"client command"); no `compaction_update`, no `_kiro/compaction/select` request. The client-side trigger was not found (NOT-RUN). |
| V5 direction | `_kiro/compaction/select`, `_kiro/toolbox/address`, `_kiro/events/status`, `_kiro/mcp/elicitation/{pending,respond}`, `_kiro/session/notify` all answer -32603 "no persistence classification" when the CLIENT calls them (sweep #223/#233/#221/#225/#227) ⇒ they are agent→client (or internal) names, not client routes. `_kiro/userInput/respond`, `_kiro/permission/respond` not probed. |

### Leg 3 — environment variables (03:20Z–03:25Z, NEW only) — kas-env-3.12.0.jsonl, summary #849
One arm per variable, bare handshake + one trivial turn, diffed against a base arm on: agentCapabilities,
session/new `_meta`, configOptions, commands, notification kinds, every `session/update` key path, model
tool roster. This sees only what a client can see in a one-turn session; values were guesses.
- `KIRO_FEATURE_COMPACTION_1M_DEFAULT_PERCENT=40` → `context_usage` updates gain
  `_meta.kiro.modelCompactionDefault: 40` (kas-env-3.12.0.jsonl#259"modelCompactionDefault"). The only
  variable with a wire effect.
- No client-observable difference (weak negatives): `KIRO_FEATURE_TURN_TIMESTAMPS=true`,
  `KIRO_FEATURE_IN_APP_NOTIFICATIONS_ENABLED=true`, `KIRO_FEATURE_MODEL_PICKER_ENABLED=true|false`,
  `KIRO_FEATURE_SANDBOX_UNIFIED_RULES_ENABLED` + `…SANDBOX_ORG_SETTINGS_ENABLED=true`,
  `KIRO_FEATURE_MCP_OAUTH_KIRO_CALLBACK_ENABLED=true`, `KIRO_CREW=1`, `KIRO_EXPLORE=1`,
  `KIRO_STR_REPLACE=0`, `KIRO_TEXT_WINDOW=1`, `KIRO_SESSION_AWARENESS_READS=1`, `KIRO_CONFINED=1`,
  `KIRO_VSCODE=1`, `KIRO_SNAPSHOT_STORE=memory`, `KIRO_MCP_IDLE_LIMIT_MS=5000` (no MCP server was
  configured, so L10 proper is NOT-RUN).
- kas-core L6: `--workspace-trust=untrusted` on the direct node spawn: no difference on a workspace with
  no hooks/agents/mcp.json (the seeded variant is NOT-RUN). The space-separated form
  `--workspace-trust untrusted` never answered `initialize` (60 s timeout, no log dir created) — startup
  is refused/hung as the static lane predicted (kas-env-3.12.0.jsonl#849"TIMEOUT").

### Leg 6a — unread-fields over the NEW captures (`unread-fields-3.12.0.txt`)
`unread-fields.py kas-live-sweep-3.12.0.jsonl kas-mem-flow-cfgset-3.12.0.jsonl kas-mem-extract-nondefault-3.12.0.jsonl kas-leads-3.12.0.jsonl --allowlist docs/wire-ignored-fields.txt --src crates`
→ exit 1, 1030 paths walked, 25 UNREAD lines. (Put the captures BEFORE `--src`: `--src` is nargs and
swallows them otherwise.) Triage — nothing in docs/ was edited:

| UNREAD path(s) | evidence | triage |
|---|---|---|
| `_kiro/sandbox/status` (whole notification, `{sessionId,status:"disabled"}`) | kas-live-sweep-3.12.0.jsonl#21"_kiro/sandbox/status" | allowlist candidate (cyril has no sandbox surface; value is always `disabled` on a bare client). Confirm it is dropped quietly, not logged as an unknown ext at warn. |
| `initialize.agentCapabilities._meta.kiro.{autoMoveToBackground, codeReview, codeReviewDecisions, sessionSandbox, sharedModelPicker, strictSessionLoad}` | kas-live-sweep-3.12.0.jsonl#5"strictSessionLoad" | allowlist candidates (capability advertisements cyril does not gate on). `strictSessionLoad` deserves a one-line issue: check `/load` of a missing/foreign session id against the stricter path. |
| `session/new|load._meta.kiro.presetStores`, `session/list…sessionRelationships`, `session/new|load._meta.kiro.{sessionRelationships, sessionTools}` | kas-live-sweep-3.12.0.jsonl#25"presetStores", kas-live-sweep-3.12.0.jsonl#484"sessionRelationships" | `presetStores` → proposed issue (permission presets are a new persistence surface next to the V3 `permissions.rules` cyril writes; relate to cyril-auxt). The rest → allowlist candidates. |
| `session/new._meta.{autoMoveToBackground, universalBackgroundTool, sessionMessagingEnabled}` | kas-leads-3.12.0.jsonl#159"universalBackgroundTool", kas-leads-3.12.0.jsonl#287"sessionMessagingEnabled" | allowlist candidates — appear only when the client opts in through settings cyril does not send. |
| `session/request_permission._meta.kiro.{askId, askKind, requester}` | kas-live-sweep-3.12.0.jsonl#71"askId" | proposed issue: `requester.sessionId` names the session that asked (sub-agent attribution of a permission prompt) and `askKind:"tool_call_approval"` types the ask; cyril reads neither. |
| `session/update … interaction_resolved._meta.kiro._meta.kiro.{askId, askKind, requester, consentOutcome}` | kas-live-sweep-3.12.0.jsonl#77"consentOutcome" | proposed issue (cyril fix): `consentOutcome:{scope, applied}` reports whether an "always allow" was actually persisted — the read-back cyril-auxt lacks. Note the double `_meta.kiro` nesting. |
| `session/update.update._meta.kiro.recap` | kas-leads-3.12.0.jsonl#266"recap" | allowlist candidate / feature idea — only with `settings.sessionRecap`. Check that an unknown `session_info_update` kind `recap` is ignored cleanly. |

Not in the unread list because cyril never calls the methods (probe-only roots), but new for a client
that wants native memory: everything in 2.4, `_kiro/configuration/{getState,set}`, `_kiro/memory/changed`
(`ids`), `_kiro/memory/syncStatus`.

## Auth log (complete)
Renewals I ran — exactly two, both through `live/renew.py` (flock single-flight, installed
`~/.local/bin/kiro-cli` 3.12.0, real environment, never a copied store), both logged in `live/auth-log.txt`:
1. **2026-12-18T01:25:37Z** `kiro-cli chat _ get-kas-token --force-refresh` — stored token was 129 s
   past expiry at lane start; rc=0, new expiry ≈02:25:37Z.
2. **2026-12-18T04:14:09Z** same command, issued by the driver's `maybe_renew()` when the host resumed
   from suspend in the middle of the NEW gate-off workflow leg (token 745 s past expiry); rc=0.
No `login`/`logout`, no retry loops, no failures.

**Answer to the orchestrator's question: NO, renew.py did not renew at ~03:01–03:03Z.** My first call
after the 01:38:40Z–03:01:34Z suspend was `MIN_LEFT=900 renew.py` at ≈03:02Z and it printed
`token ok, 3513s left` — the stored token already expired at ≈04:01:40Z, so it took the no-op path (which
does not log). I ran nothing auth-touching between 01:25:37Z and that check. The fresh token therefore
came from the cyril-on-kas lane's plain `kiro-cli chat _ get-kas-token` at 03:01:40Z ⇒ **on 3.12.0 the
plain `get-kas-token` (no `--force-refresh`) renews an expired stored token by itself.** (Not re-tested
by me in isolation: forcing an expiry to test it would burn a refresh for no audit value.)

Host suspends and captures: suspend 1 (01:38:40Z–03:01:34Z) fell between legs — the last capture before
it (`kas-mem-flow-legacy-3.12.0.jsonl`) ended ≈01:38:10Z, nothing spans it. Suspend 2
(03:35:02Z–04:14:04Z, journal `Operation 'suspend' finished`) hit the NEW gate-off workflow leg
mid-run; that capture is kept as `kas-live-workflow-gateoff-3.12.0-VOID-suspend.jsonl` (do not cite) and
the leg was re-run clean (`kas-live-workflow-gateoff-3.12.0.jsonl`, started ≈04:26Z).

## METHOD INCIDENT follow-up — what the unisolated 01:26Z `--help` run left in the real `~/.kiro`
Listed with `find ~/.kiro -newermt … 01:26Z … 01:27Z`; nothing was deleted or edited by me.
- NEW directories (created by the two server starts; each holds `kiro.log` ≈1.7 KB plus empty `mcp.log`,
  `powers.log`): `~/.kiro/logs/20261218T012634837-23831/` (KAS 0.66.91) and
  `~/.kiro/logs/20261218T012635637-23846/` (KAS 0.66.176). Safe to remove.
- mtime touched only: `~/.kiro/session-relationships/` and its `.lock` (0 B), `~/.kiro/enterprise-management/`
  (directory mtime; no file inside changed in that minute), `~/.kiro/logs/` and `~/.kiro/` themselves.
- Possibly pruned: `~/.kiro/logs` held 10 run directories afterwards — if KAS caps retention at 10, up to
  two older log directories were rotated out by these starts (not recoverable; logs only).
- NOT created: no `~/.kiro/identities/`, no `~/.kiro/memories/`, no session, no settings write — so the
  `deviceMemory-v1` migration marker (2.1) was NOT written to the real home by this lane, and the user's
  memory choice is untouched. No model call, no auth-store access (file-auth read failed locally).

### Leg 4 — paired workflow legs (03:28Z–04:30Z; OLD then NEW, GATE=off then on)
Captures `kas-live-workflow-gate{off,on}-{3.1.0,3.12.0}.jsonl` (the first NEW gate-off run spanned a
host suspend: `…-VOID-suspend.jsonl`, re-run clean). Diffs: `sweep-new-fields-diff-workflow-gate{off,on}.txt`
(arguments were OLD,NEW so the tool's `-` lines are the NEW-only paths).
- **Regression check passes.** Every `_kiro/workflow/*` notification count is identical OLD vs NEW in the
  gate-on pair (run_start 16, run_complete 18, node_start 46, node_complete 23, node_paused 2, paused 5,
  loop_iteration 6, watch_poll 4, recipes_changed 2), same turn counts (34/34 on, 17/17 off), same run
  outcomes, 0 × -32601 (kas-live-workflow-gateon-3.12.0.jsonl#270"_kiro/workflow/run_complete").
- NEW (kas-workflow L1 CONFIRMED): `_kiro/workflow/new` result carries `warnings:["[workflow] step 'bad'
  modelId 'bogus-model-zz9' is not a served model (served: …)"]` for a step pinning an unserved model
  (kas-live-workflow-gateon-3.12.0.jsonl#1605"warnings"); 0.66.91 has no `warnings` (0 hits).
- NEW: a step session's permission request names its origin —
  `_meta.kiro.requester:{sessionId, launchingSessionId, rootSessionId, workflow:{workflowId, workflowName,
  nodeId, nodePath[], type, branchId?, iteration?}}` and `consent.scopes` gains `"launching-session"`
  (kas-live-workflow-gateon-3.12.0.jsonl#124"launchingSessionId"; 0 hits on 0.66.91).
- NEW: step asks are MIRRORED on the parent session: `pending_interaction`/`interaction_resolved` 50/50
  on NEW vs 26/26 on OLD for the same 26 `session/request_permission` requests — the parent session's
  stream now carries one pending/resolved pair per step ask (52 of the pending frames are on the parent).
  cyril impact: a client that renders `pending_interaction` on the main session will show each step
  ask twice unless it de-duplicates on `askId`.
- `_kiro/sandbox/status` now arrives once per session, step sessions included (21 in the gate-on run).
- Memory touchpoint: every step session's `memoryConfig` equals the (bare, disabled) parent's — 35 of 35
  `{disabled,false}` (kas-live-workflow-gateon-3.12.0.jsonl#68"memoryConfig"). The memory-ON parent
  variant is NOT-RUN.
- Not probed (NOT-RUN): L3 plan rejection (`workflowPlanRejection`), L2 busy-parent `source:"steer"` row,
  L7 relative `include`.

---

## FINAL — structured report

### Summary
1. 0.66.91 → 0.66.176 is additive on cyril's path: same initialize/session/new/turn/permission/callback
   contract, 0 × -32601, nothing cyril reads was removed except `welcomeMessage`.
2. **Native KAS memory is no longer gated**: it is on for a session whenever the request, the device
   choice, or the user's kiro-cli settings say so — and cyril's bare handshake inherits the last two.
3. Four ways to turn it on (request settings, `_kiro/configuration/set`, persisted device file, import of
   `~/.kiro/settings/cli.json`); one reliable veto (`settings.memory:{mode:"disabled",reflection:false}`
   on session/new). `userMemoryOptIn:false` does NOT veto a request-level setting.
4. Reflection = a hidden, billed model call on the session's model (≈0.14 credits per pass on `auto`),
   absent from `turn_completion`/`session_usage`; only the ledger and the debug log show it.
5. No knob selects a separate memory model (wire, settings rows, bundle grep all negative).
6. New client routes proven live: `_kiro/memory/{export,import,previewImport,getImportPrompt}`,
   `_kiro/configuration/{getState,set}` for memory + modelFallback rows, `_kiro/permissions/presets/*`,
   `_kiro/job/*`, `_kiro/session/{recap,recordRelationship,delete,rename}`, `_kiro/codeReview/*`,
   `_kiro/gateway/*` (not called), `_kiro/events/unsubscribe`. `_kiro/modelFallback/get` is gone.
7. Changed models: permission `_meta.kiro` (+askId, askKind, requester, consent.scopes),
   `interaction_resolved` (+consentOutcome), `_kiro/memory/changed` (+ids), memory list rows (+usage),
   session/new `_meta.kiro` (+presetStores, sessionRelationships, sessionTools), new notification
   `_kiro/sandbox/status`, workflow `new` (+warnings), step asks mirrored on the parent.
8. Env: only `KIRO_FEATURE_COMPACTION_1M_DEFAULT_PERCENT` has a wire effect; `--workspace-trust untrusted`
   (space form) hangs startup; `protocolVersion` is answered as constant 1 since 0.66.168.
9. Auth: two logged renewals; plain `get-kas-token` on 3.12.0 renews an expired token by itself.
10. One method incident (unisolated `--help` at 01:26Z) — two log dirs in the real `~/.kiro`, nothing else.

### Memory — working recipe for a bare ACP client on 0.66.176
All frames JSON-RPC over stdio to `node acp-server.js --transport=stdio --auth=acp-callback`.
**Enable for one session (stateless, works on 0.66.91 too):**
`session/new {cwd, mcpServers:[], _meta:{kiro:{settings:{memory:{mode:"read_write", reflection:true}}}}}`
→ check `result._meta.memoryConfig == {mode:"read_write",reflection:true}` and configOption `memoryReflection`.
Send BOTH keys and nothing else inside `memory` (an extra key or a bad mode resolves to disabled).
`mode:"read_only"` = index injection + `get`, no writes; `reflection:false` = no background extraction.
**Enable as the user's device choice (0.66.176 only, persists in `$HOME/.kiro/identities/<id>/settings/kiro-agent.json`):**
`_kiro/configuration/set {krn:"krn:::setting/memoryMode", value:"read_write", layer:"user-local"}` and
`_kiro/configuration/set {krn:"krn:::setting/memoryReflection", value:"on", layer:"user-local"}` after
initialize; later sessions (any process, bare handshake) get it. Read the current choice with
`_kiro/configuration/getState {observer:"connection"}` → `settings[]` rows whose `krn` is
`krn:::setting/memoryMode|memoryReflection|cloudMemory` (each `{krn,value,compose,assertions[],contributions[]}`);
with `clientCapabilities._meta.kiro.configurationState:true` the same rows are pushed as `_kiro/configuration/state`.
**Read:** `_kiro/memory/list {sessionId?, limit?, cursor?, memoryTypes?, scopes?, workspaceRoots?, sort?, sortDirection?, query?}`,
`_kiro/memory/get {id|title}`, `_kiro/memory/export {sessionId?}`; subscribe to `_kiro/memory/changed {total,counts,ids}`.
**Write:** `_kiro/memory/create {memoryType:"USER_PREFERENCE"|"SEMANTIC", scopes:["Global"|"workspace:<name>"|"repo:<provider>/<owner>/<name>"], title, summary, content, why?, howToApply?}`,
`_kiro/memory/update {id|title,…}`, `_kiro/memory/delete {id|title}`,
`_kiro/memory/previewImport {content}` then `_kiro/memory/import {content}` (JSONL, one object per line with singular `scope`).
A record written by the client reaches the model only in sessions created afterwards.
**Per-session reflection toggle:** `session/set_config_option {sessionId, configId:"memoryReflection", value:"on"|"off"}`.
**Veto (keep native memory OFF for a cyril session whatever the user's device choice):**
`session/new … _meta.kiro.settings.memory:{mode:"disabled", reflection:false}`. Verify with `memoryConfig`.
Do not rely on `userMemoryOptIn:{enabled:false}`: it disables the device choice and session-less RPC, but a
request-level `memory` setting still wins, and it changes nothing for a recorded session on `session/load`
(the stored mode is returned; override on load NOT probed).
**Hidden cost to surface:** with reflection on, expect an extraction call that is billed but not reported on the wire after ≥10
new messages and ~45 s idle, on the session's model; read the real spend from `_kiro/account/getUsage`.
**What changed vs 0.66.91:** see 2.6. **Do not send** (NOT-RUN, account state): `_kiro/memory/sync`,
`_kiro/configuration/set` for `krn:::setting/cloudMemory` / `krn:::setting/memorySync`.

### Deltas OLD (0.66.91) → NEW (0.66.176)
| item | LIVE evidence | cyril impact |
|---|---|---|
| Memory on via device choice / cli.json import with a bare handshake | kas-mem-device-3.12.0.jsonl#24"read_write" | HIGH — native memory can be on under cyril without cyril asking; overlaps `/memory`; hidden spend. Decide: send an explicit `settings.memory` (off or on) and show status. |
| Extraction billed off-wire | kas-mem-follow-3.12.0.jsonl#133"_kiro/account/getUsage" | HIGH — session credit display under-reports; `/usage` ledger is right. |
| `_kiro/configuration/set|getState` memory rows | kas-mem-flow-cfgset-3.12.0.jsonl#13"krn:::setting/memoryMode" | new route for native memory controls/status. |
| `_kiro/memory/export|import|previewImport|getImportPrompt` | kas-mem-flow-cfgset-3.12.0.jsonl#72"recordCount" | new routes (optional feature). |
| `_kiro/memory/changed.ids`, list `usage{}`/`sort`/`query`/`scopeLabel` | kas-mem-flow-cfgset-3.12.0.jsonl#42"_kiro/memory/changed" | additive. |
| `session/load` returns `_meta.memoryConfig`; mode is recorded per session | kas-mem-follow-3.12.0.jsonl#153"session/load" | `/load` can resume a memory-on session. |
| permission `_meta.kiro` +askId/askKind/requester/consent.scopes | kas-live-sweep-3.12.0.jsonl#71"askId" | unread today; sub-agent/step attribution available. |
| `interaction_resolved` +consentOutcome (nested `_meta.kiro`) | kas-live-sweep-3.12.0.jsonl#77"consentOutcome" | read-back for always-allow persistence (cyril-auxt). |
| step asks mirrored on parent session; `requester.workflow`, `launching-session` scope | kas-live-workflow-gateon-3.12.0.jsonl#124"launchingSessionId" | possible duplicate approval chips; dedupe on askId. |
| `_kiro/workflow/new` `warnings[]` | kas-live-workflow-gateon-3.12.0.jsonl#1605"warnings" | surface to the user (cyril drops it today). |
| notification `_kiro/sandbox/status` | kas-live-sweep-3.12.0.jsonl#21"_kiro/sandbox/status" | ignore quietly. |
| session/new `_meta.kiro` +presetStores/sessionRelationships/sessionTools; configOptions sessionTools* | kas-live-sweep-3.12.0.jsonl#25"presetStores" | ignore; presets = new permission store. |
| `_kiro/modelFallback/get` removed → getState session rows | kas-leads-3.12.0.jsonl#76"modelFallback/get" | any cyril use of the old method breaks (-32603). |
| `welcomeMessage` removed | kas-live-sweep-3.1.0.jsonl#28"welcomeMessage" | none if unused. |
| extensionMethods 39 → 52 (bisect in Leg 0 + addendum) | kas-init-3.7.0-callback.jsonl#3"sharedModelPicker" | additive. |
| `protocolVersion` constant 1 (0.66.168+) | kas-init-3.12.0-proto2.jsonl#3"protocolVersion" | none. |
| `/goal` advertised with `settings.goal` alone | kas-leads-3.12.0.jsonl#493"goal" | opt-in feature. |
| `session_info_update kind:"recap"` + `_kiro/session/recap` | kas-leads-3.12.0.jsonl#266"recap" | opt-in feature. |
| `context_usage._meta.kiro.modelCompactionDefault` (env-gated) | kas-env-3.12.0.jsonl#259"modelCompactionDefault" | none by default. |

### Leads NOT-RUN (and why)
- `_kiro/memory/sync {}` — would start cloud sync on the user's account (trap 32). Frame: `{"jsonrpc":"2.0","id":N,"method":"_kiro/memory/sync","params":{}}`.
- `_kiro/configuration/set {krn:"krn:::setting/memorySync"|"krn:::setting/cloudMemory", value:"on"|"off", layer:"user-synced"}` — account state. (Observed read-only: `cloudMemory` = "on", `compose:"ceiling"`, layer `kiro-service`; `getSyncStatus` = `{state:"off"}`; log `memory.placement.decided {reason:"syncNotEnabled"}`.)
- Any import with sync enabled; `_meta.kiro.cloudState` on list rows (needs sync).
- `settings.memory:{mode:"disabled"}` on `session/load` of a memory-on session (override on load) — one zero-turn arm, ran out of budget.
- Invalid `settings.memory` object over a device-ON choice (does "invalid = disabled" mask the device?) — one zero-turn arm.
- Re-import of cli.json after the `deviceMemory-v1` marker exists; IDE settings file as an import source.
- V2 repeated (several lessons / several runs / other models) — one negative sample only.
- Memory-ON parent → workflow step `memoryConfig`.
- Jobs end-to-end (`_kiro/job/update` push, `output`, `cancel` on a real background job) — needs a long-running tool call.
- Compaction: `compaction_update` / `_kiro/compaction/select` — no client trigger found (`/compact` as prompt text is answered by the model).
- kas-core L4 client-hosted hooks (`updatedInput`, PermissionRequest), L6 seeded untrusted workspace, L10 MCP idle limit with a real stdio server, `hook_update.hook.output.result` path, `_kiro/userInput/respond`, `_kiro/permission/respond`.
- kas-workflow L2, L3, L7.
- Host-lane L1–L6 (`kiro-cli acp` launcher with an empty temp auth store) — lowest priority, not started.
- 0.66.91 device-file arm (mechanism absent statically) and OLD-side veto/override/env/leads arms (NEW only).
- The cyril-on-KAS UI leg — not this lane's.

### Method notes
- Every spawn after the incident: fresh temp HOME under `live/tmp/`, real XDG_DATA_HOME, callback auth,
  strictly serial; no orphan `acp-server.js` under `live/tmp` after any leg. One `acp-server.js` owned by the
  cyril-on-kas lane (HOME `cyril-on-kas/tmp/S5-home`) was alive at 03:08Z during my memory legs — the reason
  the first extraction ledger delta was unattributable; the follow-up leg ran alone.
- Citations with a capture name are machine-checked (`check-citations.py`: 0 failures). Bare `#N` references
  inside a paragraph refer to the capture named at the head of that paragraph/section and were checked by
  hand with `live/fi.py`; `mem-result` summary records (#285, #300, #374, #434, #493, #849, …) embed the KAS
  debug-log lines quoted here.
- Debug-log evidence (`memory.*`, `q.converse.dispatch`, `session.creditSplit.reported`) is KAS's own log
  under the probe HOME, not the wire.
- Model behaviour (which tool it calls, how many records extraction writes) varies run to run; counts of
  records and credits are single-run observations.
- The env-var leg guessed values and looked only at client-observable surface in a one-turn session.
- Redaction: grep for JWT/`arn:aws`/token fields over `live/` (non-tmp) and the new probes is clean; the
  64-hex identity directory name (a hash of the user id, STATIC) and the plan/usage numbers from
  `_kiro/account/getUsage` remain in captures — mention before publishing them.
- Copies for the tree: `experiments/conductor-spike/kas-{memory-flow-cfgset,memory-device-import,memory-veto,memory-override,memory-extraction-billing,leads,live-sweep,live-workflow-gateon}-3.12.0.jsonl` (untrimmed copies of the live/ captures).
