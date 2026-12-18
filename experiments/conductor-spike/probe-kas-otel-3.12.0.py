#!/usr/bin/env python3
"""Re-test of the 2.19.1 OTLP diversion on kiro-cli 3.12.0 (KAS 0.66.176), plus a first live
capture of the ACP `throughput` payload (cyril-8aor).

Question: with OTEL_EXPORTER_OTLP_ENDPOINT pointing at a local sink, does Kiro's own telemetry
(metrics + traces) arrive there, and does it carry token counts or a tokens-per-second figure?

    ARM=direct    node acp-server.js --transport=stdio --auth=acp-callback   (cyril's spawn)
    ARM=launcher  kiro-cli acp --agent-engine v3                            (what Kiro CLI users run)

    ARM=<arm> [OTEL=on|off] probe-kas-otel-3.12.0.py <outdir>

One prompt per arm, sent with `_meta.kiro {perf:true, ttft:true}` so the same turn also yields
`turn_completion.throughput` and `turn_timing` over ACP. OTEL=off is the control: same run with
the env var unset (sink must stay empty).

HOME is a fresh temp dir, XDG_DATA_HOME real. Auth: the stored token is read read-only; renewal
is live/renew.py, run ONCE before the spawn (single renewer). Raw OTLP bodies go to <outdir>
(keep it OUT of the repo: resource attributes carry machine and identity fields); the summary
written beside them holds metric names and numeric datapoints only.
"""
import gzip, json, os, queue, re, signal, sqlite3, subprocess, sys, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ARM = os.environ.get("ARM", "direct")
OTEL = os.environ.get("OTEL", "on")
OUTDIR = os.path.abspath(sys.argv[1])
os.makedirs(OUTDIR, exist_ok=True)
TAG = f"{ARM}-otel{OTEL}"
HERE = os.path.dirname(os.path.abspath(__file__))
REAL_HOME = os.path.expanduser("~")
DATA_HOME = os.path.join(REAL_HOME, ".local", "share")
AUTH_DB = os.path.join(DATA_HOME, "kiro-cli", "data.sqlite3")
ARCHIVE = os.path.join(DATA_HOME, "kiro-research")
KAS = os.path.join(ARCHIVE, "kas-carves/3.12.0/node_modules/@kiro/agent/dist/server/acp-server.js")
NODE = os.environ.get("KAS_NODE", os.path.join(ARCHIVE, "binaries/3.1.0/node"))
KIRO = os.path.join(REAL_HOME, ".local/bin/kiro-cli")
T0 = time.time()
def log(*a): print(f"[{time.time()-T0:6.1f}]", *a, flush=True)

# ------------------------------------------------------------------ OTLP sink
CAPTURED = []
def _read_chunked(rfile):
    out = b""
    while True:
        line = rfile.readline().strip()
        if not line:
            break
        try:
            size = int(line.split(b";")[0], 16)
        except ValueError:
            break
        if size == 0:
            rfile.readline()
            break
        out += rfile.read(size)
        rfile.readline()
    return out

class Sink(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        if self.headers.get("Transfer-Encoding", "").lower() == "chunked":
            raw = _read_chunked(self.rfile)
        else:
            n = int(self.headers.get("Content-Length", 0))
            raw = self.rfile.read(n) if n else b""
        body = raw
        if self.headers.get("Content-Encoding", "").lower() == "gzip" and raw:
            try:
                body = gzip.decompress(raw)
            except OSError:
                pass
        CAPTURED.append({"t": round(time.time() - T0, 2), "path": self.path,
                         "ct": self.headers.get("Content-Type"),
                         "header_names": sorted(self.headers.keys()), "body": body})
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.end_headers(); self.wfile.write(b"{}")
    def do_GET(self):
        self.send_response(200); self.end_headers()

httpd = ThreadingHTTPServer(("127.0.0.1", 0), Sink)
PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
log(f"sink http://127.0.0.1:{PORT}  arm={ARM} otel={OTEL}")

# ----------------------------------------------------------------------- auth
def _db(): return sqlite3.connect(f"file:{AUTH_DB}?mode=ro", uri=True, timeout=10)
def profile_arn():
    c = _db()
    try:
        row = c.execute("select value from state where key='api.codewhisperer.profile'").fetchone()
    finally:
        c.close()
    if not row:
        return None
    v = row[0].decode() if isinstance(row[0], (bytes, bytearray)) else row[0]
    return json.loads(v).get("arn")
def token_reply():
    c = _db()
    try:
        row = c.execute("select value from auth_kv where key='kirocli:odic:token'").fetchone()
    finally:
        c.close()
    if not row:
        return {}
    d = json.loads(row[0].decode() if isinstance(row[0], (bytes, bytearray)) else row[0])
    return {"accessToken": d["access_token"], "expiresAt": d["expires_at"], "profileArn": profile_arn()}

r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "audit-3.12.0", "live", "renew.py")],
                   capture_output=True, text=True, timeout=180)
log("renew:", r.stdout.strip()[-160:], "rc", r.returncode)
if r.returncode != 0:
    sys.exit("token renewal failed: STOP")

# ---------------------------------------------------------------------- spawn
SCRATCH = tempfile.mkdtemp(prefix=f"otel-{TAG}-", dir=OUTDIR)
FAKE_HOME = os.path.join(SCRATCH, "home"); WS = os.path.join(SCRATCH, "ws"); RT = os.path.join(SCRATCH, "rt")
for d in (FAKE_HOME, WS, RT):
    os.makedirs(d)
env = dict(os.environ)
env.update({"HOME": FAKE_HOME, "XDG_DATA_HOME": DATA_HOME, "XDG_RUNTIME_DIR": RT, "KIRO_LOG_LEVEL": "debug"})
for k in [k for k in env if k.startswith("OTEL_")] + ["KIRO_HOME", "KIRO_KAS_SERVER_PATH"]:
    env.pop(k, None)
if OTEL == "on":
    env["OTEL_EXPORTER_OTLP_ENDPOINT"] = f"http://127.0.0.1:{PORT}"
argv = ([NODE, "--experimental-wasm-modules", KAS, "--transport=stdio", "--auth=acp-callback"]
        if ARM == "direct" else [KIRO, "acp", "--agent-engine", "v3"])
proc = subprocess.Popen(argv, cwd=WS, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                        stderr=open(os.path.join(OUTDIR, f"stderr-{TAG}.log"), "w"),
                        text=True, bufsize=1, start_new_session=True)
msgs = queue.Queue()
def _reader():
    for line in proc.stdout:
        if line.strip():
            msgs.put(line.strip())
    msgs.put(None)
threading.Thread(target=_reader, daemon=True).start()

REDACT = ("accesstoken", "refreshtoken", "idtoken", "profilearn", "authorization", "expiresat")
def scrub(o, k=""):
    if str(k).lower() in REDACT:
        return "<REDACTED>"
    if isinstance(o, dict):
        return {kk: scrub(v, kk) for kk, v in o.items()}
    if isinstance(o, list):
        return [scrub(v, k) for v in o]
    return o
FRAMES = open(os.path.join(OUTDIR, f"frames-{TAG}.jsonl"), "w", buffering=1)
def rec(direction, o): FRAMES.write(json.dumps({"ts": round(time.time() - T0, 3), "dir": direction, "msg": scrub(o)}) + "\n")
_id = [10]
def send(o):
    rec("c2a", o); proc.stdin.write(json.dumps(o) + "\n"); proc.stdin.flush()
def req(m, p):
    _id[0] += 1
    send({"jsonrpc": "2.0", "id": _id[0], "method": m, "params": p})
    return _id[0]
CALLBACKS = []
INFO = []          # session_info_update payloads, by kind
CHUNK_T = []       # arrival times of agent_message_chunk frames
CHARS = [0]
def handle(o):
    m = o["method"]; CALLBACKS.append(m)
    if m == "_kiro/auth/getAccessToken":
        reply = token_reply()
        rec("c2a", {"jsonrpc": "2.0", "id": o["id"], "result": reply})
        proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": o["id"], "result": reply}) + "\n"); proc.stdin.flush()
        return
    if m == "session/request_permission":
        opts = o.get("params", {}).get("options", [])
        pick = next((x for x in opts if x.get("kind") == "reject_once"), None)
        res = {"outcome": {"outcome": "selected", "optionId": pick["optionId"]}} if pick else {"outcome": {"outcome": "cancelled"}}
    elif m == "_kiro/terminal/shell_type":
        res = {"shellType": "bash"}
    else:
        res = {}
    send({"jsonrpc": "2.0", "id": o["id"], "result": res})
def pump(until_id=None, timeout=120):
    end = time.time() + timeout
    while time.time() < end:
        try:
            raw = msgs.get(timeout=1)
        except queue.Empty:
            continue
        if raw is None:
            return None
        try:
            o = json.loads(raw)
        except ValueError:
            continue
        rec("a2c", o)
        if "method" in o and "id" in o:
            handle(o)
        elif "method" in o:
            u = (o.get("params") or {}).get("update") or {}
            if u.get("sessionUpdate") == "agent_message_chunk":
                CHUNK_T.append(time.time()); CHARS[0] += len((u.get("content") or {}).get("text") or "")
            k = ((u.get("_meta") or {}).get("kiro") or {})
            if u.get("sessionUpdate") == "session_info_update" and k.get("kind"):
                INFO.append(k)
        elif "id" in o and until_id is not None and o["id"] == until_id:
            return o
    return None

PROFILING = {"perf": True, "ttft": True}
init = pump(req("initialize", {"protocolVersion": 1, "clientInfo": {"name": "cyril-audit-probe", "version": "0.0.1"},
                               "clientCapabilities": {"fs": {"readTextFile": False, "writeTextFile": False}}}), 90)
agent = ((init or {}).get("result") or {}).get("agentInfo")
log("agentInfo:", agent)
new = pump(req("session/new", {"cwd": WS, "mcpServers": [], "_meta": {"kiro": {"automaticTurnProfiling": PROFILING}}}), 90)
sid = ((new or {}).get("result") or {}).get("sessionId")
log("session:", bool(sid), "error:", (new or {}).get("error"))
pump(None, 8)   # settle (config_option_update, commands)
t_prompt = time.time()
resp = pump(req("session/prompt", {"sessionId": sid, "_meta": {"kiro": dict(PROFILING)}, "prompt": [{"type": "text",
       "text": "Without using any tools, write about 350 words explaining how a hash map handles collisions."}]}), 240)
t_done = time.time()
log("turn:", json.dumps((resp or {}).get("result") or (resp or {}).get("error"))[:200], f"{t_done-t_prompt:.1f}s")
pump(None, 14)  # export interval is 5 s; also catches the deferred turn_completion
try:
    os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
except ProcessLookupError:
    pass
time.sleep(3)   # shutdown flush
httpd.shutdown()

# -------------------------------------------------------------------- summary
def num(dp):
    for k in ("asDouble", "asInt", "sum"):
        if k in dp:
            try:
                return float(dp[k])
            except (TypeError, ValueError):
                return None
    return None
streams = {}       # "scope::name" -> list of {value, count?}
spans = {}
attr_keys = set()
undecoded = 0
for i, c in enumerate(CAPTURED):
    open(os.path.join(SCRATCH, f"otlp-{i:03d}{c['path'].replace('/', '_')}.bin"), "wb").write(c["body"])
    try:
        doc = json.loads(c["body"])
    except ValueError:
        undecoded += 1
        continue
    for rm in doc.get("resourceMetrics", []):
        for sm in rm.get("scopeMetrics", []):
            scope = (sm.get("scope") or {}).get("name", "")
            for m in sm.get("metrics", []):
                for kind in ("sum", "gauge", "histogram", "exponentialHistogram"):
                    for dp in (m.get(kind) or {}).get("dataPoints", []):
                        attr_keys.update(a.get("key") for a in dp.get("attributes", []))
                        e = {"v": num(dp)}
                        if "count" in dp:
                            e["n"] = int(dp["count"])
                        streams.setdefault(f"{scope}::{m.get('name')}", []).append(e)
    for rs in doc.get("resourceSpans", []):
        for ss in rs.get("scopeSpans", []):
            for sp in ss.get("spans", []):
                spans[sp.get("name")] = spans.get(sp.get("name"), 0) + 1
                attr_keys.update(a.get("key") for a in sp.get("attributes", []))
allbytes = b"".join(c["body"] for c in CAPTURED)
TOKENISH = re.compile(r"token|throughput|persecond|per_second|gen_ai|tps", re.I)
comp = next((k for k in INFO if k.get("kind") == "turn_completion"), None)
timing = [k for k in INFO if k.get("kind") == "turn_timing"]
summary = {
    "probe": os.path.basename(__file__), "arm": ARM, "otel_env": OTEL, "argv0": os.path.basename(argv[0]),
    "agentInfo": agent, "stopReason": ((resp or {}).get("result") or {}).get("stopReason"),
    "wall_turn_s": round(t_done - t_prompt, 2),
    "client_side": {"chunks": len(CHUNK_T), "chars": CHARS[0],
                    "first_chunk_after_s": round(CHUNK_T[0] - t_prompt, 2) if CHUNK_T else None,
                    "stream_s": round(CHUNK_T[-1] - CHUNK_T[0], 2) if len(CHUNK_T) > 1 else None},
    "agent_callbacks": sorted(set(CALLBACKS)),
    "otlp_posts": [{"t": c["t"], "path": c["path"], "bytes": len(c["body"]), "ct": c["ct"],
                    "header_names": c["header_names"]} for c in CAPTURED],
    "undecoded_bodies": undecoded,
    "metric_stream_count": len(streams),
    "tokenish_metric_streams": {k: v for k, v in sorted(streams.items()) if TOKENISH.search(k)},
    "qapi_streams": {k: v for k, v in sorted(streams.items()) if "QApi" in k},
    "tokenish_attribute_keys": sorted(k for k in attr_keys if k and TOKENISH.search(k)),
    "needle_counts": {n: allbytes.count(n.encode()) for n in
                      ("inputTokens", "outputTokens", "cacheReadInputTokens", "cacheWriteInputTokens",
                       "totalTokens", "tokenUsage", "gen_ai", "estimatedTokensPerSecond", "throughput")},
    "span_names": dict(sorted(spans.items())),
    "all_metric_streams": sorted(streams),
    "acp": {"session_info_kinds": sorted({k.get("kind") for k in INFO}),
            "turn_completion": comp, "turn_timing": timing,
            "prompt_usage": ((resp or {}).get("result") or {}).get("usage")},
}
out = os.path.join(OUTDIR, f"summary-{TAG}.json")
json.dump(scrub(summary), open(out, "w"), indent=1)
log(f"posts={len(CAPTURED)} streams={len(streams)} spans={sum(spans.values())} -> {out}")
