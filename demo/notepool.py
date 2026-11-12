"""Pool of fights for the Claude-written training notes (Plan B of the assistive fight notes, spec 2026-11-09-assistive-fight-notes-design.md).

    python demo/notepool.py build [--matches 900] [--n 200]   sample fights from the TRAINING matches of the v1 freeze (never the 400 test-pool
                                                              matches), at most one fight per match, with quotas for the special cases
    python demo/notepool.py show FIRST LAST                   print the fact sheets of pool items FIRST..LAST (text only, no identifiers)
    python demo/notepool.py check BATCH.json                  run the gate on a batch of notes: [{"n": 7, "note": {...}}, ...]
    python demo/notepool.py export                            write the accepted notes of research/train/notes_v2/batch*.json as a training JSONL

Private (git-ignored): dataset/train/v2/note_pool.jsonl (holds match and fight ids). Public (committed): research/train/notes_v2/ (the batches,
the training JSONL and a manifest; sheets and notes hold champion names and numbers only, and the identifier guard checks every record).
"""
import collections, json, os, pathlib, random, re, sqlite3, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import trainkit

ROOT = HERE.parent
VER = os.environ.get("NOTE_VER", "v2")   # "v4" = notes with verdicts (owner, 2026-11-12): own folders, own salt, fightnote4 gate; "v2" keeps the finished experiment as it was
PRIVATE = ROOT / "dataset" / "train" / ("v2" if VER == "v2" else VER)
PUBLIC = ROOT / "research" / "train" / f"notes_{VER}"
POOL = PRIVATE / "note_pool.jsonl"
SALT = f"notes-{VER}"
SPECIAL = {"multikill": 12, "wipe": 8, "outnumbered_win": 15, "died_alone": 20, "death_gap": 15, "objective": 15, "absent": 5}   # PROPOSED quotas
if VER != "v2":   # PROPOSED quotas for the verdict notes: fight shapes and edges first, so duels, bot 2v2 and one-sided fights are all covered
    SPECIAL = {"far": 15, "duel": 60, "small": 90, "edge_them": 60, "edge_us": 50, "died_alone": 40, "multikill": 12, "wipe": 8, "outnumbered_win": 12, "objective": 12, "death_gap": 12}
WANT = {"won": 0.42, "lost": 0.42, "even": 0.16}


def select(cands, n, seed=1, quotas=None):
    """cands: [{'key', 'match', 'outcome', 'role', 'themes'}]. At most one fight per match; the SPECIAL quotas first, then fill with the
    least represented outcome (against WANT) and role. Deterministic for a given seed."""
    rng = random.Random(seed)
    pool = sorted(cands, key=lambda c: c["key"])
    rng.shuffle(pool)
    chosen, used = [], set()
    for theme, quota in (SPECIAL if quotas is None else quotas).items():
        taken = 0
        for c in pool:
            if taken >= quota or len(chosen) >= n:
                break
            if c["match"] not in used and theme in c["themes"]:
                chosen.append(c)
                used.add(c["match"])
                taken += 1
    while len(chosen) < n:
        rest = [c for c in pool if c["match"] not in used]
        if not rest:
            break
        outs, roles = collections.Counter(c["outcome"] for c in chosen), collections.Counter(c["role"] for c in chosen)
        best = min(rest, key=lambda c: (outs[c["outcome"]] / WANT[c["outcome"]], roles[c["role"]]))
        chosen.append(best)
        used.add(best["match"])
    return chosen


def check_batch(notes, pool_by_n, vocab_for):
    """[(n, gate)] for a list of {'n', 'note'} against the pool; vocab_for(patch) gives the gate vocabulary."""
    import fightnote2, fightnote4
    out = []
    for e in notes:
        item = pool_by_n.get(e["n"])
        if item is None:
            out.append((e["n"], {"ok": False, "violations": [{"type": "pool", "where": "-", "detail": "no such pool item"}], "stats": {}}))
            continue
        check = fightnote2.check_note2 if VER == "v2" else fightnote4.check_note4
        out.append((e["n"], check(e["note"], item["sheet"], vocab_for(item["patch"]))))
    return out


def load_pool():
    return {r["n"]: r for r in trainkit.read_jsonl(POOL)}


def _extra_themes(sheet):
    """Pseudo-themes for the v4 quotas: fight shape, edge side and the far-away fight (the sheet context line and the sheet fields)."""
    t = set()
    ctx = sheet["context"]
    t.add("duel" if "looks like a duel" in ctx else "small" if "small fight" in ctx else "team" if "team fight" in ctx else "")
    e = sheet.get("edge")
    if e and e["side"] != "even":
        t.add("edge_us" if e["side"] == "us" else "edge_them")
    if sheet.get("far"):
        t.add("far")
    return t


def build(n_matches, n, seed=1):
    import coach, fights, fightdata, fightfacts2, fightsheet, items as itemlib
    # the committed manifest holds only opaque ids; the real match ids of the training side of the v1 freeze are in the private frozen file
    train = {r["match"] for r in trainkit.read_jsonl(trainkit.PRIVATE / "frozen_train.jsonl")}
    mids = sorted(train, key=lambda m: trainkit.order_key(m, SALT))[:n_matches]
    db = sqlite3.connect(f"file:{fightdata.DS / 'state.db'}?mode=ro", uri=True)
    grp = dict(db.execute("select match_id, grp from matches"))
    db.close()
    items_cache, cands, rows = {}, [], {}
    for mid in mids:
        match, tl = fightdata.load(mid)
        pid = random.Random(f"{SALT}-player|{mid}").choice(match["info"]["participants"])["participantId"]
        patch = ".".join(match["info"]["gameVersion"].split(".")[:2])
        if patch not in items_cache:
            items_cache[patch] = itemlib.load_items(match["info"]["gameVersion"])[0]
        vocab = trainkit.vocab_for(patch)
        for w in fights.fight_windows(match, tl, pid):
            facts = fightfacts2.fight_facts2(match, tl, pid, w, items_cache[patch], spell_names=fightfacts2.default_spell_names())
            sheet = fightsheet.build_sheet(facts, vocab)
            if sheet is None or not fightfacts2.keep_fight(facts):
                continue
            key = trainkit.opaque(mid + "|" + w["fight_id"])
            cands.append({"key": key, "match": mid, "outcome": sheet["outcome"], "role": facts["match"]["role"], "themes": {i["theme"] for i in sheet["items"]} | _extra_themes(sheet)})
            rows[key] = {"key": key, "match": mid, "fight_id": w["fight_id"], "patch": patch, "grp": grp.get(mid), "role": facts["match"]["role"], "sheet": sheet}
    chosen = sorted(select(cands, n, seed), key=lambda c: c["key"])
    PRIVATE.mkdir(parents=True, exist_ok=True)
    with open(POOL, "w", encoding="utf-8") as fh:
        for i, c in enumerate(chosen, start=1):
            fh.write(json.dumps({"n": i, **rows[c["key"]]}, ensure_ascii=False) + "\n")
    print(f"candidates {len(cands)} from {len(mids)} matches; pool {len(chosen)} fights ->", POOL)
    print("outcomes", dict(collections.Counter(c["outcome"] for c in chosen)), "roles", dict(collections.Counter(c["role"] for c in chosen)))


def resheet():
    """Recompute the sheet of every pool row with the current facts/sheet code (same matches, players and fights, so the selection and the
    keys stay; used when a new fact theme is added). Prints which ids changed. Backs up the old pool next to it."""
    import fights, fightdata, fightfacts2, fightsheet, items as itemlib
    rows = trainkit.read_jsonl(POOL)
    (PRIVATE / "note_pool_before_resheet.jsonl").write_text(POOL.read_text(encoding="utf-8"), encoding="utf-8")
    items_cache, changed, shifted, out = {}, [], [], []
    for r in rows:
        match, tl = fightdata.load(r["match"])
        pid = random.Random(f"{SALT}-player|{r['match']}").choice(match["info"]["participants"])["participantId"]
        patch = ".".join(match["info"]["gameVersion"].split(".")[:2])
        if patch not in items_cache:
            items_cache[patch] = itemlib.load_items(match["info"]["gameVersion"])[0]
        w = next(x for x in fights.fight_windows(match, tl, pid) if x["fight_id"] == r["fight_id"])
        sheet = fightsheet.build_sheet(fightfacts2.fight_facts2(match, tl, pid, w, items_cache[patch], spell_names=fightfacts2.default_spell_names()), trainkit.vocab_for(patch))
        old = r["sheet"]["items"]
        new = sheet["items"]
        old_t, new_t = [i["theme"] for i in old], [i["theme"] for i in new]
        if new_t[:len(old_t)] != old_t:
            shifted.append(r["n"])   # a fact appeared or disappeared in the middle: the notes' fact ids may no longer point at the same facts
        if [i["text"] for i in new] != [i["text"] for i in old]:
            changed.append(r["n"])
        out.append({**r, "sheet": sheet})
    with open(POOL, "w", encoding="utf-8") as fh:
        for r in out:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("sheets whose facts changed:", len(changed), "| sheets where an id points at a different fact now:", len(shifted), shifted)


BOILERPLATE = re.compile(r"\s\((?:exact|interpolated|your death position|positions are|counts only|small numbers)[^)]*\)")


def show_list(ns, compact=True):
    """Like show, for a list of item numbers."""
    import fightsheet
    pool = load_pool()
    for n in ns:
        r = pool[n]
        print(f"### n={n} role={r['role']} group={r['grp']} patch={r['patch']}")
        text = fightsheet.sheet_text(r["sheet"])
        if compact:
            text = BOILERPLATE.sub("", text.split("\n\nHINTS")[0])
        print(text, "\n")


def show(first, last, compact=False):
    """Print sheets; compact drops the long caveat parentheticals and the hints line (for reading many at once; ids and numbers stay)."""
    import fightsheet
    pool = load_pool()
    for n in range(first, last + 1):
        r = pool[n]
        print(f"### n={n} role={r['role']} group={r['grp']} patch={r['patch']}")
        text = fightsheet.sheet_text(r["sheet"])
        if compact:
            text = BOILERPLATE.sub("", text.split("\n\nHINTS")[0])
        print(text, "\n")


def batches():
    """All notes, one per item: batch*.json first, then fix*.json files (a later file replaces the note of the same item, the way facts v3 replaced notes)."""
    by_n = {}
    for f in sorted(PUBLIC.glob("batch*.json")) + sorted(PUBLIC.glob("fix*.json")):
        for e in json.loads(f.read_text(encoding="utf-8")):
            by_n[e["n"]] = e
    for f in sorted(PUBLIC.glob("advice*.json")):   # advice added 2026-11-11: [{"n": N, "advice": [...]}], placed right after "read"
        for a in json.loads(f.read_text(encoding="utf-8")):
            note = by_n[a["n"]]["note"]
            by_n[a["n"]]["note"] = {k2: v2 for k, v in note.items() if k != "advice" for k2, v2 in ([(k, v), ("advice", a["advice"])] if k == "read" else [(k, v)])}
    return [by_n[n] for n in sorted(by_n)]


def export():
    import fightnote2, fightnote4, fightsheet
    system = fightnote2.SYSTEM if VER == "v2" else fightnote4.SYSTEM
    pool = load_pool()
    notes = batches()
    PUBLIC.mkdir(parents=True, exist_ok=True)
    kept, bad, seen = [], [], set()
    for (n, gate), e in zip(check_batch(notes, pool, trainkit.vocab_for), notes):
        if not gate["ok"] or n in seen:
            bad.append((n, "duplicate" if n in seen else gate["violations"][:2]))
            continue
        seen.add(n)
        r = pool[n]
        rec = {"key": r["key"], "task": "fight2", "messages": [
            {"role": "system", "content": system}, {"role": "user", "content": fightsheet.sheet_text(r["sheet"])},
            {"role": "assistant", "content": json.dumps(e["note"], ensure_ascii=False, indent=2)}]}
        problems = trainkit.identifier_problems(rec)
        if problems:
            bad.append((n, problems))
            continue
        kept.append((r, rec))
    with open(PUBLIC / f"train_notes_{VER}.jsonl", "w", encoding="utf-8") as fh:
        for _, rec in kept:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    manifest = {"version": VER, "written_by": "Claude (owner decision 2026-11-09)", "n_notes": len(kept), "n_rejected": len(bad),
                "outcomes": dict(collections.Counter(r["sheet"]["outcome"] for r, _ in kept)), "roles": dict(collections.Counter(r["role"] for r, _ in kept)),
                "keys": sorted(r["key"] for r, _ in kept)}
    (PUBLIC / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    print("exported", len(kept), "notes; rejected", len(bad), bad[:5])


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "build":
        a = sys.argv[2:]
        build(int(a[a.index("--matches") + 1]) if "--matches" in a else 900, int(a[a.index("--n") + 1]) if "--n" in a else 200)
    elif cmd == "shows":   # python demo/notepool.py shows 1,3,4
        show_list([int(x) for x in sys.argv[2].split(",")])
    elif cmd == "show":
        show(int(sys.argv[2]), int(sys.argv[3]), compact="--compact" in sys.argv)
    elif cmd == "check":
        notes = json.loads(pathlib.Path(sys.argv[2]).read_text(encoding="utf-8"))
        res = check_batch(notes, load_pool(), trainkit.vocab_for)
        for n, g in res:
            if not g["ok"]:
                print(f"n={n} FAIL")
                for v in g["violations"]:
                    print("   ", v["where"], v["type"], v["detail"])
        print(f"{sum(g['ok'] for _, g in res)}/{len(res)} notes pass the gate")
    elif cmd == "checkall":   # gate over the merged notes (batches + fixes + advice)
        res = check_batch(batches(), load_pool(), trainkit.vocab_for)
        for n, g in res:
            if not g["ok"]:
                print(f"n={n} FAIL", [(v["where"], v["type"], v["detail"]) for v in g["violations"]][:4])
        print(f"{sum(g['ok'] for _, g in res)}/{len(res)} notes pass the gate")
    elif cmd == "resheet":
        resheet()
    elif cmd == "export":
        export()
