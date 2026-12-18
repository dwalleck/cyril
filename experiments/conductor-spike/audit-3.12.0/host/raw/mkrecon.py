#!/usr/bin/env python3
"""mkrecon.py - changelog reconciliation table for the 3.12.0 host lane.
Reads feed-lines.txt (`ver#n [type] text`); writes recon.md. Located rows are a hand map;
everything else is classified by rule and says so."""
import re
L = {
 '3.2.0#6': 'LOCATED: Deltas/Subcommands (`acp --agent-engine` help rewrite, raw/help-chain.log)',
 '3.2.0#13': 'LOCATED: Deltas/front door (acp_engine.rs "ignoring unrecognized acp.agentEngine setting" 0->1 at 3.2.0)',
 '3.3.0#3': 'LOCATED: Deltas/Settings (`compaction.autoCompactionThreshold` +3.3.0); relay marshal only from 3.8.1',
 '3.3.0#18': 'host (`chat _ upgrade-agent`); not ACP-visible; not verified',
 '3.4.0#3': 'LOCATED: Memory (rollout `memory_cloud_sync` description, four choices 3.5.0 text) - UI itself is TUI lane',
 '3.4.0#32': 'TUI lane (KIRO_DEFAULT_SETTINGS literal count in host unchanged: 8->9 at 3.2.0, ->7 at 3.6.0)',
 '3.5.0#2': 'LOCATED: Deltas/Settings + Env (`auth.portalUrl` +3.5.0)',
 '3.5.0#3': 'LOCATED: Deltas/Settings (`AuthPortalUrl` 0->3, managed-settings.json 1->2 at 3.5.0)',
 '3.5.0#10': 'LOCATED: Deltas/Env (precedence string "default (managed-settings.json rejected)")',
 '3.5.0#4': 'LOCATED: Deltas/Subcommands (`mcp add --oauth-client-id`)',
 '3.5.0#5': 'LOCATED: Deltas/Subcommands (`mcp idp {setup,show,remove}`)',
 '3.5.0#20': 'LOCATED: Deltas/front door F1 (kas_acp_relay/session_defaults.rs, +3.5.0)',
 '3.5.0#38': 'LOCATED: Deltas/Subcommands (`serve` bearer token 3.5.0, whole command removed 3.6.0)',
 '3.6.0#1': 'LOCATED: Deltas/Settings + front door F8 (`cli_v2.enabled` 0->11, launch/cli_v2_gate.rs)',
 '3.6.0#2': 'LOCATED: Deltas/Env (KIRO_API_KEY precedence note, 10->11)',
 '3.6.0#17': 'LOCATED: Deltas/Env ("...skipping endpoint discovery")',
 '3.6.0#20': 'LOCATED: Deltas/Env (stored login wins over KIRO_API_KEY)',
 '3.6.0#18': 'PARTIAL: Deltas/front door F2 (auto_migrate.rs literals 4/4 unchanged - a call-site change, no string evidence; live lead L3)',
 '3.6.0#31': 'host (launch cleanup); not ACP-visible; not verified',
 '3.6.0#48': 'host (updater); not verified',
 '3.7.0#1': 'KAS lane (`--sandbox-fs-mode` host argv literal exists since 3.2.1; see Deltas/front door F6)',
 '3.8.0#1': 'LOCATED: Memory (`memory_cloud_sync` 100% all users at 3.8.0)',
 '3.8.0#2': 'LOCATED: Memory (`memory_import` 100% all users at 3.8.0)',
 '3.8.1#2': 'LOCATED: Deltas/front door F3 (pointer `/clientCapabilities/_meta/kiro/settings` 0->1 at 3.8.1)',
 '3.9.0#5': 'LOCATED: Deltas/front door F4 (`--workspace-trust=` 0->2 at 3.9.0)',
 '3.9.0#32': 'KAS lane (host only forwards `--workspace-trust=<v>`; F4)',
 '3.9.0#27': 'LOCATED as NOT-HOST: Memory M5 (no host literal; KAS SettingsImporter reads the IDE and CLI settings files)',
 '3.9.0#29': 'LOCATED: Memory (rollout text; `memory_import` already 100% all at 3.8.0 - the fix is KAS-side experiment gating)',
 '3.9.0#23': 'TUI lane (engine restart); host literal "the v3 engine exited..." unchanged',
 '3.10.0#1': 'LOCATED: Deltas/Settings (`chat.mouseCapture` +3.10.0)',
 '3.10.0#15': 'NOT LOCATED: extraction literals (embedded_tui.rs 35/35, runtime_dir.rs 6/6) unchanged 3.9.0->3.10.0; Bun frame sha changed at 3.10.0; live lead L5',
 '3.10.1#2': 'LOCATED: Deltas/Subcommands (`mcp add --oauth-mode client-credentials`, `--oauth-issuer`)',
 '3.10.1#6': 'PARTIAL: Deltas/front door F3 (same marshal as 3.8.1; no distinct new literal)',
 '3.10.2#8': 'host, Windows-only; not verified (Linux binary)',
 '3.10.2#10': 'host (`kiro-cli crew`, hidden, rc 0 on --help); not verified',
 '3.10.3#19': 'NOT LOCATED: Deltas/front door F5 (only new relay literal at 3.10.3 is "dropping an answer to the v3 engine after its stdin closed"); live lead L4',
 '3.10.3#20': 'LOCATED: Deltas/Env (NODE_EXTRA_CA_CERTS 0->1 at 3.10.3 beside NODE_USE_SYSTEM_CA)',
 '3.11.0#2': 'LOCATED: Deltas/Subcommands (`chat --workspace-trust`, launch/workspace_trust.rs +3.11.0)',
 '3.11.0#3': 'LOCATED: Deltas/front door F7 (stderr note "untrusted, so this folder\'s workspace config was not loaded (")',
 '3.11.0#4': 'host (workspace_trust telemetry attr `user_mcp_package_runner`); warning text not searched',
 '3.11.0#5': 'LOCATED: Deltas/front door F7 (refusal text "--workspace-trust=untrusted applies to local sessions only...")',
 '3.11.0#15': 'LOCATED: Deltas/front door F6 (`localSandbox` 0->1, `acp-sandbox-check` 0->1, sandbox.json 8->17 at 3.11.0)',
 '3.11.0#1': 'LOCATED: Deltas/Subcommands (login `--identity-provider` device-code help text)',
 '3.12.0#5': 'LOCATED: Deltas/Subcommands + Rollout (`kiro-cli kmux --help` rc 2 -> rc 0 at 3.12.0; `kmux` 100% all)',
 '3.12.0#6': 'LOCATED: Rollout (`themes_v2` 100% internal only - feed line ahead of the registry for external users)',
 '3.12.0#8': 'TUI lane: KIRO_NO_HYPERLINKS count 0 in every host binary 3.1.0..3.12.0',
 '3.12.0#32': 'KAS lane (host forwards trust only; F4/F7)',
}
out = ['| feed line | type | text (<=110 chars) | location |', '|---|---|---|---|']
stats = {}
for ln in open('feed-lines.txt'):
    ln = ln.rstrip('\n')
    m = re.match(r'(\S+) \[(\w+)\] (.*)', ln)
    if not m: continue
    key, typ, txt = m.groups()
    low = txt.lower()
    if key in L: loc = L[key]
    elif '[v2]' in low: loc = 'V2 engine - skipped (v3-only priority)'
    elif re.search(r'kiro-cli login|whoami|sign-in portal|external idp|builder id|social login|signs you out|sign-in service', low): loc = 'host auth/login path - not ACP-visible; not individually verified'
    elif re.search(r'mcp sign-in|oauth|mcp add|mcp idp|organization sign-in', low): loc = 'MCP OAuth (host `mcp` subcommands + KAS) - not individually verified'
    elif re.search(r'--no-interactive|headless|stream-json|non-interactive', low): loc = 'host headless path (`launch.rs`) - not on the `kiro-cli acp` path; not individually verified'
    elif re.search(r'windows|msi|installer|auto-update|updates? no longer|background updates', low): loc = 'host packaging/updater (Windows or updater) - not verified (Linux static lane)'
    elif re.search(r'kiro-cli settings|kiro-cli diagnostic|kiro-cli issue|cli\.json', low): loc = 'host CLI plumbing - not ACP-visible; not individually verified'
    else: loc = 'not in my lane (TUI/KAS)'
    stats[loc.split(':')[0].split(' -')[0].split(' (')[0]] = stats.get(loc.split(':')[0].split(' -')[0].split(' (')[0], 0) + 1
    out.append(f'| {key} | {typ} | {txt[:110].replace("|","/")} | {loc.replace("|","/")} |')
open('recon.md', 'w').write('\n'.join(out) + '\n')
print(len(out) - 2, stats)
