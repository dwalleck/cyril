#!/usr/bin/env python3
"""fi.py <capture.jsonl> <needle> [max] -- 0-based frame indexes whose JSON contains needle (citation helper)."""
import sys, json
mx = int(sys.argv[3]) if len(sys.argv) > 3 else 4
hits = [(i, l) for i, l in enumerate(open(sys.argv[1])) if sys.argv[2] in l]
out = []
for i, l in hits[:mx]:
    try:
        r = json.loads(l); m = r.get("msg") or {}
        out.append(f"#{i}[{r.get('tag') or r.get('probe')}|{m.get('method') or ('res' if 'result' in m else 'err' if 'error' in m else '')}]")
    except Exception: out.append(f"#{i}")
print(f"{sys.argv[1]} {sys.argv[2]!r} n={len(hits)}:", " ".join(out))
