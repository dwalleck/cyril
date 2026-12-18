"""shared loader for the 3.12.0 host lane helpers (masked strings in ../tmp/strings/<ver>/kiro-cli.txt)."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent / 'tmp' / 'strings'
VERS = ['3.1.0','3.2.0','3.2.1','3.3.0','3.4.0','3.5.0','3.6.0','3.6.2','3.7.1','3.8.0','3.8.1','3.8.2','3.9.0','3.10.0','3.10.1','3.10.2','3.10.3','3.11.0','3.11.1','3.12.0']
_c = {}
def lines(v, f='kiro-cli.txt'):
    k = (v, f)
    if k not in _c:
        out = []
        for l in (R / v / f).read_text('ascii', 'replace').splitlines():
            o, _, s = l.partition('\t'); out.append((int(o), s))
        _c[k] = out
    return _c[k]
def text(v, f='kiro-cli.txt'):
    return '\n'.join(s for _, s in lines(v, f))
