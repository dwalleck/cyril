#!/usr/bin/env python3
"""Bisect the workflow model tools (run_workflow, update_workflow, save_workflow_definition, inspect_workflow,
send_message) across KAS carves: tool-id set, and for each tool the zod keys and value-position string literals (>= 40 chars) in the
WINDOW chars before its class label (`static{a(this,"<Class>")}`), which is where esbuild places the
tool's description and schema constants.

    python3 -I static-kas-workflow-tools-3.12.0.py OUTDIR VER [VER ...]

Writes OUTDIR/<Class>-<ver>.txt (raw window) and prints added/removed zod keys and literals between
adjacent versions. Executes nothing from Kiro.
"""
import os, re, sys
from pathlib import Path
K = Path(os.path.expanduser('~/.local/share/kiro-research/kas-carves'))
REL = 'node_modules/@kiro/agent/dist/server/acp-server.js'
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); vers = sys.argv[2:]; WINDOW = 9000
CLASSES = ['RunWorkflowTool', 'UpdateWorkflowTool', 'SaveWorkflowDefinitionTool', 'InspectWorkflowTool', 'SendMessageTool']
ids = {}; feats = {c: {} for c in CLASSES}
for v in vers:
    s = (K / v / REL).read_text(encoding='utf-8', errors='replace')
    ids[v] = set(re.findall(r'static id="([a-z_]+)"', s))
    for c in CLASSES:
        i = s.find(f'static{{a(this,"{c}")}}')
        if i < 0: feats[c][v] = None; continue
        w = s[max(0, i - WINDOW):i + 600]; (out / f'{c}-{v}.txt').write_text(w)
        keys = set(re.findall(r'([A-Za-z_]\w*):[A-Za-z_$][\w$]*\.(?:string|number|boolean|enum|array|object|record|literal|union|unknown)\(', w))
        lits = {t for t in re.findall(r'(?<=[:,(=\[])"(?:[^"\\\n]|\\.){40,}"(?=[,)}\]])', w)}  # only literals in value position
        feats[c][v] = (keys, lits)
print('tool ids', {v: len(x) for v, x in ids.items()})
for a, b in zip(vers, vers[1:]):
    if ids[a] != ids[b]: print(f'## ids {a}->{b} + {sorted(ids[b] - ids[a])} - {sorted(ids[a] - ids[b])}')
    for c in CLASSES:
        x, y = feats[c][a], feats[c][b]
        if x is None or y is None:
            if (x is None) != (y is None): print(f'## {c} {a}->{b}: {"ADDED" if x is None else "REMOVED"}')
            continue
        if x[0] != y[0]: print(f'## {c} {a}->{b} keys + {sorted(y[0] - x[0])} - {sorted(x[0] - y[0])}')
        for t in sorted(y[1] - x[1]): print(f'## {c} {a}->{b} +lit {t[:700]}')
        for t in sorted(x[1] - y[1]): print(f'## {c} {a}->{b} -lit {t[:700]}')
