"""One row of lesson measures per player of a match (S-040 spec 3.4). Used both to build the lesson tables and, for the player being
coached, to compare their game with the table, so both sides are computed by the same code.

Numeric: cs10, gold10, deaths10 (deaths before minute 10), first_item_min, boots_min, kp (kill participation %), wards10 (real wards
placed per 10 minutes; trinket/sight/control only, as fightfacts.REAL_WARDS). Choice: keystone, spells (pair), first_item (name),
first_max (first basic ability to reach 5 points: Q, W or E), boots (first upgraded boots).
A row holds champion names and Data Dragon names only: no puuid, Riot ID or summoner name."""
import concurrent.futures as cf, csv, gzip, json, pathlib, sqlite3, time
import items, rankbands
from ddnames import ABILITY

ROOT = pathlib.Path(__file__).resolve().parent.parent
DS = ROOT / "dataset"
OUT = DS / "rulebook" / "lesson_rows.csv"   # private (dataset/ is git-ignored): has match ids
REAL_WARDS = {"SIGHT_WARD", "CONTROL_WARD", "YELLOW_TRINKET", "BLUE_TRINKET"}
NUMERIC = ["cs10", "gold10", "deaths10", "first_item_min", "boots_min", "kp", "wards10"]
CHOICE = ["keystone", "spells", "first_item", "first_max", "boots"]
FIELDS = ["match", "grp", "patch", "champion", "role", "opp", "opp_class", "win"] + NUMERIC + CHOICE


def _purchases(events, q):
    """Item ids bought by participant q in time order, undone purchases removed (same logic as items.build_info)."""
    buys = []
    for e in events:
        if e.get("participantId") != q:
            continue
        if e["type"] == "ITEM_PURCHASED":
            buys.append(e["itemId"])
        elif e["type"] == "ITEM_UNDO" and e.get("beforeId"):
            for i in range(len(buys) - 1, -1, -1):
                if buys[i] == e["beforeId"]:
                    del buys[i]
                    break
    return buys


def _first_max(events, q):
    pts = {1: 0, 2: 0, 3: 0}
    for e in events:
        if e["type"] == "SKILL_LEVEL_UP" and e.get("participantId") == q and e.get("levelUpType") == "NORMAL" and e.get("skillSlot") in pts:
            pts[e["skillSlot"]] += 1
            if pts[e["skillSlot"]] == 5:
                return ABILITY[e["skillSlot"]]
    return None


def rows(match, timeline, db, names, grp=None):
    """[row dict] for every participant with a role. db = items.load_items(...)[0]; names = ddnames.Names."""
    info, frames = match["info"], timeline["info"]["frames"]
    events = [e for fr in frames for e in fr.get("events", [])]
    dur = info["gameDuration"] / 60
    ps = info["participants"]
    team_kills = {t: sum(p["kills"] for p in ps if p["teamId"] == t) for t in {p["teamId"] for p in ps}}
    out = []
    for p in ps:
        role = p["teamPosition"]
        if not role:
            continue
        q = p["participantId"]
        opp = next((o for o in ps if o["teamId"] != p["teamId"] and o["teamPosition"] == role), None)
        f10 = frames[10]["participantFrames"][str(q)] if len(frames) > 10 else None
        buys = _purchases(events, q)
        done = [db[i] for i in buys if items.kind(db, i) == "completed"]
        boots_all = [i for i in buys if items.kind(db, i) == "boots"]
        boots_up = [db[i]["name"] for i in boots_all if db[i]["total"] >= 900]
        bi = items.build_info(db, events, p, frames, dur)
        style = (p.get("perks") or {}).get("styles") or []
        key_id = style[0]["selections"][0]["perk"] if style and style[0].get("selections") else None
        wards = sum(1 for e in events if e["type"] == "WARD_PLACED" and e.get("creatorId") == q and e.get("wardType") in REAL_WARDS)
        out.append({
            "match": match["metadata"]["matchId"], "grp": grp, "patch": ".".join(info["gameVersion"].split(".")[:2]),
            "champion": p["championName"], "role": role, "opp": opp["championName"] if opp else None,
            "opp_class": names.champ_class.get(opp["championName"]) if opp else None, "win": int(p["win"]),
            "cs10": f10["minionsKilled"] + f10["jungleMinionsKilled"] if f10 else None, "gold10": f10["totalGold"] if f10 else None,
            "deaths10": sum(1 for e in events if e["type"] == "CHAMPION_KILL" and e.get("victimId") == q and e["timestamp"] < 600000) if f10 else None,
            "first_item_min": bi["first_item_min"], "boots_min": bi["boots_min"],
            "kp": round(100 * (p["kills"] + p["assists"]) / max(team_kills[p["teamId"]], 1)),
            "wards10": round(10 * wards / dur, 1) if dur > 0 else None,
            "keystone": names.keystone.get(key_id) if key_id else None, "spells": names.spells(p["summoner1Id"], p["summoner2Id"]),
            "first_item": done[0]["name"] if done else None, "first_max": _first_max(events, q), "boots": boots_up[0] if boots_up else None,
        })
    return out


def row_for(match, timeline, db, names, champion, grp=None):
    """The lesson row of the player on `champion` (a champion appears once per ranked match), or None if that player has no role."""
    return next((r for r in rows(match, timeline, db, names, grp) if r["champion"] == champion), None)


# ------------------------------------------------------------------ extraction over Dataset v1 (private output)
_ctx = {}


def _one(args):
    mid, grp = args
    try:
        if "names" not in _ctx:
            import ddnames
            _ctx["names"], _ctx["dbs"] = ddnames.Names.load(), {}
        m = json.loads(gzip.open(DS / "raw" / f"{mid}.match.json.gz").read())
        t = json.loads(gzip.open(DS / "raw" / f"{mid}.timeline.json.gz").read())
        k = ".".join(m["info"]["gameVersion"].split(".")[:2])
        if k not in _ctx["dbs"]:
            _ctx["dbs"][k] = items.load_items(m["info"]["gameVersion"])[0]
        return rows(m, t, _ctx["dbs"][k], _ctx["names"], grp)
    except Exception as e:
        return [{"error": f"{mid}: {type(e).__name__}: {e}"}]


def match_list(split="table", limit=None):
    db = sqlite3.connect(f"file:{DS / 'state.db'}?mode=ro", uri=True)
    try:
        todo = sorted(db.execute("select match_id, grp from matches where status='done'"))
    finally:
        db.close()
    todo = [(m, g) for m, g in todo if split is None or rankbands.split_of(m) == split]
    return todo[:limit] if limit else todo


def extract(todo, out=OUT, workers=4):
    """Writes the private CSV; returns (rows written, errors, seconds)."""
    import ddnames
    ddnames.Names.load()  # download/cache Data Dragon once before the workers start
    for v in sorted({"16.%s" % s for s in range(14, 21)}):
        items.load_items(v + ".1")
    out.parent.mkdir(parents=True, exist_ok=True)
    t0, n, errs = time.time(), 0, []
    with open(out, "w", newline="", encoding="utf-8") as fh, cf.ProcessPoolExecutor(max_workers=workers) as ex:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        for i, rs in enumerate(ex.map(_one, todo, chunksize=20), 1):
            for r in rs:
                if "error" in r:
                    errs.append(r["error"])
                else:
                    w.writerow(r)
                    n += 1
            if i % 1000 == 0:
                print(f"  {i}/{len(todo)} matches, {n} rows, {int(time.time() - t0)} s", flush=True)
    return n, errs, time.time() - t0


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None, help="first N matches of the table set (for a timing slice)")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    todo = match_list("table", a.limit)
    n, errs, sec = extract(todo, pathlib.Path(a.out), a.workers)
    print(f"{len(todo)} matches -> {n} rows, {len(errs)} match errors, {sec:.0f} s ({1000 * sec / max(len(todo), 1):.0f} ms per match)")
    for e in errs[:5]:
        print("  error:", e)
