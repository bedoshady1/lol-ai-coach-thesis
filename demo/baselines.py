"""Build data-driven baselines from Dataset v1 (20,000 matches): what is typical for a champion in a role.

Step 1  extract one row per player (200,000 rows) -> dataset/baselines/player_metrics.csv   (private, not committed)
Step 2  aggregate -> demo/baselines.json  (quantiles per champion x role, role x rank group, role; no identifiers; committed)
Usage:  python demo/baselines.py            (extract + aggregate; ~10-20 min on 12 cores)
        python demo/baselines.py --aggregate-only
The metrics are exactly the ones the item/lane rules use, computed with the same functions (items.py), so a rule's number and its baseline are comparable."""
import concurrent.futures as cf, gzip, json, pathlib, sqlite3, sys, time
import numpy as np, pandas as pd
from items import load_items, build_info

ROOT = pathlib.Path(__file__).resolve().parent.parent
DS = ROOT / "dataset"
OUT = DS / "baselines"
JSON_OUT = pathlib.Path(__file__).parent / "baselines.json"
GRID = list(range(0, 101, 5))
METRICS = ["cs10", "first_item_min", "boots_min", "comp15", "comp20", "armor_end", "mr_end", "dom_share", "dom_resist_end", "other_resist_end",
           "control_wards", "vision_per_min"]
MIN_N = 40  # smallest group used as a baseline


def read(path):
    return json.loads(gzip.open(path).read())


_dbs = {}


def items_db(version):
    k = ".".join(version.split(".")[:2])
    if k not in _dbs:
        _dbs[k] = load_items(version)[0]
    return _dbs[k]


def one(args):
    mid, grp = args
    try:
        m, t = read(DS / "raw" / f"{mid}.match.json.gz"), read(DS / "raw" / f"{mid}.timeline.json.gz")
        info, frames = m["info"], t["info"]["frames"]
        events = [e for fr in frames for e in fr.get("events", [])]
        db = items_db(info["gameVersion"])
        dur = info["gameDuration"] / 60
        rows = []
        for p in info["participants"]:
            role = p["teamPosition"]
            if not role:
                continue
            q = str(p["participantId"])
            bi = build_info(db, events, p, frames, dur)
            last = frames[-1]["participantFrames"][q]["championStats"]
            f10 = frames[min(10, len(frames) - 1)]["participantFrames"][q]
            foe_heal = max(o["totalHeal"] for o in info["participants"] if o["teamId"] != p["teamId"])
            taken = {"p": p["physicalDamageTaken"], "m": p["magicDamageTaken"], "t": p["trueDamageTaken"]}
            tot = max(sum(taken.values()), 1)
            dom_phys = taken["p"] >= taken["m"]
            rows.append({
                "match": mid, "grp": grp, "patch": ".".join(info["gameVersion"].split(".")[:2]), "champion": p["championName"], "role": role, "win": int(p["win"]),
                "dur": round(dur, 1),
                "cs10": f10["minionsKilled"] + f10["jungleMinionsKilled"] if len(frames) > 10 else None,
                "first_item_min": bi["first_item_min"], "boots_min": bi["boots_min"], "comp15": bi["completed_by_15"], "comp20": bi["completed_by_20"],
                "armor_end": round(last["armor"]), "mr_end": round(last["magicResist"]),
                "dom_share": round(100 * max(taken["p"], taken["m"]) / tot), "dom_phys": int(dom_phys),
                "dom_resist_end": round(last["armor"] if dom_phys else last["magicResist"]), "other_resist_end": round(last["magicResist"] if dom_phys else last["armor"]),
                "control_wards": p["detectorWardsPlaced"], "vision_per_min": round(p["visionScore"] / dur, 2),
                "enemy_top_heal": round(foe_heal), "has_grievous": int(bool(bi["final_has_grievous"])),
                "heals_team": round(p["totalHealsOnTeammates"] + p["totalDamageShieldedOnTeammates"]),
            })
        return rows
    except Exception as e:  # keep going; counted below
        return [{"error": f"{mid}: {type(e).__name__}: {e}"}]


def extract():
    OUT.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(f"file:{DS / 'state.db'}?mode=ro", uri=True)
    todo = list(db.execute("select match_id, grp from matches where status='done'"))
    versions = {r[0] for r in db.execute("select distinct patch from matches where status='done'")}
    print(len(todo), "matches; patches", sorted(versions), flush=True)
    for v in versions:  # download Data Dragon once, before the workers start
        load_items(v if v.count(".") >= 2 else v + ".1")
    t0, rows, errs = time.time(), [], []
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        for i, r in enumerate(ex.map(one, todo, chunksize=40), 1):
            for x in r:
                (errs if "error" in x else rows).append(x)
            if i % 2000 == 0:
                print(f"  {i}/{len(todo)} matches, {len(rows)} rows, {int(time.time() - t0)} s", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "player_metrics.csv", index=False)
    print(f"wrote {len(df)} rows, {len(errs)} match errors in {int(time.time() - t0)} s", flush=True)
    if errs:
        (OUT / "errors.txt").write_text("\n".join(x["error"] for x in errs[:200]))
    return df


def grid(s):
    s = s.dropna()
    return [round(float(v), 2) for v in np.percentile(s, GRID)] if len(s) else None


def summarise(g):
    out = {"n": int(len(g)), "win_rate": round(float(g["win"].mean()), 3)}
    for m in METRICS:
        s = g[m].dropna()
        out[m] = {"n": int(len(s)), "q": grid(s)}
    out["no_boots_pct"] = round(float(100 * g["boots_min"].isna().mean()), 1)
    out["no_item_pct"] = round(float(100 * g["first_item_min"].isna().mean()), 1)
    return out


def aggregate(df):
    res = {"meta": {"matches": int(df["match"].nunique()), "player_rows": int(len(df)), "grid_percentiles": GRID, "min_n": MIN_N,
                    "patches": sorted(df["patch"].unique().tolist()), "source": "Dataset v1, EUW ranked solo/duo, 8 rank groups x 2,500 matches"},
           "champ_role": {}, "role_grp": {}, "role": {}}
    for (c, r), g in df.groupby(["champion", "role"]):
        if len(g) >= MIN_N:
            res["champ_role"][f"{c}|{r}"] = summarise(g)
    for (r, gp), g in df.groupby(["role", "grp"]):
        res["role_grp"][f"{r}|{gp}"] = summarise(g)
    for r, g in df.groupby("role"):
        res["role"][r] = summarise(g)
    # one value per match side is enough for the enemy-healing distribution: use every player row (each match appears 10 times, the shape is the same)
    res["global"] = {"enemy_top_heal_q": grid(df["enemy_top_heal"]), "grievous_share_pct": round(float(100 * df["has_grievous"].mean()), 1)}
    JSON_OUT.write_text(json.dumps(res, separators=(",", ":")), encoding="utf-8")
    print(f"wrote {JSON_OUT} ({JSON_OUT.stat().st_size // 1024} KB): {len(res['champ_role'])} champion-role groups (n >= {MIN_N}), "
          f"{len(res['role_grp'])} role x rank, {len(res['role'])} roles", flush=True)


if __name__ == "__main__":
    df = pd.read_csv(OUT / "player_metrics.csv") if "--aggregate-only" in sys.argv else extract()
    aggregate(df)
