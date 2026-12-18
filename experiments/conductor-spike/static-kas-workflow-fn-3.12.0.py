#!/usr/bin/env python3
"""Bisect named functions/methods across KAS carves by their esbuild keepNames label (trap 37).

    python3 -I static-kas-workflow-fn-3.12.0.py [--show VER] [--max N] LABEL [LABEL ...] [-- VER ...]

A top-level function is `function X(...){...}a(X,"LABEL")`; a class method is `LABEL(args){...}`
(async/static prefixes allowed) and an arrow is `a((...)=>{...},"LABEL")` / `LABEL=a(...)`. For each
LABEL finds the body in every carve (function form first, then method form), normalises short
minified identifiers to `$`, and prints the versions where the normalised body changes together
with the changed token runs. `--show VER` prints the raw body in that carve (first N chars).
Default versions: the twelve distinct KAS bundles 3.1.0..3.12.0. Executes nothing from Kiro.
"""
import difflib, os, re, sys
from pathlib import Path
K = Path(os.path.expanduser('~/.local/share/kiro-research/kas-carves'))
REL = 'node_modules/@kiro/agent/dist/server/acp-server.js'
args = sys.argv[1:]; show = None; mx = 4000
vers = ['3.1.0', '3.2.0', '3.2.1', '3.4.0', '3.5.0', '3.6.0', '3.6.2', '3.7.1', '3.9.0', '3.10.0', '3.10.3', '3.12.0']
if '--' in args: i = args.index('--'); vers = args[i + 1:]; args = args[:i]
while args and args[0].startswith('--'):
    if args[0] == '--show': show = args[1]
    if args[0] == '--max': mx = int(args[1])
    args = args[2:]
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
        if c == '`':
            j = i + 1; td = 0
            while j < n:
                if s[j] == '\\': j += 2; continue
                if s.startswith('${', j): td += 1; j += 2; continue
                if td and s[j] == '}': td -= 1; j += 1; continue
                if not td and s[j] == '`': break
                j += 1
            i = j + 1; continue
        if c in '{[(': depth += 1
        elif c in '}])':
            depth -= 1
            if depth == 0: return i + 1
        i += 1
    return n
def body(s, label):
    m = re.search(r'\ba\(([A-Za-z_$][\w$]*),"%s"\)' % re.escape(label), s)
    if m:
        ds = [d for d in re.finditer(r'(?:async )?function\*? ?%s\(' % re.escape(m.group(1)), s) if d.start() < m.start()]
        if ds:
            d = ds[-1]  # nearest definition before the label (minified names repeat across bundled libraries)
            p = s.find('(', d.start()); e = balanced(s, p); b = s.find('{', e); return s[d.start():balanced(s, b)]
    best = None
    for d in re.finditer(r'(?<![\w$.])(?:async |static |get |set )*%s\(' % re.escape(label), s):
        p = d.end() - 1; e = balanced(s, p)
        if s[e:e + 1] == '{':
            t = s[d.start():balanced(s, e)]
            if best is None or len(t) > len(best): best = t
    if best: return best
    j = s.find(',"%s")' % label)
    if j > 0:
        i = s.rfind('a(', max(0, j - 20000), j)
        # walk candidates backwards until the balanced call ends at the label
        while i >= 0:
            if balanced(s, i + 1) == j + len(label) + 4: return s[i:j + len(label) + 4]
            i = s.rfind('a(', max(0, j - 20000), i)
    return None
tok = re.compile(r'"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'|`(?:[^`\\]|\\.)*`|[A-Za-z0-9_$]+|\s+|.')
key = lambda t: '$' if re.fullmatch(r'[a-z_$][A-Za-z0-9_$]{0,3}|[A-Z][A-Za-z0-9$]{0,3}', t) else (re.sub(r'\$\{[^}]{0,40}\}', '${}', t) if t[:1] == '`' else t)
texts = {v: (K / v / REL).read_text(encoding='utf-8', errors='replace') for v in vers}
for label in args:
    bs = {v: body(texts[v], label) for v in vers}
    print(f'### {label}: ' + ' '.join(f'{v}={len(b) if b else "ABSENT"}' for v, b in bs.items()))
    if show: print((bs.get(show) or 'ABSENT')[:mx])
    for a, b in zip(vers, vers[1:]):
        x, y = bs[a], bs[b]
        if x is None or y is None:
            if (x is None) != (y is None): print(f'  ## {a}->{b}: {"ADDED" if x is None else "REMOVED"}')
            continue
        ot, nt = tok.findall(x), tok.findall(y)
        sm = difflib.SequenceMatcher(None, [key(t) for t in ot], [key(t) for t in nt], autojunk=False)
        ops = [o for o in sm.get_opcodes() if o[0] != 'equal']
        if not ops: continue
        print(f'  ## {a}->{b}: {len(ops)} changed runs')
        for tag, i1, i2, j1, j2 in ops[:40]:
            print(f'    [{tag}] …{"".join(ot[max(0, i1 - 10):i1])[-100:]} ‹-{"".join(ot[i1:i2])[:900]}› ‹+{"".join(nt[j1:j2])[:1800]}› {"".join(ot[i2:i2 + 8])[:80]}…')
