"""Facts for ONE fight window, from a Match-V5 match + timeline (post-match data only, no video).

A fight window comes from vision/fights.py (fight_windows): the player's kills, deaths and assists plus nearby objectives,
merged when they are close in time, with a lead before and a tail after. Every number here is either exact (taken from an
event or a minute snapshot) or approximate; the approximate ones say so in the rule text (the Timeline stores positions
only once per minute, so a position at any other moment is linear interpolation, as in demo/analyze.py).

Only kills within PARAMS["fight_link"] map units of one of the window's anchors count as part of the fight.

Keys that exist only in some windows (rules must read them with .get or `in`): death_after_s and allies_near_death (the player died in
the fight); ally_avg_level, enemy_avg_level and level_gap (champions of both sides were near the fight); me_dist can be None; everything
after `outcome` is missing when the window has no kills (has_kills is False).

Nothing here contains a player identifier: champion names and numbers only.
"""
import math, pathlib, sys
sys.path.append(str(pathlib.Path(__file__).resolve().parent.parent / "vision"))   # appended, so demo/ modules are never shadowed
import fights   # vision/fights.py: position_at

MIN_MS = 60000
# WARD_PLACED events also include wardType UNDEFINED (about half of all such events in Dataset v1: plants, traps and other champion-made objects)
# and TEEMO_MUSHROOM; only these four are wards a player buys or gets from a trinket.
REAL_WARDS = {"SIGHT_WARD", "CONTROL_WARD", "YELLOW_TRINKET", "BLUE_TRINKET"}
PARAMS = {
    "r_near": 2500,        # map units: "near" the centre of a fight (same radius as demo/analyze.py and vision/config.py)
    "gold_gap": 1500,      # team gold gap before the fight that is worth saying (PROPOSED)
    "level_gap": 1.0,      # average level gap near the fight that is worth saying (PROPOSED)
    "ward_window_s": 180,  # seconds before the first kill in which wards placed are counted (PROPOSED)
    "ward_gap": 3,         # difference in wards placed that is worth saying (PROPOSED)
    "unspent_gold": 1500,  # same level as demo/analyze.py PARAMS["unspent_gold"]
    "fight_link": 4000,    # map units: a kill belongs to this fight only if it is this close to one of the window's own anchors (same value as demo/analyze.py)
}


def _dist(a, b):
    if a is None or b is None:
        return float("inf")
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _title(s):
    return s.replace("_", " ").title()


def fight_facts(match, timeline, pid, fight):
    """Returns {'params', 'match', 'fight'} for one window dict from fights.fight_windows (same pid)."""
    ps = match["info"]["participants"]
    team_of = {p["participantId"]: p["teamId"] for p in ps}
    me_team = team_of[pid]
    me_champ = next(p["championName"] for p in ps if p["participantId"] == pid)
    frames = timeline["info"]["frames"]
    R = PARAMS["r_near"]
    a, b = fight["start_s"] * 1000, fight["end_s"] * 1000
    events = [e for f in frames for e in f.get("events", [])]
    anchor_pos = [tuple(x["position"]) for x in fight["anchors"]]

    def in_fight(e):   # a kill in another lane during the same minutes is not part of this fight
        p = (e["position"]["x"], e["position"]["y"])
        return any(_dist(p, q) <= PARAMS["fight_link"] for q in anchor_pos)
    kills = sorted([e for e in events if e["type"] == "CHAMPION_KILL" and a <= e["timestamp"] <= b and e.get("position") and in_fight(e)], key=lambda e: e["timestamp"])
    objectives = [x for x in fight["anchors"] if x["type"] == "objective"]
    out = {"has_kills": bool(kills), "fight_id": fight["fight_id"], "outcome": "even",
           "team_kills": 0, "enemy_kills": 0, "my_kills": 0, "my_assists": 0, "my_deaths": 0, "died": False, "involved": False,
           "objective_name": objectives[0]["monster"] and _title(objectives[0]["monster"]) if objectives else None,
           "objective_mine": bool(objectives) and objectives[0]["killer_team"] == str(me_team)}
    facts = {"params": PARAMS, "match": {"id": match["metadata"]["matchId"], "champion": me_champ}, "fight": out}
    if not kills:
        return facts

    t_ref = kills[0]["timestamp"]
    idx = min(t_ref // MIN_MS, len(frames) - 1)
    out["team_kills"] = sum(1 for k in kills if team_of[k["victimId"]] != me_team)
    out["enemy_kills"] = len(kills) - out["team_kills"]
    out["outcome"] = "won" if out["team_kills"] > out["enemy_kills"] else "lost" if out["team_kills"] < out["enemy_kills"] else "even"
    out["my_kills"] = sum(1 for k in kills if k["killerId"] == pid)
    out["my_assists"] = sum(1 for k in kills if pid in k.get("assistingParticipantIds", []))
    out["my_deaths"] = sum(1 for k in kills if k["victimId"] == pid)
    out["died"], out["involved"] = bool(out["my_deaths"]), bool(out["my_kills"] or out["my_assists"] or out["my_deaths"])
    out["first_kill_min"] = round(t_ref / MIN_MS, 1)
    out["first_kill_enemy"] = team_of[kills[0]["victimId"]] == me_team

    centre = (sum(k["position"]["x"] for k in kills) / len(kills), sum(k["position"]["y"] for k in kills) / len(kills))

    def at(q, t):
        return fights.position_at(timeline, q, t)

    allies = [p["participantId"] for p in ps if team_of[p["participantId"]] == me_team and p["participantId"] != pid]
    foes = [p["participantId"] for p in ps if team_of[p["participantId"]] != me_team]
    near_allies = [q for q in allies if _dist(at(q, t_ref), centre) <= R]
    near_foes = [q for q in foes if _dist(at(q, t_ref), centre) <= R]
    me_dist = _dist(at(pid, t_ref), centre)
    me_near = me_dist <= R
    out["me_dist"] = round(me_dist) if me_dist != float("inf") else None
    out["allies_near"], out["enemies_near"] = len(near_allies), len(near_foes)
    out["side_us"], out["side_them"] = len(near_allies) + (1 if me_near else 0), len(near_foes)

    death = next((k for k in kills if k["victimId"] == pid), None)
    if death:
        dpos = (death["position"]["x"], death["position"]["y"])
        out["death_after_s"] = round((death["timestamp"] - t_ref) / 1000)
        out["allies_near_death"] = sum(1 for q in allies if _dist(at(q, death["timestamp"]), dpos) <= R)

    fr = frames[idx]["participantFrames"]
    out["team_gold_diff"] = sum(fr[str(p["participantId"])]["totalGold"] * (1 if team_of[p["participantId"]] == me_team else -1) for p in ps)
    out["my_unspent_gold"] = fr[str(pid)].get("currentGold", 0)
    mine = near_allies + ([pid] if me_near else [])
    if mine and near_foes:
        out["ally_avg_level"] = round(sum(fr[str(q)]["level"] for q in mine) / len(mine), 1)
        out["enemy_avg_level"] = round(sum(fr[str(q)]["level"] for q in near_foes) / len(near_foes), 1)
        out["level_gap"] = round(out["enemy_avg_level"] - out["ally_avg_level"], 1)
    w0 = t_ref - PARAMS["ward_window_s"] * 1000
    wards = [e for e in events if e["type"] == "WARD_PLACED" and e.get("wardType") in REAL_WARDS and w0 <= e["timestamp"] <= t_ref and e.get("creatorId")]
    out["wards_team_before"] = sum(1 for e in wards if team_of[e["creatorId"]] == me_team)
    out["wards_enemy_before"] = len(wards) - out["wards_team_before"]
    return facts
