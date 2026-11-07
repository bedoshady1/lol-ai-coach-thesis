"""Gate and brief tests for section H (lessons from higher ranks) in demo/coach.py. Synthetic facts and table, fake vocabulary, no model."""
import pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import coach, ddnames, lessons, lessontable, testkit
from engine import pick
from fixture_lessons import DB, NAMES, row

CHAMPS = {"Ahri": "Ahri", "Zed": "Zed", "Lux": "Lux"}
EXTRA = ddnames.vocab_extra(NAMES, DB)


def brief_with_lessons():
    rows = ([row(grp="PLATINUM", win=1, cs10=80) for _ in range(30)]
            + [row(grp="PLATINUM", win=0, cs10=70, keystone="Summon Aery") for _ in range(30)])
    tab = lessontable.build(rows)
    f = {"player": {"champion": "Ahri", "role": "MIDDLE", "kills": 2, "deaths": 5, "assists": 3}, "lane_opponent": {"champion": "Zed"},
         "match": {"won": False, "duration_min": 28.4}, "summary": {}}
    lessons.attach(f, row(win=0, cs10=68, keystone="Summon Aery"), "GOLD", tab)
    vocab = coach.Vocab({}, CHAMPS, extra=EXTRA)
    return coach.make_brief(f, lessons.insights(f), vocab, pick), vocab


def faithful(brief):
    r = {"opening": "A tough game on Ahri, with clear things to try.", "closing": "Keep going.", "went_well": [], "team_context": [],
         "work_on": [], "build_checks": [], "lessons": []}
    for i in brief["items"]:
        r[{"H": "lessons"}[i["id"][0]]].append({"ref": i["id"], "text": i["text"]})
    return r


def types(g):
    return {v["type"] for v in g["violations"]}


def test_lessons_become_section_h_with_their_numbers_and_rune_names():
    brief, _ = brief_with_lessons()
    ids = [i["id"] for i in brief["items"]]
    assert ids == ["H1", "H2"] and all(i["kind"] == "lesson" for i in brief["items"])
    k = next(i for i in brief["items"] if "keystone" in i["text"])
    assert {"Electrocute", "Summon Aery"} <= set(k["names"]) and {100.0, 0.0, 30.0} <= set(k["numbers"])
    text = coach.brief_text(brief)
    assert "LESSONS FROM HIGHER RANKS:" in text and "  H1: " in text


def test_faithful_lessons_pass_the_gate():
    brief, vocab = brief_with_lessons()
    g = coach.check(faithful(brief), brief, vocab)
    assert g["ok"], g["violations"]


def test_invented_rune_and_spell_in_a_lesson_are_caught():
    brief, vocab = brief_with_lessons()
    r = faithful(brief)
    r["lessons"][0]["text"] += " Conqueror with Teleport is common too."
    assert "name" in types(coach.check(r, brief, vocab))


def test_rune_name_from_another_finding_is_caught_per_finding():
    brief, vocab = brief_with_lessons()
    r = faithful(brief)
    other = next(e for e in r["lessons"] if "keystone" not in e["text"])
    other["text"] += " Winners took Electrocute."
    assert "name" in types(coach.check(r, brief, vocab))


def test_causal_wording_in_a_lesson_is_caught_but_not_elsewhere():
    brief, vocab = brief_with_lessons()
    r = faithful(brief)
    r["lessons"][0]["text"] = "Winning players took Electrocute, which is why they won."
    assert "tone" in types(coach.check(r, brief, vocab))
    r2 = faithful(brief)
    r2["closing"] = "This happened because the game was long."  # CAUSAL applies to section H only
    assert coach.check(r2, brief, vocab)["ok"]


def test_missing_lessons_section_is_flagged_only_when_the_brief_has_h():
    brief, vocab = brief_with_lessons()
    r = faithful(brief)
    del r["lessons"]
    assert "structure" in types(coach.check(r, brief, vocab))
    empty = {"context": "x", "ctx_numbers": [], "ctx_names": ["Ahri"], "items": []}
    old = {k: v for k, v in faithful(empty).items() if k != "lessons"}
    assert coach.check(old, empty, vocab)["ok"]


def test_uncovered_lesson_is_caught():
    brief, vocab = brief_with_lessons()
    r = faithful(brief)
    r["lessons"].pop()
    assert "coverage" in types(coach.check(r, brief, vocab))


def test_schema_and_prompt_know_section_h():
    assert "lessons" in coach.SCHEMA["required"] and coach.SECTIONS["lessons"] == "H"
    assert "H = lessons" in coach.SYSTEM and "Never say it caused" in coach.SYSTEM


def test_extra_names_are_seen_by_the_vocabulary_and_common_words_are_not():
    vocab = coach.Vocab({}, CHAMPS, extra=EXTRA)
    assert vocab.find("Flash and Ignite with Plated Steelcaps, maxing Q") == {"Flash", "Ignite", "Plated Steelcaps", "Q"}
    assert vocab.find("You healed and flashed; quick wards.") == set()
    assert coach.Vocab({}, CHAMPS).find("Flash and Ignite") == set()  # default vocabulary unchanged


testkit.run(globals())
