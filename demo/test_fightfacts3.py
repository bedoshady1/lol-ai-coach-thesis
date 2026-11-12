"""Tests for the 2026-11-12 additions: death zone, pre-fight edge, lane opponent, selection rule, summoner spells (synthetic world, no dataset, no model)."""
import pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import fights, fightfacts2 as ff, fightsheet, fixture_fight as fx, testkit

SPELLS = {4: "Flash", 14: "Ignite", 12: "Teleport"}


class V:   # minimal vocabulary: display() leaves text alone, find() finds the spell names
    def display(self, t):
        return t

    def find(self, t):
        return {n for n in list(SPELLS.values()) + fx.CHAMPS if n in t}


def facts_for(world=None, spells=False):
    match, tl = fx.make_world(**(world or {}))
    if spells:
        for p in match["info"]["participants"]:
            p.update({"summoner1Id": 4, "summoner2Id": 14, "summoner1Casts": 2, "summoner2Casts": 1})
        match["info"]["participants"][0].update({"summoner2Id": 12, "summoner2Casts": 3})
    w = fights.fight_windows(match, tl, 1)
    return ff.fight_facts2(match, tl, 1, w[0], fx.ITEMS, spell_names=SPELLS if spells else None)


def test_zone_lanes_by_role_and_side():
    assert ff.zone_of(1500, 13500, 100)["where"].startswith("the top lane")          # top-left corner: top lane, enemy... depth check below
    assert ff.zone_of(7400, 7400, 100)["where"] == "the middle of the mid lane" or ff.zone_of(7400, 7400, 100)["where"] == "the mid lane"
    assert ff.zone_of(13500, 1500, 200)["where"].startswith("the bottom lane")
    assert ff.zone_of(3000, 3000, 100)["kind"] == "base"
    assert ff.zone_of(5500, 9500, 100)["kind"] in ("river", "jungle")


def test_zone_is_relative_to_the_players_team():
    own = ff.zone_of(4000, 7500, 100)["where"]      # blue jungle half
    enemy = ff.zone_of(4000, 7500, 200)["where"]
    assert "your own" in own and "enemy" in enemy


def test_edge_clear_slight_even_and_empty_side():
    assert ff.edge_of([(10, 6000)], [(10, 5900)])["side"] == "even"
    e = ff.edge_of([(11, 7000)], [(10, 6000)])        # 1 level + 1 gold point = 2.0 -> slight
    assert (e["side"], e["strength"]) == ("us", "slight")
    e = ff.edge_of([(9, 4000)], [(11, 7000)])         # -2 and -2 = -4 -> clear for them
    assert (e["side"], e["strength"]) == ("them", "clear")
    assert ff.edge_of([], [(10, 5000)]) is None


def test_default_world_is_even_and_lane_opponent_took_part_in_lost_fight():
    f = facts_for({"events": fx.LOST_FIGHT})["fight"]
    assert f["edge"]["side"] == "even" and f["lane_opp"] == "Vex" and f["lane_opp_took_part"] is True


def test_edge_follows_levels_and_gold_at_the_first_kill():
    f = facts_for({"events": fx.LOST_FIGHT, "levels": {6: 13, 7: 13, 8: 13}, "total_gold": {6: 9000, 7: 9000, 8: 9000}})["fight"]
    assert (f["edge"]["side"], f["edge"]["strength"]) == ("them", "clear")


def test_death_carries_a_zone():
    f = facts_for({"events": fx.LOST_FIGHT})
    assert f["death"]["zone"]["where"] and f["death"]["pos"] == (8000, 8000)


def test_selection_rule_drops_far_fights_without_the_lane_opponent():
    base = {"params": {"r_near": 2500}, "fight": {"has_kills": True, "involved": False, "me_dist": 7906, "lane_opp_took_part": False}}
    assert ff.keep_fight(base) is False
    base["fight"]["lane_opp_took_part"] = True
    assert ff.keep_fight(base) is True                               # the lane opponent was in the fight: a missed fight, kept
    base["fight"].update(lane_opp_took_part=False, me_dist=1200)
    assert ff.keep_fight(base) is True                               # not far
    base["fight"].update(me_dist=9000, involved=True)
    assert ff.keep_fight(base) is True                               # the player took part
    assert ff.keep_fight({"params": {"r_near": 2500}, "fight": {"has_kills": False}}) is False
    assert ff.keep_fight(facts_for({"events": fx.LOST_FIGHT})) is True


def test_spells_fact_has_counts_and_says_timing_is_not_in_the_data():
    sh = fightsheet.build_sheet(facts_for({"events": fx.LOST_FIGHT}, spells=True), V())
    t = next(i["text"] for i in sh["items"] if i["theme"] == "spells")
    assert "Flash (cast 2 times" in t and "Teleport (cast 3 times" in t and "not in the data" in t
    assert "Flash" in next(i for i in sh["items"] if i["theme"] == "spells")["names"]


def test_without_spell_names_there_is_no_spells_fact_and_the_new_facts_come_last():
    sh = fightsheet.build_sheet(facts_for({"events": fx.LOST_FIGHT}), V())
    themes = [i["theme"] for i in sh["items"]]
    assert "spells" not in themes and themes[-2:] == ["death_zone", "edge"]
    assert themes.index("kill_help" if "kill_help" in themes else "roles") < themes.index("death_zone")
    assert sh["edge"] == {"side": "even", "strength": "even"} and sh["died"] is True and sh["far"] is False


testkit.run(globals())
