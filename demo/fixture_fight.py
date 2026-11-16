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


def make_world(positions=None, levels=None, total_gold=None, current_gold=None, events=(), minutes=30, duration=1800, champ_damage_per_min=None):
    """champ_damage_per_min: {participant: damage to champions per minute}; those players' snapshots get damageStats.totalDamageDoneToChampions
    (cumulative, minute k = k times the rate). Without it the snapshots carry no damage stats, as before."""
    pos = {**DEFAULT_POS, **(positions or {})}
    lvl = {q: 9 for q in range(1, 11)}
    lvl.update(levels or {})
    gold = {q: 5000 for q in range(1, 11)}
    gold.update(total_gold or {})
    cur = {q: 100 for q in range(1, 11)}
    cur.update(current_gold or {})
    positions = ["TOP", "JUNGLE", "MIDDLE", "BOTTOM", "UTILITY"]   # participant 1 Lux plays top, 6 Vex plays top for the enemy, and so on
    ps = [{"participantId": i + 1, "championName": c, "teamId": 100 if i < 5 else 200, "puuid": f"p{i + 1}", "teamPosition": positions[i % 5]} for i, c in enumerate(CHAMPS)]
    match = {"metadata": {"matchId": "TEST_1"}, "info": {"gameDuration": duration, "gameVersion": "16.21.1", "participants": ps}}
    frames = []
    for k in range(minutes + 1):
        pf = {str(q): {"position": {"x": pos[q][0], "y": pos[q][1]}, "level": lvl[q], "totalGold": gold[q], "currentGold": cur[q]} for q in range(1, 11)}
        for q, rate in (champ_damage_per_min or {}).items():
            pf[str(q)]["damageStats"] = {"totalDamageDoneToChampions": rate * k}
        frames.append({"timestamp": k * 60000, "participantFrames": pf, "events": []})
    for e in events:
        frames[min(int(e["timestamp"] // 60000), minutes)]["events"].append(e)
    return match, {"info": {"frames": frames}}


def _dmg(q, d, slot=None):
    x = {"participantId": q, "physicalDamage": d, "magicDamage": 0, "trueDamage": 0}
    if slot is not None:
        x.update({"spellSlot": slot, "spellName": f"spell{slot}", "type": "OTHER"})
    return x


def kill(t_s, killer, victim, assists=(), pos=FIGHT, received=None, dealt=None):
    """received: [(participantId, damage)] the victim took; dealt: [(participantId, damage)] the victim dealt (physical damage only).
    A third tuple value is the spell slot (3 = ultimate), which also gives the entry a spell name."""
    e = {"type": "CHAMPION_KILL", "timestamp": int(t_s * 1000), "killerId": killer, "victimId": victim,
         "assistingParticipantIds": list(assists), "position": {"x": pos[0], "y": pos[1]}}
    if received is not None:
        e["victimDamageReceived"] = [_dmg(*x) for x in received]
    if dealt is not None:
        e["victimDamageDealt"] = [_dmg(*x) for x in dealt]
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
