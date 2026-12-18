# kiro-cli 3.12.0 audit — kas-workflow lane (STATIC)

Baseline 3.1.0 (KAS `@kiro/agent` 0.66.91) → 3.12.0 (KAS 0.66.176). cyril HEAD f9b31531. Nothing from Kiro was executed; every row is STATIC.

Carves compared (all distinct `acp-server.js` builds): 3.1.0 (.91), 3.2.0 (.95), 3.2.1 (.102; = 3.3.0), 3.4.0 (.111), 3.5.0 (.119), 3.6.0 (.127), 3.6.2 (.127-hotfix.1; 3.6.1 is byte-identical, sha 9cc84572), 3.7.0 (.144), 3.7.1 (.145; = 3.8.0–3.8.2), 3.9.0 (.153), 3.10.0 (.159; = 3.10.1/3.10.2), 3.10.3 (.168; = 3.11.0/3.11.1), 3.12.0 (.176). Occurrence counts below are listed in that order unless a row says otherwise; "×12" means the twelve carves without 3.7.0, which arrived late and was bisected separately against 3.6.2 and 3.7.1.

## Summary

1. **No workflow route was added, removed or renamed.** The `_kiro/workflow/*` literal set is identical in every carve (14 requests + 11 notifications), and all 9 lifecycle event payloads are token-identical. cyril's converter is not broken by anything here.
2. **One response model changed:** `_kiro/workflow/new` returns `warnings?: string[]` since 3.2.0 (recipe advisories). cyril drops it.
3. **One new error:** `SessionHeldElsewhereError` (-32000) on eight mutating workflow requests since 3.2.0, when another program holds a session of the run.
4. **Snapshot/state grew** by seven fields cyril does not model: `sessionTools`, `notOfferedModelId`, `launchChain`, `markedDoneBy`, `stopNodeId`, `stopSiblingNodeIds`, `localSandbox`; `backgroundExecution` was removed at 3.10.3.
5. **Two new things arrive on the parent session** that cyril has no arm for: a kind-less `session_info_update` carrying `_meta.kiro.workflowPlanRejection` (3.2.1), and a persisted `user`/`steer` notice row for a busy parent (3.7.0).
6. **Recipe schema:** step `onModelNotOffered: "inherit"` (3.2.0); `include` accepts relative recipe paths (3.12.0). `docs/kiro-kas-workflow-recipe-schema-2.26.0.json` is stale on both.
7. **Gates and defaults did not move:** `workflows` off, `goal` off, `workflowLaunch` and `creatorEffort` unchanged. Three workflow environment variables exist (`KIRO_WORKFLOW_BEAT_INTERVAL_MS`, `KIRO_WORKFLOW_TRANSIENT_RETRY_DELAYS_SEC`, `KIRO_WORKFLOW_THROTTLE_RETRY_DELAYS_SEC`); all three predate the range and none was added or removed.
8. **Memory:** step sessions inherit the parent session's memory config (`memoryConfig` + `memoryConfigSource`) through the run state. The mechanism and the mode enum (`disabled`/`read_only`/`read_write`) are unchanged across the range; only the lookup's internal source moved at 3.4.0.
9. **ADR-0013 drift:** none in recipe shape (`buildCreatorRunWorkflow` byte-stable, 146 B, all carves). Creator brief wording changed at 3.6.0; cyril holds no production copy of it.
10. Five proposed issues (two P2, three P3), three notes on existing issues. Nothing is a P1.

## Deltas

Columns: item | first version (kiro-cli / KAS) | gate / default | direction | evidence class | cyril | proposed issue.

| # | Item | First version | Gate / default | Direction | Class | cyril | Issue |
|---|------|---------------|----------------|-----------|-------|-------|-------|
| D1 | `_kiro/workflow/new` result gains `warnings?: string[]` (unknown or not-served `modelId`, unsupported effort, undeclared `{{input}}`, unproducible `fileCheck` stop path) | 3.2.0 / 0.66.95 | `workflows` on; present only when non-empty | agent→client (response) | STATIC | DROPPED — `WireStateReply` reads `workflowId` + state only, `crates/cyril-core/src/protocol/convert/kas/workflow.rs:225` | NEW P3: surface recipe advisories on `/workflow run` |
| D2 | `SessionHeldElsewhereError`, code -32000, `data.errorType:"SessionHeldElsewhereError"`, `retryErrorType:"CLIENT_ERROR"`; guard `assertRunSessionsAvailable` on new, invoke, pause, cancel, delete, resume, retry, update | 3.2.0 / 0.66.95 | none (always on) | agent→client (error) | STATIC | HANDLED generically as an error string (`crates/cyril-core/src/protocol/domain_mediator/commands/kas.rs:300`); no typed arm | none — note on cyril-2ibk |
| D3 | Recipe step field `onModelNotOffered: "inherit"`; node state `notOfferedModelId`; bundled `feature-pipeline` and `semantic-review-multi-model` set it | 3.2.0 / 0.66.95 | none | recipe input; snapshot out | STATIC | NOT-SENT (cyril authors no recipes); `notOfferedModelId` DROPPED, `workflow.rs:444` | fold into cyril-inwg (schema refresh) |
| D4 | Run state gains `sessionTools:{awareness,messaging,cloud}`, inherited by step sessions | 3.2.0 / 0.66.95 | from parent's `settings.sessionTools` | snapshot out | STATIC | DROPPED, `workflow.rs:414`; cyril sends no `sessionTools` (`crates/cyril-core/src/protocol/kas/settings.rs:108`) | none (kas-core owns `sessionTools`) |
| D5 | Kind-less `session_info_update` with `_meta.kiro.workflowPlanRejection:{id, optionKind:"reject_once"\|"reject_always", rejectionReason?, workflowPlan, origin:{sessionId}}` on the PARENT session; also persisted as a `session_metadata` row, so it replays on load | 3.2.1 / 0.66.102 | `workflows` on | agent→client | STATIC | DROPPED — `session_info_to_notification` dispatches on `kiro.kind`, `crates/cyril-core/src/protocol/convert/kas.rs:625` | NEW P2: keep a rejected workflow plan visible |
| D6 | Wake bookkeeping centralised (`SessionWakes`); `agentInitiatedReason` enum gains `job-end-wake` | 3.4.0 / 0.66.111 | none | agent→client (`_meta.kiro` on wake turns) | STATIC | wake labels are claimed at turn start (cyril-lki9); new reason value unmodelled | note on cyril-pd4b |
| D7 | Step sessions cannot create sessions: "create_session is not available from a workflow step session" | 3.4.0 / 0.66.111 | none | tool result text | STATIC | n/a (model-facing) | none |
| D8 | Run state gains `launchChain: string[]`; step session meta `workflow:{workflowId, workflowName, nodeId, nodePath, type:"step", iteration?, branchId?}`; a step session no longer orchestrates workflows | 3.5.0 / 0.66.119 | none | snapshot out | STATIC | DROPPED, `workflow.rs:414` | none |
| D9 | Plan approvals are asked again after an agent restart (`ParkedPlanApprovals`); a permission rule can approve a plan (`rule_decided`) | 3.5.0 / 0.66.119 | none | agent→client `session/request_permission` | STATIC | HANDLED (ordinary permission request); a re-ask after `/load` is new behaviour to expect | lead L4 |
| D10 | `github_pr` watch handler: merge-queue support; poll payload gains `mergeQueueBounce:{removalId, reason, removedAt, bouncesOnHead, mergeGroupSha, mergeGroupBaseSha}`; `wf-pr-responder` prompt rewritten | 3.5.0 / 0.66.119 | none | watch payload → step prompt | STATIC | opaque to cyril (payload is prompt text for the step) | none |
| D11 | Prompt text: "Once the steps are approved" replaces "The user sees the steps and approves them" in the creator brief, `run_workflow` and `update_workflow` descriptions | 3.6.0 / 0.66.127 | none | model-facing | STATIC | no production copy in cyril (grep of `crates/` for `workflow_brief`: 0 hits) | none — ADR-0013 note |
| D12 | Server-session role enum `["workflow-step"]` → `["workflow-step","subagent"]`; busy parent defers the wake (`steeringBuffer.deferWake`); `_meta.kiro.shownAfter` | 3.6.0 / 0.66.127 | none | agent→client | STATIC | `shownAfter` unmodelled | folded into D13 issue |
| D13 | Busy-parent notice: a `user` row with `source:"steer"` and `_meta.kiro.{notification, shownAfter?}` is persisted and broadcast to the parent; model-facing format becomes `<notification type="workflow-step" severity=…>` with "No acknowledgment is required." | 3.7.0 / 0.66.144 | `workflows` on | agent→client (`session/update` on parent) | STATIC | UNVERIFIED — how cyril renders a mid-turn `user` chunk with `_meta.kiro.notification` needs a live capture | NEW P2 (after L2): render workflow notices that arrive mid-turn |
| D14 | `_kiro/session/notify` emit sites 2→3 (3.7.0, cloud reply) →4 (3.10.0, created-session task); both new sites send `sender:"peer"` | 3.7.0 / 0.66.144 | `sessionTools` (cyril never enables) | agent→client | STATIC | would be DROPPED with a warning: unknown sender, `crates/cyril-core/src/protocol/convert/kas/notify.rs:73` | NEW P3, gated on cyril enabling `sessionTools` |
| D15 | "Mark step done": node `markedDoneBy`; run state `stopNodeId`, `stopSiblingNodeIds`; new parent-wake sentences ("The user marked step X … as done") | 3.9.0 / 0.66.153 | none; driven through `_kiro/workflow/update` | client→agent (update) and snapshot out | STATIC | NOT-SENT (`update` unsent, `kas.rs:300`); fields DROPPED, `workflow.rs:414` and `:444` | note on cyril-2ibk |
| D16 | Run state gains `localSandbox: boolean` (pinned from the parent; fails closed to `true` when the pin cannot be read on load); `backgroundExecution` REMOVED from run state | 3.10.3 / 0.66.168 | sandbox feature (kas-core) | snapshot out | STATIC | DROPPED, `workflow.rs:414` | none |
| D17 | Recipe `include` accepts a relative recipe file path, looked up in each workspace `.kiro/workflows/`, then the home `.kiro/workflows/`, then cloud recipe folders; new error "no recipe file found for this relative path; looked at …" | 3.12.0 / 0.66.176 | none | recipe input | STATIC | NOT-SENT; schema and skill are stale | fold into cyril-inwg |
| D18 | `agentInitiatedReason` gains `event-wake`; hook matcher `{"session_type":"workflow_step"}` | 3.12.0 / 0.66.176 | none | agent→client; hook config | STATIC | unmodelled reason value; hooks are kas-core | none |
| D19 | Bundled `semantic-review-multi-model`: `claude-opus-5` → `claude-opus-5.5`, artifacts renamed `review-opus.md` / `review-gpt.md` | 3.12.0 / 0.66.176 | none | bundled recipe | STATIC | n/a | none |
| D20 | Config-file key `workflows.creatorEffort` (string) and `codeReview.launch` in the settings zod | 3.10.0 / 0.66.159 only as inline zod; `creatorEffort` setting itself predates the range | default unset | client→agent settings | STATIC | NOT-SENT, `settings.rs:108` | none (covered by cyril-asrc scope) |

Counted evidence (occurrences per carve, order as in the header, 3.7.0 omitted):

- `_kiro/workflow/[A-Za-z_]+` distinct literals: 25 in all twelve; `kind:"…",payload:` emit sites: 41 in all twelve (and 41 in 3.7.0).
- D1 `&&{warnings:` 0,1,1,1,1,1,1,1,1,1,1,1 — context: `...L.length>0&&{warnings:L}` in the `new` handler; `onAdvisory` 0 then 6.
- D2 `assertRunSessionsAvailable` 0 then 19; `heldElsewherePhrase` 0 then 1 — "A session of this workflow is ${holder}, which owns its execution. Close the session there to drive this workflow from here."; holder text is "loaded in another program, <name> (pid N)".
- D3 `onModelNotOffered` 0 then 10; `notOfferedModelId` 0 then 11.
- D5 `workflowPlanRejection` 0,0,1 then 1.
- D7 the quoted sentence 0,0,0,1 then 1. D6 `job-end-wake` 0,0,0,5,5,6,6,6,6,6,6,6.
- D8 `launchChain` 0,0,0,0,34 then 34; `launchChainAbove` added at 3.5.0 (154 B, stable after).
- D10 `mergeQueueBounce` 0,0,0,0,10 then 10.
- D12 `"workflow-step","subagent"` 0,0,0,0,0,1 then 1.
- D13 `showBusyParentNotice` 3.6.2=0, 3.7.0=2, 3.7.1=2; "No acknowledgment is required" 0, 3, 3. No workflow string differs between 3.7.0 and 3.7.1.
- D14 `_kiro/session/notify` 3.6.2=2, 3.7.0=3, 3.7.1=3, 3.10.0=4.
- D15 `markedDoneBy` 0 through 3.7.1, 5 from 3.9.0; `noteMarkedDoneStep` 0 then 3; `stopNodeId` 0 then 11.
- D16 `localSandbox` 0 through 3.10.0, 27 from 3.10.3; `getSessionBackgroundExecution` 3 through 3.10.0, 0 from 3.10.3. `localSandboxField` is `{localSandbox: t==="on"}`.
- D17 `relativeIncludeNotFoundError` 0 through 3.10.3, 1 at 3.12.0; `parseIncludePath` now says "use a recipe file path (absolute or relative), 'bundled://<name>', or 'generated://<id>'"; bare recipe names are still rejected.
- D18 `event-wake` 0 through 3.10.3, 4 at 3.12.0; `"workflow_step"` 0,0,0,1,…,1,4.

### Verified unchanged (so absence is a finding, not an omission)

| Item | Result |
|------|--------|
| Request params read by new / invoke / load / inspect / list / listRecipes / resume / retry / cancel / delete / resumeAll / update | No key added or removed. Helpers `validateNewParams`, `runLabelFromParams`, `launchDefaultsFromParams`, `attributionFromParams`, `extendRepeatFromParams` (592 B) byte-stable in all carves. `pause` gained attribution + the D2 guard at 3.2.0. |
| `run_complete` payload (`runCompleteAttributionFields` 138 B, `runCompleteCreditFields` 72 B), `node_complete` (`emitNodeComplete` 403 B), run progress (`runProgressOf` 643 B) | byte-stable; cyril-bgvj's scope is unchanged |
| `recipes_changed` | 2 occurrences in all carves; payload `{sessionId, workspacePaths, recipes}` unchanged |
| `resume` + `extendRepeat`, repeat-cap note (`repeatCapNote` 526 B) | byte-stable; the 3.2.0 changelog line has no engine delta |
| Auto-wake admission (`admitWake`), `continueAwaitingParentOnPause` | byte-stable; the wake envelope moved into `SessionWakes` at 3.4.0 (D6) |
| Approval round cap | "approval rounds" 2 in all carves; `consentRound` schema present throughout. No change to the cyril-w55l mechanism visible statically |
| Watch handlers | 3 handlers, `defaultPollIntervalSec` 6 in all carves; only `github_pr` changed (D10) |
| `run_workflow` zod (`workflowPath`, `workflowPrompt`, `inputs`, `runLabel`, `modelId`, `effortLevel`), `save_workflow_definition`, inspect tool | key sets unchanged; description text changed once (D11) |
| Bundled recipes | autoresearch, goal, investigate, publish-pr, ralph byte-identical in all carves; feature-pipeline changed only at 3.2.0 (D3); semantic-review-multi-model at 3.2.0 and 3.12.0 |
| Gates | `workflows:X("workflows","off",{hidden:!1})` 1 in all carves; `goal:X("goal","off")` 1 in all; `workflowLaunch` 26 in all; `workflowsCreatorEffort` 14 in all |
| `/goal` | `parseGoalCommand` and the `settings.goal` gate identical 3.2.1 vs 3.4.0. 3.6.0 only threads an abort signal into `launchGoal` |
| Environment | `KIRO_*` names containing WORKFLOW, GOAL or RECIPE: exactly three, each 1 occurrence in all thirteen carves — `KIRO_WORKFLOW_BEAT_INTERVAL_MS` (run-ownership heartbeat override, logs `acp.workflow_beat_interval.override`), `KIRO_WORKFLOW_TRANSIENT_RETRY_DELAYS_SEC` and `KIRO_WORKFLOW_THROTTLE_RETRY_DELAYS_SEC` (step retry delay lists). Read from `process.env` at server start. None new; cyril sets none |

### Memory touchpoints (user priority)

- `_kiro/workflow/new` calls `host.getSessionMemoryConfig(parentSessionId)` and stores `memoryConfig` plus `memoryConfigSource` (`enum ["legacy","explicit"]`) on the run state. `getSessionMemoryConfig` occurs 3 times in every carve.
- Every step session is created with `settings: stepSessionSettings(memoryConfig, …)`, which emits `{workflows:{enabled:true}, memory: snapshotMemoryConfig(cfg), …}`, and with `memoryConfigSource ?? "legacy"`. A step therefore runs with the memory mode the parent had when the run was created, not the mode at step start.
- The run-state memory schema is `{mode: "disabled"|"read_only"|"read_write", reflection: boolean}`, defaulting to `{mode:"disabled", reflection:false}` when absent or unparsable. Identical in all carves.
- Only change in range: `resolveSessionMemoryConfig` (298 → 306 B at 3.4.0) reads `session.memory.choice.{config, source}` instead of `session.memoryConfig` / `session.memoryConfigSource`. Same output shape. The owning refactor is in the kas-core lane.
- `stepSessionSettings` argument history: 3.1.0 `(backgroundExecution, memoryConfig)`; 3.2.0 adds `sessionTools`; 3.6.0 adds the owner session (for `vibeToDefaultV2Routing`); 3.10.3 drops `backgroundExecution`.
- cyril: `memoryConfig` on the snapshot is DROPPED (`workflow.rs:414`); already tracked by cyril-4u4a. No new issue.

### ADR-0013 drift check

| Checked | Result |
|---------|--------|
| Recipe shape: step `create-workflow`, agent `wf-workflow-creator`, input `workflow_brief` | Unchanged. `buildCreatorRunWorkflow` is 146 B in every carve: `{name, inputs:{workflow_brief:"prompt"}, steps:[{type:"step", id, agent, prompt:"{{workflow_brief}}", effortLevel?}]}` |
| Creator brief wrapper (`renderCreatorBrief`) | 695 B → 677 B at 3.6.0 (D11 wording only) |
| cyril's `/workflow new` copy | No production copy exists at HEAD: `crates/cyril-core/src/types/workflow_command.rs:39` maps `New` to `_kiro/workflow/new` with a recipe path (`kas.rs:349`). cyril-0asq (inline creator) is still open, so there is nothing to drift yet; when it lands it must take the 3.6.0 wording |
| `wf-workflow-creator` agent prompt | include paragraph updated at 3.12.0 (D17) |

## Unreleased / dark candidates

| Candidate | Gate | Default | Evidence |
|-----------|------|---------|----------|
| Workflows as a whole | `settings.workflows.enabled` | off, not hidden | `workflows:X("workflows","off",{hidden:!1})`, 1 in all carves. Still opt-in at 3.12.0 |
| `/goal` engine path | `settings.goal.enabled` | off | `goal:X("goal","off")`, 1 in all carves. The 3.4.0 line is a TUI change in what it sends |
| `bundled://publish-pr` suggested by a new built-in skill profile `conductor` | skill profile selection (kas-core / tui lanes) | unknown from this lane | `bundled://publish-pr` 0 through 3.10.3, 1 at 3.12.0, inside a prompt: "You may suggest the `bundled://publish-pr` workflow for a branch" |
| `_kiro/session/notify` from peers (D14) | `sessionTools.{messaging,cloud,local}` | sent by the Kiro TUI in `session/new`; cyril sends none | emit sites 2 → 3 → 4 |
| `workflowNotifications` | — | — | 0 in all carves; no such gate exists |

## Leads for the live lane

| # | Probe | Handshake | Expected signal |
|---|-------|-----------|-----------------|
| L1 | `_kiro/workflow/new` with `{workflowPath, inputs:{}, parentSessionId, workspacePaths}` on a recipe whose step pins a `modelId` the backend does not serve and has no `onModelNotOffered` | `session/new` `_meta.kiro.settings.workflows.enabled:true` | result carries `warnings:[…]`; with `onModelNotOffered:"inherit"` the run starts and the node snapshot carries `notOfferedModelId` |
| L2 | Start a run from a prompt turn, keep the parent busy (long tool call) while a step raises `warning` | same | a `user_message_chunk` on the parent with `_meta.kiro.notification` (+ `shownAfter`) mid-turn; confirm what cyril prints |
| L3 | `run_workflow` with `workflowPrompt`, answer the plan permission with reject | same | parent `session_info_update` with `_meta.kiro.workflowPlanRejection` and no `kind`; then `session/load` the parent and confirm it replays |
| L4 | Leave a plan approval pending, kill and respawn KAS, `session/load` the parent | same | the plan `session/request_permission` is asked again |
| L5 | Two KAS processes; load the same run in both, then `_kiro/workflow/cancel {workflowId}` from the second | same | error -32000, `data.errorType:"SessionHeldElsewhereError"` |
| L6 | `_kiro/workflow/update` marking a running step done (exact params not recovered statically — read the handler in `tmp/handlers/3.12.0/update.js` first) | same | `finalState.stopNodeId` and node `markedDoneBy`; parent wake text "The user marked step … as done" |
| L7 | Recipe with `include: "other.workflow.yaml"` beside it in `.kiro/workflows/` | same | expands at 3.12.0; at 3.10.3 the same recipe fails validation |
| L8 | `_kiro/workflow/inspect` on any run under a sandbox-pinned parent | plus the sandbox setting from kas-core | snapshot `localSandbox:true` |

## Changelog reconciliation

869 feed lines across 21 feed files (lines repeat across adjacent releases). Workflow-related lines are listed once, at first appearance; every other line is not in my lane.

| Feed | Line | Location |
|------|------|----------|
| 3.2.0 | Choose to run one more iteration or finish a workflow loop that ran out of iterations | No engine delta (`extendRepeat` path byte-stable) → TUI lane |
| 3.2.0 | Autonomous mode tells you that workflows don't run there instead of passing the request on | Engine prompt text "Kiro workflows don't run in Autonomous mode" 0 → 4 at 3.2.0; model-facing only |
| 3.2.0 | Bundled workflow steps fall back to another model when their pinned model is not offered | D3 |
| 3.2.0 | Workflow step rows show the credits each step used | Engine fields predate the range (3.1.0, cyril-bgvj) → TUI lane |
| 3.2.0 | A prompt sent just as a workflow run finishes is no longer dropped | Not isolated statically; wake rework lands at 3.4.0 (D6). UNVERIFIED |
| 3.2.0 | Workflow runs land their changes on your checked-out branch, not a leftover worktree branch | Not isolated in the engine: `feature-pipeline` changed at 3.2.0 only by D3, and no matching string exists in any carve. The session-context `worktreePath` field (0 → 9 at 3.2.0) is adjacent and belongs to kas-core. UNVERIFIED |
| 3.2.0 | Notifications queue into one row, most urgent first, with a `+N waiting` count | TUI lane |
| 3.2.1 | A rejected workflow plan stays visible in the main chat | D5 |
| 3.2.1 | Disabled workflow commands say how to re-enable them | TUI lane (no engine string) |
| 3.3.0 | A stalled workflow session reloads after an agent restart without resending your message | TUI lane (3.3.0 KAS = 3.2.1 KAS) |
| 3.3.0 | A completed `/goal` no longer dismisses a replacement goal's status | TUI lane |
| 3.4.0 | `/goal` works without turning on Workflows | No engine delta → TUI lane |
| 3.5.0 | The bundled `publish-pr` workflow now recovers a PR the merge queue removed without merging | D10 (recipe file itself unchanged; the watch handler and `wf-pr-responder` changed) |
| 3.6.0 | Clicking a row in the workflow monitor's scrolled output expands the row under the pointer | TUI lane |
| 3.7.0 | Leaving a session stops work left running in it: workflows pause and compactions end | Engine hook `endWorkOutsideTurns` exists from 3.5.0; the 3.7.0 trigger was not isolated here → kas-core / TUI. UNVERIFIED |
| 3.7.0 | `/goal clear` cancels the active goal instead of starting a new goal named "clear" | TUI lane (`parseGoalCommand` unchanged) |
| 3.7.0 | A workflow that ends during a turn keeps its finished or failed notice after you reopen the session | D13 (persisted notice row) |
| 3.9.0 | Sandboxed commands can no longer write the `.kiro` agents, hooks, workflows and powers folders | kas-core lane (sandbox) |
| 3.10.2 | The Workflows row in `/settings` says a change takes effect after a restart | TUI lane |
| 3.11.0 | Leaving a full-screen view such as the workflow monitor no longer flashes the old screen | TUI lane |
| — | No feed line announces D1, D2, D4, D8, D9, D15, D16, D17 | Unannounced; found by diff |

## Proposed issues

Checked against `.rivets/issues.jsonl` (468 rows) before proposing.

| Proposal | Priority | Entry point in cyril | Existing issue |
|----------|----------|----------------------|----------------|
| Keep a rejected workflow plan visible: model the kind-less `workflowPlanRejection` update (D5) | P2 | `crates/cyril-core/src/protocol/convert/kas.rs:625` | none |
| Render workflow notices that reach a busy parent as `user`/`steer` rows (D13); live capture first (L2) | P2 | `convert/mod.rs` user-chunk path | none |
| Show `_kiro/workflow/new` `warnings` on `/workflow run` (D1) | P3 | `workflow.rs:225` | none |
| Accept `sender:"peer"` on `_kiro/session/notify` (D14) once cyril enables `sessionTools` | P3 | `convert/kas/notify.rs:73` | none |
| Recipe schema + authoring skill: `onModelNotOffered`, relative `include` (D3, D17) | P3 | `docs/kiro-kas-workflow-recipe-schema-2.26.0.json` | add to cyril-inwg |
| Snapshot fields `sessionTools`, `launchChain`, `stopNodeId`, `stopSiblingNodeIds`, `localSandbox`, node `markedDoneBy`, `notOfferedModelId` (D4, D8, D15, D16) | — | `workflow.rs:414`, `:444` | add to cyril-4u4a |
| `SessionHeldElsewhereError` and mark-step-done on `update` (D2, D15) | — | `kas.rs:300` | note on cyril-2ibk |

## Method notes

- Tools: `experiments/conductor-spike/static-kas-workflow-{sets,ctx,agents,recipes,region-diff,handlers,labels,strings,state,events,fn,stmts,tools}-3.12.0.py`, all run with `python3 -I`. Regenerable output is under `kas-workflow/tmp/` (git-ignored).
- Every add/remove was counted in all carves with `static-kas-workflow-ctx-3.12.0.py REGEX -n 0`; function-level claims come from `static-kas-workflow-fn-3.12.0.py`, which resolves a body by its keepNames label and bisects byte size per version.
- Minified identifiers collide across bundled libraries. The function resolver takes the nearest definition before the label; an earlier global lookup hit a same-named function in an embedded library.
- The handler extractor is bounded on `},"<method>")`. It cannot bound `listWatchHandlers` in any carve or `pause` in 3.1.0 (an expression arrow there). "pause added at 3.2.0" would be an artifact; the handler existed and its body changed.
- The approval-round cap is templated, so the literal "exceeded 20 approval rounds" counts 0; "approval rounds" counts 2 everywhere.
- Carves 3.6.1 and 3.7.0 arrived after the main pass. 3.6.1 is byte-identical to 3.6.2. 3.7.0 (0.66.144) was bisected for the 3.7.x rows only; every workflow delta first attributed to 3.7.1 is already in 3.7.0, and 3.7.0 → 3.7.1 has no workflow string change.
- Not read to the bottom: the credit split (`SessionCredits`, 3.5.0, telemetry histogram only as far as read), `deleteSessionOwnedByWorkflow` (3.7.0), the exact `update` params for mark-done (L6), and the engine trigger for the 3.7.0 "leaving a session pauses workflows" line.
- Nothing was executed from Kiro, no background job is running, nothing was committed, and rivets was only read.
