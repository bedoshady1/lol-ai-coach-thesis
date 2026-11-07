"""Tests for demo/fightfacts.py on the synthetic world (no dataset, no model)."""
import pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import fights, fightfacts, fixture_fight as fx, testkit


def facts_for(**world):
    match, tl = fx.make_world(**world)
    wins = fights.fight_windows(match, tl, 1)
    assert wins, "the scenario must produce a fight window for player 1"
    return fightfacts.fight_facts(match, tl, 1, wins[0])["fight"]


def test_counts_and_outcome():
    f = facts_for(events=fx.LOST_FIGHT)
    assert (f["team_kills"], f["enemy_kills"], f["outcome"]) == (1, 2, "lost")
    assert (f["my_kills"], f["my_assists"], f["my_deaths"], f["died"], f["involved"]) == (0, 0, 1, True, True)


def test_first_kill_goes_to_the_enemy():
    f = facts_for(events=fx.LOST_FIGHT)
    assert f["first_kill_enemy"] is True and f["first_kill_min"] == 10.0


def test_first_kill_goes_to_the_team():
    f = facts_for(events=[fx.kill(600, 2, 6, assists=[1]), fx.kill(603, 7, 2)])
    assert f["first_kill_enemy"] is False and f["my_assists"] == 1


def test_sides_near_the_fight():
    f = facts_for(events=fx.LOST_FIGHT)
    assert (f["allies_near"], f["enemies_near"], f["side_us"], f["side_them"]) == (1, 3, 2, 3)


def test_player_far_from_the_fight_is_not_counted_on_the_side():
    edge = (11500, 8000)   # 3,500 from the fight: inside the 4,000 link distance, outside the 2,500 "near" radius of the fight centre
    f = facts_for(events=[fx.kill(600, 2, 6), fx.kill(601, 7, 2), fx.kill(602, 7, 3), fx.kill(603, 6, 1, pos=edge)], positions={1: edge})
    assert f["team_kills"] == 1 and f["enemy_kills"] == 3   # the player's death is part of this fight
    assert f["side_us"] == f["allies_near"] == 1 and f["me_dist"] > 2500


def test_death_with_an_ally_near_and_alone():
    assert facts_for(events=fx.LOST_FIGHT)["allies_near_death"] == 1
    assert facts_for(events=fx.LOST_FIGHT, positions={2: fx.FAR_US})["allies_near_death"] == 0
    assert facts_for(events=fx.LOST_FIGHT)["death_after_s"] == 0


def test_gold_gap_and_unspent_gold():
    gold = {1: 4000, 2: 4000, 3: 4000, 4: 4000, 5: 4000}
    f = facts_for(events=fx.LOST_FIGHT, total_gold=gold, current_gold={1: 1800})
    assert f["team_gold_diff"] == -5000 and f["my_unspent_gold"] == 1800


def test_level_gap_uses_the_champions_near_the_fight():
    f = facts_for(events=fx.LOST_FIGHT, levels={1: 8, 2: 8, 6: 10, 7: 10, 8: 10, 3: 18})
    assert (f["ally_avg_level"], f["enemy_avg_level"], f["level_gap"]) == (8.0, 10.0, 2.0)


def test_wards_before_the_fight_only():
    ev = fx.LOST_FIGHT + [fx.ward(500, 3), fx.ward(520, 6), fx.ward(530, 7), fx.ward(540, 8), fx.ward(300, 9)]
    f = facts_for(events=ev)
    assert (f["wards_team_before"], f["wards_enemy_before"]) == (1, 3)


def test_objective_in_the_window():
    f = facts_for(events=[fx.kill(600, 6, 1), fx.elite(606, 6, 200)])
    assert f["objective_name"] == "Fire Dragon" and f["objective_mine"] is False


def test_window_without_kills_has_no_fight_facts():
    match, tl = fx.make_world(events=[fx.elite(600, 1, 100)])
    wins = fights.fight_windows(match, tl, 1)
    f = fightfacts.fight_facts(match, tl, 1, wins[0])["fight"]
    assert f["has_kills"] is False and f["objective_name"] == "Fire Dragon" and f["objective_mine"] is True


def test_kill_in_another_lane_is_not_part_of_the_fight():
    f = facts_for(events=fx.LOST_FIGHT + [fx.kill(603, 8, 9, pos=fx.FAR_THEM)])
    assert (f["team_kills"], f["enemy_kills"], f["outcome"]) == (1, 2, "lost")
    assert (f["allies_near"], f["enemies_near"]) == (1, 3)   # the centre stays at the real fight, not between the two kills


def test_death_later_in_the_fight():
    f = facts_for(events=[fx.kill(600, 2, 6, assists=[1]), fx.kill(610, 7, 1)])
    assert f["first_kill_enemy"] is False and f["death_after_s"] == 10 and f["allies_near_death"] == 1


def test_execution_without_assist_list_does_not_crash():
    ev = [{"type": "CHAMPION_KILL", "timestamp": 600000, "killerId": 0, "victimId": 1, "position": {"x": fx.FIGHT[0], "y": fx.FIGHT[1]}}]
    f = facts_for(events=ev)
    assert (f["my_deaths"], f["my_kills"], f["outcome"]) == (1, 0, "lost")


def test_ward_without_a_creator_is_ignored():
    f = facts_for(events=fx.LOST_FIGHT + [{"type": "WARD_PLACED", "timestamp": 520000, "creatorId": 0}])
    assert (f["wards_team_before"], f["wards_enemy_before"]) == (0, 0)


def test_only_real_wards_are_counted():
    ev = fx.LOST_FIGHT + [fx.ward(500, 3, "CONTROL_WARD"), fx.ward(510, 4, "YELLOW_TRINKET"), fx.ward(520, 6, "BLUE_TRINKET"),
                          fx.ward(530, 7, "UNDEFINED"), fx.ward(531, 7, "UNDEFINED"), fx.ward(532, 8, "TEEMO_MUSHROOM")]
    f = facts_for(events=ev)
    assert (f["wards_team_before"], f["wards_enemy_before"]) == (2, 1)


def test_first_kill_after_the_last_snapshot_uses_the_last_frame():
    match, tl = fx.make_world(minutes=10, events=[fx.kill(700, 6, 1)])
    f = fightfacts.fight_facts(match, tl, 1, fights.fight_windows(match, tl, 1)[0])["fight"]
    assert f["team_gold_diff"] == 0 and f["my_deaths"] == 1


testkit.run(globals())
