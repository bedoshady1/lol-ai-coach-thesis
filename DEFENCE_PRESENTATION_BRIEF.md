# Defence Presentation Brief — for the Claude session that builds the slides

**Written for:** a Claude session that will build the thesis-defence slide deck, with no prior context.
**Student:** Abdelrhman Shady, German International University (GIU), Cairo, CS/Data Science. **Supervisors:** dr Amal Abdelkarim, dr Youmna (titles/surname unverified).
**Thesis:** *Enhancing Gaming Experience Through AI Coaching* (game: League of Legends).
**Brief date:** 2026-10-22, **updated 2026-10-24** (vision layer D-010 added, see §4, §5, §7b, §9). **Stage of the project: proposal / prototype stage. NO user study has been run, NO experience results exist, and NO vision-layer experiment has been run yet.**

---

## 0. Rules for the slide builder (from the owner — non-negotiable)

1. **Never present a planned thing as a result.** Every number below carries a source ID (`R..`, `S..`) or is marked as observed in our own data (`V-OBS`) or our own calculation (`V-CALC`).
2. Anything labelled **PROPOSED** is our design choice, not a finding.
3. Do not quote numbers from papers other than the ones listed here. Full registry and verification levels: `CLAUDE.md` §14.
4. **Do not claim the coach "improves player experience".** That is the hypothesis the study will test. Prior work found mixed results (see slide 5).
5. Honest-limitations slide is required (section 9).
6. Full project memory with every source: `CLAUDE.md` (read §24 first, then §28 and §4 S-032 → S-036).

---

## 1. One-sentence pitch

> A post-match League of Legends coach that reads a player's real match data from Riot's API, finds data-grounded moments (CS, deaths, fights, objectives, item builds), and has a **local, free LLM** write encouraging, actionable feedback — where **every number is checked against the data before the player sees it** — to be evaluated on **player experience** with validated questionnaires.

## 2. Why this topic (motivation)

- LoL is a huge, high-frustration team game; novices struggle to know what to improve (esports learner challenges: team collaboration, knowing what to do next, monitoring state, tracking mastery — R09, via R03).
- Commercial "AI coaches" exist (Baron Buff, Hakko AI, Questie AI, LoL Sensei, Scoutr.gg, iTero.gg; fetched S-006, `V-OFF`), but **none publishes any effectiveness or player-experience evidence** (our reading of their public pages).
- The thesis is therefore **not "the first AI coach"** (it is not). It is a coach whose effect on **player experience** is measured honestly, null results included.

## 3. Research gap (stated carefully)

"No work found that combines (a) Riot-API post-game data, (b) LLM-generated personalised coaching text, and (c) a measured effect on player experience with validated instruments." This is "not found in our searches", **not** "does not exist"; the formal database search (ACM DL/IEEE/Scopus) is still owed.

Closest prior work (use these as the related-work slide):

| Work | What it did | Result / limit | Level |
|---|---|---|---|
| **R03** LeagueBot (Lee, Cho, Yoo 2026) | Live voice LLM companion for LoL, N=33 novices, within-subjects | Challenge ↓ (p=.002/.003), tension ↓ (3.61 vs 4.08, p=.043, d=.37); **enjoyment unchanged (5.21 vs 5.13, p=.724)**; win rate/KDA n.s.; hallucinated items, >5 s latency, unsolicited speech disruptive; 48% valued encouragement | `V-FULL` |
| **R37** Koliçi (2026, MSc thesis, Utrecht) | DQN + Claude explains item choices (Sion top, 1v1 vs bot), N=54 within-subjects, GEQ | Negative affect 2.4→2.0 (p=.008), competence 2.4→3.1; **significant order effect** (p<.001); no encouragement component | `V-FULL` |
| **R07** Rijnders et al. 2022 | LoL live-feedback visualisations, N=13, UEQ | Positive but authors refuse significance claims; no LLM | `V-FULL` |
| **R11** LoL-MDC (Kim, Lee, Park 2025) | Compacts Match-V5 JSON for LLMs: 75,849 → 1,591 tokens | Qualitative eval on 5 matches; hallucination not quantified | `V-FULL` |
| **R01** Hojaji et al. 2025 / **R02** Junior & Campelo 2023 | Outcome prediction on Riot data (97.4% retrospective; 62–85% by elapsed time) | Prediction only; no coaching or players | `V-FULL` |

Our differentiation (PROPOSED framing): post-match + data-grounded team context + encouragement layer, full real matches, validated PX instruments, report nulls.

## 4. Scope (current, owner decisions D-008/D-009, 2026-10-13; D-021, 2026-11-16)

- **Committed:** post-match coaching (advice + encouragement + *data-grounded team context*).
- **Out of scope (D-021, owner, 2026-11-16):** in-game encouragement (was committed by D-009: sparse text on the Live Client Data API, needing Riot third-party approval).
- **Stretch:** pre-match champion-select recommender (LCU, highest policy risk), in-game itemization (R37 already covers it).
- **Primary outcome:** player experience (enjoyment, frustration, tension, competence). Win rate/KDA are secondary/exploratory only (D-005).
- **"Bad team" comments** become *data-grounded team context*: each statement cites a Match-V5 field and is paired with a self-focused actionable point (D-008).
- **Also committed (D-010, owner, 2026-10-22):** a **consent-based gameplay keyframe capture + computer-vision (VLM) layer**: after a match the coach shows the player the key moments with frames from their own gameplay and explains what happened and what to try. Design is PROPOSED; see §7b.
- **Note for the slide builder:** the actually *built* prototype covers **post-match, data-only coaching**. **The vision layer is committed but NOT built (and since S-043 it is the last, optional step); in-game encouragement is out of scope (D-021).**

## 5. System / pipeline (what exists vs planned)

| Stage | What it does | Status |
|---|---|---|
| 1 Data collection (`collector/`) | Riot league-v4 → PUUIDs → match-v5 + timeline, rate-limited, resumable, 8 rank groups | **Built and run** — Dataset v1 complete |
| 2 Signal extraction (`demo/analyze.py`, `items.py`) | Lane CS/gold @10/15, team-gold lead, deaths (alone/near objectives), team fights, objective participation, item/boots/resist/anti-heal checks | **Built** |
| 3 Rule engine (`demo/engine.py`, `baselines.json`) | Rules fire only if player is in worse/better quarter vs same **champion×role** baseline from the 20k matches | **Built** (in-match description rules still hand-set) |
| 4 LLM writer (`demo/coach.py`, `llm.py`) | Local Qwen3-8B via Ollama writes JSON report; every entry cites a finding id | **Built** |
| 5 Grounding gate | Every number must appear in the cited finding; names checked against match vocabulary; banned blame phrases; length/coverage limits; ≤2 retries then fallback to templated text | **Built**, 14 unit tests |
| 6 Live demo app (`demo/app.py`, localhost:8800) | Riot ID → fetch games → analysis → AI report with hoverable numbers | **Built, tested on owner's account** |
| 7 In-game encouragement | Live Client API | **Out of scope (D-021, 2026-11-16)**; never built |
| 7b Vision layer (D-010): consent-based capture, moment selection, VLM as a sensor | Replay/recording + local VLM; rules reason over the VLM's answers | **Not built; design + first experiments planned (§7b)** |
| 8 User study | Counterbalanced within-subjects, GEQ/IMI etc. | **Not run** (ethics, recruitment, instrument choice open) |

Design principle (our reasoning): **code computes the numbers; the LLM only phrases them.** Supporting evidence: structured JSON input cut LLM factual errors 65–69% in sports summaries (R25, `V-ABS`).

## 6. Data (Dataset v1) — all `V-OBS`, our own collection

- **20,000 usable ranked-solo matches**, each with match + timeline (100% timeline availability), euw1.
- **2,500 per rank group**: Iron, Bronze, Silver, Gold, Platinum, Emerald, Diamond, Master+.
- Patches 16.14–16.20; games 2026-07-17 → 2026-10-16; median length 29.4 min; 1.53 GB gzip; 48,430 API calls; 3.2% of sampled games skipped by filters.
- Full integrity check: 20,000 unique ids, 0 unreadable files, 0 mismatches, 10 participants each.
- Riot API facts observed (not from docs): dev-key limits 20/s and 100/2 min; league entries expose PUUID; timeline frames are 60 s; Match-V5 participants have **ping counts but no chat text**; no timestamps/locations for pings.
- Caveats: sampling is random players × 5 recent games (not a census); files contain player identifiers → private, never published; rank label = rank of the sampled player.

## 7. Results we actually have (technical, NOT experience results)

1. **Pipeline robustness:** 1,500 random matches → 99.9% processed (1 failure: no same-role lane opponent), 0.04 s per match.
2. **LLM choice — no fine-tuning needed (PROPOSED decision, tested):** stock Qwen3-8B (no tuning), 200 random matches, with data-driven rules and 3 gate fixes: first-attempt gate pass **182/200 (91.0%)**, after retries **197/200 (98.5%)**, numbers verified **6,849/6,862 (99.81%)**, invented names **0/778**; ~10 s per report on an RTX 3070 8 GB. Our own decision rule (≥98% numbers verified, ≤2% unsupported names) is met. **Caveats:** thresholds are our choice; one model only; the 84%→91% improvement is not attributable to the rules alone (3 gate fixes were made too). Files: `research/results_summary_2026-10-20.md`, `research/llm_eval/`.
3. **Rule validity (associations only, champion×role fixed, better−worse quartile, win-rate points):** CS@10 +11.4; first item +15.4; completed items by min 20 +17.5; resist match +13.7; supports' control wards +9.5; boots +2.9; anti-heal vs high enemy healing +3.5 (CI 1.8–5.2). **These are associations, and item metrics partly track gold (winners earn more) so they overstate effects — never say "doing X wins games".** File: `research/rule_validity_2026-10-20.md`.
4. **Example outputs:** `examples/` (two AI reports on the owner's games, both passed the gate first try; one 3-game rule-based page). `demo/index.html` is the static 3-game demo.
5. **Free-LLM landscape (S-035):** options that fit 8 GB GPU: Gemma 4 E4B, Qwen3-8B, Granite 4.2 8B; Vectara hallucination leaderboard shows newer/bigger is not more faithful (Qwen3-8B 4.8%, Gemma 4 31B 7.4%; proxy task only). Details: `research/llm_selection_2026-10-16.md`. Only Qwen3-8B was actually tested.

## 7b. Vision layer (D-010) — committed, PROPOSED design, nothing built or tested

Full detail and sources: `research/vision_and_rulebook_review_2026-10-22.md` (§1–§4e), `CLAUDE.md` S-037–S-039.

**Idea (present as planned):** show the player the key moments of their match with frames from their own gameplay, plus hedged coaching ("possible contributing factors"), using a local vision-language model (VLM) as a *sensor* and the existing rules + LLM + grounding gate for the rest.

**Architecture (PROPOSED, our reasoning):**
- **Rules stay as code** and do the reasoning. The **VLM answers closed-vocabulary questions** about chosen frames (e.g. is an ally visible? yes / no / can't tell); its answers become new facts for the rules; the **LLM only phrases**; the **grounding gate also checks visual claims**. This is a *neuro-symbolic* pipeline, not a "reasoning LM".
- **Moment selection is not rules alone** (owner, 2026-10-23): Match-V5 has exact times for kills/deaths/objectives but **no "fight started" event** and positions only once a minute. So selection = **data anchors + backward-extended windows + visual triage + a sparse whole-match scan**. How well this finds true fight starts is **unknown**.
- **Coaching wording:** "possible contributing factors", each tagged data-backed (items vs damage taken, alone / no allies near, vision, level/gold state — already computed), frame-backed (skills on cooldown, health when engaging — untested), or unknown. **Per-cast skill timing is not in Match-V5.** "Winnable?" cannot be proven; a win-probability estimate from the 20k matches is a proposed proxy (not built). Never say "you died because".

**Evidence from the literature (all abstract-level or owner-supplied full text; none measures a coach's effect on players):**
- Closest LoL precedent: Wang & Yoshinaga 2025 (screenshot + JSON → commentary dataset, abstract only) [R114].
- VLMs misperceive game state and mis-attribute actions: GameplayQA [R115], video narration paper [R119]; symbolic grounding helps only when extraction is reliable [R116]; fine-tuned VLMs failed under perception shift while exact rules over VLM-recognised concepts did better on simple tasks [R118]; untuned LLMs break even simple rules [R117].
- Two papers the owner supplied, read in full: Hades tutor (VLM → structured list + game save data + RAG; qualitative case studies only; hallucination where its knowledge source was thin) [R122]; GameSense (a gameplay agent, not a coach; OpenCV reads health bars; model-invented modules worked worse than fixed ones) [R123].
- **No study found that gives VLM-based coaching to players and measures experience.**

**What the model needs to represent a fight (our reasoning):** minimap (who is where), bottom HUD strip (health/cooldowns/level), centre of the screen (who fights whom), a few consecutive frames inside fights (direction/sequence), and everything numeric from the Riot data as text.

**Size of a recording (`V-CALC`; median match 29.4 min = 1,764 s; JPEG sizes and video bitrates are ASSUMPTIONS, not measured):** raw 1080p 30 fps ≈ 329 GB; JPEG 1 frame/5 s ≈ 70–141 MB; JPEG 1 fps ≈ 353–706 MB; H.264 video at 1 / 3 / 6 Mbps ≈ 0.22 / 0.66 / 1.32 GB. Plan: record once at low bitrate, extract frames on demand, tiered sampling, crops of minimap/HUD, classical image code for HUD values, delete the recording after the report.

**Setup facts (`V-OFF`/`V-OBS`):** a League replay is a `.rofl` file re-simulated by the client and playable only on its own patch; Riot's official **Replay API** (off by default) can seek, set the camera and **record video to a file**. The owner enabled it (`EnableReplayApi=1` in `game.cfg`, backup kept) and downloaded one replay (match `EUN1_4018767192`, patch 16.21, 36.5 min); its Match-V5 data and timeline were fetched. **No recording, size measurement or model test has been done yet.**

**Candidate local models (checked on Hugging Face/Ollama, untested by us):** Gemma 4 E4B-it (≈ 4.98 GB + 0.99 GB vision projector, 4-bit) and Qwen3-VL-8B-Instruct (≈ 5.03 GB + 1.16 GB). They fit our 8 GB GPU only when the game is closed (post-match use).

**Planned experiments (none run; thresholds deliberately NOT set until after them, owner decision):** E1 record the replay at 3 settings and measure true sizes; E2 seconds per frame and VRAM for the two models at 3 resolutions; E3 hand-labelled fight windows vs data anchors vs motion energy vs VLM triage; E4 closed-question accuracy against the timeline where it overlaps; E5 crops (minimap/HUD) vs full frames. **Fallback if the VLM is not accurate enough:** show the frame with data-only text and no visual claims.

**Open items:** Riot policy for screen-analysis tools (unchecked; registration is required for products serving players), consent/privacy wording and ethics approval, time alignment frame ↔ timeline, hardware load, effect on the 12-week plan.

## 8. Evaluation plan (PROPOSED — to present as *planned*)

- **Design:** within-subjects (tool vs no tool), counterbalanced, **test the order effect explicitly** (R37 found one, p<.001); more than one match per condition if possible; effect sizes + 95% CIs; report nulls.
- **Instruments (final choice open, OQ-20):** GEQ (Negative Affect, Positive Affect, Competence, Tension, Challenge; Post-game module) for comparability with R37; IMI interest/enjoyment + pressure/tension for comparability with R03; SUS secondary; optional PXI Mastery/Autonomy or BANGS (frustration as a first-class construct). Acronym trap: **Game *Experience* Questionnaire (GEQ) ≠ Game *Engagement* Questionnaire**.
- **Honest hypothesis framing:** encouragement raising *enjoyment* is a hypothesis; R03 found tension ↓ but no enjoyment change. Evidence that positive feedback raises perceived competence/autonomy comes from lab studies (R78 N=157; R79 N=45), not competitive-game coaching.
- **Linking:** questionnaire right after each match; link to Match-V5 id via consent; process metrics (latency, messages) from tool logs.
- **Constraints:** closed cohort (personal Riot key forbids public/beta use); ethics approval and recruitment not yet started.

## 9. Limitations & risks (must appear on a slide)

- No user study yet; **no claim about experience improvement.**
- Rules/thresholds were written by us (not from Riot, coaches or a paper) and are not validated against coach judgement; advice is general game knowledge shown as suggestions.
- Grounding gate checks numbers, names and phrases — **not tone or advice quality.**
- Baselines pool all ranks; demo doesn't know the player's rank. Within-lane comparisons only.
- Riot policy: post-match is lowest risk; in-game/pre-match need Riot approval (review up to ~3 weeks, S17). Our "highlight, don't dictate" reading of the policy is not Riot's ruling.
- Riot API only exposes 1-minute positions; mechanical skill, chat text not available.
- Literature: formal systematic review owed; [R33] Kim et al. 2021 (playstyle coaching via video processing) is still unread and could narrow the gap.
- **Vision layer:** committed but untested. VLM accuracy on League screens, fight-start detection, frame/timeline alignment and the frame budget are all unknown; counterfactual advice ("how to win") cannot be verified; screen capture raises privacy/consent and Riot-policy questions that are not yet resolved.
- **AI-use declaration conflict:** the thesis title page certifies AI was used only for language refinement, while this project used AI heavily (OQ-19a). **Owner must resolve this with the supervisors before the defence; do NOT put wording about it on a slide without asking the owner.**

## 10. Timeline / status snapshot

Done: topic research and gap analysis; Riot API probing (S-032); Dataset v1 (S-034); prototype + grounding gate + LLM eval (S-033–S-036); Overleaf thesis draft pushed (S-030; follows older D-008 scope — needs update for D-009).
Remaining: instrument decision; ethics + recruitment; Riot approval (if in-game part kept); user study; analysis; final thesis text; formal review. (Calendar/deadlines from GIU are unknown — OQ-1; do not invent dates.)

## 11. Suggested slide outline (~15–18 slides, 15–20 min)

*(2026-10-24: add 1–2 slides for the **vision layer** after slide 12 — "moments with frames: data anchors + visual triage, VLM as a sensor" and "what is planned / what we will measure first (E1–E5)"; label them **planned, not built**. Add vision-model accuracy and recording size to the Q&A backup slides.)*

1. Title · 2. Motivation (frustration, novices) · 3. The idea in one picture · 4. Existing products: lots of AI coaches, zero published evidence · 5. Closest research (R03, R37 table) · 6. Gap & research questions · 7. Scope (committed vs stretch) · 8. Pipeline diagram (code computes, LLM phrases, gate checks) · 9. Riot data & policy (what API gives / doesn't) · 10. Dataset v1 (20k matches, rank balance chart) · 11. Signals & rules (champion×role baselines) · 12. Grounding gate (how fabricated numbers are blocked) · 13. Why no fine-tuning (200-match result) · 14. Live demo / example report screenshot · 15. Evaluation design & instruments · 16. Limitations · 17. Timeline & next steps · 18. Q&A backup (rule-validity table, LLM landscape, policy details).

Likely examiner questions to prepare backup slides for: *Why not fine-tune? Is encouragement proven to help? How do you prevent hallucinations? What about Riot's policy? How do you know rules are good? Why League? Sample size / power? Why Qwen3-8B?* (answers are in sections 5–9).

## 12. Where the evidence lives (files for the slide builder)

| Need | File |
|---|---|
| Everything, with verification levels | `CLAUDE.md` (§24 scope/gap; §28 PX literature; §4 S-032…S-036; §14 references) |
| Overview of repo | `README.md` |
| LLM results | `research/results_summary_2026-10-20.md`, `research/llm_eval/*.jsonl` |
| Rule validity | `research/rule_validity_2026-10-20.md` |
| LLM landscape | `research/llm_selection_2026-10-16.md` |
| Vision layer: prior work, rulebook-LLM review, difficulty, size, what the model needs | `research/vision_and_rulebook_review_2026-10-22.md` |
| Example reports (visuals for screenshots) | `examples/*.html`, `demo/index.html` |
| Dataset quality | `dataset/quality_report.md` (local, not in git; contains no identifiers) |
| Live demo | `python demo/app.py` → http://127.0.0.1:8800 (needs Ollama + Qwen3-8B; Riot lookup needs a fresh 24 h key in `.riot_key`) |

**Privacy:** never put player identifiers (Riot IDs, PUUIDs), the API key, or raw dataset files on a slide. Champion names and match ids from the examples are fine.
