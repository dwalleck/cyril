#!/usr/bin/env python3
"""Masked printable strings (>=4) of each 3.x host binary (3.12.0 audit).
usage: python3 -I mkstrings.py <outdir> <ver> ...
Top-level zstd frames listed in frames-<ver>.json (audit-3.12.0/, or audit-3.1.0/ for 3.1.0) are zeroed, so the KAS tar,
Node, Bun, TUI and the 3.7.1+ 'unknown' frame never count as host text. The 'unknown' frame is also written, decompressed,
to <outdir>/<ver>/unknown-frame.bin and its strings to unknown-frame.txt (attributed separately)."""
import json, re, sys, os
from pathlib import Path
import zstandard
PRINT = re.compile(rb'[\x20-\x7e]{4,}')
HERE = Path(__file__).resolve().parent.parent.parent
out = Path(sys.argv[1])
for v in sys.argv[2:]:
    fj = HERE / f'frames-{v}.json'
    if not fj.exists(): fj = HERE.parent / 'audit-3.1.0' / f'frames-{v}.json'
    bp = Path(os.path.expanduser(f'~/.local/share/kiro-research/binaries/{v}/extracted/kirocli/bin/kiro-cli'))
    if not bp.exists(): print(v, 'ABSENT'); continue
    fr = [x for x in json.load(open(fj)) if not x.get('nested')]
    d = bytearray(bp.read_bytes())
    (out / v).mkdir(parents=True, exist_ok=True)
    for x in fr:
        s, c = x['start'], x['csize']
        if x['kind'] == 'unknown':
            o = zstandard.ZstdDecompressor().decompressobj()
            raw = o.decompress(bytes(d[s:s + c]))
            (out / v / 'unknown-frame.bin').write_bytes(raw)
            with open(out / v / 'unknown-frame.txt', 'wb') as f:
                for m in PRINT.finditer(raw): f.write(b'%d\t' % m.start() + m.group() + b'\n')
        d[s:s + c] = b'\0' * c
    n = 0
    with open(out / v / 'kiro-cli.txt', 'wb') as f:
        for m in PRINT.finditer(d):
            f.write(b'%d\t' % m.start() + m.group() + b'\n'); n += 1
    print(v, bp.stat().st_size, 'masked', [(x['kind'], x['start'], x['csize']) for x in fr], 'strings', n, flush=True)
print('MKSTRINGS-DONE')
