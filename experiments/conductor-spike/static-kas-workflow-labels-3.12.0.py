#!/usr/bin/env python3
"""Stepwise set diff of esbuild keepNames labels and workflow-flavoured string literals across KAS carves (traps 3, 37).

    python3 -I static-kas-workflow-labels-3.12.0.py OUTDIR VER [VER ...]

Per carve collects
  * keepNames labels: `a(fn,"label")` and `},"label")`,
  * double-quoted and template string literals that mention workflow vocabulary
    (workflow|recipe|wake|repeat|iteration|goal|watch|step|creator|parent session|credits).
For each adjacent pair writes OUTDIR/labels-<a>-<b>.txt (added/removed labels, each added label
flagged `W` when the 3000 chars around its first occurrence mention "workflow" >= 3 times) and
OUTDIR/strings-<a>-<b>.txt (added/removed literals with identifiers inside `${}` collapsed).
Executes nothing from Kiro.
"""
import os, re, sys
from pathlib import Path
K = Path(os.path.expanduser('~/.local/share/kiro-research/kas-carves'))
REL = 'node_modules/@kiro/agent/dist/server/acp-server.js'
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); vers = sys.argv[2:]
LAB = re.compile(r'(?:\ba\([A-Za-z0-9_$]+|\}),"([A-Za-z_$][A-Za-z0-9_$./ -]{2,80})"\)')
STR = re.compile(r'"(?:[^"\\\n]|\\.){6,4000}"|`(?:[^`\\]|\\.){6,6000}`')
VOC = re.compile(r'workflow|recipe|\bwake|repeat|iteration|\bgoal\b|watch|\bstep\b|creator|parent session|credits', re.I)
norm = lambda t: re.sub(r'\$\{[^}]{0,60}\}', '${}', t)
data = {}
for v in vers:
    s = (K / v / REL).read_text(encoding='utf-8', errors='replace')
    labs = {}
    for m in LAB.finditer(s): labs.setdefault(m.group(1), m.start())
    strs = {}
    for m in STR.finditer(s):
        t = m.group(0)
        if VOC.search(t): strs.setdefault(norm(t), m.start())
    data[v] = (s, labs, strs); print(v, len(labs), 'labels', len(strs), 'strings')
for a, b in zip(vers, vers[1:]):
    sa, la, ta = data[a]; sb, lb, tb = data[b]
    with open(out / f'labels-{a}-{b}.txt', 'w') as f:
        for k in sorted(set(lb) - set(la), key=lambda k: lb[k]):
            w = sb[max(0, lb[k] - 1500):lb[k] + 1500].lower().count('workflow')
            f.write(f'+ {"W" if w >= 3 else " "} {k} @{lb[k]}\n')
        for k in sorted(set(la) - set(lb), key=lambda k: la[k]):
            w = sa[max(0, la[k] - 1500):la[k] + 1500].lower().count('workflow')
            f.write(f'- {"W" if w >= 3 else " "} {k} @{la[k]}\n')
    with open(out / f'strings-{a}-{b}.txt', 'w') as f:
        for k in sorted(set(tb) - set(ta), key=lambda k: tb[k]): f.write(f'+ @{tb[k]} {k[:1500]}\n')
        for k in sorted(set(ta) - set(tb), key=lambda k: ta[k]): f.write(f'- @{ta[k]} {k[:1500]}\n')
