# Keep-or-drop rule for the v2 tuned fight-note model (version 2)

Committed before the v2 training run. The machine-readable copy is `keep_or_drop_rule_v2.json`; `demo/keep_or_drop.py --rule research/train/keep_or_drop_rule_v2.json` reads every threshold from it.

## What is compared

- Test set: the 100 frozen v2 test sheets (`research/train/freeze_v2.json`, private rows in `dataset/train/v2/test_fight2.jsonl`): one fight per test match, none from a training match or from the 200-note pool, 42 lost / 42 won / 16 even, 20 per role. Sheets include the ultimate-damage fact.
- Baseline: stock `qwen3:8b` with the plain fight-note system prompt (`p5_stock`). Candidate: the tuned Qwen3-4B (QLoRA on the 200 Claude-written notes, same recipe as v1 except 3 epochs; Q8_0 GGUF in Ollama), same prompt (`p5_tuned`). Same seeds, same gate v2, up to 2 retries.
- Also run, reported only: stock `qwen3:8b` + 3 worked examples from the training notes (`p5_fewshot`).

## Keep the tuned model only if ALL hold

1. At least 90 shared items.
2. First-attempt gate pass, tuned minus stock (paired bootstrap, 95% range, 2,000 resamples): the lower end is above -5 points (non-inferiority: the tuned model may not be clearly less reliable than stock).
3. Numbers verified on the first attempt (per-item share, averaged): tuned minus stock is not below -0.5 points.
4. Speed: mean first-attempt seconds at most 1.5 times stock's.
5. **Quality, judged by the owner, blind:** on 20 test fights the owner sees the sheet and the two notes (tuned and stock, random order, no labels) and marks which one is better or a tie. With at least 15 non-tie pairs, the tuned note must be preferred in at least 60% of them (12 of 20 if no ties). Fewer than 15 non-tie pairs means the quality test is inconclusive and the verdict is DROP (keep stock), stated as inconclusive.

Otherwise the verdict is DROP: report it plainly and keep stock Qwen3-8B (with or without the few-shot prompt, whichever the reported numbers favour).

## Why the margins differ from rule v1

v1 asked for a clear gain in first-try pass because the goal was reliability. v2's goal is judgement and style (notes that read the whole fight, not the same generic finding), which the gate cannot measure; so the gate is a floor (non-inferiority) and the owner's blind read is the test that can show a gain. The tuned model is a smaller model at higher quantisation (Q8_0 vs stock Q4_K_M), so a win is a win of "tuned 4B on Claude's notes" over "stock 8B", not of tuning alone; the few-shot run is the cheaper alternative to compare against.
