"""One row of item-advice measures per player of a match (spec docs/superpowers/specs/2026-11-18-item-advice-design.md sections 3-4).
Used both to build the winners-vs-losers tables (itemtable.py) and, for the player being coached, to look the game up in the tables
(itemadvice.py), so both sides are computed by the same code.

Situation fields (about the lane opponent and the enemy team): opp_heal, opp_lifesteal, phys_pct, magic_pct, dmg, opp_ranged.
Player measures (about the player's own build): antiheal_min, antiheal_early, armor_early, mr_early, resist_first, armor_items, mr_items,
boots_type, boots_early, done_items. 'Early' = within the player's first ORDER_N completed items (order, not counts: counts track gold).
A row holds champion names and Data Dragon item names only: no puuid, Riot ID or summoner name."""
import concurrent.futures as cf, csv, gzip, json, pathlib, time
import items

ROOT = pathlib.Path(__file__).resolve().parent.parent
DS = ROOT / "dataset"
OUT = DS / "rulebook" / "item_rows.csv"       # private (dataset/ is git-ignored): has match ids
RANGED_MIN = 300      # PROPOSED: Data Dragon attack range at or above this counts as a ranged champion
DMG_SHARE = 60        # PROPOSED: % of the enemy team's damage to champions at which one damage type counts as dominant (same as items.RESIST_SHARE)
ORDER_N = 3           # PROPOSED: 'early' = within the first ORDER_N completed items
FORMS = {"Kayn": {1: "Rhaast", 2: "Shadow Assassin"}}   # Match-V5 participant.championTransform: 1 = Slayer (Rhaast, red), 2 = Assassin (Shadow Assassin, blue), 0 = never transformed
FIELDS = ["match", "patch", "champion", "form", "transform_min", "role", "opp", "win",
          "opp_heal", "opp_lifesteal", "phys_pct", "magic_pct", "dmg", "opp_ranged",
          "antiheal_min", "antiheal_early", "armor_early", "mr_early", "resist_first", "armor_items", "mr_items",
          "boots_type", "boots_early", "done_items"]


def _flag(db, iid, key):
    return bool(db.get(iid, {}).get(key))


def purchases_timed(events, q):
    """[(timestamp ms, item id)] bought by participant q in time order, undone purchases removed (same logic as items.build_info)."""
    buys = []
    for e in events:
        if e.get("participantId") != q:
            continue
        if e["type"] == "ITEM_PURCHASED":
            buys.append((e["timestamp"], e["itemId"]))
        elif e["type"] == "ITEM_UNDO" and e.get("beforeId"):
            for i in range(len(buys) - 1, -1, -1):
                if buys[i][1] == e["beforeId"]:
                    del buys[i]
                    break
    return buys


def player_measures(db, buys):
    done = [(t, i) for t, i in buys if items.kind(db, i) == "completed"]
    first = done[:ORDER_N]
    anti = [t for t, i in done if _flag(db, i, "grievous")]
    resist_first = "none"
    for _, i in done:
        a, m = _flag(db, i, "armor"), _flag(db, i, "mr")
        if a or m:
            resist_first = "both" if a and m else "armor" if a else "mr"
            break
    boots = [(t, i) for t, i in buys if items.kind(db, i) == "boots"]
    up = next((i for _, i in boots if db[i]["total"] >= 900), None)
    if not boots:
        boots_type = "none"
    elif up is None:
        boots_type = "basic"
    else:
        boots_type = "armor" if _flag(db, up, "armor") else "mr" if _flag(db, up, "mr") else "other"
    return {"antiheal_min": round(min(anti) / 60000, 1) if anti else "",
            "antiheal_early": int(any(_flag(db, i, "grievous") for _, i in first)),
            "armor_early": int(any(_flag(db, i, "armor") for _, i in first)), "mr_early": int(any(_flag(db, i, "mr") for _, i in first)),
            "resist_first": resist_first,
            "armor_items": sum(1 for _, i in done if _flag(db, i, "armor")), "mr_items": sum(1 for _, i in done if _flag(db, i, "mr")),
            "boots_type": boots_type, "boots_early": int(bool(boots) and (not done or boots[0][0] < done[0][0])),
            "done_items": "|".join(sorted({db[i]["name"] for _, i in done}))}


def form_of(p):
    """'Rhaast' / 'Shadow Assassin' for a Kayn who transformed, '' for every other champion (and for a Kayn who never transformed)."""
    return FORMS.get(p["championName"], {}).get(p.get("championTransform", 0), "")


def transform_minute(events, pid):
    """Game minute of the participant's CHAMPION_TRANSFORM event, or ''."""
    for e in events:
        if e.get("type") == "CHAMPION_TRANSFORM" and e.get("participantId") == pid:
            return round(e["timestamp"] / 60000, 1)
    return ""


def enemy_side(ps, p):
    """Damage split of the enemy team (damage dealt to champions)."""
    foes = [o for o in ps if o["teamId"] != p["teamId"]]
    phys = sum(o.get("physicalDamageDealtToChampions", 0) for o in foes)
    mag = sum(o.get("magicDamageDealtToChampions", 0) for o in foes)
    tru = sum(o.get("trueDamageDealtToChampions", 0) for o in foes)
    tot = max(phys + mag + tru, 1)
    pp, mp = round(100 * phys / tot), round(100 * mag / tot)
    return {"phys_pct": pp, "magic_pct": mp, "dmg": "physical" if pp >= DMG_SHARE else "magic" if mp >= DMG_SHARE else "mixed"}


def rows(match, timeline, db, names):
    """[row dict] for every participant with a role. db = items.load_items(...)[0]; names = ddnames.Names."""
    info, frames = match["info"], timeline["info"]["frames"]
    events = [e for fr in frames for e in fr.get("events", [])]
    ps = info["participants"]
    out = []
    for p in ps:
        role = p["teamPosition"]
        if not role:
            continue
        opp = next((o for o in ps if o["teamId"] != p["teamId"] and o["teamPosition"] == role), None)
        rng = names.champ_range.get(opp["championName"]) if opp else None
        row = {"match": match["metadata"]["matchId"], "patch": ".".join(info["gameVersion"].split(".")[:2]),
               "champion": p["championName"], "role": role, "opp": opp["championName"] if opp else "", "win": int(p["win"]),
               "opp_heal": opp.get("totalHeal", 0) if opp else "",
               "opp_lifesteal": int(any(_flag(db, opp.get(f"item{k}", 0), "lifesteal") for k in range(7))) if opp else "",
               "opp_ranged": int(rng >= RANGED_MIN) if rng is not None else ""}
        row["form"] = form_of(p)
        row["transform_min"] = transform_minute(events, p["participantId"]) if row["form"] else ""
        row.update(enemy_side(ps, p))
        row.update(player_measures(db, purchases_timed(events, p["participantId"])))
        out.append(row)
    return out


def row_for(match, timeline, db, names, champion):
    """The row of the player on `champion` (a champion appears once per ranked match), or None if that player has no role."""
    return next((r for r in rows(match, timeline, db, names) if r["champion"] == champion), None)


# ------------------------------------------------------------------ extraction over Dataset v1 (private output)
_ctx = {}


def _one(mid):
    try:
        if "names" not in _ctx:
            import ddnames
            _ctx["names"], _ctx["dbs"] = ddnames.Names.load(), {}
        m = json.loads(gzip.open(DS / "raw" / f"{mid}.match.json.gz").read())
        t = json.loads(gzip.open(DS / "raw" / f"{mid}.timeline.json.gz").read())
        k = ".".join(m["info"]["gameVersion"].split(".")[:2])
        if k not in _ctx["dbs"]:
            _ctx["dbs"][k] = items.load_items(m["info"]["gameVersion"])[0]
        return rows(m, t, _ctx["dbs"][k], _ctx["names"])
    except Exception as e:
        return [{"error": f"{mid}: {type(e).__name__}: {e}"}]


def extract(match_ids, out=OUT, workers=4):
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
        for i, rs in enumerate(ex.map(_one, match_ids, chunksize=20), 1):
            for r in rs:
                if "error" in r:
                    errs.append(r["error"])
                else:
                    w.writerow(r)
                    n += 1
            if i % 1000 == 0:
                print(f"  {i}/{len(match_ids)} matches, {n} rows, {int(time.time() - t0)} s", flush=True)
    return n, errs, time.time() - t0


if __name__ == "__main__":
    import argparse, lessonrows
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None, help="first N matches of the table set (for a timing slice)")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    todo = [m for m, _ in lessonrows.match_list("table", a.limit)]
    n, errs, sec = extract(todo, pathlib.Path(a.out), a.workers)
    print(f"{len(todo)} matches -> {n} rows, {len(errs)} match errors, {sec:.0f} s ({1000 * sec / max(len(todo), 1):.0f} ms per match)")
    for e in errs[:5]:
        print("  error:", e)
