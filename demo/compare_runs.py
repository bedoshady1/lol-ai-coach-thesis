"""Compare two evaluation runs (research/llm_eval/*.jsonl) on the matches (or fights) they share.

Reads the records written by demo/eval_llm.py (post-match reports) and demo/eval_fight_llm.py (fight notes). For every shared item:
first-attempt gate pass (0/1) and the share of numbers verified on the first attempt (a per-item share, averaged over items; this is not the
pooled rate the eval scripts print, so the two can differ slightly). Prints the paired mean differences (B minus A) with a 95% bootstrap range,
and the day-1 model-check rule (docs/superpowers/specs/2026-11-07-finetuned-coach-fight-notes-design.md, N10):
B counts as clearly better than A only if the first-attempt pass difference has a 95% range above zero AND the numbers-verified difference is not negative.
That verdict is refused (printed as not meaningful) when fewer than MIN_SHARED items are shared. Records with an "error" are left out of the
comparison but counted and printed, because a run that loses its hardest items to errors looks better than it is; a half-written last line is skipped.
Usage: python demo/compare_runs.py research/llm_eval/A.jsonl research/llm_eval/B.jsonl
"""
import json, pathlib, random, sys

MIN_SHARED = 100


def load_with_stats(path):
    """(rows keyed by (match, fight_id), number of error records, number of unreadable lines)."""
    rows, errors, bad = {}, 0, 0
    for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except ValueError:   # a run killed in the middle of a write leaves a cut-off last line
            bad += 1
            continue
        if "error" in r:
            errors += 1
            continue
        rows[(r["match"], r.get("fight_id"))] = r
    return rows, errors, bad


def load(path):
    return load_with_stats(path)[0]


def numbers_rate(r):
    s = r["first_stats"]
    return 1.0 if not s["numbers"] else 1 - s["numbers_bad"] / s["numbers"]


def bootstrap(diffs, boots=2000, seed=1):
    rng = random.Random(seed)
    means = sorted(sum(diffs[rng.randrange(len(diffs))] for _ in diffs) / len(diffs) for _ in range(boots))
    return means[int(0.025 * boots)], means[int(0.975 * boots)]


def compare(rows_a, rows_b, min_shared=MIN_SHARED):
    shared = sorted(set(rows_a) & set(rows_b), key=str)
    if not shared:
        return {"n": 0}
    d_ok = [float(rows_b[k]["first_ok"]) - float(rows_a[k]["first_ok"]) for k in shared]
    d_num = [numbers_rate(rows_b[k]) - numbers_rate(rows_a[k]) for k in shared]
    lo, hi = bootstrap(d_ok)
    nlo, nhi = bootstrap(d_num)
    mean = lambda xs: sum(xs) / len(xs)
    enough = len(shared) >= min_shared
    return {"n": len(shared), "only_a": len(set(rows_a) - set(rows_b)), "only_b": len(set(rows_b) - set(rows_a)), "enough": enough,
            "brief_mismatch": sum(1 for k in shared if rows_a[k].get("brief") != rows_b[k].get("brief")),
            "first_ok_diff": mean(d_ok), "first_ok_range": (lo, hi), "numbers_diff": mean(d_num), "numbers_range": (nlo, nhi),
            "b_clearly_better": enough and lo > 0 and mean(d_num) >= 0}


def main():
    a, b = sys.argv[1], sys.argv[2]
    rows_a, err_a, bad_a = load_with_stats(a)
    rows_b, err_b, bad_b = load_with_stats(b)
    res = compare(rows_a, rows_b)
    print(f"A = {a}: {len(rows_a)} usable records, {err_a} error records left out, {bad_a} unreadable lines")
    print(f"B = {b}: {len(rows_b)} usable records, {err_b} error records left out, {bad_b} unreadable lines")
    if not res["n"]:
        sys.exit("no shared matches or fights: the two runs used different samples (use the same --n and --seed)")
    print(f"shared items: {res['n']} (only in A: {res['only_a']}, only in B: {res['only_b']})")
    if res["brief_mismatch"]:
        print(f"WARNING: the stored brief differs between the two runs for {res['brief_mismatch']} shared items (the rules or code changed between runs); the comparison is not like for like")
    print(f"first-attempt gate pass, B minus A: {100 * res['first_ok_diff']:+.1f} points (95% range {100 * res['first_ok_range'][0]:+.1f} to {100 * res['first_ok_range'][1]:+.1f})")
    print(f"numbers verified (per-item share), B minus A: {100 * res['numbers_diff']:+.2f} points (95% range {100 * res['numbers_range'][0]:+.2f} to {100 * res['numbers_range'][1]:+.2f})")
    if not res["enough"]:
        print(f"fewer than {MIN_SHARED} shared items: the N10 verdict is not meaningful")
    else:
        print("B is clearly better than A under the N10 rule:", "YES" if res["b_clearly_better"] else "NO")


if __name__ == "__main__":
    main()
