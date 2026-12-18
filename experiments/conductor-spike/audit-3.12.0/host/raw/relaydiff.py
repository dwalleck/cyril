#!/usr/bin/env python3
"""relaydiff.py <verA> <verB> [anchor-regex] [before] [after] : character-level diff of the rodata text around an anchor
(default: the kas_acp_relay message block), with `.rs:<line>` numbers normalised so pure line shifts do not show."""
import re, sys, difflib; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from lib import lines
va, vb = sys.argv[1], sys.argv[2]
anchor = re.compile(sys.argv[3] if len(sys.argv) > 3 else r'kas_acp_relay\.rs:\d+')
before = int(sys.argv[4]) if len(sys.argv) > 4 else 600
after = int(sys.argv[5]) if len(sys.argv) > 5 else 9500
def blob(v):
    hits = [o + m.start() for o, s in lines(v) for m in anchor.finditer(s)]
    hits = [h for h in hits if h > 50_000_000] or hits
    a, b = min(hits) - before, min(hits) + after
    out = []
    for o, s in lines(v):
        if o + len(s) >= a and o <= b: out.append(s[max(0, a - o):max(0, b - o)])
    return re.sub(r'\.rs:\d+', '.rs:N', '\n'.join(out))
A, B = blob(va), blob(vb)
sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal': continue
    d, n = A[i1:i2], B[j1:j2]
    if len(d) < 4 and len(n) < 4: continue
    ctx = A[max(0, i1 - 40):i1].replace('\n', '|')
    print(f'[{tag}] after …{ctx!r}\n    - {d!r}\n    + {n!r}')
