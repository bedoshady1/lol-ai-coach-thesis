"""Compare two evaluation runs (research/llm_eval/*.jsonl) on the matches (or fights) they share.

Reads the records written by demo/eval_llm.py (post-match reports) and demo/eval_fight_llm.py (fight notes). For every shared item:
first-attempt gate pass (0/1) and the share of numbers verified on the first attempt. Prints the paired mean differences (B minus A)
with a 95% bootstrap range, and the day-1 model-check rule (docs/superpowers/specs/2026-11-07-finetuned-coach-fight-notes-design.md, N10):
B counts as clearly better than A only if the first-attempt pass difference has a 95% range above zero AND the numbers-verified difference is not negative.
Usage: python demo/compare_runs.py research/llm_eval/A.jsonl research/llm_eval/B.jsonl
"""
import json, pathlib, random, sys


def load(path):
    rows = {}
    for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        if "error" in r:
            continue
        rows[(r["match"], r.get("fight_id"))] = r
    return rows


def numbers_rate(r):
    s = r["first_stats"]
    return 1.0 if not s["numbers"] else 1 - s["numbers_bad"] / s["numbers"]


def bootstrap(diffs, boots=2000, seed=1):
    rng = random.Random(seed)
    means = sorted(sum(diffs[rng.randrange(len(diffs))] for _ in diffs) / len(diffs) for _ in range(boots))
    return means[int(0.025 * boots)], means[int(0.975 * boots)]


def compare(rows_a, rows_b):
    shared = sorted(set(rows_a) & set(rows_b), key=str)
    if not shared:
        return {"n": 0}
    d_ok = [float(rows_b[k]["first_ok"]) - float(rows_a[k]["first_ok"]) for k in shared]
    d_num = [numbers_rate(rows_b[k]) - numbers_rate(rows_a[k]) for k in shared]
    lo, hi = bootstrap(d_ok)
    nlo, nhi = bootstrap(d_num)
    mean = lambda xs: sum(xs) / len(xs)
    return {"n": len(shared), "first_ok_diff": mean(d_ok), "first_ok_range": (lo, hi), "numbers_diff": mean(d_num), "numbers_range": (nlo, nhi),
            "b_clearly_better": lo > 0 and mean(d_num) >= 0}


def main():
    a, b = sys.argv[1], sys.argv[2]
    res = compare(load(a), load(b))
    if not res["n"]:
        sys.exit("no shared matches or fights: the two runs used different samples (use the same --n and --seed)")
    print(f"A = {a}\nB = {b}\nshared items: {res['n']}")
    print(f"first-attempt gate pass, B minus A: {100 * res['first_ok_diff']:+.1f} points (95% range {100 * res['first_ok_range'][0]:+.1f} to {100 * res['first_ok_range'][1]:+.1f})")
    print(f"numbers verified, B minus A: {100 * res['numbers_diff']:+.2f} points (95% range {100 * res['numbers_range'][0]:+.2f} to {100 * res['numbers_range'][1]:+.2f})")
    print("B is clearly better than A under the N10 rule:", "YES" if res["b_clearly_better"] else "NO")


if __name__ == "__main__":
    main()
