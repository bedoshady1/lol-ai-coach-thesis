# Freeze, Train, Compare: Implementation Plan (Plan 4 of 5)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Freeze the briefs (which brief-set matches are trained on and which 300 + 300 are the test set), commit the keep-or-drop rule, generate gate-filtered training examples from stock Qwen3-8B (self-distillation, no judgement filter), fine-tune Qwen3-8B with QLoRA on the owner's RTX 3070, load the tuned model into Ollama, and compare stock, stock + few-shot and tuned on the same 300 test reports and 300 test fight notes, ending with the committed rule's verdict and the owner's spot-check sheet.

**Architecture:** `trainkit.py` (paths, opaque keys, identifier guard, the two tasks wired to the EXISTING prompts, schemas, brief texts and gates) → `freeze_briefs.py` (brief set only, salted-hash order, rank-aware report briefs with section H exactly as `measure_brief_h.py` builds them, one fight brief per match; private frozen files + a committed manifest of opaque keys and brief hashes) → `keep_or_drop.py` reading a committed rule file → `make_train_data.py` (the existing retry loop `coach.generate_task`, raw answer captured, gate passes kept as chat examples) → `train_qlora.py` (Unsloth, 4-bit, LoRA, answers-only loss) → `export_gguf.py` + `make_modelfile.py` (Q4_K_M GGUF with the stock Modelfile's template) → `eval_frozen.py` (records in the format `compare_runs.py` reads) → `keep_or_drop.py` verdict, `spotcheck.py` sheet.

**Tech Stack:** Python 3.13 standard library for everything that runs in the repo's normal environment (tests use `vision/testkit.py`). Training runs in a SEPARATE venv (Python 3.12, Unsloth, trl) outside the repo, created in Task 4 only after the owner agrees to the installs and downloads. Ollama for inference.

**Spec:** `docs/superpowers/specs/2026-11-07-finetuned-coach-fight-notes-design.md` section 4 (fine-tuning and evaluation), section 3 (freeze rule, brief-length rule), section 1b (day-1 results, the weak judgement metric), section 9 (first-attempt or all passes: decided in this plan). Owner decision 2026-11-07 (`CLAUDE.md` S-043): **no judgement filter for the first training run**; the thesis claim is reliability and speed, not better judgement.

**What was run while writing this plan (2026-11-08, `V-OBS`, in a scratch copy outside the repo; no repo file was created or changed except this plan):**
- Every code block below was extracted from this plan into a clean copy of `demo/` at HEAD `33883c4` and run. New tests: `test_plan4_freeze` 10/10, `test_keep_or_drop` 9/9, `test_make_train_data` 9/9, `test_train_prep` 5/5, `test_make_modelfile` 1/1, `test_eval_frozen` 6/6. Existing tests still pass in that copy (`test_coach_loop` 3, `test_coach_lessons` 14, `test_fightnote` 23, `test_fight_eval` 10); `test_coach` (14) needs the git-ignored `probe_output/raw`, so it was run in the repo itself (no file changed there) and passed. `train_qlora.py` (beyond its pure functions) and `export_gguf.py` were only compiled: they need Unsloth and the GPU.
- Real data, scratch output only: the full freeze over Dataset v1 (4,846 brief-set matches; 61 s with 4 workers, 93 s with 2; run twice, byte-identical manifest and test file); a dry run of `make_train_data.py --fake` on 20 real frozen training briefs per task (20/20 faithful answers passed the real gates each); an end-to-end run of `eval_frozen.run` + `keep_or_drop.main` on the 300 + 300 real frozen test briefs with fake chat functions (the plumbing only; the fake numbers mean nothing); the 11 pilot-fight briefs built from the cached pilot game.
- Read-only measurements from the committed day-1 records (`research/llm_eval/day1_qwen3_8b.jsonl`, `fight_day1_qwen3_8b.jsonl`): Ollama token counts and characters per token (numbers in decision P4-4).
- **Not run:** any model, Ollama, the GPU, any install or download, any commit. Python packages present in the system Python (`V-OBS`, read with `importlib.metadata`, nothing imported): torch 2.6.0+cu126, transformers 4.50.2 (too old for Qwen3, which needs 4.51+), peft 0.15.1, bitsandbytes 0.45.4, datasets 3.5.0; **unsloth and trl missing**; no Qwen tokenizer in the Hugging Face cache. Python 3.12 is installed next to 3.13 (`py -0`). Disk: 68 GB free on C: (`df -h`, 2026-11-08). GPU: RTX 3070, 8,192 MiB, 1,145 MiB in use at that moment (`nvidia-smi`).

**Ground rules (from `CLAUDE.md`):** never present a planned thing as a result; label our own choices PROPOSED; never commit `.riot_key`, `dataset/`, clips, frames or anything with Riot IDs, PUUIDs or match ids (only opaque keys, aggregates, brief texts and model answers are committed); ask before installs or downloads; anything that needs a model or the GPU is a manual step.

**Commit trailer:** every commit in this plan ends with `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>` (second `-m` argument). Commit by pathspec (`git add <files>` then `git commit -m ...`), never `git add -A`.

**Line endings:** all new files are written with LF. Do not edit existing files with `sed`; this plan changes no existing repo file except `CLAUDE.md` and the spec in Task 7 (use the Edit tool there).

---

## Amendments made during execution — READ BEFORE RE-RUNNING THIS PLAN

None yet. If code review changes a file during execution, record it here (commit, files, what changed and why) and treat the repo file as the source of truth.

---

## Decisions taken in this plan (all PROPOSED, owner may change)

| # | Decision | Why |
|---|---|---|
| P4-1 | **Test-set rule.** Only brief-set matches (`rankbands.split_of == 'brief'`, 4,846). Order them by `sha256('plan4-v1|' + match id)`. The first 400 form the test pool: the first 300 whose report brief builds are the report test items, the first 300 whose player has a fight with kills are the fight test items. The pool's unused matches are spare and are **never trained on**. The other 4,446 are training matches. One participant per match from `Random('plan4-v1-player|' + id)`; one fight from `Random('plan4-v1-fight|' + id)`. | Disjoint by construction (test pool and training list are two slices of one ordering), deterministic, and inside the Plan 2 leakage rule. Measured: 300 reports and 300 fights built from the 400-match pool, 0 shared keys, 1 build error over all 4,846 matches (`StopIteration`, the known match without a lane opponent). |
| P4-2 | **The day-1 sample is not excluded from training.** | Day-1 (`--n 200 --seed 11` over all matches) was a stock-only check with the old vocabulary and briefs without section H; nothing from it is reused (stock is re-run on the frozen test set, P4-11). Measured overlap: of the 200 day-1 report matches 52 are in the brief set, 3 of them in the new test set and 49 in the training list (fight sample: 50, 3, 46). A stock answer to a training brief is the training target by design, so the overlap does no harm; the test set's only requirement is that it is disjoint from training, which it is. |
| P4-3 | **Training filter: first-attempt gate passes only for training run v1; retried passes are generated and stored with their attempt number but not trained on.** No judgement filter (owner). | First-attempt passes are the stricter target and answer the plain brief the model will see; a retried answer was produced with the gate's feedback appended to the prompt. Cost of storing retries: retries only run on the 6–11% of briefs that fail first (day-1). The other option (train on every gate pass, the STaR "rationalisation" idea [R134], closer to the owner's words "every note that passes the gate", and the only way the hard briefs get into the data) stays one flag away (`train_qlora.py --max-attempt 3`). Spec section 9 left this to "after the first generation run": Task 3 Step 5 prints both counts before training. **Owner decision point.** |
| P4-4 | **Target size: 1,000 first-attempt examples per task (2,000 in total), staged: 10 (smoke), 100 (yield checkpoint), then 1,000.** | Unsloth's dataset guide: at least 100 rows, more than 1,000 preferable ([S45]); LIMA used 1,000 curated examples ([R146], `V-ABS`). No evidence on file says what size our task needs; 1,000 per task is a practical choice, not a finding. Cost (`V-CALC`, day-1 first-attempt rates and seconds): reports 1,000 / 0.895 = 1,118 briefs × 13.1 s = 4.1 h, plus at most 117 × 2 retries × 13.1 s = 0.85 h; fights 1,000 / 0.94 = 1,064 × 2.9 s = 0.86 h, plus at most 64 × 2 × 2.9 s = 0.1 h; **about 5.9 h at most**. The training list (4,445 report and 4,438 fight briefs) is about four times what is needed. |
| P4-5 | **max_seq_length 2,560; an example longer than that (real Qwen3 tokenizer) is dropped, never truncated; more than 2% dropped stops the run.** | Measured: day-1 Ollama counts (Qwen3-8B, no section H): prompt median 916.5, p95 1,051, max 1,127 tokens; output median 643, p95 771, max 918; prompt + output max 2,007. Frozen briefs WITH section H (estimate, characters / 3.9): report prompt median 1,012, p95 1,178, max 1,406 (training list); fight prompt max 800. Worst case if the longest prompt met the longest answer and section H added 150 answer tokens: 1,406 + 918 + 150 ≈ 2,474. 2,560 leaves about 3% over that worst case and is below the 2,972 tokens Unsloth reports for an 8B QLoRA on a full 8 GB card ([S45]). Characters per token: lowest seen 3.89 (prompt) and 2.66 (answer JSON), so the estimate uses 3.9 and 2.6 (errs high). The real tokenizer counts are taken in Task 4 Step 6 before any training. |
| P4-6 | **QLoRA settings:** base `unsloth/Qwen3-8B-unsloth-bnb-4bit`; LoRA rank 16, alpha 16, dropout 0, all attention and MLP projections; lr 2e-4, linear schedule, 10 warm-up steps; 2 epochs; batch 1 × gradient accumulation 8 (= 500 optimizer steps for 2,000 examples); `adamw_8bit`; weight decay 0.01; Unsloth gradient checkpointing; seed 3407; loss on the answer only. | Inside the ranges of the Unsloth docs ([S45]: 1–3 epochs, lr 2e-4, rank 16/32). Batch 1 because of the 8 GB card. A final loss below 0.2 is flagged (Unsloth: likely overfitting). |
| P4-7 | **Few-shot baseline:** the stock model with two fixed worked examples in its system prompt, from the TRAINING examples only (first-attempt passes): reports one with section H and one without, fights one lost and one won; in each group the example whose brief length is closest to the group's median (ties: smaller key). Written once to `research/train/fewshot_v1.json` before the comparison; context window 8,192 for this variant. | A fixed, stated rule chosen before any test result, never a test item (the script refuses one). Size check: with the dry-run (fake, longer than real) answers the few-shot report system prompt is 10,645 characters (≈ 2,730 tokens by the estimate), so the longest report prompt plus answer stays near 5,100 estimated tokens; 8,192 leaves room. The context window differs from stock's 6,144, so few-shot speed is reported but not judged. |
| P4-8 | **Keep-or-drop rule as committed in Task 2** (spec 4.6): first-attempt pass, tuned minus stock, **pooled over the 600 items**, with a paired bootstrap 95% range above 0; numbers verified not lower, pooled and **on each task**; at most 1.5 times slower **on each task**; at least 100 shared items. | The spec gives one rule for one model; pooling the first-attempt test is our interpretation (fight notes have about 6 points of headroom). Owner may switch to "a clear gain on each task" by setting `pooled_first_ok` to false **before Task 3**; the code supports both. |
| P4-9 | **Quantisation Q4_K_M** for the tuned GGUF, Modelfile copied from stock `qwen3:8b` with only `FROM` changed. | Like for like with the stock model in Ollama (check its quantisation in Task 5 Step 1); a Q8_0 8B model is about 8.7 GB (`V-CALC`, 8.2 B parameters × about 8.5 bits) and would not fit the 8 GB card, so Ollama would put part of it on the CPU and the 1.5× speed limit would be measuring offloading, not tuning. Same chat template = same `think: false` behaviour as the demo. |
| P4-10 | **Privacy.** Private (git-ignored `dataset/train/v1/`): frozen briefs with match ids, the generation index, the training JSONL, adapters, GGUF. Committed (`research/train/`, `research/llm_eval/p4_*`): manifest with opaque keys (16 hex characters of sha256) and brief hashes, rule, stats, few-shot examples, comparison, spot-check sheet. Every example and every committed JSON passes `trainkit.identifier_problems` (identifier-like keys, puuid-like strings, Riot IDs `\w+#\w+`, match ids). | `CLAUDE.md` ground rules. The training JSONL holds no identifier either; it stays private only because it is large and derived from Riot match data (owner may commit it). |
| P4-11 | **Stock is re-run on the frozen test set**; the day-1 records are not reused as the baseline. | The day-1 runs used a different sample, briefs without section H and the old gate vocabulary (`CLAUDE.md` S-043 caution: the fight-note gate now also knows rune and spell names). |
| P4-12 | **Spot check blinded:** the two notes of each pilot fight appear as "Note 1"/"Note 2" in an order drawn per fight from a fixed seed; the key is a separate file. | The owner judges judgement; knowing which model wrote a note could bias that. |

---

## File structure

| File | Create or modify | Responsibility |
|---|---|---|
| `demo/trainkit.py` | create | Paths, opaque keys, brief hashes, identifier guard, task registry (existing prompts, schemas, brief texts, gates), token estimate, JSONL helpers, frozen-file loader with hash check, per-patch vocabulary, raw-text capture, one generation |
| `demo/freeze_briefs.py` | create | Split, build and freeze the briefs; write the private frozen files and the committed manifest |
| `demo/fixture_plan4.py` | create | Synthetic report and fight briefs and frozen items for the tests |
| `demo/test_plan4_freeze.py` | create | Tests for the two modules above |
| `research/train/keep_or_drop_rule_v1.json`, `.md` | create (committed before Task 3) | The rule, machine-readable and in words |
| `demo/keep_or_drop.py` | create | Reads the rule, applies it, prints secondary measures |
| `demo/test_keep_or_drop.py` | create | Verdict tests; thresholds come from the file |
| `demo/make_train_data.py` | create | Training-example generation, private index, stats, dry run |
| `demo/test_make_train_data.py` | create | Tests with fake chat functions |
| `demo/train_env_check.py` | create | Training-venv check (versions, CUDA, free VRAM, Ollama unloaded) |
| `demo/train_qlora.py` | create | QLoRA training (measure, smoke, full) |
| `demo/test_train_prep.py` | create | Tests for the pure parts of the two scripts above |
| `demo/export_gguf.py` | create | Merge adapter, export GGUF (Unsloth) |
| `demo/make_modelfile.py`, `demo/test_make_modelfile.py` | create | Tuned Modelfile from the stock one |
| `demo/fewshot.py` | create | Few-shot example choice and prompt |
| `demo/eval_frozen.py` | create | One variant over the frozen test briefs |
| `demo/spotcheck.py` | create | Pilot-fight notes and the blinded sheet |
| `demo/test_eval_frozen.py` | create | Tests for the three modules above |
| `research/train/freeze_v1.json`, `train_data_stats_v1.json`, `fewshot_v1.json`, `comparison_v1.json`, `spotcheck_*` | create (generated, committed) | Opaque keys, aggregates, texts without identifiers |
| `research/llm_eval/p4_{stock,fewshot,tuned}_{report,fight}.jsonl` | create (generated, committed) | Comparison records (opaque keys) |
| `dataset/train/v1/*` | create (generated, private) | Frozen briefs, index, training data, runs, GGUF |
| `CLAUDE.md`, spec section 4 | modify (Task 7) | Results, filled in only after the runs |

All commands run from the repo root `c:\Users\Bedon\Desktop\bachproj` (Git Bash). Test files are run as `python demo/test_x.py`.

---

### Task 0: Preflight

**Files:** none changed.

- [ ] **Step 1: Branch and existing tests**

Run: `git branch --show-current` — Expected: `fight-notes-week`.
Run: `for t in test_coach test_coach_loop test_coach_lessons test_fightnote test_fight_eval; do python demo/$t.py | tail -1; done`
Expected: `14/14`, `3/3`, `14/14`, `23/23`, `10/10 tests passed`.

- [ ] **Step 2: Inputs this plan needs (git-ignored or committed by Plan 2)**

Run: `ls dataset/state.db demo/rulebook/tables/v1/baselines.json demo/rulebook/tables/v1/lessons.json demo/ddragon/runesReforged_16.20.1.json && ls dataset/raw | wc -l`
Expected: all four exist; `40000` raw files.

- [ ] **Step 3: Private folder is ignored, public folder is not**

Run: `git check-ignore -v dataset/train/v1/x.jsonl; git check-ignore -v research/train/x.json || echo not-ignored`
Expected: the first line names `.gitignore` rule `dataset/`; then `not-ignored`.

- [ ] **Step 4: Disk**

Run: `df -h /c | tail -1` — Expected: at least 55 GB free (68 GB on 2026-11-08). Task 4–5 need roughly: training venv 5–8 GB, 4-bit base about 6 GB, merged 16-bit model 16.4 GB (8.2 B × 2 bytes, `V-CALC`), an f16 GGUF 16.4 GB if route B is used (deleted after quantising), Q4_K_M GGUF about 5 GB. These sizes are estimates.

---

### Task 1: Shared kit and the brief freeze

**Files:**
- Create: `demo/trainkit.py`, `demo/freeze_briefs.py`, `demo/fixture_plan4.py`, `demo/test_plan4_freeze.py`
- Generated: `dataset/train/v1/frozen_test.jsonl`, `frozen_train.jsonl` (private), `research/train/freeze_v1.json` (committed)

- [ ] **Step 1: Write the test fixture and the failing test**

**File: demo/fixture_plan4.py**
````python
"""Synthetic briefs and frozen items for the Plan 4 tests: one report brief (section H, from the lesson fixture) and one fight brief
(from the fight fixture), with fake vocabularies. No dataset, no Data Dragon download, no model."""
import json
import coach, ddnames, fightdata, fightrules, lessons, lessontable, fixture_fight as fx
from engine import pick
from fixture_lessons import DB, NAMES, row

R_VOCAB = coach.Vocab({}, {"Ahri": "Ahri", "Zed": "Zed", "Lux": "Lux"}, extra=ddnames.vocab_extra(NAMES, DB))
F_VOCAB = coach.Vocab({}, {c: c for c in fx.CHAMPS})


def report_brief():
    tab = lessontable.build([row(grp="PLATINUM", win=1, cs10=80) for _ in range(30)] +
                            [row(grp="PLATINUM", win=0, cs10=70, keystone="Summon Aery") for _ in range(30)])
    f = {"player": {"champion": "Ahri", "role": "MIDDLE", "kills": 2, "deaths": 5, "assists": 3}, "lane_opponent": {"champion": "Zed"},
         "match": {"won": False, "duration_min": 28.4}, "summary": {}}
    lessons.attach(f, row(win=0, cs10=68, keystone="Summon Aery"), "GOLD", tab)
    return coach.make_brief(f, lessons.insights(f), R_VOCAB, pick)


def fight_brief():
    match, tl = fx.make_world(events=fx.LOST_FIGHT, positions={2: fx.FAR_US})
    window, facts = fightdata.fights_of(match, tl, 1)[0]
    return fightrules.make_fight_brief(facts, F_VOCAB)


def vocab_for_task(task):
    return R_VOCAB if task == "report" else F_VOCAB


def item(task, n, brief=None, patch="16.20"):
    """A frozen item as freeze_briefs.py writes it (the match id is fake)."""
    brief = brief or (report_brief() if task == "report" else fight_brief())
    return {"key": f"k{task[0]}{n:03d}", "match": f"TEST_{n}", "patch": patch, "grp": "GOLD", "task": task,
            "fight_no": "F01" if task == "fight" else None, "brief": json.loads(json.dumps(brief))}
````

**File: demo/test_plan4_freeze.py**
````python
"""Tests for trainkit.py and freeze_briefs.py (keys, identifier guard, split, manifest, frozen-file check). No dataset, no model."""
import json, pathlib, sys, tempfile
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import freeze_briefs, trainkit, testkit
import fixture_plan4 as fx4

IDS = [f"EUW1_{7000000000 + i}" for i in range(1000)]


def test_opaque_keys_and_hashes_are_short_deterministic_and_never_look_like_a_puuid():
    assert trainkit.opaque(IDS[0]) == trainkit.opaque(IDS[0]) and len(trainkit.opaque(IDS[0])) == 16
    assert len({trainkit.opaque(m) for m in IDS}) == len(IDS)
    assert len(trainkit.sha("x")) == 32 and trainkit.identifier_problems([trainkit.sha("x"), trainkit.opaque(IDS[0])]) == []


def test_identifier_guard_catches_riot_ids_puuids_match_ids_and_identifier_keys():
    for bad in ("played by Faker#KR1", "x" * 78, "match EUW1_7703819561 was close", {"puuid": "abc"}, {"a": [{"riotIdGameName": "x"}]}):
        assert trainkit.identifier_problems(bad), bad


def test_identifier_guard_accepts_real_brief_texts():
    for task, brief in (("report", fx4.report_brief()), ("fight", fx4.fight_brief())):
        assert trainkit.identifier_problems(trainkit.TASKS[task]["text"](brief)) == [], task
        assert trainkit.identifier_problems(brief) == [], task


def test_split_is_disjoint_deterministic_and_sized():
    pool, train = freeze_briefs.split_plan(IDS, test_pool=400)
    assert len(pool) == 400 and len(train) == 600 and not set(pool) & set(train) and set(pool) | set(train) == set(IDS)
    assert (pool, train) == freeze_briefs.split_plan(list(reversed(IDS)), test_pool=400)   # input order does not matter


def test_pick_test_takes_the_first_n_built_items_and_refuses_a_short_pool():
    res = [(f"M{i}", {"key": f"r{i}"} if i % 3 else None, {"key": f"f{i}"}) for i in range(10)]
    reports, fights = freeze_briefs.pick_test(res, n=5)
    assert [r["key"] for r in reports] == ["r1", "r2", "r4", "r5", "r7"] and len(fights) == 5
    try:
        freeze_briefs.pick_test(res, n=8)
    except SystemExit:
        return
    raise AssertionError("a pool with too few report briefs was accepted")


def test_manifest_has_no_match_ids_and_no_test_key_among_training_matches():
    pool, train = freeze_briefs.split_plan(IDS[:20], test_pool=4)
    test_r = [{**fx4.item("report", i), "key": trainkit.opaque(m)} for i, m in enumerate(pool[:2])]
    test_f = [{**fx4.item("fight", i), "key": trainkit.opaque(m)} for i, m in enumerate(pool[:2])]
    train_items = [{**fx4.item("report", i), "key": trainkit.opaque(m)} for i, m in enumerate(train[:3])]
    man = freeze_briefs.manifest(test_r, test_f, train, train_items, {"test_pool": 4})
    assert trainkit.identifier_problems(man) == [] and "EUW1_" not in json.dumps(man)
    test_keys = {k for k, _, _ in man["test"]["report"] + man["test"]["fight"]}
    assert not test_keys & set(man["train_matches"]) and man["counts"]["train_report"] == 3 and man["counts"]["test_fight"] == 2
    assert man["test"]["fight"][0][1] == "F01" and man["test"]["report"][0][1] is None


def test_load_frozen_refuses_a_brief_that_no_longer_matches_the_manifest():
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        it = fx4.item("fight", 1)
        man = freeze_briefs.manifest([], [it], ["TRAIN_1"], [], {})
        (d / "m.json").write_text(json.dumps(man), encoding="utf-8")
        (d / "frozen_test.jsonl").write_text(json.dumps(it) + "\n", encoding="utf-8")
        assert [x["key"] for x in trainkit.load_frozen("test", "fight", d, d / "m.json")] == [it["key"]]
        it["brief"]["items"][0]["text"] += " changed"
        (d / "frozen_test.jsonl").write_text(json.dumps(it) + "\n", encoding="utf-8")
        try:
            trainkit.load_frozen("test", "fight", d, d / "m.json")
        except ValueError:
            return
        raise AssertionError("a changed test brief was accepted")


def test_load_frozen_refuses_a_training_item_outside_the_committed_list():
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        it = fx4.item("report", 1)
        (d / "m.json").write_text(json.dumps(freeze_briefs.manifest([], [], [], [], {})), encoding="utf-8")
        (d / "frozen_train.jsonl").write_text(json.dumps(it) + "\n", encoding="utf-8")
        try:
            trainkit.load_frozen("train", "report", d, d / "m.json")
        except ValueError:
            return
        raise AssertionError("a training item that is not in the manifest was accepted")


def test_read_jsonl_skips_a_cut_off_last_line_and_capturing_keeps_raw_text():
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "x.jsonl"
        p.write_text('{"a": 1}\n{"a": 2', encoding="utf-8")
        assert trainkit.read_jsonl(p) == [{"a": 1}] and trainkit.read_jsonl(pathlib.Path(d) / "missing.jsonl") == []
    cap = trainkit.capturing(lambda *a, **k: ({"x": 1}, '{"x": 1}', {}))
    cap("m", "s", "u", {}, seed=3)
    assert cap.raws == ['{"x": 1}']


def test_token_estimate_errs_high_against_the_day1_ratios():
    assert trainkit.est_tokens(3940, 0) == 1010 and trainkit.est_tokens(0, 2600) == 1000
    assert trainkit.est_tokens(3940, 1900) >= 3940 / 3.94 + 1900 / 2.66   # the lowest measured ratios give fewer tokens


testkit.run(globals())
````

- [ ] **Step 2: Run it to verify it fails**

Run: `python demo/test_plan4_freeze.py`
Expected: `ModuleNotFoundError: No module named 'freeze_briefs'`.

- [ ] **Step 3: Write the shared kit**

**File: demo/trainkit.py**
````python
"""Shared pieces for Plan 4 (freeze, training data, comparison): paths, opaque keys, the identifier guard, the two tasks, token estimate.

Private (git-ignored, under dataset/): frozen briefs with their match ids, the private index of generated examples, the training JSONL,
adapters and GGUF files. Public (committed, research/train/): the manifest with opaque keys and brief hashes, the keep-or-drop rule,
stats, the few-shot examples, the spot-check sheet. No committed file and no training text holds a match id, puuid or Riot ID.
"""
import hashlib, json, os, pathlib, re
import coach, fightnote, fightrules, rankbands

ROOT = pathlib.Path(__file__).resolve().parent.parent
VERSION = "v1"
PRIVATE = pathlib.Path(os.environ.get("PLAN4_PRIVATE_DIR") or ROOT / "dataset" / "train" / VERSION)
PUBLIC = pathlib.Path(os.environ.get("PLAN4_PUBLIC_DIR") or ROOT / "research" / "train")
MANIFEST = PUBLIC / f"freeze_{VERSION}.json"
SALT = f"plan4-{VERSION}"

ID_PATTERNS = {   # identifier-like strings that must never appear in a training example or a committed file
    "riot id": re.compile(r"\w+#\w+"),
    "puuid-like": re.compile(r"[A-Za-z0-9_-]{60,}"),
    "match id": re.compile(r"\b[A-Z]{2,4}\d?_\d{6,}\b"),
}

TASKS = {   # everything a task needs; the prompt, schema, brief text and gate are the existing ones, never copies
    "report": {"system": coach.SYSTEM, "schema": coach.SCHEMA, "text": coach.brief_text, "check": coach.check},
    "fight": {"system": fightnote.SYSTEM, "schema": fightnote.SCHEMA, "text": fightrules.fight_brief_text, "check": fightnote.check_note},
}


def opaque(mid):
    """Committed stand-in for a match id (anyone holding the private index can map it back; nobody else can)."""
    return hashlib.sha256(mid.encode()).hexdigest()[:16]


def order_key(mid, salt=SALT):
    """Deterministic shuffle key: sorting by it orders the brief set the same way on every machine."""
    return hashlib.sha256(f"{salt}|{mid}".encode()).hexdigest()


def sha(text):
    """First 32 hex characters of sha256 (a full 64-character hash would look like a puuid to the identifier guard)."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:32]


def identifier_problems(obj):
    """[] when obj is clean; else a list of problems (dict keys like puuid/riotId, puuid-like values, Riot IDs, match ids)."""
    problems = []
    try:
        rankbands.assert_clean(obj)
    except ValueError as e:
        problems.append(str(e))
    text = obj if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False)
    for name, rx in ID_PATTERNS.items():
        m = rx.search(text)
        if m:
            problems.append(f"{name}: {m.group(0)[:24]!r}")
    return problems


def est_tokens(prompt_chars, output_chars):
    """Token estimate from characters. Ratios are the LOWEST characters-per-token seen in the day-1 Qwen3-8B records (Ollama's own counts):
    prompt 3.89 (fight) to 3.94 (report), output JSON 2.66; rounded down to 3.9 and 2.6 so the estimate errs high. Not the real tokenizer."""
    return round(prompt_chars / 3.9 + output_chars / 2.6)


def read_jsonl(path):
    """Records of a JSONL file; a cut-off last line (a run killed mid-write) is skipped."""
    p = pathlib.Path(path)
    if not p.exists():
        return []
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try:
                out.append(json.loads(line))
            except ValueError:
                pass
    return out


def append_jsonl(path, rec):
    p = pathlib.Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")


def load_frozen(split, task, private=None, manifest=None):
    """Frozen items of one split and task, in manifest order. Refuses items whose brief text no longer matches the committed hash
    (the private file was rebuilt with different code) and test items that are not in the manifest."""
    private = pathlib.Path(private or PRIVATE)
    man = json.loads(pathlib.Path(manifest or MANIFEST).read_text(encoding="utf-8"))
    items = [r for r in read_jsonl(private / f"frozen_{split}.jsonl") if r["task"] == task]
    if split == "test":
        want = {k: h for k, _, h in man["test"][task]}
        for r in items:
            if want.get(r["key"]) != sha(TASKS[task]["text"](r["brief"])):
                raise ValueError(f"test item {r['key']} does not match the committed manifest: rebuild nothing, restore the frozen file")
        if len(items) != len(want):
            raise ValueError(f"{len(items)} {task} test items in the private file, {len(want)} in the manifest")
    else:
        train_keys = set(man["train_matches"])
        if any(r["key"] not in train_keys for r in items):
            raise ValueError("a training item is not in the committed training list")
    return items


_vocabs = {}


def vocab_for(patch):
    """Gate vocabulary for a patch ('16.19'), built once (coach.make_vocab: champions, completed items, runes, spells, boots, Q/W/E)."""
    if patch not in _vocabs:
        from items import load_items
        _vocabs[patch] = coach.make_vocab(load_items(patch)[0])
    return _vocabs[patch]


def capturing(chat):
    """Wrap a chat function so the raw text of every call is kept (generate_task stores the raw text only for failed attempts)."""
    raws = []

    def wrapped(*args, **kwargs):
        out = chat(*args, **kwargs)
        raws.append(out[1])
        return out
    wrapped.raws = raws
    return wrapped


def run_task(task, brief, vocab, model, chat, system=None, retries=2, seed=7, temperature=0.2):
    """One generation through the existing retry loop (coach.generate_task). Returns (result, raw texts of every attempt)."""
    T = TASKS[task]
    cap = capturing(chat)
    res = coach.generate_task(T["text"](brief), system or T["system"], T["schema"], lambda r: T["check"](r, brief, vocab),
                              model, retries, seed, temperature, cap)
    return res, cap.raws
````

- [ ] **Step 4: Write the freeze script**

**File: demo/freeze_briefs.py**
````python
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
````

- [ ] **Step 5: Run the tests**

Run: `python demo/test_plan4_freeze.py | tail -1`
Expected: `10/10 tests passed`.

- [ ] **Step 6: Freeze (real data, no model; about 1–2 minutes)**

Run: `python demo/freeze_briefs.py`
Expected (prototype run, 2026-11-08; the seconds vary):
```
brief set 4846 matches; test pool 400; training matches 4446
test items: 300 reports, 300 fights; training items: 4445 reports, 4438 fights; build errors {'StopIteration': 1}
test keys shared with training: 0; 61 s
```
If any count differs, stop: the Plan 2 tables, the rule code or the dataset changed since this plan was written; find out why before going on.

- [ ] **Step 7: Determinism check (the freeze must reproduce byte for byte)**

Run: `md5sum research/train/freeze_v1.json dataset/train/v1/frozen_test.jsonl > /tmp/p4.md5 && python demo/freeze_briefs.py --workers 2 | tail -1 && md5sum -c /tmp/p4.md5`
Expected: both files `OK`. (Prototype: both OK; the manifest is about 157 KB; in the test set 168 of 300 report briefs have section H; fight outcomes won 132, lost 127, even 41; patches 16.14–16.20.)

- [ ] **Step 8: Commit (code and the committed manifest; the frozen files are private)**

```bash
git add demo/trainkit.py demo/freeze_briefs.py demo/fixture_plan4.py demo/test_plan4_freeze.py research/train/freeze_v1.json
git commit -m "plan4: freeze 300+300 test briefs and the training list (brief set only, opaque keys, brief hashes)" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
```

---

### Task 2: Commit the keep-or-drop rule BEFORE any training data exists

**Files:**
- Create: `research/train/keep_or_drop_rule_v1.json`, `research/train/keep_or_drop_rule_v1.md`, `demo/keep_or_drop.py`, `demo/test_keep_or_drop.py`

- [ ] **Step 1: Write the rule (machine-readable and in words)**

**File: research/train/keep_or_drop_rule_v1.json**
````json
{
 "version": 1,
 "status": "COMMITTED BEFORE ANY TRAINING DATA WAS GENERATED (Plan 4 Task 2). Changing any value after that point makes the verdict invalid.",
 "source": "docs/superpowers/specs/2026-11-07-finetuned-coach-fight-notes-design.md section 4.6 (PROPOSED there, fixed here)",
 "baseline": "p4_stock",
 "candidate": "p4_tuned",
 "tasks": ["report", "fight"],
 "pooled_first_ok": true,
 "min_shared": 100,
 "ci_level": 0.95,
 "first_ok_diff_lower_bound_above": 0.0,
 "numbers_verified_diff_min": 0.0,
 "max_slowdown": 1.5,
 "speed_measure": "mean seconds of the first attempt over shared items, per task",
 "secondary_reported_only": [
  "first-attempt pass per task with its 95% range",
  "pass after up to 2 retries",
  "names verified (first attempt)",
  "output tokens and words (first attempt)",
  "violation types (first attempt)",
  "fight notes: top factor within the rules' top 3 by salience, ONLY on briefs with more than 3 scored findings (with 3 or fewer it is true by construction, spec 1b)",
  "fight notes: how often two variants pick the same top factor, and the overlap of their chosen findings",
  "the few-shot variant p4_fewshot against stock and against tuned (same measures, no verdict)",
  "owner spot check of the 11 pilot-fight notes: reasonable / debatable / wrong counts"
 ]
}
````

**File: research/train/keep_or_drop_rule_v1.md**
````markdown
# Keep-or-drop rule for the tuned coach (version 1)

Committed before any training data was generated (Plan 4, Task 2). The machine-readable copy is `keep_or_drop_rule_v1.json`; `demo/keep_or_drop.py` reads every threshold from it. Changing a value after training data exists makes the verdict invalid; a new rule needs a new version number and must be reported as a change.

Source: spec `docs/superpowers/specs/2026-11-07-finetuned-coach-fight-notes-design.md`, section 4.6 (PROPOSED there, fixed here).

## Comparison

- Same 300 frozen test reports and 300 frozen test fight notes for every variant (`research/train/freeze_v1.json`; never used for training).
- Baseline: stock `qwen3:8b`, plain prompt (`p4_stock`). Candidate: the tuned model, same plain prompt (`p4_tuned`). Same seeds, same gate, up to 2 retries.

## Rule: keep the tuned model only if ALL of these hold

1. At least 100 shared items per task.
2. First-attempt gate pass, tuned minus stock, pooled over reports and fight notes (600 paired items): the paired bootstrap 95% range (2,000 resamples, `demo/compare_runs.py`) lies entirely above 0.
3. Numbers verified on the first attempt (per-item share, averaged): the tuned model is not lower than stock, pooled and on each task.
4. Speed: mean seconds of the first attempt is at most 1.5 times stock's, on each task.

Otherwise the verdict is DROP: report it plainly and keep stock `qwen3:8b`. Stock already passed 89.5% (reports) and 94.0% (fight notes) on the first attempt in the day-1 check (spec 1b), so the headroom is small and a null result is a real possibility.

**Interpretation chosen here (PROPOSED, owner may change before Task 3):** the spec states one rule for one model. Point 2 is applied to the pooled items because fight notes leave only about 6 points of headroom; points 3 and 4 are applied per task so that a gain on one task cannot hide a loss of accuracy or speed on the other.

## Reported only (never change the verdict)

First-attempt pass per task with its 95% range; pass after retries; names verified; output tokens and words; violation types; for fight notes, the top factor within the rules' top 3 by salience **only on briefs with more than 3 scored findings** (with 3 or fewer it is true by construction, spec 1b), and how often two variants pick the same top factor; the few-shot variant (`p4_fewshot`) against stock and tuned; the owner's spot check of the 11 pilot-fight notes (reasonable / debatable / wrong counts, small sample stated).
````

- [ ] **Step 2: Write the failing test**

**File: demo/test_keep_or_drop.py**
````python
"""Tests for keep_or_drop.py: the verdict follows the COMMITTED rule file (thresholds are read from it, never hard-coded). No model."""
import json, pathlib, sys, tempfile
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import keep_or_drop, testkit

RULE_FILE = HERE.parent / "research" / "train" / "keep_or_drop_rule_v1.json"


def rows(first_oks, bad=0, seconds=10.0, task="report", refs=None):
    return {(f"k{i}", None if task == "report" else "F01"): {"match": f"k{i}", "first_ok": ok, "final_ok": True, "seconds_first": seconds,
            "first_stats": {"numbers": 10, "numbers_bad": bad, "names": 2, "names_bad": 0}, "output_tokens": 600, "first_words": 120,
            "brief": f"b{i}", **({"scored": 5, "agrees_top3": True, "first_refs": refs or ["F2"]} if task == "fight" else {})}
            for i, ok in enumerate(first_oks)}


def runs(ok_r, ok_f, **kw):
    return {"report": rows(ok_r, task="report", **kw), "fight": rows(ok_f, task="fight", **kw)}


RULE = keep_or_drop.load_rule(RULE_FILE)
STOCK = runs([True] * 85 + [False] * 15, [True] * 94 + [False] * 6)
BETTER = runs([True] * 99 + [False], [True] * 99 + [False])


def test_committed_rule_holds_the_spec_values():
    assert RULE["min_shared"] == 100 and RULE["max_slowdown"] == 1.5 and RULE["numbers_verified_diff_min"] == 0.0
    assert RULE["first_ok_diff_lower_bound_above"] == 0.0 and RULE["ci_level"] == 0.95 and RULE["tasks"] == ["report", "fight"]
    assert RULE["baseline"] == "p4_stock" and RULE["candidate"] == "p4_tuned"


def test_clear_gain_with_equal_numbers_and_speed_is_kept():
    keep, reasons, det = keep_or_drop.decide(RULE, STOCK, BETTER)
    assert keep is True and reasons == [] and det["pooled"]["n"] == 200 and det["pooled"]["first_ok_range"][0] > 0


def test_no_gain_is_dropped():
    keep, reasons, _ = keep_or_drop.decide(RULE, STOCK, STOCK)
    assert keep is False and any("pooled first-attempt pass" in r for r in reasons)


def test_lower_numbers_on_one_task_drops_even_with_a_gain():
    cand = {"report": rows([True] * 99 + [False], bad=1), "fight": BETTER["fight"]}
    keep, reasons, _ = keep_or_drop.decide(RULE, STOCK, cand)
    assert keep is False and any(r.startswith("report: numbers verified lower") for r in reasons)


def test_too_slow_drops_and_the_limit_comes_from_the_rule_file():
    slow = runs([True] * 99 + [False], [True] * 99 + [False], seconds=14.0)   # 1.4 times slower
    assert keep_or_drop.decide(RULE, STOCK, slow)[0] is True
    with tempfile.TemporaryDirectory() as d:
        strict = {**json.loads(RULE_FILE.read_text(encoding="utf-8")), "max_slowdown": 1.2}
        p = pathlib.Path(d) / "rule.json"
        p.write_text(json.dumps(strict), encoding="utf-8")
        keep, reasons, _ = keep_or_drop.decide(keep_or_drop.load_rule(p), STOCK, slow)
    assert keep is False and any("times slower" in r for r in reasons)


def test_too_few_shared_items_is_dropped():
    small_stock = {t: dict(list(r.items())[:60]) for t, r in STOCK.items()}
    small_better = {t: dict(list(r.items())[:60]) for t, r in BETTER.items()}
    keep, reasons, _ = keep_or_drop.decide(RULE, small_stock, small_better)
    assert keep is False and any("shared items" in r for r in reasons)


def test_a_rule_without_a_95_percent_level_or_with_a_missing_field_is_refused():
    with tempfile.TemporaryDirectory() as d:
        for bad in ({**RULE, "ci_level": 0.9}, {k: v for k, v in RULE.items() if k != "max_slowdown"}):
            p = pathlib.Path(d) / "rule.json"
            p.write_text(json.dumps(bad), encoding="utf-8")
            try:
                keep_or_drop.load_rule(p)
            except ValueError:
                continue
            raise AssertionError(f"accepted {bad}")


def test_secondary_measures_exclude_fights_with_three_or_fewer_scored_findings():
    r = rows([True, True, False], task="fight")
    list(r.values())[0]["scored"] = 3
    s = keep_or_drop.secondary({"t": {"fight": r}})["t"]["fight"]
    assert s["agree_top3_scored_over_3"] == "2/2" and s["first_ok"] == 2 and s["numbers_verified"] == "30/30"


def test_pairwise_agreement_between_two_variants():
    a = rows([True] * 4, task="fight", refs=["F2", "F3"])
    b = rows([True] * 4, task="fight", refs=["F2"])
    list(b.values())[0]["first_refs"] = ["F4"]
    p = keep_or_drop.pairwise(a, b)
    assert p == {"n": 4, "same_top": 3, "jaccard_mean": round((0 + 0.5 * 3) / 4, 3)}


testkit.run(globals())
````

- [ ] **Step 3: Run it to verify it fails**

Run: `python demo/test_keep_or_drop.py`
Expected: `ModuleNotFoundError: No module named 'keep_or_drop'`.

- [ ] **Step 4: Write the decision script**

**File: demo/keep_or_drop.py**
````python
"""Apply the committed keep-or-drop rule (research/train/keep_or_drop_rule_v1.json) to the 300-brief comparison and print the verdict.

Every threshold is read from the rule file; nothing is hard-coded here. The paired statistics come from demo/compare_runs.py (bootstrap,
2,000 resamples, 95% range): the rule file must say ci_level 0.95, because that is the only level compare_runs computes.
Verdict KEEP only if: enough shared items; the pooled (reports + fight notes) first-attempt pass difference, tuned minus stock, has a 95%
range whose lower end is above the rule's bound; the numbers-verified difference is not below the rule's minimum, pooled and on each task;
and the tuned model is at most max_slowdown times slower on each task. Otherwise DROP (keep stock), stated plainly.
Secondary measures are printed for the record and never change the verdict.
Usage: python demo/keep_or_drop.py [--rule research/train/keep_or_drop_rule_v1.json] [--fewshot p4_fewshot] [--eval-dir DIR] [--write]
"""
import argparse, json, pathlib, statistics, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import compare_runs, trainkit

RULE = trainkit.PUBLIC / "keep_or_drop_rule_v1.json"
EVAL = trainkit.ROOT / "research" / "llm_eval"
NEEDED = ("baseline", "candidate", "tasks", "min_shared", "ci_level", "first_ok_diff_lower_bound_above", "numbers_verified_diff_min", "max_slowdown")


def load_rule(path=RULE):
    rule = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    missing = [k for k in NEEDED if k not in rule]
    if missing:
        raise ValueError(f"rule file lacks {missing}")
    if rule["ci_level"] != 0.95:
        raise ValueError("compare_runs.py computes 95% ranges only; the rule must say ci_level 0.95")
    return rule


def runs(tag, tasks, eval_dir):
    """{task: (rows, errors, unreadable)} for one variant tag."""
    return {t: compare_runs.load_with_stats(pathlib.Path(eval_dir) / f"{tag}_{t}.jsonl") for t in tasks}


def pooled(rows_by_task):
    return {(t,) + k: r for t, rows in rows_by_task.items() for k, r in rows.items()}


def slowdown(rows_a, rows_b):
    shared = set(rows_a) & set(rows_b)
    a = statistics.mean(rows_a[k]["seconds_first"] for k in shared)
    b = statistics.mean(rows_b[k]["seconds_first"] for k in shared)
    return b / a if a else float("inf")


def decide(rule, base, cand):
    """base, cand: {task: rows}. Returns (keep, reasons, details). Pure."""
    reasons, details = [], {"tasks": {}}
    for t in rule["tasks"]:
        c = compare_runs.compare(base[t], cand[t], min_shared=rule["min_shared"])
        if not c["n"]:
            return False, [f"{t}: no shared items"], details
        c["slowdown"] = slowdown(base[t], cand[t])
        details["tasks"][t] = c
        if not c["enough"]:
            reasons.append(f"{t}: only {c['n']} shared items (rule needs {rule['min_shared']})")
        if c["numbers_diff"] < rule["numbers_verified_diff_min"]:
            reasons.append(f"{t}: numbers verified lower than stock ({100 * c['numbers_diff']:+.2f} points)")
        if c["slowdown"] > rule["max_slowdown"]:
            reasons.append(f"{t}: {c['slowdown']:.2f} times slower than stock (rule allows {rule['max_slowdown']})")
        if c["brief_mismatch"]:
            reasons.append(f"{t}: {c['brief_mismatch']} shared items have different briefs: not like for like")
    if rule.get("pooled_first_ok", True):
        p = compare_runs.compare(pooled({t: base[t] for t in rule["tasks"]}), pooled({t: cand[t] for t in rule["tasks"]}), min_shared=rule["min_shared"])
        details["pooled"] = p
        if p["first_ok_range"][0] <= rule["first_ok_diff_lower_bound_above"]:
            reasons.append(f"pooled first-attempt pass: 95% range {100 * p['first_ok_range'][0]:+.1f} to {100 * p['first_ok_range'][1]:+.1f} points does not lie above {100 * rule['first_ok_diff_lower_bound_above']:+.1f}")
        if p["numbers_diff"] < rule["numbers_verified_diff_min"]:
            reasons.append(f"pooled numbers verified lower than stock ({100 * p['numbers_diff']:+.2f} points)")
    else:   # the rule may instead ask for a clear gain on every task
        for t, c in details["tasks"].items():
            if c["first_ok_range"][0] <= rule["first_ok_diff_lower_bound_above"]:
                reasons.append(f"{t} first-attempt pass: 95% range lower end {100 * c['first_ok_range'][0]:+.1f} points is not above {100 * rule['first_ok_diff_lower_bound_above']:+.1f}")
    return not reasons, reasons, details


def secondary(tag_rows):
    """{tag: {task: summary}} of the reported-only measures. Pure."""
    out = {}
    for tag, by_task in tag_rows.items():
        out[tag] = {}
        for t, rows in by_task.items():
            rs = list(rows.values())
            n = len(rs)
            if not n:
                continue
            nums = sum(r["first_stats"]["numbers"] for r in rs)
            names = sum(r["first_stats"]["names"] for r in rs)
            s = {"n": n, "first_ok": sum(r["first_ok"] for r in rs), "final_ok": sum(r["final_ok"] for r in rs),
                 "numbers_verified": f"{nums - sum(r['first_stats']['numbers_bad'] for r in rs)}/{nums}",
                 "names_verified": f"{names - sum(r['first_stats']['names_bad'] for r in rs)}/{names}",
                 "output_tokens_mean": round(statistics.mean(r["output_tokens"] or 0 for r in rs)),
                 "words_mean": round(statistics.mean(r["first_words"] or 0 for r in rs)),
                 "seconds_first_mean": round(statistics.mean(r["seconds_first"] or 0 for r in rs), 2)}
            if t == "fight":
                usable = [r for r in rs if r.get("scored", 0) > 3 and r.get("agrees_top3") is not None]
                s["agree_top3_scored_over_3"] = f"{sum(r['agrees_top3'] for r in usable)}/{len(usable)}"
            out[tag][t] = s
    return out


def pairwise(rows_a, rows_b):
    """Fight notes: share of shared items with the same top factor, and mean overlap (Jaccard) of the chosen findings. Pure."""
    shared = [k for k in set(rows_a) & set(rows_b) if rows_a[k].get("first_refs") and rows_b[k].get("first_refs")]
    if not shared:
        return {"n": 0}
    same = sum(rows_a[k]["first_refs"][0] == rows_b[k]["first_refs"][0] for k in shared)
    jac = statistics.mean(len(set(rows_a[k]["first_refs"]) & set(rows_b[k]["first_refs"])) / len(set(rows_a[k]["first_refs"]) | set(rows_b[k]["first_refs"])) for k in shared)
    return {"n": len(shared), "same_top": same, "jaccard_mean": round(jac, 3)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rule", default=str(RULE))
    ap.add_argument("--fewshot", default="p4_fewshot", help="tag of the few-shot run (reported only); missing files are skipped")
    ap.add_argument("--write", action="store_true", help="also write research/train/comparison_v1.json")
    ap.add_argument("--eval-dir", default=str(EVAL))
    a = ap.parse_args()
    rule = load_rule(a.rule)
    base, cand = runs(rule["baseline"], rule["tasks"], a.eval_dir), runs(rule["candidate"], rule["tasks"], a.eval_dir)
    for tag, r in ((rule["baseline"], base), (rule["candidate"], cand)):
        for t, (rows, err, bad) in r.items():
            print(f"{tag} {t}: {len(rows)} usable records, {err} error records, {bad} unreadable lines")
    keep, reasons, det = decide(rule, {t: v[0] for t, v in base.items()}, {t: v[0] for t, v in cand.items()})
    for t, c in det["tasks"].items():
        print(f"{t}: shared {c['n']}; first-attempt pass {100 * c['first_ok_diff']:+.1f} points (95% range {100 * c['first_ok_range'][0]:+.1f} to "
              f"{100 * c['first_ok_range'][1]:+.1f}); numbers verified {100 * c['numbers_diff']:+.2f} points; slowdown {c['slowdown']:.2f}x")
    if "pooled" in det:
        p = det["pooled"]
        print(f"pooled: shared {p['n']}; first-attempt pass {100 * p['first_ok_diff']:+.1f} points (95% range {100 * p['first_ok_range'][0]:+.1f} to {100 * p['first_ok_range'][1]:+.1f})")
    print("VERDICT:", "KEEP the tuned model" if keep else "DROP the tuned model, keep stock qwen3:8b")
    for r in reasons:
        print("  -", r)
    tags = {rule["baseline"]: {t: v[0] for t, v in base.items()}, rule["candidate"]: {t: v[0] for t, v in cand.items()}}
    few = runs(a.fewshot, rule["tasks"], a.eval_dir) if all((pathlib.Path(a.eval_dir) / f"{a.fewshot}_{t}.jsonl").exists() for t in rule["tasks"]) else None
    if few:
        tags[a.fewshot] = {t: v[0] for t, v in few.items()}
    sec = secondary(tags)
    pw = {f"{x} vs {y}": pairwise(tags[x]["fight"], tags[y]["fight"]) for i, x in enumerate(tags) for y in list(tags)[i + 1:]}
    print("secondary (reported only):", json.dumps(sec, indent=1))
    print("fight notes, pairwise agreement:", json.dumps(pw))
    if a.write:
        doc = {"rule": a.rule, "verdict": "KEEP" if keep else "DROP", "reasons": reasons, "secondary": sec, "pairwise": pw,
               "tasks": {t: {k: c[k] for k in ("n", "first_ok_diff", "first_ok_range", "numbers_diff", "numbers_range", "slowdown")} for t, c in det["tasks"].items()},
               "pooled": {k: det["pooled"][k] for k in ("n", "first_ok_diff", "first_ok_range", "numbers_diff", "numbers_range")} if "pooled" in det else None}
        (trainkit.PUBLIC / f"comparison_{trainkit.VERSION}.json").write_text(json.dumps(doc, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
````

- [ ] **Step 5: Run the tests**

Run: `python demo/test_keep_or_drop.py | tail -1`
Expected: `9/9 tests passed`.

- [ ] **Step 6: Owner check of the interpretation (P4-8), then commit — this commit must come before Task 3**

Show the owner `research/train/keep_or_drop_rule_v1.md` (one paragraph: pooled first-attempt test, per-task numbers and speed). If the owner wants a clear gain on each task instead, set `"pooled_first_ok": false` in the JSON (and say so in the `.md`) before committing.

```bash
git add research/train/keep_or_drop_rule_v1.json research/train/keep_or_drop_rule_v1.md demo/keep_or_drop.py demo/test_keep_or_drop.py
git commit -m "plan4: keep-or-drop rule committed before any training data (spec 4.6), and the script that applies it" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
```
Run: `git log --oneline -1 -- research/train/keep_or_drop_rule_v1.json` — note the SHA; Task 7 quotes it as proof of order.

---

### Task 3: Training data (stock Qwen3-8B on the frozen training briefs)

**Files:**
- Create: `demo/make_train_data.py`, `demo/test_make_train_data.py`
- Generated: `dataset/train/v1/train_{report,fight}.jsonl`, `index_{report,fight}.jsonl` (private), `research/train/train_data_stats_v1.json` (committed)

- [ ] **Step 1: Write the failing test**

**File: demo/test_make_train_data.py**
````python
"""Tests for make_train_data.py with fake chat functions: what is kept, what is refused, resume, stats. No Ollama, no dataset."""
import json, pathlib, sys, tempfile, urllib.error
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import coach, fightnote, fightrules, make_train_data as mtd, trainkit, testkit
import fixture_plan4 as fx4

R_ITEMS = [fx4.item("report", i) for i in range(4)]
F_ITEMS = [fx4.item("fight", i) for i in range(4)]
quiet = lambda *a: None


def run(task, items, target, chat_for, d, retries=2):
    return mtd.generate(task, items, target, "fake", 101, 0.2, retries, pathlib.Path(d), chat_for, lambda p: fx4.vocab_for_task(task), log=quiet)


def test_faithful_answers_pass_the_real_gates():
    for task, items in (("report", R_ITEMS), ("fight", F_ITEMS)):
        b = items[0]["brief"]
        assert trainkit.TASKS[task]["check"](mtd.fake_answer(task, b), b, fx4.vocab_for_task(task))["ok"], task


def test_examples_are_the_inference_prompt_and_the_raw_answer():
    with tempfile.TemporaryDirectory() as d:
        assert run("fight", F_ITEMS, 2, mtd.fake_chat, d) == 2
        ex = trainkit.read_jsonl(pathlib.Path(d) / "train_fight.jsonl")
        assert len(ex) == 2 and ex[0]["attempt"] == 1 and ex[0]["key"] == "kf000" and "match" not in ex[0]
        sysm, user, ans = (m["content"] for m in ex[0]["messages"])
        assert sysm == fightnote.SYSTEM and user == fightrules.fight_brief_text(F_ITEMS[0]["brief"])
        assert json.loads(ans) == mtd.fake_answer("fight", F_ITEMS[0]["brief"])
        idx = trainkit.read_jsonl(pathlib.Path(d) / "index_fight.jsonl")
        assert idx[0]["match"] == "TEST_0" and idx[0]["kept"] and idx[0]["seed"] == 101


def test_report_examples_use_the_coach_prompt():
    with tempfile.TemporaryDirectory() as d:
        run("report", R_ITEMS, 1, mtd.fake_chat, d)
        ex = trainkit.read_jsonl(pathlib.Path(d) / "train_report.jsonl")[0]
        assert ex["messages"][0]["content"] == coach.SYSTEM and ex["messages"][1]["content"] == coach.brief_text(R_ITEMS[0]["brief"])


def test_resume_skips_tried_briefs_and_stops_at_the_target():
    with tempfile.TemporaryDirectory() as d:
        run("fight", F_ITEMS, 1, mtd.fake_chat, d)
        assert run("fight", F_ITEMS, 3, mtd.fake_chat, d) == 3
        keys = [r["key"] for r in trainkit.read_jsonl(pathlib.Path(d) / "index_fight.jsonl")]
        assert keys == ["kf000", "kf001", "kf002"]


def flaky(task, brief):
    """Fails the gate on the first attempt (an unhedged link), passes after the feedback."""
    def chat(model, system, user, schema, temperature=0.2, seed=7):
        ans = mtd.fake_answer(task, brief)
        if "PREVIOUS ANSWER" not in user:
            ans = {**ans, "link": "This decided it."}
        return ans, json.dumps(ans), {"seconds": 1.0}
    return chat


def test_a_pass_after_a_retry_is_stored_with_its_attempt_number_and_does_not_count_toward_the_target():
    with tempfile.TemporaryDirectory() as d:
        assert run("fight", F_ITEMS[:2], 5, flaky, d) == 0
        ex = trainkit.read_jsonl(pathlib.Path(d) / "train_fight.jsonl")
        assert [e["attempt"] for e in ex] == [2, 2] and "PREVIOUS ANSWER" not in ex[0]["messages"][1]["content"]
        assert json.loads(ex[0]["messages"][2]["content"])["link"].startswith("This may")


def test_no_example_without_a_gate_pass_or_when_raw_text_differs():
    always_bad = lambda task, brief: (lambda *a, **k: ({"factors": []}, "{}", {"seconds": 1.0}))
    liar = lambda task, brief: (lambda *a, **k: (mtd.fake_answer(task, brief), '{"other": 1}', {"seconds": 1.0}))
    with tempfile.TemporaryDirectory() as d:
        run("fight", F_ITEMS[:1], 1, always_bad, d)
        run("fight", F_ITEMS[1:2], 1, liar, d)
        assert trainkit.read_jsonl(pathlib.Path(d) / "train_fight.jsonl") == []
        assert [r["why"] for r in trainkit.read_jsonl(pathlib.Path(d) / "index_fight.jsonl")] == ["no gate pass", "raw text differs from the accepted answer"]


def test_identifier_guard_refuses_an_example():
    it = fx4.item("fight", 9)
    it["brief"]["context"] += " Player Somebody#EUW was there."
    with tempfile.TemporaryDirectory() as d:
        run("fight", [it], 1, mtd.fake_chat, d)
        assert trainkit.read_jsonl(pathlib.Path(d) / "train_fight.jsonl") == []
        assert trainkit.read_jsonl(pathlib.Path(d) / "index_fight.jsonl")[0]["why"].startswith("identifier guard")


def test_transient_errors_are_not_recorded_and_three_in_a_row_stop_the_run():
    def down(task, brief):
        def chat(*a, **k):
            raise urllib.error.URLError("refused")
        return chat
    with tempfile.TemporaryDirectory() as d:
        try:
            run("fight", F_ITEMS, 4, down, d)
        except SystemExit:
            assert not (pathlib.Path(d) / "index_fight.jsonl").exists()
            return
    raise AssertionError("the run did not stop")


def test_stats_are_aggregates_without_keys():
    with tempfile.TemporaryDirectory() as d:
        run("fight", F_ITEMS, 2, mtd.fake_chat, d)
        s = mtd.stats(pathlib.Path(d))
    assert s["fight"]["tried"] == 2 and s["fight"]["first_yield"] == 1.0 and s["fight"]["examples_first_attempt"] == 2
    assert "kf000" not in json.dumps(s) and "TEST_0" not in json.dumps(s) and trainkit.identifier_problems(s) == []


testkit.run(globals())
````

- [ ] **Step 2: Run it to verify it fails**

Run: `python demo/test_make_train_data.py`
Expected: `ModuleNotFoundError: No module named 'make_train_data'`.

- [ ] **Step 3: Write the generator**

**File: demo/make_train_data.py**
````python
"""Training data for the tuned coach (self-distillation, spec section 4): stock Qwen3-8B answers frozen TRAINING briefs; answers that pass
the gate are kept as chat examples. No judgement filter (owner, 2026-11-07): every gate pass is kept, whatever factors it chose.

Each example is exactly what the model sees and says at inference: the task's system prompt (coach.SYSTEM or fightnote.SYSTEM), the brief
text (coach.brief_text or fightrules.fight_brief_text) as the user message, and the model's RAW answer text (the JSON the gate accepted).
Retries run as in the eval harness (up to 2, with the gate's feedback); the attempt number is stored so training can use first-attempt
passes only (the Plan 4 default) or every pass. Retried answers are stored under the plain brief, without the feedback text.

Outputs: PRIVATE/train_<task>.jsonl (examples: opaque key, task, attempt, messages; refused if anything identifier-like is found),
PRIVATE/index_<task>.jsonl (one row per tried brief, with the match id: private), PUBLIC/train_data_stats_v1.json (aggregates).
Resumable: a brief already in the index is skipped. --fake answers from the brief without Ollama (dry run; writes nothing unless --out).
Usage: python demo/make_train_data.py --task report --target 1000 [--model qwen3:8b] [--seed 101] [--fake --out DIR] [--stats]
"""
import argparse, collections, json, pathlib, socket, statistics, sys, time, urllib.error
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "vision"))
import llm, trainkit
from trainkit import TASKS

TRANSIENT = (urllib.error.URLError, TimeoutError, ConnectionError, socket.timeout)


def fake_answer(task, brief):
    """What a perfectly faithful model would answer: the brief's own sentences (used by --fake and by the tests)."""
    if task == "fight":
        first = next((i for i in brief["items"] if i["kind"] != "ctx"), brief["items"][0])
        return {"factors": [{"ref": first["id"], "text": first["text"]}], "link": "This may have mattered most in this fight.",
                "unknown": "The data cannot show how abilities were used."}
    sec = {"G": "went_well", "C": "team_context", "T": "work_on", "B": "build_checks", "H": "lessons"}
    r = {"opening": "A game with clear things to build on.", "closing": "Keep going.", **{s: [] for s in sec.values()}}
    for i in brief["items"]:
        e = {"ref": i["id"], "text": i["text"]}
        if i["id"][0] == "T":
            e["title"] = i["title"] or "Focus"
        r[sec[i["id"][0]]].append(e)
    return r


def fake_chat(task, brief):
    def chat(model, system, user, schema, temperature=0.2, seed=7):
        ans = fake_answer(task, brief)
        return ans, json.dumps(ans, indent=2), {"seconds": 0.01, "prompt_tokens": None, "output_tokens": None, "tokens_per_s": None}
    return chat


def example_from(task, item, res, raws, system=None):
    """(example or None, reason). Kept only if a gate pass exists, its raw text parses to exactly the accepted answer, and nothing in it
    looks like an identifier."""
    if res["fallback"]:
        return None, "no gate pass"
    k = len(res["attempts"])
    raw = raws[k - 1]
    try:
        if json.loads(raw) != res["report"]:
            return None, "raw text differs from the accepted answer"
    except (TypeError, ValueError):
        return None, "raw text is not JSON"
    T = TASKS[task]
    ex = {"key": item["key"], "task": task, "attempt": k,
          "messages": [{"role": "system", "content": system or T["system"]}, {"role": "user", "content": T["text"](item["brief"])},
                       {"role": "assistant", "content": raw}]}
    problems = trainkit.identifier_problems(ex)
    if problems:
        return None, f"identifier guard: {problems[0]}"
    return ex, "kept"


def index_row(task, item, res, why, model, seed, temperature):
    first = res["attempts"][0]
    return {"key": item["key"], "match": item["match"], "task": task, "model": model, "seed": seed, "temperature": temperature,
            "attempts": len(res["attempts"]), "first_ok": first["gate"]["ok"], "final_ok": not res["fallback"], "kept": why == "kept",
            "why": why, "first_violations": [v["type"] for v in first["gate"]["violations"]],
            "seconds_first": first["stats"].get("seconds"), "seconds_total": round(sum(a["stats"].get("seconds") or 0 for a in res["attempts"]), 2),
            "prompt_tokens": first["stats"].get("prompt_tokens"), "output_tokens": first["stats"].get("output_tokens"),
            "time": time.strftime("%Y-%m-%d %H:%M:%S")}


def generate(task, items, target, model, seed, temperature, retries, private, chat_for, vocab_for, log=print):
    """Walk the frozen training items in order until `target` first-attempt examples exist. Returns the number of first-attempt examples."""
    ex_path, idx_path = private / f"train_{task}.jsonl", private / f"index_{task}.jsonl"
    done = {r["key"] for r in trainkit.read_jsonl(idx_path)}
    have = sum(1 for e in trainkit.read_jsonl(ex_path) if e["attempt"] == 1)
    transient = 0
    for n, item in enumerate(items):
        if have >= target:
            break
        if item["key"] in done:
            continue
        try:
            res, raws = trainkit.run_task(task, item["brief"], vocab_for(item["patch"]), model, chat_for(task, item["brief"]),
                                          retries=retries, seed=seed + n, temperature=temperature)
        except TRANSIENT as e:   # server down or timeout: not recorded, so a rerun tries this brief again
            transient += 1
            log(f"transient error ({type(e).__name__}) on item {n}; not recorded")
            if transient >= 3:
                raise SystemExit("three transient errors: is Ollama running? Rerun to resume.")
            continue
        transient = 0
        ex, why = example_from(task, item, res, raws)
        if ex:
            trainkit.append_jsonl(ex_path, ex)
            have += ex["attempt"] == 1
        trainkit.append_jsonl(idx_path, index_row(task, item, res, why, model, seed + n, temperature))
        log(f"[{task} {n}] {why} (attempts {len(res['attempts'])}); first-attempt examples {have}/{target}")
    return have


def q(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p * len(xs)))] if xs else None


def stats(private):
    """Aggregates only (no keys, no match ids) for PUBLIC/train_data_stats_v1.json."""
    out = {}
    for task in TASKS:
        idx = trainkit.read_jsonl(private / f"index_{task}.jsonl")
        exs = trainkit.read_jsonl(private / f"train_{task}.jsonl")
        if not idx:
            continue
        tok = [trainkit.est_tokens(len(e["messages"][0]["content"]) + len(e["messages"][1]["content"]), len(e["messages"][2]["content"])) for e in exs]
        secs = [r["seconds_first"] for r in idx if r["seconds_first"] is not None]
        out[task] = {"tried": len(idx), "first_ok": sum(r["first_ok"] for r in idx), "final_ok": sum(r["final_ok"] for r in idx),
                     "examples_first_attempt": sum(e["attempt"] == 1 for e in exs), "examples_after_retry": sum(e["attempt"] > 1 for e in exs),
                     "refused": dict(collections.Counter(r["why"] for r in idx if r["final_ok"] and not r["kept"])),
                     "first_yield": round(sum(r["first_ok"] for r in idx) / len(idx), 4),
                     "first_violations": dict(collections.Counter(v for r in idx for v in r["first_violations"])),
                     "user_chars_mean": round(statistics.mean(len(e["messages"][1]["content"]) for e in exs)) if exs else None,
                     "answer_chars_mean": round(statistics.mean(len(e["messages"][2]["content"]) for e in exs)) if exs else None,
                     "est_tokens_median": statistics.median(tok) if tok else None, "est_tokens_p95": q(tok, .95), "est_tokens_max": max(tok) if tok else None,
                     "seconds_first_mean": round(statistics.mean(secs), 2) if secs else None,
                     "models": sorted({r["model"] for r in idx}), "temperatures": sorted({r["temperature"] for r in idx})}
    out["_note"] = "est_tokens = characters / 3.9 (prompt) + characters / 2.6 (answer), an estimate that errs high, not the Qwen3 tokenizer"
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", choices=list(TASKS))
    ap.add_argument("--target", type=int, default=1000, help="first-attempt examples wanted (PROPOSED 1,000 per task)")
    ap.add_argument("--model", default="qwen3:8b")
    ap.add_argument("--seed", type=int, default=101)
    ap.add_argument("--temperature", type=float, default=0.2)
    ap.add_argument("--retries", type=int, default=2)
    ap.add_argument("--fake", action="store_true", help="answer from the brief, no Ollama (dry run)")
    ap.add_argument("--out", default=None, help="private output folder (default trainkit.PRIVATE); required with --fake")
    ap.add_argument("--stats", action="store_true", help="only (re)write the stats file")
    a = ap.parse_args()
    private = pathlib.Path(a.out) if a.out else trainkit.PRIVATE
    if a.stats:
        s = stats(private)
        trainkit.PUBLIC.mkdir(parents=True, exist_ok=True)
        if trainkit.identifier_problems(s):
            raise SystemExit("stats refused by the identifier guard")
        (trainkit.PUBLIC / f"train_data_stats_{trainkit.VERSION}.json").write_text(json.dumps(s, indent=1), encoding="utf-8")
        print(json.dumps(s, indent=1))
        return
    if a.fake and not a.out:
        raise SystemExit("--fake needs --out (a dry run must not write into the real private folder)")
    if not a.task:
        raise SystemExit("--task is required")
    items = trainkit.load_frozen("train", a.task)
    chat_for = fake_chat if a.fake else (lambda task, brief: llm.chat)
    have = generate(a.task, items, a.target, "fake" if a.fake else a.model, a.seed, a.temperature, a.retries, private, chat_for, trainkit.vocab_for)
    print(f"done: {have} first-attempt {a.task} examples in {private / f'train_{a.task}.jsonl'}")


if __name__ == "__main__":
    main()
````

Notes: temperature 0.2 and up to 2 retries are the day-1 settings (PROPOSED: the yield figures in P4-4 were measured at those settings, and the tuned model learns the outputs stock gives at the temperature used for evaluation). `--stats` writes into `research/train/` even with `--out`; run it with `--out` only in a scratch checkout.

- [ ] **Step 4: Run the tests, then a dry run on the real frozen briefs (no model)**

Run: `python demo/test_make_train_data.py | tail -1`
Expected: `9/9 tests passed`.
Run: `for t in report fight; do python demo/make_train_data.py --task $t --target 20 --fake --out /tmp/p4dry | tail -2; done`
Expected (prototype): `[report 19] kept (attempts 1); first-attempt examples 20/20`, `done: 20 first-attempt report examples in ...`, and the same for `fight`. (The faithful answers pass the real gates on 20/20 real briefs per task.) Then `rm -rf /tmp/p4dry`.

- [ ] **Step 5: MANUAL (model needed): 10-item smoke run, then the 100-item yield checkpoint**

Preconditions: Ollama running (`ollama serve` or the tray app), `ollama list` shows `qwen3:8b`, no training job on the GPU.
Run: `python demo/make_train_data.py --task fight --target 10 --out dataset/train/v1_smoke` then the same with `--task report`.
Expected: about 30 s for 10 fight notes (day-1: 2.9 s per first attempt) and about 2–3 min for 10 reports (13.1 s), about 9–10 kept of 10 each (day-1 first-attempt rates 94.0% and 89.5%; with briefs that now have section H the rate is not yet measured). Look at one example: `head -c 1500 dataset/train/v1_smoke/train_report.jsonl` — the assistant content must be the JSON answer, the user content the brief, no match id.
Then the checkpoint in the real folder:
Run: `python demo/make_train_data.py --task fight --target 100 && python demo/make_train_data.py --task report --target 100 && python demo/make_train_data.py --stats`
Expected time: about 6 min (fight) + about 25 min (report). **Stop and report to the owner if `first_yield` is below 0.80 for reports or 0.85 for fights** (PROPOSED thresholds, about 10 points under day-1): the new section H or the new vocabulary may be causing a violation type that a prompt fix should address before 2,000 examples are made. Report `examples_first_attempt` and `examples_after_retry` to the owner here: this is the spec-9 decision point (P4-3).

- [ ] **Step 6: MANUAL (model needed, about 5–6 hours): the full set**

Run: `python demo/make_train_data.py --task fight --target 1000 && python demo/make_train_data.py --task report --target 1000 && python demo/make_train_data.py --stats`
Expected time (`V-CALC`, P4-4): at most about 1 h for fights and 4.9 h for reports. It resumes after an interruption (rerun the same command). Can run overnight; the GPU is then not free for training until it ends.

- [ ] **Step 7: Commit the code and the aggregate stats (the examples and index stay private)**

```bash
git add demo/make_train_data.py demo/test_make_train_data.py research/train/train_data_stats_v1.json
git commit -m "plan4: self-distilled training examples (gate passes, attempt number kept, private index) and their stats" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
```

---

### Task 4: Training environment, measurement, smoke run, the long run

**Files:**
- Create: `demo/train_env_check.py`, `demo/train_qlora.py`, `demo/test_train_prep.py`
- Generated (private): `dataset/train/v1/run1/` (adapter, logs, summary)

- [ ] **Step 1: Write the failing test**

**File: demo/test_train_prep.py**
````python
"""Tests for the pure parts of train_qlora.py and train_env_check.py. No GPU, no Unsloth, no model download."""
import json, pathlib, sys, tempfile
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import train_env_check, train_qlora, testkit

GOOD = ("<|im_start|>system\nS<|im_end|>\n<|im_start|>user\nBRIEF<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"
        '{"a": 1}<|im_end|>\n')


def test_rendered_example_must_have_one_turn_each_and_the_empty_think_block():
    assert train_qlora.check_rendered(GOOD) == GOOD
    for bad in (GOOD.replace("<think>\n\n</think>\n\n", ""), GOOD + "<|im_start|>assistant\n<think>\n\n</think>\n\n{}"):
        try:
            train_qlora.check_rendered(bad)
        except ValueError:
            continue
        raise AssertionError("accepted a wrongly rendered example")


def test_long_examples_are_dropped_never_truncated():
    exs = [{"n": 100}, {"n": 2600}, {"n": 2560}]
    kept, dropped = train_qlora.fit(exs, lambda e: e["n"], 2560)
    assert kept == [{"n": 100}, {"n": 2560}] and dropped == [{"n": 2600}] and exs[1] == {"n": 2600}


def test_examples_filter_by_attempt_and_smoke_takes_the_longest():
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        (d / "train_report.jsonl").write_text("".join(json.dumps({"task": "report", "attempt": a, "n": n}) + "\n" for a, n in ((1, 5), (2, 9), (1, 7))), encoding="utf-8")
        (d / "train_fight.jsonl").write_text(json.dumps({"task": "fight", "attempt": 1, "n": 3}) + "\n", encoding="utf-8")
        first = train_qlora.load_examples(d)
        assert [e["n"] for e in first] == [5, 7, 3] and len(train_qlora.load_examples(d, max_attempt=3)) == 4
        assert [e["n"] for e in train_qlora.smoke_subset(first, lambda e: e["n"], k=2)] == [7, 5]


def test_step_count_and_length_summary():
    assert train_qlora.steps(2000, 1, 8, 2) == 500 and train_qlora.steps(1001, 1, 8, 1) == 126
    assert train_qlora.summary_lengths([5, 1, 3]) == {"n": 3, "median": 3, "p95": 5, "max": 5}


def info(**kw):
    base = {"python": (3, 12, 9), "versions": {"torch": "2.7.1", "unsloth": "2026.10.1", "trl": "0.22.0", "transformers": "4.56.2",
                                                 "peft": "0.17.0", "bitsandbytes": "0.47.0"},
            "cuda": True, "free_mb": 7000, "total_mb": 8192, "gpu_processes": [], "ollama_loaded": []}
    return {**base, **kw}


def test_env_check_passes_a_ready_machine_and_names_each_problem():
    assert all(ok for ok, _ in train_env_check.evaluate(info()))
    fails = lambda i: [m for ok, m in train_env_check.evaluate(i) if not ok]
    assert any("free GPU memory 5000" in m for m in fails(info(free_mb=5000)))
    assert any("Ollama holds" in m for m in fails(info(ollama_loaded=["qwen3:8b"])))
    assert any("unsloth MISSING" in m for m in fails(info(versions={**info()["versions"], "unsloth": None})))
    assert any("transformers >= 4.51" in m for m in fails(info(versions={**info()["versions"], "transformers": "4.50.2"})))
    assert any(m.startswith("python 3.13") for m in fails(info(python=(3, 13, 2))))
    assert any("CUDA NOT" in m for m in fails(info(cuda=False)))


testkit.run(globals())
````
(The version numbers in `info()` are made-up test inputs, not a claim about any release.)

- [ ] **Step 2: Run it to verify it fails**

Run: `python demo/test_train_prep.py`
Expected: `ModuleNotFoundError: No module named 'train_env_check'`.

- [ ] **Step 3: Write the environment check**

**File: demo/train_env_check.py**
````python
"""Check the training environment BEFORE any QLoRA run (run it with the training venv's python). Prints versions, free GPU memory and
what else holds the GPU, and exits 1 with a clear message if training should not start. It installs nothing and loads no model.
Usage: <venv python> demo/train_env_check.py [--min-free-mb 6000]
"""
import argparse, importlib.metadata as md, json, platform, subprocess, sys, urllib.request

PACKAGES = ["torch", "unsloth", "unsloth_zoo", "trl", "transformers", "peft", "bitsandbytes", "datasets", "accelerate", "triton-windows"]
MIN_TRANSFORMERS = (4, 51)   # first transformers release with the Qwen3 architecture


def version_tuple(v):
    out = []
    for part in (v or "").split(".")[:2]:
        digits = "".join(ch for ch in part if ch.isdigit())
        out.append(int(digits) if digits else 0)
    return tuple(out)


def evaluate(info, min_free_mb=6000):
    """[(ok, message)] for the gathered facts. Pure, so it can be tested without a GPU."""
    v = info["versions"]
    out = [(info["python"][:2] in ((3, 10), (3, 11), (3, 12)), f"python {'.'.join(map(str, info['python']))} (3.10 to 3.12 expected for the training venv)")]
    for p in ("torch", "unsloth", "trl", "transformers", "peft", "bitsandbytes"):
        out.append((v.get(p) is not None, f"{p} {v.get(p) or 'MISSING'}"))
    if v.get("transformers"):
        out.append((version_tuple(v["transformers"]) >= MIN_TRANSFORMERS, f"transformers >= 4.51 for Qwen3 (have {v['transformers']})"))
    out.append((info["cuda"], "CUDA available to torch" if info["cuda"] else "CUDA NOT available to torch (CPU-only torch build?)"))
    free = info.get("free_mb")
    out.append((free is not None and free >= min_free_mb, f"free GPU memory {free} MB of {info.get('total_mb')} MB (need {min_free_mb})"))
    loaded = info.get("ollama_loaded") or []
    out.append((not loaded, "no model loaded in Ollama" if not loaded else f"Ollama holds {loaded}: run `ollama stop <model>` or quit Ollama"))
    others = [p for p in info.get("gpu_processes", []) if "python" not in p.lower()]
    out.append((True, f"other GPU processes (close the heavy ones): {others or 'none listed'}"))
    return out


def gather():
    versions = {}
    for p in PACKAGES:
        try:
            versions[p] = md.version(p)
        except md.PackageNotFoundError:
            versions[p] = None
    info = {"python": sys.version_info[:3], "platform": platform.platform(), "versions": versions, "cuda": False, "free_mb": None, "total_mb": None}
    try:
        import torch
        info["cuda"] = torch.cuda.is_available()
        if info["cuda"]:
            free, total = torch.cuda.mem_get_info()
            info["free_mb"], info["total_mb"] = free // 2**20, total // 2**20
            info["gpu"] = torch.cuda.get_device_name(0)
    except Exception as e:
        info["torch_error"] = f"{type(e).__name__}: {e}"
    try:
        q = subprocess.run(["nvidia-smi", "--query-compute-apps=process_name,used_memory", "--format=csv,noheader"], capture_output=True, text=True, timeout=20)
        info["gpu_processes"] = [l.strip() for l in q.stdout.splitlines() if l.strip()]
    except Exception:
        info["gpu_processes"] = []
    try:
        with urllib.request.urlopen("http://127.0.0.1:11434/api/ps", timeout=3) as r:
            info["ollama_loaded"] = [m["name"] for m in json.load(r).get("models", [])]
    except Exception:
        info["ollama_loaded"] = []   # server not running: nothing loaded
    return info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-free-mb", type=int, default=6000)
    a = ap.parse_args()
    info = gather()
    checks = evaluate(info, a.min_free_mb)
    print(json.dumps({k: info[k] for k in info if k != "versions"}, default=str))
    for ok, msg in checks:
        print("OK  " if ok else "FAIL", msg)
    if not all(ok for ok, _ in checks):
        sys.exit("environment not ready for training (see FAIL lines)")
    print("environment ready")


if __name__ == "__main__":
    main()
````

- [ ] **Step 4: Write the training script**

**File: demo/train_qlora.py**
````python
"""QLoRA fine-tuning of Qwen3-8B on the self-distilled examples (Unsloth, 4-bit base, LoRA adapters). Runs in the training venv only.

Data: PRIVATE/train_report.jsonl + train_fight.jsonl from make_train_data.py; first-attempt examples only by default (--max-attempt 1).
An example longer than --max-seq tokens (real Qwen3 tokenizer) is DROPPED and counted, never truncated (a cut answer would teach broken
JSON). Loss is on the assistant answer only (Unsloth train_on_responses_only). The rendered chat text must contain the empty think block
that Ollama's think:false inference uses; the run refuses to start otherwise.
Modes: --measure (token lengths only, no training), --smoke (50 longest examples, 20 steps: VRAM peak and seconds per step), full run.
Writes to --out: adapter/ (LoRA weights + tokenizer), train_log.jsonl (loss per logging step), summary.json (config, counts, VRAM, time).
Usage: <venv python> demo/train_qlora.py --out dataset/train/v1/run1 [--smoke | --measure] [--epochs 2] [--max-seq 2560]
"""
import argparse, json, math, pathlib, random, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import trainkit

BASE_MODEL = "unsloth/Qwen3-8B-unsloth-bnb-4bit"   # Unsloth's 4-bit Qwen3-8B (Apache 2.0); downloaded on first use (about 6 GB)
CONFIG = {   # all PROPOSED; ranges from the Unsloth docs ([S45]: 1-3 epochs, lr 2e-4, rank 16/32)
    "max_seq": 2560,          # measured: report prompt <= 1,406 est. tokens + answer <= 918 (+ H) -> worst sum about 2,484; see the plan
    "rank": 16, "alpha": 16, "dropout": 0.0,
    "target_modules": ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    "lr": 2e-4, "epochs": 2, "batch": 1, "grad_accum": 8, "warmup_steps": 10, "weight_decay": 0.01,
    "scheduler": "linear", "optim": "adamw_8bit", "seed": 3407, "logging_steps": 5,
}
USER_PART, ASSISTANT_PART = "<|im_start|>user\n", "<|im_start|>assistant\n"
EMPTY_THINK = "<think>\n\n</think>\n\n"


def load_examples(private, max_attempt=1, tasks=("report", "fight")):
    """Examples of the given tasks with attempt <= max_attempt, in file order."""
    out = []
    for t in tasks:
        out += [e for e in trainkit.read_jsonl(pathlib.Path(private) / f"train_{t}.jsonl") if e["attempt"] <= max_attempt]
    return out


def check_rendered(text):
    """Raise if the rendered chat text is not one system, one user and one assistant turn whose answer starts with the empty think block."""
    if text.count(ASSISTANT_PART) != 1 or text.count(USER_PART) != 1:
        raise ValueError("rendered example must hold exactly one user and one assistant turn")
    if not text.split(ASSISTANT_PART, 1)[1].startswith(EMPTY_THINK):
        raise ValueError("assistant turn does not start with the empty think block: the training text would not match Ollama's think:false prompt")
    return text


def fit(examples, n_tokens, max_seq):
    """(kept, dropped): an example whose token count exceeds max_seq is dropped, never truncated. n_tokens(example) -> int."""
    kept, dropped = [], []
    for e in examples:
        (kept if n_tokens(e) <= max_seq else dropped).append(e)
    return kept, dropped


def steps(n_examples, batch, grad_accum, epochs):
    return math.ceil(n_examples / (batch * grad_accum)) * epochs


def smoke_subset(examples, n_tokens, k=50):
    """The k LONGEST examples: the smoke run then measures the worst-case memory."""
    return sorted(examples, key=n_tokens, reverse=True)[:k]


def summary_lengths(lengths):
    s = sorted(lengths)
    pick = lambda p: s[min(len(s) - 1, int(p * len(s)))]
    return {"n": len(s), "median": pick(0.5), "p95": pick(0.95), "max": s[-1]} if s else {"n": 0}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--private", default=str(trainkit.PRIVATE))
    ap.add_argument("--max-attempt", type=int, default=1)
    ap.add_argument("--max-seq", type=int, default=CONFIG["max_seq"])
    ap.add_argument("--epochs", type=float, default=CONFIG["epochs"])
    ap.add_argument("--rank", type=int, default=CONFIG["rank"])
    ap.add_argument("--base", default=BASE_MODEL)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--measure", action="store_true")
    a = ap.parse_args()
    cfg = {**CONFIG, "max_seq": a.max_seq, "epochs": a.epochs, "rank": a.rank, "alpha": a.rank, "base": a.base, "max_attempt": a.max_attempt}
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    examples = load_examples(a.private, a.max_attempt)
    if not examples:
        raise SystemExit(f"no examples in {a.private}")

    from unsloth import FastLanguageModel                      # heavy imports only here, so the tests above run without them
    from unsloth.chat_templates import train_on_responses_only
    import torch
    from datasets import Dataset
    from trl import SFTTrainer, SFTConfig

    model, tokenizer = FastLanguageModel.from_pretrained(model_name=a.base, max_seq_length=a.max_seq, load_in_4bit=True, dtype=None)
    render = lambda e: check_rendered(tokenizer.apply_chat_template(e["messages"], tokenize=False, enable_thinking=False))
    cache = {}

    def n_tokens(e):
        k = id(e)
        if k not in cache:
            cache[k] = len(tokenizer(render(e), add_special_tokens=False)["input_ids"])
        return cache[k]

    lengths = {t: summary_lengths([n_tokens(e) for e in examples if e["task"] == t]) for t in ("report", "fight")}
    kept, dropped = fit(examples, n_tokens, a.max_seq)
    print("token lengths (real tokenizer):", json.dumps(lengths), f"| kept {len(kept)}, dropped (> {a.max_seq}) {len(dropped)}")
    if a.measure:
        (out / "lengths.json").write_text(json.dumps({"lengths": lengths, "kept": len(kept), "dropped": len(dropped)}, indent=1), encoding="utf-8")
        return
    if len(dropped) > 0.02 * len(examples):
        raise SystemExit(f"{len(dropped)} examples (> 2%) are longer than {a.max_seq} tokens: decide before training (raise --max-seq after a smoke run, or shorten briefs)")
    data = smoke_subset(kept, n_tokens) if a.smoke else kept
    random.Random(cfg["seed"]).shuffle(data)
    ds = Dataset.from_list([{"text": render(e)} for e in data])

    model = FastLanguageModel.get_peft_model(model, r=cfg["rank"], lora_alpha=cfg["alpha"], lora_dropout=cfg["dropout"],
                                             target_modules=cfg["target_modules"], bias="none",
                                             use_gradient_checkpointing="unsloth", random_state=cfg["seed"])
    import inspect   # trl renamed max_seq_length -> max_length and tokenizer -> processing_class across versions
    seq_key = "max_seq_length" if "max_seq_length" in inspect.signature(SFTConfig).parameters else "max_length"
    tok_key = "tokenizer" if "tokenizer" in inspect.signature(SFTTrainer.__init__).parameters else "processing_class"
    args = SFTConfig(output_dir=str(out / "checkpoints"), dataset_text_field="text", **{seq_key: a.max_seq},
                     per_device_train_batch_size=cfg["batch"], gradient_accumulation_steps=cfg["grad_accum"],
                     warmup_steps=cfg["warmup_steps"], learning_rate=cfg["lr"], weight_decay=cfg["weight_decay"],
                     lr_scheduler_type=cfg["scheduler"], optim=cfg["optim"], seed=cfg["seed"], logging_steps=cfg["logging_steps"],
                     report_to="none", save_strategy="no",
                     **({"max_steps": 20} if a.smoke else {"num_train_epochs": cfg["epochs"]}))
    trainer = SFTTrainer(model=model, train_dataset=ds, args=args, **{tok_key: tokenizer})
    trainer = train_on_responses_only(trainer, instruction_part=USER_PART, response_part=ASSISTANT_PART)
    torch.cuda.reset_peak_memory_stats()
    t0 = time.time()
    trainer.train()
    secs = time.time() - t0
    log = [h for h in trainer.state.log_history if "loss" in h]
    with (out / "train_log.jsonl").open("w", encoding="utf-8") as fh:
        for h in log:
            fh.write(json.dumps(h) + "\n")
    model.save_pretrained(str(out / "adapter"))
    tokenizer.save_pretrained(str(out / "adapter"))
    done_steps = trainer.state.global_step
    summ = {"config": cfg, "smoke": a.smoke, "examples": len(data), "dropped_too_long": len(dropped), "lengths": lengths,
            "steps": done_steps, "seconds": round(secs), "seconds_per_step": round(secs / max(done_steps, 1), 2),
            "vram_peak_mb": torch.cuda.max_memory_reserved() // 2**20, "final_loss": log[-1]["loss"] if log else None,
            "planned_full_steps": steps(len(kept), cfg["batch"], cfg["grad_accum"], cfg["epochs"])}
    (out / "summary.json").write_text(json.dumps(summ, indent=1), encoding="utf-8")
    print(json.dumps(summ, indent=1))
    if summ["final_loss"] is not None and summ["final_loss"] < 0.2 and not a.smoke:
        print("NOTE: final training loss below 0.2: the Unsloth docs call this a likely sign of overfitting ([S45]); check the comparison closely")


if __name__ == "__main__":
    main()
````

- [ ] **Step 5: Run the tests and commit the scripts**

Run: `python demo/test_train_prep.py | tail -1` — Expected: `5/5 tests passed`.
```bash
git add demo/train_env_check.py demo/train_qlora.py demo/test_train_prep.py
git commit -m "plan4: training-venv check and the QLoRA script (measure, smoke, full; drops long examples, answers-only loss)" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
```

- [ ] **Step 6: MANUAL, needs the owner's OK for installs and downloads: the training venv (outside the repo)**

Ask the owner first: this installs Unsloth, trl and a CUDA build of torch into a NEW venv (several GB of downloads) and, on the first `train_qlora.py` call, downloads `unsloth/Qwen3-8B-unsloth-bnb-4bit` (about 6 GB, estimate). The system Python is not touched (it has transformers 4.50.2, too old for Qwen3; changing it could break the demo).
Run (Git Bash):
```bash
py -3.12 -m venv /c/Users/Bedon/venvs/coach-train
/c/Users/Bedon/venvs/coach-train/Scripts/python -m pip install --upgrade pip
/c/Users/Bedon/venvs/coach-train/Scripts/python -m pip install unsloth
```
Not verified: whether `pip install unsloth` pulls a CUDA torch on Windows by itself. If `train_env_check.py` (next step) says "CUDA NOT available", follow the Windows section of the Unsloth install docs ([S45]: native Windows is supported) to install the CUDA torch build first, then `unsloth` again. Python 3.12 is chosen because 3.13 support of the training stack was not checked (`train_env_check.py` fails on 3.13 on purpose).
Run: `VENV=/c/Users/Bedon/venvs/coach-train/Scripts/python; ollama stop qwen3:8b; $VENV demo/train_env_check.py`
Expected: every line `OK`, `environment ready`, free GPU memory at least 6,000 MB (close browsers, games and other GPU apps; on 2026-11-07 about 2.5 GB of the 8 GB was in use with apps open, spec 4.3).

- [ ] **Step 7: MANUAL (GPU, minutes): real token lengths before any training**

Run: `$VENV demo/train_qlora.py --out dataset/train/v1/measure --measure`
Expected: a line `token lengths (real tokenizer): {...} | kept N, dropped (> 2560) D`. Expected shape (estimates from P4-5, not measurements): report median about 1,600–1,700 and max under 2,560; fight max about 1,000. If D is above 2% of the examples, stop and report (options: shorten the longest briefs, or a smoke run at `--max-seq 2816` to see whether memory allows it). If the run raises "assistant turn does not start with the empty think block", stop: the tokenizer's chat template differs from Qwen3's, and the training text would not match what Ollama sends; report it.

- [ ] **Step 8: MANUAL (GPU, about 10–30 min): smoke training on the 50 longest examples**

Run: `$VENV demo/train_qlora.py --out dataset/train/v1/smoke --smoke`
Expected: 20 steps finish; `summary.json` shows `vram_peak_mb` (must stay below the card's 8,192 MB; above about 7,600 MB leaves no margin: then lower `--max-seq` to the measured maximum or use `--rank 8`), `seconds_per_step`, and `planned_full_steps` (500 for 2,000 examples). An out-of-memory error here means the long run would fail too: report, do not start Step 9.
**Training-time estimate (formula, filled in from the smoke run, `V-CALC`):** full time ≈ `planned_full_steps × seconds_per_step(smoke)`. The smoke run uses the longest examples, so this is an upper bound; the real mix (half of the examples are fight notes of about 800 tokens) should be faster. Example only: at 40 s per step, 500 steps ≈ 5.6 h; at 20 s, ≈ 2.8 h. No real figure exists until the smoke run.

- [ ] **Step 9: MANUAL, OVERNIGHT, needs the owner's explicit go: the long run**

Preconditions: the owner said go; all other GPU apps closed; `ollama stop qwen3:8b` (or Ollama quit); `train_env_check.py` says ready; the PC set not to sleep.
Run: `$VENV demo/train_qlora.py --out dataset/train/v1/run1 > dataset/train/v1/run1.log 2>&1`
Expected: `dataset/train/v1/run1/adapter/`, `train_log.jsonl` (loss every 5 steps), `summary.json`. Report the final loss and the loss curve shape; a final loss below 0.2 prints a note (overfitting risk, [S45]).

**Fallbacks (short, documented, not built):** (a) Qwen3-4B locally: same commands with `--base unsloth/Qwen3-4B-unsloth-bnb-4bit` (a new download, about 3 GB, estimate) and `ollama pull qwen3:4b` for its stock baseline; the keep-or-drop rule then compares it with stock **Qwen3-8B** (the model it would replace), not with stock 4B. (b) Qwen3-8B on a free cloud GPU: copy `train_qlora.py`, `trainkit.py` (and the modules it imports) plus the two training JSONL files (they hold no identifiers) to a Kaggle or Colab notebook with a T4 (Kaggle about 30 GPU hours per week, `V-COM` [S49]; Colab sessions at most 12 h [S48]), run the same script there, download `adapter/`. Uploading training data to a cloud service is an owner decision.

---

### Task 5: Merge, GGUF, Ollama

**Files:**
- Create: `demo/export_gguf.py`, `demo/make_modelfile.py`, `demo/test_make_modelfile.py`
- Generated (private): `dataset/train/v1/gguf/`, `stock.Modelfile`, `tuned.Modelfile`

- [ ] **Step 1: Check the stock model's quantisation (Ollama running)**

Run: `ollama show qwen3:8b`
Expected: a `quantization` line (the plan assumes `Q4_K_M`, P4-9). If it says something else, use that quantisation for the tuned GGUF too.

- [ ] **Step 2: Write the failing test**

**File: demo/test_make_modelfile.py**
````python
"""Tests for make_modelfile.py: the tuned Modelfile is the stock one with only the FROM line changed. No Ollama."""
import pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import make_modelfile, testkit


STOCK = """# Modelfile generated by "ollama show"
# To build a new Modelfile based on this, replace FROM with:
# FROM qwen3:8b

FROM C:\\Users\\x\\.ollama\\models\\blobs\\sha256-abc
TEMPLATE \"\"\"{{ .Prompt }}\"\"\"
PARAMETER stop <|im_end|>
PARAMETER temperature 0.6
LICENSE \"\"\"Apache\"\"\"
"""


def test_modelfile_changes_only_the_from_line():
    out = make_modelfile.tuned_modelfile(STOCK, "coach.gguf")
    lines = out.splitlines()
    assert lines[0].startswith("FROM ") and lines[0].endswith("coach.gguf") and "sha256-abc" not in out and not out.startswith("#")
    assert lines[1:] == STOCK.splitlines()[5:]
    for bad in (STOCK.replace("TEMPLATE", "XTEMPLATE"), STOCK + "FROM other\n"):
        try:
            make_modelfile.tuned_modelfile(bad, "coach.gguf")
        except ValueError:
            continue
        raise AssertionError("accepted a bad stock Modelfile")


testkit.run(globals())
````
Run: `python demo/test_make_modelfile.py` — Expected: `ModuleNotFoundError: No module named 'make_modelfile'`.

- [ ] **Step 3: Write the two scripts**

**File: demo/make_modelfile.py**
````python
"""Write the Ollama Modelfile for the tuned GGUF from the STOCK qwen3:8b Modelfile, so the tuned model gets exactly the same chat template
(including the think:false handling the demo uses), stop tokens and default parameters. Only the FROM line changes.
Usage (Git Bash; PowerShell's > would write UTF-16):
  ollama show qwen3:8b --modelfile > dataset/train/v1/stock.Modelfile
  python demo/make_modelfile.py dataset/train/v1/stock.Modelfile dataset/train/v1/gguf/<file>.gguf dataset/train/v1/tuned.Modelfile
"""
import pathlib, sys


def tuned_modelfile(stock_text, gguf_path):
    """Replace the single FROM line; drop the comment header `ollama show` writes; keep TEMPLATE, PARAMETER, SYSTEM and LICENSE as they are."""
    lines = stock_text.splitlines()
    froms = [i for i, l in enumerate(lines) if l.startswith("FROM ")]
    if len(froms) != 1:
        raise ValueError(f"expected exactly one FROM line in the stock Modelfile, found {len(froms)}")
    if not any(l.startswith("TEMPLATE") for l in lines):
        raise ValueError("stock Modelfile has no TEMPLATE: refusing (the tuned model would get a different chat format)")
    lines[froms[0]] = f"FROM {pathlib.Path(gguf_path).resolve()}"
    head = 0
    while head < froms[0] and (lines[head].startswith("#") or not lines[head].strip()):
        head += 1
    return "\n".join(lines[head:]) + "\n"


if __name__ == "__main__":
    stock, gguf, out = sys.argv[1:4]
    pathlib.Path(out).write_text(tuned_modelfile(pathlib.Path(stock).read_text(encoding="utf-8-sig"), gguf), encoding="utf-8")
    print(f"wrote {out}")
````

**File: demo/export_gguf.py**
````python
"""Merge the LoRA adapter into Qwen3-8B and export it for Ollama (training venv only; needs the GPU and Unsloth, so it has no unit test).
Route A (default): Unsloth writes a Q4_K_M GGUF directly (it builds llama.cpp itself; on Windows this needs CMake and a C++ compiler and may fail).
Route B (--merged-only): write the merged 16-bit model (about 16 GB) and convert it with a llama.cpp release (see the plan, Task 5).
Usage: <venv python> demo/export_gguf.py --adapter dataset/train/v1/run1/adapter --out dataset/train/v1/gguf [--merged-only]
"""
import argparse


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--adapter", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-seq", type=int, default=2560)
    ap.add_argument("--merged-only", action="store_true")
    a = ap.parse_args()
    from unsloth import FastLanguageModel
    model, tokenizer = FastLanguageModel.from_pretrained(model_name=a.adapter, max_seq_length=a.max_seq, load_in_4bit=True, dtype=None)
    if a.merged_only:
        model.save_pretrained_merged(a.out, tokenizer, save_method="merged_16bit")
    else:
        model.save_pretrained_gguf(a.out, tokenizer, quantization_method="q4_k_m")   # same quantisation as stock qwen3:8b in Ollama
    print(f"written to {a.out}")


if __name__ == "__main__":
    main()
````

Run: `python demo/test_make_modelfile.py | tail -1` — Expected: `1/1 tests passed`. Run: `python -m py_compile demo/export_gguf.py` — Expected: no output.

- [ ] **Step 4: Commit the scripts**

```bash
git add demo/make_modelfile.py demo/test_make_modelfile.py demo/export_gguf.py
git commit -m "plan4: GGUF export and a tuned Modelfile copied from stock qwen3:8b (only FROM changes)" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
```

- [ ] **Step 5: MANUAL (GPU, training venv): export**

Route A: `ollama stop qwen3:8b; $VENV demo/export_gguf.py --adapter dataset/train/v1/run1/adapter --out dataset/train/v1/gguf`
Expected: a `*.gguf` file of roughly 5 GB in `dataset/train/v1/gguf/` (name chosen by Unsloth; `ls dataset/train/v1/gguf`).
If route A fails while building llama.cpp, route B (needs the owner's OK: it downloads a llama.cpp release and the `gguf` Python package into the training venv):
```bash
$VENV demo/export_gguf.py --adapter dataset/train/v1/run1/adapter --out dataset/train/v1/merged --merged-only
# llama.cpp: download a Windows release zip (CUDA or CPU build) and the matching source tag; then, in the training venv:
$VENV -m pip install gguf
$VENV <llama.cpp source>/convert_hf_to_gguf.py dataset/train/v1/merged --outtype f16 --outfile dataset/train/v1/gguf/coach-f16.gguf
<llama.cpp release>/llama-quantize dataset/train/v1/gguf/coach-f16.gguf dataset/train/v1/gguf/coach-qwen3-8b-v1.Q4_K_M.gguf Q4_K_M
rm dataset/train/v1/gguf/coach-f16.gguf dataset/train/v1/merged -r   # 16 GB each; only after the Q4_K_M file exists
```

- [ ] **Step 6: MANUAL (Ollama): create the model with the stock template**

Run (Git Bash):
```bash
ollama show qwen3:8b --modelfile > dataset/train/v1/stock.Modelfile
python demo/make_modelfile.py dataset/train/v1/stock.Modelfile dataset/train/v1/gguf/<the .gguf file> dataset/train/v1/tuned.Modelfile
ollama create coach-qwen3-8b-v1 -f dataset/train/v1/tuned.Modelfile
ollama list
```
Expected: `wrote dataset/train/v1/tuned.Modelfile`; `ollama create` ends with `success`; `ollama list` shows `coach-qwen3-8b-v1` at roughly the size of `qwen3:8b`.

- [ ] **Step 7: MANUAL (model): the tuned model answers and passes the gate (training briefs, not test)**

Run: `python demo/eval_frozen.py --task fight --model coach-qwen3-8b-v1 --tag p4_smoke_tuned --split train --limit 5 && python demo/eval_frozen.py --task report --model coach-qwen3-8b-v1 --tag p4_smoke_tuned --split train --limit 3` (needs Task 6's `eval_frozen.py`; run this step after Task 6 Step 4 if done in order).
Expected: records written; most first attempts `first_ok` (these briefs were trained on, so this only shows that the model loads, answers in the schema and is not broken; it is not a result). Then `rm research/llm_eval/p4_smoke_tuned_*.jsonl` (smoke records are not committed).

---

### Task 6: Few-shot baseline, the 300-brief comparison, the verdict, the spot-check sheet

**Files:**
- Create: `demo/fewshot.py`, `demo/eval_frozen.py`, `demo/spotcheck.py`, `demo/test_eval_frozen.py`
- Generated (committed): `research/train/fewshot_v1.json`, `research/llm_eval/p4_{stock,fewshot,tuned}_{report,fight}.jsonl`, `research/train/comparison_v1.json`, `research/train/spotcheck_*`

- [ ] **Step 1: Write the failing test**

**File: demo/test_eval_frozen.py**
````python
"""Tests for eval_frozen.py, fewshot.py and spotcheck.render_sheet with fake chat functions. No Ollama, no dataset."""
import json, pathlib, sys, tempfile, urllib.error
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import compare_runs, eval_frozen, fewshot, make_train_data as mtd, spotcheck, trainkit, testkit
import fixture_plan4 as fx4

quiet = lambda *a: None


def echo_chat(task):
    """Answers every brief faithfully; the brief is recovered from the user text."""
    briefs = {trainkit.TASKS[task]["text"](it["brief"]): it["brief"] for it in ITEMS[task]}

    def chat(model, system, user, schema, temperature=0.2, seed=7):
        ans = mtd.fake_answer(task, briefs[user.split("\n\nYOUR PREVIOUS")[0]])
        return ans, json.dumps(ans, indent=2), {"seconds": 2.0, "prompt_tokens": 600, "output_tokens": 150, "tokens_per_s": 50.0}
    return chat


ITEMS = {t: [fx4.item(t, i) for i in range(3)] for t in ("report", "fight")}


def run(task, d, chat=None, system=None):
    return eval_frozen.run(task, ITEMS[task], "fake", system, "p4_test", 11, 2, chat=chat or echo_chat(task),
                           vocab_for=lambda p: fx4.vocab_for_task(task), out_dir=d, log=quiet)


def test_records_use_opaque_keys_and_compare_runs_can_read_them():
    with tempfile.TemporaryDirectory() as d:
        jf = run("fight", d)
        recs = trainkit.read_jsonl(jf)
        assert [r["match"] for r in recs] == ["kf000", "kf001", "kf002"] and all(r["fight_id"] == "F01" for r in recs)
        r = recs[0]
        assert r["first_ok"] and r["scored"] >= 1 and r["first_refs"] and r["agrees_top3"] in (True, False) and r["first_words"] > 0
        assert "TEST_0" not in jf.read_text(encoding="utf-8")
        assert len(compare_runs.load(jf)) == 3


def test_report_records_and_resume():
    with tempfile.TemporaryDirectory() as d:
        run("report", d)
        jf = run("report", d)
        recs = trainkit.read_jsonl(jf)
        assert len(recs) == 3 and recs[0]["fight_id"] is None and "scored" not in recs[0] and recs[0]["first_output"]["opening"]


def test_transient_errors_write_nothing_other_errors_write_an_error_record():
    def down(*a, **k):
        raise urllib.error.URLError("refused")

    def broken(*a, **k):
        raise KeyError("boom")
    with tempfile.TemporaryDirectory() as d:
        try:
            run("fight", d, chat=down)
        except SystemExit:
            pass
        assert not (pathlib.Path(d) / "p4_test_fight.jsonl").exists()
        recs = trainkit.read_jsonl(run("fight", d, chat=broken))
        assert len(recs) == 3 and all("error" in r for r in recs)


def train_examples():
    out = []
    for task in ("report", "fight"):
        for i, it in enumerate(ITEMS[task]):
            ans = json.dumps(mtd.fake_answer(task, it["brief"]))
            user = trainkit.TASKS[task]["text"](it["brief"]) + (" padding" * i)
            out.append({"key": it["key"], "task": task, "attempt": 1, "messages": [{"role": "system", "content": ""}, {"role": "user", "content": user}, {"role": "assistant", "content": ans}]})
    lost, won = out[3], json.loads(json.dumps(out[4]))
    won["key"], won["messages"][1]["content"] = "kf999", won["messages"][1]["content"].replace("the enemy got more kills", "your side got more kills")
    noh = json.loads(json.dumps(out[0]))
    noh["key"], noh["messages"][1]["content"] = "kr999", noh["messages"][1]["content"].split("LESSONS FROM GAMES")[0]
    return out + [won, noh, {**out[1], "key": "kr500", "attempt": 2}]


def test_fewshot_rule_picks_one_per_group_closest_to_the_median_from_first_attempts_only():
    exs = train_examples()
    rep = fewshot.choose(exs, "report")
    assert [c["group"] for c in rep] == ["with H", "without H"] and rep[0]["key"] == "kr001" and rep[1]["key"] == "kr999"
    fig = fewshot.choose(exs, "fight")
    assert [c["group"] for c in fig] == ["lost", "won"] and fig[1]["key"] == "kf999"
    assert "kr500" not in [c["key"] for c in rep]


def test_fewshot_prompt_starts_with_the_task_prompt_and_holds_both_examples():
    exs = train_examples()
    p = fewshot.system_prompt("fight", fewshot.choose(exs, "fight"))
    assert p.startswith(trainkit.TASKS["fight"]["system"]) and "EXAMPLE 1 BRIEF:" in p and "EXAMPLE 2 ANSWER:" in p


def test_spot_check_sheet_is_blinded_and_the_key_names_the_writer():
    fights = [(f"PILOT_F{i:02d}", it["brief"]) for i, it in enumerate(ITEMS["fight"])]
    notes = {fid: mtd.fake_answer("fight", b) for fid, b in fights}
    md, key = spotcheck.render_sheet(fights, notes, {fights[0][0]: None}, "p4_stock", "p4_tuned")
    assert md.count("[ ] reasonable  [ ] debatable  [ ] wrong") == 3 and md.count("(no note passed the gate)") == 3
    assert set(key) == {f for f, _ in fights} and all(set(v.values()) == {"p4_stock", "p4_tuned"} for v in key.values())
    assert "p4_stock" not in md and "p4_tuned" not in md
    assert md == spotcheck.render_sheet(fights, notes, {fights[0][0]: None}, "p4_stock", "p4_tuned")[0]


testkit.run(globals())
````

- [ ] **Step 2: Run it to verify it fails**

Run: `python demo/test_eval_frozen.py`
Expected: `ModuleNotFoundError: No module named 'eval_frozen'` (or `fewshot`).

- [ ] **Step 3: Write the three modules**

**File: demo/fewshot.py**
````python
"""The few-shot baseline for the 300-brief comparison: the stock model with two fixed worked examples in its system prompt.

Examples come ONLY from the training examples (first-attempt gate passes, never a test item) and are chosen by a fixed rule, before the
comparison is run:
  report: one example whose brief has section H and one without; in each group the example whose brief length is closest to the group's
          median brief length (ties: smaller key).
  fight:  one example from a fight the player's side lost and one it won, by the same closest-to-median rule.
Written once to research/train/fewshot_v1.json (brief and answer text only, opaque keys, no identifiers) and read by eval_frozen.py.
Usage: python demo/fewshot.py   (after make_train_data.py)
"""
import json, statistics, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import trainkit

PATH = trainkit.PUBLIC / f"fewshot_{trainkit.VERSION}.json"
GROUPS = {   # (label, test on the brief text the user message holds)
    "report": [("with H", lambda u: "LESSONS FROM GAMES" in u), ("without H", lambda u: "LESSONS FROM GAMES" not in u)],
    "fight": [("lost", lambda u: "the enemy got more kills" in u), ("won", lambda u: "your side got more kills" in u)],
}


def choose(examples, task):
    """[{key, group, user, answer}] chosen from first-attempt examples of one task by the rule above. Pure."""
    first = sorted((e for e in examples if e["task"] == task and e["attempt"] == 1), key=lambda e: e["key"])
    out = []
    for label, test in GROUPS[task]:
        group = [e for e in first if test(e["messages"][1]["content"])]
        if not group:
            raise ValueError(f"no {task} training example in group {label!r}")
        med = statistics.median(len(e["messages"][1]["content"]) for e in group)
        best = min(group, key=lambda e: (abs(len(e["messages"][1]["content"]) - med), e["key"]))
        out.append({"key": best["key"], "group": label, "user": best["messages"][1]["content"], "answer": best["messages"][2]["content"]})
    return out


def system_prompt(task, chosen):
    """The task's own system prompt followed by the worked examples."""
    parts = [trainkit.TASKS[task]["system"], "",
             "WORKED EXAMPLES. Each shows a brief and an answer that passed every check. They are about OTHER games: never copy their "
             "numbers, names or findings; answer the new brief in the same way."]
    for n, ex in enumerate(chosen, start=1):
        parts += ["", f"EXAMPLE {n} BRIEF:", ex["user"], "", f"EXAMPLE {n} ANSWER:", ex["answer"]]
    return "\n".join(parts)


def load(path=PATH):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def main():
    exs = {t: trainkit.read_jsonl(trainkit.PRIVATE / f"train_{t}.jsonl") for t in trainkit.TASKS}
    test_keys = {k for t in trainkit.TASKS for k, _, _ in json.loads(trainkit.MANIFEST.read_text(encoding="utf-8"))["test"][t]}
    doc = {t: choose(exs[t], t) for t in trainkit.TASKS}
    if any(c["key"] in test_keys for t in doc for c in doc[t]):
        raise SystemExit("a few-shot example is a test item: refused")
    if trainkit.identifier_problems(doc):
        raise SystemExit("few-shot file refused by the identifier guard")
    PATH.parent.mkdir(parents=True, exist_ok=True)
    PATH.write_text(json.dumps(doc, indent=1, ensure_ascii=False), encoding="utf-8")
    for t in doc:
        print(t, [(c["group"], c["key"], len(c["user"])) for c in doc[t]], f"system prompt {len(system_prompt(t, doc[t]))} chars")


if __name__ == "__main__":
    main()
````

**File: demo/eval_frozen.py**
````python
"""Run one model variant over the FROZEN briefs (Plan 4): the 300 test reports and 300 test fight notes, identical for every variant.

Variants: plain (the task's own system prompt; used for stock qwen3:8b and for the tuned model) and fewshot (system prompt plus the two
fixed training examples of research/train/fewshot_v1.json). Records go to research/llm_eval/<tag>_<task>.jsonl in the format
demo/compare_runs.py reads; "match" holds the OPAQUE key (never the match id) and "fight_id" the fight number. Every record keeps the
first attempt's parsed answer, so judgement measures use the first attempt like every other first-attempt figure.
A transient error (server down, timeout) writes no record, so a rerun retries that brief. Same --seed for every variant: attempt k of
item i always uses seed + i + k.
Usage: python demo/eval_frozen.py --task report --model qwen3:8b --variant plain --tag p4_stock [--split test] [--limit N]
"""
import argparse, functools, json, pathlib, socket, sys, urllib.error
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "vision"))
import fewshot, fightnote, llm, trainkit

OUT = trainkit.ROOT / "research" / "llm_eval"
TRANSIENT = (urllib.error.URLError, TimeoutError, ConnectionError, socket.timeout)


def parsed(raw):
    try:
        return json.loads(raw)
    except (TypeError, ValueError):
        return None


def record(task, item, res, raws):
    first = res["attempts"][0]
    out = parsed(raws[0]) if raws else None
    rec = {"match": item["key"], "fight_id": item["fight_no"], "first_ok": first["gate"]["ok"], "final_ok": not res["fallback"],
           "attempts": len(res["attempts"]), "first_stats": first["gate"]["stats"],
           "first_violations": [{k: v.get(k) for k in ("type", "where", "detail")} for v in first["gate"]["violations"]],
           "seconds_first": first["stats"].get("seconds"), "seconds_total": round(sum(a["stats"].get("seconds") or 0 for a in res["attempts"]), 2),
           "prompt_tokens": first["stats"].get("prompt_tokens"), "output_tokens": first["stats"].get("output_tokens"),
           "first_words": len(" ".join(_texts(out)).split()) if out else None,
           "brief": trainkit.TASKS[task]["text"](item["brief"]), "first_output": out, "final_output": res["report"]}
    if task == "fight":
        rec["scored"] = sum(1 for i in item["brief"]["items"] if i["kind"] != "ctx")
        rec["agrees_top3"] = fightnote.agrees(out, item["brief"], 3) if out else None
        rec["first_refs"] = [f.get("ref") for f in out.get("factors", []) if isinstance(f, dict)] if isinstance(out, dict) else []
    return rec


def _texts(obj):
    if isinstance(obj, str):
        return [obj]
    if isinstance(obj, dict):
        return [t for k, v in obj.items() if k not in ("ref",) for t in _texts(v)]
    if isinstance(obj, list):
        return [t for v in obj for t in _texts(v)]
    return []


def run(task, items, model, system, tag, seed, retries, chat=llm.chat, vocab_for=trainkit.vocab_for, out_dir=OUT, log=print):
    jf = pathlib.Path(out_dir) / f"{tag}_{task}.jsonl"
    done = {(r["match"], r.get("fight_id")) for r in trainkit.read_jsonl(jf)}
    transient = 0
    for i, item in enumerate(items):
        if (item["key"], item["fight_no"]) in done:
            continue
        try:
            res, raws = trainkit.run_task(task, item["brief"], vocab_for(item["patch"]), model, chat, system=system, retries=retries, seed=seed + i)
            rec = record(task, item, res, raws)
        except TRANSIENT as e:
            transient += 1
            log(f"transient error ({type(e).__name__}) on item {i}; not recorded")
            if transient >= 3:
                raise SystemExit("three transient errors in a row: is Ollama running? Rerun to resume.")
            continue
        except Exception as e:
            rec = {"match": item["key"], "fight_id": item["fight_no"], "error": f"{type(e).__name__}: {str(e)[:100]}"}
        transient = 0
        trainkit.append_jsonl(jf, rec)
        log(f"[{tag} {task} {i + 1}/{len(items)}] {rec.get('error') or ('first_ok' if rec['first_ok'] else 'first_FAIL')}")
    return jf


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", choices=list(trainkit.TASKS), required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--variant", choices=["plain", "fewshot"], default="plain")
    ap.add_argument("--tag", required=True, help="p4_stock, p4_fewshot or p4_tuned for the comparison")
    ap.add_argument("--split", choices=["test", "train"], default="test")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--retries", type=int, default=2)
    ap.add_argument("--num-ctx", type=int, default=None, help="context window; default 6144 (llm.chat), 8192 for --variant fewshot")
    a = ap.parse_args()
    items = trainkit.load_frozen(a.split, a.task)[: a.limit]
    system = fewshot.system_prompt(a.task, fewshot.load()[a.task]) if a.variant == "fewshot" else None
    num_ctx = a.num_ctx or (8192 if a.variant == "fewshot" else None)   # two worked reports push the prompt near 6,144 tokens
    chat = functools.partial(llm.chat, num_ctx=num_ctx) if num_ctx else llm.chat
    OUT.mkdir(parents=True, exist_ok=True)
    jf = run(a.task, items, a.model, system, a.tag, a.seed, a.retries, chat=chat)
    rows = [r for r in trainkit.read_jsonl(jf) if "error" not in r]
    if rows:
        n = len(rows)
        print(f"\n{a.tag} {a.task}: {n} records; first attempt passes {sum(r['first_ok'] for r in rows)}/{n}; "
              f"after retries {sum(r['final_ok'] for r in rows)}/{n}; {sum(r['seconds_first'] or 0 for r in rows) / n:.1f} s per first attempt; "
              f"largest prompt {max(r['prompt_tokens'] or 0 for r in rows)} tokens (context {num_ctx or 6144})")


if __name__ == "__main__":
    main()
````

**File: demo/spotcheck.py**
````python
"""Owner spot check (spec 4.5): fight notes of stock and tuned qwen3:8b for the 11 labelled pilot fights, on one markdown sheet where the
owner marks each chosen factor as reasonable / debatable / wrong. The two notes of a fight are shown as "Note 1" and "Note 2" in an order
drawn per fight from a fixed seed, so the owner does not know which model wrote which; the key is written to a separate file.

Inputs (read-only): research/vision_eval/sets/pilot.json (the 11 fight ids), research/vision_eval/fights/EUN1_4019803525.json (fight
windows and the player's champion and team; committed, no identifiers), demo/live_cache/EUN1_4019803525.match/.timeline.json.gz (private).
Usage: python demo/spotcheck.py notes --model qwen3:8b --tag p4_stock      (model needed)
       python demo/spotcheck.py notes --model coach-qwen3-8b-v1 --tag p4_tuned
       python demo/spotcheck.py sheet --a p4_stock --b p4_tuned               (no model)
"""
import argparse, gzip, json, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "vision"))
import fightfacts, fightrules, llm, trainkit

EVAL = trainkit.ROOT / "research" / "vision_eval"
CACHE = trainkit.ROOT / "demo" / "live_cache"
SEED = "plan4-spotcheck-v1"


def pilot_briefs(eval_dir=EVAL, cache=CACHE, vocab_for=trainkit.vocab_for):
    """[(fight_id, brief, patch)] for the pilot set, in set order. The player is found by champion and team from the fight file."""
    ids = json.loads((pathlib.Path(eval_dir) / "sets" / "pilot.json").read_text(encoding="utf-8"))["fights"]
    mid = ids[0].rsplit("_F", 1)[0]
    plan = json.loads((pathlib.Path(eval_dir) / "fights" / f"{mid}.json").read_text(encoding="utf-8"))
    match = json.loads(gzip.open(pathlib.Path(cache) / f"{mid}.match.json.gz").read())
    tl = json.loads(gzip.open(pathlib.Path(cache) / f"{mid}.timeline.json.gz").read())
    me = plan["roster"]
    pid = next(p["participantId"] for p in match["info"]["participants"] if p["championName"] == me["player"] and str(p["teamId"]) == me["player_team"])
    vocab = vocab_for(plan["patch"])
    windows = {w["fight_id"]: w for w in plan["fights"]}
    out = []
    for fid in ids:
        brief = fightrules.make_fight_brief(fightfacts.fight_facts(match, tl, pid, windows[fid]), vocab)
        if brief:
            out.append((fid, brief, plan["patch"]))
    return out


def notes_path(tag):
    return trainkit.PUBLIC / f"spotcheck_{tag}.jsonl"


def render_sheet(fights, notes_a, notes_b, tag_a, tag_b, seed=SEED):
    """(markdown, key). fights: [(fight_id, brief)]; notes_x: {fight_id: note or None}. Pure."""
    lines = ["# Spot check of fight notes (Plan 4)", "",
             "For every factor a note chose, tick ONE box: **reasonable** (a fair main factor for this fight), **debatable** (defensible, "
             "but not what you would pick first), **wrong** (does not fit this fight). The two notes are in random order per fight.", ""]
    key = {}
    for fid, brief in fights:
        first_a = random.Random(f"{seed}|{fid}").random() < 0.5
        order = [(tag_a, notes_a.get(fid)), (tag_b, notes_b.get(fid))] if first_a else [(tag_b, notes_b.get(fid)), (tag_a, notes_a.get(fid))]
        key[fid] = {"Note 1": order[0][0], "Note 2": order[1][0]}
        by_id = {i["id"]: i for i in brief["items"]}
        lines += [f"## {fid}", "", "```", fightrules.fight_brief_text(brief), "```", ""]
        for n, (_, note) in enumerate(order, start=1):
            lines.append(f"**Note {n}**")
            if not isinstance(note, dict) or not note.get("factors"):
                lines += ["", "(no note passed the gate)", ""]
                continue
            lines.append("")
            for f in note["factors"]:
                label = by_id.get(f.get("ref"), {}).get("text", "?")
                lines.append(f"- {f.get('ref')} ({label[:80]}): {f.get('text')}")
                lines.append("  - [ ] reasonable  [ ] debatable  [ ] wrong")
            lines += [f"- link: {note.get('link')}", f"- unknown: {note.get('unknown')}", ""]
    return "\n".join(lines) + "\n", key


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("notes")
    n.add_argument("--model", required=True)
    n.add_argument("--tag", required=True)
    n.add_argument("--seed", type=int, default=11)
    s = sub.add_parser("sheet")
    s.add_argument("--a", required=True)
    s.add_argument("--b", required=True)
    a = ap.parse_args()
    fights = pilot_briefs()
    if a.cmd == "notes":
        path = notes_path(a.tag)
        path.unlink(missing_ok=True)
        for i, (fid, brief, patch) in enumerate(fights):
            res, raws = trainkit.run_task("fight", brief, trainkit.vocab_for(patch), a.model, llm.chat, seed=a.seed + i)
            trainkit.append_jsonl(path, {"fight_id": fid, "first_ok": res["attempts"][0]["gate"]["ok"], "final_ok": not res["fallback"], "note": res["report"]})
            print(fid, "first_ok" if res["attempts"][0]["gate"]["ok"] else "first_FAIL", "final_ok" if not res["fallback"] else "no gate pass")
        return
    load = lambda tag: {r["fight_id"]: r["note"] for r in trainkit.read_jsonl(notes_path(tag))}
    md, key = render_sheet([(f, b) for f, b, _ in fights], load(a.a), load(a.b), a.a, a.b)
    (trainkit.PUBLIC / "spotcheck_sheet_v1.md").write_text(md, encoding="utf-8")
    (trainkit.PUBLIC / "spotcheck_key_v1.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    print(f"sheet: {len(fights)} fights -> {trainkit.PUBLIC / 'spotcheck_sheet_v1.md'} (key in spotcheck_key_v1.json: do not open before marking)")


if __name__ == "__main__":
    main()
````

- [ ] **Step 4: Run the tests, check the pilot briefs build (no model), commit**

Run: `python demo/test_eval_frozen.py | tail -1` — Expected: `6/6 tests passed`.
Run: `python -c "import sys; sys.path[:0]=['demo','vision']; import spotcheck, collections; f=spotcheck.pilot_briefs(); print(len(f), [x[0][-3:] for x in f], collections.Counter(b['outcome'] for _, b, _ in f), f[0][2])"`
Expected (prototype): `11 ['F01', 'F02', 'F04', 'F06', 'F07', 'F08', 'F09', 'F11', 'F12', 'F13', 'F15'] Counter({'lost': 8, 'won': 3}) 16.21`.
```bash
git add demo/fewshot.py demo/eval_frozen.py demo/spotcheck.py demo/test_eval_frozen.py
git commit -m "plan4: few-shot baseline, frozen-brief evaluation (opaque keys), blinded spot-check sheet" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
```

- [ ] **Step 5: Choose the few-shot examples (after Task 3, before any comparison run; no model)**

Run: `python demo/fewshot.py`
Expected: one line per task listing the two chosen groups (`with H`, `without H`; `lost`, `won`) with opaque keys and brief lengths, and the system-prompt length (prototype with fake answers: report 10,645 characters, fight 4,024). Commit:
```bash
git add research/train/fewshot_v1.json
git commit -m "plan4: fixed few-shot examples (training set only, chosen by the stated rule before the comparison)" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
```

- [ ] **Step 6: MANUAL (model): stock and few-shot runs (can run before training, while the GPU is free)**

```bash
python demo/eval_frozen.py --task fight  --model qwen3:8b --variant plain   --tag p4_stock
python demo/eval_frozen.py --task report --model qwen3:8b --variant plain   --tag p4_stock
python demo/eval_frozen.py --task fight  --model qwen3:8b --variant fewshot --tag p4_fewshot
python demo/eval_frozen.py --task report --model qwen3:8b --variant fewshot --tag p4_fewshot
python demo/spotcheck.py notes --model qwen3:8b --tag p4_stock
```
Expected time (`V-CALC` from day-1 seconds, rough): stock fight 300 × 2.9 s ≈ 15 min, stock report 300 × 13.1 s ≈ 66 min (plus retries); few-shot runs longer prompts, not estimated. Each run prints first-attempt passes, passes after retries, seconds and the largest prompt; the few-shot run's largest prompt must stay below 8,192 (else Ollama cut the prompt: report it). Resumes after an interruption.

- [ ] **Step 7: MANUAL (model, after Task 5): tuned runs**

```bash
python demo/eval_frozen.py --task fight  --model coach-qwen3-8b-v1 --variant plain --tag p4_tuned
python demo/eval_frozen.py --task report --model coach-qwen3-8b-v1 --variant plain --tag p4_tuned
python demo/spotcheck.py notes --model coach-qwen3-8b-v1 --tag p4_tuned
```

- [ ] **Step 8: The verdict (no model)**

Run: `python demo/keep_or_drop.py --write`
Expected shape (prototype with FAKE models, plumbing only, numbers meaningless): six lines `... 300 usable records, 0 error records, 0 unreadable lines`; per task `shared 300; first-attempt pass ...; numbers verified ...; slowdown ...x`; `pooled: shared 600; ...`; `VERDICT: KEEP the tuned model` or `VERDICT: DROP the tuned model, keep stock qwen3:8b` with the reasons; the secondary measures for `p4_stock`, `p4_tuned`, `p4_fewshot`; the pairwise agreement. Any error record or a `brief_mismatch` reason means the comparison is not clean: report it, do not paper over it.

- [ ] **Step 9: The spot-check sheet (no model), then the owner marks it**

Run: `python demo/spotcheck.py sheet --a p4_stock --b p4_tuned`
Expected: `sheet: 11 fights -> research/train/spotcheck_sheet_v1.md (key in spotcheck_key_v1.json: do not open before marking)`. Give the owner the sheet only. After marking, count reasonable / debatable / wrong per model with the key and state the sample size (11 fights, 1 game).

- [ ] **Step 10: Commit the records and results**

```bash
git add research/llm_eval/p4_stock_report.jsonl research/llm_eval/p4_stock_fight.jsonl research/llm_eval/p4_fewshot_report.jsonl research/llm_eval/p4_fewshot_fight.jsonl research/llm_eval/p4_tuned_report.jsonl research/llm_eval/p4_tuned_fight.jsonl research/train/comparison_v1.json research/train/spotcheck_p4_stock.jsonl research/train/spotcheck_p4_tuned.jsonl research/train/spotcheck_sheet_v1.md research/train/spotcheck_key_v1.json
git commit -m "plan4: 300-brief comparison records, keep-or-drop verdict, spot-check sheet" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
```

---

### Task 7: Bookkeeping (after the runs; results are copied from the outputs, never predicted)

**Files:**
- Modify: `CLAUDE.md` (S-043 or a new S-044 entry, re-read the file right before writing), the spec section 4 (status line), this plan's Amendments table

- [ ] **Step 1: Re-read `CLAUDE.md` and fill in this block (every `<...>` from a real output; leave `NOT RUN` where a step did not run)**

```
**Plan 4 (freeze, train, compare) — `V-OBS` unless stated:**
- Freeze: brief set 4,846; test 300 reports + 300 fights from a 400-match pool; training list <4,446> matches (<…> report, <…> fight briefs); 0 shared keys; manifest `research/train/freeze_v1.json` (commit <sha>).
- Keep-or-drop rule committed in <sha> BEFORE the first training example (first index row time <…>); interpretation: <pooled | per task>.
- Training data: reports tried <…>, first-attempt passes <…> (<…%>), after retries <…>; fights tried <…>, <…> (<…%>), <…>; examples used for run1 <…> (first attempt only | all passes, owner decision <…>); generation time <…> h. Violation types: <…>.
- Real token lengths (Qwen3 tokenizer): reports median <…>, max <…>; fights median <…>, max <…>; dropped above 2,560: <…>.
- Smoke: VRAM peak <…> MB, <…> s per step. Run1: <…> steps, <…> h, final loss <…>.
- Export route <A | B>; GGUF <…> GB, quantisation <…>; Ollama model `coach-qwen3-8b-v1`.
- Comparison (300 + 300, same briefs and seeds): stock first-attempt reports <…>/300, fights <…>/300; tuned <…>/300, <…>/300; few-shot <…>/300, <…>/300; pooled difference tuned−stock <…> points (95% range <…> to <…>); numbers verified diff <…>; slowdown reports <…>x, fights <…>x. **VERDICT: <KEEP | DROP>** (<reasons>).
- Secondary: agreement with the rules' top 3 on briefs with more than 3 scored findings: stock <…>, tuned <…>, few-shot <…>; same top factor stock vs tuned <…>/<…>.
- Spot check (11 pilot fights, 1 game): stock reasonable/debatable/wrong <…>/<…>/<…>, tuned <…>/<…>/<…>.
- Limits: self-distillation cannot beat stock's judgement (spec 4.2); one training run; one seed; the test briefs come from patches 16.14–16.20.
```
Also: add `research/train/` to the files list (§14), update the header "Last updated" line, mark the Plan 4 item in "CURRENTLY RUNNING / PENDING" as done, update "Next free IDs".

- [ ] **Step 2: Spec status line**

In `docs/superpowers/specs/2026-11-07-finetuned-coach-fight-notes-design.md` section 4, add one line under item 6: "Plan 4 result (<date>): verdict <KEEP | DROP>, see `research/train/comparison_v1.json` and `CLAUDE.md` <session>." (Edit tool, no other change.)

- [ ] **Step 3: Amendments table of this plan**

Record any file that code review changed during execution (commit, file, what and why), as Plan 1 did.

- [ ] **Step 4: Commit**

```bash
git add CLAUDE.md docs/superpowers/specs/2026-11-07-finetuned-coach-fight-notes-design.md docs/superpowers/plans/2026-11-07-freeze-train-compare.md
git commit -m "CLAUDE.md, spec, plan 4: freeze/train/compare results and the keep-or-drop verdict" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
```

---

## Self-review (done by the plan author)

**Brief coverage:** freeze with a committed manifest of opaque keys, disjoint and deterministic, only brief-set ids, private parts named → Task 1 (P4-1, P4-2, P4-10; tests for no shared ids, brief-set-only via the assert in `build_one`, counts, determinism, tamper detection); keep-or-drop rule committed before training data, read by the code, with secondary measures → Task 2 (P4-8; a test changes the file and the verdict follows); training data with the existing prompts and gates, first-attempt filter decided with its cost and target size, chat format, resumable, private index, identifier guard, stats with an estimate stated as an estimate, dry run, real smoke as a manual step → Task 3 (P4-3, P4-4); environment check, QLoRA script, measure and smoke before the long run, time formula, overnight run gated on the owner, fallbacks → Task 4 (P4-5, P4-6); merge, GGUF, quantisation reasoning, Modelfile with the stock template, `ollama create`, an answer-and-gate check → Task 5 (P4-9); three-way comparison on the same frozen briefs with the few-shot rule, all listed measures, agreement only where it is not true by construction, pairwise agreement, the verdict, the blinded spot-check sheet → Task 6 (P4-7, P4-11, P4-12); bookkeeping with placeholders only → Task 7.

**Where the repo did not behave as assumed (found while prototyping):** (1) a full 64-character sha256 looks like a puuid to `rankbands.assert_clean`, so brief hashes are cut to 32 characters; (2) `coach.generate_task` stores the raw answer text only for FAILED attempts, so `trainkit.capturing` wraps the chat function to get the exact text the gate accepted; (3) the day-1 records hold no prompt with section H and no H answers, so token lengths with H are estimates until Task 4 Step 7; (4) the stock model's raw answers are pretty-printed JSON (2-space indent, seen in a stored failure), so the training targets keep that formatting rather than re-serialising; (5) the system Python's transformers (4.50.2) cannot load Qwen3 and Unsloth/trl are missing, hence the separate venv; (6) two worked report examples make the few-shot prompt long enough that the default 6,144-token context was too tight for comfort, hence 8,192 for that variant only.

**Not verified (stated in the steps):** Unsloth installation on this Windows machine; whether `unsloth/Qwen3-8B-unsloth-bnb-4bit`'s chat template renders the empty think block (the training script refuses to run otherwise); VRAM and speed of QLoRA at 2,560 tokens on this card; route A of the GGUF export on Windows; that the stock Ollama model is Q4_K_M; first-attempt rates with briefs that have section H.

**Placeholder scan:** every code step has complete code; the only unknowns are outputs of model and GPU runs, and those steps say what to look for and when to stop.

**Type and name consistency:** frozen items carry `key, match, patch, grp, task, fight_no, brief` (written by `freeze_briefs.build_one`, read by `trainkit.load_frozen`, `make_train_data.generate`, `eval_frozen.run`); training examples carry `key, task, attempt, messages[system, user, assistant]` (written by `make_train_data.example_from`, read by `fewshot.choose` and `train_qlora.load_examples`); comparison records carry `match` (opaque key), `fight_id`, `first_ok`, `final_ok`, `first_stats`, `seconds_first`, `brief` (the fields `compare_runs.compare` reads) plus `first_output`, `first_refs`, `scored`, `agrees_top3`, `first_words`, `output_tokens` (read by `keep_or_drop.secondary` and `pairwise`); the rule's tags `p4_stock` / `p4_tuned` / `p4_fewshot` are the `--tag` values in Task 6.
