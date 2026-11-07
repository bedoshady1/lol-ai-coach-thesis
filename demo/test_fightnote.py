"""Tests for demo/fightnote.py (no model, no dataset): a faithful note passes, each flaw is caught."""
import copy, pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import coach, fights, fightfacts, fightrules, fightnote, fixture_fight as fx, testkit

VOCAB = coach.Vocab({}, {c: c for c in fx.CHAMPS})
match, tl = fx.make_world(events=fx.LOST_FIGHT, positions={2: fx.FAR_US}, levels={1: 8, 2: 8, 6: 10, 7: 10, 8: 10},
                          total_gold={1: 4000, 2: 4000, 3: 4000, 4: 4000, 5: 4000})
FACTS = fightfacts.fight_facts(match, tl, 1, fights.fight_windows(match, tl, 1)[0])
BRIEF = fightrules.make_fight_brief(FACTS, VOCAB)
BY = {i["id"]: i for i in BRIEF["items"]}
CAUSES = [i for i in BRIEF["items"] if i["kind"] == "cause"]


def faithful():
    return {"factors": [{"ref": i["id"], "text": i["text"]} for i in CAUSES[:2]],
            "link": "These factors may have combined to leave your side short-handed early.",
            "unknown": "The data cannot show how abilities were used or how much health anyone had."}


def run(mutate):
    n = copy.deepcopy(faithful())
    mutate(n)
    return fightnote.check_note(n, BRIEF, VOCAB)


def types(gate):
    return {v["type"] for v in gate["violations"]}


def test_there_are_enough_causes_to_test_with():
    assert len(CAUSES) >= 3, [i["theme"] for i in BRIEF["items"]]


def test_faithful_note_passes():
    g = fightnote.check_note(faithful(), BRIEF, VOCAB)
    assert g["ok"], g["violations"]


def test_invented_number_caught():
    assert "number" in types(run(lambda n: n["factors"][0].update(text=n["factors"][0]["text"] + " You also had 99 assists.")))


def test_number_from_another_finding_caught():
    other = next(i for i in BRIEF["items"] if i["id"] != CAUSES[0]["id"] and i["numbers"] and not set(i["numbers"]) <= set(CAUSES[0]["numbers"]))
    stolen = [x for x in other["numbers"] if x not in CAUSES[0]["numbers"]][0]
    assert "number" in types(run(lambda n: n["factors"][0].update(text=f"There were {stolen:,.0f} of them.")))


def test_champion_not_in_the_brief_caught():
    assert "name" in types(run(lambda n: n["factors"][0].update(text=n["factors"][0]["text"] + " Vex was there.")))


def test_digits_in_link_and_unknown_caught():
    assert "number" in types(run(lambda n: n.update(link="This may have mattered after 10 minutes.")))
    assert "number" in types(run(lambda n: n.update(unknown="It cannot show 3 things.")))


def test_unhedged_link_caught():
    assert "hedge" in types(run(lambda n: n.update(link="These factors decided the fight.")))


def test_certain_cause_and_blame_caught():
    assert "tone" in types(run(lambda n: n.update(link="You lost this fight because you were alone, which may be fixable.")))
    assert "tone" in types(run(lambda n: n["factors"][0].update(text="Your teammates were trash.")))


def test_ordering_language_caught():
    assert "tone" in types(run(lambda n: n["factors"][0].update(text="You must always stay near allies.")))


def test_unknown_and_duplicate_refs_caught():
    assert "ref" in types(run(lambda n: n["factors"][0].update(ref="F99")))
    assert "duplicate" in types(run(lambda n: n["factors"].append(copy.deepcopy(n["factors"][0]))))


def test_factor_count_must_be_one_to_three():
    assert "structure" in types(run(lambda n: n.update(factors=[])))
    many = [{"ref": i["id"], "text": i["text"]} for i in BRIEF["items"][:4]]
    assert "structure" in types(run(lambda n: n.update(factors=many)))


def test_too_long_caught():
    assert "too_long" in types(run(lambda n: n.update(unknown=" ".join(["word"] * 40))))


def test_salience_top_skips_context_and_agrees_compares_the_first_factor():
    top = fightnote.salience_top(BRIEF, 2)
    assert len(top) == 2 and all(BY[t]["kind"] != "ctx" for t in top)
    assert fightnote.agrees({"factors": [{"ref": top[0], "text": ""}]}, BRIEF, 2) is True
    worst = min((i for i in BRIEF["items"] if i["kind"] != "ctx"), key=lambda i: i["score"])["id"]
    assert fightnote.agrees({"factors": [{"ref": worst, "text": ""}]}, BRIEF, 1) is False
    assert fightnote.agrees(None, BRIEF) is None


def test_generate_note_retries_with_the_violations_then_succeeds():
    calls = []

    def chat(model, system, user, schema, temperature=0.2, seed=7):
        calls.append(user)
        bad = copy.deepcopy(faithful())
        bad["link"] = "These factors decided the fight."
        return (bad if len(calls) == 1 else faithful()), "raw", {"seconds": 0.1}
    res = fightnote.generate_note(BRIEF, VOCAB, "fake", chat=chat)
    assert res["fallback"] is False and len(res["attempts"]) == 2
    assert "hedge" in calls[1] and calls[0].startswith("FIGHT: ")


def test_generate_note_falls_back_after_all_retries_fail():
    chat = lambda model, system, user, schema, temperature=0.2, seed=7: ({"factors": []}, "raw", {"seconds": 0.1})
    res = fightnote.generate_note(BRIEF, VOCAB, "fake", retries=1, chat=chat)
    assert res["fallback"] is True and res["report"] is None and len(res["attempts"]) == 2


def test_malformed_model_output_never_raises_and_is_rejected():
    ref0 = CAUSES[0]["id"]
    bad = [
        {"factors": [{"ref": ["F1"], "text": "x"}], "link": "It may help.", "unknown": "Nothing."},
        {"factors": [{"ref": ref0, "text": None}], "link": "It may help.", "unknown": "Nothing."},
        {"factors": [{"ref": ref0, "text": ["a"]}], "link": "It may help.", "unknown": "Nothing."},
        {"factors": ["not a dict"], "link": "It may help.", "unknown": "Nothing."},
        {"factors": [{"ref": ref0}], "link": "It may help.", "unknown": "Nothing."},
        {"factors": [{"ref": ref0, "text": "   "}], "link": "It may help.", "unknown": "Nothing."},
        {"factors": [{"ref": ref0, "text": "ok"}], "link": ["may"], "unknown": 5},
        {"factors": "F1", "link": "It may help.", "unknown": "Nothing."},
        ["a list"], None, "text",
    ]
    for note in bad:
        g = fightnote.check_note(note, BRIEF, VOCAB)
        assert g["ok"] is False and g["violations"], note


def test_missing_text_is_a_structure_violation():
    assert "structure" in types(run(lambda n: n["factors"][0].pop("text")))


def test_number_words_ordinals_and_glued_digits_caught():
    assert "number_word" in types(run(lambda n: n["factors"][0].update(text=n["factors"][0]["text"] + " It happened twice.")))
    assert "number_word" in types(run(lambda n: n["factors"][0].update(text=n["factors"][0]["text"] + " That was seventy percent.")))
    assert "number_word" in types(run(lambda n: n["factors"][0].update(text=n["factors"][0]["text"] + " It was the fifth kill.")))
    assert "number" in types(run(lambda n: n["factors"][0].update(text=n["factors"][0]["text"] + " Everyone was lvl18.")))


def test_number_words_are_not_allowed_in_link_and_unknown():
    assert "number_word" in types(run(lambda n: n.update(link="This may have mattered after ten minutes.")))
    assert "number_word" in types(run(lambda n: n.update(unknown="It cannot show both sides.")))


def test_invented_objective_or_event_caught_but_not_when_the_finding_has_it():
    assert "event" in types(run(lambda n: n["factors"][0].update(text=n["factors"][0]["text"] + " The enemy took Baron Nashor.")))
    assert "event" in types(run(lambda n: n.update(unknown="The data cannot show whether Flash was available.")))


def test_certainty_wording_beyond_because_caught():
    assert "tone" in types(run(lambda n: n.update(link="The gap led to the loss, which may be fixable.")))
    assert "tone" in types(run(lambda n: n["factors"][0].update(text="Your side lost because Vex was alone.")))
    assert "tone" in types(run(lambda n: n.update(link="The gap decided the fight and it may be fixable.")))


def test_real_finding_texts_fit_the_factor_word_limit():
    longest = max(len(i["text"].split()) for i in BRIEF["items"])
    assert longest <= fightnote.MAX_WORDS["factor"] - 10, longest   # room to add a few words of its own


def test_agrees_tolerates_odd_notes():
    for odd in ({"factors": []}, {"factors": ["x"]}, {"factors": [{"ref": 5}]}, {"factors": None}, [], "x"):
        assert fightnote.agrees(odd, BRIEF) is None


testkit.run(globals())
