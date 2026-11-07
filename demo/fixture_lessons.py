"""Synthetic data for the rank-band and lesson tests: no files, no network, no player identifiers beyond fake 'p1'..'p10'.

make_match(): a 10-player ranked match (blue 1-5, red 6-10, roles TOP..UTILITY) with a timeline of 31 one-minute frames. Player 3 (Ahri, MIDDLE)
is the one the tests look at; the lane opponent is player 8 (Zed). Everything a lesson row needs can be set per call."""
from ddnames import Names

ROLES = ["TOP", "JUNGLE", "MIDDLE", "BOTTOM", "UTILITY"]
CHAMPS = ["Garen", "Vi", "Ahri", "Jinx", "Lulu", "Darius", "Lee", "Zed", "Kaisa", "Nami"]
NAMES = Names({8010: "Conqueror", 8112: "Electrocute", 8214: "Summon Aery"}, {4: "Flash", 14: "Ignite", 12: "Teleport", 7: "Heal"},
              {"Ahri": "Mage", "Zed": "Assassin", "Garen": "Fighter", "Darius": "Fighter", "Lulu": "Support", "Nami": "Support",
               "Jinx": "Marksman", "Kaisa": "Marksman", "Vi": "Fighter", "Lee": "Fighter"})
DB = {1001: {"name": "Boots", "total": 300, "into": [3020], "tags": ["Boots"], "grievous": False},
      3020: {"name": "Sorcerer's Shoes", "total": 1100, "into": [], "tags": ["Boots"], "grievous": False},
      3047: {"name": "Plated Steelcaps", "total": 1200, "into": [], "tags": ["Boots"], "grievous": False},
      6655: {"name": "Luden's Echo", "total": 2900, "into": [], "tags": ["SpellDamage"], "grievous": False},
      1052: {"name": "Amplifying Tome", "total": 400, "into": [6655], "tags": ["SpellDamage"], "grievous": False}}


def buy(t_s, pid, item):
    return {"type": "ITEM_PURCHASED", "timestamp": int(t_s * 1000), "participantId": pid, "itemId": item}


def skill(t_s, pid, slot):
    return {"type": "SKILL_LEVEL_UP", "timestamp": int(t_s * 1000), "participantId": pid, "skillSlot": slot, "levelUpType": "NORMAL"}


def make_match(events=(), win_blue=False, kills=None, assists=None, cs10=None, gold10=None, keystone=8112, spells=(4, 14), duration=1800):
    kills = kills or {}
    assists = assists or {}
    ps = []
    for i, c in enumerate(CHAMPS):
        q = i + 1
        blue = q <= 5
        ps.append({"participantId": q, "puuid": f"p{q}", "championName": c, "teamId": 100 if blue else 200, "teamPosition": ROLES[i % 5],
                   "win": win_blue if blue else not win_blue, "kills": kills.get(q, 1), "assists": assists.get(q, 1),
                   "summoner1Id": spells[0] if q == 3 else 4, "summoner2Id": spells[1] if q == 3 else 12,
                   "perks": {"styles": [{"selections": [{"perk": keystone if q == 3 else 8010}]}]},
                   **{f"item{k}": 0 for k in range(7)}, "goldSpent": 10000, "goldEarned": 10000})
    frames = []
    for k in range(duration // 60 + 1):
        pf = {str(q): {"minionsKilled": (cs10 or {}).get(q, 70) if k == 10 else 7 * k, "jungleMinionsKilled": 0,
                       "totalGold": (gold10 or {}).get(q, 3500) if k == 10 else 350 * k} for q in range(1, 11)}
        frames.append({"timestamp": k * 60000, "participantFrames": pf, "events": []})
    for e in events:
        frames[min(int(e["timestamp"] // 60000), len(frames) - 1)]["events"].append(e)
    match = {"metadata": {"matchId": "TEST_LESSON_1"}, "info": {"gameDuration": duration, "gameVersion": "16.20.1", "participants": ps}}
    return match, {"info": {"frames": frames}}


def row(**over):
    """A lesson row (as lessonrows.rows returns) for table-builder tests."""
    base = {"match": "M", "grp": "GOLD", "patch": "16.20", "champion": "Ahri", "role": "MIDDLE", "opp": "Zed", "opp_class": "Assassin", "win": 1,
            "cs10": 70, "gold10": 3500, "deaths10": 0, "first_item_min": 12.0, "boots_min": 8.0, "kp": 50, "wards10": 4.0,
            "keystone": "Electrocute", "spells": "Flash and Ignite", "first_item": "Luden's Echo", "first_max": "Q", "boots": "Sorcerer's Shoes"}
    base.update(over)
    return base
