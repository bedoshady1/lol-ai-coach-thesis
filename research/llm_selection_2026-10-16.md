# Free LLMs for the coaching demo — selection research and fine-tuning check

Date: 2026-10-16 · Project: Enhancing Gaming Experience Through AI Coaching · Session S-035
Evidence tags: `V-WEB` = primary page/API fetched this session (vendor, leaderboard, Hugging Face, OpenRouter); `V-OBS` = measured on this laptop or our own data;
`V-COM` = third-party article (may be wrong or outdated); `V-SNIP` = search snippet only; `V-CALC` = our arithmetic; PROPOSED = our design choice, not a finding.

## 1. Summary

1. **"Free" has two meanings here, and they lead to different answers.** (a) *Open weights we run on our own laptop*: free forever, no rate limits, reproducible, no player data leaves the machine. (b) *Free API tiers*: stronger models, but rate-limited and they change without notice.
2. **Recommended setup (PROPOSED):** develop and evaluate on a **local** model, use a **hosted free** model only as a quality ceiling and cross-check. First local candidates: **Gemma 4 E4B** (5.15 GB), **Qwen3-8B** (5.03 GB, best measured faithfulness among models that fit), **Granite 4.2 8B** (5.06 GB). Hosted ceiling: **Gemma 4 31B / 26B-A4B on OpenRouter free**, **Gemini 2.5 Flash-Lite** (lowest measured hallucination among free hosted models).
3. **Do we need to fine-tune on the 20k matches? No, not for the thesis core** (reasoning in section 7). The 20k matches contain no coaching text, so there is nothing to teach a model to imitate. Our pipeline already computes every number in code, so the LLM only rephrases pre-selected facts. The data is needed for **peer benchmarks, thresholds and an evaluation set**, not for tuning. We propose a measurable **tuning-necessity test**; tuning only becomes justified if the best prompted model fails it.
4. **The pipeline itself is ready for scale:** on 1,500 random matches from the dataset it succeeded on 99.9% (section 8), and the model input is small (median ≈ 2,500 tokens).

## 2. What the task needs from the model

- Input: a compact JSON of facts (median ≈ 2,500 tokens, 95th percentile ≈ 3,400; core summary ≈ 550 tokens — `V-OBS` on 1,499 matches, tokens ≈ chars/4).
- Output: short advice, encouragement and team-context sentences that **use only supplied facts**, in a supportive, non-dictating tone. English (Arabic optional).
- Hard requirement: **faithfulness** (no invented numbers/items/events) and following a fixed output format. Raw intelligence and long context are *not* the bottleneck. Quality is checked by our automatic grounding gate (every number traced to a field).
- Volume: a demo needs a handful of calls; the thesis study needs tens to hundreds of reports; a model-comparison run on 200 matches × 3–4 models ≈ 800 calls. Free tiers cover the first two but not comfortably the third (see section 4).

## 3. Our hardware (`V-OBS`, this laptop)

RTX 3070 with 8 GB VRAM (≈ 6.4 GB free: 1.76 GB already used by Windows), 16 GB RAM, Ryzen 5 3600, 19.7 GB free disk. No Ollama installed. So: models up to ≈ 6 GB of weights run fully on the GPU; larger ones need CPU offload (slower).

## 4. Candidates

### 4.1 Run locally (open weights, free forever)

| Model | License | Weights (4-bit file) | Fits 6.4 GB free VRAM? | Measured hallucination (Vectara HHEM, summarising documents) | Notes |
|---|---|---|---|---|---|
| **Gemma 4 E4B** (QAT q4_0 GGUF) | Apache 2.0 | 5.15 GB | yes | **no row on the leaderboard** — must be tested | newest family (June 2026); small "effective 4B" model |
| Gemma 4 E2B | Apache 2.0 | 3.35 GB | yes | no row | fallback if E4B is too slow |
| **Qwen3-8B** (Q4_K_M) | Apache 2.0 | 5.03 GB | yes | **4.8%** (answer rate 99.9%) | 2025 model; best measured faithfulness that fits; use non-thinking mode |
| Qwen3-4B (Q4_K_M) | Apache 2.0 | 2.50 GB | yes | 5.7% | very small and fast |
| **Granite 4.2 8B** (Q4_0) | Apache 2.0 | 5.06 GB | yes | no row for 4.2 (granite-4.0-h-small 5.2%; granite-3.3-8b 10.6%) | IBM; test before trusting |
| Gemma 4 12B (QAT q4_0 GGUF) | Apache 2.0 | 6.98 GB | **no** (≈ 0.6 GB over; partial CPU offload) | no row (gemma-3-12b-it: 4.4%) | would run, slower |
| gpt-oss-20b | Apache 2.0 | ≈ 11.5 GB | no (CPU offload, MoE) | gpt-oss-120b: **14.2%** | not recommended |
| Gemma 4 26B-A4B (QAT) | Apache 2.0 | 14.4 GB | no (needs most of the 16 GB RAM) | **5.2%** | better run hosted |
| Phi-4 (14B) | MIT | ≈ 8–9 GB at 4-bit | no | 3.7% but **answer rate only 80.7%** | skips ≈ 1 in 5 inputs |

### 4.2 Free hosted tiers (stronger models, rate-limited)

| Provider | What is free (checked) | Limits (checked?) | Fit for us |
|---|---|---|---|
| **OpenRouter** | 467 models listed, **19 free** (live API): incl. Gemma 4 31B and 26B-A4B (`:free`), NVIDIA Nemotron-3 Super 120B / Ultra 550B, others | 20 requests/min; daily cap 50 (little credit bought) or 1,000 (≥ $10 bought once) — from third-party articles `V-COM`; the official page's table values were blank in our fetch | good for the hosted ceiling and cross-checks |
| **Gemini API (Google AI Studio)** | Official limits page lists Gemini 4 Argon, 3.8 Flash, 3.6 Flash, 3.5 Flash-Lite, 3.1 Flash-Lite, 2.5 Pro/Flash/Flash-Lite | **per-model free-tier numbers are only shown inside AI Studio**; third-party figures conflict (about 10–30 requests/min, 250–1,500/day) `V-COM` | gemini-2.5-flash-lite has the lowest measured hallucination (3.3%) of any free hosted option |
| **Groq** | gpt-oss-120b / 20b, Llama and others | official table, gpt-oss row: **30 RPM, 1,000 RPD, 8,000 tokens/min, 200,000 tokens/day** (`V-WEB`) | the token caps allow only ≈ 2–3 of our ≈ 3k-token requests per minute and ≈ 65 per day: demo only, and gpt-oss-120b is the least faithful row |

Overall top open-weight models in third-party rankings (DeepSeek V4 / Kimi K3 / Qwen3.8-2.4T, `V-COM`, sources disagree) are hundreds of billions of parameters. They can only be used hosted, and the leaderboard below shows a bigger model is not more faithful.

## 5. Faithfulness evidence (Vectara hallucination leaderboard, updated 2026-09-22, `V-WEB`)

Rate = share of summaries containing hallucinations (lower is better); "answer rate" = share of inputs the model actually answered. 108 models listed.

| Model | Halluc. | Answer rate |
|---|---|---|
| gemini-2.5-flash-lite (hosted, free tier) | 3.3% | 99.5% |
| Phi-4 | 3.7% | 80.7% |
| Llama-3.3-70B | 4.1% | 99.5% |
| gemma-3-12b-it | 4.4% | 97.4% |
| qwen3-8b | 4.8% | 99.9% |
| granite-4.0-h-small | 5.2% | 100% |
| gemma-4-26b-a4b-it | 5.2% | 99.8% |
| qwen3-14b / qwen3-4b / qwen3-32b | 5.4 / 5.7 / 5.9% | 99.9% |
| gemma-4-31b-it | 7.4% | 100% |
| deepseek-v4-pro | 8.6% | 97.2% |
| qwen3.5 family (27b, 35b-a3b, 122b-a10b) | 10.5–12.1% | 99.8% |
| gpt-oss-120b | 14.2% | 99.9% |
| phi-4-mini | 23.5% | 92.5% |

**Reading it:** (1) newer or bigger is **not** more faithful (Qwen3.5 is about 2.5× worse than Qwen3; Gemma 4 31B is worse than Gemma 3 12B); (2) the benchmark summarises prose articles, not numeric JSON into coaching text, so it is only a **proxy**. It tells us which models to *test*, not which will pass our grounding gate. (3) No row exists for Gemma 4 E4B/12B, Granite 4.2 or Qwen3.8, so those need our own measurement.

## 6. What the literature on file says about instructing vs tuning

- [R25] Sundararajan et al. 2025 (`V-ABS`): for sports play-by-play, **JSON input cut factual errors by 69% (Llama) and 65% (Qwen)** versus unstructured input; input structure explains > 80% of error variance. Our input is already structured JSON.
- [R11] LoL-MDC (`V-FULL`): compacting match data (75,849 → 1,591 tokens) was enough for qualitative LLM output, no tuning; hallucination not quantified by the authors.
- [R37] Koliçi (`V-FULL`): a prompted Claude explained a DQN's item picks to 54 players, no fine-tuning.
- [R03] LeagueBot (`V-FULL`): hallucinated items were a reported problem with an off-the-shelf model, which argues for **grounding and checking**, not necessarily tuning.
- New this session (`V-SNIP`, search snippets only, not read): a 2024 INLG study on data-to-text pipelines reports fine-tuned models win on automatic metrics but lag in human evaluation; a 2025 paper (SCOPE, arXiv:2502.13674) reports preference-style training aimed at faithfulness improves it; a summary of another data-to-text study reports faithfulness often suffers as models grow. We found **no sports-coaching study comparing tuning with prompting**. Treat these as leads only.

## 7. Do we need to fine-tune on the 20k matches?

**Recommendation: no, not as part of the thesis core. Decide it with a test, not a hunch.**

Reasons (our reasoning, PROPOSED unless cited):
1. **There is no supervised target.** The 20,000 matches are raw game records. Fine-tuning a text model needs (facts → good coaching text) pairs, and we have none. Training on raw match JSON would teach match structure, not coaching, and could make fabricating plausible numbers easier.
2. **The numbers are already produced by code.** The rule engine computes every statistic and selects the insights; the LLM only rewords. The failure mode to guard against is wording drift and invented details, and an automatic gate catches that (section 9) regardless of the model.
3. **Evidence on file favours structuring the input over tuning** ([R25], [R11], [R37]).
4. **Tuning confounds the study.** The thesis asks whether coaching changes player experience. A bespoke tuned model adds a second thing to justify and reproduce, in a 12-week plan.
5. **What the 20k data is for:** peer benchmarks (e.g. median CS at minute 10 for a Gold mid laner, percentiles by rank/role/champion), calibrating thresholds (the 2,500-unit "near" radius, 3-kill fights), a win-probability model for key moments, and a large evaluation set for the grounding gate.

**Tuning-necessity test (PROPOSED, not yet run):** sample 200 matches from the dataset; generate reports with each candidate model from the same compact input and one fixed prompt; measure (a) **numeric claims verified** against the facts (automatic), (b) **unsupported-claim rate** on a manual audit of 50 reports, (c) coverage of the selected insights, (d) output-format compliance, (e) latency. **Decision rule:** if the best prompted model reaches ≥ 98% verified numbers and ≤ 2% unsupported claims, no tuning. Only if it fails after prompt/schema fixes, consider tuning: use accepted outputs as training data and gate-rejected ones as negatives (distillation or preference training) on a small local model. Another legitimate reason to tune later is deployment (offline, zero cost), not accuracy. The thresholds are our own choice.

## 8. Pipeline stress test on the dataset (`V-OBS`, our code on our 18,715 matches)

1,500 random matches, one random participant each: **99.9% succeeded** (1 failure: a game with no lane opponent in the same role), **0.04 s per match**, 170 distinct champions, all five roles. Median 15 rules fire per match; 22 grounded numbers per report; median 7 team fights per match. 4.5% of matches show fewer than three "what went well" items; 1.3% show no "work on" item. An earlier run found a bug (a player who never bought boots crashed the text) which is fixed. Collection status: **18,715 of 20,000** matches, 1.53 GB, all 8 groups ≈ balanced (Bronze 2,082 and Silver 2,266 are short), patches 16.14–16.20, 100% timeline availability. A 300-file integrity check found 0 bad files. The collector stopped around 04:10 on 2026-10-16 (cause unknown, probably its parent session ended) and the key has expired, so the last ≈ 1,285 matches need a fresh key.

## 9. Proposed next steps

1. Install a local runner (Ollama or llama.cpp; ≈ 5 GB per model) and pull Gemma 4 E4B, Qwen3-8B and Granite 4.2 8B.
2. Build the generation prompt + output schema, then the **grounding gate** (every number and named item in the text must appear in the facts).
3. Run the tuning-necessity test on 200 matches; add OpenRouter's Gemma 4 and Gemini Flash-Lite as ceilings if the owner creates free accounts.
4. Pick one model, pin its exact version, and use it for the demo and the study.

## 10. Caveats

- Free-tier numbers change without notice; only Groq's table and OpenRouter's live model list were read from primary pages. Gemini's free-tier numbers are unverified.
- HHEM is a proxy for our task. No claim is made that any model will pass the gate until tested.
- Sources: OpenRouter models API (`openrouter.ai/api/v1/models`); OpenRouter limits page; Hugging Face model API and cards; `github.com/vectara/hallucination-leaderboard`; `console.groq.com/docs/rate-limits`; `ai.google.dev/gemini-api/docs/rate-limits`; third-party model rankings and free-tier blogs (`V-COM`, conflicting).
