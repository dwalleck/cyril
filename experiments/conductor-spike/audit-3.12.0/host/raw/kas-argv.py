#!/usr/bin/env python3
"""kas-argv.py <ver>... : the argv/env vocabulary of KAS's stdio/ws bootstrap (what a host can inject without touching a frame).
Finds the bootstrap by its `readSandboxCliArgs`/`readWorkspaceTrustCliArg` keepNames labels (3.2.0+) or `--transport` literal and
prints every `--flag` literal and getter-arg name in a +-6 KB window around the option reader."""
import os, re, sys
KC = os.path.expanduser('~/.local/share/kiro-research/kas-carves')
for v in sys.argv[1:]:
    p = f'{KC}/{v}/node_modules/@kiro/agent/dist/server/acp-server.js'
    if not os.path.exists(p): print(v, 'ABSENT'); continue
    s = open(p, encoding='utf-8', errors='replace').read()
    flags = sorted(set(re.findall(r'--[a-z][a-z0-9]*(?:-[a-z0-9]+)*(?==|["`\' ,.)])', s)))
    flags = [f for f in flags if s.count(f'"{f}') + s.count(f'`{f}') + s.count(f'{f}=') > 0]
    # the option getter: name("transport") style calls close to the transport literal
    i = s.find('"transport")')
    getter = re.search(r'([A-Za-z_$][\w$]*)\("transport"\)', s)
    names = sorted(set(re.findall(re.escape(getter.group(1)) + r'\("([a-z][a-z0-9-]+)"\)', s))) if getter else []
    print(v, 'getter-args', len(names), names)
    print(v, 'dash-flags', len(flags), flags)
