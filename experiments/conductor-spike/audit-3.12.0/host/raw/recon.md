| feed line | type | text (<=110 chars) | location |
|---|---|---|---|
| 3.2.0#1 | added | Choose to run one more iteration or finish a workflow loop that ran out of iterations | not in my lane (TUI/KAS) |
| 3.2.0#2 | added | `Ctrl+]` or `/diagram` opens a Mermaid diagram too wide for the terminal in a full-screen viewer | not in my lane (TUI/KAS) |
| 3.2.0#3 | added | Sign-in to MCP servers that accept only client metadata documents, such as Tableau's hosted MCP | not in my lane (TUI/KAS) |
| 3.2.0#4 | changed | Autonomous mode tells you that workflows don't run there instead of passing the request on | not in my lane (TUI/KAS) |
| 3.2.0#5 | changed | File search no longer lists files reachable only through a symlink into an ignored folder | not in my lane (TUI/KAS) |
| 3.2.0#6 | fixed | `--agent-engine` help and engine settings descriptions now name v3 as the default instead of v2 | LOCATED: Deltas/Subcommands (`acp --agent-engine` help rewrite, raw/help-chain.log) |
| 3.2.0#7 | fixed | After you stop a turn with a custom agent, the agent no longer carries on the stopped task | not in my lane (TUI/KAS) |
| 3.2.0#8 | fixed | Bundled workflow steps fall back to another model when their pinned model is not offered | not in my lane (TUI/KAS) |
| 3.2.0#9 | fixed | `Ctrl+Y` and `/copy` on Windows fall back to `clip.exe` when PowerShell fails or times out | host packaging/updater (Windows or updater) - not verified (Linux static lane) |
| 3.2.0#10 | fixed | Drag-selection copy on Windows and Linux tries the next clipboard tool when one fails | host packaging/updater (Windows or updater) - not verified (Linux static lane) |
| 3.2.0#11 | fixed | Expanded `/context` scrolls with the arrow keys in fullscreen when its file list outgrows the screen | not in my lane (TUI/KAS) |
| 3.2.0#12 | fixed | File search no longer slows down in workspaces with a broken symlink or a symlink loop | not in my lane (TUI/KAS) |
| 3.2.0#13 | fixed | `kiro-cli acp` now warns when it ignores an unrecognized `acp.agentEngine` setting | LOCATED: Deltas/front door (acp_engine.rs "ignoring unrecognized acp.agentEngine setting" 0->1 at 3.2.0) |
| 3.2.0#14 | fixed | Large tool outputs stay readable to the agent after `/rewind` or `/tangent` | not in my lane (TUI/KAS) |
| 3.2.0#15 | fixed | Running all spec tasks no longer marks a task done when its sub-agent hit the turn limit | not in my lane (TUI/KAS) |
| 3.2.0#16 | fixed | [V2] Subagents no longer keep calling the summary tool after delivering their result | V2 engine - skipped (v3-only priority) |
| 3.2.0#17 | security | Spec review screen no longer prints escape sequences from spec files | not in my lane (TUI/KAS) |
| 3.2.0#18 | security | [V2] Shell commands prefixed with `XDG_CONFIG_HOME` or `HOME` now ask for approval | V2 engine - skipped (v3-only priority) |
| 3.2.1#1 | added | Output details in `/settings` with collapsed, lean, default, and full presets and subagent sections | not in my lane (TUI/KAS) |
| 3.2.1#2 | changed | File-write approvals show the complete diff instead of a capped preview | not in my lane (TUI/KAS) |
| 3.2.1#3 | changed | Finished searches in scrollback keep their result count but no longer list the first file names | not in my lane (TUI/KAS) |
| 3.2.1#4 | changed | `read` tool calls show the file lines they returned under the call | not in my lane (TUI/KAS) |
| 3.2.1#5 | changed | Shell, search, and generic tool output now hangs off the tool call's corner | not in my lane (TUI/KAS) |
| 3.2.1#6 | changed | Show thinking moved from `/settings` Display to Output details | not in my lane (TUI/KAS) |
| 3.2.1#7 | changed | Two or more consecutive finished tool calls fold into one summary row, expandable with Ctrl+O | not in my lane (TUI/KAS) |
| 3.2.1#8 | changed | Workspace trust and trust-all startup screens show the same full-size ghost as the chat home | not in my lane (TUI/KAS) |
| 3.2.1#9 | fixed | `/model fallback` settings work with the current agent | not in my lane (TUI/KAS) |
| 3.2.1#10 | fixed | `/tools` lists only the tools your MCP servers provide | not in my lane (TUI/KAS) |
| 3.2.1#11 | fixed | A logged-out `kiro-cli chat` with no terminal prints the login hint instead of starting a sign-in | not in my lane (TUI/KAS) |
| 3.2.1#12 | fixed | A rejected workflow plan stays visible in the main chat | not in my lane (TUI/KAS) |
| 3.2.1#13 | fixed | Agent no longer pauses for seconds when a permissions file changes in a long-running session | not in my lane (TUI/KAS) |
| 3.2.1#14 | fixed | Asking for a spec task by its number now finds the right task | not in my lane (TUI/KAS) |
| 3.2.1#15 | fixed | Config files on Windows network drives keep live-reloading | host packaging/updater (Windows or updater) - not verified (Linux static lane) |
| 3.2.1#16 | fixed | Disabled workflow commands say how to re-enable them | not in my lane (TUI/KAS) |
| 3.2.1#17 | fixed | File search keeps its results when ripgrep reports a partial error | not in my lane (TUI/KAS) |
| 3.2.1#18 | fixed | First launch of a new version no longer leaves a stray "Preparing V3..." line above the welcome | not in my lane (TUI/KAS) |
| 3.2.1#19 | fixed | `kiro-cli login` at a terminal on a Linux host with no graphical session uses the device flow | host auth/login path - not ACP-visible; not individually verified |
| 3.2.1#20 | fixed | Login with `--license pro`, `--identity-provider` and `--region` no longer fails with "No region was given" | not in my lane (TUI/KAS) |
| 3.2.1#21 | fixed | Permission approval cards keep their full details when a session is reloaded | not in my lane (TUI/KAS) |
| 3.2.1#22 | fixed | Skills loaded in a session stay available after the conversation is summarized | not in my lane (TUI/KAS) |
| 3.3.0#1 | added | `/copy last N` copies the latest N messages, prompts and replies alike, labeled You and Kiro | not in my lane (TUI/KAS) |
| 3.3.0#2 | added | `/copy N` copies the Nth-latest response, so `/copy 2` copies the one before the latest | not in my lane (TUI/KAS) |
| 3.3.0#3 | added | Configurable context usage threshold for automatic compaction in `/settings` → Compaction | LOCATED: Deltas/Settings (`compaction.autoCompactionThreshold` +3.3.0); relay marshal only from 3.8.1 |
| 3.3.0#4 | added | Tasks delegated with `invoke_sub_agent` are readable inline and in the agent monitor | not in my lane (TUI/KAS) |
| 3.3.0#5 | changed | `/model` sort and edit controls now open with Up from the top of the list, leaving Tab for model settings | not in my lane (TUI/KAS) |
| 3.3.0#6 | changed | A stalled workflow session reloads after an agent restart without resending your message | not in my lane (TUI/KAS) |
| 3.3.0#7 | fixed | `--no-interactive` runs apply the effort `chat.modelDefaults` saves for the model they select | host headless path (`launch.rs`) - not on the `kiro-cli acp` path; not individually verified |
| 3.3.0#8 | fixed | `--resume` opens the last conversation instead of a newer empty local session | not in my lane (TUI/KAS) |
| 3.3.0#9 | fixed | `--trust-tools` in a `--no-interactive` session accepts V2 tool names, `@server` and `*` patterns | host headless path (`launch.rs`) - not on the `kiro-cli acp` path; not individually verified |
| 3.3.0#10 | fixed | `/memories` no longer shows a previous record's read error after you select another record | not in my lane (TUI/KAS) |
| 3.3.0#11 | fixed | `/model` fallback and edit-models pages label their search line, keeping the cursor off the screen edge | not in my lane (TUI/KAS) |
| 3.3.0#12 | fixed | A completed `/goal` no longer dismisses a replacement goal's status | not in my lane (TUI/KAS) |
| 3.3.0#13 | fixed | Cancelling a voice recording no longer discards another recording's transcript | not in my lane (TUI/KAS) |
| 3.3.0#14 | fixed | Drag-copy with mouse capture no longer reports "Copied" when the selection did not reach the system clipboard | not in my lane (TUI/KAS) |
| 3.3.0#15 | fixed | Session switches keep the latest conversation connected with its own tool and context panels | not in my lane (TUI/KAS) |
| 3.3.0#16 | fixed | The `Grep` tool row shows a cut-off search result as truncated instead of as an extra file | not in my lane (TUI/KAS) |
| 3.3.0#17 | removed | The `/sessions` and `/copy` hints no longer appear under the prompt | not in my lane (TUI/KAS) |
| 3.3.0#18 | security | Upgrading an agent no longer widens its `allowedCommands` or `web_fetch.trusted` allowlist | host (`chat _ upgrade-agent`); not ACP-visible; not verified |
| 3.4.0#1 | added | Agent hooks can rewrite a tool call's inputs before it runs | not in my lane (TUI/KAS) |
| 3.4.0#2 | added | Agent hooks can answer a tool call's permission prompt | not in my lane (TUI/KAS) |
| 3.4.0#3 | changed | `/memories` config offers four memory choices, from use and create automatically to off | LOCATED: Memory (rollout `memory_cloud_sync` description, four choices 3.5.0 text) - UI itself is TUI lane |
| 3.4.0#4 | changed | `--cloud --resume` continues your newest cloud session in `--no-interactive` runs too | host headless path (`launch.rs`) - not on the `kiro-cli acp` path; not individually verified |
| 3.4.0#5 | changed | `--no-interactive --cloud` runs say the servers in your local `mcp.json` are not used | host headless path (`launch.rs`) - not on the `kiro-cli acp` path; not individually verified |
| 3.4.0#6 | changed | Cloud `/knowledge` add and update say the indexed path is inside the cloud sandbox | not in my lane (TUI/KAS) |
| 3.4.0#7 | changed | Cloud sessions hide the commands, subcommands and tips for features they cannot run | not in my lane (TUI/KAS) |
| 3.4.0#8 | changed | Ctrl+C twice in a cloud session asks whether the agent keeps working, as `/quit` does | not in my lane (TUI/KAS) |
| 3.4.0#9 | changed | `/effort` no longer shows a deprecation notice when invoked | not in my lane (TUI/KAS) |
| 3.4.0#10 | fixed | New `--no-interactive` sessions now fail when the prompt does not fit the model's context window | host headless path (`launch.rs`) - not on the `kiro-cli acp` path; not individually verified |
| 3.4.0#11 | fixed | Startup no longer replaces a `cli.json` that another tool created while Kiro CLI was starting | host CLI plumbing - not ACP-visible; not individually verified |
| 3.4.0#12 | fixed | `/help` no longer suggests `/guide` when the current engine does not offer it | not in my lane (TUI/KAS) |
| 3.4.0#13 | fixed | Headless runs no longer end early when you merge their errors into stdout with `2>&1` | host headless path (`launch.rs`) - not on the `kiro-cli acp` path; not individually verified |
| 3.4.0#14 | fixed | "Compacting conversation..." no longer stays on screen after a turn ends without a compaction result | not in my lane (TUI/KAS) |
| 3.4.0#15 | fixed | Agent recovers when a request exceeds the model context window instead of failing the turn | not in my lane (TUI/KAS) |
| 3.4.0#16 | fixed | Context usage indicator refreshes after `/compact` | not in my lane (TUI/KAS) |
| 3.4.0#17 | fixed | `file_search` stops after 30 seconds and returns partial results instead of hanging on large trees | not in my lane (TUI/KAS) |
| 3.4.0#18 | fixed | MCP servers with `oauth` settings in an agent config keep them and can sign in | MCP OAuth (host `mcp` subcommands + KAS) - not individually verified |
| 3.4.0#19 | fixed | Search tools honor nested `.gitignore` rules | not in my lane (TUI/KAS) |
| 3.4.0#20 | fixed | Search tools refuse to scan your home folder | not in my lane (TUI/KAS) |
| 3.4.0#21 | fixed | Going back from a `/tangent` repaints the whole conversation, with its answers instead of `Cancelled` | not in my lane (TUI/KAS) |
| 3.4.0#22 | fixed | In fullscreen, `/rewind` no longer shows a stale turn above the forked conversation | not in my lane (TUI/KAS) |
| 3.4.0#23 | fixed | `/goal` works without turning on Workflows | not in my lane (TUI/KAS) |
| 3.4.0#24 | fixed | `--list-sessions` lists your cloud sessions in their own group, after this directory's sessions | not in my lane (TUI/KAS) |
| 3.4.0#25 | fixed | `--resume` with no session to resume now says so in the TUI | not in my lane (TUI/KAS) |
| 3.4.0#26 | fixed | A cloud session with no repository attaches the `./` and `../` files a prompt names | not in my lane (TUI/KAS) |
| 3.4.0#27 | fixed | An unknown `--resume-id` now stops with an error instead of opening an empty session | not in my lane (TUI/KAS) |
| 3.4.0#28 | fixed | Typing a command this session hides, such as `/sandbox`, now says why it will not run | not in my lane (TUI/KAS) |
| 3.4.0#29 | fixed | MCP servers honor nested OAuth scopes when top-level scopes are not configured | MCP OAuth (host `mcp` subcommands + KAS) - not individually verified |
| 3.4.0#30 | fixed | MCP servers honor the `timeoutMs` connection timeout | not in my lane (TUI/KAS) |
| 3.4.0#31 | fixed | Sandboxed commands and MCP servers on macOS can use POSIX semaphores | not in my lane (TUI/KAS) |
| 3.4.0#32 | fixed | `/memories` config shows the memory default a `KIRO_DEFAULT_SETTINGS` file sets, not the built-in one | TUI lane (KIRO_DEFAULT_SETTINGS literal count in host unchanged: 8->9 at 3.2.0, ->7 at 3.6.0) |
| 3.4.0#33 | fixed | Agent monitor output stays at the latest content when its pane shrinks | not in my lane (TUI/KAS) |
| 3.4.0#34 | fixed | In fullscreen, the scroll-to-bottom pill keeps an accurate new-message count in long conversations | not in my lane (TUI/KAS) |
| 3.4.0#35 | security | `@` file suggestions are dropped when a folder is swapped for a symlink during the search | not in my lane (TUI/KAS) |
| 3.4.0#36 | security | A failed file read no longer retries without approval as a path in your home folder | not in my lane (TUI/KAS) |
| 3.5.0#1 | added | Headless run errors name the backend error type, as `errorType`/`retryErrorType` in `stream-json` | host headless path (`launch.rs`) - not on the `kiro-cli acp` path; not individually verified |
| 3.5.0#2 | added | `auth.portalUrl` setting chooses the sign-in portal for `kiro-cli login` | LOCATED: Deltas/Settings + Env (`auth.portalUrl` +3.5.0) |
| 3.5.0#3 | added | Administrators can set the sign-in portal with the `AuthPortalUrl` policy or managed-settings.json | LOCATED: Deltas/Settings (`AuthPortalUrl` 0->3, managed-settings.json 1->2 at 3.5.0) |
| 3.5.0#4 | added | `--oauth-client-id` on `kiro-cli mcp add` for servers whose owner issued Kiro a client ID | LOCATED: Deltas/Subcommands (`mcp add --oauth-client-id`) |
| 3.5.0#5 | added | Organization sign-in for MCP servers, set up with `kiro-cli mcp idp setup` and used from `/mcp` | LOCATED: Deltas/Subcommands (`mcp idp {setup,show,remove}`) |
| 3.5.0#6 | added | `kiro-cli.exe` file properties on Windows now show description, company, product name and version | host packaging/updater (Windows or updater) - not verified (Linux static lane) |
| 3.5.0#7 | added | MCP servers from your organization registry that run as Docker images now connect | not in my lane (TUI/KAS) |
| 3.5.0#8 | added | Cloud sessions connected to your organization's VPC name it under the input and in `/session-id` | not in my lane (TUI/KAS) |
| 3.5.0#9 | added | `--no-interactive --cloud` runs name the session's VPC connection on stderr or in `stream-json` | host headless path (`launch.rs`) - not on the `kiro-cli acp` path; not individually verified |
| 3.5.0#10 | changed | Sign-in ignores `auth.portalUrl` and `KIRO_AUTH_PORTAL_URL` when `managed-settings.json` is unreadable | LOCATED: Deltas/Env (precedence string "default (managed-settings.json rejected)") |
| 3.5.0#11 | changed | Model availability errors now say how to set a fallback model for that model | not in my lane (TUI/KAS) |
| 3.5.0#12 | changed | The bundled `publish-pr` workflow now recovers a PR the merge queue removed without merging | not in my lane (TUI/KAS) |
| 3.5.0#13 | fixed | [V2] Agent no longer hangs when many `preToolUse` hooks run across a batch of parallel tool calls | V2 engine - skipped (v3-only priority) |
| 3.5.0#14 | fixed | `--mode` now applies to `--no-interactive` runs with no agent; an unoffered mode stops the run | host headless path (`launch.rs`) - not on the `kiro-cli acp` path; not individually verified |
| 3.5.0#15 | fixed | A `--no-interactive --cloud` run refused before its first prompt deletes the sandbox it created | host headless path (`launch.rs`) - not on the `kiro-cli acp` path; not individually verified |
| 3.5.0#16 | fixed | A headless `--cloud` prompt that names a local file by path now sends the file to the sandbox | host headless path (`launch.rs`) - not on the `kiro-cli acp` path; not individually verified |
| 3.5.0#17 | fixed | A cloud session refuses an agent or mode it cannot run as unavailable there, with no upgrade hint | not in my lane (TUI/KAS) |
| 3.5.0#18 | fixed | `/sessions rename` now renames a cloud session instead of refusing it as an unknown subcommand | not in my lane (TUI/KAS) |
| 3.5.0#19 | fixed | Logging no longer fails on shared Linux hosts where another user owns `/tmp/kiro-log` | not in my lane (TUI/KAS) |
| 3.5.0#20 | fixed | `kiro-cli acp` sessions now start with your `chat.defaultAgent` and `chat.defaultModel` | LOCATED: Deltas/front door F1 (kas_acp_relay/session_defaults.rs, +3.5.0) |
| 3.5.0#21 | fixed | Resuming a V2 or Classic conversation by its id keeps turns added in V3 unless it changed outside V3 | not in my lane (TUI/KAS) |
| 3.5.0#22 | fixed | An edited stdio MCP server that holds a port or lock file now restarts instead of failing to spawn | not in my lane (TUI/KAS) |
| 3.5.0#23 | fixed | `/spec`: asking to mark a task done updates the task instead of getting a prose reply | not in my lane (TUI/KAS) |
| 3.5.0#24 | fixed | An invalid file attachment no longer makes every later prompt in the session fail | not in my lane (TUI/KAS) |
| 3.5.0#25 | fixed | Re-attaching a corrected file under the same name now sends the new upload, not the old one | not in my lane (TUI/KAS) |
| 3.5.0#26 | fixed | Updates no longer install a hidden per-user copy over a Kiro CLI installed for all users on Windows | host packaging/updater (Windows or updater) - not verified (Linux static lane) |
| 3.5.0#27 | fixed | Enter on a `/model` setting steps its value as in `/settings`, not back to the model list | not in my lane (TUI/KAS) |
| 3.5.0#28 | fixed | Switching modes in a cloud session no longer shows a false warning that the switch was undone | not in my lane (TUI/KAS) |
| 3.5.0#29 | fixed | A model request retried after a long wait no longer fails with `Token expired` | not in my lane (TUI/KAS) |
| 3.5.0#30 | fixed | A power skill the model read keeps applying after the conversation is summarized | not in my lane (TUI/KAS) |
| 3.5.0#31 | fixed | A shell command that never confirms it stopped no longer leaves the session stuck | not in my lane (TUI/KAS) |
| 3.5.0#32 | fixed | MCP sign-in no longer fails to refresh when the server token endpoint answers with a redirect | MCP OAuth (host `mcp` subcommands + KAS) - not individually verified |
| 3.5.0#33 | fixed | Requirements analysis on a bugfix spec now explains that it applies only to feature specs | not in my lane (TUI/KAS) |
| 3.5.0#34 | fixed | The first prompt no longer hangs in a home folder that links to cloud storage such as OneDrive | not in my lane (TUI/KAS) |
| 3.5.0#35 | fixed | A cloud session loads again after its sandbox restarts instead of reporting it is held elsewhere | not in my lane (TUI/KAS) |
| 3.5.0#36 | fixed | `/spec` checkpoints now run where `tasks.md` places them instead of after every other task | not in my lane (TUI/KAS) |
| 3.5.0#37 | security | Warn when an agent's V2 `toolsSettings` deny has no matching V3 `permissions` deny rule | not in my lane (TUI/KAS) |
| 3.5.0#38 | security | `kiro-cli serve` requires the bearer token it prints at startup on every connection | LOCATED: Deltas/Subcommands (`serve` bearer token 3.5.0, whole command removed 3.6.0) |
| 3.5.0#39 | security | Remote MCP sign-in no longer lets a malicious server obtain a code issued to another app | MCP OAuth (host `mcp` subcommands + KAS) - not individually verified |
| 3.6.0#1 | added | Administrators can turn off the V2 agent on a device with `cli_v2.enabled` in `managed-settings.json` | LOCATED: Deltas/Settings + front door F8 (`cli_v2.enabled` 0->11, launch/cli_v2_gate.rs) |
| 3.6.0#2 | added | Startup notes when a stored login takes precedence over `KIRO_API_KEY` | LOCATED: Deltas/Env (KIRO_API_KEY precedence note, 10->11) |
| 3.6.0#3 | added | Transpose (`Ctrl+T`, `Alt+T`) and word case (`Alt+U`, `Alt+L`, `Alt+C`) keys in text fields | not in my lane (TUI/KAS) |
| 3.6.0#4 | added | Notifications section in `/settings` with alert, method and sound controls | not in my lane (TUI/KAS) |
| 3.6.0#5 | added | Stable releases include an all-users Windows installer (kiro-cli-x86_64-pc-windows-msvc-system.msi) for admini | host packaging/updater (Windows or updater) - not verified (Linux static lane) |
| 3.6.0#6 | added | Kiro plays a chime or pulse with each notification, beside the bell or banner | not in my lane (TUI/KAS) |
| 3.6.0#7 | added | SubagentStop hooks can ask a subagent to keep working before it finishes | not in my lane (TUI/KAS) |
| 3.6.0#8 | added | `/recap` to show a short recap of the conversation so far | not in my lane (TUI/KAS) |
| 3.6.0#9 | changed | Tool calls, edits included, show as a short ledger under the agent's reply and fold into one line when the age | not in my lane (TUI/KAS) |
| 3.6.0#10 | changed | Search boxes and single-line fields in the terminal UI now take the full text editing keys | not in my lane (TUI/KAS) |
| 3.6.0#11 | changed | `chat.enableSessionRecap` generates the recap when you leave the terminal, not after every turn; it needs a te | not in my lane (TUI/KAS) |
| 3.6.0#12 | changed | Tool cards, shell output and thinking blocks no longer repeat a Ctrl+O hint on every row | not in my lane (TUI/KAS) |
| 3.6.0#13 | changed | A hook's output over 3,000 characters is saved in full to a file the model can read, not only cut | not in my lane (TUI/KAS) |
| 3.6.0#14 | changed | `/theme` opens the theme picker without a notice saying it moved to `/settings theme` | not in my lane (TUI/KAS) |
| 3.6.0#15 | changed | `/fullscreen` now remembers your choice, so new sessions start fullscreen or inline the way you left it | not in my lane (TUI/KAS) |
| 3.6.0#16 | fixed | A local session you switch back to with `/chat` shows its prompts and tool cards again | not in my lane (TUI/KAS) |
| 3.6.0#17 | fixed | Startup no longer stalls for seconds when `KIRO_API_KEY` is set alongside a stored login | LOCATED: Deltas/Env ("...skipping endpoint discovery") |
| 3.6.0#18 | fixed | `kiro-cli acp` now upgrades V2 agent configs on launch like `kiro-cli chat` | PARTIAL: Deltas/front door F2 (auto_migrate.rs literals 4/4 unchanged - a call-site change, no string evidence; live lead L3) |
| 3.6.0#19 | fixed | Answering a tool approval no longer resets the elapsed time of a parallel tool already running | not in my lane (TUI/KAS) |
| 3.6.0#20 | fixed | With both a `kiro-cli login` and `KIRO_API_KEY` set, chats now use the login instead of the key | LOCATED: Deltas/Env (stored login wins over KIRO_API_KEY) |
| 3.6.0#21 | fixed | A thinking indicator no longer flashes after a reply finishes streaming | not in my lane (TUI/KAS) |
| 3.6.0#22 | fixed | Colors render correctly inside GNU screen and other terminals that do not pass 24-bit color | not in my lane (TUI/KAS) |
| 3.6.0#23 | fixed | Chat prompt input wraps correctly when it spans multiple rows, keeping the cursor where it belongs | not in my lane (TUI/KAS) |
| 3.6.0#24 | fixed | MCP sign-ins are no longer lost when two terminals sign in at the same time | MCP OAuth (host `mcp` subcommands + KAS) - not individually verified |
| 3.6.0#25 | fixed | Clicking a row in the workflow monitor's scrolled output expands the row under the pointer | not in my lane (TUI/KAS) |
| 3.6.0#26 | fixed | Text you drag-select in the agent monitor's output pane now stays put while the agent streams, and is copied w | not in my lane (TUI/KAS) |
| 3.6.0#27 | fixed | Resuming a session open in another terminal now exits instead of blocking the chat until you quit | not in my lane (TUI/KAS) |
| 3.6.0#28 | fixed | Mermaid flowcharts draw each `subgraph` in its own `direction`, even when links point to it | not in my lane (TUI/KAS) |
| 3.6.0#29 | fixed | [V2] `--delete-session` now also removes the session's saved prompt history | V2 engine - skipped (v3-only priority) |
| 3.6.0#30 | fixed | Tabs, carriage returns or emoji no longer duplicate rows or shift borders in the terminal UI | not in my lane (TUI/KAS) |
| 3.6.0#31 | fixed | Files left behind by older versions are now cleaned up at launch instead of lingering for weeks | host (launch cleanup); not ACP-visible; not verified |
| 3.6.0#32 | fixed | On macOS and Linux, a killed terminal's sessions stay locked while its agent is still running | not in my lane (TUI/KAS) |
| 3.6.0#33 | fixed | Detached `docker run` commands are no longer rejected as long-running shell commands | not in my lane (TUI/KAS) |
| 3.6.0#34 | fixed | MCP sign-in can request extra permissions when a server needs them | MCP OAuth (host `mcp` subcommands + KAS) - not individually verified |
| 3.6.0#35 | fixed | Older stdio MCP servers start once per connection instead of twice | not in my lane (TUI/KAS) |
| 3.6.0#36 | fixed | Reading saved output from the current session no longer asks for extra file access | not in my lane (TUI/KAS) |
| 3.6.0#37 | fixed | Resumed sessions preserve the original tool names for subagent calls | not in my lane (TUI/KAS) |
| 3.6.0#38 | fixed | Fullscreen no longer leaves garbled rows that only a terminal resize cleared | not in my lane (TUI/KAS) |
| 3.6.0#39 | fixed | Resizing the terminal in fullscreen no longer copies the screen into iTerm2 scrollback | not in my lane (TUI/KAS) |
| 3.6.0#40 | fixed | Shell commands such as `!less` and `!vim` now hand fullscreen back cleanly when they exit | not in my lane (TUI/KAS) |
| 3.6.0#41 | fixed | MCP tools receive the empty lists and empty objects the model sent instead of having them dropped | not in my lane (TUI/KAS) |
| 3.6.0#42 | fixed | Slow HTTP MCP servers no longer hold up the startup of local stdio MCP servers | not in my lane (TUI/KAS) |
| 3.6.0#43 | fixed | A cancelled or denied tool call names the tool instead of a generic "file" | not in my lane (TUI/KAS) |
| 3.6.0#44 | fixed | Emptying `mcp.json` now also removes its organization sign-in requirement | MCP OAuth (host `mcp` subcommands + KAS) - not individually verified |
| 3.6.0#45 | fixed | The description beside the prompt for commands like `/feedback` is now readable on dark backgrounds | not in my lane (TUI/KAS) |
| 3.6.0#46 | fixed | Keys pressed just as a new screen or panel appears are no longer dropped | not in my lane (TUI/KAS) |
| 3.6.0#47 | fixed | MCP tools on servers that run tool calls as tasks return their results instead of failing | not in my lane (TUI/KAS) |
| 3.6.0#48 | fixed | Background updates no longer leave a full copy of the new binary beside kiro-cli each time a session is killed | host (updater); not verified |
| 3.6.0#49 | fixed | Mouse text selection now works in `/transcript`, `!less` and other programs opened from fullscreen | not in my lane (TUI/KAS) |
| 3.6.0#50 | fixed | With an External IdP login stored next to a Builder ID or social login, `kiro-cli whoami` now names the Extern | host auth/login path - not ACP-visible; not individually verified |
| 3.6.0#51 | fixed | Backspace, Delete and the arrow keys treat an emoji in the prompt as one character instead of leaving `�` | not in my lane (TUI/KAS) |
| 3.6.0#52 | fixed | Pressing Esc while Kiro is busy no longer types stray text such as `[6~` or `[41;3R` into the prompt | not in my lane (TUI/KAS) |
| 3.6.0#53 | security | Approval cards show control characters in a command or URL escaped instead of hiding them | not in my lane (TUI/KAS) |
| 3.6.0#54 | security | Terminal links whose target holds a control character are shown as plain text | not in my lane (TUI/KAS) |
| 3.6.1#1 | fixed | MCP sign-in works again with identity providers that allow only the `/oauth/callback` redirect path | MCP OAuth (host `mcp` subcommands + KAS) - not individually verified |
| 3.6.2#1 | added | Permission prompts offer "Allow once and enable Approve for me" to turn it on for the workspace | not in my lane (TUI/KAS) |
| 3.6.2#2 | changed | The lean density preset shows why each tool call runs | not in my lane (TUI/KAS) |
| 3.6.2#3 | changed | Esc no longer collapses expanded tool output; Ctrl+O does | not in my lane (TUI/KAS) |
| 3.6.2#4 | fixed | Approval and question notifications now work in terminals that don't report focus, such as tmux with focus-eve | host packaging/updater (Windows or updater) - not verified (Linux static lane) |
| 3.6.2#5 | fixed | Ctrl+O no longer hides the prompt or leaves a "Viewing detailed tool output" hint | not in my lane (TUI/KAS) |
| 3.6.2#6 | fixed | An expired Social login is retried during client setup when its refresh returns HTTP 503, before falling back  | host auth/login path - not ACP-visible; not individually verified |
| 3.6.2#7 | fixed | Keys typed while Kiro CLI starts outside tmux or screen no longer go missing or show up as � | not in my lane (TUI/KAS) |
| 3.6.2#8 | fixed | A voice helper that fails while Space is held now shows an error notice instead of crashing the TUI to "Someth | not in my lane (TUI/KAS) |
| 3.6.2#9 | fixed | Calls that roll out of a live tool batch's three rows now fold into its top row, not vanish | not in my lane (TUI/KAS) |
| 3.7.0#1 | added | `/sandbox` File mode, set by `fsMode` in `sandbox.json`, now applies to sandboxed commands | KAS lane (`--sandbox-fs-mode` host argv literal exists since 3.2.1; see Deltas/front door F6) |
| 3.7.0#2 | added | Terminals that implement the Program Resume Protocol (OSC 7577) can bring back your conversation after they re | not in my lane (TUI/KAS) |
| 3.7.0#3 | added | A `UserPromptSubmit` hook can block a prompt by printing `{"decision":"block"}` and exiting 0 | not in my lane (TUI/KAS) |
| 3.7.0#4 | added | Skills that your MCP servers serve are now offered to the agent alongside your own skills | not in my lane (TUI/KAS) |
| 3.7.0#5 | changed | [V2] Switching to the Plan agent no longer prints a welcome line | V2 engine - skipped (v3-only priority) |
| 3.7.0#6 | changed | Faster startup: the first screen no longer waits on theme, tmux and git checks | not in my lane (TUI/KAS) |
| 3.7.0#7 | changed | Leaving a session stops work left running in it: workflows pause and compactions end | not in my lane (TUI/KAS) |
| 3.7.0#8 | changed | Returning to a session you left asks again for tool permissions granted for that session | not in my lane (TUI/KAS) |
| 3.7.0#9 | changed | Recovering from a conversation too large for the model is now faster and uses fewer credits | not in my lane (TUI/KAS) |
| 3.7.0#10 | changed | A very large write diff may be shown from a faster line match instead of the exact diff | not in my lane (TUI/KAS) |
| 3.7.0#11 | fixed | [V2] `tool_search` no longer calls an MCP server's tools missing while the server starts or waits for authoriz | V2 engine - skipped (v3-only priority) |
| 3.7.0#12 | fixed | Session switching keeps the chosen session's tools, panels and repository footer | not in my lane (TUI/KAS) |
| 3.7.0#13 | fixed | On macOS and Linux, Ctrl+C at a pre-chat menu, such as the login prompt, no longer hides the cursor | not in my lane (TUI/KAS) |
| 3.7.0#14 | fixed | The `/`, `@` and command option menus shrink to fit short terminals so the prompt stays visible | not in my lane (TUI/KAS) |
| 3.7.0#15 | fixed | `kiro-cli settings` `--delete` no longer reports success when the key is set only in the other scope | host CLI plumbing - not ACP-visible; not individually verified |
| 3.7.0#16 | fixed | `kiro-cli settings` rejects non-boolean values for the telemetry and content-sharing opt-outs | host CLI plumbing - not ACP-visible; not individually verified |
| 3.7.0#17 | fixed | `--no-interactive` runs end after the model's reply instead of appending more replies after compaction | host headless path (`launch.rs`) - not on the `kiro-cli acp` path; not individually verified |
| 3.7.0#18 | fixed | [V2] `/chat save <name>` no longer overwrites an existing `<name>.json` without `--force` | V2 engine - skipped (v3-only priority) |
| 3.7.0#19 | fixed | `/context remove` now reports an error for a path that is not in context instead of claiming it was removed | not in my lane (TUI/KAS) |
| 3.7.0#20 | fixed | `/goal clear` cancels the active goal instead of starting a new goal named "clear" | not in my lane (TUI/KAS) |
| 3.7.0#21 | fixed | `/tangent ls` keeps each tangent on one line, shortening a long name so `[current]` stays whole | not in my lane (TUI/KAS) |
| 3.7.0#22 | fixed | `--no-interactive` runs tell the model it runs in Kiro CLI, not Kiro IDE | host headless path (`launch.rs`) - not on the `kiro-cli acp` path; not individually verified |
| 3.7.0#23 | fixed | Long output from a failing, `Stop` or `SubagentStop` hook is now saved in full for the model | not in my lane (TUI/KAS) |
| 3.7.0#24 | fixed | MCP tools that return only structured content now pass their result to the model | not in my lane (TUI/KAS) |
| 3.7.0#25 | fixed | Shell commands that end in `:<digits>`, such as `docker pull node:22`, are no longer refused | not in my lane (TUI/KAS) |
| 3.7.0#26 | fixed | A `UserPromptSubmit` hook that exits with code 2 now stops the prompt before it reaches the model | not in my lane (TUI/KAS) |
| 3.7.0#27 | fixed | Resuming with a full session id no longer lists every saved session first | not in my lane (TUI/KAS) |
| 3.7.0#28 | fixed | `--cloud --resume-id` accepts a full `sess_<id>` instead of rejecting it as too short | not in my lane (TUI/KAS) |
| 3.7.0#29 | fixed | Typing no longer lags for seconds after startup when many sessions are saved | not in my lane (TUI/KAS) |
| 3.7.0#30 | fixed | `/sessions` no longer hides new chats when reopened right after closing | not in my lane (TUI/KAS) |
| 3.7.0#31 | fixed | Picking another session while a turn is running is refused with a message instead of switching away | not in my lane (TUI/KAS) |
| 3.7.0#32 | fixed | On Windows, the first `!` command in a session no longer holds the screen while finding PowerShell | host packaging/updater (Windows or updater) - not verified (Linux static lane) |
| 3.7.0#33 | fixed | The sessions dashboard (Ctrl+E) no longer freezes for tens of seconds on a large session store | not in my lane (TUI/KAS) |
| 3.7.0#34 | fixed | Menus and panels that size to their content no longer measure at the old terminal width after a resize | not in my lane (TUI/KAS) |
| 3.7.0#35 | fixed | A compaction that returns an empty summary now fails instead of staying on `Compacting conversation...` | not in my lane (TUI/KAS) |
| 3.7.0#36 | fixed | A workflow that ends during a turn keeps its finished or failed notice after you reopen the session | not in my lane (TUI/KAS) |
| 3.7.0#37 | fixed | Output of a running command no longer lags behind when `AWS_CONTAINER_CREDENTIALS_FULL_URI` is set | not in my lane (TUI/KAS) |
| 3.7.0#38 | fixed | `Stop` and `SubagentStop` hooks that print a top-level block decision with `hookSpecificOutput` now block | not in my lane (TUI/KAS) |
| 3.7.0#39 | fixed | Turning on `/sandbox` mid-session no longer blocks every network host, or every command on Windows | host packaging/updater (Windows or updater) - not verified (Linux static lane) |
| 3.7.0#40 | fixed | The per-turn credits line no longer shows a Unicode bullet in ASCII mode or with icons off | not in my lane (TUI/KAS) |
| 3.7.0#41 | fixed | Showing a write with a diff of thousands of lines no longer freezes the terminal UI for seconds | not in my lane (TUI/KAS) |
| 3.7.0#42 | security | [V2] `grep` and `glob` no longer return files inside `deniedPaths` when searching a parent folder, unless all  | V2 engine - skipped (v3-only priority) |
| 3.7.0#43 | security | [V2] A `glob` pattern that starts in another folder is now checked against that folder's permissions instead o | V2 engine - skipped (v3-only priority) |
| 3.7.0#44 | security | MCP servers sandboxed with `mcpSandboxing` can no longer write to protected `~/.kiro` paths | not in my lane (TUI/KAS) |
| 3.7.0#45 | security | On Linux, sandboxed commands can no longer use the D-Bus session bus to run outside the sandbox | not in my lane (TUI/KAS) |
| 3.7.0#46 | security | Organization sandbox settings (required, file mode, network mode) now apply to `/sandbox` | not in my lane (TUI/KAS) |
| 3.7.0#47 | security | Sandboxed shell commands now obey your file permission rules, such as an `fs_write` deny | not in my lane (TUI/KAS) |
| 3.7.0#48 | security | An MCP config that fails to parse no longer copies its contents, such as credentials, into logs | not in my lane (TUI/KAS) |
| 3.7.1#1 | added | Skills now load from `skills` in the shared `.agents` folder, at home and in each workspace | not in my lane (TUI/KAS) |
| 3.7.1#2 | fixed | `/theme` now shows in autocomplete | not in my lane (TUI/KAS) |
| 3.7.1#3 | fixed | `/theme auto`, `/theme dark` and `/theme light` now apply that theme directly | not in my lane (TUI/KAS) |
| 3.7.1#4 | fixed | Panels opened in a new cloud session no longer select a row above the one clicked in fullscreen | not in my lane (TUI/KAS) |
| 3.7.1#5 | fixed | Clicks after leaving fullscreen, clearing the screen, or resuming with `fg` land on the row clicked | not in my lane (TUI/KAS) |
| 3.7.1#6 | fixed | An MCP server's sign-in is no longer revoked after another session refreshed its token | not in my lane (TUI/KAS) |
| 3.7.1#7 | fixed | Skills whose front matter values are invalid YAML, such as `argument-hint: [pr] [base]`, now load | not in my lane (TUI/KAS) |
| 3.7.1#8 | security | In an untrusted workspace, writes to the `skills` folder in `.agents` now ask for approval | not in my lane (TUI/KAS) |
| 3.8.0#1 | added | `/memories` can sync memories across your signed-in devices and offers three memory choices | LOCATED: Memory (`memory_cloud_sync` 100% all users at 3.8.0) |
| 3.8.0#2 | added | `/memories` imports and exports memories and shows how often Kiro used each one | LOCATED: Memory (`memory_import` 100% all users at 3.8.0) |
| 3.8.0#3 | fixed | A question or MCP input request that arrives while a session loads is no longer dismissed | not in my lane (TUI/KAS) |
| 3.8.1#1 | added | `/review` asks Kiro to review your branch before you open a pull request; turn it on with Kiro Review (Preview | not in my lane (TUI/KAS) |
| 3.8.1#2 | fixed | `kiro-cli acp` now applies the compaction and tool search settings saved in `cli.json` | LOCATED: Deltas/front door F3 (pointer `/clientCapabilities/_meta/kiro/settings` 0->1 at 3.8.1) |
| 3.8.1#3 | fixed | Non-interactive runs wait up to `mcp.noInteractiveTimeout` for MCP servers before the first turn | host headless path (`launch.rs`) - not on the `kiro-cli acp` path; not individually verified |
| 3.8.1#4 | fixed | Typing inside tmux no longer lags over SSH from tmux repainting the whole screen on every key | not in my lane (TUI/KAS) |
| 3.8.1#5 | fixed | Typing no longer lags while a long reply or a long code block streams | not in my lane (TUI/KAS) |
| 3.8.1#6 | fixed | `/sessions` search lists cloud sessions whose title matches, even when many local sessions match | not in my lane (TUI/KAS) |
| 3.8.1#7 | fixed | The drag-copy notice says where the copy went, or how to fix a failed copy in tmux or Terminal.app | not in my lane (TUI/KAS) |
| 3.8.1#8 | fixed | Copying inside tmux now reaches the terminal clipboard whatever the tmux `set-clipboard` setting | not in my lane (TUI/KAS) |
| 3.8.1#9 | security | [V2] Read-only AWS calls ask for approval when their arguments could redirect them or write a file | V2 engine - skipped (v3-only priority) |
| 3.8.2#1 | fixed | Bug fixes and stability improvements | not in my lane (TUI/KAS) |
| 3.9.0#1 | added | Long shell commands and subagents can keep running as background jobs while you work | not in my lane (TUI/KAS) |
| 3.9.0#2 | added | Agent Plugin `hooks.json` handlers now run on `SessionStart`, `UserPromptSubmit`, tool use and `Stop` | not in my lane (TUI/KAS) |
| 3.9.0#3 | added | Agent Plugin MCP servers can set Kiro options such as `disabled` in a `dev.kiro` extension | not in my lane (TUI/KAS) |
| 3.9.0#4 | added | `oauth.issuer` in `mcp.json` pins an MCP server's sign-in to that authorization server | MCP OAuth (host `mcp` subcommands + KAS) - not individually verified |
| 3.9.0#5 | added | `kiro-cli acp` accepts `--workspace-trust` so an ACP client can open a workspace as untrusted | LOCATED: Deltas/front door F4 (`--workspace-trust=` 0->2 at 3.9.0) |
| 3.9.0#6 | changed | Redesigned `/model` picker with search, sort and a page to choose which models it lists | not in my lane (TUI/KAS) |
| 3.9.0#7 | changed | Ctrl+Z inside a full-screen `!` command now pauses and resumes only that command, not Kiro CLI | not in my lane (TUI/KAS) |
| 3.9.0#8 | changed | A `PreCompact` or `PostCompact` hook `matcher` now selects the compaction reason, such as `manual` | not in my lane (TUI/KAS) |
| 3.9.0#9 | changed | An Agent Plugin 1.1 manifest with a mistyped field now stops the plugin from loading | not in my lane (TUI/KAS) |
| 3.9.0#10 | changed | Spec mode no longer starts a subagent for each spec document | not in my lane (TUI/KAS) |
| 3.9.0#11 | changed | An Agent Plugin with an invalid `hooks.json` no longer loads, skills and MCP servers included | not in my lane (TUI/KAS) |
| 3.9.0#12 | fixed | [V2] MCP tool calls now honor the server's `timeoutMs` instead of waiting forever | V2 engine - skipped (v3-only priority) |
| 3.9.0#13 | fixed | Windows updates no longer break the install, and sessions say when an update is waiting or failed | host packaging/updater (Windows or updater) - not verified (Linux static lane) |
| 3.9.0#14 | fixed | `kiro-cli logout` now reports an error when a stored credential cannot be deleted | not in my lane (TUI/KAS) |
| 3.9.0#15 | fixed | In `--no-interactive` runs, the agent is told when a tool is not allowed instead of getting an error | host headless path (`launch.rs`) - not on the `kiro-cli acp` path; not individually verified |
| 3.9.0#16 | fixed | Typing no longer lags while a very long reply streams in the chat | not in my lane (TUI/KAS) |
| 3.9.0#17 | fixed | [V2] A prompt sent right after a turn ends no longer reports finished before it runs | V2 engine - skipped (v3-only priority) |
| 3.9.0#18 | fixed | Improved mouse and clipboard support inside GNU screen | not in my lane (TUI/KAS) |
| 3.9.0#19 | fixed | Ctrl+C in `!less`, `!top` or the `/transcript` pager no longer quits Kiro CLI | not in my lane (TUI/KAS) |
| 3.9.0#20 | fixed | Starting Kiro CLI inside tmux or GNU screen no longer drops typed keys or shows stray text | not in my lane (TUI/KAS) |
| 3.9.0#21 | fixed | Pressing the left arrow in a tool approval prompt no longer declines the tool; Esc still does | not in my lane (TUI/KAS) |
| 3.9.0#22 | fixed | A temporary token refresh failure no longer signs you out of Builder ID or IAM Identity Center | host auth/login path - not ACP-visible; not individually verified |
| 3.9.0#23 | fixed | If the agent engine exits unexpectedly, the chat restarts it instead of refusing every prompt | TUI lane (engine restart); host literal "the v3 engine exited..." unchanged |
| 3.9.0#24 | fixed | Pasted images now show correctly in the prompt and the chat, including resumed sessions | not in my lane (TUI/KAS) |
| 3.9.0#25 | fixed | Chats opened from the startup `--sessions` or `--resume-picker` list now show agent-started replies | not in my lane (TUI/KAS) |
| 3.9.0#26 | fixed | Running tool calls in a folded batch now shimmer in step, also while an approval waits | not in my lane (TUI/KAS) |
| 3.9.0#27 | fixed | A memory sync choice made in the Kiro IDE on the same machine now reaches Kiro CLI without a restart | LOCATED as NOT-HOST: Memory M5 (no host literal; KAS SettingsImporter reads the IDE and CLI settings files) |
| 3.9.0#28 | fixed | A message sent while a tool runs no longer makes the agent stop early with a placeholder reply | not in my lane (TUI/KAS) |
| 3.9.0#29 | fixed | `/memories` import and export work for every user instead of saying they are coming soon | LOCATED: Memory (rollout text; `memory_import` already 100% all at 3.8.0 - the fix is KAS-side experiment gating) |
| 3.9.0#30 | fixed | `PreCompact` and `PostCompact` hooks on a manual `/compact` now run for their full `timeout` | not in my lane (TUI/KAS) |
| 3.9.0#31 | fixed | Quitting while the agent is still stopping no longer lets another terminal open the session early | not in my lane (TUI/KAS) |
| 3.9.0#32 | security | `kiro-cli acp` with `--workspace-trust=untrusted` no longer loads Agent Plugins that have hooks | KAS lane (host only forwards `--workspace-trust=<v>`; F4) |
| 3.9.0#33 | security | On Linux, a sandboxed MCP server can no longer read a denied file through a symlinked path | not in my lane (TUI/KAS) |
| 3.9.0#34 | security | Sandboxed commands can no longer write the `.kiro` agents, hooks, workflows and powers folders | not in my lane (TUI/KAS) |
| 3.9.0#35 | security | Spec task tools refuse a `tasks.md` outside the workspace instead of reading or writing it | not in my lane (TUI/KAS) |
| 3.10.0#1 | added | `chat.mouseCapture` setting to leave the mouse to your terminal or tmux | LOCATED: Deltas/Settings (`chat.mouseCapture` +3.10.0) |
| 3.10.0#2 | added | Double-click selects a word, path or URL and triple-click a row in fullscreen | not in my lane (TUI/KAS) |
| 3.10.0#3 | changed | `/fullscreen` notices are shorter and give tmux users selection and scrolling tips | not in my lane (TUI/KAS) |
| 3.10.0#4 | changed | `!` commands keep their output intact and run in a live terminal card in fullscreen | not in my lane (TUI/KAS) |
| 3.10.0#5 | changed | Upgraded V2 agents keep V2 file rules; a deny with a variable like `$TMPDIR/**` can turn off the tool | not in my lane (TUI/KAS) |
| 3.10.0#6 | fixed | Long tables no longer repeat rows while they stream, and a cancelled table is marked incomplete | not in my lane (TUI/KAS) |
| 3.10.0#7 | fixed | When the sign-in service is down, chat says so instead of asking you to log in again | host auth/login path - not ACP-visible; not individually verified |
| 3.10.0#8 | fixed | A prompt passed on the command line waits up to 30 seconds for MCP servers to connect | not in my lane (TUI/KAS) |
| 3.10.0#9 | fixed | The fullscreen `Ctrl+X` tray caps long messages at half the screen | not in my lane (TUI/KAS) |
| 3.10.0#10 | fixed | Fullscreen scrolling no longer overshoots on fast wheel bursts | not in my lane (TUI/KAS) |
| 3.10.0#11 | fixed | A message typed during a turn no longer reaches the model when a `UserPromptSubmit` hook refuses it | not in my lane (TUI/KAS) |
| 3.10.0#12 | fixed | A shell command killed by a signal now shows as failed instead of succeeded | not in my lane (TUI/KAS) |
| 3.10.0#13 | fixed | `/rewind` can now go back to a prompt that compaction summarized | not in my lane (TUI/KAS) |
| 3.10.0#14 | fixed | Images are no longer sent to models that only accept text | not in my lane (TUI/KAS) |
| 3.10.0#15 | fixed | Two installed Kiro CLI versions no longer overwrite each other's runtime files | NOT LOCATED: extraction literals (embedded_tui.rs 35/35, runtime_dir.rs 6/6) unchanged 3.9.0->3.10.0; Bun frame sha changed at 3.10.0; live lead L5 |
| 3.10.0#16 | security | [V2] `use_aws` rejects `--endpoint-url`, `--ca-bundle` and `--no-verify-ssl` | V2 engine - skipped (v3-only priority) |
| 3.10.0#17 | security | On Windows, pasting an image runs PowerShell from System32, not one in the current folder | host packaging/updater (Windows or updater) - not verified (Linux static lane) |
| 3.10.0#18 | security | A PowerShell command with a backslash-escaped quote no longer bypasses tool policy | not in my lane (TUI/KAS) |
| 3.10.0#19 | security | A repository's git config can no longer run programs outside the sandbox during `/review` | not in my lane (TUI/KAS) |
| 3.10.0#20 | security | A sandboxed MCP server can no longer read a denied file through a wildcard rule and a symlink | not in my lane (TUI/KAS) |
| 3.10.0#21 | security | Shell commands that run `export` or set a variable on their own are now checked by tool policy | not in my lane (TUI/KAS) |
| 3.10.0#22 | security | Two MCP servers declared with the same URL no longer share or replace each other's OAuth sign-in | MCP OAuth (host `mcp` subcommands + KAS) - not individually verified |
| 3.10.1#1 | added | `/mcp` can add, replace or remove an MCP server's OAuth client secret | MCP OAuth (host `mcp` subcommands + KAS) - not individually verified |
| 3.10.1#2 | added | `kiro-cli mcp add --oauth-mode client-credentials` for MCP servers that sign in without a browser | LOCATED: Deltas/Subcommands (`mcp add --oauth-mode client-credentials`, `--oauth-issuer`) |
| 3.10.1#3 | added | In jj repositories, the status line shows the change ID and nearest bookmark | not in my lane (TUI/KAS) |
| 3.10.1#4 | changed | Thinking and tool calls fold into a row above each answer; `Ctrl+O` shows the latest turn's steps | not in my lane (TUI/KAS) |
| 3.10.1#5 | fixed | Pressing a `/settings` toggle twice quickly now changes it twice | not in my lane (TUI/KAS) |
| 3.10.1#6 | fixed | `kiro-cli acp` sessions now respect the saved `chat.enableKnowledge` setting | PARTIAL: Deltas/front door F3 (same marshal as 3.8.1; no distinct new literal) |
| 3.10.1#7 | fixed | cmux, Herdr and other OSC 7501 terminals keep showing Kiro as working while a background job runs | not in my lane (TUI/KAS) |
| 3.10.2#1 | changed | ASCII typed at the end of the prompt now appears immediately | not in my lane (TUI/KAS) |
| 3.10.2#2 | fixed | Errors in turns the agent starts itself, such as after a background job ends, now show in the chat | not in my lane (TUI/KAS) |
| 3.10.2#3 | fixed | Shell escape (`!`) commands that start with `-` or `+` run as commands instead of shell options | not in my lane (TUI/KAS) |
| 3.10.2#4 | fixed | `kiro-cli login` shows a readable sign-in code on light backgrounds and prints errors on a new line | host auth/login path - not ACP-visible; not individually verified |
| 3.10.2#5 | fixed | The Workflows row in `/settings` says a change takes effect after a restart | not in my lane (TUI/KAS) |
| 3.10.2#6 | fixed | Double-clicks no longer sometimes register as two single clicks | not in my lane (TUI/KAS) |
| 3.10.2#7 | fixed | An emoji typed right after Esc then O in the prompt no longer shows as a replacement character | not in my lane (TUI/KAS) |
| 3.10.2#8 | fixed | Windows launches reuse the extracted bundled runtime instead of extracting it again each time | host, Windows-only; not verified (Linux binary) |
| 3.10.2#9 | security | On Windows, system tools and clipboard copy run from System32, never from the current folder | host packaging/updater (Windows or updater) - not verified (Linux static lane) |
| 3.10.2#10 | security | `kiro-cli crew` installs Kiro Crew without piping a `curl` download into a shell | host (`kiro-cli crew`, hidden, rc 0 on --help); not verified |
| 3.10.3#1 | added | `postToolUse` hooks can report findings to the model after a tool call succeeds | not in my lane (TUI/KAS) |
| 3.10.3#2 | added | A warning above the prompt and in `/context show` when always-on steering is too large | not in my lane (TUI/KAS) |
| 3.10.3#3 | changed | Consecutive subagent calls from the model now run in parallel | not in my lane (TUI/KAS) |
| 3.10.3#4 | changed | Agent `file://` resources can fill half the context window instead of a fixed 100K characters | not in my lane (TUI/KAS) |
| 3.10.3#5 | changed | The usage line after each turn is shorter, with plain figures and their units | not in my lane (TUI/KAS) |
| 3.10.3#6 | changed | Amazon Q Developer Pro users who reach the monthly limit are pointed to a Kiro subscription | not in my lane (TUI/KAS) |
| 3.10.3#7 | fixed | After a cancelled turn, the model sees the partial reply and continues instead of starting over | not in my lane (TUI/KAS) |
| 3.10.3#8 | fixed | Stopping a turn cancels the MCP tool call the server is still running | not in my lane (TUI/KAS) |
| 3.10.3#9 | fixed | `/clear` no longer leaves earlier prompts on screen | not in my lane (TUI/KAS) |
| 3.10.3#10 | fixed | `/hooks` table no longer runs past the edge of a narrow terminal | not in my lane (TUI/KAS) |
| 3.10.3#11 | fixed | Global hooks fire once, not twice, when `$HOME` is reached through a symlink | not in my lane (TUI/KAS) |
| 3.10.3#12 | fixed | A permission rule with a long `exclude` list no longer denies every tool call | not in my lane (TUI/KAS) |
| 3.10.3#13 | fixed | A sandbox deny or ask rule on a wildcard name like `.env.*` no longer hides the whole workspace | not in my lane (TUI/KAS) |
| 3.10.3#14 | fixed | The agent upgrade warning no longer lists kept file rules as missing | not in my lane (TUI/KAS) |
| 3.10.3#15 | fixed | Shell commands the agent aims at another folder no longer run in the workspace root by mistake | not in my lane (TUI/KAS) |
| 3.10.3#16 | fixed | `grep_search` keeps its matches when a context line is very long | not in my lane (TUI/KAS) |
| 3.10.3#17 | fixed | API key sessions use the fallback models the key owner chose | not in my lane (TUI/KAS) |
| 3.10.3#18 | fixed | `kiro-cli login` shows the real error when no Kiro endpoint is reachable, not a no-access message | host auth/login path - not ACP-visible; not individually verified |
| 3.10.3#19 | fixed | `kiro-cli acp` answers `initialize` correctly and keeps image data that comes with a `uri` | NOT LOCATED: Deltas/front door F5 (only new relay literal at 3.10.3 is "dropping an answer to the v3 engine after its stdin closed"); live lead L4 |
| 3.10.3#20 | fixed | MCP servers signed by an internal CA in the Linux system store connect on older distros like RHEL 8 | LOCATED: Deltas/Env (NODE_EXTRA_CA_CERTS 0->1 at 3.10.3 beside NODE_USE_SYSTEM_CA) |
| 3.10.3#21 | fixed | Kiro exits cleanly, with no Application Error, when another program takes over the terminal | not in my lane (TUI/KAS) |
| 3.10.3#22 | fixed | Kiro CLI no longer hangs when `cli.json` is a FIFO or a device link | host CLI plumbing - not ACP-visible; not individually verified |
| 3.10.3#23 | fixed | Windows background auto-update installs after exit, even when the terminal window closes | host packaging/updater (Windows or updater) - not verified (Linux static lane) |
| 3.10.3#24 | fixed | Windows auto-update survives scheduled-task shutdown when the task lets child processes outlive it | host packaging/updater (Windows or updater) - not verified (Linux static lane) |
| 3.10.3#25 | fixed | [V2] A failed or empty slash prompt no longer blocks later prompts until restart | V2 engine - skipped (v3-only priority) |
| 3.10.3#26 | security | A recursive delete of a drive root or the home folder is refused under every permission setting | not in my lane (TUI/KAS) |
| 3.10.3#27 | security | The sandbox keeps commands away from login tokens, other sessions' files and, on WSL2, the host | not in my lane (TUI/KAS) |
| 3.10.3#28 | security | The `knowledge` tool checks read permission before it indexes a path | not in my lane (TUI/KAS) |
| 3.11.0#1 | added | Device code sign-in through an organization's identity provider (Microsoft Entra ID, Okta) | LOCATED: Deltas/Subcommands (login `--identity-provider` device-code help text) |
| 3.11.0#2 | added | `--workspace-trust=untrusted` runs headless chat with no workspace config and no hooks at all | LOCATED: Deltas/Subcommands (`chat --workspace-trust`, launch/workspace_trust.rs +3.11.0) |
| 3.11.0#3 | added | Untrusted headless runs and `kiro-cli acp` launches name on stderr the folder config they skipped | LOCATED: Deltas/front door F7 (stderr note "untrusted, so this folder's workspace config was not loaded (") |
| 3.11.0#4 | added | Untrusted runs warn when one of your own MCP servers' command is `npx` or another package runner | host (workspace_trust telemetry attr `user_mcp_package_runner`); warning text not searched |
| 3.11.0#5 | changed | `kiro-cli acp` with `--workspace-trust=untrusted` refuses a request that opens a cloud session | LOCATED: Deltas/front door F7 (refusal text "--workspace-trust=untrusted applies to local sessions only...") |
| 3.11.0#6 | changed | Error when `kiro-cli` is replaced mid-session now names the missing binary and says to restart | not in my lane (TUI/KAS) |
| 3.11.0#7 | changed | Fast mouse-wheel scrolling in iTerm2 now scrolls the full-screen chat further, like Ghostty | not in my lane (TUI/KAS) |
| 3.11.0#8 | fixed | `/paste` reads images on WSL2 and other Linux clipboards that offer only BMP | not in my lane (TUI/KAS) |
| 3.11.0#9 | fixed | Leaving a full-screen view such as the workflow monitor no longer flashes the old screen | not in my lane (TUI/KAS) |
| 3.11.0#10 | fixed | On Windows, `!` commands run by cmd in a network-share folder now run in that folder instead of C:\Windows | host packaging/updater (Windows or updater) - not verified (Linux static lane) |
| 3.11.0#11 | fixed | Earlier turns no longer disappear from the transcript after 20 short exchanges | not in my lane (TUI/KAS) |
| 3.11.0#12 | fixed | Typing in the TUI over ssh inside tmux no longer repaints the whole pane on every key | not in my lane (TUI/KAS) |
| 3.11.0#13 | fixed | Exiting no longer hangs on a slow DNS lookup for telemetry, which also stalled `--resume` startup | not in my lane (TUI/KAS) |
| 3.11.0#14 | fixed | Closing a panel such as `/usage` with Esc no longer reopens it when its reply arrives | not in my lane (TUI/KAS) |
| 3.11.0#15 | security | `kiro-cli acp` runs shell commands in the sandbox that `sandbox.json` turns on | LOCATED: Deltas/front door F6 (`localSandbox` 0->1, `acp-sandbox-check` 0->1, sandbox.json 8->17 at 3.11.0) |
| 3.11.1#1 | added | MCP App views for tools that ship one, opened in your browser with `Alt+O` | not in my lane (TUI/KAS) |
| 3.11.1#2 | fixed | On macOS and Linux, servers left running by finished unsandboxed commands survive session end | not in my lane (TUI/KAS) |
| 3.11.1#3 | fixed | Many sessions on one machine no longer fail with "database is locked" | not in my lane (TUI/KAS) |
| 3.11.1#4 | fixed | On Linux, idle and resumed sessions no longer read every process and thread on the host | not in my lane (TUI/KAS) |
| 3.11.1#5 | fixed | [V2] A throttled model request is retried with backoff instead of ending the turn | V2 engine - skipped (v3-only priority) |
| 3.11.1#6 | removed | Fast mouse wheel spins in iTerm2 no longer scroll the full-screen chat further | not in my lane (TUI/KAS) |
| 3.11.1#7 | security | `kiro-cli diagnostic` and `kiro-cli issue` no longer expose API keys or credential-bearing URLs | host CLI plumbing - not ACP-visible; not individually verified |
| 3.12.0#1 | added | The welcome screen links to your Kiro Holiday Gift on your account page for a limited time | not in my lane (TUI/KAS) |
| 3.12.0#2 | added | Clickable links for URLs in code, `!` shell output and tool output, even where they wrap | not in my lane (TUI/KAS) |
| 3.12.0#3 | added | An MCP skill's other files can be read while the skill is loaded | not in my lane (TUI/KAS) |
| 3.12.0#4 | added | `SessionStart` and `SessionEnd` hooks can pick main or sub-agent sessions with a `session_type` matcher | not in my lane (TUI/KAS) |
| 3.12.0#5 | added | `kiro-cli kmux`, a native multi-plexing workspace for running several chat sessions side by side in split pane | LOCATED: Deltas/Subcommands + Rollout (`kiro-cli kmux --help` rc 2 -> rc 0 at 3.12.0; `kmux` 100% all) |
| 3.12.0#6 | added | Themes 2.0: `/settings` shows Appearance in place of Display, and `/theme` opens it on the Theme row to switch | LOCATED: Rollout (`themes_v2` 100% internal only - feed line ahead of the registry for external users) |
| 3.12.0#7 | changed | Terminal window and tab titles now show session info by default (`chat.terminalTitle`) | not in my lane (TUI/KAS) |
| 3.12.0#8 | changed | Links are clickable in more terminals, including Rex: they are on by default and off only in terminals known t | TUI lane: KIRO_NO_HYPERLINKS count 0 in every host binary 3.1.0..3.12.0 |
| 3.12.0#9 | fixed | The mouse wheel scrolls the `/review` pane under the pointer, including the file list on the left | not in my lane (TUI/KAS) |
| 3.12.0#10 | fixed | A `!` shell command now says when the current folder has been deleted | not in my lane (TUI/KAS) |
| 3.12.0#11 | fixed | Double-clicking a wrapped word in a finished message or `!` shell output copies it whole | not in my lane (TUI/KAS) |
| 3.12.0#12 | fixed | Custom agent resources written with `$HOME/` or `${HOME}/` load from your home directory | not in my lane (TUI/KAS) |
| 3.12.0#13 | fixed | On Windows, sandboxed commands with open writes no longer stall on a grant over the home folder | host packaging/updater (Windows or updater) - not verified (Linux static lane) |
| 3.12.0#14 | fixed | Switching to Plan mode no longer shows a welcome line that promises to write code | not in my lane (TUI/KAS) |
| 3.12.0#15 | fixed | V3 chat no longer stops on "Session lock acquisition is already in progress" when the home folder is on NFS | not in my lane (TUI/KAS) |
| 3.12.0#16 | fixed | Exiting Kiro restores the terminal tab title it had before, in terminals with a title stack | not in my lane (TUI/KAS) |
| 3.12.0#17 | fixed | The terminal tab title clears while Kiro is suspended or an external editor runs, and shows the session name a | not in my lane (TUI/KAS) |
| 3.12.0#18 | fixed | On case-folding Linux mounts, writes to case variants of `.kiro` folders get the same approval rules | not in my lane (TUI/KAS) |
| 3.12.0#19 | fixed | Microsoft Entra ID MCP sign-ins no longer force a consent screen every time | MCP OAuth (host `mcp` subcommands + KAS) - not individually verified |
| 3.12.0#20 | fixed | MCP sign-in works for servers behind a multi-tenant authority such as Microsoft Entra ID | MCP OAuth (host `mcp` subcommands + KAS) - not individually verified |
| 3.12.0#21 | fixed | MCP sign-in asks for the `oauthScopes` set in `mcp.json` | MCP OAuth (host `mcp` subcommands + KAS) - not individually verified |
| 3.12.0#22 | fixed | An MCP server whose refresh token is refused asks you to sign in again | not in my lane (TUI/KAS) |
| 3.12.0#23 | fixed | Registry MCP servers start at their package's own version, not the server version | not in my lane (TUI/KAS) |
| 3.12.0#24 | fixed | MCP tool calls honor the server's `requestTimeout` and fail after a long silence instead of hanging | not in my lane (TUI/KAS) |
| 3.12.0#25 | fixed | An MCP tool whose input schema has a root `anyOf`, `oneOf` or `allOf` no longer fails every turn | not in my lane (TUI/KAS) |
| 3.12.0#26 | fixed | A second MCP sign-in request joins the one waiting for consent and reopens its page | MCP OAuth (host `mcp` subcommands + KAS) - not individually verified |
| 3.12.0#27 | fixed | TAB after `/mcp` now shows its `list` sub-command, as it does for `/agent` | not in my lane (TUI/KAS) |
| 3.12.0#28 | fixed | Forms and links from a Power's MCP server reach you during a tool call instead of being cancelled | not in my lane (TUI/KAS) |
| 3.12.0#29 | fixed | `/spec` task runs no longer mark a parent task done while a required sub-task is open | not in my lane (TUI/KAS) |
| 3.12.0#30 | security | On Windows, the notification sound and the background thread-count check now run PowerShell from System32, not | host packaging/updater (Windows or updater) - not verified (Linux static lane) |
| 3.12.0#31 | security | An `@file:` reference or attached file is no longer sent when its path goes through a symlink inside the works | not in my lane (TUI/KAS) |
| 3.12.0#32 | security | User-level MCP servers no longer start in a workspace you have not trusted | KAS lane (host forwards trust only; F4/F7) |
