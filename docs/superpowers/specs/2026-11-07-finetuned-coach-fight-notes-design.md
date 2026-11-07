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
| 1 | Fight rules, fight brief, gate extension, validation of the fight rules on Dataset v1 |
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
