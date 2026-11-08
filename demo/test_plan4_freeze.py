"""Tests for trainkit.py and freeze_briefs.py (keys, identifier guard, split, manifest, frozen-file check). No dataset, no model."""
import json, pathlib, sys, tempfile
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import freeze_briefs, trainkit, testkit
import fixture_plan4 as fx4

IDS = [f"EUW1_{7000000000 + i}" for i in range(1000)]


def test_opaque_keys_and_hashes_are_short_deterministic_and_never_look_like_a_puuid():
    assert trainkit.opaque(IDS[0]) == trainkit.opaque(IDS[0]) and len(trainkit.opaque(IDS[0])) == 16
    assert len({trainkit.opaque(m) for m in IDS}) == len(IDS)
    assert len(trainkit.sha("x")) == 32 and trainkit.identifier_problems([trainkit.sha("x"), trainkit.opaque(IDS[0])]) == []


def test_identifier_guard_catches_riot_ids_puuids_match_ids_and_identifier_keys():
    for bad in ("played by Faker#KR1", "x" * 78, "match EUW1_7703819561 was close", {"puuid": "abc"}, {"a": [{"riotIdGameName": "x"}]}):
        assert trainkit.identifier_problems(bad), bad


def test_identifier_guard_accepts_real_brief_texts():
    for task, brief in (("report", fx4.report_brief()), ("fight", fx4.fight_brief())):
        assert trainkit.identifier_problems(trainkit.TASKS[task]["text"](brief)) == [], task
        assert trainkit.identifier_problems(brief) == [], task


def test_split_is_disjoint_deterministic_and_sized():
    pool, train = freeze_briefs.split_plan(IDS, test_pool=400)
    assert len(pool) == 400 and len(train) == 600 and not set(pool) & set(train) and set(pool) | set(train) == set(IDS)
    assert (pool, train) == freeze_briefs.split_plan(list(reversed(IDS)), test_pool=400)   # input order does not matter


def test_pick_test_takes_the_first_n_built_items_and_refuses_a_short_pool():
    res = [(f"M{i}", {"key": f"r{i}"} if i % 3 else None, {"key": f"f{i}"}) for i in range(10)]
    reports, fights = freeze_briefs.pick_test(res, n=5)
    assert [r["key"] for r in reports] == ["r1", "r2", "r4", "r5", "r7"] and len(fights) == 5
    try:
        freeze_briefs.pick_test(res, n=8)
    except SystemExit:
        return
    raise AssertionError("a pool with too few report briefs was accepted")


def test_manifest_has_no_match_ids_and_no_test_key_among_training_matches():
    pool, train = freeze_briefs.split_plan(IDS[:20], test_pool=4)
    test_r = [{**fx4.item("report", i), "key": trainkit.opaque(m)} for i, m in enumerate(pool[:2])]
    test_f = [{**fx4.item("fight", i), "key": trainkit.opaque(m)} for i, m in enumerate(pool[:2])]
    train_items = [{**fx4.item("report", i), "key": trainkit.opaque(m)} for i, m in enumerate(train[:3])]
    man = freeze_briefs.manifest(test_r, test_f, train, train_items, {"test_pool": 4})
    assert trainkit.identifier_problems(man) == [] and "EUW1_" not in json.dumps(man)
    test_keys = {k for k, _, _ in man["test"]["report"] + man["test"]["fight"]}
    assert not test_keys & set(man["train_matches"]) and man["counts"]["train_report"] == 3 and man["counts"]["test_fight"] == 2
    assert man["test"]["fight"][0][1] == "F01" and man["test"]["report"][0][1] is None


def test_load_frozen_refuses_a_brief_that_no_longer_matches_the_manifest():
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        it = fx4.item("fight", 1)
        man = freeze_briefs.manifest([], [it], ["TRAIN_1"], [], {})
        (d / "m.json").write_text(json.dumps(man), encoding="utf-8")
        (d / "frozen_test.jsonl").write_text(json.dumps(it) + "\n", encoding="utf-8")
        assert [x["key"] for x in trainkit.load_frozen("test", "fight", d, d / "m.json")] == [it["key"]]
        it["brief"]["items"][0]["text"] += " changed"
        (d / "frozen_test.jsonl").write_text(json.dumps(it) + "\n", encoding="utf-8")
        try:
            trainkit.load_frozen("test", "fight", d, d / "m.json")
        except ValueError:
            return
        raise AssertionError("a changed test brief was accepted")


def test_load_frozen_refuses_a_training_item_outside_the_committed_list():
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        it = fx4.item("report", 1)
        (d / "m.json").write_text(json.dumps(freeze_briefs.manifest([], [], [], [], {})), encoding="utf-8")
        (d / "frozen_train.jsonl").write_text(json.dumps(it) + "\n", encoding="utf-8")
        try:
            trainkit.load_frozen("train", "report", d, d / "m.json")
        except ValueError:
            return
        raise AssertionError("a training item that is not in the manifest was accepted")


def test_read_jsonl_skips_a_cut_off_last_line_and_capturing_keeps_raw_text():
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "x.jsonl"
        p.write_text('{"a": 1}\n{"a": 2', encoding="utf-8")
        assert trainkit.read_jsonl(p) == [{"a": 1}] and trainkit.read_jsonl(pathlib.Path(d) / "missing.jsonl") == []
    cap = trainkit.capturing(lambda *a, **k: ({"x": 1}, '{"x": 1}', {}))
    cap("m", "s", "u", {}, seed=3)
    assert cap.raws == ['{"x": 1}']


def test_token_estimate_errs_high_against_the_day1_ratios():
    assert trainkit.est_tokens(3940, 0) == 1010 and trainkit.est_tokens(0, 2600) == 1000
    assert trainkit.est_tokens(3940, 1900) >= 3940 / 3.94 + 1900 / 2.66   # the lowest measured ratios give fewer tokens


testkit.run(globals())
