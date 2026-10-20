"""Live progress page for the collector. Run:  python collector\\dashboard.py   then open http://127.0.0.1:8765
Read-only: it only reads dataset/state.db and dataset/collector.log. Shows no player identifiers. Local machine only."""
import argparse, html, pathlib, sqlite3, subprocess, threading, time, webbrowser
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ap = argparse.ArgumentParser()
ap.add_argument("--out", default="dataset")
ap.add_argument("--target", type=int, default=20000)
ap.add_argument("--port", type=int, default=8765)
ap.add_argument("--no-browser", action="store_true")
a = ap.parse_args()
OUT = pathlib.Path(a.out)
GROUPS = ["IRON", "BRONZE", "SILVER", "GOLD", "PLATINUM", "EMERALD", "DIAMOND", "MASTER_PLUS"]
samples = []  # (time, done) while this page is running, for the recent speed
alive = {"t": 0, "v": None}


def collector_running():
    if time.time() - alive["t"] > 15:
        try:
            r = subprocess.run(["powershell", "-NoProfile", "-Command",
                                "(Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*collect.py*' -and $_.Name -like 'python*' } | Measure-Object).Count"],
                               capture_output=True, text=True, timeout=20)
            alive["v"] = int((r.stdout or "0").strip() or 0) > 0
        except Exception:
            alive["v"] = None
        alive["t"] = time.time()
    return alive["v"]


def snapshot():
    db = sqlite3.connect(f"file:{OUT / 'state.db'}?mode=ro", uri=True)
    q = lambda s: db.execute(s).fetchall()
    done = q("select count(*) from matches where status='done'")[0][0]
    st = dict(q("select status,count(*) from matches group by status"))
    grp = dict(q("select grp,count(*) from matches where status='done' group by grp"))
    patches = q("select patch,count(*) from matches where status='done' group by patch order by patch")
    nbytes = q("select coalesce(sum(bytes),0) from matches where status='done'")[0][0]
    calls = int(q("select v from meta where k='calls_total'")[0][0] or 0)
    started = q("select v from meta where k='started_at'")[0][0]
    db.close()
    return done, st, grp, patches, nbytes, calls, started


def page():
    done, st, grp, patches, nbytes, calls, started = snapshot()
    now = time.time()
    samples.append((now, done))
    del samples[:-400]
    t0 = datetime.strptime(started, "%Y-%m-%d %H:%M:%S")
    elapsed = max((datetime.now() - t0).total_seconds(), 1)
    rate_all = done / elapsed
    recent = [s for s in samples if now - s[0] <= 180]  # short window so a pause does not distort the speed for long
    span = recent[-1][0] - recent[0][0]
    rate = (recent[-1][1] - recent[0][1]) / span if len(recent) > 3 and span >= 60 else rate_all  # need >= 60 s of history, else the overall average
    left = max(a.target - done, 0)
    eta = datetime.now() + timedelta(seconds=left / rate) if rate > 0 else None
    pct = 100 * done / a.target
    log = (OUT / "collector.log")
    lines = log.read_text(errors="ignore").strip().splitlines()[-8:] if log.exists() else []
    waiting = any("key rejected" in l or "EXPIRED" in l for l in lines[-3:])
    run = collector_running()
    if run is False:
        banner = ("bad", "The collector is NOT running. Restart it with the same start_collection.ps1 command (it resumes where it stopped).")
    elif waiting:
        banner = ("warn", "Waiting for a fresh API key. Paste a new key into bachproj\\.riot_key and it resumes by itself.")
    else:
        banner = ("ok", "Collector is running.")
    per = a.target / len(GROUPS)
    bars = "".join(f"<div class='row'><span>{g.replace('_', ' ').title()}</span><div class='bar'><i style='width:{min(100, 100 * grp.get(g, 0) / per):.1f}%'></i></div><b>{grp.get(g, 0):,} / {int(per):,}</b></div>" for g in GROUPS)
    pt = "".join(f"<span class='tag'>{html.escape(p)}: {n:,}</span>" for p, n in patches)
    return f"""<!doctype html><meta charset=utf-8><meta http-equiv=refresh content=10><meta name=viewport content="width=device-width,initial-scale=1">
<title>Dataset v1 progress</title><style>
:root{{--bg:#f6f5f2;--card:#fff;--ink:#1c1b19;--mut:#77736a;--line:#e3e0d8;--acc:#2a6fdb;--ok:#1f8a5b;--warn:#d9730d;--bad:#c2392b}}
@media(prefers-color-scheme:dark){{:root{{--bg:#141412;--card:#1d1c1a;--ink:#f1efe9;--mut:#9a968c;--line:#33312d;--acc:#6aa3ff;--ok:#4fc08d;--warn:#f09a45;--bad:#ef7b6e}}}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,Segoe UI,sans-serif;padding:24px}}
main{{max-width:760px;margin:auto}}h1{{font-size:22px;margin:0 0 14px}}.card{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px 20px;margin-bottom:14px}}
.big{{font-size:38px;font-weight:700;letter-spacing:-.02em}}.mut{{color:var(--mut);font-size:13px}}
.bar{{background:var(--line);border-radius:99px;height:12px;overflow:hidden;flex:1}}.bar i{{display:block;height:100%;background:var(--acc);border-radius:99px}}
.row{{display:flex;align-items:center;gap:10px;margin:7px 0}}.row span{{width:110px;font-size:13.5px}}.row b{{width:110px;text-align:right;font-size:13px;font-weight:600}}
.banner{{border-radius:10px;padding:9px 14px;margin-bottom:14px;color:#fff;font-weight:600}}.ok{{background:var(--ok)}}.warn{{background:var(--warn)}}.bad{{background:var(--bad)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}}.grid b{{display:block;font-size:20px}}
.tag{{display:inline-block;border:1px solid var(--line);border-radius:99px;padding:1px 10px;margin:3px 4px 0 0;font-size:12.5px}}
pre{{margin:0;font-size:12px;white-space:pre-wrap;color:var(--mut)}}
</style><main><h1>Dataset v1 - collection progress</h1>
<div class="banner {banner[0]}">{banner[1]}</div>
<div class=card><div class=big>{done:,} <span class=mut style="font-size:18px">of {a.target:,} usable matches ({pct:.1f}%)</span></div>
<div class=bar style="height:16px;margin:10px 0"><i style="width:{pct:.2f}%"></i></div>
<div class=grid><div><b>{'paused' if rate <= 0 else f'{rate*60:.1f}/min'}</b><span class=mut>speed (last 3 min)</span></div><div><b>{(eta.strftime('%a %H:%M') if eta else '-')}</b><span class=mut>estimated finish</span></div>
<div><b>{left/rate/3600 if rate>0 else 0:.1f} h</b><span class=mut>remaining</span></div><div><b>{nbytes/1e9:.2f} GB</b><span class=mut>on disk (gzip)</span></div></div></div>
<div class=card><b>Per rank group</b>{bars}</div>
<div class=card><b>Patches covered</b><br>{pt or '-'}<p class=mut style="margin:10px 0 0">Not usable so far: {st.get('skipped',0)} skipped (wrong queue / too short), {st.get('no_timeline',0)} without timeline, {st.get('failed',0)} failed. API calls: {calls:,}. Started {started}.</p></div>
<div class=card><b>Latest log lines</b><pre>{html.escape(chr(10).join(lines))}</pre></div>
<p class=mut>Refreshes every 10 s. Read-only; shows no player identifiers.</p></main>"""


class H(BaseHTTPRequestHandler):
    def log_message(self, *x):
        pass

    def do_GET(self):
        try:
            body = page().encode("utf-8")
            self.send_response(200)
        except Exception as e:  # e.g. the db is not created yet
            body = f"<meta http-equiv=refresh content=5><p>Waiting for data... ({html.escape(str(e))})</p>".encode()
            self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body)


srv = ThreadingHTTPServer(("127.0.0.1", a.port), H)
url = f"http://127.0.0.1:{a.port}"
print("Progress page:", url, "(Ctrl+C to close; the collector keeps running)", flush=True)
if not a.no_browser:
    threading.Timer(1, lambda: webbrowser.open(url)).start()
srv.serve_forever()
