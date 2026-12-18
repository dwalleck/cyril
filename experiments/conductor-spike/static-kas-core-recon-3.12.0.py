#!/usr/bin/env python3
"""static-kas-core-recon-3.12.0.py - one changelog-reconciliation row per feed line (trap 45).

    python3 -I static-kas-core-recon-3.12.0.py <audit-dir>   # prints a markdown table

First matching rule wins. A rule either points at a section of the kas-core FINDINGS or says
which lane owns the line. Lines no rule claims are "not in my lane (TUI/host)".
"""
import json, re, sys, pathlib
VERS = '3.2.0 3.2.1 3.3.0 3.4.0 3.5.0 3.6.0 3.6.1 3.6.2 3.7.0 3.7.1 3.8.0 3.8.1 3.8.2 3.9.0 3.10.0 3.10.1 3.10.2 3.10.3 3.11.0 3.11.1 3.12.0'.split()
R = [
 (r'^\[V2\]', 'not in my lane (v2 engine, out of scope)'),
 (r'four memory choices', 'Memory 3 (`kiroAgent.memory` four values, .111)'),
 (r'three memory choices|sync memories', 'Memory 3 + 5 (sync = `cloudMemory`; "three choices" not a KAS concept, TUI lane)'),
 (r'imports and exports memories', 'Memory 4 (import/export routes .95; usage = pre-existing `usage` field)'),
 (r'import and export work for every user', 'Memory 1 (`isMemoryImportEnabled` removed @.153)'),
 (r'memory sync choice made in the Kiro IDE', 'Memory 3 (settings importer + file watch on `kiro-agent.json`); mechanism not bisected'),
 (r'KIRO_DEFAULT_SETTINGS', 'not in my lane (0 hits in KAS; host/TUI)'),
 (r'/memories', 'not in my lane (TUI panel)'),
 (r'rewrite a tool call|answer a tool call', 'Deltas/Other (hooks: `updatedInput`, `PermissionRequest`, .111)'),
 (r'SubagentStop hooks can ask', 'Deltas/Other (`SubagentStop`, literal first @.111)'),
 (r'UserPromptSubmit', 'Deltas/Other (`UserPromptBlockedError` @.145); exit-code detail not traced'),
 (r'postToolUse` hooks can report', 'Deltas/Other (`additionalContext` 7 -> 13 @.168)'),
 (r'session_type', 'Deltas/Other (`session_type` 2 -> 14 @.176)'),
 (r'hooks\.json|Agent Plugin', 'Deltas/Other (`hooks.json` 0 -> 8 @.153); plugin loader otherwise not traced'),
 (r'[Hh]ook', 'KAS-side hooks; not individually traced (see Deltas/Other hooks rows)'),
 (r'workspace-trust|[Uu]ntrusted|not trusted', 'Deltas/Other (workspace trust argv, .127) + lead L6; this specific behaviour not traced'),
 (r'compaction threshold|context usage threshold', 'Deltas/Models (`settings.compaction.autoCompactionThreshold`, pre-existing key)'),
 (r'applies the compaction and tool search settings', 'Deltas/Models (compaction row): launcher marshalling, host lane owns the Rust side'),
 (r'/recap|enableSessionRecap', 'Deltas/Routes (`_kiro/session/recap`, .127); trigger-on-focus-loss is TUI'),
 (r'background jobs', 'Deltas/Routes (`_kiro/job/moveToBackground`; `background_execution` flag removed @.168) + lead L5'),
 (r'answers `initialize` correctly', 'Deltas/Models (`protocolVersion` constant 1 @.168); image-`uri` half not traced'),
 (r'Approve for me', 'Deltas/Models (configOption "Approve for me" .102, capability `approveForMeOption`)'),
 (r'/review|Kiro Review', 'Deltas/Routes (`_kiro/codeReview/*` .145) + configOption "Kiro reviewer"'),
 (r'OAuth client secret', 'Deltas/Routes (`_kiro/mcp/oauth/{setClientSecret,clearClientSecret}` .145)'),
 (r'Organization sign-in for MCP|mcp idp', 'Deltas/Routes (`_kiro/mcp/identityProvider/*` .111)'),
 (r'MCP App views', 'Deltas/Routes (`_kiro/mcp/callTool`, `cancelCallTool`, capability `mcpApps`)'),
 (r'requestTimeout|fail after a long silence', 'Deltas/Env (`KIRO_MCP_IDLE_LIMIT_MS` @.176; `requestTimeout` 44 -> 61 @.176)'),
 (r'question or MCP input request that arrives while a session loads|Forms and links from a Power', 'Deltas/Routes (elicitation relay `_kiro/mcp/elicitation/{pending,respond}`); fix itself not traced'),
 (r'serve` requires the bearer token', 'Deltas/Env (`ACP_WS_AUTH_TOKEN` .111)'),
 (r'kiro-cli acp', 'host lane (Rust launcher for `acp`); KAS side not traced'),
 (r'Redesigned `/model` picker', 'Unreleased/dark (`model_picker` flag, `modelPicker*` settings .145); picker UI is TUI'),
 (r'fallback', 'KAS-side model fallback; flags unchanged (`model_fallback_*` true = true); not traced further'),
 (r'[Ss]andbox', 'KAS-side sandbox: flags `sandbox_org_settings` / `sandbox_unified_rules` true @.145; internals not traced'),
 (r'[Ww]orkflow|/spec|[Ss]pec |/goal|publish-pr', 'not in my lane (workflow / spec lane)'),
 (r'MCP|mcp\.json', 'KAS-side MCP; not individually traced in this lane'),
 (r'[Cc]loud|VPC', 'KAS-side remote/cloud sessions; out of this lane\'s traced scope'),
 (r'[Ss]kill', 'KAS-side skills loader; not traced (`.agents` literal 95 -> 105)'),
 (r'compaction|[Cc]ompact|too large for the model|context window', 'KAS-side compaction; only the settings/flag surface traced (Deltas/Models, Flags)'),
 (r'subagent|sub-agent|invoke_sub_agent', 'KAS-side sub-agents; not traced (capability `subagentSessions` @.127 noted in Models)'),
 (r'permission|[Aa]pproval|allowlist|toolsSettings|deny', 'KAS-side permissions; not traced (presets routes noted in Deltas/Routes)'),
 (r'login|[Ss]ign-in|whoami|logout|KIRO_API_KEY|token|IdP|identity provider', 'host lane (auth); KAS auth modes in Deltas/Env argv note'),
 (r'file_search|[Ss]earch tools|grep_search|knowledge|shell command|Shell commands|file read|symlink|recursive delete|PowerShell command', 'KAS-side tools; not traced in this lane'),
 (r'steering|file://|resources|@file|attachment|[Ii]mage', 'KAS-side context assembly; not traced in this lane'),
]
RC = [(re.compile(p), w) for p, w in R]
def main(d):
    d = pathlib.Path(d); n = 0
    print('| ver | type | feed line | where |'); print('|---|---|---|---|')
    for v in VERS:
        doc = json.load(open(d / f'feed-{v}.json'))
        ents = doc.get('entries', doc) if isinstance(doc, dict) else doc
        e = [x for x in ents if x.get('version') == v]
        for c in (e[0].get('changes', []) if e else []):
            t = (c.get('description') or c.get('title') or '').replace('|', '\\|').replace('\n', ' ')
            where = next((w for rx, w in RC if rx.search(t)), 'not in my lane (TUI/host)')
            n += 1
            print(f"| {v} | {c.get('type','?')} | {t[:120]}{'...' if len(t) > 120 else ''} | {where} |")
    print(f'\n{n} feed lines, one row each.')
if __name__ == '__main__':
    main(sys.argv[1])
