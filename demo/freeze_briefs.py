"""Freeze the briefs for Plan 4: which brief-set matches are TEST (300 reports + 300 fight notes, never trained on) and which are TRAINING.

Only the brief set (rankbands.split_of == 'brief') is used, so no brief is compared with tables built from its own match. The brief set is
shuffled by trainkit.order_key (a salted hash, the same on every machine). The first TEST_POOL matches form the test pool: the first 300
whose report brief builds are the report test items, the first 300 whose player has a fight with kills are the fight test items; the
pool's unused matches are spare and are NOT trained on either. Every other brief-set match is a training match.

Per match: one participant drawn from a salted Random (same draw on every run); rank group = the match's group (state.db, a proxy for
nine of ten players, CLAUDE.md S-043); the report brief is rank-aware with section H, exactly as demo/measure_brief_h.py builds it; the
fight brief is one fight with kills drawn from a salted Random.

Writes (private, git-ignored) PRIVATE/frozen_test.jsonl and frozen_train.jsonl: key, match id, task, fight number, patch, group, brief.
Writes (committed) PUBLIC/freeze_v1.json: opaque keys, brief-text hashes, counts and parameters; no match id.
Usage: python demo/freeze_briefs.py [--workers 4] [--train-limit N]
"""
import argparse, collections, concurrent.futures as cf, gzip, json, random, sqlite3, sys, time, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "vision"))
import trainkit
from trainkit import opaque, order_key, sha, TASKS

TEST_POOL, TEST_N = 400, 300   # PROPOSED: 300 per task (spec 4.5); 100 spare so a brief that does not build never shrinks the test set


def split_plan(mids, test_pool=TEST_POOL):
    """(test pool, training matches): brief-set ids ordered by the salted hash, first test_pool to test. Pure."""
    ordered = sorted(mids, key=order_key)
    return ordered[:test_pool], ordered[test_pool:]


def pick_test(results, n=TEST_N):
    """results: [(mid, report_item or None, fight_item or None)] in pool order -> (report items, fight items), first n of each."""
    reports = [r for _, r, _ in results if r][:n]
    fights = [f for _, _, f in results if f][:n]
    if len(reports) < n or len(fights) < n:
        raise SystemExit(f"test pool too small: {len(reports)} report and {len(fights)} fight briefs built, {n} needed (raise TEST_POOL)")
    return reports, fights


def manifest(test_reports, test_fights, train_mids, train_items, params):
    """The committed manifest: opaque keys and brief hashes only."""
    text = lambda it: TASKS[it["task"]]["text"](it["brief"])
    train_counts = collections.Counter(it["task"] for it in train_items)
    joined = "\n".join(sha(text(it)) for it in train_items)
    return {"version": trainkit.VERSION, "params": params,
            "counts": {"test_report": len(test_reports), "test_fight": len(test_fights), "train_matches": len(train_mids),
                       "train_report": train_counts["report"], "train_fight": train_counts["fight"]},
            "test": {"report": [[it["key"], None, sha(text(it))] for it in test_reports],
                     "fight": [[it["key"], it["fight_no"], sha(text(it))] for it in test_fights]},
            "train_matches": [opaque(m) for m in train_mids],
            "train_briefs_sha": sha(joined)}


# ---------------------------------------------------------------- real data (dataset/, git-ignored) ----------------------------------
def brief_set(db_path):
    import rankbands
    db = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        rows = db.execute("select match_id, grp from matches where status='done'").fetchall()
    finally:
        db.close()
    return {m: g for m, g in rows if rankbands.split_of(m) == "brief"}


_state = {}


def _setup():
    if not _state:
        import ddnames, lessons
        _state["names"] = ddnames.Names.load()
        _state["tab"] = lessons.table()
        if _state["tab"] is None:
            raise SystemExit(f"missing {lessons.PATH}: the Plan 2 tables must be committed first")
    return _state


def build_one(args):
    """(mid, report item or None, fight item or None, error or None) for one brief-set match."""
    mid, grp = args
    import baseline_lookup, coach, fightdata, fightrules, lessonrows, lessons, rankbands
    from analyze import analyze
    from engine import rules, pick, classify_items
    from items import load_items
    assert rankbands.split_of(mid) == "brief", mid   # the leakage rule (Plan 2, P2-1): never a table-set match
    st = _setup()
    try:
        m, t = fightdata.load(mid)
        patch = ".".join(m["info"]["gameVersion"].split(".")[:2])
        db = load_items(patch)[0]
        vocab = trainkit.vocab_for(patch)
        p = random.Random(f"{trainkit.SALT}-player|{mid}").choice(m["info"]["participants"])
        base = {"key": opaque(mid), "match": mid, "patch": patch, "grp": grp}
        f = analyze(m, t, p["puuid"], db)
        f["params"]["cp1b"] = 20
        rankbands.set_rank(f, grp)
        f["baseline"] = baseline_lookup.context(f)
        row = lessonrows.row_for(m, t, db, st["names"], f["player"]["champion"], grp)
        if row:
            lessons.attach(f, row, grp, st["tab"])
        rep = {**base, "task": "report", "fight_no": None, "brief": coach.make_brief(f, classify_items(rules(f)), vocab, pick)}
        fights = []
        for window, facts in fightdata.fights_of(m, t, p["participantId"]):
            b = fightrules.make_fight_brief(facts, vocab)
            if b:
                fights.append((window["fight_id"].rsplit("_F", 1)[1], b))
        fig = None
        if fights:
            no, b = random.Random(f"{trainkit.SALT}-fight|{mid}").choice(fights)
            fig = {**base, "task": "fight", "fight_no": f"F{no}", "brief": b}
        return mid, rep, fig, None
    except Exception as e:
        return mid, None, None, f"{type(e).__name__}: {str(e)[:80]}"


def build_all(pairs, workers):
    if workers <= 1:
        return [build_one(x) for x in pairs]
    with cf.ProcessPoolExecutor(workers) as ex:
        return list(ex.map(build_one, pairs, chunksize=20))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--train-limit", type=int, default=None, help="build only the first N training matches (timing slices)")
    a = ap.parse_args()
    t0 = time.time()
    grp = brief_set(trainkit.ROOT / "dataset" / "state.db")
    pool, train = split_plan(list(grp))
    train = train[: a.train_limit] if a.train_limit else train
    res_pool = build_all([(m, grp[m]) for m in pool], a.workers)
    reports, fights = pick_test([(m, r, f) for m, r, f, _ in res_pool])
    res_train = build_all([(m, grp[m]) for m in train], a.workers)
    train_items = [x for _, r, f, _ in res_train for x in (r, f) if x]
    errors = collections.Counter(e.split(":")[0] for *_, e in res_pool + res_train if e)
    params = {"split": "rankbands.split_of == 'brief'", "order": f"sha256('{trainkit.SALT}|' + match id)", "test_pool": TEST_POOL,
              "test_n": TEST_N, "player": f"Random('{trainkit.SALT}-player|' + match id)", "fight": f"Random('{trainkit.SALT}-fight|' + match id)"}
    man = manifest(reports, fights, train, train_items, params)
    problems = trainkit.identifier_problems(man)
    if problems:
        raise SystemExit(f"manifest refused: {problems}")
    trainkit.PRIVATE.mkdir(parents=True, exist_ok=True)
    for name, items in (("frozen_test.jsonl", reports + fights), ("frozen_train.jsonl", train_items)):
        (trainkit.PRIVATE / name).write_text("".join(json.dumps(it, ensure_ascii=False) + "\n" for it in items), encoding="utf-8")
    trainkit.PUBLIC.mkdir(parents=True, exist_ok=True)
    trainkit.MANIFEST.write_text(json.dumps(man, indent=1), encoding="utf-8")
    test_keys = {k for k, _, _ in man["test"]["report"]} | {k for k, _, _ in man["test"]["fight"]}
    print(f"brief set {len(grp)} matches; test pool {len(pool)}; training matches {len(train)}")
    print(f"test items: {len(reports)} reports, {len(fights)} fights; training items: {man['counts']['train_report']} reports, "
          f"{man['counts']['train_fight']} fights; build errors {dict(errors) or 0}")
    print(f"test keys shared with training: {len(test_keys & set(man['train_matches']))}; {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
