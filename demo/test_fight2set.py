"""Tests for fight2set.py and eval_fight2.py with fake chat functions and the synthetic fixture world. No Ollama, no dataset."""
import json, pathlib, sys, tempfile, urllib.error
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import blindsheet2, coach, eval_fight2, fights, fightfacts2, fightnote2, fightsheet, fight2set, fixture_fight as fx, trainkit, testkit

VOCAB = coach.Vocab({}, {c: c for c in fx.CHAMPS})
LOST = [fx.levelup(500, 1, 3), fx.levelup(500, 6, 4), fx.kill(580, 6, 2), fx.kill(600, 6, 1, assists=[7], received=[(6, 220), (6, 77)], dealt=[(6, 74)])]
quiet = lambda *a: None


def row(key="k1", events=LOST, **world):
    match, tl = fx.make_world(events=events, **world)
    win = fights.fight_windows(match, tl, 1)[0]
    sheet = fightsheet.build_sheet(fightfacts2.fight_facts2(match, tl, 1, win, fx.ITEMS), VOCAB)
    return {"key": key, "match": "M_1", "fight_id": win["fight_id"], "patch": "16.21", "grp": "GOLD", "role": "support", "sheet": sheet}


def faithful_chat(sheet):
    """A model that writes a gate-passing note for the sheet."""
    ids = [i["id"] for i in sheet["items"]]
    note = {"headline": "Your side lost this fight.", "factors": [{"refs": [ids[0]], "text": sheet["items"][0]["text"]}, {"refs": [ids[1]], "text": sheet["items"][1]["text"]}],
            "read": "This could mean the enemy was ahead.", "advice": ["You could have stayed closer to your team."], "check": ["Where were you standing?"], "encouragement": ""}

    def chat(model, system, user, schema, temperature=0.2, seed=7):
        return note, json.dumps(note), {"seconds": 2.0, "prompt_tokens": 500, "output_tokens": 120, "tokens_per_s": 60.0}
    return chat


def test_run_writes_opaque_records_that_compare_runs_reads_and_resumes():
    r = row()
    with tempfile.TemporaryDirectory() as d:
        jf = eval_fight2.run([r], "fake", fightnote2.SYSTEM, "p5_test", 11, 2, chat=faithful_chat(r["sheet"]), vocab_for=lambda p: VOCAB, out_dir=d, log=quiet)
        eval_fight2.run([r], "fake", fightnote2.SYSTEM, "p5_test", 11, 2, chat=faithful_chat(r["sheet"]), vocab_for=lambda p: VOCAB, out_dir=d, log=quiet)
        recs = trainkit.read_jsonl(jf)
        assert len(recs) == 1 and recs[0]["match"] == "k1" and recs[0]["first_ok"] and "M_1" not in jf.read_text(encoding="utf-8")
        assert recs[0]["brief"].startswith("FIGHT:") and recs[0]["first_output"]["headline"]


def test_transient_error_writes_nothing():
    r = row()

    def down(*a, **k):
        raise urllib.error.URLError("refused")
    with tempfile.TemporaryDirectory() as d:
        try:
            eval_fight2.run([r, r, r], "fake", fightnote2.SYSTEM, "p5_test", 11, 2, chat=down, vocab_for=lambda p: VOCAB, out_dir=d, log=quiet)
        except SystemExit:
            pass
        assert not (pathlib.Path(d) / "p5_test_fight2.jsonl").exists()


def test_load_test_refuses_a_changed_sheet():
    r = row()
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        (d / "t.jsonl").write_text(json.dumps(r) + "\n", encoding="utf-8")
        (d / "m.json").write_text(json.dumps({"test": [[r["key"], fight2set.sheet_hash(r["sheet"])]]}), encoding="utf-8")
        assert fight2set.load_test(d / "t.jsonl", d / "m.json")[0]["key"] == "k1"
        r["sheet"]["items"][0]["text"] += " changed"
        (d / "t.jsonl").write_text(json.dumps(r) + "\n", encoding="utf-8")
        try:
            fight2set.load_test(d / "t.jsonl", d / "m.json")
            raise AssertionError("should refuse")
        except ValueError as e:
            assert "committed hash" in str(e)


def example(key, header, user_len):
    return {"key": key, "messages": [{"role": "system", "content": "s"}, {"role": "user", "content": header + "\n" + "x" * user_len}, {"role": "assistant", "content": "{}"}]}


def test_fewshot_picks_the_example_closest_to_the_median_per_outcome():
    ex = [example("a", "FIGHT: ... By kills, the enemy got more kills.", n) for n in (100, 200, 300)] + \
         [example("b", "FIGHT: ... By kills, your side got more kills.", 50)] + [example("c", "FIGHT: ... By kills, the kill count was even.", 70)]
    got = {g["group"]: g["key"] for g in fight2set.choose_fewshot(ex)}
    assert got == {"lost": "a", "won": "b", "even": "c"} and len(fight2set.choose_fewshot(ex)) == 3
    assert fight2set.choose_fewshot(ex)[0]["user"].endswith("x" * 200)
    text = fight2set.system_prompt(fight2set.choose_fewshot(ex))
    assert text.startswith(fightnote2.SYSTEM) and "EXAMPLE 3 ANSWER:" in text


def test_blind_sheet_hides_the_labels_and_keeps_a_private_key():
    rows = [row(f"k{i}") for i in range(6)]
    note = lambda t: {"first_output": {"headline": t, "factors": [{"refs": ["F1"], "text": "x"}], "read": "could", "check": ["q?"], "encouragement": ""}}
    a = {(r["key"], 1): note("NOTEONE") for r in rows}
    b = {(r["key"], 1): {"first_output": None} for r in rows}
    md, key = blindsheet2.build(rows, a, b, "tuned", "stock", 4, 5)
    assert md.count("## Fight") == 4 == len(key["items"]) and "tuned" not in md.lower() and "stock" not in md.lower()
    assert md.count("(no valid answer)") == 4 and md.count("NOTEONE") == 4
    assert all({i["note_a"], i["note_b"]} == {"tuned", "stock"} for i in key["items"])


def test_blind_sheet_final_mode_shows_accepted_notes_and_only_fights_where_both_passed():
    rows = [row(f"k{i}") for i in range(6)]
    mk = lambda ok, t: {"final_ok": ok, "first_output": {"headline": "FIRST" + t, "factors": [{"refs": ["F1"], "text": "x"}], "read": "could", "check": ["q?"], "encouragement": ""},
                        "final_output": {"headline": "FINAL" + t, "factors": [{"refs": ["F1"], "text": "x"}], "read": "could", "check": ["q?"], "encouragement": ""}}
    a = {(r["key"], 1): mk(True, "A") for r in rows}
    b = {(r["key"], 1): mk(i % 2 == 0, "B") for i, r in enumerate(rows)}   # stock failed the gate on 3 of the 6
    md, key = blindsheet2.build(rows, a, b, "tuned", "stock", 20, 5, shown="final")
    assert len(key["items"]) == 3 and "FIRST" not in md and md.count("FINALA") == 3 and md.count("FINALB") == 3
    md2, key2 = blindsheet2.build(rows, a, b, "tuned", "stock", 20, 5)
    assert len(key2["items"]) == 6 and "FINAL" not in md2


def test_v4_switches_the_note_module_gate_and_notes_file():
    import fightnote4, notepool
    old = notepool.VER
    try:
        notepool.VER = "v2"
        assert fight2set.note_mod() is fightnote2 and fight2set.check_fn(fightnote2) is fightnote2.check_note2
        notepool.VER = "v4"
        assert fight2set.note_mod() is fightnote4 and fight2set.check_fn(fightnote4) is fightnote4.check_note4
    finally:
        notepool.VER = old


def test_blind_sheet_shows_the_verdict_of_a_v4_note():
    note = {"headline": "H", "factors": [{"refs": ["F1"], "text": "x"}], "verdict": "caught_out_of_position", "read": "could", "advice": [], "check": ["q?"], "encouragement": ""}
    assert "*Verdict:* caught out of position" in blindsheet2.render_note(note)
    assert "Verdict" not in blindsheet2.render_note({k: v for k, v in note.items() if k != "verdict"})


testkit.run(globals())
