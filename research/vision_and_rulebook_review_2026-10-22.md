# Vision layer + "LLM with a rulebook" — exploratory literature review and pipeline difficulty (S-038, 2026-10-22)

**Scope:** web search + arXiv/ACL/blog pages, NOT Google Scholar (not reachable from this session) and NOT the formal O2 database review. Verification tags follow `CLAUDE.md` §2: `V-ABS` = abstract page read this session; `V-COM` = blog/vendor page read; `V-SNIP` = search-result snippet only (existence/title only — no finding may be cited from it).
**Status:** nothing built or tested. All design statements are PROPOSED.

---

## 1. Has anyone done VLM-based game coaching? How?

**Short answer:** no peer-reviewed study found that gives a VLM-based coaching intervention to players and measures its effect on experience. The relevant work is (a) commentary/narration from game frames, (b) benchmarks of VLM perception of games, (c) vendor/blog systems with no evaluation.

| Source | What it did | Finding / limit | Level |
|---|---|---|---|
| **[R114]** Wang & Yoshinaga (2025), *Findings of IJCNLP-AACL*, pp. 1795–1807, aclanthology.org/2025.findings-ijcnlp.112 | First large-scale **tri-modal (screenshot + structured JSON + commentary) dataset for League of Legends**; task = commentary for a specific moment; evaluates several large VLMs | Closest academic precedent to "frame + game data → LLM text". Results/size not read (abstract only). Commentary ≠ coaching; no player study | `V-ABS` |
| **[R119]** Varghese (2026), arXiv:2608.14016 | Narration of arbitrary gameplay video with a general VLM: nine frames packed into one 3×3 mosaic, context-conditioned prompts to stop repetition | Authors list failure modes themselves: **hallucinated game state**, resolution loss from mosaicking; qualitative case study on RTS footage only | `V-ABS` |
| **[R115]** Wang et al. (2026), GameplayQA, arXiv:2603.24329 | Benchmark: multiplayer 3D gameplay video, 2.4K diagnostic QA pairs, distractor taxonomy to locate hallucinations | Frontier multimodal LLMs show a "substantial gap from human performance", failing at temporal and cross-video grounding, **agent-role attribution**, and decision-dense scenes (not LoL) | `V-ABS` |
| **[R120]** GameVerse (2026), arXiv:2603.06656 | VLMs improve on games via video-based reflection of failures + expert tutorials (training-free) | A VLM *playing* games, not coaching humans | `V-ABS` |
| **[R121]** PandaScore blog (2018), LoL minimap champion coordinates | CNN/GAN-augmented classifier + sequence model on minimap crops | >95% of detections within 20 px of target on their own test set (not peer reviewed); hard cases: overlapping icons, champions unseen in training | `V-COM` |
| **[S44]** GamerXSociety/Google blog (2026-05-20) | Commercial coach on Gemini live vision; consent-based screen capture, frames processed in memory, edge-first | Marketing article; **no accuracy or user-outcome numbers**; reports hallucination when one agent did everything serially | `V-COM` |
| VideoGameQA-Bench (arXiv:2505.15952); VideoGameBench (arXiv:2505.18134); Game-MUG (arXiv:2404.19175); DeepLeague minimap dataset (>100k labelled images); Dota 2 minimap-visibility CV paper (arXiv:2606.26970); TempGlitch | Benchmarks/datasets on game perception | Snippet claims only (e.g. VideoGameBench "visual misperceptions", "hallucinated progress") | `V-SNIP` |

**How commercial LoL tools do it (S-006, `V-OFF` marketing pages):** Hakko AI and Questie AI use screen-capture VLMs and no Riot API; Scoutr.gg mixes minimap reads with the Live Client API. None publishes accuracy or experience evidence.

**What the literature implies for us (our reasoning, not findings):**
1. Perception of game state by general VLMs is a known weak point (R115, R119). Plan to **measure our VLM's accuracy**, not assume it.
2. A LoL-specific precedent exists for pairing a screenshot with structured JSON (R114) — which is exactly the shape we want (frame + Match-V5 facts).
3. Dedicated detectors (minimap icons) are an alternative to a VLM but need labelled data and struggle with occlusion and unseen champions (R121).
4. Consent/edge-first/in-memory processing is an accepted design in industry (S44) — useful precedent for our privacy flow, not proof of compliance.

## 2. "LLM with a rulebook" — what does the literature say, and is training needed?

**Terminology (our reading):** the pattern is *neuro-symbolic*: rules compute or constrain, the LLM verbalises. Two variants:
- **A. Rules as code (current system):** code applies the rules; the LLM only phrases.
- **B. Rules in the prompt:** the LLM reads a rulebook and applies it itself.

| Source | Finding | Level |
|---|---|---|
| **[R117]** Mu et al. (2023/2024), "Can LLMs Follow Simple Rules?", arXiv:2311.04235 (RuLES, 14 scenarios, programmatic checks) | "Almost all current models struggle to follow scenario rules, even on straightforward test cases"; explores test-time steering and supervised fine-tuning as improvements | `V-ABS` |
| **[R118]** Chen, Vergari & Zhao (2026), "Can VLMs Reason Robustly? A Neuro-Symbolic Investigation", arXiv:2603.23867 | End-to-end fine-tuned VLMs reach high in-distribution accuracy but **fail under perceptual distribution shift**; decoupling perception from reasoning and **executing the rules exactly as a symbolic program over VLM-recognised concepts** (VLC) gives better out-of-distribution accuracy (three simple visual deduction tasks) | `V-ABS` |
| **[R116]** Baghel & Chopra (2026), "See, Symbolize, Act", arXiv:2603.11601 (AAAI-26 LMReasoning workshop) | Giving VLMs symbols alongside frames helps **only when symbol extraction is reliable**; perception quality is the central bottleneck (Atari, VizDoom, AI2-THOR) | `V-ABS` |
| RNR (arXiv:2409.13733); Meta-RFFT; ChatPPG table-tennis coaching; CoachMe; TacticalGPT; AI Sports Trainer | Fine-tuning on rule-following data raised pass rate by >25% (RNR); models can recall rules but apply them inconsistently (Meta-RFFT); ChatPPG reports structured CV outputs + LLM improved traceability and coaches rated tactics 9.3/10, training 8.9/10 | `V-SNIP` — leads only |

**Training needed?**
- **Variant A needs no LLM training** (already shown: stock Qwen3-8B, 200 matches, 99.81% numbers verified, `V-OBS`, S-036).
- **Variant B** would likely need either strong prompting plus verification, or fine-tuning for rule adherence (R117 shows untuned models break simple rules; RNR snippet suggests training helps). We have **no coaching-text labels** to train on, so we would have to generate them synthetically, which is a large side project and confounds the study.
- **Gap:** I found **no study of the exact pattern "rules compute → LLM verbalises" for sports/esports coaching with a user-experience outcome.** Nearest: ChatPPG (`V-SNIP`). So this is a design choice defended by general neuro-symbolic evidence (R118, R116, R25 from §5.3), not by a coaching precedent.

## 3. How would the VLM join the rulebook pipeline, and how hard is it?

**Proposed flow (PROPOSED):**
1. Match-V5 + timeline → rule engine finds moments (death, lost fight, missed objective) with timestamps.
2. Consent-based capture supplies frames near those timestamps (local ring buffer; save only around flagged moments with the player's OK).
3. VLM answers **closed-vocabulary questions** per frame (health low/high, ally visible, enemy visible, ward visible, location class). A "cannot tell" answer is allowed.
4. Answers become **new facts with confidence**; rules reason over data facts + visual facts; visual facts never override Riot data where both exist.
5. The LLM phrases findings; the grounding gate is extended: a visual claim must cite a VLM answer id and may not exceed what it says.
6. Evaluation of the VLM itself: compare its answers with ground truth wherever the timeline overlaps (kill/death positions, champions on screen, own champion); hand-label a small frame set elsewhere.

**Difficulty by component (our estimates; unmeasured):**

| Component | Difficulty | Why |
|---|---|---|
| Consent flow + capture + ring buffer | Low–medium | Standard screen-capture tooling; privacy design and ethics text are the real work. Frame-rate impact while playing unmeasured |
| Time alignment frame ↔ timeline | Medium | Needs a game-clock source (Live Client `gameTime` is documented locally, S03; or OCR of the HUD clock; or anchor on death events). Accuracy unknown |
| VLM perception accuracy on LoL HUD/minimap | **High / the main risk** | R115, R119, R116 all report perception errors; minimap icons small and overlapping (R121). Untested on LoL for any local model; whether a model fits 8 GB next to the game is unknown |
| Fine-tuning a VLM (if zero-shot is too weak) | High | Needs labelled frames; only 1-min positions available for auto-labels; R118 warns fine-tuned VLMs may not generalise under shift. Training memory on 8 GB unverified |
| Rule integration + gate extension | Medium | Rules already exist; new fact type with confidence and abstain handling |
| Evaluation of the vision layer | Medium | Needs a labelled frame set (hundreds), agreement checks, error analysis by question type |
| Riot compliance for a screen-analysis tool | Unknown | Not checked this session (registration is required for products serving players, S03) |

**Overall (our judgement):** a working prototype is a matter of days to a couple of weeks; making it *reliable enough to show players* is open-ended and may fail. Recommend gating the commitment with an early **accuracy check**: if the VLM cannot reach a pre-set accuracy on the closed questions (threshold to be chosen by us, not a finding), fall back to showing the frame with data-only text (no visual claims), which still delivers "show the player their moment".

## 4. Open items / not done
- Google Scholar not accessible; formal ACM DL/IEEE/Scopus search not run.
- [R114] full text (dataset size, VLM results) not read; V-SNIP items not read.
- No model tested; no frames captured; Riot policy for screenshot tools unchecked; ethics/consent wording not drafted.
- Decision pending (owner): accuracy threshold and fallback; whether variant B (rules in prompt) is run as an ablation only.

## 4b. Two owner-supplied papers (read in full, `V-FULL`) and what they change

**[R122] Lin & Ganesh — "Developing a Multimodal LLM-Based Game Tutor for Hades"** (Stanford CS 224V course final paper; no year printed, cites 2024 work). On-demand tutor: a screenshot is sent to **Llama-3.2-11B-Vision** with one fixed prompt ("What are the choices? Deliver your answer in Python list format…") → list of on-screen choices; the player's current build is read from the **game's save file** (stored game data); a RAG step over community guides (top k = 2 documents, embedding m2-bert-80M-8k) and DSPy chain-of-thought produce advice; chat history keeps the build, choices and the model's reasoning. **Evaluation: qualitative case studies judged by one of the authors (an advanced player); no quantitative evaluation, no user study** (authors say no dataset exists and a study is hard because the game costs ≈ $25 and needs a strong Windows PC). Reported weakness: in the "Pool of Purging" example **several facts about boons were wrong (hallucination)**, which the authors attribute to the knowledge base not covering that case.
- *Relevance:* it is the same pattern we propose — VLM turns a frame into a **structured list**, game data comes from a trusted data source, a text step reasons and explains. Differences: single frame, on demand, retrieval from guides instead of rules, no verification gate, no player-experience measurement. It also supports our concern that unsupported facts appear where the knowledge source is thin.
- Its related work points to two more leads, only as described there (`V-SEC`): **[R124]** Cambrin et al. (2024), arXiv:2408.08396 — VLMs assess game-tutorial quality by extracting key frames and asking questions a game tester would ask, then comparing the VLM's answers with expected answers (a method we could copy to measure our VLM's accuracy); **[R125]** do Nascimento Silva & Chaimowicz (2017), arXiv:1706.02832 — a tutor *agent* for League of Legends that plays as an AI teammate and gives tips; as described, players improved understanding of mechanics and newcomers' experience was enhanced (not verified at source; pre-LLM).

**[R123] Lu et al. (2025), "Cultivating Game Sense for Yourself: Making VLMs Gaming Experts", ACL 2025 (Long), pp. 13132–13152 (GameSense).** A **gameplay agent**, not a coach: Qwen2.5-VL backbone on one NVIDIA 4060 GPU; the VLM plans and writes **execution modules** (rule-based or RL-based "Game Sense Modules") that act in real time, using classical vision tools — an **OpenCV "State Reader" for HP bars/death status**, ResNet50/CNN, Grounding DINO. Results (20 runs per task): Black Myth: Wukong normal-mob battle 95% vs 25% (Cradle with pause) and 0% (Cradle without pause); boss battle 60% vs 0%; DOOM normal/harder mob 85%/65% vs 10%/5%; Cradle's pause mechanism had to be approximated because the game cannot pause. Ablations: autonomous module creation by the VLM was **counterproductive** (12 modules, 0.17 average optimisation iterations, vs 2 fixed modules with 3); more than 3 optimisation rounds can degrade; the VLM sometimes makes logic errors (e.g. a wrong boss-health calculation in a reward function).
- *Relevance (our reading):* (1) the VLM's "thinking time" is a real cost, which fits using it **offline after the match**; (2) **plain computer vision reads HP bars and states deterministically** — for any value readable by OpenCV/OCR (health, gold, clock) we may not need the VLM at all; (3) letting the model invent its own rules/modules worked worse than **fixed, predefined modules** — support for our fixed rulebook in code; (4) its prompts force a rigid output phrase for enemy detection ("Enemy detected: [number] enemies at [position]"), the same closed-vocabulary idea we plan. **Not evidence about coaching quality or player experience.**

**Net effect on the review:** still no study measures a VLM coach's effect on players. Both papers evaluate technical behaviour only (qualitative case study; agent success rates). They strengthen the architecture argument (sensor + structured facts + text step; fixed rules) and add a cheaper perception option (classical CV for HUD values).

## 4c. Which local models can do both perception and writing? (checked 2026-10-22, `V-WEB`: Hugging Face API and Ollama library pages)

| Model | Multimodal? | Q4_K_M weights + vision projector | Notes |
|---|---|---|---|
| **Gemma 4 E4B-it** (Google) | yes (Ollama lists vision, tools, thinking, audio for the gemma4 family) | 4.98 GB + 0.99 GB | Apache-2.0 per earlier S-035 check; also in S-035 shortlist as a text model |
| **Qwen3-VL-8B-Instruct** (Qwen) | yes (vision, tools, thinking) | 5.03 GB + 1.16 GB | Same family as the Qwen3-8B we already tested for text (S-036); text quality of the VL variant **untested** |
| Qwen3-VL-4B / 2B, Gemma 4 E2B | yes | smaller (sizes not checked) | Fallbacks if VRAM is tight |
| Gemma 3 4B/12B, MiniCPM-V 8B, Llama 3.2 Vision 11B, Granite 3.2 Vision 2B | yes (Ollama lists vision) | not checked | Older/other options; Llama 3.2 Vision 11B was used by [R122] via a hosted API |
| Qwen2.5-VL | yes | — | Used by [R123] on a 4060 GPU |

- Fit: our GPU has 8 GB (≈ 6.4 GB free, S-035). The two leading candidates need ≈ 6.0–6.2 GB for weights + projector plus image/KV memory → tight but plausible **when the game is closed**, which is our post-match case; **not** while playing.
- **None has been tested by us** on LoL frames, on closed-question accuracy, or on writing through our grounding gate. Hallucination-leaderboard rows (S-035) exist for Qwen3-8B but not for these VL variants.
- Suggested first test (when you approve experimenting): run both candidates through (a) the closed-question frame test, and (b) the existing 200-match phrasing eval with the gate; compare with stock Qwen3-8B. If one model passes (b), a single model can serve both roles; if not, keep Qwen3-8B for text and use the VL model only as the sensor.

## 4d. Owner modifications of 2026-10-23 (PROPOSED design notes; nothing built or measured)

### 4d.1 Moment selection must not rely on rules alone
Why rules fail here: Match-V5 gives exact times for kills, deaths and objectives (S-032) but **no "fight started" event**, positions only once a minute except at kills/objectives, and no damage events. A rule such as "≥3 kills within 15 s" only finds fights that already produced kills (our `analyze.py` PARAMS, S-033) and cannot say when a fight began or find fights where nobody died.
Proposed selection = **data anchors + visual triage** (our reasoning):
1. **Anchors from data:** exact timestamps of deaths, kills, objectives (kept; these are reliable).
2. **Backward-extended windows:** take a window before each anchor (length to be chosen by experiment, e.g. 20–30 s) and let a visual pass find where the situation actually changed.
3. **Whole-match sparse scan:** low frame rate over the entire recording to propose moments with no data event (fights without kills, a missed rotation).
4. **Cheap alternatives to a VLM for triage (to compare):** frame-to-frame motion/activity energy; minimap icon clustering (dedicated detectors exist but have occlusion and unseen-champion failure modes, [R121]); HUD reading with OpenCV/OCR (the approach in [R123]).
How well any of these finds true fight starts is **unknown** — it needs hand-labelled fight windows on a few games.

### 4d.2 Coaching wording: possible contributing factors, not causes
The coach should point out *possible* reasons for a death and what might have been done differently, each tagged by the kind of evidence behind it:
| Factor | Evidence source today | Status |
|---|---|---|
| Wrong/late items vs damage taken | Timeline item events + damage split (built, S-033 v3, baselines S-036) | Built; associations only |
| Died alone / far from allies / no objective nearby / deep in enemy half | Positions at kill events and minute snapshots (built) | Built; positions between minutes are interpolated |
| Low vision / no wards | Ward events, control wards bought (built) | Built |
| **Missed or mistimed skills** | Match-V5 has **totals of spell casts only, no per-cast times**; skill-level-up events exist | **Not derivable from data**; would need frames (cooldown icons, "was an ability available before the death") — untested |
| Engaged at low health, wrong target, bad positioning in the fight | Needs frames | Untested |
| **"Winnable?"** | Not provable. Proxy: win-probability at that minute from the 20k-match dataset (a leakage-safe model, O3-style), plus gold/level/objective state | Proxy model **not built**; must be shown as an estimate |
Counterfactual statements ("you could have won by…") cannot be tested; keep them as suggestions ("highlight, don't dictate", §6.4), post-match only, and never state a single cause. [R04]'s perturbation method ranks actions by a model-based expected-skill estimate, with a non-causal reading — the only precedent on file.

## 4e. The size problem and what the model needs to represent a situation

### 4e.1 How big is a whole-match recording (`V-CALC`; median match 29.4 min = 1,764 s from Dataset v1)
Raw 1080p RGB frame = 1920×1080×3 = 6.22 MB → 30 fps ≈ 329 GB; 1 fps ≈ 11 GB. JPEG 1080p (assumed 200–400 KB): 1 frame/5 s = 353 frames ≈ 70–141 MB; 1 fps = 1,764 frames ≈ 353–706 MB. H.264 video (assumed bitrates): 1 / 2 / 3 / 6 / 10 Mbps ≈ 0.22 / 0.44 / 0.66 / 1.32 / 2.2 GB. **Sizes and bitrates are assumptions, not measurements.** Dataset v1 stores ≈ 80 KB per match (S-034), so a recording is ~10^3–10^4 times larger.

### 4e.2 What information the model actually needs (our reasoning)
| Need | Why | Where it is on screen / in data | Cost to supply |
|---|---|---|---|
| **Who is where** (all 10 champions) | decides alone / outnumbered / grouped | **Minimap** (data gives positions only once a minute and at kills) | small crop, highest value per pixel |
| **State of my champion** (health, mana, cooldowns, level, items, summoner spells) | explains engaging at low health, skills unavailable | **Bottom HUD strip** | small crop; also readable by OpenCV/OCR ([R123] reads HP bars this way) |
| **Who is fighting whom** (enemy/ally health bars, abilities on screen) | defines fight start and who was targeted | Centre of the screen | needs reasonable resolution |
| **Direction and sequence over time** (engaging or retreating, order of ability exchanges) | one frame cannot show motion | several consecutive frames | frame rate matters only inside fights; VLMs are weak at temporal grounding ([R115]) and a 3×3 mosaic loses resolution ([R119]) |
| **Game clock, gold, items, levels, who died when** | context | **Riot data** — supply as text, do **not** make the VLM read it | free |
Consequence: the model does **not** need the full 1080p screen at a uniform rate. It needs (a) low-rate coverage of the whole match, (b) higher-rate coverage inside candidate fight windows, (c) crops of the minimap and HUD instead of full frames, and (d) everything numeric from the data.

### 4e.3 Ways to shrink the problem (PROPOSED ladder; thresholds to be set only after experiments)
1. **Record the match once as low-bitrate video** (store locally; delete after the report, which also helps consent/privacy). Do not store every frame.
2. **Extract frames on demand** from the video, in memory, only for what the model is asked to look at.
3. **Tiered sampling:** sparse scan of the whole match; dense sampling only in candidate windows; no fixed numbers yet. Illustration only: 353 scan frames + 10 windows × 30 s × 2 fps = 600 frames ≈ 950 frames per match.
4. **Crops and downscaling:** minimap and HUD crops at native resolution, full frame downscaled. Tokens per image depend on resolution settings of the model (the Qwen3-VL card describes "enhanced spatial and video dynamics comprehension" but we did not find a token-per-image figure; **unverified**).
5. **Use classical CV where it can do the job** (HUD values, clock) and keep the VLM for judgement-like questions.
6. **Keep the closed-question format and "cannot tell"** so errors can be counted.

### 4e.4 Experiments needed before any threshold or design is fixed (not done)
- E1: record one real match at 3 settings and measure true file sizes (replaces the assumptions above).
- E2: measure seconds per frame and VRAM for Gemma 4 E4B and Qwen3-VL-8B at 3 resolutions.
- E3: hand-label fight windows on a few games; compare data anchors, motion energy and VLM triage for finding fight starts.
- E4: closed-question accuracy against the timeline wherever it overlaps (kill positions, champions on screen).
- E5: whether a crop (minimap/HUD) gives the same answers as the full frame.

## 5. Sources
- Wang & Yoshinaga 2025 — https://aclanthology.org/2025.findings-ijcnlp.112/
- Varghese 2026 — https://arxiv.org/abs/2608.14016
- GameplayQA — https://arxiv.org/abs/2603.24329
- GameVerse — https://huggingface.co/papers/2603.06656
- See, Symbolize, Act — https://arxiv.org/abs/2603.11601
- Can VLMs Reason Robustly? — https://arxiv.org/abs/2603.23867
- Can LLMs Follow Simple Rules? — https://arxiv.org/abs/2311.04235
- PandaScore minimap blog — https://www.pandascore.co/blog/league-of-legends-getting-champion-coordinates-from-the-minimap-using-deep-learning
- GamerXSociety/Gemini coach — https://discuss.google.dev/t/building-a-real-time-ai-powered-gaming-coach-with-google-gemini-s-multimodal-capabilities/365014
