#!/usr/bin/env python3
"""Per-version initialize diff (leg 0). usage: diff-init.py <ver> <ver> ..."""
import json, sys
def flat(o, p=""):
    out = {}
    if isinstance(o, dict):
        for k, v in o.items(): out.update(flat(v, p + "." + k if p else k))
    elif isinstance(o, list) and all(isinstance(x, str) for x in o):
        for x in o: out[p + "[]=" + x] = True
    elif isinstance(o, list):
        for i, x in enumerate(o): out.update(flat(x, f"{p}[{i}]"))
    else: out[p] = o
    return out
prev = None
for v in sys.argv[1:]:
    recs = [json.loads(l) for l in open(f"kas-init-{v}-callback.jsonl")]
    idx = {i: r for i, r in enumerate(recs)}
    res = next((r for r in recs if r.get("probe") == "init_result"), {})
    f = flat(res.get("result")); f.update({"NOTE:" + m: True for m in res.get("notes_seen") or []}); f.update({"CB:" + m: True for m in res.get("callbacks") or []})
    resline = next(i for i, r in idx.items() if (r.get("msg") or {}).get("id") == 1 and "result" in (r.get("msg") or {}))
    print(f"== {v} agentInfo={res['result'].get('agentInfo')} result_frame=#{resline} lines={len(recs)} notes={res.get('notes_seen')} callbacks={res.get('callbacks')}")
    if prev is not None:
        for k in sorted(set(f) - set(prev)): print("   +", k, "=", json.dumps(f[k])[:200])
        for k in sorted(set(prev) - set(f)): print("   -", k, "=", json.dumps(prev[k])[:200])
        for k in sorted(set(prev) & set(f)):
            if prev[k] != f[k] and not k.startswith("agentInfo") and "logging" not in k: print("   ~", k, json.dumps(prev[k])[:120], "->", json.dumps(f[k])[:120])
    prev = f
