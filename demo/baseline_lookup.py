"""Look up what is typical for a champion in a role (Dataset v1 baselines).

context(facts) returns the numbers the data-driven rules need. Every number is a plain field so the report text can cite it.
Table: demo/rulebook/tables/v1/baselines.json (rankbaselines.py, rank bands, table set only) when it exists, else the older pooled
demo/baselines.json (baselines.py). Comparison group (PROPOSED ladder, S-040 spec 3.2):
  player's rank band known:   champion x role x band (n >= 100) -> champion x role (n >= 100) -> role x band -> role
  band unknown (as before):   champion x role (n >= MIN_N, 40) -> role
The returned keys are the same as before (scope, fallback, n, cs10, first_item, ...) plus level and band."""
import json, pathlib
import rankbands

HERE = pathlib.Path(__file__).parent
BAND_PATH = HERE / "rulebook" / "tables" / "v1" / "baselines.json"
POOLED_PATH = HERE / "baselines.json"
PATH = BAND_PATH if BAND_PATH.exists() else POOLED_PATH
ROLE_NAME = {"TOP": "top", "JUNGLE": "jungle", "MIDDLE": "mid", "BOTTOM": "bottom lane", "UTILITY": "support"}  # not "bot": the tone filter bans that word
_data = None


def use(path):
    """Switch the table (tests, or comparing the pooled and the band table)."""
    global PATH, _data
    PATH, _data = pathlib.Path(path), None


def data():
    global _data
    if _data is None:
        if not PATH.exists():
            raise FileNotFoundError(f"{PATH} is missing. Build it with: python demo/rankbaselines.py (or python demo/baselines.py)")
        _data = json.loads(PATH.read_text(encoding="utf-8"))
    return _data


def pct_below(q, v):
    """Share (0-100) of players whose value is lower than v, from the 21-point percentile grid (5% steps), ties counted half."""
    below = sum(1 for x in q if x < v)
    equal = sum(1 for x in q if x == v)
    return int(round(100 * (below + 0.5 * equal) / len(q) / 5.0) * 5)


def stat(group, metric, value):
    m = group.get(metric)
    if value is None or not m or not m["q"] or m["n"] < 30:
        return None
    q = m["q"]
    pb = pct_below(q, value)
    return {"value": round(value, 1) if isinstance(value, float) else value, "pct_below": pb, "pct_above": 100 - pb, "median": q[10], "p25": q[5], "p75": q[15], "n": m["n"]}


def choose_group(d, champ, role, band):
    """(level, scope text, group, fallback) or None. Levels: 1 champion+role+band, 2 champion+role, 3 role+band, 4 role."""
    rn = ROLE_NAME.get(role, role.lower())
    min_n = rankbands.PARAMS["ladder_min_n"]
    if band and "champ_role_band" in d:
        bl = rankbands.BAND_LABEL[band]
        hit = rankbands.first_enough([
            (1, f"{champ} players in {rn} at {bl} rank", d["champ_role_band"].get(f"{champ}|{role}|{band}")),
            (2, f"{champ} players in {rn}", d["champ_role"].get(f"{champ}|{role}")),
            (3, f"{rn} players at {bl} rank", d["role_band"].get(f"{role}|{band}")),
        ], lambda g: g["n"] >= min_n)
        if hit:
            return hit[0], hit[1], hit[2], hit[0] == 3
    g = d["champ_role"].get(f"{champ}|{role}")
    if g is not None:
        return 2, f"{champ} players in {rn}", g, False
    g = d["role"].get(role)
    return (4, f"{rn} players", g, True) if g is not None else None


def context(f):
    d = data()
    champ, role = f["player"]["champion"], f["player"]["role"]
    band = f["player"].get("rank_band")
    hit = choose_group(d, champ, role, band if band in rankbands.BAND_LABEL else None)
    if hit is None:
        return None
    level, scope, g, fallback = hit
    me, rs = f["items"]["me"], f["items"]["resist"]
    dom_physical = rs["dominant_type"] == "physical"
    out = {"scope": scope, "fallback": fallback, "level": level, "band": band if level in (1, 3) else None, "n": g["n"],
           "sample_matches": d["meta"]["matches"], "win_rate_pct": round(100 * g["win_rate"], 1), "no_boots_pct": g["no_boots_pct"],
           "cs10": stat(g, "cs10", f["lane"]["cs_at_10_me"]), "first_item": stat(g, "first_item_min", me["first_item_min"]),
           "boots": stat(g, "boots_min", me["boots_min"]), "comp15": stat(g, "comp15", me["completed_by_15"]), "comp20": stat(g, "comp20", me["completed_by_20"]),
           "resist": stat(g, "armor_end" if dom_physical else "mr_end", rs["armor_end"] if dom_physical else rs["mr_end"]),
           "control_wards": stat(g, "control_wards", f["player"]["control_wards"])}
    hq = d["global"]["enemy_top_heal_q"]  # the same for every champion: how much the enemy team's biggest healer healed, across all games
    out["enemy_heal"] = {"value": rs["enemy_top_heal"], "pct_below": pct_below(hq, rs["enemy_top_heal"]), "median": hq[10], "p75": hq[15]}
    return out
