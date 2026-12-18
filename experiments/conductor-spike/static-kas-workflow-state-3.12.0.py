#!/usr/bin/env python3
"""Extract the workflow run/node state zod block from KAS carves and diff its key sets stepwise.

    python3 -I static-kas-workflow-state-3.12.0.py OUTDIR VER [VER ...]

The block ends at the `="WorkflowNotFoundError"` constant (run state, list-row and step-context
schemas sit immediately before it); BEFORE chars (default 9000) before that anchor are written to
OUTDIR/state-<ver>.js. Prints `key:<zod head>` pairs added/removed between adjacent versions with
the zod variable prefix normalised. Executes nothing from Kiro.
"""
import os, re, sys
from pathlib import Path
K = Path(os.path.expanduser('~/.local/share/kiro-research/kas-carves'))
REL = 'node_modules/@kiro/agent/dist/server/acp-server.js'
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); vers = sys.argv[2:]; BEFORE = 9000
keys = {}
for v in vers:
    s = (K / v / REL).read_text(encoding='utf-8', errors='replace')
    e = s.find('="WorkflowNotFoundError"')
    blk = s[e - BEFORE:e + 400]; (out / f'state-{v}.js').write_text(blk)
    ks = set()
    for m in re.finditer(r'([A-Za-z_]\w*):([A-Za-z_$][\w$]*)((?:\.[a-z]+\((?:"[^"]*"|\[[^\]]*\]|!0|!1|[\w$]*)?)*)', blk):
        ks.add(m.group(1) + ':' + re.sub(r'^[A-Za-z_$][\w$]*', 'Z', m.group(2)) + re.sub(r'\b[A-Za-z_$][\w$]{0,3}\b(?=\))', '$', m.group(3)))
    keys[v] = ks; print(v, e, len(ks))
for a, b in zip(vers, vers[1:]):
    add = sorted(keys[b] - keys[a]); rem = sorted(keys[a] - keys[b])
    if add or rem: print(f'## {a}->{b}\n  + {add}\n  - {rem}')
