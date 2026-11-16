"""Fight sheet: turns the facts of one fight (fightfacts2.py) into numbered, labelled fact texts plus hints for the model.

The rules here are flags and thresholds, not instructions: every fact stays available to the model (spec principle A1). A fact text is
built with f-strings, so its numbers are exactly the digits in the text; build_sheet records them (and the champion names) per fact for the gate.
Kinds: "cause" (may have worked against the player's side), "help" (may have helped it), "ctx" (context). Thresholds are PROPOSED, not findings.
"""
import re
from fightfacts2 import forced_reason

THEMES = ["result", "sequence", "death_gap", "died_alone", "levels", "side_levels", "gold", "side_gold", "items", "damage", "kill_damage",
          "multikill", "wipe", "numbers_near", "outnumbered_win", "no_death_win", "first_kill", "absent", "vision", "objective", "ultimate", "fight_size", "roles", "kill_help", "death_zone", "spells", "edge", "fight_damage", "not_in_fight", "objectives_window", "defence"]   # new themes go LAST so the fact ids of existing sheets do not move
OUTCOME_WORDS = {"won": "your side got more kills", "lost": "the enemy got more kills", "even": "the kill count was even"}
LABELS = {"ctx": "context", "cause": "may have worked against your side", "help": "may have helped your side"}
T = {"ult_min": 100, "ult_max_entries": 5, "matchup_gold": 300, "side_gold_avg": 500, "item_gold": 500, "trade_ratio": 2.0, "ward_gap": 3, "max_sequence": 10}   # PROPOSED
ROLE_LABEL = {"top": "top laner", "jungle": "jungler", "middle": "mid laner", "bottom": "ADC, bottom lane", "support": "support"}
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
        helpers = ["you" if q == me_p["pid"] else n for q, n in zip(k["assist_pids"], k["assists"])]
        seq.append(f"minute {_m(k['t_s'])}: {killer} killed {victim}" + (f" (assisted by {', '.join(helpers)})" if helpers else ""))
    add("sequence", "ctx", 2, "Kills in order: " + "; ".join(seq) + ("; and more" if len(K) > T["max_sequence"] else "") + ".")
    if D and D["prev_gap_s"] is not None and D["prev_gap_s"] <= 60 and D["prev_victim_side"] == "us":
        add("death_gap", "cause", 6, f"Your death at minute {_m(D['t_s'])} came {D['prev_gap_s']} second{'' if D['prev_gap_s'] == 1 else 's'} after {D['prev_victim']} (your teammate) was killed.")
    if D and D["allies_near"] == 0:
        add("died_alone", "cause", 8, f"When you died at minute {_m(D['t_s'])}, no teammate was within {R:,} map units of you (your death position is exact; "
            f"a teammate is placed by interpolating between minute snapshots, or at the exact spot of a kill that teammate died in or made within "
            f"{facts['params'].get('exact_s', 10)} seconds of your death; a teammate killed in the last half minute is not counted).")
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
            f"When the {'only' if len(K) == 1 else 'first'} kill happened, your side had {F['side_us']} and the enemy side had {F['side_them']} champions within {R:,} map units of where the fight took place "
            "(positions are interpolated between minute snapshots, so this is approximate).")
    if F["outnumbered_win"]:
        add("outnumbered_win", "help", 8, "Your side got more kills while outnumbered near the fight.")
    if F["no_death_win"]:
        add("no_death_win", "help", 7, "You took part in this fight and did not die.")
    which = "the only kill" if len(K) == 1 else "the first kill"
    if F["first_kill_enemy"]:
        add("first_kill", "cause", 4, f"The enemy team got {which} of this fight, at minute {_m(F['first_kill_s'])}.")
    else:
        add("first_kill", "help", 4, f"Your team got {which} of this fight, at minute {_m(F['first_kill_s'])}.")
    if not F["involved"] and F["me_dist"] is not None and F["me_dist"] > R:
        add("absent", "cause", 6, f"You were {F['me_dist']:,} map units from the centre of this fight when it began and took no part in it (interpolated position).")
    wd = F["wards_enemy_before"] - F["wards_team_before"]
    if abs(wd) >= T["ward_gap"]:
        add("vision", "cause" if wd > 0 else "help", 3,
            f"In the {facts['params']['ward_window_s']} seconds before the {'kill' if len(K) == 1 else 'first kill'}, wards placed: {F['wards_team_before']} by your team and {F['wards_enemy_before']} by the enemy team "
            "(counts only; where the wards were placed is not in the data).")
    for o in F["objectives"]:
        if o["name"]:
            add("objective", "ctx", 5, ("Your team" if o["mine"] else "The enemy team") + f" took the {o['name']} at minute {_m(o['t_s'])}.")
    ults, seen_ult = [], set()   # (damage, text): ultimate damage recorded in the last seconds before kills of this fight; seen_ult drops the same hit listed from both sides
    for k in K[:T["max_sequence"]]:
        victim = "you" if k["me_victim"] else k["victim"] + (" (your teammate)" if k["victim_side"] == "us" else "")
        for src, d in k.get("ult_in", {}).items():
            if d >= T["ult_min"] and (d, src, k["victim"]) not in seen_ult:
                seen_ult.add((d, src, k["victim"]))
                who = "your ultimate" if src == me else f"the ultimate of {src}"   # no possessive: the name display only rewrites a name not followed by an apostrophe
                ults.append((d, f"{who} dealt {d:,} damage to {victim} before the kill at minute {_m(k['t_s'])}"))
        for tgt, d in k.get("ult_out", {}).items():
            if d >= T["ult_min"] and (d, k["victim"], tgt) not in seen_ult:
                seen_ult.add((d, k["victim"], tgt))
                who = "your own ultimate" if k["me_victim"] else f"the ultimate of {k['victim']}"
                ults.append((d, f"{who} dealt {d:,} damage to {'you' if tgt == me else tgt} in the last seconds before {'your death' if k['me_victim'] else k['victim'] + ' was killed'} at minute {_m(k['t_s'])}"))
    if ults:
        top = sorted(ults, key=lambda u: -u[0])[:T["ult_max_entries"]]
        add("ultimate", "ctx", 4, "Ultimate damage recorded in the last seconds before kills (only ultimates that dealt damage appear; revives, shields, and ultimates that "
            "dealt no damage are not in the data): " + "; ".join(t for _, t in top) + ".")
    tp = F.get("took_part")
    if tp and (tp["us"] or tp["them"]):
        n, m = len(tp["us"]), len(tp["them"])
        kind_word = "a 1 versus 1 duel" if n == 1 and m == 1 else f"a small fight, {n} against {m}" if max(n, m) <= 3 else f"a team fight, {n} against {m}"
        add("fight_size", "ctx", 5, f"Champions that took part in this fight (a kill, an assist, or damage in a victim's last seconds): your side {n} ({', '.join(tp['us']) or 'none'}); "
            f"the enemy side {m} ({', '.join(tp['them']) or 'none'}). So this looks like {kind_word}.")
    mine_k = [k for k in K if k["me_killer"]]
    if mine_k:   # who helped on the kills you got (a kill with several helpers can mean an engage or a team dive, a kill with none was solo)
        parts_txt = []
        for k in mine_k:
            helpers = [n for q, n in zip(k["assist_pids"], k["assists"]) if q != me_p["pid"]]
            parts_txt.append(f"{k['victim']} at minute {_m(k['t_s'])}: " + (f"assisted by {', '.join(helpers)}" if helpers else "no teammate assisted (a solo kill)"))
        add("kill_help", "ctx", 4, "Help on the kills you got: " + "; ".join(parts_txt) + ".")
    ar = F.get("all_roles") or {"us": [], "them": []}
    if len(ar["us"]) + len(ar["them"]) >= 2:
        side_roles = lambda pairs: ", ".join(f"{c} ({ROLE_LABEL[r]})" for c, r in pairs)
        my_role_key = facts["match"].get("role")
        direct = [c for c, r in ar["them"] if r == my_role_key and my_role_key]
        extra = f" {direct[0]} plays your own role, so {direct[0]} is your direct lane opponent." if len(direct) == 1 else ""
        add("roles", "ctx", 3, f"Roles of all players in the match (the position the match data gives each player): your side: {side_roles(ar['us'])}; the enemy side: {side_roles(ar['them'])}.{extra}")
    if D and D.get("zone"):
        z = D["zone"]
        add("death_zone", "cause" if D["allies_near"] == 0 and z["side"] == "enemy" else "ctx", 5,
            f"You died at minute {_m(D['t_s'])} in {z['where']} (the position of a kill is exact in the data; where wards, allies and enemies were is not part of this fact).")
    if me_p.get("spells"):
        def sp(p):
            return " and ".join(f"{n} (cast {c} time{'' if c == 1 else 's'} in the whole match)" for n, c in p["spells"])
        txt = f"Summoner spells (the counts cover the whole match, not this fight; when each spell was cast, and whether it was ready in this fight, is not in the data): you ({me}): {sp(me_p)}"
        if opp and opp.get("spells"):
            txt += f"; {opp['champion']}: {sp(opp)}"
        add("spells", "ctx", 3, txt + ".")
    E = F.get("edge")
    if E:
        phrase = ("the two sides were about even" if E["side"] == "even"
                  else f"{'your side' if E['side'] == 'us' else 'the enemy side'} had {'a clear' if E['strength'] == 'clear' else 'a slight'} edge")
        add("edge", "ctx" if E["side"] == "even" else "help" if E["side"] == "us" else "cause", 6 if E["side"] != "even" else 2,
            f"Before the {'only' if len(K) == 1 else 'first'} kill, the champions that took part were, on average, level {E['level_us']} and about {E['gold_us']:,} gold on your side "
            f"({E['n_us']} champion{'' if E['n_us'] == 1 else 's'}) and level {E['level_them']} and about {E['gold_them']:,} gold on the enemy side ({E['n_them']}) "
            f"(interpolated). Judged on levels and gold alone, {phrase}.")
    dmg = F.get("damage") or []
    if dmg and (any(d["recorded"] for d in dmg) or any(d["window"] for d in dmg)):   # owner, 2026-11-15: your damage in each fight and your lane opponent's
        who = lambda d: f"you ({d['champion']})" if d["is_me"] else f"{d['champion']} (your lane opponent{'' if d['took_part'] else ', who took no part in this fight'})"
        txt = ("Damage to enemy champions. Recorded in this fight's kill events (the data keeps only the last seconds before each death, so damage to "
               "champions that survived is mostly missing): " + ", ".join(f"{who(d)} {d['recorded']:,}" for d in dmg) + ".")
        win = [d for d in dmg if d["window"]]
        if win:
            a, b = win[0]["window"][:2]
            txt += (f" From the minute snapshots, between minute {a} and minute {b} (whole minutes, so this can include damage dealt outside this fight): "
                    + ", ".join(f"{'you' if d['is_me'] else d['champion']} {d['window'][2]:,}" for d in win) + ".")
        add("fight_damage", "ctx", 4, txt)
    nif = F.get("not_in_fight") or []
    if nif:   # owner, 2026-11-16: was the missing teammate dead or alive? (a dead teammate is not "late")
        def one(x):
            who = f"{x['champion']} ({ROLE_LABEL.get(x['role'], 'unknown role')})"
            if x["killed_s_before"] is not None:
                return f"{who}, last killed {x['killed_s_before']} second{'' if x['killed_s_before'] == 1 else 's'} before the {'only' if len(K) == 1 else 'first'} kill (a champion stays dead for a while after dying, so this one may still have been dead)"
            return f"{who}, no death in the {facts['params'].get('dead_look_s', 90)} seconds before" + (f", about {x['dist']:,} map units from the fight" if x["dist"] is not None else "")
        parts_n = []
        for sd, label in (("us", "your side"), ("them", "the enemy side")):
            xs = [one(x) for x in nif if x["side"] == sd]
            if xs:
                parts_n.append(f"{label}: " + "; ".join(xs))
        add("not_in_fight", "ctx", 4, "Champions that did not take part in this fight (positions are interpolated between minute snapshots), " + "; ".join(parts_n) + ".")
    ow = F.get("objectives_window") or []
    if ow:
        def o1(o):
            when = f"{abs(o['dt_s'])} second{'' if abs(o['dt_s']) == 1 else 's'} {'after' if o['dt_s'] >= 0 else 'before'} the {'only' if len(K) == 1 else 'first'} kill"
            return f"{'your team' if o['mine'] else 'the enemy team'} took the {o['name']} {when}"
        add("objectives_window", "ctx", 4, "Objectives taken close to this fight in time (the data does not say where the fight was relative to them): " + "; ".join(o1(o) for o in ow) + ".")
    why = forced_reason(F)
    if why:   # owner, 2026-11-17: a fight that could not reasonably be skipped
        lost = [x for x in (F.get("structures_lost") or [])]
        bits = []
        if (F.get("fight_zone") or {}).get("kind") == "base" and F["fight_zone"].get("side") == "own":
            bits.append("the fight was in your own base area")
        for x in sorted(lost, key=lambda x: abs(x["dt_s"])):
            bits.append(f"your team lost a{'n' if x['kind'] == 'inhibitor' else ''} {x['kind']} {abs(x['dt_s'])} second{'' if abs(x['dt_s']) == 1 else 's'} {'after' if x['dt_s'] >= 0 else 'before'} the {'only' if len(K) == 1 else 'first'} kill")
        add("defence", "ctx", 5, "This looks like a defence that could not reasonably be skipped: " + "; ".join(bits[:3]) + ".")
    out.sort(key=lambda r: THEMES.index(r["theme"]))
    items = []
    for n, r in enumerate(out, start=1):
        text = vocab.display(r["text"])
        items.append({"id": f"F{n}", "kind": r["kind"], "theme": r["theme"], "score": round(r["score"], 2), "text": text,
                      "numbers": sorted(set(_nums(text))), "names": sorted(vocab.find(text))})
    first = float(_m(K[0]["t_s"]))
    hints = [i["id"] for i in sorted((i for i in items if i["kind"] != "ctx"), key=lambda i: -i["score"])[:3]]
    my_role = facts["match"].get("role")
    role_txt = f" ({ROLE_LABEL[my_role]})" if my_role in ROLE_LABEL else ""
    kill_word = "only kill" if len(K) == 1 else "first kill"
    tp = F.get("took_part") or {"us": [], "them": []}
    n_us, n_them = len(tp["us"]), len(tp["them"])
    shape = "" if not (n_us or n_them) else " It looks like a duel." if n_us == 1 and n_them == 1 else " It looks like a small fight." if max(n_us, n_them) <= 3 else " It looks like a team fight."
    return {"context": f"A fight whose {kill_word} came at minute {_m(K[0]['t_s'])}; you played {vocab.display(me)}{role_txt}. By kills, {OUTCOME_WORDS[F['outcome']]}.{shape}",
            "outcome": F["outcome"], "forced": bool(why), "edge": ({"side": F["edge"]["side"], "strength": F["edge"]["strength"], "n_us": F["edge"]["n_us"], "n_them": F["edge"]["n_them"]} if F.get("edge") else None),
            "died": F["died"], "involved": F["involved"], "far": bool(not F["involved"] and F["me_dist"] is not None and F["me_dist"] > R),
            "lane_opp_took_part": F.get("lane_opp_took_part"), "ctx_numbers": sorted({first, float(round(first))}), "ctx_names": [vocab.display(me)], "items": items, "hints": hints}


def sheet_text(sheet):
    lines = ["FIGHT: " + sheet["context"], "", "FACTS:"]
    lines += [f"  {i['id']} [{LABELS[i['kind']]}]: {i['text']}" for i in sheet["items"]]
    if sheet["hints"]:
        lines += ["", "HINTS (what the rules think matters most, most important first; you may choose differently): " + ", ".join(sheet["hints"])]
    return "\n".join(lines)
