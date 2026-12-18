#!/usr/bin/env python3
"""ctx.py <ver> <needle> [before] [after] [max] -- context extractor over a KAS carve (static read only)."""
import sys, os
v, needle = sys.argv[1], sys.argv[2]
b = int(sys.argv[3]) if len(sys.argv) > 3 else 200
a = int(sys.argv[4]) if len(sys.argv) > 4 else 400
mx = int(sys.argv[5]) if len(sys.argv) > 5 else 8
s = open(os.path.expanduser(f"~/.local/share/kiro-research/kas-carves/{v}/node_modules/@kiro/agent/dist/server/acp-server.js"), errors="replace").read()
i = 0; n = 0
print(f"## {v} count({needle!r}) = {s.count(needle)}")
while n < mx:
    i = s.find(needle, i)
    if i < 0: break
    print(f"--- @{i}: " + s[max(0, i - b): i + a].replace("\n", "\\n")); i += len(needle); n += 1
