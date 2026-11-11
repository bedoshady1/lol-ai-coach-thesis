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
Nothing here contains a player identifier: champion names and numbers only.
"""
import fightfacts as v1
import fights          # fightfacts already put vision/ on sys.path
import items as itemlib

MIN_MS = 60000
P2 = {"lead_s": 45, "tail_s": 15, "chain_gap_s": 10, "dead_s": 30, "r_near": v1.PARAMS["r_near"], "link": v1.PARAMS["fight_link"],
      "ward_window_s": v1.PARAMS["ward_window_s"]}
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


def longest_chain(times, gap):
    """(kills in the longest run whose neighbours are at most `gap` seconds apart, seconds from its first to its last kill)."""
    best, span, run = 0, 0.0, []
    for t in sorted(times):
        run = run + [t] if run and t - run[-1] <= gap else [t]
        if len(run) > best:
            best, span = len(run), round(run[-1] - run[0], 1)
    return best, span


def fight_facts2(match, timeline, pid, fight, items_db):
    """{'params', 'match', 'fight', 'kills', 'participants', 'death'} for one window dict from fights.fight_windows (same pid)."""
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

    if death_k:
        before = [k for k in krec if k["t_ms"] < death_k["t_ms"]]
        prev = before[-1] if before else None
        facts["death"] = {"t_s": death_k["t_s"], "killer": death_k["killer"],
                          "allies_near": sum(1 for q in allies if q not in dead_at(death_k["t_ms"]) and v1._dist(at(q, death_k["t_ms"]), death_k["pos"]) <= R),
                          "prev_gap_s": round((death_k["t_ms"] - prev["t_ms"]) / 1000) if prev else None,
                          "prev_victim": prev["victim"] if prev else None, "prev_victim_side": prev["victim_side"] if prev else None}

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

    w0 = t_ref - P2["ward_window_s"] * 1000
    wards = [e for e in events if e["type"] == "WARD_PLACED" and e.get("wardType") in v1.REAL_WARDS and w0 <= e["timestamp"] <= t_ref and e.get("creatorId")]
    out["wards_team_before"] = sum(1 for e in wards if team_of[e["creatorId"]] == me_team)
    out["wards_enemy_before"] = len(wards) - out["wards_team_before"]
    facts["kills"], facts["participants"] = krec, parts
    return facts
