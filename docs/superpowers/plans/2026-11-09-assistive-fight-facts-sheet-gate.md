# Assistive fight notes, Plan A: facts v2, fact sheet, gate v2 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the richer per-fight fact sheet (spec `docs/superpowers/specs/2026-11-09-assistive-fight-notes-design.md`, sections 3 to 6) and the v2 note schema and gate, so that notes can then be written (Plan B) and the model retrained (Plan C).

**Architecture:** Three new modules next to the v1 ones, which stay untouched so the v1 results (`research/train/comparison_v1.json`) remain reproducible: `demo/fightfacts2.py` (facts from Match-V5 + timeline: wider window, kill sequence, exact levels, items, damage lists, flags), `demo/fightsheet.py` (facts to labelled, numbered fact texts plus hints), `demo/fightnote2.py` (note schema, system prompt, gate v2). The clip windows in `vision/fights.py` are NOT changed (clips are already recorded); the facts use a wider window around the same anchors.

**Tech Stack:** Python 3 (system `python`), the repo's own `testkit.run(globals())` test style (`python demo/test_xxx.py`), no network and no model in any test.

**Extraction convention:** every file below is in a fenced block preceded by a `<!-- file: PATH -->` line; the executor may write them with a small script instead of retyping. Commit after each task. Do not push.

**Spec clarifications decided while planning:** (1) factor numbers and names must come from the facts the factor cites (a factor may cite up to three ids and combine them); headline, read, check and encouragement may use any number or name that is in the sheet. This is the spec's "not only one cited finding" rule with the swapped-number protection kept. (2) An ally who was killed less than 30 s before a moment (`dead_s`, PROPOSED) is not counted as "near" at that moment, because the timeline keeps no position for dead players.

---

### Task 0: Baseline

**Files:** none

- [ ] **Step 1: Confirm the v1 tests pass before touching anything**

Run: `python demo/test_fightfacts.py && python demo/test_fightrules.py && python demo/test_fightnote.py`
Expected: each prints its passing summary and exits 0 (v1: 17, 14 and 23 tests).

---

### Task 1: Test world additions (levels, items, damage lists)

**Files:**
- Modify: `demo/fixture_fight.py` (full replacement below; every old function keeps its signature, new arguments are optional)

- [ ] **Step 1: Replace the fixture**

<!-- file: demo/fixture_fight.py -->
```python
"""Synthetic match + timeline for the fight tests: 10 players, one fight at about minute 10, no files, no network.

Players 1-5 are the player's team (the player is 1, Lux); 6-10 are the enemy team. Positions are constant over the whole game, so
interpolation is trivial and every expectation in the tests can be checked by hand.
Default layout: the fight is at (8000, 8000). The player (1) and ally 2 are there, allies 3-5 are far away; enemies 6-8 are there,
9-10 are far away. So 2 champions of the player's side are near against 3 enemies.
"""
CHAMPS = ["Lux", "Kayn", "Ezreal", "Morgana", "Gangplank", "Vex", "Caitlyn", "Rammus", "Malzahar", "Tryndamere"]
FAR_US, FAR_THEM, FIGHT = (1000, 1000), (14000, 14000), (8000, 8000)
DEFAULT_POS = {1: FIGHT, 2: (8200, 8000), 3: FAR_US, 4: FAR_US, 5: FAR_US, 6: (8100, 8100), 7: (8100, 7900), 8: (7900, 8100), 9: FAR_THEM, 10: FAR_THEM}

# a tiny item database in the shape of items.load_items(): {id: {name, total, into, tags, grievous}}
ITEMS = {
    1001: {"name": "Boots", "total": 300, "into": [3006], "tags": ["Boots"], "grievous": False},
    3006: {"name": "Berserker's Greaves", "total": 1100, "into": [], "tags": ["Boots"], "grievous": False},
    3031: {"name": "Infinity Edge", "total": 3400, "into": [], "tags": [], "grievous": False},
    2003: {"name": "Health Potion", "total": 50, "into": [], "tags": ["Consumable"], "grievous": False},
}


def make_world(positions=None, levels=None, total_gold=None, current_gold=None, events=(), minutes=30, duration=1800):
    pos = {**DEFAULT_POS, **(positions or {})}
    lvl = {q: 9 for q in range(1, 11)}
    lvl.update(levels or {})
    gold = {q: 5000 for q in range(1, 11)}
    gold.update(total_gold or {})
    cur = {q: 100 for q in range(1, 11)}
    cur.update(current_gold or {})
    ps = [{"participantId": i + 1, "championName": c, "teamId": 100 if i < 5 else 200, "puuid": f"p{i + 1}"} for i, c in enumerate(CHAMPS)]
    match = {"metadata": {"matchId": "TEST_1"}, "info": {"gameDuration": duration, "gameVersion": "16.21.1", "participants": ps}}
    frames = []
    for k in range(minutes + 1):
        pf = {str(q): {"position": {"x": pos[q][0], "y": pos[q][1]}, "level": lvl[q], "totalGold": gold[q], "currentGold": cur[q]} for q in range(1, 11)}
        frames.append({"timestamp": k * 60000, "participantFrames": pf, "events": []})
    for e in events:
        frames[min(int(e["timestamp"] // 60000), minutes)]["events"].append(e)
    return match, {"info": {"frames": frames}}


def kill(t_s, killer, victim, assists=(), pos=FIGHT, received=None, dealt=None):
    """received: [(participantId, damage)] the victim took; dealt: [(participantId, damage)] the victim dealt (physical damage only)."""
    e = {"type": "CHAMPION_KILL", "timestamp": int(t_s * 1000), "killerId": killer, "victimId": victim,
         "assistingParticipantIds": list(assists), "position": {"x": pos[0], "y": pos[1]}}
    if received is not None:
        e["victimDamageReceived"] = [{"participantId": q, "physicalDamage": d, "magicDamage": 0, "trueDamage": 0} for q, d in received]
    if dealt is not None:
        e["victimDamageDealt"] = [{"participantId": q, "physicalDamage": d, "magicDamage": 0, "trueDamage": 0} for q, d in dealt]
    return e


def ward(t_s, creator, ward_type="SIGHT_WARD"):
    return {"type": "WARD_PLACED", "timestamp": int(t_s * 1000), "creatorId": creator, "wardType": ward_type}


def elite(t_s, killer, team, pos=FIGHT, kind="DRAGON", sub="FIRE_DRAGON"):
    return {"type": "ELITE_MONSTER_KILL", "timestamp": int(t_s * 1000), "killerId": killer, "killerTeamId": team,
            "assistingParticipantIds": [], "monsterType": kind, "monsterSubType": sub, "position": {"x": pos[0], "y": pos[1]}}


def levelup(t_s, pid, level):
    return {"type": "LEVEL_UP", "timestamp": int(t_s * 1000), "participantId": pid, "level": level}


def item(t_s, pid, item_id, kind="ITEM_PURCHASED"):
    """kind: ITEM_PURCHASED, ITEM_SOLD, ITEM_DESTROYED or ITEM_UNDO (an undo carries the undone item as beforeId, like the real timeline)."""
    e = {"type": kind, "timestamp": int(t_s * 1000), "participantId": pid}
    if kind == "ITEM_UNDO":
        e["beforeId"], e["afterId"] = item_id, 0
    else:
        e["itemId"] = item_id
    return e


# the standard lost fight: the enemy kills the player first (t=600), then an ally (t=602); the team gets one kill back (t=604)
LOST_FIGHT = [kill(600, 6, 1, assists=[7]), kill(602, 7, 2), kill(604, 3, 6)]
```

- [ ] **Step 2: Run the v1 tests again (the fixture is shared)**

Run: `python demo/test_fightfacts.py && python demo/test_fightrules.py && python demo/test_fightnote.py`
Expected: same passing summaries as Task 0.

- [ ] **Step 3: Commit**

```bash
git add demo/fixture_fight.py
git commit -m "fight v2: test world gets level-ups, items and damage lists"
```

---

### Task 2: Fight facts v2

**Files:**
- Create: `demo/test_fightfacts2.py`
- Create: `demo/fightfacts2.py`

- [ ] **Step 1: Write the failing tests**

<!-- file: demo/test_fightfacts2.py -->
```python
"""Tests for demo/fightfacts2.py on the synthetic world (no dataset, no model)."""
import pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import fights, fightfacts2 as ff, fixture_fight as fx, testkit


def facts_for(**world):
    match, tl = fx.make_world(**world)
    wins = fights.fight_windows(match, tl, 1)
    assert wins, "the scenario must produce a fight window for player 1"
    return ff.fight_facts2(match, tl, 1, wins[0], fx.ITEMS)


def test_lookback_keeps_a_kill_from_before_the_clip_window():
    f = facts_for(events=[fx.kill(570, 6, 2)] + fx.LOST_FIGHT)
    assert [k["t_s"] for k in f["kills"]] == [570.0, 600.0, 602.0, 604.0]
    assert f["fight"]["first_kill_s"] == 570.0 and f["fight"]["last_kill_s"] == 604.0


def test_death_after_a_teammate_kill_and_the_dead_teammate_is_not_near():
    f = facts_for(events=[fx.kill(580, 6, 2)] + fx.LOST_FIGHT)
    d = f["death"]
    assert (d["t_s"], d["killer"], d["prev_gap_s"], d["prev_victim"], d["prev_victim_side"]) == (600.0, "Vex", 20, "Kayn", "us")
    assert d["allies_near"] == 0


def test_a_teammate_killed_long_before_counts_again():
    f = facts_for(events=[fx.kill(560, 6, 2)] + fx.LOST_FIGHT)
    assert f["death"]["prev_gap_s"] == 40 and f["death"]["allies_near"] == 1


def test_death_without_a_killer_champion():
    f = facts_for(events=[fx.kill(600, None, 1)])
    assert f["death"]["killer"] is None and f["fight"]["my_deaths"] == 1


def test_multikill_wipe_and_flags_in_a_won_fight():
    f = facts_for(events=[fx.kill(600, 1, 6), fx.kill(601, 1, 7), fx.kill(602, 1, 8), fx.kill(603, 2, 9), fx.kill(604, 3, 10)])["fight"]
    assert (f["outcome"], f["team_kills"], f["enemy_kills"], f["my_kills"]) == ("won", 5, 0, 3)
    assert (f["my_chain"], f["my_chain_span_s"]) == (3, 2.0)
    assert f["enemy_wiped"] is True and f["wipe_span_s"] == 4 and f["us_wiped"] is False
    assert f["no_death_win"] is True and (f["side_us"], f["side_them"]) == (2, 3) and f["outnumbered_win"] is True


def test_a_chain_breaks_after_ten_seconds():
    f = facts_for(events=[fx.kill(600, 1, 6), fx.kill(601, 1, 7), fx.kill(615, 1, 8)])["fight"]
    assert f["my_chain"] == 2 and f["my_kills"] == 3


def test_levels_from_level_up_events():
    f = facts_for(events=[fx.levelup(400, 1, 9), fx.levelup(500, 6, 11)] + fx.LOST_FIGHT)
    lv = {p["champion"]: p["level"] for p in f["participants"]}
    assert lv["Lux"] == 9 and lv["Vex"] == 11 and f["fight"]["levels_exact"] is True


def test_levels_fall_back_to_the_minute_snapshot_without_level_up_events():
    f = facts_for(events=fx.LOST_FIGHT, levels={6: 10})
    assert {p["champion"]: p["level"] for p in f["participants"]}["Vex"] == 10 and f["fight"]["levels_exact"] is False


def test_items_owned_at_the_moment():
    ev = [fx.item(300, 1, 1001), fx.item(310, 1, 3006), fx.item(311, 1, 1001, "ITEM_DESTROYED"),
          fx.item(320, 6, 3031), fx.item(321, 6, 2003), fx.item(330, 7, 3031), fx.item(331, 7, 3031, "ITEM_UNDO")]
    p = {x["champion"]: x for x in facts_for(events=ev + fx.LOST_FIGHT)["participants"]}
    assert (p["Lux"]["items"], p["Lux"]["completed"], p["Lux"]["item_gold"]) == (["Berserker's Greaves"], 0, 1100)
    assert (p["Vex"]["items"], p["Vex"]["completed"], p["Vex"]["item_gold"]) == (["Infinity Edge"], 1, 3400)
    assert p["Caitlyn"]["items"] == [] and p["Caitlyn"]["item_gold"] == 0


def test_gold_is_interpolated_between_minute_snapshots():
    frames = [{"timestamp": 0, "participantFrames": {"1": {"totalGold": 1000}}}, {"timestamp": 60000, "participantFrames": {"1": {"totalGold": 2000}}}]
    assert ff.gold_at(frames, 1, 30000) == 1500 and ff.gold_at(frames, 1, 60000) == 2000 and ff.gold_at(frames, 1, 90000) == 2000


def test_damage_lists_of_a_kill():
    f = facts_for(events=[fx.kill(600, 6, 1, received=[(6, 220), (6, 77)], dealt=[(6, 74)])])
    k = f["kills"][0]
    assert k["damage_in"] == {"Vex": 297} and k["damage_out"] == {"Vex": 74} and k["me_victim"] is True


def test_window_without_kills_keeps_the_objective():
    f = facts_for(events=[fx.elite(600, 1, 100)])
    assert f["fight"]["has_kills"] is False and f["fight"]["objectives"][0]["name"] == "Fire Dragon" and f["kills"] == []


def test_only_real_wards_are_counted():
    ev = fx.LOST_FIGHT + [fx.ward(500, 3, "CONTROL_WARD"), fx.ward(530, 7, "UNDEFINED"), fx.ward(520, 6, "BLUE_TRINKET")]
    f = facts_for(events=ev)["fight"]
    assert (f["wards_team_before"], f["wards_enemy_before"]) == (1, 1)


testkit.run(globals())
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `python demo/test_fightfacts2.py`
Expected: FAIL with `ModuleNotFoundError: No module named 'fightfacts2'`.

- [ ] **Step 3: Write the implementation**

<!-- file: demo/fightfacts2.py -->
```python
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
                     "damage_in": _damage(e.get("victimDamageReceived"), champ), "damage_out": _damage(e.get("victimDamageDealt"), champ)})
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
    out["side_us"], out["side_them"] = len(near_allies) + (1 if me_dist <= R else 0), len(near_foes)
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
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `python demo/test_fightfacts2.py`
Expected: all tests pass (14).

- [ ] **Step 5: Commit**

```bash
git add demo/fightfacts2.py demo/test_fightfacts2.py
git commit -m "fight v2: facts with kill sequence, exact levels, items, damage lists and flags"
```

---

### Task 3: Fact sheet

**Files:**
- Create: `demo/test_fightsheet.py`
- Create: `demo/fightsheet.py`

- [ ] **Step 1: Write the failing tests**

<!-- file: demo/test_fightsheet.py -->
```python
"""Tests for demo/fightsheet.py (no model, no dataset)."""
import pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import coach, fights, fightfacts2, fightsheet, fixture_fight as fx, testkit

VOCAB = coach.Vocab({}, {c: c for c in fx.CHAMPS})


def sheet_for(**world):
    match, tl = fx.make_world(**world)
    win = fights.fight_windows(match, tl, 1)[0]
    return fightsheet.build_sheet(fightfacts2.fight_facts2(match, tl, 1, win, fx.ITEMS), VOCAB)


LOST = [fx.levelup(500, 1, 3), fx.levelup(500, 6, 4), fx.item(300, 6, 3031), fx.kill(580, 6, 2),
        fx.kill(600, 6, 1, assists=[7], received=[(6, 220), (6, 77)], dealt=[(6, 74)])]
LOST_GOLD = {1: 1245, 2: 1245, 6: 1418, 7: 1418, 8: 1418}
WON = [fx.kill(600, 1, 6), fx.kill(601, 1, 7), fx.kill(602, 1, 8), fx.kill(603, 2, 9), fx.kill(604, 3, 10)]


def by_theme(sheet):
    return {i["theme"]: i for i in sheet["items"]}


def test_lost_fight_facts():
    s = sheet_for(events=LOST, total_gold=LOST_GOLD)
    T = by_theme(s)
    assert s["outcome"] == "lost"
    assert T["levels"]["kind"] == "cause" and "Lux was level 3 and Vex was level 4" in T["levels"]["text"]
    assert T["gold"]["kind"] == "ctx" and "about 1,245" in T["gold"]["text"] and "about 1,418" in T["gold"]["text"]
    assert T["items"]["kind"] == "cause"
    assert T["damage"]["kind"] == "cause" and "Vex dealt 297 damage to you and you dealt 74 to Vex" in T["damage"]["text"]
    assert T["death_gap"]["kind"] == "cause" and "20 seconds after Kayn (your teammate) was killed" in T["death_gap"]["text"]
    assert T["died_alone"]["kind"] == "cause" and "no teammate" in T["died_alone"]["text"]
    assert "second 0" not in " ".join(i["text"] for i in s["items"])
    assert "minute 10.0: Vex killed Lux (you)" in T["sequence"]["text"] and "minute 9.7: Vex killed Kayn (your teammate)" in T["sequence"]["text"]


def test_ids_follow_the_theme_order_and_hints_are_not_context():
    s = sheet_for(events=LOST, total_gold=LOST_GOLD)
    assert [i["id"] for i in s["items"]] == [f"F{n}" for n in range(1, len(s["items"]) + 1)]
    order = [fightsheet.THEMES.index(i["theme"]) for i in s["items"]]
    assert order == sorted(order)
    kinds = {i["id"]: i["kind"] for i in s["items"]}
    assert 1 <= len(s["hints"]) <= 3 and all(kinds[h] != "ctx" for h in s["hints"])


def test_every_fact_lists_its_own_numbers_and_names():
    s = sheet_for(events=LOST, total_gold=LOST_GOLD)
    T = by_theme(s)
    assert {3.0, 4.0} <= set(T["levels"]["numbers"]) and set(T["levels"]["names"]) == {"Lux", "Vex"}
    assert {297.0, 74.0} <= set(T["damage"]["numbers"])


def test_won_fight_has_credit_facts():
    s = sheet_for(events=WON)
    T = by_theme(s)
    assert s["outcome"] == "won"
    assert T["multikill"]["kind"] == "help" and T["multikill"]["text"] == "You killed 3 champions within 2.0 seconds of each other (a triple kill)."
    assert T["wipe"]["kind"] == "help" and T["wipe"]["text"] == "All 5 enemy champions died in this fight, within 4 seconds of each other."
    assert T["no_death_win"]["text"] == "You took part in this fight and did not die."
    assert "outnumbered_win" in T and T["first_kill"]["kind"] == "help"
    assert "damage" not in T and "death_gap" not in T


def test_levels_say_when_they_are_only_snapshots():
    T = by_theme(sheet_for(events=WON))
    assert "as of the last minute snapshot" in T["levels"]["text"]


def test_sheet_text_has_facts_and_hints():
    txt = fightsheet.sheet_text(sheet_for(events=LOST, total_gold=LOST_GOLD))
    assert txt.startswith("FIGHT: ") and "\nFACTS:\n" in txt and "F1 [context]" in txt and "\nHINTS " in txt


def test_window_without_kills_gives_no_sheet():
    match, tl = fx.make_world(events=[fx.elite(600, 1, 100)])
    win = fights.fight_windows(match, tl, 1)[0]
    assert fightsheet.build_sheet(fightfacts2.fight_facts2(match, tl, 1, win, fx.ITEMS), VOCAB) is None


testkit.run(globals())
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `python demo/test_fightsheet.py`
Expected: FAIL with `ModuleNotFoundError: No module named 'fightsheet'`.

- [ ] **Step 3: Write the implementation**

<!-- file: demo/fightsheet.py -->
```python
"""Fight sheet: turns the facts of one fight (fightfacts2.py) into numbered, labelled fact texts plus hints for the model.

The rules here are flags and thresholds, not instructions: every fact stays available to the model (spec principle A1). A fact text is
built with f-strings, so its numbers are exactly the digits in the text; build_sheet records them (and the champion names) per fact for the gate.
Kinds: "cause" (may have worked against the player's side), "help" (may have helped it), "ctx" (context). Thresholds are PROPOSED, not findings.
"""
import re

THEMES = ["result", "sequence", "death_gap", "died_alone", "levels", "side_levels", "gold", "side_gold", "items", "damage", "kill_damage",
          "multikill", "wipe", "numbers_near", "outnumbered_win", "no_death_win", "first_kill", "absent", "vision", "objective"]
OUTCOME_WORDS = {"won": "your side got more kills", "lost": "the enemy got more kills", "even": "the kill count was even"}
LABELS = {"ctx": "context", "cause": "may have worked against your side", "help": "may have helped your side"}
T = {"matchup_gold": 300, "side_gold_avg": 500, "item_gold": 500, "trade_ratio": 2.0, "ward_gap": 3, "max_sequence": 10}   # PROPOSED
MULTI = {2: "a double kill", 3: "a triple kill", 4: "a quadra kill", 5: "a penta kill"}
NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")


def _m(t_s):
    return f"{t_s / 60:.1f}"


def _nums(text):
    return [float(x.replace(",", "")) for x in NUM.findall(text)]


def _kind(delta, threshold):
    """delta > 0 means the enemy is ahead of the player's side."""
    return "cause" if delta >= threshold else "help" if delta <= -threshold else "ctx"


def build_sheet(facts, vocab):
    """{'context', 'outcome', 'ctx_numbers', 'ctx_names', 'items': [{id, kind, theme, score, text, numbers, names}], 'hints': [ids]};
    None when the window has no kills (nothing to explain)."""
    F = facts["fight"]
    if not F["has_kills"]:
        return None
    me, K, parts, D, R = facts["match"]["champion"], facts["kills"], facts["participants"], facts["death"], facts["params"]["r_near"]
    me_p = next(p for p in parts if p["is_me"])
    opp = next((p for p in parts if p["pid"] == F["opponent_pid"]), None)
    note = "exact, from level-up events" if F["levels_exact"] else "as of the last minute snapshot"
    out = []

    def add(theme, kind, score, text):
        out.append({"theme": theme, "kind": kind, "score": score, "text": text})

    add("result", "ctx", 1, f"Kills in this fight: {F['team_kills']} for your side and {F['enemy_kills']} for the enemy. "
        f"Your kills, assists and deaths in it: {F['my_kills']}, {F['my_assists']} and {F['my_deaths']}.")
    seq = []
    for k in K[:T["max_sequence"]]:
        killer = "you" if k["me_killer"] else (k["killer"] or "a non-champion source")
        victim = k["victim"] + (" (you)" if k["me_victim"] else " (your teammate)" if k["victim_side"] == "us" else "")
        seq.append(f"minute {_m(k['t_s'])}: {killer} killed {victim}")
    add("sequence", "ctx", 2, "Kills in order: " + "; ".join(seq) + ("; and more" if len(K) > T["max_sequence"] else "") + ".")
    if D and D["prev_gap_s"] is not None and D["prev_gap_s"] <= 60 and D["prev_victim_side"] == "us":
        add("death_gap", "cause", 6, f"Your death at minute {_m(D['t_s'])} came {D['prev_gap_s']} second{'' if D['prev_gap_s'] == 1 else 's'} after {D['prev_victim']} (your teammate) was killed.")
    if D and D["allies_near"] == 0:
        add("died_alone", "cause", 8, f"When you died at minute {_m(D['t_s'])}, no teammate was within {R:,} map units of you (your death position is exact; "
            "your teammates' positions are interpolated between minute snapshots, and a teammate killed in the last half minute is not counted).")
    if opp:
        gap = opp["level"] - me_p["level"]
        add("levels", "cause" if gap >= 1 else "help" if gap <= -1 else "ctx", 5 + 2 * abs(gap),
            f"At minute {_m(F['focus_s'])}, {me} was level {me_p['level']} and {opp['champion']} was level {opp['level']} ({note}).")
    lv = lambda side: ", ".join(f"{p['champion']} {p['level']}" for p in parts if p["side"] == side) or "none"
    add("side_levels", "ctx", 2, f"Levels of the champions in this fight, your side: {lv('us')}; the enemy side: {lv('them')} ({note}).")
    if opp:
        d = opp["gold"] - me_p["gold"]
        add("gold", _kind(d, T["matchup_gold"]), 3 + abs(d) / 1000,
            f"Estimated total gold at minute {_m(F['focus_s'])} (interpolated between minute snapshots): you about {me_p['gold']:,}, {opp['champion']} about {opp['gold']:,}.")
    us, them = [p for p in parts if p["side"] == "us"], [p for p in parts if p["side"] == "them"]
    if len(us) >= 2 and len(them) >= 2:
        au, at = round(sum(p["gold"] for p in us) / len(us)), round(sum(p["gold"] for p in them) / len(them))
        add("side_gold", _kind(at - au, T["side_gold_avg"]), 3 + abs(at - au) / 1000,
            f"Estimated gold of the champions in this fight (interpolated): your side's {len(us)} champions averaged about {au:,}, the enemy side's {len(them)} about {at:,}.")
    if opp:
        names = lambda p: ", ".join(p["items"]) or "none"
        dc, dg = opp["completed"] - me_p["completed"], opp["item_gold"] - me_p["item_gold"]
        kind = "cause" if dc >= 1 or dg >= T["item_gold"] else "help" if dc <= -1 or dg <= -T["item_gold"] else "ctx"
        add("items", kind, 4 + abs(dc),
            f"Completed items and boots owned at that moment (consumables left out): you ({me}): {names(me_p)}; {opp['champion']}: {names(opp)}. "
            f"Items worth about {me_p['item_gold']:,} gold for you and about {opp['item_gold']:,} for {opp['champion']}.")
    dk = next((k for k in K if k["me_victim"]), None)
    if dk and dk["killer"]:
        din, dout = dk["damage_in"].get(dk["killer"], 0), dk["damage_out"].get(dk["killer"], 0)
        if din or dout:
            kind = "cause" if din >= T["trade_ratio"] * max(dout, 1) else "help" if dout >= T["trade_ratio"] * max(din, 1) else "ctx"
            add("damage", kind, 7, f"In the last seconds before your death at minute {_m(dk['t_s'])}, {dk['killer']} dealt {din:,} damage to you and you dealt {dout:,} to {dk['killer']}.")
    took = [(k["victim"], k["damage_in"].get(me, 0)) for k in K if k["me_killer"] and k["damage_in"]]
    if took:
        add("kill_damage", "ctx", 3, "Damage you dealt in their last seconds to the champions you killed: " + ", ".join(f"{v} {d:,}" for v, d in took)
            + " (small numbers can mean a champion was already hurt, but health itself is not in the data).")
    if F["my_chain"] >= 2:
        add("multikill", "help", 9 + F["my_chain"], f"You killed {F['my_chain']} champions within {F['my_chain_span_s']} seconds of each other ({MULTI[min(F['my_chain'], 5)]}).")
    if F["enemy_wiped"]:
        add("wipe", "help", 10, f"All 5 enemy champions died in this fight, within {F['wipe_span_s']} second{'' if F['wipe_span_s'] == 1 else 's'} of each other.")
    if F["us_wiped"]:
        add("wipe", "cause", 10, f"All 5 champions on your side died in this fight, within {F['us_wipe_span_s']} second{'' if F['us_wipe_span_s'] == 1 else 's'} of each other.")
    if F["side_them"] != F["side_us"]:
        add("numbers_near", "ctx", 5 + 2 * abs(F["side_them"] - F["side_us"]),
            f"When the first kill happened, your side had {F['side_us']} and the enemy side had {F['side_them']} champions within {R:,} map units of where the fight took place "
            "(positions are interpolated between minute snapshots, so this is approximate).")
    if F["outnumbered_win"]:
        add("outnumbered_win", "help", 8, "Your side got more kills while outnumbered near the fight.")
    if F["no_death_win"]:
        add("no_death_win", "help", 7, "You took part in this fight and did not die.")
    if F["first_kill_enemy"]:
        add("first_kill", "cause", 4, f"The enemy team got the first kill of this fight, at minute {_m(F['first_kill_s'])}.")
    else:
        add("first_kill", "help", 4, f"Your team got the first kill of this fight, at minute {_m(F['first_kill_s'])}.")
    if not F["involved"] and F["me_dist"] is not None and F["me_dist"] > R:
        add("absent", "cause", 6, f"You were {F['me_dist']:,} map units from the centre of this fight when it began and took no part in it (interpolated position).")
    wd = F["wards_enemy_before"] - F["wards_team_before"]
    if abs(wd) >= T["ward_gap"]:
        add("vision", "cause" if wd > 0 else "help", 3,
            f"In the {facts['params']['ward_window_s']} seconds before the first kill, wards placed: {F['wards_team_before']} by your team and {F['wards_enemy_before']} by the enemy team "
            "(counts only; where the wards were placed is not in the data).")
    for o in F["objectives"]:
        if o["name"]:
            add("objective", "ctx", 5, ("Your team" if o["mine"] else "The enemy team") + f" took the {o['name']} at minute {_m(o['t_s'])}.")
    out.sort(key=lambda r: THEMES.index(r["theme"]))
    items = []
    for n, r in enumerate(out, start=1):
        text = vocab.display(r["text"])
        items.append({"id": f"F{n}", "kind": r["kind"], "theme": r["theme"], "score": round(r["score"], 2), "text": text,
                      "numbers": sorted(set(_nums(text))), "names": sorted(vocab.find(text))})
    first = float(_m(K[0]["t_s"]))
    hints = [i["id"] for i in sorted((i for i in items if i["kind"] != "ctx"), key=lambda i: -i["score"])[:3]]
    return {"context": f"A fight whose first kill came at minute {_m(K[0]['t_s'])}; you played {vocab.display(me)}. By kills, {OUTCOME_WORDS[F['outcome']]}.",
            "outcome": F["outcome"], "ctx_numbers": sorted({first, float(round(first))}), "ctx_names": [vocab.display(me)], "items": items, "hints": hints}


def sheet_text(sheet):
    lines = ["FIGHT: " + sheet["context"], "", "FACTS:"]
    lines += [f"  {i['id']} [{LABELS[i['kind']]}]: {i['text']}" for i in sheet["items"]]
    if sheet["hints"]:
        lines += ["", "HINTS (what the rules think matters most, most important first; you may choose differently): " + ", ".join(sheet["hints"])]
    return "\n".join(lines)
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `python demo/test_fightsheet.py`
Expected: all tests pass (7).

- [ ] **Step 5: Commit**

```bash
git add demo/fightsheet.py demo/test_fightsheet.py
git commit -m "fight v2: fact sheet with labelled facts, flags and hints"
```

---

### Task 4: Note schema, system prompt and gate v2

**Files:**
- Create: `demo/test_fightnote2.py`
- Create: `demo/fightnote2.py`

- [ ] **Step 1: Write the failing tests**

<!-- file: demo/test_fightnote2.py -->
```python
"""Tests for demo/fightnote2.py: a faithful note passes, each flaw is caught (no model, no dataset)."""
import copy, pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import coach, fights, fightfacts2, fightsheet, fightnote2, fixture_fight as fx, testkit

VOCAB = coach.Vocab({}, {c: c for c in fx.CHAMPS})


def sheet_for(events, **world):
    match, tl = fx.make_world(events=events, **world)
    win = fights.fight_windows(match, tl, 1)[0]
    return fightsheet.build_sheet(fightfacts2.fight_facts2(match, tl, 1, win, fx.ITEMS), VOCAB)


LOST = sheet_for([fx.levelup(500, 1, 3), fx.levelup(500, 6, 4), fx.item(300, 6, 3031), fx.kill(580, 6, 2),
                  fx.kill(600, 6, 1, assists=[7], received=[(6, 220), (6, 77)], dealt=[(6, 74)])],
                 total_gold={1: 1245, 2: 1245, 6: 1418, 7: 1418, 8: 1418})
WON = sheet_for([fx.kill(600, 1, 6), fx.kill(601, 1, 7), fx.kill(602, 1, 8), fx.kill(603, 2, 9), fx.kill(604, 3, 10)])
LT = {i["theme"]: i for i in LOST["items"]}
WT = {i["theme"]: i for i in WON["items"]}


def faithful_lost():
    return {"headline": "Your side lost this fight, and Vex took you down after your teammate had already fallen.",
            "factors": [{"refs": [LT["levels"]["id"]], "text": LT["levels"]["text"]},
                        {"refs": [LT["damage"]["id"]], "text": LT["damage"]["text"]},
                        {"refs": [LT["death_gap"]["id"]], "text": LT["death_gap"]["text"]}],
            "read": "A level lead plus an earlier kill could give a champion a clear edge when you fight alone.",
            "check": ["Were you and Vex both low on health before you committed?"],
            "encouragement": ""}


def faithful_won():
    return {"headline": "Your side won this fight: you killed 3 champions without dying.",
            "factors": [{"refs": [WT["multikill"]["id"]], "text": WT["multikill"]["text"]},
                        {"refs": [WT["wipe"]["id"]], "text": WT["wipe"]["text"]}],
            "read": "Taking down the squishiest champions first could be how a fight like this turns around.",
            "check": ["How low were the enemies when you engaged?"],
            "encouragement": "That was a clean, strong fight."}


def run(mutate, base=faithful_lost, sheet=LOST):
    n = copy.deepcopy(base())
    mutate(n)
    return fightnote2.check_note2(n, sheet, VOCAB)


def types(gate):
    return {v["type"] for v in gate["violations"]}


def test_faithful_notes_pass():
    g = fightnote2.check_note2(faithful_lost(), LOST, VOCAB)
    assert g["ok"], g["violations"]
    g = fightnote2.check_note2(faithful_won(), WON, VOCAB)
    assert g["ok"], g["violations"]


def test_not_an_object_and_missing_fields():
    assert types(fightnote2.check_note2("nope", LOST, VOCAB)) == {"structure"}
    assert "structure" in types(run(lambda n: n.pop("read")))
    assert "structure" in types(run(lambda n: n.__setitem__("factors", n["factors"][:1])))
    assert "structure" in types(run(lambda n: n.__setitem__("check", [])))


def test_unknown_ref_and_malformed_entries_do_not_crash():
    assert "ref" in types(run(lambda n: n["factors"][0].__setitem__("refs", ["F99"])))
    assert "structure" in types(run(lambda n: n["factors"][0].__setitem__("refs", "F1")))
    assert "structure" in types(run(lambda n: n["factors"].__setitem__(0, "text")))
    assert "structure" in types(run(lambda n: n["factors"][0].__setitem__("text", None)))


def test_factor_numbers_must_come_from_the_cited_facts():
    def mutate(n):
        n["factors"][0]["text"] = "Lux was level 3 and Vex dealt 297 damage."
    assert "number" in types(run(mutate))

    def combined(n):
        n["factors"][0]["text"] = "Lux was level 3 and Vex dealt 297 damage."
        n["factors"][0]["refs"] = [LT["levels"]["id"], LT["damage"]["id"]]
    assert run(combined)["ok"]


def test_headline_and_read_may_use_numbers_of_the_sheet_but_not_others():
    assert run(lambda n: n.__setitem__("headline", "Vex was level 4 when you died."))["ok"]
    assert "number" in types(run(lambda n: n.__setitem__("headline", "You were level 99.")))
    assert "number" in types(run(lambda n: n.__setitem__("read", "It could matter that he had 99 more health.")))


def test_number_words_are_checked_too():
    assert "number_word" in types(run(lambda n: n.__setitem__("read", "He could have won with ninety more gold.")))
    assert "number_word" in types(run(lambda n: n["factors"][0].__setitem__("text", "Vex was level twelve.")))


def test_names_must_be_in_the_sheet():
    assert "name" in types(run(lambda n: n.__setitem__("read", "Malzahar could have changed this fight.")))
    assert "name" in types(run(lambda n: n["factors"][0].__setitem__("text", "Lux was level 3 and Caitlyn was level 4.")))


def test_event_terms_need_a_mention_in_the_sheet():
    assert "event" in types(run(lambda n: n.__setitem__("read", "The dragon could have been the reason you moved up.")))


def test_the_read_must_be_hedged():
    assert "hedge" in types(run(lambda n: n.__setitem__("read", "A level lead gives a champion a clear edge.")))


def test_tone_and_causal_wording():
    assert "tone" in types(run(lambda n: n.__setitem__("read", "You died because you chased, which may be common.")))
    assert "tone" in types(run(lambda n: n["factors"][0].__setitem__("text", LT["levels"]["text"] + " That led to your death.")))
    assert "tone" in types(run(lambda n: n.__setitem__("read", "Your teammate was trash, which might explain it.")))


def test_checks_must_be_questions_and_stay_short():
    assert "structure" in types(run(lambda n: n.__setitem__("check", ["Look at your health."])))
    assert "too_long" in types(run(lambda n: n.__setitem__("check", ["Were you " + "really " * 30 + "low?"])))


def test_lengths():
    assert "too_long" in types(run(lambda n: n["factors"][0].__setitem__("text", LT["levels"]["text"] + " word" * 70)))
    assert "too_long" in types(run(lambda n: n.__setitem__("headline", "Your side lost " + "again " * 40)))


def test_encouragement_has_no_digits_and_may_be_empty():
    assert "number" in types(run(lambda n: n.__setitem__("encouragement", "You got 3 kills, well done."), faithful_won, WON))
    assert run(lambda n: n.__setitem__("encouragement", ""), faithful_won, WON)["ok"]


def test_direction_of_the_note_must_match_the_result():
    assert "direction" in types(run(lambda n: n.__setitem__("headline", "You lost this fight."), faithful_won, WON))
    assert "direction" in types(run(lambda n: n["factors"][0].__setitem__("text", "The enemy's success started here."), faithful_won, WON))
    assert "direction" in types(run(lambda n: n.__setitem__("headline", "You won this fight easily."), faithful_lost, LOST))
    assert run(lambda n: n.__setitem__("headline", "You lost this fight."))["ok"]


def test_generate_note2_uses_the_sheet_text_and_the_gate():
    seen = {}

    def chat(model, system, user, schema, temperature=0.2, seed=7):
        seen["user"], seen["schema"] = user, schema
        return faithful_lost(), "{}", {}
    r = fightnote2.generate_note2(LOST, VOCAB, "m", chat=chat)
    assert r["fallback"] is False and r["gate"]["ok"] and seen["user"].startswith("FIGHT: ") and "refs" in str(seen["schema"])


testkit.run(globals())
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `python demo/test_fightnote2.py`
Expected: FAIL with `ModuleNotFoundError: No module named 'fightnote2'`.

- [ ] **Step 3: Write the implementation**

<!-- file: demo/fightnote2.py -->
```python
"""Fight note v2: schema, system prompt and gate (spec 2026-11-09-assistive-fight-notes-design.md, section 6).

The model gets a FIGHT sheet (fightsheet.py): numbered facts plus hints. It may combine facts, judge, and add a labelled "read" that may
use general League knowledge. The gate checks FACTS and TONE only:
- factors: every number and champion/item name must come from the facts the factor cites (up to three ids may be cited);
- headline, read, check: numbers and names must exist somewhere in the sheet; encouragement: no digits at all;
- the read must be hedged; no causal wording, blame or ordering words; event terms (dragon, baron ...) only if the sheet mentions them;
- direction: a won fight may not be described as lost (or as the enemy's success), and the reverse.
It cannot check whether the judgement or the general knowledge in the read is right; the owner and the user study do that.
"""
import re
import coach, llm
import fightnote as v1
from fightsheet import sheet_text

MAX_WORDS = {"headline": 30, "factor": 60, "read": 45, "check": 25, "encouragement": 25}
WON_BAD = [r"\byou lost\b", r"\blost (?:this|the|that) fight\b", r"\b(?:enemy|their)(?: team| side)?(?:'s)? (?:success|victory|win)\b", r"\bcontributed to (?:their|the enemy)"]
LOST_BAD = [r"\byou won\b", r"\bwon (?:this|the|that) fight\b", r"\byour (?:team'?s? |side'?s? )?(?:success|victory)\b"]

SCHEMA = {
    "type": "object",
    "properties": {
        "headline": {"type": "string"},
        "factors": {"type": "array", "minItems": 2, "maxItems": 4, "items": {"type": "object", "properties": {
            "refs": {"type": "array", "minItems": 1, "maxItems": 3, "items": {"type": "string"}}, "text": {"type": "string"}}, "required": ["refs", "text"]}},
        "read": {"type": "string"},
        "check": {"type": "array", "minItems": 1, "maxItems": 3, "items": {"type": "string"}},
        "encouragement": {"type": "string"},
    },
    "required": ["headline", "factors", "read", "check", "encouragement"],
}

SYSTEM = """You are a warm, honest League of Legends coach explaining ONE team fight to ONE player. Address the player as "you".

You receive a FIGHT sheet: a context line, numbered FACTS and HINTS. Each fact already contains the exact numbers and names you may use; its label says whether it may have worked against the player's side, may have helped it, or is context. HINTS are what the rules think matters most; you may disagree and use any fact.

YOUR JOB
1. "headline": one sentence (at most 30 words) stating the result of the fight from the player's point of view. If the player's side won, say so and credit what the player did; if it lost, say what most plausibly worked against it.
2. "factors": two to four entries. Each has "refs" (the ids of the facts it is based on, one to three; you may combine facts) and "text" (at most 60 words) that uses ONLY numbers and names found in those facts. Choose what matters most for THIS fight.
3. "read": one sentence (at most 45 words) with your coach's judgement. You may use general League knowledge here (for example how level leads, numbers, items, health or chasing change fights), but do not add numbers or names that are not in the sheet. Hedge it with "may", "might" or "could".
4. "check": one to three short questions (each ends with "?") about things only the video clip can show, for example health, who chased whom, or where you stood.
5. "encouragement": one short sentence with no digits, ONLY if the player did something good (a multikill, a win while outnumbered, a win without dying); otherwise an empty string.

HARD RULES
- Never invent or estimate a number, champion, item, objective or event. Copy numbers exactly as written (keep commas and decimals).
- These are possible contributing factors, not proven causes. Never write "because", "led to", "due to" or "resulted in", and never blame the player or teammates.
- Suggest, do not order. Never write "you must", "you have to", "always" or "never".
- Do not say a fight was won when the sheet says the enemy got more kills, or lost when your side got more kills.
Return only JSON in the requested format."""


def check_note2(note, sheet, vocab):
    """Returns {'ok': bool, 'violations': [{type, where, detail}], 'stats': {...}} like fightnote.check_note(). Never raises on malformed model output."""
    V = []
    by_id = {i["id"]: i for i in sheet["items"]}
    sheet_nums, sheet_names = set(sheet["ctx_numbers"]), set(sheet["ctx_names"])
    for i in sheet["items"]:
        sheet_nums |= set(i["numbers"])
        sheet_names |= set(i["names"])
    sheet_low = (sheet["context"] + " " + " ".join(i["text"] for i in sheet["items"])).lower()
    stats = {"numbers": 0, "numbers_bad": 0, "names": 0, "names_bad": 0, "entries": 0}

    def viol(t, where, detail):
        V.append({"type": t, "where": where, "detail": detail})

    def check_text(text, where, kind, refs=None):
        words = len(text.split())
        if words > MAX_WORDS[kind]:
            viol("too_long", where, f"{words} words (limit {MAX_WORDS[kind]})")
        if refs is None:
            nums, names, backing, src = sheet_nums, sheet_names, sheet_low, "the sheet"
        else:
            nums, names, backing, src = set(sheet["ctx_numbers"]), set(sheet["ctx_names"]), sheet["context"].lower(), "the cited facts"
            for r in refs:
                nums |= set(by_id[r]["numbers"])
                names |= set(by_id[r]["names"])
                backing += " " + by_id[r]["text"].lower()
        for n in v1._numbers(text):
            stats["numbers"] += 1
            if kind == "encouragement":
                stats["numbers_bad"] += 1
                viol("number", where, f"digits are not allowed here ({n:g})")
            elif not any(abs(n - a) < 1e-9 for a in nums):
                stats["numbers_bad"] += 1
                viol("number", where, f"{n:g} is not a number of {src}")
        for w, n in v1._number_words(text):
            if kind == "encouragement":
                viol("number_word", where, f"'{w}' is not allowed here")
            elif not any(abs(n - a) < 1e-9 for a in nums):
                viol("number_word", where, f"'{w}' is not backed by {src}")
        for nm in vocab.find(text):
            stats["names"] += 1
            if nm not in names:
                stats["names_bad"] += 1
                viol("name", where, f"'{nm}' is not in {src}")
        for term in v1.EVENT_TERMS:
            if re.search(rf"\b{term}", text, flags=re.I) and term not in backing:
                viol("event", where, f"'{term}' is not mentioned in {src}")
        for rx in coach.BANNED + v1.CERTAIN:
            m = re.search(rx, text, flags=re.I)
            if m:
                viol("tone", where, f"banned wording '{m.group(0)}'")

    if not isinstance(note, dict):
        return {"ok": False, "violations": [{"type": "structure", "where": "-", "detail": "not a JSON object"}], "stats": stats}

    def text_of(key):
        t = note.get(key)
        return t if isinstance(t, str) and t.strip() else None

    spoken = []
    head = text_of("headline")
    if head is None:
        viol("structure", "headline", "missing")
    else:
        check_text(head, "headline", "headline")
        spoken.append(head)
    factors = note.get("factors")
    if not isinstance(factors, list) or not 2 <= len(factors) <= 4:
        viol("structure", "factors", "needs a list of two to four entries")
        factors = factors if isinstance(factors, list) else []
    for n, e in enumerate(factors, start=1):
        stats["entries"] += 1
        where = f"factors:{n}"
        refs, text = (e.get("refs"), e.get("text")) if isinstance(e, dict) else (None, None)
        if not isinstance(refs, list) or not 1 <= len(refs) <= 3 or not all(isinstance(r, str) for r in refs):
            viol("structure", where, "refs must be a list of one to three fact ids")
            continue
        bad = [r for r in refs if r not in by_id]
        if bad:
            viol("ref", where, f"unknown ref {bad[0]!r}")
            continue
        if not isinstance(text, str) or not text.strip():
            viol("structure", where, "text missing")
            continue
        check_text(text, where, "factor", refs)
        spoken.append(text)
    read = text_of("read")
    if read is None:
        viol("structure", "read", "missing")
    else:
        check_text(read, "read", "read")
        spoken.append(read)
        if not v1.HEDGE.search(read):
            viol("hedge", "read", "the read must be hedged (may, might, could ...)")
    checks = note.get("check")
    if not isinstance(checks, list) or not 1 <= len(checks) <= 3 or not all(isinstance(c, str) and c.strip() for c in checks):
        viol("structure", "check", "needs one to three non-empty questions")
    else:
        for n, c in enumerate(checks, start=1):
            if not c.strip().endswith("?"):
                viol("structure", f"check:{n}", "must be a question ending with ?")
            check_text(c, f"check:{n}", "check")
    enc = note.get("encouragement")
    if not isinstance(enc, str):
        viol("structure", "encouragement", "missing (use an empty string when there is nothing to praise)")
    elif enc.strip():
        check_text(enc, "encouragement", "encouragement")
    bad_words = WON_BAD if sheet["outcome"] == "won" else LOST_BAD if sheet["outcome"] == "lost" else []
    for t in spoken:
        for rx in bad_words:
            m = re.search(rx, t, flags=re.I)
            if m:
                viol("direction", "note", f"'{m.group(0)}' contradicts the kill result ({sheet['outcome']})")
    return {"ok": not V, "violations": V, "stats": stats}


def generate_note2(sheet, vocab, model, retries=2, seed=7, temperature=0.2, chat=llm.chat):
    """Same result shape as coach.generate: {'report': note, 'gate', 'attempts', 'fallback'}."""
    return coach.generate_task(sheet_text(sheet), SYSTEM, SCHEMA, lambda r: check_note2(r, sheet, vocab), model, retries, seed, temperature, chat)
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `python demo/test_fightnote2.py`
Expected: all tests pass (15).

- [ ] **Step 5: Run the whole fight family together**

Run: `python demo/test_fightfacts.py && python demo/test_fightrules.py && python demo/test_fightnote.py && python demo/test_fightfacts2.py && python demo/test_fightsheet.py && python demo/test_fightnote2.py`
Expected: every file passes.

- [ ] **Step 6: Commit**

```bash
git add demo/fightnote2.py demo/test_fightnote2.py
git commit -m "fight v2: note schema, system prompt and gate with result direction check"
```

---

### Task 5: Real-data check on the owner's fights 1 and 6

**Files:**
- Create: `demo/show_fight_sheet.py`

- [ ] **Step 1: Write the viewer**

<!-- file: demo/show_fight_sheet.py -->
```python
"""Print the v2 fact sheet of one fight of a saved match: python demo/show_fight_sheet.py EUN1_4019803525 F06
Reads demo/live_cache (git-ignored) and research/vision_eval/fights/<match>.json; prints champion names and numbers only."""
import gzip, json, pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import coach, fightfacts2, fightsheet, items as itemlib


def main(mid, fid):
    match = json.loads(gzip.open(HERE / "live_cache" / f"{mid}.match.json.gz").read())
    tl = json.loads(gzip.open(HERE / "live_cache" / f"{mid}.timeline.json.gz").read())
    ff = json.loads((HERE.parent / "research" / "vision_eval" / "fights" / f"{mid}.json").read_text(encoding="utf-8"))
    pid = next(p["participantId"] for p in match["info"]["participants"] if p["championName"] == ff["roster"]["player"])
    fight = next(f for f in ff["fights"] if f["fight_id"].endswith(fid))
    db, _ = itemlib.load_items(match["info"]["gameVersion"])
    sheet = fightsheet.build_sheet(fightfacts2.fight_facts2(match, tl, pid, fight, db), coach.Vocab(db))
    print(fightsheet.sheet_text(sheet) if sheet else "no kills in this window")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
```

- [ ] **Step 2: Run it on fight 1 and check against the match data**

Run: `python demo/show_fight_sheet.py EUN1_4019803525 F01`
Expected (checked against the timeline on 2026-11-09): a kill sequence with `minute 2.9: Sett killed Mordekaiser (your teammate)` and `minute 3.3: Sett killed Kayn (you)`; a death fact `came 24 seconds after Mordekaiser (your teammate) was killed`; a level fact `Kayn was level 3 and Sett was level 4`; a damage fact `Sett dealt 297 damage to you and you dealt 74 to Sett`; the result fact `0 for your side and 2 for the enemy`; no text containing `second 0`.

- [ ] **Step 3: Run it on fight 6 and check against the match data**

Run: `python demo/show_fight_sheet.py EUN1_4019803525 F06`
Expected (checked on 2026-11-09): the result fact `4 for your side and 1 for the enemy`, your kills `4`; a kill sequence that starts with `LeBlanc killed Neeko (your teammate)` at minute 11.3 and then your four kills; a multikill fact `You killed 3 champions within 1.2 seconds of each other (a triple kill).`; a `no_death_win` fact and an `outnumbered_win` fact; a `kill_damage` fact listing LeBlanc, Zyra, Miss Fortune and Gwen. There is NO wipe fact: Sett's death at 712.1 s was 11,671 map units away and is not part of this fight (an earlier version of this plan expected a wipe; that expectation was wrong).

If a line differs, stop and investigate which side is wrong (the code or the expectation) against `research/vision_eval/fights/EUN1_4019803525.json` and the timeline before changing anything.

- [ ] **Step 4: Commit**

```bash
git add demo/show_fight_sheet.py
git commit -m "fight v2: viewer for the fact sheet of one saved fight"
```

---

### Task 6: Bookkeeping

**Files:**
- Modify: `CLAUDE.md` (S-043 entry: Plan A built, results of Task 5, what comes next)
- Modify: `docs/superpowers/specs/2026-11-09-assistive-fight-notes-design.md` (section 6: factor numbers come from the cited facts, up to three ids; section 4: `dead_s`)

- [ ] **Step 1: Update the spec and CLAUDE.md with what was actually built and observed in Task 5 (numbers copied from the real output, not from this plan)**

- [ ] **Step 2: Commit**

```bash
git add CLAUDE.md docs/superpowers/specs/2026-11-09-assistive-fight-notes-design.md
git commit -m "CLAUDE.md and spec: Plan A built (facts v2, fact sheet, gate v2)"
```

---

## Self-review

**Spec coverage:** section 3 (data map) is implemented in the facts (levels exact, gold interpolated, items exact, damage lists as the only health proxy, objectives, wards by count) and the fact texts say what is estimated; section 4 (window, kill sequence, flags, time wording) is Task 2 and the `death_gap` and `died_alone` texts in Task 3; section 5 (fact sheet v2) is Task 3; section 6 (note format and gate v2) is Task 4; section 7 (data problems) is covered by the 16.21 item loader reuse (`items.load_items`) and the ward note in the vision fact. Sections 8 and 9 (training notes, retraining, evaluation) are Plans B and C, deliberately not in this plan.

**Placeholder scan:** no TBD or "handle edge cases" steps; every code step has the code.

**Type consistency:** the fact dict keys used by `fightsheet.py` (`opponent_pid`, `levels_exact`, `my_chain`, `my_chain_span_s`, `enemy_wiped`, `wipe_span_s`, `us_wiped`, `us_wipe_span_s`, `outnumbered_win`, `no_death_win`, `first_kill_s`, `focus_s`, `side_us`, `side_them`, `me_dist`, `wards_team_before`, `wards_enemy_before`, `objectives`, `involved`) are all set in `fight_facts2` before the early return is skipped (the early return only happens when there are no kills, and `build_sheet` returns None first). The sheet keys used by `fightnote2.py` (`context`, `outcome`, `ctx_numbers`, `ctx_names`, `items[].id/text/numbers/names`, `hints`) are produced by `build_sheet`. `fightnote.py` helpers reused: `_numbers`, `_number_words`, `EVENT_TERMS`, `CERTAIN`, `HEDGE`.
