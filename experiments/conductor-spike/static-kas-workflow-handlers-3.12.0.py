#!/usr/bin/env python3
"""Extract each `_kiro/workflow/<m>` request handler body from N KAS carves and diff adjacent versions.

    python3 -I static-kas-workflow-handlers-3.12.0.py OUTDIR VER [VER ...]

Relies on esbuild keepNames (KAS >= 0.66.91): a handler is
`"_kiro/workflow/<m>":a(async l=>{...},"_kiro/workflow/<m>")`, so the body is the text
between the opening key and the closing label. Writes OUTDIR/<ver>/<m>.js and prints, per
adjacent version pair, the handlers whose identifier-normalised token stream changed
(short minified identifiers collapse to `$`), with the changed runs. Executes nothing from Kiro.
"""
import difflib, os, re, sys
from pathlib import Path
K = Path(os.path.expanduser('~/.local/share/kiro-research/kas-carves'))
REL = 'node_modules/@kiro/agent/dist/server/acp-server.js'
out = Path(sys.argv[1]); vers = sys.argv[2:]
tok = re.compile(r'"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'|`(?:[^`\\]|\\.)*`|[A-Za-z0-9_$]+|\s+|.')
key = lambda t: '$' if re.fullmatch(r'[a-z_$][A-Za-z0-9_$]{0,3}|[A-Z][A-Za-z0-9$]{0,3}', t) else t
bodies = {}
for v in vers:
    s = (K / v / REL).read_text(encoding='utf-8', errors='replace')
    d = out / v; d.mkdir(parents=True, exist_ok=True); bodies[v] = {}
    for m in sorted(set(re.findall(r'"(_kiro/workflow/[A-Za-z_]+)":a\(', s))):
        i = s.find(f'"{m}":a('); j = s.find(f'}},"{m}")', i)
        if i < 0 or j < 0: print(v, m, 'UNBOUNDED'); continue
        b = s[i:j]; bodies[v][m] = b; (d / (m.rsplit('/', 1)[1] + '.js')).write_text(b)
    print(v, {m.rsplit('/', 1)[1]: len(b) for m, b in bodies[v].items()})
for a, b in zip(vers, vers[1:]):
    for m in sorted(set(bodies[a]) | set(bodies[b])):
        x, y = bodies[a].get(m), bodies[b].get(m)
        if x is None or y is None: print(f'## {a}->{b} {m}: {"ADDED" if x is None else "REMOVED"}'); continue
        ot, nt = tok.findall(x), tok.findall(y)
        sm = difflib.SequenceMatcher(None, [key(t) for t in ot], [key(t) for t in nt], autojunk=False)
        ops = [o for o in sm.get_opcodes() if o[0] != 'equal']
        if not ops: continue
        print(f'## {a}->{b} {m}: {len(ops)} changed runs')
        for tag, i1, i2, j1, j2 in ops:
            print(f'  [{tag}] …{"".join(ot[max(0, i1 - 10):i1])[-120:]} ‹-{"".join(ot[i1:i2])[:1200]}› ‹+{"".join(nt[j1:j2])[:2500]}› {"".join(ot[i2:i2 + 10])[:120]}…')
