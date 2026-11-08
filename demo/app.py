"""Local demo app. Run:  python demo/app.py   then open http://127.0.0.1:8800

Pick a player (Riot ID live from Riot, or a saved game) -> rule engine selects findings -> local LLM writes the report ->
grounding gate checks it -> report page. Everything runs on this machine (the LLM via Ollama); only the Riot ID lookup talks to Riot.
Only bound to 127.0.0.1. Cached live games (demo/live_cache) contain player identifiers: keep private."""
import gzip, html, json, pathlib, random, re, sqlite3, sys, threading, time, traceback, uuid, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import coach, llm, riot_live
from analyze import load
from engine import build_entry, pick, RAW, HERE
from items import load_items

ROOT = HERE.parent
DS = ROOT / "dataset"
PORT = 8800
TEMPLATE = (HERE / "template.html").read_text(encoding="utf-8")
REPORTS, JOBS = {}, {}
LLM_LOCK = threading.Lock()
_items, _vocab = {}, {}
ORIGINALS = [("EUW1_7703819561", "originals"), ("EUW1_7844667762", "originals"), ("EUW1_7866570035", "originals")]


def items_for(version):
    k = ".".join(version.split(".")[:2])
    if k not in _items:
        _items[k] = load_items(version)
    return _items[k]


def vocab_for(version):
    k = ".".join(version.split(".")[:2])
    if k not in _vocab:
        _vocab[k] = coach.make_vocab(items_for(version)[0])
    return _vocab[k]


# ------------------------------------------------------------------ sources of games
def seed_puuid():
    return load(RAW / "league_entries_sample.json")[0]["puuid"]


def saved_games():
    """Offline games. Both sources are optional: on a machine without the probe files or the dataset this just returns fewer (or no) games."""
    out = []
    try:
        for mid, _ in ORIGINALS:
            m = load(RAW / f"{mid}_match.json")
            me = next(p for p in m["info"]["participants"] if p["puuid"] == seed_puuid())
            out.append({"source": "original", "match_id": mid, "puuid": me["puuid"], "champion": me["championName"], "role": me["teamPosition"], "won": me["win"],
                        "minutes": round(m["info"]["gameDuration"] / 60, 1), "kda": f"{me['kills']}/{me['deaths']}/{me['assists']}"})
    except (OSError, StopIteration, KeyError):
        pass
    try:
        db = sqlite3.connect(f"file:{DS / 'state.db'}?mode=ro", uri=True)
        ids = [r[0] for r in db.execute("select match_id from matches where status='done'")]
        rng = random.Random(2026)
        for mid in rng.sample(ids, 12):
            m = json.loads(gzip.open(DS / "raw" / f"{mid}.match.json.gz").read())
            p = rng.choice(m["info"]["participants"])
            out.append({"source": "dataset", "match_id": mid, "puuid": p["puuid"], "champion": p["championName"], "role": p["teamPosition"], "won": p["win"],
                        "minutes": round(m["info"]["gameDuration"] / 60, 1), "kda": f"{p['kills']}/{p['deaths']}/{p['assists']}"})
    except (OSError, sqlite3.Error, ValueError):
        pass
    return out


def load_game(req):
    src, mid = req.get("source"), req["match_id"]
    if src == "original":
        return load(RAW / f"{mid}_match.json"), load(RAW / f"{mid}_timeline.json")
    if src == "dataset":
        return json.loads(gzip.open(DS / "raw" / f"{mid}.match.json.gz").read()), json.loads(gzip.open(DS / "raw" / f"{mid}.timeline.json.gz").read())
    return riot_live.load_match(mid, req.get("platform", "euw1"))


# ------------------------------------------------------------------ report assembly
NUM_RX = re.compile(r"(?<![\w.])\d+(?:,\d{3})*(?:\.\d+)?%?")


def wrap(text, ref, label):
    esc = html.escape(text)
    return NUM_RX.sub(lambda m: f'<span class="num" tabindex="0" data-src="{ref}: {html.escape(label)}">{m.group(0)}</span>', esc)


def llm_view(res, brief, model):
    by = {i["id"]: i for i in brief["items"]}
    lab = lambda r: (by[r]["title"] or by[r]["theme"]).replace("_", " ")
    attempts = [{"ok": a["gate"]["ok"], "violations": len(a["gate"]["violations"]), "seconds": a["stats"]["seconds"], "tps": a["stats"].get("tokens_per_s")} for a in res["attempts"]]
    v = {"model": model, "attempts": attempts, "attempt_ok": next((i + 1 for i, a in enumerate(attempts) if a["ok"]), None), "report": None}
    r = res["report"]
    if r:
        sec = lambda key: [wrap(e["text"], e["ref"], lab(e["ref"])) for e in r[key]]
        v["report"] = {"opening": html.escape(r["opening"]), "closing": html.escape(r["closing"]), "went_well": sec("went_well"), "team_context": sec("team_context"),
                       "build_checks": sec("build_checks"), "work_on": [{"title": html.escape(e["title"]), "html": wrap(e["text"], e["ref"], lab(e["ref"]))} for e in r["work_on"]]}
    return v


def make_report(req, stage):
    stage("Loading the game")
    match, tl = load_game(req)
    ver = match["info"]["gameVersion"]
    idb, ddver = items_for(ver)
    stage("Analysing the game")
    entry, facts, insights = build_entry(req["match_id"], match, tl, req["puuid"], idb, ddver)
    model = req.get("model")
    notice = None
    if model:
        vocab = vocab_for(ver)
        brief = coach.make_brief(facts, insights, vocab, pick)
        stage(f"{model} is writing the report (this takes a minute)")
        try:
            with LLM_LOCK:
                res = coach.generate(brief, vocab, model, retries=2)
            entry["llm"] = llm_view(res, brief, model)
        except OSError:
            notice = "The AI model could not be reached (is Ollama running?), so this is the rule-based report only."
    else:
        notice = "No AI model is running, so this is the rule-based report only."
    rid = uuid.uuid4().hex[:10]
    bar = '<div class="appbar"><a href="/">&larr; New report</a></div>' + (f'<div class="warnbox">{notice}</div>' if notice else "")
    page = TEMPLATE.replace("__APPBAR__", bar).replace("__DATA__", json.dumps([entry]).replace("</", "<\\/"))
    REPORTS[rid] = page
    return rid


def run_job(jid, req):
    def stage(s):
        JOBS[jid]["stage"] = s
    try:
        JOBS[jid]["report"] = make_report(req, stage)
        JOBS[jid]["done"] = True
    except riot_live.LiveError as e:
        JOBS[jid].update(done=True, error=str(e))
    except Exception as e:
        traceback.print_exc()
        JOBS[jid].update(done=True, error=f"Something went wrong: {type(e).__name__}: {str(e)[:150]}")


# ------------------------------------------------------------------ pages
INDEX = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>AI Post-Match Coach</title>
<style>
:root{--bg:#f6f5f2;--card:#fff;--ink:#1c1b19;--mut:#77736a;--line:#e3e0d8;--acc:#2a6fdb;--ok:#1f8a5b;--bad:#c2392b}
@media(prefers-color-scheme:dark){:root{--bg:#141412;--card:#1d1c1a;--ink:#f1efe9;--mut:#9a968c;--line:#33312d;--acc:#6aa3ff;--ok:#4fc08d;--bad:#ef7b6e}}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,Segoe UI,sans-serif;padding:24px}main{max-width:780px;margin:auto}
h1{font-size:26px;margin:0 0 4px}.sub{color:var(--mut);margin:0 0 20px}.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px 20px;margin-bottom:14px}
h2{font-size:15px;margin:0 0 10px}label{display:block;font-size:13px;color:var(--mut);margin:8px 0 4px}input,select{font:inherit;padding:8px 10px;border-radius:9px;border:1px solid var(--line);background:var(--bg);color:var(--ink);width:100%;box-sizing:border-box}
.row{display:flex;gap:10px;flex-wrap:wrap}.row>*{flex:1 1 140px}button{font:inherit;padding:9px 16px;border:0;border-radius:9px;background:var(--acc);color:#fff;font-weight:600;cursor:pointer}button:disabled{opacity:.5;cursor:wait}
.game{display:flex;justify-content:space-between;gap:10px;align-items:center;padding:9px 0;border-top:1px solid var(--line)}.game:first-child{border-top:0}.tag{font-size:12px;font-weight:700;border-radius:99px;padding:1px 9px;color:#fff}.win{background:var(--ok)}.loss{background:var(--bad)}
.mut{color:var(--mut);font-size:13px}.err{color:var(--bad);font-weight:600}.stage{color:var(--acc);font-weight:600}.small{font-size:12.5px}
</style><main>
<h1>AI Post-Match Coach</h1><p class=sub>Pick a game. The coach finds what matters in the match data, an AI model on this laptop writes the report, and a checker rejects anything not backed by the data.</p>
<div class=card><h2>Your model</h2><select id=model></select><p class="mut small" id=modelnote></p></div>
<div class=card><h2>Look up a player</h2><div class=row><div style="flex:3 1 220px"><label>Riot ID</label><input id=rid placeholder="GameName#TAG"></div>
<div><label>Platform</label><select id=plat><option>euw1<option>eun1<option>tr1<option>na1<option>br1<option>la1<option>la2<option>kr<option>jp1<option>oc1<option>ru<option>ph2<option>sg2<option>th2<option>tw2<option>vn2</select></div></div>
<p><button id=find>Find recent ranked games</button> <span id=findmsg class=mut></span></p><div id=live></div></div>
<div class=card><h2>Or use a saved game</h2><p class="mut small">Works without internet or a Riot key. The first three are the demo games; the rest are random real games from our dataset (champion names only).</p><div id=saved></div></div>
<div class=card id=jobcard hidden><h2>Working</h2><p class=stage id=stage></p><p id=joberr class=err></p></div>
</main><script>
const $=s=>document.querySelector(s); let busy=false;
const row=g=>`<div class=game><div><b>${g.champion}</b> <span class=mut>${g.role==="UTILITY"?"support":g.role.toLowerCase()} · ${g.kda} · ${g.minutes} min</span> <span class="tag ${g.won?"win":"loss"}">${g.won?"Victory":"Defeat"}</span></div><button data-g='${JSON.stringify(g).replace(/'/g,"&#39;")}'>Write report</button></div>`;
async function j(u,o){const r=await fetch(u,o);return r.json();}
async function init(){
  const m=await j("/api/models"); const sel=$("#model");
  sel.innerHTML=(m.models.length?m.models.map(x=>`<option>${x}</option>`).join(""):"")+`<option value="">No AI model (rule-based report only)</option>`;
  $("#modelnote").textContent=m.models.length?"Runs locally via Ollama. Nothing is sent to the internet.":"No local model found. Start Ollama and pull a model to enable the AI text.";
  const s=await j("/api/saved"); $("#saved").innerHTML=s.games.length?s.games.map(row).join(""):"<p class=mut>No saved games on this computer. Use the Riot ID lookup above (needs internet and a Riot key in .riot_key), or open the ready-made pages in the examples folder.</p>";
}
document.addEventListener("click",async e=>{
  const b=e.target.closest("button[data-g]"); if(!b||busy) return;
  const g=JSON.parse(b.dataset.g); g.model=$("#model").value; g.platform=$("#plat").value; start(g);
});
async function start(g){
  busy=true; $("#jobcard").hidden=false; $("#joberr").textContent=""; $("#stage").textContent="Starting...";
  const {job}=await j("/api/report",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(g)});
  const t=setInterval(async()=>{const s=await j("/api/job/"+job); $("#stage").textContent=s.stage||"";
    if(s.done){clearInterval(t); busy=false; if(s.error){$("#stage").textContent=""; $("#joberr").textContent=s.error;} else location.href="/report/"+s.report;}},1500);
}
$("#find").onclick=async()=>{
  $("#findmsg").textContent="Looking up..."; $("#live").innerHTML="";
  const r=await j("/api/find",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({riot_id:$("#rid").value,platform:$("#plat").value})});
  if(r.error){$("#findmsg").innerHTML=`<span class=err>${r.error}</span>`;return;}
  $("#findmsg").textContent=r.games.length?"":"No recent ranked solo games found."; $("#live").innerHTML=r.games.map(row).join("");
};
init();
</script>"""


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype="application/json"):
        b = body if isinstance(body, bytes) else (body if isinstance(body, str) else json.dumps(body)).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def body(self):
        n = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(n) or b"{}")

    def do_GET(self):
        p = self.path.split("?")[0]
        if p == "/":
            return self.send(200, INDEX, "text/html")
        if p == "/api/models":
            return self.send(200, {"models": llm.available() or []})
        if p == "/api/saved":
            return self.send(200, {"games": saved_games()})
        if p.startswith("/api/job/"):
            return self.send(200, JOBS.get(p.split("/")[-1], {"done": True, "error": "unknown job"}))
        if p.startswith("/report/"):
            page = REPORTS.get(p.split("/")[-1])
            return self.send(200 if page else 404, page or "Report not found (the app was restarted?)", "text/html")
        self.send(404, "not found", "text/plain")

    def do_POST(self):
        p = self.path
        try:
            req = self.body()
            if p == "/api/find":
                pu = riot_live.puuid_for(req["riot_id"], req["platform"])
                games = riot_live.recent_matches(pu, req["platform"], count=8)
                return self.send(200, {"games": [dict(g, source="live", puuid=pu, platform=req["platform"]) for g in games]})
            if p == "/api/report":
                jid = uuid.uuid4().hex[:8]
                JOBS[jid] = {"done": False, "stage": "Queued"}
                threading.Thread(target=run_job, args=(jid, req), daemon=True).start()
                return self.send(200, {"job": jid})
        except riot_live.LiveError as e:
            return self.send(200, {"error": str(e)})
        except Exception as e:
            traceback.print_exc()
            return self.send(500, {"error": f"{type(e).__name__}: {e}"})
        self.send(404, {"error": "not found"})


if __name__ == "__main__":
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), H)
    print(f"Demo app: http://127.0.0.1:{PORT}  (Ctrl+C to stop)", flush=True)
    if "--no-browser" not in sys.argv:
        threading.Timer(1, lambda: webbrowser.open(f"http://127.0.0.1:{PORT}")).start()
    srv.serve_forever()
