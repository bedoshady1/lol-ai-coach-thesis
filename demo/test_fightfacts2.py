"""Tests for demo/fightfacts2.py on the synthetic world (no dataset, no model)."""
import pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import fights, fightfacts2 as ff, fixture_fight as fx, testkit


def facts_for(**world):
    match, tl = fx.make_world(**world)
    wins = fights.fight_windows(match, tl, 1)
    assert wins, "the scenario must produce a fight window for player 1"
    return ff.fight_facts2(match, tl, 1, wins[0], fx.ITEMS)


def test_lookback_keeps_a_kill_from_before_the_clip_window():
    f = facts_for(events=[fx.kill(570, 6, 2)] + fx.LOST_FIGHT)
    assert [k["t_s"] for k in f["kills"]] == [570.0, 600.0, 602.0, 604.0]
    assert f["fight"]["first_kill_s"] == 570.0 and f["fight"]["last_kill_s"] == 604.0


def test_death_after_a_teammate_kill_and_the_dead_teammate_is_not_near():
    f = facts_for(events=[fx.kill(580, 6, 2)] + fx.LOST_FIGHT)
    d = f["death"]
    assert (d["t_s"], d["killer"], d["prev_gap_s"], d["prev_victim"], d["prev_victim_side"]) == (600.0, "Vex", 20, "Kayn", "us")
    # Kayn died 20 s earlier, so Kayn is not near; Ezreal is far in every snapshot but killed Vex at the fight 4 s after your death (exact spot), so Ezreal is
    assert (d["allies_near"], d["allies_near_champions"]) == (1, ["Ezreal"])


def test_a_teammate_killed_long_before_counts_again():
    f = facts_for(events=[fx.kill(560, 6, 2)] + fx.LOST_FIGHT)
    assert f["death"]["prev_gap_s"] == 40 and f["death"]["allies_near_champions"] == ["Ezreal", "Kayn"]   # Kayn back in the fight; Ezreal by the kill spot


def test_death_without_a_killer_champion():
    f = facts_for(events=[fx.kill(600, None, 1)])
    assert f["death"]["killer"] is None and f["fight"]["my_deaths"] == 1


def test_multikill_wipe_and_flags_in_a_won_fight():
    f = facts_for(events=[fx.kill(600, 1, 6), fx.kill(601, 1, 7), fx.kill(602, 1, 8), fx.kill(603, 2, 9), fx.kill(604, 3, 10)])["fight"]
    assert (f["outcome"], f["team_kills"], f["enemy_kills"], f["my_kills"]) == ("won", 5, 0, 3)
    assert (f["my_chain"], f["my_chain_span_s"]) == (3, 2.0)
    assert f["enemy_wiped"] is True and f["wipe_span_s"] == 4 and f["us_wiped"] is False
    assert f["no_death_win"] is True and (f["side_us"], f["side_them"]) == (2, 3) and f["outnumbered_win"] is True


def test_a_chain_breaks_after_ten_seconds():
    f = facts_for(events=[fx.kill(600, 1, 6), fx.kill(601, 1, 7), fx.kill(615, 1, 8)])["fight"]
    assert f["my_chain"] == 2 and f["my_kills"] == 3


def test_levels_from_level_up_events():
    f = facts_for(events=[fx.levelup(400, 1, 9), fx.levelup(500, 6, 11)] + fx.LOST_FIGHT)
    lv = {p["champion"]: p["level"] for p in f["participants"]}
    assert lv["Lux"] == 9 and lv["Vex"] == 11 and f["fight"]["levels_exact"] is True


def test_levels_fall_back_to_the_minute_snapshot_without_level_up_events():
    f = facts_for(events=fx.LOST_FIGHT, levels={6: 10})
    assert {p["champion"]: p["level"] for p in f["participants"]}["Vex"] == 10 and f["fight"]["levels_exact"] is False


def test_items_owned_at_the_moment():
    ev = [fx.item(300, 1, 1001), fx.item(310, 1, 3006), fx.item(311, 1, 1001, "ITEM_DESTROYED"),
          fx.item(320, 6, 3031), fx.item(321, 6, 2003), fx.item(330, 7, 3031), fx.item(331, 7, 3031, "ITEM_UNDO")]
    p = {x["champion"]: x for x in facts_for(events=ev + fx.LOST_FIGHT)["participants"]}
    assert (p["Lux"]["items"], p["Lux"]["completed"], p["Lux"]["item_gold"]) == (["Berserker's Greaves"], 0, 1100)
    assert (p["Vex"]["items"], p["Vex"]["completed"], p["Vex"]["item_gold"]) == (["Infinity Edge"], 1, 3400)
    assert p["Caitlyn"]["items"] == [] and p["Caitlyn"]["item_gold"] == 0


def test_gold_is_interpolated_between_minute_snapshots():
    frames = [{"timestamp": 0, "participantFrames": {"1": {"totalGold": 1000}}}, {"timestamp": 60000, "participantFrames": {"1": {"totalGold": 2000}}}]
    assert ff.gold_at(frames, 1, 30000) == 1500 and ff.gold_at(frames, 1, 60000) == 2000 and ff.gold_at(frames, 1, 90000) == 2000


def test_damage_lists_of_a_kill():
    f = facts_for(events=[fx.kill(600, 6, 1, received=[(6, 220), (6, 77)], dealt=[(6, 74)])])
    k = f["kills"][0]
    assert k["damage_in"] == {"Vex": 297} and k["damage_out"] == {"Vex": 74} and k["me_victim"] is True


def test_window_without_kills_keeps_the_objective():
    f = facts_for(events=[fx.elite(600, 1, 100)])
    assert f["fight"]["has_kills"] is False and f["fight"]["objectives"][0]["name"] == "Fire Dragon" and f["kills"] == []


def test_only_real_wards_are_counted():
    ev = fx.LOST_FIGHT + [fx.ward(500, 3, "CONTROL_WARD"), fx.ward(530, 7, "UNDEFINED"), fx.ward(520, 6, "BLUE_TRINKET")]
    f = facts_for(events=ev)["fight"]
    assert (f["wards_team_before"], f["wards_enemy_before"]) == (1, 1)


def test_ultimate_damage_is_kept_per_source_and_other_slots_are_not():
    f = facts_for(events=[fx.kill(600, 6, 1, received=[(6, 400, 3), (6, 90, 0), (7, 250, 3)], dealt=[(6, 120, 3), (7, 50, 1)])])
    k = f["kills"][0]
    assert k["ult_in"] == {"Vex": 400, "Caitlyn": 250} and k["ult_out"] == {"Vex": 120}
    assert sum(k["damage_in"].values()) == 740


testkit.run(globals())
