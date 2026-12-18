#!/usr/bin/env python3
"""Order-independent statement multiset diff of KAS carves, filtered to workflow vocabulary (traps 2, 3, 37).

    python3 -I static-kas-workflow-stmts-3.12.0.py OUTDIR VER [VER ...]

Lexes each bundle with static-kas-bundle-diff-2.31.1.py, splits into statements after ; { },
normalises minifier-renameable identifiers to `$` (property names, object keys, keywords and
string contents survive) and counts each normalised statement. For adjacent versions writes
OUTDIR/stmts-<a>-<b>.txt: `+N`/`-N` rows (count delta, raw example) for statements whose raw text
matches the workflow vocabulary. A multiset is immune to module reordering (0.66.145 moved the
state schema ~1.5 MB earlier in the file), which a positional diff reports as one giant hunk.
keepNames label statements (`$($,"name")`) are dropped: they carry no behaviour. Executes nothing.
"""
import importlib.util, os, re, sys
from collections import Counter
from pathlib import Path
here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('bd', here / 'static-kas-bundle-diff-2.31.1.py')
bd = importlib.util.module_from_spec(spec); spec.loader.exec_module(bd)
K = Path(os.path.expanduser('~/.local/share/kiro-research/kas-carves'))
REL = 'node_modules/@kiro/agent/dist/server/acp-server.js'
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); vers = sys.argv[2:]
VOC = re.compile(r'workflow|recipe|wake|repeat|iteration|\bgoal|watch|creator|parentSession|launchChain|stepSession|run_complete|node_|extendRepeat|consentRound|memoryConfig|planApproval|plan_approval|replace_remaining|runLabel|capturedOutput|appliedPlanFeedback|stopInitiator|markedDone|notOfferedModel|sessionTools|generated://|bundled://', re.I)
LABEL = re.compile(r'^(?:\$\(\$,"[^"]*"\)[;,]?)+$')
data = {}
for v in vers:
    raw, norm = bd.render(bd.lex((K / v / REL).read_text(encoding='utf-8', errors='replace')))
    c = Counter(); ex = {}
    for r, n in zip(raw, norm):
        if LABEL.match(n): continue
        n = re.sub(r'\$\(\$,"[A-Za-z_$][\w$]*"\)', '', n)  # strip inline keepNames labels
        c[n] += 1; ex.setdefault(n, r)
    data[v] = (c, ex); print(v, len(raw), 'statements', len(c), 'distinct', flush=True)
for a, b in zip(vers, vers[1:]):
    (ca, ea), (cb, eb) = data[a], data[b]; rows = []
    for n in set(ca) | set(cb):
        d = cb.get(n, 0) - ca.get(n, 0)
        if d == 0: continue
        r = (eb if d > 0 else ea)[n]
        if VOC.search(r): rows.append((('+' if d > 0 else '-'), abs(d), r))
    rows.sort(key=lambda x: (x[0], x[2]))
    (out / f'stmts-{a}-{b}.txt').write_text('\n'.join(f'{s}{d} {r[:2500]}' for s, d, r in rows) + '\n')
    print(a, b, len(rows), 'rows')
