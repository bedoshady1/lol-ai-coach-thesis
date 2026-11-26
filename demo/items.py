"""Item build checks. Item names, costs and tags come from Riot's Data Dragon for the match's patch (cached in ddragon/).
All purchase timing comes from the Timeline events (ITEM_PURCHASED / ITEM_UNDO); resists from the Timeline's
per-minute championStats; damage split from the Match-V5 totals."""
import json, pathlib, urllib.request

HERE = pathlib.Path(__file__).parent
CACHE = HERE / "ddragon"
MIN = 60000
COMPLETED_MIN_GOLD = 1600     # a non-upgradable item costing at least this much counts as a completed ("legendary") item
HEAL_HIGH = 8000              # enemy self/ally healing (match total) treated as high
RESIST_SHARE = 0.6            # share of damage taken at which one damage type counts as dominant
BACK_GAP_MS = 40000           # purchases closer than this belong to the same shopping trip
FIRST_BACK_AFTER_MS = 120000  # ignore the starting purchases


def load_items(game_version):
    maj, minor = game_version.split(".")[:2]
    ver = f"{maj}.{minor}.1"
    CACHE.mkdir(exist_ok=True)
    f = CACHE / f"items_{ver}.json"
    if not f.exists():
        with urllib.request.urlopen(f"https://ddragon.leagueoflegends.com/cdn/{ver}/data/en_US/item.json", timeout=30) as r:
            f.write_bytes(r.read())
    raw = json.loads(f.read_bytes().decode("utf-8"))
    db = {}
    for k, v in raw["data"].items():
        st = v.get("stats", {})
        db[int(k)] = {"name": v["name"], "total": v["gold"]["total"], "into": v.get("into", []), "tags": v.get("tags", []),
                      "grievous": "Wounds" in v.get("description", ""),  # wording varies: "Grievous Wounds" / "40% Wounds"
                      "armor": st.get("FlatArmorMod", 0) > 0, "mr": st.get("FlatSpellBlockMod", 0) > 0, "lifesteal": st.get("PercentLifeStealMod", 0) > 0}
    return db, ver


def kind(db, iid):
    it = db.get(iid)
    if it is None:
        return "other"
    if "Boots" in it["tags"] and iid < 100000:  # normal boots of any tier (ids above 100000 are other-mode copies)
        return "boots"
    if it["name"] == "Control Ward":
        return "control"
    if "Consumable" in it["tags"] or "Trinket" in it["tags"]:
        return "other"
    if not it["into"] and it["total"] >= COMPLETED_MIN_GOLD:
        return "completed"
    return "other"


def name(db, iid):
    return db[iid]["name"] if iid in db else f"Item {iid}"


def build_info(db, events, p, frames, dur_min):
    """Purchase timeline for one participant (undone purchases removed)."""
    q = p["participantId"]
    buys = []
    for e in events:
        if e.get("participantId") != q:
            continue
        if e["type"] == "ITEM_PURCHASED":
            buys.append({"t": e["timestamp"], "id": e["itemId"]})
        elif e["type"] == "ITEM_UNDO" and e.get("beforeId"):
            for i in range(len(buys) - 1, -1, -1):
                if buys[i]["id"] == e["beforeId"]:
                    del buys[i]
                    break
    undo = sum(1 for e in events if e["type"] == "ITEM_UNDO" and e.get("participantId") == q)
    sold = sum(1 for e in events if e["type"] == "ITEM_SOLD" and e.get("participantId") == q)
    shown = [{"min": round(b["t"] / MIN, 1), "name": name(db, b["id"]), "cost": db.get(b["id"], {}).get("total"), "kind": kind(db, b["id"])}
             for b in buys if kind(db, b["id"]) in ("completed", "boots")]
    completed = [s for s in shown if s["kind"] == "completed"]
    boots = [s for s in shown if s["kind"] == "boots"]
    sessions, last = [], None
    for b in buys:
        if last is None or b["t"] - last > BACK_GAP_MS:
            sessions.append(b["t"])
        last = b["t"]
    backs = [round(t / MIN, 1) for t in sessions if t > FIRST_BACK_AFTER_MS]
    count_by = lambda m: sum(1 for s in completed if s["min"] <= m)
    final_ids = [p[f"item{i}"] for i in range(7) if p[f"item{i}"]]
    return {
        "purchases": shown,
        "first_item_min": completed[0]["min"] if completed else None,
        "first_item_name": completed[0]["name"] if completed else None,
        "boots_min": boots[0]["min"] if boots else None,
        "boots_upgraded_min": next((s["min"] for s in boots if (s["cost"] or 0) >= 900), None),
        "first_back_min": backs[0] if backs else None,
        "completed_total": len(completed),
        "completed_by_10": count_by(10), "completed_by_15": count_by(15), "completed_by_20": count_by(20), "completed_by_25": count_by(25),
        "control_wards_bought": sum(1 for b in buys if kind(db, b["id"]) == "control"),
        "undo_count": undo, "sold_count": sold,
        "final_items": [name(db, i) for i in final_ids],
        "final_has_grievous": any(db.get(i, {}).get("grievous") for i in final_ids),
        "gold_spent": p["goldSpent"], "gold_earned": p["goldEarned"],
    }


def compare(me, opp):
    """Differences you minus lane opponent (positive = later / more)."""
    g = lambda a, b: round(a - b, 1) if a is not None and b is not None else None
    return {"first_item_gap_min": g(me["first_item_min"], opp["first_item_min"]), "boots_gap_min": g(me["boots_min"], opp["boots_min"]),
            "completed_by_15_gap": me["completed_by_15"] - opp["completed_by_15"], "completed_by_20_gap": me["completed_by_20"] - opp["completed_by_20"],
            "first_item_ahead_min": g(opp["first_item_min"], me["first_item_min"]), "boots_ahead_min": g(opp["boots_min"], me["boots_min"])}


def resist_info(me, foes, frames, pid):
    lastf = frames[-1]["participantFrames"][str(pid)]["championStats"]
    f15 = frames[min(15, len(frames) - 1)]["participantFrames"][str(pid)]["championStats"]
    taken = {"physical": me["physicalDamageTaken"], "magic": me["magicDamageTaken"], "true": me["trueDamageTaken"]}
    tot = max(sum(taken.values()), 1)
    share = {k: round(100 * v / tot) for k, v in taken.items()}
    dom = "physical" if share["physical"] >= share["magic"] else "magic"
    efoe = {"physical": sum(f["physicalDamageDealtToChampions"] for f in foes), "magic": sum(f["magicDamageDealtToChampions"] for f in foes),
            "true": sum(f["trueDamageDealtToChampions"] for f in foes)}
    et = max(sum(efoe.values()), 1)
    heal_top = max(foes, key=lambda f: f["totalHeal"])
    return {
        "taken_share_pct": share, "dominant_type": dom, "dominant_share_pct": share[dom],
        "armor_end": round(lastf["armor"]), "mr_end": round(lastf["magicResist"]), "armor_15": round(f15["armor"]), "mr_15": round(f15["magicResist"]),
        "dominant_resist_end": round(lastf["armor"] if dom == "physical" else lastf["magicResist"]),
        "other_resist_end": round(lastf["magicResist"] if dom == "physical" else lastf["armor"]),
        "resist_matches": (lastf["armor"] > lastf["magicResist"]) if dom == "physical" else (lastf["magicResist"] > lastf["armor"]),
        "enemy_dmg_share_pct": {k: round(100 * v / et) for k, v in efoe.items()},
        "enemy_top_heal": round(heal_top["totalHeal"]), "enemy_top_heal_champion": heal_top["championName"],
        "dominant_label": "physical" if dom == "physical" else "magic", "dominant_resist_name": "armor" if dom == "physical" else "magic resist",
        "other_resist_name": "magic resist" if dom == "physical" else "armor",
    }
