"""Click-test of clip upload, clip check, replace and remove in a REAL headless Chrome, against the real app server (fake clip check, no Ollama, no GPU).
Chrome is driven through the DevTools protocol (python websocket-client). Skipped when Chrome or websocket-client is missing.
What it proves: the page's own JavaScript (file input -> POST /api/clip -> card redraw -> button -> /api/vlm job -> result block) works end to end,
and that the clip-check block is a one-line collapsed summary in the player view and the full block in the How it works view."""
import json, pathlib, shutil, subprocess, sys, tempfile, threading, time, urllib.request
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import testkit

try:
    import websocket
except ImportError:
    websocket = None
CHROME = next((p for p in (shutil.which("chrome"), shutil.which("google-chrome"), r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                           r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe") if p and pathlib.Path(p).exists()), None)
if not CHROME or websocket is None:
    print("SKIP - Chrome or websocket-client not available")
    sys.exit(0)

import app, clips, vlmcheck
from http.server import ThreadingHTTPServer

FOLDER = pathlib.Path(tempfile.mkdtemp(prefix="browser_clips_"))
clips.CLIPS = FOLDER
app.CLIPS = FOLDER
FID = "M1_F01"
CTX = {"fight_id": FID, "window": {"start_s": 100.0, "end_s": 125.0}, "t_key": 120.0, "key_kind": "death", "died": True, "allies_near": 0, "zone_where": "the river",
       "took_part": ["Lux", "Vex"], "player": "Lux", "player_team": "100", "teams": {"100": ["Lux"], "200": ["Vex"]}, "questions": ["Who engaged first?"]}
RESULT = {"model": "fake", "seconds": 1.2, "checkin": {"items": []},
          "measured": {"position": {"verdict": "consistent", "distance": 410, "camera_zone": "the river"},
                       "allies": {"verdict": "none_found", "found": 0, "data": 0, "icons_found": 4},
                       "health": [{"champion": "Lux", "health": 0.6}], "spells": [{"champion": "Lux", "spells": [{"name": "Flash", "state": "ready"}]}],
                       "game_times": {"position": 118.0, "start": 100.0, "spells": 119.0}, "skipped": []}}


def video_bytes(seconds=3, fps=5):
    import cv2, numpy as np
    p = pathlib.Path(tempfile.mkdtemp()) / "c.mp4"
    w = cv2.VideoWriter(str(p), cv2.VideoWriter_fourcc(*"mp4v"), fps, (64, 48))
    for i in range(seconds * fps):
        w.write(np.full((48, 64, 3), i * 9 % 255, dtype="uint8"))
    w.release()
    return p.read_bytes()


def build_page():
    ex = (HERE.parent / "examples" / "Ahri_EUN1_4017021587_loss_ai.html").read_text(encoding="utf-8")
    i = ex.index("const DATA = ") + len("const DATA = ")
    data = json.JSONDecoder().raw_decode(ex[i:])[0]
    e = data[0] if isinstance(data, list) else data
    card = {"fight_id": FID, "minute": 2.0, "outcome": "lost", "shape": "small fight", "context": "Context",
            "facts": [{"id": "F1", "kind": "context", "label": "Context", "text": "a fact"}], "hints": [], "reason": None, "attempts": [],
            "clip": None, "window": {"start_s": 100.0, "end_s": 125.0}, "clip_start_s": None, "vlm": None, "involved": True, "died": True, "my_kills": 0, "my_assists": 0, "rank": 1,
            "note": {"headline": "Headline", "factors": [{"refs": ["F1"], "text": "a factor"}], "verdict": "even_trade", "verdict_label": "even trade",
                     "read": "A read.", "advice": ["An advice."], "check": ["Who engaged first?"], "encouragement": ""}}
    e["fights"] = {"model": "fake", "counts": {"won": 0, "lost": 1, "even": 0, "verdicts": {"even trade": 1}}, "cards": [card], "extra": [], "unreachable": False, "player_ids": [FID]}
    e["top3"] = []
    return app.TEMPLATE.replace("__APPBAR__", "").replace("__RID__", "rid1").replace("__DATA__", json.dumps([e]).replace("</", "<\\/"))


app.REPORTS["rid1"] = build_page()
app.STATE["rid1"] = {"ctx": {FID: CTX}, "vocab": None}
vlmcheck.run_check = lambda ctx, clip, start, **kw: (time.sleep(0.3), RESULT)[1]
app.vlm_models_ok = lambda: True
vlmcheck.save_result = lambda fid, sig, res, folder=None: None
srv = ThreadingHTTPServer(("127.0.0.1", 0), app.H)
PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()


class Chrome:
    def __init__(self):
        self.dir = tempfile.mkdtemp(prefix="cdp_")
        self.proc = subprocess.Popen([CHROME, "--headless=new", "--disable-gpu", "--no-sandbox", f"--user-data-dir={self.dir}", "--remote-debugging-port=0",
                                      "--window-size=1200,1000", "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        port_file = pathlib.Path(self.dir) / "DevToolsActivePort"
        for _ in range(100):
            if port_file.exists():
                break
            time.sleep(0.1)
        self.port = int(port_file.read_text().splitlines()[0])
        tabs = json.load(urllib.request.urlopen(f"http://127.0.0.1:{self.port}/json/list"))
        self.ws = websocket.create_connection(next(t for t in tabs if t["type"] == "page")["webSocketDebuggerUrl"], timeout=30)
        self.n = 0
        self.send("Page.enable")
        self.send("DOM.enable")
        self.send("Runtime.enable")

    def send(self, method, **params):
        self.n += 1
        self.ws.send(json.dumps({"id": self.n, "method": method, "params": params}))
        while True:
            m = json.loads(self.ws.recv())
            if m.get("id") == self.n:
                if "error" in m:
                    raise RuntimeError(m["error"])
                return m.get("result", {})

    def js(self, expr):
        r = self.send("Runtime.evaluate", expression=expr, returnByValue=True, awaitPromise=True)
        if "exceptionDetails" in r:
            raise RuntimeError(r["exceptionDetails"]["text"] + " " + str(r["exceptionDetails"].get("exception", {}).get("description", ""))[:300])
        return r["result"].get("value")

    def wait_for(self, expr, what, seconds=15):
        end = time.time() + seconds
        while time.time() < end:
            if self.js(expr):
                return
            time.sleep(0.2)
        raise AssertionError("timed out waiting for " + what + "; page errors: " + str(self.js("window.__errors||[]")))

    def open(self, view):
        self.send("Page.navigate", url=f"http://127.0.0.1:{PORT}/report/rid1?view={view}")
        self.wait_for("!!document.querySelector('#fcards .fcard')", "the fight card")
        self.js("window.__errors=[];window.addEventListener('error',e=>window.__errors.push(e.message));window.confirm=()=>true;true")

    def set_file(self, selector, path):
        root = self.send("DOM.getDocument")["root"]["nodeId"]
        node = self.send("DOM.querySelector", nodeId=root, selector=selector)["nodeId"]
        assert node, "no element for " + selector
        self.send("DOM.setFileInputFiles", files=[str(path)], nodeId=node)

    def close(self):
        try:
            self.ws.close()
        finally:
            self.proc.kill()


def test_upload_check_replace_and_remove_in_the_player_view():
    clips.remove_clip(FID, FOLDER)
    video = pathlib.Path(tempfile.mkdtemp()) / "fight.mp4"
    video.write_bytes(video_bytes())
    c = Chrome()
    try:
        c.open("player")
        assert c.js("!!document.querySelector('.addclip input[data-add]')"), "no add-a-clip control"
        c.set_file(f".addclip input[data-add='{FID}']", video)
        c.wait_for("!!document.querySelector('.fcard video')", "the video after the upload")
        assert c.js("document.querySelector('.fcard video').getAttribute('src')") == f"/clips/{FID}.mp4"
        assert (FOLDER / f"{FID}.mp4").is_file(), "the clip file was not stored"
        assert "clip starts at game time 1:40" in c.js("document.querySelector('.fcard').innerText")
        # the check: button -> job -> result block, collapsed in the player view
        assert c.js(f"document.querySelector('button[data-vlm=\"{FID}\"]').textContent") == "Run clip check"
        c.js(f"document.querySelector('button[data-vlm=\"{FID}\"]').click(); true")
        c.wait_for("!!document.querySelector('details.vpos')", "the clip-check result")
        assert c.js("document.querySelector('details.vpos').open") is False, "the player view should start collapsed"
        summ = c.js("document.querySelector('details.vpos > summary').textContent")
        assert summ == "Clip check: 4 readings from the clip", summ
        assert "Checked on one recorded match" not in c.js("document.querySelector('.fcard').innerText"), "the long validation paragraph should not show in the player view"
        c.js("document.querySelector('details.vpos > summary').click(); true")
        txt = c.js("document.querySelector('details.vpos').innerText")
        assert "Camera" in txt and "Allies near" in txt and "Flash ready" in txt and "Lux 60%" in txt, txt
        assert c.js(f"document.querySelector('button[data-vlm=\"{FID}\"]').textContent") == "Run clip check again"
        # replace through the second file input, then remove
        c.set_file(f"input[data-add='{FID}'][id^='rep-']", video)
        c.wait_for("document.querySelector('button[data-vlm]') && !document.querySelector('details.vpos')", "the redraw after replacing (old check cleared)")
        assert any((FOLDER / "replaced").iterdir()), "the old clip should be kept in replaced/"
        c.js(f"document.querySelector('button[data-rmclip=\"{FID}\"]').click(); true")
        c.wait_for("!!document.querySelector('.addclip')", "the add-a-clip box after removing")
        assert not (FOLDER / f"{FID}.mp4").exists()
        assert c.js("window.__errors") == [], c.js("window.__errors")
    finally:
        c.close()


def test_the_how_it_works_view_shows_the_full_block():
    clips.remove_clip(FID, FOLDER)
    video = pathlib.Path(tempfile.mkdtemp()) / "fight.mp4"
    video.write_bytes(video_bytes())
    c = Chrome()
    try:
        c.open("dev")
        c.set_file(f".addclip input[data-add='{FID}']", video)
        c.wait_for("!!document.querySelector('.fcard video')", "the video after the upload")
        c.js(f"document.querySelector('button[data-vlm=\"{FID}\"]').click(); true")
        c.wait_for("!!document.querySelector('.vpos')", "the clip-check result")
        assert c.js("document.querySelector('.vpos').tagName") == "DIV"
        assert "Checked on one recorded match" in c.js("document.querySelector('.vpos').innerText")
        assert c.js("window.__errors") == [], c.js("window.__errors")
    finally:
        c.close()


testkit.run(globals())
srv.shutdown()
