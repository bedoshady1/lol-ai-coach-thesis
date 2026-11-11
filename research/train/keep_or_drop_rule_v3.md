# Keep-or-drop rule for the v3 tuned fight-note model (version 3)

Committed before the v3 training run. The machine-readable copy is `keep_or_drop_rule_v3.json`; `demo/keep_or_drop.py --rule research/train/keep_or_drop_rule_v3.json` reads every threshold from it.

## What changed since v2 (and why)

- The v2 tuned model lost the owner's blind read (stock preferred in 12 of 20 pairs). The owner's feedback showed the facts were wrong or thin (roles, fight shape, assists, "only kill", presence), and the same defects were in the 200 Claude-written training notes. Facts v3 fixed that; all 200 notes were rewritten, and on 2026-11-11 the owner asked for actionable advice, so every note now has an `advice` field (hedged, one or two sentences).
- A new frozen test set (`research/train/freeze_v3.json`, private rows `dataset/train/v2/test_fight3.jsonl`): 100 fights, one per test match, none from a training match or from the 200-note pool, 42 lost / 42 won / 16 even, 20 per role (47 small fights, 40 team fights, 13 duels; 70 with the ultimate fact). Frozen before training; `load_test()` refuses a changed sheet.
- The blind sheet shows the note a user would actually see (the accepted note after up to 2 retries) and only fights where both models passed the gate. In v2 the first attempts were shown and stock notes often contained banned wording ("because", "due to"), which gave away which note was stock.

## What is compared

- Baseline: stock `qwen3:8b` (Q4_K_M) with the plain fight-note system prompt (`p6_stock`). Candidate: tuned Qwen3-4B (QLoRA on the 200 notes, 3 epochs, rank 16; Q8_0 GGUF in Ollama as `coach-fight-v3`), same prompt (`p6_tuned`). Same seeds, same gate v2 (with the advice checks), up to 2 retries.
- Reported only: stock `qwen3:8b` + 3 worked examples from the training notes (`p6_fewshot`).

## Keep the tuned model only if ALL hold

1. At least 90 shared items.
2. First-attempt gate pass, tuned minus stock (paired bootstrap, 95% range, 2,000 resamples): the lower end is above -5 points.
3. Numbers verified on the first attempt (per-item share, averaged): tuned minus stock is not below -0.5 points.
4. Speed: mean first-attempt seconds at most 1.5 times stock's.
5. **Quality, judged by the owner, blind:** on 20 test fights (drawn from those where both models' accepted notes passed the gate) the owner sees the sheet and the two accepted notes in random order, no labels, and marks which is better or a tie. With at least 15 non-tie pairs, the tuned note must be preferred in at least 60% of them (12 of 20 if no ties). Fewer than 15 non-tie pairs means the quality test is inconclusive and the verdict is DROP (keep stock), stated as inconclusive.

Otherwise the verdict is DROP: report it plainly and keep stock Qwen3-8B (with or without the few-shot prompt, whichever the reported numbers favour).

## Limits stated in advance

- The tuned model is a smaller model at a higher quantisation (Q8_0 vs stock Q4_K_M): a win is a win of "tuned 4B on Claude's notes" over "stock 8B", not of tuning alone; the few-shot run is the cheaper alternative.
- 20 pairs is a small sample; a 12 to 8 result is not statistically different from 10 to 10. The rule is a decision rule, not a significance test.
- The gate checks tone, hedging, numbers and names, not whether the read or the advice is good League advice; only the owner's marks (and later the user study) test that. The training notes and the advice were written by Claude, which the thesis must disclose (OQ-19a).
