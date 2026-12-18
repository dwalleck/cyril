#!/usr/bin/env python3
"""reconcile-changelog-3.12.0.py — merge the lanes' changelog-reconciliation tables into one row per feed line.
    python3 -I reconcile-changelog-3.12.0.py <audit-dir> > <audit-dir>/changelog-reconciliation.md
    python3 -I reconcile-changelog-3.12.0.py <audit-dir> --summary      per-release counts (for the audit document)
Backbone: feed-<ver>.json lines in feed order (the release's own entry only). Overlays, this cycle's table shapes:
  tui          | 3.2.0#1 [added] | text | location |          keyed by ver#n
  host         | 3.2.0#1 | added | text | location |           keyed by ver#n
  kas-core     | ver | type | feed line | where |              keyed by ver + exact text, else word overlap
  kas-workflow | Feed | Line | Location |                      keyed by ver + word overlap
A placement that only says another lane owns the line ("not in my lane", "TUI lane", ...) is dropped; what remains is
joined. A line no lane placed is UNPLACED and listed at the end. "not traced" / "NOT LOCATED" / "UNVERIFIED" placements
are kept and counted, because they are the lines a later audit has to come back to.
"""
import json, re, sys, pathlib
AUD = pathlib.Path(sys.argv[1])
SUMMARY = "--summary" in sys.argv
VERS = ("3.2.0 3.2.1 3.3.0 3.4.0 3.5.0 3.6.0 3.6.1 3.6.2 3.7.0 3.7.1 3.8.0 3.8.1 3.8.2 3.9.0 "
        "3.10.0 3.10.1 3.10.2 3.10.3 3.11.0 3.11.1 3.12.0").split()
STOP = set("the a an and or of to in on for with from is are now no longer when your you its it as by at be that this "
           "than into after before instead".split())


def words(s):
    s = re.sub(r"[^a-z0-9_./-]+", " ", s.lower())
    return {w for w in s.split() if w not in STOP and len(w) > 1}


feed, rows = {}, {}
for v in VERS:
    d = json.load(open(AUD / f"feed-{v}.json"))
    for e in d["entries"]:
        if e.get("version") == v:
            feed[v] = [(c.get("type"), c.get("description")) for c in e.get("changes", [])]
    rows[v] = [dict(type=t, line=l, loc=[]) for t, l in feed[v]]


def skip(loc):
    l = loc.lower().strip(" *—-")
    if l == "":
        return True
    if l.startswith("not in my lane") or l.startswith("not mine"):
        return True
    # a bare pointer to another lane carries no placement of its own
    return bool(re.fullmatch(r"(tui|kas-core|kas-workflow|host|kas) lane( \([^)]*\))?", l))


def best(v, text):
    tw = words(text)
    bi, bs = None, 0.0
    for i, r in enumerate(rows[v]):
        fw = words(r["line"])
        if not fw or not tw:
            continue
        sc = len(tw & fw) / len(tw | fw)
        if sc > bs:
            bi, bs = i, sc
    return bi if bs >= 0.3 else None


def section(lane):
    txt = (AUD / f"{lane}/FINDINGS.md").read_text()
    return txt.split("## Changelog reconciliation", 1)[1].split("\n## ", 1)[0].splitlines()


def cells(ln):
    # split on unescaped pipes only: feed text contains `a\|b`
    return [x.strip().replace("\\|", "|") for x in re.split(r"(?<!\\)\|", ln.strip().strip("|"))]


for lane in ("tui", "host"):
    for ln in section(lane):
        m = re.match(r"^\| (\d+\.\d+\.\d+)#(\d+)", ln)
        if not m:
            continue
        v, n = m.group(1), int(m.group(2)) - 1
        loc = cells(ln)[-1]
        if v in rows and 0 <= n < len(rows[v]) and not skip(loc):
            rows[v][n]["loc"].append(f"{lane}: {loc}")

for ln in section("kas-core"):
    c = cells(ln)
    if len(c) < 4 or not re.fullmatch(r"\d+\.\d+\.\d+", c[0]) or c[0] not in rows or skip(c[-1]):
        continue
    v, text = c[0], c[2]
    idx = [i for i, r in enumerate(rows[v]) if r["line"].strip() == text.strip() or r["line"].startswith(text.rstrip(". …"))]
    i = idx[0] if idx else best(v, text)
    if i is not None:
        rows[v][i]["loc"].append(f"kas-core: {c[-1]}")

for ln in section("kas-workflow"):
    c = cells(ln)
    if len(c) < 3 or not re.fullmatch(r"\d+\.\d+\.\d+", c[0]) or c[0] not in rows or skip(c[-1]):
        continue
    i = best(c[0], c[1])
    if i is not None:
        rows[c[0]][i]["loc"].append(f"kas-workflow: {c[-1]}")

OPEN = re.compile(r"not traced|not located|unverified|not isolated", re.I)
if SUMMARY:
    print("| ver | lines | placed | open (not traced / not located / unverified) | unplaced |\n|---|---|---|---|---|")
    T = [0, 0, 0, 0]
    for v in VERS:
        n = len(rows[v])
        placed = sum(1 for r in rows[v] if r["loc"])
        opn = sum(1 for r in rows[v] if r["loc"] and all(OPEN.search(x) for x in r["loc"]))
        un = n - placed
        T = [T[0] + n, T[1] + placed, T[2] + opn, T[3] + un]
        print(f"| {v} | {n} | {placed} | {opn} | {un} |")
    print(f"| **all** | {T[0]} | {T[1]} | {T[2]} | {T[3]} |")
    sys.exit(0)

print("# Changelog reconciliation — kiro-cli 3.2.0 … 3.12.0\n")
print("Merged by `experiments/conductor-spike/reconcile-changelog-3.12.0.py` from the lanes' own reconciliation tables.")
print("One row per feed line, in feed order. \"not exercised\" = every lane disclaimed the line and none found a wire literal for it.\n")
print("| ver | # | line | location (lane: placement) |\n|---|---|---|---|")
missing, opn = [], []
for v in VERS:
    for i, r in enumerate(rows[v], 1):
        line = f"[{r['type']}] {r['line']}".replace("|", "\\|")
        short = (line[:118] + "…") if len(line) > 120 else line
        if r["loc"]:
            loc = " · ".join(dict.fromkeys(x.replace("\n", " ") for x in r["loc"]))
            if all(OPEN.search(x) for x in r["loc"]):
                opn.append((v, i, r["line"]))
        else:
            loc = "**not exercised** — no lane located a wire surface (KAS-internal or TUI presentation)"
            missing.append((v, i, r["line"]))
        print(f"| {v} | {i} | {short} | {loc} |")
print(f"\n_{sum(len(rows[v]) for v in VERS)} lines; {len(missing)} unplaced; {len(opn)} placed only as not traced / not located / unverified_\n")
if opn:
    print("## Open (a lane owns the line but did not locate or verify it)\n")
    for v, i, l in opn:
        print(f"- {v} #{i}: {l}")
if missing:
    print("\n## Not exercised (no lane placed the line)\n")
    for v, i, l in missing:
        print(f"- {v} #{i}: {l}")
