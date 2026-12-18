#!/usr/bin/env python3
"""KAS bootstrap argv + env vocabulary per carve (3.12.0 audit, host lane): what a host can inject into `node acp-server.js`
without touching a frame. Finds the keepNames-labelled `getCliArg` helper, lists every `getCliArg("<name>")` (= `--<name>=<value>`),
the standalone flag literals read by `readWorkspaceTrustCliArg`, and every `process.env.X` in the bootstrap tail (from the helper to EOF).
usage: python3 -I static-host-kasargv-3.12.0.py <ver> [<ver> ...]   (diffs consecutive versions)"""
import os, re, sys
KC = os.path.expanduser('~/.local/share/kiro-research/kas-carves')
prev = None
for v in sys.argv[1:]:
    p = f'{KC}/{v}/node_modules/@kiro/agent/dist/server/acp-server.js'
    if not os.path.exists(p): print(v, 'ABSENT'); continue
    s = open(p, encoding='utf-8', errors='replace').read()
    m = re.search(r'a\(([A-Za-z_$][\w$]*),"getCliArg"\)', s)
    if not m: print(v, 'no getCliArg label'); continue
    g = re.escape(m.group(1)); tail = s[m.start() - 600:]
    args = set(re.findall(g + r'\("([a-z][a-z0-9-]*)"\)', s))
    extra = set(x for x in ('--workspace-trust', '--host-control') if x in s)
    env = set(re.findall(r'process\.env\.([A-Z][A-Z0-9_]+)', tail)) | set(re.findall(r'process\.env\[?"([A-Z][A-Z0-9_]+)"', tail))
    auth = re.search(r'\["user","machine"[^\]]*\]', s)
    cur = (args, extra, env)
    print(f'{v}: argv {len(args)} env(bootstrap tail {len(tail)} B) {len(env)} auth-modes {auth.group(0) if auth else None}')
    if prev is None:
        print('   argv:', sorted(args)); print('   flags:', sorted(extra)); print('   env:', sorted(env))
    else:
        for name, a, b in (('argv', prev[0], args), ('flags', prev[1], extra), ('env', prev[2], env)):
            if a != b: print(f'   {name} + {sorted(b - a)} - {sorted(a - b)}')
    prev = cur
print('FINAL argv:', sorted(prev[0])); print('FINAL env:', sorted(prev[2]))
