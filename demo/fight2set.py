"""(v4: run with NOTE_VER=v4 FIGHT_SET_VERSION=4; the pool, the notes file and the gate then are the v4 ones.)
The v2 fight-note test set and the few-shot examples (Plan C of the assistive fight notes, spec 2026-11-09-assistive-fight-notes-design.md).

    python demo/fight2set.py build [--n 100]   freeze the test set: one fight per test match, from the matches of the v1 TEST side of the freeze
                                               (never a training match, never a match of the 200-note pool), balanced by outcome and role, with
                                               the v2 facts and sheets. Writes the private rows and the committed manifest (opaque keys + sheet hashes).
    python demo/fight2set.py fewshot           pick the fixed worked examples (closest to the median sheet length, one per outcome) from the 200 notes

Private (git-ignored): dataset/train/v2/test_fight2.jsonl (holds match ids). Public (committed): research/train/freeze_v2.json, fewshot_v2.json.
The test set is frozen BEFORE training: load_test() refuses a row whose sheet text no longer matches the committed hash.
"""
import collections, json, os, pathlib, random, statistics, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import notepool, trainkit

ROOT = HERE.parent
PRIVATE = notepool.PRIVATE
VERSION = os.environ.get("FIGHT_SET_VERSION", "2")   # "3" = the facts-v3 test set with advice (set FIGHT_SET_VERSION=3); default keeps the v2 files
TEST = PRIVATE / f"test_fight{VERSION}.jsonl"
MANIFEST = trainkit.PUBLIC / f"freeze_v{VERSION}.json"
FEWSHOT = trainkit.PUBLIC / f"fewshot_v{VERSION}.json"
NOTES = notepool.PUBLIC / f"train_notes_{notepool.VER}.jsonl"   # v2: the 200 training notes (rewritten for facts v3, advice added 2026-11-11); v4 (NOTE_VER=v4): the 400 verdict notes
SALT = f"fight{VERSION}-test"


def sheet_hash(sheet):
    import fightsheet
    return trainkit.sha(fightsheet.sheet_text(sheet))


def build(n=100, seed=1):
    import fights, fightdata, fightfacts2, fightsheet, items as itemlib
    test_matches = sorted({r["match"] for r in trainkit.read_jsonl(trainkit.PRIVATE / "frozen_test.jsonl")}, key=lambda m: trainkit.order_key(m, SALT))
    train_matches = {r["match"] for r in trainkit.read_jsonl(trainkit.PRIVATE / "frozen_train.jsonl")}
    pool_matches = {r["match"] for r in notepool.load_pool().values()}
    assert not (set(test_matches) & train_matches) and not (set(test_matches) & pool_matches), "test matches overlap training or the note pool"
    db = __import__("sqlite3").connect(f"file:{fightdata.DS / 'state.db'}?mode=ro", uri=True)
    grp = dict(db.execute("select match_id, grp from matches"))
    db.close()
    items_cache, cands, rows = {}, [], {}
    for mid in test_matches:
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
            cands.append({"key": key, "match": mid, "outcome": sheet["outcome"], "role": facts["match"]["role"], "themes": set()})
            rows[key] = {"key": key, "match": mid, "fight_id": w["fight_id"], "patch": patch, "grp": grp.get(mid), "role": facts["match"]["role"], "sheet": sheet}
    chosen = sorted(notepool.select(cands, n, seed, quotas={}), key=lambda c: c["key"])
    PRIVATE.mkdir(parents=True, exist_ok=True)
    with open(TEST, "w", encoding="utf-8") as fh:
        for i, c in enumerate(chosen, start=1):
            fh.write(json.dumps({"n": i, **rows[c["key"]]}, ensure_ascii=False) + "\n")
    train_keys = sorted(json.loads((notepool.PUBLIC / "manifest.json").read_text(encoding="utf-8"))["keys"])
    man = {"version": int(VERSION), "what": f"frozen test sheets for the v{VERSION} fight notes (one fight per test match)",
           "salt": SALT, "n_test": len(chosen), "from_test_matches": len(test_matches),
           "outcomes": dict(collections.Counter(c["outcome"] for c in chosen)), "roles": dict(collections.Counter(c["role"] for c in chosen)),
           "test": [[c["key"], sheet_hash(rows[c["key"]]["sheet"])] for c in chosen],
           "train_note_keys": train_keys, "overlap_with_train_note_keys": len(set(train_keys) & {c["key"] for c in chosen}),
           "match_overlap_with_pool_or_v1_train": 0}
    assert man["overlap_with_train_note_keys"] == 0
    MANIFEST.write_text(json.dumps(man, indent=1), encoding="utf-8")
    problems = trainkit.identifier_problems(man)
    assert not problems, problems
    print(f"{len(cands)} candidate fights in {len(test_matches)} test matches; froze {len(chosen)}:", man["outcomes"], man["roles"])


def load_test(private=None, manifest=None):
    """The frozen test rows in manifest order; refuses a row whose sheet no longer matches the committed hash."""
    man = json.loads(pathlib.Path(manifest or MANIFEST).read_text(encoding="utf-8"))
    want = dict(man["test"])
    rows = {r["key"]: r for r in trainkit.read_jsonl(private or TEST)}
    if set(rows) != set(want):
        raise ValueError("the private test file and the committed manifest list different fights")
    for k, h in want.items():
        if sheet_hash(rows[k]["sheet"]) != h:
            raise ValueError(f"test sheet {k} does not match the committed hash: restore the frozen file, do not rebuild")
    return [rows[k] for k, _ in man["test"]]


def choose_fewshot(examples):
    """One worked example per outcome: the training example whose sheet is closest to the median sheet length of its outcome (ties: smaller key).
    examples: records of train_notes_v2.jsonl. Pure."""
    groups = {"lost": "the enemy got more kills", "won": "your side got more kills", "even": "the kill count was even"}
    out = []
    for label, phrase in groups.items():
        g = sorted((e for e in examples if phrase in e["messages"][1]["content"].split("\n", 1)[0]), key=lambda e: e["key"])
        if not g:
            raise ValueError(f"no example with outcome {label!r}")
        med = statistics.median(len(e["messages"][1]["content"]) for e in g)
        best = min(g, key=lambda e: (abs(len(e["messages"][1]["content"]) - med), e["key"]))
        out.append({"key": best["key"], "group": label, "user": best["messages"][1]["content"], "answer": best["messages"][2]["content"]})
    return out


def note_mod():
    """The note module of this run: fightnote4 (verdicts) when NOTE_VER=v4, else fightnote2 (the finished v2/v3 experiments)."""
    import fightnote2, fightnote4
    return fightnote4 if notepool.VER == "v4" else fightnote2


def check_fn(mod):
    """The gate function of a note module: check_note4 or check_note2, same signature (note, sheet, vocab)."""
    return getattr(mod, "check_note4", None) or mod.check_note2


def system_prompt(chosen):
    parts = [note_mod().SYSTEM, "", "WORKED EXAMPLES. Each shows a fight sheet and an answer that passed every check. They are about OTHER fights: never copy "
             "their numbers, names or facts; answer the new sheet in the same way."]
    for n, ex in enumerate(chosen, start=1):
        parts += ["", f"EXAMPLE {n} SHEET:", ex["user"], "", f"EXAMPLE {n} ANSWER:", ex["answer"]]
    return "\n".join(parts)


def fewshot():
    ex = trainkit.read_jsonl(NOTES)
    test_keys = {k for k, _ in json.loads(MANIFEST.read_text(encoding="utf-8"))["test"]}
    doc = choose_fewshot(ex)
    assert not any(d["key"] in test_keys for d in doc), "a few-shot example is a test item"
    assert not trainkit.identifier_problems(doc)
    FEWSHOT.write_text(json.dumps(doc, indent=1, ensure_ascii=False), encoding="utf-8")
    print("few-shot examples:", [(d["group"], d["key"]) for d in doc], "->", FEWSHOT)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "build":
        a = sys.argv[2:]
        build(int(a[a.index("--n") + 1]) if "--n" in a else 100)
    elif cmd == "fewshot":
        fewshot()
