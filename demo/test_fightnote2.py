"""Tests for demo/fightnote2.py: a faithful note passes, each flaw is caught (no model, no dataset)."""
import copy, pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import coach, fights, fightfacts2, fightsheet, fightnote2, fixture_fight as fx, testkit

VOCAB = coach.Vocab({}, {c: c for c in fx.CHAMPS + ["Zilean"]})   # Zilean is in no fixture fight, so the name check can be tested


def sheet_for(events, **world):
    match, tl = fx.make_world(events=events, **world)
    win = fights.fight_windows(match, tl, 1)[0]
    return fightsheet.build_sheet(fightfacts2.fight_facts2(match, tl, 1, win, fx.ITEMS), VOCAB)


LOST = sheet_for([fx.levelup(500, 1, 3), fx.levelup(500, 6, 4), fx.item(300, 6, 3031), fx.kill(580, 6, 2),
                  fx.kill(600, 6, 1, assists=[7], received=[(6, 220), (6, 77)], dealt=[(6, 74)])],
                 total_gold={1: 1245, 2: 1245, 6: 1418, 7: 1418, 8: 1418})
WON = sheet_for([fx.kill(600, 1, 6), fx.kill(601, 1, 7), fx.kill(602, 1, 8), fx.kill(603, 2, 9), fx.kill(604, 3, 10)])
LT = {i["theme"]: i for i in LOST["items"]}
WT = {i["theme"]: i for i in WON["items"]}


def faithful_lost():
    return {"headline": "Your side lost this fight, and Vex took you down after your teammate had already fallen.",
            "factors": [{"refs": [LT["levels"]["id"]], "text": LT["levels"]["text"]},
                        {"refs": [LT["damage"]["id"]], "text": LT["damage"]["text"]},
                        {"refs": [LT["death_gap"]["id"]], "text": LT["death_gap"]["text"]}],
            "read": "A level lead plus an earlier kill could give a champion a clear edge when you fight alone.",
            "advice": ["You could have stayed closer to your teammate so the fight started 2 against 1 instead of alone."],
            "check": ["Were you and Vex both low on health before you committed?"],
            "encouragement": ""}


def faithful_won():
    return {"headline": "Your side won this fight: you killed 3 champions without dying.",
            "factors": [{"refs": [WT["multikill"]["id"]], "text": WT["multikill"]["text"]},
                        {"refs": [WT["wipe"]["id"]], "text": WT["wipe"]["text"]}],
            "read": "Taking down the squishiest champions first could be how a fight like this turns around.",
            "advice": ["You could repeat this by focusing the squishiest champion first."],
            "check": ["How low were the enemies when you engaged?"],
            "encouragement": "That was a clean, strong fight."}


def run(mutate, base=faithful_lost, sheet=LOST):
    n = copy.deepcopy(base())
    mutate(n)
    return fightnote2.check_note2(n, sheet, VOCAB)


def types(gate):
    return {v["type"] for v in gate["violations"]}


def test_faithful_notes_pass():
    g = fightnote2.check_note2(faithful_lost(), LOST, VOCAB)
    assert g["ok"], g["violations"]
    g = fightnote2.check_note2(faithful_won(), WON, VOCAB)
    assert g["ok"], g["violations"]


def test_not_an_object_and_missing_fields():
    assert types(fightnote2.check_note2("nope", LOST, VOCAB)) == {"structure"}
    assert "structure" in types(run(lambda n: n.pop("read")))
    assert "structure" in types(run(lambda n: n.__setitem__("factors", n["factors"][:1])))
    assert "structure" in types(run(lambda n: n.__setitem__("check", [])))


def test_unknown_ref_and_malformed_entries_do_not_crash():
    assert "ref" in types(run(lambda n: n["factors"][0].__setitem__("refs", ["F99"])))
    assert "structure" in types(run(lambda n: n["factors"][0].__setitem__("refs", "F1")))
    assert "structure" in types(run(lambda n: n["factors"].__setitem__(0, "text")))
    assert "structure" in types(run(lambda n: n["factors"][0].__setitem__("text", None)))


def test_factor_numbers_must_come_from_the_cited_facts():
    def mutate(n):
        n["factors"][0]["text"] = "Lux was level 3 and Vex dealt 297 damage."
    assert "number" in types(run(mutate))

    def combined(n):
        n["factors"][0]["text"] = "Lux was level 3 and Vex dealt 297 damage."
        n["factors"][0]["refs"] = [LT["levels"]["id"], LT["damage"]["id"]]
    assert run(combined)["ok"]


def test_headline_and_read_may_use_numbers_of_the_sheet_but_not_others():
    assert run(lambda n: n.__setitem__("headline", "Vex was level 4 when you died."))["ok"]
    assert "number" in types(run(lambda n: n.__setitem__("headline", "You were level 99.")))
    assert "number" in types(run(lambda n: n.__setitem__("read", "It could matter that he had 99 more health.")))


def test_number_words_are_checked_too():
    assert "number_word" in types(run(lambda n: n.__setitem__("read", "He could have won with seventy more gold.")))
    assert "number_word" in types(run(lambda n: n["factors"][0].__setitem__("text", "Vex was level twelve.")))


def test_names_must_be_in_the_sheet():
    assert "name" in types(run(lambda n: n.__setitem__("read", "Zilean could have changed this fight.")))
    assert "name" in types(run(lambda n: n["factors"][0].__setitem__("text", "Lux was level 3 and Caitlyn was level 4.")))


def test_event_terms_need_a_mention_in_the_sheet():
    assert "event" in types(run(lambda n: n.__setitem__("read", "The dragon could have been the reason you moved up.")))


def test_the_read_must_be_hedged():
    assert "hedge" in types(run(lambda n: n.__setitem__("read", "A level lead gives a champion a clear edge.")))


def test_tone_and_causal_wording():
    assert "tone" in types(run(lambda n: n.__setitem__("read", "You died because you chased, which may be common.")))
    assert "tone" in types(run(lambda n: n["factors"][0].__setitem__("text", LT["levels"]["text"] + " That led to your death.")))
    assert "tone" in types(run(lambda n: n.__setitem__("read", "Your teammate was trash, which might explain it.")))


def test_checks_must_be_questions_and_stay_short():
    assert "structure" in types(run(lambda n: n.__setitem__("check", ["Look at your health."])))
    assert "too_long" in types(run(lambda n: n.__setitem__("check", ["Were you " + "really " * 30 + "low?"])))


def test_lengths():
    assert "too_long" in types(run(lambda n: n["factors"][0].__setitem__("text", LT["levels"]["text"] + " word" * 70)))
    assert "too_long" in types(run(lambda n: n.__setitem__("headline", "Your side lost " + "again " * 40)))


def test_encouragement_has_no_digits_and_may_be_empty():
    assert "number" in types(run(lambda n: n.__setitem__("encouragement", "You got 3 kills, well done."), faithful_won, WON))
    assert run(lambda n: n.__setitem__("encouragement", ""), faithful_won, WON)["ok"]


def test_direction_of_the_note_must_match_the_result():
    assert "direction" in types(run(lambda n: n.__setitem__("headline", "You lost this fight."), faithful_won, WON))
    assert "direction" in types(run(lambda n: n["factors"][0].__setitem__("text", "The enemy's success started here."), faithful_won, WON))
    assert "direction" in types(run(lambda n: n.__setitem__("headline", "You won this fight easily."), faithful_lost, LOST))
    assert run(lambda n: n.__setitem__("headline", "You lost this fight."))["ok"]


def test_advice_is_required_hedged_short_and_grounded():
    assert "structure" in types(run(lambda n: n.pop("advice")))
    assert "structure" in types(run(lambda n: n.__setitem__("advice", [])))
    assert "structure" in types(run(lambda n: n.__setitem__("advice", ["a could b", "c could d", "e could f"])))
    assert "hedge" in types(run(lambda n: n.__setitem__("advice", ["Stay next to your teammate."])))
    assert "too_long" in types(run(lambda n: n.__setitem__("advice", ["You could stay close " + "again " * 40])))
    assert "number" in types(run(lambda n: n.__setitem__("advice", ["You could have waited 99 seconds."])))
    assert "name" in types(run(lambda n: n.__setitem__("advice", ["You could have focused Zilean."])))
    assert "tone" in types(run(lambda n: n.__setitem__("advice", ["You could have lived, and you must always stay back."])))
    assert fightnote2.check_note2({k: v for k, v in faithful_lost().items() if k != "advice"}, LOST, VOCAB, require_advice=False)["ok"]


def test_generate_note2_uses_the_sheet_text_and_the_gate():
    seen = {}

    def chat(model, system, user, schema, temperature=0.2, seed=7):
        seen["user"], seen["schema"] = user, schema
        return faithful_lost(), "{}", {}
    r = fightnote2.generate_note2(LOST, VOCAB, "m", chat=chat)
    assert r["fallback"] is False and r["gate"]["ok"] and seen["user"].startswith("FIGHT: ") and "refs" in str(seen["schema"])


testkit.run(globals())
