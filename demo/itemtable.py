"""Item-advice tables (spec section 4): winners vs losers per situation and comparison group, from the TABLE side of the hash split only.

Situations (about the lane opponent or the enemy team): sustain, physical, magic, ranged, melee. For each situation and each comparison group
  tier 1  'champion|role'  (item-level shares allowed)      tier 2  'role'  (item TYPES only)
a cell is kept only if it has >= min_side winners AND losers and at least one measure differs by >= min_pp points (tier 1 also: item shares).
Aggregates only. All parameters PROPOSED.
Input  dataset/rulebook/item_rows.csv (itemrows.py).  Output demo/rulebook/tables/v1/itemadvice.json.
Usage: python demo/itemtable.py [--rows PATH] [--out PATH]"""
import argparse, collections, csv, json, pathlib, statistics
import rankbands

HERE = pathlib.Path(__file__).parent
ROWS = HERE.parent / "dataset" / "rulebook" / "item_rows.csv"
OUT = HERE / "rulebook" / "tables" / "v1" / "itemadvice.json"
PARAMS = {"min_side": 30, "min_pp": 15, "rare_win_pct": 10, "rare_ratio": 2}
MEASURES = {"sustain": ["antiheal_early"], "physical": ["armor_early", "boots_armor"], "magic": ["mr_early", "boots_mr"],
            "ranged": ["boots_early", "boots_armor", "boots_mr"], "melee": ["boots_early", "boots_armor", "boots_mr"]}
def champ_label(r):
    """'Kayn (Rhaast)' for a champion with forms (itemrows.FORMS), else the champion name: tier 1 cells are per form because the two Kayns build differently."""
    f = r.get("form") or ""
    return f"{r['champion']} ({f})" if f else r["champion"]


KEYS = {"1": lambda r: f"{champ_label(r)}|{r['role']}", "2": lambda r: r["role"]}


def _num(v):
    return None if v in (None, "") else float(v)


def heal_thresholds(rows):
    """75th percentile of the lane opponent's healing per role (the role of the coached player = the opponent's role)."""
    by = collections.defaultdict(list)
    for r in rows:
        v = _num(r["opp_heal"])
        if v is not None:
            by[r["role"]].append(v)
    return {role: round(statistics.quantiles(v, n=4, method="inclusive")[2], 1) for role, v in by.items() if len(v) >= 4}


def in_situation(name, r, th):
    if name == "sustain":
        heal, limit = _num(r["opp_heal"]), th["heal_p75"].get(r["role"])
        return (heal is not None and limit is not None and heal >= limit) or str(r["opp_lifesteal"]) == "1"
    if name in ("physical", "magic"):
        return r["dmg"] == name
    if name == "ranged":
        return str(r["opp_ranged"]) == "1"
    if name == "melee":
        return str(r["opp_ranged"]) == "0"
    raise KeyError(name)


def measure_value(r, m):
    if m == "boots_armor":
        return r["boots_type"] == "armor"
    if m == "boots_mr":
        return r["boots_type"] == "mr"
    return str(r[m]) == "1"


def _pct(rs, f):
    return round(100 * sum(1 for r in rs if f(r)) / len(rs))


def cell_entry(win, lose, measures, p):
    """None when a side has fewer than min_side rows. 'm' holds only the measures whose shares differ by >= min_pp points."""
    if len(win) < p["min_side"] or len(lose) < p["min_side"]:
        return None
    entry = {"nw": len(win), "nl": len(lose), "m": {}, "items": {"favoured": {}, "rare": {}}}
    for m in measures:
        w, l = _pct(win, lambda r: measure_value(r, m)), _pct(lose, lambda r: measure_value(r, m))
        if abs(w - l) >= p["min_pp"]:
            entry["m"][m] = {"w": w, "l": l}
    return entry


def item_shares(win, lose, p):
    """Completed items that winners favour (share gap >= min_pp) and items that are rare among winners (<= rare_win_pct) but common among losers
    (>= rare_ratio times as often and at least min_pp percent)."""
    names = lambda r: set(filter(None, str(r["done_items"]).split("|")))
    cw, cl = collections.Counter(), collections.Counter()
    for r in win:
        cw.update(names(r))
    for r in lose:
        cl.update(names(r))
    fav, rare = {}, {}
    for n in sorted(set(cw) | set(cl)):
        w, l = round(100 * cw[n] / len(win)), round(100 * cl[n] / len(lose))
        if w - l >= p["min_pp"]:
            fav[n] = {"w": w, "l": l}
        elif w <= p["rare_win_pct"] and l >= p["rare_ratio"] * w and l >= p["min_pp"]:
            rare[n] = {"w": w, "l": l}
    return fav, rare


def build(rows, p=None):
    p = p or PARAMS
    th = {"heal_p75": heal_thresholds(rows)}
    tables, report = {}, {}
    for sit, measures in MEASURES.items():
        sit_rows = [r for r in rows if in_situation(sit, r, th)]
        tab, rep = {}, {"rows_in_situation": len(sit_rows), "share_of_rows_pct": round(100 * len(sit_rows) / max(len(rows), 1), 1), "levels": {}}
        for level, key in KEYS.items():
            groups = collections.defaultdict(lambda: ([], []))
            for r in sit_rows:
                groups[key(r)][0 if int(r["win"]) else 1].append(r)
            tab[level] = {}
            for k, (w, l) in groups.items():
                e = cell_entry(w, l, measures, p)
                if e is None:
                    continue
                if level == "1":
                    e["items"]["favoured"], e["items"]["rare"] = item_shares(w, l, p)
                    has = e["m"] or e["items"]["favoured"] or e["items"]["rare"]
                else:
                    del e["items"]
                    has = e["m"]
                if has:
                    tab[level][k] = e
            rep["levels"][level] = {"cells_seen": len(groups), "cells_with_signal": len(tab[level])}
        rep["rows_covered_pct"] = round(100 * sum(1 for r in sit_rows if KEYS["1"](r) in tab["1"] or KEYS["2"](r) in tab["2"]) / max(len(sit_rows), 1), 1)
        rep["rows_with_measure_pct"] = round(100 * sum(1 for r in sit_rows if tab["1"].get(KEYS["1"](r), {}).get("m") or tab["2"].get(KEYS["2"](r), {}).get("m")) / max(len(sit_rows), 1), 1)
        tables[sit], report[sit] = tab, rep
    res = {"meta": {"params": dict(p), "thresholds": th, "split": "table set: sha1(match id) % 4 != 0", "patches": sorted({str(r["patch"]) for r in rows}),
                    "measures": MEASURES, "report": report, "lean_min": LEAN_MIN, "common_top": COMMON_TOP},
           "tables": tables, "common": common_builds(rows, p), "forms": forms_table(rows, p)}
    return rankbands.assert_clean(res)


LEAN_MIN = 50      # PROPOSED: the enemy team's damage 'leans' to a type when that type is at least this % and larger than the other (data-backed situations above need 60)
COMMON_TOP = 6     # how many of the winners' most common completed items are kept per cell


def lean_of(r):
    """'magic', 'physical' or None: which damage type the enemy team leaned to in this game (from phys_pct / magic_pct)."""
    try:
        ph, mg = int(r["phys_pct"]), int(r["magic_pct"])
    except (TypeError, ValueError):
        return None
    return "magic" if mg >= LEAN_MIN and mg > ph else "physical" if ph >= LEAN_MIN and ph > mg else None


def forms_table(rows, p):
    """For a champion with two forms (Kayn: Rhaast and Shadow Assassin): per form the games, win rate, median transform minute, the winners' most common completed
    items, and the win rate against teams leaning to magic or physical damage. {'Kayn': {'JUNGLE': {'Rhaast': {...}, 'Shadow Assassin': {...}}}}. A form needs at
    least 2 * min_side games (a cell with fewer is dropped, and a champion needs both forms). Players choose a form for the game, so differences are associations."""
    by = collections.defaultdict(list)
    for r in rows:
        if r.get("form"):
            by[(r["champion"], r["role"])].append(r)
    out = {}
    for (champ, role), rs in by.items():
        cell = {}
        for form in sorted({r["form"] for r in rs}):
            fr = [r for r in rs if r["form"] == form]
            if len(fr) < 2 * p["min_side"]:
                continue
            w, l = [r for r in fr if int(r["win"])], [r for r in fr if not int(r["win"])]
            tms = sorted(float(r["transform_min"]) for r in fr if r["transform_min"] not in ("", None))
            top = []
            if len(w) >= p["min_side"] and len(l) >= 1:
                cw, cl = collections.Counter(), collections.Counter()
                for r in w:
                    cw.update(set(filter(None, str(r["done_items"]).split("|"))))
                for r in l:
                    cl.update(set(filter(None, str(r["done_items"]).split("|"))))
                top = [{"item": n, "w": round(100 * c / len(w)), "l": round(100 * cl[n] / len(l))} for n, c in sorted(cw.items(), key=lambda x: (-x[1], x[0]))[:COMMON_TOP]]
            vs = {}
            for lean in ("magic", "physical"):
                sub = [r for r in fr if lean_of(r) == lean]
                if len(sub) >= p["min_side"]:
                    vs[lean] = {"n": len(sub), "win_pct": round(100 * sum(int(r["win"]) for r in sub) / len(sub))}
            cell[form] = {"n": len(fr), "win_pct": round(100 * len(w) / len(fr)), "transform_median": round(statistics.median(tms), 1) if tms else None, "top": top, "vs": vs}
        if len(cell) == 2:
            out.setdefault(champ, {})[role] = cell
    return out


def common_builds(rows, p):
    """What winners of the same champion and role built when the enemy team leaned to magic or physical damage (descriptive, no winner-loser gap needed).
    {'magic': {'Kayn|JUNGLE': {'nw','nl','top':[{'item','w','l'}], 'boots_w':{'armor','mr'}, 'boots_l':{...}}}, 'physical': {...}}; a cell needs min_side winners AND losers.
    Completed items by the end of the game mostly track gold (winners finish more items), so the shares are a reference, not proof that an item wins."""
    groups = collections.defaultdict(lambda: ([], []))
    for r in rows:
        lean = lean_of(r)
        groups[("all", KEYS["1"](r))][0 if int(r["win"]) else 1].append(r)      # 'all' = any enemy damage mix: the plain reference build of the champion
        if lean:
            groups[(lean, KEYS["1"](r))][0 if int(r["win"]) else 1].append(r)
    out = {"magic": {}, "physical": {}, "all": {}}
    names = lambda r: set(filter(None, str(r["done_items"]).split("|")))
    for (lean, key), (w, l) in groups.items():
        if len(w) < p["min_side"] or len(l) < p["min_side"]:
            continue
        cw, cl = collections.Counter(), collections.Counter()
        for r in w:
            cw.update(names(r))
        for r in l:
            cl.update(names(r))
        top = [{"item": n, "w": round(100 * c / len(w)), "l": round(100 * cl[n] / len(l))} for n, c in sorted(cw.items(), key=lambda x: (-x[1], x[0]))[:COMMON_TOP]]
        boots = lambda side: {t: round(100 * sum(1 for r in side if r["boots_type"] == t) / len(side)) for t in ("armor", "mr")}
        out[lean][key] = {"nw": len(w), "nl": len(l), "top": top, "boots_w": boots(w), "boots_l": boots(l)}
    return out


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
    out.write_text(json.dumps(res, separators=(",", ":")), encoding="utf-8")
    print(f"{len(rows)} table-set rows, patches {res['meta']['patches']}, heal p75 per role {res['meta']['thresholds']['heal_p75']}")
    print("situation | rows (share) | tier 1 cells seen/with signal | tier 2 | rows covered % | rows with a measure %")
    for s, r in res["meta"]["report"].items():
        lv = r["levels"]
        print(f"{s:9} | {r['rows_in_situation']:6} ({r['share_of_rows_pct']}%) | {lv['1']['cells_seen']}/{lv['1']['cells_with_signal']} | {lv['2']['cells_seen']}/{lv['2']['cells_with_signal']} | {r['rows_covered_pct']} | {r['rows_with_measure_pct']}")
    print("wrote", out, f"({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
