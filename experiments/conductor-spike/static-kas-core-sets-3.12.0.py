#!/usr/bin/env python3
"""Regex vocabulary SET diff across every carved KAS bundle of the 3.12.0 audit (trap 3).

    python3 -I static-kas-core-sets-3.12.0.py [-g GROUP] [--carves a,b,c] REGEX...

For each REGEX, extracts the set of matches (group GROUP, default 1 when the pattern has a group,
else the whole match) per carve and prints counts plus the +/- delta between consecutive carves.
Executes nothing from the bundle.
"""
import argparse, os, re
from pathlib import Path
K = Path(os.path.expanduser('~/.local/share/kiro-research/kas-carves'))
REL = 'node_modules/@kiro/agent/dist/server/acp-server.js'
CARVES = ['3.1.0', '3.2.0', '3.2.1', '3.4.0', '3.5.0', '3.6.0', '3.6.2', '3.7.1', '3.9.0', '3.10.0', '3.10.3', '3.12.0']
KAS = {'3.1.0': '0.66.91', '3.2.0': '0.66.95', '3.2.1': '0.66.102', '3.4.0': '0.66.111', '3.5.0': '0.66.119', '3.6.0': '0.66.127', '3.6.2': '0.66.127h1', '3.7.1': '0.66.145', '3.9.0': '0.66.153', '3.10.0': '0.66.159', '3.10.3': '0.66.168', '3.12.0': '0.66.176'}
ap = argparse.ArgumentParser()
ap.add_argument('-g', type=int, default=None); ap.add_argument('--carves', default=','.join(CARVES))
ap.add_argument('--full', action='store_true', help='print the full NEW set too')
ap.add_argument('regexes', nargs='+')
a = ap.parse_args()
carves = a.carves.split(',')
T = {v: (K / v / REL).read_text(encoding='utf-8', errors='replace') for v in carves}
for rx in a.regexes:
    p = re.compile(rx)
    g = a.g if a.g is not None else (1 if p.groups else 0)
    S = {v: set(m.group(g) for m in p.finditer(T[v])) for v in carves}
    print(f'### /{rx}/ ' + ' '.join(f'{KAS.get(v, v)}={len(S[v])}' for v in carves))
    for x, y in zip(carves, carves[1:]):
        add, rem = sorted(S[y] - S[x]), sorted(S[x] - S[y])
        if add or rem:
            print(f'  {KAS[x]} -> {KAS[y]}: +{add} -{rem}')
    if a.full:
        print('  NEW set:', sorted(S[carves[-1]]))
