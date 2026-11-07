"""Tests for demo/fightrules.py on the synthetic world (no dataset, no model)."""
import pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import coach, fights, fightfacts, fightrules, fixture_fight as fx, testkit

CHAMP_MAP = {c: c for c in fx.CHAMPS}
VOCAB = coach.Vocab({}, CHAMP_MAP)   # champion names only: no item database needed in these tests


def facts_for(**world):
    match, tl = fx.make_world(**world)
    wins = fights.fight_windows(match, tl, 1)
    return fightfacts.fight_facts(match, tl, 1, wins[0])


def fired(facts):
    return {(r["theme"], r["kind"]) for r in fightrules.rules(facts)}


def test_standard_lost_fight_says_outnumbered_and_first_kill():
    got = fired(facts_for(events=fx.LOST_FIGHT))
    assert ("tally", "ctx") in got and ("outnumbered", "ctx") in got and ("first_kill", "cause") in got


def test_quiet_facts_do_not_fire_threshold_rules():
    got = {t for t, _ in fired(facts_for(events=fx.LOST_FIGHT))}
    assert not got & {"gold", "level", "vision", "unspent", "died_alone", "absent", "objective"}


def test_died_alone_only_without_an_ally_near():
    assert ("died_alone", "cause") not in fired(facts_for(events=fx.LOST_FIGHT))
    assert ("died_alone", "cause") in fired(facts_for(events=fx.LOST_FIGHT, positions={2: fx.FAR_US}))


def test_gold_behind_is_a_cause_and_ahead_is_a_help():
    behind = fired(facts_for(events=fx.LOST_FIGHT, total_gold={1: 4000, 2: 4000, 3: 4000, 4: 4000, 5: 4000}))
    ahead = fired(facts_for(events=fx.LOST_FIGHT, total_gold={6: 4000, 7: 4000, 8: 4000, 9: 4000, 10: 4000}))
    assert ("gold", "cause") in behind and ("gold", "help") in ahead


def test_level_gap_sign():
    assert ("level", "cause") in fired(facts_for(events=fx.LOST_FIGHT, levels={1: 8, 2: 8, 6: 10, 7: 10, 8: 10}))
    assert ("level", "help") in fired(facts_for(events=fx.LOST_FIGHT, levels={1: 10, 2: 10, 6: 8, 7: 8, 8: 8}))


def test_vision_and_unspent_gold_and_objective():
    ev = fx.LOST_FIGHT + [fx.ward(520, 6), fx.ward(530, 7), fx.ward(540, 8), fx.elite(606, 6, 200)]
    got = fired(facts_for(events=ev, current_gold={1: 1800}))
    assert ("vision", "cause") in got and ("unspent", "ctx") in got and ("objective", "ctx") in got


def test_outnumbered_and_unspent_are_context_in_every_direction():
    enemies_away = {6: fx.FAR_THEM, 7: fx.FAR_THEM, 8: fx.FAR_THEM}   # the player's side has more champions near the fight
    for world in (dict(events=fx.LOST_FIGHT), dict(events=fx.LOST_FIGHT, positions=enemies_away), dict(events=fx.LOST_FIGHT, current_gold={1: 1800})):
        kinds = {(r["theme"], r["kind"]) for r in fightrules.rules(facts_for(**world)) if r["theme"] in ("outnumbered", "unspent")}
        assert kinds and all(k == "ctx" for _, k in kinds), kinds


def test_absent_player_far_from_the_fight():
    ev = [fx.kill(600, 6, 2), fx.kill(601, 7, 3), fx.kill(602, 2, 6, assists=[1], pos=fx.FAR_US)]
    facts = facts_for(events=ev, positions={1: fx.FAR_US})
    assert facts["fight"]["involved"] is True   # an assist at a far spot still counts as involved
    edge = (11000, 8000)   # the player took an objective 3,000 from the fight: linked to it (under 4,000), but not near its centre (over 2,500)
    ev = [fx.kill(600, 6, 2), fx.kill(601, 7, 3), fx.elite(603, 1, 100, pos=edge)]
    facts = facts_for(events=ev, positions={1: edge})
    assert facts["fight"]["involved"] is False and ("absent", "cause") in fired(facts)


def test_brief_ids_follow_theme_order_not_score():
    facts = facts_for(events=fx.LOST_FIGHT, positions={2: fx.FAR_US})
    brief = fightrules.make_fight_brief(facts, VOCAB)
    themes = [i["theme"] for i in brief["items"]]
    assert themes == sorted(themes, key=fightrules.THEMES.index)
    assert [i["id"] for i in brief["items"]] == [f"F{n}" for n in range(1, len(themes) + 1)]


def test_brief_numbers_come_from_the_facts():
    facts = facts_for(events=fx.LOST_FIGHT)
    brief = fightrules.make_fight_brief(facts, VOCAB)
    tally = next(i for i in brief["items"] if i["theme"] == "tally")
    assert set(tally["numbers"]) == {1.0, 2.0, 0.0}   # team kills 1, enemy kills 2, my kills/assists 0, my deaths 1 -> {0, 1, 2}
    assert "1 for your side and 2 for the enemy" in tally["text"]
    assert brief["ctx_names"] == ["Lux"] and 10.0 in brief["ctx_numbers"]


def test_brief_text_does_not_print_scores_and_labels_kinds():
    brief = fightrules.make_fight_brief(facts_for(events=fx.LOST_FIGHT), VOCAB)
    text = fightrules.fight_brief_text(brief)
    assert "score" not in text and "[possible factor against your side]" in text and text.startswith("FIGHT: ")


def test_window_without_kills_has_no_brief():
    match, tl = fx.make_world(events=[fx.elite(600, 1, 100)])
    facts = fightfacts.fight_facts(match, tl, 1, fights.fight_windows(match, tl, 1)[0])
    assert fightrules.make_fight_brief(facts, VOCAB) is None
    assert [r["theme"] for r in fightrules.rules(facts)] == ["objective"]


def test_literal_digit_in_a_template_is_refused():
    facts = facts_for(events=fx.LOST_FIGHT)
    original = fightrules.rules
    fightrules.rules = lambda f: [{"theme": "tally", "kind": "ctx", "score": 1, "text": "You had 5 kills."}]
    try:
        fightrules.make_fight_brief(facts, VOCAB)
        raised = False
    except AssertionError:
        raised = True
    finally:
        fightrules.rules = original
    assert raised


def test_no_count_agrees_with_a_noun_in_the_text():
    """'1 champions', '1 wards', '1 deaths' read badly and a small model copies them: the texts avoid a number directly before a plural noun."""
    import re
    scenarios = [dict(events=fx.LOST_FIGHT, positions={2: fx.FAR_US}),
                 dict(events=fx.LOST_FIGHT + [fx.ward(520, 3), fx.ward(530, 6), fx.ward(540, 7), fx.ward(550, 8)]),
                 dict(events=[fx.kill(600, 2, 6, assists=[1]), fx.kill(610, 7, 1)])]
    for world in scenarios:
        brief = fightrules.make_fight_brief(facts_for(**world), VOCAB)
        for item in brief["items"]:
            assert not re.search(r"\b1 (?:champions|wards|deaths|kills|assists|seconds)\b", item["text"]), item["text"]


def test_context_line_prints_whole_minutes_without_a_decimal():
    brief = fightrules.make_fight_brief(facts_for(events=fx.LOST_FIGHT), VOCAB)
    assert "minute 10 " in brief["context"] and "10.0" not in brief["context"]


testkit.run(globals())
