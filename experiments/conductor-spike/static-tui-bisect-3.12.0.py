#!/usr/bin/env python3
"""Per-release occurrence bisect for tui.js bundles (kiro-cli 3.12.0 audit).

For every NEEDLE prints its raw occurrence count in each archived bundle of the
3.1.0..3.12.0 chain, so "first release carrying it" (trap 2: count in BOTH versions)
is read off one row. Bundles are cached in memory; read-only, nothing is executed.

Usage: python3 -I static-tui-bisect-3.12.0.py NEEDLE [NEEDLE ...]
       python3 -I static-tui-bisect-3.12.0.py -f FILE   (one needle per line)
Env: none. Bundle dir: ~/.local/share/kiro-research/tui-bundles/.
"""
import os
import sys

VERS = ["3.1.0", "3.2.0", "3.2.1", "3.3.0", "3.4.0", "3.5.0", "3.6.0", "3.6.1", "3.6.2", "3.7.0", "3.7.1", "3.8.0",
        "3.8.1", "3.9.0", "3.10.0", "3.10.1", "3.10.2", "3.10.3", "3.11.0", "3.11.1", "3.12.0"]
B = os.path.expanduser("~/.local/share/kiro-research/tui-bundles/")


def main():
    args = sys.argv[1:]
    if args and args[0] == "-f":
        needles = [l.rstrip("\n") for l in open(args[1]) if l.strip()]
    else:
        needles = args
    texts = {}
    for v in VERS:
        p = B + f"kiro-tui-{v}.js"
        if os.path.exists(p):
            texts[v] = open(p, errors="replace").read()
    vs = [v for v in VERS if v in texts]
    print("needle | " + " ".join(vs))
    for n in needles:
        counts = [texts[v].count(n) for v in vs]
        first = next((v for v, c in zip(vs, counts) if c), None)
        last = next((v for v, c in reversed(list(zip(vs, counts))) if c), None)
        print(f"{n} | " + " ".join(str(c) for c in counts) + f" | first={first} last={last}")


main()
