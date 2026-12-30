"""Item advice for one coached player (spec docs/superpowers/specs/2026-11-18-item-advice-design.md).

attach(f, row, tables) puts the numbers for the rules and the page panel into f["itemadvice"]; insights(f) (Task 5) turns them into findings.
`row` is the player's itemrows row; `tables` is the dict of itemtable.build / demo/rulebook/tables/v1/itemadvice.json.
Nothing is invented: a situation with no table cell that shows winners doing MORE of something than losers gives no advice.
All claims are associations in our ranked sample, not proof."""
import json, pathlib
import itemrows, itemtable
from baseline_lookup import ROLE_NAME

HERE = pathlib.Path(__file__).parent
PATH = HERE / "rulebook" / "tables" / "v1" / "itemadvice.json"
THEMES = ("item_sustain", "item_resist", "item_boots", "item_mismatch", "item_rare")
BOOTS_LABEL = {"armor": "armor boots", "mr": "magic resist boots", "other": "boots without resistances", "basic": "only the basic boots", "none": "no boots"}
WHEN = {"sustain": "against a healing lane opponent", "physical": "against mostly physical damage", "magic": "against mostly magic damage",
        "ranged": "against a ranged lane opponent", "melee": "against a melee lane opponent"}
_data = None


def use(path):
    """Switch the table file (tests)."""
    global PATH, _data
    PATH, _data = pathlib.Path(path), None


def data():
    """The table, or None when the file does not exist (a machine without it simply gets no item advice)."""
    global _data
    if _data is None and PATH.exists():
        _data = json.loads(PATH.read_text(encoding="utf-8"))
    return _data


def _scope(tier, row):
    role = ROLE_NAME.get(row["role"], row["role"].lower())
    return f"{itemtable.champ_label(row)} {role} games" if tier == 1 else f"{role} games with any champion"


def _cells(tables, sit, row):
    """[(tier, cell)] in lookup order: tier 1 (champion and role), then tier 2 (role)."""
    t = tables["tables"].get(sit) or {}
    out = []
    k1 = itemtable.KEYS["1"](row)
    if k1 in t.get("1", {}):
        out.append((1, t["1"][k1]))
    if row["role"] in t.get("2", {}):
        out.append((2, t["2"][row["role"]]))
    return out


def best_measure(tables, sit, row, measure):
    """(tier, cell, {'w','l'}) for the first tier whose cell has `measure` with winners ABOVE losers, else None."""
    for tier, cell in _cells(tables, sit, row):
        m = cell["m"].get(measure)
        if m and m["w"] > m["l"]:
            return tier, cell, m
    return None


def _i(v):
    return None if v in ("", None) else int(float(v))


def attach(f, row, tables=None):
    tables = tables if tables is not None else data()
    if not row or not tables:
        return f
    th = tables["meta"]["thresholds"]
    ia = {"order_n": itemrows.ORDER_N, "rows": []}
    sits = [s for s in itemtable.MEASURES if itemtable.in_situation(s, row, th)]

    def base(tier, cell, m):
        return {"tier": tier, "scope": _scope(tier, row), "n": cell["nw"] + cell["nl"], "win_pct": m["w"], "lose_pct": m["l"]}

    if "sustain" in sits and (hit := best_measure(tables, "sustain", row, "antiheal_early")):
        tier, cell, m = hit
        mine = row["antiheal_min"] if row["antiheal_min"] != "" else None
        ia["sustain"] = dict(base(tier, cell, m), opp_heal=_i(row["opp_heal"]) or 0, early=bool(int(row["antiheal_early"])), mine_min=mine)
        ia["rows"].append({"kind": "sustain", "situation": f"Your lane opponent healed {(_i(row['opp_heal']) or 0):,} over the game",
                           "mine": ("no anti-heal item" if mine is None else f"anti-heal at minute {mine}") + (", within your first completed items" if ia["sustain"]["early"] else ""),
                           "winners": f"{m['w']}% of winners vs {m['l']}% of losers had anti-heal within their first {itemrows.ORDER_N} completed items ({ia['sustain']['n']} {ia['sustain']['scope']}; an association, not proof)"})

    for sit, key, name, other in (("physical", "armor_early", "armor", "magic resist"), ("magic", "mr_early", "magic resist", "armor")):
        if sit in sits and (hit := best_measure(tables, sit, row, key)):
            tier, cell, m = hit
            pct = row["phys_pct"] if sit == "physical" else row["magic_pct"]
            ia["resist"] = dict(base(tier, cell, m), dmg_label=sit, resist_name=name, enemy_pct=_i(pct), early=bool(int(row[key])))
            ia["rows"].append({"kind": "resist", "situation": f"{_i(pct)}% of the enemy team's damage was {sit}",
                               "mine": f"{name} item within your first {itemrows.ORDER_N} completed items: " + ("yes" if ia["resist"]["early"] else "no"),
                               "winners": f"{m['w']}% of winners vs {m['l']}% of losers had {name} within their first {itemrows.ORDER_N} completed items ({ia['resist']['n']} {ia['resist']['scope']}; an association, not proof)"})
            break

    cands = []
    for sit in ("ranged", "melee"):
        if sit in sits:
            for measure in ("boots_early", "boots_armor", "boots_mr"):
                if hit := best_measure(tables, sit, row, measure):
                    cands.append((hit[2]["w"] - hit[2]["l"], sit, measure, hit))
    for sit in ("physical", "magic"):
        if sit in sits:
            measure = "boots_armor" if sit == "physical" else "boots_mr"
            if hit := best_measure(tables, sit, row, measure):
                cands.append((hit[2]["w"] - hit[2]["l"], sit, measure, hit))
    if cands:
        gap, sit, measure, (tier, cell, m) = max(cands, key=lambda c: c[0])
        kind = "early" if measure == "boots_early" else "type"
        label = {"boots_armor": "armor boots", "boots_mr": "magic resist boots", "boots_early": "boots before their first completed item"}[measure]
        ia["boots"] = dict(base(tier, cell, m), kind=kind, shape=sit if sit in ("ranged", "melee") else "", why=WHEN[sit].replace("against ", ""), label=label,
                           mine_label=BOOTS_LABEL[row["boots_type"]], mine_early=bool(int(row["boots_early"])))
        ia["rows"].append({"kind": "boots", "situation": WHEN[sit].replace("against ", "").capitalize(),
                           "mine": BOOTS_LABEL[row["boots_type"]] + ("; bought before your first completed item" if ia["boots"]["mine_early"] else ""),
                           "winners": f"{m['w']}% of winners vs {m['l']}% of losers chose {label} ({ia['boots']['n']} {ia['boots']['scope']}; an association, not proof)"})

    for dmg, wrong_key, wrong_name, right_name, pct_key in (("physical", "mr_items", "magic resist", "armor", "phys_pct"), ("magic", "armor_items", "armor", "magic resist", "magic_pct")):
        other = "armor_items" if wrong_key == "mr_items" else "mr_items"
        if row["dmg"] == dmg and int(row[wrong_key]) >= 2 and int(row[other]) == 0:
            ia["mismatch"] = {"n_wrong": int(row[wrong_key]), "wrong_name": wrong_name, "right_name": right_name, "dmg_label": dmg, "enemy_pct": _i(row[pct_key])}
            ia["rows"].append({"kind": "mismatch", "situation": f"{_i(row[pct_key])}% of the enemy team's damage was {dmg}",
                               "mine": f"{int(row[wrong_key])} {wrong_name} items and none with {right_name}", "winners": "resistances only help against the damage type they match"})

    mine_items = set(filter(None, str(row["done_items"]).split("|")))
    rare = None
    for sit in sits:
        for tier, cell in _cells(tables, sit, row):
            if tier != 1:
                continue
            for item, v in cell["items"]["rare"].items():
                if item in mine_items and (rare is None or v["l"] - v["w"] > rare["lose_pct"] - rare["win_pct"]):
                    rare = {"item": item, "win_pct": v["w"], "lose_pct": v["l"], "n": cell["nw"] + cell["nl"], "scope": _scope(1, row), "when": WHEN[sit]}
    if rare:
        ia["rare"] = rare
        ia["rows"].append({"kind": "rare", "situation": rare["when"].replace("against ", "").capitalize(), "mine": f"you completed {rare['item']}",
                           "winners": f"{rare['win_pct']}% of winners vs {rare['lose_pct']}% of losers built it ({rare['n']} {rare['scope']}; an association, not proof)"})
    # Champions with two forms (Kayn: Rhaast, red, and Shadow Assassin, blue): how the two forms compare in the data and which one the player played.
    fm = ((tables.get("forms") or {}).get(row["champion"]) or {}).get(row["role"])
    if fm and row.get("form") in fm:
        mine_f = row["form"]
        other_f = next(k for k in fm if k != mine_f)
        a, b = fm[mine_f], fm[other_f]
        lean_f = itemtable.lean_of(row)
        tm = row.get("transform_min")
        pieces = [f"{row['champion']} {ROLE_NAME.get(row['role'], row['role'].lower())} games: {mine_f} {a['n']} games, {a['win_pct']}% won, median transform at minute {a['transform_median']}; "
                  f"{other_f} {b['n']} games, {b['win_pct']}% won, median transform at minute {b['transform_median']}."]
        if a["top"]:
            pieces.append(f"Winners as {mine_f} most often completed " + ", ".join(f"{x['item']} {x['w']}%" for x in a["top"]) + ".")
        if b["top"]:
            pieces.append(f"Winners as {other_f}: " + ", ".join(f"{x['item']} {x['w']}%" for x in b["top"]) + ".")
        if lean_f and lean_f in a["vs"] and lean_f in b["vs"]:
            pieces.append(f"Against {lean_f}-leaning teams like yours: {mine_f} won {a['vs'][lean_f]['win_pct']}% of {a['vs'][lean_f]['n']} games, {other_f} {b['vs'][lean_f]['win_pct']}% of {b['vs'][lean_f]['n']}.")
        pieces.append("Players pick a form for the game they expect, so this is an association, not proof that one form is better.")
        ia["form"] = {"mine": mine_f, "other": other_f}
        ia["rows"].append({"kind": "form", "situation": f"You played {row['champion']} as {mine_f}" + (f", transformed at minute {tm}" if tm not in ("", None) else ""),
                           "mine": mine_f + (" (red)" if mine_f == "Rhaast" else " (blue)" if mine_f == "Shadow Assassin" else ""), "winners": " ".join(pieces)})
    # What winners of this champion and role built when the enemy team leaned to the same damage type (descriptive reference, no winner-loser gap needed).
    lean = itemtable.lean_of(row)
    cell = ((tables.get("common") or {}).get(lean) or {}).get(itemtable.KEYS["1"](row)) if lean else None
    if cell:
        pct = _i(row["magic_pct"] if lean == "magic" else row["phys_pct"])
        mine_items = [x for x in str(row["done_items"]).split("|") if x]
        share = {t["item"]: t["w"] for t in cell["top"]}
        mine = ", ".join(f"{x} ({share[x]}% of winners)" if x in share else f"{x} (not among the {len(cell['top'])} most common)" for x in mine_items) or "no completed items"
        top = ", ".join(f"{t['item']} {t['w']}%" for t in cell["top"])
        boots_kind = "mr" if lean == "magic" else "armor"
        boots_name = "magic resist boots" if lean == "magic" else "armor boots"
        ia["common"] = {"lean": lean, "n": cell["nw"] + cell["nl"], "nw": cell["nw"]}
        ia["rows"].append({"kind": "common", "situation": f"Enemy damage leaned {lean} ({pct}%)", "mine": f"{BOOTS_LABEL[row['boots_type']]}; completed: {mine}",
                           "winners": f"{itemtable.champ_label(row)} {ROLE_NAME.get(row['role'], row['role'].lower())} winners in {cell['nw'] + cell['nl']} games against {lean}-leaning teams ({cell['nw']} wins) most often completed: {top}; "
                                      f"{cell['boots_w'][boots_kind]}% of winners and {cell['boots_l'][boots_kind]}% of losers had {boots_name}. Winners and losers often built alike; a reference, not proof."})
    # No lean cell (mixed enemy damage, or too few games with this lean): the plain reference build of the champion and role over all enemy damage mixes.
    allcell = ((tables.get("common") or {}).get("all") or {}).get(itemtable.KEYS["1"](row)) if not cell else None
    if allcell:
        mine_items = [x for x in str(row["done_items"]).split("|") if x]
        share = {t["item"]: t["w"] for t in allcell["top"]}
        mine = ", ".join(f"{x} ({share[x]}% of winners)" if x in share else f"{x} (not among the {len(allcell['top'])} most common)" for x in mine_items) or "no completed items"
        top = ", ".join(f"{t['item']} {t['w']}%" for t in allcell["top"])
        why = "no single damage type reached 50% of the enemy's damage" if not lean else f"too few {lean}-leaning games for this champion"
        ia["common"] = {"lean": None, "n": allcell["nw"] + allcell["nl"], "nw": allcell["nw"]}
        ia["rows"].append({"kind": "common", "situation": f"Any enemy damage mix ({why})", "mine": f"{BOOTS_LABEL[row['boots_type']]}; completed: {mine}",
                           "winners": f"{itemtable.champ_label(row)} {ROLE_NAME.get(row['role'], row['role'].lower())} winners in {allcell['nw'] + allcell['nl']} games ({allcell['nw']} wins) most often completed: {top}. "
                                      "Winners and losers often built alike; a reference, not proof."})
    # A plain-logic observation, NOT from the winner data: the enemy's damage leaned one way (at least 50% but under the 60% of a data-backed case)
    # and the player's boots and resist items were all of the other kind. Labelled as such on the page; it never reaches the model.
    if "resist" not in ia and "mismatch" not in ia:
        ph, mg = _i(row["phys_pct"]) or 0, _i(row["magic_pct"]) or 0
        if mg >= 50 and mg > ph:
            lean, lean_pct, other_pct = "magic", mg, ph
            right, wrong, right_items, wrong_items, wrong_boots = "magic resist", "armor", int(row["mr_items"]), int(row["armor_items"]), "armor"
        elif ph >= 50 and ph > mg:
            lean, lean_pct, other_pct = "physical", ph, mg
            right, wrong, right_items, wrong_items, wrong_boots = "armor", "magic resist", int(row["armor_items"]), int(row["mr_items"]), "mr"
        else:
            lean = None
        if lean and row["boots_type"] == wrong_boots and wrong_items >= 1 and right_items == 0:
            ia["rows"].append({"kind": "observation", "situation": f"{lean_pct}% of the enemy team's damage was {lean} and {other_pct}% the other kind (mixed, so no winner data applies)",
                               "mine": f"{BOOTS_LABEL[row['boots_type']]} and {wrong_items} {wrong} item(s), no {right} item",
                               "winners": f"Observation, not from winner data: {right} only helps against {lean} damage. A {right} item or boots may have been worth considering here."})
    # What was checked, shown even when nothing passed the data rule, so the page can say why there is no advice.
    cells = sum(1 for s in sits for _ in _cells(tables, s, row))
    p75 = th["heal_p75"].get(row["role"])
    ia["checked"] = [
        f"Enemy damage: {_i(row['phys_pct'])}% physical, {_i(row['magic_pct'])}% magic" + (" (mixed: neither reaches 60%)" if row["dmg"] == "mixed" else ""),
        f"Lane opponent ({row['opp'] or 'none found'}) healed {(_i(row['opp_heal']) or 0):,}" + (f"; the 75th percentile for this role is {int(p75):,}" if p75 else "") + (" and had a lifesteal item" if str(row["opp_lifesteal"]) == "1" else ""),
        "Lane opponent range: " + ("ranged" if str(row["opp_ranged"]) == "1" else "melee" if str(row["opp_ranged"]) == "0" else "unknown"),
        f"Your build: {BOOTS_LABEL[row['boots_type']]}; anti-heal " + ("none" if row["antiheal_min"] == "" else f"at minute {row['antiheal_min']}") + f"; {int(row['armor_items'])} armor item(s), {int(row['mr_items'])} magic resist item(s)",
        f"Winner-vs-loser table cells with a clear signal for {itemtable.champ_label(row)} in these situations: " + ("none" if not cells else str(cells)) + " (a cell needs 30 winners, 30 losers and a 15-point gap)",
    ]
    # The picture view for the page: what winners of this champion (and form) built in this situation next to what the player built. Items only, minimal text.
    if cell or allcell or ia.get("form"):
        have = [x for x in str(row["done_items"]).split("|") if x]
        view = {"title": "", "n": 0, "suggested": [], "boots": None, "yours": have, "yours_boots": row["boots_type"], "forms": None, "mine_form": row.get("form") or ""}
        if allcell:
            view["title"] = f"{itemtable.champ_label(row)} winners (any enemy damage mix)"
            view["n"] = allcell["nw"] + allcell["nl"]
            view["suggested"] = [{"item": t["item"], "pct": t["w"], "have": t["item"] in have} for t in allcell["top"]]
        if cell:
            boots_kind, boots_item = ("mr", "Mercury's Treads") if lean == "magic" else ("armor", "Plated Steelcaps")
            view["title"] = f"{itemtable.champ_label(row)} winners when the enemy's damage leaned {lean} ({_i(row['magic_pct'] if lean == 'magic' else row['phys_pct'])}% in your game)"
            view["n"] = cell["nw"] + cell["nl"]
            view["suggested"] = [{"item": t["item"], "pct": t["w"], "have": t["item"] in have} for t in cell["top"]]
            view["boots"] = {"item": boots_item, "label": ("Magic resist boots" if lean == "magic" else "Armor boots"), "pct": cell["boots_w"][boots_kind], "have": row["boots_type"] == boots_kind}
        if ia.get("form"):
            view["forms"] = {k: [{"item": t["item"], "pct": t["w"]} for t in v["top"]] for k, v in fm.items()}
            view["win_pct"] = {k: v["win_pct"] for k, v in fm.items()}
        ia["view"] = view
    f["itemadvice"] = ia
    return f


def view_item_names(view):
    """Every item name the picture view mentions (to fetch their pictures)."""
    if not view:
        return []
    names = [s["item"] for s in view["suggested"]] + list(view["yours"])
    if view.get("boots"):
        names.append(view["boots"]["item"])
    if view.get("yours_boots") == "armor":
        names.append("Plated Steelcaps")
    elif view.get("yours_boots") == "mr":
        names.append("Mercury's Treads")
    for lst in (view.get("forms") or {}).values():
        names += [t["item"] for t in lst]
    return names


def insights(f):
    """Findings (engine format: kind, theme, score, title, text). Texts hold {placeholders} only; engine.fill fails on a literal digit.
    Wording is hedged and says what the data shows (winners vs losers in our ranked sample), never an instruction."""
    IA = f.get("itemadvice") or {}
    out = []

    def add(kind, theme, score, text, title=None):
        out.append({"kind": kind, "theme": theme, "score": score, "title": title, "text": text})

    s = IA.get("sustain")
    if s:
        head = ("{lane_opponent.champion} healed for {itemadvice.sustain.opp_heal} this game. In {itemadvice.sustain.n} {itemadvice.sustain.scope} against a healing opponent, "
                "{itemadvice.sustain.win_pct}% of winners had an anti-heal item within their first {itemadvice.order_n} completed items, against {itemadvice.sustain.lose_pct}% of losers. ")
        if s["early"]:
            add("good", "item_sustain", 9, "{lane_opponent.champion} healed for {itemadvice.sustain.opp_heal} this game. You had an anti-heal item within your first {itemadvice.order_n} completed items, "
                "as {itemadvice.sustain.win_pct}% of winners did in {itemadvice.sustain.n} {itemadvice.sustain.scope} against a healing opponent (losers: {itemadvice.sustain.lose_pct}%).")
        elif s["mine_min"] is None:
            add("tip", "item_sustain", 11, head + "You did not buy one. This is an association in our ranked sample, not proof.", "Build anti-heal early against a healing opponent")
        else:
            add("tip", "item_sustain", 11, head + "You bought yours at minute {itemadvice.sustain.mine_min}, later than that. This is an association in our ranked sample, not proof.",
                "Build anti-heal early against a healing opponent")

    r = IA.get("resist")
    if r:
        head = ("{itemadvice.resist.enemy_pct}% of the enemy team's damage was {itemadvice.resist.dmg_label}. In {itemadvice.resist.n} {itemadvice.resist.scope} against such teams, "
                "{itemadvice.resist.win_pct}% of winners had an item with {itemadvice.resist.resist_name} within their first {itemadvice.order_n} completed items, against {itemadvice.resist.lose_pct}% of losers. ")
        if r["early"]:
            add("good", "item_resist", 6, head + "You had one within your first {itemadvice.order_n} completed items.")
        else:
            add("tip", "item_resist", 12, head + "You had none in your first {itemadvice.order_n}. This is an association in our ranked sample, not proof.", "Match your first items to the enemy's damage")

    b = IA.get("boots")
    if b:
        no_boots = (f.get("items") or {}).get("me", {}).get("boots_min") is None
        if b["kind"] == "early":
            head = ("Against a {itemadvice.boots.shape} lane opponent ({lane_opponent.champion}), {itemadvice.boots.win_pct}% of winners in {itemadvice.boots.n} {itemadvice.boots.scope} bought boots "
                    "before their first completed item, against {itemadvice.boots.lose_pct}% of losers. ")
            if no_boots:
                add("tip", "item_boots", 6, head + "You did not buy boots. This is an association in our ranked sample, not proof.", "Consider boots earlier in this matchup")
            elif b["mine_early"]:
                add("good", "item_boots", 4, head + "You bought yours at minute {items.me.boots_min}, before your first completed item.")
            else:
                add("tip", "item_boots", 6, head + "You bought yours at minute {items.me.boots_min}, after your first completed item. This is an association in our ranked sample, not proof.",
                    "Consider boots earlier in this matchup")
        else:
            head = ("Against {itemadvice.boots.why} in {itemadvice.boots.n} {itemadvice.boots.scope}, {itemadvice.boots.win_pct}% of winners chose {itemadvice.boots.label}, "
                    "against {itemadvice.boots.lose_pct}% of losers. ")
            if b["mine_label"] == b["label"]:
                add("good", "item_boots", 4, head + "You chose {itemadvice.boots.mine_label} too.")
            else:
                add("tip", "item_boots", 6, head + "You chose {itemadvice.boots.mine_label}. This is an association in our ranked sample, not proof.", "Consider your boots choice for this matchup")

    m = IA.get("mismatch")
    if m:
        add("tip", "item_mismatch", 13, "{itemadvice.mismatch.enemy_pct}% of the enemy team's damage was {itemadvice.mismatch.dmg_label}, but your build had {itemadvice.mismatch.n_wrong} items with "
            "{itemadvice.mismatch.wrong_name} and none with {itemadvice.mismatch.right_name}. Resistances only help against the damage type they match.", "Your resistances did not match the enemy's damage")

    rare = IA.get("rare")
    if rare:
        add("tip", "item_rare", 7, "You completed {itemadvice.rare.item}. In {itemadvice.rare.n} {itemadvice.rare.scope} {itemadvice.rare.when}, {itemadvice.rare.win_pct}% of winners built it, "
            "against {itemadvice.rare.lose_pct}% of losers. It may have been a weaker choice here, though this is only an association in our ranked sample.", "An item few winners built in this situation")
    return out
