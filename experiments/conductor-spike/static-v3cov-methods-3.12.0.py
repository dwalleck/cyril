#!/usr/bin/env python3
"""v3-coverage lane (kiro-cli 3.12.0): classify every `_kiro/*` (and `_session/*`)
method literal in KAS 0.66.176 by direction from its KAS call shape, and count it
in the TUI 3.12.0 bundle and in cyril's non-test Rust sources (cyril refers to
`_kiro/x` as `kiro/x` because the acp crate strips/adds the leading underscore).
Unlike the 3.1.0 script this one takes the literal set from the bundle itself
(broad regex, trap 3) instead of a surface.json.
Static: reads files only. usage: static-v3cov-methods-3.12.0.py <cyril-root>
Direction legend:
  C2A   client->agent request (`case"_kiro/..."` dispatch or `"_kiro/...":a(` handler table)
  A2C-N agent->client notification (`extNotification("...")`, emitter tables)
  A2C-R agent->client request (`extMethod("...")` / request helper)
  ?     none of the shapes matched (constant, prefix, or variable-registered: read by hand)
"""
import json, os, re, sys

HOME = os.path.expanduser("~")
KAS = f"{HOME}/.local/share/kiro-research/kas-carves/3.12.0/node_modules/@kiro/agent/dist/server/acp-server.js"
KAS_OLD = f"{HOME}/.local/share/kiro-research/kas-carves/3.1.0/node_modules/@kiro/agent/dist/server/acp-server.js"
TUI = f"{HOME}/.local/share/kiro-research/tui-bundles/kiro-tui-3.12.0.js"
TUI_OLD = f"{HOME}/.local/share/kiro-research/tui-bundles/kiro-tui-3.1.0.js"
LIT = r'"(_(?:kiro|session|message)/[A-Za-z_/]+)"'

def rd(p):
    with open(p, encoding="utf-8", errors="replace") as f: return f.read()

def cyril_hits(root, needle):
    out = []
    for d, _, fs in os.walk(os.path.join(root, "crates")):
        if "/tests" in d: continue
        for f in fs:
            if not f.endswith(".rs"): continue
            p = os.path.join(d, f)
            text = rd(p)
            cut = text.find("mod tests {")
            body = text if cut < 0 else text[:cut]
            for i, line in enumerate(body.splitlines(), 1):
                s = line.strip()
                if s.startswith("//"): continue
                if needle in line: out.append(f"{os.path.relpath(p, root)}:{i}")
    return out

def main(root):
    kas, kold, tui, told = rd(KAS), rd(KAS_OLD), rd(TUI), rd(TUI_OLD)
    lits = sorted(set(re.findall(LIT, kas)) | set(re.findall(LIT, tui)))
    c2a = set(re.findall(r'case"(_[a-z]+/[A-Za-z_/]+)"', kas)) | set(re.findall(r'"(_[a-z]+/[A-Za-z_/]+)":a\(', kas))
    a2cn = set(re.findall(r'(?:extNotification|sendNotification|notify)\("(_[a-z]+/[A-Za-z_/]+)"', kas))
    a2cr = set(re.findall(r'(?:extMethod|sendRequest)\("(_[a-z]+/[A-Za-z_/]+)"', kas))
    rows = []
    for l in lits:
        d = []
        if l in c2a: d.append("C2A")
        if l in a2cn: d.append("A2C-N")
        if l in a2cr: d.append("A2C-R")
        if not d: d.append("?")
        q = '"' + l + '"'
        ch = cyril_hits(root, '"' + l[1:] + '"') + cyril_hits(root, q)
        rows.append({"method": l, "dir": "+".join(d), "kas": kas.count(q), "kas_old": kold.count(q),
                     "tui": tui.count(q), "tui_old": told.count(q),
                     "cyril_nontest": len(ch), "cyril_first": ch[:2]})
    json.dump(rows, sys.stdout, indent=1)
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
