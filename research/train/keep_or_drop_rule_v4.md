# Keep-or-drop rule for the v4 tuned fight-note model (version 4)

Committed before the v4 training run. The machine-readable copy is `keep_or_drop_rule_v4.json`; `demo/keep_or_drop.py --rule research/train/keep_or_drop_rule_v4.json` reads every threshold from it.

## What changed since v3 (and why)

- The v3 notes were judged "not up to standard" by the owner (2026-11-12): fights the player took no part in, a read that pointed out obvious facts or invented causes. Design D-020: the coach's read is an opinion with a **verdict** (good fight, should have skipped, even trade, caught out of position, not your fight, and since 2026-11-17 forced fight for a defence that could not be skipped), checked by the gate against computed facts (edge before the fight, died alone, far away, forced defence, who won). 400 Claude-written training notes in this style (`research/train/notes_v4/train_notes_v4.jsonl`), the owner read samples of batches 1-8 and said all was good.
- New frozen test set `research/train/freeze_v4.json` (private rows `dataset/train/v4/test_fight4.jsonl`): 100 fights, one per test match, none from a training match or from the 400-note pool; 42 lost / 42 won / 16 even; 20 per role; 14 duels, 39 small fights, 47 team fights; 77 with the ultimate fact; edge clear 19 / slight 32 / even 49; 2 far-away and 7 forced-defence sheets. Frozen before training; `load_test()` refuses a changed sheet.
- The blind sheet shows the accepted note (after up to 2 retries), only fights where both models passed the gate, and now also the verdict.

## What is compared

- Baseline: stock `qwen3:8b` (Q4_K_M) with the plain v4 system prompt (`p7_stock`). Candidate: tuned Qwen3-4B (QLoRA on the 400 notes, 3 epochs, rank 16; Q8_0 GGUF in Ollama as `coach-fight-v4`), same prompt (`p7_tuned`). Same seeds, same gate v4, up to 2 retries.
- Reported only: stock `qwen3:8b` + 3 worked examples from the training notes (`p7_fewshot`).

## Keep the tuned model only if ALL hold

1. At least 90 shared items.
2. First-attempt gate pass, tuned minus stock (paired bootstrap, 95% range, 2,000 resamples): the lower end is above -5 points.
3. Numbers verified on the first attempt (per-item share, averaged): tuned minus stock is not below -0.5 points.
4. Speed: mean first-attempt seconds at most 1.5 times stock's.
5. **Quality, judged by the owner, blind:** on 20 test fights (drawn from those where both models' accepted notes passed the gate) the owner sees the sheet and the two accepted notes (with verdict, read, advice) in random order, no labels, and marks which is better or a tie. With at least 15 non-tie pairs, the tuned note must be preferred in at least 60% of them (12 of 20 if no ties). Fewer than 15 non-tie pairs means the quality test is inconclusive and the verdict is DROP (keep stock), stated as inconclusive.

Otherwise the verdict is DROP: report it plainly and keep stock Qwen3-8B (with or without the few-shot prompt, whichever the reported numbers favour).

## Limits stated in advance

- The tuned model is a smaller model at a higher quantisation (Q8_0 vs stock Q4_K_M): a win is a win of "tuned 4B on Claude's notes" over "stock 8B", not of tuning alone; the few-shot run is the cheaper alternative.
- 20 pairs is a small sample; 12 to 8 is not statistically different from 10 to 10. The rule is a decision rule, not a significance test.
- The gate rejects a verdict that contradicts the computed facts but cannot say whether a verdict, read or advice is good League judgement; only the owner's marks (and later the user study) test that. The verdicts, reads and advice in the training notes are Claude's opinions and were written by an AI; the thesis must disclose this (OQ-19a).
- The edge is level and gold averages only (no champion matchups, health, cooldowns, who started the fight); the notes say "may" for that reason.
