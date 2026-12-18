#!/usr/bin/env python3
"""Lexer-exact stepwise set diff of workflow-flavoured string/template chunks across KAS carves (trap 3).

    python3 -I static-kas-workflow-strings-3.12.0.py OUTDIR VER [VER ...]

Uses the lexer of static-kas-bundle-diff-2.31.1.py, so quotes pair correctly and template
chunks exclude their `${}` expressions (rename-proof). Keeps chunks >= 8 chars that mention
workflow vocabulary; writes OUTDIR/strings-<a>-<b>.txt with `+`/`-` rows ordered by offset
rank, and OUTDIR/all-<ver>.txt. Executes nothing from Kiro.
"""
import importlib.util, os, re, sys
from pathlib import Path
here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('bd', here / 'static-kas-bundle-diff-2.31.1.py')
bd = importlib.util.module_from_spec(spec); spec.loader.exec_module(bd)
K = Path(os.path.expanduser('~/.local/share/kiro-research/kas-carves'))
REL = 'node_modules/@kiro/agent/dist/server/acp-server.js'
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); vers = sys.argv[2:]
VOC = re.compile(sys.argv[0] and r'workflow|recipe|\bwake|repeat|iteration|\bgoal\b|watch|\bstep|creator|parent session|credits|run_complete|node_|extendRepeat|consentRound|memoryConfig', re.I)
data = {}
for v in vers:
    toks = bd.lex((K / v / REL).read_text(encoding='utf-8', errors='replace'))
    d = {}
    for n, (kind, t) in enumerate(toks):
        if kind in ('str', 'tpl') and len(t) >= 8 and VOC.search(t): d.setdefault(t, n)
    data[v] = d; (out / f'all-{v}.txt').write_text('\n'.join(sorted(d)) + '\n'); print(v, len(d), flush=True)
for a, b in zip(vers, vers[1:]):
    A, B = data[a], data[b]
    with open(out / f'strings-{a}-{b}.txt', 'w') as f:
        for k in sorted(set(B) - set(A), key=lambda k: B[k]): f.write(f'+ #{B[k]} {k[:3000]}\n')
        for k in sorted(set(A) - set(B), key=lambda k: A[k]): f.write(f'- #{A[k]} {k[:3000]}\n')
