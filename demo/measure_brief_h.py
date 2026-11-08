"""Offline measurement (no model): how much longer does section H make the post-match prompt, and how often do lessons fire?

Samples N players from the BRIEF set only (rankbands.split_of == 'brief', never used to build the tables), one random participant per
match, rank group = the match's group in dataset/state.db (a proxy for nine of the ten players, CLAUDE.md S-043). For each player the
brief is built twice with the same rank-band baselines: without lessons and with lessons. Prompt = coach.SYSTEM + brief text (the system
prompt already includes rule 9 and the H mention in both cases, so the difference is the H items alone). Tokens ~ characters / 4
(an approximation; the real tokenizer is not run). Prints aggregates only; no identifiers.
Usage: python demo/measure_brief_h.py [--n 200] [--seed 11]
"""
import argparse, collections, gzip, json, random, sqlite3, statistics, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import baseline_lookup, coach, ddnames, lessonrows, lessons, rankbands
from analyze import analyze
from engine import rules, pick, classify_items
from items import load_items

ROOT = pathlib.Path(__file__).resolve().parent.parent
DS = ROOT / "dataset"


def brief_players(n, seed):
    db = sqlite3.connect(f"file:{DS / 'state.db'}?mode=ro", uri=True)
    try:
        ids = sorted(db.execute("select match_id, grp from matches where status='done'"))
    finally:
        db.close()
    ids = [(m, g) for m, g in ids if rankbands.split_of(m) == "brief"]
    rng = random.Random(seed)
    out = []
    for mid, grp in rng.sample(ids, n):
        match = json.loads(gzip.open(DS / "raw" / f"{mid}.match.json.gz").read())
        out.append((mid, grp, rng.choice(match["info"]["participants"])["participantId"]))
    return out


def q(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p * len(xs)))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--seed", type=int, default=11)
    a = ap.parse_args()
    tab = lessons.table()
    if tab is None:
        sys.exit(f"missing {lessons.PATH}: build it first (lessonrows.py, then lessontable.py)")
    names = ddnames.Names.load()
    dbs, vocab, rows_out, errors = {}, None, [], 0
    for mid, grp, pid in brief_players(a.n, a.seed):
        try:
            m = json.loads(gzip.open(DS / "raw" / f"{mid}.match.json.gz").read())
            t = json.loads(gzip.open(DS / "raw" / f"{mid}.timeline.json.gz").read())
            k = ".".join(m["info"]["gameVersion"].split(".")[:2])
            dbs.setdefault(k, load_items(m["info"]["gameVersion"])[0])
            if vocab is None:
                vocab = coach.Vocab(dbs[k], extra=ddnames.vocab_extra(names, dbs[k]))
            p = next(x for x in m["info"]["participants"] if x["participantId"] == pid)
            f = analyze(m, t, p["puuid"], dbs[k])
            f["params"]["cp1b"] = 20
            rankbands.set_rank(f, grp)
            f["baseline"] = baseline_lookup.context(f)
            before = coach.make_brief(f, classify_items(rules(f)), vocab, pick)
            row = lessonrows.row_for(m, t, dbs[k], names, f["player"]["champion"], grp)
            found = lessons.find(tab, row, grp) if row else []
            if row:
                lessons.attach(f, row, grp, tab)
            after = coach.make_brief(f, classify_items(rules(f)), vocab, pick)
            h = [i for i in after["items"] if i["id"].startswith("H")]
            echo = {"opening": "A game to learn from.", "closing": "Keep going.", "went_well": [], "team_context": [], "work_on": [],
                    "build_checks": [], "lessons": [{"ref": i["id"], "text": i["text"]} for i in h]}
            gate = coach.check(echo, {**after, "items": h}, vocab)  # the brief's own H sentences must pass the gate unchanged
            rows_out.append({"h_gate_violations": [v["type"] for v in gate["violations"]],
                             "before": len(coach.SYSTEM) + len(coach.brief_text(before)) + 1,
                             "after": len(coach.SYSTEM) + len(coach.brief_text(after)) + 1,
                             "words_before": len(coach.brief_text(before).split()), "words_after": len(coach.brief_text(after).split()),
                             "found": len(found), "shown": len([i for i in after["items"] if i["id"].startswith("H")]),
                             "levels": [x["level"] for x in found], "shown_levels": [x["level"] for x in f.get("lessons", [])],
                             "measures": [x["measure"] for x in f.get("lessons", [])], "band_level": (f["baseline"] or {}).get("level"),
                             "grp": grp})
        except Exception as e:
            errors += 1
            print("error:", type(e).__name__, str(e)[:80])
    n = len(rows_out)
    b, af = [r["before"] for r in rows_out], [r["after"] for r in rows_out]
    print(f"{n} brief-set players ({errors} errors); prompt = system ({len(coach.SYSTEM)} chars) + brief")
    print(f"prompt chars before H: median {statistics.median(b):.0f}, p95 {q(b, .95)}, max {max(b)}  (~tokens /4: {statistics.median(b) / 4:.0f}, {q(b, .95) / 4:.0f}, {max(b) / 4:.0f})")
    print(f"prompt chars with H:   median {statistics.median(af):.0f}, p95 {q(af, .95)}, max {max(af)}  (~tokens /4: {statistics.median(af) / 4:.0f}, {q(af, .95) / 4:.0f}, {max(af) / 4:.0f})")
    d = [x - y for x, y in zip(af, b)]
    print(f"added by H: median {statistics.median(d):.0f} chars, max {max(d)} (~{statistics.median(d) / 4:.0f} / {max(d) / 4:.0f} tokens); "
          f"brief words median {statistics.median(r['words_before'] for r in rows_out):.0f} -> {statistics.median(r['words_after'] for r in rows_out):.0f}")
    print(f"players with >= 1 lesson firing: {sum(r['found'] > 0 for r in rows_out)}/{n}; lessons firing per player: "
          f"{dict(sorted(collections.Counter(r['found'] for r in rows_out).items()))}; H items shown: {dict(sorted(collections.Counter(r['shown'] for r in rows_out).items()))}")
    print("group level of fired lessons (1 exact matchup, 2 vs class, 3 champion in role):", dict(sorted(collections.Counter(x for r in rows_out for x in r["levels"]).items())))
    print("group level of shown lessons:", dict(sorted(collections.Counter(x for r in rows_out for x in r["shown_levels"]).items())))
    print("measures shown:", dict(collections.Counter(x for r in rows_out for x in r["measures"]).most_common()))
    print("players with a lesson by rank group:", {g: f"{sum(r['found'] > 0 for r in rows_out if r['grp'] == g)}/{sum(r['grp'] == g for r in rows_out)}" for g in rankbands.GROUPS})
    print("gate on the brief's own H sentences (expect none):", dict(collections.Counter(v for r in rows_out for v in r["h_gate_violations"])) or "no violations")
    print("baseline ladder level used:", dict(sorted(collections.Counter(r["band_level"] for r in rows_out).items(), key=lambda kv: str(kv[0]))))


if __name__ == "__main__":
    main()
