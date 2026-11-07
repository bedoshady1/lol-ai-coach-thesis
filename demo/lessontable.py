"""Lesson tables (S-040 spec 3.4): winners vs losers of games ABOVE the player's rank, per comparison group.

For every source start s (a rank group; the table for s holds games of s and every group above it) and every group level
  1 exact lane matchup   key 'champion|role|opponent'
  2 champion vs class    key 'champion|role|@Class'   (opponent's first Data Dragon tag)
  3 champion in role     key 'champion|role'
a group is kept only if it has >= lesson_min_side winners AND losers (PROPOSED 30). For each kept group the measures where winners and
losers differ are stored (numeric: medians differ by >= lesson_iqr_frac x IQR of the group and are not equal; choice: the option most
favoured by winners has a share >= lesson_choice_pp points higher among winners than losers). Aggregates only.
Input  dataset/rulebook/lesson_rows.csv (lessonrows.py, table set).  Output demo/rulebook/tables/v1/lessons.json.
Usage: python demo/lessontable.py [--rows PATH] [--out PATH]
"""
import argparse, collections, csv, json, pathlib, statistics
import rankbands
from lessonrows import NUMERIC, CHOICE

HERE = pathlib.Path(__file__).parent
ROWS = HERE.parent / "dataset" / "rulebook" / "lesson_rows.csv"
OUT = HERE / "rulebook" / "tables" / "v1" / "lessons.json"
LEVELS = (1, 2, 3)


def group_keys(r):
    """{level: key} for one row; a level is missing when its field is unknown (no lane opponent, unknown class)."""
    base = f"{r['champion']}|{r['role']}"
    out = {3: base}
    if r.get("opp"):
        out[1] = f"{base}|{r['opp']}"
    if r.get("opp_class"):
        out[2] = f"{base}|@{r['opp_class']}"
    return out


def _num(v):
    if v is None or v == "":
        return None
    return float(v)


def numeric_diff(win_vals, lose_vals, p=None):
    """Stored stats for one numeric measure, or None when the measure does not differ (or has too few values on a side)."""
    p = p or rankbands.PARAMS
    w = [x for x in win_vals if x is not None]
    l = [x for x in lose_vals if x is not None]
    if len(w) < p["lesson_min_side"] or len(l) < p["lesson_min_side"]:
        return None
    q = statistics.quantiles(w + l, n=4, method="inclusive")
    iqr = q[2] - q[0]
    mw, ml = statistics.median(w), statistics.median(l)
    if mw == ml or abs(mw - ml) < p["lesson_iqr_frac"] * iqr:
        return None
    return {"win": round(mw, 1), "lose": round(ml, 1), "iqr": round(iqr, 2), "nw": len(w), "nl": len(l)}


def choice_diff(win_vals, lose_vals, p=None):
    """Stored stats for one choice measure, or None. 'loser_side' = options seen in the group whose share among losers >= winners'."""
    p = p or rankbands.PARAMS
    w = [x for x in win_vals if x]
    l = [x for x in lose_vals if x]
    if len(w) < p["lesson_min_side"] or len(l) < p["lesson_min_side"]:
        return None
    cw, cl = collections.Counter(w), collections.Counter(l)
    share = {o: (100 * cw[o] / len(w), 100 * cl[o] / len(l)) for o in set(cw) | set(cl)}
    best = max(sorted(share), key=lambda o: share[o][0] - share[o][1])
    sw, sl = share[best]
    if sw - sl < p["lesson_choice_pp"]:
        return None
    return {"best": best, "win_share": round(sw), "lose_share": round(sl), "nw": len(w), "nl": len(l),
            "loser_side": sorted(o for o, (a, b) in share.items() if b >= a and o != best)}


def build(rows, p=None):
    """rows: list of lesson-row dicts (table set). Returns the table dict."""
    p = p or rankbands.PARAMS
    tables, report = {}, {}
    for s in rankbands.GROUPS[1:]:  # IRON is never a source: every player has at least one group above, or is Master+
        allowed = set(rankbands.groups_from(s))
        src = [r for r in rows if r["grp"] in allowed]
        tab, rep = {}, {}
        for level in LEVELS:
            groups = collections.defaultdict(lambda: ([], []))
            for r in src:
                k = group_keys(r).get(level)
                if k:
                    groups[k][0 if int(r["win"]) else 1].append(r)
            kept, measures = {}, 0
            for k, (w, l) in groups.items():
                if len(w) < p["lesson_min_side"] or len(l) < p["lesson_min_side"]:
                    continue
                entry = {"nw": len(w), "nl": len(l), "m": {}}
                for m in NUMERIC:
                    d = numeric_diff([_num(r[m]) for r in w], [_num(r[m]) for r in l], p)
                    if d:
                        entry["m"][m] = d
                for m in CHOICE:
                    d = choice_diff([r[m] for r in w], [r[m] for r in l], p)
                    if d:
                        entry["m"][m] = d
                measures += len(entry["m"])
                kept[k] = entry
            tab[str(level)] = kept
            rep[str(level)] = {"groups_seen": len(groups), "groups_kept": len(kept), "measures_differing": measures}
        tables[s] = tab
        report[s] = {"source_rows": len(src), "levels": rep}
    res = {"meta": {"params": {k: p[k] for k in ("lesson_min_side", "lesson_iqr_frac", "lesson_choice_pp")},
                    "levels": {"1": "exact lane matchup", "2": "champion vs opponent class", "3": "champion in role"},
                    "split": "table set: sha1(match id) % 4 != 0", "patches": sorted({str(r["patch"]) for r in rows}),
                    "numeric": NUMERIC, "choice": CHOICE, "report": report},
           "tables": tables}
    return rankbands.assert_clean(res)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", default=str(ROWS))
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    with open(a.rows, encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh) if rankbands.split_of(r["match"]) == "table"]
    res = build(rows)
    out = pathlib.Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rankbands.assert_clean(res), separators=(",", ":")), encoding="utf-8")
    print(f"{len(rows)} table-set rows, patches {res['meta']['patches']}")
    print("source start | rows | level 1 kept/seen (measures) | level 2 | level 3")
    for s, r in res["meta"]["report"].items():
        lv = r["levels"]
        print(f"{s:12} | {r['source_rows']:6} | " + " | ".join(f"{lv[x]['groups_kept']}/{lv[x]['groups_seen']} ({lv[x]['measures_differing']})" for x in "123"))
    print("wrote", out, f"({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
