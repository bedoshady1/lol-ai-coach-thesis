"""Fight windows from a Match-V5 timeline (EXECUTION_VLM_PLAN.md, Section 2).

Outputs use champion names, never player identifiers, so fight files can be committed.
"""
import bisect, math
import config


def champ_names(match):
    return {p["participantId"]: p["championName"] for p in match["info"]["participants"]}


def roster(match, pid):
    ps = match["info"]["participants"]
    me = next(p for p in ps if p["participantId"] == pid)
    teams = {"100": [], "200": []}
    for p in ps:
        teams[str(p["teamId"])].append(p["championName"])
    return {"player": me["championName"], "player_team": str(me["teamId"]), "teams": teams}


def position_at(timeline, pid, t_ms):
    """Linear interpolation between the once-per-minute snapshots (approximate, as in demo/analyze.py)."""
    frames = timeline["info"]["frames"]
    ts = [f["timestamp"] for f in frames]

    def at(i):
        p = frames[i]["participantFrames"].get(str(pid), {}).get("position")
        return None if p is None else (p["x"], p["y"])
    i = bisect.bisect_right(ts, t_ms) - 1
    if i < 0:
        return at(0)
    if i >= len(frames) - 1:
        return at(len(frames) - 1)
    a, b = at(i), at(i + 1)
    if a is None or b is None:
        return a or b
    f = (t_ms - ts[i]) / (ts[i + 1] - ts[i])
    return (a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1]))


def _dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def anchors(match, timeline, pid):
    names = champ_names(match)
    out = []
    for fr in timeline["info"]["frames"]:
        for e in fr.get("events", []):
            pos = e.get("position")
            if e["type"] == "CHAMPION_KILL":
                helpers = e.get("assistingParticipantIds", [])
                if pid in (e["killerId"], e["victimId"]) or pid in helpers:
                    out.append({"t_s": e["timestamp"] / 1000, "type": "kill", "victim": names[e["victimId"]],
                                "killer": names.get(e["killerId"], "executed"),
                                "assists": sorted(names[a] for a in helpers), "position": [pos["x"], pos["y"]]})
            elif e["type"] == "ELITE_MONSTER_KILL":
                took_part = e.get("killerId") == pid or pid in e.get("assistingParticipantIds", [])
                me = position_at(timeline, pid, e["timestamp"])
                near = me is not None and _dist(me, (pos["x"], pos["y"])) <= config.NEAR_UNITS
                if took_part or near:
                    out.append({"t_s": e["timestamp"] / 1000, "type": "objective",
                                "monster": e.get("monsterSubType") or e.get("monsterType"),
                                "killer_team": str(e.get("killerTeamId")), "position": [pos["x"], pos["y"]]})
    return sorted(out, key=lambda a: a["t_s"])


def fight_windows(match, timeline, pid):
    groups = []
    for a in anchors(match, timeline, pid):
        if groups and a["t_s"] - groups[-1][-1]["t_s"] <= config.MERGE_GAP_S:
            groups[-1].append(a)
        else:
            groups.append([a])
    mid, end = match["metadata"]["matchId"], float(match["info"]["gameDuration"])
    return [{"fight_id": f"{mid}_F{i + 1:02d}", "start_s": max(0.0, g[0]["t_s"] - config.LEAD_S),
             "end_s": min(end, g[-1]["t_s"] + config.TAIL_S), "anchors": g} for i, g in enumerate(groups)]


def fight_file(match, timeline, pid):
    info = match["info"]
    return {"match_id": match["metadata"]["matchId"], "patch": ".".join(info["gameVersion"].split(".")[:2]),
            "duration_s": info["gameDuration"], "roster": roster(match, pid), "fights": fight_windows(match, timeline, pid)}
