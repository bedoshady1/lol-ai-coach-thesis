"""Signal extraction for the coaching demo: raw Match-V5 + Timeline -> facts (one dict per match).

Everything the report says comes from this file's output. Parameters are explicit (PARAMS) and shown on the page.

Position caveat (important): the Timeline stores each player's position once per minute. A position at any other
moment (objective kill, fight, death of a teammate...) is LINEAR INTERPOLATION between the two surrounding minute
snapshots, so it is approximate (a champion can cross a large part of the map in 30 s). Exact positions exist only
at the moment of a kill (CHAMPION_KILL.position = victim) and an objective kill (ELITE_MONSTER_KILL.position).
"""
import json, sys, pathlib, math, bisect

MIN = 60000
PARAMS = {
    "r_near": 2500,          # map units: "near" an ally / objective / fight centre
    "fight_gap_s": 15,       # kills closer than this in time ...
    "fight_link": 4000,      # ... and in space (map units) belong to the same fight
    "fight_min_kills": 3,    # a cluster with at least this many kills counts as a team fight
    "deep_enemy_half": 0.6,  # share of the base-to-base diagonal beyond which a spot counts as deep in the enemy half
    "deep_pct": 60,          # same threshold as a percentage (for display)
    "obj_window_s": 90,      # a death within this many seconds of an enemy objective kill is "near" it
    "unspent_gold": 1500,    # unspent gold level treated as a lot
    "swing_window_min": 3,   # window length for the biggest team-gold swing
    "dead_window_s": 50,     # an objective/fight within this many seconds after your death is not counted as "away" (you may have been dead)
    "cp1": 10, "cp2": 15,    # lane checkpoints (minutes)
    "map_max": 14870,
}
R = PARAMS["r_near"]


def load(p):
    b = pathlib.Path(p).read_bytes()
    try:
        return json.loads(b.decode("utf-8"))
    except UnicodeDecodeError:  # raw files saved by the seed script use the Windows default codepage
        return json.loads(b.decode("cp1252"))


def dist(a, b):
    if a is None or b is None:
        return float("inf")
    return math.hypot(a[0] - b[0], a[1] - b[1])


def analyze(match, tl, puuid, items_db=None):
    info = match["info"]
    ps = info["participants"]
    me = next(p for p in ps if p["puuid"] == puuid)
    pid, team = me["participantId"], me["teamId"]
    enemy_team = 200 if team == 100 else 100
    opp = next(p for p in ps if p["teamPosition"] == me["teamPosition"] and p["teamId"] != team)
    mates = [p for p in ps if p["teamId"] == team]
    others = [p for p in mates if p is not me]
    foes = [p for p in ps if p["teamId"] != team]
    frames = tl["info"]["frames"]
    n = len(frames)
    ts = [f["timestamp"] for f in frames]
    team_of = {p["participantId"]: p["teamId"] for p in ps}
    champ_of = {p["participantId"]: p["championName"] for p in ps}
    role = me["teamPosition"]

    def xy(frame, q):
        pos = frame["participantFrames"][str(q)].get("position")
        return (pos["x"], pos["y"]) if pos else None

    def pos(q, t):
        t = max(ts[0], min(ts[-1], t))
        i = min(bisect.bisect_right(ts, t) - 1, n - 1)
        a = xy(frames[i], q)
        if i == n - 1 or a is None:
            return a
        b = xy(frames[i + 1], q)
        if b is None:
            return a
        w = (t - ts[i]) / (ts[i + 1] - ts[i])
        return (a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w)

    def pf(i, p):
        return frames[min(i, n - 1)]["participantFrames"][str(p["participantId"])]

    def cs(i, p):
        f = pf(i, p)
        return f["minionsKilled"] + f["jungleMinionsKilled"]

    def team_gold(i, t):
        return sum(pf(i, p)["totalGold"] for p in ps if p["teamId"] == t)

    gold_diff = [team_gold(i, team) - team_gold(i, enemy_team) for i in range(n)]
    lane_gold_diff = [pf(i, me)["totalGold"] - pf(i, opp)["totalGold"] for i in range(n)]
    my_cs = [cs(i, me) for i in range(n)]
    opp_cs = [cs(i, opp) for i in range(n)]

    events = sorted([e for f in frames for e in f["events"]], key=lambda e: e["timestamp"])
    kill_events = [e for e in events if e["type"] == "CHAMPION_KILL"]
    elite = [e for e in events if e["type"] == "ELITE_MONSTER_KILL"]

    def epos(e):
        p = e.get("position")
        return (p["x"], p["y"]) if p else None

    def snapshot(t, at=None, override=None):
        out = []
        for p in ps:
            q = p["participantId"]
            pp = override if (override and q == override[2]) else pos(q, t)
            if pp is None:
                continue
            out.append({"pid": q, "team": p["teamId"], "champ": p["championName"], "me": q == pid, "x": round(pp[0]), "y": round(pp[1])})
        return out

    def near_counts(t, centre, exclude=()):
        allies = sum(1 for p in others if p["participantId"] not in exclude and dist(pos(p["participantId"], t), centre) <= R)
        foes_n = sum(1 for p in foes if dist(pos(p["participantId"], t), centre) <= R)
        return allies, foes_n

    def depth(p):  # 0 = own base corner, 1 = enemy base corner (blue base bottom-left, red top-right)
        d = (p[0] + p[1]) / (2 * PARAMS["map_max"])
        return d if team == 100 else 1 - d

    my_death_times = [e["timestamp"] for e in kill_events if e["victimId"] == pid]

    def recently_dead(t):
        return any(0 <= t - d <= PARAMS["dead_window_s"] * 1000 for d in my_death_times)

    # ---------- objectives ----------
    objectives = []
    for e in elite:
        c = epos(e)
        t = e["timestamp"]
        a_near, f_near = near_counts(t, c)
        mine_obj = e["killerTeamId"] == team
        objectives.append({
            "t": t, "min": round(t / MIN, 1), "what": (e.get("monsterSubType") or e["monsterType"]).replace("_", " ").title(),
            "kind": e["monsterType"], "mine": mine_obj,
            "i_took_part": e["killerId"] == pid or pid in e.get("assistingParticipantIds", []), "recently_dead": recently_dead(t),
            "my_dist": round(dist(pos(pid, t), c)), "my_dist_30s_before": round(dist(pos(pid, t - 30000), c)),
            "allies_near": a_near, "enemies_near": f_near,
            "x": round(c[0]) if c else None, "y": round(c[1]) if c else None,
        })

    # ---------- fights (clusters of kills) ----------
    clusters = []
    for k in kill_events:
        if clusters:
            last = clusters[-1][-1]
            if k["timestamp"] - last["timestamp"] <= PARAMS["fight_gap_s"] * 1000 and dist(epos(k), epos(last)) <= PARAMS["fight_link"]:
                clusters[-1].append(k)
                continue
        clusters.append([k])
    fights = []
    for c in clusters:
        if len(c) < PARAMS["fight_min_kills"]:
            continue
        t0, t1 = c[0]["timestamp"], c[-1]["timestamp"]
        tm = (t0 + t1) // 2
        cx = sum(epos(k)[0] for k in c) / len(c)
        cy = sum(epos(k)[1] for k in c) / len(c)
        centre = (cx, cy)
        my_k = sum(1 for k in c if k["killerId"] == pid)
        my_a = sum(1 for k in c if pid in k.get("assistingParticipantIds", []))
        my_d = sum(1 for k in c if k["victimId"] == pid)
        team_k = sum(1 for k in c if team_of[k["victimId"]] != team)
        enemy_k = len(c) - team_k
        d_me = dist(pos(pid, tm), centre)
        involved = bool(my_k or my_a or my_d)
        a_near, f_near = near_counts(tm, centre)
        near_obj = next((o["what"] for o in objectives if abs(o["t"] - tm) <= 45000 and o["x"] is not None and dist((o["x"], o["y"]), centre) <= 4000), None)
        fights.append({
            "t": tm, "min": round(tm / MIN, 1), "start_min": round(t0 / MIN, 1), "end_min": round(t1 / MIN, 1), "kills": len(c),
            "team_kills": team_k, "enemy_kills": enemy_k, "won": team_k > enemy_k, "lost": team_k < enemy_k,
            "my_kills": my_k, "my_assists": my_a, "my_deaths": my_d, "involved": involved, "died": bool(my_d),
            "my_dist": round(d_me),
            "status": "involved" if involved else ("nearby" if d_me <= R else ("dead_earlier" if recently_dead(t0) else "absent")),
            "allies_near": a_near, "enemies_near": f_near, "objective": near_obj,
            "x": round(cx), "y": round(cy),
        })

    def fight_index(t):
        for i, f in enumerate(fights):
            if f["start_min"] * MIN - 1500 <= t <= f["end_min"] * MIN + 1500:
                return i
        return None

    # ---------- my deaths ----------
    deaths, kills_by_me = [], []
    for e in kill_events:
        if e["victimId"] == pid:
            c = epos(e)
            t = e["timestamp"]
            a_near, f_near = near_counts(t, c)
            m = min(t // MIN, n - 1)
            near_objs = [o["what"] for o in objectives if not o["mine"] and -30000 <= o["t"] - t <= PARAMS["obj_window_s"] * 1000]
            deaths.append({
                "t": t, "min": round(t / MIN, 1), "killer": champ_of.get(e["killerId"], "executed"), "assisters": len(e.get("assistingParticipantIds", [])),
                "team_gold_diff_at_death": gold_diff[m], "allies_near": a_near, "enemies_near": f_near,
                "depth_enemy_half": round(depth(c), 2), "deep": depth(c) > PARAMS["deep_enemy_half"],
                "fight": fight_index(t), "enemy_objective_near": near_objs,
                "bounty_given": e.get("bounty", 0) + e.get("shutdownBounty", 0), "x": round(c[0]), "y": round(c[1]),
            })
        if e["killerId"] == pid:
            kills_by_me.append(e)

    # ---------- economy / vision / levels ----------
    unspent = [(i, pf(i, me)["currentGold"]) for i in range(3, n)]
    mx = max(unspent, key=lambda x: x[1])
    ward_me = [e["timestamp"] for e in events if e["type"] == "WARD_PLACED" and e.get("creatorId") == pid]
    ward_opp = [e["timestamp"] for e in events if e["type"] == "WARD_PLACED" and e.get("creatorId") == opp["participantId"]]
    wards_me_series = [sum(1 for x in ward_me if x <= ts[i]) for i in range(n)]
    wards_opp_series = [sum(1 for x in ward_opp if x <= ts[i]) for i in range(n)]
    lvl = lambda p, minute: pf(minute, p)["level"]

    # ---------- isolation: distance to nearest ally at each minute snapshot ----------
    def nearest_ally_dist(p, i):
        mine = xy(frames[i], p["participantId"])
        ds = [dist(mine, xy(frames[i], o["participantId"])) for o in mates if o is not p]
        return min(ds) if ds else 0

    iso_me = [round(nearest_ally_dist(me, i)) for i in range(n)]
    iso_team = [round(sum(nearest_ally_dist(p, i) for p in mates) / len(mates)) for i in range(n)]
    start = min(5, n - 1)
    avg_iso = {p["participantId"]: sum(nearest_ally_dist(p, i) for i in range(start, n)) / max(n - start, 1) for p in mates}
    iso_rank = 1 + sum(1 for q, v in avg_iso.items() if v < avg_iso[pid])

    # ---------- biggest team-gold swings ----------
    w = min(PARAMS["swing_window_min"], n - 1)

    def window(m):
        a, b = ts[m], ts[m + w]
        ks = [e for e in kill_events if a <= e["timestamp"] <= b]
        os_ = [o for o in objectives if a <= o["t"] <= b]
        return {"start_min": m, "end_min": m + w, "gold_swing": gold_diff[m + w] - gold_diff[m],
                "team_kills": sum(1 for e in ks if team_of[e["victimId"]] != team), "enemy_kills": sum(1 for e in ks if team_of[e["victimId"]] == team),
                "team_objectives": sum(1 for o in os_ if o["mine"]), "enemy_objectives": sum(1 for o in os_ if not o["mine"]),
                "my_deaths": sum(1 for e in ks if e["victimId"] == pid)}

    wins = [window(m) for m in range(0, n - w)]
    worst, best = min(wins, key=lambda x: x["gold_swing"]), max(wins, key=lambda x: x["gold_swing"])
    low = min(range(n), key=lambda i: gold_diff[i])
    high = max(range(n), key=lambda i: gold_diff[i])

    tobj = {t["teamId"]: t["objectives"] for t in info["teams"]}
    mine_o, their_o = tobj[team], tobj[enemy_team]
    team_kills_total = sum(p["kills"] for p in mates)
    dur_min = info["gameDuration"] / 60
    rank = lambda fn, grp, p: 1 + sum(1 for x in grp if fn(x) > fn(p))
    rank_low = lambda fn, grp, p: 1 + sum(1 for x in grp if fn(x) < fn(p))
    csf = lambda p: p["totalMinionsKilled"] + p["neutralMinionsKilled"]
    mine_objs = [o for o in objectives if o["mine"]]
    enemy_objs = [o for o in objectives if not o["mine"]]

    summary = {
        "deaths_total": len(deaths),
        "deaths_alone": sum(1 for d in deaths if d["allies_near"] == 0),
        "deaths_deep": sum(1 for d in deaths if d["deep"]),
        "deaths_in_fights": sum(1 for d in deaths if d["fight"] is not None),
        "deaths_outside_fights": sum(1 for d in deaths if d["fight"] is None),
        "deaths_near_enemy_objective": sum(1 for d in deaths if d["enemy_objective_near"]),
        "bounty_given_total": sum(d["bounty_given"] for d in deaths),
        "fights_total": len(fights),
        "fights_involved": sum(1 for f in fights if f["involved"]),
        "fights_nearby": sum(1 for f in fights if f["status"] == "nearby"),
        "fights_absent": sum(1 for f in fights if f["status"] == "absent"),
        "fights_survived": sum(1 for f in fights if f["involved"] and not f["died"]),
        "fights_team_won": sum(1 for f in fights if f["won"]), "fights_team_lost": sum(1 for f in fights if f["lost"]),
        "obj_enemy_total": len(enemy_objs), "obj_enemy_far": sum(1 for o in enemy_objs if o["my_dist"] > R and not o["recently_dead"]),
        "obj_mine_total": len(mine_objs), "obj_mine_took_part": sum(1 for o in mine_objs if o["i_took_part"]),
        "max_unspent_gold": mx[1], "max_unspent_min": mx[0], "frames_over_unspent": sum(1 for _, g in unspent if g >= PARAMS["unspent_gold"]),
        "cs_gap_10": opp_cs[min(PARAMS["cp1"], n - 1)] - my_cs[min(PARAMS["cp1"], n - 1)],
        "cs_gap_end": csf(opp) - csf(me),
        "level_gap_10": lvl(opp, min(PARAMS["cp1"], n - 1)) - lvl(me, min(PARAMS["cp1"], n - 1)),
        "isolation_avg_me": round(avg_iso[pid]), "isolation_avg_team": round(sum(v for q, v in avg_iso.items() if q != pid) / max(len(avg_iso) - 1, 1)),
        "isolation_rank_closest": iso_rank,
        "time_dead_pct": round(100 * me["totalTimeSpentDead"] / max(me["timePlayed"], 1)),
        "worst_window": worst, "best_window": best,
        "max_deficit": {"gold": -gold_diff[low], "min": low}, "max_lead": {"gold": gold_diff[high], "min": high},
        "mates_avg_deaths": round(sum(p["deaths"] for p in others) / max(len(others), 1), 1),
        "enemy_avg_deaths": round(sum(p["deaths"] for p in foes) / max(len(foes), 1), 1),
        "swing_10_15": gold_diff[min(PARAMS["cp1"], n - 1)] - gold_diff[min(PARAMS["cp2"], n - 1)],
        "vision_rank_team": rank(lambda p: p["visionScore"], mates, me),
        "damage_rank_team": rank(lambda p: p["totalDamageDealtToChampions"], mates, me),
        "deaths_rank_fewest": rank_low(lambda p: p["deaths"], mates, me) , "cs_rank_team": rank(csf, mates, me),
        "kill_participation_pct": round(100 * (me["kills"] + me["assists"]) / max(team_kills_total, 1)),
        "damage_share_pct": round(100 * me["totalDamageDealtToChampions"] / max(sum(p["totalDamageDealtToChampions"] for p in mates), 1)),
        "objective_damage_rank_team": rank(lambda p: p["damageDealtToObjectives"], mates, me),
    }

    facts = {
        "params": PARAMS,
        "match": {"id": match["metadata"]["matchId"], "patch": info["gameVersion"], "queue": info["queueId"], "duration_min": round(dur_min, 1), "won": me["win"]},
        "player": {"champion": me["championName"], "role": role, "kda": f"{me['kills']}/{me['deaths']}/{me['assists']}",
                   "kills": me["kills"], "deaths": me["deaths"], "assists": me["assists"], "cs_total": csf(me), "cs_per_min": round(csf(me) / dur_min, 1),
                   "damage_to_champs": me["totalDamageDealtToChampions"], "vision_score": me["visionScore"], "wards_placed": me["wardsPlaced"],
                   "wards_killed": me["wardsKilled"], "control_wards": me["detectorWardsPlaced"], "time_dead_s": me["totalTimeSpentDead"],
                   "gold_earned": me["goldEarned"], "level": me["champLevel"], "heals_on_teammates": round(me["totalHealsOnTeammates"]),
                   "shields_on_teammates": round(me["totalDamageShieldedOnTeammates"]), "damage_taken": me["totalDamageTaken"], "cc_time_s": me["timeCCingOthers"]},
        "lane_opponent": {"champion": opp["championName"], "kda": f"{opp['kills']}/{opp['deaths']}/{opp['assists']}", "cs_total": csf(opp), "vision_score": opp["visionScore"]},
        "lane": {"cs_at_10_me": my_cs[min(PARAMS["cp1"], n - 1)], "cs_at_10_opp": opp_cs[min(PARAMS["cp1"], n - 1)],
                 "lane_gold_diff_at_10": lane_gold_diff[min(PARAMS["cp1"], n - 1)], "lane_gold_diff_end": lane_gold_diff[-1]},
        "team": {"kills": team_kills_total, "enemy_kills": sum(p["kills"] for p in foes),
                 "gold_diff_at_10": gold_diff[min(PARAMS["cp1"], n - 1)], "gold_diff_at_15": gold_diff[min(PARAMS["cp2"], n - 1)], "gold_diff_end": gold_diff[-1],
                 "towers_mine": mine_o["tower"]["kills"], "towers_theirs": their_o["tower"]["kills"], "dragons_mine": mine_o["dragon"]["kills"], "dragons_theirs": their_o["dragon"]["kills"],
                 "barons_mine": mine_o["baron"]["kills"], "barons_theirs": their_o["baron"]["kills"], "heralds_mine": mine_o["riftHerald"]["kills"], "heralds_theirs": their_o["riftHerald"]["kills"],
                 "teammate_deaths": sorted([p["deaths"] for p in others], reverse=True)},
        "summary": summary,
        "deaths": deaths, "fights": fights, "objectives": objectives,
        "pings": {k: me[k] for k in me if k.endswith("Pings") and me[k]},
        "series": {"minute": list(range(n)), "team_gold_diff": gold_diff, "lane_gold_diff": lane_gold_diff, "my_cs": my_cs, "opp_cs": opp_cs,
                   "wards_me": wards_me_series, "wards_opp": wards_opp_series, "iso_me": iso_me, "iso_team": iso_team},
        "my_kill_times_min": [round(e["timestamp"] / MIN, 1) for e in kills_by_me],
    }

    # ---------- moments (for the map): everything with a position, with all 10 players at that time ----------
    moments = []
    for o in objectives:
        if o["x"] is not None:
            moments.append({"kind": "objective", "t": o["t"], "min": o["min"], "label": o["what"] + (" (your team)" if o["mine"] else " (enemy)"), "at": [o["x"], o["y"]],
                            "players": snapshot(o["t"]), "my_dist": o["my_dist"], "allies_near": o["allies_near"], "enemies_near": o["enemies_near"],
                            "note": "You took part in the kill" if o["i_took_part"] else ("You were not part of the kill (you had died shortly before)" if o["recently_dead"] else "You were not part of the kill")})
    for i, f in enumerate(fights):
        moments.append({"kind": "fight", "t": f["t"], "min": f["min"], "label": f"Team fight, {f['kills']} kills ({f['team_kills']} for your team, {f['enemy_kills']} for the enemy)" + (f" near {f['objective']}" if f["objective"] else ""),
                        "at": [f["x"], f["y"]], "players": snapshot(f["t"]), "my_dist": f["my_dist"], "allies_near": f["allies_near"], "enemies_near": f["enemies_near"],
                        "note": {"involved": "You were involved", "nearby": "You were close but not involved", "absent": "You were away from it", "dead_earlier": "You had died shortly before"}[f["status"]]})
    for d in deaths:
        moments.append({"kind": "death", "t": d["t"], "min": d["min"], "label": f"Your death to {d['killer']}", "at": [d["x"], d["y"]],
                        "players": snapshot(d["t"], override=(d["x"], d["y"], pid)), "my_dist": 0, "allies_near": d["allies_near"], "enemies_near": d["enemies_near"],
                        "note": "Alone (no ally near)" if d["allies_near"] == 0 else f"{d['allies_near']} ally nearby"})
    moments.sort(key=lambda m: m["t"])
    facts["moments"] = moments

    if items_db is not None:
        import items as it
        b_me, b_opp = it.build_info(items_db, events, me, frames, dur_min), it.build_info(items_db, events, opp, frames, dur_min)
        facts["items"] = {"me": b_me, "opp": b_opp, "compare": it.compare(b_me, b_opp),
                          "resist": it.resist_info(me, foes, frames, pid),
                          "params": {"completed_min_gold": it.COMPLETED_MIN_GOLD, "heal_high": it.HEAL_HIGH, "resist_share": round(it.RESIST_SHARE * 100)}}
    return facts


if __name__ == "__main__":
    m, t, pu = load(sys.argv[1]), load(sys.argv[2]), sys.argv[3]
    f = analyze(m, t, pu)
    print(json.dumps({k: v for k, v in f.items() if k in ("summary", "player", "lane", "team")}, indent=1)[:6000])
    print("fights:", [(x["min"], x["kills"], x["status"], x["won"]) for x in f["fights"]])
    print("deaths:", [(x["min"], x["allies_near"], x["deep"], x["fight"]) for x in f["deaths"]])
    print("objectives:", [(x["min"], x["what"], x["mine"], x["i_took_part"], x["my_dist"]) for x in f["objectives"]])
