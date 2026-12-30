"""Scores the user-study answers from the exported response sheet (CSV, or a zip holding it).

Run:  python -I study/analyse_responses.py "<path to the .csv or .csv.zip export>"

The export is not committed (it holds participant codes and free text). Row numbers below are
spreadsheet rows (row 1 = header, first response = row 2) of the final export of 2026-12-28 (58 responses; the first 51 are identical to the export of 2026-12-26).

Scoring as in study/make_feedback_form.gs:
  IMI enjoyment = items E1..E7 (E3, E4 reversed), tension = T1..T5 (T1, T3 reversed); 7-point; reversed = 8 - x;
  the score is the mean of the answered items of the subscale.
  CORGIS (13 items, shortened) = mean per subscale, no reversed items.
  SUS: odd items x-1, even items 5-x, sum x 2.5.
"""
import csv
import io
import re
import sys
import zipfile
from statistics import mean, median, stdev

# Part C columns (0-based) in the export
IMI_COLS = {  # column -> (subscale item, reversed)
    27: ("E1", False), 28: ("T2", False), 29: ("E3", True), 30: ("T1", True), 31: ("E5", False),
    32: ("T4", False), 33: ("E2", False), 34: ("T3", True), 35: ("E6", False), 36: ("T5", False),
    37: ("E4", True), 38: ("E7", False),
}
CORGIS_COLS = {"cognitive": range(39, 46), "performative": range(46, 49), "decision-making": range(49, 52)}
AGAIN_COL = 52
SUS_COLS = range(53, 63)
B_COLS = range(20, 27)
B_NAMES = ["understand", "know what to try", "trust", "encouraged", "frustrated/blamed", "useful", "easy to understand"]
GRID_COLS = range(63, 69)
GRID_NAMES = ["Main points", "What I did well", "Team comments", "Key fight notes", "Item advice", "Charts"]

# Which submission is which condition, by participant number (the digits of the code).
# Decided with the owner on 2026-12-26: lotfy10's session-1 entries are labelled "Yes" in the form but
# were the session without the report; ragheb7 filled Part C for the coach session twice, the later one counts;
# ali5's no-coach Part C is the entry labelled "session 2 / No".
PAIRS = {  # participant: (row of no-coach Part C, row of coach Part C)
    1: (17, 9),     # omar1
    5: (33, 30),    # ali5   (coach entry has 24 of 26 answers: "felt very tense" and "boring match" missing)
    6: (35, 36),    # abdo6
    7: (24, 26),    # ragheb7
    9: (41, 47),    # medhat9
    10: (45, 48),   # lotfy10
    8: (55, 57),    # participant 8: filled in all parts for both sessions on 2026-12-27 (rows 53-59, within 9 minutes)
}
# Part B rows (review items) per participant: (no coach, coach)
B_ROWS = {7: (23, 25), 9: (40, 44), 10: (43, 46), 8: (54, 56)}
# The thesis reports only the seven participants who completed both sessions (the keys of PAIRS).
# Participants 2, 3 and 4 have no complete pair and are left out of every table below.
SEVEN = sorted(PAIRS)


def load(path):
    if path.lower().endswith(".zip"):
        z = zipfile.ZipFile(path)
        raw = z.read(z.namelist()[0]).decode("utf-8-sig")
    else:
        raw = open(path, encoding="utf-8-sig").read()
    return list(csv.reader(io.StringIO(raw)))


def pnum(code):
    m = re.search(r"(\d+)\s*$", code.strip())
    return int(m.group(1)) if m else None


def num(x):
    x = x.strip()
    return int(x) if x.isdigit() else None


def part_c(row):
    d = {}
    for col, (item, rev) in IMI_COLS.items():
        v = num(row[col])
        if v is not None:
            d[item] = 8 - v if rev else v
    en = [v for k, v in d.items() if k.startswith("E")]
    te = [v for k, v in d.items() if k.startswith("T")]
    out = {"enjoyment": mean(en), "tension": mean(te), "n_enjoy": len(en), "n_tension": len(te)}
    for k, cols in CORGIS_COLS.items():
        out[k] = mean([num(row[c]) for c in cols if num(row[c]) is not None])
    out["again"] = num(row[AGAIN_COL])
    return out


def sus(row):
    a = [num(row[c]) for c in SUS_COLS]
    if None in a:
        return None
    return 2.5 * sum((x - 1) if i % 2 == 0 else (5 - x) for i, x in enumerate(a))


def ci95(diffs):
    # two-sided 95% t interval; table value for df = n - 1 (n = 2..10)
    t = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262}[len(diffs) - 1]
    m, s = mean(diffs), stdev(diffs)
    h = t * s / len(diffs) ** 0.5
    return m, s, m - h, m + h


def main(path):
    rows = load(path)
    R = lambda n: rows[n - 1]  # spreadsheet row -> list
    print(f"responses: {len(rows) - 1}; participants (by digits of the code):",
          sorted({pnum(r[9]) for r in rows[1:] if pnum(r[9])}))
    measures = ["enjoyment", "tension", "cognitive", "performative", "decision-making", "again"]
    res = {}
    for p, (rn, rc) in PAIRS.items():
        res[p] = (part_c(R(rn)), part_c(R(rc)))
    print("\nPart C, participant: no coach -> coach")
    for p, (n, c) in res.items():
        print(p, {m: (round(n[m], 2), round(c[m], 2)) for m in measures},
              "items used (enjoy/tension) no-coach", n["n_enjoy"], n["n_tension"], "coach", c["n_enjoy"], c["n_tension"])
    print("\nPaired differences (coach - no coach), n =", len(res))
    for m in measures:
        d = [c[m] - n[m] for n, c in res.values()]
        mm, s, lo, hi = ci95(d)
        no_mean = mean(n[m] for n, c in res.values())
        co_mean = mean(c[m] for n, c in res.values())
        up = sum(1 for x in d if x > 0)
        down = sum(1 for x in d if x < 0)
        print(f"{m:16s} no {no_mean:.2f}  coach {co_mean:.2f}  diff {mm:+.2f}  sd {s:.2f}  95% CI [{lo:+.2f}, {hi:+.2f}]"
              f"  higher/lower/equal {up}/{down}/{len(d) - up - down}  per person {[round(x, 2) for x in d]}")
    # SUS: every complete Part D (one per participant at most)
    print("\nSUS (Part D, all complete entries):")
    seen = {}
    for n, r in enumerate(rows[1:], start=2):
        s = sus(r)
        if s is not None and pnum(r[9]) in SEVEN:
            seen.setdefault(pnum(r[9]), []).append((n, s))
    for p, v in sorted(seen.items()):
        print(" participant", p, v)
    vals = sorted(v[0][1] for v in seen.values())
    print(" mean of first entry per participant:", round(mean(vals), 1), "median", median(vals),
          "above 68:", sum(x > 68 for x in vals), "n", len(seen))
    # Part B pairs
    print("\nPart B (no coach / coach):")
    for p, (rn, rc) in B_ROWS.items():
        print(" participant", p, [num(R(rn)[c]) for c in B_COLS], [num(R(rc)[c]) for c in B_COLS])
    print("\nPart B, every complete entry:")
    for n, r in enumerate(rows[1:], start=2):
        v = [num(r[c]) for c in B_COLS]
        if None not in v and pnum(r[9]) in SEVEN:
            print(" row", n, "participant", pnum(r[9]), "session", r[10], "coach", r[11], v)
    # Part E grid
    print("\nPart E grid (rows with at least 5 of 6 grid answers):")
    for n, r in enumerate(rows[1:], start=2):
        g = [r[c].strip() for c in GRID_COLS]
        if sum(1 for x in g if x) >= 5 and pnum(r[9]) in SEVEN:
            print(" row", n, "participant", pnum(r[9]), g, "| would use:", r[74].strip())
    print(" (participant 8 filled Part E twice, row 16 on 2026-12-23 and row 59 on 2026-12-27; the later, complete row 59 is the one counted;"
          " participant 1 gave written answers only)")
    # Part A
    print("\nPart A (first entry per participant):")
    done = set()
    for n, r in enumerate(rows[1:], start=2):
        p = pnum(r[9])
        if p in SEVEN and p not in done and sum(1 for c in range(13, 19) if r[c].strip()) >= 5:
            done.add(p)
            print(" participant", p, [r[c].strip() for c in range(13, 19)])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else r"AI Post-Match Coach tester feedback.csv_final.zip")
