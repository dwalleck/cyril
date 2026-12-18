# TUI-bundle static lane: kiro-cli 3.1.0 -> 3.12.0

Inputs: `~/.local/share/kiro-research/tui-bundles/kiro-tui-<ver>.js`, 19 bundles (3.1.0, 3.2.0, 3.2.1, 3.3.0, 3.4.0, 3.5.0, 3.6.0, 3.6.2, 3.7.1, 3.8.0, 3.8.1 (= 3.8.2), 3.9.0, 3.10.0, 3.10.1, 3.10.2, 3.10.3, 3.11.0, 3.11.1, 3.12.0). The 3.6.1 and 3.7.0 bundles were absent, so anything "first seen" at 3.6.2 or 3.7.1 may be one release early. Everything here is STATIC (read from minified source); nothing from Kiro was executed. cyril verdicts are against HEAD f9b31531. Paths under `cyril-core/` mean `crates/cyril-core/src/`.

## Summary

- The TUI's `_kiro/*` literal set grew 77 -> 109 (+34, -2). cyril speaks none of the 34 except `_kiro/session/notify`, whose new `sender:"peer"` value it drops.
- Memory left its rollout gates in the TUI at 3.2.0 and gained five new surfaces: usage counts and two push notifications (3.2.0), import/export (3.3.0), a KAS-owned settings store written with `_kiro/configuration/set` (3.4.0), and account sync on `krn:::setting/cloudMemory` (3.4.0). The TUI still never calls `_kiro/memory/create`, `/update` or `/sync` (0 hits in all 19 bundles).
- Memory mode and reflection moved from "client sends `settings.memory`" to "KAS decides, the client deletes `settings.memory`" when rollout `memory_cloud_sync` is on. A client that keeps sending `settings.memory` is on the legacy path.
- `_kiro/modelFallback/get|set` were removed at 3.2.1 and replaced by `_kiro/configuration/getState` + `/set` on `krn:::setting/modelFallback/<modelId>`.
- Handshake gained `configurationState` (3.2.1), `subagentSessions` and `helpDocs` (3.6.0), `sharedModelPicker` (3.9.0), `mcpApps` (3.10.3), `inAppNotifications` (3.11.0); settings gained `compaction.autoCompactionThreshold` (3.3.0), `sessionTools.*` and `localSessions` (3.10.1), `approveForMe.lastLineVerdict` (3.12.0).
- Three launch paths now exist: direct `node` spawn (argv unchanged), composite launch through `kiro-cli chat _ composite-run` (3.2.1), and a daemon bridge `kiro-cli daemon connect` (3.6.2, gated). cyril's direct spawn argv is still the TUI's.
- 27 new `KIRO_*` env names in the TUI, 1 removed. Three are passed to the KAS child: `KIRO_OWNED_KAS_DISPOSE_GRACE_MS`, `KIRO_COMPOSITE_LAUNCHER_PARENT`, and (Linux, 3.10.3) `NODE_EXTRA_CA_CERTS`.
- No new `sessionUpdate` variant (3 == 3 in every pair), so cyril's typed-enum hard-fail risk did not move. Two new `session_info_update` kinds are read: `network_configuration` (3.4.0) and `hook_update` (3.11.1; cyril already handles it).
- Nothing found here breaks cyril's exercised path statically; every delta is a missing feature, not a regression. Live confirmation is listed under Leads.

## Deltas

Counts are raw substring occurrences per bundle, written `old -> new` at the boundary where the count changed, from `static-tui-bisect-3.12.0.py`. "ext-gated" means the TUI calls the method only when `agentCapabilities._meta.kiro.extensionMethods` lists it.

### Routes called or consumed

| item | first | gate / default | direction | STATIC evidence | cyril | issue |
|---|---|---|---|---|---|---|
| `_kiro/memory/changed` | 3.2.0 (0 -> 1) | none | agent -> client notif | `onExtNotification("_kiro/memory/changed"` then list refetch | DROPPED `cyril-core/protocol/convert/kiro.rs:1305` | extend cyril-0na7 |
| `_kiro/memory/syncStatus` | 3.2.0 (0 -> 1) | none | agent -> client notif | payload `{state, reason?, lastSyncAt?, pending?}`; ignored when `_meta.kiro.sessionId` is set | DROPPED `convert/kiro.rs:1305` | extend cyril-0na7 |
| `_kiro/memory/export`, `/getImportPrompt`, `/import` | 3.3.0 (0 -> 2 each) | ext-gated; menu rows need rollout `memory_import` | client -> agent request | see Memory | NOT-SENT (0 hits for `_kiro/memory` in crates) | new (P3) |
| `_kiro/job/cancel`, `/output` | 3.2.0 | rollout `background_execution` + ext-gated | client -> agent request | `{sessionId, all:true}` or `{sessionId, jobId}` -> `{jobs:[{wasRunning}]}`; `{sessionId, jobId, lines?}` -> `{lines[], status?, gap?:{at}}` | NOT-SENT | new (P2), relates cyril-7p7n |
| `_kiro/job/update` | 3.2.0 | same | agent -> client notif | job kinds `shell,subagent,tool`; statuses `running,completed,failed,cancelled,timed_out,outcome_unknown,detached` | DROPPED `convert/kiro.rs:1305` | same |
| `_kiro/job/moveToBackground` | 3.4.0 | same | client -> agent request | `{sessionId, toolCallId}` -> `{outcome: moved,ended,not_movable,move_failed}` | NOT-SENT | same |
| `_kiro/session/recap` | 3.2.0 | ext-gated | client -> agent request | `sendExtMethod(GNe,{sessionId:t})` -> `{text}`; `var GNe="_kiro/session/recap"` | NOT-SENT | cyril-5anx (add pull path) |
| `_kiro/workflow/update` | 3.2.0 | workflows | client -> agent request | `{workflowId, action:"update_status", nodeId, status:"completed", initiator?}` -> `{workflowId, updated, queued?, message}` | NOT-SENT | new (P3) |
| `_kiro/configuration/state` | 3.2.1 (0 -> 1; 2 at 3.10.0) | handshake `configurationState:true` | agent -> client notif | `view.observer==="connection"` carries settings and layers | DROPPED `convert/kiro.rs:1305` | cyril-iq2c |
| `_kiro/modelFallback/get`, `/set` REMOVED | last 3.2.0 | - | - | replaced by `_kiro/configuration/getState {observer:"session",sessionId}` and `/set {krn:"krn:::setting/modelFallback/<id>", value:[fallbackId] or [], layer:"user-synced"}`; `krn:::setting/modelFallback/` 0 -> 1 at 3.2.1 | NOT-SENT (never sent either form) | cyril-aoby (note) |
| `_kiro/mcp/identityProvider/signIn`, `/signOut` | 3.5.0 | ext-gated | client -> agent request | params `{}`; event `mcp_identity_provider_sign_in_url` | NOT-SENT | no (org IdP) |
| `_kiro/codeReview/get`, `_kiro/codeReview/changed` | 3.6.2 | rollout `code_review` + `chat.enableCodeReview` | request / notif | `{reviewId}`; capability `codeReview` parsed from agent meta | NOT-SENT / DROPPED `convert/kiro.rs:1305` | no (cyril has own /review, cyril-j4mt) |
| `_kiro/server/opened`, `/closing`, `/fallback` | 3.6.2 | rollout `daemon` | daemon protocol | client sends `opened {sessionId, cloud?}`; `closing` codes 100..104; `fallback` codes 110..115 | NOT-SENT (cyril spawns KAS directly) | no |
| `_kiro/server/end`, `/keep` | 3.10.2 / 3.10.3 | daemon | client -> daemon request | `{sessionId}` | NOT-SENT | no |
| `_kiro/client/sessionReleased` | 3.10.3 | daemon | agent -> client notif | `{sessionId}` | DROPPED `convert/kiro.rs:1305` | no |
| `_kiro/gateway/setKey`, `/removeKey` | 3.9.0 | ext-gated | client -> agent request | `{url,key}` / `{url}`; `setKey` is redacted by the TUI's ACP recorder | NOT-SENT | no |
| `_kiro/mcp/oauth/setClientSecret`, `/clearClientSecret` | 3.10.1 | ext-gated | client -> agent request | `{serverName, sessionId?, clientSecret, authorizationServer?}`; `errorCode` `mcp_disabled_by_organization`, `authorization_server_mismatch` | NOT-SENT | new (P4) |
| `_kiro/session/notify` `sender:"peer"` | 3.10.1 (TUI consumer 0 -> 1) | session tools | agent -> client notif | `{sessionId, sender:"peer", notifyId, message, severity, callerSessionId}` -> `peer_message` | DROPPED: `convert/kas/notify.rs:73` rejects any sender but parent/step | cyril-fb1m (add) |
| `_kiro/mcp/callTool`, `/cancelCallTool`, `/getResource` | 3.10.3 | rollout `mcp_apps` + `chat.enableMcpAppViews` | client -> agent request | `{sessionId,serverName,toolName,arguments?,appToolCallId,callId}`; `{sessionId,callId}`; `{sessionId,serverName,uri,appToolCallId}` -> `{contents:[...]}` | NOT-SENT | no |
| `_kiro/inAppNotifications/changed` | 3.11.0 | handshake `inAppNotifications:true` | agent -> client notif | `{notifications:[{notificationId, severity INFO,WARNING,CRITICAL, content, learnMoreUrl?}]}`; 4 kept | DROPPED `convert/kiro.rs:1305` (and never opted in) | new (P3) |
| `_kiro/permissions/presets/add`, `/remove`, `/stores` | 3.12.0 (0 -> 1 each) | Approve-for-me policies UI | client -> agent request | `stores:async(n)=>(await t(Kri,{workspaceRoots:n})).stores`; add/remove params passed through unread | NOT-SENT | new (P3) |
| `_kiro/policy/ignore_files_changed` | present 3.1.0 (1 == 1) | - | client -> agent notif | `{files:[".kiroignore"]}` | NOT-SENT (standing gap, not a delta) | no |

### Handshake and request keys sent

| item | first | gate / default | STATIC evidence | cyril | issue |
|---|---|---|---|---|---|
| `clientCapabilities._meta.kiro.configurationState:true` | 3.2.1 (0 -> 1) | always | `configurationState:!0` | NOT-SENT `cyril-core/protocol/engine.rs:138` (sends only settings, openExternalUrl, hooks) | cyril-iq2c |
| `._meta.kiro.subagentSessions:true` | 3.6.0 (0 -> 1) | rollout `background_execution` | `...To("background_execution")&&{subagentSessions:!0}` | NOT-SENT `engine.rs:138` | new, with jobs |
| `._meta.kiro.helpDocs:[...]` | 3.6.0 (0 -> 1) | when the list is non-empty; rollout `release_help_docs` (3.6.2) | `...t.length>0&&{helpDocs:[...t]}` | NOT-SENT | no |
| `._meta.kiro.sharedModelPicker:true` | 3.9.0 (0 -> 1) | rollout `shared_model_picker` | `krn:::setting/modelPickerHidden`, `modelPickerOrder` 0 -> 1 | NOT-SENT | new (P4) |
| `._meta.kiro.mcpApps:{mimeTypes:[..]}` | 3.10.3 (0 -> 1) | browser preview mode only | `...yse()==="browser"&&{mcpApps:{mimeTypes:[hxn]}}` | NOT-SENT | no |
| `._meta.kiro.inAppNotifications:true` | 3.11.0 (0 -> 1) | always | `inAppNotifications:!0` | NOT-SENT | new (P3) |
| `settings.compaction.autoCompactionThreshold` | 3.3.0 (1 -> 16) | cli.json `compaction.autoCompactionThreshold`; bounds from agent `autoCompactionThreshold {min,max,default}`, fallback `{0,80,80}` | number, at most 2 decimals | NOT-SENT `cyril-core/protocol/kas/settings.rs:172` (only excludePercent / excludeMessages) | new (P3) |
| `settings.goal:{enabled:true}` unconditional | 3.4.0 | always | 3.3.0 `e.goal={enabled:t.enabled}` -> 3.4.0 `e.goal={enabled:!0}` (1 site each; feed 3.4.0 "/goal works without turning on Workflows") | DIVERGES: `kas/settings.rs:145` still sets `goal` = workflows | new (P3) |
| `settings.sessionRecap:{enabled}` only when agent lacks `_kiro/session/recap` | 3.2.0 | cli.json `chat.enableSessionRecap` | push replaced by pull | NOT-SENT | cyril-5anx |
| `settings.memory`, `memoryEnable`, `userMemoryOptIn` | changed 3.4.0 (`userMemoryOptIn` 1 -> 2, `delete t.memory` 0 -> 1) | see Memory | stripped when KAS owns memory config | NOT-SENT `kas/settings.rs` (0 memory rows) | cyril-0na7 |
| `settings.universalBackgroundTool:{enabled, autoMoveToBackground}` | key 3.1.0; `autoMoveToBackground` 3.6.0 (0 -> 11) | rollout `background_execution`; cli.json `chat.enableAutoBackground` default on | `[Uni]:Jgt(t)` | NOT-SENT | new, with jobs |
| `settings.codeReview:{enabled}` | 3.6.2 | rollout `code_review` | gated settings table | NOT-SENT | no |
| `settings.approveForMe:{lastLineVerdict:true}` | 3.12.0 (0 -> 2) | rollout `last_line_verdict` | gated settings table | NOT-SENT | no (dark) |
| `settings.sessionTools:{awareness,messaging,local,cloud}` | 3.10.1; UI 3.12.0 (3 -> 24) | cli.json `chat.sessionAwareness` etc.; rollouts `session_awareness`, `session_tools_settings` | configIds `sessionToolsAwareness`, `...Messaging`, `...Local`, `...Cloud` (3.12.0) | NOT-SENT | new (P4) |
| `settings.localSessions:{maxChildren:100,maxDepth:10}` | 3.10.1 (0 -> 1) | kmux active | `localSessions:{` | NOT-SENT | no |
| spawn flag `--sandbox-fs-mode=<mode>`, configId `sandboxFsMode` | 3.2.1 (0 -> 2) | `/sandbox` on with `fsMode` | `--sandbox=auto`, `--sandbox-network-mode=`, then fs mode | NOT-SENT `cyril-core/protocol/kas/discovery.rs:365` (no sandbox flags) | no |
| `session/new _meta.kiro`, `session/load _meta.kiro`, `session/prompt _meta.kiro`, permission reply `_meta.kiro.consent` | unchanged | - | `requireExisting` 6 -> 7 (3.2.1), `isEmptyWorkspace` 1 -> 2 (3.7.1) are extra call sites; `kasResource` 11 == 11, `consentContext.workspaceRoot` 1 == 1, `promptMetadata` 2 == 2, `displayText` 3 == 3 | consent HANDLED `cyril-core/protocol/convert/kas.rs:161`; `displayText` NOT-SENT (cyril-hzkb) | no |
| `session/close`, `session/resume`, `session/fork` call sites | 3.10.0 (1 -> 5, 1 -> 2, 2 -> 3) | shared-KAS / kmux | more callers, same shapes | not exercised | no |
| host-capability keys (`authCallback`, `openExternalUrl`, `mcpElicitation`, `secretStorage`, `userInput`) | unchanged | - | same five keys | unchanged (`engine.rs:143`) | no |

### Fields and kinds consumed

| item | first | STATIC evidence | cyril | issue |
|---|---|---|---|---|
| `session_info_update` kind `network_configuration` | 3.4.0 (0 -> 1) | `if(o?.kind==="network_configuration")return s3r(o,t),null` -> `cloud_vpc_connection` (cloud sessions) | DROPPED `convert/kas.rs:822` | no (cloud only) |
| kind `hook_update` read by the TUI | 3.11.1 (0 -> 1) | shows `Hook <name>: <output>` only when `hook.output.result.isSystemMessage===true` | HANDLED `convert/kas.rs:668` (cyril surfaces every state; it does not read `isSystemMessage` or `output.result.output`) | new (P4): show hook systemMessage text |
| kind `recap` (push) | present 3.1.0 | `kind==="recap"` -> `session_recap` | DROPPED `convert/kas.rs:822` | cyril-5anx |
| kinds `model_fallback`, `model_fallback_promoted` | present 3.1.0 (4 == 4) | reads `from,to,trigger,scope,agentSubtaskId` | DROPPED `convert/kas.rs:822` | cyril-aoby |
| `agentCapabilities._meta.kiro` new keys | `autoCompactionThreshold` 3.3.0, `logging` 3.5.0, `autoMoveToBackground` 3.6.0, `codeReview` 3.6.2, `sharedModelPicker` 3.9.0 | capability parser beside `strictSessionLoad:typeof` | not read (`cyril-core/protocol/fingerprint.rs:137` reads extensionMethods only) | fold into the per-feature issues |
| `_meta.kiro.job` on tool calls | 3.3.0 | job id / status on tool frames | not read | with jobs |
| `_meta.kiro.codeIndex` | 3.9.0 | `code_index_explore` | not read | no |
| `_meta.kiro.resource` (`source.origin`, `readFrom.uri`) | 3.10.1 | resource provenance on context items | not read | no |
| `_meta.kiro.mcp` (apps) | 3.10.3 | MCP App view descriptor | not read | no |
| `session/new` result `_meta.memoryConfig` or `_meta.kiro.memoryConfig` | present 3.1.0; `memoryConfig` 4 -> 5 at 3.10.2 | `memoryConfig:FCn(t?.memoryConfig??n?.memoryConfig)` | not read | cyril-0na7 / cyril-l4e7 |
| new `sessionUpdate` variants | none | 3 == 3 in all 18 pairs | n/a | - |

### Env vars

Passed to or affecting the KAS child:

| var | first | STATIC evidence | cyril | issue |
|---|---|---|---|---|
| `KIRO_OWNED_KAS_DISPOSE_GRACE_MS` | 3.2.1 | set to "7000" on the child beside `KIRO_OWNED_KAS_PARENT`, `KIRO_OWNED_KAS_CONTROL` | NOT-SENT (0 hits `KIRO_OWNED_KAS` in crates) | no (lifecycle is cyril's own) |
| `KIRO_COMPOSITE_LAUNCHER_PARENT` (+ `KIRO_HOME`) | 3.9.0 | env of the composite launch `kiro-cli chat _ composite-run --role=kas --guard=shared --protocol=1 -- --experimental-wasm-modules <flags>` | NOT-SENT | no |
| `KIRO_COMPOSITE_ROLE`, `KIRO_COMPOSITE_STORAGE_ROOT`, `KIRO_COMPOSITE_MAINTENANCE` | 3.2.1 | composite launcher (`"composite-run"` 0 -> 2) | n/a | no |
| `NODE_EXTRA_CA_CERTS` | 3.10.3 (0 -> 2) | Linux only, set to the first existing system CA bundle unless a CA env is already set | NOT-SENT (0 hits `NODE_USE_SYSTEM_CA` or `NODE_EXTRA_CA_CERTS`) | new (P3): KAS behind a corporate CA on older distros |
| `KIRO_TEST_KAS_PROFILE_ARN` | 3.2.1 | test override of the profile ARN | n/a | no |
| `KIRO_API_KEY` | 3.6.2 (in TUI) | in an env allowlist; feed 3.6.0 says a stored login now wins over it | not handled by cyril auth | no |
| `KIRO_PERF_METRICS` | 3.10.2 | "1" or "true" enables perf prompt metadata `{ttft,perf}` | NOT-SENT | no |
| `KIRO_ENABLED_FEATURES` call sites | 1 -> 2 (3.5.0) -> 4 (3.6.0) | JSON array of rollout names; same mechanism | read at `kas/settings.rs:102` | no |

TUI-only (not forwarded specially): 3.2.0 `KIRO_TEST_RECAP_AWAY_DELAY_MS`; 3.2.1 `KIRO_OWNED_KAS_DISPOSE_GRACE_MS` (above); 3.3.0 `KIRO_KMUX_JOIN_CHAT`; 3.4.0 `KIRO_KMUX_LAUNCH`; 3.5.0 `KIRO_THEME`, `KIRO_THEME_VARIANT`; 3.6.0 `KIRO_CLI_V2_BLOCKED`, `KIRO_DISABLE_SOUND`, `KIRO_NO_ITERM_STATUS`, `KIRO_TEST_SOUND_PLAYER`, `KIRO_TONE_PATH`, `KIRO_WARP_STRUCTURED`; 3.6.2 `KIRO_MOCK_ECHO_PROMPT`, `KIRO_VOICE_ROLLOUT_ENABLED`; 3.7.1 `KIRO_PROGRAM_RESUME_PID`, `KIRO_SIGNIN_METHOD_NOTICE`; 3.10.0 `KIRO_MOUSE_CAPTURE`; 3.10.3 `KIRO_TEST_UNSANDBOXED_PREVIEW_CHROME`; 3.11.0 `KIRO_SESSION_ROW_OWNER_PID`, `KIRO_TUI_STARTED_FILE`, `KIRO_TUI_STARTED_TOKEN`. Removed: `KIRO_LAUNCH_3_0` (3.6.0), `KIRO_DISABLE_WRAP`. `KIRO_NO_HYPERLINKS` is 1 == 1 since 3.1.0 (the 3.12.0 feed line changes a default, not the name). `KIRO_DEFAULT_SETTINGS` and `KIRO_DEFAULT_SETTINGS_SKIP_OWNER_CHECK` are 2 == 2 and 1 == 1 since 3.1.0. Non-KIRO reads added: `CMUX_BUNDLED_CLI_PATH`, `DISPLAY`, `GH_HOST`, `GH_REPO`, `GIT_ALTERNATE_OBJECT_DIRECTORIES`, `INSIDE_EMACS`.

Spawn: the direct argv is unchanged (`--experimental-wasm-modules`, server path, `--transport=stdio`, `--auth=acp-callback`, each 1 == 1 in all bundles), matching `cyril-core/protocol/kas/discovery.rs:365`. `--workspace-trust` (feed 3.9.0) is a `kiro-cli acp` host flag; the TUI literal count moves 3 -> 6 at 3.10.3 but no TUI spawn passes it to `node` (host lane).

### Slash commands

The TUI has three registries; all three were diffed. (a) `name:"/x"` agent-command definitions 37 -> 38; (b) the local-effect table (`x:{effect:"..."}`) 44 -> 50; (c) the command-name enum 72 -> 76.

| command | first | registry | STATIC evidence | cyril | issue |
|---|---|---|---|---|---|
| `/recap` | 3.2.0 in code (feed 3.6.0) | (b) | `recap:{effect:"showSessionRecap",local:{description:"Summarize where this session left off",kasOnly:!0,hiddenUnlessAvailable:"session-recap"}}` | absent | cyril-5anx |
| `/diagram` | 3.2.0 | (b)(c) | `effect:"openDiagramViewer"`, tuiOnly | absent | cyril-68ny |
| `/kmux` | 3.2.1 | (b)(c) | `feature:"kmux"`, hiddenUnlessAvailable | absent | no |
| `/diff` | 3.6.2 | (b) | `effect:"openDiffReview"` | absent | no |
| `/review` | 3.6.2 in (a), 3.9.0 in (c) | (a) | `feature:"code_review"`, subcommand `new [base branch]`, cloudHidden | cyril has its own `/review` | cyril-j4mt |
| `/bg`, `/background` | 3.10.3 | (b); `/bg` in (c) at 3.11.0 | `effect:"backgroundSession"` | absent | with jobs |
| `/copy N`, `/copy last N` | 3.3.0 | (b) description change | local clipboard only, no ACP | n/a | no |
| `/memories` | lost `feature:"memory"` at 3.2.0 | (a), `panelState:"showMemoriesPanel",kasOnly` | see Memory | cyril `/memory` is local memory only | cyril-0na7 |
| `/effort` | lost its `deprecated` text 3.4.0 | (a) | - | n/a | no |
| `/mcp list` | 3.12.0 | (a) | new subcommand | n/a | no |
| cloud hiding | 3.4.0 | (a) | `cloudHidden` / `cloudHiddenSubcommands` on /agent, /chat, /context, /tools, /permissions, /upgrade-agent | n/a | no |
| `/settings` rows | 3.2.1 "Output details" (0 -> 1); 3.3.0 compaction threshold; 3.6.0 Notifications (7 -> 17) | TUI-local cli.json | only the compaction threshold reaches the wire (above) | - | see settings row |
| `/model fallback` | re-plumbed 3.2.1 | - | see routes (configuration getState/set) | absent | cyril-aoby |
| `/sandbox` File mode | 3.2.1 in code (feed 3.7.0) | - | `sandboxFsMode` configId and spawn flag | absent | no |

## Memory (deep)

All statements are for 3.12.0 unless a version is given. Controller names are minified and will differ per bundle; the string literals are stable.

### Gating timeline

| version | change | counts |
|---|---|---|
| 3.1.0 | `/memories` behind rollout `memory` (2 call sites) and `memory_controls` (2); `memory_cloud_sync` (1) | baseline |
| 3.2.0 | both `memory` and `memory_controls` gates removed; `/memories` definition loses `feature:"memory"`; usage counts, `_kiro/memory/changed`, `_kiro/memory/syncStatus`, settings `chat.memories.scope`, `.sortBy`, `.sortDirection` | gate calls 2 -> 0 and 2 -> 0; `useCount` 0 -> 10; `lastUseAt` 0 -> 11; `accessCount` 0 -> 2 |
| 3.3.0 | import/export methods and screens; rollout `memory_import` (1) | each method 0 -> 2 |
| 3.4.0 | KAS-owned memory settings (`krn:::setting/memoryMode`, `memoryReflection`, `cloudMemory` each 0 -> 1); four-choice UI; `ConfigurationSetRefusedError` 0 -> 1; `memory_cloud_sync` call sites 1 -> 4 | `getLocalMemory` 0 -> 4 |
| 3.5.0 | classic strings return behind a `memoryChoices` switch | `read & write` 2 -> 0 (3.4.0) -> 2 |
| 3.6.0 | three-choice UI in code; sync toggle copy "Sync memories across your account"; docs link `kiro.dev/docs/memory/` | `Use and create new memories` 0 -> 1; `Use and create automatically` 1 -> 0 |
| 3.6.2 | cloud-session note "Controlled by account sync in cloud sessions" | `memory_cloud_sync` 5 -> 6 |
| 3.8.0 | feed announces sync + three choices + import/export + usage counts | no literal change 3.7.1 -> 3.8.0 in this family: announcement = rollout flip |
| 3.9.0 | feed: import/export "work for every user"; IDE sync choice reaches CLI | see below |
| 3.10.1 | toggle id `memory.sync` | 0 -> 1 |

So the memory UI is unconditional in the TUI from 3.2.0, but the default mode on the legacy path is still `disabled` unless `KIRO_INTERNAL==="1"`; whether memory actually works is decided by KAS and the backend (entitlement states below), not by a TUI gate.

### Methods

Every call is guarded by `extensionMethods.includes(method)`; a helper adds `sessionId` when a session exists.

| method | params | result fields read | notes |
|---|---|---|---|
| `_kiro/memory/list` (2 == 2 all versions) | `{sessionId?, cursor?}` | `{memories:[...], nextCursor?}`, paged until no cursor | error -32602 or -32000 whose message contains "Memory is not enabled" means unavailable, not failure |
| `_kiro/memory/get` | `{sessionId?, id}` | `{memory}` | used for the detail pane (`content`) |
| `_kiro/memory/delete` | `{sessionId?, id}` | - | error message starting `no memory with id "` is treated as already gone |
| `_kiro/memory/getSyncStatus` | `{}` | `{state, reason?, lastSyncAt?, pending?}` | states `resolving, off, unavailable, suspended, syncing, synced, failed` |
| `_kiro/memory/syncStatus` (notif, 3.2.0) | same payload | - | ignored when it carries `_meta.kiro.sessionId` |
| `_kiro/memory/changed` (notif, 3.2.0) | - | - | triggers a list refetch |
| `_kiro/memory/getImportPrompt` (3.3.0) | `{sessionId?}` | `{prompt}` | a prompt the user pastes into another assistant to produce the import file |
| `_kiro/memory/import` (3.3.0) | `{sessionId?, content}` | `{totalLines, added[], duplicates[], skipped[], failed[]}` | rows: added `{line,title,sourceTitle?}`; duplicates add `duplicateOfTitle`; skipped `{line,reason,detail}`; failed `{line,detail}` |
| `_kiro/memory/export` (3.3.0) | `{sessionId?}` | `{format:"jsonl", content, recordCount}` | |
| `_kiro/memory/create`, `/update`, `/sync` | never called | - | 0 hits in all 19 bundles: creation and editing are agent-side only |

Sync-status reasons: `unavailable` one of `notSignedIn, teamKey, notEntitled, identityUnknown`; `suspended` one of `forbidden, backendSignal`; `failed` one of `sync, storage`.

Import skip reasons: `duplicate_in_file, quota, secret_blocked, validation, unsupported_scope, needs_repo_path`. Errors: `data.errorType==="MemoryImportComingSoonError"` renders "Memory import and export are coming soon." (the state the 3.9.0 feed line says was lifted: a backend/KAS change, the TUI string is still present); code -32603 is shown as a refusal with the server message.

Import input is pasted text or a `.jsonl` file path, 10,485,760 bytes max; each line a JSON object with `memoryType` (`USER_PREFERENCE` or `SEMANTIC`), `scope`, `title` (200 chars max), `summary`, `content`. Export goes to the clipboard, to `~/Downloads/kiro-memories.jsonl` (then `kiro-memories-<n>.jsonl`, created exclusively with mode 0600), or to a folder the user names. The import and export rows appear only when engine is KAS, the session is not a cloud session, rollout `memory_import` is on, and the capability is present.

### Record shape read

`id, memoryType, scopes[]` (`Global`, `workspace:...`, `repo:...`), `title, summary, content?, createdAt, updatedAt`, `_meta.kiro.cloudState` (`confirmed, pending, refused`), and `usage {accessCount, useCount, lastAccessAt?, lastUseAt?}` (3.2.0). Counts are capped integers rendered "255+" at the cap. Sort keys `createdAt, updatedAt, useCount, lastUseAt`. Labels "Never used", "Used N times", "last used ...".

### What each choice writes

Two storage paths exist, chosen once per connection.

KAS-owned path (3.4.0): used when rollout `memory_cloud_sync` is on and the agent lists both `_kiro/configuration/getState` and `_kiro/configuration/set`.
- Read: `_kiro/configuration/getState {observer:"connection"}` -> `{settings:[{krn, value, compose, contributions:[{layer, stated:{value}}], assertions:[{layer}]}], layers:[{id,name}]}`.
- Write mode: `_kiro/configuration/set {krn:"krn:::setting/memoryMode", value:"disabled"|"read_only"|"read_write", layer:"user-local"}`.
- Write reflection: `_kiro/configuration/set {krn:"krn:::setting/memoryReflection", value:"on"|"off", layer:"user-local"}`.
- Reply expected: `{setting:{krn,...}}`. Budget 2000 ms. On first read, mode `read_write` with reflection not explicitly set gets reflection written "on".
- The TUI then deletes `settings.memory` (and `userMemoryOptIn`) from the settings it sends (`delete t.memory` 0 -> 1 at 3.4.0), so KAS is the single owner.

Legacy path (no gate or no capability): cli.json `memory.mode` and `memory.reflection` (older `memory.enabled` maps to `read_write` / `disabled`), sent as `settings.memory:{mode,reflection}` on initialize and session/new, plus `session/set_config_option {configId:"memoryReflection", value:"on"|"off"}` for the live session, rolled back if KAS does not confirm. `memoryEnable:{enabled:true}` is sent only when `KIRO_INTERNAL==="1"` and (mode is not disabled or `memory_cloud_sync` is on); `userMemoryOptIn:{enabled:false}` only when mode is disabled.

| UI choice | mode | reflection | versions |
|---|---|---|---|
| Use and create automatically | read_write | on | 3.4.0 - 3.5.0 |
| Use and create when asked | read_write | off | choice in 3.4.0 - 3.5.0; from 3.6.0 only a label for an existing config |
| Use and create new memories | read_write | on | 3.6.0+ |
| Use but don't create | read_only | off | 3.4.0+ |
| Off | disabled | off | 3.4.0+ |
| classic: Memory access `read & write`, `read only`, `off` + toggle "Create and refine memories automatically" | as named | toggle | <= 3.3.0, and 3.5.0+ when `memory_cloud_sync` is off |

Mode changes apply to new sessions ("Next session" row); reflection applies immediately. The server echoes its view in `_meta.memoryConfig` or `_meta.kiro.memoryConfig` `{mode, reflection}` on session/new and session/load results, which the TUI turns into `memory_config_update`.

### Cloud sync

- Toggle `memory.sync`, label "Sync memories across your account".
- Write: `_kiro/configuration/set {krn:"krn:::setting/cloudMemory", value:"on"|"off", layer:"user-synced"}`; on error -32602 without `data` the TUI retries with the older `krn:::setting/memorySync` (the only memory KRN in 3.1.0). Read prefers `memorySync` if the agent returns it, else `cloudMemory`.
- View model: `enabled = value==="on"`; `account` = the `user-synced` layer's stated value; `lock` when `compose==="locked"` (layer `organization` renders "Required by your organization" / "Disabled by your organization").
- Refusals: `data.reason==="locked"` with a layer, or `data.reason==="unavailable"`.
- Status line from `getSyncStatus` / `syncStatus`: "Last synced ...", "N of M memories synced" (counted from each record's `cloudState`), plus reason texts.
- Daemon attach replays `getState` and `getSyncStatus` so a late-joining TUI gets both.

### The 3.9.0 "IDE sync choice reaches CLI without restart" mechanism

STATIC, moderately confident: the push channel is `_kiro/configuration/state` with `observer:"connection"`. The memory controller's follower (`observer==="connection"&&Array.isArray`, `.follow(`) exists since 3.4.0 (0 -> 1), and gains a second instance at 3.9.0 (1 -> 2; `.follow(` 2 -> 3). The 3.9.0 addition is the shared model picker's follower, so no memory-specific TUI code changed at 3.9.0 beyond that. Reading: the TUI already followed connection-scope pushes; 3.9.0 made KAS (or the host) emit one when another process changes the `user-synced` layer on the same machine. That is a KAS-lane question; the client requirement is unchanged: advertise `configurationState:true` and handle `_kiro/configuration/state`.

### `KIRO_DEFAULT_SETTINGS` memory default (feed 3.4.0)

`KIRO_DEFAULT_SETTINGS` names a defaults file (Linux and macOS only, absolute path, regular file, root-owned, not group or other writable, 1 MiB max, a JSON object; `KIRO_DEFAULT_SETTINGS_SKIP_OWNER_CHECK` relaxes ownership). Both names are unchanged since 3.1.0. The 3.4.0 fix is in how `/memories` reads the layered value: the settings builder now distinguishes an explicit `memory.reflection` from a defaulted one (it checks the value's source is not "default" before treating reflection as user-chosen), so a defaults-file `memory.mode` is shown instead of the built-in. No wire change.

### cyril position

cyril sends nothing in this family: 0 hits for `_kiro/memory`, `_kiro/configuration`, `memoryReflection` (outside one test at `cyril-core/protocol/convert/mod.rs:2996`), `userMemoryOptIn` in `crates/`; `kas/settings.rs` has no memory row; `_meta.memoryConfig` is not read. Existing issues: cyril-0na7 (P2, controls), cyril-l4e7 (P3, wire fields), cyril-q8gq, cyril-s21o (overlap with cyril-memory). cyril-0na7's title says "send memory:{mode, reflection}", which is now the legacy path; it should be re-scoped to the configuration-store path with the legacy send as fallback.

## Unreleased / dark candidates

| candidate | gate | default | evidence |
|---|---|---|---|
| Daemon-hosted KAS (`kiro-cli daemon connect`, `_kiro/server/*`) | rollout `daemon` | off unless rolled out | 1 call site at 3.12.0; error codes 100-125; no feed line names it |
| Session tools (awareness, messaging, local, cloud peers; `peer_message`) | rollouts `session_awareness` (2), `session_tools_settings` (1) | off | `sessionTools` 3 -> 24 at 3.12.0; not in the 3.12.0 feed |
| Approve-for-me "last line verdict" | rollout `last_line_verdict` | off | `lastLineVerdict` 0 -> 2 at 3.12.0 |
| Permission presets store (`_kiro/permissions/presets/*`) | Approve-for-me policies menu | unknown | 3.12.0, not in feed |
| In-app notifications | handshake key, always sent | on, content is backend-pushed | 3.11.0, not in feed |
| Shared model picker synced across IDE/CLI | rollout `shared_model_picker` | off unless rolled out | feed 3.9.0 mentions only the redesign |
| `v3_non_interactive`, `trust_classifier_shadow`, `kiro_voice`, `lite`, `kvim`, `infra_safety`, `review` | rollout enum names | unknown | names in the feature enum; `trust_classifier_shadow` 3.6.0, `kiro_voice` 3.6.2, `v3_non_interactive` 3.10.3 |
| MCP App views in-terminal preview | `chat.mcpAppPreview`, `KIRO_TEST_UNSANDBOXED_PREVIEW_CHROME` | off | 3.10.3; feed 3.11.1 ships only the browser path |
| Gateway keys (`_kiro/gateway/setKey`) | ext-gated | unknown | 3.9.0, not in feed |

## Leads for the live lane

1. Memory list/usage: after `initialize`, check `agentCapabilities._meta.kiro.extensionMethods` for `_kiro/memory/list`; send `_kiro/memory/list {sessionId}`. Expect `{memories:[...]}` with `usage.useCount` per record, or error -32602 / -32000 "Memory is not enabled".
2. Memory config ownership: send `_kiro/configuration/getState {observer:"connection"}`. Expect `settings[]` containing `krn:::setting/memoryMode`, `krn:::setting/memoryReflection`, and `cloudMemory` or `memorySync`, each with `compose` and `contributions`. Then `_kiro/configuration/set {krn:"krn:::setting/memoryMode", value:"read_write", layer:"user-local"}` in an isolated HOME; expect `{setting:{krn}}` and, if the handshake carried `configurationState:true`, a `_kiro/configuration/state` push.
3. Legacy vs owned path: run session/new once with `_meta.kiro.settings.memory:{mode:"read_write",reflection:true}` and once without; compare result `_meta.memoryConfig` / `_meta.kiro.memoryConfig`. Signal: whether KAS 3.12.0 still honours the client-sent value.
4. Sync status: `_kiro/memory/getSyncStatus {}`. Expect `{state}`; on this account likely `off` or `unavailable` with a `reason`.
5. Export: `_kiro/memory/export {sessionId}` expecting `{format:"jsonl",content,recordCount}` or `errorType:"MemoryImportComingSoonError"`. Import with one harmless line only in an isolated KIRO_HOME.
6. Recap pull: `_kiro/session/recap {sessionId}` after one completed turn; expect `{text}`. Also confirm whether `settings.sessionRecap:{enabled:true}` still produces a pushed `kind:"recap"`.
7. `goal` without workflows: session/new with `settings.workflows:{enabled:false}`, `goal:{enabled:true}`; signal: `/goal` advertised in `available_commands_update`. cyril currently sends `goal` = workflows.
8. Compaction threshold: `settings.compaction:{enabled:true, autoCompactionThreshold:50}`; read `agentCapabilities._meta.kiro.autoCompactionThreshold {min,max,default}` first; signal: compaction near 50 percent or a rejection.
9. Jobs: with `clientCapabilities._meta.kiro.subagentSessions:true` and `settings.universalBackgroundTool:{enabled:true,autoMoveToBackground:true}`, run a long shell command; expect `_kiro/job/update` and `_meta.kiro.job` on the tool call; then `_kiro/job/output {sessionId,jobId}` and `_kiro/job/cancel {sessionId,jobId}`. Check first whether the methods are listed at all without the rollout.
10. Model fallback via configuration: `_kiro/configuration/getState {observer:"session",sessionId}`; look for `krn:::setting/modelFallback/<modelId>`; confirm `_kiro/modelFallback/get` now returns -32601.
11. In-app notifications: handshake with `inAppNotifications:true`; watch for `_kiro/inAppNotifications/changed` after `session/new`.
12. `_kiro/session/notify` with `sender:"peer"`: only reachable with session tools on (`settings.sessionTools.messaging:{enabled:true}`); if it fires, cyril drops it at `convert/kas/notify.rs:73`.
13. `hook_update` with `hook.output.result.isSystemMessage:true`: a hook printing a system message; confirm field path for cyril's renderer.
14. Permission presets: `_kiro/permissions/presets/stores {workspaceRoots:[cwd]}`; expect `{stores:[user, workspace]}` each with a `read.ok` flag.

## Changelog reconciliation

One row per feed line (422 lines, 21 releases). "not in my lane" = KAS engine, Rust host, installer or V2, with no TUI wire surface found. "TUI presentation" = rendering or input behaviour with no ACP literal delta attributed; these were classified by wording, not traced individually.

| feed line | text | location |
|---|---|---|
| 3.2.0#1 [added] | Choose to run one more iteration or finish a workflow loop that ran out of iterations | Deltas > Routes (`_kiro/workflow/update`) |
| 3.2.0#2 [added] | `Ctrl+]` or `/diagram` opens a Mermaid diagram too wide for the terminal in a full-screen viewer | Slash commands (`/diagram`) |
| 3.2.0#3 [added] | Sign-in to MCP servers that accept only client metadata documents, such as Tableau's hosted MCP | not in my lane (KAS engine / host) |
| 3.2.0#4 [changed] | Autonomous mode tells you that workflows don't run there instead of passing the request on | not in my lane (KAS engine / host) |
| 3.2.0#5 [changed] | File search no longer lists files reachable only through a symlink into an ignored folder | not in my lane (KAS engine / host) |
| 3.2.0#6 [fixed] | `--agent-engine` help and engine settings descriptions now name v3 as the default instead of v2 | TUI presentation |
| 3.2.0#7 [fixed] | After you stop a turn with a custom agent, the agent no longer carries on the stopped task | not in my lane (KAS engine / host) |
| 3.2.0#8 [fixed] | Bundled workflow steps fall back to another model when their pinned model is not offered | not in my lane (KAS engine / host) |
| 3.2.0#9 [fixed] | `Ctrl+Y` and `/copy` on Windows fall back to `clip.exe` when PowerShell fails or times out | Slash commands (`/copy`, local only) |
| 3.2.0#10 [fixed] | Drag-selection copy on Windows and Linux tries the next clipboard tool when one fails | TUI presentation |
| 3.2.0#11 [fixed] | Expanded `/context` scrolls with the arrow keys in fullscreen when its file list outgrows the screen | TUI presentation |
| 3.2.0#12 [fixed] | File search no longer slows down in workspaces with a broken symlink or a symlink loop | not in my lane (KAS engine / host) |
| 3.2.0#13 [fixed] | `kiro-cli acp` now warns when it ignores an unrecognized `acp.agentEngine` setting | not in my lane (host CLI) |
| 3.2.0#14 [fixed] | Large tool outputs stay readable to the agent after `/rewind` or `/tangent` | not in my lane (KAS engine / host) |
| 3.2.0#15 [fixed] | Running all spec tasks no longer marks a task done when its sub-agent hit the turn limit | not in my lane (KAS engine / host) |
| 3.2.0#16 [fixed] | [V2] Subagents no longer keep calling the summary tool after delivering their result | not in my lane (V2) |
| 3.2.0#17 [security] | Spec review screen no longer prints escape sequences from spec files | not in my lane (KAS engine / host) |
| 3.2.0#18 [security] | [V2] Shell commands prefixed with `XDG_CONFIG_HOME` or `HOME` now ask for approval | not in my lane (V2) |
| 3.2.1#1 [added] | Output details in `/settings` with collapsed, lean, default, and full presets and subagent sections | Slash commands (`/settings` rows, TUI-local) |
| 3.2.1#2 [changed] | File-write approvals show the complete diff instead of a capped preview | TUI presentation |
| 3.2.1#3 [changed] | Finished searches in scrollback keep their result count but no longer list the first file names | TUI presentation |
| 3.2.1#4 [changed] | `read` tool calls show the file lines they returned under the call | TUI presentation |
| 3.2.1#5 [changed] | Shell, search, and generic tool output now hangs off the tool call's corner | TUI presentation |
| 3.2.1#6 [changed] | Show thinking moved from `/settings` Display to Output details | Slash commands (`/settings` rows, TUI-local) |
| 3.2.1#7 [changed] | Two or more consecutive finished tool calls fold into one summary row, expandable with Ctrl+O | TUI presentation |
| 3.2.1#8 [changed] | Workspace trust and trust-all startup screens show the same full-size ghost as the chat home | TUI presentation |
| 3.2.1#9 [fixed] | `/model fallback` settings work with the current agent | Deltas > Routes (modelFallback moved to configuration) |
| 3.2.1#10 [fixed] | `/tools` lists only the tools your MCP servers provide | not in my lane (KAS engine / host) |
| 3.2.1#11 [fixed] | A logged-out `kiro-cli chat` with no terminal prints the login hint instead of starting a sign-in | not in my lane (host CLI) |
| 3.2.1#12 [fixed] | A rejected workflow plan stays visible in the main chat | not in my lane (KAS engine / host) |
| 3.2.1#13 [fixed] | Agent no longer pauses for seconds when a permissions file changes in a long-running session | not in my lane (KAS engine / host) |
| 3.2.1#14 [fixed] | Asking for a spec task by its number now finds the right task | not in my lane (KAS engine / host) |
| 3.2.1#15 [fixed] | Config files on Windows network drives keep live-reloading | not in my lane (KAS engine / host) |
| 3.2.1#16 [fixed] | Disabled workflow commands say how to re-enable them | not in my lane (KAS engine / host) |
| 3.2.1#17 [fixed] | File search keeps its results when ripgrep reports a partial error | not in my lane (KAS engine / host) |
| 3.2.1#18 [fixed] | First launch of a new version no longer leaves a stray "Preparing V3..." line above the welcome | TUI presentation |
| 3.2.1#19 [fixed] | `kiro-cli login` at a terminal on a Linux host with no graphical session uses the device flow | not in my lane (host CLI) |
| 3.2.1#20 [fixed] | Login with `--license pro`, `--identity-provider` and `--region` no longer fails with "No region was given" | TUI presentation |
| 3.2.1#21 [fixed] | Permission approval cards keep their full details when a session is reloaded | TUI presentation |
| 3.2.1#22 [fixed] | Skills loaded in a session stay available after the conversation is summarized | not in my lane (KAS engine / host) |
| 3.3.0#1 [added] | `/copy last N` copies the latest N messages, prompts and replies alike, labeled You and Kiro | Slash commands (`/copy`, local only) |
| 3.3.0#2 [added] | `/copy N` copies the Nth-latest response, so `/copy 2` copies the one before the latest | Slash commands (`/copy`, local only) |
| 3.3.0#3 [added] | Configurable context usage threshold for automatic compaction in `/settings` → Compaction | Handshake (`compaction.autoCompactionThreshold`) |
| 3.3.0#4 [added] | Tasks delegated with `invoke_sub_agent` are readable inline and in the agent monitor | not in my lane (KAS engine / host) |
| 3.3.0#5 [changed] | `/model` sort and edit controls now open with Up from the top of the list, leaving Tab for model settings | Handshake (`sharedModelPicker`); otherwise TUI presentation |
| 3.3.0#6 [changed] | A stalled workflow session reloads after an agent restart without resending your message | not in my lane (KAS engine / host) |
| 3.3.0#7 [fixed] | `--no-interactive` runs apply the effort `chat.modelDefaults` saves for the model they select | not in my lane (host CLI) |
| 3.3.0#8 [fixed] | `--resume` opens the last conversation instead of a newer empty local session | TUI presentation |
| 3.3.0#9 [fixed] | `--trust-tools` in a `--no-interactive` session accepts V2 tool names, `@server` and `*` patterns | not in my lane (host CLI) |
| 3.3.0#10 [fixed] | `/memories` no longer shows a previous record's read error after you select another record | Memory (deep) |
| 3.3.0#11 [fixed] | `/model` fallback and edit-models pages label their search line, keeping the cursor off the screen edge | Handshake (`sharedModelPicker`); otherwise TUI presentation |
| 3.3.0#12 [fixed] | A completed `/goal` no longer dismisses a replacement goal's status | Handshake (`settings.goal`) |
| 3.3.0#13 [fixed] | Cancelling a voice recording no longer discards another recording's transcript | TUI presentation |
| 3.3.0#14 [fixed] | Drag-copy with mouse capture no longer reports "Copied" when the selection did not reach the system clipboard | TUI presentation |
| 3.3.0#15 [fixed] | Session switches keep the latest conversation connected with its own tool and context panels | TUI presentation |
| 3.3.0#16 [fixed] | The `Grep` tool row shows a cut-off search result as truncated instead of as an extra file | TUI presentation |
| 3.3.0#17 [removed] | The `/sessions` and `/copy` hints no longer appear under the prompt | Slash commands (`/copy`, local only) |
| 3.3.0#18 [security] | Upgrading an agent no longer widens its `allowedCommands` or `web_fetch.trusted` allowlist | not in my lane (KAS engine / host) |
| 3.4.0#1 [added] | Agent hooks can rewrite a tool call's inputs before it runs | not in my lane (KAS hooks); TUI reads `hook_update` from 3.11.1, see Fields and kinds |
| 3.4.0#2 [added] | Agent hooks can answer a tool call's permission prompt | not in my lane (KAS hooks); TUI reads `hook_update` from 3.11.1, see Fields and kinds |
| 3.4.0#3 [changed] | `/memories` config offers four memory choices, from use and create automatically to off | Memory (deep) |
| 3.4.0#4 [changed] | `--cloud --resume` continues your newest cloud session in `--no-interactive` runs too | not in my lane (host CLI) |
| 3.4.0#5 [changed] | `--no-interactive --cloud` runs say the servers in your local `mcp.json` are not used | not in my lane (host CLI) |
| 3.4.0#6 [changed] | Cloud `/knowledge` add and update say the indexed path is inside the cloud sandbox | not in my lane (KAS engine / host) |
| 3.4.0#7 [changed] | Cloud sessions hide the commands, subcommands and tips for features they cannot run | Slash commands (cloud hiding) |
| 3.4.0#8 [changed] | Ctrl+C twice in a cloud session asks whether the agent keeps working, as `/quit` does | not in my lane (KAS engine / host) |
| 3.4.0#9 [changed] | `/effort` no longer shows a deprecation notice when invoked | Slash commands (`/effort`) |
| 3.4.0#10 [fixed] | New `--no-interactive` sessions now fail when the prompt does not fit the model's context window | not in my lane (host CLI) |
| 3.4.0#11 [fixed] | Startup no longer replaces a `cli.json` that another tool created while Kiro CLI was starting | not in my lane (KAS engine / host) |
| 3.4.0#12 [fixed] | `/help` no longer suggests `/guide` when the current engine does not offer it | TUI presentation |
| 3.4.0#13 [fixed] | Headless runs no longer end early when you merge their errors into stdout with `2>&1` | not in my lane (host CLI) |
| 3.4.0#14 [fixed] | "Compacting conversation..." no longer stays on screen after a turn ends without a compaction result | not in my lane (KAS engine / host) |
| 3.4.0#15 [fixed] | Agent recovers when a request exceeds the model context window instead of failing the turn | not in my lane (KAS engine / host) |
| 3.4.0#16 [fixed] | Context usage indicator refreshes after `/compact` | TUI presentation |
| 3.4.0#17 [fixed] | `file_search` stops after 30 seconds and returns partial results instead of hanging on large trees | not in my lane (KAS engine / host) |
| 3.4.0#18 [fixed] | MCP servers with `oauth` settings in an agent config keep them and can sign in | not in my lane (KAS engine / host) |
| 3.4.0#19 [fixed] | Search tools honor nested `.gitignore` rules | not in my lane (KAS engine / host) |
| 3.4.0#20 [fixed] | Search tools refuse to scan your home folder | not in my lane (KAS engine / host) |
| 3.4.0#21 [fixed] | Going back from a `/tangent` repaints the whole conversation, with its answers instead of `Cancelled` | TUI presentation |
| 3.4.0#22 [fixed] | In fullscreen, `/rewind` no longer shows a stale turn above the forked conversation | TUI presentation |
| 3.4.0#23 [fixed] | `/goal` works without turning on Workflows | Handshake (`settings.goal`) |
| 3.4.0#24 [fixed] | `--list-sessions` lists your cloud sessions in their own group, after this directory's sessions | TUI presentation |
| 3.4.0#25 [fixed] | `--resume` with no session to resume now says so in the TUI | TUI presentation |
| 3.4.0#26 [fixed] | A cloud session with no repository attaches the `./` and `../` files a prompt names | TUI presentation |
| 3.4.0#27 [fixed] | An unknown `--resume-id` now stops with an error instead of opening an empty session | TUI presentation |
| 3.4.0#28 [fixed] | Typing a command this session hides, such as `/sandbox`, now says why it will not run | Handshake (`--sandbox-fs-mode`, `sandboxFsMode`); enforcement not in my lane |
| 3.4.0#29 [fixed] | MCP servers honor nested OAuth scopes when top-level scopes are not configured | not in my lane (KAS engine / host) |
| 3.4.0#30 [fixed] | MCP servers honor the `timeoutMs` connection timeout | not in my lane (KAS engine / host) |
| 3.4.0#31 [fixed] | Sandboxed commands and MCP servers on macOS can use POSIX semaphores | not in my lane (KAS engine / host) |
| 3.4.0#32 [fixed] | `/memories` config shows the memory default a `KIRO_DEFAULT_SETTINGS` file sets, not the built-in one | Memory (deep) |
| 3.4.0#33 [fixed] | Agent monitor output stays at the latest content when its pane shrinks | not in my lane (KAS engine / host) |
| 3.4.0#34 [fixed] | In fullscreen, the scroll-to-bottom pill keeps an accurate new-message count in long conversations | TUI presentation |
| 3.4.0#35 [security] | `@` file suggestions are dropped when a folder is swapped for a symlink during the search | not in my lane (KAS engine / host) |
| 3.4.0#36 [security] | A failed file read no longer retries without approval as a path in your home folder | TUI presentation |
| 3.5.0#1 [added] | Headless run errors name the backend error type, as `errorType`/`retryErrorType` in `stream-json` | not in my lane (host CLI) |
| 3.5.0#2 [added] | `auth.portalUrl` setting chooses the sign-in portal for `kiro-cli login` | not in my lane (host CLI) |
| 3.5.0#3 [added] | Administrators can set the sign-in portal with the `AuthPortalUrl` policy or managed-settings.json | not in my lane (host CLI) |
| 3.5.0#4 [added] | `--oauth-client-id` on `kiro-cli mcp add` for servers whose owner issued Kiro a client ID | not in my lane (host CLI) |
| 3.5.0#5 [added] | Organization sign-in for MCP servers, set up with `kiro-cli mcp idp setup` and used from `/mcp` | Deltas > Routes (`_kiro/mcp/identityProvider/*`) |
| 3.5.0#6 [added] | `kiro-cli.exe` file properties on Windows now show description, company, product name and version | TUI presentation |
| 3.5.0#7 [added] | MCP servers from your organization registry that run as Docker images now connect | not in my lane (KAS engine / host) |
| 3.5.0#8 [added] | Cloud sessions connected to your organization's VPC name it under the input and in `/session-id` | Fields and kinds (`network_configuration`) |
| 3.5.0#9 [added] | `--no-interactive --cloud` runs name the session's VPC connection on stderr or in `stream-json` | Fields and kinds (`network_configuration`) |
| 3.5.0#10 [changed] | Sign-in ignores `auth.portalUrl` and `KIRO_AUTH_PORTAL_URL` when `managed-settings.json` is unreadable | TUI presentation |
| 3.5.0#11 [changed] | Model availability errors now say how to set a fallback model for that model | Deltas > Routes (modelFallback moved to configuration) |
| 3.5.0#12 [changed] | The bundled `publish-pr` workflow now recovers a PR the merge queue removed without merging | not in my lane (KAS engine / host) |
| 3.5.0#13 [fixed] | [V2] Agent no longer hangs when many `preToolUse` hooks run across a batch of parallel tool calls | not in my lane (V2) |
| 3.5.0#14 [fixed] | `--mode` now applies to `--no-interactive` runs with no agent; an unoffered mode stops the run | not in my lane (host CLI) |
| 3.5.0#15 [fixed] | A `--no-interactive --cloud` run refused before its first prompt deletes the sandbox it created | not in my lane (host CLI) |
| 3.5.0#16 [fixed] | A headless `--cloud` prompt that names a local file by path now sends the file to the sandbox | not in my lane (host CLI) |
| 3.5.0#17 [fixed] | A cloud session refuses an agent or mode it cannot run as unavailable there, with no upgrade hint | not in my lane (KAS engine / host) |
| 3.5.0#18 [fixed] | `/sessions rename` now renames a cloud session instead of refusing it as an unknown subcommand | TUI presentation |
| 3.5.0#19 [fixed] | Logging no longer fails on shared Linux hosts where another user owns `/tmp/kiro-log` | not in my lane (KAS engine / host) |
| 3.5.0#20 [fixed] | `kiro-cli acp` sessions now start with your `chat.defaultAgent` and `chat.defaultModel` | not in my lane (host CLI) |
| 3.5.0#21 [fixed] | Resuming a V2 or Classic conversation by its id keeps turns added in V3 unless it changed outside V3 | not in my lane (V2) |
| 3.5.0#22 [fixed] | An edited stdio MCP server that holds a port or lock file now restarts instead of failing to spawn | not in my lane (KAS engine / host) |
| 3.5.0#23 [fixed] | `/spec`: asking to mark a task done updates the task instead of getting a prose reply | not in my lane (KAS engine / host) |
| 3.5.0#24 [fixed] | An invalid file attachment no longer makes every later prompt in the session fail | TUI presentation |
| 3.5.0#25 [fixed] | Re-attaching a corrected file under the same name now sends the new upload, not the old one | TUI presentation |
| 3.5.0#26 [fixed] | Updates no longer install a hidden per-user copy over a Kiro CLI installed for all users on Windows | not in my lane (host CLI) |
| 3.5.0#27 [fixed] | Enter on a `/model` setting steps its value as in `/settings`, not back to the model list | Handshake (`sharedModelPicker`); otherwise TUI presentation |
| 3.5.0#28 [fixed] | Switching modes in a cloud session no longer shows a false warning that the switch was undone | TUI presentation |
| 3.5.0#29 [fixed] | A model request retried after a long wait no longer fails with `Token expired` | not in my lane (KAS engine / host) |
| 3.5.0#30 [fixed] | A power skill the model read keeps applying after the conversation is summarized | not in my lane (KAS engine / host) |
| 3.5.0#31 [fixed] | A shell command that never confirms it stopped no longer leaves the session stuck | not in my lane (KAS engine / host) |
| 3.5.0#32 [fixed] | MCP sign-in no longer fails to refresh when the server token endpoint answers with a redirect | not in my lane (KAS engine / host) |
| 3.5.0#33 [fixed] | Requirements analysis on a bugfix spec now explains that it applies only to feature specs | not in my lane (KAS engine / host) |
| 3.5.0#34 [fixed] | The first prompt no longer hangs in a home folder that links to cloud storage such as OneDrive | TUI presentation |
| 3.5.0#35 [fixed] | A cloud session loads again after its sandbox restarts instead of reporting it is held elsewhere | not in my lane (KAS engine / host) |
| 3.5.0#36 [fixed] | `/spec` checkpoints now run where `tasks.md` places them instead of after every other task | not in my lane (KAS engine / host) |
| 3.5.0#37 [security] | Warn when an agent's V2 `toolsSettings` deny has no matching V3 `permissions` deny rule | TUI presentation |
| 3.5.0#38 [security] | `kiro-cli serve` requires the bearer token it prints at startup on every connection | not in my lane (host CLI) |
| 3.5.0#39 [security] | Remote MCP sign-in no longer lets a malicious server obtain a code issued to another app | not in my lane (KAS engine / host) |
| 3.6.0#1 [added] | Administrators can turn off the V2 agent on a device with `cli_v2.enabled` in `managed-settings.json` | not in my lane (V2) |
| 3.6.0#2 [added] | Startup notes when a stored login takes precedence over `KIRO_API_KEY` | Env vars |
| 3.6.0#3 [added] | Transpose (`Ctrl+T`, `Alt+T`) and word case (`Alt+U`, `Alt+L`, `Alt+C`) keys in text fields | TUI presentation |
| 3.6.0#4 [added] | Notifications section in `/settings` with alert, method and sound controls | Slash commands (`/settings` rows, TUI-local) |
| 3.6.0#5 [added] | Stable releases include an all-users Windows installer (kiro-cli-x86_64-pc-windows-msvc-system.msi) for adm... | not in my lane (host CLI) |
| 3.6.0#6 [added] | Kiro plays a chime or pulse with each notification, beside the bell or banner | Slash commands (`/settings` rows, TUI-local) |
| 3.6.0#7 [added] | SubagentStop hooks can ask a subagent to keep working before it finishes | not in my lane (KAS hooks); TUI reads `hook_update` from 3.11.1, see Fields and kinds |
| 3.6.0#8 [added] | `/recap` to show a short recap of the conversation so far | Deltas > Routes (`_kiro/session/recap`), Slash commands |
| 3.6.0#9 [changed] | Tool calls, edits included, show as a short ledger under the agent's reply and fold into one line when the ... | not in my lane (KAS engine / host) |
| 3.6.0#10 [changed] | Search boxes and single-line fields in the terminal UI now take the full text editing keys | TUI presentation |
| 3.6.0#11 [changed] | `chat.enableSessionRecap` generates the recap when you leave the terminal, not after every turn; it needs a... | Deltas > Routes (`_kiro/session/recap`), Slash commands |
| 3.6.0#12 [changed] | Tool cards, shell output and thinking blocks no longer repeat a Ctrl+O hint on every row | TUI presentation |
| 3.6.0#13 [changed] | A hook's output over 3,000 characters is saved in full to a file the model can read, not only cut | not in my lane (KAS hooks); TUI reads `hook_update` from 3.11.1, see Fields and kinds |
| 3.6.0#14 [changed] | `/theme` opens the theme picker without a notice saying it moved to `/settings theme` | TUI presentation (`KIRO_THEME`, rollout `themes_v2`) |
| 3.6.0#15 [changed] | `/fullscreen` now remembers your choice, so new sessions start fullscreen or inline the way you left it | TUI presentation |
| 3.6.0#16 [fixed] | A local session you switch back to with `/chat` shows its prompts and tool cards again | TUI presentation |
| 3.6.0#17 [fixed] | Startup no longer stalls for seconds when `KIRO_API_KEY` is set alongside a stored login | Env vars |
| 3.6.0#18 [fixed] | `kiro-cli acp` now upgrades V2 agent configs on launch like `kiro-cli chat` | not in my lane (V2) |
| 3.6.0#19 [fixed] | Answering a tool approval no longer resets the elapsed time of a parallel tool already running | TUI presentation |
| 3.6.0#20 [fixed] | With both a `kiro-cli login` and `KIRO_API_KEY` set, chats now use the login instead of the key | Env vars |
| 3.6.0#21 [fixed] | A thinking indicator no longer flashes after a reply finishes streaming | TUI presentation |
| 3.6.0#22 [fixed] | Colors render correctly inside GNU screen and other terminals that do not pass 24-bit color | TUI presentation |
| 3.6.0#23 [fixed] | Chat prompt input wraps correctly when it spans multiple rows, keeping the cursor where it belongs | TUI presentation |
| 3.6.0#24 [fixed] | MCP sign-ins are no longer lost when two terminals sign in at the same time | not in my lane (KAS engine / host) |
| 3.6.0#25 [fixed] | Clicking a row in the workflow monitor's scrolled output expands the row under the pointer | not in my lane (KAS engine / host) |
| 3.6.0#26 [fixed] | Text you drag-select in the agent monitor's output pane now stays put while the agent streams, and is copie... | not in my lane (KAS engine / host) |
| 3.6.0#27 [fixed] | Resuming a session open in another terminal now exits instead of blocking the chat until you quit | TUI presentation |
| 3.6.0#28 [fixed] | Mermaid flowcharts draw each `subgraph` in its own `direction`, even when links point to it | TUI presentation |
| 3.6.0#29 [fixed] | [V2] `--delete-session` now also removes the session's saved prompt history | not in my lane (V2) |
| 3.6.0#30 [fixed] | Tabs, carriage returns or emoji no longer duplicate rows or shift borders in the terminal UI | TUI presentation |
| 3.6.0#31 [fixed] | Files left behind by older versions are now cleaned up at launch instead of lingering for weeks | TUI presentation |
| 3.6.0#32 [fixed] | On macOS and Linux, a killed terminal's sessions stay locked while its agent is still running | not in my lane (KAS engine / host) |
| 3.6.0#33 [fixed] | Detached `docker run` commands are no longer rejected as long-running shell commands | not in my lane (KAS engine / host) |
| 3.6.0#34 [fixed] | MCP sign-in can request extra permissions when a server needs them | not in my lane (KAS engine / host) |
| 3.6.0#35 [fixed] | Older stdio MCP servers start once per connection instead of twice | not in my lane (KAS engine / host) |
| 3.6.0#36 [fixed] | Reading saved output from the current session no longer asks for extra file access | TUI presentation |
| 3.6.0#37 [fixed] | Resumed sessions preserve the original tool names for subagent calls | not in my lane (KAS engine / host) |
| 3.6.0#38 [fixed] | Fullscreen no longer leaves garbled rows that only a terminal resize cleared | TUI presentation |
| 3.6.0#39 [fixed] | Resizing the terminal in fullscreen no longer copies the screen into iTerm2 scrollback | TUI presentation |
| 3.6.0#40 [fixed] | Shell commands such as `!less` and `!vim` now hand fullscreen back cleanly when they exit | not in my lane (KAS engine / host) |
| 3.6.0#41 [fixed] | MCP tools receive the empty lists and empty objects the model sent instead of having them dropped | not in my lane (KAS engine / host) |
| 3.6.0#42 [fixed] | Slow HTTP MCP servers no longer hold up the startup of local stdio MCP servers | not in my lane (KAS engine / host) |
| 3.6.0#43 [fixed] | A cancelled or denied tool call names the tool instead of a generic "file" | TUI presentation |
| 3.6.0#44 [fixed] | Emptying `mcp.json` now also removes its organization sign-in requirement | TUI presentation |
| 3.6.0#45 [fixed] | The description beside the prompt for commands like `/feedback` is now readable on dark backgrounds | TUI presentation |
| 3.6.0#46 [fixed] | Keys pressed just as a new screen or panel appears are no longer dropped | TUI presentation |
| 3.6.0#47 [fixed] | MCP tools on servers that run tool calls as tasks return their results instead of failing | not in my lane (KAS engine / host) |
| 3.6.0#48 [fixed] | Background updates no longer leave a full copy of the new binary beside kiro-cli each time a session is kil... | TUI presentation |
| 3.6.0#49 [fixed] | Mouse text selection now works in `/transcript`, `!less` and other programs opened from fullscreen | TUI presentation |
| 3.6.0#50 [fixed] | With an External IdP login stored next to a Builder ID or social login, `kiro-cli whoami` now names the Ext... | not in my lane (host CLI) |
| 3.6.0#51 [fixed] | Backspace, Delete and the arrow keys treat an emoji in the prompt as one character instead of leaving `�` | TUI presentation |
| 3.6.0#52 [fixed] | Pressing Esc while Kiro is busy no longer types stray text such as `[6~` or `[41;3R` into the prompt | TUI presentation |
| 3.6.0#53 [security] | Approval cards show control characters in a command or URL escaped instead of hiding them | TUI presentation |
| 3.6.0#54 [security] | Terminal links whose target holds a control character are shown as plain text | TUI presentation |
| 3.6.1#1 [fixed] | MCP sign-in works again with identity providers that allow only the `/oauth/callback` redirect path | not in my lane (KAS engine / host) |
| 3.6.2#1 [added] | Permission prompts offer "Allow once and enable Approve for me" to turn it on for the workspace | Unreleased/dark (presets, last_line_verdict); prompt option is TUI-local (`enable Approve for me` 0 -> 1 at 3.6.2) |
| 3.6.2#2 [changed] | The lean density preset shows why each tool call runs | TUI presentation |
| 3.6.2#3 [changed] | Esc no longer collapses expanded tool output; Ctrl+O does | TUI presentation |
| 3.6.2#4 [fixed] | Approval and question notifications now work in terminals that don't report focus, such as tmux with focus-... | TUI presentation |
| 3.6.2#5 [fixed] | Ctrl+O no longer hides the prompt or leaves a "Viewing detailed tool output" hint | TUI presentation |
| 3.6.2#6 [fixed] | An expired Social login is retried during client setup when its refresh returns HTTP 503, before falling ba... | not in my lane (host CLI) |
| 3.6.2#7 [fixed] | Keys typed while Kiro CLI starts outside tmux or screen no longer go missing or show up as � | TUI presentation |
| 3.6.2#8 [fixed] | A voice helper that fails while Space is held now shows an error notice instead of crashing the TUI to "Som... | TUI presentation |
| 3.6.2#9 [fixed] | Calls that roll out of a live tool batch's three rows now fold into its top row, not vanish | TUI presentation |
| 3.7.0#1 [added] | `/sandbox` File mode, set by `fsMode` in `sandbox.json`, now applies to sandboxed commands | Handshake (`--sandbox-fs-mode`, `sandboxFsMode`); enforcement not in my lane |
| 3.7.0#2 [added] | Terminals that implement the Program Resume Protocol (OSC 7577) can bring back your conversation after they... | Env vars (`KIRO_PROGRAM_RESUME_PID`), TUI-local |
| 3.7.0#3 [added] | A `UserPromptSubmit` hook can block a prompt by printing `{"decision":"block"}` and exiting 0 | not in my lane (KAS hooks); TUI reads `hook_update` from 3.11.1, see Fields and kinds |
| 3.7.0#4 [added] | Skills that your MCP servers serve are now offered to the agent alongside your own skills | not in my lane (KAS engine / host) |
| 3.7.0#5 [changed] | [V2] Switching to the Plan agent no longer prints a welcome line | not in my lane (V2) |
| 3.7.0#6 [changed] | Faster startup: the first screen no longer waits on theme, tmux and git checks | TUI presentation |
| 3.7.0#7 [changed] | Leaving a session stops work left running in it: workflows pause and compactions end | not in my lane (KAS engine / host) |
| 3.7.0#8 [changed] | Returning to a session you left asks again for tool permissions granted for that session | TUI presentation |
| 3.7.0#9 [changed] | Recovering from a conversation too large for the model is now faster and uses fewer credits | not in my lane (KAS engine / host) |
| 3.7.0#10 [changed] | A very large write diff may be shown from a faster line match instead of the exact diff | TUI presentation |
| 3.7.0#11 [fixed] | [V2] `tool_search` no longer calls an MCP server's tools missing while the server starts or waits for autho... | not in my lane (V2) |
| 3.7.0#12 [fixed] | Session switching keeps the chosen session's tools, panels and repository footer | TUI presentation |
| 3.7.0#13 [fixed] | On macOS and Linux, Ctrl+C at a pre-chat menu, such as the login prompt, no longer hides the cursor | not in my lane (host CLI) |
| 3.7.0#14 [fixed] | The `/`, `@` and command option menus shrink to fit short terminals so the prompt stays visible | TUI presentation |
| 3.7.0#15 [fixed] | `kiro-cli settings` `--delete` no longer reports success when the key is set only in the other scope | not in my lane (host CLI) |
| 3.7.0#16 [fixed] | `kiro-cli settings` rejects non-boolean values for the telemetry and content-sharing opt-outs | not in my lane (host CLI) |
| 3.7.0#17 [fixed] | `--no-interactive` runs end after the model's reply instead of appending more replies after compaction | not in my lane (host CLI) |
| 3.7.0#18 [fixed] | [V2] `/chat save <name>` no longer overwrites an existing `<name>.json` without `--force` | not in my lane (V2) |
| 3.7.0#19 [fixed] | `/context remove` now reports an error for a path that is not in context instead of claiming it was removed | TUI presentation |
| 3.7.0#20 [fixed] | `/goal clear` cancels the active goal instead of starting a new goal named "clear" | Handshake (`settings.goal`) |
| 3.7.0#21 [fixed] | `/tangent ls` keeps each tangent on one line, shortening a long name so `[current]` stays whole | TUI presentation |
| 3.7.0#22 [fixed] | `--no-interactive` runs tell the model it runs in Kiro CLI, not Kiro IDE | not in my lane (host CLI) |
| 3.7.0#23 [fixed] | Long output from a failing, `Stop` or `SubagentStop` hook is now saved in full for the model | not in my lane (KAS hooks); TUI reads `hook_update` from 3.11.1, see Fields and kinds |
| 3.7.0#24 [fixed] | MCP tools that return only structured content now pass their result to the model | not in my lane (KAS engine / host) |
| 3.7.0#25 [fixed] | Shell commands that end in `:<digits>`, such as `docker pull node:22`, are no longer refused | not in my lane (KAS engine / host) |
| 3.7.0#26 [fixed] | A `UserPromptSubmit` hook that exits with code 2 now stops the prompt before it reaches the model | not in my lane (KAS hooks); TUI reads `hook_update` from 3.11.1, see Fields and kinds |
| 3.7.0#27 [fixed] | Resuming with a full session id no longer lists every saved session first | TUI presentation |
| 3.7.0#28 [fixed] | `--cloud --resume-id` accepts a full `sess_<id>` instead of rejecting it as too short | TUI presentation |
| 3.7.0#29 [fixed] | Typing no longer lags for seconds after startup when many sessions are saved | TUI presentation |
| 3.7.0#30 [fixed] | `/sessions` no longer hides new chats when reopened right after closing | TUI presentation |
| 3.7.0#31 [fixed] | Picking another session while a turn is running is refused with a message instead of switching away | TUI presentation |
| 3.7.0#32 [fixed] | On Windows, the first `!` command in a session no longer holds the screen while finding PowerShell | not in my lane (KAS engine / host) |
| 3.7.0#33 [fixed] | The sessions dashboard (Ctrl+E) no longer freezes for tens of seconds on a large session store | TUI presentation |
| 3.7.0#34 [fixed] | Menus and panels that size to their content no longer measure at the old terminal width after a resize | TUI presentation |
| 3.7.0#35 [fixed] | A compaction that returns an empty summary now fails instead of staying on `Compacting conversation...` | not in my lane (KAS engine / host) |
| 3.7.0#36 [fixed] | A workflow that ends during a turn keeps its finished or failed notice after you reopen the session | not in my lane (KAS engine / host) |
| 3.7.0#37 [fixed] | Output of a running command no longer lags behind when `AWS_CONTAINER_CREDENTIALS_FULL_URI` is set | TUI presentation |
| 3.7.0#38 [fixed] | `Stop` and `SubagentStop` hooks that print a top-level block decision with `hookSpecificOutput` now block | not in my lane (KAS hooks); TUI reads `hook_update` from 3.11.1, see Fields and kinds |
| 3.7.0#39 [fixed] | Turning on `/sandbox` mid-session no longer blocks every network host, or every command on Windows | Handshake (`--sandbox-fs-mode`, `sandboxFsMode`); enforcement not in my lane |
| 3.7.0#40 [fixed] | The per-turn credits line no longer shows a Unicode bullet in ASCII mode or with icons off | TUI presentation |
| 3.7.0#41 [fixed] | Showing a write with a diff of thousands of lines no longer freezes the terminal UI for seconds | TUI presentation |
| 3.7.0#42 [security] | [V2] `grep` and `glob` no longer return files inside `deniedPaths` when searching a parent folder, unless a... | not in my lane (V2) |
| 3.7.0#43 [security] | [V2] A `glob` pattern that starts in another folder is now checked against that folder's permissions instea... | not in my lane (V2) |
| 3.7.0#44 [security] | MCP servers sandboxed with `mcpSandboxing` can no longer write to protected `~/.kiro` paths | not in my lane (KAS engine / host) |
| 3.7.0#45 [security] | On Linux, sandboxed commands can no longer use the D-Bus session bus to run outside the sandbox | not in my lane (KAS engine / host) |
| 3.7.0#46 [security] | Organization sandbox settings (required, file mode, network mode) now apply to `/sandbox` | Handshake (`--sandbox-fs-mode`, `sandboxFsMode`); enforcement not in my lane |
| 3.7.0#47 [security] | Sandboxed shell commands now obey your file permission rules, such as an `fs_write` deny | not in my lane (KAS engine / host) |
| 3.7.0#48 [security] | An MCP config that fails to parse no longer copies its contents, such as credentials, into logs | not in my lane (KAS engine / host) |
| 3.7.1#1 [added] | Skills now load from `skills` in the shared `.agents` folder, at home and in each workspace | not in my lane (KAS engine / host) |
| 3.7.1#2 [fixed] | `/theme` now shows in autocomplete | TUI presentation (`KIRO_THEME`, rollout `themes_v2`) |
| 3.7.1#3 [fixed] | `/theme auto`, `/theme dark` and `/theme light` now apply that theme directly | TUI presentation (`KIRO_THEME`, rollout `themes_v2`) |
| 3.7.1#4 [fixed] | Panels opened in a new cloud session no longer select a row above the one clicked in fullscreen | TUI presentation |
| 3.7.1#5 [fixed] | Clicks after leaving fullscreen, clearing the screen, or resuming with `fg` land on the row clicked | TUI presentation |
| 3.7.1#6 [fixed] | An MCP server's sign-in is no longer revoked after another session refreshed its token | not in my lane (KAS engine / host) |
| 3.7.1#7 [fixed] | Skills whose front matter values are invalid YAML, such as `argument-hint: [pr] [base]`, now load | not in my lane (KAS engine / host) |
| 3.7.1#8 [security] | In an untrusted workspace, writes to the `skills` folder in `.agents` now ask for approval | not in my lane (KAS engine / host) |
| 3.8.0#1 [added] | `/memories` can sync memories across your signed-in devices and offers three memory choices | Memory (deep) |
| 3.8.0#2 [added] | `/memories` imports and exports memories and shows how often Kiro used each one | Memory (deep) |
| 3.8.0#3 [fixed] | A question or MCP input request that arrives while a session loads is no longer dismissed | not in my lane (KAS engine / host) |
| 3.8.1#1 [added] | `/review` asks Kiro to review your branch before you open a pull request; turn it on with Kiro Review (Prev... | Slash commands (`/review`), Routes (`_kiro/codeReview/*`) |
| 3.8.1#2 [fixed] | `kiro-cli acp` now applies the compaction and tool search settings saved in `cli.json` | Handshake (`compaction.autoCompactionThreshold`) |
| 3.8.1#3 [fixed] | Non-interactive runs wait up to `mcp.noInteractiveTimeout` for MCP servers before the first turn | not in my lane (KAS engine / host) |
| 3.8.1#4 [fixed] | Typing inside tmux no longer lags over SSH from tmux repainting the whole screen on every key | TUI presentation |
| 3.8.1#5 [fixed] | Typing no longer lags while a long reply or a long code block streams | TUI presentation |
| 3.8.1#6 [fixed] | `/sessions` search lists cloud sessions whose title matches, even when many local sessions match | TUI presentation |
| 3.8.1#7 [fixed] | The drag-copy notice says where the copy went, or how to fix a failed copy in tmux or Terminal.app | TUI presentation |
| 3.8.1#8 [fixed] | Copying inside tmux now reaches the terminal clipboard whatever the tmux `set-clipboard` setting | TUI presentation |
| 3.8.1#9 [security] | [V2] Read-only AWS calls ask for approval when their arguments could redirect them or write a file | not in my lane (V2) |
| 3.8.2#1 [fixed] | Bug fixes and stability improvements | TUI presentation |
| 3.9.0#1 [added] | Long shell commands and subagents can keep running as background jobs while you work | Deltas > Routes (`_kiro/job/*`), Handshake (`subagentSessions`) |
| 3.9.0#2 [added] | Agent Plugin `hooks.json` handlers now run on `SessionStart`, `UserPromptSubmit`, tool use and `Stop` | not in my lane (KAS hooks); TUI reads `hook_update` from 3.11.1, see Fields and kinds |
| 3.9.0#3 [added] | Agent Plugin MCP servers can set Kiro options such as `disabled` in a `dev.kiro` extension | not in my lane (KAS engine / host) |
| 3.9.0#4 [added] | `oauth.issuer` in `mcp.json` pins an MCP server's sign-in to that authorization server | not in my lane (KAS engine / host) |
| 3.9.0#5 [added] | `kiro-cli acp` accepts `--workspace-trust` so an ACP client can open a workspace as untrusted | not in my lane (host flag); noted under Env vars > Spawn |
| 3.9.0#6 [changed] | Redesigned `/model` picker with search, sort and a page to choose which models it lists | Handshake (`sharedModelPicker`); otherwise TUI presentation |
| 3.9.0#7 [changed] | Ctrl+Z inside a full-screen `!` command now pauses and resumes only that command, not Kiro CLI | TUI presentation |
| 3.9.0#8 [changed] | A `PreCompact` or `PostCompact` hook `matcher` now selects the compaction reason, such as `manual` | not in my lane (KAS hooks); TUI reads `hook_update` from 3.11.1, see Fields and kinds |
| 3.9.0#9 [changed] | An Agent Plugin 1.1 manifest with a mistyped field now stops the plugin from loading | not in my lane (KAS engine / host) |
| 3.9.0#10 [changed] | Spec mode no longer starts a subagent for each spec document | not in my lane (KAS engine / host) |
| 3.9.0#11 [changed] | An Agent Plugin with an invalid `hooks.json` no longer loads, skills and MCP servers included | not in my lane (KAS hooks); TUI reads `hook_update` from 3.11.1, see Fields and kinds |
| 3.9.0#12 [fixed] | [V2] MCP tool calls now honor the server's `timeoutMs` instead of waiting forever | not in my lane (V2) |
| 3.9.0#13 [fixed] | Windows updates no longer break the install, and sessions say when an update is waiting or failed | not in my lane (host CLI) |
| 3.9.0#14 [fixed] | `kiro-cli logout` now reports an error when a stored credential cannot be deleted | not in my lane (host CLI) |
| 3.9.0#15 [fixed] | In `--no-interactive` runs, the agent is told when a tool is not allowed instead of getting an error | not in my lane (host CLI) |
| 3.9.0#16 [fixed] | Typing no longer lags while a very long reply streams in the chat | TUI presentation |
| 3.9.0#17 [fixed] | [V2] A prompt sent right after a turn ends no longer reports finished before it runs | not in my lane (V2) |
| 3.9.0#18 [fixed] | Improved mouse and clipboard support inside GNU screen | TUI presentation |
| 3.9.0#19 [fixed] | Ctrl+C in `!less`, `!top` or the `/transcript` pager no longer quits Kiro CLI | TUI presentation |
| 3.9.0#20 [fixed] | Starting Kiro CLI inside tmux or GNU screen no longer drops typed keys or shows stray text | TUI presentation |
| 3.9.0#21 [fixed] | Pressing the left arrow in a tool approval prompt no longer declines the tool; Esc still does | TUI presentation |
| 3.9.0#22 [fixed] | A temporary token refresh failure no longer signs you out of Builder ID or IAM Identity Center | not in my lane (KAS engine / host) |
| 3.9.0#23 [fixed] | If the agent engine exits unexpectedly, the chat restarts it instead of refusing every prompt | Env vars > Spawn (composite / owned-KAS lifecycle), STATIC only |
| 3.9.0#24 [fixed] | Pasted images now show correctly in the prompt and the chat, including resumed sessions | TUI presentation |
| 3.9.0#25 [fixed] | Chats opened from the startup `--sessions` or `--resume-picker` list now show agent-started replies | TUI presentation |
| 3.9.0#26 [fixed] | Running tool calls in a folded batch now shimmer in step, also while an approval waits | TUI presentation |
| 3.9.0#27 [fixed] | A memory sync choice made in the Kiro IDE on the same machine now reaches Kiro CLI without a restart | Memory (deep) |
| 3.9.0#28 [fixed] | A message sent while a tool runs no longer makes the agent stop early with a placeholder reply | not in my lane (KAS engine / host) |
| 3.9.0#29 [fixed] | `/memories` import and export work for every user instead of saying they are coming soon | Memory (deep) |
| 3.9.0#30 [fixed] | `PreCompact` and `PostCompact` hooks on a manual `/compact` now run for their full `timeout` | not in my lane (KAS hooks); TUI reads `hook_update` from 3.11.1, see Fields and kinds |
| 3.9.0#31 [fixed] | Quitting while the agent is still stopping no longer lets another terminal open the session early | not in my lane (KAS engine / host) |
| 3.9.0#32 [security] | `kiro-cli acp` with `--workspace-trust=untrusted` no longer loads Agent Plugins that have hooks | not in my lane (host flag); noted under Env vars > Spawn |
| 3.9.0#33 [security] | On Linux, a sandboxed MCP server can no longer read a denied file through a symlinked path | not in my lane (KAS engine / host) |
| 3.9.0#34 [security] | Sandboxed commands can no longer write the `.kiro` agents, hooks, workflows and powers folders | not in my lane (KAS engine / host) |
| 3.9.0#35 [security] | Spec task tools refuse a `tasks.md` outside the workspace instead of reading or writing it | not in my lane (KAS engine / host) |
| 3.10.0#1 [added] | `chat.mouseCapture` setting to leave the mouse to your terminal or tmux | Env vars (`KIRO_MOUSE_CAPTURE`), TUI-local |
| 3.10.0#2 [added] | Double-click selects a word, path or URL and triple-click a row in fullscreen | TUI presentation |
| 3.10.0#3 [changed] | `/fullscreen` notices are shorter and give tmux users selection and scrolling tips | TUI presentation |
| 3.10.0#4 [changed] | `!` commands keep their output intact and run in a live terminal card in fullscreen | TUI presentation |
| 3.10.0#5 [changed] | Upgraded V2 agents keep V2 file rules; a deny with a variable like `$TMPDIR/**` can turn off the tool | not in my lane (V2) |
| 3.10.0#6 [fixed] | Long tables no longer repeat rows while they stream, and a cancelled table is marked incomplete | TUI presentation |
| 3.10.0#7 [fixed] | When the sign-in service is down, chat says so instead of asking you to log in again | TUI presentation |
| 3.10.0#8 [fixed] | A prompt passed on the command line waits up to 30 seconds for MCP servers to connect | not in my lane (KAS engine / host) |
| 3.10.0#9 [fixed] | The fullscreen `Ctrl+X` tray caps long messages at half the screen | TUI presentation |
| 3.10.0#10 [fixed] | Fullscreen scrolling no longer overshoots on fast wheel bursts | TUI presentation |
| 3.10.0#11 [fixed] | A message typed during a turn no longer reaches the model when a `UserPromptSubmit` hook refuses it | not in my lane (KAS hooks); TUI reads `hook_update` from 3.11.1, see Fields and kinds |
| 3.10.0#12 [fixed] | A shell command killed by a signal now shows as failed instead of succeeded | not in my lane (KAS engine / host) |
| 3.10.0#13 [fixed] | `/rewind` can now go back to a prompt that compaction summarized | not in my lane (KAS engine / host) |
| 3.10.0#14 [fixed] | Images are no longer sent to models that only accept text | not in my lane (KAS engine / host) |
| 3.10.0#15 [fixed] | Two installed Kiro CLI versions no longer overwrite each other's runtime files | Env vars > Spawn (composite / owned-KAS lifecycle), STATIC only |
| 3.10.0#16 [security] | [V2] `use_aws` rejects `--endpoint-url`, `--ca-bundle` and `--no-verify-ssl` | not in my lane (V2) |
| 3.10.0#17 [security] | On Windows, pasting an image runs PowerShell from System32, not one in the current folder | not in my lane (KAS engine / host) |
| 3.10.0#18 [security] | A PowerShell command with a backslash-escaped quote no longer bypasses tool policy | not in my lane (KAS engine / host) |
| 3.10.0#19 [security] | A repository's git config can no longer run programs outside the sandbox during `/review` | not in my lane (KAS engine / host) |
| 3.10.0#20 [security] | A sandboxed MCP server can no longer read a denied file through a wildcard rule and a symlink | not in my lane (KAS engine / host) |
| 3.10.0#21 [security] | Shell commands that run `export` or set a variable on their own are now checked by tool policy | not in my lane (KAS engine / host) |
| 3.10.0#22 [security] | Two MCP servers declared with the same URL no longer share or replace each other's OAuth sign-in | not in my lane (KAS engine / host) |
| 3.10.1#1 [added] | `/mcp` can add, replace or remove an MCP server's OAuth client secret | Deltas > Routes (`_kiro/mcp/oauth/*`) |
| 3.10.1#2 [added] | `kiro-cli mcp add --oauth-mode client-credentials` for MCP servers that sign in without a browser | not in my lane (host CLI) |
| 3.10.1#3 [added] | In jj repositories, the status line shows the change ID and nearest bookmark | TUI presentation |
| 3.10.1#4 [changed] | Thinking and tool calls fold into a row above each answer; `Ctrl+O` shows the latest turn's steps | TUI presentation |
| 3.10.1#5 [fixed] | Pressing a `/settings` toggle twice quickly now changes it twice | TUI presentation |
| 3.10.1#6 [fixed] | `kiro-cli acp` sessions now respect the saved `chat.enableKnowledge` setting | not in my lane (host CLI) |
| 3.10.1#7 [fixed] | cmux, Herdr and other OSC 7501 terminals keep showing Kiro as working while a background job runs | TUI presentation |
| 3.10.2#1 [changed] | ASCII typed at the end of the prompt now appears immediately | TUI presentation |
| 3.10.2#2 [fixed] | Errors in turns the agent starts itself, such as after a background job ends, now show in the chat | not in my lane (KAS engine / host); related: Routes (`_kiro/job/*`) |
| 3.10.2#3 [fixed] | Shell escape (`!`) commands that start with `-` or `+` run as commands instead of shell options | TUI presentation |
| 3.10.2#4 [fixed] | `kiro-cli login` shows a readable sign-in code on light backgrounds and prints errors on a new line | not in my lane (host CLI) |
| 3.10.2#5 [fixed] | The Workflows row in `/settings` says a change takes effect after a restart | not in my lane (KAS engine / host) |
| 3.10.2#6 [fixed] | Double-clicks no longer sometimes register as two single clicks | TUI presentation |
| 3.10.2#7 [fixed] | An emoji typed right after Esc then O in the prompt no longer shows as a replacement character | TUI presentation |
| 3.10.2#8 [fixed] | Windows launches reuse the extracted bundled runtime instead of extracting it again each time | TUI presentation |
| 3.10.2#9 [security] | On Windows, system tools and clipboard copy run from System32, never from the current folder | TUI presentation |
| 3.10.2#10 [security] | `kiro-cli crew` installs Kiro Crew without piping a `curl` download into a shell | not in my lane (host CLI) |
| 3.10.3#1 [added] | `postToolUse` hooks can report findings to the model after a tool call succeeds | not in my lane (KAS hooks); TUI reads `hook_update` from 3.11.1, see Fields and kinds |
| 3.10.3#2 [added] | A warning above the prompt and in `/context show` when always-on steering is too large | not in my lane (KAS engine / host) |
| 3.10.3#3 [changed] | Consecutive subagent calls from the model now run in parallel | not in my lane (KAS engine / host) |
| 3.10.3#4 [changed] | Agent `file://` resources can fill half the context window instead of a fixed 100K characters | not in my lane (KAS engine / host) |
| 3.10.3#5 [changed] | The usage line after each turn is shorter, with plain figures and their units | TUI presentation |
| 3.10.3#6 [changed] | Amazon Q Developer Pro users who reach the monthly limit are pointed to a Kiro subscription | TUI presentation |
| 3.10.3#7 [fixed] | After a cancelled turn, the model sees the partial reply and continues instead of starting over | not in my lane (KAS engine / host) |
| 3.10.3#8 [fixed] | Stopping a turn cancels the MCP tool call the server is still running | not in my lane (KAS engine / host) |
| 3.10.3#9 [fixed] | `/clear` no longer leaves earlier prompts on screen | TUI presentation |
| 3.10.3#10 [fixed] | `/hooks` table no longer runs past the edge of a narrow terminal | TUI presentation |
| 3.10.3#11 [fixed] | Global hooks fire once, not twice, when `$HOME` is reached through a symlink | not in my lane (KAS hooks); TUI reads `hook_update` from 3.11.1, see Fields and kinds |
| 3.10.3#12 [fixed] | A permission rule with a long `exclude` list no longer denies every tool call | not in my lane (KAS engine / host) |
| 3.10.3#13 [fixed] | A sandbox deny or ask rule on a wildcard name like `.env.*` no longer hides the whole workspace | not in my lane (KAS engine / host) |
| 3.10.3#14 [fixed] | The agent upgrade warning no longer lists kept file rules as missing | not in my lane (KAS engine / host) |
| 3.10.3#15 [fixed] | Shell commands the agent aims at another folder no longer run in the workspace root by mistake | not in my lane (KAS engine / host) |
| 3.10.3#16 [fixed] | `grep_search` keeps its matches when a context line is very long | not in my lane (KAS engine / host) |
| 3.10.3#17 [fixed] | API key sessions use the fallback models the key owner chose | not in my lane (KAS engine / host); related: Routes (modelFallback) |
| 3.10.3#18 [fixed] | `kiro-cli login` shows the real error when no Kiro endpoint is reachable, not a no-access message | not in my lane (host CLI) |
| 3.10.3#19 [fixed] | `kiro-cli acp` answers `initialize` correctly and keeps image data that comes with a `uri` | not in my lane (host CLI) |
| 3.10.3#20 [fixed] | MCP servers signed by an internal CA in the Linux system store connect on older distros like RHEL 8 | Env vars (`NODE_EXTRA_CA_CERTS`) |
| 3.10.3#21 [fixed] | Kiro exits cleanly, with no Application Error, when another program takes over the terminal | TUI presentation |
| 3.10.3#22 [fixed] | Kiro CLI no longer hangs when `cli.json` is a FIFO or a device link | not in my lane (KAS engine / host) |
| 3.10.3#23 [fixed] | Windows background auto-update installs after exit, even when the terminal window closes | not in my lane (host CLI) |
| 3.10.3#24 [fixed] | Windows auto-update survives scheduled-task shutdown when the task lets child processes outlive it | not in my lane (host CLI) |
| 3.10.3#25 [fixed] | [V2] A failed or empty slash prompt no longer blocks later prompts until restart | not in my lane (V2) |
| 3.10.3#26 [security] | A recursive delete of a drive root or the home folder is refused under every permission setting | not in my lane (KAS engine / host) |
| 3.10.3#27 [security] | The sandbox keeps commands away from login tokens, other sessions' files and, on WSL2, the host | not in my lane (host CLI) |
| 3.10.3#28 [security] | The `knowledge` tool checks read permission before it indexes a path | not in my lane (KAS engine / host) |
| 3.11.0#1 [added] | Device code sign-in through an organization's identity provider (Microsoft Entra ID, Okta) | not in my lane (host CLI) |
| 3.11.0#2 [added] | `--workspace-trust=untrusted` runs headless chat with no workspace config and no hooks at all | not in my lane (host flag); noted under Env vars > Spawn |
| 3.11.0#3 [added] | Untrusted headless runs and `kiro-cli acp` launches name on stderr the folder config they skipped | not in my lane (host flag); noted under Env vars > Spawn |
| 3.11.0#4 [added] | Untrusted runs warn when one of your own MCP servers' command is `npx` or another package runner | not in my lane (host flag); noted under Env vars > Spawn |
| 3.11.0#5 [changed] | `kiro-cli acp` with `--workspace-trust=untrusted` refuses a request that opens a cloud session | not in my lane (host flag); noted under Env vars > Spawn |
| 3.11.0#6 [changed] | Error when `kiro-cli` is replaced mid-session now names the missing binary and says to restart | TUI presentation |
| 3.11.0#7 [changed] | Fast mouse-wheel scrolling in iTerm2 now scrolls the full-screen chat further, like Ghostty | TUI presentation |
| 3.11.0#8 [fixed] | `/paste` reads images on WSL2 and other Linux clipboards that offer only BMP | TUI presentation |
| 3.11.0#9 [fixed] | Leaving a full-screen view such as the workflow monitor no longer flashes the old screen | not in my lane (KAS engine / host) |
| 3.11.0#10 [fixed] | On Windows, `!` commands run by cmd in a network-share folder now run in that folder instead of C:\Windows | TUI presentation |
| 3.11.0#11 [fixed] | Earlier turns no longer disappear from the transcript after 20 short exchanges | TUI presentation |
| 3.11.0#12 [fixed] | Typing in the TUI over ssh inside tmux no longer repaints the whole pane on every key | TUI presentation |
| 3.11.0#13 [fixed] | Exiting no longer hangs on a slow DNS lookup for telemetry, which also stalled `--resume` startup | TUI presentation |
| 3.11.0#14 [fixed] | Closing a panel such as `/usage` with Esc no longer reopens it when its reply arrives | TUI presentation |
| 3.11.0#15 [security] | `kiro-cli acp` runs shell commands in the sandbox that `sandbox.json` turns on | Handshake (`--sandbox-fs-mode`, `sandboxFsMode`); enforcement not in my lane |
| 3.11.1#1 [added] | MCP App views for tools that ship one, opened in your browser with `Alt+O` | Deltas > Routes (`_kiro/mcp/callTool` etc.), Handshake (`mcpApps`) |
| 3.11.1#2 [fixed] | On macOS and Linux, servers left running by finished unsandboxed commands survive session end | not in my lane (KAS engine / host) |
| 3.11.1#3 [fixed] | Many sessions on one machine no longer fail with "database is locked" | not in my lane (KAS engine / host) |
| 3.11.1#4 [fixed] | On Linux, idle and resumed sessions no longer read every process and thread on the host | TUI presentation |
| 3.11.1#5 [fixed] | [V2] A throttled model request is retried with backoff instead of ending the turn | not in my lane (V2) |
| 3.11.1#6 [removed] | Fast mouse wheel spins in iTerm2 no longer scroll the full-screen chat further | TUI presentation |
| 3.11.1#7 [security] | `kiro-cli diagnostic` and `kiro-cli issue` no longer expose API keys or credential-bearing URLs | not in my lane (host CLI) |
| 3.12.0#1 [added] | The welcome screen links to your Kiro Holiday Gift on your account page for a limited time | TUI presentation |
| 3.12.0#2 [added] | Clickable links for URLs in code, `!` shell output and tool output, even where they wrap | TUI presentation |
| 3.12.0#3 [added] | An MCP skill's other files can be read while the skill is loaded | not in my lane (KAS engine / host) |
| 3.12.0#4 [added] | `SessionStart` and `SessionEnd` hooks can pick main or sub-agent sessions with a `session_type` matcher | not in my lane (KAS hooks); TUI reads `hook_update` from 3.11.1, see Fields and kinds |
| 3.12.0#5 [added] | `kiro-cli kmux`, a native multi-plexing workspace for running several chat sessions side by side in split p... | Slash commands (`/kmux`), Handshake (`localSessions`) |
| 3.12.0#6 [added] | Themes 2.0: `/settings` shows Appearance in place of Display, and `/theme` opens it on the Theme row to swi... | TUI presentation (`KIRO_THEME`, rollout `themes_v2`) |
| 3.12.0#7 [changed] | Terminal window and tab titles now show session info by default (`chat.terminalTitle`) | TUI presentation |
| 3.12.0#8 [changed] | Links are clickable in more terminals, including Rex: they are on by default and off only in terminals know... | Env vars |
| 3.12.0#9 [fixed] | The mouse wheel scrolls the `/review` pane under the pointer, including the file list on the left | TUI presentation |
| 3.12.0#10 [fixed] | A `!` shell command now says when the current folder has been deleted | not in my lane (KAS engine / host) |
| 3.12.0#11 [fixed] | Double-clicking a wrapped word in a finished message or `!` shell output copies it whole | TUI presentation |
| 3.12.0#12 [fixed] | Custom agent resources written with `$HOME/` or `${HOME}/` load from your home directory | not in my lane (KAS engine / host) |
| 3.12.0#13 [fixed] | On Windows, sandboxed commands with open writes no longer stall on a grant over the home folder | not in my lane (KAS engine / host) |
| 3.12.0#14 [fixed] | Switching to Plan mode no longer shows a welcome line that promises to write code | TUI presentation |
| 3.12.0#15 [fixed] | V3 chat no longer stops on "Session lock acquisition is already in progress" when the home folder is on NFS | not in my lane (KAS engine / host) |
| 3.12.0#16 [fixed] | Exiting Kiro restores the terminal tab title it had before, in terminals with a title stack | TUI presentation |
| 3.12.0#17 [fixed] | The terminal tab title clears while Kiro is suspended or an external editor runs, and shows the session nam... | TUI presentation |
| 3.12.0#18 [fixed] | On case-folding Linux mounts, writes to case variants of `.kiro` folders get the same approval rules | not in my lane (KAS engine / host) |
| 3.12.0#19 [fixed] | Microsoft Entra ID MCP sign-ins no longer force a consent screen every time | not in my lane (KAS engine / host) |
| 3.12.0#20 [fixed] | MCP sign-in works for servers behind a multi-tenant authority such as Microsoft Entra ID | not in my lane (KAS engine / host) |
| 3.12.0#21 [fixed] | MCP sign-in asks for the `oauthScopes` set in `mcp.json` | not in my lane (KAS engine / host) |
| 3.12.0#22 [fixed] | An MCP server whose refresh token is refused asks you to sign in again | not in my lane (KAS engine / host) |
| 3.12.0#23 [fixed] | Registry MCP servers start at their package's own version, not the server version | not in my lane (KAS engine / host) |
| 3.12.0#24 [fixed] | MCP tool calls honor the server's `requestTimeout` and fail after a long silence instead of hanging | not in my lane (KAS engine / host) |
| 3.12.0#25 [fixed] | An MCP tool whose input schema has a root `anyOf`, `oneOf` or `allOf` no longer fails every turn | not in my lane (KAS engine / host) |
| 3.12.0#26 [fixed] | A second MCP sign-in request joins the one waiting for consent and reopens its page | not in my lane (KAS engine / host) |
| 3.12.0#27 [fixed] | TAB after `/mcp` now shows its `list` sub-command, as it does for `/agent` | Slash commands (`/mcp list`) |
| 3.12.0#28 [fixed] | Forms and links from a Power's MCP server reach you during a tool call instead of being cancelled | not in my lane (KAS engine / host) |
| 3.12.0#29 [fixed] | `/spec` task runs no longer mark a parent task done while a required sub-task is open | not in my lane (KAS engine / host) |
| 3.12.0#30 [security] | On Windows, the notification sound and the background thread-count check now run PowerShell from System32, ... | not in my lane (KAS engine / host) |
| 3.12.0#31 [security] | An `@file:` reference or attached file is no longer sent when its path goes through a symlink inside the wo... | not in my lane (KAS engine / host) |
| 3.12.0#32 [security] | User-level MCP servers no longer start in a workspace you have not trusted | not in my lane (host flag); noted under Env vars > Spawn |

## Method notes

- Scripts (all under `experiments/conductor-spike/`): `static-tui-bisect-3.12.0.py` (new; per-bundle occurrence counts for any literal, with first and last version) and `static-tui-{sets,ctx,consumers,gates,region,stmtdiff,vocab}-3.12.0.py` (unmodified copies of the 3.1.0 lane scripts; their docstrings still say 3.1.0). Bulk output is in `audit-3.12.0/tui/tmp/` (`sets/sets-diff.txt`, `memory-regions-3.12.0.txt`, `memory-ui-3.12.0.txt`, `routes-ctx-3.12.0.txt`, `feed-lines.txt`).
- Every add or remove above was counted in both neighbours (trap 2) and the family sets were diffed over all 18 consecutive pairs (trap 3). The one removal (`_kiro/modelFallback/*`) was traced to its replacement before being called a removal (trap 26).
- Bundle size halves 3.10.2 -> 3.10.3 (16,240,533 B -> 7,115,088 B): two giant lines holding the syntax-grammar and theme tables left the bundle (`scopeName` 300 -> 3, `beginCaptures` 6359 -> 0). Application literals are intact, so bisects across that boundary are valid.
- Limits. (1) Counts are substring counts in minified code; a count that stays equal proves the literal survived, not that its use is unchanged. (2) The rollout-gate function is renamed in every bundle; call-site censuses were taken per bundle by locating the `has(e)` wrapper, and are approximate to +/-1 where a gate name also appears as a plain string. (3) Handshake and settings objects are spread-built; keys were read from the 3.12.0 builder and bisected by literal, so a key assembled from a variable would be missed (trap 30); `autoMoveToBackground` is one such computed key and was found only by reading the builder. (4) First-seen in the TUI is not first-effective: several features (three-choice memory UI in 3.6.0, `/recap` in 3.2.0, sandbox file mode in 3.2.1) sit in the bundle one or more releases before the feed announces them, which is the rollout-gate pattern. (5) The `KIRO_DEFAULT_SETTINGS` paragraph and the 3.9.0 IDE-sync mechanism are readings of nearby code, not traced end to end. (6) The changelog table's "TUI presentation" and "not in my lane" rows were assigned by keyword rules over the feed text and hand-corrected for ten rows; they are a routing aid, not 422 individual traces.
- Not done: the permission-option list on `session/request_permission` was not diffed option by option (only the reply builder's literals were, all equal); host-callback reply shapes (`fs/read_text_file` 3 == 3, `terminal/create` 3 == 3) were checked by count only; `_kiro/permissions/presets/add|remove` parameter shapes are passed through from UI code that was not read.
