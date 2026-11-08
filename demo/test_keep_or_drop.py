"""Tests for keep_or_drop.py: the verdict follows the COMMITTED rule file (thresholds are read from it, never hard-coded). No model."""
import json, pathlib, sys, tempfile
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import keep_or_drop, testkit

RULE_FILE = HERE.parent / "research" / "train" / "keep_or_drop_rule_v1.json"


def rows(first_oks, bad=0, seconds=10.0, task="report", refs=None):
    return {(f"k{i}", None if task == "report" else "F01"): {"match": f"k{i}", "first_ok": ok, "final_ok": True, "seconds_first": seconds,
            "first_stats": {"numbers": 10, "numbers_bad": bad, "names": 2, "names_bad": 0}, "output_tokens": 600, "first_words": 120,
            "brief": f"b{i}", **({"scored": 5, "agrees_top3": True, "first_refs": refs or ["F2"]} if task == "fight" else {})}
            for i, ok in enumerate(first_oks)}


def runs(ok_r, ok_f, **kw):
    return {"report": rows(ok_r, task="report", **kw), "fight": rows(ok_f, task="fight", **kw)}


RULE = keep_or_drop.load_rule(RULE_FILE)
STOCK = runs([True] * 85 + [False] * 15, [True] * 94 + [False] * 6)
BETTER = runs([True] * 99 + [False], [True] * 99 + [False])


def test_committed_rule_holds_the_spec_values():
    assert RULE["min_shared"] == 100 and RULE["max_slowdown"] == 1.5 and RULE["numbers_verified_diff_min"] == 0.0
    assert RULE["first_ok_diff_lower_bound_above"] == 0.0 and RULE["ci_level"] == 0.95 and RULE["tasks"] == ["report", "fight"]
    assert RULE["baseline"] == "p4_stock" and RULE["candidate"] == "p4_tuned"


def test_clear_gain_with_equal_numbers_and_speed_is_kept():
    keep, reasons, det = keep_or_drop.decide(RULE, STOCK, BETTER)
    assert keep is True and reasons == [] and det["pooled"]["n"] == 200 and det["pooled"]["first_ok_range"][0] > 0


def test_no_gain_is_dropped():
    keep, reasons, _ = keep_or_drop.decide(RULE, STOCK, STOCK)
    assert keep is False and any("pooled first-attempt pass" in r for r in reasons)


def test_lower_numbers_on_one_task_drops_even_with_a_gain():
    cand = {"report": rows([True] * 99 + [False], bad=1), "fight": BETTER["fight"]}
    keep, reasons, _ = keep_or_drop.decide(RULE, STOCK, cand)
    assert keep is False and any(r.startswith("report: numbers verified lower") for r in reasons)


def test_too_slow_drops_and_the_limit_comes_from_the_rule_file():
    slow = runs([True] * 99 + [False], [True] * 99 + [False], seconds=14.0)   # 1.4 times slower
    assert keep_or_drop.decide(RULE, STOCK, slow)[0] is True
    with tempfile.TemporaryDirectory() as d:
        strict = {**json.loads(RULE_FILE.read_text(encoding="utf-8")), "max_slowdown": 1.2}
        p = pathlib.Path(d) / "rule.json"
        p.write_text(json.dumps(strict), encoding="utf-8")
        keep, reasons, _ = keep_or_drop.decide(keep_or_drop.load_rule(p), STOCK, slow)
    assert keep is False and any("times slower" in r for r in reasons)


def test_too_few_shared_items_is_dropped():
    small_stock = {t: dict(list(r.items())[:60]) for t, r in STOCK.items()}
    small_better = {t: dict(list(r.items())[:60]) for t, r in BETTER.items()}
    keep, reasons, _ = keep_or_drop.decide(RULE, small_stock, small_better)
    assert keep is False and any("shared items" in r for r in reasons)


def test_a_rule_without_a_95_percent_level_or_with_a_missing_field_is_refused():
    with tempfile.TemporaryDirectory() as d:
        for bad in ({**RULE, "ci_level": 0.9}, {k: v for k, v in RULE.items() if k != "max_slowdown"}):
            p = pathlib.Path(d) / "rule.json"
            p.write_text(json.dumps(bad), encoding="utf-8")
            try:
                keep_or_drop.load_rule(p)
            except ValueError:
                continue
            raise AssertionError(f"accepted {bad}")


def test_secondary_measures_exclude_fights_with_three_or_fewer_scored_findings():
    r = rows([True, True, False], task="fight")
    list(r.values())[0]["scored"] = 3
    s = keep_or_drop.secondary({"t": {"fight": r}})["t"]["fight"]
    assert s["agree_top3_scored_over_3"] == "2/2" and s["first_ok"] == 2 and s["numbers_verified"] == "30/30"


def test_pairwise_agreement_between_two_variants():
    a = rows([True] * 4, task="fight", refs=["F2", "F3"])
    b = rows([True] * 4, task="fight", refs=["F2"])
    list(b.values())[0]["first_refs"] = ["F4"]
    p = keep_or_drop.pairwise(a, b)
    assert p == {"n": 4, "same_top": 3, "jaccard_mean": round((0 + 0.5 * 3) / 4, 3)}


testkit.run(globals())
