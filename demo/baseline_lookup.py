"""Look up what is typical for a champion in a role (from demo/baselines.json, built from Dataset v1 by baselines.py).

context(facts) returns the numbers the data-driven rules need. Every number is a plain field so the report text can cite it.
Falls back from champion x role to role-only when the champion has fewer than MIN_N players in that role in the sample."""
import json, pathlib

HERE = pathlib.Path(__file__).parent
PATH = HERE / "baselines.json"
ROLE_NAME = {"TOP": "top", "JUNGLE": "jungle", "MIDDLE": "mid", "BOTTOM": "bottom lane", "UTILITY": "support"}  # not "bot": the tone filter bans that word
_data = None


def data():
    global _data
    if _data is None:
        if not PATH.exists():
            raise FileNotFoundError(f"{PATH} is missing. Build it with: python demo/baselines.py (needs Dataset v1)")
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


def context(f):
    d = data()
    champ, role = f["player"]["champion"], f["player"]["role"]
    g, fallback = d["champ_role"].get(f"{champ}|{role}"), False
    if g is None:
        g, fallback = d["role"].get(role), True
    if g is None:
        return None
    me, rs = f["items"]["me"], f["items"]["resist"]
    dom_physical = rs["dominant_type"] == "physical"
    scope = f"{ROLE_NAME.get(role, role.lower())} players" if fallback else f"{champ} players in {ROLE_NAME.get(role, role.lower())}"
    out = {"scope": scope, "fallback": fallback, "n": g["n"], "sample_matches": d["meta"]["matches"], "win_rate_pct": round(100 * g["win_rate"], 1), "no_boots_pct": g["no_boots_pct"],
           "cs10": stat(g, "cs10", f["lane"]["cs_at_10_me"]), "first_item": stat(g, "first_item_min", me["first_item_min"]),
           "boots": stat(g, "boots_min", me["boots_min"]), "comp15": stat(g, "comp15", me["completed_by_15"]), "comp20": stat(g, "comp20", me["completed_by_20"]),
           "resist": stat(g, "armor_end" if dom_physical else "mr_end", rs["armor_end"] if dom_physical else rs["mr_end"]),
           "control_wards": stat(g, "control_wards", f["player"]["control_wards"])}
    hq = d["global"]["enemy_top_heal_q"]  # the same for every champion: how much the enemy team's biggest healer healed, across all games
    out["enemy_heal"] = {"value": rs["enemy_top_heal"], "pct_below": pct_below(hq, rs["enemy_top_heal"]), "median": hq[10], "p75": hq[15]}
    return out
