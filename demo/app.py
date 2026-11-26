"""Local demo app. Run:  python demo/app.py   then open http://127.0.0.1:8800

Pick a player (Riot ID live from Riot, or a saved game) -> rule engine selects findings -> local LLM writes the report ->
grounding gate checks it -> report page. Everything runs on this machine (the LLM via Ollama); only the Riot ID lookup talks to Riot.
Only bound to 127.0.0.1. Cached live games (demo/live_cache) contain player identifiers: keep private."""
import gzip, html, json, pathlib, random, re, sqlite3, sys, threading, time, traceback, urllib.error, urllib.parse, uuid, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import champicons, clips, coach, ddnames, itemadvice, itemicons, llm, matchpage, riot_live, vlmcheck
from analyze import load
from engine import build_entry, pick, RAW, HERE
from items import load_items

ROOT = HERE.parent
DS = ROOT / "dataset"
PORT = 8800
TEMPLATE = (HERE / "template.html").read_text(encoding="utf-8")
REPORTS, JOBS = {}, {}
STATE = {}            # report id -> {"ctx": {fight_id: data for the VLM check}, "vocab": gate vocabulary}; server-side only, never trusted from the browser
LLM_LOCK = threading.Lock()
CLIPS = clips.CLIPS
VLM_MODEL = "gemma4:e4b"   # the untuned vision model (vlmcheck.SPEC = "ollama:gemma4:e4b"); Qwen3-VL-8B is too slow on the 8 GB card (S-043)
TUNED, REPORT_TUNED, FIGHT_TUNED, STOCK = "__tuned__", "coach-qwen3-4b-v1", "coach-fight-v4", "qwen3:8b"   # the "Tuned coach" choice: the report and fight-note models (owner, 2026-11-17)
_items, _vocab = {}, {}
_names = {}


def names_for():
    """Data Dragon names and champion attack ranges (cached files). None when they cannot be loaded: the item advice is then skipped."""
    if "n" not in _names:
        try:
            _names["n"] = ddnames.Names.load()
        except Exception:
            _names["n"] = None
    return _names["n"]
RECORDED = [("EUN1_4019803525", "eun1", "Kayn")]   # the owner's recorded match (clips in vision_data/clips, match data in demo/live_cache); the player is picked by champion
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
    for mid, plat, champ in RECORDED:
        try:
            m = riot_live._load(f"{mid}.match.json.gz")   # cache only: no key needed, and nothing is fetched
            if m is None:
                continue
            me = next(p for p in m["info"]["participants"] if p["championName"] == champ)
            out.append({"source": "live", "platform": plat, "match_id": mid, "puuid": me["puuid"], "champion": champ, "role": me["teamPosition"], "won": me["win"],
                        "minutes": round(m["info"]["gameDuration"] / 60, 1), "kda": f"{me['kills']}/{me['deaths']}/{me['assists']}", "recorded": True})
        except (OSError, StopIteration, KeyError, ValueError):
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


def resolve_models(choice, available):
    """(report_model, fight_model) for the dropdown value. Tuned = coach-qwen3-4b-v1 for the report and coach-fight-v4 for the fights; a tuned
    model missing from Ollama falls back to stock qwen3:8b, and to None when that is missing too. Any other value is used for both. Empty = no AI."""
    if not choice:
        return None, None
    if choice != TUNED:
        return choice, choice
    have = set(available or [])
    ok = lambda m: m in have or f"{m}:latest" in have
    pick_model = lambda m: m if ok(m) else (STOCK if ok(STOCK) else None)
    return pick_model(REPORT_TUNED), pick_model(FIGHT_TUNED)


def clip_exists(fight_id):
    """File name of the clip for this fight (recorded or added by hand), or None."""
    p = clips.clip_path(fight_id)
    return p.name if p else None


def attach_clip_state(card, ctx):
    """The clip start and the saved VLM result of one card (both only when a clip exists)."""
    card["clip_start_s"], card["vlm"] = None, None
    p = clips.clip_path(card["fight_id"])
    if p:
        card["clip_start_s"] = clips.clip_start(card["fight_id"], ctx["window"]["start_s"])
        card["vlm"] = vlmcheck.load_result(card["fight_id"], vlmcheck.signature(p, card["clip_start_s"]))


def vlm_models_ok():
    have = llm.available() or []
    return VLM_MODEL in have or f"{VLM_MODEL}:latest" in have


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
        sec = lambda key: [wrap(e["text"], e["ref"], lab(e["ref"])) for e in r[key] if e["text"].strip(" -–—.")]    # a bare dash is the model's way of saying "nothing here"
        v["report"] = {"opening": html.escape(r["opening"]), "closing": html.escape(r["closing"]), "went_well": sec("went_well"), "team_context": sec("team_context"),
                       "build_checks": sec("build_checks"), "work_on": [{"title": html.escape(e["title"]), "html": wrap(e["text"], e["ref"], lab(e["ref"]))} for e in r["work_on"]]}
    return v


def make_report(req, stage):
    stage("Loading the game")
    match, tl = load_game(req)
    ver = match["info"]["gameVersion"]
    idb, ddver = items_for(ver)
    stage("Analysing the game")
    entry, facts, insights = build_entry(req["match_id"], match, tl, req["puuid"], idb, ddver, names=names_for())
    entry["item_icons"] = itemicons.for_names(itemadvice.view_item_names(entry.get("itemadvice_view")), idb, ddver)    # pictures for the item advice view ({} when none could be loaded)
    entry["champs"] = champicons.for_match(match, ddver)    # portraits for the hover on champion names ({} when none could be loaded)
    report_model, fight_model = resolve_models(req.get("model"), llm.available())
    notices = []
    vocab = vocab_for(ver)
    if report_model:
        brief = coach.make_brief(facts, insights, vocab, pick)
        stage(f"{report_model} is writing the report (this takes a minute)")
        try:
            with LLM_LOCK:
                res = coach.generate(brief, vocab, report_model, retries=2)
            entry["llm"] = llm_view(res, brief, report_model)
        except urllib.error.HTTPError as e:
            notices.append(f"Ollama refused the model {report_model} (HTTP {e.code}: is it installed and intact?), so this is the rule-based report only.")
        except OSError:
            notices.append("The AI model could not be reached (is Ollama running?), so this is the rule-based report only.")
            fight_model = None
    else:
        notices.append("No AI model is running, so this is the rule-based report only.")
    stage("Finding the fights")
    try:
        with LLM_LOCK:
            entry["fights"] = matchpage.fight_cards(match, tl, req["puuid"], idb, vocab, fight_model, chat=llm.chat, stage=stage, clip_exists=clip_exists)
        if entry["fights"]["unreachable"]:
            notices.append("The fight-note model could not be reached or was refused by Ollama, so the fights show their facts only.")
    except Exception as e:
        traceback.print_exc()
        notices.append(f"The fight analysis failed ({type(e).__name__}); the rest of the report is shown.")
    entry["top3"] = matchpage.top3(entry)
    rid = uuid.uuid4().hex[:10]
    ctxs = {}
    for card in (entry.get("fights") or {}).get("cards", []):
        ctxs[card["fight_id"]] = card.pop("vlm_ctx")     # kept on the server; the page only gets the fight id
        attach_clip_state(card, ctxs[card["fight_id"]])
    STATE[rid] = {"ctx": ctxs, "vocab": vocab}
    bar = '<div class="appbar"><a href="/">&larr; New report</a></div>' + "".join(f'<div class="warnbox">{html.escape(n)}</div>' for n in notices)
    page = TEMPLATE.replace("__APPBAR__", bar).replace("__RID__", rid).replace("__DATA__", json.dumps([entry]).replace("</", "<\\/"))
    REPORTS[rid] = page
    return rid


def run_vlm_job(jid, rid, fight_id):
    """Background job: the VLM check for one fight of one report. The result goes into JOBS[jid]['result'] and to vision_data/app_vlm/."""
    def stage(s):
        JOBS[jid]["stage"] = s
    try:
        st = STATE.get(rid)
        if not st or fight_id not in st["ctx"]:
            raise ValueError("unknown report or fight (was the app restarted? open the report again)")
        ctx = st["ctx"][fight_id]
        clip = clips.clip_path(fight_id)
        if clip is None:
            raise ValueError("this fight has no clip")
        start = clips.clip_start(fight_id, ctx["window"]["start_s"])
        ask = None
        if not vlm_models_ok():      # the measurements still run; only the model's part reports the problem
            ask = lambda spec, q, seed=7: {"answer": None, "raw": "", "seconds": 0, "error": f"the vision model {VLM_MODEL} is not installed in Ollama"}
        stage("Waiting for the GPU")
        with LLM_LOCK:
            res = vlmcheck.run_check(ctx, clip, start, vocab=st["vocab"], stage=stage, ask=ask)
        vlmcheck.save_result(fight_id, vlmcheck.signature(clip, start), res)
        JOBS[jid].update(done=True, result=res, stage="")
    except Exception as e:
        traceback.print_exc()
        JOBS[jid].update(done=True, error=f"{type(e).__name__}: {str(e)[:200]}")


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
  sel.innerHTML=(m.tuned?`<option value="__tuned__">Tuned coach (report + fight notes)</option>`:"")+(m.models.length?m.models.map(x=>`<option>${x}</option>`).join(""):"")+`<option value="">No AI model (rule-based report only)</option>`;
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

    def send_clip(self, name):
        """Serve vision_data/clips/<name> with Range support (the browser seeks with it), streamed in chunks because clips can be large.
        Only plain names ending in .webm, .mp4, .mov or .mkv."""
        f = CLIPS / name
        if not re.fullmatch(r"[A-Za-z0-9_]+\.(?:webm|mp4|mov|mkv)", name) or not f.is_file():
            return self.send(404, "no such clip", "text/plain")
        n, start, end, code = f.stat().st_size, 0, None, 200
        m = re.match(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
        if m and (m.group(1) or m.group(2)) and n > 0:
            start = int(m.group(1)) if m.group(1) else max(0, n - int(m.group(2)))
            end = min(int(m.group(2)), n - 1) if m.group(1) and m.group(2) else n - 1
            code = 206
            if start > end or start >= n:
                return self.send(416, "bad range", "text/plain")
        end = n - 1 if end is None else end
        left = end - start + 1
        self.send_response(code)
        self.send_header("Content-Type", clips.MIME[f.suffix.lower()])
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(left))
        if code == 206:
            self.send_header("Content-Range", f"bytes {start}-{end}/{n}")
        self.end_headers()
        try:
            with open(f, "rb") as fh:
                fh.seek(start)
                while left > 0:
                    chunk = fh.read(min(1 << 20, left))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    left -= len(chunk)
        except (BrokenPipeError, ConnectionResetError):
            pass     # the browser closed the connection while seeking

    def body(self):
        n = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(n) or b"{}")

    def do_GET(self):
        p = self.path.split("?")[0]
        if p == "/":
            return self.send(200, INDEX, "text/html")
        if p == "/api/models":
            models = llm.available() or []
            return self.send(200, {"models": models, "tuned": bool(models)})
        if p == "/api/saved":
            return self.send(200, {"games": saved_games()})
        if p.startswith("/api/job/"):
            return self.send(200, JOBS.get(p.split("/")[-1], {"done": True, "error": "unknown job"}))
        if p.startswith("/clips/"):
            return self.send_clip(p.split("/")[-1])
        if p.startswith("/report/"):
            page = REPORTS.get(p.split("/")[-1])
            return self.send(200 if page else 404, page or "Report not found (the app was restarted?)", "text/html")
        self.send(404, "not found", "text/plain")

    def upload_clip(self):
        """POST /api/clip?rid=&fight=&start= with the raw video as the body and the file name in X-Filename (url-encoded)."""
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query)
        one = lambda k: (q.get(k) or [""])[0]
        rid, fight = one("rid"), one("fight")
        st = STATE.get(rid)
        length = int(self.headers.get("Content-Length", 0) or 0)
        try:
            if not st or fight not in st["ctx"]:
                raise clips.ClipError("unknown report or fight (was the app restarted? open the report again)")
            start = clips.parse_start(one("start"))
            name = urllib.parse.unquote(self.headers.get("X-Filename", ""))
            r = clips.save_clip(fight, name, self.rfile, length, start_s=start)
        except clips.ClipError as e:
            self.close_connection = True      # the body may be unread: do not reuse the connection
            return self.send(400, {"error": str(e)})
        eff = clips.clip_start(fight, st["ctx"][fight]["window"]["start_s"])
        return self.send(200, {"ok": True, "clip": f"/clips/{r['path'].name}", "start_s": eff})

    def do_POST(self):
        p = self.path
        if p.split("?")[0] == "/api/clip":
            try:
                return self.upload_clip()
            except Exception as e:
                traceback.print_exc()
                self.close_connection = True
                return self.send(500, {"error": f"{type(e).__name__}: {e}"})
        try:
            req = self.body()
            if p == "/api/clip/remove":
                st = STATE.get(req.get("rid"))
                if not st or req.get("fight") not in st["ctx"]:
                    return self.send(200, {"error": "unknown report or fight (was the app restarted? open the report again)"})
                return self.send(200, {"ok": True, "had_clip": clips.remove_clip(req["fight"])})
            if p == "/api/vlm":
                st = STATE.get(req.get("rid"))
                if not st or req.get("fight") not in st["ctx"]:
                    return self.send(200, {"error": "unknown report or fight (was the app restarted? open the report again)"})
                jid = uuid.uuid4().hex[:8]
                JOBS[jid] = {"done": False, "stage": "Queued"}
                threading.Thread(target=run_vlm_job, args=(jid, req["rid"], req["fight"]), daemon=True).start()
                return self.send(200, {"job": jid})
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
