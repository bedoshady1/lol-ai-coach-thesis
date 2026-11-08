"""Gate and brief tests for section H (lessons from higher ranks) in demo/coach.py. Synthetic facts and table, fake vocabulary, no model."""
import pathlib, re, sys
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
    assert "LESSONS FROM GAMES AT OR ABOVE THE STATED RANK:" in text and "HIGHER" not in text and "  H1: " in text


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


def test_schema_for_allows_no_entry_in_a_section_without_findings():
    brief, vocab = brief_with_lessons()
    with_h = coach.schema_for(brief)
    assert "maxItems" not in with_h["properties"]["lessons"]
    no_h = {**brief, "items": [i for i in brief["items"] if not i["id"].startswith("H")]}
    s = coach.schema_for(no_h)
    assert s["properties"]["lessons"]["maxItems"] == 0
    assert "maxItems" not in coach.SCHEMA["properties"]["lessons"]   # the shared schema is never changed
    for sec, pre in coach.SECTIONS.items():   # a section keeps its room exactly when the brief has an item of that kind
        assert ("maxItems" in s["properties"][sec]) == (not any(i["id"].startswith(pre) for i in no_h["items"]))


def test_schema_and_prompt_know_section_h():
    assert "lessons" in coach.SCHEMA["required"] and coach.SECTIONS["lessons"] == "H"
    assert "H = lessons" in coach.SYSTEM and "at or above the stated rank" in coach.SYSTEM and "higher-ranked" not in coach.SYSTEM


def test_extra_names_are_seen_by_the_vocabulary_and_common_words_are_not():
    vocab = coach.Vocab({}, CHAMPS, extra=EXTRA)
    assert vocab.find("Flash and Ignite with Plated Steelcaps, maxing Q") == {"Flash", "Ignite", "Plated Steelcaps", "Q"}
    assert vocab.find("You healed and flashed; quick wards.") == set()
    assert coach.Vocab({}, CHAMPS).find("Flash and Ignite") == set()  # default vocabulary unchanged


def master_brief():
    rows = ([row(grp="MASTER_PLUS", win=1, cs10=80) for _ in range(30)] + [row(grp="MASTER_PLUS", win=0, cs10=70) for _ in range(30)])
    tab = lessontable.build(rows)
    f = {"player": {"champion": "Ahri", "role": "MIDDLE", "kills": 2, "deaths": 5, "assists": 3}, "lane_opponent": {"champion": "Zed"},
         "match": {"won": False, "duration_min": 28.4}, "summary": {}}
    lessons.attach(f, row(win=0, cs10=68), "MASTER_PLUS", tab)
    vocab = coach.make_vocab(DB, NAMES, CHAMPS)
    return coach.make_brief(f, lessons.insights(f), vocab, pick), vocab


def test_same_rank_lesson_is_never_called_higher():
    brief, vocab = master_brief()
    h = brief["items"][0]
    assert h["same_rank"] is True and "at your own rank (Master and above)" in h["text"] and "higher" not in h["text"].lower()
    assert coach.check(faithful(brief), brief, vocab)["ok"]
    for bad in ("Winners in higher-ranked games had 80 CS.", "Players above your rank had 80 CS at minute 10.", "A higher rank usually has 80."):
        r = faithful(brief)
        r["lessons"][0]["text"] = bad
        assert "tone" in types(coach.check(r, brief, vocab)), bad
    other, v2 = brief_with_lessons()  # a lesson from a higher group may say so
    assert other["items"][0]["same_rank"] is False
    r = faithful(other)
    r["lessons"][0]["text"] = r["lessons"][0]["text"] + " Higher players did this."
    assert "tone" not in types(coach.check(r, other, v2))


def test_make_vocab_sees_rune_spell_and_boots_names_so_invented_ones_in_h_are_caught():
    brief, _ = brief_with_lessons()
    names = ddnames.Names(NAMES.keystone, {**NAMES.spell, 6: "Ghost"}, NAMES.champ_class)
    vocab = coach.make_vocab(DB, names, CHAMPS)
    assert vocab.has_extra and vocab.find("Conqueror with Flash and Plated Steelcaps, maxing Q") == {"Conqueror", "Flash", "Plated Steelcaps", "Q"}
    for invented in ("Conqueror", "Ghost", "Teleport", "Plated Steelcaps"):
        r = faithful(brief)
        r["lessons"][0]["text"] += f" {invented} is common too."
        bad = [v["detail"] for v in coach.check(r, brief, vocab)["violations"] if v["type"] == "name"]
        assert any(invented in d for d in bad), (invented, bad)


def test_brief_or_gate_with_h_items_and_a_plain_vocab_raises():
    brief, vocab = brief_with_lessons()
    plain_vocab = coach.Vocab({}, CHAMPS)
    assert not plain_vocab.has_extra
    for fn in (lambda: coach.check(faithful(brief), brief, plain_vocab), lambda: coach.generate(brief, plain_vocab, "m", chat=lambda *a, **k: (faithful(brief), "{}", {}))):
        try:
            fn()
        except ValueError as e:
            assert "extra" in str(e)
        else:
            raise AssertionError("expected ValueError")
    f = {"player": {"champion": "Ahri", "role": "MIDDLE", "kills": 2, "deaths": 5, "assists": 3}, "lane_opponent": {"champion": "Zed"},
         "match": {"won": False, "duration_min": 28.4}, "summary": {}, "lessons": [{"kind": "numeric", "measure": "cs10", "label": "CS at minute {m}", "scope": "s",
         "n_win": 30, "n_lose": 30, "minute": 10, "win": 80, "lose": 70, "you": 68, "score": 1.0}]}
    try:
        coach.make_brief(f, lessons.insights(f), plain_vocab, pick)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError from make_brief")
    empty = {"context": "x", "ctx_numbers": [], "ctx_names": ["Ahri"], "items": []}
    assert coach.check(faithful(empty), empty, plain_vocab)["ok"]  # no H items: the plain vocabulary is fine


def test_wider_causal_ban_in_h_only():
    brief, vocab = brief_with_lessons()
    for phrase in ("resulting in a win", "leading to wins", "due to this", "thanks to that", "this explains it", "that is a reason to try it",
                   "it improves your chances", "this explained it"):
        r = faithful(brief)
        r["lessons"][0]["text"] = f"Winners did this, {phrase}."
        assert "tone" in types(coach.check(r, brief, vocab)), phrase
    r = faithful(brief)
    r["closing"] = "Thanks to your effort, this is due to a good attitude, leading to growth."  # CAUSAL applies to section H only
    assert coach.check(r, brief, vocab)["ok"]


def test_system_prompt_contains_no_banned_causal_phrase_and_h_templates_stay_clean():
    for rx in coach.CAUSAL:
        assert not re.search(rx, coach.SYSTEM, flags=re.I), (rx, re.search(rx, coach.SYSTEM, flags=re.I).group(0))
    brief, vocab = brief_with_lessons()
    for i in brief["items"]:
        for rx in coach.CAUSAL:
            assert not re.search(rx, i["text"], flags=re.I), (rx, i["text"])


testkit.run(globals())
