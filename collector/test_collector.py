"""End-to-end test of collect.py against a local mock of the Riot API (no real key, no internet).
Checks: key replacement after rejection, 429 handling, skipping remakes / wrong queue, missing timelines,
group balance, resume after stopping, and that the key never appears in the log or state."""
import gzip, hashlib, json, os, pathlib, re, shutil, sqlite3, subprocess, sys, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

GOOD = "RGAPI-GOODKEY-0000"
state = {"n429": 0, "calls": 0}


def h(s):
    return int(hashlib.md5(s.encode()).hexdigest(), 16)


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body=None, headers=None):
        self.send_response(code)
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        if body is not None:
            self.wfile.write(json.dumps(body).encode())

    def do_GET(self):
        state["calls"] += 1
        if self.headers.get("X-Riot-Token") != GOOD:
            return self.send(401, {"status": {"message": "Unauthorized"}})
        if state["calls"] == 40 and not state["n429"]:  # one rate-limit event
            state["n429"] = 1
            return self.send(429, {}, {"Retry-After": "1"})
        u = urlparse(self.path)
        p, q = u.path, parse_qs(u.query)
        m = re.match(r"/lol/league/v4/entries/RANKED_SOLO_5x5/(\w+)/(\w+)", p)
        if m:
            page = int(q.get("page", ["1"])[0])
            return self.send(200, [] if page > 2 else [{"puuid": f"p-{m[1]}-{m[2]}-{page}-{i}", "tier": m[1]} for i in range(205)])
        m = re.match(r"/lol/league/v4/(master|grandmaster|challenger)leagues/by-queue", p)
        if m:
            return self.send(200, {"entries": [{"puuid": f"p-{m[1]}-{i}"} for i in range(300)]})
        m = re.match(r"/lol/match/v5/matches/by-puuid/([^/]+)/ids", p)
        if m:
            return self.send(200, [f"EUW1_{h(m[1] + str(j)) % 900000}" for j in range(20)])
        m = re.match(r"/lol/match/v5/matches/(EUW1_\d+)/timeline", p)
        if m:
            if h(m[1]) % 11 == 0:
                return self.send(404, {})
            return self.send(200, {"info": {"frameInterval": 60000, "frames": [{"timestamp": 0, "events": [], "participantFrames": {}}]}})
        m = re.match(r"/lol/match/v5/matches/(EUW1_\d+)$", p)
        if m:
            x = h(m[1])
            queue, dur = (440 if x % 13 == 0 else 420), (200 if x % 17 == 0 else 1500 + x % 900)
            return self.send(200, {"metadata": {"matchId": m[1], "participants": []},
                                   "info": {"queueId": queue, "gameMode": "CLASSIC", "gameDuration": dur, "gameVersion": f"16.{9 + x % 2}.1", "gameCreation": 1760000000000 + x % 10**9, "participants": []}})
        self.send(404, {})


def run(out, target, key_env, key_file, extra=()):
    env = dict(os.environ, RIOT_API_KEY=key_env, COLLECT_FAST="1")
    cmd = [sys.executable, str(pathlib.Path(__file__).parent / "collect.py"), "--target", str(target), "--out", str(out), "--key-file", str(key_file),
           "--test-base", f"http://127.0.0.1:{PORT}", "--limit1", "1000", "--limit120", "100000", "--players-per-group", "40", *extra]
    return subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=300)


srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
tmp = pathlib.Path(tempfile.mkdtemp())
out, keyf = tmp / "dataset", tmp / ".riot_key"
keyf.write_text("RGAPI-BADKEY-1111")  # an expired key; the good one appears 1.5 s later (as if the owner pasted a fresh key)
threading.Timer(1.5, lambda: keyf.write_text(GOOD)).start()

# 1) start with a rejected key: the collector must wait, then pick up the fresh key from the key file
r1 = run(out, 40, "RGAPI-BADKEY-1111", keyf)
db = sqlite3.connect(out / "state.db")
done1 = db.execute("SELECT COUNT(*) FROM matches WHERE status='done'").fetchone()[0]
st = dict(db.execute("SELECT status, COUNT(*) FROM matches GROUP BY status"))
grp = dict(db.execute("SELECT grp, COUNT(*) FROM matches WHERE status='done' GROUP BY grp"))
print("run1 rc", r1.returncode, "| done", done1, "| statuses", st, "| groups", grp)
assert r1.returncode == 0, r1.stderr
assert done1 == 40, done1
assert "key rejected" in r1.stdout and "new key loaded" in r1.stdout and "429 rate limited" in r1.stdout, r1.stdout[-1500:]
assert st.get("skipped", 0) > 0 and st.get("no_timeline", 0) > 0, st
assert set(grp) == {"IRON", "BRONZE", "SILVER", "GOLD", "PLATINUM", "EMERALD", "DIAMOND", "MASTER_PLUS"} and max(grp.values()) == 5, grp
# files are valid gz json and match the db
mid = db.execute("SELECT match_id FROM matches WHERE status='done' LIMIT 1").fetchone()[0]
assert json.loads(gzip.open(out / "raw" / f"{mid}.match.json.gz").read())["metadata"]["matchId"] == mid
assert not any((out / "raw").glob("*.tmp"))

# 2) resume: same command with a larger target continues, no duplicates, no re-download of done matches
before = {f.name: f.stat().st_mtime for f in (out / "raw").iterdir()}
r2 = run(out, 80, GOOD, keyf)
done2 = db.execute("SELECT COUNT(*) FROM matches WHERE status='done'").fetchone()[0]
after = {f.name: f.stat().st_mtime for f in (out / "raw").iterdir()}
print("run2 rc", r2.returncode, "| done", done2)
assert done2 == 80, done2
assert all(after[k] == v for k, v in before.items()), "a finished file was rewritten on resume"

# 3) the key must never leak into logs or the state db
blob = (r1.stdout + r1.stderr + r2.stdout + r2.stderr).encode() + (out / "state.db").read_bytes()
assert b"GOODKEY" not in blob and b"BADKEY" not in blob, "key leaked"

# 4) report runs and contains no identifiers
rep = subprocess.run([sys.executable, str(pathlib.Path(__file__).parent / "report.py"), "--out", str(out)], capture_output=True, text=True)
assert rep.returncode == 0 and "p-IRON" not in rep.stdout and "Usable (match + timeline): 80" in rep.stdout, rep.stdout + rep.stderr
print("ALL TESTS PASSED")
srv.shutdown()
shutil.rmtree(tmp, ignore_errors=True)
