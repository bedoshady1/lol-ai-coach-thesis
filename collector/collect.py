#!/usr/bin/env python3
"""collect.py - resumable Riot Match-V5 + Timeline collector (Dataset v1, objective O2).

Design
  * Seeds players from league-v4 (ranked solo), stratified into 8 rank groups
    (IRON..DIAMOND, MASTER_PLUS), then samples a few recent ranked-solo match ids per player.
  * Downloads match + timeline for each id, balanced across groups, until TARGET usable matches exist.
    "Usable" = queue 420, classic mode, >= 5 min, and BOTH match and timeline returned.
  * Everything is stored gzip-compressed, one file per match/timeline, plus a SQLite state db.
    Stop any time (Ctrl+C or create dataset/STOP) and re-run the same command to resume.
  * Respects the dev-key limits (20/s and 100 per 120 s) with a safety margin, honours Retry-After on 429,
    and waits for a fresh key on 401/403 (read from --key-file, else env RIOT_API_KEY).
  * The key is never logged or written anywhere by this script.

Group label caveat: a match is labelled with the rank group of the player it was sampled from; the other
nine players in that match can be in other ranks. Treat the label as a sampling stratum, not match skill.
Raw files contain player identifiers (puuid, Riot ID): keep them private, never publish them.
"""
from __future__ import annotations

import argparse, collections, gzip, json, math, os, pathlib, random, signal, sqlite3, sys, time
from datetime import datetime

import requests

REGION = {"euw1": "europe", "eun1": "europe", "tr1": "europe", "ru": "europe", "na1": "americas", "br1": "americas",
          "la1": "americas", "la2": "americas", "kr": "asia", "jp1": "asia", "oc1": "sea", "ph2": "sea", "sg2": "sea",
          "th2": "sea", "tw2": "sea", "vn2": "sea"}
TIERS = ["IRON", "BRONZE", "SILVER", "GOLD", "PLATINUM", "EMERALD", "DIAMOND"]
DIVS = ["I", "II", "III", "IV"]
GROUPS = TIERS + ["MASTER_PLUS"]
MIN_DURATION_S = 300
STOP = False
FAST = os.environ.get("COLLECT_FAST") == "1"  # tests only: shrink the waits
RETRY_WAIT, POLL_WAIT = (0.2, 0.2) if FAST else (20, 30)


def _sig(*_):
    global STOP
    STOP = True
    print("\n[stop requested - finishing the current step]", flush=True)


class Stopped(Exception):
    pass


def ts():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class Limiter:
    """Sliding windows: at most l1 calls per second and l120 per 120 seconds."""

    def __init__(self, l1, l120):
        self.l1, self.l120, self.t = l1, l120, collections.deque()
        self.blocked_until = 0.0

    def wait(self):
        while True:
            now = time.time()
            while self.t and now - self.t[0] > 120:
                self.t.popleft()
            sleep = max(0.0, self.blocked_until - now)
            if len(self.t) >= self.l120:
                sleep = max(sleep, self.t[0] + 120 - now)
            recent = [x for x in self.t if now - x < 1.0]
            if len(recent) >= self.l1:
                sleep = max(sleep, recent[0] + 1.0 - now)
            if sleep <= 0:
                self.t.append(time.time())
                return
            time.sleep(min(sleep, 5))
            if STOP:
                raise Stopped()

    def block(self, seconds):
        self.blocked_until = max(self.blocked_until, time.time() + seconds)


class Api:
    def __init__(self, key_file, limiter, base=None, platform="euw1"):
        self.key_file, self.lim, self.base, self.platform = key_file, limiter, base, platform
        self.s = requests.Session()
        self.calls = 0
        self.key = self.load_key()
        if not self.key:
            sys.exit("No API key: set env RIOT_API_KEY or put the key in " + str(key_file))

    def load_key(self):
        try:
            if self.key_file and pathlib.Path(self.key_file).exists():
                k = pathlib.Path(self.key_file).read_text().strip()
                if k:
                    return k
        except OSError:
            pass
        return (os.environ.get("RIOT_API_KEY") or "").strip()

    def host(self, kind):
        if self.base:
            return self.base
        sub = self.platform if kind == "platform" else REGION[self.platform]
        return f"https://{sub}.api.riotgames.com"

    def wait_for_key(self, first_rejects):
        if first_rejects < 3:  # a freshly generated key can be rejected for a short while: just retry
            print(f"[{ts()}] key rejected (HTTP 401/403), retrying in {RETRY_WAIT} s ({first_rejects + 1}/3)", flush=True)
            time.sleep(RETRY_WAIT)
            return
        print(f"[{ts()}] key still rejected: it has probably EXPIRED. Put a fresh key in {self.key_file} "
              f"(or restart with a new env key). Waiting... (create dataset/STOP to quit)", flush=True)
        n = 0
        while True:
            if STOP:
                raise Stopped()
            time.sleep(POLL_WAIT)
            new = self.load_key()
            if new and new != self.key:
                self.key = new
                print(f"[{ts()}] new key loaded, resuming", flush=True)
                return
            n += 1
            if n % 10 == 0:  # also retry the same key every 5 min in case the rejection was transient
                return

    def get(self, kind, path, params=None):
        """Returns (status, json_or_None). 200 -> data; 404 -> (404, None); other terminal errors -> (status, None)."""
        url = self.host(kind) + path
        attempt = rejects = 0
        while True:
            if STOP:
                raise Stopped()
            self.lim.wait()
            try:
                r = self.s.get(url, params=params, headers={"X-Riot-Token": self.key}, timeout=30)
            except requests.RequestException:
                attempt += 1
                if attempt > 4:
                    return None, None
                time.sleep(2 ** attempt)
                continue
            self.calls += 1
            sc = r.status_code
            if sc == 200:
                try:
                    return 200, r.json()
                except ValueError:
                    return 200, None
            if sc == 429:
                wait = int(r.headers.get("Retry-After", "10")) + 1
                print(f"[{ts()}] 429 rate limited, sleeping {wait} s", flush=True)
                self.lim.block(wait)
                continue
            if sc in (401, 403):
                self.wait_for_key(rejects)
                rejects += 1
                continue
            if sc == 404:
                return 404, None
            if sc >= 500:
                attempt += 1
                if attempt > 4:
                    return sc, None
                time.sleep(2 ** attempt)
                continue
            return sc, None


# ------------------------------------------------------------------ state ------------------------------------------
def open_db(path):
    db = sqlite3.connect(path)
    db.executescript("""
    CREATE TABLE IF NOT EXISTS players(puuid TEXT PRIMARY KEY, grp TEXT, tier TEXT, division TEXT, fetched INTEGER DEFAULT 0);
    CREATE TABLE IF NOT EXISTS matches(match_id TEXT PRIMARY KEY, grp TEXT, status TEXT, patch TEXT, duration INTEGER,
        queue INTEGER, created INTEGER, bytes INTEGER, note TEXT);
    CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT);
    CREATE INDEX IF NOT EXISTS ix_m ON matches(grp, status);
    CREATE INDEX IF NOT EXISTS ix_p ON players(grp, fetched);
    """)
    return db


def meta_add(db, k, n):
    db.execute("INSERT INTO meta(k,v) VALUES(?,?) ON CONFLICT(k) DO UPDATE SET v=CAST(v AS INTEGER)+?", (k, str(n), n))


def seed_players(db, api, per_group, rng):
    have = {g: n for g, n in db.execute("SELECT grp, COUNT(*) FROM players GROUP BY grp")}
    for g in GROUPS:
        if have.get(g, 0) >= per_group * 0.9:
            continue
        print(f"[{ts()}] seeding players for {g}", flush=True)
        pool = []
        if g == "MASTER_PLUS":
            for name in ("masterleagues", "grandmasterleagues", "challengerleagues"):
                st, d = api.get("platform", f"/lol/league/v4/{name}/by-queue/RANKED_SOLO_5x5")
                if st == 200 and d:
                    pool += [(e.get("puuid"), name.split("leagues")[0].upper(), "I") for e in d.get("entries", []) if e.get("puuid")]
        else:
            for div in DIVS:
                page = rng.choice([1, 2, 3])
                st, d = api.get("platform", f"/lol/league/v4/entries/RANKED_SOLO_5x5/{g}/{div}", {"page": page})
                if st == 200 and not d and page != 1:
                    st, d = api.get("platform", f"/lol/league/v4/entries/RANKED_SOLO_5x5/{g}/{div}", {"page": 1})
                if st == 200 and d:
                    pool += [(e.get("puuid"), g, div) for e in d if e.get("puuid")]
        rng.shuffle(pool)
        for puuid, tier, div in pool[:per_group]:
            db.execute("INSERT OR IGNORE INTO players(puuid,grp,tier,division) VALUES(?,?,?,?)", (puuid, g, tier, div))
        db.commit()
        print(f"[{ts()}]   {g}: {min(len(pool), per_group)} players seeded", flush=True)


def fetch_ids(db, api, grp, per_player, rng, queue, since_days):
    row = db.execute("SELECT puuid FROM players WHERE grp=? AND fetched=0 ORDER BY RANDOM() LIMIT 1", (grp,)).fetchone()
    if not row:
        return False
    puuid = row[0]
    start = rng.choice([0, 0, 20, 40])  # reach back a little so more than one patch is covered
    params = {"queue": queue, "start": start, "count": 20}
    if since_days:
        params["startTime"] = int(time.time()) - since_days * 86400  # only games from the last N days (keeps patches comparable)
    st, ids = api.get("region", f"/lol/match/v5/matches/by-puuid/{puuid}/ids", params)
    if st == 200 and not ids and start:
        st, ids = api.get("region", f"/lol/match/v5/matches/by-puuid/{puuid}/ids", {**params, "start": 0})
    if st == 200 and ids:
        for mid in rng.sample(ids, min(per_player, len(ids))):
            db.execute("INSERT OR IGNORE INTO matches(match_id,grp,status) VALUES(?,?, 'queued')", (mid, grp))
    db.execute("UPDATE players SET fetched=1 WHERE puuid=?", (puuid,))
    db.commit()
    return True


def save_gz(path, data):
    tmp = path.with_suffix(path.suffix + ".tmp")
    with gzip.open(tmp, "wb", compresslevel=6) as f:
        f.write(json.dumps(data, separators=(",", ":")).encode("utf-8"))
    os.replace(tmp, path)
    return path.stat().st_size


def download(db, api, raw, mid, grp):
    st, m = api.get("region", f"/lol/match/v5/matches/{mid}")
    if st != 200 or not m:
        db.execute("UPDATE matches SET status='failed', note=? WHERE match_id=?", (f"match http {st}", mid))
        return
    info = m.get("info", {})
    q, dur, mode = info.get("queueId"), info.get("gameDuration", 0), info.get("gameMode")
    base = dict(patch=".".join(str(info.get("gameVersion", "")).split(".")[:2]), duration=dur, queue=q, created=info.get("gameCreation"))
    if q != 420 or mode != "CLASSIC" or dur < MIN_DURATION_S:
        db.execute("UPDATE matches SET status='skipped', patch=?, duration=?, queue=?, created=?, note=? WHERE match_id=?",
                   (base["patch"], dur, q, base["created"], f"queue={q} mode={mode} dur={dur}", mid))
        return
    st2, t = api.get("region", f"/lol/match/v5/matches/{mid}/timeline")
    if st2 != 200 or not t:
        db.execute("UPDATE matches SET status='no_timeline', patch=?, duration=?, queue=?, created=?, note=? WHERE match_id=?",
                   (base["patch"], dur, q, base["created"], f"timeline http {st2}", mid))
        return
    size = save_gz(raw / f"{mid}.match.json.gz", m) + save_gz(raw / f"{mid}.timeline.json.gz", t)
    db.execute("UPDATE matches SET status='done', patch=?, duration=?, queue=?, created=?, bytes=? WHERE match_id=?",
               (base["patch"], dur, q, base["created"], size, mid))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--target", type=int, default=20000, help="usable matches to collect (default 20000)")
    ap.add_argument("--platform", default="euw1")
    ap.add_argument("--out", default="dataset")
    ap.add_argument("--key-file", default=None, help="file holding the key; re-read when the key is rejected (default <out>/../.riot_key)")
    ap.add_argument("--ids-per-player", type=int, default=5)
    ap.add_argument("--players-per-group", type=int, default=800)
    ap.add_argument("--queue", type=int, default=420)
    ap.add_argument("--since-days", type=int, default=90, help="only sample games from the last N days (default 90, about 6 patches; 0 = no limit)")
    ap.add_argument("--limit1", type=int, default=18, help="max calls per second (key limit is 20)")
    ap.add_argument("--limit120", type=int, default=96, help="max calls per 120 s (key limit is 100)")
    ap.add_argument("--random-seed", type=int, default=42)
    ap.add_argument("--test-base", default=None, help="(tests only) send every call to this base url")
    a = ap.parse_args()

    out = pathlib.Path(a.out)
    raw = out / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    key_file = a.key_file or str(out.resolve().parent / ".riot_key")
    signal.signal(signal.SIGINT, _sig)
    if os.name == "nt":  # keep Windows from sleeping while this process runs (released automatically when it exits)
        try:
            import ctypes
            ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)
        except Exception:
            pass
    db = open_db(out / "state.db")
    rng = random.Random(a.random_seed)
    api = Api(key_file, Limiter(a.limit1, a.limit120), a.test_base, a.platform)
    t0 = time.time()
    if not db.execute("SELECT 1 FROM meta WHERE k='started_at'").fetchone():
        db.execute("INSERT INTO meta VALUES('started_at', ?)", (ts(),))
    db.commit()
    per_group_target = {g: a.target // len(GROUPS) + (1 if i < a.target % len(GROUPS) else 0) for i, g in enumerate(GROUPS)}
    print(f"[{ts()}] target {a.target} usable matches ({per_group_target}) on {a.platform}; out={out.resolve()}", flush=True)

    processed = 0
    last_calls = 0
    try:
        seed_players(db, api, a.players_per_group, rng)
        exhausted = set()
        while not STOP and not (out / "STOP").exists():
            done = {g: n for g, n in db.execute("SELECT grp, COUNT(*) FROM matches WHERE status='done' GROUP BY grp")}
            active = [g for g in GROUPS if done.get(g, 0) < per_group_target[g] and g not in exhausted]
            if not active:
                break
            g = min(active, key=lambda x: done.get(x, 0) / per_group_target[x])
            row = db.execute("SELECT match_id FROM matches WHERE grp=? AND status='queued' LIMIT 1", (g,)).fetchone()
            if row is None:
                if not fetch_ids(db, api, g, a.ids_per_player, rng, a.queue, a.since_days):
                    exhausted.add(g)
                    print(f"[{ts()}] {g}: no more players to sample (collected {done.get(g, 0)})", flush=True)
                meta_add(db, "calls_total", api.calls - last_calls)
                last_calls = api.calls
                db.commit()
                continue
            download(db, api, raw, row[0], g)
            processed += 1
            meta_add(db, "calls_total", api.calls - last_calls)
            last_calls = api.calls
            db.commit()
            if processed % 25 == 0:
                tot = sum(done.values())
                el = time.time() - t0
                rate = processed / max(el, 1)
                left = a.target - tot
                print(f"[{ts()}] done {tot}/{a.target} | this run {processed} in {el/60:.0f} min | ETA {left/max(rate, 1e-9)/3600:.1f} h | calls {api.calls}", flush=True)
    except Stopped:
        pass
    finally:
        meta_add(db, "calls_total", api.calls - last_calls)
        db.commit()
        n = db.execute("SELECT COUNT(*) FROM matches WHERE status='done'").fetchone()[0]
        print(f"[{ts()}] stopped. usable matches on disk: {n}/{a.target}. Re-run the same command to resume. "
              f"Report: python collector/report.py --out {out}", flush=True)


if __name__ == "__main__":
    main()
