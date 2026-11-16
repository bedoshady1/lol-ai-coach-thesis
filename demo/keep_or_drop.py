"""Apply the committed keep-or-drop rule (research/train/keep_or_drop_rule_v1.json) to the 300-brief comparison and print the verdict.

Every threshold is read from the rule file; nothing is hard-coded here. The paired statistics come from demo/compare_runs.py (bootstrap,
2,000 resamples, 95% range): the rule file must say ci_level 0.95, because that is the only level compare_runs computes.
Verdict KEEP only if: enough shared items; the pooled (reports + fight notes) first-attempt pass difference, tuned minus stock, has a 95%
range whose lower end is above the rule's bound; the numbers-verified difference is not below the rule's minimum, pooled and on each task;
and the tuned model is at most max_slowdown times slower on each task. Otherwise DROP (keep stock), stated plainly.
Secondary measures are printed for the record and never change the verdict.
Usage: python demo/keep_or_drop.py [--rule research/train/keep_or_drop_rule_v1.json] [--fewshot p4_fewshot] [--eval-dir DIR] [--write]
"""
import argparse, json, pathlib, statistics, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import compare_runs, trainkit

RULE = trainkit.PUBLIC / "keep_or_drop_rule_v1.json"
EVAL = trainkit.ROOT / "research" / "llm_eval"
NEEDED = ("baseline", "candidate", "tasks", "min_shared", "ci_level", "first_ok_diff_lower_bound_above", "numbers_verified_diff_min", "max_slowdown")


def load_rule(path=RULE):
    rule = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    missing = [k for k in NEEDED if k not in rule]
    if missing:
        raise ValueError(f"rule file lacks {missing}")
    if rule["ci_level"] != 0.95:
        raise ValueError("compare_runs.py computes 95% ranges only; the rule must say ci_level 0.95")
    return rule


def runs(tag, tasks, eval_dir):
    """{task: (rows, errors, unreadable)} for one variant tag."""
    return {t: compare_runs.load_with_stats(pathlib.Path(eval_dir) / f"{tag}_{t}.jsonl") for t in tasks}


def pooled(rows_by_task):
    return {(t,) + k: r for t, rows in rows_by_task.items() for k, r in rows.items()}


def slowdown(rows_a, rows_b):
    shared = set(rows_a) & set(rows_b)
    a = statistics.mean(rows_a[k]["seconds_first"] for k in shared)
    b = statistics.mean(rows_b[k]["seconds_first"] for k in shared)
    return b / a if a else float("inf")


def decide(rule, base, cand):
    """base, cand: {task: rows}. Returns (keep, reasons, details). Pure."""
    reasons, details = [], {"tasks": {}}
    for t in rule["tasks"]:
        c = compare_runs.compare(base[t], cand[t], min_shared=rule["min_shared"])
        if not c["n"]:
            return False, [f"{t}: no shared items"], details
        c["slowdown"] = slowdown(base[t], cand[t])
        details["tasks"][t] = c
        if not c["enough"]:
            reasons.append(f"{t}: only {c['n']} shared items (rule needs {rule['min_shared']})")
        if c["numbers_diff"] < rule["numbers_verified_diff_min"]:
            reasons.append(f"{t}: numbers verified lower than stock ({100 * c['numbers_diff']:+.2f} points)")
        if c["slowdown"] > rule["max_slowdown"]:
            reasons.append(f"{t}: {c['slowdown']:.2f} times slower than stock (rule allows {rule['max_slowdown']})")
        if c["brief_mismatch"]:
            reasons.append(f"{t}: {c['brief_mismatch']} shared items have different briefs: not like for like")
    if rule.get("pooled_first_ok", True):
        p = compare_runs.compare(pooled({t: base[t] for t in rule["tasks"]}), pooled({t: cand[t] for t in rule["tasks"]}), min_shared=rule["min_shared"])
        details["pooled"] = p
        if p["first_ok_range"][0] <= rule["first_ok_diff_lower_bound_above"]:
            reasons.append(f"pooled first-attempt pass: 95% range {100 * p['first_ok_range'][0]:+.1f} to {100 * p['first_ok_range'][1]:+.1f} points does not lie above {100 * rule['first_ok_diff_lower_bound_above']:+.1f}")
        if p["numbers_diff"] < rule["numbers_verified_diff_min"]:
            reasons.append(f"pooled numbers verified lower than stock ({100 * p['numbers_diff']:+.2f} points)")
    else:   # the rule may instead ask for a clear gain on every task
        for t, c in details["tasks"].items():
            if c["first_ok_range"][0] <= rule["first_ok_diff_lower_bound_above"]:
                reasons.append(f"{t} first-attempt pass: 95% range lower end {100 * c['first_ok_range'][0]:+.1f} points is not above {100 * rule['first_ok_diff_lower_bound_above']:+.1f}")
    return not reasons, reasons, details


def secondary(tag_rows):
    """{tag: {task: summary}} of the reported-only measures. Pure."""
    out = {}
    for tag, by_task in tag_rows.items():
        out[tag] = {}
        for t, rows in by_task.items():
            rs = list(rows.values())
            n = len(rs)
            if not n:
                continue
            nums = sum(r["first_stats"]["numbers"] for r in rs)
            names = sum(r["first_stats"]["names"] for r in rs)
            s = {"n": n, "first_ok": sum(r["first_ok"] for r in rs), "final_ok": sum(r["final_ok"] for r in rs),
                 "numbers_verified": f"{nums - sum(r['first_stats']['numbers_bad'] for r in rs)}/{nums}",
                 "names_verified": f"{names - sum(r['first_stats']['names_bad'] for r in rs)}/{names}",
                 "output_tokens_mean": round(statistics.mean(r["output_tokens"] or 0 for r in rs)),
                 "words_mean": round(statistics.mean(r["first_words"] or 0 for r in rs)),
                 "seconds_first_mean": round(statistics.mean(r["seconds_first"] or 0 for r in rs), 2)}
            if t == "fight2":   # v4 notes: how the accepted verdicts are spread (reported only)
                import collections
                s["verdicts"] = dict(collections.Counter(str((r.get("final_output") or {}).get("verdict")) for r in rs if r.get("final_ok")))
            if t == "fight":
                usable = [r for r in rs if r.get("scored", 0) > 3 and r.get("agrees_top3") is not None]
                s["agree_top3_scored_over_3"] = f"{sum(r['agrees_top3'] for r in usable)}/{len(usable)}"
            out[tag][t] = s
    return out


def pairwise(rows_a, rows_b):
    """Fight notes: share of shared items with the same top factor, and mean overlap (Jaccard) of the chosen findings. Pure."""
    shared = [k for k in set(rows_a) & set(rows_b) if rows_a[k].get("first_refs") and rows_b[k].get("first_refs")]
    if not shared:
        return {"n": 0}
    same = sum(rows_a[k]["first_refs"][0] == rows_b[k]["first_refs"][0] for k in shared)
    jac = statistics.mean(len(set(rows_a[k]["first_refs"]) & set(rows_b[k]["first_refs"])) / len(set(rows_a[k]["first_refs"]) | set(rows_b[k]["first_refs"])) for k in shared)
    return {"n": len(shared), "same_top": same, "jaccard_mean": round(jac, 3)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rule", default=str(RULE))
    ap.add_argument("--fewshot", default=None, help="tag of the few-shot run (reported only); missing files are skipped")
    ap.add_argument("--write", action="store_true", help="also write research/train/comparison_v1.json")
    ap.add_argument("--eval-dir", default=str(EVAL))
    a = ap.parse_args()
    rule = load_rule(a.rule)
    a.fewshot = a.fewshot or rule.get("fewshot", "p4_fewshot")
    base, cand = runs(rule["baseline"], rule["tasks"], a.eval_dir), runs(rule["candidate"], rule["tasks"], a.eval_dir)
    for tag, r in ((rule["baseline"], base), (rule["candidate"], cand)):
        for t, (rows, err, bad) in r.items():
            print(f"{tag} {t}: {len(rows)} usable records, {err} error records, {bad} unreadable lines")
    keep, reasons, det = decide(rule, {t: v[0] for t, v in base.items()}, {t: v[0] for t, v in cand.items()})
    for t, c in det["tasks"].items():
        print(f"{t}: shared {c['n']}; first-attempt pass {100 * c['first_ok_diff']:+.1f} points (95% range {100 * c['first_ok_range'][0]:+.1f} to "
              f"{100 * c['first_ok_range'][1]:+.1f}); numbers verified {100 * c['numbers_diff']:+.2f} points; slowdown {c['slowdown']:.2f}x")
    if "pooled" in det:
        p = det["pooled"]
        print(f"pooled: shared {p['n']}; first-attempt pass {100 * p['first_ok_diff']:+.1f} points (95% range {100 * p['first_ok_range'][0]:+.1f} to {100 * p['first_ok_range'][1]:+.1f})")
    print("VERDICT:", "KEEP the tuned model" if keep else "DROP the tuned model, keep stock qwen3:8b")
    for r in reasons:
        print("  -", r)
    tags = {rule["baseline"]: {t: v[0] for t, v in base.items()}, rule["candidate"]: {t: v[0] for t, v in cand.items()}}
    few = runs(a.fewshot, rule["tasks"], a.eval_dir) if all((pathlib.Path(a.eval_dir) / f"{a.fewshot}_{t}.jsonl").exists() for t in rule["tasks"]) else None
    if few:
        tags[a.fewshot] = {t: v[0] for t, v in few.items()}
    sec = secondary(tags)
    pw = {f"{x} vs {y}": pairwise(tags[x]["fight"], tags[y]["fight"]) for i, x in enumerate(tags) for y in list(tags)[i + 1:]} if "fight" in rule["tasks"] else {}
    print("secondary (reported only):", json.dumps(sec, indent=1))
    print("fight notes, pairwise agreement:", json.dumps(pw))
    if a.write:
        doc = {"rule": a.rule, "verdict": "KEEP" if keep else "DROP", "reasons": reasons, "secondary": sec, "pairwise": pw,
               "tasks": {t: {k: c[k] for k in ("n", "first_ok_diff", "first_ok_range", "numbers_diff", "numbers_range", "slowdown")} for t, c in det["tasks"].items()},
               "pooled": {k: det["pooled"][k] for k in ("n", "first_ok_diff", "first_ok_range", "numbers_diff", "numbers_range")} if "pooled" in det else None}
        (trainkit.PUBLIC / rule.get("output", f"comparison_{trainkit.VERSION}.json")).write_text(json.dumps(doc, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
