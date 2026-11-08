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
