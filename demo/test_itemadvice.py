"""Tests for itemadvice.py (lookup, facts, rules, panel rows). Tables are built in memory from synthetic rows; no files."""
import pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import itemadvice, itemtable, testkit
from fixture_items import row, side


def player(**kw):
    """The coached player's row (itemrows format)."""
    return row(0, **kw)


def tables_for(rows):
    return itemtable.build(rows)


SUSTAIN = side(40, 1, opp_lifesteal=1, antiheal_early=1, antiheal_min=12.0) + side(40, 0, opp_lifesteal=1, antiheal_early=0)
PHYS = side(40, 1, dmg="physical", armor_early=1, boots_type="armor") + side(40, 0, dmg="physical", armor_early=0, boots_type="mr")
RANGED = side(40, 1, opp_ranged=1, boots_early=1) + side(40, 0, opp_ranged=1, boots_early=0)


def test_sustain_facts_use_tier_one_when_the_cell_exists():
    f = {}
    itemadvice.attach(f, player(opp_lifesteal=1, opp_heal=14156, antiheal_early=0, antiheal_min=""), tables_for(SUSTAIN))
    s = f["itemadvice"]["sustain"]
    assert (s["tier"], s["win_pct"], s["lose_pct"], s["n"], s["opp_heal"], s["early"], s["mine_min"]) == (1, 100, 0, 80, 14156, False, None)
    assert s["scope"] == "Garen top games" and f["itemadvice"]["order_n"] == 3


def test_tier_two_is_used_when_the_champion_has_no_cell():
    f = {}
    itemadvice.attach(f, player(champion="Darius", opp_lifesteal=1, opp_heal=9000, antiheal_early=1, antiheal_min=11.5), tables_for(SUSTAIN))
    s = f["itemadvice"]["sustain"]
    assert (s["tier"], s["scope"], s["early"], s["mine_min"]) == (2, "top games with any champion", True, 11.5)


def test_a_mixed_damage_mismatch_is_shown_as_a_labelled_observation_and_every_game_lists_what_was_checked():
    f = {}
    itemadvice.attach(f, player(dmg="mixed", phys_pct=31, magic_pct=58, boots_type="armor", armor_items=1, mr_items=0, opp_heal=100), tables_for(SUSTAIN))
    ia = f["itemadvice"]
    obs = [r for r in ia["rows"] if r["kind"] == "observation"]
    assert len(obs) == 1 and "not from winner data" in obs[0]["winners"] and "58% of the enemy team's damage was magic" in obs[0]["situation"]
    assert len(ia["checked"]) == 5 and ia["checked"][0].startswith("Enemy damage: 31% physical, 58% magic (mixed")
    g = {}
    itemadvice.attach(g, player(dmg="mixed", phys_pct=31, magic_pct=58, boots_type="mr", armor_items=1, mr_items=1, opp_heal=100), tables_for(SUSTAIN))
    assert not [r for r in g["itemadvice"]["rows"] if r["kind"] == "observation"]       # magic resist boots: no mismatch to point out


def test_common_row_lists_what_winners_built_against_the_same_damage_lean():
    rows = side(40, 1, phys_pct=30, magic_pct=58, done_items="Alpha|Beta", boots_type="mr") + side(40, 0, phys_pct=30, magic_pct=58, done_items="Alpha", boots_type="armor")
    f = {}
    itemadvice.attach(f, player(phys_pct=31, magic_pct=58, dmg="mixed", done_items="Alpha|Delta", boots_type="armor", opp_heal=100), tables_for(rows))
    r = [x for x in f["itemadvice"]["rows"] if x["kind"] == "common"]
    assert len(r) == 1 and "Alpha (100% of winners)" in r[0]["mine"] and "Delta (not among the 2 most common)" in r[0]["mine"]
    assert "80 games" in r[0]["winners"] and "100% of winners and 0% of losers had magic resist boots" in r[0]["winners"] and "Alpha 100%, Beta 100%" in r[0]["winners"]
    g = {}
    itemadvice.attach(g, player(phys_pct=45, magic_pct=45, opp_heal=100), tables_for(rows))
    r2 = [x for x in g["itemadvice"]["rows"] if x["kind"] == "common"]                    # no lean: the plain reference build over any enemy damage mix instead
    assert len(r2) == 1 and r2[0]["situation"].startswith("Any enemy damage mix (no single damage type reached 50%") and "boots" not in r2[0]["winners"]
    assert [s["item"] for s in g["itemadvice"]["view"]["suggested"]] == ["Alpha", "Beta"] and g["itemadvice"]["view"]["boots"] is None
    assert g["itemadvice"]["view"]["title"] == "Garen winners (any enemy damage mix)"


def test_a_measure_where_losers_do_it_more_gives_no_advice():
    rev = side(40, 1, opp_lifesteal=1, antiheal_early=0) + side(40, 0, opp_lifesteal=1, antiheal_early=1)
    f = {}
    itemadvice.attach(f, player(opp_lifesteal=1, opp_heal=9000), tables_for(rev))
    assert "sustain" not in f["itemadvice"]


def test_no_situation_or_no_table_leaves_the_facts_alone():
    f = {}
    itemadvice.attach(f, player(opp_heal=100), tables_for(SUSTAIN))      # the synthetic rows all heal 1,000 = their 75th percentile, so a default player would count as healing
    assert f["itemadvice"].get("sustain") is None and [r for r in f["itemadvice"]["rows"] if r["kind"] != "common"] == []
    g = {}
    real = itemadvice.PATH
    itemadvice.use(HERE / "no_such_table.json")      # no table file on this machine: no advice, no crash (the real file exists once Task 3 has run)
    try:
        assert itemadvice.attach(g, player(opp_lifesteal=1), None) is g and "itemadvice" not in g
    finally:
        itemadvice.use(real)
    assert itemadvice.attach({}, None, tables_for(SUSTAIN)) == {}


def test_resist_facts_name_the_matching_item_type():
    f = {}
    itemadvice.attach(f, player(dmg="physical", phys_pct=72, magic_pct=28, armor_early=0), tables_for(PHYS))
    r = f["itemadvice"]["resist"]
    assert (r["dmg_label"], r["resist_name"], r["enemy_pct"], r["win_pct"], r["lose_pct"], r["early"]) == ("physical", "armor", 72, 100, 0, False)


def test_boots_facts_choose_the_larger_gap_and_label_the_choice():
    rows = RANGED + side(40, 1, dmg="physical", boots_type="armor") + side(40, 0, dmg="physical", boots_type="mr")
    f = {}
    itemadvice.attach(f, player(opp_ranged=1, dmg="physical", boots_early=0, boots_type="other"), tables_for(rows))
    b = f["itemadvice"]["boots"]
    assert b["kind"] in ("early", "type") and b["win_pct"] - b["lose_pct"] >= 15 and b["mine_label"] == "boots without resistances"
    only_early = {}
    itemadvice.attach(only_early, player(opp_ranged=1, boots_early=0, boots_type="none"), tables_for(RANGED))
    assert only_early["itemadvice"]["boots"] == dict(only_early["itemadvice"]["boots"], kind="early", shape="ranged", mine_label="no boots", mine_early=False)


def test_mismatch_and_rare_item_facts():
    rows = side(40, 1, opp_lifesteal=1, done_items="Alpha") + side(40, 0, opp_lifesteal=1, done_items="Gamma")
    f = {}
    itemadvice.attach(f, player(opp_lifesteal=1, dmg="magic", magic_pct=70, armor_items=2, mr_items=0, done_items="Gamma|Delta"), tables_for(rows))
    m, r = f["itemadvice"]["mismatch"], f["itemadvice"]["rare"]
    assert (m["n_wrong"], m["wrong_name"], m["right_name"], m["dmg_label"], m["enemy_pct"]) == (2, "armor", "magic resist", "magic", 70)
    assert (r["item"], r["win_pct"], r["lose_pct"], r["n"], r["when"]) == ("Gamma", 0, 100, 80, "against a healing lane opponent")


def test_panel_rows_describe_what_was_found():
    f = {}
    itemadvice.attach(f, player(opp_lifesteal=1, opp_heal=14156, antiheal_early=0), tables_for(SUSTAIN))
    rows = [r for r in f["itemadvice"]["rows"] if r["kind"] != "common"]       # the plain reference-build row is not a finding
    assert len(rows) == 1 and rows[0]["kind"] == "sustain"
    assert "14,156" in rows[0]["situation"] and "no anti-heal" in rows[0]["mine"] and "100% of winners" in rows[0]["winners"] and "association" in rows[0]["winners"]


import engine


FACTS = {"lane_opponent": {"champion": "Zed"}, "items": {"me": {"boots_min": 6.1}}}


def facts_for(rows, **kw):
    f = dict(FACTS)
    itemadvice.attach(f, player(**kw), tables_for(rows))
    return f


def themes(f):
    return {i["theme"]: i for i in itemadvice.insights(f)}


def test_sustain_rules_cover_never_late_and_early():
    never = themes(facts_for(SUSTAIN, opp_lifesteal=1, opp_heal=14156, antiheal_early=0))["item_sustain"]
    assert never["kind"] == "tip" and never["title"] and "You did not buy one" in never["text"]
    late = themes(facts_for(SUSTAIN, opp_lifesteal=1, opp_heal=14156, antiheal_early=0, antiheal_min=21.5))["item_sustain"]
    assert late["kind"] == "tip" and "{itemadvice.sustain.mine_min}" in late["text"]
    early = themes(facts_for(SUSTAIN, opp_lifesteal=1, opp_heal=14156, antiheal_early=1, antiheal_min=12.0))["item_sustain"]
    assert early["kind"] == "good" and early["score"] < never["score"]


def test_every_rule_text_resolves_and_has_no_literal_digit():
    cases = [facts_for(SUSTAIN, opp_lifesteal=1, opp_heal=14156, antiheal_early=0),
             facts_for(PHYS, dmg="physical", phys_pct=72, armor_early=0),
             facts_for(RANGED, opp_ranged=1, boots_early=0, boots_type="none"),
             facts_for(side(40, 1, opp_lifesteal=1, done_items="Alpha") + side(40, 0, opp_lifesteal=1, done_items="Gamma"),
                       opp_lifesteal=1, dmg="magic", magic_pct=70, armor_items=2, mr_items=0, done_items="Gamma")]
    seen = set()
    for f in cases:
        for ins in itemadvice.insights(f):
            used = []
            text = engine.fill(ins["text"], f, used)        # raises on a literal digit or an unresolved placeholder
            assert used and "{" not in text
            seen.add(ins["theme"])
    assert seen == set(itemadvice.THEMES)


def test_boots_rule_handles_a_player_with_no_boots():
    f = facts_for(RANGED, opp_ranged=1, boots_early=0, boots_type="none")
    f["items"]["me"]["boots_min"] = None
    ins = themes(f)["item_boots"]
    assert "You did not buy boots" in ins["text"] and "items.me.boots_min" not in ins["text"]


def test_a_player_without_data_backed_advice_gets_no_insights():
    assert itemadvice.insights({"itemadvice": {"rows": [], "order_n": 3}}) == [] and itemadvice.insights({}) == []


def test_item_themes_are_classified_as_item_findings():
    assert set(itemadvice.THEMES) <= set(engine.ITEM_THEMES)


def test_a_kayn_row_gets_the_form_comparison_row():
    ra = side(40, 1, champion="Kayn", role="JUNGLE", form="Rhaast", transform_min=10.0, done_items="Alpha", phys_pct=30, magic_pct=60) + side(30, 0, champion="Kayn", role="JUNGLE", form="Rhaast", transform_min=12.0, done_items="Beta", phys_pct=30, magic_pct=60)
    sa = side(40, 1, champion="Kayn", role="JUNGLE", form="Shadow Assassin", transform_min=14.0, done_items="Gamma", phys_pct=30, magic_pct=60) + side(30, 0, champion="Kayn", role="JUNGLE", form="Shadow Assassin", transform_min=16.0, done_items="Delta", phys_pct=30, magic_pct=60)
    f = {}
    itemadvice.attach(f, row(0, champion="Kayn", role="JUNGLE", form="Rhaast", transform_min=10.3, phys_pct=31, magic_pct=58, opp_heal=100, done_items="Alpha"), tables_for(ra + sa))
    r = [x for x in f["itemadvice"]["rows"] if x["kind"] == "form"]
    assert len(r) == 1 and r[0]["situation"] == "You played Kayn as Rhaast, transformed at minute 10.3" and r[0]["mine"] == "Rhaast (red)"
    w = r[0]["winners"]
    assert "Rhaast 70 games, 57% won" in w and "Shadow Assassin 70 games, 57% won" in w and "Winners as Shadow Assassin: Gamma 100%" in w and "Against magic-leaning teams like yours" in w and "not proof" in w
    g = {}
    itemadvice.attach(g, row(0, champion="Ahri", opp_heal=100), tables_for(ra + sa))
    assert not [x for x in g["itemadvice"]["rows"] if x["kind"] == "form"]


def test_the_picture_view_lists_winners_items_and_what_the_player_built():
    rows = side(40, 1, champion="Kayn", role="JUNGLE", form="Rhaast", transform_min=10.0, done_items="Alpha", phys_pct=30, magic_pct=60, boots_type="mr") + side(30, 0, champion="Kayn", role="JUNGLE", form="Rhaast", transform_min=12.0, done_items="Beta", phys_pct=30, magic_pct=60)
    sa = side(40, 1, champion="Kayn", role="JUNGLE", form="Shadow Assassin", transform_min=14.0, done_items="Gamma", phys_pct=30, magic_pct=60) + side(30, 0, champion="Kayn", role="JUNGLE", form="Shadow Assassin", transform_min=16.0, done_items="Delta", phys_pct=30, magic_pct=60)
    f = {}
    itemadvice.attach(f, row(0, champion="Kayn", role="JUNGLE", form="Rhaast", transform_min=10.3, phys_pct=31, magic_pct=58, opp_heal=100, done_items="Alpha|Zed", boots_type="armor"), tables_for(rows + sa))
    v = f["itemadvice"]["view"]
    assert v["n"] == 70 and v["suggested"] == [{"item": "Alpha", "pct": 100, "have": True}]
    assert v["boots"] == {"item": "Mercury's Treads", "label": "Magic resist boots", "pct": 100, "have": False} and v["yours"] == ["Alpha", "Zed"] and v["yours_boots"] == "armor"
    assert set(v["forms"]) == {"Rhaast", "Shadow Assassin"} and v["mine_form"] == "Rhaast" and v["win_pct"]["Rhaast"] == 57
    names = itemadvice.view_item_names(v)
    assert {"Alpha", "Zed", "Mercury's Treads", "Plated Steelcaps", "Gamma"} <= set(names)
    g = {}
    itemadvice.attach(g, row(0, opp_heal=100), tables_for(rows + sa))
    assert "view" not in g["itemadvice"] and itemadvice.view_item_names(None) == []


testkit.run(globals())
