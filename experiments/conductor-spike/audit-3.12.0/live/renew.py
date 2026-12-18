#!/usr/bin/env python3
"""Single-flight renewal for the 3.12.0 live lane. ONE renewer: the INSTALLED kiro-cli, REAL environment:
    kiro-cli chat _ get-kas-token --force-refresh
Runs only when the stored access token has < MIN_LEFT seconds left (default 600). Prints no token material.
Appends one line to auth-log.txt. Exit 0 = token good for > MIN_LEFT; 2 = renewal failed (STOP)."""
import json, os, sqlite3, subprocess, sys, time, fcntl
from datetime import datetime, timezone
DB = os.path.expanduser("~/.local/share/kiro-cli/data.sqlite3")
HERE = os.path.dirname(os.path.abspath(__file__))
MIN_LEFT = int(os.environ.get("MIN_LEFT", "600"))
def left():
    c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=10)
    try:
        r = c.execute("select value from auth_kv where key='kirocli:odic:token'").fetchone()
    finally:
        c.close()
    if not r: return None
    s = json.loads(r[0])["expires_at"].rstrip("Z").split(".")[0] + "+00:00"
    return datetime.fromisoformat(s).timestamp() - time.time()
def note(msg):
    line = f"{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')} {msg}"
    open(os.path.join(HERE, "auth-log.txt"), "a").write(line + "\n"); print(line)
lk = open(os.path.join(HERE, "tmp", ".renew.lock"), "w"); fcntl.flock(lk, fcntl.LOCK_EX)
l = left()
if l is None:
    note("STOP: token row absent"); sys.exit(2)
if l > MIN_LEFT:
    print(f"token ok, {l:.0f}s left"); sys.exit(0)
t0 = time.time()
r = subprocess.run([os.path.expanduser("~/.local/bin/kiro-cli"), "chat", "_", "get-kas-token", "--force-refresh"],
                   capture_output=True, text=True, timeout=120)
keys = None
try:
    o = json.loads(r.stdout); keys = [o.get("kind"), sorted((o.get("data") or {}).keys())]
except Exception:
    keys = "unparseable stdout len=%d" % len(r.stdout)
l2 = left()
note(f"RENEW `kiro-cli chat _ get-kas-token --force-refresh` (installed 3.12.0, real env) before={l:.0f}s rc={r.returncode} dur={time.time()-t0:.1f}s envelope={keys} after={None if l2 is None else round(l2)}s stderr_len={len(r.stderr)}")
if r.returncode != 0 or l2 is None or l2 < MIN_LEFT:
    open(os.path.join(HERE, "tmp", "renew-stderr.txt"), "w").write(r.stderr[-4000:])
    sys.exit(2)
