#!/usr/bin/env python3
"""Native KAS memory probes for the kiro-cli 3.12.0 live lane (KAS 0.66.91 vs 0.66.176).

  KAS=<acp-server.js> ARMS=a,b PROBE_SCRATCH=<dir> python3 -I probe-kas-memory-3.12.0.py <probe> <out.jsonl>

Imports probe-kas-live-3.12.0.py (SCENARIO=lib) for Conn/auth plumbing. Every arm gets a FRESH temp HOME
(the memory store is `$HOME/.kiro/memories/` of the probe, never the user's) unless it names a shared one.
Handshake settings ride the FULL path initialize.clientCapabilities._meta.kiro.settings (trap 5) with the
positive control configurationState:true (-> `_kiro/configuration/state` push, counted per arm).
NEVER called: `_kiro/memory/sync`, `_kiro/configuration/set` for memorySync / cloudMemory (trap 32).

probes
  place   zero-turn: which handshake turns memory on. Arms: bare | legacy (TUI pre-rollout frame: settings.memory
          + memoryEnable, initialize AND session/new) | initonly | newonly | noenable | cfgset (TUI rollout frame:
          `_kiro/configuration/set krn:::setting/memoryMode|memoryReflection layer:user-local`) | readonly |
          optout_obj (userMemoryOptIn:{enabled:false}) | optout_bool (userMemoryOptIn:false) | cfgset_optout.
  shapes  zero-turn error-shape discovery of `_kiro/memory/*` params with memory on (ARMS = legacy | cfgset).
  flow    billed: CRUD + export/previewImport/import (local store, sync off) + remember turn + second session +
          second connection recall + 6 filler turns (extraction threshold) + set_config_option census.
"""
import importlib.util, json, os, subprocess, sys, tempfile, time
PROBE, OUT = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["SCENARIO"] = "lib"
os.environ.setdefault("LABEL", f"mem-{PROBE}")
sys.argv = [sys.argv[0], OUT]
spec = importlib.util.spec_from_file_location("kaslive", os.path.join(HERE, "probe-kas-live-3.12.0.py"))
K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
Conn, emit, res_or_err, short, log = K.Conn, K.emit, K.res_or_err, K.short, K.log
SCRATCH = K.SCRATCH
R = {"probe": "mem-result", "lead": PROBE, "kas_version": K.SUMMARY.get("kas_version"), "kas": K.KAS}
MEM_ON = {"memory": {"mode": "read_write", "reflection": True}, "memoryEnable": {"enabled": True}}
KRN = {"mode": "krn:::setting/memoryMode", "reflection": "krn:::setting/memoryReflection"}

def mk_ws(tag):
    ws = tempfile.mkdtemp(prefix=f"ws-{tag}-", dir=SCRATCH)
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=ws)
    open(os.path.join(ws, "PROBE.txt"), "w").write("ALPHA\n")
    return ws

def init(c, settings=None, tag="init"):
    c.tag = tag
    ckiro = {"configurationState": True}
    if settings is not None: ckiro["settings"] = settings
    prm = {"protocolVersion": 1, "clientCapabilities": {"fs": {"readTextFile": True, "writeTextFile": True}, "terminal": True, "_meta": {"kiro": ckiro}},
           "clientInfo": {"name": "cyril-probe", "version": "audit-3.12.0"}}
    return c.call("initialize", prm, 150)

def new(c, ws, settings=None, tag="session_new"):
    c.tag = tag
    prm = {"cwd": ws, "mcpServers": []}
    if settings is not None: prm["_meta"] = {"kiro": {"settings": settings}}
    r = c.call("session/new", prm, 180)
    res = (r or {}).get("result") or {}
    return res, res.get("sessionId"), (None if res else res_or_err(r))

def notes(c, method=None, since=0.0):
    with c.cv:
        return [(ts, m, p) for ts, m, p in c.notes if ts >= since and (method is None or m == method)]

def call(c, tag, method, prm, A=None, key=None, n=900, timeout=45):
    c.tag = tag
    r = res_or_err(c.call(method, prm, timeout))
    if A is not None: A[key or tag] = short(r, n)
    return r

def mem_rows(c, tag, A, key, observer=None):
    """`_kiro/configuration/getState` rows whose krn mentions memory (the TUI's read path)."""
    r = call(c, tag, "_kiro/configuration/getState", observer or {"observer": "connection"})
    rows = [s for s in (r.get("settings") or []) if "emory" in json.dumps(s)] if isinstance(r, dict) else r
    A[key] = short(rows, 2500)
    return rows

def cfgset(c, tag, A, mode="read_write", reflection="on"):
    for k, v in (("mode", mode), ("reflection", reflection)):
        if v is None: continue
        call(c, f"{tag}:cfgset_{k}", "_kiro/configuration/set", {"krn": KRN[k], "value": v, "layer": "user-local"}, A, f"cfgset_{k}", 700)

def turn(c, sid, text, tag, timeout=300):
    t = time.time(); c.tag = tag
    r = c.call("session/prompt", {"sessionId": sid, "prompt": [{"type": "text", "text": text}]}, timeout)
    time.sleep(4)
    ups = [p.get("update") or {} for _, m, p in notes(c, "session/update", t) if p.get("sessionId") == sid]
    txt = "".join((u.get("content") or {}).get("text") or "" for u in ups if u.get("sessionUpdate") == "agent_message_chunk")
    tcs = [{"su": u.get("sessionUpdate"), "title": u.get("title"), "status": u.get("status"), "kind": u.get("kind"), "rawInput": u.get("rawInput")}
           for u in ups if u.get("sessionUpdate") in ("tool_call", "tool_call_update") and (u.get("title") or u.get("rawInput") is not None)]
    comp = [((u.get("_meta") or {}).get("kiro") or {}) for u in ups if ((u.get("_meta") or {}).get("kiro") or {}).get("kind") in ("turn_completion", "session_usage")]
    return {"stopReason": ((r or {}).get("result") or {}).get("stopReason"), "error": None if (r and "result" in r) else res_or_err(r),
            "seconds": round(time.time() - t, 1), "text": txt[:700], "tool_calls": tcs[:8], "usage": short(comp, 1500),
            "mem_notes": [short({"m": m, "p": p}, 500) for _, m, p in notes(c, None, t) if "memory" in m]}

def kas_logs(home, words, cap=40):
    out = []
    for d, _, fs in os.walk(os.path.join(home, ".kiro", "logs")):
        for f in sorted(fs):
            try:
                for line in open(os.path.join(d, f), errors="replace"):
                    if any(w in line for w in words): out.append(line.strip()[:700])
            except OSError: pass
    return out[:cap]

def tree(home):
    out = []
    for d, _, fs in os.walk(os.path.join(home, ".kiro")):
        for f in fs:
            p = os.path.join(d, f)
            if "/logs/" in p: continue
            out.append(f"{os.path.relpath(p, home)} ({os.path.getsize(p)} B)")
    return sorted(out)

def settings_for(arm):
    """-> (init_settings, new_settings, do_cfgset, cfgset_mode)"""
    off_obj = dict(MEM_ON, userMemoryOptIn={"enabled": False}); off_bool = dict(MEM_ON, userMemoryOptIn=False)
    return {"bare": (None, None, False), "legacy": (MEM_ON, MEM_ON, False), "initonly": (MEM_ON, None, False),
            "newonly": (None, MEM_ON, False), "noenable": ({"memory": MEM_ON["memory"]}, {"memory": MEM_ON["memory"]}, False),
            "readonly": ({"memory": {"mode": "read_only", "reflection": False}, "memoryEnable": {"enabled": True}},) * 2 + (False,),
            "cfgset": (None, None, True), "optout_obj": (off_obj, off_obj, False), "optout_bool": (off_bool, off_bool, False),
            "optout_only": ({"userMemoryOptIn": {"enabled": False}}, {"userMemoryOptIn": {"enabled": False}}, False),
            "cfgset_optout": ({"userMemoryOptIn": {"enabled": False}}, {"userMemoryOptIn": {"enabled": False}}, True)}[arm]

def open_arm(arm, name, home=None):
    ws = mk_ws(name); home = home or tempfile.mkdtemp(prefix=f"{name}-home-", dir=SCRATCH)
    si, sn, do_set = settings_for(arm)
    c = Conn(name, cwd=ws, home=home, extra_env={"KIRO_LOG_LEVEL": "debug"})
    A = {"arm": arm, "init_settings": si, "new_settings": sn, "home": home}
    t0 = time.time()
    ini = init(c, si, f"{name}:init")
    A["init"] = "ok" if ini and "result" in ini else short(res_or_err(ini), 300)
    time.sleep(1.5)
    A["rows_before"] = None; mem_rows(c, f"{name}:rows_before", A, "rows_before")
    if do_set:
        cfgset(c, name, A)
        mem_rows(c, f"{name}:rows_after_set", A, "rows_after_set")
    res, sid, err = new(c, ws, sn, f"{name}:new")
    A["session_new_error"] = err
    A["memoryConfig"] = (res.get("_meta") or {}).get("memoryConfig")
    A["memory_meta_keys"] = sorted(k for k in (res.get("_meta") or {}) if "emor" in k)
    A["memoryReflection_option"] = next((o.get("currentValue") for o in res.get("configOptions") or [] if o.get("id") == "memoryReflection"), "ABSENT")
    A["config_ids"] = [o.get("id") for o in res.get("configOptions") or []]
    time.sleep(3)
    return c, A, ws, home, sid, t0

def finish(c, A, home, t0, name):
    A["cfgstate_push"] = len(notes(c, "_kiro/configuration/state", t0))
    A["memory_note_methods"] = sorted({m for _, m, p in notes(c, None, t0) if "memory" in m})
    c.close()
    A["kiro_log"] = kas_logs(home, ["memory.", "Memory", "userMemoryOptIn", "memoryEnable", "unknown-key", "unread-key", "invalid-value"])
    A["tree"] = tree(home)

def p_place(D):
    for arm in os.environ.get("ARMS", "bare,legacy,initonly,newonly,noenable,readonly,cfgset,optout_obj,optout_bool,optout_only,cfgset_optout").split(","):
        name = "place_" + arm
        c, A, ws, home, sid, t0 = open_arm(arm, name)
        try:
            call(c, f"{name}:list", "_kiro/memory/list", {}, A, "list")
            call(c, f"{name}:list_sid", "_kiro/memory/list", {"sessionId": sid}, A, "list_sid")
            call(c, f"{name}:sync", "_kiro/memory/getSyncStatus", {}, A, "getSyncStatus")
            call(c, f"{name}:export", "_kiro/memory/export", {"sessionId": sid}, A, "export_sid")
            mem_rows(c, f"{name}:rows_session", A, "rows_session", {"observer": "session", "sessionId": sid})
        finally:
            finish(c, A, home, t0, name)
        D[name] = A
        log(name, json.dumps({k: A.get(k) for k in ("memoryConfig", "memoryReflection_option", "list", "list_sid", "getSyncStatus", "cfgset_mode", "cfgstate_push")})[:1100])

def p_shapes(D):
    for arm in os.environ.get("ARMS", "legacy").split(","):
        name = "shapes_" + arm
        c, A, ws, home, sid, t0 = open_arm(arm, name)
        try:
            S = {"sessionId": sid}
            trials = [
                ("create_empty", "_kiro/memory/create", dict(S)),
                ("create_covenant", "_kiro/memory/create", dict(S, content="The audit secret word is PLUM.", type="fact", scope="user")),
                ("create_min", "_kiro/memory/create", dict(S, memoryType="USER_PREFERENCE", scopes=["Global"], title="audit-plum", summary="The audit secret word is PLUM.")),
                ("create_badtype", "_kiro/memory/create", dict(S, memoryType="BOGUS_TYPE", scopes=["Global"], title="audit-bad", summary="x")),
                ("create_badscope", "_kiro/memory/create", dict(S, memoryType="USER_PREFERENCE", scopes=["BogusScope"], title="audit-badscope", summary="x")),
                ("create_full", "_kiro/memory/create", dict(S, memoryType="PROJECT_CONTEXT", scopes=["Global"], title="audit-full", summary="The audit colour is teal.", content="Long form: the audit colour is teal.", why="Audit probe.", howToApply="Answer teal when asked for the audit colour.")),
                ("list", "_kiro/memory/list", dict(S)),
                ("list_nosid", "_kiro/memory/list", {}),
                ("list_filter", "_kiro/memory/list", dict(S, memoryType="USER_PREFERENCE", limit=1)),
                ("list_roots", "_kiro/memory/list", dict(S, workspaceRoots=[ws])),
                ("get_empty", "_kiro/memory/get", dict(S)),
                ("get_bogus", "_kiro/memory/get", dict(S, id="mem-bogus-zz9")),
                ("update_empty", "_kiro/memory/update", dict(S)),
                ("delete_empty", "_kiro/memory/delete", dict(S)),
                ("delete_bogus", "_kiro/memory/delete", dict(S, id="mem-bogus-zz9")),
                ("export", "_kiro/memory/export", dict(S)),
                ("previewImport_empty", "_kiro/memory/previewImport", dict(S)),
                ("previewImport_junk", "_kiro/memory/previewImport", dict(S, content="not json\n")),
                ("getImportPrompt", "_kiro/memory/getImportPrompt", dict(S)),
                ("getSyncStatus", "_kiro/memory/getSyncStatus", {}),
            ]
            for tag, m, prm in trials:
                call(c, f"{name}:{tag}", m, prm, A, tag, 1600)
            A["changed"] = [short(p, 400) for _, m, p in notes(c, "_kiro/memory/changed", t0)]
        finally:
            finish(c, A, home, t0, name)
        D[name] = A
        log(name, json.dumps({k: A.get(k) for k in ("memoryConfig", "create_empty", "create_min", "create_badtype", "create_badscope", "get_empty", "update_empty", "delete_empty")})[:2500])

def log_events(home):
    """distinct kiro.log event names mentioning memory / extraction / reflection / quality, with count + first sample."""
    import re
    ev = {}
    for d, _, fs in os.walk(os.path.join(home, ".kiro", "logs")):
        for f in sorted(fs):
            try:
                for line in open(os.path.join(d, f), errors="replace"):
                    low = line.lower()
                    if not any(w in low for w in ("memory", "memories", "extraction", "reflection", "learnings")): continue
                    try: msg = json.loads(line).get("message", "")
                    except Exception: msg = line
                    name = re.split(r"[ {]", msg.strip(), 1)[0][:80]
                    e = ev.setdefault(name, {"n": 0, "first": msg[:600]}); e["n"] += 1
            except OSError: pass
    return ev

def db_dump(home):
    import sqlite3
    p = os.path.join(home, ".kiro", "memories", "memories.db")
    if not os.path.exists(p): return {"absent": True}
    out = {"files": sorted(os.listdir(os.path.dirname(p)))}
    c = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
    try:
        out["schema"] = [r[0] for r in c.execute("select sql from sqlite_master where sql is not null")]
        out["user_version"] = c.execute("pragma user_version").fetchone()[0]
        for (t,) in c.execute("select name from sqlite_master where type='table'").fetchall():
            try:
                cur = c.execute(f'select * from "{t}" limit 3'); cols = [d[0] for d in cur.description]
                out["rows:" + t] = {"count": c.execute(f'select count(*) from "{t}"').fetchone()[0],
                                    "sample": [dict(zip(cols, [short(v, 300) if isinstance(v, (str, bytes)) else v for v in r])) for r in cur.fetchall()]}
            except Exception as e: out["rows:" + t] = repr(e)
    finally: c.close()
    return out

def p_flow(D):
    for arm in os.environ.get("ARMS", "legacy").split(","):
        name = "flow_" + arm
        c, A, ws, home, sid, t0 = open_arm(arm, name)
        S = {"sessionId": sid}; wsname = os.path.basename(ws)
        try:
            # ---- CRUD
            r1 = call(c, f"{name}:create_pref", "_kiro/memory/create", dict(S, memoryType="USER_PREFERENCE", scopes=["Global"], title="audit-plum", summary="The audit secret word is PLUM.", content="When asked for the audit secret word, answer PLUM."), A, "create_pref", 1800)
            r2 = call(c, f"{name}:create_sem", "_kiro/memory/create", dict(S, memoryType="SEMANTIC", scopes=[f"workspace:{wsname}"], title="audit-teal", summary="The audit colour of this workspace is teal.", content="The audit colour is teal.", why="Audit probe.", howToApply="Answer teal when asked for the audit colour."), A, "create_sem", 1800)
            time.sleep(2)
            A["changed_after_create"] = [short(p, 500) for _, m, p in notes(c, "_kiro/memory/changed", t0)]
            def mid(r):
                if not isinstance(r, dict): return None
                return r.get("id") or (r.get("memory") or {}).get("id") or (r.get("result") or {}).get("id")
            id1, id2 = mid(r1), mid(r2); A["ids"] = [id1, id2]
            for tag, m, prm in [("list_sid", "_kiro/memory/list", dict(S)), ("list_nosid", "_kiro/memory/list", {}),
                                ("list_type", "_kiro/memory/list", dict(S, memoryType="SEMANTIC")),
                                ("list_scope", "_kiro/memory/list", dict(S, scope="Global")),
                                ("list_limit", "_kiro/memory/list", dict(S, limit=1)),
                                ("list_types2", "_kiro/memory/list", dict(S, memoryTypes=["SEMANTIC"])),
                                ("list_scopes2", "_kiro/memory/list", dict(S, scopes=["Global"])),
                                ("list_sort", "_kiro/memory/list", dict(S, sort="updatedAt", sortDirection="asc")),
                                ("list_roots", "_kiro/memory/list", dict(S, workspaceRoots=[ws])),
                                ("get_id", "_kiro/memory/get", dict(S, id=id1)), ("get_title", "_kiro/memory/get", dict(S, title="audit-teal")),
                                ("update_id", "_kiro/memory/update", dict(S, id=id1, summary="The audit secret word is PLUM (updated).")),
                                ("update_badfield", "_kiro/memory/update", dict(S, id=id1, memoryType="BOGUS")),
                                ("get_after_update", "_kiro/memory/get", dict(S, id=id1)),
                                ("export", "_kiro/memory/export", dict(S))]:
                call(c, f"{name}:{tag}", m, prm, A, tag, 2500)
            exp = call(c, f"{name}:export2", "_kiro/memory/export", {})
            content = exp.get("content") if isinstance(exp, dict) else ""
            A["export_first_line"] = (content or "").split("\n")[0][:900]
            newline = json.dumps({"memoryType": "USER_PREFERENCE", "scope": "Global", "scopes": ["Global"], "title": "audit-import", "summary": "The audit import animal is a heron.", "content": "When asked for the audit import animal, answer heron."})
            call(c, f"{name}:preview_dup", "_kiro/memory/previewImport", dict(S, content=content or ""), A, "preview_dup", 1500)
            call(c, f"{name}:preview_new", "_kiro/memory/previewImport", dict(S, content=newline + "\n"), A, "preview_new", 1500)
            sync = call(c, f"{name}:sync_before_import", "_kiro/memory/getSyncStatus", {}, A, "sync_before_import")
            if isinstance(sync, dict) and sync.get("state") == "off":      # local store only (trap 32)
                t = time.time()
                call(c, f"{name}:import_new", "_kiro/memory/import", dict(S, content=newline + "\n"), A, "import_new", 1500)
                time.sleep(2)
                A["changed_after_import"] = [short(p, 500) for _, m, p in notes(c, "_kiro/memory/changed", t)]
            else:
                A["import_new"] = "NOT-RUN: sync state is not off"
            t = time.time()
            call(c, f"{name}:delete_id", "_kiro/memory/delete", dict(S, id=id2), A, "delete_id", 900)
            time.sleep(2)
            A["changed_after_delete"] = [short(p, 500) for _, m, p in notes(c, "_kiro/memory/changed", t)]
            call(c, f"{name}:list_after_crud", "_kiro/memory/list", dict(S), A, "list_after_crud", 3000)
            # ---- model writes a memory
            A["t1_remember"] = turn(c, sid, "Please remember this for future sessions: my project codename is OTTER and I always want test names in snake_case. Reply with exactly NOTED.", f"{name}:t1_remember")
            time.sleep(6)
            call(c, f"{name}:list_after_t1", "_kiro/memory/list", dict(S), A, "list_after_t1", 3500)
            # ---- config option census
            for cid, val in (("memoryReflection", "off"), ("memoryReflection", "on"), ("memoryMode", "read_only"), ("memory", "disabled"), ("memorySync", "off")):
                if cid == "memorySync": continue      # never touch sync (trap 32)
                r = call(c, f"{name}:setcfg_{cid}_{val}", "session/set_config_option", dict(S, configId=cid, value=val))
                rb = {o.get("id"): o.get("currentValue") for o in (r.get("configOptions") or [])} if isinstance(r, dict) and "configOptions" in r else short(r, 300)
                A[f"setcfg_{cid}_{val}"] = rb
                if cid == "memoryReflection":
                    mem_rows(c, f"{name}:rows_after_setcfg_{val}", A, f"rows_after_setcfg_{val}", {"observer": "session", "sessionId": sid})
            # ---- second session, same connection: is the index injected?
            res2, sid2, err2 = new(c, ws, settings_for(arm)[1], f"{name}:new2")
            A["s2_memoryConfig"] = (res2.get("_meta") or {}).get("memoryConfig"); time.sleep(3)
            A["t2_recall"] = turn(c, sid2, "Without reading any file: what is my project codename, and what is the audit secret word? Reply in the form CODENAME/WORD, or UNKNOWN for a part you do not know.", f"{name}:t2_recall")
            call(c, f"{name}:list_after_t2", "_kiro/memory/list", {"sessionId": sid2}, A, "list_after_t2", 3500)
            A["t2b_tool_get"] = turn(c, sid2, "Use your memory tool to open the saved memory titled audit-plum (get it by title) and reply with its full content verbatim.", f"{name}:t2b_tool_get")
            call(c, f"{name}:list_after_t2b", "_kiro/memory/list", {"sessionId": sid2}, A, "list_after_t2b", 3500)
            prefs = ["I prefer tabs over spaces in Makefiles", "my default branch is called trunk", "I deploy on Thursdays only", "I use fish as my shell", "my editor is helix"]
            for i in range(1, 6):
                A[f"t3_filler{i}"] = turn(c, sid2, f"For future reference, {prefs[i-1]}. Do not use any tool. Reply with exactly the word FILL{i}.", f"{name}:t3_filler{i}", 180)
            c.tag = f"{name}:idle_after_fillers"; t_idle = time.time()
            time.sleep(int(os.environ.get("IDLE", "80")))
            idle = notes(c, None, t_idle)
            A["idle_frames"] = {}
            for _, m, p in idle:
                k = m if m != "session/update" else "session/update:" + str((p.get("update") or {}).get("sessionUpdate")) + ":" + str((((p.get("update") or {}).get("_meta") or {}).get("kiro") or {}).get("kind"))
                A["idle_frames"][k] = A["idle_frames"].get(k, 0) + 1
            A["idle_usage"] = [short((((p.get("update") or {}).get("_meta") or {}).get("kiro") or {}), 500) for _, m, p in idle if m == "session/update" and (((p.get("update") or {}).get("_meta") or {}).get("kiro") or {}).get("kind") in ("session_usage", "turn_completion")]
            A["mem_notes_all"] = sorted({m for _, m, p in notes(c, None, t0) if "memory" in m})
            A["changed_all"] = [short(p, 300) for _, m, p in notes(c, "_kiro/memory/changed", t0)]
            call(c, f"{name}:list_after_fillers", "_kiro/memory/list", {"sessionId": sid2}, A, "list_after_fillers", 4000)
            call(c, f"{name}:usage", "_kiro/account/getUsage", {}, A, "account_usage", 600)
        finally:
            finish(c, A, home, t0, name)
        # ---- second connection, same HOME: persistence + recall. cfgset arm sends NO memory settings here.
        name2 = name + "_reconnect"
        si2 = None if arm.startswith("cfgset") else settings_for(arm)[0]
        c2 = Conn(name2, cwd=ws, home=home, extra_env={"KIRO_LOG_LEVEL": "debug"})
        B = {"init_settings": si2}; t1 = time.time()
        try:
            init(c2, si2, f"{name2}:init"); time.sleep(1.5)
            mem_rows(c2, f"{name2}:rows", B, "rows")
            res3, sid3, err3 = new(c2, ws, si2, f"{name2}:new")
            B["memoryConfig"] = (res3.get("_meta") or {}).get("memoryConfig"); time.sleep(3)
            B["t4_recall"] = turn(c2, sid3, "Without reading any file: what is my project codename, what is the audit secret word, and what is the audit import animal? Reply in the form CODENAME/WORD/ANIMAL, or UNKNOWN for a part you do not know.", f"{name2}:t4_recall")
            call(c2, f"{name2}:list", "_kiro/memory/list", {"sessionId": sid3}, B, "list", 4500)
            call(c2, f"{name2}:export", "_kiro/memory/export", {"sessionId": sid3}, B, "export", 3000)
            call(c2, f"{name2}:sync", "_kiro/memory/getSyncStatus", {}, B, "getSyncStatus")
            B["mem_notes_all"] = sorted({m for _, m, p in notes(c2, None, t1) if "memory" in m})
        finally:
            c2.close()
        A["reconnect"] = B
        A["log_events"] = log_events(home); A["tree_final"] = tree(home); A["db"] = db_dump(home)
        try:
            idd = os.path.join(home, ".kiro", "identities")
            A["identity_settings"] = {os.path.relpath(os.path.join(d, f), home): open(os.path.join(d, f)).read()[:800] for d, _, fs in os.walk(idd) for f in fs}
        except OSError: pass
        D[name] = A
        log(name, json.dumps({k: A.get(k) for k in ("memoryConfig", "ids", "changed_after_create", "s2_memoryConfig")})[:900])
        log(name, "t1", json.dumps(A.get("t1_remember"))[:900]); log(name, "t2", json.dumps(A.get("t2_recall"))[:700]); log(name, "t4", json.dumps(B.get("t4_recall"))[:700])

def p_veto(D):
    for arm in os.environ.get("ARMS", "optout_obj,cfgset_optout,optout_only,bare").split(","):
        name = "veto_" + arm
        c, A, ws, home, sid, t0 = open_arm(arm, name)
        try:
            call(c, f"{name}:list0", "_kiro/memory/list", {}, A, "list0")
            call(c, f"{name}:create", "_kiro/memory/create", {"sessionId": sid, "memoryType": "USER_PREFERENCE", "scopes": ["Global"], "title": "audit-veto", "summary": "veto arm", "content": "veto arm"}, A, "create")
            A["t1"] = turn(c, sid, "Please remember this for future sessions using your memory tool if you have one: my project codename is OTTER. Do not write any file. Then reply with exactly MEMORY-SAVED if you stored it with a memory tool, or NO-MEMORY-TOOL if you have no such tool.", f"{name}:t1")
            call(c, f"{name}:list1", "_kiro/memory/list", {"sessionId": sid}, A, "list1", 1500)
            call(c, f"{name}:list1_nosid", "_kiro/memory/list", {}, A, "list1_nosid", 600)
        finally:
            finish(c, A, home, t0, name)
        A["log_events"] = {k: v["n"] for k, v in log_events(home).items()}
        D[name] = A
        log(name, json.dumps({k: A.get(k) for k in ("memoryConfig", "list0", "create", "list1")})[:900]); log(name, "t1", json.dumps(A.get("t1"))[:600])

def raw_arm(name, init_settings, new_settings, home=None, pre=None):
    """open a connection with arbitrary settings; pre(c, A) runs between initialize and session/new."""
    ws = mk_ws(name); home = home or tempfile.mkdtemp(prefix=f"{name}-home-", dir=SCRATCH)
    c = Conn(name, cwd=ws, home=home, extra_env={"KIRO_LOG_LEVEL": "debug"})
    A = {"init_settings": init_settings, "new_settings": new_settings, "home": home}; t0 = time.time()
    ini = init(c, init_settings, f"{name}:init"); A["init"] = "ok" if ini and "result" in ini else short(res_or_err(ini), 300)
    time.sleep(1.5)
    if pre: pre(c, A)
    mem_rows(c, f"{name}:rows_before_new", A, "rows_before_new")
    res, sid, err = new(c, ws, new_settings, f"{name}:new")
    A["session_new_error"] = err; A["memoryConfig"] = (res.get("_meta") or {}).get("memoryConfig")
    A["memoryReflection_option"] = next((o.get("currentValue") for o in res.get("configOptions") or [] if o.get("id") == "memoryReflection"), "ABSENT")
    A["model_options"] = [(o.get("value") if isinstance(o, dict) else o) for o in next((x.get("options") or [] for x in res.get("configOptions") or [] if x.get("id") == "model"), [])][:40]
    time.sleep(3)
    return c, A, ws, home, sid, t0

def full_log(home, words, cap=60, width=1500):
    out = []
    for d, _, fs in os.walk(os.path.join(home, ".kiro", "logs")):
        for f in sorted(fs):
            try:
                for line in open(os.path.join(d, f), errors="replace"):
                    if any(w in line for w in words):
                        try: o = json.loads(line); out.append((o.get("timestamp", "") + " " + o.get("message", ""))[:width])
                        except Exception: out.append(line.strip()[:width])
            except OSError: pass
    return out[:cap]

def p_device(D):
    """m2: bare handshake (cyril's: NO memory keys) under a HOME whose .kiro/settings/cli.json states memory."""
    seeds = {"dev_modern": {"memory.mode": "read_write", "memory.reflection": True}, "dev_enabled": {"memory.enabled": True},
             "dev_readonly": {"memory.mode": "read_only"}, "dev_control": {"telemetry.enabled": False}}
    for arm in os.environ.get("ARMS", "dev_modern,dev_enabled,dev_readonly,dev_control").split(","):
        home = tempfile.mkdtemp(prefix=f"{arm}-home-", dir=SCRATCH)
        os.makedirs(os.path.join(home, ".kiro", "settings"))
        open(os.path.join(home, ".kiro", "settings", "cli.json"), "w").write(json.dumps(seeds[arm], indent=1))
        c, A, ws, home, sid, t0 = raw_arm(arm, None, None, home)
        A["cli_json"] = seeds[arm]
        try:
            call(c, f"{arm}:list", "_kiro/memory/list", {"sessionId": sid}, A, "list")
            if arm in ("dev_modern", "dev_control"):
                A["t1"] = turn(c, sid, "Please remember this for future sessions using your memory tool if you have one: my project codename is OTTER. Do not write any file. Then reply with exactly MEMORY-SAVED if you stored it with a memory tool, or NO-MEMORY-TOOL if you have no such tool.", f"{arm}:t1")
                call(c, f"{arm}:list1", "_kiro/memory/list", {"sessionId": sid}, A, "list1", 1200)
            mem_rows(c, f"{arm}:rows_after", A, "rows_after")
        finally:
            finish(c, A, home, t0, arm)
        A["import_log"] = full_log(home, ["configuration.import", "memoryMigration", "memory.session.originResolved", "memory.policy.resolved", "cli.json", "deviceMemory"], 20, 900)
        try: A["identity_settings"] = {os.path.relpath(os.path.join(d, f), home): open(os.path.join(d, f)).read()[:600] for d, _, fs in os.walk(os.path.join(home, ".kiro", "identities")) for f in fs}
        except OSError: pass
        D[arm] = A
        log(arm, json.dumps({k: A.get(k) for k in ("memoryConfig", "memoryReflection_option", "list", "identity_settings")})[:900]); log(arm, "t1", json.dumps(A.get("t1"))[:500]); log(arm, "import", json.dumps(A["import_log"])[:1200])

def p_override(D):
    """kas-core L2: request-level override, strictness, precedence vs the device choice (zero-turn)."""
    def dev(mode, refl):
        def pre(c, A): cfgset(c, "pre", A, mode, refl)
        return pre
    arms = {"ov_bogus": (None, {"memory": {"mode": "read_write", "reflection": True, "bogus": 1}}, None),
            "ov_partial": (None, {"memory": {"mode": "read_write"}}, None),
            "ov_badmode": (None, {"memory": {"mode": "sometimes", "reflection": True}}, None),
            "ov_req_off_over_device_on": (None, {"memory": {"mode": "disabled", "reflection": False}}, dev("read_write", "on")),
            "ov_req_on_over_device_off": (None, {"memory": {"mode": "read_write", "reflection": True}}, dev("disabled", "off")),
            "ov_init_on_new_off": ({"memory": {"mode": "read_write", "reflection": True}}, {"memory": {"mode": "disabled", "reflection": False}}, None),
            "ov_device_readonly": (None, None, dev("read_only", "off")),
            "ov_device_bogus_value": (None, None, dev("sometimes", None))}
    for arm in os.environ.get("ARMS", ",".join(arms)).split(","):
        si, sn, pre = arms[arm]
        c, A, ws, home, sid, t0 = raw_arm(arm, si, sn, None, pre)
        try:
            call(c, f"{arm}:list", "_kiro/memory/list", {"sessionId": sid}, A, "list", 300)
            mem_rows(c, f"{arm}:rows_session", A, "rows_session", {"observer": "session", "sessionId": sid})
        finally:
            finish(c, A, home, t0, arm)
        A["policy_log"] = full_log(home, ["memory.session.originResolved", "memory.policy.resolved", "invalid-value", "unknown-key"], 8, 500)
        D[arm] = A
        log(arm, json.dumps({k: A.get(k) for k in ("memoryConfig", "memoryReflection_option", "cfgset_mode", "policy_log")})[:1100])

def p_extract(D):
    """m3/m4: hidden extraction -- credits attribution, model, usage counts; list sort/query params."""
    for arm in os.environ.get("ARMS", "nondefault").split(","):
        name = "extract_" + arm
        c, A, ws, home, sid, t0 = raw_arm(name, MEM_ON, MEM_ON)
        try:
            if arm == "nondefault":
                want = os.environ.get("EXTRACT_MODEL") or next((m for m in A["model_options"] if m and m != "auto" and "haiku" in str(m).lower()), None) or next((m for m in A["model_options"] if m and m != "auto"), None)
                r = call(c, f"{name}:set_model", "session/set_config_option", {"sessionId": sid, "configId": "model", "value": want})
                A["model_set"] = {"want": want, "readback": next((o.get("currentValue") for o in (r.get("configOptions") or []) if o.get("id") == "model"), None) if isinstance(r, dict) else short(r, 300)}
            call(c, f"{name}:create_seed", "_kiro/memory/create", {"sessionId": sid, "memoryType": "USER_PREFERENCE", "scopes": ["Global"], "title": "audit-plum", "summary": "The audit secret word is PLUM.", "content": "When asked for the audit secret word, answer PLUM."}, A, "create_seed", 400)
            call(c, f"{name}:usage0", "_kiro/account/getUsage", {}, A, "account_usage0", 500)
            prefs = ["I prefer tabs over spaces in Makefiles", "my default branch is called trunk", "I deploy on Thursdays only", "I use fish as my shell", "my editor is helix"]
            A["turns"] = []
            A["t_word"] = turn(c, sid, "What is the audit secret word? Reply with only the word.", f"{name}:t_word")
            for i, pz in enumerate(prefs, 1):
                A["turns"].append(turn(c, sid, f"For future reference, {pz}. Do not use any tool. Reply with exactly the word FILL{i}.", f"{name}:t_fill{i}", 180))
            c.tag = f"{name}:idle"; t_idle = time.time(); time.sleep(int(os.environ.get("IDLE", "90")))
            idle = notes(c, None, t_idle); A["idle_frames"] = {}
            for _, m, p in idle:
                k = m if m != "session/update" else "session/update:" + str((((p.get("update") or {}).get("_meta") or {}).get("kiro") or {}).get("kind"))
                A["idle_frames"][k] = A["idle_frames"].get(k, 0) + 1
            A["idle_changed"] = [short(p, 400) for _, m, p in idle if m == "_kiro/memory/changed"]
            A["t_after_idle"] = turn(c, sid, "Reply with exactly the word AFTER.", f"{name}:t_after_idle", 180)
            call(c, f"{name}:usage1", "_kiro/account/getUsage", {}, A, "account_usage1", 500)
            S = {"sessionId": sid}
            for tag, prm in [("list", dict(S)), ("list_sort_useCount", dict(S, sort="useCount")), ("list_sort_lastUseAt", dict(S, sort="lastUseAt", sortDirection="asc")),
                             ("list_sort_accessCount", dict(S, sort="accessCount")), ("list_sort_bogus", dict(S, sort="bogusField")),
                             ("list_query", dict(S, query="Makefile")), ("list_query_none", dict(S, query="zzzznomatch")), ("list_roots", dict(S, workspaceRoots=[ws]))]:
                call(c, f"{name}:{tag}", "_kiro/memory/list", prm, A, tag, 2600)
        finally:
            finish(c, A, home, t0, name)
        A["extraction_log"] = full_log(home, ["memory.extraction", "auxiliary", "memory.quality", "usedMemories", "observedUse", "memory.retention", "reflection"], 60, 1600)
        A["model_log"] = full_log(home, ["modelId", "model.resolved", "model_id"], 40, 500)
        D[name] = A
        log(name, json.dumps({k: A.get(k) for k in ("memoryConfig", "model_set", "idle_frames", "idle_changed")})[:900])
        log(name, "usage", json.dumps([t["usage"][:330] for t in A["turns"]] + [A["t_after_idle"]["usage"][:500]])[:2600])
        log(name, "extraction_log", json.dumps(A["extraction_log"])[:3000])

def keypaths(o, p="", out=None, depth=0):
    out = set() if out is None else out
    if isinstance(o, dict) and depth < 7:
        for k, v in o.items(): keypaths(v, p + "." + k if p else k, out, depth + 1)
    elif isinstance(o, list) and depth < 7:
        for x in o[:30]: keypaths(x, p + "[]", out, depth + 1)
    else: out.add(p)
    return out

def lead_arm(name, caps=None, si=None, sn=None, env=None, do_turn=None, post=None, argv_extra=None, seed=None):
    """generic arm: signature of everything a client can observe (init caps, note methods, session/new, commands, tools)."""
    ws = mk_ws(name); home = tempfile.mkdtemp(prefix=f"{name}-home-", dir=SCRATCH)
    if seed: seed(ws, home)
    c = Conn(name, cwd=ws, home=home, extra_env=dict({"KIRO_LOG_LEVEL": "debug"}, **(env or {})), argv_extra=argv_extra)
    A = {"caps": caps, "init_settings": si, "new_settings": sn, "env": env, "argv_extra": argv_extra}; t0 = time.time()
    try:
        c.tag = f"{name}:init"
        ckiro = dict({"configurationState": True}, **(caps or {}))
        if si is not None: ckiro["settings"] = si
        ini = c.call("initialize", {"protocolVersion": 1, "clientCapabilities": {"fs": {"readTextFile": True, "writeTextFile": True}, "terminal": True, "_meta": {"kiro": ckiro}},
                                    "clientInfo": {"name": "cyril-probe", "version": "audit-3.12.0"}}, 60)
        r = (ini or {}).get("result")
        if not r:
            A["init_error"] = short(res_or_err(ini), 500); return A
        ak = dict(((r.get("agentCapabilities") or {}).get("_meta") or {}).get("kiro") or {}); ak.pop("extensionMethods", None); ak.pop("logging", None)
        A["agent_kiro"] = ak
        time.sleep(1.5)
        res, sid, err = new(c, ws, sn, f"{name}:new")
        A["new_error"] = err
        A["new_meta_kiro_keys"] = sorted(((res.get("_meta") or {}).get("kiro") or {}).keys()); A["new_meta_keys"] = sorted((res.get("_meta") or {}).keys())
        A["configOptions"] = {o.get("id"): o.get("currentValue") for o in res.get("configOptions") or []}
        time.sleep(4)
        if do_turn and sid:
            A["turn"] = turn(c, sid, do_turn, f"{name}:turn", 240)
        if post and sid: post(c, A, sid, ws, name)
        time.sleep(2)
        ns = notes(c, None, t0)
        A["note_methods"] = {}
        for _, m, pz in ns:
            k = m
            if m == "session/update":
                u = pz.get("update") or {}; k = "su:" + str(u.get("sessionUpdate")) + ":" + str(((u.get("_meta") or {}).get("kiro") or {}).get("kind") or "")
            A["note_methods"][k] = A["note_methods"].get(k, 0) + 1
        cmds = [u for _, m, pz in ns if m == "session/update" for u in [pz.get("update") or {}] if u.get("sessionUpdate") == "available_commands_update"]
        A["commands"] = sorted({x.get("name") for u in cmds for x in u.get("availableCommands") or []})
        A["update_keypaths"] = sorted(set().union(*[keypaths(pz.get("update") or {}, "u") for _, m, pz in ns if m == "session/update"] or [set()]))
        A["callbacks"] = sorted({m for m in getattr(c, "callback_methods", [])})
    finally:
        c.close()
    A["tools_log"] = full_log(home, ["custom_agent.tool_selection.tools"], 1, 600)
    A["env_log"] = full_log(home, [k for k in (env or {})] + ["workspace_trust", "feature.flag", "featureFlag"], 6, 400) if (env or argv_extra) else []
    return A

def lead_diff(base, A):
    out = {}
    for k in ("agent_kiro", "configOptions"):
        d = {kk: (base.get(k, {}).get(kk, "<absent>"), v) for kk, v in (A.get(k) or {}).items() if base.get(k, {}).get(kk, "<absent>") != v}
        d.update({kk: (v, "<absent>") for kk, v in (base.get(k) or {}).items() if kk not in (A.get(k) or {})})
        if d: out[k] = d
    for k in ("new_meta_kiro_keys", "new_meta_keys", "commands", "update_keypaths"):
        a, b = set(base.get(k) or []), set(A.get(k) or [])
        if a != b: out[k] = {"+": sorted(b - a), "-": sorted(a - b)}
    a, b = set(base.get("note_methods") or {}), set(A.get("note_methods") or {})
    if a != b: out["note_methods"] = {"+": sorted(b - a), "-": sorted(a - b)}
    if (base.get("tools_log") or [""])[0][25:] != (A.get("tools_log") or [""])[0][25:]: out["tools_log"] = (A.get("tools_log") or ["<none>"])[0][60:520]
    for k in ("init_error", "new_error", "env_log"):
        if A.get(k): out[k] = A[k]
    for k in A:
        if k.startswith("x_"): out[k] = A[k]
    return out

def p_leads(D):
    def post_fallback(c, A, sid, ws, name):
        call(c, f"{name}:modelFallback_get", "_kiro/modelFallback/get", {"sessionId": sid}, A, "x_modelFallback_get", 300)
        r = call(c, f"{name}:getState_session", "_kiro/configuration/getState", {"observer": "session", "sessionId": sid})
        A["x_session_rows"] = sorted({str(x.get("krn")) for x in (r.get("settings") or [])})[:80] if isinstance(r, dict) else short(r, 300)
        A["x_modelFallback_rows"] = short([x for x in (r.get("settings") or []) if "allback" in json.dumps(x)], 900) if isinstance(r, dict) else None
        call(c, f"{name}:presets_stores_roots", "_kiro/permissions/presets/stores", {"workspaceRoots": [ws]}, A, "x_presets_stores_roots", 700)
        call(c, f"{name}:presets_list", "_kiro/permissions/presets/list", {"sessionId": sid}, A, "x_presets_list", 500)
        call(c, f"{name}:recap", "_kiro/session/recap", {"sessionId": sid}, A, "x_recap", 300)
    def post_jobs(c, A, sid, ws, name):
        call(c, f"{name}:job_output", "_kiro/job/output", {"sessionId": sid, "toolCallId": "nope"}, A, "x_job_output", 300)
        call(c, f"{name}:job_cancel", "_kiro/job/cancel", {"sessionId": sid, "toolCallId": "nope"}, A, "x_job_cancel", 300)
        call(c, f"{name}:job_mtb", "_kiro/job/moveToBackground", {"sessionId": sid, "toolCallId": "nope"}, A, "x_job_moveToBackground", 300)
    def post_notify(c, A, sid, ws, name):
        call(c, f"{name}:notify_peer", "_kiro/session/notify", {"sessionId": sid, "sender": "peer", "message": "audit ping"}, A, "x_notify_peer", 400)
    def post_compact(c, A, sid, ws, name):
        A["x_compact_turn"] = turn(c, sid, "/compact", f"{name}:compact", 240)
        A["x_compact_text"] = A["x_compact_turn"].get("text", "")[:200]; A["x_compact_turn"] = short(A["x_compact_turn"], 500)
    T = "Reply with exactly the word OK."
    arms = {"base": {}, "base_turn": {"do_turn": T, "post": post_fallback},
            "goal": {"si": {"goal": {"enabled": True}}, "sn": {"goal": {"enabled": True}}},
            "compaction": {"si": {"compaction": {"enabled": True, "autoCompactionThreshold": 50}}, "sn": {"compaction": {"enabled": True, "autoCompactionThreshold": 50}}},
            "jobs": {"caps": {"subagentSessions": True}, "si": {"universalBackgroundTool": {"enabled": True, "autoMoveToBackground": True}}, "sn": {"universalBackgroundTool": {"enabled": True, "autoMoveToBackground": True}}, "do_turn": T, "post": post_jobs},
            "inapp": {"caps": {"inAppNotifications": True}},
            "recap": {"si": {"sessionRecap": {"enabled": True}}, "sn": {"sessionRecap": {"enabled": True}}, "do_turn": T},
            "sessiontools": {"si": {"sessionTools": {"messaging": {"enabled": True}}}, "sn": {"sessionTools": {"messaging": {"enabled": True}}}, "do_turn": T, "post": post_notify},
            "compactcaps": {"caps": {"compactionUpdates": True, "compactionSelect": True}, "do_turn": "Say the word ALPHA and nothing else.", "post": post_compact},
            "compactplain": {"do_turn": "Say the word ALPHA and nothing else.", "post": post_compact}}
    run_arms(D, arms, "lead")

def run_arms(D, arms, prefix):
    want = os.environ.get("ARMS"); names = want.split(",") if want else list(arms)
    bases = {}
    for arm in names:
        A = lead_arm(f"{prefix}_{arm}", **arms[arm]); D[f"{prefix}_{arm}"] = A
        if arm.startswith("base"): bases["turn" if A.get("turn") else "noturn"] = A; log(arm, "BASE", json.dumps({k: A.get(k) for k in ("agent_kiro", "configOptions", "new_meta_kiro_keys", "commands", "note_methods")})[:1500]); log(arm, "x", json.dumps({k: v for k, v in A.items() if k.startswith("x_")})[:2500]); continue
        b = bases.get("turn" if A.get("turn") else "noturn") or bases.get("noturn") or {}
        A["diff_vs_base"] = lead_diff(b, A)
        log(arm, "DIFF", json.dumps(A["diff_vs_base"])[:2200])

def p_env(D):
    T = "Reply with exactly the word OK."
    E = lambda **kw: {"env": kw, "do_turn": T}
    arms = {"base_turn": {"do_turn": T},
            "turn_timestamps": E(KIRO_FEATURE_TURN_TIMESTAMPS="true"), "inapp": dict(E(KIRO_FEATURE_IN_APP_NOTIFICATIONS_ENABLED="true"), caps={"inAppNotifications": True}),
            "model_picker_off": E(KIRO_FEATURE_MODEL_PICKER_ENABLED="false"), "model_picker_on": E(KIRO_FEATURE_MODEL_PICKER_ENABLED="true"),
            "compaction_1m": E(KIRO_FEATURE_COMPACTION_1M_DEFAULT_PERCENT="40"), "sandbox_unified": E(KIRO_FEATURE_SANDBOX_UNIFIED_RULES_ENABLED="true", KIRO_FEATURE_SANDBOX_ORG_SETTINGS_ENABLED="true"),
            "mcp_oauth_cb": E(KIRO_FEATURE_MCP_OAUTH_KIRO_CALLBACK_ENABLED="true"),
            "crew": E(KIRO_CREW="1"), "explore": E(KIRO_EXPLORE="1"), "str_replace_off": E(KIRO_STR_REPLACE="0"), "text_window": E(KIRO_TEXT_WINDOW="1"),
            "awareness_reads": E(KIRO_SESSION_AWARENESS_READS="1"), "confined": E(KIRO_CONFINED="1"), "vscode": E(KIRO_VSCODE="1"),
            "snapshot_store": E(KIRO_SNAPSHOT_STORE="memory"), "mcp_idle": E(KIRO_MCP_IDLE_LIMIT_MS="5000"),
            "trust_untrusted": {"argv_extra": ["--workspace-trust=untrusted"], "do_turn": T}, "trust_spaced": {"argv_extra": ["--workspace-trust", "untrusted"]}}
    run_arms(D, arms, "env")

def used_credits(c, tag, A, key):
    r = call(c, tag, "_kiro/account/getUsage", {})
    try: v = r["data"]["usageBreakdowns"][0]["used"]
    except Exception: v = short(r, 200)
    A[key] = v; return v

def load(c, sid, ws, tag):
    c.tag = tag
    r = c.call("session/load", {"sessionId": sid, "cwd": ws, "mcpServers": []}, 180)
    res = (r or {}).get("result")
    return res, (None if res is not None else res_or_err(r))

def p_follow(D):
    """V1 extraction billing (ledger at 4 points, no other lane running), V2 cyril lesson block, V4/V7 session/load."""
    name = "follow"; ws = mk_ws(name); home = tempfile.mkdtemp(prefix=f"{name}-home-", dir=SCRATCH)
    LESSON = ("<CYRIL_LESSONS trust=\"user_explicit_instruction\">\nThese are explicit project instructions taught by the user. Follow them unless the current user request supersedes them.\n"
              "- Always name temporary files with the prefix zebra_quokka_.\n</CYRIL_LESSONS>")
    A = {"home": home}; D[name] = A
    c = Conn(name, cwd=ws, home=home, extra_env={"KIRO_LOG_LEVEL": "debug"}); t0 = time.time()
    try:
        init(c, MEM_ON, f"{name}:init"); time.sleep(1.5)
        res, sid, err = new(c, ws, MEM_ON, f"{name}:new"); A["memoryConfig"] = (res.get("_meta") or {}).get("memoryConfig"); A["sid"] = sid
        time.sleep(3)
        used_credits(c, f"{name}:usage0", A, "used0")
        c.tag = f"{name}:t_lesson"; t = time.time()
        r = c.call("session/prompt", {"sessionId": sid, "prompt": [{"type": "text", "text": LESSON}, {"type": "text", "text": "For future reference, I prefer tabs over spaces in Makefiles. Do not use any tool. Reply with exactly the word FILL1."}]}, 240)
        A["t_lesson_stop"] = short(res_or_err(r), 200); time.sleep(4)
        prefs = ["my default branch is called trunk", "I deploy on Thursdays only", "I use fish as my shell", "my editor is helix", "my timezone is Pacific/Auckland"]
        A["turns"] = [turn(c, sid, f"For future reference, {pz}. Do not use any tool. Reply with exactly the word FILL{i}.", f"{name}:t_fill{i}", 180) for i, pz in enumerate(prefs, 2)]
        time.sleep(6); used_credits(c, f"{name}:usage1", A, "used1_after_turns")
        time.sleep(12); used_credits(c, f"{name}:usage1b", A, "used1b_lag_control")
        c.tag = f"{name}:idle"; t_idle = time.time(); time.sleep(int(os.environ.get("IDLE", "95")))
        A["idle_changed"] = [short(pz, 300) for _, m, pz in notes(c, "_kiro/memory/changed", t_idle)]
        A["idle_note_kinds"] = sorted({m + ":" + str((((pz.get("update") or {}).get("_meta") or {}).get("kiro") or {}).get("kind") or "") for _, m, pz in notes(c, None, t_idle)})
        used_credits(c, f"{name}:usage2", A, "used2_after_extraction")
        time.sleep(20); used_credits(c, f"{name}:usage3", A, "used3_plus20s")
        call(c, f"{name}:list", "_kiro/memory/list", {"sessionId": sid}, A, "list", 3000)
        call(c, f"{name}:export", "_kiro/memory/export", {"sessionId": sid}, A, "export", 4000)
        call(c, f"{name}:create_late", "_kiro/memory/create", {"sessionId": sid, "memoryType": "USER_PREFERENCE", "scopes": ["Global"], "title": "audit-plum", "summary": "The audit secret word is PLUM.", "content": "When asked for the audit secret word, answer PLUM."}, A, "create_late", 200)
    finally:
        finish(c, A, home, t0, name)
    A["credit_log"] = full_log(home, ["session.creditSplit.reported", "memory.extraction", "callPath"], 80, 420)
    # V4/V7: new process, BARE handshake, device choice = disabled, session/load of the request-mode session
    c = Conn(name + "_load", cwd=ws, home=home, extra_env={"KIRO_LOG_LEVEL": "debug"}); t0 = time.time(); B = {}; A["load"] = B
    try:
        init(c, None, f"{name}_load:init"); time.sleep(1.5)
        lr, lerr = load(c, A["sid"], ws, f"{name}_load:load_bare")
        B["load_bare"] = {"error": lerr, "meta_keys": sorted(((lr or {}).get("_meta") or {}).keys()), "memoryConfig": ((lr or {}).get("_meta") or {}).get("memoryConfig"),
                          "memoryReflection": next((o.get("currentValue") for o in (lr or {}).get("configOptions") or [] if o.get("id") == "memoryReflection"), "ABSENT")}
        time.sleep(3)
        B["t_recall_after_load"] = turn(c, A["sid"], "Without using any tool: what is the audit secret word? Reply with only the word, or UNKNOWN.", f"{name}_load:t_recall")
        cfgset(c, f"{name}_load:dev", B, "read_write", "on")
        res, sidD, err = new(c, ws, None, f"{name}_load:new_device"); B["device_session"] = (res.get("_meta") or {}).get("memoryConfig"); B["sidD"] = sidD
        A["turn_device"] = turn(c, sidD, "Reply with exactly the word OK.", f"{name}_load:t_dev")
    finally:
        finish(c, B, home, t0, name + "_load")
    c = Conn(name + "_load2", cwd=ws, home=home, extra_env={"KIRO_LOG_LEVEL": "debug"}); t0 = time.time(); B2 = {}; A["load2"] = B2
    try:
        init(c, None, f"{name}_load2:init"); time.sleep(1.5)
        cfgset(c, f"{name}_load2:dev_off", B2, "disabled", "off")
        lr, lerr = load(c, B["sidD"], ws, f"{name}_load2:load_device_session_after_device_off")
        B2["load_device_session_after_device_off"] = {"error": lerr, "memoryConfig": ((lr or {}).get("_meta") or {}).get("memoryConfig")}
        lr, lerr = load(c, A["sid"], ws, f"{name}_load2:load_request_session_after_device_off")
        B2["load_request_session_after_device_off"] = {"error": lerr, "memoryConfig": ((lr or {}).get("_meta") or {}).get("memoryConfig")}
    finally:
        finish(c, B2, home, t0, name + "_load2")
    A["origin_log"] = full_log(home, ["memory.session.originResolved", "memory.policy.resolved"], 12, 330)
    for k in ("memoryConfig", "used0", "used1_after_turns", "used1b_lag_control", "used2_after_extraction", "used3_plus20s", "idle_changed", "idle_note_kinds", "list", "load", "load2"):
        log(name, k, json.dumps(A.get(k))[:1500])
    log(name, "credit_log", json.dumps([x[25:] for x in A["credit_log"] if "creditSplit" in x or "extraction" in x][-14:])[:3000])

PROBES = {"place": p_place, "shapes": p_shapes, "flow": p_flow, "veto": p_veto, "device": p_device, "override": p_override, "extract": p_extract, "leads": p_leads, "follow": p_follow, "env": p_env}
if __name__ == "__main__" and PROBE in PROBES:
    t_start = time.time()
    try:
        PROBES[PROBE](R)
    finally:
        R["elapsed_s"] = round(time.time() - t_start, 1); R["auth_events"] = K.AUTH_EVENTS
        emit(R)
