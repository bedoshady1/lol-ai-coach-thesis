"""Tests for the 2026-11-12 additions: death zone, pre-fight edge, lane opponent, selection rule, summoner spells (synthetic world, no dataset, no model)."""
import pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import fights, fightfacts2 as ff, fightsheet, fixture_fight as fx, testkit
ff_reason = ff.forced_reason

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
    assert "spells" not in themes and themes.index("death_zone") < themes.index("edge")
    assert set(themes[themes.index("edge") + 1:]) <= {"fight_damage", "not_in_fight", "objectives_window"}   # only the later appended facts may follow
    assert themes.index("kill_help" if "kill_help" in themes else "roles") < themes.index("death_zone")
    assert (sh["edge"]["side"], sh["edge"]["strength"]) == ("even", "even") and sh["died"] is True and sh["far"] is False


# teammates near the player's death (owner, 2026-11-15): ally 2 stands far away in every minute snapshot, the player dies at the fight at t=600
ALONE = {"positions": {2: fx.FAR_US}}


def allies_near(*extra):
    return facts_for({**ALONE, "events": [fx.kill(600, 6, 1, assists=[7]), *extra]})["death"]["allies_near"]


def test_snapshots_alone_still_mean_alone():
    assert allies_near() == 0
    sh = fightsheet.build_sheet(facts_for({**ALONE, "events": [fx.kill(600, 6, 1, assists=[7])]}), V())
    t = next(i["text"] for i in sh["items"] if i["theme"] == "died_alone")
    assert "within 10 seconds of your death" in t


def test_teammate_who_dies_soon_after_you_where_you_died_was_near():
    assert allies_near(fx.kill(606, 7, 2, pos=fx.FIGHT)) == 1                 # the minute snapshots are wrong here; the kill spot is exact
    assert allies_near(fx.kill(606, 7, 2, pos=fx.FAR_US)) == 0                # died soon after, but far from your death
    assert allies_near(fx.kill(612, 7, 2, pos=fx.FIGHT)) == 0                 # more than 10 seconds later
    assert allies_near(fx.kill(590, 7, 2, pos=fx.FIGHT)) == 0                 # died before you: not alive at your death


def test_teammate_who_gets_a_kill_where_you_died_was_near():
    assert allies_near(fx.kill(605, 3, 8, pos=fx.FIGHT)) == 1                 # ally 3 is far in the snapshots but killed Rammus at the fight
    assert allies_near(fx.kill(605, 3, 8, pos=fx.FAR_THEM)) == 0


DMG_EVENTS = [fx.kill(598, 1, 7, received=[(1, 300), (2, 50)]),
              fx.kill(600, 6, 1, assists=[8], received=[(6, 500), (8, 40)], dealt=[(6, 120), (7, 100)])]


def test_recorded_damage_takes_the_larger_record_per_target():
    f = facts_for({"events": DMG_EVENTS, "champ_damage_per_min": {1: 1000, 6: 700}})["fight"]
    me, opp = f["damage"]
    assert (me["champion"], me["recorded"]) == ("Lux", 420)    # Caitlyn: max(300 in her death, 100 in yours) + Vex 120 (Vex survived)
    assert (opp["champion"], opp["recorded"], opp["took_part"]) == ("Vex", 500, True)
    assert me["window"] == (9, 10, 1000) and opp["window"] == (9, 10, 700)


def test_fight_damage_fact_comes_last_and_names_the_lane_opponent():
    sh = fightsheet.build_sheet(facts_for({"events": DMG_EVENTS, "champ_damage_per_min": {1: 1000, 6: 700}}), V())
    last = next(i for i in sh["items"] if i["theme"] == "fight_damage")
    assert sh["items"].index(last) > [i["theme"] for i in sh["items"]].index("edge") and last["kind"] == "ctx"
    assert "you (Lux) 420, Vex (your lane opponent) 500" in last["text"]
    assert "between minute 9 and minute 10" in last["text"] and "you 1,000, Vex 700" in last["text"]
    assert {420, 500, 1000, 700} <= set(last["numbers"])


def test_no_damage_data_means_no_damage_fact():
    sh = fightsheet.build_sheet(facts_for({"events": fx.LOST_FIGHT}), V())
    assert "fight_damage" not in [i["theme"] for i in sh["items"]]


def test_not_in_fight_says_whether_the_missing_teammate_was_dead():
    f = facts_for({"events": [fx.kill(580, 6, 4, pos=fx.FAR_US)] + fx.LOST_FIGHT})["fight"]
    ally = next(x for x in f["not_in_fight"] if x["champion"] == "Morgana")
    assert ally["side"] == "us" and ally["killed_s_before"] == 20
    other = next(x for x in f["not_in_fight"] if x["champion"] == "Gangplank")
    assert other["killed_s_before"] is None and other["dist"] and other["dist"] > 2500
    sh = fightsheet.build_sheet(facts_for({"events": [fx.kill(580, 6, 4, pos=fx.FAR_US)] + fx.LOST_FIGHT}), V())
    t = next(i["text"] for i in sh["items"] if i["theme"] == "not_in_fight")
    assert "Morgana (ADC, bottom lane), last killed 20 seconds before the first kill" in t and "may still have been dead" in t
    assert "map units from the fight" in t


def test_objectives_near_in_time_are_listed_with_who_took_them():
    ev = fx.LOST_FIGHT + [fx.elite(650, 6, 200, pos=(2000, 2000)), fx.elite(900, 1, 100)]
    f = facts_for({"events": ev})["fight"]
    assert [(o["mine"], o["dt_s"]) for o in f["objectives_window"]] == [(False, 50)]   # the one 300 s later is outside the 90 s window
    sh = fightsheet.build_sheet(facts_for({"events": ev}), V())
    t = next(i["text"] for i in sh["items"] if i["theme"] == "objectives_window")
    assert "the enemy team took the" in t and "50 seconds after the first kill" in t


def test_no_objective_nearby_means_no_objective_fact():
    sh = fightsheet.build_sheet(facts_for({"events": fx.LOST_FIGHT}), V())
    assert "objectives_window" not in [i["theme"] for i in sh["items"]]


def test_forced_reason_base_inhibitor_and_two_towers_but_not_one_tower():
    base = {"fight_zone": {"kind": "base", "side": "own"}, "structures_lost": []}
    assert ff_reason(base) == "base"
    assert ff_reason({"fight_zone": {"kind": "lane", "side": "middle"}, "structures_lost": [{"kind": "inhibitor", "dt_s": -40}]}) == "inhibitor"
    assert ff_reason({"fight_zone": {"kind": "lane", "side": "middle"}, "structures_lost": [{"kind": "inhibitor", "dt_s": 50}]}) is None
    one = {"fight_zone": {"kind": "lane", "side": "own"}, "structures_lost": [{"kind": "tower", "dt_s": 9}]}
    assert ff_reason(one) is None                       # one tower falling is routine
    two = {"fight_zone": {"kind": "lane", "side": "own"}, "structures_lost": [{"kind": "tower", "dt_s": 9}, {"kind": "tower", "dt_s": -30}]}
    assert ff_reason(two) == "towers"
    two["fight_zone"]["side"] = "enemy"
    assert ff_reason(two) is None                       # towers falling on the enemy side of the map are not a defence


def test_defence_fact_is_added_last_only_for_a_forced_fight():
    f = facts_for({"events": fx.LOST_FIGHT})
    f["fight"]["fight_zone"], f["fight"]["structures_lost"] = {"kind": "base", "side": "own"}, [{"kind": "inhibitor", "dt_s": -5}]
    sh = fightsheet.build_sheet(f, V())
    last = sh["items"][-1]
    assert last["theme"] == "defence" and sh["forced"] is True
    assert "your own base area" in last["text"] and "an inhibitor 5 seconds before the first kill" in last["text"]
    assert fightsheet.build_sheet(facts_for({"events": fx.LOST_FIGHT}), V())["forced"] is False


testkit.run(globals())
