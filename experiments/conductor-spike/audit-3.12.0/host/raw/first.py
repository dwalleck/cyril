#!/usr/bin/env python3
"""first.py [-u] lit... : substring count of each literal in all 20 host binaries (masked) + versions where it changes. -u = count in the 3.7.1+ 'unknown' frame instead."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from lib import VERS, text, R
a = sys.argv[1:]; f = 'kiro-cli.txt'
if a[:1] == ['-u']: f = 'unknown-frame.txt'; a = a[1:]
vs = [v for v in VERS if (R / v / f).exists()]
for lit in a:
    c = [text(v, f).count(lit) for v in vs]
    ch = [f'{vs[i]}:{c[i-1]}->{c[i]}' for i in range(1, len(c)) if c[i] != c[i-1]]
    print(f'{lit!r}: [{vs[0]}={c[0]} .. {vs[-1]}={c[-1]}] changes: {ch or "none"}')
