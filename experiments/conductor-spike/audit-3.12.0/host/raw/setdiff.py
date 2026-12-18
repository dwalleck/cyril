#!/usr/bin/env python3
"""setdiff.py <regex> : vocabulary-set diff (trap 3) of regex matches across all versions; prints 3.1.0 size, per-version +/-, final size."""
import re, sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from lib import VERS, text
pat = re.compile(sys.argv[1]); prev = None
for v in VERS:
    s = set(m.group(0) for m in pat.finditer(text(v)))
    if prev is None: print(v, len(s))
    else:
        a, r = sorted(s - prev), sorted(prev - s)
        if a or r: print(v, len(s), '+', a, '-', r)
    prev = s
print('FINAL', len(prev))
if len(sys.argv) > 2: print(sorted(prev))
