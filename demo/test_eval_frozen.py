"""Tests for eval_frozen.py, fewshot.py and spotcheck.render_sheet with fake chat functions. No Ollama, no dataset."""
import json, pathlib, sys, tempfile, urllib.error
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import compare_runs, eval_frozen, fewshot, make_train_data as mtd, spotcheck, trainkit, testkit
import fixture_plan4 as fx4

quiet = lambda *a: None


def echo_chat(task):
    """Answers every brief faithfully; the brief is recovered from the user text."""
    briefs = {trainkit.TASKS[task]["text"](it["brief"]): it["brief"] for it in ITEMS[task]}

    def chat(model, system, user, schema, temperature=0.2, seed=7):
        ans = mtd.fake_answer(task, briefs[user.split("\n\nYOUR PREVIOUS")[0]])
        return ans, json.dumps(ans, indent=2), {"seconds": 2.0, "prompt_tokens": 600, "output_tokens": 150, "tokens_per_s": 50.0}
    return chat


ITEMS = {t: [fx4.item(t, i) for i in range(3)] for t in ("report", "fight")}


def run(task, d, chat=None, system=None):
    return eval_frozen.run(task, ITEMS[task], "fake", system, "p4_test", 11, 2, chat=chat or echo_chat(task),
                           vocab_for=lambda p: fx4.vocab_for_task(task), out_dir=d, log=quiet)


def test_records_use_opaque_keys_and_compare_runs_can_read_them():
    with tempfile.TemporaryDirectory() as d:
        jf = run("fight", d)
        recs = trainkit.read_jsonl(jf)
        assert [r["match"] for r in recs] == ["kf000", "kf001", "kf002"] and all(r["fight_id"] == "F01" for r in recs)
        r = recs[0]
        assert r["first_ok"] and r["scored"] >= 1 and r["first_refs"] and r["agrees_top3"] in (True, False) and r["first_words"] > 0
        assert "TEST_0" not in jf.read_text(encoding="utf-8")
        assert len(compare_runs.load(jf)) == 3


def test_report_records_and_resume():
    with tempfile.TemporaryDirectory() as d:
        run("report", d)
        jf = run("report", d)
        recs = trainkit.read_jsonl(jf)
        assert len(recs) == 3 and recs[0]["fight_id"] is None and "scored" not in recs[0] and recs[0]["first_output"]["opening"]


def test_transient_errors_write_nothing_other_errors_write_an_error_record():
    def down(*a, **k):
        raise urllib.error.URLError("refused")

    def broken(*a, **k):
        raise KeyError("boom")
    with tempfile.TemporaryDirectory() as d:
        try:
            run("fight", d, chat=down)
        except SystemExit:
            pass
        assert not (pathlib.Path(d) / "p4_test_fight.jsonl").exists()
        recs = trainkit.read_jsonl(run("fight", d, chat=broken))
        assert len(recs) == 3 and all("error" in r for r in recs)


def train_examples():
    out = []
    for task in ("report", "fight"):
        for i, it in enumerate(ITEMS[task]):
            ans = json.dumps(mtd.fake_answer(task, it["brief"]))
            user = trainkit.TASKS[task]["text"](it["brief"]) + (" padding" * i)
            out.append({"key": it["key"], "task": task, "attempt": 1, "messages": [{"role": "system", "content": ""}, {"role": "user", "content": user}, {"role": "assistant", "content": ans}]})
    lost, won = out[3], json.loads(json.dumps(out[4]))
    won["key"], won["messages"][1]["content"] = "kf999", won["messages"][1]["content"].replace("the enemy got more kills", "your side got more kills")
    noh = json.loads(json.dumps(out[0]))
    noh["key"], noh["messages"][1]["content"] = "kr999", noh["messages"][1]["content"].split("LESSONS FROM GAMES")[0]
    return out + [won, noh, {**out[1], "key": "kr500", "attempt": 2}]


def test_fewshot_rule_picks_one_per_group_closest_to_the_median_from_first_attempts_only():
    exs = train_examples()
    rep = fewshot.choose(exs, "report")
    assert [c["group"] for c in rep] == ["with H", "without H"] and rep[0]["key"] == "kr001" and rep[1]["key"] == "kr999"
    fig = fewshot.choose(exs, "fight")
    assert [c["group"] for c in fig] == ["lost", "won"] and fig[1]["key"] == "kf999"
    assert "kr500" not in [c["key"] for c in rep]


def test_fewshot_prompt_starts_with_the_task_prompt_and_holds_both_examples():
    exs = train_examples()
    p = fewshot.system_prompt("fight", fewshot.choose(exs, "fight"))
    assert p.startswith(trainkit.TASKS["fight"]["system"]) and "EXAMPLE 1 BRIEF:" in p and "EXAMPLE 2 ANSWER:" in p


def test_spot_check_sheet_is_blinded_and_the_key_names_the_writer():
    fights = [(f"PILOT_F{i:02d}", it["brief"]) for i, it in enumerate(ITEMS["fight"])]
    notes = {fid: mtd.fake_answer("fight", b) for fid, b in fights}
    md, key = spotcheck.render_sheet(fights, notes, {fights[0][0]: None}, "p4_stock", "p4_tuned")
    assert md.count("[ ] reasonable  [ ] debatable  [ ] wrong") == 3 and md.count("(no note passed the gate)") == 3
    assert set(key) == {f for f, _ in fights} and all(set(v.values()) == {"p4_stock", "p4_tuned"} for v in key.values())
    assert "p4_stock" not in md and "p4_tuned" not in md
    assert md == spotcheck.render_sheet(fights, notes, {fights[0][0]: None}, "p4_stock", "p4_tuned")[0]


testkit.run(globals())
