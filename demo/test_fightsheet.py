"""Tests for demo/fightsheet.py (no model, no dataset)."""
import pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import coach, fights, fightfacts2, fightsheet, fixture_fight as fx, testkit

VOCAB = coach.Vocab({}, {c: c for c in fx.CHAMPS})


def sheet_for(**world):
    match, tl = fx.make_world(**world)
    win = fights.fight_windows(match, tl, 1)[0]
    return fightsheet.build_sheet(fightfacts2.fight_facts2(match, tl, 1, win, fx.ITEMS), VOCAB)


LOST = [fx.levelup(500, 1, 3), fx.levelup(500, 6, 4), fx.item(300, 6, 3031), fx.kill(580, 6, 2),
        fx.kill(600, 6, 1, assists=[7], received=[(6, 220), (6, 77)], dealt=[(6, 74)])]
LOST_GOLD = {1: 1245, 2: 1245, 6: 1418, 7: 1418, 8: 1418}
WON = [fx.kill(600, 1, 6), fx.kill(601, 1, 7), fx.kill(602, 1, 8), fx.kill(603, 2, 9), fx.kill(604, 3, 10)]


def by_theme(sheet):
    return {i["theme"]: i for i in sheet["items"]}


def test_lost_fight_facts():
    s = sheet_for(events=LOST, total_gold=LOST_GOLD)
    T = by_theme(s)
    assert s["outcome"] == "lost"
    assert T["levels"]["kind"] == "cause" and "Lux was level 3 and Vex was level 4" in T["levels"]["text"]
    assert T["gold"]["kind"] == "ctx" and "about 1,245" in T["gold"]["text"] and "about 1,418" in T["gold"]["text"]
    assert T["items"]["kind"] == "cause"
    assert T["damage"]["kind"] == "cause" and "Vex dealt 297 damage to you and you dealt 74 to Vex" in T["damage"]["text"]
    assert T["death_gap"]["kind"] == "cause" and "20 seconds after Kayn (your teammate) was killed" in T["death_gap"]["text"]
    assert T["died_alone"]["kind"] == "cause" and "no teammate" in T["died_alone"]["text"]
    assert "second 0" not in " ".join(i["text"] for i in s["items"])
    assert "minute 10.0: Vex killed Lux (you)" in T["sequence"]["text"] and "minute 9.7: Vex killed Kayn (your teammate)" in T["sequence"]["text"]


def test_ids_follow_the_theme_order_and_hints_are_not_context():
    s = sheet_for(events=LOST, total_gold=LOST_GOLD)
    assert [i["id"] for i in s["items"]] == [f"F{n}" for n in range(1, len(s["items"]) + 1)]
    order = [fightsheet.THEMES.index(i["theme"]) for i in s["items"]]
    assert order == sorted(order)
    kinds = {i["id"]: i["kind"] for i in s["items"]}
    assert 1 <= len(s["hints"]) <= 3 and all(kinds[h] != "ctx" for h in s["hints"])


def test_every_fact_lists_its_own_numbers_and_names():
    s = sheet_for(events=LOST, total_gold=LOST_GOLD)
    T = by_theme(s)
    assert {3.0, 4.0} <= set(T["levels"]["numbers"]) and set(T["levels"]["names"]) == {"Lux", "Vex"}
    assert {297.0, 74.0} <= set(T["damage"]["numbers"])


def test_won_fight_has_credit_facts():
    s = sheet_for(events=WON)
    T = by_theme(s)
    assert s["outcome"] == "won"
    assert T["multikill"]["kind"] == "help" and T["multikill"]["text"] == "You killed 3 champions within 2.0 seconds of each other (a triple kill)."
    assert T["wipe"]["kind"] == "help" and T["wipe"]["text"] == "All 5 enemy champions died in this fight, within 4 seconds of each other."
    assert T["no_death_win"]["text"] == "You took part in this fight and did not die."
    assert "outnumbered_win" in T and T["first_kill"]["kind"] == "help"
    assert "damage" not in T and "death_gap" not in T


def test_levels_say_when_they_are_only_snapshots():
    T = by_theme(sheet_for(events=WON))
    assert "as of the last minute snapshot" in T["levels"]["text"]


def test_sheet_text_has_facts_and_hints():
    txt = fightsheet.sheet_text(sheet_for(events=LOST, total_gold=LOST_GOLD))
    assert txt.startswith("FIGHT: ") and "\nFACTS:\n" in txt and "F1 [context]" in txt and "\nHINTS " in txt


def test_window_without_kills_gives_no_sheet():
    match, tl = fx.make_world(events=[fx.elite(600, 1, 100)])
    win = fights.fight_windows(match, tl, 1)[0]
    assert fightsheet.build_sheet(fightfacts2.fight_facts2(match, tl, 1, win, fx.ITEMS), VOCAB) is None


def test_one_second_is_singular():
    T = by_theme(sheet_for(events=[fx.kill(599, 6, 2), fx.kill(600, 6, 1)]))
    assert "came 1 second after Kayn (your teammate) was killed" in T["death_gap"]["text"]


ULT = [fx.kill(580, 6, 2), fx.kill(600, 6, 1, assists=[7], received=[(6, 400, 3), (6, 90, 0), (7, 60, 3)], dealt=[(6, 120, 3)])]


def test_ultimate_fact_lists_big_ultimates_only_and_is_last():
    s = sheet_for(events=ULT)
    last = [i for i in s["items"] if i["theme"] == "ultimate"][0]
    themes = [i["theme"] for i in s["items"]]
    assert last["kind"] == "ctx" and themes.index("ultimate") < themes.index("fight_size")
    assert "the ultimate of Vex dealt 400 damage to you before the kill at minute 10.0" in last["text"]
    assert "your own ultimate dealt 120 damage to Vex" in last["text"]
    assert "60 damage" not in last["text"] and "ultimate of Caitlyn" not in last["text"]
    assert "not in the data" in last["text"] and {400.0, 120.0} <= set(last["numbers"])
    assert "Vex" in last["names"]


def test_no_ultimate_fact_without_ultimate_damage():
    assert all(i["theme"] != "ultimate" for i in sheet_for(events=LOST, total_gold=LOST_GOLD)["items"])


ONE_KILL = [fx.kill(600, 1, 6, assists=[2])]


def test_single_kill_fight_says_only_kill_and_lists_assists():
    s = sheet_for(events=ONE_KILL)
    T = by_theme(s)
    assert "whose only kill came" in s["context"] and "first kill" not in s["context"]
    assert "only kill of this fight" in T["first_kill"]["text"] and "first kill" not in T["first_kill"]["text"]
    assert "you killed Vex (assisted by Kayn)" in T["sequence"]["text"]


def test_fight_size_names_who_took_part_and_the_shape():
    s = sheet_for(events=LOST, total_gold=LOST_GOLD)
    T = by_theme(s)
    assert "your side 2 (Lux, Kayn)" in T["fight_size"]["text"] and "the enemy side 2 (Vex, Caitlyn)" in T["fight_size"]["text"]
    assert "small fight, 2 against 2" in T["fight_size"]["text"] and "It looks like a small fight." in s["context"]
    duel = sheet_for(events=[fx.kill(600, 1, 6)])
    assert "1 versus 1 duel" in by_theme(duel)["fight_size"]["text"] and "It looks like a duel." in duel["context"]


def test_a_killer_is_never_counted_as_absent_from_his_own_kill():
    s = sheet_for(events=ONE_KILL)
    T = by_theme(s)
    assert "absent" not in T and s["items"][0]["text"].startswith("Kills in this fight: 1 for your side")


def test_roles_fact_lists_all_ten_players_and_the_direct_lane_opponent():
    s = sheet_for(events=LOST, total_gold=LOST_GOLD)
    T = by_theme(s)
    assert "you played Lux (top laner)" in s["context"]
    r = T["roles"]["text"]
    assert "your side: Lux (top laner), Kayn (jungler), Ezreal (mid laner), Morgana (ADC, bottom lane), Gangplank (support)" in r
    assert "the enemy side: Vex (top laner), Caitlyn (jungler), Rammus (mid laner), Malzahar (ADC, bottom lane), Tryndamere (support)" in r
    assert "Vex plays your own role, so Vex is your direct lane opponent." in r


def test_kill_help_fact_lists_helpers_and_solo_kills():
    s = sheet_for(events=[fx.kill(600, 1, 6, assists=[2, 3]), fx.kill(604, 1, 7)])
    T = by_theme(s)
    assert "Help on the kills you got: Vex at minute 10.0: assisted by Kayn, Ezreal; Caitlyn at minute 10.1: no teammate assisted (a solo kill)." == T["kill_help"]["text"]
    assert "kill_help" not in by_theme(sheet_for(events=LOST, total_gold=LOST_GOLD))


testkit.run(globals())
