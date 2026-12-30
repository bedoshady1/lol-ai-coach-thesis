"""Tests for itemtable.py (winners vs losers per situation). Synthetic rows only."""
import pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import itemtable, rankbands, testkit
from fixture_items import row, side


def test_heal_threshold_is_the_75th_percentile_per_role():
    rows = side(30, 1, opp_heal=1000) + side(10, 0, opp_heal=9000)
    assert itemtable.heal_thresholds(rows) == {"TOP": 3000.0}
    assert itemtable.heal_thresholds(side(3, 1)) == {}                      # fewer than 4 values: no threshold


def test_situations_follow_the_row_fields():
    th = {"heal_p75": {"TOP": 5000.0}}
    f = lambda s, **kw: itemtable.in_situation(s, row(1, **kw), th)
    assert f("sustain", opp_heal=6000) and f("sustain", opp_lifesteal=1) and not f("sustain", opp_heal=4000)
    assert f("physical", dmg="physical") and not f("physical", dmg="magic") and f("magic", dmg="magic")
    assert f("ranged", opp_ranged=1) and not f("ranged", opp_ranged=0) and f("melee", opp_ranged=0) and not f("melee", opp_ranged="")


def test_a_cell_needs_enough_winners_and_losers_and_a_big_enough_gap():
    rows = side(35, 1, opp_lifesteal=1, antiheal_early=1) + side(35, 0, opp_lifesteal=1, antiheal_early=0)
    t = itemtable.build(rows)["tables"]["sustain"]
    assert t["1"]["Garen|TOP"]["m"] == {"antiheal_early": {"w": 100, "l": 0}} and t["1"]["Garen|TOP"]["nw"] == 35
    assert t["2"]["TOP"]["m"]["antiheal_early"] == {"w": 100, "l": 0} and "items" not in t["2"]["TOP"]
    few = side(29, 1, opp_lifesteal=1, antiheal_early=1) + side(35, 0, opp_lifesteal=1)
    assert itemtable.build(few)["tables"]["sustain"]["1"] == {}              # 29 winners: no cell
    small = side(15, 1, opp_lifesteal=1, antiheal_early=1) + side(15, 0, opp_lifesteal=1) + side(15, 1, opp_lifesteal=1) + side(15, 0, opp_lifesteal=1, antiheal_early=1)
    assert itemtable.build(small)["tables"]["sustain"]["1"] == {}            # 50% against 50%: the gap is below 15 points


def test_item_shares_find_favoured_and_rare_items_at_tier_one_only():
    rows = side(40, 1, opp_lifesteal=1, done_items="Alpha|Beta") + side(40, 0, opp_lifesteal=1, done_items="Alpha|Gamma")
    cell = itemtable.build(rows)["tables"]["sustain"]["1"]["Garen|TOP"]
    assert cell["items"]["favoured"] == {"Beta": {"w": 100, "l": 0}}
    assert cell["items"]["rare"] == {"Gamma": {"w": 0, "l": 100}}
    assert "Alpha" not in cell["items"]["favoured"] and "Alpha" not in cell["items"]["rare"]


def test_boots_type_measures_and_report_numbers():
    rows = side(40, 1, dmg="physical", boots_type="armor") + side(40, 0, dmg="physical", boots_type="mr") + side(40, 1, dmg="magic") + side(40, 0, dmg="magic")
    res = itemtable.build(rows)
    assert res["tables"]["physical"]["2"]["TOP"]["m"]["boots_armor"] == {"w": 100, "l": 0}
    assert res["tables"]["magic"]["2"] == {}
    rep = res["meta"]["report"]["physical"]
    assert rep["rows_in_situation"] == 80 and rep["share_of_rows_pct"] == 50.0 and rep["rows_covered_pct"] == 100.0 and rep["levels"]["1"]["cells_seen"] == 1


def test_common_builds_list_the_winners_items_when_the_enemy_leaned_to_one_damage_type():
    rows = (side(40, 1, phys_pct=30, magic_pct=60, done_items="Alpha|Beta", boots_type="mr") + side(40, 0, phys_pct=30, magic_pct=60, done_items="Alpha|Gamma", boots_type="armor")
            + side(10, 1, phys_pct=60, magic_pct=30, done_items="Zed"))
    c = itemtable.build(rows)["common"]
    cell = c["magic"]["Garen|TOP"]
    assert (cell["nw"], cell["nl"]) == (40, 40) and cell["top"][0] == {"item": "Alpha", "w": 100, "l": 100} and cell["top"][1] == {"item": "Beta", "w": 100, "l": 0}
    assert cell["boots_w"]["mr"] == 100 and cell["boots_l"]["mr"] == 0 and cell["boots_l"]["armor"] == 100
    assert c["physical"] == {}                                           # only 10 winners and no losers: no cell
    assert (c["all"]["Garen|TOP"]["nw"], c["all"]["Garen|TOP"]["nl"]) == (50, 40)           # 'all' counts every game of the champion, whatever the enemy's damage mix
    assert itemtable.lean_of(row(1, phys_pct=45, magic_pct=45)) is None and itemtable.lean_of(row(1, phys_pct=60, magic_pct=30)) == "physical"


def test_a_table_holds_aggregates_only():
    res = itemtable.build(side(40, 1, opp_lifesteal=1, antiheal_early=1) + side(40, 0, opp_lifesteal=1))
    assert rankbands.assert_clean(res) is res and res["meta"]["params"]["min_side"] == 30 and res["meta"]["thresholds"]["heal_p75"] == {"TOP": 1000.0}


def test_a_two_form_champion_gets_cells_per_form_and_a_form_comparison():
    ra = side(40, 1, champion="Kayn", role="JUNGLE", form="Rhaast", transform_min=10.0, done_items="Alpha", phys_pct=30, magic_pct=60) + side(30, 0, champion="Kayn", role="JUNGLE", form="Rhaast", transform_min=12.0, done_items="Beta", phys_pct=30, magic_pct=60)
    sa = side(20, 1, champion="Kayn", role="JUNGLE", form="Shadow Assassin", transform_min=14.0, done_items="Gamma", phys_pct=60, magic_pct=30) + side(45, 0, champion="Kayn", role="JUNGLE", form="Shadow Assassin", transform_min=16.0, done_items="Delta", phys_pct=60, magic_pct=30)
    res = itemtable.build(ra + sa)
    assert itemtable.champ_label(ra[0]) == "Kayn (Rhaast)" and itemtable.KEYS["1"](sa[0]) == "Kayn (Shadow Assassin)|JUNGLE"
    f = res["forms"]["Kayn"]["JUNGLE"]
    assert f["Rhaast"]["n"] == 70 and f["Rhaast"]["win_pct"] == 57 and f["Rhaast"]["transform_median"] == 10.0 and f["Rhaast"]["top"][0] == {"item": "Alpha", "w": 100, "l": 0}
    assert f["Rhaast"]["vs"] == {"magic": {"n": 70, "win_pct": 57}} and f["Shadow Assassin"]["vs"] == {"physical": {"n": 65, "win_pct": 31}}
    assert f["Shadow Assassin"]["top"] == []                                  # only 20 winners: no item list
    assert "Kayn (Rhaast)|JUNGLE" in res["common"]["magic"]
    one = itemtable.build(ra)["forms"]
    assert one == {}                                                         # a champion needs both forms


testkit.run(globals())
