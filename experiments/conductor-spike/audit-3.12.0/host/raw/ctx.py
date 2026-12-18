#!/usr/bin/env python3
"""ctx.py <regex> [-w N] [-v v1,v2] [-n max] [-u] : hits + context from masked strings."""
import re, sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from lib import lines
a = sys.argv[1:]; w = 100; vers = ['3.1.0', '3.12.0']; mx = 6; pat = None; f = 'kiro-cli.txt'; i = 0
while i < len(a):
    if a[i] == '-w': w = int(a[i+1]); i += 2
    elif a[i] == '-v': vers = a[i+1].split(','); i += 2
    elif a[i] == '-n': mx = int(a[i+1]); i += 2
    elif a[i] == '-u': f = 'unknown-frame.txt'; i += 1
    else: pat = re.compile(a[i]); i += 1
for v in vers:
    hits = []
    for off, s in lines(v, f):
        for m in pat.finditer(s): hits.append((off + m.start(), s[max(0, m.start()-w):m.end()+w]))
    print(f'== {v}: {len(hits)} hits')
    for o, c in hits[:mx]: print(f'  @{o}: {c!r}')
