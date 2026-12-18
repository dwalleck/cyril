# kas-core lane: kiro-cli 3.12.0 audit, KAS 0.66.91 (3.1.0) -> 0.66.176 (3.12.0)

Status: COMPLETE (static). Every row is STATIC; nothing from Kiro was executed (no kiro-cli, no node). Carves:
`~/.local/share/kiro-research/kas-carves/<ver>/node_modules/@kiro/agent/`. Twelve distinct KAS bundles diffed in order
.91 (3.1.0) -> .95 (3.2.0) -> .102 (3.2.1, 3.3.0) -> .111 (3.4.0) -> .119 (3.5.0) -> .127 (3.6.0) -> .127-hotfix.1 (3.6.1 = 3.6.2,
same sha256) -> .145 (3.7.1-3.8.2) -> .153 (3.9.0) -> .159 (3.10.0-3.10.2) -> .168 (3.10.3-3.11.1) -> .176 (3.12.0). All are
`0.66.x`. **3.7.0 was not carved**: anything bisected to ".145 (3.7.1)" may have first shipped in 3.7.0.
"Counts" are occurrences per bundle in that order, written `91=a .. 176=b` or `a -> b @.NNN` (first bundle where it changes).
cyril HEAD for every `file:line`: f9b31531 (paths relative to `crates/cyril-core/src/protocol/`).

## Summary

1. Routes: `_kiro/*` literals 137 -> 178 (+41, 0 removed). One new `sessionUpdate` variant (`compaction_update`, capability-gated),
   one new `session_info_update` kind (`session_index_update`). Standard ACP method set unchanged (21 = 21). Nothing cyril sends was removed.
2. Memory is no longer dark. The rollout gate is gone at .145 (`memory_internal_enabled` / `memory_external_enabled` flags deleted;
   `isMemoryEnabled` is now "true unless the client opted out"). What decides a session is a per-device choice (`memoryMode`,
   `memoryReflection`, `cloudMemory`) with shipped default `disabled`, so a cyril session still gets no native memory unless the
   user chose it in Kiro, or cyril sends `settings.memory`. `_kiro/memory/*` grew import / previewImport / export / getImportPrompt.
3. Model changes cyril can see without opting in: `initialize` now answers `protocolVersion: 1` instead of echoing the client's
   (.168), plus new `agentCapabilities._meta.kiro` keys; four new configOptions ("Approve for me", session tools, "Kiro reviewer",
   "Memory reflection"); AgentSettings zod keys 61 -> 74.
4. New KAS env vars: `ACP_WS_AUTH_TOKEN`, `KIRO_SESSION_AWARENESS_READS`, `KIRO_MCP_IDLE_LIMIT_MS`, `KIRO_FEATURE_TURN_TIMESTAMPS`,
   `KIRO_FEATURE_COMPACTION_1M_DEFAULT_PERCENT` and five more `KIRO_FEATURE_*`; ten removed. `KIRO_DEFAULT_SETTINGS` and
   `KIRO_NO_HYPERLINKS` (named in the feed) are 0 hits in every KAS bundle: host/TUI.
5. New launch surface: `--workspace-trust=trusted|untrusted` (.127), `--auth=host-callback` + `--host-control=ipc` (.127),
   `--home-dir` already present; the `--sandbox*` argv family was replaced. cyril passes none of them, so it runs trusted.
6. No P1 found statically. Proposed issues: memory route/settings refresh (fold into cyril-0na7 / cyril-q8gq), hook trigger map
   (fold into cyril-zmji), `--workspace-trust` (fold into cyril-mq15), `KIRO_MCP_IDLE_LIMIT_MS` + protocolVersion note (cyril-hg2x).

## Deltas

Columns: item | first version (kiro-cli / KAS) | gate / default | direction | evidence | cyril | issue.
All evidence STATIC. cyril verdicts: HANDLED / DROPPED (arrives, ignored) / NOT-SENT (KAS never sends it to cyril, or cyril never sends it).
Common cyril anchors: unknown ext notification -> `None` at `convert/kiro.rs:542` (fenced by the test at `convert/mod.rs:683`);
unknown agent->client request -> `method_not_found` at `kas/callbacks.rs:484` and `client.rs:281`; capability declaration
`engine.rs:140-163` (only `openExternalUrl`, `hooks`, fs/terminal flags); spawn argv `kas/discovery.rs:365-368`.

### Routes

| item | first | gate / default | direction | evidence (counts) | cyril | issue |
|---|---|---|---|---|---|---|
| `_kiro/contentCollection/settings_changed` | 3.2.0 / .95 | none | C->A notify, `{contentCollection:{enabled, isContentCollectionOptIn?}}` | `FDi="_kiro/contentCollection/settings_changed",$Di=E.object({contentCollection:LDi})` 0 -> 1 @.95 | NOT-SENT | no |
| `_kiro/memory/import`, `export`, `getImportPrompt` | 3.2.0 / .95 | until .145 UI-gated by `isMemoryImportEnabled` (flags default false); ungated from .153 | C->A request | see Memory | NOT-SENT | fold cyril-0na7 |
| `_kiro/memory/previewImport` | 3.9.0 / .153 | none | C->A request | `previewImport` 0 -> 7 @.153 | NOT-SENT | fold cyril-0na7 |
| `_kiro/permissions/presets/{list,add,remove}` | 3.2.1 / .102 | advertised in `extensionMethods` | C->A request | `"_kiro/permissions/presets/add":a(e=>this.permissionRequestHandlers.presetReferencesApi().add(e)` | NOT-SENT | no |
| `_kiro/permissions/presets/stores` | 3.4.0 / .111 | same | C->A request | same handler table | NOT-SENT | no |
| `_kiro/mcp/elicitation/pending` | 3.4.0 / .111 | multi-client relay (observer clients) | A->C notify | set diff `.111` | DROPPED if it arrives (`convert/kiro.rs:542`) | lead L7 |
| `_kiro/mcp/elicitation/respond` | 3.4.0 / .111 | client opts in with `_meta.kiro.mcpElicitationRespond:true` (0 -> 1 @.111) | C->A request `{sessionId, askId, toolCallId, action: accept\|decline\|cancel, content?}` | set diff | NOT-SENT; cyril answers the older `_kiro/mcp/elicitation` request at `kas/callbacks.rs:367` | cyril-0yme (exists) |
| `_kiro/mcp/identityProvider/{signIn,signOut}` | 3.4.0 / .111 (feed 3.5.0 "Organization sign-in for MCP servers") | none | C->A request, no params | set diff | NOT-SENT | no |
| `_kiro/job/moveToBackground` | 3.5.0 / .119 (feed 3.9.0 background jobs) | advertised unconditionally from .168 (`background_execution` flag removed) | C->A request | `"_kiro/job/moveToBackground":a(e=>this.handleJobMoveToBackground(e)` | NOT-SENT | P3 candidate, see Leads L5 |
| `_kiro/session/recordRelationship` | 3.5.0 / .119 | advertised | C->A request (session-link graph, multi-client) | `"_kiro/session/recordRelationship":a(e=>ync(e,{graph:this.sessionRelationshipGraph` | NOT-SENT | no |
| `_kiro/session/recap` | 3.6.0 / .127 | advertised; `sessionLive` class | C->A request | `"_kiro/session/recap":a(e=>this.sessionRecapHandler.handleRecap(e),"_kiro/session/recap")` | NOT-SENT | fold cyril-5anx |
| `_kiro/environment/{create,update,stop,resume,delete}_sandbox` | 3.6.0 / .127 | only when a persistent sandbox source is configured (`...this.persistentSandboxSource!==void 0?ica:[]`) | C->A request | set diff | NOT-SENT | no |
| `_kiro/environment/changed` | 3.6.0 / .127 | handshake flag `environmentChanges` | A->C notify | `declaresKiroFlag` literal set +`environmentChanges` @.127 | NOT-SENT (flag undeclared, `engine.rs:140-163`) | no |
| `_kiro/codeReview/{get,list}` | 3.7.1 / .145 (feed 3.8.1 `/review`) | `agentCapabilities._meta.kiro.codeReview` (settings.codeReview, catalog `codeReview`) | C->A request | set diff | NOT-SENT | cyril-j4mt (exists) |
| `_kiro/codeReview/changed` | 3.7.1 / .145 | code review enabled | A->C extNotification | set diff | DROPPED (`convert/kiro.rs:542`) if enabled | cyril-j4mt |
| `_kiro/gateway/{setKey,removeKey}` | 3.7.1 / .145 | advertised | C->A request (API-key store) | set diff | NOT-SENT | no |
| `_kiro/mcp/oauth/{setClientSecret,clearClientSecret}` | 3.7.1 / .145 (feed 3.10.1) | client declares `secretStorage`; then result carries `mcpOAuthClientSecret:true` (0 -> 1 @.145) | C->A request | `...this.resolvedCapabilities.secretStorage?["_kiro/mcp/oauth/setClientSecret","_kiro/mcp/oauth/clearClientSecret"]:[]` | NOT-SENT | no |
| `_kiro/inAppNotifications/changed` | 3.9.0 / .153 | flag `in_app_notifications` default false AND handshake flag `inAppNotifications` | A->C notify `{notifications:[..]}` | flags matrix | NOT-SENT | no |
| `_kiro/mcp/callTool`, `cancelCallTool` | 3.9.0 / .153 (feed 3.11.1 "MCP App views") | capability `mcpApps` (resolveCapabilities key @.145) | C->A request; cancel `{sessionId, callId}` | set diff | NOT-SENT | no |
| `_kiro/compaction/select` | 3.10.3 / .168 | client declares `_meta.kiro.compactionSelect` | **A->C request**; reply union below | `WHn="_kiro/compaction/select",GHn=15e3,vDi=6e4` | NOT-SENT (undeclared); if sent, `method_not_found` `kas/callbacks.rs:484` | no |
| `_kiro/toolbox/address` | 3.10.3 / .168 | remote sandbox only | A->C request `{sessionId}` | set diff | NOT-SENT | no |
| `_kiro/events/status` | 3.12.0 / .176 | session has MCP event sources or `eventSubscriptions` | A->C extNotification `{sessionId, sources, subscriptions?}` | `e.extNotification("_kiro/events/status",{sessionId:e.sessionId,...r})` | DROPPED (`convert/kiro.rs:542`) | no |
| `_kiro/events/unsubscribe` | 3.12.0 / .176 | advertised | C->A request | `"_kiro/events/unsubscribe":a(e=>this.handleEventsUnsubscribe(e)` | NOT-SENT | no |
| `sessionUpdate: "compaction_update"` | 3.10.3 / .168 | sent only if the client declares `clientCapabilities.session.compaction` or `_meta.kiro.compactionUpdates:true` (0 -> 1 @.168) | A->C `session/update` | `return{sessionUpdate:"compaction_update",compactionId:t,status:e,...n!==void 0&&n!==""&&{summary:[{type:"text",text:n}]}}` | NOT-SENT (undeclared). Never declare it without modelling it: an unknown typed variant hard-fails `SessionUpdate` deserialization (`convert/mod.rs:496-578` has no arm) | no |
| `session_info_update` kind `session_index_update` | 3.2.0 / .95 | session awareness tools | A->C | `case"session_index_update":return{};` in `legacyFields` | DROPPED at `convert/kas.rs:822` (`_ => None`) | no |

`_kiro/compaction/select` reply (zod, .176): `kDi=E.discriminatedUnion("mode",[E.object({mode:E.literal("decline")}),E.object({mode:E.literal("select"),decisions:E.array(KEc),kasSummary:E.boolean().optional(),note:E.string().optional()}),`
... `E.object({mode:E.literal("summary"),summary:E.string()})])` with `KEc=E.object({id:E.string().min(1),action:E.enum(["keep","truncate","drop"])})`.

Standing coverage of the 30 `session_info_update` kinds: cyril models `display_error` (`convert/kas.rs:628`), `hook_update` (:668),
`turn_completion` (:687), `turn_start` (:694), `turn_end` (:695), `context_usage` (:698), `steering_queued` (:761),
`steering_injected` (:769), `steering_cleared` (:800); the other 21 fall to `_ => None` (:822). No kind was removed 3.1.0 -> 3.12.0,
so no HANDLED arm went stale. `recap` stays DROPPED (cyril-5anx).

### Models

| item | first | gate / default | direction | evidence | cyril | issue |
|---|---|---|---|---|---|---|
| `initialize` result `protocolVersion` is the constant 1 | 3.10.3 / .168 (feed: "`kiro-cli acp` answers `initialize` correctly") | none | A->C | `protocolVersion:e.protocolVersion` 1 -> 0 @.168; now `return{protocolVersion:z$n,agentCapabilities:{` with `z$n=1` | HANDLED by the ACP crate; relevant to cyril-hg2x (KAS used to echo whatever the client sent) | note on cyril-hg2x |
| `agentCapabilities._meta.kiro` +`strictSessionLoad` (.111), +`autoMoveToBackground` (present by .153; first bundle not bisected), +`sharedModelPicker` (.145), +`mcpOAuthClientSecret` (.145, conditional), +`codeReview` (.145), +`codeReviewDecisions`, `sessionSandbox` (.168) | as listed | none | A->C | `_meta:{kiro:{checkpoints:!0,sessionList:!0,policyNotifications:!0,strictSessionLoad:!0,autoMoveToBackground:!0,codeReview:u,codeReviewDecisions:!0,extensionMethods:[` | DROPPED (cyril reads none of these) | no |
| `extensionMethods` list: job methods no longer flag-gated; +recap, recordRelationship, session/delete, session/rename, presets x4, gateway x2, events/unsubscribe | .102-.176 | none | A->C | same quote; old gate was `...this.buildFeatureConfigRegistry().get(Hn.UNIVERSAL_BACKGROUND_TOOL)?["_kiro/job/cancel","_kiro/job/output"]:[]` | DROPPED | no |
| `clientCapabilities._meta.kiro` keys read by `resolveCapabilities`: +`approveForMeOption` (.102), +`subagentSessions` (.127), +`mcpApps`, `sharedModelPicker` (.145); `booleanConfigOptions` existed only in .95 | as listed | all optional, absent = off | C->A | `models.txt` | NOT-SENT (`engine.rs:140-163`) | no |
| handshake flags (`declaresKiroFlag`): +`environmentChanges` (.127), +`inAppNotifications` (.153), +`compactionUpdates` (.168) | as listed | absent = off | C->A | `models.txt` | NOT-SENT | no |
| `session/new` + `session/load` `_meta.kiro`: +`localSandbox` (.168), +`eventSubscriptions` (.176) | as listed | optional | C->A | `eventSubscriptions:E.unknown().optional(),createdReason:q1t.optional().catch(void 0)` ... `localSandbox:E.boolean().optional().catch(void 0)` | NOT-SENT | no |
| `session/prompt` `_meta.kiro` keys | unchanged 8 = 8 | | | `models.txt` | n/a | no |
| per-frame `_meta.kiro.X` reads: +`kind`, `reverted` (.102), +`job` (.111), -`editedCommand` (.119), +`filter`, `shownAfter` (.127), +`compactionSelect`, `localSandbox`, `mcpApp` (.168), +`eventDelivery` (.176) | as listed | | both | `models.txt` | NOT-SENT / DROPPED | no |
| configOption "Approve for me" | 3.2.1 / .102 (feed 3.6.2 adds the prompt option) | needs `approveForMeOption` capability for the permission-prompt option | A->C `config_option_update` | `models.txt` cfgnames | HANDLED generically (`convert/mod.rs:554`) | cyril-zfoo (exists) |
| configOption "Session messaging" (.119), generalized to session tools (messaging/awareness/cloud/local/conductor) by .176 | as listed | catalog rows `sessionTools*` | A->C | `sessionTools:E.object({awareness:Fd.optional(),messaging:Fd.optional(),cloud:Fd.optional(),local:Fd.optional(),conductor:Fd.optional()})` | HANDLED generically | no |
| configOption "Code review" (.145) renamed "Kiro reviewer" (.153) | 3.7.1 / 3.9.0 | catalog `codeReview` | A->C | cfgnames | HANDLED generically | cyril-j4mt |
| configOption "Memory reflection" (`memoryReflection`, select on/off) | 3.4.0 / .111 | present once the session's memory choice is decided | A->C; writable with `session/set_config_option` | `memoryReflection` 1 -> 13 @.111 | HANDLED generically (shows up as a config option); no dedicated UI | fold cyril-0na7 |
| AgentSettings zod keys 61 -> 74 | per key | all optional | C->A (`_meta.kiro.settings`) | `settings.txt`; +contentCollection (.95), +codeReview (.145), +local, localSessions{maxChildren,maxDepth}, isContentCollectionOptIn (.159), +compaction.instructions, -backgroundExecution (.168), +approveForMe{breakerConsecutiveSteps,breakerTotalBlocks,lastLineVerdict}, sessionTools.conductor (.176); -unifiedAgent (.127) | NOT-SENT for every new key. cyril's table is `kas/settings.rs:76-86` + defaults `:92-97`; it still sends `subagentOrchestration` and `todoList`, which are not zod keys (catchall accepts them) | cyril-53qx family; fold cyril-q8gq |
| `settings.compaction` = `{enabled, autoCompactionThreshold 0..80, excludePercent, excludeMessages, instructions <=4000 chars}` | `autoCompactionThreshold` pre-exists (.91 = 39 hits; 3.3.0 only surfaced it in `/settings`); `instructions` .168 | default threshold 80 (`k1t=0,LKe=80,qI=LKe`) | C->A | `KHn=sJ({autoCompactionThreshold:ADi.optional(),excludePercent:E.number().min(0).max(100).optional(),excludeMessages:E.number().min(0).optional(),instructions:FKe.optional()})` | NOT-SENT. Feed 3.8.1 says `kiro-cli acp` now applies `cli.json` compaction + tool-search settings: that is the Rust launcher marshalling, which cyril's direct `node` spawn bypasses | P3 candidate: marshal `chat.compaction*` / toolSearch keys (check cyril-6s21) |
| configuration catalog rows 44 -> 53 | per row | | `_kiro/configuration/state` | `catalog.txt`: +sessionToolsAwareness (.95), +sessionToolsCloud (.111), -unifiedAgent (.127), +codeReview (.145), +localSessionsMaxChildren, localSessionsMaxDepth, sessionToolsLocal (.159), +approveForMeBreaker{ConsecutiveSteps,TotalBlocks}, approveForMeLastLineVerdict, sessionToolsConductor (.176) | NOT-SENT (cyril does not declare `configurationState`) | no |
| `_kiro/configuration/set` writable list | memory rows .111; model picker rows .145 | signed-in user required | C->A `{krn, value, layer}` | `E.object({krn:E.string(),value:E.unknown(),layer:E.string()})`; writable: memoryMode@user-local, memoryReflection@user-local, cloudMemory@user-synced, modelFallback@user-synced, modelPickerHidden, modelPickerOrder@user-synced | NOT-SENT | fold cyril-0na7 |
| memory list param `workspaceRoots[]` | 3.10.3 / .168 | optional | C->A | `badWorkspaceRoot` 0 -> 1 @.168 | NOT-SENT | fold cyril-0na7 |
| hook wire (client-hosted, the model cyril uses) | unchanged | | | request still `{hookId,hookName,command,sessionId,userPrompt,operationId,...u!=null?{timeout:u}:{}}`; wire trigger enum still the 7 values `preToolUse, postToolUse, promptSubmit, agentStop, preTaskExecution, postTaskExecution, sessionStart` (same in .91 and .176) | HANDLED (`kas/callbacks.rs:90-108`) | no |

### Env vars

Method: every `process.env.X` / `<obj>.env.X` / `env["X"]` read (87 -> 89 distinct names) plus every quoted `KIRO_*`-shaped literal,
because feature-flag overrides are read indirectly through a name table (`EnvFeatureConfigProvider`).

| variable | first | what it does / default | evidence | cyril | issue |
|---|---|---|---|---|---|
| `ACP_WS_AUTH_TOKEN` | 3.4.0 / .111 (feed 3.5.0 "`kiro-cli serve` requires the bearer token") | bearer token every ws-transport connection must present; read once then deleted from the environment; must match `^[A-Za-z0-9\-._~+/]{32,}=*$`; unset = no check | `D$n=process.env.ACP_WS_AUTH_TOKEN;delete process.env.ACP_WS_AUTH_TOKEN;` 0 -> 3 @.111 | NOT-SENT (cyril uses stdio) | no |
| `TMPDIR` | 3.4.0 / .111 | added to the macOS sandbox profile's writable folders | env census `+TMPDIR` | n/a | no |
| `KIRO_SESSION_AWARENESS_READS` | 3.2.0 / .95 | `direct` or (default) `cached` read mode for the session-awareness tools | `N=PZt(process.env[IZt])` -> `sessionAwarenessReadMode:N`; 0 -> 1 @.95 | NOT-SENT | no |
| `KIRO_MCP_IDLE_LIMIT_MS` | 3.12.0 / .176 (feed: "MCP tool calls ... fail after a long silence instead of hanging") | idle limit for an MCP tool call; defaults http 300000 ms, stdio 1800000 ms | 0 -> 1 @.176 | NOT-SENT; a long silent MCP tool now fails by default | watch item, P4 |
| `KIRO_FEATURE_TURN_TIMESTAMPS` | 3.10.3 / .168 | values `prepend` or `wrap`; flag `turn_timestamps` default off | 0 -> 1 @.168 | NOT-SENT | no |
| `KIRO_FEATURE_COMPACTION_1M_DEFAULT_PERCENT` | 3.12.0 / .176 | `40`, `60` or `80`; anything else is logged and ignored; default 80 | `r==="40"||r==="60"||r==="80"?Number(r):(w.warn("featureConfig.env.unparsable",{variable:n,expected:"40|60|80"}),kS)` | NOT-SENT | no |
| `KIRO_FEATURE_MCP_OAUTH_KIRO_CALLBACK_ENABLED` | 3.10.3 / .168 | `true`/`false`; flag default false | flags matrix | NOT-SENT | no |
| `KIRO_FEATURE_IN_APP_NOTIFICATIONS_ENABLED` | 3.9.0 / .153 | flag default false | flags matrix | NOT-SENT | no |
| `KIRO_FEATURE_MODEL_PICKER_ENABLED` | 3.7.1 / .145 | flag default false | flags matrix | NOT-SENT | no |
| `KIRO_FEATURE_SANDBOX_ORG_SETTINGS_ENABLED`, `KIRO_FEATURE_SANDBOX_UNIFIED_RULES_ENABLED` | 3.4.0 / .111 | flag default false, **true from .145** | flags matrix | NOT-SENT | no |
| sandbox child env scrub list | 3.7.1 / .145 | not read: names stripped from sandboxed children | `WRr=["NODE_OPTIONS","NODE_PATH","ELECTRON_RUN_AS_NODE","NODE_USE_ENV_PROXY","BUN_OPTIONS","NODE_V8_COVERAGE","NODE_DEBUG"]` | n/a | no |
| remote-sandbox proxy names `https_proxy, HTTPS_PROXY, http_proxy, HTTP_PROXY, no_proxy, NO_PROXY` | 3.10.3 / .168 | read from the remote sandbox's `/proc/1/environ`, not from KAS's own env | `tdc="/proc/1/environ",l0t=["https_proxy","HTTPS_PROXY","http_proxy","HTTP_PROXY"]` | n/a | no |

Removed (name -> last bundle): `KIRO_C2S_TOOL_TIMEOUT_MS` (.95), `KIRO_FEATURE_SESSION_TITLE_LLM_ENABLED` (.119),
`KIRO_FEATURE_CONSOLIDATE_DISCLOSURES_ENABLED`, `KIRO_FEATURE_MEMORY_EXTERNAL_ENABLED` (.127h1), `KIRO_FEATURE_KIRO_CREW_ORIGIN_ENABLED`,
`KIRO_FEATURE_MEMORY_IMPORT_FEATURE_{INTERNAL,EXTERNAL}_ENABLED`, `KIRO_FEATURE_MEMORY_QUALITY_ENABLED` (.145),
`KIRO_FEATURE_GATEWAY_ATTESTATION_ENABLED` (.153), `KIRO_FEATURE_BACKGROUND_EXECUTION_ENABLED` (.159).
Not env vars although shaped like them (answer markers / enum members): `KIRO_CONFINED`, `KIRO_SNAPSHOT_STORE`, `KIRO_STR_REPLACE`,
`KIRO_TEXT_WINDOW`, `KIRO_CREW`, `KIRO_VSCODE`, `KIRO_EXPLORE`.
Unchanged and still relevant to memory: `KIRO_MEMORY_EXTRACTION_IDLE_DEBOUNCE_MS` (1 = 1), `KIRO_FEATURE_MEMORY_SYNC_ENABLED`,
`KIRO_MACHINE_TOKEN` (4 -> 5 @.111), `KIRO_TRUST_CLASSIFIER_MODE`, `KIRO_DISABLE_RECAP`, `KIRO_HOME`.
Zero hits in all twelve bundles: `KIRO_DEFAULT_SETTINGS`, `KIRO_NO_HYPERLINKS` (host / TUI lanes).

CLI argv (not env, same launch surface): `getCliArg` set .91 `activity-file, auth, cloud-config-endpoint, control-plane-endpoint, endpoint,
execution-environment, home-dir, region, remote-sessions-endpoint, sandbox, sandbox-allow-write, sandbox-network-mode, sandbox-rootfs,
test-traffic, token-path, transport` -> .176 drops the four `sandbox*` names from that reader (sandbox argv is parsed by a
separate function, `kdc(UI,u)`) and adds `host-control`. `--workspace-trust` is parsed from raw argv by `readWorkspaceTrustCliArg`.
Auth modes .176: `Mfc=["user","machine","acp-callback","host-callback"]` (`host-callback` 0 -> 10 @.127).

### Flags

Registry 40 -> 48 keys (`flags/matrix.txt`). Trap 38/39 applied: defaults read per bundle; no hard-coded override found at the entry point.

| flag | change | default |
|---|---|---|
| `memory_internal_enabled`, `memory_external_enabled` | **removed @.145** (were `all` / `true`) | n/a: memory is no longer rollout-gated |
| `memory_migration_internal_v2_enabled`, `memory_migration_external_enabled` | added @.145 | `disabled` / false |
| `memory_import_feature_{internal,external}_enabled` | added @.95; consumer `isMemoryImportEnabled` removed @.153; keys remain, unread | false |
| `memory_quality_enabled` | unchanged; env override removed @.153 | true |
| `memory_sync_enabled`, `memory_sync_{internal,external}_enabled` | unchanged | false / `disabled` / false |
| `sandbox_org_settings`, `sandbox_unified_rules` | added @.111; **default false -> true @.145** | true |
| `gateway_attestation_enabled` | added @.145 false; **true @.159**, env override removed | true |
| `model_picker` | added @.145 | false |
| `in_app_notifications` | added @.153 | false |
| `mcp_oauth_kiro_callback_enabled` | added @.168 | false |
| `turn_timestamps` | added @.168 | off |
| `compaction_1m_default_percent` | added @.176 | 80 (`{default:80,accepts:a(t=>t===40||t===60||t===80,"accepts")}`) |
| `trust_classifier_call_timeout_ms`, `_breaker_consecutive_steps`, `_breaker_total` | added @.176 | 8000 / 3 / 20 |
| `kiro_crew_origin` | added @.111, removed @.153 | |
| `session_title_llm`, `system_prompt_migration`, `unified_agent_enabled` | removed @.127 | |
| `consolidate_disclosures` | removed @.145 | |
| `background_execution` | removed @.168 (background jobs unconditional) | |

Feature-config source order is unchanged: `Mss=["governance","env","client","session","experiment"]`.

### Other

| item | first | evidence | cyril | issue |
|---|---|---|---|---|
| Workspace trust reaches KAS as an argv flag | 3.6.0 / .127 (feed 3.9.0 documents it for `kiro-cli acp`) | `readWorkspaceTrustCliArg` 0 -> 1 @.127; no flag => `{workspaceTrusted:!0}`; `--workspace-trust=untrusted` => false; bare flag, repeat, or other value => startup refusal. `workspaceTrusted` 90 -> 120. The hook-service factory returns no-op handlers when either of its two gate arguments is false (`if(!e||!n)return _sd()`; that the second is workspace trust is INFERENCE from the adjacent `...UntrustedWorkspace` label), and per feed untrusted skips workspace config, Agent Plugins with hooks, user-level MCP servers and cloud sessions | NOT-SENT: argv at `kas/discovery.rs:365-368` has no trust flag, so every cyril session is trusted | fold cyril-mq15 (this is the lever its prompt needs) |
| Hook triggers: +`PermissionRequest`, +`SubagentStop` | 3.4.0 / .111 (SubagentStop announced 3.6.0) | `"PermissionRequest"` 0 -> 14 @.111, `"SubagentStop"` 0 -> 11 @.111; enum `Op` now `SessionStart, SessionEnd, Stop, SubagentStop, PreToolUse, PermissionRequest, PostToolUse, PreTaskExec, PostTaskExec, PreCompact, PostCompact, UserPromptSubmit, PostFileCreate, PostFileSave, PostFileDelete, Manual` | DROPPED by cyril's hosted registry: `wire_trigger` at `kas/hooks.rs:638-646` maps only `UserPromptSubmit, Stop, PreToolUse, PostToolUse, SessionStart` and returns `None` for the rest | fold cyril-zmji (hooks v2) |
| PreToolUse hooks can rewrite inputs | 3.4.0 / .111 | `updatedInput` 0 -> 32 @.111; hook stdout `hookSpecificOutput.{permissionDecision, permissionDecisionReason, updatedInput}` parsed by KAS: `updatedInput:o.data.updatedInput}:{decision:"deny",reason:"Hook returned invalid structured tool output."}` | KAS parses stdout itself, so cyril only has to relay `output` + `exitCode` verbatim; whether the client-hosted path applies `updatedInput` is unproven | lead L4 |
| PermissionRequest hook answers a prompt | 3.4.0 / .111 | embedded help: `{"hookSpecificOutput":{"decision":{"behavior":"allow"}}}` ... `Use behavior "deny" with optional "message" to refuse; no decision preserves the user prompt.` | not reachable through cyril's 7-trigger wire | cyril-zmji |
| UserPromptSubmit can block | 3.7.1 / .145 (feed 3.7.0) | `UserPromptBlockedError` 0 -> 2 @.145 | unproven on the hosted path | lead L4 |
| PostToolUse findings / `additionalContext` | 3.10.3 / .168 | `additionalContext` 7 -> 13 @.168; help text `{"decision":"block","reason":"The file is not valid JSON"} gives the model a finding; it does not undo or block the tool.` | same | lead L4 |
| SessionStart/SessionEnd `session_type` matcher | 3.12.0 / .176 | `session_type` 2 -> 14 @.176; `if(typeof t=="object")return{source:JSON.stringify(t),regex:void 0,sessionTypes:[t.session_type].flat()}` | cyril's hook file parser predates object matchers | cyril-zmji |
| Agent Plugin `hooks.json` | 3.9.0 / .153 | `hooks.json` 0 -> 8 @.153 | not modelled | no |
| Memory extraction relabelled an auxiliary call | 3.5.0 / .119 | `ownCallKind="auxiliary"` 0 -> 1 @.119 | n/a | see Memory |
| externals | by .176 | `externals.json`: -`node:sqlite`, +`tree-sitter-go`, +`tree-sitter-rust`, +`entrypointSha256` | n/a | no |
| Auth: `--auth=host-callback` + `--host-control=ipc` | 3.6.0 / .127 | `k0t==="host-callback"&&F$n!=="ipc"&&QF("Host callback authentication requires --host-control=ipc.")`; host control needs ws transport and no `KIRO_API_KEY` | NOT-SENT; cyril stays on `--auth=acp-callback` (`kas/discovery.rs:368`), still in the valid list | no |

Not analysed here (other lanes or untraced): workflow engine, sandbox internals (`sandbox.json` `fsMode`, seccomp), telemetry
defaults (no flag default changed: `kuts_telemetry` true = true), cloud / remote-session routing, MCP OAuth internals.

## Memory

Read this as discovery, not only compatibility. Everything below is STATIC from the .176 bundle unless a version is given.
cyril today: no reference to `_kiro/memory` or `memoryConfig` anywhere under `crates/` (grep = 0), and `kas/settings.rs:76-86`
has no memory row. So cyril neither turns native memory on nor off; it inherits whatever the signed-in user's device choice is.

### 1. What changed since 3.1.0 (timeline)

| bundle (kiro-cli) | change | evidence |
|---|---|---|
| .95 (3.2.0) | `_kiro/memory/{import,export,getImportPrompt}`; flags `memory_import_feature_*` (false) gate only the TUI affordance via `isMemoryImportEnabled` | `isMemoryImportEnabled` 0 -> 1 @.95 |
| .111 (3.4.0) | per-session memory **choice** model (`SessionMemoryDecision`, origins request / optOut / device / defaults / parent); settings importer + one-time migration `deviceMemory-v1`; catalog items `memoryMode`, `memoryReflection`, `cloudMemory`; configOption "Memory reflection"; the IDE's four choices | `optsOutOfMemory` 0 -> 1, `memoryDeciding` 0 -> 4, `kiroAgent.memory` 0 -> 1, `useWithoutLearning` 0 -> 1, `cloudMemory` 0 -> 33, `origin:"parent"` 0 -> 1 (all @.111) |
| .119 (3.5.0) | internal-cohort default (read_write + reflection); persisted `memoryToolProfile`; extraction tagged `ownCallKind="auxiliary"` | `internal-memory-default` 0 -> 1 @.119 |
| .127 (3.6.0) | persisted `cloudLearnings` ("off") | `cloudLearnings` 0 -> 24 @.127 |
| .145 (3.7.1; feed 3.8.0) | **rollout gate removed**; migration `deviceMemory-v2`; sync surfaced | `resolveMemoryRolloutValue` 1 -> 0, `memory_internal_enabled` 2 -> 0, `deviceMemory-v2` 0 -> 9 (all @.145) |
| .153 (3.9.0) | `_kiro/memory/previewImport`; import/export ungated ("work for every user") | `previewImport` 0 -> 7, `isMemoryImportEnabled` 1 -> 0 @.153 |
| .168 (3.10.3) | `list` accepts `workspaceRoots[]` | `badWorkspaceRoot` 0 -> 1 @.168 |

Unchanged since .91 (so not deltas, but still undocumented in cyril): `memories.db` SQLite store, `memory_quality` usage table,
list sort/cursor/usage, `_kiro/memory/{getSyncStatus,sync,syncStatus,changed}`, the `memory-extraction` sub-agent, `Memory is not enabled.`

### 2. The gate, and how a bare ACP client turns memory on or off

- Gate (.176): `isMemoryEnabled` returns false only when `userOptIn === false`, else true. `resolveMemoryEnabled` passes
  `userOptIn:false` only for a *legacy* choice source whose handshake settings opt out; `optsOutOfMemory` = the settings object
  has its own key `userMemoryOptIn` and that entry is not enabled (`{enabled:false}`).
- Choice (`chooseSessionMemory`), first match wins:
  1. **request**: `session/new` (or `initialize`) `_meta.kiro.settings.memory` present -> used as given.
  2. **optOut**: `userMemoryOptIn:{enabled:false}` -> mode `disabled`.
  3. **device**: waits for the signed-in user's settings (`whenUserSettingsStated("sessionStart")`), then catalog `memoryMode` /
     `memoryReflection`; origin `device` when a layer other than `kiro-agent-defaults` decided, else `defaults`.
  4. no signed-in user ("unnamed") -> default.
  Shipped default `Pye = {mode:"disabled", reflection:false}`. Internal cohort defaults to read_write + reflection.
  `KIRO_MACHINE_TOKEN` auth uses the account source: `cloudMemory` on => `{mode:"read_write",reflection:true}`.
- Schema of the request knob: `settings.memory` = `{mode, reflection}.partial().strict()` with
  `mode` in `E.enum(["disabled","read_only","read_write"])`. Unknown keys inside `memory` are a validation error, and an invalid
  `memory` falls back to the default (`if(r.errors.some(({key:s})=>s==="memory"))return{...Pye}`).
- Policy derived per session (`deriveMemoryPolicy(gate, cfg, permission)`): disabled or permission deny => everything off;
  otherwise `injectIndex:true, toolEnabled:true, allowWrites: mode==="read_write", autoExtraction: read_write && reflection &&
  permission==="allow"`. The permission is the `context` capability on resource `memory` in the agent's V3 `permissions`.
- Read-back: `session/new` / `session/load` results carry `_meta.memoryConfig` once decided (pre-existing); a `config_option_update`
  then offers `memoryReflection`. While the device choice is still resolving, memory RPCs fail with `memoryDeciding`.

So, for cyril:
- **Force off** for a session: send `_meta.kiro.settings.memory = {"mode":"disabled"}` on `session/new` (session-scoped settings
  are read from `session/new`, not only `initialize`), or `userMemoryOptIn:{enabled:false}` in handshake settings (cyril-q8gq).
- **Force on**: `{"mode":"read_write","reflection":true}`. `read_only` injects the index and offers the tool without writes.
- **Leave alone** (today's behaviour): the user's device choice applies, default disabled. This is the change from 3.1.0, where a
  non-internal account was off regardless: a user who picked "use and create automatically" in Kiro's `/memories` now also
  gets memory injection, the `memory` tool and background extraction inside cyril sessions.
- Persisted device choice (write path): `_kiro/configuration/set {krn:"krn:::setting/memoryMode", value, layer:"user-local"}`
  (same for `memoryReflection`; `cloudMemory` at `user-synced`). Refusals: `locked` / `notGranted` (-32602), `unavailable` (-32000,
  also when nobody is signed in).

### 3. The "four" and "three" memory choices

Four (3.4.0), as the IDE setting `kiroAgent.memory` that KAS's importer understands: `useAndLearn` = read_write + reflection on,
`useWithoutLearning` = read_write + reflection off, `useOnly` = read_only, `off` = disabled. The CLI's own keys in `cli.json`:
`memory.enabled` (bool), `memory.mode`, `memory.reflection`. KAS reads those client files itself (`SettingsImporter`):
kiro-ide `<appData>/Kiro/User/settings.json`, kiro-cli `<userConfigDir>/settings/cli.json`, and migrates once into
`<userConfigDir>/identities/<sha256(userId)>/settings/kiro-agent.json` as `{memoryMode, memoryReflection, migrations:[..]}`
(file-watched; merge rule for v2 is higher-wins). "Three choices" (3.8.0) is not a KAS concept: the KAS value space is still the
3-value `mode` plus a boolean `reflection`, with sync as a separate `cloudMemory` item. The three-row presentation is a TUI
composition: **not confirmed in this lane, TUI lane to answer**.

### 4. Method set (.176) and exact shapes

Requests (client -> agent): `list, get, create, update, delete, import, previewImport, export, getImportPrompt, getSyncStatus, sync`.
Pushes (agent -> client): `_kiro/memory/syncStatus` (per-handshake notify), `_kiro/memory/changed` `{total, counts:{byType, byScope}}`
(extNotification to every live client; DROPPED by cyril at `convert/kiro.rs:542`).
`list/get/create/update/delete` require memory enabled for the caller (`Memory is not enabled.`); `import/previewImport/export`
use a separate controller that does **not** call `requireMemoryEnabled`; `getSyncStatus/sync` are transient/local-only.

- `list` params `{sessionId?, limit 1..1000 (default 100), cursor (base64url), scopes[], memoryTypes[], query (<=200 chars),
  sort: createdAt|updatedAt|accessCount|useCount|lastUseAt, sortDirection: asc|desc, workspaceRoots[] (absolute; .168)}`
  -> `{memories:[{id, memoryType, scopes, title, summary, createdAt, updatedAt, unresolvedConflict?, usage?{accessCount,
  lastAccessAt?, useCount, lastUseAt?}, _meta?{kiro:{cloudState}}}], nextCursor?, scopeLabel?, total, counts:{byType, byScope}}`.
  Scopes: `Global`, `workspace:<name>`, `repo:<provider>/<owner>/<name>`. Types: `USER_PREFERENCE`, `SEMANTIC`.
  "Shows how often Kiro used each one" (3.8.0) is the pre-existing `usage` object, newly rendered by the TUI.
- `get` `{id | title}` -> `{memory:{.. + content}}`. `create` `{memoryType, scopes, title, summary, content, unresolvedConflict?}`
  -> `{id, memory?}`. `update` `{id | title, memoryType?, newTitle?, summary?, content?, unresolvedConflict?}` -> `{memory?}`.
  `delete` `{id | title}` -> `{id, title}`. Error codes seen: `missingField, storeFull, badScope, badMemoryType, noUpdateFields,
  titleNotFound, ambiguousTitle, unknownId, badWorkspaceRoot, memoryDeciding, userPending`.
- `import` `{content}` (JSONL text; <= 10 MiB, <= 5000 lines, non-empty; pulls sync first) ->
  `{totalLines, added:[{line, memoryType, scope, title, sourceTitle?, id}], duplicates:[{line, title, sourceTitle?, scope,
  duplicateOfId, duplicateOfTitle}], skipped:[{line, reason: validation|duplicate_in_file|quota|secret_blocked|needs_repo_path|
  unsupported_scope, detail}], failed:[{line, reason:"parse_error", detail}]}`.
  Line schema: `{memoryType (trimmed, upper-cased), scope (1..300), title (<=200), summary (<=2000), content (non-blank),
  sourceContent? (<=2048)}`; titles are slugified; stored with `metadata:{importSource:"jsonl", sourceTitle?}`.
- `previewImport` (.153): same params and result without writing (`added` rows carry no `id`).
- `export` `{}` -> `{format:"jsonl", content, recordCount}`; each line `{id, memoryType, scope, scopes, title, summary, content,
  metadata, createdAt, updatedAt}`.
- `getImportPrompt` -> `{prompt}`: a fixed prompt asking another assistant to emit importable JSONL (<= 1000 lines).
- `getSyncStatus` -> status union; `sync` requires memory enabled and forces a pull.
  Status zod: `notStarted | resolving | off | unavailable{reason: notSignedIn|teamKey|notEntitled|identityUnknown} |
  suspended{reason: forbidden|backendSignal, lastSyncAt?} | syncing{lastSyncAt?} | synced{lastSyncAt, pending} |
  failed{reason: sync|storage, lastSyncAt?, pending}`.

### 5. Sync (cloud memory)

Wanted when memory is enabled, mode is not `disabled`, and `cloudMemory` is in force (catalog item, shipped default `off`,
org ceiling `cloud_memory.enabled`). Experiment flags `memory_sync_{internal,external}_enabled` / `memory_sync_enabled` still default
off; `KIRO_FEATURE_MEMORY_SYNC_ENABLED=true` locks `cloudMemory` on. Backend commands `PutMemory / GetMemory / ListMemoryChanges /
DeleteMemory`. Refresh points: session start, session load, 2000 ms after an account write. A session whose cloud store
refuses its own writes skips extraction (`"cloudClosed"`).

### 6. Storage

`<userConfigDir>/memories/memories.db` (shared/legacy) and per user `<userConfigDir>/identities/<sha256(userId)>/memories/memories.db`;
legacy rows are onboarded through a `VACUUM INTO` snapshot `memories.onboarding-snapshot-<uuid>.db` (`sync_state.doc.legacyOnboarded`).
Tables: `memories(id, memory_type, scopes, title, summary, content, why, how_to_apply, session_id, metadata, created_at,
updated_at, ..)`, `memory_scopes(memory_id, scope)`, `sync_state(id=1, doc)`, `memory_quality(memory_id, access_count,
last_access_at, observed_use_count, last_observed_use_at, last_observed_use_session_id, tracking_started_at, rev_number,
observed_use_weight)`. `KIRO_HOME` relocates all of it (cyril-d7ve), so an isolated probe home has an empty store.

### 7. Hidden model calls (cost)

- **Background extraction** after a turn when `autoExtraction` is true: sub-agent `memory-extraction`, definition class
  `MemoryExtractionDefinition`, `titlePrompt:"Memory extraction"`, `nested:!0, skipHooks:!0`, spawned with the **parent's model**
  (`model:t.model`), `autonomyMode:"Autopilot"`, `subAgentPresentation:"background"`, only the `memory` tool runnable, at most
  `eGr=4` model turns, auto-compaction disabled, replaying the parent's messages as context. Instruction opens
  `This is a background memory-extraction task. Maintain memory; do not continue the user's original task.`
  Skip reasons logged as `memory.extraction.skipped`: throttled (too few new messages), `ineligible-source`, `no-workspace-path`,
  `no-tool-snapshot`, `no-memory-tool`, `extraction-in-flight`, `permissionNotAllowed`, `cloudClosed`, `context-over-budget`.
  A newer extraction aborts an older one for the same session (`memory.extraction.superseded`).
- **Use reporting** when `memory_quality_enabled` (default true): the same extraction run is asked to end with
  `{"usedMemories":[]}` (at most 4 references) and KAS credits `observed_use_count`; that is where the `useCount` in `list` comes from.
- Billing visibility: extraction is `ownCallKind="auxiliary"` (.119). Whether its credits appear in the parent's
  `turn_completion` metering is not answerable statically -> lead L3.
- Index injection: enabled memory injects a session-start memory index into the prompt (`injectIndex`), i.e. context tokens
  on every session even when nothing is written.

### 8. The `memory` tool (model-facing)

Tool id `memory`, title `Memory`; two description profiles chosen per session and persisted as `memoryToolProfile`:
`legacy` and `local-content-edit` (.119; adds `contentEdit` on `update`, picked when the session's store placement is the local
one). Validation extends the schema with `summary` / `filter` aliases (`Lwd=X8r.schema.extend({summary:E.string().nullable().optional(),filter:E.string().nullable().optional()})`).
New titles must be letters, digits and hyphens. Writes are quota-limited in extraction (`memoryWriteQuotaEnabled:!0`).

### 9. Sub-agents and workflows

Child sessions resolve with origin `parent`: they inherit the parent's `memoryConfig` and `memoryConfigSource`
(`memory.policy.parentResolved`), and a parent permission deny withholds the index (`withholdMemoryIndexUnderParentDeny`, 1 = 1).
Workflow steps receive the launching session's memory config. Extraction itself runs at `subExecutionDepth + 1` and is excluded
from hooks.

### 10. Not established in this lane

- Agent-file `memory.*` keys: not traced (the only agent-file lever confirmed is the `context`/`memory` permission above).
- Whether `_kiro/memory/list` works for a session-less cyril call when the choice is `disabled` (expected `Memory is not enabled.`
  only on opt-out; on plain `disabled` the gate is true, so list may succeed) -> lead L1.
- The TUI's "three choices" mapping (TUI lane).

## Unreleased / dark candidates

| candidate | gate | default | evidence |
|---|---|---|---|
| Model picker (hidden models / custom order), `modelPickerHidden` + `modelPickerOrder` settings, capability `sharedModelPicker` | flag `model_picker` / `KIRO_FEATURE_MODEL_PICKER_ENABLED` | false | flags matrix @.145; feed 3.9.0 ships the TUI picker, so the flag may gate only the shared (synced) half |
| In-app notifications push | flag `in_app_notifications` + handshake flag `inAppNotifications` | false | flags matrix @.153 |
| Turn timestamps injected into prompts | flag `turn_timestamps` (`prepend` / `wrap`) | off | 0 -> 1 @.168 |
| MCP OAuth through a Kiro-hosted callback | flag `mcp_oauth_kiro_callback_enabled` | false | flags matrix @.168 |
| Client-driven compaction (`_kiro/compaction/select`, `compaction_update`) | client capability only | off unless declared | `.168`; no feed line mentions it |
| Memory migration v2 | flags `memory_migration_internal_v2_enabled` / `memory_migration_external_enabled` | `disabled` / false | `.145`; v1 migration runs otherwise |
| Cloud memory sync | catalog `cloudMemory` + `memory_sync_*` flags | off | feed 3.8.0 announces sync, yet every static default is off: backend-entitled rollout |
| Conductor session tool | `settings.sessionTools.conductor`, catalog `sessionToolsConductor` | unset | `.176`; no feed line |
| Local sessions limits (`localSessions.maxChildren/maxDepth`) and `localSandbox` | settings / `session/new` meta | unset | `.159` / `.168` |
| MCP event subscriptions (`eventSubscriptions`, `_kiro/events/*`, `eventDelivery`) | `session/new` meta + MCP servers exposing event sources | unset | `.176`; no feed line |
| Approve-for-me breaker tuning (`trust_classifier_*`, `approveForMe.*`) | flags + settings | 8000 ms / 3 / 20 | `.176` |
| Host-callback auth / supervised agent (`--auth=host-callback`, `--host-control=ipc`, Remote SSH supervisor) | argv | off | `.127`; no feed line |

## Leads for the live lane

Positive control for every lead: the same probe on 3.1.0 (KAS .91) or with the handshake field omitted. Isolate with `HOME=<tmp>`
plus a real data dir per the audit skill; memory probes need a signed-in user or they resolve as "unnamed" -> default disabled.

- **L1 memory default for a bare client.** `initialize` with cyril's normal capabilities, `session/new` with no memory settings.
  Read `result._meta.memoryConfig` and the first `config_option_update`. Expect `{mode:"disabled",reflection:false}` on a fresh
  home; expect the user's choice on the real home. Then call `_kiro/memory/list {}`: expect either rows or `Memory is not enabled.`
- **L2 request override.** `session/new` `_meta.kiro.settings.memory = {"mode":"read_write","reflection":false}`; expect
  `_meta.memoryConfig` to echo it, a `memoryReflection` configOption with `currentValue:"off"`, and the `memory` tool in the tool
  list. Negative: `{"mode":"read_write","bogus":1}` should fall back to disabled (strict schema). Control: `{"mode":"disabled"}`.
- **L3 extraction cost.** With `{"mode":"read_write","reflection":true}`, run two short turns that state a durable preference;
  watch for a background `memory-extraction` execution after `turn_end`, `_kiro/memory/changed {total, counts}`, and compare
  `turn_completion` metering / `_kiro/account/getUsage` before and after. Signal wanted: is the auxiliary call billed and is it
  visible on any frame cyril models.
- **L4 hooks through cyril's hosted registry.** A `.kiro/hooks` PreToolUse hook printing
  `{"hookSpecificOutput":{"permissionDecision":"allow","updatedInput":{..}}}`: does the tool run with the rewritten input when the
  hook is executed via `_kiro/hooks/executeHook` (cyril path) as it does natively? Same for `UserPromptSubmit` printing
  `{"decision":"block"}` and a `PermissionRequest` hook (expected: never fires under cyril, `kas/hooks.rs:638-646`).
- **L5 background jobs.** Long `execute_bash`; send `_kiro/job/moveToBackground {sessionId, ..}` and observe which frames carry the
  job card (`_meta.kiro.job`); confirm cyril's tool-call rendering survives a job that outlives the turn.
- **L6 workspace trust.** Spawn `node acp-server.js .. --workspace-trust=untrusted` in a folder with `.kiro/hooks`, an agent and
  an `mcp.json`; expect `acp.workspace_trust.resolved {workspaceTrusted:false}` in the log, no workspace hooks/MCP, and the
  stderr notice the feed describes. Control: no flag. Malformed (`--workspace-trust untrusted`) must refuse startup.
- **L7 elicitation relay.** With cyril's current handshake, confirm an MCP elicitation still arrives as the `_kiro/mcp/elicitation`
  request and that `_kiro/mcp/elicitation/pending` is not also sent to a sole client.
- **L8 protocolVersion.** Send `initialize` with cyril's literal; expect `protocolVersion: 1` in the result on 3.12.0 versus an echo
  on <= 3.10.2.
- **L9 recap.** `_kiro/session/recap {sessionId}` after two turns; expect a `recap` kind and/or a result text. Control:
  `KIRO_DISABLE_RECAP=1`.
- **L10 MCP idle limit.** `KIRO_MCP_IDLE_LIMIT_MS=5000` with a stdio MCP tool that sleeps 10 s: expect a failed tool call naming
  the silence; control without the variable (limit 1800000 ms).

## Proposed issues (none filed; tracker untouched)

| proposal | priority | existing issue to fold into |
|---|---|---|
| Refresh native-memory design note: gate removed, device choice inherits into cyril sessions, exact `settings.memory` knob, import/export/preview routes, hidden extraction call | P2 | cyril-0na7 (controls), cyril-q8gq (`userMemoryOptIn` row), cyril-s21o (its "dark behind AB_MEMORY_EXTERNAL" premise is now false), cyril-l4e7 |
| Pass `--workspace-trust=untrusted` when the user declines trust | P2 | cyril-mq15 |
| Hosted hook registry drops `PermissionRequest`, `SubagentStop`, `SessionEnd`, compaction triggers and object matchers | P3 | cyril-zmji, cyril-2adk |
| Marshal `cli.json` compaction + tool-search settings (the launcher now does, cyril's direct spawn does not) | P3 | cyril-6s21, cyril-q8gq |
| Background jobs: render job cards, offer move-to-background | P3 | none found |
| `/recap` on KAS via `_kiro/session/recap` | P3 | cyril-5anx |
| MCP idle limit awareness (`KIRO_MCP_IDLE_LIMIT_MS`) | P4 | none found |
| Note: KAS answers `protocolVersion: 1` from 3.10.3 | note | cyril-hg2x |

## Changelog reconciliation

One row per feed line (422 lines, 21 feeds), generated by `static-kas-core-recon-3.12.0.py` (first matching keyword rule wins;
a row saying "not traced" means the line is KAS-side but this lane did not locate its code). Rows pointing at a section were
checked by hand against that section.

| ver | type | feed line | where |
|---|---|---|---|
| 3.2.0 | added | Choose to run one more iteration or finish a workflow loop that ran out of iterations | not in my lane (workflow / spec lane) |
| 3.2.0 | added | `Ctrl+]` or `/diagram` opens a Mermaid diagram too wide for the terminal in a full-screen viewer | not in my lane (TUI/host) |
| 3.2.0 | added | Sign-in to MCP servers that accept only client metadata documents, such as Tableau's hosted MCP | KAS-side MCP; not individually traced in this lane |
| 3.2.0 | changed | Autonomous mode tells you that workflows don't run there instead of passing the request on | not in my lane (workflow / spec lane) |
| 3.2.0 | changed | File search no longer lists files reachable only through a symlink into an ignored folder | KAS-side tools; not traced in this lane |
| 3.2.0 | fixed | `--agent-engine` help and engine settings descriptions now name v3 as the default instead of v2 | not in my lane (TUI/host) |
| 3.2.0 | fixed | After you stop a turn with a custom agent, the agent no longer carries on the stopped task | not in my lane (TUI/host) |
| 3.2.0 | fixed | Bundled workflow steps fall back to another model when their pinned model is not offered | not in my lane (workflow / spec lane) |
| 3.2.0 | fixed | `Ctrl+Y` and `/copy` on Windows fall back to `clip.exe` when PowerShell fails or times out | not in my lane (TUI/host) |
| 3.2.0 | fixed | Drag-selection copy on Windows and Linux tries the next clipboard tool when one fails | not in my lane (TUI/host) |
| 3.2.0 | fixed | Expanded `/context` scrolls with the arrow keys in fullscreen when its file list outgrows the screen | not in my lane (TUI/host) |
| 3.2.0 | fixed | File search no longer slows down in workspaces with a broken symlink or a symlink loop | KAS-side tools; not traced in this lane |
| 3.2.0 | fixed | `kiro-cli acp` now warns when it ignores an unrecognized `acp.agentEngine` setting | host lane (Rust launcher for `acp`); KAS side not traced |
| 3.2.0 | fixed | Large tool outputs stay readable to the agent after `/rewind` or `/tangent` | not in my lane (TUI/host) |
| 3.2.0 | fixed | Running all spec tasks no longer marks a task done when its sub-agent hit the turn limit | not in my lane (workflow / spec lane) |
| 3.2.0 | fixed | [V2] Subagents no longer keep calling the summary tool after delivering their result | not in my lane (v2 engine, out of scope) |
| 3.2.0 | security | Spec review screen no longer prints escape sequences from spec files | not in my lane (workflow / spec lane) |
| 3.2.0 | security | [V2] Shell commands prefixed with `XDG_CONFIG_HOME` or `HOME` now ask for approval | not in my lane (v2 engine, out of scope) |
| 3.2.1 | added | Output details in `/settings` with collapsed, lean, default, and full presets and subagent sections | KAS-side sub-agents; not traced (capability `subagentSessions` @.127 noted in Models) |
| 3.2.1 | changed | File-write approvals show the complete diff instead of a capped preview | KAS-side permissions; not traced (presets routes noted in Deltas/Routes) |
| 3.2.1 | changed | Finished searches in scrollback keep their result count but no longer list the first file names | not in my lane (TUI/host) |
| 3.2.1 | changed | `read` tool calls show the file lines they returned under the call | not in my lane (TUI/host) |
| 3.2.1 | changed | Shell, search, and generic tool output now hangs off the tool call's corner | not in my lane (TUI/host) |
| 3.2.1 | changed | Show thinking moved from `/settings` Display to Output details | not in my lane (TUI/host) |
| 3.2.1 | changed | Two or more consecutive finished tool calls fold into one summary row, expandable with Ctrl+O | not in my lane (TUI/host) |
| 3.2.1 | changed | Workspace trust and trust-all startup screens show the same full-size ghost as the chat home | not in my lane (TUI/host) |
| 3.2.1 | fixed | `/model fallback` settings work with the current agent | KAS-side model fallback; flags unchanged (`model_fallback_*` true = true); not traced further |
| 3.2.1 | fixed | `/tools` lists only the tools your MCP servers provide | KAS-side MCP; not individually traced in this lane |
| 3.2.1 | fixed | A logged-out `kiro-cli chat` with no terminal prints the login hint instead of starting a sign-in | host lane (auth); KAS auth modes in Deltas/Env argv note |
| 3.2.1 | fixed | A rejected workflow plan stays visible in the main chat | not in my lane (workflow / spec lane) |
| 3.2.1 | fixed | Agent no longer pauses for seconds when a permissions file changes in a long-running session | KAS-side permissions; not traced (presets routes noted in Deltas/Routes) |
| 3.2.1 | fixed | Asking for a spec task by its number now finds the right task | not in my lane (workflow / spec lane) |
| 3.2.1 | fixed | Config files on Windows network drives keep live-reloading | not in my lane (TUI/host) |
| 3.2.1 | fixed | Disabled workflow commands say how to re-enable them | not in my lane (workflow / spec lane) |
| 3.2.1 | fixed | File search keeps its results when ripgrep reports a partial error | not in my lane (TUI/host) |
| 3.2.1 | fixed | First launch of a new version no longer leaves a stray "Preparing V3..." line above the welcome | not in my lane (TUI/host) |
| 3.2.1 | fixed | `kiro-cli login` at a terminal on a Linux host with no graphical session uses the device flow | host lane (auth); KAS auth modes in Deltas/Env argv note |
| 3.2.1 | fixed | Login with `--license pro`, `--identity-provider` and `--region` no longer fails with "No region was given" | not in my lane (TUI/host) |
| 3.2.1 | fixed | Permission approval cards keep their full details when a session is reloaded | KAS-side permissions; not traced (presets routes noted in Deltas/Routes) |
| 3.2.1 | fixed | Skills loaded in a session stay available after the conversation is summarized | KAS-side skills loader; not traced (`.agents` literal 95 -> 105) |
| 3.3.0 | added | `/copy last N` copies the latest N messages, prompts and replies alike, labeled You and Kiro | not in my lane (TUI/host) |
| 3.3.0 | added | `/copy N` copies the Nth-latest response, so `/copy 2` copies the one before the latest | not in my lane (TUI/host) |
| 3.3.0 | added | Configurable context usage threshold for automatic compaction in `/settings` → Compaction | Deltas/Models (`settings.compaction.autoCompactionThreshold`, pre-existing key) |
| 3.3.0 | added | Tasks delegated with `invoke_sub_agent` are readable inline and in the agent monitor | KAS-side sub-agents; not traced (capability `subagentSessions` @.127 noted in Models) |
| 3.3.0 | changed | `/model` sort and edit controls now open with Up from the top of the list, leaving Tab for model settings | not in my lane (TUI/host) |
| 3.3.0 | changed | A stalled workflow session reloads after an agent restart without resending your message | not in my lane (workflow / spec lane) |
| 3.3.0 | fixed | `--no-interactive` runs apply the effort `chat.modelDefaults` saves for the model they select | not in my lane (TUI/host) |
| 3.3.0 | fixed | `--resume` opens the last conversation instead of a newer empty local session | not in my lane (TUI/host) |
| 3.3.0 | fixed | `--trust-tools` in a `--no-interactive` session accepts V2 tool names, `@server` and `*` patterns | not in my lane (TUI/host) |
| 3.3.0 | fixed | `/memories` no longer shows a previous record's read error after you select another record | not in my lane (TUI panel) |
| 3.3.0 | fixed | `/model` fallback and edit-models pages label their search line, keeping the cursor off the screen edge | KAS-side model fallback; flags unchanged (`model_fallback_*` true = true); not traced further |
| 3.3.0 | fixed | A completed `/goal` no longer dismisses a replacement goal's status | not in my lane (workflow / spec lane) |
| 3.3.0 | fixed | Cancelling a voice recording no longer discards another recording's transcript | not in my lane (TUI/host) |
| 3.3.0 | fixed | Drag-copy with mouse capture no longer reports "Copied" when the selection did not reach the system clipboard | not in my lane (TUI/host) |
| 3.3.0 | fixed | Session switches keep the latest conversation connected with its own tool and context panels | not in my lane (TUI/host) |
| 3.3.0 | fixed | The `Grep` tool row shows a cut-off search result as truncated instead of as an extra file | not in my lane (TUI/host) |
| 3.3.0 | removed | The `/sessions` and `/copy` hints no longer appear under the prompt | not in my lane (TUI/host) |
| 3.3.0 | security | Upgrading an agent no longer widens its `allowedCommands` or `web_fetch.trusted` allowlist | KAS-side permissions; not traced (presets routes noted in Deltas/Routes) |
| 3.4.0 | added | Agent hooks can rewrite a tool call's inputs before it runs | Deltas/Other (hooks: `updatedInput`, `PermissionRequest`, .111) |
| 3.4.0 | added | Agent hooks can answer a tool call's permission prompt | Deltas/Other (hooks: `updatedInput`, `PermissionRequest`, .111) |
| 3.4.0 | changed | `/memories` config offers four memory choices, from use and create automatically to off | Memory 3 (`kiroAgent.memory` four values, .111) |
| 3.4.0 | changed | `--cloud --resume` continues your newest cloud session in `--no-interactive` runs too | KAS-side remote/cloud sessions; out of this lane's traced scope |
| 3.4.0 | changed | `--no-interactive --cloud` runs say the servers in your local `mcp.json` are not used | KAS-side MCP; not individually traced in this lane |
| 3.4.0 | changed | Cloud `/knowledge` add and update say the indexed path is inside the cloud sandbox | KAS-side sandbox: flags `sandbox_org_settings` / `sandbox_unified_rules` true @.145; internals not traced |
| 3.4.0 | changed | Cloud sessions hide the commands, subcommands and tips for features they cannot run | KAS-side remote/cloud sessions; out of this lane's traced scope |
| 3.4.0 | changed | Ctrl+C twice in a cloud session asks whether the agent keeps working, as `/quit` does | KAS-side remote/cloud sessions; out of this lane's traced scope |
| 3.4.0 | changed | `/effort` no longer shows a deprecation notice when invoked | not in my lane (TUI/host) |
| 3.4.0 | fixed | New `--no-interactive` sessions now fail when the prompt does not fit the model's context window | KAS-side compaction; only the settings/flag surface traced (Deltas/Models, Flags) |
| 3.4.0 | fixed | Startup no longer replaces a `cli.json` that another tool created while Kiro CLI was starting | not in my lane (TUI/host) |
| 3.4.0 | fixed | `/help` no longer suggests `/guide` when the current engine does not offer it | not in my lane (TUI/host) |
| 3.4.0 | fixed | Headless runs no longer end early when you merge their errors into stdout with `2>&1` | not in my lane (TUI/host) |
| 3.4.0 | fixed | "Compacting conversation..." no longer stays on screen after a turn ends without a compaction result | KAS-side compaction; only the settings/flag surface traced (Deltas/Models, Flags) |
| 3.4.0 | fixed | Agent recovers when a request exceeds the model context window instead of failing the turn | KAS-side compaction; only the settings/flag surface traced (Deltas/Models, Flags) |
| 3.4.0 | fixed | Context usage indicator refreshes after `/compact` | KAS-side compaction; only the settings/flag surface traced (Deltas/Models, Flags) |
| 3.4.0 | fixed | `file_search` stops after 30 seconds and returns partial results instead of hanging on large trees | KAS-side tools; not traced in this lane |
| 3.4.0 | fixed | MCP servers with `oauth` settings in an agent config keep them and can sign in | KAS-side MCP; not individually traced in this lane |
| 3.4.0 | fixed | Search tools honor nested `.gitignore` rules | KAS-side tools; not traced in this lane |
| 3.4.0 | fixed | Search tools refuse to scan your home folder | KAS-side tools; not traced in this lane |
| 3.4.0 | fixed | Going back from a `/tangent` repaints the whole conversation, with its answers instead of `Cancelled` | not in my lane (TUI/host) |
| 3.4.0 | fixed | In fullscreen, `/rewind` no longer shows a stale turn above the forked conversation | not in my lane (TUI/host) |
| 3.4.0 | fixed | `/goal` works without turning on Workflows | not in my lane (workflow / spec lane) |
| 3.4.0 | fixed | `--list-sessions` lists your cloud sessions in their own group, after this directory's sessions | KAS-side remote/cloud sessions; out of this lane's traced scope |
| 3.4.0 | fixed | `--resume` with no session to resume now says so in the TUI | not in my lane (TUI/host) |
| 3.4.0 | fixed | A cloud session with no repository attaches the `./` and `../` files a prompt names | KAS-side remote/cloud sessions; out of this lane's traced scope |
| 3.4.0 | fixed | An unknown `--resume-id` now stops with an error instead of opening an empty session | not in my lane (TUI/host) |
| 3.4.0 | fixed | Typing a command this session hides, such as `/sandbox`, now says why it will not run | KAS-side sandbox: flags `sandbox_org_settings` / `sandbox_unified_rules` true @.145; internals not traced |
| 3.4.0 | fixed | MCP servers honor nested OAuth scopes when top-level scopes are not configured | KAS-side MCP; not individually traced in this lane |
| 3.4.0 | fixed | MCP servers honor the `timeoutMs` connection timeout | KAS-side MCP; not individually traced in this lane |
| 3.4.0 | fixed | Sandboxed commands and MCP servers on macOS can use POSIX semaphores | KAS-side sandbox: flags `sandbox_org_settings` / `sandbox_unified_rules` true @.145; internals not traced |
| 3.4.0 | fixed | `/memories` config shows the memory default a `KIRO_DEFAULT_SETTINGS` file sets, not the built-in one | not in my lane (0 hits in KAS; host/TUI) |
| 3.4.0 | fixed | Agent monitor output stays at the latest content when its pane shrinks | not in my lane (TUI/host) |
| 3.4.0 | fixed | In fullscreen, the scroll-to-bottom pill keeps an accurate new-message count in long conversations | not in my lane (TUI/host) |
| 3.4.0 | security | `@` file suggestions are dropped when a folder is swapped for a symlink during the search | KAS-side tools; not traced in this lane |
| 3.4.0 | security | A failed file read no longer retries without approval as a path in your home folder | KAS-side permissions; not traced (presets routes noted in Deltas/Routes) |
| 3.5.0 | added | Headless run errors name the backend error type, as `errorType`/`retryErrorType` in `stream-json` | not in my lane (TUI/host) |
| 3.5.0 | added | `auth.portalUrl` setting chooses the sign-in portal for `kiro-cli login` | host lane (auth); KAS auth modes in Deltas/Env argv note |
| 3.5.0 | added | Administrators can set the sign-in portal with the `AuthPortalUrl` policy or managed-settings.json | host lane (auth); KAS auth modes in Deltas/Env argv note |
| 3.5.0 | added | `--oauth-client-id` on `kiro-cli mcp add` for servers whose owner issued Kiro a client ID | not in my lane (TUI/host) |
| 3.5.0 | added | Organization sign-in for MCP servers, set up with `kiro-cli mcp idp setup` and used from `/mcp` | Deltas/Routes (`_kiro/mcp/identityProvider/*` .111) |
| 3.5.0 | added | `kiro-cli.exe` file properties on Windows now show description, company, product name and version | not in my lane (TUI/host) |
| 3.5.0 | added | MCP servers from your organization registry that run as Docker images now connect | KAS-side MCP; not individually traced in this lane |
| 3.5.0 | added | Cloud sessions connected to your organization's VPC name it under the input and in `/session-id` | KAS-side remote/cloud sessions; out of this lane's traced scope |
| 3.5.0 | added | `--no-interactive --cloud` runs name the session's VPC connection on stderr or in `stream-json` | KAS-side remote/cloud sessions; out of this lane's traced scope |
| 3.5.0 | changed | Sign-in ignores `auth.portalUrl` and `KIRO_AUTH_PORTAL_URL` when `managed-settings.json` is unreadable | host lane (auth); KAS auth modes in Deltas/Env argv note |
| 3.5.0 | changed | Model availability errors now say how to set a fallback model for that model | KAS-side model fallback; flags unchanged (`model_fallback_*` true = true); not traced further |
| 3.5.0 | changed | The bundled `publish-pr` workflow now recovers a PR the merge queue removed without merging | not in my lane (workflow / spec lane) |
| 3.5.0 | fixed | [V2] Agent no longer hangs when many `preToolUse` hooks run across a batch of parallel tool calls | not in my lane (v2 engine, out of scope) |
| 3.5.0 | fixed | `--mode` now applies to `--no-interactive` runs with no agent; an unoffered mode stops the run | not in my lane (TUI/host) |
| 3.5.0 | fixed | A `--no-interactive --cloud` run refused before its first prompt deletes the sandbox it created | KAS-side sandbox: flags `sandbox_org_settings` / `sandbox_unified_rules` true @.145; internals not traced |
| 3.5.0 | fixed | A headless `--cloud` prompt that names a local file by path now sends the file to the sandbox | KAS-side sandbox: flags `sandbox_org_settings` / `sandbox_unified_rules` true @.145; internals not traced |
| 3.5.0 | fixed | A cloud session refuses an agent or mode it cannot run as unavailable there, with no upgrade hint | KAS-side remote/cloud sessions; out of this lane's traced scope |
| 3.5.0 | fixed | `/sessions rename` now renames a cloud session instead of refusing it as an unknown subcommand | KAS-side remote/cloud sessions; out of this lane's traced scope |
| 3.5.0 | fixed | Logging no longer fails on shared Linux hosts where another user owns `/tmp/kiro-log` | not in my lane (TUI/host) |
| 3.5.0 | fixed | `kiro-cli acp` sessions now start with your `chat.defaultAgent` and `chat.defaultModel` | host lane (Rust launcher for `acp`); KAS side not traced |
| 3.5.0 | fixed | Resuming a V2 or Classic conversation by its id keeps turns added in V3 unless it changed outside V3 | not in my lane (TUI/host) |
| 3.5.0 | fixed | An edited stdio MCP server that holds a port or lock file now restarts instead of failing to spawn | KAS-side MCP; not individually traced in this lane |
| 3.5.0 | fixed | `/spec`: asking to mark a task done updates the task instead of getting a prose reply | not in my lane (workflow / spec lane) |
| 3.5.0 | fixed | An invalid file attachment no longer makes every later prompt in the session fail | KAS-side context assembly; not traced in this lane |
| 3.5.0 | fixed | Re-attaching a corrected file under the same name now sends the new upload, not the old one | not in my lane (TUI/host) |
| 3.5.0 | fixed | Updates no longer install a hidden per-user copy over a Kiro CLI installed for all users on Windows | not in my lane (TUI/host) |
| 3.5.0 | fixed | Enter on a `/model` setting steps its value as in `/settings`, not back to the model list | not in my lane (TUI/host) |
| 3.5.0 | fixed | Switching modes in a cloud session no longer shows a false warning that the switch was undone | KAS-side remote/cloud sessions; out of this lane's traced scope |
| 3.5.0 | fixed | A model request retried after a long wait no longer fails with `Token expired` | not in my lane (TUI/host) |
| 3.5.0 | fixed | A power skill the model read keeps applying after the conversation is summarized | KAS-side skills loader; not traced (`.agents` literal 95 -> 105) |
| 3.5.0 | fixed | A shell command that never confirms it stopped no longer leaves the session stuck | KAS-side tools; not traced in this lane |
| 3.5.0 | fixed | MCP sign-in no longer fails to refresh when the server token endpoint answers with a redirect | KAS-side MCP; not individually traced in this lane |
| 3.5.0 | fixed | Requirements analysis on a bugfix spec now explains that it applies only to feature specs | not in my lane (workflow / spec lane) |
| 3.5.0 | fixed | The first prompt no longer hangs in a home folder that links to cloud storage such as OneDrive | KAS-side remote/cloud sessions; out of this lane's traced scope |
| 3.5.0 | fixed | A cloud session loads again after its sandbox restarts instead of reporting it is held elsewhere | KAS-side sandbox: flags `sandbox_org_settings` / `sandbox_unified_rules` true @.145; internals not traced |
| 3.5.0 | fixed | `/spec` checkpoints now run where `tasks.md` places them instead of after every other task | not in my lane (workflow / spec lane) |
| 3.5.0 | security | Warn when an agent's V2 `toolsSettings` deny has no matching V3 `permissions` deny rule | KAS-side permissions; not traced (presets routes noted in Deltas/Routes) |
| 3.5.0 | security | `kiro-cli serve` requires the bearer token it prints at startup on every connection | Deltas/Env (`ACP_WS_AUTH_TOKEN` .111) |
| 3.5.0 | security | Remote MCP sign-in no longer lets a malicious server obtain a code issued to another app | KAS-side MCP; not individually traced in this lane |
| 3.6.0 | added | Administrators can turn off the V2 agent on a device with `cli_v2.enabled` in `managed-settings.json` | not in my lane (TUI/host) |
| 3.6.0 | added | Startup notes when a stored login takes precedence over `KIRO_API_KEY` | host lane (auth); KAS auth modes in Deltas/Env argv note |
| 3.6.0 | added | Transpose (`Ctrl+T`, `Alt+T`) and word case (`Alt+U`, `Alt+L`, `Alt+C`) keys in text fields | not in my lane (TUI/host) |
| 3.6.0 | added | Notifications section in `/settings` with alert, method and sound controls | not in my lane (TUI/host) |
| 3.6.0 | added | Stable releases include an all-users Windows installer (kiro-cli-x86_64-pc-windows-msvc-system.msi) for administrators w... | not in my lane (TUI/host) |
| 3.6.0 | added | Kiro plays a chime or pulse with each notification, beside the bell or banner | not in my lane (TUI/host) |
| 3.6.0 | added | SubagentStop hooks can ask a subagent to keep working before it finishes | Deltas/Other (`SubagentStop`, literal first @.111) |
| 3.6.0 | added | `/recap` to show a short recap of the conversation so far | Deltas/Routes (`_kiro/session/recap`, .127); trigger-on-focus-loss is TUI |
| 3.6.0 | changed | Tool calls, edits included, show as a short ledger under the agent's reply and fold into one line when the agent moves o... | not in my lane (TUI/host) |
| 3.6.0 | changed | Search boxes and single-line fields in the terminal UI now take the full text editing keys | not in my lane (TUI/host) |
| 3.6.0 | changed | `chat.enableSessionRecap` generates the recap when you leave the terminal, not after every turn; it needs a terminal tha... | Deltas/Routes (`_kiro/session/recap`, .127); trigger-on-focus-loss is TUI |
| 3.6.0 | changed | Tool cards, shell output and thinking blocks no longer repeat a Ctrl+O hint on every row | not in my lane (TUI/host) |
| 3.6.0 | changed | A hook's output over 3,000 characters is saved in full to a file the model can read, not only cut | KAS-side hooks; not individually traced (see Deltas/Other hooks rows) |
| 3.6.0 | changed | `/theme` opens the theme picker without a notice saying it moved to `/settings theme` | not in my lane (TUI/host) |
| 3.6.0 | changed | `/fullscreen` now remembers your choice, so new sessions start fullscreen or inline the way you left it | not in my lane (TUI/host) |
| 3.6.0 | fixed | A local session you switch back to with `/chat` shows its prompts and tool cards again | not in my lane (TUI/host) |
| 3.6.0 | fixed | Startup no longer stalls for seconds when `KIRO_API_KEY` is set alongside a stored login | host lane (auth); KAS auth modes in Deltas/Env argv note |
| 3.6.0 | fixed | `kiro-cli acp` now upgrades V2 agent configs on launch like `kiro-cli chat` | host lane (Rust launcher for `acp`); KAS side not traced |
| 3.6.0 | fixed | Answering a tool approval no longer resets the elapsed time of a parallel tool already running | KAS-side permissions; not traced (presets routes noted in Deltas/Routes) |
| 3.6.0 | fixed | With both a `kiro-cli login` and `KIRO_API_KEY` set, chats now use the login instead of the key | host lane (auth); KAS auth modes in Deltas/Env argv note |
| 3.6.0 | fixed | A thinking indicator no longer flashes after a reply finishes streaming | not in my lane (TUI/host) |
| 3.6.0 | fixed | Colors render correctly inside GNU screen and other terminals that do not pass 24-bit color | not in my lane (TUI/host) |
| 3.6.0 | fixed | Chat prompt input wraps correctly when it spans multiple rows, keeping the cursor where it belongs | not in my lane (TUI/host) |
| 3.6.0 | fixed | MCP sign-ins are no longer lost when two terminals sign in at the same time | KAS-side MCP; not individually traced in this lane |
| 3.6.0 | fixed | Clicking a row in the workflow monitor's scrolled output expands the row under the pointer | not in my lane (workflow / spec lane) |
| 3.6.0 | fixed | Text you drag-select in the agent monitor's output pane now stays put while the agent streams, and is copied when you re... | not in my lane (TUI/host) |
| 3.6.0 | fixed | Resuming a session open in another terminal now exits instead of blocking the chat until you quit | not in my lane (TUI/host) |
| 3.6.0 | fixed | Mermaid flowcharts draw each `subgraph` in its own `direction`, even when links point to it | not in my lane (TUI/host) |
| 3.6.0 | fixed | [V2] `--delete-session` now also removes the session's saved prompt history | not in my lane (v2 engine, out of scope) |
| 3.6.0 | fixed | Tabs, carriage returns or emoji no longer duplicate rows or shift borders in the terminal UI | not in my lane (TUI/host) |
| 3.6.0 | fixed | Files left behind by older versions are now cleaned up at launch instead of lingering for weeks | not in my lane (TUI/host) |
| 3.6.0 | fixed | On macOS and Linux, a killed terminal's sessions stay locked while its agent is still running | not in my lane (TUI/host) |
| 3.6.0 | fixed | Detached `docker run` commands are no longer rejected as long-running shell commands | KAS-side tools; not traced in this lane |
| 3.6.0 | fixed | MCP sign-in can request extra permissions when a server needs them | KAS-side MCP; not individually traced in this lane |
| 3.6.0 | fixed | Older stdio MCP servers start once per connection instead of twice | KAS-side MCP; not individually traced in this lane |
| 3.6.0 | fixed | Reading saved output from the current session no longer asks for extra file access | not in my lane (TUI/host) |
| 3.6.0 | fixed | Resumed sessions preserve the original tool names for subagent calls | KAS-side sub-agents; not traced (capability `subagentSessions` @.127 noted in Models) |
| 3.6.0 | fixed | Fullscreen no longer leaves garbled rows that only a terminal resize cleared | not in my lane (TUI/host) |
| 3.6.0 | fixed | Resizing the terminal in fullscreen no longer copies the screen into iTerm2 scrollback | not in my lane (TUI/host) |
| 3.6.0 | fixed | Shell commands such as `!less` and `!vim` now hand fullscreen back cleanly when they exit | KAS-side tools; not traced in this lane |
| 3.6.0 | fixed | MCP tools receive the empty lists and empty objects the model sent instead of having them dropped | KAS-side MCP; not individually traced in this lane |
| 3.6.0 | fixed | Slow HTTP MCP servers no longer hold up the startup of local stdio MCP servers | KAS-side MCP; not individually traced in this lane |
| 3.6.0 | fixed | A cancelled or denied tool call names the tool instead of a generic "file" | not in my lane (TUI/host) |
| 3.6.0 | fixed | Emptying `mcp.json` now also removes its organization sign-in requirement | KAS-side MCP; not individually traced in this lane |
| 3.6.0 | fixed | The description beside the prompt for commands like `/feedback` is now readable on dark backgrounds | not in my lane (TUI/host) |
| 3.6.0 | fixed | Keys pressed just as a new screen or panel appears are no longer dropped | not in my lane (TUI/host) |
| 3.6.0 | fixed | MCP tools on servers that run tool calls as tasks return their results instead of failing | KAS-side MCP; not individually traced in this lane |
| 3.6.0 | fixed | Background updates no longer leave a full copy of the new binary beside kiro-cli each time a session is killed or exits ... | not in my lane (TUI/host) |
| 3.6.0 | fixed | Mouse text selection now works in `/transcript`, `!less` and other programs opened from fullscreen | not in my lane (TUI/host) |
| 3.6.0 | fixed | With an External IdP login stored next to a Builder ID or social login, `kiro-cli whoami` now names the External IdP log... | host lane (auth); KAS auth modes in Deltas/Env argv note |
| 3.6.0 | fixed | Backspace, Delete and the arrow keys treat an emoji in the prompt as one character instead of leaving `�` | not in my lane (TUI/host) |
| 3.6.0 | fixed | Pressing Esc while Kiro is busy no longer types stray text such as `[6~` or `[41;3R` into the prompt | not in my lane (TUI/host) |
| 3.6.0 | security | Approval cards show control characters in a command or URL escaped instead of hiding them | KAS-side permissions; not traced (presets routes noted in Deltas/Routes) |
| 3.6.0 | security | Terminal links whose target holds a control character are shown as plain text | not in my lane (TUI/host) |
| 3.6.1 | fixed | MCP sign-in works again with identity providers that allow only the `/oauth/callback` redirect path | KAS-side MCP; not individually traced in this lane |
| 3.6.2 | added | Permission prompts offer "Allow once and enable Approve for me" to turn it on for the workspace | Deltas/Models (configOption "Approve for me" .102, capability `approveForMeOption`) |
| 3.6.2 | changed | The lean density preset shows why each tool call runs | not in my lane (TUI/host) |
| 3.6.2 | changed | Esc no longer collapses expanded tool output; Ctrl+O does | not in my lane (TUI/host) |
| 3.6.2 | fixed | Approval and question notifications now work in terminals that don't report focus, such as tmux with focus-events off or... | KAS-side permissions; not traced (presets routes noted in Deltas/Routes) |
| 3.6.2 | fixed | Ctrl+O no longer hides the prompt or leaves a "Viewing detailed tool output" hint | not in my lane (TUI/host) |
| 3.6.2 | fixed | An expired Social login is retried during client setup when its refresh returns HTTP 503, before falling back to `KIRO_A... | host lane (auth); KAS auth modes in Deltas/Env argv note |
| 3.6.2 | fixed | Keys typed while Kiro CLI starts outside tmux or screen no longer go missing or show up as � | not in my lane (TUI/host) |
| 3.6.2 | fixed | A voice helper that fails while Space is held now shows an error notice instead of crashing the TUI to "Something went w... | not in my lane (TUI/host) |
| 3.6.2 | fixed | Calls that roll out of a live tool batch's three rows now fold into its top row, not vanish | not in my lane (TUI/host) |
| 3.7.0 | added | `/sandbox` File mode, set by `fsMode` in `sandbox.json`, now applies to sandboxed commands | KAS-side sandbox: flags `sandbox_org_settings` / `sandbox_unified_rules` true @.145; internals not traced |
| 3.7.0 | added | Terminals that implement the Program Resume Protocol (OSC 7577) can bring back your conversation after they restart | not in my lane (TUI/host) |
| 3.7.0 | added | A `UserPromptSubmit` hook can block a prompt by printing `{"decision":"block"}` and exiting 0 | Deltas/Other (`UserPromptBlockedError` @.145); exit-code detail not traced |
| 3.7.0 | added | Skills that your MCP servers serve are now offered to the agent alongside your own skills | KAS-side MCP; not individually traced in this lane |
| 3.7.0 | changed | [V2] Switching to the Plan agent no longer prints a welcome line | not in my lane (v2 engine, out of scope) |
| 3.7.0 | changed | Faster startup: the first screen no longer waits on theme, tmux and git checks | not in my lane (TUI/host) |
| 3.7.0 | changed | Leaving a session stops work left running in it: workflows pause and compactions end | not in my lane (workflow / spec lane) |
| 3.7.0 | changed | Returning to a session you left asks again for tool permissions granted for that session | KAS-side permissions; not traced (presets routes noted in Deltas/Routes) |
| 3.7.0 | changed | Recovering from a conversation too large for the model is now faster and uses fewer credits | KAS-side compaction; only the settings/flag surface traced (Deltas/Models, Flags) |
| 3.7.0 | changed | A very large write diff may be shown from a faster line match instead of the exact diff | not in my lane (TUI/host) |
| 3.7.0 | fixed | [V2] `tool_search` no longer calls an MCP server's tools missing while the server starts or waits for authorization | not in my lane (v2 engine, out of scope) |
| 3.7.0 | fixed | Session switching keeps the chosen session's tools, panels and repository footer | not in my lane (TUI/host) |
| 3.7.0 | fixed | On macOS and Linux, Ctrl+C at a pre-chat menu, such as the login prompt, no longer hides the cursor | host lane (auth); KAS auth modes in Deltas/Env argv note |
| 3.7.0 | fixed | The `/`, `@` and command option menus shrink to fit short terminals so the prompt stays visible | not in my lane (TUI/host) |
| 3.7.0 | fixed | `kiro-cli settings` `--delete` no longer reports success when the key is set only in the other scope | not in my lane (TUI/host) |
| 3.7.0 | fixed | `kiro-cli settings` rejects non-boolean values for the telemetry and content-sharing opt-outs | not in my lane (TUI/host) |
| 3.7.0 | fixed | `--no-interactive` runs end after the model's reply instead of appending more replies after compaction | KAS-side compaction; only the settings/flag surface traced (Deltas/Models, Flags) |
| 3.7.0 | fixed | [V2] `/chat save <name>` no longer overwrites an existing `<name>.json` without `--force` | not in my lane (v2 engine, out of scope) |
| 3.7.0 | fixed | `/context remove` now reports an error for a path that is not in context instead of claiming it was removed | not in my lane (TUI/host) |
| 3.7.0 | fixed | `/goal clear` cancels the active goal instead of starting a new goal named "clear" | not in my lane (workflow / spec lane) |
| 3.7.0 | fixed | `/tangent ls` keeps each tangent on one line, shortening a long name so `[current]` stays whole | not in my lane (TUI/host) |
| 3.7.0 | fixed | `--no-interactive` runs tell the model it runs in Kiro CLI, not Kiro IDE | not in my lane (TUI/host) |
| 3.7.0 | fixed | Long output from a failing, `Stop` or `SubagentStop` hook is now saved in full for the model | KAS-side hooks; not individually traced (see Deltas/Other hooks rows) |
| 3.7.0 | fixed | MCP tools that return only structured content now pass their result to the model | KAS-side MCP; not individually traced in this lane |
| 3.7.0 | fixed | Shell commands that end in `:<digits>`, such as `docker pull node:22`, are no longer refused | KAS-side tools; not traced in this lane |
| 3.7.0 | fixed | A `UserPromptSubmit` hook that exits with code 2 now stops the prompt before it reaches the model | Deltas/Other (`UserPromptBlockedError` @.145); exit-code detail not traced |
| 3.7.0 | fixed | Resuming with a full session id no longer lists every saved session first | not in my lane (TUI/host) |
| 3.7.0 | fixed | `--cloud --resume-id` accepts a full `sess_<id>` instead of rejecting it as too short | KAS-side remote/cloud sessions; out of this lane's traced scope |
| 3.7.0 | fixed | Typing no longer lags for seconds after startup when many sessions are saved | not in my lane (TUI/host) |
| 3.7.0 | fixed | `/sessions` no longer hides new chats when reopened right after closing | not in my lane (TUI/host) |
| 3.7.0 | fixed | Picking another session while a turn is running is refused with a message instead of switching away | not in my lane (TUI/host) |
| 3.7.0 | fixed | On Windows, the first `!` command in a session no longer holds the screen while finding PowerShell | not in my lane (TUI/host) |
| 3.7.0 | fixed | The sessions dashboard (Ctrl+E) no longer freezes for tens of seconds on a large session store | not in my lane (TUI/host) |
| 3.7.0 | fixed | Menus and panels that size to their content no longer measure at the old terminal width after a resize | not in my lane (TUI/host) |
| 3.7.0 | fixed | A compaction that returns an empty summary now fails instead of staying on `Compacting conversation...` | KAS-side compaction; only the settings/flag surface traced (Deltas/Models, Flags) |
| 3.7.0 | fixed | A workflow that ends during a turn keeps its finished or failed notice after you reopen the session | not in my lane (workflow / spec lane) |
| 3.7.0 | fixed | Output of a running command no longer lags behind when `AWS_CONTAINER_CREDENTIALS_FULL_URI` is set | not in my lane (TUI/host) |
| 3.7.0 | fixed | `Stop` and `SubagentStop` hooks that print a top-level block decision with `hookSpecificOutput` now block | KAS-side hooks; not individually traced (see Deltas/Other hooks rows) |
| 3.7.0 | fixed | Turning on `/sandbox` mid-session no longer blocks every network host, or every command on Windows | KAS-side sandbox: flags `sandbox_org_settings` / `sandbox_unified_rules` true @.145; internals not traced |
| 3.7.0 | fixed | The per-turn credits line no longer shows a Unicode bullet in ASCII mode or with icons off | not in my lane (TUI/host) |
| 3.7.0 | fixed | Showing a write with a diff of thousands of lines no longer freezes the terminal UI for seconds | not in my lane (TUI/host) |
| 3.7.0 | security | [V2] `grep` and `glob` no longer return files inside `deniedPaths` when searching a parent folder, unless all tools are ... | not in my lane (v2 engine, out of scope) |
| 3.7.0 | security | [V2] A `glob` pattern that starts in another folder is now checked against that folder's permissions instead of `path` | not in my lane (v2 engine, out of scope) |
| 3.7.0 | security | MCP servers sandboxed with `mcpSandboxing` can no longer write to protected `~/.kiro` paths | KAS-side sandbox: flags `sandbox_org_settings` / `sandbox_unified_rules` true @.145; internals not traced |
| 3.7.0 | security | On Linux, sandboxed commands can no longer use the D-Bus session bus to run outside the sandbox | KAS-side sandbox: flags `sandbox_org_settings` / `sandbox_unified_rules` true @.145; internals not traced |
| 3.7.0 | security | Organization sandbox settings (required, file mode, network mode) now apply to `/sandbox` | KAS-side sandbox: flags `sandbox_org_settings` / `sandbox_unified_rules` true @.145; internals not traced |
| 3.7.0 | security | Sandboxed shell commands now obey your file permission rules, such as an `fs_write` deny | KAS-side sandbox: flags `sandbox_org_settings` / `sandbox_unified_rules` true @.145; internals not traced |
| 3.7.0 | security | An MCP config that fails to parse no longer copies its contents, such as credentials, into logs | KAS-side MCP; not individually traced in this lane |
| 3.7.1 | added | Skills now load from `skills` in the shared `.agents` folder, at home and in each workspace | KAS-side skills loader; not traced (`.agents` literal 95 -> 105) |
| 3.7.1 | fixed | `/theme` now shows in autocomplete | not in my lane (TUI/host) |
| 3.7.1 | fixed | `/theme auto`, `/theme dark` and `/theme light` now apply that theme directly | not in my lane (TUI/host) |
| 3.7.1 | fixed | Panels opened in a new cloud session no longer select a row above the one clicked in fullscreen | KAS-side remote/cloud sessions; out of this lane's traced scope |
| 3.7.1 | fixed | Clicks after leaving fullscreen, clearing the screen, or resuming with `fg` land on the row clicked | not in my lane (TUI/host) |
| 3.7.1 | fixed | An MCP server's sign-in is no longer revoked after another session refreshed its token | KAS-side MCP; not individually traced in this lane |
| 3.7.1 | fixed | Skills whose front matter values are invalid YAML, such as `argument-hint: [pr] [base]`, now load | KAS-side skills loader; not traced (`.agents` literal 95 -> 105) |
| 3.7.1 | security | In an untrusted workspace, writes to the `skills` folder in `.agents` now ask for approval | Deltas/Other (workspace trust argv, .127) + lead L6; this specific behaviour not traced |
| 3.8.0 | added | `/memories` can sync memories across your signed-in devices and offers three memory choices | Memory 3 + 5 (sync = `cloudMemory`; "three choices" not a KAS concept, TUI lane) |
| 3.8.0 | added | `/memories` imports and exports memories and shows how often Kiro used each one | Memory 4 (import/export routes .95; usage = pre-existing `usage` field) |
| 3.8.0 | fixed | A question or MCP input request that arrives while a session loads is no longer dismissed | Deltas/Routes (elicitation relay `_kiro/mcp/elicitation/{pending,respond}`); fix itself not traced |
| 3.8.1 | added | `/review` asks Kiro to review your branch before you open a pull request; turn it on with Kiro Review (Preview) under Fe... | Deltas/Routes (`_kiro/codeReview/*` .145) + configOption "Kiro reviewer" |
| 3.8.1 | fixed | `kiro-cli acp` now applies the compaction and tool search settings saved in `cli.json` | Deltas/Models (compaction row): launcher marshalling, host lane owns the Rust side |
| 3.8.1 | fixed | Non-interactive runs wait up to `mcp.noInteractiveTimeout` for MCP servers before the first turn | KAS-side MCP; not individually traced in this lane |
| 3.8.1 | fixed | Typing inside tmux no longer lags over SSH from tmux repainting the whole screen on every key | not in my lane (TUI/host) |
| 3.8.1 | fixed | Typing no longer lags while a long reply or a long code block streams | not in my lane (TUI/host) |
| 3.8.1 | fixed | `/sessions` search lists cloud sessions whose title matches, even when many local sessions match | KAS-side remote/cloud sessions; out of this lane's traced scope |
| 3.8.1 | fixed | The drag-copy notice says where the copy went, or how to fix a failed copy in tmux or Terminal.app | not in my lane (TUI/host) |
| 3.8.1 | fixed | Copying inside tmux now reaches the terminal clipboard whatever the tmux `set-clipboard` setting | not in my lane (TUI/host) |
| 3.8.1 | security | [V2] Read-only AWS calls ask for approval when their arguments could redirect them or write a file | not in my lane (v2 engine, out of scope) |
| 3.8.2 | fixed | Bug fixes and stability improvements | not in my lane (TUI/host) |
| 3.9.0 | added | Long shell commands and subagents can keep running as background jobs while you work | Deltas/Routes (`_kiro/job/moveToBackground`; `background_execution` flag removed @.168) + lead L5 |
| 3.9.0 | added | Agent Plugin `hooks.json` handlers now run on `SessionStart`, `UserPromptSubmit`, tool use and `Stop` | Deltas/Other (`UserPromptBlockedError` @.145); exit-code detail not traced |
| 3.9.0 | added | Agent Plugin MCP servers can set Kiro options such as `disabled` in a `dev.kiro` extension | Deltas/Other (`hooks.json` 0 -> 8 @.153); plugin loader otherwise not traced |
| 3.9.0 | added | `oauth.issuer` in `mcp.json` pins an MCP server's sign-in to that authorization server | KAS-side MCP; not individually traced in this lane |
| 3.9.0 | added | `kiro-cli acp` accepts `--workspace-trust` so an ACP client can open a workspace as untrusted | Deltas/Other (workspace trust argv, .127) + lead L6; this specific behaviour not traced |
| 3.9.0 | changed | Redesigned `/model` picker with search, sort and a page to choose which models it lists | Unreleased/dark (`model_picker` flag, `modelPicker*` settings .145); picker UI is TUI |
| 3.9.0 | changed | Ctrl+Z inside a full-screen `!` command now pauses and resumes only that command, not Kiro CLI | not in my lane (TUI/host) |
| 3.9.0 | changed | A `PreCompact` or `PostCompact` hook `matcher` now selects the compaction reason, such as `manual` | KAS-side hooks; not individually traced (see Deltas/Other hooks rows) |
| 3.9.0 | changed | An Agent Plugin 1.1 manifest with a mistyped field now stops the plugin from loading | Deltas/Other (`hooks.json` 0 -> 8 @.153); plugin loader otherwise not traced |
| 3.9.0 | changed | Spec mode no longer starts a subagent for each spec document | not in my lane (workflow / spec lane) |
| 3.9.0 | changed | An Agent Plugin with an invalid `hooks.json` no longer loads, skills and MCP servers included | Deltas/Other (`hooks.json` 0 -> 8 @.153); plugin loader otherwise not traced |
| 3.9.0 | fixed | [V2] MCP tool calls now honor the server's `timeoutMs` instead of waiting forever | not in my lane (v2 engine, out of scope) |
| 3.9.0 | fixed | Windows updates no longer break the install, and sessions say when an update is waiting or failed | not in my lane (TUI/host) |
| 3.9.0 | fixed | `kiro-cli logout` now reports an error when a stored credential cannot be deleted | host lane (auth); KAS auth modes in Deltas/Env argv note |
| 3.9.0 | fixed | In `--no-interactive` runs, the agent is told when a tool is not allowed instead of getting an error | not in my lane (TUI/host) |
| 3.9.0 | fixed | Typing no longer lags while a very long reply streams in the chat | not in my lane (TUI/host) |
| 3.9.0 | fixed | [V2] A prompt sent right after a turn ends no longer reports finished before it runs | not in my lane (v2 engine, out of scope) |
| 3.9.0 | fixed | Improved mouse and clipboard support inside GNU screen | not in my lane (TUI/host) |
| 3.9.0 | fixed | Ctrl+C in `!less`, `!top` or the `/transcript` pager no longer quits Kiro CLI | not in my lane (TUI/host) |
| 3.9.0 | fixed | Starting Kiro CLI inside tmux or GNU screen no longer drops typed keys or shows stray text | not in my lane (TUI/host) |
| 3.9.0 | fixed | Pressing the left arrow in a tool approval prompt no longer declines the tool; Esc still does | KAS-side permissions; not traced (presets routes noted in Deltas/Routes) |
| 3.9.0 | fixed | A temporary token refresh failure no longer signs you out of Builder ID or IAM Identity Center | host lane (auth); KAS auth modes in Deltas/Env argv note |
| 3.9.0 | fixed | If the agent engine exits unexpectedly, the chat restarts it instead of refusing every prompt | not in my lane (TUI/host) |
| 3.9.0 | fixed | Pasted images now show correctly in the prompt and the chat, including resumed sessions | KAS-side context assembly; not traced in this lane |
| 3.9.0 | fixed | Chats opened from the startup `--sessions` or `--resume-picker` list now show agent-started replies | not in my lane (TUI/host) |
| 3.9.0 | fixed | Running tool calls in a folded batch now shimmer in step, also while an approval waits | KAS-side permissions; not traced (presets routes noted in Deltas/Routes) |
| 3.9.0 | fixed | A memory sync choice made in the Kiro IDE on the same machine now reaches Kiro CLI without a restart | Memory 3 (settings importer + file watch on `kiro-agent.json`); mechanism not bisected |
| 3.9.0 | fixed | A message sent while a tool runs no longer makes the agent stop early with a placeholder reply | not in my lane (TUI/host) |
| 3.9.0 | fixed | `/memories` import and export work for every user instead of saying they are coming soon | Memory 1 (`isMemoryImportEnabled` removed @.153) |
| 3.9.0 | fixed | `PreCompact` and `PostCompact` hooks on a manual `/compact` now run for their full `timeout` | KAS-side hooks; not individually traced (see Deltas/Other hooks rows) |
| 3.9.0 | fixed | Quitting while the agent is still stopping no longer lets another terminal open the session early | not in my lane (TUI/host) |
| 3.9.0 | security | `kiro-cli acp` with `--workspace-trust=untrusted` no longer loads Agent Plugins that have hooks | Deltas/Other (`hooks.json` 0 -> 8 @.153); plugin loader otherwise not traced |
| 3.9.0 | security | On Linux, a sandboxed MCP server can no longer read a denied file through a symlinked path | KAS-side sandbox: flags `sandbox_org_settings` / `sandbox_unified_rules` true @.145; internals not traced |
| 3.9.0 | security | Sandboxed commands can no longer write the `.kiro` agents, hooks, workflows and powers folders | KAS-side hooks; not individually traced (see Deltas/Other hooks rows) |
| 3.9.0 | security | Spec task tools refuse a `tasks.md` outside the workspace instead of reading or writing it | not in my lane (workflow / spec lane) |
| 3.10.0 | added | `chat.mouseCapture` setting to leave the mouse to your terminal or tmux | not in my lane (TUI/host) |
| 3.10.0 | added | Double-click selects a word, path or URL and triple-click a row in fullscreen | not in my lane (TUI/host) |
| 3.10.0 | changed | `/fullscreen` notices are shorter and give tmux users selection and scrolling tips | not in my lane (TUI/host) |
| 3.10.0 | changed | `!` commands keep their output intact and run in a live terminal card in fullscreen | not in my lane (TUI/host) |
| 3.10.0 | changed | Upgraded V2 agents keep V2 file rules; a deny with a variable like `$TMPDIR/**` can turn off the tool | KAS-side permissions; not traced (presets routes noted in Deltas/Routes) |
| 3.10.0 | fixed | Long tables no longer repeat rows while they stream, and a cancelled table is marked incomplete | not in my lane (TUI/host) |
| 3.10.0 | fixed | When the sign-in service is down, chat says so instead of asking you to log in again | host lane (auth); KAS auth modes in Deltas/Env argv note |
| 3.10.0 | fixed | A prompt passed on the command line waits up to 30 seconds for MCP servers to connect | KAS-side MCP; not individually traced in this lane |
| 3.10.0 | fixed | The fullscreen `Ctrl+X` tray caps long messages at half the screen | not in my lane (TUI/host) |
| 3.10.0 | fixed | Fullscreen scrolling no longer overshoots on fast wheel bursts | not in my lane (TUI/host) |
| 3.10.0 | fixed | A message typed during a turn no longer reaches the model when a `UserPromptSubmit` hook refuses it | Deltas/Other (`UserPromptBlockedError` @.145); exit-code detail not traced |
| 3.10.0 | fixed | A shell command killed by a signal now shows as failed instead of succeeded | KAS-side tools; not traced in this lane |
| 3.10.0 | fixed | `/rewind` can now go back to a prompt that compaction summarized | KAS-side compaction; only the settings/flag surface traced (Deltas/Models, Flags) |
| 3.10.0 | fixed | Images are no longer sent to models that only accept text | KAS-side context assembly; not traced in this lane |
| 3.10.0 | fixed | Two installed Kiro CLI versions no longer overwrite each other's runtime files | not in my lane (TUI/host) |
| 3.10.0 | security | [V2] `use_aws` rejects `--endpoint-url`, `--ca-bundle` and `--no-verify-ssl` | not in my lane (v2 engine, out of scope) |
| 3.10.0 | security | On Windows, pasting an image runs PowerShell from System32, not one in the current folder | KAS-side context assembly; not traced in this lane |
| 3.10.0 | security | A PowerShell command with a backslash-escaped quote no longer bypasses tool policy | KAS-side tools; not traced in this lane |
| 3.10.0 | security | A repository's git config can no longer run programs outside the sandbox during `/review` | Deltas/Routes (`_kiro/codeReview/*` .145) + configOption "Kiro reviewer" |
| 3.10.0 | security | A sandboxed MCP server can no longer read a denied file through a wildcard rule and a symlink | KAS-side sandbox: flags `sandbox_org_settings` / `sandbox_unified_rules` true @.145; internals not traced |
| 3.10.0 | security | Shell commands that run `export` or set a variable on their own are now checked by tool policy | KAS-side tools; not traced in this lane |
| 3.10.0 | security | Two MCP servers declared with the same URL no longer share or replace each other's OAuth sign-in | KAS-side MCP; not individually traced in this lane |
| 3.10.1 | added | `/mcp` can add, replace or remove an MCP server's OAuth client secret | Deltas/Routes (`_kiro/mcp/oauth/{setClientSecret,clearClientSecret}` .145) |
| 3.10.1 | added | `kiro-cli mcp add --oauth-mode client-credentials` for MCP servers that sign in without a browser | KAS-side MCP; not individually traced in this lane |
| 3.10.1 | added | In jj repositories, the status line shows the change ID and nearest bookmark | not in my lane (TUI/host) |
| 3.10.1 | changed | Thinking and tool calls fold into a row above each answer; `Ctrl+O` shows the latest turn's steps | not in my lane (TUI/host) |
| 3.10.1 | fixed | Pressing a `/settings` toggle twice quickly now changes it twice | not in my lane (TUI/host) |
| 3.10.1 | fixed | `kiro-cli acp` sessions now respect the saved `chat.enableKnowledge` setting | host lane (Rust launcher for `acp`); KAS side not traced |
| 3.10.1 | fixed | cmux, Herdr and other OSC 7501 terminals keep showing Kiro as working while a background job runs | not in my lane (TUI/host) |
| 3.10.2 | changed | ASCII typed at the end of the prompt now appears immediately | not in my lane (TUI/host) |
| 3.10.2 | fixed | Errors in turns the agent starts itself, such as after a background job ends, now show in the chat | not in my lane (TUI/host) |
| 3.10.2 | fixed | Shell escape (`!`) commands that start with `-` or `+` run as commands instead of shell options | not in my lane (TUI/host) |
| 3.10.2 | fixed | `kiro-cli login` shows a readable sign-in code on light backgrounds and prints errors on a new line | host lane (auth); KAS auth modes in Deltas/Env argv note |
| 3.10.2 | fixed | The Workflows row in `/settings` says a change takes effect after a restart | not in my lane (workflow / spec lane) |
| 3.10.2 | fixed | Double-clicks no longer sometimes register as two single clicks | not in my lane (TUI/host) |
| 3.10.2 | fixed | An emoji typed right after Esc then O in the prompt no longer shows as a replacement character | not in my lane (TUI/host) |
| 3.10.2 | fixed | Windows launches reuse the extracted bundled runtime instead of extracting it again each time | not in my lane (TUI/host) |
| 3.10.2 | security | On Windows, system tools and clipboard copy run from System32, never from the current folder | not in my lane (TUI/host) |
| 3.10.2 | security | `kiro-cli crew` installs Kiro Crew without piping a `curl` download into a shell | not in my lane (TUI/host) |
| 3.10.3 | added | `postToolUse` hooks can report findings to the model after a tool call succeeds | Deltas/Other (`additionalContext` 7 -> 13 @.168) |
| 3.10.3 | added | A warning above the prompt and in `/context show` when always-on steering is too large | KAS-side context assembly; not traced in this lane |
| 3.10.3 | changed | Consecutive subagent calls from the model now run in parallel | KAS-side sub-agents; not traced (capability `subagentSessions` @.127 noted in Models) |
| 3.10.3 | changed | Agent `file://` resources can fill half the context window instead of a fixed 100K characters | KAS-side compaction; only the settings/flag surface traced (Deltas/Models, Flags) |
| 3.10.3 | changed | The usage line after each turn is shorter, with plain figures and their units | not in my lane (TUI/host) |
| 3.10.3 | changed | Amazon Q Developer Pro users who reach the monthly limit are pointed to a Kiro subscription | not in my lane (TUI/host) |
| 3.10.3 | fixed | After a cancelled turn, the model sees the partial reply and continues instead of starting over | not in my lane (TUI/host) |
| 3.10.3 | fixed | Stopping a turn cancels the MCP tool call the server is still running | KAS-side MCP; not individually traced in this lane |
| 3.10.3 | fixed | `/clear` no longer leaves earlier prompts on screen | not in my lane (TUI/host) |
| 3.10.3 | fixed | `/hooks` table no longer runs past the edge of a narrow terminal | KAS-side hooks; not individually traced (see Deltas/Other hooks rows) |
| 3.10.3 | fixed | Global hooks fire once, not twice, when `$HOME` is reached through a symlink | KAS-side hooks; not individually traced (see Deltas/Other hooks rows) |
| 3.10.3 | fixed | A permission rule with a long `exclude` list no longer denies every tool call | KAS-side permissions; not traced (presets routes noted in Deltas/Routes) |
| 3.10.3 | fixed | A sandbox deny or ask rule on a wildcard name like `.env.*` no longer hides the whole workspace | KAS-side sandbox: flags `sandbox_org_settings` / `sandbox_unified_rules` true @.145; internals not traced |
| 3.10.3 | fixed | The agent upgrade warning no longer lists kept file rules as missing | not in my lane (TUI/host) |
| 3.10.3 | fixed | Shell commands the agent aims at another folder no longer run in the workspace root by mistake | KAS-side tools; not traced in this lane |
| 3.10.3 | fixed | `grep_search` keeps its matches when a context line is very long | KAS-side tools; not traced in this lane |
| 3.10.3 | fixed | API key sessions use the fallback models the key owner chose | KAS-side model fallback; flags unchanged (`model_fallback_*` true = true); not traced further |
| 3.10.3 | fixed | `kiro-cli login` shows the real error when no Kiro endpoint is reachable, not a no-access message | host lane (auth); KAS auth modes in Deltas/Env argv note |
| 3.10.3 | fixed | `kiro-cli acp` answers `initialize` correctly and keeps image data that comes with a `uri` | Deltas/Models (`protocolVersion` constant 1 @.168); image-`uri` half not traced |
| 3.10.3 | fixed | MCP servers signed by an internal CA in the Linux system store connect on older distros like RHEL 8 | KAS-side MCP; not individually traced in this lane |
| 3.10.3 | fixed | Kiro exits cleanly, with no Application Error, when another program takes over the terminal | not in my lane (TUI/host) |
| 3.10.3 | fixed | Kiro CLI no longer hangs when `cli.json` is a FIFO or a device link | not in my lane (TUI/host) |
| 3.10.3 | fixed | Windows background auto-update installs after exit, even when the terminal window closes | not in my lane (TUI/host) |
| 3.10.3 | fixed | Windows auto-update survives scheduled-task shutdown when the task lets child processes outlive it | not in my lane (TUI/host) |
| 3.10.3 | fixed | [V2] A failed or empty slash prompt no longer blocks later prompts until restart | not in my lane (v2 engine, out of scope) |
| 3.10.3 | security | A recursive delete of a drive root or the home folder is refused under every permission setting | KAS-side permissions; not traced (presets routes noted in Deltas/Routes) |
| 3.10.3 | security | The sandbox keeps commands away from login tokens, other sessions' files and, on WSL2, the host | KAS-side sandbox: flags `sandbox_org_settings` / `sandbox_unified_rules` true @.145; internals not traced |
| 3.10.3 | security | The `knowledge` tool checks read permission before it indexes a path | KAS-side permissions; not traced (presets routes noted in Deltas/Routes) |
| 3.11.0 | added | Device code sign-in through an organization's identity provider (Microsoft Entra ID, Okta) | host lane (auth); KAS auth modes in Deltas/Env argv note |
| 3.11.0 | added | `--workspace-trust=untrusted` runs headless chat with no workspace config and no hooks at all | KAS-side hooks; not individually traced (see Deltas/Other hooks rows) |
| 3.11.0 | added | Untrusted headless runs and `kiro-cli acp` launches name on stderr the folder config they skipped | Deltas/Other (workspace trust argv, .127) + lead L6; this specific behaviour not traced |
| 3.11.0 | added | Untrusted runs warn when one of your own MCP servers' command is `npx` or another package runner | Deltas/Other (workspace trust argv, .127) + lead L6; this specific behaviour not traced |
| 3.11.0 | changed | `kiro-cli acp` with `--workspace-trust=untrusted` refuses a request that opens a cloud session | Deltas/Other (workspace trust argv, .127) + lead L6; this specific behaviour not traced |
| 3.11.0 | changed | Error when `kiro-cli` is replaced mid-session now names the missing binary and says to restart | not in my lane (TUI/host) |
| 3.11.0 | changed | Fast mouse-wheel scrolling in iTerm2 now scrolls the full-screen chat further, like Ghostty | not in my lane (TUI/host) |
| 3.11.0 | fixed | `/paste` reads images on WSL2 and other Linux clipboards that offer only BMP | KAS-side context assembly; not traced in this lane |
| 3.11.0 | fixed | Leaving a full-screen view such as the workflow monitor no longer flashes the old screen | not in my lane (workflow / spec lane) |
| 3.11.0 | fixed | On Windows, `!` commands run by cmd in a network-share folder now run in that folder instead of C:\Windows | not in my lane (TUI/host) |
| 3.11.0 | fixed | Earlier turns no longer disappear from the transcript after 20 short exchanges | not in my lane (TUI/host) |
| 3.11.0 | fixed | Typing in the TUI over ssh inside tmux no longer repaints the whole pane on every key | not in my lane (TUI/host) |
| 3.11.0 | fixed | Exiting no longer hangs on a slow DNS lookup for telemetry, which also stalled `--resume` startup | not in my lane (TUI/host) |
| 3.11.0 | fixed | Closing a panel such as `/usage` with Esc no longer reopens it when its reply arrives | not in my lane (TUI/host) |
| 3.11.0 | security | `kiro-cli acp` runs shell commands in the sandbox that `sandbox.json` turns on | host lane (Rust launcher for `acp`); KAS side not traced |
| 3.11.1 | added | MCP App views for tools that ship one, opened in your browser with `Alt+O` | Deltas/Routes (`_kiro/mcp/callTool`, `cancelCallTool`, capability `mcpApps`) |
| 3.11.1 | fixed | On macOS and Linux, servers left running by finished unsandboxed commands survive session end | KAS-side sandbox: flags `sandbox_org_settings` / `sandbox_unified_rules` true @.145; internals not traced |
| 3.11.1 | fixed | Many sessions on one machine no longer fail with "database is locked" | not in my lane (TUI/host) |
| 3.11.1 | fixed | On Linux, idle and resumed sessions no longer read every process and thread on the host | not in my lane (TUI/host) |
| 3.11.1 | fixed | [V2] A throttled model request is retried with backoff instead of ending the turn | not in my lane (v2 engine, out of scope) |
| 3.11.1 | removed | Fast mouse wheel spins in iTerm2 no longer scroll the full-screen chat further | not in my lane (TUI/host) |
| 3.11.1 | security | `kiro-cli diagnostic` and `kiro-cli issue` no longer expose API keys or credential-bearing URLs | not in my lane (TUI/host) |
| 3.12.0 | added | The welcome screen links to your Kiro Holiday Gift on your account page for a limited time | not in my lane (TUI/host) |
| 3.12.0 | added | Clickable links for URLs in code, `!` shell output and tool output, even where they wrap | not in my lane (TUI/host) |
| 3.12.0 | added | An MCP skill's other files can be read while the skill is loaded | KAS-side MCP; not individually traced in this lane |
| 3.12.0 | added | `SessionStart` and `SessionEnd` hooks can pick main or sub-agent sessions with a `session_type` matcher | Deltas/Other (`session_type` 2 -> 14 @.176) |
| 3.12.0 | added | `kiro-cli kmux`, a native multi-plexing workspace for running several chat sessions side by side in split panes and tabs | not in my lane (TUI/host) |
| 3.12.0 | added | Themes 2.0: `/settings` shows Appearance in place of Display, and `/theme` opens it on the Theme row to switch between t... | not in my lane (TUI/host) |
| 3.12.0 | changed | Terminal window and tab titles now show session info by default (`chat.terminalTitle`) | not in my lane (TUI/host) |
| 3.12.0 | changed | Links are clickable in more terminals, including Rex: they are on by default and off only in terminals known to show the... | not in my lane (TUI/host) |
| 3.12.0 | fixed | The mouse wheel scrolls the `/review` pane under the pointer, including the file list on the left | Deltas/Routes (`_kiro/codeReview/*` .145) + configOption "Kiro reviewer" |
| 3.12.0 | fixed | A `!` shell command now says when the current folder has been deleted | KAS-side tools; not traced in this lane |
| 3.12.0 | fixed | Double-clicking a wrapped word in a finished message or `!` shell output copies it whole | not in my lane (TUI/host) |
| 3.12.0 | fixed | Custom agent resources written with `$HOME/` or `${HOME}/` load from your home directory | KAS-side context assembly; not traced in this lane |
| 3.12.0 | fixed | On Windows, sandboxed commands with open writes no longer stall on a grant over the home folder | KAS-side sandbox: flags `sandbox_org_settings` / `sandbox_unified_rules` true @.145; internals not traced |
| 3.12.0 | fixed | Switching to Plan mode no longer shows a welcome line that promises to write code | not in my lane (TUI/host) |
| 3.12.0 | fixed | V3 chat no longer stops on "Session lock acquisition is already in progress" when the home folder is on NFS | not in my lane (TUI/host) |
| 3.12.0 | fixed | Exiting Kiro restores the terminal tab title it had before, in terminals with a title stack | not in my lane (TUI/host) |
| 3.12.0 | fixed | The terminal tab title clears while Kiro is suspended or an external editor runs, and shows the session name again when ... | not in my lane (TUI/host) |
| 3.12.0 | fixed | On case-folding Linux mounts, writes to case variants of `.kiro` folders get the same approval rules | KAS-side permissions; not traced (presets routes noted in Deltas/Routes) |
| 3.12.0 | fixed | Microsoft Entra ID MCP sign-ins no longer force a consent screen every time | KAS-side MCP; not individually traced in this lane |
| 3.12.0 | fixed | MCP sign-in works for servers behind a multi-tenant authority such as Microsoft Entra ID | KAS-side MCP; not individually traced in this lane |
| 3.12.0 | fixed | MCP sign-in asks for the `oauthScopes` set in `mcp.json` | KAS-side MCP; not individually traced in this lane |
| 3.12.0 | fixed | An MCP server whose refresh token is refused asks you to sign in again | KAS-side MCP; not individually traced in this lane |
| 3.12.0 | fixed | Registry MCP servers start at their package's own version, not the server version | KAS-side MCP; not individually traced in this lane |
| 3.12.0 | fixed | MCP tool calls honor the server's `requestTimeout` and fail after a long silence instead of hanging | Deltas/Env (`KIRO_MCP_IDLE_LIMIT_MS` @.176; `requestTimeout` 44 -> 61 @.176) |
| 3.12.0 | fixed | An MCP tool whose input schema has a root `anyOf`, `oneOf` or `allOf` no longer fails every turn | KAS-side MCP; not individually traced in this lane |
| 3.12.0 | fixed | A second MCP sign-in request joins the one waiting for consent and reopens its page | KAS-side MCP; not individually traced in this lane |
| 3.12.0 | fixed | TAB after `/mcp` now shows its `list` sub-command, as it does for `/agent` | not in my lane (TUI/host) |
| 3.12.0 | fixed | Forms and links from a Power's MCP server reach you during a tool call instead of being cancelled | Deltas/Routes (elicitation relay `_kiro/mcp/elicitation/{pending,respond}`); fix itself not traced |
| 3.12.0 | fixed | `/spec` task runs no longer mark a parent task done while a required sub-task is open | not in my lane (workflow / spec lane) |
| 3.12.0 | security | On Windows, the notification sound and the background thread-count check now run PowerShell from System32, not a `powers... | not in my lane (TUI/host) |
| 3.12.0 | security | An `@file:` reference or attached file is no longer sent when its path goes through a symlink inside the workspace, when... | KAS-side tools; not traced in this lane |
| 3.12.0 | security | User-level MCP servers no longer start in a workspace you have not trusted | Deltas/Other (workspace trust argv, .127) + lead L6; this specific behaviour not traced |

422 feed lines, one row each.

## Method notes

- Static only. Python extractors with `-I` over the single-line minified bundle (system grep is ugrep and fails on it, trap 41).
  Scripts: `static-kas-core-{ctx,sets,catalog,models,recon}-3.12.0.py` in `experiments/conductor-spike/`; scratch helper `tmp/c.py`.
- Counts are raw substring occurrences per bundle; esbuild `keepNames` labels inflate them (trap 37), so a count change is a
  bisect signal, not a call-site count. Every quoted context is <= 200 chars from the .176 bundle unless marked.
- Flag defaults were read per bundle from the registry object (trap 38); the entry point was read for hard-coded overrides (trap 39): none.
- Gaps: 3.7.0 not carved (3.6.1 = 3.6.2 by sha256). Covenant doc `docs/kiro-kas-acp-covenant.md` was not re-read this run; route
  direction/params come from the bundle's zod and handler tables. Agent-file `memory.*`, sandbox internals, telemetry payloads,
  cloud routing and most MCP fixes were not traced. Hook behaviour on cyril's client-hosted path is inference until lead L4 runs.
- cyril verdicts were read from the consumer files at HEAD f9b31531; nothing in the repo outside this lane's directory and the
  five new scripts was written. No background jobs were started. No rivets mutation, no commit.
