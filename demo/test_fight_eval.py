"""Tests for demo/eval_fight_llm.py (record building and summary) and demo/compare_runs.py, with a fake model: no GPU, no dataset."""
import copy, pathlib, random, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import coach, compare_runs, eval_fight_llm, fightfacts, fightrules, fixture_fight as fx, testkit

VOCAB = coach.Vocab({}, {c: c for c in fx.CHAMPS})
match, tl = fx.make_world(events=fx.LOST_FIGHT, positions={2: fx.FAR_US})


def fake_chat(good=True):
    """A model that copies the first 'possible factor against' finding of the brief it is given."""
    def chat(model, system, user, schema, temperature=0.2, seed=7):
        line = next(l for l in user.splitlines() if "possible factor against" in l)
        note = {"factors": [{"ref": line.split()[0], "text": line.split("]: ", 1)[1]}],
                "link": "This may have mattered early." if good else "This decided it.", "unknown": "The data cannot show how abilities were used."}
        return note, "raw", {"seconds": 0.5, "tokens_per_s": 50.0, "prompt_tokens": 300, "output_tokens": 80}
    return chat


def test_evaluate_one_builds_a_record():
    rec = eval_fight_llm.evaluate_one(match, tl, 1, random.Random(1), VOCAB, "fake", chat=fake_chat())
    assert rec["match"] == "TEST_1" and rec["fight_id"].endswith("_F01") and rec["outcome"] == "lost"
    assert rec["first_ok"] is True and rec["final_ok"] is True and rec["attempts"] == 1
    assert rec["agrees_top3"] in (True, False) and rec["brief"].startswith("FIGHT: ") and rec["note"]["factors"]


def test_evaluate_one_records_a_failing_first_attempt():
    rec = eval_fight_llm.evaluate_one(match, tl, 1, random.Random(1), VOCAB, "fake", retries=0, chat=fake_chat(good=False))
    assert rec["first_ok"] is False and rec["final_ok"] is False and rec["agrees_top3"] is None
    assert {v["type"] for v in rec["first_violations"]} == {"hedge"}


def test_evaluate_one_returns_none_without_a_fight_with_kills():
    m, t = fx.make_world(events=[fx.elite(600, 1, 100)])
    assert eval_fight_llm.evaluate_one(m, t, 1, random.Random(1), VOCAB, "fake", chat=fake_chat()) is None


def test_summarise_counts():
    rec = eval_fight_llm.evaluate_one(match, tl, 1, random.Random(1), VOCAB, "fake", chat=fake_chat())
    s = eval_fight_llm.summarise([rec, copy.deepcopy(rec), {"match": "X", "error": "boom"}])
    assert s["n"] == 2 and s["errors"] == 1 and s["first_ok"] == 2 and s["agree_top3"].endswith("/2") and s["violations"] == {}


def rows(first_oks, bad_numbers=0):
    return {(f"M{i}", None): {"match": f"M{i}", "first_ok": ok, "first_stats": {"numbers": 10, "numbers_bad": bad_numbers}} for i, ok in enumerate(first_oks)}


def test_compare_detects_a_clear_improvement():
    res = compare_runs.compare(rows([False] * 40 + [True] * 10), rows([True] * 50))
    assert res["n"] == 50 and res["first_ok_range"][0] > 0 and res["b_clearly_better"] is True


def test_compare_does_not_call_equal_runs_better_and_needs_numbers_not_worse():
    assert compare_runs.compare(rows([True, False] * 25), rows([True, False] * 25))["b_clearly_better"] is False
    worse_numbers = compare_runs.compare(rows([False] * 40 + [True] * 10), rows([True] * 50, bad_numbers=2))
    assert worse_numbers["first_ok_range"][0] > 0 and worse_numbers["b_clearly_better"] is False


def test_compare_with_no_shared_items():
    assert compare_runs.compare(rows([True]), {("Z", None): rows([True])[("M0", None)]})["n"] == 0


testkit.run(globals())
