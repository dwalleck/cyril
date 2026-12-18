#!/usr/bin/env python3
"""ACP request/response MODEL census across the KAS carves of the 3.12.0 audit (traps 2, 3, 37).

    python3 -I static-kas-core-models-3.12.0.py [--carves a,b,c] [--full]

Anchors on string shape / esbuild keepNames labels, never on minified names. Per carve it extracts and set-diffs:
  caps        keys of the object returned by the function labelled "resolveCapabilities"
              (what KAS reads from initialize.clientCapabilities{,.fs}._meta.kiro)
  kiroflags   string literals passed to the helper labelled "declaresKiroFlag" (0.66.111+), plus the
              `declares*` labels themselves (handshake opt-in flags)
  newmeta     top-level keys of the zod object `{modeId:..,modelId:..,effortLevel:..` (session/new|load `_meta.kiro`)
  promptmeta  top-level keys of the zod object `{taskId:..,title:..,executionId:..` (session/prompt `_meta.kiro`)
  metareads   X in `_meta?.kiro?.X` / `_meta.kiro.X`
  cfgnames    `name:"..."` of every `{type:"select",id:<expr>,name:"..."` (session configOptions)
  hooktrig    quoted PascalCase hook trigger names found in the table that contains "PreToolUse"
Executes nothing from the bundle.
"""
import argparse, os, re
from pathlib import Path
K = Path(os.path.expanduser('~/.local/share/kiro-research/kas-carves'))
REL = 'node_modules/@kiro/agent/dist/server/acp-server.js'
CARVES = ['3.1.0', '3.2.0', '3.2.1', '3.4.0', '3.5.0', '3.6.0', '3.6.2', '3.7.1', '3.9.0', '3.10.0', '3.10.3', '3.12.0']
KAS = {'3.1.0': '0.66.91', '3.2.0': '0.66.95', '3.2.1': '0.66.102', '3.4.0': '0.66.111', '3.5.0': '0.66.119', '3.6.0': '0.66.127', '3.6.2': '0.66.127h1', '3.7.1': '0.66.145', '3.9.0': '0.66.153', '3.10.0': '0.66.159', '3.10.3': '0.66.168', '3.12.0': '0.66.176'}
ap = argparse.ArgumentParser(); ap.add_argument('--carves', default=','.join(CARVES)); ap.add_argument('--full', action='store_true')
a = ap.parse_args(); carves = a.carves.split(',')

def brace(t, j):
    d = 0; k = j
    while k < len(t):
        c = t[k]
        if c in '{[(': d += 1
        elif c in '}])':
            d -= 1
            if d == 0: return t[j:k + 1]
        k += 1
    return t[j:]

def top_keys(obj):
    """Keys at depth 1 of a `{...}` literal (string-unaware; the anchored schemas hold no braces in strings)."""
    out = []; d = 0; i = 0
    while i < len(obj):
        c = obj[i]
        if c in '{[(':
            d += 1
            if d == 1 and c == '{':
                m = re.match(r'\[?([A-Za-z_$][\w$]*)\]?:', obj[i + 1:])
                if m: out.append(m.group(1))
        elif c in '}])': d -= 1
        elif c == ',' and d == 1:
            m = re.match(r'\[?([A-Za-z_$][\w$]*)\]?:', obj[i + 1:])
            if m: out.append(m.group(1))
        i += 1
    return set(out)

def labelled(t, label):
    m = re.search(r'a\(([\w$]+),"%s"\)' % label, t)
    if not m: return None
    mm = re.search(r'function %s\(' % re.escape(m.group(1)), t)
    return brace(t, t.find('{', mm.start())) if mm else None

def census(t):
    r = {}
    b = labelled(t, 'resolveCapabilities')
    r['caps'] = set(re.findall(r'[{,]([A-Za-z]\w*):', b[b.find('return'):])) if b else set()
    f = set(re.findall(r'a\([\w$]+,"(declares[A-Z]\w+)"\)', t)) - {'declares2019Dialect', 'declaresName', 'declaresNothing', 'declaresSymbol', 'declaresType', 'declaresTypeParameter', 'declaresWithShortForm'}
    m = re.search(r'a\(([\w$]+),"declaresKiroFlag"\)', t)
    if m: f |= set('flag:' + x for x in re.findall(r'\b%s\([\w$]+,"(\w+)"\)' % re.escape(m.group(1)), t))
    r['kiroflags'] = f
    m = re.search(r'=[\w$]+\.object\(\{modeId:[\w$]+\.string\(\)\.optional\(\),modelId:', t)
    r['newmeta'] = top_keys(brace(t, t.find('{', m.start()))) if m else set()
    m = re.search(r'=[\w$]+\.object\(\{taskId:[\w$]+\.string\(\)\.optional\(\),title:', t)
    r['promptmeta'] = top_keys(brace(t, t.find('{', m.start()))) if m else set()
    r['metareads'] = set(re.findall(r'_meta\??\.kiro\??\.([A-Za-z_]\w*)', t))
    r['cfgnames'] = set(re.findall(r'type:"select",id:[^,]{1,40},name:("[^"]+"|[\w$.\[\]]+)', t))
    i = t.find('"PreToolUse"')
    r['hooktrig'] = set(re.findall(r'"((?:Pre|Post|User|Session|Subagent|Agent|Stop|Notification|Permission)[A-Za-z]*)"', t)) if i >= 0 else set()
    return r

R = {v: census((K / v / REL).read_text(encoding='utf-8', errors='replace')) for v in carves}
for cat in ['caps', 'kiroflags', 'newmeta', 'promptmeta', 'metareads', 'cfgnames', 'hooktrig']:
    print(f'### {cat}: ' + ' '.join(f'{KAS.get(v, v)}={len(R[v][cat])}' for v in carves))
    for x, y in zip(carves, carves[1:]):
        add, rem = sorted(R[y][cat] - R[x][cat]), sorted(R[x][cat] - R[y][cat])
        if add or rem: print(f'  {KAS.get(x, x)} -> {KAS.get(y, y)}: +{add} -{rem}')
    if a.full: print('  NEW set:', sorted(R[carves[-1]][cat]))
