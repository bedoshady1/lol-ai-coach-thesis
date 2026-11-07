"""Tests for the retry loop shared by every task in demo/coach.py (generate_task) and for coach.generate on top of it. Fake model, no GPU."""
import pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import coach, testkit

VOCAB = coach.Vocab({}, {"Lux": "Lux"})
BRIEF = {"context": "Test match.", "ctx_numbers": [], "ctx_names": [], "items": []}
REPORT = {"opening": "A good game to learn from.", "closing": "Keep going.", "went_well": [], "team_context": [], "work_on": [], "build_checks": []}


def test_report_generate_still_works_after_the_loop_was_shared():
    res = coach.generate(BRIEF, VOCAB, "fake", chat=lambda *a, **k: (REPORT, "raw", {"seconds": 0.1}))
    assert res["fallback"] is False and res["report"] == REPORT and len(res["attempts"]) == 1


def test_generate_task_retries_with_the_violations_then_succeeds():
    calls = []

    def chat(model, system, user, schema, temperature=0.2, seed=7):
        calls.append((system, user, seed))
        return ({"answer": "bad"} if len(calls) == 1 else {"answer": "good"}), "raw", {"seconds": 0.1}
    check = lambda r: {"ok": r == {"answer": "good"}, "violations": [{"type": "demo", "where": "answer", "detail": "not good"}], "stats": {}}
    res = coach.generate_task("USER", "SYSTEM", {}, check, "fake", chat=chat)
    assert res["fallback"] is False and len(res["attempts"]) == 2 and res["report"] == {"answer": "good"}
    assert calls[0][:2] == ("SYSTEM", "USER") and "demo: not good" in calls[1][1] and calls[1][2] == calls[0][2] + 1


def test_generate_task_falls_back_when_every_attempt_fails():
    check = lambda r: {"ok": False, "violations": [{"type": "demo", "where": "x", "detail": "no"}], "stats": {}}
    res = coach.generate_task("U", "S", {}, check, "fake", retries=1, chat=lambda *a, **k: ({}, "raw", {"seconds": 0.1}))
    assert res["fallback"] is True and res["report"] is None and len(res["attempts"]) == 2


testkit.run(globals())
