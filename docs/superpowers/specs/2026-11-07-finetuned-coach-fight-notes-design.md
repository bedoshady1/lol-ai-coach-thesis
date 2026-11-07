# Fine-tuned coach, fight notes with clips, and a last-step VLM highlight: design

Date: 2026-11-07. Status: design agreed section by section with the owner in chat, not yet implemented. Target: finished by the end of the week (about six working days; the owner did not name the exact date).

This document **changes the direction** of the vision work. It sits on top of `docs/superpowers/specs/2026-10-20-rulebook-picks-finetune-design.md` (the "S-040 spec", D-011 to D-016) and does not repeat it. Where the two disagree, this one wins.

## 1. Decisions (owner, 2026-11-07)

| ID | Decision |
|---|---|
| N1 | The VLM is **no longer the main tool** (this supersedes D-010's emphasis and the D-017 proof as the headline). The main system is again: rules in code, a fine-tuned LLM that writes, a gate that checks. |
| N2 | **Fine-tune on what the Riot API gave us** (Dataset v1, 20,000 matches), by the S-040 self-distillation route (D-011, D-016). This resolves OQ-23 in favour of keeping fine-tuning. |
| N3 | **One tuned model learns both tasks**: the post-match `report` and the new `fight_note`. |
| N4 | The **reasoning layer is the rulebook** we already built, enhanced. Scope is the **full S-040 spec** (per-patch rulebook, buff/nerf tracking, higher-rank lessons, champion picks) plus new fight rules. The owner chose full scope after being told it is unlikely to fit one week alongside training and the report page; the cut line in section 5 is how that risk is handled. |
| N5 | The existing clip-recording scripts (`vision/record.py`, `vision/fights.py`) supply clips for the report. For each clip the LLM writes context on why the fight was lost, from the data. |
| N6 | A **generic, untuned VLM** is added **last**, after the LLM work is finished and good. It receives the LLM's note and highlights what it can in the clip. Model: untuned Qwen3-VL-8B or Gemma 4 E4B (both already in the vision proof). |
| N7 | **"VGBench" is the website name of VideoGameBench (Princeton, 2025), a benchmark, not a model.** Its VG-Agent is a ReAct scaffold with scratchpad memory and recent-frame history that plays games through an emulator. It is not used as software. Only its pattern (scratchpad memory, recent frames, fixed per-game prompt) is copied into our own runner. Cite VideoGameBench as related work. `V-WEB`, from the repo README and search summaries; `vgagent.py` was not read. |
| N8 | Order of work: **critical path first** (section 5). |
| N9 | **The rules are the reasoning layer, and the LLM reasons on top of them** (owner, 2026-11-07, after a correction: the first draft said "rules compute, the LLM only words"). Rules in code produce every finding. The fine-tuned LLM **picks the main causes, ranks them and explains how they connect**, citing finding ids. The gate verifies the facts. It cannot verify whether the judgement was good (see section 4). This resolves OQ-22 in the middle direction; "LLM applies the rulebook itself from raw data" was rejected for this week. |
| N10 | **Model checks on day 1** (owner approved, including the downloads; see 1a): (a) LLM: stock Qwen3-4B and stock Gemma 4 E4B, untuned, on the existing 200-match harness (`demo/eval_llm.py`) with the same gate, compared with the Qwen3-8B record; the base for tuning changes only if one clearly beats Qwen3-8B on first-try pass and numbers verified (rule fixed before the run). (b) VLM: Qwen3-VL-8B run on the 11 labelled pilot fights with the same frames, prompts and scoring as Gemma 4 E4B (`vision/run_questions.py`, `vision/score.py`); the VLM for the last step is picked by measured score against the dumb baselines, not by benchmark claims. Inference only, so the GPU is not blocked for training. |

### 1a. Model choices, checked 2026-11-07 (owner approved the checks N10 and the downloads they need)

| | Evidence (`V-WEB` unless stated) | Verdict |
|---|---|---|
| **LLM: Qwen3-8B** | Only LLM ever run on our task: 200 matches, 91.0% first-try gate pass, 98.5% after retries, 99.81% numbers verified, 0 invented names, about 10 s per report (S-036, `V-OBS`). Vectara hallucination leaderboard (updated 2026-10-22, a summarisation proxy): Qwen3-4B 5.7%, Qwen3-14B 5.4%, Qwen3.5 family 10.5–12.1%, Ministral-3-8B 21.7%, Phi-4-mini 23.5%, Gemma 4 26B 5.2%; no row for Gemma 4 E4B or Granite 4.2; the Qwen3-8B figure on file is 4.8% from the 2026-09-22 snapshot (not re-read in the 2026-11-07 fetch). Unsloth: Gemma 4 E4B QLoRA needs about 10 GB, so it cannot be tuned on the 8 GB GPU. The newest Qwen models seen (Qwen3.6, Qwen3.8, Flash-Next) are 27B or larger; only the first 40 Hugging Face results were checked. | Keep as the base. Stock Qwen3-4B and Gemma 4 E4B have never been run on our harness; N10 adds them as untuned baselines. |
| **VLM** | No benchmark of League fights was found. EgoEsportsQA (FPS esports, arXiv:2604.12320): best model GPT-5 74.36% perception and 67.98% reasoning; open-source models trail proprietary ones by about 21 points; the authors judge small open models unsuitable for real deployment; Qwen3-VL-8B QLoRA 56.37% to 58.68% on its CS2 subset. GameplayQA (arXiv:2603.24329): failures in attributing actions to the right agent. Video scores for the small open models are close but come from different papers (Qwen3-VL-8B 65.3 vs MiniCPM-V-4.5 62.1 on one short-video suite; InternVL3.5-8B 66.0 on Video-MME); no video score found for Gemma 4 E4B. On our own pilot (11 labelled fights) Gemma 4 E4B found 0 of 19 deaths, answered "can't tell" on 78.9% of positioning questions, and had dodgeable-hit accuracy 26.2% vs an 88.1% always-guess baseline (`V-OBS`, wide ranges). **Qwen3-VL-8B has never been run on the pilot.** | Not decided. The VLM is chosen by measured score on the labelled pilot fights (N10), not by the benchmarks above. |

### 1b. Day-1 LLM check results (2026-11-07, `V-OBS`; 200 matches, `--n 200 --seed 11`, the same sample for both models; Qwen3-4B was not tested because its download did not finish)

| | Qwen3-8B | Gemma 4 E4B |
|---|---|---|
| **Post-match reports**: first attempt passes the gate | 179/200 (89.5%) | 65/200 (32.5%) |
| after up to 2 retries | 197/200 (98.5%) | 105/200 (52.5%) |
| numbers verified (first attempt) | 6,809/6,829 (99.71%) | 5,641/5,641 (100%) |
| names verified | 768/768 | 848/848 |
| first-attempt violations | ref 6, number 20 | number_word 476, ref 6 |
| seconds per first attempt / prompt tokens | 13.1 / 911 | 5.4 / 925 |
| **Fight notes**: first attempt passes the gate | 188/200 (94.0%) | 183/200 (91.5%) |
| after up to 2 retries | 199/200 (99.5%) | 200/200 (100%) |
| numbers verified | 520/520 | 1,112/1,112 |
| first-attempt violations | tone 14 ("led to" 11, "because" 3) | tone 16 ("resulted in" 12, "led to" 4), number_word 1 |
| seconds per first attempt / prompt tokens | 2.9 / 645 | 1.2 / 646 |

**N10 verdicts (`demo/compare_runs.py`, B = Gemma 4 E4B minus A = Qwen3-8B, 200 shared items, no error records):** reports: first-attempt pass −57.0 points (95% range −64.5 to −49.5), numbers verified +0.30 points (+0.16 to +0.45): **B is not clearly better**. Fight notes: first-attempt pass −2.5 points (−7.5 to +2.5), numbers +0.00: **B is not clearly better**. **The base model stays Qwen3-8B** (and Gemma 4 E4B could not be QLoRA-tuned on the 8 GB GPU anyway).

**What the numbers do and do not say.** (1) 132 of Gemma's 135 first-attempt report failures contain only number-word violations: it writes "twenty" (74 times), "thirty" (64), "two" (41), "five", "three" ... instead of digits, while every digit it wrote was correct. The report gate counts such words as violations, so the gap is mostly a wording rule that a prompt change might close; that was not tested. (2) Gemma was about 2.4 times faster on both tasks. (3) Qwen3-8B reproduces the October run (179/200 vs 182/200 first try, 197/200 after retries both times, numbers 99.71% vs 99.81%). (4) **The judgement-agreement metric is much weaker than it looks.** In 118 of 199 (Qwen3-8B) and 118 of 200 (Gemma) fight briefs there are at most three scored findings, so "the top factor is in the rules' top 3" is true by construction; the headline 75.9% and 74.5% are inflated. On the briefs with more than three scored findings agreement is 36/81 (44.4%) for Qwen3-8B and 36/82 (43.9%) for Gemma, against about 68% expected if the pick were random (mean of 3/k over those briefs, `V-CALC`). So the rules' hand-set salience scores do not predict what either model chooses, and both models land outside the rules' top 3 more often than chance. **Consequence for section 4:** the planned judgement filter (keep a training example only if its top cause is in the rules' top N) would discard more than half of the examples with more than three findings and would push the tuned model toward our hand-set scores, which neither model follows. Do not adopt it without checking it against the owner's spot check of the 11 pilot-fight notes (Plan 4 decision).

## 2. System shape

```
Match-V5 + timeline  ->  rules (code)  ->  brief of numbered findings  ->  tuned Qwen3-8B (JSON, cites finding ids)  ->  gate  ->  report page
                                                                                                  |
                                          clip (webm) + fight_note  ->  [last step] untuned VLM  ->  highlight timestamps, marked "unchecked"
```

- **Rules find, the LLM judges and explains, the gate verifies facts.** The rules (`demo/engine.py`, enhanced) produce every finding with its numbers. The LLM does not invent findings or numbers. It decides which findings are the main causes in this match or fight, ranks them, and explains how they connect. The gate (`demo/coach.py`, extended) checks facts, not judgement.
- **Two task types**
  - `report`: exists today. The LLM now also chooses and orders the main points instead of following a fixed top-3 per section.
  - `fight_note`: new, 2 to 4 sentences. It names the main contributing factors for why a fight was lost, says how they connect, and says what is unknown. Every number must match the finding it cites. No blame wording; hedged language ("possible contributing factors", never "you lost because"). Same gate, extended with the fight finding vocabulary.
- **Judgement output format (PROPOSED):** the JSON the model returns lists the chosen findings in ranked order with a one-sentence link between them, so the choice is visible and can be compared with the rules' own ordering.
- **Fight brief** (new, built from the timeline for one fight window, using the existing fight detection in `vision/fights.py` as the starting point): who took part, where, allies and enemies near, level and gold gap, vision, items against damage taken, objective timing, and the outcome. Facts the timeline cannot give (per-cast skill timing, health when engaging) are **not** in the brief; they stay "unknown" unless the VLM step reads them from frames.
- **Nothing from the VLM flows back into numbers.** The VLM output is display only.

## 3. Rulebook scope and the cut line

All rules are PROPOSED, written by us, and checked only as associations on Dataset v1 (as `validate_rules.py` does). None is a causal claim.

| # | Part | Needed before training freeze? |
|---|---|---|
| 1 | Fight rules + fight brief + fight-note gate | Yes (required) |
| 2 | Rank bands in baselines; lessons from higher ranks (D-014, S-040 spec 3.4) | Yes (required) |
| 3 | Per-patch baselines with a rolling window (D-012, D-013) | Yes (required) |
| 4 | Champion picks, 1 best + 2 from the player's pool (D-015) | Only if built before the freeze |
| 5 | Buff/nerf tracking from the CommunityDragon diff, owner-confirmed labels (D-012) | Only if built before the freeze |

**Freeze rule:** the training examples are the model's own outputs on briefs. A brief section built **after** the freeze is not in the tuned model's training data. Using it afterwards means retraining or accepting that the tuned model has not seen it. So parts 4 and 5 are either done before the freeze or reported as "not in the tuned model".

The brief gets longer with parts 2, 4 and 5. **Before any training run, measure the final brief length** (S-041: current prompts median about 917 tokens, max 1,127; outputs median about 640). If it exceeds what QLoRA fits on the RTX 3070 (S-040 spec: Unsloth reports a 2,972-token maximum for an 8B model on a full 8 GB, `V-WEB`), shorten sections before training. Do not train on a brief that does not fit.

## 4. Fine-tuning and evaluation

1. Pick matches from Dataset v1, **split by match id** into train and a **300-brief test set that is never used for training**. Briefs contain no player identifiers.
2. Stock Qwen3-8B writes `report` and `fight_note` outputs (with ranked main causes) for the training briefs. Keep only outputs that pass the gate (decide in the plan whether first-attempt passes only, which is stricter). **Limit, stated plainly:** the gate filters facts, not judgement. A stock-model judgement that is fact-correct but poor passes the gate and is learned. Self-distillation can therefore make judgement more consistent and faster; it cannot make it better than stock Qwen3-8B's. To reduce this, the plan adds a cheap judgement filter: keep an example only if its top-ranked cause is among the rules' own top-N findings by salience (our own ordering, PROPOSED).
3. QLoRA with Unsloth on the owner's PC. The GPU had about 2.5 GB of 8 GB in use when checked on 2026-11-07, so other apps must be closed for the run. Fallbacks (S-040 spec): Qwen3-4B locally, or Qwen3-8B on a free cloud GPU.
4. Merge, convert to GGUF, load into Ollama.
5. On the same 300 test briefs compare **stock Qwen3-8B, stock with a few-shot prompt, and the tuned model**: first-attempt gate pass, numbers verified, invented names, length, seconds per output, and **judgement agreement**: how often the top-ranked cause matches the rules' own top findings by salience, and how often the three models agree with each other.
   - Judgement quality cannot be proven by the gate. Add an **owner spot check**: the owner reads the notes for the 11 labelled pilot fights and marks each main cause as "reasonable", "debatable" or "wrong". Reported as counts with the small sample stated. Agreement with the rules' ordering is a consistency measure, not accuracy.
6. **Keep-or-drop rule, PROPOSED, fixed and committed before the run:** keep the tuned model only if its numbers-verified rate is not lower than stock's and its first-attempt pass rate is higher with a paired bootstrap 95% range that excludes 0, and it is not more than 1.5 times slower. If not, report that plainly and keep stock. Stock was already at 91.0% first-attempt (S-036), so the headroom is small and a null result is a real possibility.

## 5. Order of work (critical path first)

Estimates, not measurements; six working days assumed.

| Day | Work |
|---|---|
| 1 | Fight rules, fight brief, gate extension, validation of the fight rules on Dataset v1. In the background (GPU free): the N10 model checks. |
| 2 | Rank bands, higher-rank lessons, validation |
| 3 | Per-patch baselines and rolling window; then champion picks; then buff/nerf tracking, in that order, as far as time allows |
| 4 | Measure brief length; **freeze briefs**; commit the keep-or-drop rule; generate and gate-filter training data; start training (overnight) |
| 5 | While training runs: report page with clips and fight notes; VLM highlight step (section 6). Then the 300-brief comparison |
| 6 | Buffer; `CLAUDE.md`, defence brief and Overleaf-facing notes; commit |

If days 1 to 3 slip, cut in this order: buff/nerf tracking, champion picks, per-patch automation (keep fixed baselines for patches 16.14 to 16.21). Do not cut the freeze, the comparison, or the gate.

## 6. Report page and the VLM step

- Each fight gets its clip, its `fight_note`, and chips showing the findings behind it. Only the pilot game (`EUN1_4019803525`, 15 complete clips plus F16 short) has video. The replay expiry on patch 16.22 does not block this, because the clips are already recorded.
- **VLM step (last, only after the LLM work passes):** an untuned Qwen3-VL-8B or Gemma 4 E4B gets the fight note plus sampled clip frames and returns closed-vocabulary answers: timestamps where a claim in the note is visible, or "can't tell". Shown on the page as markers marked "unchecked". Built with the VG-Agent pattern only: a short text memory of what has already been noted in the clip, the last few frames, a fixed League prompt, closed answers.
- **Before building it, read `research/vision_eval/results_pilot.md`** (not read when this spec was written). It decides whether the step attempts boxes or only time markers. The vision proof's earlier rules still hold: no claim type is shown unless it was measured against truth, and "can't tell" is allowed.

## 7. Bookkeeping

- `CLAUDE.md`: new session entry; new decisions N1 to N8 under the next free IDs (D-018 onward; re-read the file right before writing, it was edited on two machines before); OQ-23 resolved; D-010 and D-017 marked superseded in emphasis, not deleted; VideoGameBench added to the registry as related work.
- Defence brief and plan wording: the vision layer becomes the last, optional step.
- OQ-22 (rules as code or in the prompt) resolved by N9, middle direction.
- Rule: never present a planned thing as a result; tag verification levels; keep `.riot_key`, dataset files, clips, frames and anything with Riot IDs out of git.

## 8. Tests

Unit tests for each new rule and for the fight brief builder; gate tests for the fight-note vocabulary (extending `demo/test_coach.py`); a test that the train/test split has no shared match ids; the existing eval harness (`demo/eval_llm.py`) extended to the three-way comparison. A rule is described as an association only until its check is run.

## 9. Open items

- The exact deadline date was not given.
- Whether training uses first-attempt-only passes or all gate passes: decide in the plan after the first generation run shows how many pass.
- OQ-19a (the AI-use declaration on the title page) is still unresolved and still limits what AI sessions may write into Overleaf.
