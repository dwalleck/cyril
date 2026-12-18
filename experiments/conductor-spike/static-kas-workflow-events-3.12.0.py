#!/usr/bin/env python3
"""Extract every workflow lifecycle emit payload (`kind:"<k>",payload:<expr>`) from KAS carves and diff stepwise.

    python3 -I static-kas-workflow-events-3.12.0.py OUTDIR VER [VER ...]

For each occurrence takes the balanced object literal after `payload:` (or 300 chars when the
payload is an expression), collapses short minified identifiers to `$`, and writes
OUTDIR/events-<ver>.txt (`kind<TAB>normalised payload`, with the raw text in events-raw-<ver>.txt).
Prints the normalised rows added/removed between adjacent versions. Spread emit sites (`...f(state)`)
stay visible as `...$($)`; read the spread function separately (trap 41). Executes nothing from Kiro.
"""
import os, re, sys
from pathlib import Path
K = Path(os.path.expanduser('~/.local/share/kiro-research/kas-carves'))
REL = 'node_modules/@kiro/agent/dist/server/acp-server.js'
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); vers = sys.argv[2:]
def balanced(s, start):
    depth = 0; i = start; n = len(s)
    while i < n:
        c = s[i]
        if c in '"\'':
            j = i + 1
            while j < n and s[j] != c:
                if s[j] == '\\': j += 1
                j += 1
            i = j + 1; continue
        if c in '{[(': depth += 1
        elif c in '}])':
            depth -= 1
            if depth == 0: return i + 1
        i += 1
    return n
norm = lambda t: re.sub(r'(?<![.\w$"])[A-Za-z_$][\w$]{0,3}(?![\w$":])', '$', t)
rows = {}
for v in vers:
    s = (K / v / REL).read_text(encoding='utf-8', errors='replace'); r = []; raw = []
    for m in re.finditer(r'kind:"([a-z_]+)",payload:', s):
        j = m.end(); t = s[j:balanced(s, j)] if s[j] == '{' else s[j:j + 300]
        r.append(m.group(1) + '\t' + norm(t)); raw.append(f'@{m.start()} {m.group(1)}\t{t}')
    rows[v] = r; (out / f'events-{v}.txt').write_text('\n'.join(r) + '\n'); (out / f'events-raw-{v}.txt').write_text('\n'.join(raw) + '\n')
    print(v, len(r), 'emit sites', sorted({x.split(chr(9))[0] for x in r}))
for a, b in zip(vers, vers[1:]):
    A, B = set(rows[a]), set(rows[b])
    if A != B:
        print(f'## {a}->{b}')
        for x in sorted(B - A): print('  +', x[:1500])
        for x in sorted(A - B): print('  -', x[:1500])
