"""Facts for ONE fight, version 2 (spec 2026-11-09-assistive-fight-notes-design.md, sections 3 to 5).

Differences from fightfacts.py (which stays as it was, for the v1 results):
- The fight is the kills within P2["lead_s"] before the first anchor and P2["tail_s"] after the last anchor that lie within the link
  distance of an anchor. The clip window itself (vision/fights.py) is unchanged. (Match EUN1_4019803525: with the old 20 s lead the
  enemy's earlier kill of the player's teammate was left out of fight 1. The longer tail is harmless but was not needed for fight 6.)
- A kill sequence with exact times, killers, assists and the damage lists the timeline carries (what the victim took and dealt in the last seconds).
- Levels are exact (LEVEL_UP events); gold is interpolated between minute snapshots (approximate); items are exact (purchase, sell, undo
  and destroy events).
- Flags: the player's longest multikill chain, a wipe of either side, a win while outnumbered, a win without dying.
- An ally killed less than P2["dead_s"] seconds earlier is not counted as near (a dead player's position is not in the timeline).
- Teammates near the player's death (owner, 2026-11-15, v4 item 5: "how were there no teammates near me even though Nasus died after me"):
  the interpolated position is often wrong for a champion who dies a few seconds later (the next minute snapshot no longer shows where
  that champion fought), so a teammate who died, or got a kill, within P2["exact_s"] seconds of the player's death at the exact spot of
  that kill, within r_near of the player's death, also counts as near.
- Damage per fight for the player and the direct lane opponent (owner, same comment): what the kill events record, and the change of
  damageStats.totalDamageDoneToChampions between the minute snapshots around the fight.
Nothing here contains a player identifier: champion names and numbers only.
"""
import fightfacts as v1
import fights          # fightfacts already put vision/ on sys.path
import items as itemlib

MIN_MS = 60000
P2 = {"lead_s": 45, "tail_s": 15, "chain_gap_s": 10, "dead_s": 30, "r_near": v1.PARAMS["r_near"], "link": v1.PARAMS["fight_link"],
      "ward_window_s": v1.PARAMS["ward_window_s"], "exact_s": 10}   # exact_s: PROPOSED, seconds around the player's death in which a teammate's kill or death counts at its exact spot
ROLES = {"TOP": "top", "JUNGLE": "jungle", "MIDDLE": "middle", "BOTTOM": "bottom", "UTILITY": "support"}


def _level_ups(events):
    out = {}
    for e in events:
        if e["type"] == "LEVEL_UP":
            out.setdefault(e["participantId"], []).append((e["timestamp"], e["level"]))
    for v in out.values():
        v.sort()
    return out


def level_at(ups, frames, pid, t_ms):
    """Exact from LEVEL_UP events; a timeline with no such event at all (the synthetic test world) falls back to the minute snapshot."""
    if not ups:
        return frames[min(int(t_ms // MIN_MS), len(frames) - 1)]["participantFrames"][str(pid)]["level"]
    level = 1
    for ts, lv in ups.get(pid, []):
        if ts > t_ms:
            break
        level = lv
    return level


def gold_at(frames, pid, t_ms):
    """Total gold interpolated between the two minute snapshots around t_ms (approximate, up to 59 s from a real value)."""
    i = min(int(t_ms // MIN_MS), len(frames) - 1)
    a = frames[i]["participantFrames"][str(pid)]["totalGold"]
    if i + 1 >= len(frames):
        return a
    b = frames[i + 1]["participantFrames"][str(pid)]["totalGold"]
    f = (t_ms - frames[i]["timestamp"]) / (frames[i + 1]["timestamp"] - frames[i]["timestamp"])
    return round(a + (b - a) * f)


def items_owned(events, pid, t_ms):
    """Item ids bought and not sold, undone or destroyed (consumed as components) by t_ms. events must be sorted by time."""
    inv = []
    for e in events:
        if e["timestamp"] > t_ms:
            break
        if e.get("participantId") != pid:
            continue
        if e["type"] == "ITEM_PURCHASED":
            inv.append(e["itemId"])
        elif e["type"] in ("ITEM_SOLD", "ITEM_DESTROYED") and e["itemId"] in inv:
            inv.remove(e["itemId"])
        elif e["type"] == "ITEM_UNDO" and e.get("beforeId") in inv:
            inv.remove(e["beforeId"])
    return inv


def _damage(lst, champ):
    out = {}
    for x in lst or []:
        q = x.get("participantId")
        if q in champ:
            out[champ[q]] = out.get(champ[q], 0) + x.get("physicalDamage", 0) + x.get("magicDamage", 0) + x.get("trueDamage", 0)
    return out


def _ult(lst, champ):
    """Damage per champion from spell slot 3 (the ultimate) in a kill event's damage list; minion damage and nameless entries are skipped.
    For victimDamageReceived the key is the source champion, for victimDamageDealt the champion that took the damage."""
    out = {}
    for x in lst or []:
        q = x.get("participantId")
        if q in champ and x.get("spellSlot") == 3 and x.get("spellName") and x.get("type") != "MINION":
            out[champ[q]] = out.get(champ[q], 0) + x.get("physicalDamage", 0) + x.get("magicDamage", 0) + x.get("trueDamage", 0)
    return out


def recorded_damage(krec, name):
    """Damage `name` dealt to champions in this fight's kill events. Two records can hold the same hit: the target's last seconds before it died
    (damage_in) and name's own last seconds if name died (damage_out); per target the larger one is taken, so a hit is not counted twice.
    Damage to champions that survived is only in the second record, so the total is a lower bound."""
    got, own = {}, {}
    for k in krec:
        if k["victim"] == name:
            for tgt, d in k["damage_out"].items():
                own[tgt] = own.get(tgt, 0) + d
        elif k["damage_in"].get(name):
            got[k["victim"]] = got.get(k["victim"], 0) + k["damage_in"][name]
    return sum(max(got.get(v, 0), own.get(v, 0)) for v in set(got) | set(own))


def window_damage(frames, pid, t0_ms, t1_ms):
    """(first minute, last minute, change of damageStats.totalDamageDoneToChampions between the snapshots around [t0, t1]); None when the
    snapshots carry no damage stats. The window is whole minutes, so it can include damage dealt outside the fight."""
    i0 = min(int(t0_ms // MIN_MS), len(frames) - 1)
    i1 = min(max(int(-(-t1_ms // MIN_MS)), i0 + 1), len(frames) - 1)
    get = lambda i: frames[i]["participantFrames"].get(str(pid), {}).get("damageStats", {}).get("totalDamageDoneToChampions")
    a, b = get(i0), get(i1)
    if i1 <= i0 or a is None or b is None:
        return None
    return i0, i1, b - a


def longest_chain(times, gap):
    """(kills in the longest run whose neighbours are at most `gap` seconds apart, seconds from its first to its last kill)."""
    best, span, run = 0, 0.0, []
    for t in sorted(times):
        run = run + [t] if run and t - run[-1] <= gap else [t]
        if len(run) > best:
            best, span = len(run), round(run[-1] - run[0], 1)
    return best, span


MAP = (14870, 14980)   # Summoner's Rift, map units (x, y); team 100 starts bottom-left, team 200 top-right
P3 = {"structure_window_s": 60, "forced_inhibitor_s": 45, "forced_tower_s": 40, "dead_look_s": 90, "objective_window_s": 90, "objective_max": 3, "edge_gold": 1000, "edge_cap": 2, "edge_clear": 3.0, "edge_slight": 1.5}   # PROPOSED: edge score = gold gap per champion / 1000 + level gap, each capped at +-2; on 2,178 real fights this gives clear 14%, slight 27%, even 59%


def zone_of(x, y, team_id):
    """Where on the map a point is, from the point of view of team_id: {'where': text, 'side': 'own'|'middle'|'enemy', 'kind': 'base'|'lane'|'river'|'jungle'}.
    Coarse regions by geometry (PROPOSED, checked on real deaths by role in test_fightfacts3 / the validation script), not exact lane polygons."""
    nx, ny = x / MAP[0], y / MAP[1]
    s = (nx + ny) / 2                       # 0 = blue base, 1 = red base
    depth = s if team_id == 100 else 1 - s  # 0 = own base, 1 = enemy base
    side = "own" if depth < 0.4 else "enemy" if depth > 0.6 else "middle"
    if (nx < 0.22 and ny < 0.22) or (nx > 0.78 and ny > 0.78):
        kind, lane = "base", None
    elif abs(nx - ny) < 0.10:
        kind, lane = "lane", "mid lane"
    elif nx < 0.17 or (ny > 0.83 and nx < 0.7):
        kind, lane = "lane", "top lane"
    elif ny < 0.17 or (nx > 0.83 and ny < 0.7):
        kind, lane = "lane", "bottom lane"
    elif abs(s - 0.5) < 0.07:
        kind, lane = "river", None
    else:
        kind, lane = "jungle", None
    half = {"own": "on your own side of the map", "enemy": "on the enemy's side of the map", "middle": "near the middle of the map"}[side]
    if kind == "base":
        where = "your own base area" if side == "own" else "the enemy base area"
    elif kind == "lane":
        where = f"the {lane}" if side == "middle" else f"the {lane}, {half}"
    elif kind == "river":
        where = "the river"
    else:
        where = {"own": "your own jungle", "enemy": "the enemy jungle", "middle": "the jungle near the river"}[side]
    return {"where": where, "side": side, "kind": kind}


def edge_of(us, them):
    """Level-and-gold edge of one side over the other for the champions that took part: us, them = lists of (level, gold).
    score > 0 favours 'us'. None when a side is empty. Clear >= 3.0, slight >= 1.5 (PROPOSED thresholds)."""
    if not us or not them:
        return None
    lv_us, lv_th = sum(x[0] for x in us) / len(us), sum(x[0] for x in them) / len(them)
    g_us, g_th = sum(x[1] for x in us) / len(us), sum(x[1] for x in them) / len(them)
    cap = P3["edge_cap"]
    clamp = lambda v: max(-cap, min(cap, v))
    score = clamp((g_us - g_th) / P3["edge_gold"]) + clamp(lv_us - lv_th)
    strength = "clear" if abs(score) >= P3["edge_clear"] else "slight" if abs(score) >= P3["edge_slight"] else "even"
    side = "even" if strength == "even" else "us" if score > 0 else "them"
    return {"n_us": len(us), "n_them": len(them), "level_us": round(lv_us, 1), "level_them": round(lv_th, 1),
            "gold_us": round(g_us), "gold_them": round(g_th), "score": round(score, 2), "side": side, "strength": strength}


_NAMES = {}


def default_spell_names():
    """{summoner spell id: name} from Data Dragon (cached in demo/ddragon), loaded once."""
    if "spell" not in _NAMES:
        import ddnames
        _NAMES["spell"] = ddnames.Names.load().spell
    return _NAMES["spell"]


def forced_reason(F):
    """Why this fight could not reasonably have been skipped, or None (PROPOSED rule, owner 2026-11-17): the fight was in the player's own base area,
    or the player's team lost an inhibitor within 45 s of the first kill, or lost at least 2 towers within 40 s while the fight was on the player's own side of the map (one tower falling is routine)."""
    z = F.get("fight_zone") or {}
    lost = F.get("structures_lost") or []
    if z.get("kind") == "base" and z.get("side") == "own":
        return "base"
    if any(x["kind"] == "inhibitor" and abs(x["dt_s"]) <= P3["forced_inhibitor_s"] for x in lost):
        return "inhibitor"
    if z.get("side") == "own" and sum(1 for x in lost if x["kind"] == "tower" and abs(x["dt_s"]) <= P3["forced_tower_s"]) >= 2:
        return "towers"   # one tower falling is routine; several around the fight on the player's side means a siege
    return None


def keep_fight(facts):
    """Selection rule (owner, 2026-11-12): drop fights the player took no part in and was far from, unless the player's direct lane
    opponent took part (then the note is about a missed fight). Everything else with kills stays."""
    F = facts["fight"]
    if not F.get("has_kills"):
        return False
    far = F["me_dist"] is not None and F["me_dist"] > facts["params"]["r_near"]
    return F["involved"] or not far or bool(F.get("lane_opp_took_part"))


def fight_facts2(match, timeline, pid, fight, items_db, spell_names=None):
    """{'params', 'match', 'fight', 'kills', 'participants', 'death'} for one window dict from fights.fight_windows (same pid).
    spell_names: {summoner spell id: name} (ddnames.Names.load().spell); without it the facts carry no spell data."""
    ps = match["info"]["participants"]
    team_of = {p["participantId"]: p["teamId"] for p in ps}
    champ = {p["participantId"]: p["championName"] for p in ps}
    role = {p["participantId"]: ROLES.get(p.get("teamPosition")) for p in ps}
    me_team = team_of[pid]
    frames = timeline["info"]["frames"]
    events = sorted((e for f in frames for e in f.get("events", [])), key=lambda e: e["timestamp"])
    ups = _level_ups(events)
    R = P2["r_near"]
    anchors = fight["anchors"]
    a_ms, b_ms = (anchors[0]["t_s"] - P2["lead_s"]) * 1000, (anchors[-1]["t_s"] + P2["tail_s"]) * 1000
    apos = [tuple(x["position"]) for x in anchors]

    def linked(e):
        p = (e["position"]["x"], e["position"]["y"])
        return any(v1._dist(p, q) <= P2["link"] for q in apos)

    kills = [e for e in events if e["type"] == "CHAMPION_KILL" and a_ms <= e["timestamp"] <= b_ms and e.get("position") and linked(e)]
    objectives = [{"name": v1._title(x["monster"]) if x.get("monster") else None, "mine": x["killer_team"] == str(me_team), "t_s": round(x["t_s"], 1)}
                  for x in anchors if x["type"] == "objective"]
    facts = {"params": P2, "match": {"id": match["metadata"]["matchId"], "champion": champ[pid], "role": role[pid],
                                      "patch": ".".join(match["info"]["gameVersion"].split(".")[:2])},
             "fight": {"fight_id": fight["fight_id"], "has_kills": bool(kills), "objectives": objectives}, "kills": [], "participants": [], "death": None}
    if not kills:
        return facts

    def side(q):
        return "us" if team_of[q] == me_team else "them"

    krec = []
    for e in kills:
        killer, victim, helpers = e.get("killerId"), e["victimId"], e.get("assistingParticipantIds", [])
        krec.append({"t_ms": e["timestamp"], "t_s": round(e["timestamp"] / 1000, 1), "pos": (e["position"]["x"], e["position"]["y"]),
                     "killer": champ.get(killer), "killer_pid": killer, "victim": champ[victim], "victim_pid": victim,
                     "assists": [champ[x] for x in helpers], "assist_pids": list(helpers), "victim_side": side(victim),
                     "me_killer": killer == pid, "me_victim": victim == pid, "me_assist": pid in helpers,
                     "damage_in": _damage(e.get("victimDamageReceived"), champ), "damage_out": _damage(e.get("victimDamageDealt"), champ),
                     "ult_in": _ult(e.get("victimDamageReceived"), champ), "ult_out": _ult(e.get("victimDamageDealt"), champ),
                     "dmg_pids": sorted({x["participantId"] for key in ("victimDamageReceived", "victimDamageDealt") for x in e.get(key) or [] if x.get("participantId") in champ})})
    out = facts["fight"]
    out["team_kills"] = sum(1 for k in krec if k["victim_side"] == "them")
    out["enemy_kills"] = len(krec) - out["team_kills"]
    out["outcome"] = "won" if out["team_kills"] > out["enemy_kills"] else "lost" if out["team_kills"] < out["enemy_kills"] else "even"
    out["my_kills"] = sum(1 for k in krec if k["me_killer"])
    out["my_assists"] = sum(1 for k in krec if k["me_assist"])
    out["my_deaths"] = sum(1 for k in krec if k["me_victim"])
    out["died"], out["involved"] = bool(out["my_deaths"]), bool(out["my_kills"] or out["my_assists"] or out["my_deaths"])
    out["first_kill_s"], out["last_kill_s"] = krec[0]["t_s"], krec[-1]["t_s"]
    out["first_kill_enemy"] = krec[0]["victim_side"] == "us"

    death_k = next((k for k in krec if k["me_victim"]), None)
    mine = [k for k in krec if k["me_killer"] or k["me_victim"] or k["me_assist"]]
    focus = death_k or (mine[0] if mine else krec[0])
    focus_ms = focus["t_ms"]
    out["focus_s"] = focus["t_s"]

    def at(q, t):
        return fights.position_at(timeline, q, t)

    def dead_at(t_ms):
        return {k["victim_pid"] for k in krec if 0 < t_ms - k["t_ms"] < P2["dead_s"] * 1000}   # strictly before: the victim of a kill at t_ms is alive just before it

    t_ref = krec[0]["t_ms"]
    centre = (sum(k["pos"][0] for k in krec) / len(krec), sum(k["pos"][1] for k in krec) / len(krec))
    allies = [q for q in team_of if team_of[q] == me_team and q != pid]
    foes = [q for q in team_of if team_of[q] != me_team]
    near_allies = [q for q in allies if q not in dead_at(t_ref) and v1._dist(at(q, t_ref), centre) <= R]
    near_foes = [q for q in foes if q not in dead_at(t_ref) and v1._dist(at(q, t_ref), centre) <= R]
    me_dist = v1._dist(at(pid, t_ref), centre)
    out["me_dist"] = round(me_dist) if me_dist != float("inf") else None
    first_k = krec[0]   # the killer, the victim and the assisters of the first kill were at that kill by definition, whatever the interpolated positions say
    at_first = {q for q in [first_k["killer_pid"], first_k["victim_pid"], *first_k["assist_pids"]] if q}
    near_us = {q for q in near_allies} | {q for q in at_first if team_of[q] == me_team and q != pid}
    near_them = {q for q in near_foes} | {q for q in at_first if team_of[q] != me_team}
    me_here = me_dist <= R or pid in at_first
    out["side_us"], out["side_them"] = len(near_us) + (1 if me_here else 0), len(near_them)
    took = {pid} if out["involved"] else set()   # who took part in the whole fight: a kill, an assist, or damage in a victim's last seconds
    for k in krec:
        took |= {x for x in [k["killer_pid"], k["victim_pid"], *k["assist_pids"], *k["dmg_pids"]] if x}
    out["took_part"] = {"us": [champ[q] for q in sorted(took) if team_of[q] == me_team], "them": [champ[q] for q in sorted(took) if team_of[q] != me_team]}
    out["took_part_roles"] = {champ[q]: role[q] for q in took}
    order = {"top": 0, "jungle": 1, "middle": 2, "bottom": 3, "support": 4}
    everyone = sorted((q for q in team_of if role[q]), key=lambda q: order[role[q]])
    out["all_roles"] = {"us": [(champ[q], role[q]) for q in everyone if team_of[q] == me_team], "them": [(champ[q], role[q]) for q in everyone if team_of[q] != me_team]}
    out["outnumbered_win"] = out["outcome"] == "won" and out["side_us"] < out["side_them"]
    out["no_death_win"] = out["outcome"] == "won" and out["involved"] and not out["died"]

    out["my_chain"], out["my_chain_span_s"] = longest_chain([k["t_ms"] / 1000 for k in krec if k["me_killer"]], P2["chain_gap_s"])

    def wipe(which):
        everyone = {q for q in team_of if side(q) == which}
        first = {}
        for k in krec:
            if k["victim_side"] == which:
                first.setdefault(k["victim_pid"], k["t_ms"])
        if set(first) == everyone:
            return True, round((max(first.values()) - min(first.values())) / 1000)
        return False, None
    out["enemy_wiped"], out["wipe_span_s"] = wipe("them")
    out["us_wiped"], out["us_wipe_span_s"] = wipe("us")

    def allies_near_death(dk):
        """Teammates alive and within R of the player's death: by interpolated position, or by the exact spot of a kill they died in
        (after the player) or made within P2["exact_s"] seconds of it. Uses every kill of the match, not only this fight's."""
        t, p, w = dk["t_ms"], dk["pos"], P2["exact_s"] * 1000
        dead = dead_at(t)
        near = {q for q in allies if q not in dead and v1._dist(at(q, t), p) <= R}
        for e in events:
            if e["type"] != "CHAMPION_KILL" or not e.get("position") or abs(e["timestamp"] - t) > w:
                continue
            if v1._dist((e["position"]["x"], e["position"]["y"]), p) > R:
                continue
            if e["victimId"] in allies and e["victimId"] not in dead and e["timestamp"] > t:
                near.add(e["victimId"])
            if e.get("killerId") in allies and e["killerId"] not in dead:
                near.add(e["killerId"])
        return near

    if death_k:
        before = [k for k in krec if k["t_ms"] < death_k["t_ms"]]
        prev = before[-1] if before else None
        near_d = allies_near_death(death_k)
        facts["death"] = {"t_s": death_k["t_s"], "killer": death_k["killer"],
                          "allies_near": len(near_d), "allies_near_champions": sorted(champ[q] for q in near_d),
                          "prev_gap_s": round((death_k["t_ms"] - prev["t_ms"]) / 1000) if prev else None,
                          "prev_victim": prev["victim"] if prev else None, "prev_victim_side": prev["victim_side"] if prev else None,
                          "pos": death_k["pos"], "zone": zone_of(death_k["pos"][0], death_k["pos"][1], me_team)}

    involved = {pid} | set(near_allies) | set(near_foes)
    for k in krec:
        involved |= {k["victim_pid"], *k["assist_pids"]}
        if k["killer_pid"]:
            involved.add(k["killer_pid"])
    parts = []
    for q in sorted(involved, key=lambda q: (side(q) != "us", q != pid, q)):
        names, completed, item_gold = [], 0, 0
        for iid in items_owned(events, q, focus_ms):
            it = items_db.get(iid)
            if it is None:
                continue
            kd = itemlib.kind(items_db, iid)
            if kd in ("completed", "boots"):
                names.append(it["name"])
                completed += kd == "completed"
            if kd != "control" and "Consumable" not in it["tags"] and "Trinket" not in it["tags"]:
                item_gold += it["total"]
        parts.append({"pid": q, "champion": champ[q], "role": role[q], "side": side(q), "is_me": q == pid, "level": level_at(ups, frames, q, focus_ms),
                      "gold": gold_at(frames, q, focus_ms), "items": names, "completed": completed, "item_gold": item_gold})
    out["levels_exact"] = bool(ups)
    if death_k and death_k["killer_pid"]:
        out["opponent_pid"] = death_k["killer_pid"]
    else:
        first_mine = next((k for k in krec if k["me_killer"]), None)
        foes_here = sorted((p for p in parts if p["side"] == "them"), key=lambda p: -p["level"])
        out["opponent_pid"] = first_mine["victim_pid"] if first_mine else (foes_here[0]["pid"] if foes_here else None)

    out["edge"] = edge_of([(level_at(ups, frames, q, t_ref), gold_at(frames, q, t_ref)) for q in sorted(took) if team_of[q] == me_team],
                          [(level_at(ups, frames, q, t_ref), gold_at(frames, q, t_ref)) for q in sorted(took) if team_of[q] != me_team])
    lane_opp = [q for q in team_of if team_of[q] != me_team and role[q] and role[q] == role[pid]]
    out["lane_opp"] = champ[lane_opp[0]] if len(lane_opp) == 1 else None
    out["lane_opp_took_part"] = bool(len(lane_opp) == 1 and lane_opp[0] in took)
    t0, t1 = krec[0]["t_ms"], krec[-1]["t_ms"]
    out["damage"] = [{"champion": champ[q], "is_me": q == pid, "took_part": q in took, "recorded": recorded_damage(krec, champ[q]),
                      "window": window_damage(frames, q, t0, t1)} for q in [pid] + (lane_opp if len(lane_opp) == 1 else [])]
    if spell_names:
        by_pid = {p["participantId"]: p for p in ps}

        def spells_of(q):
            p = by_pid[q]
            pair = [(p.get("summoner1Id"), p.get("summoner1Casts")), (p.get("summoner2Id"), p.get("summoner2Casts"))]
            return [(spell_names[i], c) for i, c in pair if i in spell_names and isinstance(c, int)]
        for part in parts:
            part["spells"] = spells_of(part["pid"])   # [(name, casts in the WHOLE match)]; when each cast happened is not in the data

    w0 = t_ref - P2["ward_window_s"] * 1000
    wards = [e for e in events if e["type"] == "WARD_PLACED" and e.get("wardType") in v1.REAL_WARDS and w0 <= e["timestamp"] <= t_ref and e.get("creatorId")]
    out["wards_team_before"] = sum(1 for e in wards if team_of[e["creatorId"]] == me_team)
    out["wards_enemy_before"] = len(wards) - out["wards_team_before"]
    # owner, 2026-11-16 (item 11): who was NOT in the fight and whether each was dead or alive, and objectives close in time to the fight
    last_death = {}
    for e in events:
        if e["type"] == "CHAMPION_KILL" and e["timestamp"] < t_ref:
            last_death[e["victimId"]] = e["timestamp"]
    out["not_in_fight"] = []
    for q in sorted(team_of, key=lambda q: (team_of[q] != me_team, q)):
        if q in took or q == pid:
            continue
        gap_s = round((t_ref - last_death[q]) / 1000) if q in last_death and t_ref - last_death[q] <= P3["dead_look_s"] * 1000 else None
        d = v1._dist(at(q, t_ref), centre)
        out["not_in_fight"].append({"champion": champ[q], "role": role[q], "side": side(q), "killed_s_before": gap_s,
                                    "dist": None if d == float("inf") else int(round(d, -2))})
    obj = []
    for e in events:
        if abs(e["timestamp"] - t_ref) > P3["objective_window_s"] * 1000:
            continue
        if e["type"] == "ELITE_MONSTER_KILL":
            name, mine = v1._title(e.get("monsterSubType") or e.get("monsterType") or ""), e.get("killerTeamId") == me_team
        elif e["type"] == "BUILDING_KILL" and e.get("buildingType") in ("TOWER_BUILDING", "INHIBITOR_BUILDING"):
            name = "inhibitor" if e["buildingType"] == "INHIBITOR_BUILDING" else "tower"
            mine = e.get("teamId") is not None and e.get("teamId") != me_team   # teamId is the team that LOST the building
        else:
            continue
        obj.append({"name": name, "mine": bool(mine), "dt_s": round((e["timestamp"] - t_ref) / 1000), "t_s": round(e["timestamp"] / 1000, 1)})
    out["objectives_window"] = sorted(obj, key=lambda o: abs(o["dt_s"]))[:P3["objective_max"]]
    # owner, 2026-11-17: fights that could not have been skipped (a defence): where the fight was, and which structures of the player's team fell around it
    out["fight_zone"] = zone_of(centre[0], centre[1], me_team)
    out["structures_lost"] = [{"kind": "inhibitor" if e["buildingType"] == "INHIBITOR_BUILDING" else "tower", "dt_s": round((e["timestamp"] - t_ref) / 1000)}
                              for e in events if e["type"] == "BUILDING_KILL" and e.get("buildingType") in ("TOWER_BUILDING", "INHIBITOR_BUILDING")
                              and e.get("teamId") == me_team and abs(e["timestamp"] - t_ref) <= P3["structure_window_s"] * 1000]
    facts["kills"], facts["participants"] = krec, parts
    return facts
