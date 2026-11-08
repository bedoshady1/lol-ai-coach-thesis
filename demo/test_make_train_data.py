"""Tests for make_train_data.py with fake chat functions: what is kept, what is refused, resume, stats. No Ollama, no dataset."""
import json, pathlib, sys, tempfile, urllib.error
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import coach, fightnote, fightrules, make_train_data as mtd, trainkit, testkit
import fixture_plan4 as fx4

R_ITEMS = [fx4.item("report", i) for i in range(4)]
F_ITEMS = [fx4.item("fight", i) for i in range(4)]
quiet = lambda *a: None


def run(task, items, target, chat_for, d, retries=2):
    return mtd.generate(task, items, target, "fake", 101, 0.2, retries, pathlib.Path(d), chat_for, lambda p: fx4.vocab_for_task(task), log=quiet)


def test_faithful_answers_pass_the_real_gates():
    for task, items in (("report", R_ITEMS), ("fight", F_ITEMS)):
        b = items[0]["brief"]
        assert trainkit.TASKS[task]["check"](mtd.fake_answer(task, b), b, fx4.vocab_for_task(task))["ok"], task


def test_examples_are_the_inference_prompt_and_the_raw_answer():
    with tempfile.TemporaryDirectory() as d:
        assert run("fight", F_ITEMS, 2, mtd.fake_chat, d) == 2
        ex = trainkit.read_jsonl(pathlib.Path(d) / "train_fight.jsonl")
        assert len(ex) == 2 and ex[0]["attempt"] == 1 and ex[0]["key"] == "kf000" and "match" not in ex[0]
        sysm, user, ans = (m["content"] for m in ex[0]["messages"])
        assert sysm == fightnote.SYSTEM and user == fightrules.fight_brief_text(F_ITEMS[0]["brief"])
        assert json.loads(ans) == mtd.fake_answer("fight", F_ITEMS[0]["brief"])
        idx = trainkit.read_jsonl(pathlib.Path(d) / "index_fight.jsonl")
        assert idx[0]["match"] == "TEST_0" and idx[0]["kept"] and idx[0]["seed"] == 101


def test_report_examples_use_the_coach_prompt():
    with tempfile.TemporaryDirectory() as d:
        run("report", R_ITEMS, 1, mtd.fake_chat, d)
        ex = trainkit.read_jsonl(pathlib.Path(d) / "train_report.jsonl")[0]
        assert ex["messages"][0]["content"] == coach.SYSTEM and ex["messages"][1]["content"] == coach.brief_text(R_ITEMS[0]["brief"])


def test_resume_skips_tried_briefs_and_stops_at_the_target():
    with tempfile.TemporaryDirectory() as d:
        run("fight", F_ITEMS, 1, mtd.fake_chat, d)
        assert run("fight", F_ITEMS, 3, mtd.fake_chat, d) == 3
        keys = [r["key"] for r in trainkit.read_jsonl(pathlib.Path(d) / "index_fight.jsonl")]
        assert keys == ["kf000", "kf001", "kf002"]


def flaky(task, brief):
    """Fails the gate on the first attempt (an unhedged link), passes after the feedback."""
    def chat(model, system, user, schema, temperature=0.2, seed=7):
        ans = mtd.fake_answer(task, brief)
        if "PREVIOUS ANSWER" not in user:
            ans = {**ans, "link": "This decided it."}
        return ans, json.dumps(ans), {"seconds": 1.0}
    return chat


def test_a_pass_after_a_retry_is_stored_with_its_attempt_number_and_does_not_count_toward_the_target():
    with tempfile.TemporaryDirectory() as d:
        assert run("fight", F_ITEMS[:2], 5, flaky, d) == 0
        ex = trainkit.read_jsonl(pathlib.Path(d) / "train_fight.jsonl")
        assert [e["attempt"] for e in ex] == [2, 2] and "PREVIOUS ANSWER" not in ex[0]["messages"][1]["content"]
        assert json.loads(ex[0]["messages"][2]["content"])["link"].startswith("This may")


def test_no_example_without_a_gate_pass_or_when_raw_text_differs():
    always_bad = lambda task, brief: (lambda *a, **k: ({"factors": []}, "{}", {"seconds": 1.0}))
    liar = lambda task, brief: (lambda *a, **k: (mtd.fake_answer(task, brief), '{"other": 1}', {"seconds": 1.0}))
    with tempfile.TemporaryDirectory() as d:
        run("fight", F_ITEMS[:1], 1, always_bad, d)
        run("fight", F_ITEMS[1:2], 1, liar, d)
        assert trainkit.read_jsonl(pathlib.Path(d) / "train_fight.jsonl") == []
        assert [r["why"] for r in trainkit.read_jsonl(pathlib.Path(d) / "index_fight.jsonl")] == ["no gate pass", "raw text differs from the accepted answer"]


def test_identifier_guard_refuses_an_example():
    it = fx4.item("fight", 9)
    it["brief"]["context"] += " Player Somebody#EUW was there."
    with tempfile.TemporaryDirectory() as d:
        run("fight", [it], 1, mtd.fake_chat, d)
        assert trainkit.read_jsonl(pathlib.Path(d) / "train_fight.jsonl") == []
        assert trainkit.read_jsonl(pathlib.Path(d) / "index_fight.jsonl")[0]["why"].startswith("identifier guard")


def test_transient_errors_are_not_recorded_and_three_in_a_row_stop_the_run():
    def down(task, brief):
        def chat(*a, **k):
            raise urllib.error.URLError("refused")
        return chat
    with tempfile.TemporaryDirectory() as d:
        try:
            run("fight", F_ITEMS, 4, down, d)
        except SystemExit:
            assert not (pathlib.Path(d) / "index_fight.jsonl").exists()
            return
    raise AssertionError("the run did not stop")


def test_stats_are_aggregates_without_keys():
    with tempfile.TemporaryDirectory() as d:
        run("fight", F_ITEMS, 2, mtd.fake_chat, d)
        s = mtd.stats(pathlib.Path(d))
    assert s["fight"]["tried"] == 2 and s["fight"]["first_yield"] == 1.0 and s["fight"]["examples_first_attempt"] == 2
    assert "kf000" not in json.dumps(s) and "TEST_0" not in json.dumps(s) and trainkit.identifier_problems(s) == []


testkit.run(globals())
