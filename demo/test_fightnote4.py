"""Tests for demo/fightnote4.py: verdict checks and the restatement check (no model, no dataset)."""
import copy, pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import coach, fights, fightfacts2, fightsheet, fightnote4 as n4, fixture_fight as fx, testkit

VOCAB = coach.Vocab({}, {c: c for c in fx.CHAMPS + ["Zilean"]})


def sheet_for(events, **world):
    match, tl = fx.make_world(events=events, **world)
    win = fights.fight_windows(match, tl, 1)[0]
    return fightsheet.build_sheet(fightfacts2.fight_facts2(match, tl, 1, win, fx.ITEMS), VOCAB)


LOST = sheet_for([fx.levelup(500, 1, 3), fx.levelup(500, 6, 4), fx.item(300, 6, 3031), fx.kill(580, 6, 2),
                  fx.kill(600, 6, 1, assists=[7], received=[(6, 220), (6, 77)], dealt=[(6, 74)])],
                 total_gold={1: 1245, 2: 1245, 6: 1418, 7: 1418, 8: 1418})
LT = {i["theme"]: i for i in LOST["items"]}


def faithful_lost():
    return {"headline": "Your side lost this fight, and Vex took you down after your teammate had already fallen.",
            "factors": [{"refs": [LT["levels"]["id"]], "text": LT["levels"]["text"]},
                        {"refs": [LT["damage"]["id"]], "text": LT["damage"]["text"]},
                        {"refs": [LT["death_gap"]["id"]], "text": LT["death_gap"]["text"]}],
            "read": "x", "advice": ["x"], "check": ["Were you and Vex both low on health before you committed?"], "encouragement": ""}


def base(verdict="should_have_skipped"):
    n = copy.deepcopy(faithful_lost())
    n["verdict"] = verdict
    n["read"] = "Fighting a lane opponent who may already be stronger could hand them a bigger lead, so farming and keeping the wave safe might have been the calmer plan."
    n["advice"] = (["You could repeat this by waiting for your jungler before you trade with Vex."] if verdict == "good_fight"   # no hindsight in a good fight
                   else ["You could have farmed under your turret and waited for your jungler before trading."])
    return n


def sheet(edge=("them", "slight"), far=False, died=True, base_sheet=LOST, n=(2, 2)):
    s = copy.deepcopy(base_sheet)
    s["edge"] = {"side": edge[0], "strength": edge[1], "n_us": n[0], "n_them": n[1]} if edge else None
    s["far"], s["died"] = far, died
    return s


def types(g):
    return [v["type"] for v in g["violations"]]


def test_opinion_with_a_consistent_verdict_passes():
    g = n4.check_note4(base(), sheet(), VOCAB)
    assert g["ok"], g["violations"]


def test_missing_or_unknown_verdict_is_rejected():
    n = base()
    del n["verdict"]
    assert "verdict" in types(n4.check_note4(n, sheet(), VOCAB))
    n["verdict"] = "great_fight"
    assert "verdict" in types(n4.check_note4(n, sheet(), VOCAB))


def test_verdict_must_agree_with_the_edge():
    assert "verdict" in types(n4.check_note4(base("good_fight"), sheet(("them", "clear")), VOCAB))
    assert n4.check_note4(base("good_fight"), sheet(("them", "slight")), VOCAB)["ok"]          # a slight deficit can still be worth taking
    assert "verdict" in types(n4.check_note4(base("should_have_skipped"), sheet(("us", "clear")), VOCAB))
    assert "verdict" in types(n4.check_note4(base("even_trade"), sheet(("us", "clear")), VOCAB))
    assert n4.check_note4(base("even_trade"), sheet(("even", "even")), VOCAB)["ok"]
    # numbers matter: 4 against 1 with one far stronger enemy can still be a good fight, but not an even trade of equals
    assert n4.check_note4(base("good_fight"), sheet(("them", "clear"), n=(4, 1)), VOCAB)["ok"]
    assert "verdict" in types(n4.check_note4(base("good_fight"), sheet(("them", "clear"), n=(2, 2)), VOCAB))
    assert n4.check_note4(base("even_trade"), sheet(("them", "clear"), n=(4, 1)), VOCAB)["ok"]


def test_a_won_fight_against_a_clear_edge_may_be_a_good_fight():
    s = sheet(("them", "clear"), n=(2, 2))
    s["outcome"] = "lost"
    assert "verdict" in types(n4.check_note4(base("good_fight"), s, VOCAB))
    s["outcome"] = "won"
    for v in ("good_fight", "even_trade"):
        n = base(v)
        n["headline"] = n["headline"].replace("Your side lost this fight", "Your side won this fight")
        g = n4.check_note4(n, s, VOCAB)
        assert "verdict" not in types(g), g["violations"]                              # the underdog won: not a contradiction


def test_skipping_is_allowed_when_outnumbered_even_with_an_average_edge():
    assert "verdict" in types(n4.check_note4(base("should_have_skipped"), sheet(("us", "slight"), n=(2, 2)), VOCAB))
    assert n4.check_note4(base("should_have_skipped"), sheet(("us", "slight"), n=(2, 4)), VOCAB)["ok"]


def test_far_player_must_get_not_your_fight_and_only_then():
    assert "verdict" in types(n4.check_note4(base("should_have_skipped"), sheet(far=True, died=False), VOCAB))
    assert "verdict" in types(n4.check_note4(base("not_your_fight"), sheet(far=False), VOCAB))
    assert n4.check_note4(base("not_your_fight"), sheet(far=True, died=False), VOCAB)["ok"]


def test_caught_out_of_position_needs_a_lonely_death():
    s = sheet()
    assert "died_alone" in {i["theme"] for i in s["items"]}, "the LOST fixture must contain the died-alone fact"
    assert n4.check_note4(base("caught_out_of_position"), s, VOCAB)["ok"]
    assert "verdict" in types(n4.check_note4(base("caught_out_of_position"), sheet(died=False), VOCAB))
    s2 = copy.deepcopy(s)
    s2["items"] = [i for i in s2["items"] if i["theme"] != "died_alone"]
    assert "verdict" in types(n4.check_note4(base("caught_out_of_position"), s2, VOCAB))


def test_a_read_that_repeats_the_facts_is_rejected():
    n = base()
    n["read"] = "You were level 3 and Vex was level 4 with about 1,245 and 1,418 gold."
    g = n4.check_note4(n, sheet(), VOCAB)
    assert "restates" in types(g)
    n["read"] = "Vex had a level lead and more gold."
    assert "restates" in types(n4.check_note4(n, sheet(), VOCAB))     # fewer than three words beyond the sheet


def test_read_may_use_up_to_55_words_but_not_more():
    n = base()
    n["read"] = "It may " + "be a plan that gives away a bigger lead and a free pick if you walk forward without any help from teammates or vision around you. " * 3
    assert "too_long" in types(n4.check_note4(n, sheet(), VOCAB))
    n["read"] = ("It could be a risky plan that gives a stronger opponent a bigger lead, and farming near the turret with the wave under control might have been calmer, "
                 "with less risk of a free pick for their jungler.")
    assert len(n["read"].split()) <= 55 and n4.check_note4(n, sheet(), VOCAB)["ok"]


def test_malformed_output_does_not_crash():
    for bad in (None, [], {"verdict": 3, "read": 4}, {"verdict": "good_fight"}):
        g = n4.check_note4(bad, sheet(), VOCAB)
        assert g["ok"] is False


def test_good_fight_needs_no_hindsight_advice():
    s = sheet(("even", "even"))
    n = base("good_fight")
    n["advice"] = []
    assert n4.check_note4(n, s, VOCAB)["ok"]                                           # empty advice is fine for a good fight
    n["advice"] = ["You could repeat this by waiting for your jungler before you trade with Vex."]
    assert n4.check_note4(n, s, VOCAB)["ok"]                                           # one 'worth repeating' line is fine
    n["advice"] = ["You could have farmed under your turret and waited for your jungler before trading."]
    assert "advice" in types(n4.check_note4(n, s, VOCAB))                              # hindsight in a good fight
    n["advice"] = ["You could repeat this by waiting for your jungler.", "You could repeat this by trading with Vex early."]
    assert "advice" in types(n4.check_note4(n, s, VOCAB))                              # at most one line


def test_other_verdicts_still_need_advice():
    n = base("should_have_skipped")
    n["advice"] = []
    assert "structure" in types(n4.check_note4(n, sheet(), VOCAB))
    assert n4.SCHEMA["properties"]["advice"]["minItems"] == 0 and "who engaged first" in n4.SYSTEM


def test_schema_and_prompt_list_every_verdict():
    assert set(n4.SCHEMA["properties"]["verdict"]["enum"]) == set(n4.VERDICTS)
    assert all(v in n4.SYSTEM for v in n4.VERDICTS)
    assert "verdict" in n4.SCHEMA["required"]


def test_forced_fight_needs_the_defence_fact_and_a_defence_cannot_be_skipped():
    s = sheet(edge=("them", "slight"))
    s["forced"] = False
    assert "verdict" in types(n4.check_note4(base("forced_fight"), s, VOCAB))
    s["forced"] = True
    assert n4.check_note4(base("forced_fight"), s, VOCAB)["ok"]
    assert "verdict" in types(n4.check_note4(base("should_have_skipped"), s, VOCAB))
    assert n4.check_note4(base("even_trade"), s, VOCAB)["ok"]       # other verdicts stay possible


testkit.run(globals())
