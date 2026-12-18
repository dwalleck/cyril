#!/usr/bin/env python3
"""cmp-summary.py <old.jsonl> <new.jsonl> -- side-by-side of the driver's result records."""
import json, sys
def res(p): return [json.loads(l) for l in open(p) if '"probe": "result"' in l][-1]
o, n = res(sys.argv[1]), res(sys.argv[2])
def w(k, a, b):
    a, b = json.dumps(a, sort_keys=True), json.dumps(b, sort_keys=True)
    if a == b: print(f"= {k}: {a[:230]}")
    else: print(f"~ {k}\n    OLD {a[:700]}\n    NEW {b[:700]}")
for k in ("init", "elapsed_s", "turns", "pre_session", "sessionCapabilities", "config_option_ids", "config_option_shapes", "callbacks", "info_kinds", "note_methods", "p4_file_written", "reload", "auth_events", "token_secs_left_at_end", "kiro_log_lines_copied"):
    w(k, o.get(k), n.get(k))
for sect in ("methods_called", "ext_method_census"):
    ks = list(dict.fromkeys(list(o.get(sect, {})) + list(n.get(sect, {}))))
    print("##", sect)
    for k in ks: w(k, o.get(sect, {}).get(k), n.get(sect, {}).get(k))
print("## permissions")
for i, (a, b) in enumerate(zip(o.get("permissions") or [], n.get("permissions") or [])): w(f"perm{i}", a, b)
print(len(o.get("permissions") or []), len(n.get("permissions") or []))
