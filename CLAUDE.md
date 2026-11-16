# CLAUDE.md — Bachelor Project Memory

**Project:** Enhancing Gaming Experience Through AI Coaching (game: League of Legends) — thesis title confirmed on the Overleaf title page, per a separate Claude session's report (S-012)
**Owner:** Bedo (Abdelrahman/Abdelrhman Shady) · German International University (GIU), Cairo — Year 3 CS/Data Science, expected grad. 2027
**Supervisors:** Amal Abdelkarim, Youmna — named on the Overleaf title page. **Now confirmed directly (S-027, `V-OVL`):** the live `bachelor.tex` has `\supervisorOne = dr Amal Abdelkarim`, `\supervisorTwo = dr Youmna` (the `dr` prefix comes from the template; correctness of the titles and Youmna's surname still unverified). **Partially resolves OQ-1** — full names/titles and the calendar/deadlines part of OQ-1 still open.
**File created:** 2026-09-19 (Session S-001) · **Last updated:** 2026-11-16 (S-044 — D-021: in-game encouragement out of scope; owner's marks on v4 batch 1 applied on the Mac: facts fix for teammates near your death, new per-fight damage fact, good-fight advice rule, items 1, 2, 4, 6, 9 rewritten; item 5 waits for a resheet on the PC) · previously 2026-11-11 (S-043 continued — v2 fight-note experiment finished with verdict DROP after the owner's blind read, facts v3 built from the owner's feedback, the 200 training notes being rewritten for them; see the 'STATE 2026-11-11' paragraph at the end of S-043) · previously 2026-11-07 (S-043 — **direction change, work IN PROGRESS**: the main system is again rules in code + a fine-tuned LLM + a gate; fight notes with clips; an untuned VLM last; design, Plan 1 built and reviewed, day-1 model checks running; see S-043 and D-018) · previously 2026-10-24 (S-042 — measured-proof plan for the vision layer written and approved, `EXECUTION_VLM_PLAN.md`, D-017; nothing built; S-041 — Mac clone pulled GitHub; the Mac's unpushed design commit was rebased on top and its clashing IDs renumbered, see S-041; S-037–S-039 — defence brief, vision layer committed as D-010, VLM/rulebook review, replay setup; S-040, 2026-10-20 — design agreed for a per-patch rulebook, higher-rank lessons, champion picks and a self-distilled fine-tuned coach; nothing built; see the spec below; S-030 — the S-029 draft was PUSHED into the live Overleaf project and compiled, see S-030; S-029 — attempt to fill the Overleaf template: full draft written and compile-tested locally, push to Overleaf blocked by a permission check, see S-029 and §29; S-028 — Scholar literature review on player-experience enhancement and measurement, §28; S-027 — Overleaf thesis template fully scanned in §27, adds OQ-19; S-024/S-025/S-026 — other session: D-009 in-game encouragement committed, PX instrument survey, metrics; S-023 — post-match committed, D-008; S-022 — owner's 4-part scope D-007; [R37] Koliçi read in full) · previously 2026-10-07 (S-021 — owner provided a real 24h dev key; this sandbox cannot reach Riot's API under any circumstance; the probe must run on the owner's machine)
**Status:** Phase 0 — research + API feasibility + planning, with a working prototype pipeline (Dataset v1 collected, report coach with grounding gate, and since S-043 a fight-note pipeline with its own gate). **No user-study or player-experience result exists yet.** Model checks and the tuned-vs-stock comparison are not finished (see the live status in S-043). D-004 (game choice: League of Legends) is now treated as permanently closed per §24.
**→ Current direction and LIVE STATUS (2026-11-07)? Read S-043 in §4 first, then `docs/superpowers/specs/2026-11-07-finetuned-coach-fight-notes-design.md` (decisions N1–N10 = D-018) and `docs/superpowers/plans/2026-11-07-fight-brief-note-and-model-checks.md` (Plan 1 of 5).** Work is on the git branch `fight-notes-week` (not merged, not pushed). This supersedes the VLM-first emphasis of D-010/D-017 and the older `NEXT_STEPS.md`.
**→ Whole-system diagram (S-044, private artifact): https://claude.ai/artifact/67NZKSEFxsV2XqrhFAdCy1** — source `docs/system_map/coach_system_map.html`. To update it from another session: Artifact tool `action: "read"` with that URL, edit the source file, publish with the same `url` (a publish without `url` makes a new link).
**→ Thesis LaTeX copy: `thesis_latex/`** (S-044; read its README: Overleaf stays the main copy, sync by Download → Source zip; empty until the first download).
**→ Editing the Overleaf thesis? Read §27 first** (full file map, placeholders, quirks, editing method, and the AI-declaration constraint in §27.7).
**→ Player-experience literature (how PX is measured / enhanced, instrument candidates, gaps): §28 (S-028).** Treat every `V-SNIP` entry among [R59]–[R111] as a lead only.
**→ (S-043: the 2026-11-07 spec and plan extend and in places replace this line; read them first.) Building the rulebook / champion picks / fine-tuned coach? Read `docs/superpowers/specs/2026-10-20-rulebook-picks-finetune-design.md` first** (decisions D-011–D-016, S-040). Dataset, Ollama and Qwen3-8B live on the owner's Windows PC, not on the Mac clone. **Note (S-041): the spec predates the 200-match/Option C results; see OQ-23 before acting on D-011.**
**→ (S-043: the vision layer is now the LAST, optional step and no longer the main tool, D-018.) Vision layer (D-010, committed, nothing built)? Read `research/vision_and_rulebook_review_2026-10-22.md` and S-037–S-039.** Slide-building session? Read `DEFENCE_PRESENTATION_BRIEF.md`.
**→ (S-043: `NEXT_STEPS.md` is partly out of date, its main task is no longer the vision proof; read S-043 first.) Resuming on the PC after the Mac session? Read `NEXT_STEPS.md` first** (handoff written at the end of S-042: what to pull, what expires, task order, open owner decisions, next free IDs).
**→ Building or running the vision proof? Read `EXECUTION_VLM_PLAN.md`** (Part 1 = approved design, decisions V1–V6 / D-017; Part 2 = 18 implementation tasks with code and tests; Results log at the top of Part 2). Recording needs the owner's PC with League; 16.21 replays stop working when 16.22 arrives.
**→ New/resuming session: read §24 first**, then §23 for the research-pool summary behind it. §1–§22 are the full session-by-session research trail that supports both; do not delete or skip them.

> **How to use this file.** Load it at the start of every session. It is the single source of truth for what we
> know, what we tried, what failed, and where each fact came from. **Append to it at the end of every session**
> (see §13). If something is not in this file, it has not been verified.

---

## 1. Working rules (from the owner — non-negotiable)

1. **Never assume results or skip any kind of work.** If something has not been observed or read, it is marked *unverified*.
2. **Every result must be backed by data**, especially anything coming from research papers (quote the number, the table/section, the dataset).
3. **Always cite the resources used.** Each fact carries a source ID (`[S..]` official/web, `[R..]` research) and a verification level (§2).
4. **Maintain this CLAUDE.md** as the project memory: research done, what we tried, what worked/failed, citations, documentation.

Operating consequences we apply: (a) numeric claims from a paper are only used if the paper was read at `V-FULL`
(or the number is in the abstract and flagged `V-ABS`); (b) our own calculations are labelled `V-CALC` with the arithmetic shown;
(c) proposals/targets that are *our* design choices are labelled **PROPOSED**, never presented as findings.

## 2. Verification levels (used on every fact)

| Code | Meaning |
|---|---|
| `V-OFF` | Official Riot page fetched in full this session |
| `V-FULL` | Paper full text read this session |
| `V-ABS` | Only abstract / search-result excerpt seen (full text blocked or not fetched) |
| `V-SEC` | Described by another source we read (not read directly) |
| `V-SNIP` | Search-result snippet only; page could not be fetched (e.g. X/Twitter blocks bots) |
| `V-COM` | Community/third-party documentation (not Riot-official) |
| `V-CALC` | Our own calculation from cited numbers |
| `V-OBS` | Observed in **our own** API probe (none yet — probe not run) |
| `V-OVL` | Read directly from the owner's live Overleaf project in the editor (S-027, §27); a snapshot — re-read before editing |
| `V-WEB` | (S-035) A **primary non-Riot page or public API fetched this session** (vendor page, leaderboard, Hugging Face API/cards, OpenRouter API). Stronger than `V-COM`/`V-SNIP`; still a snapshot of that day |

---

## 3. Project snapshot

| Item | Value | Status |
|---|---|---|
| Topic | Enhancing game experience through AI coaching | given by owner |
| Game | League of Legends (LoL) | given by owner — **final, D-004, §24** |
| Planned first steps | topic research → Riot public API data check → timeline → SMART objectives | given by owner |
| Supervisor / co-supervisor | ? | **OPEN (OQ-1)** |
| Official deadlines / semester calendar | ? | **OPEN (OQ-1)** |
| Solo or team | ? | **OPEN (OQ-2)** |
| Thesis template / required structure | GIU `book`-class LaTeX template on Overleaf: title page, acknowledgments, abstract, ToC, Introduction, Background, (more chapters), Conclusion, Appendix (acronyms + list of figures), References — scanned in full, §27 (`V-OVL`). Any *additional* GIU-mandated structure/page limits: unknown | Template **known**; GIU rules still **OPEN (OQ-1)** |
| Riot Developer Portal account / key | not yet confirmed | **OPEN (OQ-4)** |
| Compute available (GPU?) | ? | **OPEN (OQ-5)** |

---

## 4. Session log

### S-001 — 2026-09-19 — Research, Riot API check, timeline, SMART objectives

**Tasks given:** (1) research the topic, (2) check Riot's public API keys/data for LoL and whether the data can feed a model, (3) timeline, (4) SMART objectives, (5) create this file.

**What we did and how it went**

| # | Action | Result |
|---|---|---|
| 1 | Fetched Riot Developer Portal docs (portal, general policies, LoL docs/game policy, API index) | ✅ full text obtained `V-OFF` |
| 2 | Fetched Riot game-specific policy page | ✅ but it only links to the LoL docs page; header says *last updated Aug 21, 2026* `V-OFF` |
| 3 | Tried to fetch DevRel X/Twitter posts (policy change Aug 2025, Spectator-V5 deactivation Oct 2025) | ❌ blocked (robots). Used search-result snippets only → `V-SNIP`. **Owner should open these manually and confirm.** |
| 4 | Read in full: Hojaji 2025 [R01], Junior & Campelo 2023 [R02], Lee/Cho/Yoo 2026 LeagueBot [R03] | ✅ `V-FULL` |
| 5 | Tried full text of Zhou et al. 2021 (ACM DL) | ❌ bot-blocked. Abstract only via search → `V-ABS` [R04] |
| 6 | Tested whether the sandbox can call Riot API | ❌ blocked by sandbox egress proxy (`x-deny-reason: host_not_allowed` for `developer.riotgames.com` and `europe.api.riotgames.com`). **No live API call has been made by us.** |
| 7 | Wrote `riot_api_probe.py` so the owner can record real API behaviour | ✅ tested **against mocked responses only** (unit + happy path + 403 + 429 + input validation + key-not-leaked check). Not tested against the real API. |
| 8 | Drafted RQs, SMART objectives, timeline | ✅ drafts — need owner's real deadlines (OQ-1) |

**Open observation:** the API index page (fetched 2026-09-19) still lists `spectator-v5` [S05] although Riot DevRel announced its deactivation in Oct 2025 [S07, `V-SNIP`]. Status is therefore **unverified** — resolve with the probe or the portal.

---

### S-002 — 2026-09-19 — Question: "what is the verdict on the API probe if I want live coaching?"

| # | Action | Result |
|---|---|---|
| 1 | Checked what `riot_api_probe.py` covers | **Post-match endpoints only** (account-v1, match-v5, optional league-v4). It has not been run. **It cannot produce a verdict on live coaching.** |
| 2 | Searched for current live-data/overlay policy; fetched official FAQ [S17] | ✅ Vanguard FAQ + key/messaging facts obtained `V-OFF`. No newer live-overlay policy text found beyond §6.4. |
| 3 | Wrote and mock-tested `live_client_probe.py` | ✅ passes against a local mock only. **Not run against a real game client.** |
| 4 | Corrected CLAUDE.md: key review time (community "~2 wks" → official "up to 3 wks"); contacting Riot (portal messaging deprecated → support site) | ✅ |

**Verdict recorded (documentation-based, not observed):** see §6.5.

---

### S-004 — 2026-09-19 — Owner feedback on the proposal: reduce references, make SMART objectives visible, stretch timeline to 4 months

**Task given:** "reduce the references and I don't see the SMART objectives, also stretch the timeline to be 4 months not 3."

| # | Change | How |
|---|---|---|
| 1 | References 26 → **19** | Cut 4 weak/redundant citations: Watson et al. [R16] (redundant with Crafting Champions [R08] for coaching-practice context), Do et al. [R05] and Hodge et al. [R19] (both dropped from the prediction-landscape sentence — 2 strong, fully-read examples [R01, R02] make the point without them), Rijnders et al. [R07] (thin, dropped clause). Consolidated 4 separate Riot Developer Portal citations (docs/lol, docs/portal, policies/general, docs/faqs) into **one** merged reference, since they're the same source; no factual claim was removed, all now cite the merged entry. Verified afterward: every in-text `[n]` has a matching numbered reference and vice versa (19/19). |
| 2 | SMART objectives made explicit | Section heading changed to "3. Expected Results — SMART Objectives"; added a sentence spelling out what makes each row Specific/Measurable/Achievable/Relevant/Time-bound, tied to the actual table columns and to RQ1–RQ3/G1–G5. (The objectives themselves, O1–O9, already existed — S-003's proposal had the SMART *content* but never the SMART *label*, which is what the owner flagged.) |
| 3 | Timeline 12 weeks (3 months) → **16 weeks (4 months)** | Rebuilt the week-by-week table: added a 5th week to Month 1 (systematic review split across 2 weeks instead of 1; dataset now due Wk 5 not Wk 4) and a 4th month (Wk 13 ethics sign-off + recruitment as its own week; Wk 15 analysis split out from writing; Wk 16 kept as a dedicated consolidation/defense-prep/buffer week). Every objective's Due week re-checked against the row in the table whose Deliverable actually completes it (O1→Wk3, O2→Wk3, O3→Wk5, O4→Wk7, O5→Wk9, O6→Wk10, O7→Wk12, O8→Wk14, O9→Wk16) — caught and fixed one mismatch (O1 was left at the old Wk 2 by a script that errored before saving; found on the rendered PDF, not assumed correct). |
| 4 | QA | docx-js syntax check; Word validator passed; rendered to PDF (now 6 pp.) and visually inspected every page; cross-checked cited vs. listed reference numbers (19/19 match) and that weeks 1–16 all appear exactly once in the table. |
| 5 | Copy-edit fix (caught in S-005 while re-reading the rendered PDF, not assumed) | A stray semicolon left where the Do/Hodge clause was cut in change #1 joined two unrelated sentences ("...has elapsed; Coaching-oriented work is thinner."); corrected to a full stop. Re-rendered, still 6 pp. |

**Not changed by this request (still open, still tracked above):** scope decision D-001/D-002 (post-game default), the placeholders (supervisor, term, ethics process), the 30-week planning-level timeline in §10 of this file — that is a *different* artifact (our own working plan for research/API/CLAUDE.md upkeep) from the proposal document's now-16-week plan (the formal deliverable, structured like the owner's example); the two are not yet reconciled and don't have to be identical, but the owner should decide if they want them aligned.

---

### S-003 — 2026-09-19 — Write the thesis proposal (structure copied from an example proposal); find and verify references

**Task given:** "make a proposal and use some research papers for references, use google scholar and pull up some papers, follow this structure" (owner attached another student's proposal on an unrelated topic as the structure template: 1 Problem [scope, related work and gap, candidate gaps G1–Gn, research question] · 2 Solution Approach [staged pipeline + technology table] · 3 Expected Results [evaluation design + objectives table with measure and due week] · 4 Steps and Initial Time Plan [12-week table, risks, out of scope] · References).

| # | Action | Result |
|---|---|---|
| 1 | Google Scholar | ❌ **Could not be queried directly** (the fetch tool only opens URLs already present in results). Substitute: web search across publisher, arXiv, Crossref, ACM/Springer/AAAI/PMLR/NeurIPS pages; every reference below was checked against such a record. |
| 2 | Verified 14 additional references (sec. 5.3) | ✅ at abstract level or better; `V-` level per entry in §14 |
| 3 | Read LoL-MDC [R11] in full (was `V-ABS`, authors missing) | ✅ upgraded to `V-FULL`; authors Kim, J., Lee, W., Park, J. |
| 4 | Re-verified author lists for [R08] (via LeagueBot ref list + author page) and [R04] (Crossref) | ✅ [R04] = Nina Zhou, Matt Doerner, Lisa Ryan, Christopher Pierse (Electronic Arts), pp. 280–286; [R08] first author Hanbyeol Lee |
| 5 | Built proposal (docx-js), auto-numbered citations, 26/26 references cited, validator passed, rendered and inspected | ✅ |
| 6 | Removed from the proposal, on purpose | Spectator-V5 deactivation (only `V-SNIP`); "the API does not expose mechanical skill" (unverified until probe) — reworded to what [R01] documents |

**Design choices made in the proposal (owner to confirm):** scope A post-game (D-002); 12-week format copied from the template (supersedes the 30-week placeholder in §10 only if the real calendar confirms it); objectives renumbered O1–O9 (vs O0–O6 in §9); candidate LLM pair = one local open-weight model + one hosted model (Claude Sonnet 5 suggested, owner may choose another); numeric targets marked * are proposals, not findings.

---

### S-006 — 2026-09-27 — Systematic gap-check: has this already been done (papers + commercial products)?

**Task given:** "lets figure out the gap in all papers and ais done on league coaching to check if we could actually do it or if everything has already been done."

**Method:** two parallel searches — (a) academic literature beyond §5.1, (b) direct inspection of every commercial LoL "AI coach" product findable by search, fetched at `V-OFF` (marketing/product pages read in full this session) rather than inferred from names. Full query-by-query log kept in the scratch search log (see file note in §14); summary below. This is **search-engine-level due diligence for an internal go/no-go decision, not yet the formal O2 systematic-review protocol** (no ACM DL / IEEE Xplore / Scopus pass with inclusion-exclusion criteria has been run — still owed before the thesis can assert "no prior work does X").

**A. New academic reference investigated in full:**
- **[R30] SIDO Performance Model, arXiv:2403.04873** `V-ABS` (HTML full-text fetch was rate-limited/429 mid-session and not retried per tool instruction; abstract obtained via the `/abs/` endpoint instead) — Bayesian hierarchical regression peer-performance-rating model on Riot API solo-queue data. **Numeric output only (a rating number), no natural-language coaching text generated.** Relevant only as prior art for our *peer-benchmark* design component, not for the coaching-generation/evaluation component.
- **[R31] "Using Generative AI to Uncover What Drives Player Enjoyment", arXiv:2508.16596 / Springer** `V-ABS` — mines Steam/Meta Quest player *reviews* with a small language model (Phi-4) to find aggregate enjoyment drivers for developers. **Screened out**: not League of Legends, not individual coaching, not post-game feedback to a player.
- **[S25] AWS re:Invent 2025 "GenAI Game Coach"** (dev.to writeup) `V-OFF` — Sony engineer's reference architecture (Bedrock/Nova Pro + Rekognition/Transcribe/Comprehend) analysing **Destiny 2** video clips. **Screened out**: different game, an unpublished proof-of-concept/reference architecture (not a product, not a paper), explicitly **no validation study**. Cost/latency figures given ($0.90 / 5-min clip, ~10 min processing) but not relevant to LoL.

**B. Commercial "AI coach" product landscape — every entry below is from a page fetched in full this session (`V-OFF`) unless marked otherwise; none of them cite or link any independent/academic effectiveness evidence:**

| Product | Timing | Data source | NL/LLM feedback? | Validation evidence | Source |
|---|---|---|---|---|---|
| **Baron Buff** | Live + post-game | Riot official match data (stated explicitly) | Not stated whether LLM; site says "AI turns them into clear guidance" | None — site explicitly disclaims win-rate promises | [S21] `V-OFF` |
| **Hakko AI** | Live (primary) + post-match | **Screen capture** via proprietary VLM ("LynkSoul v1"), not Riot API | Yes — VLM-generated voice guidance | None (10M "registered users" claim, no study) | [S19] `V-OFF` |
| **iTero.gg** | Live + post-game | Unspecified ("match history and champion pool") | Not claimed | None (one anecdotal testimonial only) | [S20] `V-OFF` |
| **Questie AI** | Live | **Screen capture VLM**, explicitly "no API integration required" | Yes — GPT-5.4 / Claude Sonnet 4.6 / Gemini 3.1 Flash, voice chat | None (marketing metrics only: "50,000+ gamers", 4.8★) | [S22] `V-OFF` |
| **LoL Sensei** | Live | Riot API + client data (explicitly *not* screen capture, *not* code injection) | Yes — "advanced AI models…natural language explanations" | None; product is in **closed beta, awaiting Riot's review** | [S23] `V-OFF` |
| **Scoutr.gg** | Live | Hybrid: screen minimap reads (6 fps) + Riot **Live Client API** | Not claimed; local Piper TTS voice | None | [S26] `V-OFF` |
| **AICoach.GG** | Post-game (per meta-description only) | Unverified — page was JS-rendered, only metadata retrieved | Unverified | Unverified | [S18] `V-SNIP` (full content not obtained — flag for re-check) |
| **RiftCoach / STATUP.GG** | Unverified (marketing pages only, from S-003) | Unverified | Unverified | None | [S16] `V-SNIP`/`V-COM` (unchanged from S-003) |
| **SenpAI.GG** (2021, LoL/Valorant/TFT — historical) | Live + post-game | Stats/game-state, explicitly **not** LLM-generated ("not through LLM-generated coaching") | **No** | None mentioned | [S27] `V-OFF` (via TechCrunch) |
| **Mobalytics / Blitz.gg / Porofessor** (incumbents) | Pre-game / post-game only (no live coaching) | Riot API-derived stats | **No** — structured scores/heatmaps/timers, not generated language, confirmed per-product in a third-party comparison | None (not coaching products in our sense) | [S24] `V-OFF` |

**C. Reading of the table (our synthesis, not a quote from any one source):**
- Every LLM-based, natural-language commercial LoL coach we found (Questie AI, LoL Sensei, Hakko AI, arguably Baron Buff) is a **2024–2026 product**, confirming the earlier note in §5.1[R03] that this is a very recent wave — SenpAI.GG (2021) predates it and was explicitly *not* natural-language.
- **None** of the ten products/comparisons above has any linked user study, effectiveness evaluation, hallucination/grounding measurement, or player-experience instrument (CORGIS/IMI/SUS/SDT) — all evidence is either absent or purely anecdotal (single testimonials, unaudited "win rate" screenshots).
- **Split by data source**, which matters for our design and for Riot policy compliance: three products (Questie AI, Hakko AI, and partly iTero.gg/AICoach.GG) rely on **screen-capture VLMs**, sidestepping the Riot API and its policy limits entirely; two (LoL Sensei, Scoutr.gg) use the **Riot API/Live Client API directly**, same as our planned design; Baron Buff states official Riot match data without saying which endpoint.
- **Not resolved:** whether the screen-capture products' live "power-spike"-style callouts (e.g. Scoutr's gank calls, Hakko's minimap alerts) conflict with Riot's Aug 2025 policy tightening on dictated/power-spike notifications [S06, still `V-SNIP`] — none of them mention Riot policy compliance explicitly except iTero.gg ("Fully Riot Compliant", unexplained) and LoL Sensei ("awaiting Riot's review"). This is a real open question, not resolved either way; it does not change our own scope (post-game, D-002).

**D. Revised gap verdict — replaces §5.2 below.**

**E. Failure logged:** `WebFetch https://arxiv.org/html/2403.04873` returned HTTP 429 (rate-limited); per the tool's own instruction we did not retry it and used `arxiv.org/abs/2403.04873` instead (succeeded). Told to the owner in the chat reply for this session.

**Not done this session (owner to weigh whether needed before the systematic-review milestone, O2, Wk 3):** a formal database search (ACM DL/IEEE Xplore/Scopus) with documented inclusion/exclusion criteria; reading Action2Score (arXiv:2207.10297) and the eSports-extraction paper (arXiv:2407.11972) in full; re-fetching AICoach.GG through a renderer that executes JS.

---

### S-007 — 2026-09-30 — Route fork raised (League vs. Brawlhalla/CV); League gap re-confirmed

**Task given:** owner named two things to confirm going forward: (1) settle the gap and decide League vs. "CV with Brawlhalla" as the route, (2) once decided, a ~20-paper literature review on that route plus "enhancement of gaming experience through AI coaching" generally. Owner explicitly said to start with the League gap.

**Action:** re-confirmed the S-006 gap verdict (§5.2) against the current file — no new League/LoL research was re-run (nothing indicated the 2026-09-27 findings were stale after 3 days); the verdict was restated to the owner as-is, cited to [R01–R03, R30, S18–S27] as in S-006.

**Decision point opened, not resolved (D-004, OQ-11):** the owner introduced a second candidate route — a computer-vision/screen-capture-based coach for **Brawlhalla** — as an alternative to the League/Riot-API route every finding in this file to date has been built around. **No research has been done on Brawlhalla, on platform-fighter coaching, or on CV/screen-capture coaching approaches as a category** (the closest this file has is the *observation*, not investigation, that some LoL products — Questie AI, Hakko AI — already use screen-capture VLMs instead of the Riot API, §5.3-S006-B). Nothing here should be read as a gap analysis for the Brawlhalla/CV route; that is unresearched pending owner confirmation to proceed.

**Result:** League gap re-stated to owner in chat (not re-derived); Brawlhalla/CV route research not started this session, per the owner's own stated order of operations ("start by finding the gap... for league").

---

### S-013 — 2026-09-30 — Brawlhalla / fighting-game generalization scoping (new session, this file only attached)

**Task given:** owner asked to "look for options regarding ai coaching for brawlhalla or fighting games similar to it and if the model could be generalized to fighting games in general of the same style," then confirmed ("yes update with these findings") to save the results here.

**Action:** fresh Google Scholar searches (Chrome-connected) on Brawlhalla coaching/ML, fighting-game AI-coach/player-modeling, and platform-fighter data/replay analysis; one direct fetch of the official Brawlhalla Developer API docs; one search for existing open-source Melee/Slippi coaching tools (re-surfaced TheMAGI/[S33], already on record from §15/§20 — see correction below). Full detail, citations, and verification levels in new **§22**.

**Result:** confirmed (again, independently) that no Brawlhalla-specific coaching research exists and that Brawlhalla's public API exposes aggregate stats only, no match/replay data — same conclusion as §15, now re-verified against live docs. Added four genuinely new references, [R55]–[R58] (`V-ABS`), on fighting-game player-skill modeling and genre-general coaching-design frameworks. **Self-correction during write-up:** this session's search re-found TheMAGI and initially logged it as a new finding at `V-OBS` — caught before saving that it is already registered as **[S33]** at the stronger `V-OFF` level (§15.6/§20.4-20.5); fixed to cite [S33] rather than duplicate it, per rule 1. Verdict: the coaching *architecture* could plausibly generalize to a data-rich platform fighter (Melee/Slippi being the one current example, per [S33]), but not to Brawlhalla itself, which is blocked purely on data access, independent of any modeling question. **Does not reopen D-004** (League remains the decided target); opens a new open question, **OQ-15** (also logged in §11), on whether to discuss generalizability in the thesis's future-work section. See §22 for full findings and citations.

---

### S-014 — 2026-10-02 — Final scope & gap confirmed, player-experience-centered

**Task given:** owner confirmed, after reviewing the League-vs-Brawlhalla comparison laid out in chat: "okay then we are going with league lets solidate the exact scope and gap and our main focus should be on enhancing player experince." This both (a) permanently closes D-004 (no further reopening expected — this is the third time League has been confirmed: S-009, the merge in §21, and now here) and (b) formally corrects the gap-framing drift flagged earlier the same week (owner, 2026-09-30: "my focus is player experince not hallucinations").

**Action:** wrote new **§24**, the final, consolidated scope-and-gap statement, which supersedes §23.2's hallucination-weighted phrasing without deleting it (rule 1 — the superseded framing stays on record, marked). **Error logged and corrected in the same session:** an initial `project_write` call to save this section accidentally replaced the entire document with a placeholder string instead of the full content; caught immediately via the write tool's own confirmation and by re-checking, and fixed by rewriting the complete file (this version) in the next call. No data was permanently lost — the full pre-error content was still held in the session's own context from an earlier full read and was restored verbatim here. Flagging this plainly per rule 1 rather than silently correcting it.

**Result:** see §24 for the full final scope and gap. Summary: League of Legends, post-game, Riot-API-grounded, LLM-generated coaching, with **player experience** (enjoyment/frustration/tension/challenge via validated instruments) as the primary measured outcome and win-rate/KDA as secondary only. Gap claim stands but is explicitly flagged not-airtight until [R37] Koliçi and [R33] Kim et al. are read at `V-FULL`.

---

### S-015 — 2026-10-03 — Attempted full reads of [R37]/[R33]; proposal docx revised to match §24

**Task given:** owner asked to (1) read both [R37] Koliçi and [R33] Kim et al. in full, then (2) start revising the proposal docx and (3) start work on the Overleaf template, in the same message.

**Action on [R33] Kim et al.:** tried, in order: Springer article page (429, told not to retry), ResearchGate (429), Crossref API (429), Semantic Scholar Graph API (429), ProQuest openview PDF link (403), web.archive.org mirror of the Springer page (`SITE_BLOCKED` — a policy block, not a rate limit, so not retried). **Full text still not obtained.** One partial gain: fetched the arXiv HTML of the scoping review that cites this paper (arxiv.org/html/2409.19180v3, works — same route that worked in S-010) and pulled the **exact reference-list entry**, which resolves the author-list ambiguity flagged in §21.2: **S. Kim, D. Kim, H. Ahn, and B. Ahn, "Implementation of user playstyle coaching using video processing and statistical methods in league of legends," *Multimedia Tools and Applications*, vol. 80, no. 26–27, pp. 34189–34201, 2021.** This confirms the "Kim, Kim, Ahn, Ahn" author list from the other session's merge (§21.2) over the dblp "Shinyoung Kim" lead, and adds the volume/issue/page range that was previously missing. **Still `V-SEC` (via the scoping review's reference list, not the paper itself) — not upgraded to `V-ABS` or `V-FULL`.**

**Action on [R37] Koliçi:** ran eight distinct WebSearch queries — the claimed exact title, author-name variants (Koliçi, Kolici, Kolitsi), "itemization AI assistant League of Legends frustration thesis," "Utrecht University" + topic terms, and a site-scoped search against studenttheses.uu.nl. **Zero relevant results returned across all eight queries** — not even a snippet or an indirect mention, which is a materially different (and worse) outcome than [R33], where at least a secondary citation exists. Also tried fetching the Utrecht University student-theses repository search page directly — 403. **This reference could not be independently located or verified in this session by any means available.** This does not mean it does not exist — the other session that reported it (§21.3) had genuine Google Scholar access this session does not have, and a recent, narrow-topic MSc thesis is exactly the kind of source general web search under-indexes — but per rule 1 this must be stated plainly rather than treated as confirmed: **[R37]'s existence rests entirely on one other session's unverified report, with no independent corroboration found.**

**Decision on how to proceed:** rather than block the owner's other two requests on an external dependency (getting these two papers), moved ahead on the proposal docx and flagged the Overleaf-access gap, per the owner's explicit "then let's start on..." instruction — consistent with working rule 1 (do the work that can be done, mark plainly what's still open) rather than stalling.

**Action on the proposal docx:** read the actual current file (`/mnt/user-data/outputs/Thesis_Proposal_LoL_AI_Coaching.docx`, confirmed present in the container from the prior session, not reconstructed from this file's description of it) with pandoc, then edited `word/document.xml` directly (unzip → edit → merge_runs confirmed already clean → rezip), applying the §24/D-005 reframing:
1. **Related work paragraph:** removed "a measured grounding/hallucination rate" from the list of things no commercial product publishes (grounding is no longer framed as a co-equal novelty axis); added two sentences naming [R07] Rijnders et al. as the closest published player-evaluated LoL companion study (N=13, UEQ, explicitly non-statistical) — **this reference was missing from the proposal entirely before this session**, despite being `V-FULL` in this file since S-011.
2. **Gap-framing sentence:** rewritten to state explicitly that the thesis's contribution is centered on measured player-experience effect, that leakage-safe modelling (G1/G2/G5) and statement-level grounding (G3) are "necessary engineering preconditions," not separate novelty claims, and that the measured experience effect — not the coach's existence, not its grounding rate — is the gap targeted.
3. **G3 relabelled** "Grounding and provenance (a precondition, not the contribution)" with a added closing clause stating it is QA for G4's study, not a novelty claim.
4. **G4 relabelled** "Experience outcome — the thesis's primary target," with [R07] added as a second null/non-validated comparator alongside LeagueBot [R03/ref 8], and an added clause naming confirming/closing this gap as the systematic review's (O2) first job.
5. **O2 table cell** (systematic review objective) now names, without asserting unverified facts about them, that two specific candidates — an MSc thesis on an itemization assistant's effect on novice frustration, and the 2021 Kim et al. video-processing paper — are flagged but not yet read in full, and that either could narrow G4 further.
6. **New reference [21]** added: Rijnders, F., Wallner, G., & Bernhaupt, R. (2022), full citation, doi:10.1145/3549506.

**QA performed (same discipline as every prior docx edit in this file):** `validate.py` against the original — passed (paragraph count 153→154, consistent with one new reference paragraph added); rendered to PDF (6pp → 7pp, expected given added text); **all 7 pages visually inspected**. **One error caught and fixed before saving:** the first edit pass left a sentence duplicated ("We treat the following as candidate gaps..." appeared twice back-to-back) because the replacement text I wrote re-included a clause that was already present, untouched, immediately after the matched span — caught on the first visual inspection pass (page 2), fixed with a second targeted replacement, re-validated, re-rendered, re-inspected clean. Logged here rather than silently corrected, per rule 1. Final file saved over `/mnt/user-data/outputs/Thesis_Proposal_LoL_AI_Coaching.docx` (24,376 bytes, 7 pp.).

**Not done this session:** the Overleaf template itself — this session has no access to the owner's Overleaf project (no link shared, no export uploaded); flagged to the owner directly, new open question **OQ-16**. [R37] and [R33] remain unread at `V-FULL`; §24.2/§24.4's "stands but not airtight" status is unchanged by this session (R33's citation got more complete, not more verified; R37 is, if anything, now flagged as less independently corroborated than before, since an active search for it came up empty).

---

### S-016 — 2026-10-03 — Overleaf/docx drift discovered; 24-paper literature review produced; Overleaf-paste-ready package produced

**Task given:** owner pasted the full text of what they called "the docx" (209 lines, extracted from a PDF/rendered-text source — not raw LaTeX) and asked to (1) "update it with all our new info," (2) do a 20-paper literature review, (3) update the Overleaf template.

**Action 1 — reconciled the pasted text against the actual current output docx, rather than assuming which one was newer.** Dumped `/mnt/user-data/outputs/Thesis_Proposal_LoL_AI_Coaching.docx` to markdown with pandoc and compared directly. Finding, stated plainly rather than silently resolved: **the owner's pasted text is an older snapshot, not a newer one.** Specifically, it has (a) the **16-week/4-month** timeline from before the S-009 compression, not the current 12-week/3-month plan; (b) the **old wording** for gaps G3/G4, still framing "a measured grounding/hallucination rate" as co-equal with player experience — the exact framing superseded by D-005/§24 and corrected in the docx at S-015; (c) only **10 references printed**, even though its own in-text citations run to at least [19] — meaning either the reference list was truncated when the owner copied the text out, or Overleaf's own reference list is genuinely out of sync with its in-text citations (not determined from outside Overleaf; flagged for the owner to check directly). Conclusion: the output docx (12-week, D-005-reframed, 21 references) remains the single most current, correct version; the Overleaf document is what's behind, not the other way around. This is stated to the owner directly rather than silently overwritten in either direction.

**Action 2 — 24-paper literature review produced as a standalone deliverable.** Selected 24 core sources plus 6 cross-domain title-only sources from the 58-reference candidate pool (§18/§21), organized into the same six themes used throughout this file (A: prediction/KPI; B: coaching/feedback; C: LLM grounding/structuring; D: player-experience instruments; E: esports-analytics methods; F: cross-game/adjacent), each entry carrying its verification-level tag and, for the six `V-FULL` sources (R01, R02, R03, R07, R11, R34 — renumbered [1],[2],[7],[8],[18],[27] in the review's own numbering), the actual data (tables, effect sizes, p-values) already on record in §5/§20 of this file rather than restated loosely. Section 8 of the review gives [R37] Koliçi and [R33] Kim et al. dedicated treatment as the two sources most likely to narrow or close the gap, stating plainly that neither has been read and that [R37] in particular has no independent corroboration found by any session's own search (consistent with §24.4). Section 9 synthesizes the six themes against RQ1–RQ3/G1–G5, restating the final gap verdict from §24.2 in the review's own words without changing its substance. Section 10 states the review's own limitations (not the formal O2 database search; uneven verification depth; the two unread sources; the owner's un-itemized "many others" from OQ-14; six unread title-only cross-domain entries).
Built via pandoc markdown→docx (not docx-js, since the content is prose/headings/one table/a reference list with no complex layout needs); rendered to PDF (14 pp.) and visually inspected (title page, the LeagueBot results table, and both reference-list pages) before delivery — same QA discipline as every docx produced in this project. Saved as `Literature_Review_LoL_AI_Coaching.docx` (31.2 KB) in the outputs folder.

**Correction, same session:** the owner read the review and flagged that calling the six categories "Theme A–F" was misleading — it read as if the review were proposing six alternative projects to choose between, when the proposal's scope is already singular (one post-game, Riot-API-grounded, LLM-coaching system, decided per §24). Relabeled all six section headers to name the pipeline stage each literature category feeds instead (e.g. "Outcome Prediction and KPI Modeling on Riot API Data (feeds the Analyze stage)"), added an explicit framing paragraph at the top of Section 1 stating plainly that these are literature categories supporting one system, not six candidate directions, and updated the synthesis/limitations sections' cross-references accordingly. Rebuilt (15 pp. now) and re-inspected before redelivering. Saved over the same file in outputs.

**Action 3 — Overleaf-paste-ready package produced, since direct Overleaf access is still not available (OQ-16 unchanged).** Rather than leave the owner with only a diagnosis, exported the current (12-week, D-005-reframed, 21-reference) proposal content as plain prose text — matching the structure and inline-citation style of what the owner originally pasted — with an explanatory header naming the three specific discrepancies found in Action 1, so the owner can paste it directly over the stale sections in Overleaf, or share Overleaf access so this can be done directly in a future session. Saved as `Overleaf_Update_Package.txt` (209 lines) in the outputs folder.

**Not done this session:** [R37]/[R33] were not re-attempted (no new information available to retry with since S-015's exhaustive attempt); the formal O2 database-driven systematic review remains owed; OQ-16 (Overleaf access) remains open — this session produced a workaround (the paste-ready package) rather than a resolution.

---

### S-017 — 2026-10-07 — Two checks: Riot API chat/ping exposure; honest dataset-readiness accounting

**Task given:** owner asked two direct questions in one message: (1) "if the api key shows players messages and pings," (2) "the datasets that are made and ready to be used for league and the data they contain."

**Action on (1) — chat/ping exposure, checked against live docs rather than assumed from memory.** Fetched, this session, `developer.riotgames.com/docs/lol` [S37] and the API index `developer.riotgames.com/apis` [S05, re-fetched] and read them specifically for any chat-message, text-communication, voice, or ping/map-ping field or endpoint. **Finding: none found.** The documented Live Client Data API sample responses (`activeplayer`, `playerlist`, `playerscores`, `eventdata`, `gamestats`, etc.) list only champion/stat/item/score/event fields — no chat text, no ping coordinates or ping type. The full API index (`champion-mastery-v4`, `champion-v3`, `clash-v1`, `league-exp-v4`, `league-v4`, `lol-challenges-v1`, `lol-rso-match-v1`, `lol-status-v4`, `match-v5`, `spectator-v5`, `summoner-v4`, `tournament-stub-v5`, `tournament-v5`) contains no chat/communication endpoint. Cross-checked with a web search for any Riot policy or community discussion of chat/ping API access — results returned only Riot's in-client chat-restriction/chat-ban *moderation* system (`support.riotgames.com`, player-penalty pages — a different thing: in-client behavioral enforcement, not a developer-facing data API) and general ping-UI-design news coverage; nothing indicating any endpoint, official or community-documented, ever exposed player chat text or ping events to developers. **Verdict, stated at the appropriate confidence level per rule 1: no Riot API — official (Match-V5, Timeline, Live Client Data, Spectator-V5, league-v4, etc.) or third-party-documented — has ever been found, in any session of this project, to expose player chat messages or map pings. This is consistent with (not contradicted by) every endpoint/field list already on record in §6.2/§6.3/§6.5, none of which has ever listed such a field either.** This is `V-OFF` for the absence-in-current-docs claim (pages fetched and read this session) but cannot be `V-OFF` for "the API has never done this historically" — only the current documentation was checked. New source **[S37]** added to the registry.

**Action on (2) — dataset readiness, answered honestly rather than overstated.** Checked this file's own record (§7, §9 O2, riot_api_probe.py status) before answering, per the memory-first rule. **Finding: this project has collected zero first-party data.** `riot_api_probe.py` and `live_client_probe.py` have only ever been run against local mocks (§1 S-001 item 7, S-002 item 3) — no real Riot API call has ever succeeded from any session (originally blocked by the sandbox egress proxy, §1 S-001 item 6; never re-attempted since, because the probe requires the owner's own API key run on the owner's own machine, per §12 item 1 — still outstanding). **O2 ("Dataset v1," ≥20,000 matches) remains a planned, not-yet-executed objective** (§9), not an existing asset. The only "datasets" on record anywhere in this project are two **third-party, published** datasets cited in the literature, neither of which this project has downloaded or obtained: (a) the dataset behind [R02] Junior & Campelo (2023) — 64,556 ranked LoL matches, Iron–Diamond, 12 Jan–18 May 2023, EUW-region via riotwatcher, archived at Zenodo doi:10.5281/zenodo.8303397; (b) the dataset behind [R01] Hojaji et al. (2025) — 137,316 valid matches (154,000 raw per the abstract, discrepancy flagged §20.2) from EUW, patches 14.1–14.7, "available on request," with processing code at github.com/ESRLAccount/LoL-Data-Analysis-and-Prediction. Both datasets' field contents are documented second-hand via the papers themselves at `V-FULL` (match-level aggregates per participant; 60-second timeline frames with gold/xp/level/CS/damage/position; millisecond-timestamped events) — see §6.3 for the full field list, all still flagged "second-hand until our own probe produces `V-OBS` schemas."

**Result:** both answers given to the owner directly in chat this turn, with the same verification-level discipline as the rest of the file. Neither answer required new decisions or reopened any closed D-item.

**Not done this session:** running the real-key probe (still blocked on the owner providing a key and running it locally, §12 item 1); downloading either third-party dataset (would require contacting the respective authors or Zenodo, not yet attempted; also not currently requested by the owner — flagging as a possible future action, not actioning it unprompted).

---

### S-018 — 2026-10-07 — "So how are we gonna get the dataset?" — concrete acquisition plan, with sandbox reachability tested, not assumed

**Task given:** direct owner follow-up to S-017's honest accounting: "So how are we gonna get the datzset?"

**Action — tested, rather than assumed, what this session's sandbox can actually reach.** Three checks run this session:
1. `curl` (shell) to `zenodo.org` → **`CONNECT tunnel failed, response 403`** (sandbox egress proxy blocks it — same failure shape as Riot's own domains, §1 S-001 item 6).
2. `curl` (shell) to `developer.riotgames.com/apis` → **same `403` tunnel failure** — re-confirms, independently, the S-001 finding that this sandbox cannot reach Riot's API, now also shown to apply regardless of which specific Riot path is hit.
3. `curl` (shell) to `github.com` / `raw.githubusercontent.com` → **real HTTP responses (400/301)**, i.e. reachable — confirms the system's own statement that GitHub is allow-listed while Zenodo/Riot are not.
4. `WebFetch` (a different tool, not subject to the shell's egress allowlist) **on the Zenodo record page succeeded** and returned real file metadata: **[R02]'s dataset is 5 CSV files (`full_data_20/40/60/80/100.csv`), 45.5 MB total**, at `https://zenodo.org/records/8303397`, with a "Download all" archive option. This is new, directly observed detail not previously recorded in this file (§6.7's table only had the paper's own description of the dataset, not its literal file manifest).

**Finding, stated plainly:** neither the Zenodo dataset nor Riot's API can be pulled into this session by any tool available here — WebFetch can *read pages* (confirmed working on Zenodo) but is not a bulk-binary-download tool, and the shell (which could download files) is blocked from both hosts by this sandbox's own network allowlist, independent of having a real Riot key. **This means dataset acquisition is not something this chat session can execute end-to-end on its own — it structurally requires the owner's own machine/browser for the download or API-call step, regardless of which of the two tracks below is used.** No linked computer (device bridge) is present this session to do that step on the owner's behalf either.

**Plan given to the owner — two tracks, not mutually exclusive:**

*Track 1 (fast, today, third-party):* download the 5 CSVs behind [R02] from Zenodo (public, no application needed) on the owner's own computer, then upload them to this chat (or, once this session is linked to a computer via the desktop app, via the device bridge). Gives a real, citeable, usable dataset immediately for **O3 baseline-model work only** — it is team-level aggregates at four PET checkpoints (20/40/60/80%), not full timeline/event data, so it cannot support **O4**'s richer coaching-prototype design (§6.3/§7 already establish O4 needs full Match-V5 + Timeline + event data, which [R02]'s dataset does not have).

*Track 2 (first-party, matches the actual thesis design — Match-V5 + Timeline):* must run on the owner's own machine, in this order:
1. Log in at developer.riotgames.com, copy a 24h development key, run `riot_api_probe.py` locally (not in this sandbox — confirmed blocked here, item 2 above) and paste back `probe_report.md` → first real `V-OBS` data (§12 item 1, unchanged, now re-confirmed as the correct and only viable next step rather than merely the first one tried).
2. In parallel, apply for a Personal key (O0) — official review takes up to 3 weeks [S17], so this is the long-lead item and should start regardless of step 1's outcome.
3. Once a working key is confirmed, build/run the real collector against the design already on record (§6.2, §8 item 1): `league-v4` → sample ranked summoners on the chosen platform (OQ-8 still open, default `euw1`) → `account-v1` → PUUIDs → `match-v5 by-puuid/ids` → match IDs → `match-v5 matches/{id}` + `/timeline` for each → store raw JSON. Rate-limited to ~25 matches/min on a personal key (`V-CALC`, §7) → **20,000 matches ≈ 13.3h of API time**, which must be run from the owner's machine or a cloud host *they* control, since Riot's API is unreachable from inside this chat session's sandbox regardless of key validity.

**This is a new, previously-unstated technical fact, logged plainly:** earlier sessions (S-001) established that this sandbox could not reach Riot's API *at the time a key was never tried*; this session confirms the block is **structural to this sandbox's own network allowlist**, independent of authentication — a valid key would not change the outcome of calling Riot's API from inside this chat. This sharpens §12 item 1 from "the owner should run this" to "the owner **must** run this; it cannot be done from here under any circumstance, key or no key." Same conclusion now applies to downloading the Zenodo archive (Track 1).

**Not done this session:** actually downloading or processing either dataset (blocked as above); contacting [R01]'s authors for their "available on request" dataset (not requested by the owner, not actioned unprompted, per rule 1 — flagged as a third, slower option if needed).

---

### S-019 — 2026-10-07 — "How big are the datasets available, I will not be building one from scratch" — surveyed every ready-to-use public dataset, not just the two already on file

**Task given:** direct owner follow-up — given S-018 established the owner won't run their own collector, what already-public datasets exist and how big are they.

**Action:** went beyond the two datasets already on file (behind [R01]/[R02]) and searched specifically for standalone, publicly-downloadable League datasets (Kaggle, OpenML), since the owner's framing ("will not be building one from scratch") makes this the live question, not a hypothetical. Verified what could be verified this session rather than relying on memory of what's "commonly known" to exist on Kaggle — several specific claims below are flagged as unverified precisely because Kaggle's dataset pages are JS-rendered and WebFetch could only retrieve titles/short descriptions from them, not full metadata.

**Findings (full detail, all datasets, with sizes/scope and verification level):**

| Dataset | Size / scope | Granularity | Access | Verification |
|---|---|---|---|---|
| Zenodo archive (behind [R02] Junior & Campelo 2023) | 64,556 matches, 45.5 MB, 5 CSVs | Team-level snapshot at 5 fixed checkpoints (20/40/60/80/100% elapsed) | Public, direct download, no account | `V-OFF` (file manifest confirmed via WebFetch, S-018) |
| "Available on request" (behind [R01] Hojaji et al. 2025) | 137,316 matches, file size never stated anywhere | **Richest option**: full match aggregates (103 features) + 60-second timeline + ms-timestamped events | Must email the authors; not obtained | `V-SEC`/`V-FULL` for content (paper read in full), size unknown |
| **NEW — OpenML #43635, "League of Legends Diamond Games (First 15 Minutes)"** | **48,651 matches, 19 numeric features, zero missing values** (exact figures from OpenML's own qualities API) | Single-snapshot aggregate at the 15-minute mark (gold/kills/objectives-style macro features, not full match or timeline) — Season 13, NA1 server, Diamond rank | Public, CC0 (public domain), direct download via OpenML, no account/application needed | `V-OFF` (dataset page + qualities API both fetched directly this session, real JSON) |
| Kaggle — `bobbyscience`, "League of Legends Diamond Ranked Games (10 min)" | Commonly cited as ~9,879 matches / ~40 columns — **not independently confirmed this session**; Kaggle's page is JS-rendered, WebFetch returned only the title | 10-minute-mark aggregate snapshot, same shallow-feature shape as the above | Public, Kaggle account needed to download | `V-SNIP` (title confirmed, row/column/size figures **not** re-verified this session — flagging rather than asserting from memory, per rule 1) |
| Kaggle — `paololol`, "League of Legends Ranked Matches" | **"180,000 ranked games of League of Legends starting from 2014"** (exact phrase confirmed via WebFetch this session) — multi-table (matches/participants/stats, per the dataset's own description) | Historical full-match-level detail, but **2014-era data** — pre-dates Runes Reforged, current item system, and current objective set; a materially different game | Public, Kaggle account needed | `V-OFF` for the quoted description; size in MB/GB and exact table schema **not** obtained (JS-rendered page) |
| Kaggle — `gyejr95`, "Challenger Ranked Games (2020)" | Exists, title confirmed via search only | Unknown — not independently fetched this session (mirror site used to check it had shut down mid-session) | Public, Kaggle account needed | `V-SNIP` only — exists, nothing else confirmed |
| Kaggle — `karlorusovan`, "League of Legends SoloQ Matches at 10 Minutes (2024)" | Exists, title confirmed via search only, most recent patch-era of anything found | Likely same 10-minute-snapshot shape as the others, unconfirmed | Public, Kaggle account needed | `V-SNIP` only |

**The one finding that matters most for design, stated plainly:** **every publicly-downloadable, no-application-needed dataset found (Zenodo/[R02], OpenML #43635, and all the Kaggle candidates) is a shallow, single- or few-checkpoint aggregate snapshot — none of them carries full match data plus the per-minute timeline and millisecond-event stream that [R01]'s dataset has and that this project's own design (§6.3, §8, O4) was built around.** The only dataset on record with that full richness is [R01]'s "available on request" one, which has never been requested. This is a real, previously-unstated gap between "a dataset exists and is ready" and "a dataset that matches our actual coaching-prototype design exists and is ready" — they are not the same claim, and conflating them would overstate feasibility. **Practical implication, stated to the owner directly:** the ready-made public options (Zenodo, OpenML #43635) are good enough to start **O3 baseline win-prediction modelling now**, today, with no key and no application. They are **not** sufficient on their own for **O4**'s coaching-prototype design, which needs the finer-grained data only [R01]'s request-only dataset or our own Riot API collection (Track 2, §26) can supply.

**Not done this session:** downloading any of these datasets (not asked to yet); getting exact row/column/MB figures for the three Kaggle candidates that remain `V-SNIP` (would require either a Kaggle account/session or the owner opening the pages directly, since WebFetch cannot execute the JS these pages need); requesting [R01]'s dataset from its authors (still not actioned, per rule 1, pending an explicit owner go-ahead).

---

### S-020 — 2026-10-07 — "What should we do now since there's no data" / "How fast can a collector get a big-enough dataset" — concrete go-forward timing plan

**Task given:** direct owner follow-up, given S-019 established no ready dataset matches the actual coaching-prototype design — what to do next, and how fast first-party collection could realistically produce a usable-sized dataset.

**Action:** computed throughput-to-target-size estimates from numbers already on record (§6.1, §7), rather than re-deriving new ones, and made explicit two things that were previously only implicit: (a) the **24-hour development key is not something to wait on** — per §6.1, third-party sources report it carries the **same** rate-limit figures as a personal key (20 req/1s, 100 req/2min `V-COM` [S11, S12], never officially confirmed by Riot's own docs); a development key can be regenerated by logging in again once every 24h, so a multi-day collection run is possible **today**, in parallel with a Personal key application (which exists only to get a non-expiring key, not a faster one); (b) all of the timing figures below **assume the community-reported rate limits hold** — they are `V-COM`-based projections, not `V-OBS` — and the single fastest way to de-risk the whole plan is to run `riot_api_probe.py` with a small `--count` first, which takes minutes and turns the biggest open assumption (A-03, §11) into either a confirmed number or an early warning that the real limits differ.

**Throughput basis (`V-CALC`, unchanged from §7, restated for this question):** personal/dev-key limits ⇒ 50 req/min sustained (binding constraint is 100 req/2min, not 20 req/1s) ⇒ 2 calls per match (detail + timeline) ⇒ **~25 matches/min**, **before** accounting for the smaller number of extra calls needed to seed players (league-v4) and list match IDs (match-v5 matchlist, ~100 ids/call) — those add modest overhead on top of the 2-call/match figure, not previously separated out; no safety margin or retry budget included.

**Time-to-target table (new this session, derived from the above, all `V-CALC`):**

| Target size | API time (continuous) | At 4h/day (e.g. a laptop run in the evenings) | Raw storage estimate (`V-CALC`, from [R11]'s reported "~300 kB per raw Match-V5 response") |
|---|---|---|---|
| 5,000 matches (small pilot) | ~3.3 h | ~1 day | ~1.5 GB |
| **20,000 matches (O2's own target, §9)** | **~13.3 h** | **~3–4 days** | **~6 GB** |
| 64,556 (parity with [R02]) | ~43 h | ~11 days | ~19 GB |
| 137,316 (parity with [R01], the richest dataset on record) | ~91.5 h | ~23 days | ~41 GB |

**Recommendation given to the owner, in order:**
1. **Today:** get a 24h development key, run `riot_api_probe.py --count 5` (a few minutes) and paste back `probe_report.md` — this confirms real rate-limit headers and schema before any large run is committed to, and is the single action every other step in this file has been waiting on since S-001 (§12 item 1).
2. **In parallel, today:** submit the Personal key application (O0) regardless of how the pilot goes — its only purpose is a non-expiring key for a multi-day run; it does not gate starting.
3. **Once the pilot confirms real limits:** run the full collector against a chosen target size from the table above — **20,000 matches is the recommended target** (matches O2's own stated objective, is a credible size next to [R02]'s 64,556, and fits inside a few days even run only part-time) — using the development key (regenerated daily, scriptable) while the Personal key application is still pending, so collection does not have to wait on the ~3-week review.

**Not done this session:** running the probe or collector itself (still requires the owner's own key and machine, §26); writing the actual collector script beyond `riot_api_probe.py`'s existing feasibility-probe scope (a full production collector with retry/backoff/storage logic is a separate build, not yet started — flagging as the next concrete engineering task once the pilot confirms real limits).

---

### S-021 — 2026-10-07 — Owner provided a real dev key and asked to start testing; confirmed categorically, with a real key this time, that this sandbox cannot call Riot's API

**Task given:** owner pasted a real 24h development API key directly into chat (official-format `RGAPI-…`) with its stated rate limits (20 req/1s, 100 req/2min — **matches the community-reported figures `V-COM` already on record in §6.1/§20, now directly confirmed by Riot's own portal for a dev key specifically**, upgrading that one fact to `V-OFF`) and asked to start testing.

**Security note, stated plainly rather than silently handled:** the key was pasted in plaintext into the chat transcript. This project's own rule (§6.1: "API-key security: never in code/binaries; share only with teammates via a portal group") is about not hard-coding/committing keys, not chat-pasting specifically, but the same spirit applies — a key typed into a chat session persists in that session's history. Mitigating factors: this is a 24h development key (self-expiring, not the long-lived Personal/Production key type), and it was used here only as a shell environment variable for direct test calls, never written to a committed file or any output the owner wasn't shown. **Recommendation given to the owner: treat this key as already semi-public — let it expire naturally (it will, within 24h) rather than relying on it further, and avoid pasting the eventual Personal key (which does not auto-expire) into chat the same way; pass keys as environment variables set directly on the collection machine instead.**

**Action — tested the real key directly against Riot's API from this sandbox, rather than assuming S-001's old finding still held or declining to test at all.** `curl` with `X-Riot-Token: <key>` against three real API hosts (`euw1.api.riotgames.com`, `europe.api.riotgames.com`, `na1.api.riotgames.com`, endpoint `lol/status/v4/platform-data`, which needs no Riot ID and is the simplest possible authenticated call):

- **All three failed identically: `CONNECT tunnel failed, response 403`.**
- Queried the sandbox's own egress-proxy status endpoint directly (`/__agentproxy/status`) for the authoritative reason, rather than guessing from the curl error alone. Its own `recentRelayFailures` log states, for all three hosts: **`"kind": "connect_rejected"`, `"detail": "gateway answered 403 to CONNECT (policy denial or upstream failure)"`.**

**Conclusion, now at the highest verification level this kind of fact can reach (direct test, real key, authoritative proxy log — effectively `V-OBS` for "this sandbox cannot reach Riot's API", though it says nothing about what the API itself would return):** this is not a DNS issue, not a transient failure, and not fixable by retrying, changing the endpoint, or any client-side code change — the sandbox's own network gateway is configured to deny `*.api.riotgames.com` at the policy level, identically across all three regional hosts tested. **This confirms, with direct evidence for the first time (S-001's original finding was from a single blocked attempt with no key and no proxy-log detail), that `riot_api_probe.py` structurally cannot be run inside this chat session under any circumstance — not with a dev key, not with a personal key, not with any code change on our side.** It must run on the owner's own machine. This is the single most concrete confirmation to date of the repeated finding in §18 (S-018) and earlier.

**Action taken instead — handed the owner what they need to run it themselves:** confirmed `riot_api_probe.py` exists in this project's outputs from a prior session (`/mnt/attach/outputs/riot_api_probe.py` and `/mnt/user-data/outputs/riot_api_probe.py`, 16,560 bytes, unchanged); re-sent it to the owner this turn so it's in hand immediately, with the exact command to run locally. The script needs a `--riot-id "GameName#TAG"` argument not yet provided by the owner — asked for it (or for the owner to run it themselves directly, since it's their own account).

**Not done this session:** running the probe to completion (requires the owner's Riot ID and their own machine); writing the production-scale collector (still queued behind the pilot's results, per S-020's plan).

---

### S-022 — 2026-10-13 — Owner's new 4-part scope (pre-match + in-game + post-match + experience-measurement scan); [R37] Koliçi read in full; instrument survey; policy/feasibility check

**Task given (owner, verbatim):** "current scope: 1) pre match coaching for champion selection 2) in game coaching for itemization and some encouragement to have the user feel more enjoyment while playing 3) post match up with some advice from an llm as well as encouragement and comments like you had a bad team / that player wasn't on his best performance etc 4) scan for papers regarding how we measure player experience and how we could enhance it with this ai."

**Decision recorded: D-007 (below).** This **reopens** the post-game-only scope (D-001/D-002/D-004/D-005 and §24), which were decided on policy + evidence grounds (§6.4, §6.5, [R03]). Not silently overwritten: §24 is now **partly superseded** (its "post-game" scope line only; its player-experience-first outcome framing, D-005, is unchanged and in fact reinforced by item 4).

**A. [R37] Koliçi (2026) — now read in FULL (`V-FULL`, Utrecht ICS-GMT MSc thesis PDF, `ics-gmt.science.uu.nl/sites/default/files/2026-05/Thesis_Report_AnestiKolici.pdf`).** Supersedes the S-015 "could not be located" status. Facts:
- **System:** DQN (inputs: gold, items owned, game time, matchup; 3 FC ReLU layers; top-3 items shown) trained offline on Riot-API Sion top-lane Plat–Diamond data, 100 epochs, best Top-3 validation accuracy **81.3 %**; **Claude (Anthropic API)** turns the DQN output + game state into a plain-language explanation per item. Live state read from the **Live Client Data API (port 2999)**; shown in a **separate browser window**, not an in-game overlay (overlay listed as future work).
- **Study:** within-subjects, counterbalanced, **N = 54** completed both sessions (power analysis min. 32); 52 % never played LoL, 28 % beginners, 20 % intermediate; two **1v1 top-lane matches vs. an intermediate bot, Sion only, 20-min cap**.
- **Instruments:** **GEQ** (Negative Affect 4 items, Competence, Immersion, Challenge; 5-point), SUS (treatment only), custom 5-item itemization quiz. *(Note: this is the Game Experience Questionnaire — do not confuse with Game Engagement Questionnaire.)*
- **Results (without AI → with AI):** Negative Affect **2.4 (SD 0.8) → 2.0 (SD 0.7)**, Z = −2.7, p = .008, r = .4; Competence 2.4 → 3.1 (p < .001, r = .8); Immersion 2.5 → 3.0 (p < .001, r = .5); Challenge 3.0 → 2.7 (p < .001, r = .7). **Significant order effect on Negative Affect change: t(48) = −3.9, p < .001** (thesis still concludes the AI effect is distinct from practice — our reading: partly confounded). SUS **M = 68 (SD 18.5)** (average); SUS–frustration-reduction r = −.7. Explanations rated above recommendations (t(53) = 2.72, p = .009); preferred feature: explanations only 56 %, recommendations only 24 %, both 20 %. Only 54 % found the AI match less frustrating. Replay intent M = 2.7/5; recommendation-to-friend M = 2.8; intention–frustration link n.s. (p = .14). Knowledge 1.7 → 2.1 /4 (p < .05, r = .40), gains only in beginners/intermediates; never-played group 1.0 → 1.0.
- **No encouragement / emotional-support component** in the assistant. The thesis's mechanism for reduced frustration is closing the skill–challenge gap, not encouragement.
- **Stated/observed limitations:** one champion, 1v1, bot opponent, 20 min; explanations and recommendations bundled (effects inseparable); order-effect confound; separate-window usability; modest retention; internal inconsistency (5 vs. 6 quiz questions). MSc thesis, not peer-reviewed.
- **Effect on our novelty claim (our reasoning, `V-CALC`-free):** [R37] is now **direct prior art for in-game LLM-explained itemization with GEQ-measured experience** — i.e. owner scope item 2's *itemization half* is **no longer a gap by itself**. What [R37] did *not* do, as far as the thesis text shows: full 5v5 real matches, multiple champions/roles, pre-match (draft) support, post-match coaching, **encouragement/emotional support**, longitudinal use, or order-effect-controlled design. The defensible novelty therefore shifts toward (i) the **combination across match phases** and (ii) the **encouragement/affective layer**, evaluated on validated instruments in realistic matches. **G4 and the proposal docx wording need revision** (not yet done; owner confirm first).

**B. Player-experience instrument survey (item 4) — sources found this session, with honest levels:**
- **GEQ (Game Experience Questionnaire, IJsselsteijn, de Kort & Poels 2013 manual; Poels et al. 2007 33-item/7-subscale)** — used by [R37] (`V-FULL` for *use*); the instrument's own manual/paper not fetched this session → psychometrics `V-SNIP`/`V-SEC`. Strongest fit: already used for LoL frustration by [R37], enabling direct comparability.
- **GameFlow (Sweetser & Wyeth 2005)** — search surfaced PDFs (ntnu.no mirror; ANU "GameFlow and Player Experience Measures" comparison) `V-SNIP`; not read. Candidate for the *enjoyment* construct; no validated questionnaire form confirmed this session.
- **PXI — Player Experience Inventory (Vanden Abeele et al.)** — UWaterloo "Design and Preliminary Validation of The Player Experience Inventory" record located `V-SNIP`; page blocked by bot-check (Anubis), abstract **not read**. Do not cite constructs/N until read.
- **Denisova et al. (2016) convergence of IEQ/GEngQ/PENS (N = 270)** and the **PX questionnaire repository table** — fetched pre-compaction (S-022 context); details not re-verified post-compaction → treat as `V-ABS` until re-read.
- **Already on file:** IMI/CORGIS/SUS ([R03], [R21]), PENS/SDT ([R22]), UEQ ([R07] used it), [R52]–[R54] enjoyment-evaluation precedents (`V-SNIP`).
- **Enhancement-with-AI evidence:** [R03] LeagueBot (`V-FULL`, re-checked this session): "positive feedback and encouragement" was a theme for **16/33 (48 %)** participants; companionship 39 %, anxiety relief 30 %; **tension ↓ (3.61 vs 4.08, p = .043, d = 0.37) but enjoyment unchanged (5.21 vs 5.13, p = .724, d = −0.06)**; authors attribute null enjoyment to the short single-session setting and call for long-term interaction/personalization. So **encouragement has qualitative support and a tension effect, but no demonstrated enjoyment effect** — the claim "encouragement raises enjoyment" is a *hypothesis*, not a finding. [R37]: frustration ↓ without any encouragement. Toxicity/mood literature leads (Studio for Creative Inquiry "Mitigating Toxicity in League of Legends"; Donau-Uni "Affective and behavioral modulations under contrasting social climates") surfaced as `V-SNIP` titles only — not read.

**C. Policy / feasibility per component (documentation-level; nothing `V-OBS`):**
| Item | Data source | Status |
|---|---|---|
| 1 Pre-match champion-select coaching | No official champ-select web API. Only the **League Client (LCU) API** (local, "not officially supported" `V-OFF` [S03]); Riot's 2019 LCU policy post limits third-party use to approved endpoints/contact Riot (`V-SEC`, fetched pre-compaction). Overwolf's compliance page (`V-COM`, read this session): any app integrating with a Riot game needs Riot's **3rd-party application approval "even if you do not intend to use the Riot API"**; in Ranked Solo/Duo champ select non-party names must be obfuscated ("Ally #"). | **Feasible technically, approval-gated. Highest policy risk of the four.** Champion-pick *recommendation* may be read as "dictating decisions" ([S03] unapproved list) — unresolved, Riot's call. A safe variant: user types/selects the draft manually in our own tool (no client reads) — design option, not yet evaluated. |
| 2 In-game itemization | Live Client Data API (local) — exactly as [R37] did; [R07] also used it. | **Precedent exists in two academic works** ([R07], [R37]) but both were small/academic; Riot policy on live item recommendations **unverified** (Overwolf page silent on items). Aug 2025 tightening (`V-SNIP` [S06]) bans dictated actions/power-spike notices — item *suggestions with reasons* ≈ "highlight" not "dictate" is **our reading, not Riot's**. |
| 2b In-game encouragement | Same local API for triggers (death, streaks, etc.). | Policy risk looks lower (no competitive info) but **[R03] reported unsolicited speech disrupted play (pilot) and latency >5 s hurt** → design constraint: user-pull or sparse text, not voice interruptions. |
| 3 Post-match advice + encouragement | Match-V5 (post-match; unchanged risk profile, §6.4). | Lowest risk. **Caution on "you had a bad team" comments:** attributing outcomes to teammates is *external attribution*; risk of deflecting responsibility and reducing learning/accountability, and of unfounded claims (Riot API can show team stats, but "bad team" is a judgement the data may not support). Literature search on attribution in esports returned nothing usable this session (no `V-` claim made) — Hattie & Timperley [R23] (feedback type/delivery matters) is the only supporting source on file. Recommend: ground every attribution in measurable team data, pair with one actionable self-focused point. **Design recommendation, not a finding.** |
| 4 Experience-measurement scan | — | Partly done (B above). Still owed: read GEQ manual, PXI abstract, GameFlow paper, Denisova 2016 at `V-FULL`. |

**D. Scope-feasibility flag (honest):** the combined scope = 3 match-phase components + encouragement layer + validation study, inside a **12-week** plan (proposal) and with **no data collected yet** (§26). [R37] alone was a whole MSc thesis for *one* mechanic (1 champion, 1v1). Components 1 and 2 also require Riot third-party **approval** (review up to 3 weeks [S17]) and a local desktop client app. **Recommend ranking**: committed = (3) post-match + (2) in-game itemization/encouragement on top of Live Client API *or* (1) pre-match — owner to choose which are *committed* vs *stretch*. Not decided here.

**E. Not done this session:** reading GEQ/PXI/GameFlow primary sources; confirming the current Riot LCU policy page text; editing the proposal docx/Overleaf package (still post-game-only, 21 refs); [R33] still unread; probe still not run by owner.

### S-027 — 2026-10-13 — Overleaf thesis template scanned in full and documented (§27)

**Task given (owner):** "scan the full overleaf template and add it to the claude md as i need the other session to have access in editing it."

**Action:** with the owner's Overleaf project open in the Claude-in-Chrome tab, expanded the file tree and opened every file, reading each one's full source from the editor (CodeMirror document) rather than from a screenshot — 9 `.tex`/`.bib` files plus the `figures/giu_logo.png` image. Read-only: no file was edited, nothing was recompiled. Because the project doc had been rewritten by other sessions since this session last held it (it was already at S-022), the current version was re-read from the project and recovered locally before editing, and §27 was appended on top of it — nothing else was rewritten except the pointer/status lines listed below.

**Result:** new **§27** (file map, build order, filled-vs-placeholder table, verbatim source snapshot, observed quirks, browser editing method, constraints, safe-vs-decision-needed work). Also updated: header (last-updated, supervisors line now `V-OVL`-confirmed, pointer to §27), §2 (new tag `V-OVL`), §3 (thesis-template row), §11 OQ-16 marked **resolved** (history kept), §12 item 6, §14 Overleaf bullet, §24.4 item 4.

**Findings worth the owner's attention (detail in §27.4/§27.7):**
1. The project is the **empty GIU template** — no thesis content or proposal text exists in it yet; only the title page is filled.
2. **The signed certification on the title page (item iii) says AI tools were used only for language refinement/presentation and not for ideas, methodology, results, analysis or conclusions.** That limits what an AI session may write into the chapters and has not been reconciled with how this project actually uses AI — **OQ-19(a)**, owner's decision. Until answered, editing sessions should not draft substantive chapter content into Overleaf.
3. `\includefig` loads from `images/` but only `figures/` exists — first figure will fail to compile (**OQ-19(b)**).
4. Smaller template quirks: stray `bi` before the first `@book` in `references.bib`, a `..1` typo inside a commented-out paragraph-skip line, `xxx Faculty` and `XX July 20XX` placeholders, empty `\supervisorThree` prints a blank line.

**Not done:** compile-log check, History check, locating the origin of the text pasted in S-016 (the template contains none of it), any edit to Overleaf.

---

### S-028 — 2026-10-13 — Google Scholar literature review: how player experience is enhanced and measured (§28)

**Task given (owner, verbatim):** "using google scholar run a litreture review on how to enhance player experience in games and how its measured and add that to the claude md as welll".

**Action:** 19 Scholar queries through the owner's Chrome (11 measurement, 8 enhancement; query list §28.7; e8 returned 0 results), harvested in-page; then abstracts / repository records / PDFs of ~20 key sources opened with the fetch tool. Added **§28** (method + verification levels, instrument table, methods reviews, enhancement evidence by theme, synthesis, gaps, next steps, query log) and **[R59]–[R111]** in §14.

**Findings in one paragraph (details and levels in §28):** instruments reviewed — GEQ, PENS, PXI/miniPXI, BANGS, GUESS/GUESS-18, GameFlow, IMI/CORGIS/SUS (use in [R03]); PENS looked structurally stable across two games while GEQ looked weaker ([R60], N = 447); PXI (30 items, 10 constructs) and BANGS (satisfaction **and frustration** of autonomy/competence/relatedness; 5 studies, 1,246 participants) are the most theory-aligned for our design. Enhancement evidence: AI assistance can lower workload/tension but autonomous play erodes autonomy and enjoyment ([R80], N = 24); positive feedback raises perceived competence/autonomy ([R78], N = 157; [R79], N = 45, feedback after defeat in online competitive games); a meta-analysis found no enjoyment effect of difficulty or control mode ([R72]). **No claim that encouragement raises enjoyment is supported by what was read** ([R03] found none).

**Problems logged (rule 1):** (a) the browser link failed in streaks again; harvested data stayed intact in the Scholar tab; (b) the **live CLAUDE.md had been overwritten by another session** — it contained that session's S-023 (post-match committed, D-008) but not this project's earlier §27 Overleaf scan; fixed by a three-way merge of both versions (base = the pre-§27 backup). To avoid a numbering clash, the Overleaf-scan log entry and its references were renumbered **S-027** (the "S-023" label now belongs only to the post-match decision entry); (c) fetch tool: ACM DL error, two Anubis bot-check pages, one HTTP 429 on Crossref (not retried); the Law et al. 2018 abstract was **not** obtained; (d) numbers from PDFs read through the fetch summariser are tagged † and must be re-checked.

**Not done:** reading the 20+ `V-SNIP` leads; the formal O2 database search; instrument decision (OQ-20).

---

### S-023 — 2026-10-13 — Owner answers to S-022 questions: post-match is the committed focus; pre-match defined; "bad team" reframed

**Owner decisions (verbatim, 2026-10-13):** "for now let's have our focus on the post match up and after that we could figure out the pre match up and in game." / pre-match = "the live champion select which recommends champions based on team and enemy champions, then lets u input." / "bad team should become data grounded team context."

**Recorded as D-008 (§11):** (a) **Committed scope = post-match** LLM coaching with encouragement (this restores D-002/§24 scope A as the working scope; D-007's other parts become **stretch, sequenced after post-match**). (b) Pre-match definition fixed: a **live champion-select tool that recommends champions from ally + enemy picks, with the player then entering/locking their choice** → needs League Client (LCU) reading = approval-gated, highest policy risk (S-022 §C); still unresolved and deferred. (c) **"Bad team" comments → data-grounded team context** (OQ-18 closed): every team/teammate statement must cite Match-V5 fields (e.g. teammate stats vs. peer benchmark, team gold/objective deficit at minute t) and be paired with at least one self-focused actionable point; no unsupported blame. Design rule, not a finding; [R23] is the only supporting source on file.

**Overleaf question ("CLAUDE.md should be updated with the Overleaf template now as well, correct?"):** the file already tracks Overleaf (OQ-16, S-015/S-016, §14 files list), but **we still have no access to the real Overleaf template** — only the owner's pasted text (stale: 16-week plan, old G3/G4, 10 refs) and our `Overleaf_Update_Package.txt` (current 12-week, D-005 framing, 21 refs; post-match scope, so consistent with D-008). Nothing new about the template exists to add. Not embedded verbatim in this file (35 KB, duplicates the package). Once the owner shares a link/Source zip, the template structure gets logged in §14.

**Not done:** proposal docx/Overleaf package untouched (already post-match wording, so D-008 needs little change; the experience-measurement and encouragement framing may need a pass); GEQ/PXI/GameFlow primary reads; probe run.

---

### S-024 — 2026-10-13 — In-game encouragement added to committed scope (D-009); player-experience measurement survey completed at primary-source level; Overleaf status

**Owner instruction:** "add in the committed scope the in game encouragement that we could use in game; claude md should now be updated with overleaf template and research on measuring player experience; tell me the results."

**Decision D-009 (§11):** committed scope = **(a) post-match coaching + data-grounded team context + encouragement, and (b) in-game encouragement.** Still stretch: pre-match champion-select recommender, in-game itemization (covered by [R37] prior art). *Design constraints for (b), from sources on file:* encouragement must be **sparse, text-based, user-pullable or event-triggered** (not constant voice) because [R03] reported unsolicited speech disrupted play (pilot) and >5 s latency hurt; it needs the **Live Client Data API** (local, no Riot key, `V-OFF` [S03]) for triggers (deaths, streaks, game time) and is therefore subject to Riot **third-party application approval** (Overwolf page `V-COM`: approval needed "even if you do not intend to use the Riot API") — **approval lead time (up to ~3 weeks, [S17]) is now on the critical path.** Encouragement must contain **no competitive information absent from the client / no dictated actions** ([S03] unapproved list) — our reading, not Riot's. Enjoyment effect of encouragement is a **hypothesis**: [R03] showed tension ↓ (p = .043) but enjoyment unchanged (p = .724).

**Overleaf template:** no change possible — still no access (OQ-16). Status as in S-023: stale pasted text + `Overleaf_Update_Package.txt` (post-match wording, 12 weeks, 21 refs). The package should get a pass for D-009 (in-game encouragement) and the instrument choices below once the owner confirms.

**Player-experience measurement — results (sources read this session):**
| Instrument | Verified facts | Level | Fit for us |
|---|---|---|---|
| **GEQ — Game Experience Questionnaire** (IJsselsteijn, de Kort & Poels 2013, TU/e manual; Poels et al. 2007) | Modules: **Core 33 items / 7 components** (Competence 2,10,15,17,21; Immersion 3,12,18,19,27,30; Flow 5,13,25,28,31; Tension/Annoyance 22,24,29; Challenge 11,23,26,32,33; **Negative Affect 7,8,9,16**; Positive Affect 1,4,6,14,20); **In-game module 14 items** (2 per component) for repeated measurement *during* a session; **Social Presence 17 items** (only if co-players); **Post-game 17 items** (Positive Experience, Negative Experience, Tiredness, Returning to Reality). Scale **0–4**; component score = mean of items; administer right after session. Free for research, no commercial use. | `V-OFF` (manual fetched) | **Best fit.** Used by [R37] for LoL (Negative Affect 2.4→2.0); **In-game module** suits in-game encouragement; **Post-game module** suits post-match. Note [R37] used 5-point scale; manual is 0–4. Manual's scoring lists differ slightly from its intro (item counts) — check before scoring. |
| **PXI — Player Experience Inventory** (Vanden Abeele, Spiel, Nacke, Johnson & Gerling 2020, *IJHCS* 135:102370) | **30 items, 10 constructs × 3 items**: Functional (Ease of Control, Challenge, Progress Feedback, Goals & Rules, Audiovisual Appeal) and Psychosocial (Meaning, Immersion, Mastery, Autonomy, Curiosity). 7 studies, **529 participants + 64 experts**. 30-item CFA CFI = .935, RMSEA = .050; combined CFI = .956, RMSEA = .045; composite reliability ≥ .7 all; AVE ≥ .5 except Ease of Control (.462); Mastery–PENS Competence r = .884; Functional → enjoyment b = .791, partly mediated by Psychosocial (→ .388). Limits: young/male samples; metric invariance failed delayed vs. immediate recall; no behavioural criterion. | `V-ABS` (read via Lirias full-text fetch summary; treat as high-`V-ABS`) | Strong candidate for **Mastery/Autonomy/Meaning** — maps to coaching's purpose; measures *why* an experience was good. 30 items is longer than GEQ-in-game. |
| **IMI — Intrinsic Motivation Inventory** (selfdeterminationtheory.org; Ryan 1982; McAuley et al. 1989) | 7 subscales; full 45 items; **standard 22 items / 4 subscales** (interest-enjoyment, perceived competence, perceived choice, pressure-tension). Items may be reworded per activity without losing validity (site claim); self-report–behaviour correlation only ~.4; relatedness subscale validity "not fully established"; academic use free, commercial needs permission. | `V-OFF` (site) | Already used by [R03] (enjoyment, tension). Gives the **enjoyment** construct directly (GEQ lacks a pure "enjoyment" scale—closest is Positive Affect). |
| **GameFlow** (Sweetser & Wyeth 2005); Sweetser & Johnson comparison (ANU) | GameFlow is mainly an **expert-heuristic model**; the ANU abstract states it "has no formal, validated operationalisation" as a survey; compared with Flow State Scale + PENS surveys (N = 351 players) on *Neptune's Pride 2*. | `V-ABS` | **Not recommended as a primary instrument** (no validated questionnaire). Use as conceptual background only. |
| **PENS** (Rigby & Ryan; SDT) | Autonomy/competence/relatedness need satisfaction in games; [R22] links competence+autonomy to enjoyment. Proprietary/terms apply. PXI Mastery correlated r = .884 with PENS Competence. | `V-ABS` | Optional; PXI/IMI overlap. |
| **Game *Engagement* Questionnaire** (Brockmyer et al. 2009, 19 items, absorption/presence/flow/immersion) | Listed on UCSC GUR instruments table. | `V-OFF` (table only) | **Name clash with GEQ** — always write "Game Experience Questionnaire". Not our primary. |
| **SUS** (usability), **UEQ** | SUS used by [R03] (76.7) and [R37] (68, SD 18.5); UEQ used by [R07]. | `V-FULL` via those papers | Tool usability, not player experience; keep as secondary. |
| **CORGIS** [R21] | 4 subscales, 30 items, N = 1,390 development (abstract). | `V-ABS` | Challenge-specific; used by [R03]. |

**Recommended measurement battery (PROPOSED, our design, not a finding):** primary = **GEQ** (Core Negative Affect, Positive Affect, Competence, Tension; In-game module during play; Post-game module after) for comparability with [R37]; plus **IMI interest-enjoyment + pressure-tension** for comparability with [R03]; secondary = SUS, PXI Mastery/Autonomy (optional), short usefulness/trust items and interviews. Avoid GameFlow as an instrument. Counterbalance order **and test the order effect explicitly** ([R37] found one, p < .001).

**How AI could *enhance* experience — evidence on file (honest summary):**
- Closing the skill–challenge gap reduces frustration and raises competence/immersion ([R37], N = 54; no encouragement involved) `V-FULL`.
- Encouragement/emotional support: valued qualitatively (48 % of [R03] participants), reduced tension, **no enjoyment effect** in one session `V-FULL`.
- Explanations beat bare recommendations ([R37]: 56 % preferred explanations-only) `V-FULL`.
- Feedback type/delivery determines whether feedback helps or harms ([R23]) `V-ABS`.
- Need-satisfaction (competence/autonomy) is linked to enjoyment ([R22]) `V-ABS` → theoretical basis for *competence-supportive*, autonomy-respecting encouragement (our reasoning).
- **Gap in our evidence:** no source read this session evaluates *LLM encouragement* vs. none on enjoyment in a *competitive team game* beyond [R03]; toxicity/mood-repair LoL theses remain `V-SNIP` titles only. Search for attribution/blame-framing effects returned nothing usable.

**Not done:** read PXI/GEQ original validation papers (manual + PXI summary only); [R33] unread; pre-match/in-game itemization stay stretch; probe not run; formal O2 review owed.

---

### S-025 — 2026-10-13 — Owner asked: "from all these, what are our metrics for enhancing the gaming experience in LoL?"

**Answer recorded as PROPOSED metric framework (our design, built from sources in S-022/S-024; not a finding; thresholds NOT set; power analysis owed).**
- **Primary (self-reported experience):** GEQ Core — Negative Affect (frustration; comparator [R37] 2.4→2.0, 5-pt scale), Positive Affect, Competence, Tension/Annoyance, Challenge, Flow/Immersion; GEQ **In-game module (14 items)** for in-game encouragement; GEQ **Post-game module (17 items)** for post-match; IMI **interest/enjoyment + pressure/tension** (comparator [R03] enjoyment 5.21 vs 5.13, tension 3.61 vs 4.08, 7-pt).
- **Secondary:** SUS (comparators 76.7 [R03], 68 [R37]); usefulness/trust items; explanation-vs-recommendation preference ([R37] 56 % explanations-only); replay intent ([R37] 2.7/5); optional PXI Mastery/Autonomy; interview themes (e.g. encouragement 48 % in [R03]).
- **System/process:** latency (>5 s harmful, [R03]); encouragement frequency per match (disruption); policy-checklist violations (target 0); grounding rate = QA gate only (D-005).
- **Exploratory only (not primary):** win rate/KDA ([R03] null), knowledge-quiz gain ([R37] p<.05 but only beginners/intermediates).
- **Design rules:** within-subjects, counterbalanced, explicit order-effect test ([R37] order effect p<.001), effect sizes + 95 % CIs, report nulls; scale mismatch (GEQ 0–4 vs [R37] 5-pt vs IMI 7-pt) must be handled when comparing to prior numbers; comparator Ns: 33 [R03], 54 [R37].
- **Open:** exact hypotheses/thresholds, N via power analysis, whether PXI is included (30 items → survey burden).

---

### S-026 — 2026-10-13 — Owner asked: "how can we measure these in LoL?"

**Answer recorded (PROPOSED study mechanics; no new sources fetched):**
1. **Questionnaires are the primary data** and are administered *right after each match* (GEQ manual: give modules immediately after the session; Core → Social Presence if co-players → Post-game). A live match cannot be paused, so the GEQ **In-game module cannot be used mid-match** in real games; use it only in custom/Practice-Tool sessions (pausable) or administer its items right after the match. Self-hosted web form (we cannot redistribute the GEQ PDF; items verbatim; free for research). IMI items may be reworded to the activity (site claim). Arabic delivery would need a *validated* translation — **not checked**.
2. **Link survey to match** via Riot ID/PUUID + Match-V5 match ID (consented participants only): outcome, KDA, deaths, duration, game start/end timestamps (`V-COM` field names, probe pending). Use for secondary/exploratory metrics ([R03]: no win-rate/KDA effect expected).
3. **Process metrics from our own tool logs:** encouragement events/match, timestamps, response latency, user-pulled vs auto messages.
4. **Conditions:** within-subjects (tool vs no tool), counterbalanced, same queue type; options = bot/custom games (controlled, like [R37]) vs normal draft real matches (ecological but noisy teammates, like [R03]) vs ranked (not recommended: stress/ethics). More than one match per condition is advisable (both prior studies used one per condition — a limitation).
5. **Burden warning:** full GEQ core (33) + post-game (17) + IMI + SUS per match is too long; trim to GEQ core subsets used (Negative Affect 4, Positive Affect 5, Competence 5, Tension 3, Challenge 5) + post-game module + IMI enjoyment/tension. IMI subscale item counts not verified.
6. **Constraints:** personal Riot key forbids public/beta use (R-03) → closed cohort, server-side calls with our key; ethics approval (OQ-7) and recruitment (OQ-6) open; Live Client–based tool needs Riot approval.

---

### S-029 — 2026-10-13 — Owner asked: "could you fill the template with the info we currently have"

**Result in one line:** a complete thesis draft was written and compile-tested locally, but it was **not pushed to Overleaf** — the browser step was blocked (below). **Nothing in the Overleaf project was changed by this session.**

**What was written (all stored in the project doc `claude/overleaf_draft_S029.md` and in the outputs files `thesis_draft_for_overleaf.zip` / `thesis_draft_preview.pdf`):**
- `abstract.tex` (proposal-stage abstract; states plainly that no data and no results exist), `sections/introduction.tex` (motivation, gap, RQ1–RQ3 from §9, scope, intended contribution, structure), `sections/background.tex` (Riot data and policies; data-driven LoL analysis; coaching/feedback; the two closest LoL studies [R03] and [R37] with the [R03] result table; grounded text generation; PX measurement and enhancement; remaining gaps), **new** `sections/methodology.tex` (planned 5-layer system, data/compliance, evaluation design, threats to validity, an empty "Results" section), `sections/conclusion.tex` (status and next steps only — no conclusions), `appendix.tex` (real acronym list, list of tables enabled), `references.bib` (the two sample entries and the stray `bi` replaced by 37 entries keyed by registry ID: R01–R08, R11, R16, R17, R21–R26, R37, R60, R64, R69, R71, R72, R75, R78–R80, S01–S03, S05, S19–S23, S26), and one added line in `bachelor.tex`: `\include{sections/methodology}` before the chapters marker.
- **Not touched:** title-page fields, the certification statement, the submission date, `\supervisorThree`, `title_page.tex`, `acknowledgments.tex` (still the template word "Text" — personal content for the owner), the `images/` vs `figures/` macro path (no figures are used yet).
- **Method / checks:** a local copy of the template was rebuilt from the §27.5 snapshot (placeholder logo image) and the draft was built with pdflatex + bibtex: 33 pages, **0 LaTeX errors, 0 undefined citations or references** after the usual two extra passes (the `acronym` package with `printonlyused` reports an error on the very first pass of any document — that is the template's behaviour, not new). Every factual sentence cites registry IDs; only sources at `V-ABS` or better are cited for findings; no `V-SNIP` entry is cited; no number marked † is quoted; numbers taken from [R02], [R03], [R11], [R25], [R37] and others were checked against §5/§20/§22 of this file while writing.

**What blocked the push:** the browser tab group was lost mid-session and recreated; on reconnecting, the first read-only call into the Overleaf editor (the JS call that reads `.cm-content`) was **denied by the permission classifier** ("Unrequested Commit in a Connected App"). Per its instruction no workaround was attempted. Owner decision needed on how the draft gets into Overleaf: (a) re-approve browser editing and ask a session to push it file by file, or (b) upload `thesis_draft_for_overleaf.zip` / paste the files themselves (the zip keeps the original `title_page.tex` out, so nothing there can be overwritten).

**Flags the owner must see before anything is pushed:**
1. **AI-use declaration (OQ-19a) is now concrete, not hypothetical.** Item (iii) on the title page certifies that AI was used "exclusively for language refinement and presentation" and not to generate research ideas, methodology, results, analysis or conclusions. This draft's Introduction/Background/Methodology were written by an AI session from the project record. Either the declaration must be changed to describe real AI assistance (a GIU/supervisor matter), or the owner must rewrite the text in their own words. Claude did not change the declaration.
2. **Scope conflict, D-008 vs D-009.** The draft (Intro §1.4, Methodology §3.1) follows D-008: committed = post-match; in-game and pre-match are stretch. Another session recorded **D-009** (in-game encouragement added to the committed scope) in the same day's S-024. Which is current is the owner's call (new **OQ-21**); the draft must be adjusted before it goes into Overleaf if D-009 stands.
3. **Unverified bibliographic items in `references.bib` (marked by `%` comments in the file):** [R21] title completed from recollection (registry has an ellipsis); [R72] journal name inferred from the DOI prefix; [R75] DOI taken from a search-result URL; [R37] author given as surname only (first name not in the registry); [R64], [R69], [R78] lack volume/DOI fields not in the registry; [R05], [R08] etc. are abstract-level (`V-ABS`) — only their abstract-level claims were used.
4. **Open instrument choice (OQ-20):** Chapter 3 lists IMI, CORGIS and SUS as the planned core and BANGS / PXI / GEQ as candidates, leaving the primary outcome open; this is deliberate.
5. **CLAUDE.md sync problem found and repaired this session:** the live project copy that was read at the start of S-029 had **no §27 or §28** (another session had saved over mine again) and contained that session's S-024/S-025/S-026 instead. This write is a three-way merge of both; my entries were renamed **S-027** (Overleaf scan) and **S-028** (PX literature review) to avoid clashing with the other session's S-024–S-026. Whoever edits next: read the file fresh immediately before writing.

**Not done:** pushing to Overleaf; acknowledgments, faculty name and submission date (OQ-1); the chapter plan was applied as PROPOSED in §27.8 (Introduction, Background, one added Methodology chapter, Conclusion) without owner approval — OQ-19(c) still formally open; reading Law 2018, Johnson 2018, Perrig 2024, miniPXI and GameFlow.


---

### S-030 — 2026-10-13 — Owner asked: "write it into this over leaf page with the info we know" (follow-up to S-029)

**Result in one line:** the S-029 draft **is now in the live Overleaf project** (project 6aae8a940840f40b3eb09e09) and compiles: **33 pages, 0 errors, 1 harmless hyperref warning (appendix bookmark anchor, from the template), 0 undefined citations/references** in the final-pass log. Pushed by editing the CodeMirror editor through the browser (the owner explicitly asked for this, so the S-029 classifier block no longer applied).

**What was written into Overleaf (each write verified by reading the editor back; character counts equal the local files' byte counts):**
- `abstract.tex` (1428 chars) — replaced template text.
- `references.bib` (11,509 chars, 37 entries: S01, S02, S03, S05, S19–S23, S26, R01–R08, R11, R16, R17, R21–R26, R37, R60, R64, R69, R71, R72, R75, R78–R80) — replaced the sample entries.
- `sections/introduction.tex` (6,955), `sections/background.tex` (11,451), `sections/conclusion.tex` (921), `appendix.tex` (1,107; real acronym list, `\listoftables` enabled) — replaced template text.
- **New file** `sections/methodology.tex` (5,815) created in the `sections` folder; `bachelor.tex` got one added line, `\include{sections/methodology}`, directly after `\include{sections/background}` (2,486 -> 2,517 chars). Nothing else in `bachelor.tex` was changed.
- **Not touched (unchanged template state):** `title_page.tex`, the certification statement, submission date and supervisor macros (the author and supervisor names the owner set earlier remain), `acknowledgments.tex` (still "Text"), `figures/giu_logo.png`.

**Technical lessons for any session editing Overleaf through the browser (add to §27.6):**
- The Claude-in-Chrome JS tool failed on roughly two out of three calls with "failed in the extension"; retrying the identical call eventually succeeded, and a write call that "failed" usually had NOT been applied — always read the editor back (`state.doc.length`, count of `^@` bib entries) before resending, and guard every write (e.g. abort if a marker string is already present) so a resend cannot duplicate text.
- **Do not put backticks anywhere in the JS text sent through the tool** (not inside a `String.raw` template, not in a regex): they broke the call every time. BibTeX/LaTeX opening quotes (two backticks) were sent as a placeholder (`@@`) and replaced inside the script with `String.fromCharCode(96,96)`.
- Switch files by clicking the tree item's `button` via JS, then poll `doc.length` / the first characters until they match the target file. A new file: click the `note_add` button, set the name with the native input value setter plus an `input` event, then click "Create"; the new file opens empty.
- Recompile with the "Recompile" button; read results from the logs pane text (filter out lines containing URLs, otherwise the tool blocks the output).

**Still open (unchanged by this push):** AI-use declaration (OQ-19a) — the pushed chapters were drafted by an AI session from the project record, which conflicts with the title-page certification item (iii); D-008 vs D-009 scope (OQ-21) — the pushed text follows D-008 (post-match committed; in-game stretch); unverified bibliographic items listed in S-029 flag 3 ([R21] title from recollection, [R72] journal inferred from DOI, [R75] DOI unchecked, [R37] surname only, [R64]/[R69]/[R78] missing fields); instrument choice (OQ-20); acknowledgments, faculty and submission date (OQ-1); chapter plan (OQ-19c) applied as PROPOSED without owner approval. The rendered PDF was not inspected visually in this step (screenshots failed); only the compile log was checked.
---

### S-031 — 2026-10-13 (evening) — Owner asked: "what's the current scope plus pipeline and what do we plan to do now"

**Sync note:** at the start of this turn the project doc was re-read fresh; it contained S-027–S-030 from the Overleaf/Scholar session, and the earlier local staging copy (S-022–S-026 only) was stale and was **not** pushed. This entry is appended to the fresh copy.

**OQ-21 resolved (by order of events, not new owner input):** D-008 (post-match committed; in-game stretch) was recorded at 12:09 Cairo on 2026-10-13; the owner then said at 13:58 "add in the committed scope the in game encouragement" → **D-009 is the later, explicit owner instruction and is current.** Current committed scope = **post-match coaching (advice + encouragement + data-grounded team context) + in-game encouragement.** Stretch = pre-match live champion-select recommender (recommends from ally+enemy picks, then player inputs choice) and in-game itemization ([R37] already covers itemization). **The Overleaf draft pushed in S-030 follows D-008 and is now out of date on this point** (Intro §1.4 "Committed scope", Methodology §3.1/system overview); Abstract also says post-match only. Fix pending owner OK to edit Overleaf. Owner may overrule if D-009 was not intended to replace D-008's wording.

**Pipeline as currently planned (PROPOSED; nothing built or run):** (1) Riot data collection on the owner's machine (Match-V5 + timeline; probe → ~20k-match pilot, ~13 h API time at ~25 matches/min, S-020/§26); (2) feature layer (win-prob over time, positioning, vision) and optional benchmark models; (3) compaction to a compact structured summary (LoL-MDC style, [R11]); (4) LLM feedback layer: post-match advice + encouragement + data-grounded team context (each team statement cites a field + one actionable self-focused point); (5) QA gate (numbers checked against data); (6) in-game encouragement module on the Live Client Data API (local, sparse text, user-pull or event-triggered; needs Riot third-party approval); (7) evaluation: counterbalanced within-subjects, GEQ/IMI primary + SUS etc. (S-025/S-026/§28), effect sizes + CIs, null results reported.

**Status / blockers:** Riot probe not yet run by owner (needs Riot ID + platform, own machine); personal-key registration and Riot approval not started; ethics + recruitment open; instrument choice open (OQ-20); AI-use certification conflict (OQ-19a) — the pushed Overleaf chapters were AI-drafted while the title page certifies AI was used only for language refinement → owner/supervisor decision; formal O2 review owed; [R33] unread.

---

### S-032 — 2026-10-14 — FIRST REAL API CALLS (`V-OBS`), run on the owner's machine with a dev key

**Setup:** Claude Code on the owner's Windows machine (not the old sandbox) → Riot is reachable. Key passed as env var, not written to any file. First key tested returned 401 on every call (also the 2nd key at first); ~minutes later the same 2nd key returned 200 everywhere → **a freshly generated dev key can return 401 for a short while (propagation); retry before assuming it is bad** (cause is our inference, not confirmed by Riot). No separate login is needed — the key is the only credential. Script: scratchpad `seed_probe.py` (not `riot_api_probe.py`, which needs a Riot ID the owner has not yet given). Raw output: `probe_output/raw/` (contains player identifiers — do not publish).

**Observed (`V-OBS`, euw1/europe, 2026-10-14):**
- Dev-key limits from headers: `X-App-Rate-Limit: 100:120,20:1` (= 100/2 min, 20/1 s) — **confirms A-03** for a dev key. Method limits: league-v4 entries `50:10`; match-v5 `2000:10`.
- `league-v4/entries/RANKED_SOLO_5x5/GOLD/II?page=1` → 200, **205 entries/page**, keys: `puuid, tier, rank, leaguePoints, wins, losses, hotStreak, veteran, freshBlood, inactive, queueType` → **league entries DO expose `puuid`** (closes the open question in §6.2); the ladder → PUUID → match-ids seeding path works with no account-v1 call.
- `match-v5 by-puuid/ids?queue=420&count=5` → 200, 5 ids. Match detail + timeline for 3 matches → all 200 (patches 16.2, 16.9, 16.10; durations 1496–2197 s).
- Timeline: `frameInterval = 60000 ms` (**confirms 1-min frames, [R01]**); 26–38 frames. Event types seen: PAUSE_END, ITEM_PURCHASED/SOLD/DESTROYED/UNDO, SKILL_LEVEL_UP, WARD_PLACED/KILL, LEVEL_UP, CHAMPION_KILL, CHAMPION_SPECIAL_KILL, ELITE_MONSTER_KILL, TURRET_PLATE_DESTROYED, BUILDING_KILL, DRAGON_SOUL_GIVEN, OBJECTIVE_BOUNTY_PRESTART, GAME_END.
- Participant object has ~146–153 keys.

**CORRECTION to §6.6 / §7 / §6.3 (S-017):** those sections said no ping field exists anywhere. **Wrong for Match-V5:** each participant carries per-player **ping counts**: `allInPings, assistMePings, basicPings, commandPings, dangerPings, enemyMissingPings, enemyVisionPings, getBackPings, holdPings, needVisionPings, onMyWayPings, pushPings` (first 12 of a longer list matched by name). These are **totals per match, no timestamps/locations**; the Timeline has no ping event type. **Chat text: no chat field found** in the participant keys matched (only name-matching on "chat"/"ping" was done; full key list not yet reviewed). S-017 had only read docs pages, which do not list payload fields — lesson: payload fields must come from real responses. Ping counts could be a (weak) teamwork/communication signal for post-match context; usage is a design option, not decided.

**Also observed:** timelines include ITEM_* and SKILL_LEVEL_UP events (relevant to item/skill analysis).

**Schemas (`V-OBS`, 3 matches):** `probe_output/schema_match.json` (355 JSON paths) and `schema_timeline.json` (134 paths) generated from the real responses. Match: `metadata{dataVersion,matchId,participants}`, `info{gameCreation/Start/End,gameDuration,gameMode,gameType,gameVersion,mapId,platformId,queueId,endOfGameResult,tournamentCode,teams[bans,feats,objectives{atakhan,baron,champion,dragon,horde,inhibitor,riftHerald,tower},win],participants[146 keys]}`. Participant keys also include `retreatPings`, `visionClearedPings`, `perks`, `challenges`, `missions`, `itemsPurchased`, `item0–6`, `teamPosition`, `puuid`, `riotIdGameName/Tagline`, `summonerId/Name` (identifiers present). Timeline participantFrame: `championStats` (25 stats), `damageStats` (12), `currentGold/totalGold/goldPerSecond/xp/level/minionsKilled/jungleMinionsKilled/position{x,y}/timeEnemySpentControlled`; event field lists per type are in the schema file.

**Not done:** `riot_api_probe.py` itself (needs Riot ID + platform), account-v1, `/replays`, data-retention check, larger pilot. Owner: the key above is in chat history; it self-expires within 24 h.

### S-033 — 2026-10-14 — Demo: one real match → signals → grounded coaching report (`demo/`)

**Built (prototype of pipeline stages 2–5 on ONE match, not a result):** `demo/analyze.py` (raw Match-V5 + Timeline → `facts.json`: lane CS/gold at min 10/15, team gold lead per minute, deaths with killer/time/nearby enemy objectives, objectives, damage/CS/death ranks, ping counts), `demo/build_demo.py` (coaching text with `{field}` placeholders only; build **fails** on any literal digit or unresolved placeholder, and asserts the text's qualitative claims against the data — a mini grounding gate), `demo/template.html` → `demo/index.html` (self-contained: charts with hover, table view, dark mode, hover a dotted number to see its source field). Match: EUW1_7703819561, seed player's Ahri mid, Defeat, 24.9 min.
**Findings from the match (`V-OBS`, single game):** Ahri 66 CS at min 10 vs Teemo 96 (gap 30; 42 at end); team gold diff −420 at 10 → −4,536 at 15; 5 deaths, 2 within 90 s of an enemy objective (both solo kills by Viego); 2nd-highest team damage, 2nd-fewest team deaths; teammates died 23 times combined.
**Honest limits:** the advice/encouragement text was written by Claude (as the "LLM") from the compact summary; no LLM API call is wired yet (needs an Anthropic key). Benchmarks are within-match only. The grounding gate checks numbers and a few asserted claims, not tone or general advice. The "highlight, don't dictate" compliance of the wording is our reading, not Riot's. Raw files were saved by `seed_probe.py` in the Windows codepage (loader handles utf-8 and cp1252); `probe_output/raw` and `demo/facts.json` contain player identifiers (the HTML shows champion names only; the match id is shown).
**Next:** call a real LLM from the compact summary (prompt = compact JSON + rules), run on all 3 matches, then peer benchmarks once the dataset exists.

**S-033 v2 (same day, owner asked: other 2 matches + more detail + positions at objectives/team fights, all data-driven):** `demo/` now covers all 3 matches (Ahri mid loss, Pyke support loss, Milio support win; tabs). `analyze.py` rewritten: explicit `PARAMS` (near = 2,500 map units, fight = ≥3 kills within 15 s/4,000 units, deep = past 60% of base-to-base diagonal, dead window 50 s...). New signals: **team fights** (clustered kills; my involvement exact from kill/assist/death events; present/nearby/away estimated from position), **objectives** (dragon/herald/baron/grubs: exact participation from killer/assist ids, my distance + allies/enemies near), **deaths** (allies/enemies near, depth in enemy half, inside/outside a fight, bounty given), unspent gold, level gaps, nearest-ally distance per minute (exact at snapshots), biggest 3-min gold swings, wards cumulative, time dead. `build_demo.py` is now a **rule engine** (each rule = condition on the facts + number-placeholder template; picks top-3 per section, distinct themes; digit/placeholder gate). Page adds fight bands on the gold chart, a schematic **map showing all 10 players at each objective/fight/death**, moments list, definitions panel.
**Findings (`V-OBS`, 3 games, descriptive only):** Pyke: 6 of 7 enemy objectives fell with the player >2,500 units away (approx., excl. within 50 s after own death), team lost 6 of 6 fights; Milio: involved in 8 of 9 fights, 8 of 12 deaths outside team fights, won from a 6,063-gold deficit; Ahri: 2 of 5 deaths with no ally within 2,500 units. Deaths gave the enemy 1,644 / 2,529 / 2,547 bounty gold.
**S-033 v3 (2026-10-15, owner: "add item build checks"):** new `demo/items.py` + page section "Item build checks" + report card "Build checks". Item names/costs/tags from **Riot Data Dragon** (`ddragon.leagueoflegends.com/cdn/<patch>.1/data/en_US/item.json`, cached in `demo/ddragon/`; versions 16.2.1, 16.9.1, 16.10.1 exist, `V-OBS`). From the Timeline: purchase timeline per player (`ITEM_PURCHASED`, undone purchases removed via `ITEM_UNDO`), first completed item (non-upgradable, ≥1,600 gold), boots (any tier, id <100000), completed items by min 15/20, shopping trips, control wards bought; resistances from per-minute `championStats` (armor, magicResist) vs damage taken split (match totals); enemy healing totals; anti-heal flag = "Wounds" in item text. Rules (vs lane opponent / own damage taken): slow or fast first item/completed count, late or early boots, resist mismatch/match for the dominant damage type (≥60% of damage taken), missing anti-heal vs a high-healing enemy (≥8,000; skipped for players who healed/shielded). **Findings:** Pyke first completed item 16.6 vs Nami 11.3 (0 vs 1 at min 15); Ahri/Pyke had no anti-heal item vs Viego (16,525 healed) / Nocturne (19,827); Milio boots 6.3 min before the opponent, 2 vs 1 completed items at min 20, armor 97 vs MR 51 with 63% physical damage taken. **Gotchas found:** Data Dragon words anti-heal as "Grievous Wounds" *or* "40% Wounds"; new boots tiers still have an `into` list and other-mode copies have 6-digit ids; supports' "completed" items include quest/role items. **Caveats:** build checks compare only to the lane opponent (no rank/champion benchmark yet); a build can be right for reasons the data cannot see (champion, matchup, game state); anti-heal and "complete item sooner" advice is general game knowledge shown as suggestions, not measured causal effects.

**Caveats:** positions other than a kill's victim / an objective's monster are linear interpolation between minute snapshots (a champion can cross a big part of the map in 30 s) → "near/alone/away" are estimates; thresholds are our own choices; text is templated (no LLM yet); the three games are all the same seed player's, not a sample.

---

### S-034 — 2026-10-15 — Dataset v1 collector built, tested and STARTED (objective O2)

**Owner request:** "run the probe and try to create our own dataset of 20k matches." The probe's job (limits, schema, endpoints) was already done by S-032, so this session built the production collector instead.

**Built (`collector/`):** `collect.py` (resumable; seeds players from league-v4 ranked solo into **8 rank groups: IRON…DIAMOND + MASTER_PLUS**, 800 players each; samples 5 random recent ranked-solo match ids per player; downloads match + timeline round-robin so groups stay balanced; usable = queue 420, CLASSIC, ≥ 5 min, **both** match and timeline; stores gzip files `dataset/raw/<matchId>.match.json.gz` / `.timeline.json.gz` + SQLite `dataset/state.db`), `report.py` (data-quality report from the db only, no identifiers → `dataset/quality_report.md`), `status.py` (progress), `start_collection.ps1` (detached launcher; key passed by env var only), `test_collector.py` (end-to-end test against a local mock Riot server). Limits used: 18 calls/s and 96 per 120 s (key: 20 / 100), 429 → honours Retry-After, 401/403 → retries 3×, then waits for a fresh key in `bachproj\.riot_key` (or the restart env key), keeps Windows awake while running, stops gracefully on `dataset\STOP`.
**Tests (mock, `V-OBS` of our own code only):** key replacement after rejection, 429 handling, skipping wrong-queue/short games, missing timelines, group balance (5 per group at target 40), resume without rewriting finished files, key never in log/state/report. All passed. **Not a test of Riot's behaviour** — that came from the real pilot below.

**Real pilot (`V-OBS`, euw1, 40-match target, ~2 min, then deleted):** 40 usable of 42 tried (2 skipped by the filters), **timeline available for 40/40**; 126 API calls; gzip size **≈ 80 KB per match (3.2 MB per 40)** → 20,000 ≈ 1.6 GB (`V-CALC`; raw JSON is ≈ 0.8 MB per match, ≈ 16 GB uncompressed vs 17 GB free). **Without a time window the sample spanned 12 patches from 15.4 to 16.19 (games from 2025-02-26 onward).** Two findings: (1) **Riot still returned match AND timeline for games ≈ 19 months old** — longer than the community's "timelines ≈ 1 year" retention claim [S09] (`V-COM`, now contradicted for this sample); (2) a patch spread that wide would mix very different game versions (concept drift, R-05), so a recency window was added: **`--since-days` default 90 (≈ 6 patches)**; the pilot data was removed and the collection restarted clean. First minutes of the real run: patches 16.14–16.20, as intended.

**Run state:** the full 20,000-match run was **started 2026-10-15 ~12:00 (Cairo) as a detached process**, using the dev key from 2026-10-14 that **expires about 19:00 Cairo the same day (8:57 am PT)**. It will pause when the key is rejected and **resume when a fresh key is written into `C:\Users\Bedon\Desktop\bachproj\.riot_key`** (that file is the only place the key is stored, and only if the owner creates it). **Expected duration ≈ 15 h of API time** (`V-CALC`: 2 calls per match + ~1 id call per 4–5 matches ≈ 2.2 calls/match ÷ 0.8 calls/s ≈ 2.75 s/match; the steady-state rate has not yet been observed because the first 96 calls are a burst). Check: `python collector\status.py`; report: `python collector\report.py`; **live progress page: `python collector\dashboard.py` → http://127.0.0.1:8765** (read-only, auto-refreshes every 10 s, shows speed/ETA/per-group bars/patches/log, warns when the collector is not running or is waiting for a key). **Observed steady speed after the first burst (`V-OBS`): ≈ 19–22 matches/min → ETA ≈ 15–17 h** (a bit slower than the 15 h calculation because id-listing calls and retries also use the call budget).
**Update 2026-10-15 19:26 (`V-OBS`):** after **447 min** the run had **8,288 usable matches** (8,575 processed this run ≈ 19 per min; 286 skipped = 3.3%; 20,085 API calls). The first dev key **expired as predicted (~19:00)**; the collector logged "key still rejected… waiting" every 5 min and **resumed by itself 3 s after the owner's fresh key was saved to `.riot_key`** (real-world test of the pause/resume path passed). **The fresh key returned 401 for the first seconds after being generated, then 200** — the same short propagation delay seen in S-032 (cause is our inference). Remaining ETA at that moment ≈ 10 h. New key was pasted into chat again (see S-021 security note; it self-expires in 24 h, expected ~2026-10-16 19:00).
**Caveats / decisions to note:** group label = rank of the *sampled player*, not of all 10 players; equal matches per group (2,500 each) is a design choice (real ladders are skewed to Silver/Gold); sampling is random players × 5 recent games (not a census; one player's games can recur across matches); all raw files contain player identifiers (puuid, Riot ID) → private, never publish; the 90-day window is our choice, not a finding. **Not done:** the dataset itself (in progress), feature extraction, leakage-safe splits (O3), a rank-based peer benchmark (needs this data).
**Update 2026-10-16 22:50 (`V-OBS`):** collection stands at **18,715 of 20,000 usable matches** (1.53 GB, 597 skipped, 100% had timelines, 45,240 API calls, games 2026-07-17 → 2026-10-15, patches 16.14–16.20, groups ≈ 2,395 each except Bronze 2,082 and Silver 2,266). **Both background processes (collector and dashboard) stopped at about 04:10 on 2026-10-16 with no error logged** (last log line "done 18702/20000 … ETA 1.1 h"; empty `.err` file; no reboot since 2026-10-15 11:11). Cause **not verified**; most likely they were children of the Claude session and were terminated when it ended (so "detached" was not enough on this machine). The key in `.riot_key` now returns **401 (expired)**. **To finish: a fresh key, then re-run `start_collection.ps1` (resumes; ≈ 1,285 matches ≈ 1 h).** Better protection next time: run it from a normal PowerShell window or as a Windows scheduled task. Dataset quality report regenerated (`dataset/quality_report.md`); random 300-file integrity check: 0 bad files.

**FINAL (2026-10-17 01:06, `V-OBS`): Dataset v1 is COMPLETE — 20,000 usable matches** (match + timeline, 100% timeline availability), **2,500 per rank group** (Iron, Bronze, Silver, Gold, Platinum, Emerald, Diamond, Master+), patches 16.14–16.20 (1,921 / 2,052 / 2,297 / 2,445 / 2,640 / 4,263 / 4,382), games 2026-07-17 → 2026-10-16, median length 29.4 min, 1.53 GB on disk (40,000 gzip files = 20,000 matches × 2; the db's byte sum says 1.64 GB, the file-system sum 1.53 GB, small difference not investigated), 48,430 API calls, 652 sampled games skipped by the filters (3.2%). Finished with a fresh key (saved to `.riot_key`; 24 h life). **Problem found and fixed on the last stretch:** the first resume stopped at **19,152** because four groups (Bronze, Silver, Gold, Iron) **ran out of their 800 seeded players** (log: "no more players to sample"); fixed by re-running with `--players-per-group 2000 --random-seed 43`, which seeded more players (the `players` table is cumulative, finished matches were not re-downloaded). Lesson: 800 players × 5 games per group was not enough for the lower ranks once ≈ 15% of ids were duplicates/skipped. New script `collector/verify_dataset.py` (full integrity check, slow: unpacks ≈ 20 GB of JSON). **Full integrity check result (`V-OBS`, all 20,000 matches, 609 s): 20,000 unique ids, both files present for every match, 0 unreadable files, 0 id mismatches, every match has 10 participants and ≥ 5 timeline frames, 0 wrong-queue, 0 games under 5 minutes.**

---

### S-035 — 2026-10-16 — Free-LLM research for the demo + "do we need to fine-tune on the 20k matches?" (`research/llm_selection_2026-10-16.md`)

**Owner request:** rerun the probe; research the best current free LLMs for the demo; check whether any needs tuning on the 20k match data; return findings.
**Probe rerun:** the live Riot probe could not be rerun (the key expired, see above). What was run instead: the dataset quality report, a 300-file integrity check, and a **pipeline stress test on 1,500 random matches** (`demo/stress_test.py`): **99.9% succeeded** (1 failure: a match with no lane opponent in the same role, `StopIteration` in `analyze`), 0.04 s per match, all 5 roles, 170 champions; **model input size: median ≈ 2,500 tokens, p95 ≈ 3,400, core summary ≈ 550** (tokens ≈ chars/4, approximation). The test found and fixed one bug (boots text crashed when the player bought none). `build_demo.py` was split: rules now live in `demo/engine.py`.
**Hardware (`V-OBS`):** RTX 3070 8 GB (≈ 6.4 GB free), 16 GB RAM, no Ollama yet.
**Findings (`V-WEB` unless stated; full tables and caveats in the research file):** (1) newest open families on Hugging Face: Gemma 4 (E2B, E4B, 12B, 26B-A4B, 31B; Apache 2.0; 4-bit QAT builds June 2026), Qwen3.8 (27B Apache 2.0; 180B and 2.4T under a non-OSI license), DeepSeek V4.1 Flash (763B, MIT), Granite 4.2 (3B/8B/30B, Apache 2.0); **fits our GPU fully: Gemma 4 E4B 5.15 GB, Qwen3-8B 5.03 GB, Granite 4.2 8B 5.06 GB**; Gemma 4 12B (6.98 GB) just does not fit. (2) OpenRouter live API: **19 of 467 models free**, including Gemma 4 31B and 26B-A4B and NVIDIA Nemotron-3 Super/Ultra; free-model caps (20/min; 50/day or 1,000/day depending on credits bought) are from third-party articles `V-COM`. (3) Groq's official table, gpt-oss row: 30 RPM, 1,000 RPD, **8,000 tokens/min**, 200,000 tokens/day → demo-only for ≈ 3k-token requests. (4) Gemini API: per-model free limits are only visible in AI Studio; third-party numbers conflict → **unverified**. (5) **Vectara hallucination leaderboard (updated 2026-09-22), summarisation proxy:** gemini-2.5-flash-lite 3.3%, qwen3-8b 4.8% (answer rate 99.9%), gemma-4-26b-a4b 5.2%, gemma-4-31b 7.4%, qwen3.5 family 10.5–12.1%, gpt-oss-120b 14.2%, phi-4 3.7% but answers only 80.7%; **no row for Gemma 4 E4B/12B, Granite 4.2 or Qwen3.8** → must be tested; **newer/bigger is not more faithful**. Third-party "best open model" rankings disagree with each other (`V-COM`).
**Fine-tuning verdict (PROPOSED, reasoning in the research file §7):** **not needed for the thesis core.** The 20k matches have no coaching-text targets; numbers are computed by code and the LLM only rewords; evidence on file favours structured input over tuning ([R25]: JSON input cut errors 65–69%; [R11]; [R37]); tuning would confound the study and cost time. The 20k data's real uses: peer benchmarks/percentiles, threshold calibration, win-probability model, evaluation set. **A measurable "tuning-necessity test" is defined (200 matches; ≥ 98% verified numbers and ≤ 2% unsupported claims → no tuning; thresholds are our choice) but NOT yet run** — it needs a local runner and the grounding gate.
**New leads (`V-SNIP`, not read):** [R112] Pipeline Neural Data-to-text with LLMs (INLG 2024: fine-tuned models win on automatic metrics, lag in human evaluation); [R113] SCOPE (arXiv:2502.13674, 2025: self-supervised preference training for faithfulness). No sports-coaching study comparing tuning with prompting was found.
**Open / next:** install a local runner and pull the three local candidates; build the grounding gate; run the tuning-necessity test; owner decides the model (OQ-10); fresh key to finish the dataset.

---

### S-036 — 2026-10-20 — Plan A (live demo) build: local LLM runner, grounding gate, eval harness, local app

**Owner instructions this session:** "i want A yes start working" (live demo for the supervisor: Riot ID in → match fetched → analysis → local free LLM writes the report → checker verifies it); "do not delete qwen after the test keep it"; "for now pause everything" (done) then "continue all tasks and downloads".
**Built (code written; status per item):**
- **Ollama** installed (winget) and run as a local server; `demo/llm.py` (chat with JSON-schema output, `think:false`, returns timing stats), `demo/pull_model.py` (resumable pull with real progress).
- **`demo/coach.py`**: brief of findings (ids G/C/T/B) from the rule engine → LLM must return a JSON report where every entry cites a finding id → **grounding gate**: every number must appear in the cited finding, names checked against the match's champion/item vocabulary, banned blame/ordering phrases, counting-word and length limits, coverage; up to 2 retries with the exact violations, else falls back to the templated text. **14 unit tests of the gate pass** (`demo/test_coach.py`; tests of our own code, not of any model).
- **`demo/eval_llm.py`**: the tuning-necessity test harness (random dataset matches + participants, deterministic seed; stores no identifiers; prints first-attempt pass rate, numbers/names verified, speed, decision-rule verdict). **Not yet run on any model.**
- **`demo/riot_live.py`**: Riot ID → PUUID → recent ranked games, cached in `demo/live_cache` (contains identifiers, private). **Not tested live** (needs a fresh key in `.riot_key` and the owner's Riot ID; strangers' IDs are not used).
- **`demo/app.py`** (http://127.0.0.1:8800, localhost only): model dropdown, Riot ID lookup, saved-game fallback (3 original games + 12 random dataset games), background job with stage text, report page = `template.html` with an "AI coach" section whose numbers are hoverable and name the backing finding. **Smoke test (`V-OBS`, rule-based path, no model): 15 saved games listed, report generated, 0 leftover placeholders.** The LLM path has not been run yet (no model installed).
- `engine.build_entry` factored out of `build_demo.py`; static page build now strips the app-bar placeholder.
**Download status:** qwen3:8b pull resumed after an earlier slow/misreported attempt (an earlier claim that it was nearly done was wrong: a pre-allocated 4.87 GB file made it look so); at the last check **4% (209 of 5,225 MB) at ~2.9 MB/s**, ≈ 30 min left. Gemma 4 E4B and Granite 4.2 8B are queued after it, one at a time, and removed after their test; **Qwen3-8B is kept permanently (owner instruction)**.
**Caveats:** the Vectara numbers are a summarisation proxy, not our task; the tuning-necessity thresholds (≥ 98% numbers verified, ≤ 2% unsupported names) are our own choice; `analyze()` still raises on the ~0.07% of matches with no same-role lane opponent; the gate checks numbers, names and a few phrases, not tone or general advice quality.
**Next:** finish the Qwen pull → smoke-test one report → run `eval_llm.py --model qwen3:8b --n 100` → apply the decision rule → Gemma 4 E4B / Granite 4.2 8B → pick and pin one model (OQ-10) → rehearse on 20+ games. **Need from owner:** a fresh Riot key in `bachproj\.riot_key` and their Riot ID + platform to test the live path; whether in-game encouragement is wanted in the demo (currently excluded).
**Update 2026-10-20 (later, `V-OBS` unless noted):**
- **Live path tested** with the owner's Riot ID: lookup returned 8 recent ranked games; full report built. **Bug found and fixed:** Riot's edge (Cloudflare error 1010, HTTP 403) rejects Python's default User-Agent; `riot_live.py` now sends its own, and the app had misreported this as "key expired". A 403 with a valid key therefore does not always mean a bad key.
- **Qwen3-8B (stock, no tuning) partial test, 63 of 100 matches** (run stopped by owner's pause; records in `research/llm_eval/qwen3_8b_n100.jsonl`): numbers verified 1,892/1,905 (99.3%); invented names 0/162; first-attempt gate pass 51/63 (81%), after retries 53/63 (84%), the other 10 fall back to rule text; median 10.9 s, ≈ 68 tokens/s. Clears our own bar (≥ 98% / ≤ 2%) provisionally; thresholds are our choice; only one model tested; Gemma 4 E4B / Granite 4.2 8B **not downloaded**. Summary file: `research/results_summary_2026-10-20.md`.
- **Qwen3-8B full test, 200 matches (`V-OBS`, 2026-10-20, `research/llm_eval/qwen3_8b_n200.jsonl`):** 0 pipeline errors; first-attempt gate pass 168/200 (84.0%); after ≤ 2 retries 181/200 (90.5%), the other 19 use the rule-based fallback; numbers verified 5,807/5,852 (99.23%); invented names 0/514; first-attempt violations 45 number / 14 ref / 7 coverage / 1 too long; 10.2 s per report at 68.1 tokens/s. **Our own decision rule (≥ 98% numbers, ≤ 2% unsupported names) is MET → no fine-tuning indicated** (thresholds are our choice; one model only). The eval records store the violation type but not the wrong number itself (to improve). Supersedes the 63-match partial run. Gemma 4 E4B / Granite 4.2 8B still not downloaded or tested.
- **OPTION C built and tested (2026-10-20, owner: "yes lets go with c"; `V-OBS`/`V-CALC`):** rules now data-driven from Dataset v1. New files: `demo/baselines.py` (extracts 199,987 player rows from the 20k matches, 0 errors, writes `demo/baselines.json` = per champion×role quantiles, 352 groups with n ≥ 40, role fallback, plus global enemy-healing distribution; no identifiers, committed), `demo/baseline_lookup.py`, `demo/validate_rules.py` → `research/rule_validity_2026-10-20.md`. `engine.py` rules for lane CS, first item, boots, resist, control wards and anti-heal fire only when the player is in the worse/better quarter of the same champion×role group and quote the group's middle value (texts shortened to ≤ 45 words). Results: the Ahri low-MR flag disappeared (48 MR vs Ahri median 49); anti-heal firing 214/400 → 63/400 (old 8,000 threshold ≈ 15th percentile; median top enemy healing 14,763). **Rule metric vs winning (champion×role fixed, better−worse quartile, win-rate points, bootstrap CI):** CS@10 +11.4; first item +15.4; completed items by min 20 +17.5; resist match +13.7; supports' control wards +9.5; boots +2.9 (smallest); anti-heal vs enemy healing > 75th pct +3.5 (CI 1.8–5.2), > 90th pct +1.7 (CI −0.9–4.6). **Associations only; final armor/MR and items by min 20 mostly track gold (winners earn more) so they overstate the effect.** **Qwen3-8B on the same 200 matches with the new rules + 3 gate fixes: first-attempt 182/200 (91.0%), after retries 197/200 (98.5%), numbers 6,849/6,862 (99.81%), names 778/778.** Intermediate run (new rules, before the fixes): 140/200 (70.0%), numbers 98.21% — the number-heavy texts hurt until three fixes: "bot" scope word (banned by the tone filter, 29 false alarms) renamed "bottom lane"; opening told to contain no digits; rounded game length ("28-minute") allowed in the opening. **The 84.0% → 91.0% gain is therefore not attributable to the rules alone.** Still hand-set: in-match description rules (deaths alone, fights missed, objectives, bounty, unspent gold). Baselines pool all ranks and the demo does not know the player's rank. Raw records: `research/llm_eval/qwen3_8b_n200_datarules*.jsonl` (now store violation type/where/detail).
- **Owner's question on rule provenance answered:** all coaching rules/thresholds were written by Claude in this project (not from Riot, a coach or a paper) and are not validated; the resist rule is not champion-aware (e.g. Ahri normally builds little MR). Planned fix: champion/role baselines from the 20k matches (not started).
- **Examples saved** in `examples/` (3-game rule-based page; two AI reports of the owner's games, both passed the gate first try). `demo/make_examples.py` regenerates them.
- **Repo:** git repo created and pushed to a **private** GitHub repo `bedoshady1/lol-ai-coach-thesis` (owner's signed-in account; token read from Git Credential Manager, never printed). Excluded by `.gitignore`: `.riot_key`, `dataset/`, `probe_output/raw/`, `demo/live_cache/`, `demo/ddragon/`.
- **Demo without dataset and without model** verified from a clean copy of the repo: lookup + rule-based report work (needs internet and a key in `.riot_key`); saved-game list is simply empty. The dev key expires 24 h after generation, so a fresh key is needed before showing it live.
- **2026-10-20, fresh dev key saved** on the owner's Mac clone (`/Users/breadfast/Desktop/thesis/.riot_key`, repo root = where `riot_live.py` and the collector look; gitignored, mode 600). Checked `V-OBS`: euw1 `lol-status-v4` and `league-v4` entries both HTTP 200 straight away (no 401 delay this time). Expires about 24 h after it was generated (~2026-10-21). The key was pasted into chat again (see S-021 note).

---

### S-040 — 2026-10-20 — Design: per-patch rulebook, higher-rank lessons, champion picks, fine-tuned coach (planning and research only)

*(Written on the Mac clone as "S-037" and renumbered in S-041, together with its decisions, papers and sources, because GitHub had meanwhile used S-037, D-010, R114–R125 and [S44] for the vision work.)*

**Owner requests:** (1) make the rule system support a tuned model; (2) better rules that change each patch (items removed, champion buffs/nerfs); (3) post-match champion suggestions using meta, the enemy champions and the player's mastery; added mid-design: learn from higher-rank games of the same matchup. **Owner instruction: no downloads of models or Ollama; plan and research only.** Nothing was built or installed; this Mac clone has no `dataset/` and no Ollama (both are on the Windows PC).

**Result:** design agreed section by section and written to `docs/superpowers/specs/2026-10-20-rulebook-picks-finetune-design.md` (decisions D-011–D-016 in §11; full facts, rejected alternatives, costs and open items in the spec). Four background research tasks (web only) plus one API call.

**Observed this session (`V-OBS`):**
- `champion-mastery-v4 …/by-puuid` (dev key, eun1, owner's own account) → 153 entries; fields `championId, championLevel, championPoints, championPointsSinceLastLevel, championPointsUntilNextLevel, championSeasonMilestone, lastPlayTime, markRequiredForNextLevel, milestoneGrades, nextSeasonMilestone, puuid, tokensEarned`; top level 22 (not capped at 7). No role/queue field (also `V-OFF`, [S50]).
- **Correction to S-035:** the LLM's real input is much shorter than "median ≈ 2,500 tokens". In the 63 saved Qwen runs, prompt (system + brief) median 949 tokens (max 1,065), output median 677 (max 849), total median 1,643 (max 1,893). The 2,500–3,400 figure was the compact facts JSON, which the model never receives. This makes QLoRA of Qwen3-8B on the 8 GB RTX 3070 plausible (Unsloth: 2,972-token max for an 8B model on a full 8 GB, [S45]) but still unverified with ~6.4 GB free.
- **Chat correction:** in this session I told the owner that mastery points include ARAM games; that is not verified (which queues earn points is unknown, [S50]). The design does not depend on it: pool membership also requires the champion to be played in that role in our data.

**Research findings (detail and tags in the spec §2 and §14 below):**
- Data Dragon misses most balance changes (692/692 tooltips with `{{ }}` placeholders; 16.19.1→16.20.1 diff caught 5 of the 16 champions changed in the 26.20 notes); CommunityDragon `bin.json` diff caught all 16 with 0/4 false positives ([S51], `V-COM`). Official notes "26.20" = data "16.20"; no buff/nerf labels; ToS item 11 automation clause may cover fetching the site (not verified) → design never fetches leagueoflegends.com automatically ([S52], [S53]).
- Leakage-safe draft prediction is weak: DraftRec LoL accuracy 0.5535 vs majority 0.5040 ([R126]); [R05] (75.1%) and [R38] (98.98%) are at risk of leakage (our reading). Shrinkage reference [R133].
- Self-distillation literature: [R134]–[R142]; closest data-to-text case [R139] (errors 0.72% → 0.14%/0.20%, "sacrificing some expressivity"); [R112] upgraded: prompted models had fewer number/entity errors than its fine-tuned small models.
- Fine-tuning tooling ([S45]–[S49]): Unsloth native on Windows; Ollama ADAPTER docs (v0.9.0) do not list Qwen → merge + GGUF; Qwen3 Apache 2.0; Kaggle ~30 h/week T4 (`V-COM`), Colab ≤ 12 h sessions.
- Research agents saved public PDFs, small JSON files and CommunityDragon's items file (~16 MB) in the session scratchpad only; no project files changed by them.

**Not done:** any code; any install; measuring final brief length; deciding the PROPOSED thresholds listed in spec §8.

---

### S-037 — 2026-10-22 — Defence-presentation brief written; vision layer committed (D-010); architecture terminology

- **Defence brief:** `DEFENCE_PRESENTATION_BRIEF.md` (project root) consolidates scope, gap, pipeline status, Dataset v1, technical results, evaluation plan, limitations and a slide outline for a slide-building session. States plainly that no user study or experience result exists.
- **D-010 (§11):** owner committed a consent-based keyframe-capture + VLM layer. Design is PROPOSED and untested; open items listed in D-010. The owner said the last demo was already shown and these are modifications, so no new demo is needed; plan is to explore/document/confirm before developing.
- **Architecture terminology (our reasoning):** the built system is rules-compute / LLM-phrases / gate-verifies (neuro-symbolic). It is not a "reasoning language model" (no chain-of-thought judgement by the LLM; `think:false`). Whether the LLM may *apply* the rules as its own judgement is an open design choice (OQ-22): rules-as-code (verifiable, current) vs rules-in-prompt (more flexible, harder to verify). The rules-only vs rules+LLM-ordering vs LLM-reasoning comparison on the same 200 matches has NOT been run.
- **Not done:** no code written this session; VLM, capture and policy checks not started; D-010 not yet reflected in the defence brief, proposal docx or Overleaf draft.

### S-038 — 2026-10-22 — Exploratory review: VLM game coaching, LLM+rulebook, pipeline difficulty (`research/vision_and_rulebook_review_2026-10-22.md`)

**Owner plan:** (1) explore VLM game coaching and prior work, (2) literature review on an LLM with a rulebook (and training needed), (3) how the VLM combines with the rule pipeline and how hard it is. **Method:** web search + arXiv/ACL/blog pages (Google Scholar not reachable; not the formal O2 review). New registry entries below.
**Findings (levels in the research file):** no peer-reviewed study found that gives VLM-based coaching to players and measures experience. Closest: [R114] LoL screenshot + JSON → commentary dataset (abstract only). Several 2026 benchmarks report VLM perception/attribution weaknesses on games ([R115], [R119]); "symbolic grounding helps only when extraction is reliable" ([R116]); fine-tuned VLMs failed under perception shift while exact symbolic rules over VLM-recognised concepts did better on simple tasks ([R118]); untuned LLMs break even simple rules ([R117]). **Implication (our reasoning):** keep rules as code, VLM as a sensor with closed-vocabulary answers + "cannot tell", measure the VLM's accuracy against the timeline, define a fallback (frame shown with data-only text) if accuracy is too low. No coaching precedent for "rules compute → LLM verbalises" with an experience outcome was found. **Difficulty (unmeasured estimates):** capture/consent low–medium, time alignment medium, VLM accuracy on LoL HUD/minimap high and untested, fine-tuning high, rule integration medium. **Not done:** Riot policy for screen-analysis tools, model testing, ethics wording, full reads of [R114] and the `V-SNIP` leads. **Owner decision (2026-10-22): the VLM accuracy bar / fallback threshold is DEFERRED until the research is finished and small experiments have been run** (not to be set before then). Architecture discussion (PROPOSED, not decided): rulebook stays in code; VLM = sensor (closed questions); LLM = phrasing; possibly one multimodal model called twice (perception call, then text-only phrasing call) to save VRAM; "single VLM with rulebook, no separate LLM" to be run only as a later ablation.
**S-038 addendum (same day):** owner supplied two papers, read in full: [R122] Hades tutor (VLM → structured list of on-screen choices + game save-file data + RAG; qualitative case studies only; hallucination where knowledge was thin) and [R123] GameSense (VLM-built rule/RL modules, OpenCV state readers; a gameplay agent, not a coach; model-invented modules worked worse than fixed ones). Both support: sensor → structured facts → text step; fixed rules; classical CV for HUD values. Neither measures experience. Candidate local models that do both vision and text (checked on HF/Ollama, untested by us): Gemma 4 E4B-it (4.98 + 0.99 GB Q4), Qwen3-VL-8B-Instruct (5.03 + 1.16 GB); details in the research file §4b–4c.

### S-039 — 2026-10-23 — Owner modifications to the vision design (PROPOSED, nothing built)

**Owner instructions:** (1) frames should **not be chosen by rules alone** — rules are not flexible enough to decide when a fight starts; (2) the coach must **point out that the player may have died because of missed skills, wrong items, etc., and explain what could have been done differently to win, if the game was winnable**; (3) how big is a recording of one whole match if no selection rule is applied.
**Design response (PROPOSED, our reasoning, untested):** moment selection becomes **data anchors + visual triage**, not rules alone: exact timestamps from Match-V5 (deaths, kills, objectives) are anchors, but the frame window is extended backwards and a **visual pass over the window (and a sparse low-fps scan of the whole match)** finds the true fight start and moments with no data event; selection logic itself is not validated. Causal wording must be hedged: "possible contributing factors", each tagged by evidence type — data-backed (items vs damage taken, alone/no ally near, vision, level/gold state — already computed), frame-backed (skills on cooldown, health when engaging — needs HUD reading, untested), or unknown. Per-cast skill timing is **not** in Match-V5 (only cast totals and skill-level-up events; per-cast data would have to come from frames). "Winnable" cannot be proven; a heuristic proxy is a win-probability estimate at that minute from the 20k-match dataset (O3-style model, not built) and must be stated as an estimate. Counterfactual advice stays "highlight, don't dictate", post-match only.
**Recording size of one match, no selection (`V-CALC`; median length 29.4 min = 1,764 s from Dataset v1; the JPEG size and video bitrates are ASSUMPTIONS, not measured):** raw 1080p RGB = 6.22 MB/frame → 30 fps ≈ 329 GB, 1 fps ≈ 11 GB; JPEG 1080p ≈ 200–400 KB (assumed): 1 frame/5 s (353 frames) ≈ 70–141 MB, 1 fps (1,764 frames) ≈ 353–706 MB; H.264 video 3 / 6 / 10 Mbps ≈ 0.66 / 1.32 / 2.2 GB. Dataset v1 stores ≈ 80 KB gzip per match (S-034), so a recording is roughly 10^3–10^4 times larger. Model processing time per frame on our GPU is **unmeasured**.
**Not done:** no measurement of real recording sizes, no VLM test, no fight-start method chosen.
**S-039 addendum (same day, owner: "document 1 and 2; how do we deal with the size; what would the model need to represent a fight"):** items 1 and 2 are now documented in `research/vision_and_rulebook_review_2026-10-22.md` §4d (why rules alone cannot find fight starts; selection = data anchors + backward-extended windows + visual triage + sparse whole-match scan; hedged "possible contributing factors" table with evidence type per factor; per-cast skill timing is NOT in Match-V5) and the size problem and "what the model needs" in §4e (minimap + HUD strip + centre + a few consecutive frames inside fights; numbers from the Riot data supplied as text; record once as low-bitrate video, extract frames on demand, tiered sampling, crops, classical CV for HUD values; experiments E1–E5 listed, none run). All thresholds and frame budgets remain undecided by owner instruction (experiments first).
**S-039 addendum 2 (2026-10-23, `V-OBS`/`V-OFF`):** replay facts: a League replay is a `.rofl` file re-simulated by the client, only playable on the patch it was made on (Riot support page, `V-WEB`; expires at the next patch); it must be downloaded from the End-of-Game screen / Match History. The official **Replay API** (`V-OFF`, [S03], read today) exposes `/replay/game`, `/replay/playback` (play/pause/seek), `/replay/render`, `/replay/recording` (POST starts a video recording with a chosen codec and output path), `/replay/sequence` (keyframe sequences); it is disabled by default and enabled by `EnableReplayApi=1` under `[General]` in `game.cfg`. **Done with owner OK:** that line was added to `C:\Riot Games\League of Legends\Config\game.cfg` (backup `game.cfg.bak_2026-10-23` next to it). Owner downloaded one replay: `EUN1-4018767192.rofl` (16.3 MB) at `C:\Users\Bedon\OneDrive\Documents\League of Legends\Replays\` (OneDrive-synced). Match-V5 data and timeline for **EUN1_4018767192** fetched (both HTTP 200, saved in `probe_output/raw/`, gitignored, contains identifiers): patch **16.21** (newer than Dataset v1's 16.14–16.20), queue 420, CLASSIC, **2,190 s (36.5 min)**, champions Caitlyn, Ezreal, Gangplank, Kayn, Lux, Malzahar, Morgana, Rammus, Tryndamere, Vex. The owner's new dev key was pasted into chat (S-021 security note applies; self-expires in 24 h) and saved to the gitignored `.riot_key`. **Not done:** replay not yet opened in the client; Replay API not yet probed; no recording made; no sizes measured.
**S-039 addendum 3 (2026-10-24):** `DEFENCE_PRESENTATION_BRIEF.md` updated for D-010 (new §7b vision layer, scope/pipeline/limitations/outline/file-table updates; still states that no user study, experience result or vision experiment exists). Documentation and planning (this file, the brief, the vision research file) committed and pushed to the private GitHub repo at the owner's request so the owner can continue from a laptop. Not pushed (gitignored on purpose): `.riot_key`, `dataset/`, `probe_output/raw/`, `demo/live_cache/`, `demo/ddragon/`. The replay file, `game.cfg` and the fetched match JSON stay on the desktop only.

### S-041 — 2026-10-24 — Mac clone pulled GitHub; merge conflict resolved; clashing IDs renumbered

**Owner request:** "pull the latest changes from github regarding this project with the documentation then understand it".
**What happened:** the Mac clone had one unpushed commit (the S-040 design, 2026-10-20 15:37 Cairo). GitHub had three newer commits from the Windows PC: `cc40735` (200-match Qwen eval, app fallback when Ollama is unreachable), `6e9f386` (Option C data-driven baselines, rule-validity check, committed 15:02 the same day, before the Mac design) and `0c9a347` (defence brief, vision research, S-037–S-039). The Mac commit was rebased on top; only `CLAUDE.md` conflicted. **Nothing was pushed.**
**ID clash and fix:** both sides had independently used the same IDs. GitHub's IDs were kept (already pushed and cited in `DEFENCE_PRESENTATION_BRIEF.md` and the vision review); the Mac side was renumbered in `CLAUDE.md` and in the spec:

| Mac side, old | New | GitHub keeps |
|---|---|---|
| S-037 (design session, 2026-10-20) | **S-040** | S-037 = defence brief / D-010 |
| D-010–D-015 | **D-011–D-016** | D-010 = vision layer |
| [R114]–[R135] (drafting, shrinkage, self-distillation) | **[R126]–[R147]** | [R114]–[R125] = vision papers |
| [S44]–[S55] (Unsloth … LoL Wiki) | **[S45]–[S56]** | [S44] = GamerXSociety post |

[R112]/[R113] are the same papers on both sides; the Mac's full-read entries (upgraded from `V-SNIP`) replaced GitHub's snippet entries. **Check (`V-OBS`):** after the rebase, `git diff origin/main HEAD` removes only the six lines the Mac commit had upgraded (header, OQ-10, R112, R113, R05, R38); no GitHub text was lost.
**Tensions between the PC and Mac lines of work (found while reading; not resolved):**
1. **Fine-tuning:** D-011 (Mac) vs the 200-match result and the defence brief's "no fine-tuning needed" (PC) → new **OQ-23**.
2. **Rulebook:** spec Part 1 (D-012) overlaps Option C, which already built champion×role baselines from all 20k matches (pooled over patches 16.14–16.20 and all ranks; quartile rules; 352 groups with n ≥ 40; the Ahri resist false tip is already gone). Read the spec as extending `demo/baselines.py` (per-patch window, rank bands, n ≥ 100 ladder, buff/nerf tracking), not as starting from zero.
3. **Brief length (`V-OBS`, measured this session from the saved eval records):** the spec's figures come from the 63-match run with the old rules. In `qwen3_8b_n200.jsonl` (old rules) prompts were median 947.5 tokens (max 1,129), outputs median 681 (max 886); in `qwen3_8b_n200_datarules_v2.jsonl` (Option C) prompts median 916.5 (max 1,127), outputs median 639.5 (max 918). So Option C did not lengthen the brief; the spec's sections H and P (not built) would, and still need measuring before any training.
4. OQ-22 was cited in S-037 but missing from §11; added there.
**Not done:** no code run, no push, no change to the defence brief or the vision review.
**S-041 addendum (same day, `V-OBS`):** owner asked to open the demo. The app was already running on the Mac (http://127.0.0.1:8800, PID 5425, started 2026-10-20 09:43, i.e. before today's pull, so it runs the pre-Option-C rules); stopping it was blocked by the permission check, so it was left running. On the Mac: no saved games (no `dataset/`, no `probe_output/raw/`), no Ollama, so only Riot ID lookup + rule-based text work. Old key returned 401; owner's new dev key saved to the gitignored `.riot_key` (pasted in chat again, S-021 note applies) — rejected with "Unknown apikey" for about 50 s after saving, then HTTP 200 on euw1 and eun1 (same propagation delay as S-032/S-034).

### S-042 — 2026-10-24 — Plan for a measured proof of the vision layer (`EXECUTION_VLM_PLAN.md`); nothing built

**Owner request:** "concrete proof of the vlm being able to see what's happening in fights; the vlm being able to track missed skills in a fight, could've-dodged moments, mispositioning, and being able to show clips of the fights with the explanation." Then: "keep planning, do not build anything yet"; finally "document everything and keep it ready for implementation with the file name, then push to github and update the claude md".
**Process:** design agreed section by section in chat (brainstorming), written to `EXECUTION_VLM_PLAN.md` Part 1 (six sections, each approved), then turned into an 18-task implementation plan with full code and tests (Part 2). Owner decisions (V1–V6, recorded as **D-017**): measured against truth (timeline auto-truth + owner's blind labels on about 20 fights, precision/recall); local Qwen3-VL-8B and Gemma 4 E4B plus one hosted ceiling (Gemini) on identical name-blurred frames; 4–5 of the owner's 16.21 games; report page with inline clips; approach B (image code reads HUD/minimap, VLM judges short windows, scored separately); video from replays the player downloads themselves (no League Client API). Fights with no deaths out of scope; second labeller optional, not decided; the pass bar is set after a one-game pilot and committed before the main set (consistent with the S-038 "experiments first" decision).
**Facts checked this session:** Riot LoL docs (`V-OFF`, [S03] re-read): Replay API endpoints `/replay/game|playback|render|recording|sequence`, disabled by default (`EnableReplayApi=1`); the page lists **no request field names**; the client generates Swagger/OpenAPI specs once enabled, so field names are read in G1, not assumed. Gemini video input samples 1 frame/s by default with a configurable fps ([S57], `V-COM`, forum/tutorial, not official docs). Ollama accepts several images per prompt; native video input not confirmed ([S58], `V-COM`). Mac clone hardware (`V-OBS`): Apple M2, 16 GB, no League client, no Ollama, no ffmpeg.
**Plan check (`V-OBS`, scratch copy only, no installs):** all pure-Python files were extracted from the plan and their tests run under Python 3.9: **69/69 passed** across 12 modules; one bug found this way (parameter-name clash in `run_questions.ask_fight`) and fixed in the plan. OpenCV modules (frames, align, hud, minimap, redact) only compile-checked.
**Two simplifications made while writing Part 2 and written back into Part 1 (owner to note):** the HUD reader does not detect recasts/charges that leave the icon bright (counts against cast recall); the minimap reader is measured against the timeline but its positions are not fed to the VLM as text in this proof (follow-up).
**Not done:** any code in the repo, any install, any recording or model run. Next actions are in Part 1 "Order of work": owner downloads 3–4 more 16.21 replays before the next patch; then Tasks 1–5 (G1) on the PC.
**S-042 addendum (same day):** the owner first asked to undo everything, then interrupted with "stop"; nothing was undone. Owner then asked for a handoff file so the PC session can continue: `NEXT_STEPS.md` written (pull, replay deadline, task order, open owner decisions, next free IDs S-043 / D-018 / OQ-24 / [R148] / [S59]) and pushed.

### S-043 — 2026-11-07 — Direction change: rules + fine-tuned LLM + gate is the main system; fight notes with clips; untuned VLM last (IN PROGRESS, this entry is updated as work moves)

**Owner request (2026-11-07):** (1) abandon the VLM as the main tool; go back to an LLM fine-tuned on the data extracted through the Riot API, add the rules as a reasoning layer and enhance them; (2) use the clip-recording scripts to put some fight clips in the report and have the LLM write context on why the user lost the fight, from the data; (3) add a generic untuned VLM made for gaming ("vgbench") that takes the LLM's context and highlights what it can in the fight clips, after the LLM is finished and good. Owner also asked that everything be documented as work moves on, including what is being worked on right now.
**Process:** brainstorming → spec → plan → subagent-driven execution (a fresh helper per task, then a spec-compliance review, then a code-quality review). Work is on the git branch `fight-notes-week` (a branch, not a worktree, because the git-ignored `dataset/` and `vision_data/` folders are needed); nothing is pushed or merged.
**Decisions (owner, same day; full text in the spec as N1–N10, recorded as D-018):** VLM no longer main (N1); fine-tune by self-distillation on both tasks, post-match report and fight note, one model (N2, N3); full S-040 rulebook scope kept, with a cut line: buff/nerf tracking first, then champion picks, then per-patch automation (N4); clip notes (N5); the VLM comes last and is an untuned local model (N6); order of work = critical path first (N8); the LLM judges and explains on top of rule findings, the gate checks facts and tone only (N9); day-1 model checks (N10).
**Corrections found while designing (rule 1):** (a) "VGBench" is the website name of VideoGameBench (Princeton, 2025), a benchmark of VLMs playing retro games, not a model (`V-WEB`, [S59]); its VG-Agent is a ReAct game-playing scaffold, so only its pattern (scratchpad memory, recent frames, fixed prompt) is to be copied; `vgagent.py` itself was not read. (b) My first spec draft said "rules compute, the LLM only words"; the owner meant the LLM reasons on top of the rules → N9 (resolves OQ-22). (c) The model choices had never been tested against alternatives: only Qwen3-8B had run on our task; only Gemma 4 E4B had run on the 11 labelled pilot fights (0 of 19 deaths found, positioning "can't tell" 78.9%), Qwen3-VL-8B never. Evidence table in the spec section 1a (Vectara leaderboard of 2026-10-22, EgoEsportsQA [R148], GameplayQA [R149]; Gemma 4 E4B QLoRA needs about 10 GB so it cannot be tuned on the 8 GB GPU).
**Built and reviewed so far (Plan 1, tasks 0–7; every test count below was run):** `demo/coach.py` retry loop shared as `generate_task` (3 tests in `demo/test_coach_loop.py`; the 14 older gate tests still pass); `demo/fightfacts.py` (17 tests: per-fight numbers from the timeline, exact vs interpolated), `demo/fightrules.py` (14: findings, brief, ids in theme order not score order), `demo/fightnote.py` (23: prompt, schema, gate for facts and tone, `agrees` consistency check), `demo/fightdata.py` + `demo/validate_fight_rules.py` (rule check on Dataset v1), `demo/eval_fight_llm.py` + `demo/compare_runs.py` (10 tests; the comparison refuses a verdict below 100 shared items). Synthetic test world: `demo/fixture_fight.py`.
**Bugs found by the code-quality reviews and fixed (not in the original plan):** (1) fight facts counted every kill on the map inside the time window, not only the kills of that fight (in a probe 21% of windows held a distant kill; outcome changed in about 9%) → only kills within 4,000 map units of the window's anchors count; (2) rule texts said "1 champions", "1 wards", "1 deaths" and the context line printed "minute 10.0" → reworded; (3) the fight-note gate could raise on malformed model output (ref as a list, text null) and accepted a factor without text, and let number words (twice, seventy, third), glued digits (lvl18), invented objectives and "led to/due to/because" wording through → hardened (factor word limit raised from 40 to 50); (4) **ward counts were wrong:** about half of `WARD_PLACED` events have wardType `UNDEFINED` (champion-made objects) or Teemo mushrooms, giving up to 100 "wards" per team in 3 minutes; now only SIGHT_WARD, CONTROL_WARD, YELLOW_TRINKET, BLUE_TRINKET count (`demo/analyze.py`, the older report coach, still counts all `WARD_PLACED` events; not changed, not checked); (5) `compare_runs.py` crashed on a half-written last line, hid error counts and could say YES from a handful of items → fixed.
**Results so far (`V-OBS`, our own data, associations only):** Fight rules on 2,000 Dataset v1 matches (one random player each, 25,060 decided fights; file `research/fight_rule_validity_2026-11-07.md`): `gold`, `level` and `vision` move the way their labels say (team behind 45.4% won vs 66.1% when not fired; team ahead 72.6% vs 53.9%; enemy side higher level 48.1% vs 62.2%; own side higher 70.1% vs 57.6%; vision rule fires in 37.4% of fights, effect -3.5 / +4.2 points). **`outnumbered` and `unspent` move against their "possible factor against your side" label** (outnumbered cause 63.0% won vs 58.2%; unspent cause 65.7% vs 59.3%); reason not investigated → **OQ-24**. Rules marked * (tally, first_kill, outnumbered) and `died_alone`/`absent` overlap the outcome by construction. Real-model smoke test (10 fight notes, Qwen3-8B, twice, before and after the ward fix): 9 of 10 pass the gate on the first try and 10 of 10 after retries; about 5 to 9 s per attempt (`V-OBS`, tiny sample). Notes read sensibly, but the model adds interpretation the gate cannot check ("indicating superior vision control", "giving them an early advantage").
**Rank data facts found while scoping Plan 2 (`V-OBS`, our database, aggregates only):** `dataset/state.db` keeps one rank group per MATCH (`matches.grp` = the group of the one player the match was sampled from; 8 groups × 2,500 matches) and a `players` table with 12,216 puuids and their group. A participant's true rank is therefore known only for the sampled player (exactly one per match, 100% of matches) and for the other participants whose puuid happens to be in `players`. In 3,000 random matches, 734 other participants had a known rank: 84% in the same group as the match label, 99% within one group (group minus match group: -1 for 14, +1 for 96, +2 for 7 of 3,734 known participants, 3,000 of which are the sampled players themselves). The existing `demo/baselines.py` labels all ten players of a match with the match's group, which is therefore a proxy that is right for about 84% and within one group for about 99%; bands that merge two or three groups (S-040 spec: Iron–Silver, Gold–Emerald, Diamond and Master+) make the proxy error smaller. A live user's rank would come from league-v4 by puuid, which the demo does not call yet.
**CURRENTLY RUNNING / PENDING (state at the time of writing, 2026-11-07, about 18:35 machine time):**
- **Task 8 FINISHED (2026-11-07, about 20:55 machine time; `V-OBS`):** all four runs completed with 200 records each and no error records (`research/llm_eval/day1_*.jsonl`, `fight_day1_*.jsonl`, logs beside them). Qwen3-8B reports 179/200 first try (89.5%), 197/200 after retries; Gemma 4 E4B reports 65/200 (32.5%) and 105/200, but 132 of its 135 first-attempt failures are only number words ("twenty", "thirty", "two" written as words; its digits were 5,641/5,641 correct); fight notes Qwen3-8B 188/200 (94.0%) and 199/200, Gemma 183/200 (91.5%) and 200/200; Gemma about 2.4× faster. **N10 verdict: Gemma is not clearly better on either task (reports −57.0 points, range −64.5 to −49.5; fight notes −2.5, range −7.5 to +2.5); the base model stays Qwen3-8B.** Full table and notes in spec section 1b. **New finding:** the judgement-agreement metric is inflated (true by construction in 118 of 199 fight briefs); where it can fail, both models agree with the rules' top 3 in only 44% of briefs vs about 68% expected for a random pick, so the hand-set salience scores do not predict what the models pick and the judgement filter planned for training (spec section 4) must not be adopted without a check (decision for Plan 4). **Restart note:** the session restarted at about 20:55 and reported both background jobs (this chain and the Qwen3-4B pull) as stopped; the chain had in fact finished before that (all four files complete, `day1_chain.done` present); the Qwen3-4B pull was lost (partial download only), so Qwen3-4B was never tested. History of the run follows. **Task 8, day-1 LLM check (was running in the background):** Qwen3-8B then Gemma 4 E4B, each on 200 post-match reports and 200 fight notes, same `--n 200 --seed 11` sample, tags `day1_*`, files in `research/llm_eval/` (untracked until done). **Update 2026-11-07 about 19:10:** stage 1 (Qwen3-8B, 200 post-match reports) is finished (`V-OBS`, log `research/llm_eval/day1_qwen3_8b.log`): first attempt passes the gate 179/200 (89.5%), after up to 2 retries 197/200 (98.5%), numbers verified 6,809/6,829 (99.71%), names 768/768, violations {ref: 6, number: 20}, 13.1 s per first attempt, 911 prompt tokens; this reproduces the October run (182/200, 197/200, 99.81%) within about 1.5 points and 0.1 points. Stage 2 (Qwen3-8B fight notes) was at 59 of 200; Gemma 4 E4B follows (not started). Qwen3-4B is **not** in this chain: its download (`ollama pull qwen3:4b`, official size 2,497,280,480 bytes = 2.50 GB) is slow and keeps restarting stalled parts. **Correction (rule 1):** an earlier note here said it "stalled at 2,382 MB"; that was wrong, because Ollama pre-allocates the whole file, so the file size is not progress (the same trap as in S-036). Real progress comes from the server: `curl -N -d '{"name":"qwen3:4b"}' http://127.0.0.1:11434/api/pull` attaches to the running download and prints `completed`/`total`. Measured 2026-11-07 about 19:00 machine time: 26.9% (673 MB of 2,497 MB, 1,824 MB left), progress going backwards and forwards (710 → 660 → 673 MB in a minute, restarted parts lose their count), net about 0.27 MB/s over that minute while the network showed bursts of about 2.9 MB/s; no reliable ETA. Add it to the chain only once `ollama list` shows it (an eval run against a missing model writes error records that a rerun would skip, so never start it before). Rule for changing the base model is fixed in the spec (N10) and `compare_runs.py`: another model replaces Qwen3-8B only if its first-attempt pass is higher with a 95% range above zero and its numbers-verified rate is not lower.
- **Plan 2 (rank bands + higher-rank lessons) BUILT** (`docs/superpowers/plans/2026-11-07-rank-bands-and-lessons.md`; owner chose this order 2026-11-07 because champion picks need per-player mastery that Dataset v1 lacks). New: `demo/rankbands.py`, `rankbaselines.py`, `ddnames.py`, `lessonrows.py`, `lessontable.py`, `lessons.py`, `measure_brief_h.py`; `baseline_lookup.py` replaced (rank-band ladder, same keys plus `level`, `band`); `coach.py` section H (kind `lesson`, ids H1–H2, at most 2; `lessons` list in the schema; causal wording banned in H; `Vocab(extra=...)` adds runes, summoner spells, upgraded boots, Q/W/E to the name check; `SYSTEM` 1,530 → 1,794 characters); `engine.build_entry(..., rank_group, names)`. Tests: `test_rankbands` 8, `test_rankbaselines` 7, `test_lessons` 10, `test_coach_lessons` 9, `test_engine_rank` 3; all older tests still pass (14, 3, 17, 14, 23, 10).
  - **Leakage rule (PROPOSED, P2-1):** hash split by match id, `sha1(match_id) % 4 == 0` = brief set (4,846 matches), else table set (15,154). Tables use only the table set; training briefs and the 300-brief test must come only from the brief set. The patch split (16.14–16.18 vs 16.19–16.20) was rejected after measuring that only 385 Master+ matches fall in 16.14–16.18 (Master+ games sit mostly in 16.19–16.20).
  - **Tables (`V-OBS`, committed, aggregates only, `demo/rulebook/tables/v1/`):** table set 15,154 matches / 151,531 player rows; rows per band Iron–Silver 56,915, Gold–Emerald 56,837, Diamond+ 37,779; 477 champion × role × band groups with n ≥ 100 (S-040 ladder), 319 champion × role groups with n ≥ 40. Lesson rows extracted in 259 s (0 errors). Lesson groups kept (≥ 30 winners and ≥ 30 losers): for Bronze-and-above sources 106 exact matchups / 454 champion-vs-class / 279 champion-in-role; for Master+ 0 / 43 / 97. Thresholds as in the S-040 spec (¼ IQR, 15 points), unchanged.
  - **Brief length (`V-OBS`, 200 brief-set players, no model; tokens = characters / 4, an approximation):** prompt median 882 → 936 tokens, p95 1,024 → 1,110, max 1,076 → 1,194; H adds about 58 tokens at the median, 124 at most. Fits the roughly 2,972-token QLoRA limit with room for the output; re-measure with the real tokenizer before training (Plan 4).
  - **Lesson firing (`V-OBS`, same 200):** 118/200 players get at least one lesson (Diamond 9/25, Master+ 7/20); fired lessons by level: exact matchup 16, vs class 145, champion in role 57; shown measures led by `gold10` 59, `deaths10` 29, `cs10` 29, `first_item_min` 28; choice measures (keystone, spells, items, boots, first max) only 7. The brief's own H sentences pass the gate (0 violations). Associations only; the text never says the behaviour caused the win.
  - **Review fixes (2026-11-08, commit `5b57e11`, quality review of Tasks 3–4 found no critical defect):** (1) Master+ players are compared with Master+ games, so the H heading, rule 9 and `scope_text` now say "at or above the stated rank" / "at your own rank (Master and above)" and the gate bans "higher"/"above your" for same-rank findings; (2) one factory `coach.make_vocab` builds the vocabulary with rune, spell, boots and Q/W/E names (`Vocab.has_extra`); `make_brief`/`check` raise if a brief has H items and the vocabulary lacks them; `app.py`, `eval_llm.py`, `eval_fight_llm.py`, `measure_brief_h.py` use it; (3) causal ban widened ("resulting in", "leading to", "due to", "thanks to", "explains", "a reason", "improves your chances"), `SYSTEM` reworded to contain none; (4) an unknown spell id gives no lesson instead of "Spell 54". Tests now 14 (coach_lessons) and 11 (lessons); `measure_brief_h` unchanged (118/200). **Caution:** the fight-note gate now also knows these names, so a capitalised "Flash" or "Q" in a fight note can be flagged; the day-1 fight-note numbers (S-043, Task 8) were run with the old vocabulary, so compare tuned vs stock only with runs made after this change.
  - **Review items NOT fixed (open, minor):** a choice lesson can fire on an option no worse for losers than for winners (needs per-option shares in the table); nothing enforces `split_of == 'brief'` on the live path (assert it in the Plan 4 brief builder); `assert_clean` does not catch match ids (tables hold none); `build_entry` skips lessons silently when `names` is None; `Spell`/short names (Heal, Ghost, E) are matched case-sensitively; `lessontable` opens the CSV without `newline=""`; `test_engine_rank` needs git-ignored `probe_output/raw`.
  - **Not wired yet:** `eval_llm.py` and `app.py` do not pass a rank or the extra vocabulary (Plan 4 / Plan 5); a live user's rank needs league-v4 by puuid.
- **Task 9, day-1 VLM check, PARTLY DONE (2026-11-08, `V-OBS`): Qwen3-VL-8B is too slow on this GPU, run stopped.** Gemma 4 E4B had already answered the 11 labelled pilot fights in October (about 5 minutes per fight). Qwen3-VL-8B (8.2 GB; Ollama put 5.5 GB in the 8 GB card and the rest on the CPU) took 10,307 s for ONE fight (70 questions, 6 with errors), about 147 s per question against about 3 s per question for Gemma, so the 11 fights would need roughly 30 hours; the run (started 2026-11-07 20:57) was stopped after that one fight and its answers folder is empty, so there is **no Qwen3-VL score**. Reading: as a local model it is impractical on the 8 GB GPU as it is; options for the owner (not decided): a smaller Qwen3-VL (4B, a new download, never tested), a heavier quantisation, or keep Gemma 4 E4B as the untuned VLM for the last step (Plan 5), whose pilot result was 0 of 19 deaths found (S-043). The VLM step stays last and optional.
- **Plan 4 (freeze, train, compare) IN PROGRESS (2026-11-08)** (`docs/superpowers/plans/2026-11-07-freeze-train-compare.md`, committed). **Done:** freeze (`8331c7b`: brief set 4,846 matches; test pool 400; 300 report + 300 fight test items, 0 keys shared with training; 4,445 / 4,438 training briefs; one known build error), keep-or-drop rule committed (`320d270`, owner chose the pooled reading: first-attempt pass pooled over the 600 test items, numbers-verified and speed checked per task), training-data generator (`f31fddf`). Owner approved (2026-11-08): installs and the base-weights download for the training venv AFTER the data exists and passes its checks; the overnight training run still needs the owner's explicit go.
  - **Finding (`V-OBS`, 2026-11-08): report first-attempt yield was 100/214 = 46.7% at the 100-item checkpoint (day-1, without section H: 89.5%; fight notes 100/102 = 98.0%).** Cause found by reproducing on 16 frozen training briefs: for briefs with no lesson finding, stock Qwen3-8B wrote an invented `H1`/`H2` entry in `lessons` (gate type `ref`: 119 of the checkpoint's first-attempt violations; also number violations inside those invented entries). A prompt rule (rule 10) did NOT stop it (same 6 invented refs); a per-brief JSON schema (`coach.schema_for`: a section without findings gets `maxItems 0`, used by `coach.generate` and `trainkit.run_task`) did: 0 ref violations on the same 16. Measured after the fix on 80 further training briefs, first attempt only: 63/80 = 78.8% (violations: 19 number, 10 of them in the opening, which must contain no digits; 3 closing too long). Commit `1b2ccd4`. The report examples of the first checkpoint were written with the old prompt and were set aside (not used); fight-note examples are unaffected. **Consequences:** every later comparison (Task 6: stock, few-shot, tuned) must use the same per-brief schema; the day-1 report numbers (89.5%) are not comparable with runs that include section H.
  - **Full generation started 2026-11-08 about 14:30 machine time** (`python demo/make_train_data.py --task fight --target 1000`, then `--task report --target 1000`, then `--stats`; private output in git-ignored `dataset/train/v1/`, log `dataset/train/v1/gen_full.log`; resumable). Expected time (`V-CALC` from the checkpoint seconds): fights about 45 min, reports about 6 h at a 78.8% first-attempt rate (1,000 / 0.788 = 1,269 briefs × about 12 s, plus retries); an estimate, not a measurement.
  - **Generation FINISHED (2026-11-08, finished about 20:47 machine time; `V-OBS`, stats in `research/train/train_data_stats_v1.json`, committed):** fight notes 1,000 first-attempt gate passes out of 1,035 briefs tried (first-attempt yield 96.6%), plus 31 passes after retries (1,031 kept); reports 1,000 first-attempt passes out of 1,240 tried (80.7%), plus 201 after retries (1,201 kept). Report first-attempt failures: 312 number (mostly digits in the opening), 23 too long, 7 tone, 3 ref, 2 name, 2 number word. Estimated example length (characters / 3.9 + / 2.6, errs high, not the real tokenizer): reports median 1,988 tokens, p95 2,403, max 2,960; fight notes median 866, max 1,070 (the report maximum is just under the roughly 2,972-token QLoRA limit on 8 GB, so the real tokenizer must be measured in Task 4). Checks run: 0 identifier problems in the stats and in all 2,232 example records, 0 keys shared with the 600 test items, 0 duplicate keys. **Decision waiting for the owner:** train on first-attempt passes only (1,000 + 1,000, the cleanest) or on every gate pass including retried ones (1,031 + 1,201)? **Owner decided 2026-11-09 ("go ahead with your recommendation"): first-attempt passes only (1,000 + 1,000).**
- **Training environment and overnight run STARTED (2026-11-09 about 03:37 machine time; owner asleep, gave full permission to start the runs; `V-OBS` unless noted):** scripts `demo/train_env_check.py`, `demo/train_qlora.py`, `demo/test_train_prep.py` (5 tests pass) committed `6ff7e3b`; chain script `demo/train_chain.ps1` committed `df07669`. Venv `C:/Users/Bedon/venvs/coach-train` (Python 3.12.10): unsloth 2026.11.3, trl 1.15.0, transformers 5.17.0, peft 0.21.2, bitsandbytes 0.50.2. **Finding:** `pip install unsloth` on Windows installs the CPU-only torch (`2.14.1+cpu`, CUDA unavailable); fixed with `pip install torch==2.14.1+cu130 torchvision==0.29.1+cu130 --index-url https://download.pytorch.org/whl/cu130` (torchvision 0.29.2 does not exist on that index; the first attempt failed on the version pin). Environment check: all OK, free GPU memory 7,114 MB of 8,191 MB, no Ollama model loaded. The chain runs as the Windows scheduled task `coach-train-chain` (so it survives the Claude session ending): measure real token lengths (downloads `unsloth/Qwen3-8B-unsloth-bnb-4bit`, about 6 GB estimated, resumable, retried up to 6 times) -> 20-step smoke run on the 50 longest examples -> full run only if the smoke run finishes with peak VRAM below 7,600 MB; otherwise it stops and says why. Logs: `dataset/train/v1/chain.log`, `measure.log`, `smoke.log`, `run1.log`; outputs `dataset/train/v1/run1/` (adapter, train_log.jsonl, summary.json); `chain.done` marks success. Download speed measured about 2.1 MB/s (the machine also runs PlanetVPN, not investigated), so the weights alone take about 50 minutes (`V-CALC`). Training time is unknown until the smoke run reports seconds per step. The owner paused the download once (about 03:30) and resumed it; nothing was lost. **Not done yet:** Task 5 (merge LoRA, GGUF Q4_K_M, Ollama), Task 6 (few-shot baseline, 300-brief comparison, keep-or-drop verdict, spot-check sheet).
  - **Update 2026-11-09 about 05:50 (`V-OBS`): Qwen3-8B does NOT fit the GPU for QLoRA; switched to Qwen3-4B (plan fallback (a), D-016 order).** The 8B base weights downloaded (7.1 GB on disk in two shards, not the ~6 GB estimated), then `train_qlora.py --measure` failed in Unsloth: "unsloth/Qwen3-8B-unsloth-bnb-4bit does not fit in GPU memory (cuda:0 has 6.88 GB free), so transformers placed part of it on the CPU, which bitsandbytes cannot quantize" (`offload_layers="auto"` would stream layers from RAM, slower, not tried). Download problems on this network: the Hugging Face client (xet path, then plain HTTP) timed out repeatedly and discarded partial files once (about 1.6 GB lost), and later hung with no data moving; the 4B weights (one 3.55 GB `model.safetensors`) are therefore fetched with a resumable curl loop (`demo/dl_4b.ps1`) into `dataset/train/v1/qwen3-4b-bnb4/` and the chain uses that local folder with `HF_HUB_OFFLINE=1`. Measured speed about 2.5 MB/s (about 25 min for 3.4 GB, `V-CALC`). Consequence for the thesis: the tuned model is Qwen3-4B, compared under the committed keep-or-drop rule with STOCK Qwen3-8B (the model it would replace); Qwen3-8B on a cloud GPU stays the third option of D-016. Also committed meanwhile (no GPU used): Task 5 scripts (`export_gguf.py`, `make_modelfile.py`, `7e0a3a5`), Task 6 scripts (`fewshot.py`, `eval_frozen.py`, `spotcheck.py`, 6 tests, `1f94982`) and the fixed few-shot examples `research/train/fewshot_v1.json` (`c30eb49`). Do not run Ollama inference while training runs: it would take GPU memory.
  - **Qwen3-4B measure, smoke and FULL RUN STARTED (2026-11-09; `V-OBS`):** the 4B weights (3,551,775,523 bytes) finished downloading at 06:07 (curl, about 2.7 MB/s). **Real tokenizer lengths** (`dataset/train/v1/measure/lengths.json`, 1,000 report + 1,000 fight first-attempt examples): reports median 1,811, p95 2,171, max 2,647 tokens; fight notes median 781, p95 892, max 947; 1 example above 2,560 dropped (0.05%, limit 2%), 1,999 kept; the chat-template check (empty think block) passed. The earlier character-based estimate for reports (median about 1,988, max 2,960) was too high. **Smoke** (20 steps, the 50 longest examples): peak GPU memory 4,678 MB, 17.25 s per step, final loss 0.049 (low after only 20 steps: the answers largely restate the brief, so they are easy to predict; not a result). Planned full run 500 steps (= 2 epochs of 1,999 examples at batch 1 x 8), estimated at most 2.4 h (`V-CALC`: 500 x 17.25 s; upper bound because the smoke run used the longest examples). **Full run started 06:14** (`dataset/train/v1/run1/`, log `run1.log`, GPU at 100% by 06:15), so expected done about 08:40 at the latest. When it finishes the chain writes `dataset/train/v1/chain.done` and `run1/summary.json`. **Still to do after it (needs the GPU free, Ollama idle until then):** Task 5 export (GGUF Q4_K_M, Unsloth route A may fail on Windows, route B documented), `ollama create`, then Task 6 stock/few-shot/tuned runs on the 300+300 frozen test briefs, the keep-or-drop verdict, the blinded spot-check sheet; Task 7 bookkeeping.
  - **Second chain queued (2026-11-09 06:16, scheduled task `coach-train-chain2`, `demo/train_chain2.ps1`, log `dataset/train/v1/chain2.log`):** waits for `chain.done`, then (1) exports the merged 16-bit model with Unsloth and creates the Ollama model `coach-qwen3-4b-v1` with `ollama create -q q4_K_M` from the stock `qwen3:8b` Modelfile (no CMake or compiler on this PC, so the plan's GGUF route A cannot run and route B's llama.cpp download is avoided; whether Ollama can import Qwen3 safetensors is NOT yet verified), (2) a sanity check on 5 + 3 training briefs, (3) stock and few-shot runs on the 300 + 300 frozen test briefs, (4) stock spot-check notes, (5) tuned runs and notes, `keep_or_drop.py --write`, the blinded sheet. If export or create fails the tuned steps are skipped and the rest still runs. Training speed after 10 steps: about 10 s per step, so about 1.4 h in total (`V-OBS`), expected done about 07:40. Everything after it is expected to take several more hours (stock reports alone about 1 h by day-1 timings). Not reviewed by a second pair of eyes: these two chain scripts are plain orchestration, not tested beyond what they logged.
  - **RESULT of the overnight run (2026-11-09, `V-OBS` from `chain.log`, `chain2.log`, `run1/train_log.jsonl`):** QLoRA training of Qwen3-4B **finished all 500 steps** (07:36; 4,898 s; peak GPU memory 4,756 MB; loss 0.049 at step 495, **final 0.0439**; below the 0.2 overfitting note of [S45], but the answers largely restate the brief so the low loss says nothing about quality). **The export FAILED** (`chain2.log` 07:36:57): Unsloth `merge_and_overwrite_lora` raised "base model should be a 16bit or mxfp4 base model for a 16bit merge, but `qwen3-4b-bnb4` is nf4"; nothing was written, so `coach-qwen3-4b-v1` was never created and chain2 skipped the tuned steps. chain2 did run (all `exit 0`) the **stock Qwen3-8B** (fight 07:37–07:48, report –08:57) and **few-shot Qwen3-8B** (fight –09:09, report –10:15) evals on the 300 + 300 frozen test briefs and the stock spot-check notes (finished 10:15; records `research/llm_eval/p4_stock_*.jsonl`, `p4_fewshot_*.jsonl`, `research/train/spotcheck_p4_stock.jsonl`, untracked; **their pass rates have not been read yet**). The adapter is intact in `dataset/train/v1/run1/adapter`.
  - **Fix started (2026-11-09 about 11:35, owner said "go ahead" to the 16-bit download):** `demo/dl_4b16.ps1` fetches the 16-bit `unsloth/Qwen3-4B` (two shards, 8,044,981,992 bytes in total, plus tokenizer files) with resumable curl into `dataset/train/v1/qwen3-4b-16bit/` (measured about 2.6 MB/s, so about 50 min `V-CALC`; writes `curl4b16.done`). `demo/merge_peft.py` merges the adapter with plain PEFT on the CPU (bf16; free RAM was only 8.1 GB, so it may use the page file; not yet run). Scheduled task `coach-train-chain3` (`demo/train_chain3.ps1`, log `dataset/train/v1/chain3.log`) waits for the download, merges, runs `ollama create coach-qwen3-4b-v1 -q q4_K_M` (Ollama's import of Qwen3 safetensors is still unverified), then the tuned sanity check, tuned runs, tuned spot-check notes, `keep_or_drop.py --write` and the blinded sheet. The adapter was trained on the nf4 copy and is merged into the 16-bit original, the standard QLoRA merge; whether the merged model behaves like the trained one is checked by the sanity run on training briefs and then by the test runs.
  - **Export, tuned model and RESULT (2026-11-09 afternoon; `V-OBS` from `dataset/train/v1/chain3.log`, `chain4.log`, `step_*.log`, `research/train/comparison_v1.json`, commit `a2a85a4`):**
    - Scheduled task `coach-train-chain3` died while waiting (exit 0xC000013A, cause unknown, lost about an hour) and was restarted at 13:46; the PEFT merge into the 16-bit base worked (`dataset/train/v1/merged/`, 8.04 GB).
    - **Ollama 0.40.5 cannot make a Q4_K_M model here:** safetensors import accepts only int4/int8/nvfp4/mxfp4/mxfp8 (`q4_K_M` rejected; int4 needs the MLX runtime, not available on Windows), and a GGUF import cannot be quantised at create time. Route used: llama.cpp's `convert_hf_to_gguf.py` (sparse clone in `C:\Users\Bedon\llamacpp`, outside the repo; run with the training venv) with `--outtype q8_0`, imported unquantised as `coach-qwen3-4b-v1` (4.3 GB). **The tuned model is therefore Q8_0 (8-bit) while stock Qwen3-8B is Q4_K_M (4-bit)**: a different quantisation, to be stated in the thesis. A true Q4_K_M would need llama.cpp's prebuilt `llama-quantize` (bigger download; owner's OK needed first).
    - Sanity check on training briefs passed (fight 5/5, report 3/3 first try; records deleted, not a result). `chain4` (`demo/train_chain4.ps1`) then ran the tuned steps; finished 15:56. A keep-awake bug of mine (`SetThreadExecutionState(0x80000001)` parsed as a negative Int32) was fixed in all four chain scripts (`[uint32]2147483649`); the earlier chains never actually kept Windows awake.
    - **Keep-or-drop verdict (the rule committed before training): KEEP.** Tuned Qwen3-4B (Q8_0) vs STOCK Qwen3-8B (Q4_K_M), same 300 report + 300 fight frozen test briefs, per-brief JSON schema for both, first attempt: reports 295/300 (98.3%) vs 231/300 (77.0%), difference +21.3 points (95% range +16.3 to +26.3); fight notes 299/300 vs 288/300, +3.7 points (+1.7 to +6.0); **pooled +12.5 points (+9.7 to +15.3)**. Numbers verified: reports 11,509/11,511 vs 11,210/11,309, fight notes 692/693 vs 750/763 (pooled +1.15 points, range +0.55 to +1.9). Speed: tuned 0.91 of stock's time per first attempt on both tasks (reports 9.6 s vs 10.5 s; fight notes 2.05 s vs 2.24 s), so the 1.5x limit holds. Few-shot stock (plain prompt + fixed examples): reports 269/300, fight notes 295/300, below tuned. After retries: tuned 295 reports and 299 fight notes vs stock 287 and 299.
    - **Caveats (rule 1):** names verified in reports 1,498/1,501 for tuned vs 1,405/1,405 for stock (3 unsupported names; the rule checks numbers, not names); the stock report pass rate (77.0%) is lower than the 89.5% of day 1 because these briefs include section H and the per-brief schema, so compare only within this test; the tuned model is a smaller model at a higher quantisation, so the comparison confounds tuning with model size and quantisation; stock and tuned texts differ in length so numbers-verified denominators differ; fight-note agreement with the rules' top 3 is 48/56 tuned vs 47/56 stock, 37/56 few-shot (tiny base); the claim stays "reliability and speed", not better judgement. The blinded spot-check sheet (`research/train/spotcheck_sheet_v1.md`, key `spotcheck_key_v1.json`, notes `spotcheck_p4_*.jsonl`) contains match ids and is NOT committed; **do not open the key before the owner marks the sheet**.
  - **Rule sanity check (2026-11-09, owner asked to verify the rules against websites; `research/rule_sanity_check_2026-11-09.md`):** Riot publishes no official win-rate or benchmark pages; the win-rate sites (u.gg, Lolalytics, OP.GG) are third-party and, per a third-party blog (not confirmed by them), built from the same Riot API. Our baselines were compared with coaching-blog rules of thumb (`V-COM`): CS at minute 10 (our medians 60-77 by rank/role vs guides 50-65 at Iron/Bronze, 70 at "7 CS/min"), support control wards (our 75th/90th percentile 5/8 vs guides 3-8 at high elo), support vision per minute (our median 2.29 vs 2.0-3.5, guides disagree) and anti-heal logic all look consistent in size. This is plausibility only, not expert review; thresholds remain author-chosen. No page was scraped. Still open: review of the rules by an experienced player or coach.
  - **Spot check STOPPED by the owner (2026-11-09; no marks given, the answer key `spotcheck_key_v1.json` was never opened, so no tuned-vs-stock judgement score exists).** Owner's verdict after watching clips (page `vision_data/fight_review.html`, git-ignored): the notes are "the exact same generic finding in every fight", not how it should be. Defects found by comparing fights 1 and 6 with the timeline (`V-OBS`, match EUN1_4019803525): (1) **Fight 1:** the fight window (anchor − 20 s) started 4 s after the enemy's kill of the owner's teammate (172.7 s), so facts said 1 enemy kill instead of 2 and "you died at second 0" (the clock starts at the first counted kill, not at the player's arrival; the player died 23.9 s after the teammate); the enemy killer was level 4 vs the player's level 3 at the minute-3 snapshot but no level finding fired; low health is not in the data. (2) **Fight 6:** the owner killed 4 champions without dying after a teammate-side death; the notes picked the two negative-looking findings and wrote that they "contributed to their success" although the player's side won 4 to 1; no rule credits multikills (Match-V5 carries `doubleKills`…`pentaKills`, `largestMultiKill`, unused), winning while outnumbered, or a no-death win; fight notes have no encouragement part. (3) Training examples (`dataset/train/v1/train_fight.jsonl`, `train_report.jsonl`) are mostly the findings restated in smoother words plus small embroidery the gate cannot check ("giving better items and positioning"). The frozen 600 test briefs and 2,000 training examples share these defects, so any fix means new facts, new briefs and a retrain (about a day of compute by this round's timings: generation about 6 h, training 1.4 h, tests 2.5 h). Owner's direction: let the AI think more, rules should assist and not force, and asked whether Claude can write the notes from its own League knowledge and web resources (a stronger-teacher route, which the owner declined in October, D-011). Design not written yet; open items: who writes the training notes and how many, a list of what the owner wants a fight note to say, disclosure of AI-written training notes in the thesis (see OQ-19a).
- **Task 10:** write the results into spec section 1b and update this entry.
- **Not started:** Plans 2–5: rank bands and per-patch baselines (rows 2–3 of the spec's cut line), champion picks and buff/nerf tracking (rows 4–5), training data → QLoRA → 300-brief comparison and the keep-or-drop rule, report page with clips and the VLM highlight step.
**Owner answers 2026-11-07 (about 21:25):** OQ-24 → relabel `outnumbered` and `unspent` as context (done); keep the `gold10`/`deaths10` lessons (OQ-25, recorded as resolved when Plan 2 Task 7 runs); build Plan 2 (approved; execution started); the training-example judgement filter was explained in plain words and the owner decided **no filter for the first training run**: train on every note that passes the gate (the tuned model then keeps stock Qwen3-8B's judgement and gains consistency and speed; the thesis claim stays "reliability and speed", not "better judgement"); revisit after the owner's spot check of the 11 pilot-fight notes (Plan 4).
**Open decisions for the owner:** (none about the training filter any more, see above); if Gemma 4 E4B wins the day-1 check, QLoRA cannot train it on 8 GB, so the training route would change (owner decision); whether and when to push the branch to the private GitHub repo.
**Known small items not fixed (from the reviews; polish list):** `coach.generate` regression test is weak (does not check the arguments reaching the model) and its docstrings describe history; `generate_task` needs `check_fn` to return `ok` and violations with `where/type/detail` (undocumented); `fightfacts` uses only the first death and first objective in a window, gold and level come from the minute snapshot (up to 59 s old), dead players keep a stale position; the fight-note name check is case-sensitive and the hedge word may sit anywhere in the link sentence; `fightrules` digit guard is an `assert` (removed under `python -O`) and its "score not printed" test only looks for the word; `eval_llm.py` and `eval_fight_llm.py` record a transient error (timeout, connection) as a finished match so a rerun never retries it, and the vocabulary is built from the first match's patch only; `agrees_top3` is computed on the final report while the other figures are first-attempt; unused imports in `validate_fight_rules.py` (`collections`) and `eval_fight_llm.py` (`time`). Commit trailers use `Co-Authored-By: Claude Sonnet 5.5` as the plan specified (several helpers noted that their own context named another model).
**Design written 2026-11-09 (D-019, `V-OBS` probes on match EUN1_4019803525):** `docs/superpowers/specs/2026-11-09-assistive-fight-notes-design.md`. Findings that shaped it: the match timeline has `health`/`healthMax` only at minute snapshots (up to 59 s stale), kill events carry per-source damage lists (fight 1: Sett dealt 297 damage to the owner, the owner 74 to Sett; fight 6: Zyra and Miss Fortune died after 345 and 178 damage), level is exact from `LEVEL_UP` events, items are exact from purchase events (item names must come from the match's own patch file; `demo/ddragon/items_16.21.1.json` is cached and `items.load_items` picks it; correction: an earlier note here said the cache was too old, which was my probe script loading the wrong file), ward events carry no position, and (correction, 2026-11-09, `V-OBS`) fight 6's window was NOT cut short: an earlier note here said an ally killed Sett 2.3 s after the window and that all five enemy champions died within about 22 s, but Sett died 11,671 map units away (position 2746, 12229) so that kill is not part of the fight; the fight was four enemy champions, all killed by the owner. Owner's list of what a fight note should use: level and gold gap with everyone in the fight, champion vs champion and itemization, health bars, objective fights and own position, vision around the fight.
**Plan A BUILT (2026-11-09; `docs/superpowers/plans/2026-11-09-assistive-fight-facts-sheet-gate.md`, inline execution, owner approved the note style after three drafts):** new modules next to the v1 ones (v1 untouched, its tests still pass: 17, 15, 23): `demo/fightfacts2.py` (13 tests: facts with 45 s lookback and 15 s tail around the same anchors, kill sequence, exact levels from `LEVEL_UP`, interpolated gold, items owned from purchase/sell/undo/destroy events, per-kill damage lists, multikill chain, wipe of either side, win while outnumbered, win without dying, teammates killed in the last 30 s not counted as near), `demo/fightsheet.py` (7: numbered labelled facts, hints, `sheet_text`), `demo/fightnote2.py` (15: new schema with headline, factors citing one to three ids, labelled read, check questions, encouragement; gate with number/name/event/tone/hedge checks and a result-direction check), `demo/show_fight_sheet.py`. Test world extended in `demo/fixture_fight.py`. **Real fights (`V-OBS`, match EUN1_4019803525):** fight 1 now shows 2 enemy kills (Sett killed Mordekaiser at minute 2.9, then the owner at 3.3), "24 seconds after Mordekaiser (your teammate) was killed", level 3 vs 4, damage 297 vs 74, no "second 0"; fight 6 shows 4 kills for the owner's side to 1, the sequence starting with the ally's death, a triple kill within 1.2 s, a win without dying while outnumbered, and no wipe (Sett died far away, see the correction above). **Smoke over Dataset v1 (150 random players, 2,321 fight windows, 82 without kills): 0 errors;** sheets have a median of 11 facts and 326 words (p95 418, max 495; words, not tokens); themes per sheet: damage trade 46%, no-death win 42%, vision counts 37%, died-alone 21%, death-gap 13%, multikill 3%, wipe 3%; fact kinds: context 11,586, help 5,380, cause 7,069 (thresholds PROPOSED, associations not checked). Not done: Plan B (Claude writes about 200 notes from sheets, owner reads about 20), Plan C (retrain Qwen3-4B, evaluate on a new 100-brief set, keep-or-drop rule committed first), reports, the vision step. Two corrections made during the work: the cached item data DOES include 16.21.1 (my probe loaded the wrong file), and Sett's death in fight 6 was not part of the fight.
**Plan B STARTED (2026-11-09; Claude writes the training notes, owner approved the style and said "go ahead"):** `demo/notepool.py` (5 tests) samples a pool of 200 fights from the TRAINING matches of the v1 freeze (never the 400 test-pool matches; real ids read from the private `dataset/train/v1/frozen_train.jsonl`, since the committed manifest holds only opaque ids), at most one fight per match, with quotas (multikill 12, wipe 8, outnumbered win 15, died alone 20, death gap 15, objective 15, absent 5; PROPOSED) and then balance by outcome and role. Built pool (`V-OBS`): 14,179 candidate fights from 900 matches, 200 chosen: 84 won, 84 lost, 32 even; 40 per role. Private pool: `dataset/train/v2/note_pool.jsonl`. Notes are written by Claude from each sheet into `research/train/notes_v2/batchNN.json` and must pass gate v2 (`python demo/notepool.py check FILE`); `export` writes `train_notes_v2.jsonl` (system prompt, sheet text, note; identifier guard clean) and `manifest.json`. **ALL 200 NOTES WRITTEN (batches 1 to 11, 2026-11-09; `V-OBS`):** every note passes gate v2 and `export` rejected 0 (`train_notes_v2.jsonl` 200 lines in chat format, `manifest.json`: 84 won, 84 lost, 32 even, 40 per role). The gate caught problems in my own drafts that I fixed by rewording: number words and digits in encouragement lines ("double", "both", "1"), "because"/"you have to" wording, a headline over 30 words, names not in the cited facts, a number in the read that is not in the sheet ("2 teammates"), events the sheet does not mention ("ultimate", "tower"), and reads without a hedge word; in batch 11 7 of 25 failed on the first run, all fixed. Encouragement is present in 101 of 200 notes (left empty when the player did nothing the facts support, mostly lost fights); headline openings: 69 "Your side won this", 55 "Your side lost this", 22 "This fight ended even", 16 "You were killed alone", so wording is still repetitive. **Owner read NOT done yet:** the owner has read none of the notes; review file `research/train/notes_v2/review_20.md` (20 notes, every 10th item, facts + note + mark line) is ready; the earlier `review_batch1.md` covers items 1 to 25. Caveats (rule 1): the notes were written by Claude, not by Qwen3-8B, so a tuned model learns Claude's style and League knowledge; the read lines are general League knowledge the gate cannot check (a coach or experienced player should read some); health bars, positions and cooldowns are not in the facts, so notes only ask about them in the check questions. Not done: Plan C (retrain Qwen3-4B on the 200 notes, new 100-brief test set from the 400-match test pool with v2 sheets, keep-or-drop rule committed BEFORE training), reports, vision step. Known risks: wording repeats across notes ("In the last seconds X dealt ..."); the read lines are general League knowledge the gate cannot check; notes avoid pronouns and number words because the gate flags them.
**Owner read of 20 notes (2026-11-10):** "all were good"; one request: ultimates (e.g. Mordekaiser's in item 190, Zilean's revive) can be the reason a fight was lost and the notes did not handle them. **Ultimate-damage fact added (`V-OBS`):** every kill event's damage lists carry a spell slot; slot 3 is the ultimate. In the first 60 match timelines all 3,838 kills had the list and 2,646 damage entries were slot 3. `demo/fightfacts2.py` keeps per-kill `ult_in` (damage the victim took from each champion's ultimate) and `ult_out` (damage the victim's own ultimate dealt), `demo/fightsheet.py` adds one fact "Ultimate damage recorded in the last seconds before kills" (entries of 100 damage or more, at most 5, the same hit is not listed from both sides, no possessives because the name display skips a name followed by an apostrophe). New theme goes LAST in the theme order so existing fact ids do not move. Limits written into the fact text: revives, shields and ultimates that dealt no damage are NOT in the data. Tests 14 (facts), 10 (sheet). `notepool.py resheet` recomputed the 200 pool sheets (147 got the new fact; selection and older facts unchanged, backup `dataset/train/v2/note_pool_before_resheet.jsonl`). 27 notes whose subject involves an ultimate (player's own ultimate, the player's killer's ultimate, big ultimates on teammates) were patched to cite it (script in the session scratchpad, not committed); all 200 still pass the gate and were re-exported. Which part sees what: facts and the LLM see ultimate DAMAGE; whether an ultimate with no damage was used (Zilean revive) or was on cooldown is not in the data and stays a "check in the clip" question for the VLM step.
**Plan C STARTED (2026-11-10):** (1) **Test set frozen BEFORE training:** `demo/fight2set.py build` took one fight per match from the 300 test matches of the v1 freeze (none in the training side of the v1 freeze or in the 200-note pool, asserted), balanced by outcome and role: 100 fights (42 lost, 42 won, 16 even; 20 per role; 4,525 candidate fights), 69 of them with the ultimate fact; committed manifest `research/train/freeze_v2.json` (opaque keys + sheet hashes), private rows `dataset/train/v2/test_fight2.jsonl`; `load_test()` refuses a changed sheet. (2) **Rule v2 committed before training** (`research/train/keep_or_drop_rule_v2.json` and `.md`): baseline stock qwen3:8b plain prompt (`p5_stock`), candidate tuned Qwen3-4B (`p5_tuned`), gate is a floor not a win condition (first-attempt pass 95% range lower end above -5 points, numbers verified not below -0.5 points, at most 1.5x slower, at least 90 shared items) PLUS the owner's blind preference on 20 pairs (tuned preferred in at least 60% of at least 15 non-tie pairs; fewer non-ties = inconclusive = DROP). Few-shot (stock + 3 worked examples chosen by a fixed rule from the training notes, `research/train/fewshot_v2.json`) is reported only. (3) Code: `demo/eval_fight2.py` (frozen-test runner, same record format as before), `demo/blindsheet2.py` (blind sheet + private key), `train_qlora.py --data`, `keep_or_drop.py` now accepts a rule with one task and an `output` file (v1 rule behaviour unchanged, 9 tests pass), tests `demo/test_fight2set.py` (5). (4) **Training chain** `demo/train_chain5.ps1` (Windows scheduled task `coach-train-chain5`, started 2026-11-10 00:34): QLoRA on the local Qwen3-4B nf4 copy, 200 notes, rank 16, lr 2e-4, **3 epochs (75 steps)**, batch 1 x 8, max_seq 2560 (real-tokenizer lengths: median 1,525, p95 1,857, max 1,978, none dropped), then PEFT merge into the 16-bit base, llama.cpp GGUF Q8_0, `ollama create coach-fight-v2`, then the frozen test for tuned, stock and few-shot, then the rule. The tuned model is again Q8_0 vs stock Q4_K_M (same confound as v1). **Plan C RESULTS, automatic part (2026-11-10, `V-OBS`, chain finished 01:45; records `research/llm_eval/p5_*_fight2.jsonl`, summary `research/train/comparison_v2.json`):** training 75 steps, 876 s, peak GPU 4,352 MB, final loss 0.42 (v1 reached 0.044 on notes that restated the facts; these notes are not restatements, so the loss stays high and no overfitting warning applies). Frozen 100-sheet test, first attempt: **tuned Qwen3-4B (Q8_0) 72/100 gate passes, after retries 93; stock Qwen3-8B 18/100, after retries 39; few-shot stock 66/100, after retries 90.** Numbers verified: tuned 1,434/1,445, stock 441/447, few-shot 1,334/1,359. Mean first-attempt seconds: tuned 5.07, stock 4.57 (1.11x), few-shot 5.73. Rule v2 gate part: tuned minus stock +54.0 points (95% range +42.0 to +65.0), numbers verified +0.67 points, slowdown 1.11x, 100 shared items: **the automatic part says KEEP, but the rule is not complete until the owner's blind read (point 5) is done.** Reading of the numbers (rule 1): (a) stock fails mostly on TONE, not facts: 118 of its first-attempt violations are the banned causal wording ("due to" 71, "because" 39, "You lost the fight because" 7), so the +54 points mostly measure obeying the style rules, which the training notes teach by example; (b) few-shot stock gets 66 vs tuned 72 on the first attempt, i.e. most of the gain is available without training (the difference of 6 points was not tested); (c) tuned violations: hedge missing in the read 15, numbers 11, number words 8, too long 2, event 1, name 1; (d) none of this says the notes are better judgement, only that the gate accepts them; (e) the tuned model is a 4B model at Q8_0, stock is 8B at Q4_K_M, so size and quantisation are confounded with tuning. **Owner action pending:** two blind sheets of 20 fights each, not committed (owner working files, keys in `dataset/train/v2/`, do not open before marking): `research/train/blind_sheet_v2.md` (tuned vs stock, THE rule's quality test) and `research/train/blind_sheet_v2_fewshot.md` (tuned vs few-shot, reported only, tells whether training beats the cheap prompt). Known blinding leak: stock notes often contain "because"/"due to" (23 occurrences in the first sheet), so the owner can guess which note is stock; judge quality anyway and say so. A verdict KEEP/DROP is only written after the marks.
**Plan C VERDICT (2026-11-11, `V-OBS`): DROP for the v2 tuned model.** The owner marked all 20 pairs of the blind sheet (tuned vs stock, no ties) and the key was opened only after: **stock preferred in 12 pairs, tuned in 8 (tuned 40% of non-tie pairs; rule v2 asked for at least 60%)**, so rule point 5 fails and the verdict is DROP even though the gate part said KEEP. Caveats (rule 1): 20 pairs is a small sample (8 of 20 is not statistically different from 10 of 20); the blinding leaked (stock notes often contain "because"/"due to"); stock notes were first attempts and many would have failed the gate. The second sheet (tuned vs few-shot, reported only) was NOT marked. **The owner's written feedback on the notes (more important than the count):** (1) a note labelled an ADC a jungler because the player took a dragon (the sheet had no role information); (2) "outnumbered" was claimed in a 1v1 where the killer had a teammate (the killer's own position, interpolated between minute snapshots, put the killer outside the radius); (3) "first kill" was written when the kill was the only one; (4) duels (top, mid) were described as team fights because nothing said how many champions fought; (5) roles of teammates and opponents and assists were missing. All five are facts problems, and the same defects were in the 200 Claude-written training notes. **Facts v3 (2026-11-11, commit `e6100ce` and later):** context line gives the player's role and the fight shape (duel / small fight / team fight), a fight-size fact lists who took part (kill, assist or damage in a victim's last seconds), a roles fact lists the roles of all ten players and names the direct lane opponent, assists appear in the kill sequence, "only kill" wording, presence fix for the first kill's killer, victim and assisters, system prompt rules for shape and roles, wider encouragement rule (a kill, assists, surviving while helping). Measured on the 200 pool fights: **105 are duels (28) or small fights (77), 95 team fights**, and 150 of the 200 notes need rewriting (73 failed the gate against the new facts, 31 said "first kill" for an only kill, the rest are duels or small fights written as team fights); the rewrite uses override files `research/train/notes_v2/fix*.json` (a later file replaces the note of the same item; `notepool.batches()` applies them). **NOTES FINISHED (2026-11-11, `V-OBS`): all 150 rewrites done (`fix01`–`fix09`), the full set of 200 notes passes gate v2 against the facts-v3 sheets (200/200), `export` rejected 0 and wrote `train_notes_v2.jsonl` (200 lines) and `manifest.json` (84 won, 83 lost, 32 even by sheet outcome; 40 per role except support 39 and jungle 40 in the earlier export, see manifest); fight shapes of the 200: 28 duels, 77 small fights, 95 team fights; 111 of 200 notes have an encouragement line (empty when the facts support none, mostly lost fights); headline openings are still repetitive (70 'Your side won', 55 'Your side lost'). Fresh owner review sheet `research/train/notes_v2/review_20.md` (every 10th item, 20 notes) is ready; the owner has NOT yet judged the rewritten notes. Item 176 was initially missed and had to be rewritten after the export rejected it (`fix09.json`). **Owner request 2026-11-11 after reading the 20: 'the coach's read should give actual advice, what you could have done differently'. Done the same day: new `advice` field (one or two hedged sentences, at most 40 words each, 'could have' / 'might have', numbers and names only from the sheet, same tone rules as the read; `demo/fightnote2.py` SCHEMA, SYSTEM item 4, gate `require_advice=True`, tests 16 in `test_fightnote2`), written by Claude for all 200 notes in `research/train/notes_v2/advice01–06.json` and merged by `notepool.batches()` (placed right after `read`); `notepool.py checkall` = gate over the merged notes: 200/200 pass; `export` rewrote `train_notes_v2.jsonl` with the field order headline, factors, read, advice, check, encouragement. The advice is general League knowledge applied to the sheet's facts; the gate checks only tone, hedging, numbers and names, not whether the advice is good. The old v2 test set, the v2 blind sheets and `fewshot_v2.json` have no advice field (finished experiment). `review_20.md` was regenerated with the advice shown (any marks typed into the previous copy of the file were overwritten).** Next: owner judgment of the 20 (now with advice), then freeze a v3 test set and commit a v3 keep-or-drop rule BEFORE retraining.** Earlier progress line: fix01, fix02 and fix03 (57 of the 150) written and gated; the facts also got a `kill_help` fact (owner request: who assisted the kills you got, solo kills marked), appended last so fact ids do not move; earlier line: fix01 and fix02 (40 of the 150) written and gated; the roles fact now lists the roles of ALL ten players (owner request) and names the direct lane opponent; (93 notes were still to rewrite at that point; all are done, see above). The v2 test set and rule stay on record as a finished experiment; the v3 retrain needs a new frozen test set and a new rule committed before training.
**STATE 2026-11-11 (written at the owner's request "document everything so far"; `V-OBS` unless marked):**
- **What exists and runs:** Dataset v1 (20,000 Riot ranked matches with timelines, `dataset/`, private); the collector; the demo app (`demo/app.py`: Riot ID or saved game, rule engine, local LLM report, grounding gate; the report model in the app is stock Qwen3-8B); rank-band baselines and higher-rank lessons (Plan 2, committed tables); the report coach with gate (Plan 4 v1: the tuned Qwen3-4B Q8_0 model `coach-qwen3-4b-v1` won its own keep-or-drop on 300 reports + 300 old-style fight notes but is NOT wired into the app); clip recording tools and a pilot VLM check (Gemma 4 E4B found 0 of 19 deaths; Qwen3-VL-8B too slow on the 8 GB GPU); the fight-note pipeline v3 (below).
- **Fight-note pipeline v3:** `demo/fightfacts2.py` (facts from the timeline: kill sequence with assists, exact levels, interpolated gold, items from purchase events, damage lists, ultimate damage from spell slot 3, who took part, roles of all ten players, presence fix for the killer, victim and assisters of the first kill), `demo/fightsheet.py` (numbered labelled facts + hints; new themes are appended LAST so fact ids stay stable: ultimate, fight_size, roles, kill_help), `demo/fightnote2.py` (schema headline / factors citing 1-3 facts / hedged read / check questions / earned encouragement; gate v2 checks numbers, names, events, tone, hedge, result direction; system prompt rules for fight shape and roles; encouragement for a kill, assists, surviving while helping), `demo/notepool.py` (200-fight training pool from the training side of the v1 freeze, gate check, export, `resheet`, note override files `fix*.json`), `demo/fight2set.py` (frozen 100-fight test set `research/train/freeze_v2.json` + few-shot examples), `demo/eval_fight2.py`, `demo/blindsheet2.py`, `demo/train_chain5.ps1`, `train_qlora.py --data`, `keep_or_drop.py` with rule files. Tests: sheet 15, facts 14, note gate 15, notepool 5, fight2set 5 (all pass).
- **Owner feedback that shaped v3 (2026-11-10/11):** fight 1 "A is better but why no encouragement" (an assist with no death was not praised: rule widened); fight 2 an ADC called a jungler (no roles in the sheet); fight 6 "outnumbered" in a 1v1 (the killer's interpolated position was outside the radius); "first kill" written for an only kill; duels in top and mid lane read as team fights; the request to give the roles of all players, the assists, and the helpers on the player's own kills ("could signify an engage"). All were facts problems and were present in the 200 Claude-written training notes too.
- **Plan C v2 result:** tuned Qwen3-4B vs stock Qwen3-8B on 100 frozen sheets: gate first attempt 72 vs 18 (stock mostly breaks the no-causal-wording rule), but the owner's blind read preferred stock in 12 of 20 pairs and tuned in 8 (the rule needed 60% for tuned), so the verdict is DROP. The v2 numbers stay as a finished experiment; v3 needs a new frozen test set, a new rule committed before training, a retrain, and a new blind read.
- **Notes rewrite for facts v3:** 150 of the 200 notes needed rewriting (105 of the 200 fights are duels or small fights); progress is in the Plan B paragraph above and in the git log; files `research/train/notes_v2/fix01.json` onward (a later file replaces the same item; `notepool.batches()` applies them).
- **Owner Q&A (2026-11-11):** after a keep-or-drop win the winner becomes the default fight-note model in the app (a model-name swap through the same gate and retries; if the gate rejects after retries the app shows the facts without a note); fight notes are NOT in the app yet (they need the clip report page, Plan 5); the tuned fight-note model does not replace the report model (separate decision); "judge" means the model chooses what mattered and explains it with a hedged read, nothing in the software checks that judgement (the gate checks numbers, names, tone), only the owner's blind marks and later the user study do. Who writes the notes: Claude writes the 200 training notes from the fact sheets; the owner's role is to find what is wrong (their marks and error reports found every v3 fix) and to run the blind read; disclosure that the training notes are AI-written is deferred by the owner but will be needed in the thesis (OQ-19a).
- **Not done / not started:** user study, ethics, instrument choice (OQ-20), champion picks and buff/nerf tracking (cut line rows 4-5), per-patch automation, report notes in the new style, the in-game encouragement module (D-009), the VLM highlight step, the Overleaf chapters (draft pushed S-030, AI-declaration conflict OQ-19a open), the formal O2 systematic review.
**v3 result and v4 verdict notes (2026-11-12 to 2026-11-14; `V-OBS` unless marked; full handoff in `NEXT_STEPS_V4_NOTES.md`):**
- **v3 (facts v3 + advice, 200 notes, tuned Qwen3-4B Q8_0 vs stock Qwen3-8B Q4_K_M, 100 frozen sheets, `research/train/comparison_v3.json`):** gate first attempt tuned 83/100 vs stock 24 (few-shot 52), after retries 98 vs 37 (79); numbers verified 1,593/1,611 vs 496/506; names 1,345/1,345 vs 800/803; first-attempt time 7.0 s vs 7.4 s; automatic part says KEEP. Stock fails mostly on banned causal wording (tone), so the gap mostly measures obeying the style rules; few-shot closes about half of it. The owner marked 2 of 20 pairs on the blind sheet (tuned, stock) and then asked to see the key (opened 2026-11-12 at the owner's request, so further marks are not blind); the sheet is a diagnostic, not the rule's test.
- **Owner's verdict on v3 (2026-11-12):** not up to standard. Fight 2 was a fight the player took no part in (an objective window); the coach's read pointed out obvious facts and sometimes invented causes (a ward lead "helping the enemy find" a teammate). Fights are anchored on the player's own kills/deaths/assists and objectives the player was near, which is how far-away "fights" arise (about 1% of fights).
- **D-020 (owner, 2026-11-12), v4 design:** (1) 400 notes; (2) the read is the coach's opinion with a **verdict** (good fight / should have skipped / even trade / caught out of position / not your fight), checked against computed facts; (3) caught-alone-and-weak fights become "may have been out of position" with general positioning advice by death zone; (4) summoner spells (Flash) in the facts; (5) health bars and poke stay as check questions for the later VLM step; (6) far-away fights kept only when the direct lane opponent took part.
- **Built and committed (tests pass):** facts v4 (`demo/fightfacts2.py`, `demo/fightsheet.py`, 9 tests in `test_fightfacts3.py`): death zone, spell counts (whole match only: no per-cast timing exists), pre-fight edge (level + gold averages of the champions that took part; thresholds 1000 gold / 3.0 / 1.5 PROPOSED, chosen so that on 2,178 real fights clear 14%, slight 27%, even 59%; the first thresholds gave clear 43% and were rejected), lane-opponent flag, selection rule `keep_fight`. Gate v4 (`demo/fightnote4.py`, 9 tests): verdict list and consistency checks (a far player must get not_your_fight; caught_out_of_position needs a lonely death; good_fight rejected when the enemy had a clear edge and your side was not larger; should_have_skipped rejected when your side had the edge; even_trade rejected on a clear edge with equal numbers), read at most 55 words with at most 1 number and at least 3 words not in the sheet (a proxy for "not a restatement", PROPOSED). Zones checked only by role on 150 real matches (top, bottom, mid deaths landed in the right lane). `demo/notepool.py` is parameterised by `NOTE_VER` (`v4` = own folders, salt `notes-v4`, v4 gate and prompt; default `v2` unchanged).
- **v4 pool and notes:** 400-fight pool built (private `dataset/train/v4/note_pool.jsonl`; 168 won, 168 lost, 64 even; 80 per role; 61 duels, 161 small fights, 178 team fights; 15 far-away fights). **Batch 1 (items 1-12) written by Claude and passing the gate; the owner has not marked it** (`research/train/notes_v4/review_batch1.md`). Items 13-400 are waiting for the owner's review of the style. Caveat: the verdicts are Claude's opinions and the gate cannot check that an opinion is right.
**Next free IDs after this entry:** session S-044, decision D-021, open question OQ-26, paper [R150], source [S60].

### S-044 — 2026-11-16 — Mac clone: pulled GitHub, applied the owner's marks on v4 batch 1 (items 1-10)

**Pull:** `main` fast-forwarded 23af2c4 → 0c6d127 (vision proof, 24 commits); the branch `fight-notes-week` (main + 109 commits, last 2026-11-14) was checked out locally with tracking. Nothing pushed.
**Owner's marks** (typed into `research/train/notes_v4/review_batch1.md`, left as written): items 3, 7, 8, 10 ok; item 1 A but "the could have done is useless since the fight was good and he won"; item 9 "no need for what you could've done differently"; item 2 "the check in clip should also ask who engaged"; item 4 the support-for-support trade was good for the player's side (2 against 3, the marksman lived), still an even trade but a good outcome; item 5 "how were there no teammates near me even though Nasus died after me … I died in a team fight with my own team … start tracking the damage done by my champion in each fight and the damage done by my counter lane opponent"; item 6 the read was wrong: mid and jungle made a pick on the marksman without vision, were turned on, and died 2 against 4 after killing Miss Fortune.
**Changed (code, tests run on the Mac with the synthetic world, `V-OBS` of our own code only):**
- `demo/fightfacts2.py`: teammates near the player's death also count when they died (after the player) or got a kill within `exact_s` = 10 s (PROPOSED) of the death at an exact kill spot within 2,500 units; a teammate already dead does not count; `death.allies_near_champions` lists who counted. Cause of item 5 (our reading, not checked on the match): the interpolated position of a champion who dies seconds later is pulled toward the next minute snapshot. New per-fight damage for the player and the direct lane opponent: `recorded_damage` (kill-event damage lists, per target the larger of the two records so a hit is not counted twice; damage to survivors mostly missing) and `window_damage` (change of `damageStats.totalDamageDoneToChampions` between the minute snapshots around the fight; whole minutes, can include damage outside the fight).
- `demo/fightsheet.py`: died-alone text names the new rule; new theme `fight_damage` appended LAST (existing ids do not move unless the died-alone fact disappears from a sheet).
- `demo/fightnote4.py`: for a `good_fight`, advice may be empty and must not contain "could/might/should/would have" (at most one "worth repeating" line); schema `advice.minItems` 0; SYSTEM: who-engaged check question, read guidance on trades (who survived, who was outnumbered) and picks followed by a collapse, "lonely death" only with the died-alone fact.
- Tests: `test_fightfacts3` 15 (adds 6; also fixed a stale assertion that failed before this session: the sheet's edge now carries `n_us`/`n_them`), `test_fightfacts2` 14 (two expectations updated: an ally who kills at the fight 4 s after your death now counts as near), `test_fightnote4` 11 (adds 2); `fixture_fight.make_world(champ_damage_per_min=...)`. All fight tests pass: 154 in 10 files.
**Notes:** `research/train/notes_v4/batch01.json` items 1, 2, 4, 6, 9 rewritten (1 and 9: advice removed, who-engaged check; 2: who-engaged check; 4: even trade read as a good outcome while outnumbered with the marksman alive; 6: verdict `should_have_skipped`, read about a pick without sight of the other enemies). **Pre-check (scratchpad harness that rebuilds the sheets from the review file, real gate, real 16.20 vocabulary): 12/12 pass; the originals of items 1 and 9 fail the new rule and nothing else does.** Final check needs `notepool.py check` on the PC (the pool is not on the Mac). Round-2 sheet for the owner: `research/train/notes_v4/review_batch1_round2.md`.
**Not done / open:** item 5 not rewritten (needs `NOTE_VER=v4 python demo/notepool.py resheet` on the PC, then a new note from its new facts); the resheet adds the damage fact to every pool sheet and may remove the died-alone fact from some (then their fact ids shift; `resheet` prints them). **Discrepancy for the owner (item 4):** the comment says the kill went to the marksman and the enemy support got theirs, but the facts say Thresh (support) killed Blitzcrank and Veigar, listed by the match data as the enemy's ADC (bottom lane), killed Thresh; the read was written without claiming who got the gold (resolved the same day: the owner said they had misread it). The interpolation fix is limited to the died-alone count; the "champions near the first kill" count still uses plain interpolation. Nothing committed.
**Later the same day:** the owner asked what the models are given, for a diagram of the whole system and whether the project is close; answered in chat, and the diagram was published as a private artifact, "LoL AI Coach System Map" (https://claude.ai/artifact/67NZKSEFxsV2XqrhFAdCy1; system map, one model request with the gate loop, the input table, real example inputs). Assessment given: the building is far along, but the user study (the thesis's main result) has not started and the submission deadline is still unknown (OQ-1). **Decision D-021: in-game encouragement is out of scope** (owner); `DEFENCE_PRESENTATION_BRIEF.md` §4/§5 and the diagram updated.
**Hooked up for the PC (owner asked, same day):** the diagram's source is in the repo (`docs/system_map/coach_system_map.html`) and the link is in the header pointers and `NEXT_STEPS_V4_NOTES.md`; the note pre-check used on the Mac is now `demo/precheck_review.py` (rebuilds sheets from a review file; 12/12 on batch 1 from its repo location). New folder `thesis_latex/` (README + `.gitignore`) for a copy of the Overleaf project. **It is empty:** no copy of the LaTeX exists on the Mac or in the repo (the S-029/S-030 draft lived only in another session's files), the Mac has no LaTeX, and Overleaf Git integration is a paid feature ([S60]); the owner has to download Menu → Download → Source once.
**Order of work set by the owner (same day):** (1) finish the v4 fight notes (all 400) and their training, test and blind read, target "by tomorrow" (2026-11-17); (2) then finish the post-match reports; (3) only then check whether report and fight notes can be mixed into ONE model. Background for step 3, discussed but not designed (brainstorming stopped after the first question): the 2026-11-07 spec (N3) already planned one tuned model for both tasks and the v1 tuned Qwen3-4B did both (first-attempt gate pass 295/300 reports, 299/300 old-style fight notes, vs stock Qwen3-8B 231/300 and 288/300); the split came with D-019 ("fight notes first, reports afterwards"); open question for step 3 = what the report half learns from (A: the ~1,000 existing self-distilled reports, B: new Claude-written reports in the v4 style, C: A now, B later; recommended C).
**Next free IDs after this entry:** session S-045, decision D-022, open question OQ-26, paper [R150], source [S61].

---

## 5. Research findings (topic)

### 5.1 What the peer-reviewed / primary literature shows (with data)

**A. Outcome prediction and KPI analysis on Riot API data**

- **[R02] Junior & Campelo (2023), arXiv:2309.02449** `V-FULL`
  Data: 64,556 ranked LoL matches, Iron–Diamond, 12 Jan–18 May 2023, collected with the Riot API via riotwatcher. Features are team-level game state at *percent elapsed time (PET)* 20/40/60/80 %. Table VII (average, cross-validated):

  | Model | 20 % PET | 40 % | 60 % | 80 % |
  |---|---|---|---|---|
  | LightGBM accuracy | 0.6164 | 0.7036 | 0.7788 | 0.8542 |
  | LightGBM AUC-ROC | 0.6744 | 0.7913 | 0.8746 | 0.9409 |
  | Logistic Regression accuracy | 0.6228 | 0.7021 | 0.7722 | 0.8476 |
  | Neural Network accuracy | 0.5614 | 0.5772 | 0.7155 | 0.7337 |

  Table VIII (random search) LightGBM: 0.6189 / 0.7036 / 0.7786 / 0.8548.
  *Our observations (`V-CALC`/`V-FULL`):* (i) PET normalises by **total match duration, which is unknown while a game is running**, so these numbers are not a real-time forecast as defined; our design must use absolute game minute. (ii) In Table VII the XGBoost "AUC-ROC" column is numerically identical to its accuracy column at all four PETs (e.g. 0.6179 vs 0.6178; 0.8516 vs 0.8516) — likely a reporting error; do not cite XGBoost AUC from this paper. (iii) Correlations are reported as correlations; the authors themselves note correlation ≠ causation.

- **[R01] Hojaji et al. (2025), *Computers in Human Behavior Reports* 19:100718, doi:10.1016/j.chbr.2025.100718** `V-FULL` (open access)
  Data: Riot API, EUW, patches 14.1–14.7 (≈ 1 Jan–24 Apr 2024); 39,448 unique players; abstract says 154,000 games, Methods report **137,316 unique valid matches** after cleaning (274,508 team rows, 189 → 103 features). NN (2×64 ReLU, dropout 0.5) reaches **97.42 %** accuracy on the *match résumé* dataset; ≈ 96.15 % average across game phases on timeline data. SHAP ranks: turrets lost > bounty level > turrets destroyed > damage taken > dragons killed. Movement/vision analysis: winning teams have higher total-movement, spread and rotation scores (Cohen's d ≈ 0.05–0.4 depending on phase, Sec. 3.3); higher-ranked players have higher composite vision scores.
  **Data-structure facts confirmed by this paper (peer-reviewed):** timeline gives game state at **1-minute intervals**, includes per-player position once per minute; event files carry **millisecond** timestamps (deaths with position, structure destruction, epic-monster kills, ward placement/destruction); **timeline frames contain no vision features** (only events and the end-of-match summary do); authors list "position only at 1-min intervals → underestimates true movement" as a limitation. Data "available on request"; code at github.com/ESRLAccount/LoL-Data-Analysis-and-Prediction (per paper).
  *Our observation:* the 97 % figure is computed on **end-of-match aggregates** (Sec. 2.2.1.1: totals per player, normalised by match duration) that include turrets lost/destroyed — quantities tightly tied to the win condition. It measures retrospective association, **not forecasting ability**. Do not compare it with in-game prediction results such as [R02].

- **[R05] Do et al. (2021), FDG '21, doi:10.1145/3472538.3472579** `V-ABS` — DNN predicts ranked outcome with **75.1 %** accuracy *before gameplay*, from player–champion experience (after champion select).
- **[R15] IEEE 2025 (11,000+ ranked matches; win-rate features; reports 97.5 %)** `V-ABS` — *unverified, needs scrutiny:* far above the pre-game result in [R05]; check whether the win-rate features include the predicted match (leakage) before any use. Not to be cited for numbers until read.
- **[R14] Bahrololloomi et al. (2023), SN Comput Sci 4(3):238, doi:10.1007/s42979-022-01660-6** `V-SEC` — [R01] describes an 86 %-accuracy heuristic model; [R02] Table I labels it a decision-tree study. Descriptions differ; read the primary paper before use.

**B. Coaching / feedback / computational support**

- **[R03] Lee, Cho & Yoo (2026), "LeagueBot", arXiv:2602.01213** `V-FULL` — the closest study to our topic.
  Live voice LLM companion (GPT-4.1 + ElevenLabs) during LoL matches, using game data from the LoL API. **Within-subjects, n = 33 novice players (34 eligible, 1 excluded), one match per condition, condition order randomized, in-game text chat disabled.** Measures: CORGIS (3 of 4 dimensions), IMI (interest/enjoyment, pressure/tension), SUS. Results (paired t-tests):

  | Measure | Chatbot | No chatbot | p | d |
  |---|---|---|---|---|
  | Cognitive challenge | 4.58 | 5.26 | .002 | 0.58 |
  | Performative challenge | 5.50 | 6.08 | .003 | 0.56 |
  | Tension | 3.61 | 4.08 | .043 | 0.37 |
  | Enjoyment | 5.21 | 5.13 | .724 | −0.06 |
  | Decision-making challenge | 4.44 | 4.50 | .862 | 0.03 |
  | Win rate | 0.47 | 0.56 | .620 | — |
  | KDA | 3.47 | 2.54 | .214 | — |

  SUS = 76.7. **No significant effect on enjoyment, decision challenge, win rate, KDA.** Reported problems: hallucinated (non-existent) items, >5 s latency, unsolicited speech disruptive (pilot; then disabled), verbose answers. Authors' interpretation: decision-making support may work better **pre-/post-game** than live; call for **longitudinal** studies, personalization, long-term memory of recurring mistakes. Limits: small sample, single session, one game.
- **[R04] Zhou, Doerner, Ryan & Pierse (2021), CHI PLAY '21 EA, doi:10.1145/3450337.3483456** `V-ABS` — "AI Coach" for Apex Legends: random-forest skill model + perturbation of attributes to find impactful actions. Reported: accepting the top-3 tips is associated with **4–7 % improvement in *expected* skill** (a model-based estimate); a **retrospective (observational)** analysis found players who naturally followed top suggestions improved more. Not an RCT; different game.
- **[R07] Rijnders, Wallner & Bernhaupt (2022), PACM HCI 6 (CHI PLAY), doi:10.1145/3549506** `V-FULL` (upgraded S-011, full text read from owner-supplied PDF; full detail in §20) — LoL live-feedback visualisations designed from a community survey (**N = 175**) + expert input; qualitative evaluation with **13 players**; design issues: information density, contextualisation, representation, user diversity. (Six design principles per [R03]'s summary: `V-SEC`.) **Now cited by name in the proposal docx as reference [21] (S-015) — it was missing from the proposal before this session.**
- **[R06] Wallner et al. (2021), CHI '21, doi:10.1145/3411764.3445174** `V-ABS` (bibliographic + excerpt only) — information needs for post-game visualisations; players want to review, reflect on and improve performance (excerpt).
- **[R08] Lee et al. (2025), "Crafting Champions", CHI '25, doi:10.1145/3706598.3713141** `V-ABS` — observation study of esports coaching (**112 hours** of coaching dialogue/footage).
- **[R09] Kleinman, Shergadwala & Seif El-Nasr (2022), CHI '22, doi:10.1145/3491102.3517654** `V-SEC` (via [R03]) — four challenges for esport learners: team collaboration, knowing what to do next, monitoring game state, tracking skill mastery.
- **[R10] Wang, Dormann & Wallner (2024) FDG doi:10.1145/3649921.3650004; (2025) FDG doi:10.1145/3723498.3723801** `V-SEC` (via [R03]) — feature comparison of 15 commercial live companion tools for LoL/Valorant; personalization and transparency matter.
- **[R12] Joshi et al. (2019), ACSW, doi:10.1145/3290688.3290750** `V-ABS` — behavioural clustering + recommender for player improvement (Destiny 2).
- **[R11] Kim, Lee & Park (2025), "LoL-MDC", *Appl. Sci.* 15(13):7190, doi:10.3390/app15137190** `V-FULL` — compacts Match-V5-derived JSON for LLMs. NA patch 14.22: **75,849 → 1,591 tokens** (cl100k_base; >97 % reduction; KR similar); key events chosen by change in a win probability built from a generalized Pythagorean expectation over gold/XP advantage at 1-min steps (`MomentumImpact = |P(t+1) − P(t)|`); paper states a raw Match-V5 response typically exceeds 300 kB (~120,000 tokens). Evaluation with GPT-4o is **qualitative on five matches**; authors state hallucination frequency was **not systematically quantified** (their own limitation). Data came via LOL.PS from Match-V5 and are available only with Riot's permission.
- **[R13] *Appl. Sci.* 2025, 15(10):5241 (linear/ensemble ML for LoL winner prediction)** `V-ABS` — snippet only; low priority.

**C. Commercial "AI coach" products (existence only)** — RiftCoach (riftcoach.com), STATUP.GG (statupgg.itch.io) advertise live/post-game AI coaching. Marketing pages only; **no effectiveness evidence reviewed**; Riot-policy compliance **not verified**.

### 5.2 Gap analysis (revised S-006, 2026-09-27 — now covers commercial products, not just papers)

**Academic side (unchanged by S-006, still holds):**
- We found **no peer-reviewed study** that builds a *post-game* data-grounded AI coach for LoL from Riot API data **and** evaluates it with players on validated experience measures. ("Not found in our searches", not "does not exist" — a formal database search is still owed, see S-006/O2.)
- The nearest study [R03] is *live*, *novice-only*, *single-session*, n = 33, and found no enjoyment/win-rate effect.
- Prediction papers [R01, R02, R30] stop at prediction/rating; none builds or tests a coaching intervention with players.
- Verified caveat for design: timeline granularity is 60 s [R01]; anything below that (mechanics, sub-minute positioning) is out of reach of the API data.

**Commercial side (new, S-006) — the honest complication:** the *product idea* — an LLM that reads your LoL data and talks to you about your play — is **not** unclaimed territory; at least 4–6 funded products already ship it (§5.3-S006-B). **What none of them have done, as far as anything we could find in any of their public materials, is:**
1. Publish **any** effectiveness evidence — no controlled study, no pre/post skill measure, no validated player-experience instrument (CORGIS/IMI/SUS/SDT), not even a described methodology; every claim is anecdotal or unaudited.
2. Report or measure **hallucination/grounding rate** of the generated coaching text against the underlying match data — a concern the LLM-summarization literature says is real and reducible with structured input [R11, R24, R25], but no LoL coaching product states it checked. **(S-014 note: this item is retained for the historical record but is no longer part of the thesis's primary novelty claim — see §24.3.)**
3. Combine **Riot-API-sourced, policy-compliant, post-game** data with an **academically validated evaluation design** — the two products using Riot API data directly (LoL Sensei, Scoutr.gg) are live/in-match and unvalidated; the validated academic study we have [R03] is live but uses a voice LLM with no Riot API grounding and found no effect.
4. This means the thesis's actual defensible novelty claim narrows from *"an AI coach for LoL"* (taken, several times over, commercially) to **"a rigorously evaluated one"**: grounded generation with a measured hallucination/error rate, tested against validated player-experience instruments, with the search protocol and results published — which is a methods-and-evidence contribution, not a product-existence one. **(S-014 note: superseded in emphasis by §24 — the "rigorously evaluated" framing stands, but the measured outcome it's evaluated on is player experience, not hallucination/error rate; the latter is QA, not the contribution.)**
- Verdict on "could we actually do it, or has it all been done": **it can still be done — but only if the thesis is framed and defended as the validation nobody has published, not as the first LLM coach for LoL (it would not be).**

### 5.3 Additional evidence gathered in S-003 (all numbers are from the cited abstract/record unless marked)

- **[R16] Watson et al. (2025)** `V-ABS` — interviews with **14 head coaches** of professional LoL teams; themes include coaches practising by a **review–plan–do cycle shaped by the pressure to win**.
- **[R17] Kleinman et al. (2022), PACM HCI 6 (CHI PLAY)** `V-ABS` (Crossref abstract) — review of existing computational esports learning tools + online survey/interviews of players' learning needs, analysed with Zimmerman's Cyclical Phase Model of self-regulated learning; states previous work had not examined tools from a learning-theory perspective. Related, not cited in the proposal: Kleinman, Gayle & Seif El-Nasr (2021), Frontiers in Psychology 12:780234, "Because I'm bad at the game!" (SRL in LoL) `V-ABS` partial; Kleinman et al. (2024), "Trust the Process", PACM HCI 8 (CHI PLAY) — bibliographic listing only.
- **[R19] Hodge et al. (2021), IEEE ToG 13(4):368–379** `V-ABS` — first comprehensive case study of **live win prediction in a professional esport** (Dota 2), trialled at a major tournament.
- **[R20] Pedrassoli Chitayat et al. (2023), AIIDE-23 pp. 116–125** `V-ABS` — esports analytics models can have a **short lifespan** because game parameters change; ignored in the literature (authors' claim); Dota 2 case study, model kept accuracy across two newer game versions.
- **[R21] Denisova et al. (2020) CORGIS, IJHCS 137:102383** `V-ABS` — four subscales (**cognitive, performative, emotional, decision-making**), 30 items, developed and validated over three studies with **1,390 players**; 7-point Likert (from the authors' dataset record).
- **[R22] Ryan, Rigby & Przybylski (2006), Motiv. Emot. 30(4):344–360** `V-ABS` — perceived in-game **autonomy and competence are associated with enjoyment**, preferences and pre/post well-being change (four studies). Page range differs between repositories (344–360 Springer vs 347–363 others); Springer used.
- **[R23] Hattie & Timperley (2007), Rev. Educ. Res. 77(1):81–112** `V-ABS` — feedback impact can be positive or negative; **type and delivery** matter; proposes a feedback model; discusses timing.
- **[R24] Ji et al. (2023), ACM Comput. Surv. 55(12):248** `V-ABS` — deep-learning generation is prone to **hallucinate unintended text**; survey of measures and mitigations.
- **[R25] Sundararajan, Sripada & Reiter (2025), arXiv:2510.21034 (INLG 2025)** `V-ABS` — NBA play-by-play summaries by Llama-3.1-70B and Qwen2.5-72B; **3,312 factual errors annotated across 180 summaries**; **JSON input reduced error rates by 69 % (Llama) and 65 % (Qwen)** vs unstructured input; row-structured by 54 % / 51 %; input structure accounts for >80 % of variance in error rate.
- **[R26] Choong et al. (2025), CHI '25** `V-ABS` — qualitative study, **n = 20**, of AI-supported game onboarding: players want control over how AI is used, freedom to choose support level, agency, active learning, transparency.
- **[R27] Lundberg & Lee (2017)** SHAP · **[R28] Ke et al. (2017)** LightGBM, pp. 3146–3154 · **[R29] Guo et al. (2017)** calibration, PMLR 70:1321–1330 — method references, `V-ABS` (abstracts/proceedings metadata; note [R29] evaluates neural networks on image/document classification).
- **Arithmetic used in the proposal (`V-CALC`):** [R02] Table VII, LightGBM vs logistic-regression accuracy at 20/40/60/80 % elapsed: −0.64, +0.15, +0.66, +0.66 points → **within 0.7 points everywhere**. Throughput: see §7.
- **Existing-tool landscape (marketing pages only, no effectiveness evidence reviewed):** iTero.gg "AI macro coach" article (LoL), PureSkill.gg (Counter-Strike), Game Demon, plus [S16]. Not cited.


---

## 6. Riot API findings

### 6.1 Keys and rate limits — `V-OFF` [S01] unless stated

| Key type | Facts |
|---|---|
| Development | Auto-generated on portal login; **deactivates every 24 h**; for prototyping, not public products. Rate-limit figures for dev keys are *not* stated on the portal page we fetched; third-party pages report 20 req/1 s and 100 req/2 min `V-COM` [S11, S12]. |
| Personal | By registering a product (no verification process); for "just the developer or a small private community"; **no rate-limit increases**; Standard APIs yes, Tournaments no; needs a detailed description; **20 req/1 s and 100 req/2 min per region**; **may not be used for public consumption, including open alpha/beta**. Acceptable uses listed: personal research, personal projects, own stats. |
| Personal (LoL docs) | "Examples of approved use cases for **personal** keys": personal sites, **school projects**, proof of concept for a production key [S03]. |
| Production | Public products; needs working prototype/mockups; **500 req/10 s and 30,000 req/10 min per region** (starting). Not needed for the thesis unless the tool becomes public. |

- Limits are **per region**; three limit types exist (application, method, service). **Method-level limits are not published on the page**; they are visible in response headers → to be recorded by the probe [S01].
- **Review time (official FAQ, `V-OFF` [S17]):** applications are typically reviewed weekly for the previous week, "sometimes … up to three weeks"; messages can take up to two weeks. (Community doc [S09] said ~2 weeks, 2023 — superseded.) The FAQ describes personal keys as fit for "testing the API, products for yourself and a small group, or … prototypes" [S17].
- **Contacting Riot:** app messaging was deprecated from **26 Apr 2024**; questions go through **support-developer.riotgames.com** [S17]. Submitting several messages "may kick you to the back of the queue" [S17].
- API-key security: never in code/binaries; share only with teammates via a portal "group" [S02, S03].
- Non-200 responses may have no JSON body; code must rely on status codes (401 no key, 403 bad key/wrong path, 404 not found, 429 → honour `Retry-After`) [S01].

### 6.2 Endpoints relevant to us
- `account-v1`: Riot ID (`gameName#tagLine`) → **PUUID**; Riot recommends PUUID-based endpoints [S03]. SummonerIDs/AccountIDs were slated for removal from payloads on **7 Jul 2025** `V-SNIP` [S06b] → use PUUID only.
- `match-v5` (regional routing): `…/by-puuid/{puuid}/ids`, `…/matches/{matchId}`, `…/matches/{matchId}/timeline`; a `…/by-puuid/{puuid}/replays` endpoint appears in third-party client metadata `V-COM` [S13] — **purpose unverified**. Matchlist `count` 0–100; `startTime` filter only works for matches after **16 Jun 2021**; "not all matches have timeline data" `V-COM` [S10].
- `league-v4` (platform routing): ranked entries by queue/tier/division → seeds for sampling players. `queueType` value `RANKED_SOLO_5x5` `V-OFF` [S03]. **Whether entries expose a PUUID is unverified** (probe `--probe-league`).
- Also listed in the API index [S05]: `league-exp-v4`, `champion-mastery-v4`, `champion-v3`, `lol-challenges-v1`, `lol-status-v4`, `spectator-v5`, `summoner-v4`, `clash-v1`, `tournament-*`, `lol-rso-match-v1` (RSO). Not yet explored. **Re-fetched in full S-017 [S37]: confirmed no chat/communication endpoint exists anywhere in this list — see §6.6.**
- Static data: **Data Dragon** (champions, items, runes, spells); listing on 2026-09-19 showed `dragontail-16.18.1` [S03].
- Local, in-game only: **Live Client Data API** (`https://127.0.0.1:2999/liveclientdata/…`: `allgamedata`, `activeplayer`, `playerlist`, `playerscores`, `playeritems`, `eventdata`, `gamestats`); **League Client (LCU) API — "not officially supported", no guarantees**; **Replay API** (disabled by default; `EnableReplayApi=1` in `game.cfg`) [S03].
- Routing: platform hosts BR1, EUN1, EUW1, JP1, KR, LA1, LA2, NA1, OC1, TR1, RU, PH2, SG2, TH2, TW2, VN2; regional hosts AMERICAS, ASIA, EUROPE, SEA [S03]. **The official table lists no Middle-East/North-Africa platform.** Platform→region mapping used in our probe is the commonly used one and is *not* from the fetched text.
- Retention (community, 2023) `V-COM` [S09]: matches ≈ 2 years, timelines ≈ 1 year; `.rofl` reverse-engineering is against the ToS. **Verify empirically; collect early.** **S-034 `V-OBS`: in a 40-match pilot, match and timeline were both returned for games from 2025-02-26 (≈ 19 months old) — longer than the 1-year timeline claim.**

### 6.3 Data available for modelling
**Match detail** (post-game; fields added in v5 per the "match-v5 changelog" gist [S08], last active Feb 2022; author unverified, see S08 entry): per-participant `championName`, `individualPosition`/`teamPosition` (use `teamPosition`), `champExperience`, `bountyLevel`, `timePlayed`, `totalTimeSpentDead`, `totalTimeCCDealt`, `totalHealsOnTeammates`, `objectivesStolen`, `spell1–4Casts`, `summoner1/2Casts`, `perks`, team champion-kill counts, `gameStartTimestamp`, surrender flags. **No chat-message or ping field is documented anywhere in this payload — confirmed again S-017, §6.6.**
**Timeline** (frames every 60 s; `frameInterval` shown as 60000 ms in third-party examples `V-COM` [S14]; 1-min confirmed by [R01]):
per-player frame: `championStats`, `damageStats`, `currentGold`, `totalGold`, `goldPerSecond`, `xp`, `level`, `minionsKilled`, `jungleMinionsKilled`, `position{x,y}`, `timeEnemySpentControlled` [S08; S15 `V-COM`].
Events: `CHAMPION_KILL` (+ `bounty`, `killStreakLength`, `victimDamageDealt/Received`), `ELITE_MONSTER_KILL` (+`killerTeamId`), `CHAMPION_SPECIAL_KILL`, `TURRET_PLATE_DESTROYED`, `LEVEL_UP`, `PAUSE_START/END`, `GAME_END`, `CHAMPION_TRANSFORM`, `DRAGON_SOUL_GIVEN` [S08]; plus `BUILDING_KILL`, `ITEM_PURCHASED/SOLD`, `WARD_PLACED/WARD_KILL`, `SKILL_LEVEL_UP` `V-COM` [S14]. **No chat or ping event type appears in any event-type list this project has ever fetched, from any source, official or community (re-checked S-017, §6.6).**
> **All field lists above are second-hand until the probe produces `schema_match.json` / `schema_timeline.json` (→ `V-OBS`).**

### 6.4 Riot policies that constrain the design — `V-OFF` [S02, S03] unless stated
- **Registration:** if the product serves players it must be registered with Riot, even if it uses no documented API; description must stay current. Must display the legal boilerplate ("… isn't endorsed by Riot Games …").
- **Game integrity:** no information absent from the game client that gives a competitive edge; must not alter the game goal; no unfair advantage; should increase, not decrease, decision diversity; **may highlight important decisions and offer multiple choices but must not remove decisions**; **no alternatives to official ranking systems (e.g. MMR/ELO calculators)**; no analysing players deliberately hidden by the game.
- **Unapproved use cases** [S03]: win rates for Augments/Arena items; **any game-session-specific information previously unknown to the player**; **apps that dictate player decisions**; public display of custom-queue history without opt-in.
- **Aug 2025 tightening (patch 25.17)** `V-SNIP` [S06]: power-spike notifications, dictating player actions, tracking enemy ability/summoner-spell cooldowns "will no longer be approved".
- **Oct 2025** `V-SNIP` [S07]: Spectator-V5 to be deactivated (anonymity changes); post-match APIs such as Match-V5 unaffected. (Index still lists spectator-v5 — see §4.)
- Monetisation rules irrelevant to a thesis but note: free tier required; "transformative" content [S02].

**Design implication (our reasoning, not a Riot statement):** a **post-game** coach built on Match-V5 data avoids the live-info and dictation restrictions; a **live** coach carries policy risk and, per [R03], showed no decision-challenge benefit. Decision D-001 (scope) is pending with the owner.

### 6.5 Live coaching — feasibility verdict (S-002)

**Status of evidence: documentation + literature only. Nothing here is `V-OBS` until `live_client_probe.py` is run.**

| Question | Finding | Source / level |
|---|---|---|
| Does `riot_api_probe.py` test live data? | No — post-match endpoints only | our script |
| Remote live route (Spectator-V5)? | Riot DevRel announced deactivation (Oct 2025); the API index still lists it on 2026-09-19 → **do not plan on it**; status unverified | [S07] `V-SNIP`, [S05] `V-OFF` |
| Local live route (Live Client Data API)? | Officially documented: served by the game client at `https://127.0.0.1:2999/liveclientdata/*`, "only available locally for native applications". Doc examples call it with no API key | [S03] `V-OFF` |
| Does it still work under Vanguard? | FAQ (April 2024 rollout): "overlays and internal tools using the API, game client, and in-game APIs should continue to function"; memory-reading tools stopped; LCU/in-game APIs are not owned by DevRel — no support or update guarantees | [S17] `V-OFF`, may be outdated |
| What data does it expose? | Per the doc's samples: own stats/gold/abilities/runes; all players' champion, level, items, scores, summoner spells, runes, team, `isDead`, `respawnTimer`; event list; game mode/time/map. **No position, vision, chat, ping or cooldown fields appear in the sample responses (re-confirmed S-017, §6.6).** | [S03] samples `V-OFF`; real payload unverified |
| Is a live coach *allowed*? | **Unresolved.** Unapproved: session-specific info "previously unknown to the player", "apps that dictate player decisions" [S03]; Aug 2025 snippet adds power-spike notices, dictated actions, enemy-cooldown tracking [S06]. Permitted: "highlight decisions that are important and give multiple choices" [S02]. Whether specific coaching messages fall on the "dictate" or "highlight" side is a judgement only Riot can make. Registration is required for any product serving players, even without the web API [S03] | `V-OFF` / `V-SNIP` |
| Does live coaching help players? | The one study found [R03]: reduced cognitive challenge, performative challenge, tension; **no effect** on enjoyment, decision challenge, win rate, KDA; problems with >5 s latency, hallucinated items, unsolicited speech, verbosity; authors suggest decision support fits pre-/post-game better | `V-FULL` |

**Verdict.** (1) A live coach is technically reachable only through the local Live Client Data API on the player's PC; data richness is likely scoreboard-level plus events (to be confirmed by the live probe). (2) The blocking risk is **policy**, not the API key: the game-client API needs no Riot key, so a personal key does not gate it, but Riot's product rules and registration still apply. (3) Evidence of benefit is thinner than for post-game feedback (one n = 33 single-session study, mostly null on outcomes). (4) Therefore live is a **higher-risk, lower-evidence** option than post-game; it is only justified if the owner's goal is specifically *in-match* experience, and then only after Riot answers a concrete written question.

**Options for D-001 (owner decides):** A) post-game only; A+) post-game core + live module **only after** Riot's written answer and a clean live-probe result, framed as *information-on-request*, never dictated actions; C) live-first (not recommended on current evidence).

### 6.6 Chat and ping data — explicitly checked, not exposed (S-017, 2026-10-07)

**Question asked by owner:** "if the api key shows players messages and pings."

**Answer: no.** This was re-verified directly against live Riot documentation this session (not just inferred from the field lists already on record in §6.2/§6.3/§6.5, though those are consistent with this finding and always have been):
- Fetched `developer.riotgames.com/docs/lol` [S37] and `developer.riotgames.com/apis` [S05] in full this session and read specifically for chat/communication/ping content.
- **No chat message field, no voice-chat field, and no ping (map-ping/command-ping) field or event type appears anywhere** — not in Match-V5's match-detail payload, not in the Timeline's per-frame or event data, not in the Live Client Data API's documented sample responses (`activeplayer`, `playerlist`, `playerscores`, `playeritems`, `eventdata`, `gamestats`), not in Spectator-V5, and not in any other endpoint in the full API index (`champion-mastery-v4`, `champion-v3`, `clash-v1`, `league-exp-v4`, `league-v4`, `lol-challenges-v1`, `lol-rso-match-v1`, `lol-status-v4`, `match-v5`, `spectator-v5`, `summoner-v4`, `tournament-stub-v5`, `tournament-v5`).
- A supplementary web search for any Riot statement or community discussion of chat/ping API access surfaced only Riot's **in-client chat-restriction/chat-ban moderation system** (`support.riotgames.com/.../penalties/chat-restrictions`) — this is server-side behavioral enforcement against toxic chat, a completely different thing from a developer-facing data API, and does not expose chat content to third-party applications either.

**Scope of this verdict:** this confirms the **documented, current (as of 2026-10-07) state of Riot's public developer-facing APIs**. It does not rule out (a) chat/ping data being readable through undocumented means such as local memory-reading (which Riot's own policy and Vanguard anti-cheat treat as against the rules — see §6.4/§6.5), or (b) some historical API version having exposed it before our observation window. Neither of those is relevant to this project's design, which only ever planned to use documented, policy-compliant endpoints — but stated for completeness per rule 1.

**Implication for design:** this closes out a real, previously-unchecked gap in our own records (§6.2/§6.3/§6.5 listed every known field but had never explicitly confirmed chat/ping absence). It does not change any existing decision — the coaching design (§8, §24.1) was never planned to use chat or ping data, since neither has ever appeared in any field list this project has seen. New source **[S37]** added to §14.

### 6.7 Dataset readiness — honest accounting (S-017, 2026-10-07)

**Question asked by owner:** "the datasets that are made and ready to be used for league and the data they contain."

**Answer: this project has not collected or obtained any dataset of its own. There is no first-party dataset "ready to use" right now.** Specifically:
- `riot_api_probe.py` and `live_client_probe.py` (§14 "Files in this project") have **only ever run against local mocks**, both at creation (S-001 item 7, S-002 item 3) and in every session since. **No real Riot API call has ever succeeded from this project.** The sandbox's own egress proxy blocked the one attempt made from inside a Claude session (S-001 item 6: `x-deny-reason: host_not_allowed`); the scripts were written so the **owner** could run them locally with a real key, which has not yet happened (§12 item 1, still open).
- **O2 ("Dataset v1," §9) — collecting ≥20,000 ranked matches with timelines — is a planned future objective, due Wk 4 of the current 12-week plan, not something that exists yet.** No matches have been collected, no schema has been generated from real responses, and every field list in §6.2/§6.3 is still "second-hand until the probe produces `V-OBS` schemas" — exactly as flagged throughout this file.
- The only datasets with any standing in this project are **two third-party, published datasets cited in the literature** — neither downloaded or held by this project:

  | Dataset | Behind which paper | Size | Scope | Access | What it contains |
  |---|---|---|---|---|---|
  | Zenodo archive, doi:10.5281/zenodo.8303397 | [R02] Junior & Campelo (2023) `V-FULL` | 64,556 ranked matches | Iron–Diamond, EUW region, 12 Jan–18 May 2023, collected via riotwatcher | Public Zenodo DOI — could be downloaded directly, **not yet attempted by this project** | Team-level game state at four fixed elapsed-time checkpoints (20/40/60/80% of match duration) — gold/XP/kill-type features used for their win-prediction models (Table VII/VIII, §5.1) |
  | "Available on request" + processing code at github.com/ESRLAccount/LoL-Data-Analysis-and-Prediction | [R01] Hojaji et al. (2025) `V-FULL` | 137,316 valid matches (154,000 raw per abstract — discrepancy flagged §20.2, unresolved) | EUW region, patches 14.1–14.7 (≈Jan–Apr 2024), 39,448 unique players | Requires contacting the authors — **not yet attempted by this project** | Match-level aggregates per participant (103 features after cleaning) **plus** full timeline data: 60-second frames (gold/xp/level/CS/damage/position per player) and millisecond-timestamped events (kills, objectives, wards) — this is the richest field-level description on record in this file (§6.3) |

- **Field-level content of what *our own* collector (once run) would produce** is documented second-hand from Riot's own API schema (§6.3) and from these two papers' methods sections, but has never been directly observed by this project (`V-OBS` status is reserved for that and has never been reached — see §2).

**Bottom line for the owner:** if "ready to use" means something sitting in this project right now that can be loaded and modeled on immediately — no, nothing like that exists yet. The fastest path to real data is either (a) running `riot_api_probe.py`/a proper collector with your own Riot API key (§12 item 1, the single most-repeated outstanding action item in this file), or (b) requesting the [R01] Hojaji et al. dataset directly from its authors or downloading the [R02] Junior & Campelo Zenodo archive, both of which are public/requestable third-party resources, not ours.

---

## 7. Data usability assessment (can the data feed a model?)

| Capability needed | What the data offers | Evidence | Status |
|---|---|---|---|
| Outcome model at minute *t* | 60 s frames: gold, xp, level, CS, damage, position, champion stats; events with ms timestamps | [R01] (1-min frames, ms events); [R02] shows models on Riot-API aggregates reach 0.62–0.85 accuracy by PET | Plausible; **probe + our own leakage-safe evaluation pending** |
| Player benchmark vs peers (rank/role/champion) | Match aggregates + timeline; rank via league endpoints | [R01] uses rank tiers Iron–Challenger with the same data | Plausible; needs rank retrieval check |
| Key-moment detection (win-prob swings, objective/kill events) | Events + frame state | Event types listed [S08, S14] | Depends on probe |
| Positioning / map-movement insight | 1 position per player per minute | [R01] does exactly this and lists the 1-min limit | **Coarse only** |
| Vision-control insight | Ward events + match-level vision score; **no vision in frames** | [R01] | Partial |
| Mechanical skill (aim, skillshots, APM) | **Not in API** | [R01] limitation; [R03] prompt forbids mechanical commentary | ❌ out of scope |
| Chat / ping content | **Not in any documented API** (confirmed S-017, §6.6) | [S03], [S05], [S37] | ❌ out of scope |
| Live/real-time coaching | Local Live Client Data API only; Spectator-V5 status unclear | [S03], [S05], [S07] | ⚠ policy-risky |
| Large-scale sampling | Throughput below (`V-CALC`) | [S01] | Feasible on paper |
| Historical depth | Community claims 2 y / 1 y | [S09] `V-COM` | **Verify** |

**Throughput (`V-CALC`, from [S01] personal-key limit only):** 100 req / 2 min = 50 req/min; 2 requests per match (detail + timeline) → **25 matches/min = 1,500/h = 36,000 per 24 h per region**, *if only the application limit binds and there are no retries*. 20,000 matches ≈ 13.3 h; 64,556 (size of [R02]) ≈ 43 h; 137,316 (size of [R01]) ≈ 91.5 h. Match-ID listing calls and method-level limits are extra → probe must record headers. Storage sizing: 20,000 matches × ~30 frames × 10 players ≈ 6 million participant-frame rows (assumes ~30-min median game: [R02] EDA reports median 30.01 min).

---

## 8. Candidate approach (HYPOTHESES — not decisions, not results)

1. **Data layer:** collector with rate limiting → raw JSON store → tabular tables (`matches`, `participants`, `frames`, `events`); patch/version kept as a field.
2. **Model layer (to be evaluated, not assumed to work):** (a) win-probability at minute *t* using only information ≤ *t*, time-based train/test split by patch window, calibration reported; (b) peer-benchmark model for per-player metrics conditioned on rank/role/champion; (c) key-moment detection from win-probability swings and events; (d) SHAP-style attribution for *why* a metric matters (as in [R01]); note [R04] used model perturbation to rank actions but its causal reading is limited.
3. **Feedback layer:** structured findings → LLM renders natural language **only from supplied data** (compact input format like [R11]); automated grounding check; concise "conclusion-first" style (lesson from [R03]).
4. **Evaluation layer:** within-subjects (as [R03]) or longer pre/post; IMI, CORGIS, SUS (validated instruments used in [R03]); add usefulness/trust items and interviews. Other instruments (e.g. GEQ, PENS) — **not yet sourced; do not cite until verified.**

---

## 9. Research questions & SMART objectives (PROPOSED — for owner approval)

**Draft RQs**
- **RQ1 (feasibility):** Which coaching-relevant signals can be derived from Riot API post-match data (match + timeline), and what are its resolution limits?
- **RQ2 (modelling):** How well can outcome and per-player performance benchmarks be modelled from information available up to minute *t*, when evaluated leakage-safely across time/patches?
- **RQ3 (experience):** Does data-grounded post-game AI coaching change players' perceived challenge, tension, enjoyment and perceived usefulness relative to no coaching? **(S-014: this is now the thesis's primary RQ — see §24.)**

> Week numbers are relative to project start (W1). **Every numeric target marked PROPOSED must be re-justified after the probe (§12) and once real deadlines are known (OQ-1).**

| ID | Objective (Specific) | Measurable acceptance criteria | Achievable / Relevant (evidence) | Time-bound |
|---|---|---|---|---|
| **O0** Compliance & access | Register the thesis as a Riot Developer Portal product (personal/school-project category), apply for a personal key, and write a policy checklist from [S02, S03, S06]. Ask Riot (**one** ticket on support-developer.riotgames.com; replies can take up to 2 weeks [S17]) whether a small closed user study — and, if chosen, a live in-game feature — fits. | Portal status = registered; key application submitted; checklist file in repo; Riot's answer stored in §11. | Personal keys list "school projects" as approved [S03]; personal keys forbid public/beta use [S01] → question is necessary. | Register + apply **W1**; checklist **W3**; Riot ticket sent by **W3**, answer expected by **W6** |
| **O1** Evidence base | Complete a documented review of (a) LoL/MOBA outcome prediction & KPIs, (b) esports coaching/feedback & computational support, (c) player-experience measurement. | **≥ 30 sources** (PROPOSED) logged in §14 with verification level; every numeric claim used in the thesis comes from a source read at `V-FULL` or flagged; search log in §12 complete enough to defend any novelty claim. | 15 sources already logged in S-001 (7 read in full or abstract with numbers: R01–R05, R07, R11). | **W8** |
| **O2** Dataset v1 | Collect and validate ranked Summoner's Rift matches with timelines from one platform, ≥ 2 patches, stratified by rank tier. | **≥ 20,000 matches** (PROPOSED; between-source comparators: 64,556 [R02], 137,316 [R01]; ≈ 13 h API time `V-CALC`); data-quality report: % with timeline, % dropped, matches per tier, patch distribution; data dictionary generated from real responses (`V-OBS`). | Feasible at documented limits if probe confirms headers and timeline availability. | **W8** |
| **O3** Baseline models | Deliver a reproducible, leakage-safe evaluation of outcome models at fixed minutes *t* ∈ {5, 10, 15, 20, 25} using only data ≤ *t*. | Time-based split (train earliest patches, test latest); accuracy, ROC-AUC, Brier score + calibration curve, 95 % bootstrap CIs; ≥ 3 model families incl. logistic-regression baseline; a claim of "better than baseline" only if paired-bootstrap CI excludes 0; one-command rebuild from raw data. | [R02] reports LightGBM ≈ logistic regression at most PETs (Table VII) → gains are not guaranteed; we report whatever we find. | **W13** |
| **O4** Coaching prototype | Build a post-game coaching prototype: input Riot ID + last *K* matches (K to be set from data availability); output ≤ 3 prioritised, evidence-linked coaching points per match (metric, player value, peer benchmark, direction/size) plus natural-language text. | (a) **100 %** of numeric statements traceable to data fields via automated check on ≥ 100 generated outputs + manual audit of a sample (PROPOSED sizes) — **QA gate, not the research contribution (S-014, §24.3)**; (b) **0** violations against the O0 policy checklist (no live info, no MMR/ELO-style rating, no dictated actions); (c) latency and cost per report measured and reported. | Hallucination was a reported failure in [R03]; grounding check addresses it. Policy path chosen per §6.4 (D-001). | **W22** |
| **O5** Experience evaluation | Run an ethics-approved user study with LoL players comparing coaching feedback vs control on validated measures. **Primary objective of the thesis (S-014).** | **N ≥ 20** (PROPOSED — final N from a power analysis; comparator n = 33 in [R03]); IMI (enjoyment, tension), CORGIS subscales, SUS, usefulness/trust items, semi-structured interviews; counterbalanced within-subjects; effect sizes + 95 % CIs; **null results reported**; no "improved" claim unless CI excludes 0. | [R03] found no enjoyment effect after one session → design should include a longer/pre-post component; needs recruitment + ethics (OQ-6, OQ-7). | Ethics submitted **W16**; study complete **W26** |
| **O6** Documentation & traceability | Keep this file and the repo audit-ready. | CLAUDE.md updated at the end of **every** session; each thesis claim mapped to a registry ID (§14); at submission **100 %** of numeric claims traceable (checklist audit). | Owner rule #4. | Continuous; audit **W29** |

---

## 10. Draft timeline

> **ASSUMPTION A-01 (placeholder):** 30 weeks total. Replace with the real GIU calendar (OQ-1); phase lengths rescale proportionally.
> **Front-loaded on purpose:** Riot key processing (up to 3 weeks, official FAQ [S17]), possible data-retention limits (`V-COM`), and ethics approval are the long-lead items.

```
                                                 1         2         3
                                        123456789012345678901234567890
P0  Setup & scoping                     ██····························  W1-W2
P1  Literature review                   ████████······················  W1-W8
P2  Riot access + API probe             ███···························  W1-W3
P3  Data collection + pipeline          ··██████······················  W3-W8
P4  EDA + leakage-safe baselines        ·······██████·················  W8-W13
P5  Coaching engine (model+feedback)    ···········██████████·········  W12-W21
P6  Prototype UI + policy review        ·················█████········  W18-W22
P7  Ethics + study design + pilot       ···············███████········  W16-W22
P8  Main user study                     ·····················█████····  W22-W26
P9  Analysis                            ·························███··  W26-W28
P10 Writing (full draft ~W24)           ·······██████████████████████·  W8-W29
P11 Defense prep + buffer               ····························██  W29-W30
Milestones (◆)                            ◆    ◆    ◆        ◆   ◆ ◆ ◆
```

| Milestone | Week | Gate (must be true to proceed) |
|---|---|---|
| **M1** | W3 | Probe run; real response headers, schema and timeline availability logged (`V-OBS`); scope decision D-001 made; portal registration + key application submitted |
| **M2** | W8 | Dataset v1 + data-quality report; literature review synthesis (O1, O2) |
| **M3** | W13 | Leakage-safe baseline report (O3); go/no-go on modelling approach for coaching engine |
| **M4** | W22 | Prototype freeze; policy checklist passed (O4); ethics approval in hand |
| **M5** | W26 | User study data collection complete (O5) |
| **M6** | W28 | Analysis complete; all claims mapped to registry IDs |
| **M7** | W30 | Final thesis + defense materials |

**Phase deliverables**
P0 scope note + repo skeleton · P1 review protocol, screening log, synthesis · P2 probe report, policy checklist · P3 collector, schema, dataset v1 · P4 EDA notebook, baseline report · P5 benchmark models, key-moment detector, feedback generator + grounding checker · P6 prototype, compliance review · P7 ethics application, protocol, pilot results · P8 study data · P9 statistics, qualitative coding · P10 thesis chapters · P11 slides, rehearsal.

---

## 11. Decisions log and open questions

**Decisions**
| ID | Decision | Date | Basis |
|---|---|---|---|
| D-000 | Project rules adopted (§1) | 2026-09-19 | Owner instruction |
| D-002 | Proposal drafted with **scope A (post-game)**, objectives O1–O9 | 2026-09-19 | Default pending D-001; changes needed in §1 Scope, stage 5 policy checklist and O1 if owner chooses B/C |
| D-003 | Proposal timeline stretched from 12 weeks (3 months) to **16 weeks (4 months)**; references trimmed **26 → 19** (4 cut, 4 Riot-portal citations merged into 1) | 2026-09-19 | Owner request (S-004); does not change §10's separate 30-week working-plan placeholder (A-01) |
| D-001 | **PENDING — scope:** (A) post-game coach [suggested default], (B) pre-game/champion-select support, (C) live in-game companion | — | Evidence for A: §6.4 policy restrictions; [R03] authors' interpretation that decision support suits pre/post-game; 60 s data granularity [R01]. Owner decides. |
| D-004 | **DECIDED AND FINAL: League.** Riot-API, data-grounded post-game coach (scope A, D-002). Melee/Slippi and Brawlhalla/CV (§15, §22) not pursued. Re-confirmed 2026-09-30 (S-013, after the generalization check) and 2026-10-02 (S-014, final). | 2026-09-30, reaffirmed 2026-10-02 | Owner's explicit instruction, 2026-09-30: "okay so we could work on league." Reaffirmed 2026-10-02: "okay then we are going with league." |
| D-005 | **Primary outcome = player experience, not hallucination/grounding rate.** Grounding checking remains an engineering QA gate (O4) only. | 2026-10-02 | Owner's explicit correction, 2026-09-30: "my focus is player experince not hallucinations"; confirmed again 2026-10-02. See §24. |
| D-007 | **Scope expanded to 4 parts (owner, 2026-10-13): (1) pre-match champion-select coaching, (2) in-game itemization + encouragement, (3) post-match LLM advice + encouragement/comments, (4) player-experience measurement/enhancement literature scan.** Partly supersedes D-001/D-002/D-004's "post-game only" scope line and §24's scope line; D-005 (player experience = primary outcome) unchanged. Which parts are committed vs. stretch is **OPEN (OQ-17)**. | 2026-10-13 | Owner's explicit message; implications in S-022 (policy: LCU/Live Client approval-gated; novelty: [R37] covers in-game itemization; feasibility: 12-week plan). |
| D-008 | **Committed scope = post-match coaching (LLM advice + encouragement + data-grounded team context).** Pre-match (live champion-select recommender, input after) and in-game itemization/encouragement are stretch, sequenced afterwards. Resolves OQ-17 in part and OQ-18. | 2026-10-13 | Owner's explicit reply to S-022; see S-023. |
| D-009 | **In-game encouragement added to the committed scope** (alongside post-match coaching + data-grounded team context + encouragement). Pre-match champion-select recommender and in-game itemization remain stretch. Introduces Riot third-party-approval lead time and Live Client API dependency as critical-path items. | 2026-10-13 | Owner instruction; design constraints and risks in S-024. |
| D-010 | **Consent-based gameplay keyframe capture + computer-vision (VLM) layer is COMMITTED scope** (owner, 2026-10-22: "the vision layer is a commitment"). PROPOSED design (not built, nothing tested): rules choose the moments and the closed-vocabulary questions, a local VLM answers about captured frames, the rules reason over the answers, the LLM phrases, the grounding gate also checks visual claims. Opens: VLM accuracy on LoL frames (untested; measure against the Match-V5 timeline where it overlaps), frame/timeline time alignment, hardware load while playing, privacy/ethics (names/chat on screen, consent, local-only storage), Riot registration/policy for screen-analysis tools (unchecked), study scope/timeline impact. | 2026-10-22 | Owner instruction; see S-037. |
| D-011 | **Fine-tune the coach LLM by self-distillation** (stock Qwen3-8B writes reports from rule-built briefs, the gate keeps passing ones, LoRA trained on those). Supersedes S-035's "no tuning needed" in emphasis: accuracy is already 99.3% of numbers; the reason is first-try reliability (51/63) and speed. | 2026-10-20 | Owner: "could we do a fine tuned llm that is further trained through the 20k matches?"; chose self-distillation over a stronger teacher. Spec §5. |
| D-012 | **Per-patch rulebook**: baselines from our own matches each patch + reloaded item/champion data + hand-edited override file; champion/item buffs and nerfs tracked per patch (CommunityDragon diff, owner-confirmed labels). | 2026-10-20 | Owner: "Auto + small override"; "take into account as well champion buffs debuffs". Spec §3. |
| D-013 | **Rolling window**: ~5,000 matches per new patch, last 3 patches used together. | 2026-10-20 | Owner choice. Spec §3.5. |
| D-014 | **Lessons from higher ranks**: compare with winners vs losers of the same matchup from all rank groups above the player's. | 2026-10-20 | Owner: "learn from higher rank games… same match up in 2 diff ranks"; "all ranks above yours". Spec §3.4. |
| D-015 | **Champion picks**: 1 best pick for the role + 2 from the player's pool, post-match only. | 2026-10-20 | Owner: "3 picks 1 best pick and 2 from players pool". Spec §4. |
| D-016 | **Build order** rulebook → picks → fine-tuning; train **Qwen3-8B QLoRA on the owner's PC first**, then Qwen3-4B locally and Qwen3-8B on a free cloud GPU, all vs stock Qwen3-8B on the same 300-brief test. | 2026-10-20 | Owner: "Rules → picks → tune"; "try both but first try qwen 3 8b on my pc with lora or qlora". Spec §5. |
| D-018 | **Direction change (owner, 2026-11-07):** the VLM is no longer the main tool (D-010 and D-017 superseded in emphasis, not deleted). Main system: rules in code as the reasoning layer, a Qwen3-8B fine-tuned by self-distillation on both tasks (post-match report and fight note), a gate that checks facts and tone. Fight clips from the recorded games get an LLM note; an untuned VLM (chosen by measured score, not by benchmark claims) highlights last. Full S-040 rulebook scope kept, with a cut line. See the spec, N1–N10, and S-043. | 2026-11-07 | Owner, S-043. |
| D-019 | **Assistive fight notes (owner, 2026-11-09):** rules assist and do not force the model; richer fact sheet (levels, items, damage trades, kill sequence, flags), result-aware notes with a labelled "coach's read" and "check in the clip" questions; training notes written by Claude (about 200, owner reads about 20); same QLoRA recipe on Qwen3-4B; fight notes first, reports later, vision step last. Owner deferred the thesis disclosure question. Spec `docs/superpowers/specs/2026-11-09-assistive-fight-notes-design.md`; nothing built yet. | 2026-11-09 | Owner, S-043 (after stopping the spot check). |
| D-020 | **Verdict fight notes v4 (owner, 2026-11-12):** 400 Claude-written training notes; the coach's read is an opinion with a closed verdict (good fight / should have skipped / even trade / caught out of position / not your fight) checked against computed facts (pre-fight edge, death zone, far-away flag); summoner spells in the facts; health bars and poke only as check questions for the VLM step; far-away fights kept only when the lane opponent took part. Details and status in S-043 ("v3 result and v4 verdict notes") and `NEXT_STEPS_V4_NOTES.md`. | 2026-11-12 | Owner, S-043, after judging the v3 blind sheet. |
| D-021 | **In-game encouragement is OUT OF SCOPE** (owner, 2026-11-16: "the ingame encouragement is now out of scope"). Supersedes the in-game part of D-009; the committed scope is post-match only again (D-008): the report coach with data-grounded team context and encouragement, plus the fight notes with clips (D-018 to D-020; the vision step stays last and optional). Removes the Live Client Data API dependency and Riot's third-party approval for a client-reading tool from the critical path. The Overleaf draft (S-030) already follows D-008 on this point. | 2026-11-16 | Owner, S-044. |
| D-017 | **Vision-layer proof design** (`EXECUTION_VLM_PLAN.md` Part 1, decisions V1–V6): measured against truth (timeline + owner's blind labels, about 20 fights, precision/recall with 95% ranges and dumb baselines); Qwen3-VL-8B + Gemma 4 E4B local, Gemini as hosted ceiling, identical name-blurred frames; 4–5 owner games on 16.21; report page with inline clips (coach view + proof view); approach B (HUD/minimap image code + VLM judgement, scored separately); replays downloaded by the player, no LCU. Pass bar set after a pilot game, committed before the main set; each claim type is switched on in the coach only if it passes. | 2026-10-24 | Owner, S-042: "Measured vs truth"; "local + hosted ceiling … do not build anything yet"; "4–5 recent games"; "report page + video"; "B: code + VLM"; "we could have the player download the replay"; "keep fights where no one died out of scope". |
| D-006 | **Proposal docx revised to match D-005** (player-experience-first gap framing; [R07] Rijnders et al. added by name as reference [21]; O2 flags [R37]/[R33] as unread priority candidates). | 2026-10-03 | Owner instruction, 2026-10-03: "read both of those papers then lets start on the proposal docx and working on the overleaf template as well." See S-015. |

**Open questions (owner input needed)**
- **OQ-1** *(partially resolved S-012)* Supervisors named — **Amal Abdelkarim, Youmna** (per owner's Overleaf title page, via a separate session, `V-SEC` — not yet independently confirmed in this file's own sessions). Still open: GIU thesis calendar/deadlines, required structure/template, supervisors' full titles/roles.
- **OQ-2** Solo or team? (Riot key sharing requires a portal group [S02].)
- **OQ-3** Scope A/B/C (D-001).
- **OQ-4** Do you have a Riot account + Developer Portal login? Which platform is your own account on?
- **OQ-5** Compute available (GPU/cloud budget)?
- **OQ-6** User-study recruitment: how will LoL players be reached; in-person or remote?
- **OQ-7** GIU ethics/IRB process and lead time.
- **OQ-9** Fill the yellow placeholders in the proposal: supervisor, term, whether the project really is 12 weeks, ethics-approval process and lead time.
- **OQ-10** Owner confirms LLM choice (local model after hardware check; hosted model — Claude Sonnet 5 was suggested) and cost cap. **S-035 update:** hardware checked (RTX 3070 8 GB / 16 GB RAM); free options researched in `research/llm_selection_2026-10-16.md`. PROPOSED: develop and evaluate on a local model (first candidates Gemma 4 E4B, Qwen3-8B, Granite 4.2 8B), hosted free models (Gemma 4 31B on OpenRouter, Gemini 2.5 Flash-Lite) only as a quality ceiling; **no fine-tuning unless the tuning-necessity test fails**. Owner still decides. **S-040 update: owner chose fine-tuning by self-distillation (D-011) for reliability/speed; Qwen3-8B stays the base model; tuned variants (8B local, 4B local, 8B cloud) are compared with stock 8B (D-016).**
- **OQ-8** Which platform routing value do we sample? (Placeholder A-02: `euw1`, because [R01] used EUW; the official table has no MENA platform [S03].)
- **OQ-11** *(CLOSED, D-004)* League (Riot API, data-grounded) vs. Brawlhalla (computer-vision/screen-capture-based coach). Decided: League, final as of S-014.
- **OQ-12** (new, S-008) Brawlhalla's actual Terms of Service position on reverse-engineering replay files or extracting Training-mode frame data — moot now that D-004 is final; kept for the record.
- **OQ-13** Is the dodge/skillshot-trainer live-coaching tool (§16) an *additional* deliverable or should it *replace* part of the post-game scope? Owner to decide before it's added to the proposal.
- **OQ-14** Owner's remaining "many others" Google Scholar finds (§19) — which additional papers, beyond [R33], did the owner find? Still wanted, not blocking.
- **OQ-17** (S-022) Under D-007, which of the 3 match-phase components are *committed* and which *stretch*, given the 12-week plan, Riot approval lead time, and that [R37] already covers in-game itemization? Also: is the pre-match component a live champion-select reader (LCU, approval-gated) or a manual-input tool?
- **OQ-18** *(RESOLVED S-023, D-008)* "Bad team" comments → data-grounded team context.
- **OQ-20** (S-028) **Which player-experience instruments and which primary outcome for O5?** Proposed in §28.4: keep IMI + CORGIS + SUS (comparable with [R03]) and add exactly one of BANGS / PXI(miniPXI) / GEQ; choose one pre-registered primary measure (enjoyment is only a hypothesis — [R03] found no enjoyment change). Owner decision needed after the Law et al. 2018 GEQ paper and the PXI/miniPXI papers are read (§28.5).
- **OQ-21** *(RESOLVED S-031 by event order: D-009 is current; Overleaf draft needs updating — owner OK pending)* **D-008 or D-009?** The Overleaf draft assumes post-match only is committed (D-008); the other session's D-009 adds in-game encouragement. Owner to say which is current, then the draft's Intro §1.4 and Methodology §3.1 are adjusted. Also: the draft is now in Overleaf (S-030) following D-008 and would be edited there if D-009 stands.
- **OQ-22** *(RESOLVED S-043 by D-018, middle direction: the rules find, the LLM judges and explains, the gate checks facts and tone; "LLM applies the rulebook itself" rejected for now)* (S-037; added to this list in S-041) **Rules as code or rules in the prompt?** Current system: code applies the rules, the LLM only phrases (verifiable). Alternative: the LLM reads a rulebook and applies it itself (more flexible, harder to verify; [R117] untuned LLMs break simple rules). The rules-only vs rules+LLM-ordering vs LLM-reasoning comparison on the same 200 matches has not been run.
- **OQ-24** *(RESOLVED S-043, owner 2026-11-07: relabel them as context; done in commit `5420882`, `demo/fightrules.py`: both are now kind `ctx`, shown as neutral facts; 15 fight-rule tests)* (S-043) **What to do with the fight rules `outnumbered` and `unspent`?** In the 2,000-match check they move against their label "possible factor against your side" (outnumbered cause: the player's side won 63.0% vs 58.2% when not fired; unspent cause: 65.7% vs 59.3%; `research/fight_rule_validity_2026-11-07.md`). `outnumbered` is partly mechanical (measured at the first kill), `unspent` is not. Not investigated why. Options: keep as they are, relabel as context, or drop. Decide before the briefs are frozen (Plan 4). Owner decides.
- **OQ-25** *(RESOLVED S-043, owner 2026-11-07: keep both as lesson measures)* (S-043, Plan 2) **Should `gold10` and `deaths10` stay lesson measures?** In 200 brief-set players they were 88 of the 181 lessons shown (`gold10` 59, `deaths10` 29). Gold and deaths at minute 10 are largely early-game outcomes rather than choices, so "winners above your rank had more gold at minute 10" says little the player can act on; the owner chose to keep them anyway. Revisit if the owner's spot check of the notes or the user study shows these lessons are not useful.
- **OQ-23** *(RESOLVED S-043 by D-018: fine-tuning kept, with a keep-or-drop rule committed before the run; the tuned model is kept only if it beats stock on first-attempt pass and numbers verified)* (S-041) **Is fine-tuning (D-011) still wanted?** D-011 was decided on 2026-10-20 from the 63-match partial run (first-try gate pass 51/63). The later 200-match run on the PC, with Option C rules and three gate fixes, gave first-try 182/200 (91.0%) and 197/200 (98.5%) after retries (S-036), and `DEFENCE_PRESENTATION_BRIEF.md` (§7.2, slide 13) presents "no fine-tuning needed". The thesis cannot say both. Options: keep D-011 as a planned comparison (spec §5 already has a few-shot-prompt baseline and a keep-the-tuned-model rule), drop it, or defer it until after the user study. Owner decides.
- **OQ-15** (S-013) Should the thesis's future-work/limitations section discuss generalizability of the coaching architecture to other (fighting) games, citing [R55]–[R58] and [S33]/TheMAGI? Does not reopen D-004. Not yet answered.
- **OQ-16** *(RESOLVED S-027, 2026-10-13 — access obtained via Claude-in-Chrome on the owner's signed-in Chrome; the whole template is scanned and documented in §27. The text below is the earlier history, kept per rule 1. Still true: a session with no browser tools cannot edit Overleaf.)* (new, S-015; status update S-016) **Overleaf access.** Owner asked to "work on the Overleaf template as well," but this session still has no access to the owner's Overleaf project — no link has been shared, and no export (zip of `.tex` source, or a PDF) has been uploaded. **S-016: confirmed, by direct comparison, that the Overleaf content the owner pasted has drifted from the proposal docx** (old 16-week timeline, old G3/G4 wording, only 10 of its references visibly printed) — this is no longer just a hypothetical access gap, there is now a known, specific sync problem to fix once access exists. Needed before any Overleaf work can start: either (a) the Overleaf project share link with edit access, (b) a "Download → Source" zip export uploaded here, or (c) the owner pastes `Overleaf_Update_Package.txt` (produced S-016) over the stale sections themselves. See S-015, S-016.

**Risk & assumption register**

| ID | Item | Mitigation |
|---|---|---|
| R-01 | Riot API/policy changes fast (SummonerIDs removed Jul 2025; policy tightened Aug 2025; Spectator-V5 Oct 2025; game-specific policy page updated 21 Aug 2026) | Re-check portal weekly; log dates; PUUID-only design |
| R-02 | Personal-key approval delay (weekly review, up to 3 wks, official FAQ [S17]) | Use 24 h development key meanwhile; apply W1 |
| R-03 | Personal key forbids public use incl. open alpha/beta [S01]; user study might be judged "public" | Server-side calls with our key only; closed cohort; DevRel confirmation (O0) |
| R-04 | Leakage / inflated accuracy in literature (97 % figures: [R01] retrospective; [R15] unverified) | Minute-*t*-only features; time-based splits; report calibration |
| R-05 | Concept drift across patches (≈ every 2 weeks per [R01]) | Store patch; test on later patches |
| R-06 | LLM hallucination (reported in [R03]) | Data-grounded prompts, grounding checker, human audit — QA only, not the research contribution (D-005) |
| R-07 | Recruitment / ethics lead time | Start ethics prep W16 or earlier |
| R-08 | Skill-rating features could resemble MMR/ELO alternatives (prohibited [S03]) | Present behaviours/metrics, never a rating; checklist item |
| R-09 | Data retention limits (community: timelines ~1 y) | Collect early; verify with probe |
| R-10 | Several sources verified only at abstract/snippet level | Upgrade to `V-FULL` before using numbers; owner to open X posts manually |
| A-01 | Timeline length is a placeholder: 30 weeks in §10, **12 weeks in the proposal (copied from the example's format)** | Replace both with the real calendar (OQ-1, OQ-9) |
| A-02 | Sampling platform `euw1` is a placeholder | Decide OQ-8 |
| A-03 | Documented rate limits equal what our key gets | Verify from response headers (probe) |

---

## 12. What we still need to run / verify (next actions)

**Immediate (owner):**
0. *(only if live coaching stays on the table)* During a **Practice Tool / bot game** on your PC run `python live_client_probe.py --duration 180 --interval 1.0` and paste `live_probe_output/live_probe_report.md` → tells us what the local API really exposes, its latency and update rate.
1. **Log in at developer.riotgames.com, copy the development key, then run (single highest-priority outstanding action, flagged again S-017):**
   `export RIOT_API_KEY=… && python riot_api_probe.py --riot-id "Name#TAG" --platform <yours> --count 5 --probe-league --try-replays`
   and paste `probe_output/probe_report.md` into the chat → we log real results as `V-OBS` here. *(Script tested on mocks only. This is the only thing that turns §6.2/§6.3's "second-hand" field lists into our own verified data, and the only path to O2/"Dataset v1" existing at all — see §6.7.)*
2. Register the product (O0) and apply for a personal key; send **one** consolidated question to support-developer.riotgames.com (user study scope + live feature, if wanted).
3. Answer OQ-1 … OQ-8.
4. Manually open the two DevRel X posts (Aug 30 2025 policy; Oct 17 2025 Spectator-V5) and confirm wording, or find the same text on the DevRel blog.
5. **(S-014, top priority — attempted S-015, still unresolved)** Get [R37] Koliçi (2026, MSc thesis, Utrecht University) and [R33] Kim et al. (2021, *Multimedia Tools and Applications* 80(26–27):34189–34201, doi:10.1007/s11042-020-09413-4) read in full — upload PDFs here, or confirm if a browser/Scholar-connected session can fetch them. **[R37] in particular could not be independently located at all in S-015 (zero search hits across eight queries) — worth double-checking the title/author spelling against whatever surfaced it originally**, since this file cannot currently verify it exists beyond one other session's report. These remain what stands between "gap claim stands" and "gap claim settled" (§24.4).
6. **(S-015; RESOLVED S-027 — see §27; remaining owner input is OQ-19)** Share Overleaf access — project link (edit permission) or a Source-export zip upload — so the Overleaf template work the owner asked for (OQ-16) can start.

**Next research pass (Claude):**
- **Source the primary references for the instruments the proposal names but does not cite directly:** IMI (interest/enjoyment, pressure/tension) and SUS — currently cited only as "used in [R03]". Then GEQ/PENS if wanted.
- Upgrade the ten S-003 references still at `V-ABS` to `V-FULL` before any number from them is quoted in the thesis body (proposal quotes only abstract-level numbers).
- Systematic review (O2): **S-006 (2026-09-27) did a search-engine-level go/no-go pass covering both papers and commercial products (see §5.2, §5.3-S006) — this is not yet the formal, database-driven protocol (ACM DL/IEEE Xplore/Scopus, documented inclusion/exclusion criteria) that O2 and the proposal's "no novelty claim until then" promise require.** That formal pass is still owed before submission.
- Proposal gap statement (G1–G5) — **done, S-015**: revised to lead with player-experience framing per §24, [R07] added by name. Still pending: once [R37]/[R33] are read, a further revision pass may be needed depending on what they show.
- Read at `V-FULL`: [R37] (top priority, S-014, attempted and failed S-015), [R33] (top priority, S-014, attempted and failed S-015 — author list upgraded to `V-SEC` via secondary citation only), [R04] (via author copy/arXiv if available), [R05], [R07] (done, S-011), [R06], [R08], [R09], [R14], [R15].
- Systematic search log (databases, strings, dates, hit counts) for defending novelty.
- Source and verify measurement instruments beyond IMI/CORGIS/SUS (e.g. GEQ, PENS) before proposing them. **(S-028: first pass done — see §28; still to read: [R59] Law 2018, [R61] Johnson 2018, [R65]/[R66] miniPXI & PXI independent validation, [R70] GameFlow.)**
- Explainability / counterfactual-advice literature; skill-learning literature in MOBAs (e.g. Aung et al. 2018, "Predicting skill learning outcomes in a large, longitudinal MOBA dataset", seen only in another paper's reference list, not yet read).
- Check Riot DevRel blog (riotgames.com/en/DevRel) for official versions of the policy/API announcements.

---

## 13. Session protocol (how Claude updates this file)

At the end of each session append to §4 (Session log): date, tasks, actions, results, failures. Add new sources to §14 with a verification level; move facts from `V-ABS/V-SNIP/V-COM` to `V-FULL/V-OFF/V-OBS` when verified. Record decisions in §11. Never delete failed attempts — mark them. Never write a number without its source ID.

---

## 14. Reference registry

### Official Riot / web sources (accessed 2026-09-19 unless noted)
- **[S01]** Riot Developer Portal — Developer Portal docs (API keys, rate limiting, product registration). https://developer.riotgames.com/docs/portal — `V-OFF`
- **[S02]** Riot Developer Portal — General Policies (last updated May 29, 2025). https://developer.riotgames.com/policies/general — `V-OFF`
- **[S03]** Riot Developer Portal — League of Legends docs (developer API policy, game policy, routing, Data Dragon, Live Client Data API, LCU, Replay API). https://developer.riotgames.com/docs/lol — `V-OFF`
- **[S04]** Riot Developer Portal — Game Specific policies (last updated Aug 21, 2026; links to [S03]). https://developer.riotgames.com/policies/game-specific — `V-OFF`
- **[S05]** Riot Developer Portal — API index (match-v5, spectator-v5, league-v4, …). https://developer.riotgames.com/apis — `V-OFF` (re-fetched in full S-017, confirmed unchanged list, no chat/communication endpoint — §6.6)
- **[S06]** Riot Games DevRel on X, 30 Aug 2025 (policy adjustments alongside patch 25.17). https://x.com/RiotGamesDevRel/status/1961628936665964578 — `V-SNIP` (fetch blocked)
- **[S06b]** Riot Games DevRel on X (removal of SummonerIDs/AccountIDs from payloads on 7 Jul 2025), seen in a profile-page snippet. https://x.com/RiotGamesDevRel — `V-SNIP`
- **[S07]** Riot Games DevRel on X, 17 Oct 2025 (Spectator-V5 deactivation; post-match APIs unaffected). https://x.com/RiotGamesDevRel/status/1979263978787246391 — `V-SNIP` (fetch blocked)
- **[S08]** GitHub gist "match-v5 changelog" by user *RiotTuxedo* (name matches the sample account in Riot's own docs; **authorship not verified**), last active Feb 9 2022. https://gist.github.com/RiotTuxedo/758ee4d88693b768a880ece93cd78663 — `V-COM` (read in full)
- **[S09]** Riot API Libraries Documentation (community, WxWatch), Sept 25 2023 PDF: https://app.readthedocs.org/projects/riot-api-libraries/downloads/pdf/latest/ — `V-COM`, may be outdated
- **[S10]** RiotWatcher docs, MatchApiV5 (third-party wrapper): https://riot-watcher.readthedocs.io/en/latest/riotwatcher/LeagueOfLegends/MatchApiV5.html — `V-COM`
- **[S11]** Apify "Teamfight Tactics MCP Server" page (key-type summary): https://apify.com/mrbridge/teamfight-tactics-mcp-server---ai-game-analysis — `V-COM`
- **[S12]** PyPI `new-destiny` 0.1.8 (rate-limit description): https://pypi.org/project/new-destiny/0.1.8/ — `V-COM`
- **[S13]** `riven` crate endpoint metadata (lists match-v5 `replays`): https://docs.rs/crate/riven/latest/source/src/meta.rs — `V-COM`
- **[S14]** Timeline example/event list (third-party): https://www.mintlify.com/mangeloni30/agent-lol/api/timeline — `V-COM`
- **[S15]** Go/Rust client struct definitions for `ParticipantFrame` (third-party): https://pkg.go.dev/github.com/Gustavo-Feijo/leago/api/lol/match ; https://docs.rs/crate/riot-api/latest/source/src/models/league/lol_match/timeline_participant.rs — `V-COM`
- **[S16]** RiftCoach: https://www.riftcoach.com/ ; STATUP.GG: https://statupgg.itch.io/statupgg — marketing pages only
- **[S17]** Riot Developer Portal — FAQs (review times, personal vs production keys, app-messaging deprecation, Vanguard). https://developer.riotgames.com/docs/faqs — `V-OFF` (fetched 2026-09-19; Vanguard section written for the April 2024 rollout, so it may be outdated)
- **[S18]** AICoach.GG. https://www.aicoach.gg/ — `V-SNIP` (page is JS-rendered; only meta-description retrieved, fetched 2026-09-27)
- **[S19]** HakkoAI blog, "Your League of Legends AI Coach". https://www.hakko.ai/blog/article/lol-ai-coach/ — `V-OFF` (fetched 2026-09-27)
- **[S20]** iTero.gg. https://www.itero.gg/ — `V-OFF` (fetched 2026-09-27; supersedes the S-003 mention at V-SNIP)
- **[S21]** Baron Buff — About. https://baronbuff.com/about/ — `V-OFF` (fetched 2026-09-27)
- **[S22]** Questie AI — League of Legends. https://www.questie.ai/gaming-ai/league-of-legends — `V-OFF` (fetched 2026-09-27)
- **[S23]** LoL Sensei. https://www.lolsensei.com/en/ — `V-OFF` (fetched 2026-09-27)
- **[S24]** buildzcrank.com, "Mobalytics vs Blitz vs Porofessor: Best LoL App 2026". https://buildzcrank.com/en/blog/mobalytics-vs-blitz-vs-porofessor/ — `V-OFF` (third-party comparison, fetched 2026-09-27)
- **[S25]** dev.to (kazuya_dev), "AWS re:Invent 2025 GenAI Game Coach: Real-Time Gameplay Feedback (DEV201)". https://dev.to/kazuya_dev/aws-reinvent-2025-genai-game-coach-real-time-gameplay-feedback-dev201-4bmk — `V-OFF` (fetched 2026-09-27; Destiny 2 reference architecture, not a LoL product, screened out)
- **[S26]** Scoutr.gg. https://scoutr.gg/ — `V-OFF` (fetched 2026-09-27)
- **[S27]** TechCrunch, "SenpAI.GG wants to be your AI-powered video game coach" (2021). https://techcrunch.com/2021/08/06/senpai-gg-wants-to-be-your-ai-powered-video-game-coach — `V-OFF` (fetched 2026-09-27; historical/pre-LLM-era product)
- **[S37]** Riot Developer Portal — League of Legends docs, re-fetched specifically to check for chat/ping fields. https://developer.riotgames.com/docs/lol — `V-OFF` (fetched 2026-10-07, S-017). Confirms no chat-message, voice-chat, or map-ping field or endpoint anywhere in the documented Live Client Data API sample responses or the full API index. See §6.6.

- **[S38]** OpenRouter public models API. https://openrouter.ai/api/v1/models — `V-WEB` (queried live 2026-10-16: 467 models, 19 free). OpenRouter limits page https://openrouter.ai/docs/api/reference/limits — `V-WEB` (table values blank in our fetch; numeric caps from third-party articles, `V-COM`).
- **[S39]** Hugging Face model API and cards (sizes, licenses, GGUF file sizes) for Gemma 4, Qwen3/3.5/3.6/3.8, gpt-oss, Granite 4.2, DeepSeek V4.1, Phi-4. https://huggingface.co/api/models — `V-WEB` (2026-10-16).
- **[S40]** Vectara hallucination leaderboard (HHEM; 108 models; "Last updated on September 22, 2026"). https://github.com/vectara/hallucination-leaderboard — `V-WEB`. Measures hallucination when summarising documents: a **proxy** for our task, not the task.
- **[S41]** Groq rate limits. https://console.groq.com/docs/rate-limits — `V-WEB` (gpt-oss row read from the table cells: 30 RPM / 1K RPD / 8K TPM / 200K TPD).
- **[S42]** Google Gemini API rate limits. https://ai.google.dev/gemini-api/docs/rate-limits — `V-WEB` for the model list; **free-tier numbers not on the page we could read (AI Studio only)**.
- **[S43]** Third-party "best open-weight LLM 2026" rankings and free-tier blog posts (Hugging Face community blog, benchlm, costbench, etc.) — `V-COM`/`V-SNIP`; they disagree with each other, used for orientation only.
- **[S45]** Unsloth docs (fetched 2026-10-20): requirements (QLoRA minimum "8B 6 GB"), benchmarks (Llama 3.1 8B 4-bit QLoRA, rank 32, batch 1: max context 2,972 tokens on 8 GB), Qwen3 how-to, saving to GGUF/Ollama, datasets guide (≥ 100 rows, > 1,000 preferable), LoRA hyperparameters (1–3 epochs, lr 2e-4, rank 16/32, loss < 0.2 = likely overfitting), Windows install (native). https://unsloth.ai/docs — `V-WEB`.
- **[S46]** Ollama import docs https://docs.ollama.com/import (GGUF via `FROM`; no quantisation on import) and v0.9.0 `docs/import.md` (ADAPTER supports Llama ≤ 3.2, Mistral/Mixtral, Gemma 1/2; Qwen not listed) — `V-WEB`.
- **[S47]** Qwen3-8B / Qwen3-4B model cards and LICENSE (Apache 2.0) on Hugging Face — `V-WEB`.
- **[S48]** Google Colab FAQ (free sessions "at most 12 hours"; limits unpublished) https://research.google.com/colaboratory/faq.html — `V-WEB`.
- **[S49]** Kaggle GPU quota (~30 h/week, 12 h sessions) per gpuperhour.com (2026-09-21) — `V-COM`; Kaggle's own pages not readable by the fetch tool.
- **[S50]** Riot API — champion-mastery-v4. https://developer.riotgames.com/api-details/champion-mastery-v4 — `V-OFF` (2026-10-20). Endpoints by-puuid, by-champion, top, scores; no role/queue/win fields.
- **[S51]** CommunityDragon raw game data, `https://raw.communitydragon.org/<version>/game/data/characters/<name>/<name>.bin.json` and `game/items.cdtb.bin.json` — `V-COM` (community-run; 16.19→16.20 diff tested S-040).
- **[S52]** Official patch notes 26.20 (published 2026-10-06). https://www.leagueoflegends.com/en-us/news/game-updates/league-of-legends-patch-26-20-notes/ — `V-OFF`. Notes "26.20" = data "16.20"; no buff/nerf labels; no official feed found.
- **[S53]** Riot Games Terms of Service (Last Modified Dec 1, 2024). https://www.riotgames.com/en/terms-of-service — `V-OFF`. Item 11 automation clause; coverage of fetching news pages not verified.
- **[S54]** Lolalytics counter pages ("minimum of 100 games") — `V-COM`.
- **[S55]** Data Dragon versions list https://ddragon.leagueoflegends.com/api/versions.json (2026-10-20 starts "16.20.1", "16.19.1") — `V-OFF`.
- **[S56]** League of Legends Wiki, patch V26.20 https://wiki.leagueoflegends.com/en-us/V26.20 — `V-COM`.
- **[S57]** Gemini video input frame rate: Google AI developer forum threads (https://discuss.ai.google.dev/t/set-custom-fps-not-working/85877, https://discuss.ai.google.dev/t/optimal-video-pre-processing-parameters-fps-resolution-for-file-api/87440) and a third-party tutorial (towardsai.net, MMA captioning) — `V-COM` (S-042): default 1 frame/s, custom fps via video metadata, about 258 tokens per frame. Official docs not read.
- **[S59]** VideoGameBench / "VGBench" (Zhang, Griffiths, Narasimhan & Press, arXiv:2505.18134; https://github.com/alexzhang13/VideoGameBench, MIT; site vgbench.com) — a benchmark and a ReAct game-playing agent scaffold (VG-Agent, scratchpad memory + recent frames), **not a model** — `V-WEB` (README and search summaries, 2026-11-07; `vgagent.py` could not be fetched and was not read).
- **[S60]** Overleaf docs, Git integration. https://docs.overleaf.com/integrations-and-add-ons/git-integration-and-github-synchronization/git-integration — `V-WEB` (2026-11-16, S-044): "Git integration is a premium feature"; clone URL `https://git.overleaf.com/<project id>`; tokens on a separate page (not read).
- **[S58]** Ollama blog "Qwen3-VL" (https://registry.ollama.ai/blog/qwen3-vl) and Qwen3-VL cookbook pages — `V-COM` (S-042): several images per prompt; native video through Ollama not confirmed.

### Research papers
- **[R112]** Osuji, Timoney, Castro Ferreira & Davis (2024). Pipeline Neural Data-to-text with Large Language Models. INLG 2024, 320–329. doi:10.18653/v1/2024.inlg-main.27 — `V-FULL*` (S-040; * = full text extracted, method/results read, not every page). Fine-tuned Flan-T5/BART/GPT-2 beat prompted GPT-3.5/GPT-4 Turbo/Mistral-7B on automatic metrics but lag in human evaluation (2 authors, 100 samples, 1–7 scale); prompted models "exhibited fewer errors in numbers and entities". Not self-distillation: weak caution only.
- **[R113]** Duong et al. (2025). SCOPE: A Self-supervised Framework for Improving Faithfulness in Conditional Text Generation. ICLR 2025, arXiv:2502.13674 — `V-ABS` (S-040). SFT then preference training on self-generated unfaithful samples; needs gold reference texts as positives (we have none).
- **[R114]** Wang, Z., & Yoshinaga, N. (2025). Commentary Generation from Multimodal Game Data for Esports Moments in Multiplayer Strategy Games. *Findings of IJCNLP-AACL 2025*, 1795–1807. https://aclanthology.org/2025.findings-ijcnlp.112/ — `V-ABS` (LoL tri-modal dataset: screenshot + JSON + commentary; VLMs evaluated; details not read).
- **[R115]** Wang, Y., et al. (2026). GameplayQA. arXiv:2603.24329 — `V-ABS`. **[R116]** Baghel & Chopra (2026). See, Symbolize, Act. arXiv:2603.11601 — `V-ABS`. **[R117]** Mu, N., et al. (2023/24). Can LLMs Follow Simple Rules? arXiv:2311.04235 — `V-ABS`. **[R118]** Chen, W., Vergari, A., & Zhao, H. (2026). Can VLMs Reason Robustly? A Neuro-Symbolic Investigation. arXiv:2603.23867 — `V-ABS`. **[R119]** Varghese, M. (2026). Content Based Video Narration of Gameplay with VLMs. arXiv:2608.14016 — `V-ABS`. **[R120]** Zhang, K., et al. (2026). GameVerse. arXiv:2603.06656 — `V-ABS` (HF page). **[R121]** PandaScore (2018). LoL champion coordinates from the minimap (blog) — `V-COM`. **[S44]** GamerXSociety/Google Cloud community post on a Gemini screen-watching coach (2026-05-20) — `V-COM` (marketing, no accuracy data).
- **[R122]** Lin, Y., & Ganesh, R. (n.d., Stanford CS 224V course final paper). Developing a Multimodal LLM-Based Game Tutor for Hades — `V-FULL` (owner-supplied PDF, S-038). **[R123]** Lu, W., He, J., Zhang, Z., Guo, Y., & Zang, T. (2025). Cultivating Game Sense for Yourself: Making VLMs Gaming Experts. *ACL 2025 (Long)*, 13132–13152 — `V-FULL` (owner-supplied PDF). **[R124]** Cambrin, D. R., et al. (2024). Level up your tutorials: VLMs for game tutorials quality assessment. arXiv:2408.08396 — `V-SEC` (via [R122]). **[R125]** do Nascimento Silva, V., & Chaimowicz, L. (2017). A tutor agent for MOBA games. arXiv:1706.02832 — `V-SEC` (via [R122]; LoL tutor agent, not verified at source).
- `V-SNIP` leads from S-038 (not read): VideoGameQA-Bench arXiv:2505.15952; VideoGameBench arXiv:2505.18134; Game-MUG arXiv:2404.19175; Dota 2 minimap visibility arXiv:2606.26970; RNR arXiv:2409.13733; Meta-RFFT; ChatPPG; CoachMe; TacticalGPT; Vision Language Programs (CVPR 2026); Falcon-UI arXiv:2412.09362.
- **[R126]** Lee, Hwang, Kim, Lee & Choo (2022). DraftRec: personalized draft recommendation for winning in MOBA games. WWW '22. doi:10.1145/3485447.3512278, arXiv:2204.12750 — `V-FULL` (S-040). LoL 279,893 top-0.1% matches; pick HR@1 0.5042; outcome accuracy 0.5535 at draft vs majority 0.5040 and 0.5284 without player history; "54.12%" win estimate is model-predicted; survey N = 84.
- **[R127]** Hanke & Chaimowicz (2017). AIIDE-17. doi:10.1609/aiide.v13i1.12938 — `V-FULL` (S-040). Dota 2 association-rule hero recommender; "success rate" up to 76.4% judged by their own predictor, not real games.
- **[R128]** Chen et al. (2018). The Art of Drafting. arXiv:1806.10130 — `V-FULL` (S-040; RecSys '18 venue not verified). MCTS drafting on 3,056,596 Dota 2 matches; predictor accuracy 0.65345; no player experience (stated limitation).
- **[R129]** Do et al. (2020). Champion recommendation by collaborative filtering (SVD). IEEE CoG 2020 (doi:10.1109/CoG47356.2020.9231735, `V-SEC`) — `V-ABS`. Players "significantly preferred" it to random picks; no numbers obtained.
- **[R130]** Heo, Kadiyam & Panthi (2026). arXiv:2605.18338 — `V-ABS`. Per-player champion ranking from mastery priors + style similarity; single-player case study, no quantitative evaluation. Closest design to D-015.
- **[R131]** Chen, Sun, Seif El-Nasr & Nguyen (2017). arXiv:1702.06253 — `V-ABS`. Champion-specific skill is a prominent outcome factor (60.24% LR accuracy per [R05], `V-SEC`).
- **[R132]** Semenov et al. (2017). CCIS 661:26–37. doi:10.1007/978-3-319-52920-2_3 — `V-SNIP`.
- **[R133]** Efron, B. & Morris, C. (1975). Data analysis using Stein's estimator and its generalizations. *JASA* 70(350):311–319. doi:10.1080/01621459.1975.10479864 — `V-FULL` (S-040). 18 batters: squared error 17.56 raw vs 5.01 Stein. Practical beta-binomial recipe: Robinson (2015/2017) *Introduction to Empirical Bayes* — `V-COM`.
- **[R134]** Zelikman, Wu, Mu & Goodman (2022). STaR. NeurIPS 2022, arXiv:2203.14465 — `V-FULL*`. CommonsenseQA GPT-J 72.5% vs 60.0% direct fine-tuning; restarts from the base model each round.
- **[R135]** Gulcehre et al. (2023). ReST. arXiv:2308.08998 — `V-FULL*`. Grow/Improve with reward filtering; "one Grow step is the best option when considering human evaluation scores"; reward-model and human rankings "do not match".
- **[R136]** Singh et al. (2024). ReST-EM. TMLR, arXiv:2312.06585 — `V-ABS`. Binary-feedback filtering; MATH +5.94%/+6.34%; beyond a couple of iterations gains fade.
- **[R137]** Dong et al. RAFT. TMLR, arXiv:2304.06767 — `V-ABS`.
- **[R138]** Yuan et al. (2023). Rejection sampling fine-tuning (RFT). arXiv:2308.01825 — `V-FULL*`. GSM8K LLaMA-7B 35.9 → 41.7; no gain at 33B (54.6 vs 54.5); gains track distinct reasoning paths.
- **[R139]** Kedzie & McKeown (2019). INLG 2019. doi:10.18653/v1/W19-8672 — `V-FULL*`. Parser-filtered self-training for data-to-text: attribute errors 0.72% → 0.14%/0.20%; "improves the correctness of outputs by sacrificing some expressivity". Small encoder-decoder, not an LLM.
- **[R140]** Shumailov et al. (2024). AI models collapse when trained on recursively generated data. *Nature* 631:755–759. doi:10.1038/s41586-024-07566-y — `V-FULL*`.
- **[R141]** arXiv:2404.01413 (accumulating real and synthetic data bounds test error) — `V-ABS`.
- **[R142]** arXiv:2406.07515 (verifiers, even imperfect, help prevent collapse) — `V-ABS`.
- **[R143]** Rafailov et al. (2023). DPO. NeurIPS 2023, arXiv:2305.18290 — `V-ABS`.
- **[R144]** Pang et al. (2024). Iterative reasoning preference optimization. NeurIPS 2024, arXiv:2404.19733 — `V-ABS`. GSM8K Llama-2-70B-Chat 55.6% → 81.6%.
- **[R145]** Tian et al. (2023). Factuality fine-tuning with automatic preferences. arXiv:2311.08401 — `V-ABS`. 58% / 40% factual-error reduction vs Llama-2-chat 7B.
- **[R146]** Zhou et al. (2023). LIMA. arXiv:2305.11206 — `V-ABS`. 1,000 curated examples.
- **[R147]** arXiv:2310.06452 (RLHF reduces output diversity vs SFT) — `V-ABS`.
- **[R148]** EgoEsportsQA: An Egocentric Video Benchmark for Perception and Reasoning in Esports (2026), arXiv:2604.12320 — `V-WEB` (HTML read 2026-11-07, parts via search): FPS esports (CS2 and others), not a MOBA; best model GPT-5 74.36% perception / 67.98% reasoning, 71.58% overall; open-source models about 21 points below proprietary ones; small open models "hallucinate visual details" in a commentary test (12 s clips, GPT-4o as judge); Qwen3-VL-8B QLoRA (rank 128, 1,407 extra QA pairs) 56.37% → 58.68% on its CS2 subset. No League of Legends benchmark was found in one search.
- **[R149]** GameplayQA: decision-dense POV-synced multi-video understanding of 3D virtual agents (2026), arXiv:2603.24329 — `V-ABS` (abstract page read 2026-11-07): frontier MLLMs far below humans, common failures in temporal and cross-video grounding and attributing actions to the right agent.
- **[R01]** Hojaji, F., McIlroy, R.E., Dupuy, A., Pedroni, G., Toth, A.J., Campbell, M.J. (2025). Deep learning techniques for identifying KPIs in League of Legends: Win prediction, map navigation, and vision control. *Computers in Human Behavior Reports*, 19, 100718. doi:10.1016/j.chbr.2025.100718 — `V-FULL` (Results/Discussion/Conclusion re-read in full S-011 from owner-supplied PDF; additional detail in §20)
- **[R02]** Junior, J.B.S., Campelo, C.E.C. (2023). League of Legends: Real-Time Result Prediction. arXiv:2309.02449 (doi:10.21528/cbic2023-161). Dataset: doi:10.5281/zenodo.8303397 — `V-FULL`
- **[R03]** Lee, J., Cho, I., Yoo, Y. (2026). LeagueBot: A Voice LLM Companion of Cognitive and Emotional Support for Novice Players in Competitive Games. arXiv:2602.01213 — `V-FULL`
- **[R04]** Zhou, N., Doerner, M., Ryan, L., & Pierse, C. (2021) [authors/pages confirmed via Crossref in S-003]. AI Coach for Battle Royale Games. *CHI PLAY '21 Extended Abstracts*, 280–286. doi:10.1145/3450337.3483456 — `V-ABS`
- **[R05]** Do, T.D., Wang, S.I., Yu, D.S., McMillian, M.G., McMahan, R.P. (2021). Using Machine Learning to Predict Game Outcomes Based on Player-Champion Experience in League of Legends. *FDG '21*. doi:10.1145/3472538.3472579 — `V-FULL` (S-040, arXiv author version). 5,000 NA ranked matches (2020, Iron–Diamond), random 80/20 split; only mastery points and the player's 2020 champion win rate correlated with outcome; GB 75.4%, DNN 75.1% ± 1.2%. Each predicted match is the player's latest 2020 game and the season win rate is not stated to exclude it → leakage risk (our reading).
- **[R06]** Wallner, G., van Wijland, M., Bernhaupt, R., Kriglstein, S. (2021). What Players Want: Information Needs of Players on Post-Game Visualizations. *CHI '21*, Art. 330. doi:10.1145/3411764.3445174 — `V-ABS`
- **[R07]** Rijnders, F., Wallner, G., Bernhaupt, R. (2022). Live Feedback for Training Through Real-Time Data Visualizations: A Case Study with League of Legends. *PACM HCI* 6 (CHI PLAY), Art. 243. doi:10.1145/3549506 — `V-FULL` (upgraded S-011, full text read from owner-supplied PDF; full detail in §20). **Now cited by name in the proposal docx as reference [21] (S-015).**
- **[R08]** Lee, H., Kleinman, E., Kim, N., Park, S., Harteveld, C., Lee, B. (2025). Crafting Champions: An Observation Study of Esports Coaching Processes. *CHI '25*. doi:10.1145/3706598.3713141 — `V-ABS`
- **[R09]** Kleinman, E., Shergadwala, M.N., Seif El-Nasr, M. (2022). Kills, Deaths, and (Computational) Assists: Identifying Opportunities for Computational Support in Esport Learning. *CHI '22*. doi:10.1145/3491102.3517654 — `V-SEC`
- **[R10]** Wang, L., Dormann, C., Wallner, G. (2024). A Feature Comparison Study of Live Companion Tools for Esports Games. *FDG '24*. doi:10.1145/3649921.3650004 · (2025). Player Perception Matters: Insights into the Use of Esports Live Companion Tools. *FDG '25*. doi:10.1145/3723498.3723801 — `V-SEC`
- **[R11]** Kim, J., Lee, W., & Park, J. (2025). Structured summarization of League of Legends match data optimized for large language model input (LoL-MDC). *Applied Sciences*, 15(13), 7190. doi:10.3390/app15137190 — `V-FULL`
- **[R12]** Joshi, R., et al. (2019). A Team Based Player Versus Player Recommender Systems Framework For Player Improvement. *ACSW '19*. doi:10.1145/3290688.3290750 — `V-ABS`
- **[R13]** Applications of Linear and Ensemble-Based Machine Learning for Predicting Winning Teams in League of Legends. *Applied Sciences* 2025, 15(10), 5241. https://www.mdpi.com/2076-3417/15/10/5241 — `V-ABS`
- **[R14]** Bahrololloomi, F., Klonowski, F., Sauer, S., Horst, R., Dörner, R. (2023). E-sports player performance metrics for predicting the outcome of League of Legends matches considering player roles. *SN Computer Science* 4(3):238. doi:10.1007/s42979-022-01660-6 — `V-SEC`
- **[R15]** Predicting League of Legends Match Outcomes Through Machine Learning Models Using Past Match Player Performance. IEEE conference publication (2025). https://ieeexplore.ieee.org/iel8/10927738/10928172/10928259.pdf — `V-ABS`, flagged for leakage check
- **[R16]** Watson, M., Smith, D., Fenton, J., Pedraza-Ramirez, I., Laborde, S., & Cronin, C. (2025). Introducing esports coaching to sport coaching (not as sport coaching). *Sports Coaching Review*, 14(2), 263–282. doi:10.1080/21640629.2022.2123960 — `V-ABS`
- **[R17]** Kleinman, E., Habibi, R., Yao, Y., Gayle, C., & Seif El-Nasr, M. (2022). "A time and phase for everything": Towards a self-regulated learning perspective on computational support for esports. *PACM HCI* 6(CHI PLAY), 1–27. doi:10.1145/3549481 — `V-ABS`
- **[R18]** Kleinman, E., Gayle, C., & Seif El-Nasr, M. (2021). "Because I'm bad at the game!" A microanalytic study of self-regulated learning in League of Legends. *Frontiers in Psychology*, 12, 780234. doi:10.3389/fpsyg.2021.780234 — `V-ABS` (partial); not cited in proposal
- **[R19]** Hodge, V. J., Devlin, S. M., Sephton, N. J., Block, F. O., Cowling, P. I., & Drachen, A. (2021). Win prediction in multi-player esports: Live professional match prediction. *IEEE Trans. Games*, 13(4), 368–379. doi:10.1109/TG.2019.2948469 — `V-ABS`
- **[R20]** Pedrassoli Chitayat, A., Block, F., Walker, J., & Drachen, A. (2023). Beyond the meta: Leveraging game design parameters for patch-agnostic esport analytics. *AIIDE-23*, 116–125. doi:10.1609/aiide.v19i1.27507 — `V-ABS`
- **[R21]** Denisova, A., Cairns, P., Guckelsberger, C., & Zendle, D. (2020). Measuring perceived challenge in digital games: … (CORGIS). *Int. J. Hum.-Comput. Stud.*, 137, 102383. doi:10.1016/j.ijhcs.2019.102383 — `V-ABS`
- **[R22]** Ryan, R. M., Rigby, C. S., & Przybylski, A. (2006). The motivational pull of video games: A self-determination theory approach. *Motivation and Emotion*, 30(4), 344–360. doi:10.1007/s11031-006-9051-8 — `V-ABS`
- **[R23]** Hattie, J., & Timperley, H. (2007). The power of feedback. *Review of Educational Research*, 77(1), 81–112. doi:10.3102/003465430298487 — `V-ABS`
- **[R24]** Ji, Z., et al. (2023). Survey of hallucination in natural language generation. *ACM Computing Surveys*, 55(12), Art. 248. doi:10.1145/3571730 — `V-ABS`
- **[R25]** Sundararajan, B., Sripada, S., & Reiter, E. (2025). Input matters: Evaluating input structure's impact on LLM summaries of sports play-by-play. arXiv:2510.21034 (INLG 2025) — `V-ABS`
- **[R26]** Choong, L., Cmentowski, S., Kukshinov, E., Tu, J., & Nacke, L. E. (2025). Support autonomy: Exploring player perspectives on AI-supported onboarding in video games. *CHI '25*. doi:10.1145/3706598.3713576 — `V-ABS`
- **[R27]** Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. *NIPS 30*. arXiv:1705.07874 — `V-ABS`
- **[R28]** Ke, G., et al. (2017). LightGBM: A highly efficient gradient boosting decision tree. *NIPS 30*, 3146–3154 — `V-ABS`
- **[R29]** Guo, C., Pleiss, G., Sun, Y., & Weinberger, K. Q. (2017). On calibration of modern neural networks. *ICML*, PMLR 70:1321–1330 — `V-ABS`
- **[R30]** Zhang, A. X., & Naidu, P. (2024). The SIDO Performance Model for League of Legends. arXiv:2403.04873 — `V-ABS` (HTML full text was rate-limited/429 this session and not retried; abstract confirmed via the `/abs/` page and a separate search result showing the title/authors)
- **[R31]** Using Generative AI to Uncover What Drives Player Enjoyment in PC and VR Games. arXiv:2508.16596 / *Multimedia Tools and Applications* doi:10.1007/s11042-026-21207-8 — `V-ABS`; screened out, not coaching-related (see S-006)
- **[R32]** Enhancing Player Enjoyment with a Two-Tier DRL and LLM-Based Agent System for Fighting Games. arXiv:2504.07425 — `V-ABS`. Street Fighter II; LLM selects/adapts NPC opponent difficulty/style for enjoyment, does **not** generate coaching feedback text for the human player — a different problem from ours. Reports "small-scale user study" (size/instruments not given at abstract level) and skill-execution gains of 64.36–156.36% vs. baseline (method for that % not verified — needs `V-FULL` before citing).

### Brawlhalla / CV-route sources (S-008, 2026-09-30)
- **[S28]** Brawlhalla Developer API (v1). https://dev.brawlhalla.com/ — `V-OFF`. No API key required for v1; 2000 req/5 min, "will not be raised on request." **Aggregate player/legend stats and rankings only** (games, wins, damage dealt/taken, KOs, weapon-time) — confirmed via [S29] endpoint schema. No match history, timeline, replay, or frame-level data exposed.
- **[S29]** Brawlhalla Developer API — GetPlayerStats endpoint schema. https://dev.brawlhalla.com/v1/endpoints/player/getplayerstats/ — `V-OFF`
- **[S30]** Official Brawlhalla Wiki — Training. https://brawlhalla.wiki.gg/wiki/Training — `V-OFF`. Documents "Power Viewer" (per-move frame/damage/force data) and "Frame Step" as **on-screen, manual visual tools only** — no export, log file, overlay API, or data feed described.
- **[S31]** `itselectroz/brawlhalla-replay-reader` (GitHub, NPM package). https://github.com/itselectroz/brawlhalla-replay-reader — `V-OFF`. Unofficial, reverse-engineered `.replay` parser. Extracts match metadata, player/legend/costume selections, death events, and **raw timestamped input bitmaps** — explicitly does **not** extract per-frame positions, damage, move identity, or hitbox data. Low activity: 10 stars, 13 commits, no documented file-format spec.
- **[S32]** `ByronZurita/BrawlHub` — Brawlhalla API Documentation.md (community). https://github.com/ByronZurita/BrawlHub/blob/main/Brawlhalla%20API%20Documentation.md — `V-OFF`. Confirms [S28]'s scope (player stats, leaderboards, clans, static legend data); no frame/hitbox/replay content.
- **[S33]** `Bloodshed-Rain/TheMAGI` (GitHub, MIT licence). https://github.com/Bloodshed-Rain/TheMAGI — `V-OFF`. **"Local-first AI coaching for Super Smash Bros. Melee from Slippi .slp replays."** Closest existing product to our thesis concept, for a *sibling* platform fighter, not Brawlhalla. Parses fully structured frame-level Slippi replay data (no CV) into stats (neutral-game conversion rates, L-cancel rate, wavedash/dash-dance execution, recovery/edgeguard/DI patterns) and generates **optional LLM coaching feedback** (dashboards, "Oracle" chat, practice plans; multiple provider back-ends incl. local model). 9 stars, 256 commits, active. **No user study, validation, or coaching-quality evaluation found** — same unvalidated-product pattern as League's commercial coaches (§5.3-S006-B).
- **[S34]** `bkarimi94/Melee-Coach` (GitHub). https://github.com/bkarimi94/Melee-Coach — `V-OFF`. Second Slippi-based Melee coaching tool; **rule-based, not LLM** ("predefined rules" on measurable stats). Explicitly a semester-long software-engineering course project; 0 stars, 5 commits, early-stage. No validation.
- **[S35]** Flexhalla — Brawlhalla combo training & stats tracker. https://flexhalla.com/ — `V-OFF`. Brawlhalla-specific, third-party (not Blue Mammoth-affiliated), stats-based "AI-powered weakness detection," not narrative LLM coaching. No replay/live analysis, no validation evidence.
- **[S36]** Roboflow Universe — "Brawlhalla IA" object-detection model by user *Brawl AI*. https://universe.roboflow.com/brawl-ai/brawlhalla-ia — `V-OFF`. Hobbyist project; 166 training images, 6 classes (Weapon/LabelP1/Map/oobp1/P1/P2 — i.e. player/weapon/map bounding boxes only, **no hitbox or frame-window detection**); reports 98.4% mAP@50. Shows basic CV recognition on Brawlhalla footage is feasible at small scale; does **not** show frame-data/hitbox extraction is solved — nothing found does that for any game.
- Screened, not pursued further: `Tiger767/ML-Brawlhalla` (RL bot that *plays* 1v1, not a coaching tool — same "adjacent, not competing" pattern as the Melee bot-playing papers below); community Brawlhalla stats sites (stats.brawlhalla.fr, brawltools.com) — aggregate stats only, same ceiling as [S28].
- Melee bot-*playing* research (adjacent, not coaching, not evaluated with players): Firoiu, Whitney & Tenenbaum (2017), "Beating the World's Best at Super Smash Bros. with Deep Reinforcement Learning," arXiv:1702.06230 `V-ABS`; "Nintendo Super Smash Bros. Melee: An 'Untouchable' Agent," arXiv:1712.03280 `V-ABS`.

### Fighting-game generalization sources (S-013, 2026-09-30)
- **[R55]** Bakkes, Spronck & van Lankveld (2012). Player behavioural modelling for video games. *Entertainment Computing*, Elsevier. `V-ABS`. Key caution: player models built for one game genre/context do not transfer well to another without substantial re-engineering.
- **[R56]** Konečný (2016). Thesis on player skill measurement in fighting games. `V-ABS`. Proposes a 7-dimension genre-general skill model (distance estimation, muscle memory, reaction time, space control, timing precision, aggressiveness, decision-making).
- **[R57]** Martinez-Arias et al. (2026). "Live Coaches" design framework for game-coaching systems (liveness × coachness axes). `V-ABS`.
- **[R58]** Tavares et al. (2025). Skill/performance modeling in a combat-sport or fighting-game-adjacent context. `V-ABS` (domain specifics unconfirmed — needs full read before citing).

### Player-experience sources (S-028, 2026-10-13 — Google Scholar review, §28). Existing entries reused: [R03], [R07], [R21], [R22], [R23], [R26], [R31], [R37], [R47], [R52]–[R54]. `V-SNIP` = Scholar listing only (cited-by = 2026-10-13 snapshot; "…" = truncated by Scholar). Nothing about findings may be cited from `V-SNIP` entries.
- **[R59]** Law, E. L.-C., Brühlmann, F., & Mekler, E. D. (2018). Systematic review and validation of the Game Experience Questionnaire (GEQ) — implications for citation and reporting practice. *CHI PLAY '18*, 257–270. doi:10.1145/3242671.3242683 — `V-SNIP` (bibliographic data confirmed on ITU/FHNW/Basel repository records; **abstract not obtained**). Cited by 241.
- **[R60]** Brühlmann, F., & Schmid, G.-M. (2015). How to measure the game experience? Analysis of the factor structure of two questionnaires. *CHI EA '15*. doi:10.1145/2702613.2732831 — `V-ABS` (edoc.unibas.ch). N = 447, two games, PENS and GEQ; PENS structure consistent/invariant across games, GEQ weaker.
- **[R61]** Johnson, D., Gardner, M. J., & Perry, R. (2018). Validation of two game experience scales: the Player Experience of Need Satisfaction (PENS) and Game Experience Questionnaire (GEQ). *Int. J. Hum.-Comput. Stud.* — `V-SNIP` (cited by 329).
- **[R62]** IJsselsteijn, W. et al. (2008). Measuring the experience of digital game enjoyment. *Proc. Measuring Behavior* — `V-SNIP` (cited by 268; authors beyond first not shown).
- **[R63]** Poels, K., de Kort, Y., & IJsselsteijn, W. (2007). D3.3: Game Experience Questionnaire: development of a self-report measure to assess the player experience of digital games (deliverable) — `V-SNIP` (cited by 246; full author list not confirmed). Already referenced as the GEQ source in S-022.
- **[R64]** Vanden Abeele, V., Spiel, K., Nacke, L., Johnson, D., & Gerling, K. (2020). Development and validation of the Player Experience Inventory: a scale to measure player experiences at the level of functional and psychosocial consequences. *Int. J. Hum.-Comput. Stud.*, 135, 102370 — `V-FULL†` (KU Leuven repository PDF via summariser; † numbers to re-check). Cited by 524.
- **[R65]** Haider, A., Harteveld, C., Johnson, D., Birk, M. V., et al. (2022). miniPXI: development and validation of an eleven-item measure of the Player Experience Inventory. *Proc. ACM (2022; venue truncated)* — `V-SNIP` (cited by 93).
- **[R66]** Perrig, S. A. C., Scharowski, N., Brühlmann, F., et al. (2024). Independent validation of the Player Experience Inventory: findings from a large set of video game players. *Proc. ACM (2024; venue truncated)* — `V-SNIP` (cited by 14).
- **[R67]** Phan, M. H., Keebler, J. R., & Chaparro, B. S. (2016). The development and validation of the Game User Experience Satisfaction Scale (GUESS). *Human Factors*, 58(8), 1217–1247 — `V-ABS` (ERAU record). 9 subscales; EFA N = 629; CFA N = 729; >450 titles.
- **[R68]** Keebler, J. R., Shelstad, W. J., Smith, D. C., Chaparro, B. S., & Phan, M. H. (2020). Validation of the GUESS-18: a short version of the Game User Experience Satisfaction Scale. *J. Usability Studies* — `V-SNIP` (first three authors per listing "Keebler, Shelstad, Smith…"; remaining authors from the ERAU record not re-checked) (cited by 157).
- **[R69]** Ballou, N., Denisova, A., Ryan, R., Rigby, C. S., & Deterding, S. (2024). The Basic Needs in Games Scale (BANGS): a new tool for investigating positive and negative video game experiences. *Int. J. Hum.-Comput. Stud.*, 103289 — `V-ABS` (White Rose eprint 212508). 5 studies, 1,246 participants. *(Last author initial as shown on the page: "C. S. Deterding"; Scholar lists "Ballou N" first.)*
- **[R70]** Sweetser, P., & Wyeth, P. (2005). GameFlow: a model for evaluating player enjoyment in games. *Computers in Entertainment* — `V-SNIP` (cited by 3,969). Related: Sweetser (2012) revisiting GameFlow with detailed heuristics; Sweetser (2020) *GameFlow 2020: 15 years of a model of player enjoyment* — `V-SNIP`.
- **[R71]** Mekler, E. D., Bopp, J. A., Tuch, A. N., & Opwis, K. (2014). A systematic review of quantitative studies on the enjoyment of digital entertainment games. *CHI '14*. doi:10.1145/2556288.2557078 — `V-ABS` (edoc.unibas.ch). 87 studies.
- **[R72]** Caroux, L., & Pujol, M. (2023/2024). Player enjoyment in video games: a systematic review and meta-analysis of the effects of game design choices. *Int. J. … (journal title not on the page read; Scholar: "International Journal…")* doi:10.1080/10447318.2023.2210880 — `V-ABS` (CLLE lab page; journal title not on that page). Year: online 2023, Scholar 2024.
- **[R73]** The convergence of player experience questionnaires. *CHI PLAY '16*, 33–37 — `V-ABS` (York repository; authors not shown on the page — dataset credit names Denisova & Cairns, **unconfirmed as paper authors**). IEQ, Game Engagement Questionnaire, PENS; N = 270.
- **[R74]** Brockmyer, J. H., et al. (2009). The development of the Game Engagement Questionnaire: a measure of engagement in video game-playing. *J. Exp. Soc. Psychol.* (venue truncated in the listing) — `V-SNIP` (cited by 1,592).
- **[R75]** Rashed, A., Shirmohammadi, S., Amer, I., & Hefeeda, M. (2025). A review of player engagement estimation in video games: challenges and opportunities. *ACM TOMM*, 21(7). doi:10.1145/3722116 (DOI taken from a search-result URL, not checked) — `V-ABS` (HBKU record).
- **[R76]** Mandryk, R. L., Inkpen, K. M., & Calvert, T. W. (2006). Using psychophysiological techniques to measure user experience with entertainment technologies. *Behaviour & Information Technology*. doi:10.1080/01449290500331156 — `V-SNIP` (cited by 778).
- **[R77]** Peng, W., Lin, J.-H., Pfeiffer, K. A., & Winn, B. (2012). Need satisfaction supportive game features as motivational determinants: an experimental study of a self-determination theory guided exergame. *Media Psychology* — `V-ABS` (NCCU repository; author list from Scholar "W Peng" + search results, not re-checked on page).
- **[R78]** Burgers, C., Eden, A., van Engelenburg, M. D., & Buningh, S. (2015). How feedback boosts motivation and play in a brain-training game. *Computers in Human Behavior* — `V-FULL†` (VU repository PDF via summariser). Cited by 451.
- **[R79]** Yoshioka, T., Narumi, T., Yang, C.-L., & Kuzuoka, H. (2025). Understanding the impact of feedback on players' motivation when experiencing defeat in online competitive games. *ACM Trans. Appl. Percept.*, 22(4). doi:10.1145/3757063 — `V-ABS` (Crossref record).
- **[R80]** Zhang, T., Zhao, X., & Simeone, A. L. (2026). "What can I do for you": how should AI companions provide assistance to players in virtual reality games. arXiv:2609.13727 — `V-ABS` (arXiv abstract page). N = 24.
- **[R81]** Fu, S., Zhang, Y., Li, C., & Jiang, R. (2026). Can AI-powered non-player characters improve players' subjective well-being in virtual world games? A mixed-methods approach. *Information Technology & People*. doi:10.1108/itp-09-2025-1365 — `V-ABS`. 20 interviews + 326 valid survey responses.
- **[R82]** Emmerich, K., et al. (2018). I'm glad you are on my side: how to design compelling game companions. *CHI PLAY '18* — `V-SNIP` (cited by 84; co-authors not confirmed).
- **[R83]** Zohaib, M. (2018). Dynamic difficulty adjustment (DDA) in computer games: a review. *Adv. Hum.-Comput. Interact.* — `V-SNIP` (cited by 457).
- **[R84]** Mortazavi, F., Moradi, H., & Vahabie, A.-H. (2024). Dynamic difficulty adjustment approaches in video games: a systematic literature review. *Multimedia Tools and Applications* — `V-SNIP` (cited by 111).
- **[R85]** Paraschos, P. D., & Koulouriotis, D. E. (2023). Game difficulty adaptation and experience personalization: a literature review. *Int. J. of Human …* (truncated; Taylor & Francis) — `V-SNIP` (cited by 129).
- **[R86]** Choong, L., et al. (2024). Using AI-supported onboarding systems in video games to improve player experience — `V-SNIP`.
- **[R87]** Czerwonka, S., et al. (2022). The impact of tutorial design on the novice gaming experience — `V-SNIP`.
- **[R88]** Zsila, Á., Shabahang, R., Aruguete, M. S., et al. (2022). Toxic behaviors in online multiplayer games: prevalence, perception, risk factors of victimization, and psychological consequences. *Aggressive Behavior* — `V-SNIP` (cited by 141).
- **[R89]** Märtens, M., et al. (2015). Toxicity detection in multiplayer online games. (venue truncated in listing: "Support for Games…") — `V-SNIP` (cited by 193).
- **[R90]** de Mesquita Neto, J. A., & Becker, K. (2018). Relating conversational topics and toxic behavior effects in a MOBA game. *Entertainment Computing* — `V-SNIP` (cited by 83).
- **[R91]** Kordyaka, B., et al. (2023). The cycle of toxicity: exploring relationships between personality and player roles… *Proc. ACM …* — `V-SNIP` (cited by 76). Also Kordyaka et al. (2026) *Designed for hostility?…* and Sun et al. (2026) systematic review of toxic behaviour in game-mediated social interaction — `V-SNIP`.
- **[R92]** Deterding, S. (2016). Contextual autonomy support in video game play: a grounded theory. *Proc. 2016 (venue truncated)* — `V-SNIP` (cited by 131).
- **[R93]** Uysal, A. (2016). Self-determination theory in digital games. In *Gamer psychology and behavior* — `V-SNIP`.
- **[R94]** Moller, A. C., et al. (2026). Competition and digital game design: a self-determination theory perspective. *Interacting with Computers* — `V-SNIP`.
- **[R95]** Siemens, J. C., et al. (2015). Level up! The role of progress feedback type for encouraging intrinsic motivation… (venue truncated in listing: "Journal of interactive…") — `V-SNIP` (cited by 116).
- **[R96]** Lyons, E. J. (2015). Cultivating engagement and enjoyment in exergames using feedback, challenge, and rewards. *Games for Health Journal* — `V-SNIP` (cited by 241).
- **[R97]** Phillips, C., et al. (2018). The impact of rewards and trait reward responsiveness on player motivation. (proceedings; venue truncated in listing: "…on computer-human…") — `V-SNIP`.
- **[R98]** Wolterink, M., & Bakkes, S. (2021). Towards explainable prediction of player frustration in video games. *FDG* — `V-SNIP`.
- **[R99]** Melhárt, D., et al. (2018). Towards a comprehensive model of mediating frustration in videogames. *Game Studies* — `V-SNIP`.
- **[R100]** Gris, G., et al. (2021). Assessment measures in game-based learning research: a systematic review. (venue truncated: "Journal of Serious Gam…") — `V-SNIP`.
- **[R101]** Perttula, A., et al. (2017). Flow experience in game-based learning — a systematic literature review. (venue truncated: "…of Serious Games") — `V-SNIP`.
- **[R102]** Schaffer, O., et al. (2019). Digital game enjoyment: a literature review — `V-SNIP`.
- **[R103]** Rebhi, M., et al. (2023). Reliability and validity of the Arabic version of the Game Experience Questionnaire. *JMIR Formative Research* — `V-SNIP`.
- **[R104]** Siqueira, E. S., Fleury, M. C., Lamar, M. V., Drachen, A., et al. (2023). An automated approach to estimate player experience in game events from psychophysiological data. *Multimedia Tools and Applications* — `V-SNIP`.
- **[R105]** Nacke, L. E. (2015). Games user research and physiological game evaluation. In *Game user experience evaluation*, Springer — `V-SNIP`.
- **[R106]** Wiemeyer, J., Nacke, L., Moser, C., et al. (2016). Player experience. In *Serious games: foundations, concepts and practice*, Springer — `V-SNIP` (cited by 186).
- **[R107]** Aung, M. T. (2022). Investigating the non-disruptive measurement of immersive player experience. PhD thesis, White Rose eTheses — `V-SNIP`.
- **[R108]** McAllister, G., Mirza-Babaei, P., & Avent, J. (2013). Improving gameplay with game metrics and player metrics. In *Game analytics: maximizing the value of player data*, Springer — `V-SNIP`.
- **[R109]** Pretty, E. J., et al. (2024). A case for personalized non-player character companion design. *Int. J. …* (venue truncated in listing) — `V-SNIP` (cited by 45).
- **[R110]** Khan, N., et al. (2024). The role of AI chatbots in revolutionizing gaming experiences — a survey. *VFAST Trans.* — `V-SNIP`.
- **[R111]** Wei, W., et al. (2026). F.A.C.U.L.: language-based interaction with AI companions in gaming. *AAAI* (arXiv:2511.13112) — `V-SNIP` (identity confirmed via search result titles only).

### Files in this project
- `CLAUDE.md` — this file
- `riot_api_probe.py` — **post-match** web-API feasibility probe (tested on mocks only; run with real key to obtain `V-OBS` data). **Still never run against the real API as of S-017 — see §6.7.**
- `Thesis_Proposal_LoL_AI_Coaching.docx` — research proposal (7 pp. incl. 21 references as of S-015), structure mirrors the example proposal the owner supplied; scope A (D-002), 12-week/3-month timeline (D-003/S-009 compression) and SMART-labelled objectives. **Player-experience-first gap framing applied S-015 per §24/D-005/D-006**; [R07] Rijnders et al. added as reference [21]; O2 cell flags [R37]/[R33] as pending priority reads. Yellow-shaded text = placeholders to fill (§11 OQ-9).
- `live_client_probe.py` — **live/in-game** local-API probe, no Riot key needed (tested against a local mock server only; run during a Practice Tool / bot game to obtain `V-OBS` data)
- `search_log.md` (session scratchpad, S-006) — query-by-query log of the 2026-09-27 gap-check (21 queries/fetches, what was screened in/out); not copied into this file verbatim, summarized in the S-006 session-log entry above. Re-derive or ask Claude to reproduce it if needed for the thesis's methodology section.
- **Overleaf thesis project** — https://www.overleaf.com/project/6aae8a940840f40b3eb09e09 (`[Template] Bachelor Thesis (3)`). **Fully scanned S-027 — file map, verbatim source snapshot, placeholders, quirks and editing method are in §27.** It is the empty GIU thesis template with the title-page fields filled in; it holds no thesis content yet. *(Earlier note, S-015/S-016, kept for the record: the owner's thesis write-up was not accessible from those sessions (OQ-16, now resolved) — no link or export has been shared yet. **S-016 finding: confirmed drifted from the proposal docx** — still has the pre-S-009 16-week timeline and the pre-S-015 G3/G4 wording, and only 10 of its own cited references are visibly printed in what the owner pasted. See S-016 and `Overleaf_Update_Package.txt`. The drifted text came from the owner's paste, not from this template project, which contains no proposal content — §27.1.)*
- `Literature_Review_LoL_AI_Coaching.docx` — standalone 24-paper (+6 title-only) literature review, themed A–F, verification-level tagged throughout, produced S-016. Not the formal O2 systematic review (still owed) — a structured synthesis of the strongest candidates from the 58-reference pool.
- `Overleaf_Update_Package.txt` — plain-prose export of the current (12-week, D-005-reframed, 21-ref) proposal content, formatted to match what the owner pasted, for manual paste-over into Overleaf; produced S-016 as a workaround for OQ-16.
- `NEXT_STEPS.md` — S-042 handoff for the PC session (what to pull, replay deadline, task order, open decisions, next free IDs).
- `docs/system_map/coach_system_map.html` — S-044: source of the system diagram published at https://claude.ai/artifact/67NZKSEFxsV2XqrhFAdCy1 (private).
- `thesis_latex/` — S-044: local copy of the Overleaf thesis (empty until the first Source download; README explains the sync).
- `demo/precheck_review.py` — S-044: pre-checks a batch of v4 notes against the gate using sheets rebuilt from a review file, for machines without the note pool.
- `research/train/notes_v4/review_batch1_round2.md` — S-044: owner's round-2 review of the rewritten batch-1 items.
- `EXECUTION_VLM_PLAN.md` — S-042: approved design (Part 1) and 18-task implementation plan with code and tests (Part 2) for the measured vision-layer proof; Results log at the top of Part 2 is filled in only during execution.

---

## 15. Brawlhalla / CV route investigation (S-008, 2026-09-30)

**Task:** owner asked to gap-check the alternative route — "CV with Brawlhalla," prompted by the observation that Brawlhalla's in-game Training mode "shows all frames." Goal: put a comparable gap verdict next to League's (§5.2/§5.3-S006) so D-004 can actually be decided. ~17 queries/fetches this session; not yet copied to a separate scratch log (small enough to summarize directly here).

### 15.1 The core finding: what the Training-mode "frames" actually are, and why that matters

The owner's instinct — "the training tool shows all frames, maybe we could utilize that" — does **not** point to an already-exportable data source. Checked directly against the official wiki [S30]: Training mode's **Power Viewer** (per-move frame/damage/force data) and **Frame Step** (frame-by-frame scrubbing) are **on-screen, manual, human-read visual tools**. There is no log file, export button, overlay API, or data feed documented anywhere. To get that information into code, there are only two paths: (a) read the screen while in Training mode (genuine computer vision / OCR), or (b) reverse-engineer the frame-data values out of the game's own files/memory (a separate, harder, ToS-riskier project than either CV or the official API).

This matters because it changes what "the CV route" would actually have to build. It is not "point a camera at frame data that already exists as text" — it's "build the frame-data extraction from nothing," since nothing public currently does this for Brawlhalla.

### 15.2 Brawlhalla's data landscape — thinner than League's on every axis that matters for our design

| Source | What it gives | Verdict |
|---|---|---|
| Official Developer API [S28, S29] | Aggregate player/legend stats only: games, wins, damage dealt/taken, KOs, weapon-time, rank | **No match history, no timeline, no replay, no frame data.** Weaker than Riot's match-v5+timeline by a wide margin — there is nothing here to build a per-match, data-grounded coach on. |
| Unofficial replay parser [S31, S32] | Match metadata, legend/costume picks, death events, **raw timestamped input bitmaps** | Reverse-engineered, low-activity (10 stars), undocumented format. Gives *inputs*, not positions/hitboxes/move-identity — a real but thin signal (could detect e.g. input mashing patterns, not "you threw an unsafe attack"). |
| Training mode Power Viewer/Frame Step [S30] | Full frame/damage/force/hitbox data, **but on-screen only** | Not programmatically accessible without CV or reverse engineering (§15.1). |
| Community CV [S36] | A hobbyist object detector (player/weapon/map boxes, 98.4% mAP, 166 images) | Proves basic detection is feasible; proves nothing about hitbox/frame-window extraction, which nobody has built. |

**Compare to League:** an official, Riot-sanctioned, documented, per-match timeline API at 60 s granularity with millisecond-precision events [R01, S01–S05] — the entire foundation §5–§7 of this file is built on. Brawlhalla has no equivalent. This is the single biggest technical fact this session surfaced, and it argues against Brawlhalla on data-access grounds alone, independent of the novelty question below.

### 15.3 The closer comparison is actually Melee (Slippi), not Brawlhalla — and it's already been built there, unvalidated

Super Smash Bros. Melee, a sibling platform fighter, has **Slippi**: a mature, community-standard replay format that *does* give fully structured, frame-perfect data (positions, inputs, tech execution) with no CV needed at all. On top of it:

- **[S33] TheMAGI** — open-source, actively developed (256 commits), **does almost exactly what our thesis proposes**: parses Slippi replays into rich stats and generates optional **LLM coaching feedback** (dashboards, a chat "Oracle," practice plans). **No user study or validation evidence found** — same gap shape as Baron Buff/Questie AI in League (§5.3-S006-B).
- **[S34] Melee-Coach** — a second, smaller, rule-based (non-LLM) Slippi coaching tool; an early-stage course project, essentially inactive.

**Implication for D-004:** if the actual goal is "structured, data-grounded coaching for a platform fighter" (as opposed to League specifically), **Melee/Slippi is the stronger technical choice over Brawlhalla** — and the novelty gap there is the *same shape* as League's: not "build it," but "validate it, with measured grounding/hallucination rate and a real player study against validated instruments," since TheMAGI already builds it and doesn't validate it.

### 15.4 Academic literature: no fighting-game coaching study found, in any direction

No peer-reviewed study was found that builds a coaching tool (LLM or otherwise) for any platform fighter (Brawlhalla, Melee, Smash Ultimate, or generic) and evaluates it with players — the same absence as League (§5.2). The nearest hit, **[R32]** (Street Fighter II, Two-Tier DRL+LLM), solves a different problem: the LLM there picks *NPC opponent difficulty/style* for enjoyment, not player-facing coaching feedback; abstract-level only, "small-scale user study" undetailed. The Melee bot-playing papers (arXiv:1702.06230, arXiv:1712.03280) build superhuman RL agents — adjacent, not coaching, exactly like League's win-prediction papers are adjacent to League's coaching gap.

### 15.5 Verdict — three real options, ranked by what each actually requires

1. **Stay on League.** Richest official data, an already-drafted proposal, a fully cited literature base (§5), and a clean, narrow, already-identified gap ("validate it"). Lowest execution risk for a ~4-month bachelor timeline.
2. **Switch to Melee/Slippi** (not Brawlhalla) if the appeal is "platform fighter, not MOBA." Technically the *better* platform-fighter choice than Brawlhalla — Slippi gives CV-free, frame-perfect structured data, matching League's rigor. But TheMAGI [S33] already exists and is a closer, more direct competitor than anything found on the League side (open-source, actively developed, LLM-based, unvalidated) — the novelty argument would need to explicitly out-position it, and a systematic review would need to cover it as primary prior art, not a footnote.
3. **Genuinely CV-based Brawlhalla route** (reading the Training-mode display or live gameplay to reconstruct frame/hitbox data). This is real, undone, greenfield work — nobody has built it (§15.1, §15.2). It is also the highest-risk option: no existing dataset, no existing pipeline, no prior art to build on or benchmark against, and the CV/frame-reconstruction engineering alone (before any coaching or evaluation work) is a substantial project on its own — scope risk for a single bachelor thesis on a ~16-week plan (§10/proposal). Official API data [S28] cannot substitute for this — it's aggregate-only.

**Decided — see §15.7 and D-004 (§11).**

### 15.7 D-004 decided: League (S-009, 2026-09-30; reaffirmed S-013, S-014)

Owner picked League. Melee/Slippi and Brawlhalla/CV routes (§15.1–§15.5) are not being pursued; kept in the file as a record of what was checked and why, per rule 1 (never delete a considered-and-rejected option, mark it).

---

## 16. Live-coaching-via-standalone-training-tool investigation (S-009, 2026-09-30)

**Task:** owner proposed a way to get *live* coaching back in scope despite the policy/evidence reasons the proposal currently restricts to post-game (§1 Scope; [R03]; Riot policy [S03]): build a small, standalone tool where the player walks around and dodges randomly-fired skillshots, with AI coaching live inside that tool — not inside a real ranked/normal match.

**Finding — the tool category already exists, well-populated, with zero AI coaching in it.** Found five live, free, standalone LoL skillshot/dodge trainers, all browser-based mini-games that recreate LoL-style mechanics independently of the real client: GAPLESS Dodge Trainer (gapless.gg/training/lol-dodge) `V-OFF`, LoL Dodge Game (loldodgegame.com) `V-OFF`, JASSTrainer, eloascend.com LoL Mechanics Trainer, invocateur.fr (found via search, not all individually fetched — flag for follow-up). Both fetched in full: score/reflex-time metrics only, **no AI-generated feedback of any kind**, no validation studies. A related but different-goal project, `jerryqin1/lol-skillshot-dodger` (course project), trains an RL agent to *dodge* skillshots itself — a bot that plays, not a coach for a human, same "adjacent not competing" pattern as the win-prediction papers.

**Finding — this sidesteps the Riot policy question the proposal currently restricts around, cleanly.** The existing dodge trainers explicitly state they do not connect to the LoL client or call Riot's API (`loltrainer.app`, a related fan tool: *"does not interact with the League of Legends client in any way... does not read game memory, hook into processes, or provide real-time information during matches"* `V-OFF`). Riot's live-coaching restrictions we've cited throughout this file (dictate-vs-highlight, live/session-specific info, the Aug 2025 tightening, the Mar 2025 enemy-ultimate-alert ban) all govern use of Riot's **API/client data** [S01–S06]; checked directly: the Mar 2025 restriction explicitly targets "any application that provides information about opponents" via apps using Riot's API, with API-key deactivation as the enforcement mechanism (Softonic summary of a Riot DevRel post) `V-SEC`. A standalone tool that recreates LoL-style mechanics from scratch and never calls the Riot API or reads the live client would not be bound by that policy at all — **it's a different legal/technical surface, not an exception being carved out of the existing one.** The separate question is Riot's IP/Fan Content Policy for using LoL's look-and-feel (champion abilities, art) in an independent tool — not checked in depth this session, but the existing dodge trainers and `loltrainer.app` already operate this way and cite Riot's Fan Content Policy, so there's a working precedent to follow, not an open legal question we're first to face.

**Verdict:** this is a genuinely novel, low-risk addition — nobody has put AI coaching into this already-common tool category. It would let the thesis reintroduce a live-coaching component (currently explicitly out of scope, see proposal §1/§4) **without** touching Riot's API policy restrictions or repeating LeagueBot's [R03] confound of coaching inside a real, high-stakes ranked match. **Not yet added to the proposal or the timeline** — this needs an owner decision (OQ-13) on whether it's an additional deliverable on top of the post-game coach (scope creep risk against the compressed 12-week plan, §17) or a replacement for part of it.

---

## 17. Proposal revision log (S-009, 2026-09-30)

Owner asked to (a) add the narrowed S-006 gap framing into the proposal, (b) compress the timeline from 16 weeks/4 months back to 12 weeks/3 months. `build_proposal.js` no longer exists in this container (confirmed missing, checked before editing — not assumed); edited the compiled `.docx` directly instead: unzipped, ran `merge_runs.py`, edited `word/document.xml`, validated (`validate.py` — passed, "All validations PASSED!"), rebuilt to PDF, **visually inspected all 6 pages** before saving over the file in outputs (same discipline as the S-004 error that was only caught by rendering, not by "the script ran").

**Changes made:**
1. **Related work and gap** (§1 of the proposal): added one sentence naming the commercial landscape ("several LLM-based coaching apps for LoL already ship... but none publishes a controlled study, a measured grounding/hallucination rate, or an evaluation against validated player-experience instruments") and reframed the gap lead-in: *"Building a post-game LLM coach for LoL is therefore not, by itself, novel — it has been done academically at least once [8] and commercially several times over [20]... That combination — not the existence of a coach — is the gap this thesis targets."* **G4** revised to add: *"no commercial LoL coaching product publishes any player-experience evaluation at all."* New reference **[20]** added (LoL Sensei/Baron Buff/Questie AI, bundled — same sources as [S23]/[S21]/[S22] in this file's registry). **(S-014 note: this wording still led with hallucination/grounding rate — superseded, revised S-015 per §24, see §17a below.)**
2. **Timeline**: rebuilt 16-week/4-month table → **12-week/3-month table**. Compression method: systematic review merged from 2 weeks to 1 (search+screening+completion combined, now Wk2); ethics-sign-off-and-recruitment folded into the interface/pilot week (now Wk10) instead of its own week; analysis folded into the final writing week (now Wk12) instead of its own week; the former dedicated buffer week removed. SMART objectives' Due column re-mapped accordingly (O1/O2→Wk2, O3→Wk4, O4→Wk6, O5→Wk8, O6→Wk9, O7→Wk10, O8→Wk11, O9→Wk12). **Added an explicit new sentence to the Risks paragraph** flagging that this compression removes the slack around ethics/recruitment/the study itself, and naming the existing fallback (smaller pilot + expert-player panel) as the first response if it slips.
3. Not changed: RQ1–RQ3, the 5-stage pipeline, the technology table, the deliverables list, G1/G2/G3/G5 (only G4 touched).

**Files:** `/mnt/user-data/outputs/Thesis_Proposal_LoL_AI_Coaching.docx` replaced in place (23.6 KB, 6 pp. at the time). Working files (`unpacked/`, intermediate `proposal.docx`/`proposal_v2.docx`/PDFs) are in the session's scratch/working directory, not the project outputs.

### 17a. Proposal revision log addendum (S-015, 2026-10-03)

See the S-015 session-log entry in §4 for full detail. Summary: the gap-framing sentence, G3, and G4 were reworded to make player experience the thesis's explicit primary target and grounding an explicit QA precondition (D-005/D-006); reference [21] (Rijnders et al. [R07]) was added — it had been cut from the proposal back in S-004 and never reinstated, so this session is also the first time it appears in the proposal at all; the O2 table cell was updated to name [R37]/[R33] as pending priority reads. File grew from 6pp/23.6KB to 7pp/24.4KB. One mid-edit duplication bug was caught on visual inspection and fixed before saving (see §4 S-015).

---

## 18. Literature review — starting list (S-009, 2026-09-30)

Owner asked to start the ~20-paper literature review for League + "enhancement of gaming experience through AI coaching." **We already had most of this** from S-001/S-003/S-006 (29 references, R01–R29) plus 3 more surfaced during the Brawlhalla detour (R30–R32) that are off the League data-route but on-topic for the broader "AI coaching + game experience" theme. Organized by theme below — this is the *candidate pool*, not yet the formal O2 database search (ACM DL/IEEE Xplore/Scopus with inclusion/exclusion criteria), which is still owed and tracked in §12.

**A — Prediction/KPI on Riot API data (7):** R01 `V-FULL`, R02 `V-FULL`, R05 `V-ABS`, R13 `V-ABS`, R14 `V-SEC`, R15 `V-ABS` (leakage flag), R30 `V-ABS` (SIDO, off-League but same data family).
**B — Coaching/feedback/computational support (12):** R03 `V-FULL`, R04 `V-ABS`, R06 `V-ABS`, R07 `V-FULL` (upgraded S-011), R08 `V-ABS`, R09 `V-SEC`, R10 `V-SEC`, R12 `V-ABS`, R16 `V-ABS`, R17 `V-ABS`, R18 `V-ABS`, R26 `V-ABS`.
**C — LLM grounding/data-structuring (3):** R11 `V-FULL`, R24 `V-ABS`, R25 `V-ABS`.
**D — Player-experience measurement instruments (3):** R21 `V-ABS`, R22 `V-ABS`, R23 `V-ABS`.
**E — Esports-analytics methods (6):** R19 `V-ABS`, R20 `V-ABS`, R27 `V-ABS`, R28 `V-ABS`, R29 `V-ABS`, R34 `V-FULL` (new S-011, highlight detection — see §20).
**F — Adjacent, cross-game AI-coaching/enjoyment (2):** R31 `V-ABS`, R32 `V-ABS`.

**Total: 33 candidates** (32 + R34 added S-011; R33 is a provisional stub at `V-SEC`, not yet counted as a full candidate), well above ~20 — the review can either use all of them or the owner can ask to trim to the strongest ~20 (drop weakest per theme, e.g. some of E's method-only refs). **6 are now `V-FULL`** (R01, R02, R03, R07, R11, R34) after S-011; the rest are abstract/secondhand level. Per rule 2, none of their numbers can be quoted in the thesis body beyond what the proposal already cites at abstract level until upgraded.

**Next action proposed:** read R04, R05, R06, R08 next (Theme B, all `V-ABS`, all central to the coaching-gap argument), since they carry the most weight in G3/G4's claims. R07 is done (S-011). **(S-014: superseded in priority by [R37]/[R33] — see §12, §24.4. S-015: both attempted, neither obtained — see §4 S-015.)**

---

## 19. CORRECTION — missed paper found by owner (S-010, 2026-09-30)

**What happened:** owner asked directly "are you sure you checked Google Scholar... I found this paper" and supplied: Kim et al. (?), **"Implementation of user playstyle coaching using video processing and statistical methods in league of legends,"** *Multimedia Tools and Applications*, doi:10.1007/s11042-020-09413-4 (2020) — https://link.springer.com/article/10.1007/s11042-020-09413-4 — and said they found "many others" too.

**This is a real, on-topic paper this project's searches (S-001 through S-006) never surfaced.** Confirmed genuine via a WebSearch title/DOI match (not fabricated by the owner) and via a secondary citation: a 2024 scoping review, "Esports Training, Periodization, and Software" (arXiv:2409.19180 / MDPI *Applied Sciences* 14(22):10354), cites it as reference [69] in its section on post-game review/visualization tools, quoting the review's framing: *"Post-game reviews can be crucial in understanding the pain points in performance; leveraging this information by experienced players and coaches should be the ultimate goal [69]."* `V-SEC` (via the scoping review) — **this is genuinely thin**; title, DOI, and one sentence of secondhand context, nothing more. **(S-015: the full, exact reference-list citation for this entry — including the author list and volume/issue/pages — was obtained from the same scoping review; see the updated [R33] entry below and the S-015 session-log entry. Still `V-SEC`, not upgraded further.)**

**Why I missed it, honestly:** §5.1/§5.3/S-006's searches were WebSearch queries built around LLM-era vocabulary ("LLM coaching," "AI coach," "post-match coaching," product names) — this paper is from 2020, predates the LLM-coaching wave, and uses different terminology ("playstyle coaching," "video processing and statistical methods"). **This is direct, concrete evidence for why O2's formal systematic review (ACM DL/IEEE Xplore/Scopus with real inclusion/exclusion criteria, not ad hoc web search) is not optional busywork — it is the thing that catches exactly this kind of miss.**

**Attempted to read it in full this session — blocked, not skipped:** direct fetches were tried, in order, against link.springer.com/article (429), researchgate.net (429), dl.acm.org/doi/abs (403), dblp.org (robots.txt disallowed), proquest.com openview (403), api.crossref.org (429), api.semanticscholar.org (429). **Not read at `V-FULL` or even `V-ABS` yet — only the title/DOI and the one secondhand sentence above are verified.**

**New reference stub:** **[R33]** (author list confirmed S-015, see below) Kim, S., Kim, D., Ahn, H., & Ahn, B. (2021). Implementation of user playstyle coaching using video processing and statistical methods in league of legends. *Multimedia Tools and Applications*, 80(26–27), 34189–34201. doi:10.1007/s11042-020-09413-4 — `V-SEC` (full reference-list entry obtained S-015 from the scoping review's bibliography, arxiv.org/html/2409.19180v3; the paper's own abstract/body still not read; **not yet V-ABS or V-FULL**; top priority, §24.4, attempted again S-015, still unread).

**[R34]** Valero Martínez, R., Diaz, C.O., Sanchez-Riera, J. (2025). Real-Time Game Highlight Detection for Data-Driven League of Legends Coaching. *7th International Workshop on Data Engineering and Analytics (WDEA 2025)*. Open access, CC BY 4.0 — `V-FULL` (read in full S-011 from an owner-supplied PDF; full detail in §20). **Not a coaching-feedback paper** — a multimodal (broadcast video + caster audio) highlight/key-moment *detector* for LoL esports VODs; no LLM, no natural-language feedback, no player study.

- **OQ-14** Owner's "many others" — which additional papers did the owner find via Google Scholar? Needed before the gap claim can be considered fully checked.

---

## 20. Full reads of three owner-uploaded papers (S-011, 2026-09-30)

**Task given:** in direct response to the S-010 correction (§19), owner uploaded three PDFs and separately asked to "find a way for you to access google scholar or fix the issue of not finding papers." **None of the three is the paper originally cited in S-010** ([R33]) — that paper is still completely unread; the owner sent *additional*, different papers.

All three PDFs were read **in full** (every page, not just abstract/intro) per rule 1. Two map to existing registry entries; one is new.

### 20.1 [R07] Rijnders, Wallner & Bernhaupt (2022) — upgraded `V-ABS` → `V-FULL`

Full text read from the owner-supplied PDF (`3549506.pdf`, 23 pp.):

- **Community survey, N = 175**, spread across all skill levels: Gold 28.6%, Silver 21.1%, Platinum 18.3%, Bronze 13.7%, Diamond 10.3%, 2 Challenger/Grandmaster/Iron combined, 8 below level 30/no rank. 89 (50.9%) interested in a physical learning device, 27 (15.4%) not interested, 12 (6.9%) maybe.
- **Expert interview**: a performance coach for a Belgian-League esports team, advised against rank-based goals and opponent-comparison metrics.
- **Prototype scope**: three live-feedback metrics only — CS per minute, champion "power level" (Mobalytics-derived), itemization recommendations. Excluded vision score and team-fight effectivity.
- **Data source**: Riot's Live Client Data API (local, no key) — confirms this is the standard route for live LoL companions.
- **Two prototypes, N=13 between-subjects** (6 physical, 7 digital), UEQ + semi-structured interviews, thematic coding.
- **UEQ results**: all six dimensions positive for both prototypes; authors explicitly **refuse statistical significance testing**, report numbers as "indicative only."
- **Explicit policy statement**: "it is important to adhere to the terms of service... situational awareness should not depend on data that is otherwise not accessible to the player." Independent confirmation of our dictate-vs-highlight framing.
- **Confirmed: no LLM, no generative natural-language feedback** — templated/rule-based text.
- **Net effect on gap claim**: strengthens it. Closest published, player-evaluated LoL live-companion study — not LLM, not statistically validated. **Now named in the proposal's gap paragraph as reference [21] (S-015).**

### 20.2 [R01] Hojaji et al. (2025) — deeper read, new detail

Full text read from the owner-supplied PDF (14 pp.). Key new facts: full SHAP top-10 predictor list; exact movement/rotation/ward statistics with t-values/p/d; 40-minute analysis cutoff; an unresolved numbers discrepancy (154,000 vs. 137,316 matches — flagged, not resolved); ~12 new comparator citations for Theme A, not yet pulled into R-numbers. No change to the gap verdict — remains prediction/KPI-only, no coaching intervention.

### 20.3 [R34] Valero Martínez, Diaz & Sanchez-Riera (2025) — new paper, `V-FULL`

Multimodal (optical flow + MFCC-CNN audio) LoL esports-broadcast highlight detector. Precision 0.6178/Recall 0.7519/F1 0.6783 on 12 Worlds 2023 matches. **Not a coaching paper** — no effect on the gap claim. Filed as Theme E.

### 20.4 Overall verdict for this session

None of these three is [R33]. The §19 "suspect, not settled" flag on the gap claim stands. [R07] is now a stronger, specific comparator (named in the proposal's gap paragraph, S-015).

### 20.5 Google Scholar access — attempted and resolved as **not available in this session**

Tried, in order: Claude in Chrome (not connected), desktop built-in browser (not connected), direct Scholar fetch (`ROBOTS_DISALLOWED`), WebSearch + WebFetch on 4 new candidate URLs (ProQuest 403, ResearchGate 429, Semantic Scholar search `ROBOTS_DISALLOWED`). **Conclusion:** no working fix from inside a non-browser session; needs either the owner uploading PDFs directly, or a session with genuine browser/Scholar access (which is what later produced §21's merge and §22's generalization check). **(S-015: re-confirmed — same blockers reproduced on a fresh attempt, plus a new one, web.archive.org, which returned `SITE_BLOCKED`, a policy block rather than a rate limit.)**

---

## 21. Merge — a second Claude session's independent Google Scholar literature review (S-012, 2026-09-30)

**What happened:** a **separate Claude session**, with real Google Scholar access, wrote its own independent memory file to this project. Read in full via `mcp__memory__memory_read`. This section merges what it found, reconciles conflicts, flags what's new.

**Housekeeping note:** the project has two separate "CLAUDE.md"-shaped artifacts — this doc (rigorous, verification-tagged) and the other session's memory file (26 papers, no full-text reads, no verification tagging). This doc is canonical.

### 21.1 Conflicts reconciled

1. **League vs. Brawlhalla (D-004).** The other session called it open; this file already had it decided (owner's words, 2026-09-30). **D-004 stands decided** — the other session simply lacked this conversation's context.
2. **Thesis framing/scope.** Consistent — "build a system and measure its effect on gaming experience." Reinforcing, not new.
3. **Thesis title.** Updated to match the owner's Overleaf doc: "Enhancing Gaming Experience Through AI Coaching."

### 21.2 Cross-validation

Real Scholar access independently re-found [R01], [R02], [R05], [R07], [R08], [R11], [R34] — meaningful independent confirmation these are the key papers in this space. **Possible match, not confirmed:** the other session's "Kim, Kim, Ahn, Ahn (2021)" entry is very likely the same paper as [R33] (same title/journal, different author list/year) — not treated as confirmed-identical until read. **(S-015: this author list — Kim, Kim, Ahn, Ahn — is now independently confirmed via a third source, the scoping review's reference list; see [R33]'s updated entry in §19/§14. Still not the paper itself.)**

### 21.3 Genuinely new leads, `V-SNIP`

**Highest priority:** **[R37] Koliçi (2026)**, MSc thesis, Utrecht University, "Reducing Frustration in New and Novice Players in Competitive Games: An AI assistant for League of Legends Itemization." Two 1v1 LoL matches per participant, with/without an AI itemization assistant; found **frustration reduction**. **The single most gap-relevant paper found across both sessions** — LoL-specific, AI-coaching, player experience as primary outcome. **Top priority next read, now formally so per §24. (S-015: eight independent WebSearch queries for this exact title/author in a non-browser session returned zero results — see §4 S-015. This does not disprove the reference, since the other session had genuine Scholar access and a niche MSc thesis is easily missed by general search, but it means this file still has no independent corroboration of it beyond the one report.)**

Other new leads, all `V-SNIP`, unread beyond abstract/snippet:
- **[R35]** Kleinman et al. (2026), coach adoption-friction study.
- **[R36]** Lee et al. (2024), expert input-behavior characterization, CHI.
- **[R38]** Błaszczyk & Szajerman (2023), champion recommendation ML. **S-040: read in full (`V-FULL`, camera-ready), ICCS 2023, LNCS, doi:10.1007/978-3-031-36027-5_12.** 22 scikit-learn models; 2,840 pro + 2,277 Riot-API ranked games; player-on-champion stats from "20 previously played games" give 92.61% / 98.98%, picks alone 46–58%. Not stated that the 20 games exclude the predicted match → likely leakage (our reading); do not cite 98% as an effect.
- **[R39]** Smit (2019), item-recommendation thesis (also in R01's own reference list).
- **[R40]–[R42]** grouped low-priority prediction papers (Chowdhury/Ahsan/Barraclough 2025; Hitar-García et al. 2022; Lafrance & Grewal 2026).
- **[R43]** Shalma et al. (2026), AI Coach for Valorant.
- **[R44]** Pallonetto et al. (2025), robotic esports coaching (Furhat robot).
- **[R45]** Shergadwala & El-Nasr (2021), esports theory-of-mind agents.
- **[R46]** AgentCoach — LLM motor-skill coaching (2026).
- **[R47]** ExInCOACH — RL+LLM game onboarding (2026).
- **[R48]** BounceCoach — basketball dribble LLM coaching (2026).
- **[R49]** D3QN+LLM gameplay-analysis coaching (2025).
- **[R50]** 3D CNN+LLM game coaching (2026).
- **[R51]** Table-tennis multimodal LLM coaching, PLOS ONE (2025).
- **[R52]** Yannakakis & Hallam (2009), player satisfaction modeling review.
- **[R53]** Yannakakis & Hallam (2007), GameFlow enjoyment model.
- **[R54]** Demediuk et al. (2019), MCTS difficulty adjustment vs. player enjoyment, ACM ACSW.

**Synthesis (cross-domain cluster R46–R51):** the "structured-data-in → LLM-feedback-out" pattern is being actively published 2025–2026 across several domains; none target LoL, none use gaming experience as the measured outcome. Adds cross-domain weight to this file's gap framing.

### 21.4 Net effect

Gap claim still not resolved, sharper priority list: **[R37] → [R33] → R04/R05/R06/R08**. Candidate pool now ~54 references (R01–R54). Verification depth, not discovery, is the bottleneck.

## 22. Brawlhalla / fighting-game generalization investigation (S-013, 2026-09-30)

**Trigger:** owner asked whether the coaching model could generalize to Brawlhalla or fighting games in general. **Additive to, does not reopen, D-004.**

### 22.1 Brawlhalla-specific coaching: academic void (confirmed again)

No paper combining "Brawlhalla" with "coaching"/"AI assistant"/"machine learning" found across five search phrasings (`V-SNIP`, absence as the finding). Brawlhalla's public Developer API re-checked live (`V-OFF`): aggregate stats only, no match-level/frame/replay/timeline data. Matches §15's conclusion, now independently re-confirmed.

### 22.2 Fighting-game AI literature: two streams, neither is "coaching" as this thesis defines it

- **Stream A — bot-training/agent-vs-agent** (dominates search results): RL agents that play, not coach. Out of scope.
- **Stream B — player modeling/skill assessment:** [R55] Bakkes et al. (2012) — cross-genre player models don't transfer well, key skeptical counterpoint. [R56] Konečný (2016) — 7-dimension genre-general fighting-game skill model. [R57] Martinez-Arias et al. (2026) — "Live Coaches" liveness/coachness design framework. [R58] Tavares et al. (2025) — domain unconfirmed, needs full read.

### 22.3 The real obstacle is data access, not concept

Melee/Slippi has League-grade structured data; Brawlhalla does not. TheMAGI ([S33], already on record, re-confirmed not duplicated) remains the closest outside prior art — structured replay → LLM → feedback — with no player-experience validation, same gap shape as League's commercial coaches.

### 22.4 Generalization verdict

Generalization is conditional on the target game's data-access layer, not on the coaching concept. A Slippi-equivalent platform fighter could host the same architecture; Brawlhalla itself cannot, for data reasons alone, independent of novelty. **No change to D-004.** New open question OQ-15 (discuss in future-work section?) — not yet answered, non-blocking.

---

## 23. Scope & gap summary as of S-013 (superseded in part by §24 — kept for the record)

This section was the pre-S-014 consolidated summary. **§24 is now the current, final version** — read it first. This section is retained per rule 1 (never delete, mark superseded) because it still holds the full candidate-pool breakdown and priority-read list that §24 references rather than repeats.

### 23.3 What the literature review has and still needs (unchanged by §24, still current)

- **Candidate pool: 58 numbered references (R01–R58)**, organized by theme in §18 (A–F) plus §21/§22 additions. Exceeds the owner's original "~20 papers" target on breadth.
- **Verification depth is the actual bottleneck, not discovery:** only **6 references are `V-FULL`** — [R01], [R02], [R03], [R07], [R11], [R34]. Everything else is `V-ABS`/`V-SEC`/`V-SNIP` and cannot be cited with specific numbers in the thesis text until upgraded.
- **Priority read order (current, per §24.4; attempted and still outstanding per S-015):**
  1. **[R37] Koliçi (2026)** — top priority; attempted S-015, zero search hits, no independent corroboration found.
  2. **[R33] Kim et al. playstyle-coaching** — attempted S-015; author list and full reference-list citation now confirmed via a third source (the scoping review), but the paper's own text remains unreachable from this session (all major hosts 429/403/blocked).
  3. **R04, R05, R06, R08** — Theme B, central to the coaching-gap argument.
  4. **[R35]** (coach-adoption-friction paper) — design-rationale value, not gap-critical.
  5. [R55]–[R58] — lower priority, relevant only to the optional OQ-15 generalization discussion.
- **Formal systematic review still owed (O2, since S-006):** everything to date is search-engine/Scholar-level due diligence, not the documented ACM DL/IEEE Xplore/Scopus pass the proposal's "no novelty claim until then" promise requires.
- **Known tooling constraint, reconfirmed S-015:** this file's non-browser sessions cannot fetch most publisher hosts (429/403/robots/site-blocked, across three separate sessions now — S-010, S-011's access-check, S-015). Full-text reads succeeded only via owner-uploaded PDFs (§20) or a browser/Scholar-connected session (§21, §22). **Whoever does the priority reads should either have browser/Scholar access or ask the owner to upload PDFs for [R37] and [R33] specifically — this is now the single most-repeated blocker in the project's history and the owner should treat it as structural, not a one-off.**

### 23.4 Open items that do NOT block the literature review

OQ-1, OQ-2, OQ-4–OQ-10, OQ-13, OQ-14, OQ-15, OQ-16 — all administrative/owner-decision items, none change what to read next. See §11 for current status of each.

---

## 24. FINAL CONFIRMED SCOPE & GAP — player-experience-centered (S-014, 2026-10-02)

**→ Read this section first.** It is the current, final statement of scope and gap, superseding the hallucination-weighted framing in §5.2 point 2/4, §17 change 1, and §23's earlier emphasis, without deleting any of them (rule 1 — superseded framing stays on record, marked).

**Trigger:** owner confirmed, 2026-10-02: "okay then we are going with league lets solidate the exact scope and gap and our main focus should be on enhancing player experince." This permanently closes D-004 (third independent confirmation — S-009, the §21 merge, and here) and formally locks in the correction raised 2026-09-30 ("my focus is player experince not hallucinations") as D-005.

### 24.1 Final scope

- **Game:** League of Legends. D-004, final.
- **System, end to end:**
  1. **Data layer** — Riot Match-V5 + Timeline API, **post-game only** (§6.5 verdict: live carries policy risk and thinner evidence of benefit).
  2. **Feature layer** — KPI categories already validated in the literature: win-probability signal, map positioning/movement, vision control, standard combat stats ([R01]'s SHAP-ranked predictors as the reference set), rather than inventing new features.
  3. **Compaction layer** — structure-summarize match+timeline data to an LLM-sized input, following [R11] LoL-MDC's method (>97% token reduction demonstrated there).
  4. **Feedback layer** — LLM generates personalized, natural-language, post-game coaching text from the structured input, with an automated grounding/hallucination check as an **engineering QA gate** (§24.3), not a research contribution.
  5. **Evaluation layer** — player study, with-vs-without coaching, within-subjects (per [R03]'s design), measuring **player experience**.
- **Primary outcome (what the thesis is defended on):** gaming experience — enjoyment, frustration, tension, perceived challenge — via validated instruments: IMI, CORGIS, SUS (all used by [R03]/[R21]); GameFlow [R53] as a candidate addition; PENS/GEQ still unsourced (§12).
- **Secondary outcome only:** win-rate, KDA, skill-delta. Reported if measured, but the thesis is not defended on them — [R03] already shows win-rate/KDA can be null while other effects are real, so leading with them would be a weaker claim.

### 24.2 Final gap statement

No published work combines (a) Riot-API-sourced, post-game match/timeline data, (b) LLM-generated, personalized, natural-language coaching feedback, and (c) a measured effect on players' **gaming experience** (enjoyment, frustration, tension, challenge) using validated instruments, with results — including null results — reported.

Evidence, synthesized from the full research trail (§5, §19–§23):
- **Commercial products** (Baron Buff, Hakko AI, Questie AI, LoL Sensei, Scoutr.gg, iTero.gg) ship LLM-based LoL coaching but publish **zero** player-experience evidence.
- **[R03] LeagueBot** — closest academic study measuring experience directly — live, LLM-based, n=33, found **no** enjoyment effect.
- **[R07] Rijnders et al.** — live, player-evaluated (N=13, UEQ) — not LLM-generated, authors explicitly declined to claim statistical validation. **Now cited by name in the proposal (S-015).**
- **[R37] Koliçi (2026)** — closest hit on the exact claimed combination: frustration as primary outcome, found a real reduction — but scoped to one mechanic (itemization), two 1v1 test matches. **Still unread past the other session's secondhand report — top-priority next read. S-015: actively searched for and not found; no independent corroboration exists in this file beyond the original report.**
- **[R33] Kim et al. (2021)** — the paper that triggered the S-010 correction — remains **completely unread**; its citation details (author list, volume/pages) are now fully confirmed via a third-party bibliography (S-015), but not its content.

**Status: gap claim stands, but is not airtight until [R37] and [R33] are read at `V-FULL`.** Stated as the current best verdict per rule 1, not a settled fact. **S-015 update: a genuine attempt was made to close this gap and did not succeed — both papers remain unread, and [R37] now additionally carries a flag that it could not be independently located at all by this session's tools.** This status is unchanged in substance, but the attempt and its outcome are now on record.

### 24.3 The reframing this section locks in (D-005)

Earlier sections (§5.2 point 2/4, §17) define novelty partly around "a measured grounding/hallucination rate" as co-equal with player-experience measurement. **Superseded:** hallucination/grounding checking is necessary engineering hygiene — you cannot ethically run a player-experience study on a coach that fabricates stats — but it is not what the thesis is *about* and not part of the novelty claim. The novelty claim, stated once, plainly:

> **The first post-game, Riot-API-grounded, LLM-generated LoL coaching system whose effect on player experience is measured against validated instruments, with results — positive or null — reported.**

**S-015: this reframing has now been carried into the proposal document itself** (§17a) — it was previously a project-memory-only decision; the formal deliverable now matches it.

### 24.4 What still blocks calling this fully settled

1. **[R37] Koliçi (2026)** and **[R33] Kim et al.** need full-text reads — same tooling blocker as §20.5/§23.3: non-browser sessions here can't fetch most publisher/thesis-repository hosts; needs owner-uploaded PDFs or a browser/Scholar-connected session. **S-015 made a genuine, documented attempt (eight searches for R37, seven fetch attempts for R33) and did not succeed — this is now a three-times-confirmed structural blocker (S-010, S-011 access-check, S-015), not a one-off.**
2. **Proposal docx** — **done, S-015.** Gap paragraph, G3, G4 now carry the player-experience-first wording from §24.2–24.3; [R07]-by-name citation added as reference [21].
3. **Formal systematic review (O2)**, owed since S-006, still not done.
4. **Overleaf template** — **access now obtained and the template scanned, S-027 (§27); OQ-16 resolved. Remaining: OQ-19 (AI declaration, path fix, chapter plan).** Earlier text: **blocker, S-015 (OQ-16).** Owner asked to start this work but no Overleaf access (link or export) has been shared with this session yet.
5. **OQ-14** (owner's remaining Scholar finds) and **OQ-15** (fighting-game generalizability in future work) remain open, non-blocking.

**Next concrete step:** (a) owner to share Overleaf access (link or Source-export zip) so that work can start; (b) owner to upload PDFs for [R37] and [R33], or confirm whether a browser/Scholar-connected session exists anywhere that could fetch them — three sessions in a row have now hit the same wall on non-browser fetching of academic publisher hosts.

---

## 25. Riot API chat/ping check and dataset-readiness accounting (S-017, 2026-10-07)

**→ See §6.6 (chat/ping) and §6.7 (dataset readiness) for the full detail; this entry is the pointer for anyone scanning the session log.** Owner asked two direct checks: (1) does the API key/API expose player chat messages or pings — answer: **no, confirmed against live docs, new source [S37]**; (2) what datasets exist and are ready to use for League — answer: **none first-party; only two third-party published datasets are on record (behind [R01]/[R02]), neither obtained; O2 "Dataset v1" remains a planned, not-yet-executed objective.** Neither answer changes any existing decision (D-001–D-006) or reopens any closed item. Both answers close out long-standing, previously-unchecked gaps in this file's own records — §6.2/§6.3/§6.5 had never explicitly confirmed chat/ping absence, and §7/§9's "dataset" status had never been stated this plainly in one place before.

---

## 26. Dataset acquisition — concrete plan and a new structural finding (S-018, 2026-10-07)

**→ See the S-018 session-log entry in §4 for full method and detail; this is the pointer section.** Owner asked directly how the dataset will actually be obtained. Tested (not assumed) this session: this sandbox's shell is blocked from reaching **both** Zenodo and Riot's API (`CONNECT tunnel failed, 403`, same failure shape for both hosts) while GitHub is reachable — confirming the system's documented allowlist behavior empirically rather than taking it on faith. `WebFetch` (a separate tool) *can* read the Zenodo record page and confirmed its real file manifest (5 CSVs, 45.5 MB, PET 20/40/60/80/100%) but cannot bulk-download binaries.

**New structural fact, not previously stated this plainly:** a valid Riot API key would **not** let this chat session call the Riot API — the block is this sandbox's own network allowlist, unrelated to authentication. The same is true for downloading the Zenodo archive. **Both tracks below require the owner's own machine or browser; neither can be completed by this session acting alone**, with or without a linked computer (none is linked this session).

**Track 1 (fast, third-party, today):** owner downloads [R02]'s 5 CSVs from Zenodo (zenodo.org/records/8303397, public, no application) and uploads them here. Usable now for O3 baseline work; **not** sufficient for O4 (needs full Match-V5+Timeline, which this dataset doesn't have — only PET-checkpoint aggregates).

**Track 2 (first-party, matches the actual design, slower):** owner gets a dev key → runs `riot_api_probe.py` **locally, on their own machine** → pastes back `probe_report.md` (first `V-OBS` data) → applies for a Personal key in parallel (up to 3 weeks review, [S17]) → once granted, runs the full collector (league-v4 → account-v1 → match-v5 ids → match-v5 detail+timeline) from their own machine, at the already-calculated throughput of ~25 matches/min (`V-CALC`, §7; 20,000 matches ≈ 13.3h).

**Not yet actioned (flagged, not started, per rule 1):** contacting [R01]'s authors for their "available on request" dataset — a third, slower option, not requested by the owner.

---

## 27. Overleaf thesis template — full scan and editing guide (S-027, 2026-10-13)

**Purpose:** give any session (including one that has no browser of its own) the complete, verified picture of the owner's Overleaf thesis project so it can be edited correctly. **This resolves OQ-16 (Overleaf access).** Everything below was read directly from the live editor in the owner's signed-in Chrome via Claude-in-Chrome on 2026-10-13 — verification tag `V-OVL` (new, see §2). **Nothing in the Overleaf project was modified by this scan** (only file-tree clicks and read-only reads).

> **Before editing anything, re-read the live file.** The source blocks in §27.5 are a snapshot from 2026-10-13; the owner or another session may have changed the project since. Treat §27.5 as a map of what exists, not as text to paste back.

### 27.1 Which project, and how to reach it

| Item | Value |
|---|---|
| Overleaf project title | `[Template] Bachelor Thesis (3)` |
| URL | https://www.overleaf.com/project/6aae8a940840f40b3eb09e09 |
| Document class / template | `book`, 12pt, A4; German International University (GIU) bachelor-thesis template (GIU logo + "German International University" on the title page) |
| Compiled output at scan time | 18 pages (viewer showed "1 / 18"); title page rendered with the correct title, author and both supervisors |
| Access that worked | **Claude-in-Chrome** driving the owner's own signed-in Chrome tab on the project page. No share link or zip export was needed. A session without browser tools cannot edit this project; it would need the owner to paste edits or upload a Source zip. |
| What this project is **not** | It is the empty thesis *template*. It contains **no proposal text, no literature review and no thesis content** — only the title-page fields plus placeholder chapters. The "Overleaf drifted from the proposal docx" finding in S-016 was about text the owner pasted from somewhere else; **that text's source was not located in this project** (S-016's claim is unaffected, just not re-checked here). |

### 27.2 File tree (9 source files + 1 image)

```
bachelor.tex            ← main file; preamble, macros, \include chain
title_page.tex          ← cover page (printed twice), certification statement
acknowledgments.tex     ← placeholder ("Text")
abstract.tex            ← placeholder ("Abstact" — typo in the template)
sections/
    introduction.tex    ← sample text demonstrating \section, \ac, \cite, \ref
    background.tex      ← placeholder ("Background")
    conclusion.tex      ← placeholder ("Conclusion")
appendix.tex            ← acronym list (\acro entries) + list of figures
references.bib          ← two sample entries (citeKey1, citeKey2)
figures/
    giu_logo.png        ← used by the title page
```

**Build order (from `bachelor.tex`):** title page → acknowledgments → abstract → table of contents → `sections/introduction` → `sections/background` → *(`% add more chapters here` marker)* → `sections/conclusion` → appendix → `\bibliographystyle{plain}` + `\bibliography{references}`. Roman page numbers up to the table of contents, Arabic afterwards. Chapters are pulled in with `\include{...}` (so each starts on a new page; no `.tex` extension in the argument).

### 27.3 Fields that are filled vs. still placeholders (all in `bachelor.tex` unless noted)

| Macro / field | Current value at scan | State |
|---|---|---|
| `\titleOfThesisOne` | `Enhancing Gaming Experience Through AI Coaching` | **Filled** (S-012 session, owner-approved) |
| `\authorOfThesis` | `Abdelrhman Shady` | **Filled** |
| `\supervisorOne` | `dr Amal Abdelkarim` | **Filled** — note the template's `dr ` prefix; whether it is the correct title is unverified (OQ-1) |
| `\supervisorTwo` | `dr Youmna` | **Filled** — same caveat; **surname not given anywhere in the project** (OQ-1) |
| `\supervisorThree` | *(empty)* | Intentionally empty (owner named two supervisors). It still prints as a blank line on the title page. |
| `\submissionDay` / `\submissionMonth` / `\submissionYear` | `XX` / `July` / `20XX` | **Placeholders** — real date depends on the GIU calendar (OQ-1) |
| `\typeOfThesis` | `Bachelor Thesis` | Filled (template default) |
| Faculty line (`title_page.tex`) | `xxx Faculty` | **Placeholder** — faculty name not recorded anywhere in this file |
| `abstract.tex`, `acknowledgments.tex`, `background.tex`, `conclusion.tex` | one-word placeholders | **Empty** |
| `sections/introduction.tex` | template demo text (`Section Name`, `Another Section`) | **Sample content to replace** |
| `references.bib` | Campbell 1954 (`citeKey1`), Wenkang 2004 (`citeKey2`) | **Sample entries to replace** |
| `appendix.tex` acronyms | `AC`, `AC2` (dummy) | **Sample entries to replace** |

### 27.4 Observations an editing session must know (all `V-OVL`; none was changed)

1. **Image path mismatch.** The helper macros `\includefig` / `\includefigWSC` (and the `.eps` variants) load images from `images/<name>`, but the project has **no `images/` folder** — only `figures/` (which the title page uses directly as `figures/giu_logo.png`). The first figure added through `\includefig` will fail to compile unless an `images/` folder is created or the macro path is changed to `figures/`. Not yet decided which (OQ-19).
2. **Stray characters in `references.bib`.** The file begins `bi@book{citeKey1,` — two stray letters (`bi`) before the first `@`. BibTeX ignores text outside entries, so this is probably harmless, but it is untidy. It was present when first read; the scan only clicked and read, so this scan did not introduce it. Origin unknown.
3. **Paragraph spacing:** the *active* setting is `\setlength\parskip{.5\baselineskip plus .2\baselineskip minus .4\baselineskip}`. Two alternatives sit above/below it as comments; one of the commented lines contains `\@minus ..1\baselineskip` (double dot), harmless because it is commented out.
4. **`abstract.tex` placeholder says "Abstact"** (typo in the template, not in our text).
5. **Title page is emitted twice** (`\titlePage`, a blank page, `\titlePage` again) followed by a one-page certification statement. This is how the template is built; do not "fix" it without asking.
6. **Hard-coded PDF metadata:** `\pdfinfo` carries `CreationDate (D:20090707085533)` and an empty `Keywords ()` — cosmetic template leftovers; Title/Author are wired to the macros.
7. **Acronyms:** package `acronym` with `printonlyused`; acronyms are defined in `appendix.tex` inside an `acronym` environment (`\acro{key}[SHORT]{Long form}`) and used in text with `\ac{key}` (first use expands), `\acf{key}` (full form). The appendix also adds "List of Abbreviations" and "List of Figures" to the table of contents; the "List of Tables" lines are commented out.
8. **Bibliography:** `\bibliographystyle{plain}` — numeric citations `[n]`, alphabetical by author. Our registry IDs are `[R..]`/`[S..]`; **PROPOSED convention (owner to confirm): use the registry ID itself as the BibTeX key** (`R01`, `R37`, `S03` …) so every in-text `\cite{R37}` traces one-to-one to this file's registry (rule 3). Not applied yet.
9. **Packages loaded:** fullpage[headings], setspace, graphicx, float, subfig, array, multirow, booktabs, appendix, hyperref (black links, blue citations), acronym, algorithmic, algorithm, ifpdf. `geometry`, `fancyhdr`, `xtab`, `graphics` are commented out. `subfig`, `algorithmic`/`algorithm` are available if the thesis needs sub-figures or pseudocode.

### 27.5 Verbatim source snapshot (2026-10-13) — for orientation only, re-read live before editing

**`bachelor.tex`** (2,486 characters at scan):
```latex
\documentclass[12pt, a4paper]{book}%, oneside

\usepackage[headings]{fullpage}
\usepackage{setspace}

% \usepackage[top=1.5cm,right=1.5cm,bottom=1.5cm,left=1.5cm]{geometry}
% \usepackage{fancyhdr}
% \setlength{\headheight}{20pt} 
% \usepackage{graphics}
\usepackage{graphicx}
\usepackage{float}
\usepackage{subfig}
\usepackage{array}
% \usepackage{xtab}
\usepackage{multirow}
\usepackage{booktabs}
\usepackage{appendix}
\usepackage[pdfborder={0 0 0}, colorlinks=true, linkcolor=black, citecolor=blue]{hyperref}
\usepackage[printonlyused]{acronym}
\usepackage{algorithmic}
\usepackage{algorithm}
\usepackage{ifpdf}
% \setlength{\parindent}{0pt}

\newcommand{\submissionDay}{XX}
\newcommand{\submissionMonth}{July}
\newcommand{\submissionYear}{20XX}
\newcommand{\submissionDate}{\submissionDay~\submissionMonth,~\submissionYear}
\newcommand{\typeOfThesis}{Bachelor Thesis}

\newcommand{\titleOfThesisOne}{Enhancing Gaming Experience Through AI Coaching}

\newcommand{\authorOfThesis}{Abdelrhman Shady}
\newcommand{\supervisorOne}{dr Amal Abdelkarim}
\newcommand{\supervisorTwo}{dr Youmna}
\newcommand{\supervisorThree}{}

\newcommand{\includefig}[4]{
    \begin{figure}[ht]
     \centering
      \includegraphics[width=#1\textwidth]{images/#2}
      \caption{#3}
      \label{#4}
    \end{figure}
}

\newcommand{\includefigWSC}[5]{
    \begin{figure}[ht]
     \centering
      \includegraphics[width=#1\textwidth]{images/#2}
      \caption[#3]{#4}
      \label{#5}
    \end{figure}
}

\newcommand{\includeeps}[4]{
\includefig{#1}{#2.eps}{#3}{#4}
}

\newcommand{\includeepsWSC}[5]{
\includefigWSC{#1}{#2.eps}{#3}{#4}{#5}
}


\ifpdf
\pdfinfo {
	/Author (\authorOfThesis)
	/Title (\titleOfThesisOne)
	/Subject (\typeOfThesis)
	/Keywords ()
	/CreationDate (D:20090707085533)
}
\fi

\begin{document}
% \overfullrule=5pt
\pagestyle{plain}
\pagenumbering{Roman}

\include{title_page}

\include{acknowledgments}

\include{abstract}
\tableofcontents
% \addcontentsline{toc}{chapter}{Contents}
\clearpage 

\pagestyle{headings}
\pagenumbering{arabic}

% \setlength\parskip{15pt}
\setlength\parskip{.5\baselineskip plus .2\baselineskip
	minus .4\baselineskip}
% \setlength\parskip{.5\baselineskip \@plus .1\baselineskip \@minus ..1\baselineskip}


\include{sections/introduction}
\include{sections/background}

% add more chapters here

\include{sections/conclusion}
\include{appendix}


\bibliographystyle{plain}
\bibliography{references}
\addcontentsline{toc}{chapter}{References}

\end{document}
```

**`title_page.tex`** (1,592 characters):
```latex
\newcommand{\titlePage}{

\thispagestyle{empty}
\begin{center}
	\includegraphics[width=3.5cm]{figures/giu_logo.png}\\[2mm]
	\textbf{German International University}\\[2mm]
		\textbf{xxx Faculty}\\[1mm]

	
	\vspace{2cm}
	\doublespacing
	{\Huge \textbf{\titleOfThesisOne}}\\
	\singlespacing
	\vspace{2cm}
	{\large \textbf{\typeOfThesis}}\\
	
	\vfill
	\parbox{1cm}{
  		\begin{large}
    			\begin{tabbing}
       			Author: \hspace{2cm}  
        			\=\authorOfThesis\\[2mm]
      			Supervisors: 
        			\>\supervisorOne\\[2mm]
				\>\supervisorTwo\\[2mm]
				\>\supervisorThree\\[2mm]
      			Submission Date: 
        			\>\submissionDate\\
    			\end{tabbing}
  		\end{large}
	}\\
\end{center}
\clearpage
}
%++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
\titlePage
\thispagestyle{empty}\ \clearpage
\titlePage
%++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
\thispagestyle{empty}
This is to certify that:
\begin{itemize}
\item[(i)] the thesis comprises only my original work toward the Bachelor Degree
\item[(ii)] due acknowledgement has been made in the text to all other material used
\item[(iii)] Artificial intelligence tools were used exclusively for language refinement and presentation purposes. No AI tools were used to generate research ideas, methodology, results, analysis, or conclusions. The author remains fully responsible for all content of this thesis 
\end{itemize}

\vspace{2cm}
\begin{flushright}
\rule[0mm]{6cm}{0.2mm}\\
\authorOfThesis\\
\submissionDay~\submissionMonth,~\submissionYear\\
\end{flushright}
\clearpage
```

**`abstract.tex`:**
```latex
\chapter*{Abstract}
% \addcontentsline{toc}{chapter}{Abstract}
\label{chap:abstract}
Abstact
```

**`acknowledgments.tex`:**
```latex
\chapter*{Acknowledgments}
\addcontentsline{toc}{chapter}{Acknowledgments}
\label{chap:ack}
Text
```

**`sections/introduction.tex`:**
```latex
\chapter{Introduction}
\label{chap:intro}

\section{Section Name} \label{sec:s1}
Some sample text with an \ac{ac}, some citation \cite{citeKey1}, and some more \ac{ac2}.

\section{Another Section}
Reference to Section \ref{sec:s1}, and reuse of \ac{ac} nad \ac{ac2} with also full use of \acf{ac2}.
```

**`sections/background.tex`:**
```latex
\chapter{Background}\label{chap:background}
  Background
```

**`sections/conclusion.tex`:**
```latex
\chapter{Conclusion}\label{chap:concl}

Conclusion
```

**`appendix.tex`:**
```latex
\appendix
\renewcommand{\appendixtocname}{Appendix}
\renewcommand{\appendixpagename}{\appendixtocname}
\addappheadtotoc
\setboolean{@twoside}{false}
\appendixpage

\chapter{Lists}
\addcontentsline{toc}{section}{List of Abbreviations}
\begin{acronym}[\hspace{3cm}]
  \acro{ac}[AC]{Acronym Without Citation}
  \acro{ac2}[AC2]{Acronym With Citation \cite{citeKey2}}
\end{acronym}
\clearpage
\listoffigures
\addcontentsline{toc}{section}{List of Figures}
% \listoftables
% \addcontentsline{toc}{section}{List of Tables}
```

**`references.bib`** (336 characters — note the stray `bi` on the first line, §27.4 item 2):
```bibtex
bi@book{citeKey1,
  title={{Form and style in thesis writing}},
  author={Campbell, W.G.},
  year={1954},
  publisher={Houghton Mifflin}
}

@article{citeKey2,
  title={{An analysis of the current state of English majors' BA thesis writing [J]}},
  author={Wenkang, S.},
  journal={Foreign Language World},
  volume={3},
  year={2004}
}
```

*(Whitespace such as trailing spaces and tab/space mixes may differ from the live files, so this is a reading aid, not a byte-exact copy. **Check performed:** each block above was compared with the live editor content after stripping all whitespace (FNV-1a hash + length); all 9 files matched. A first draft of `bachelor.tex` had dropped two comment/spacing lines and was corrected after this check.)*

### 27.6 How to read and edit this project from a browser session (what was actually done)

**Reading (verified 2026-10-13):**
1. Open the project URL in the Claude-in-Chrome tab. File-tree entries are `[role=treeitem]` nodes; folders (`figures`, `sections`) must be expanded by clicking before their files show.
2. Click a file in the tree to open it, wait ~1.5 s, then read the whole source with the JS tool: `document.querySelector('.cm-content').cmView.view.state.doc.toString()`.
3. **The JS tool truncates long output at roughly 1,000–1,500 characters** (it prints `[TRUNCATED]`). Store the string in a window variable and print it in slices (`window.__x.slice(a, b)`); check the reported `length` against the sum of the slices.
4. The visible-text tools (`get_page_text`) only see the lines currently rendered by the editor, not the whole file — use the CodeMirror route above.

**Editing (verified method from S-012, title-page fields):** click the target line in the editor, select the text with Home/End and shift+Home, type the replacement, then press `ctrl+Enter` to recompile and **check the rendered PDF**. Not tested this session: programmatic edits through the CodeMirror view's `dispatch`; if tried, verify the compiled PDF afterwards as with any other edit. **Always re-read the changed region after typing** — editors can auto-insert closing braces, and an unbalanced `{` breaks the whole compile.

**Safety:** Overleaf has a **History** button (top bar) that keeps earlier versions; look there before and after any large edit. Make one change at a time and recompile after each, so a compile error points at one edit.

### 27.7 Constraints that apply to whoever edits (decisions already made, plus one that needs the owner)

- **Rules §1 apply to thesis text, not just to this file.** Every factual or numeric claim written into a `.tex` chapter must come from a source at an adequate verification level (rule 2) and carry its citation (rule 3). Our own design choices are labelled as proposals, never as findings. **No results exist yet** (Status line, top of file) — the Results/Evaluation chapters must stay empty or clearly marked as planned until data exists.
- **Do not change the title-page fields, the certification statement, or the submission date without the owner's explicit say.** `\supervisorThree` stays empty.
- **Open item — the AI-use declaration (OQ-19).** `title_page.tex` item (iii) certifies that *"Artificial intelligence tools were used exclusively for language refinement and presentation purposes. No AI tools were used to generate research ideas, methodology, results, analysis, or conclusions."* This sits in the owner's own thesis, and it **limits what an AI session may write into the chapters** (anything beyond wording and presentation of the owner's own content would contradict the signed statement), while the owner's thesis itself is *about* an AI coaching system built with AI help. Which of these applies is the owner's decision and has not been made: (a) keep the declaration and have sessions limit themselves to language refinement/formatting/LaTeX mechanics of text the owner supplies; or (b) the owner rewrites the declaration to describe the real AI use (this is also a GIU/supervisor matter, not only ours). **Until the owner answers, an editing session should not draft substantive chapter content into Overleaf**; it can safely do the mechanical items in §27.8 (1–4) and prepare text outside Overleaf for the owner's review.

### 27.8 Safe mechanical work available now vs. work that needs a decision

**Mechanical, low-risk (no new claims; do on request):** (1) create the `images/` folder or point `\includefig` at `figures/` (OQ-19 sub-point 1); (2) remove the stray `bi` in `references.bib`; (3) replace the two sample `.bib` entries with real ones using registry-ID keys (only entries whose full citation is in §14; **do not add [R37]/[R33]-style entries beyond what §14 records**); (4) replace sample acronyms/introduction demo text with empty structured headings once the owner confirms the chapter plan.

**Needs an owner decision first:** the chapter plan (PROPOSED mapping, not decided: Introduction ← proposal §1 problem/gap/RQs and §24; Background ← literature §5/§18/§24 plus Riot API and policy facts §6; further chapters ← system design §8/§24.1, evaluation design §9 O5; Results ← empty until data exists; Conclusion ← empty); the AI-declaration question above; the real submission date, faculty name and supervisors' titles (OQ-1); whether the thesis scope follows D-007's four parts (OQ-17) — the Introduction/Background should not be written until that is settled.

**New open questions from this scan:** **OQ-19** — (a) AI-declaration handling (§27.7); (b) `images/` vs `figures/` path fix (§27.4 item 1); (c) approve the chapter plan and the registry-ID BibTeX-key convention (§27.4 item 8, §27.8). Not yet answered by the owner.

**Not done this session:** compiling or testing any change (nothing was changed); reading the Overleaf compile log for warnings (not opened); checking the project's History for earlier versions; locating the source of the text pasted in S-016.

---

## 28. Player experience (PX) — how it is enhanced and how it is measured: Google Scholar literature review (S-028, 2026-10-13)

**Why this section exists.** Owner request, 2026-10-13: *"using google scholar run a litreture review on how to enhance player experience in games and how its measured and add that to the claude md as welll."* This implements D-007 item 4 and supports the primary outcome (D-005: player experience) and objective O5 (§9). It is a **scoped literature review, not the formal O2 systematic review** (no database protocol, no inclusion/exclusion criteria, no dual screening).

### 28.1 Method, and exactly how far each fact was verified

- **Search:** 19 Google Scholar queries run through the owner's signed-in Chrome (first results page, up to 10 hits each), harvested in-page and read as title / authors / year / venue / "cited by" / snippet. Eleven queries on **measurement** (m1–m11) and eight on **enhancement** (e1–e8). Query strings are in §28.7. **e8 ("AI assistant frustration novice players competitive games") returned 0 results** — no evidence is claimed from it. Scholar "cited by" counts are a **2026-10-13 snapshot** and only a rough prominence signal.
- **Reading:** after the Scholar pass, abstracts / repository records / PDFs of the ~20 most relevant sources were opened with the fetch tool. Levels used (§2 plus two refinements for this section):
  - `V-ABS` — abstract or repository record read this session (via the fetch tool, which returns a model-written summary; counts, N and p-values quoted below are exactly as that summary reported them).
  - `V-FULL†` — the paper's PDF was fetched, but through the same summariser. Numbers marked † should be **re-checked against the PDF before they enter the thesis text**.
  - `V-SNIP` — appears only as a Scholar listing (title, authors, year, venue, cited-by, snippet). **Existence and bibliographic identity only; nothing about its findings is claimed.** Scholar truncates some titles and venues; truncation is marked "…".
- **Not read (so nothing is claimed about their content):** the abstract/body of Law et al. 2018 (GEQ), Johnson et al. 2018 (PENS+GEQ), Sweetser & Wyeth 2005 (GameFlow), the DDA reviews, Choong 2024/2025 beyond what is already in [R26], Emmerich et al. 2018, the toxicity papers, Mandryk 2006, and all other `V-SNIP` entries in §14.
- **Fetch problems this session:** the Springer/ACM pages for Law 2018 gave bibliographic data only (abstract absent; ACM DL fetch errored); two UWaterloo pages were bot-check (Anubis) pages; Crossref returned HTTP 429 and was not retried. The Law 2018 abstract should be read from the open-access PDF (DOI 10.1145/3242671.3242683) or its PsyArXiv preprint.
- **Acronym trap:** **GEQ** is used for two different instruments — the **Game Experience Questionnaire** (Poels, de Kort & IJsselsteijn; used by [R37] Koliçi) and the **Game Engagement Questionnaire** (Brockmyer et al. 2009, [R74]; compared with PENS and IEQ in [R73]). Always write the full name.

### 28.2 How player experience is measured — instruments

| Instrument | What it measures | What was actually read | Level | Fit for our O5 (our reasoning — PROPOSED) |
|---|---|---|---|---|
| **IMI** (Intrinsic Motivation Inventory), 12-item form | interest/enjoyment, pressure/tension | used by [R03] in LoL (enjoyment, tension) — `V-FULL` for *use*; the IMI primary source was **not read this session** | use `V-FULL`; psychometrics unverified | Same game and same subscales as the closest study → direct comparability. Keep. |
| **CORGIS** [R21] | cognitive / performative / decision-making (/ emotional) challenge | [R21] abstract (S-003); [R03] used 3 of 4 subscales, dropped *emotional* as irrelevant | `V-ABS` / `V-FULL` for use | Keep for comparability; measures *challenge*, not enjoyment. |
| **SUS** | perceived usability | [R03] (mean 76.7), [R37] (mean 68, SD 18.5) | `V-FULL` | Usability of the coach, not PX. Keep as a secondary. |
| **GEQ — Game Experience Questionnaire** [R62][R63] | full subscale list **not re-verified this session**; [R37] used four subscales: negative affect, competence, immersion, challenge (5-point) | used by [R37] (negative affect 2.4→2.0, N = 54, §4 S-022). [R60]: N = 447, two games, PENS + GEQ — **PENS factor structure consistent and invariant across games; GEQ showed weaknesses meeting the same consistency/invariance requirements.** [R59] Law, Brühlmann & Mekler 2018 is a *systematic review and validation* with "implications for citation and reporting practice" — **abstract not read; its findings are unknown to us.** [R61] Johnson, Gardner & Perry 2018 validates PENS and GEQ — listing only. [R103] Arabic GEQ validation (JMIR Formative 2023) — listing only. | [R60] `V-ABS`; others `V-SNIP` | Gives direct comparability with [R37], but the psychometric concern in [R60] means the GEQ should not be the sole instrument; read [R59] first. |
| **PENS** (Player Experience of Need Satisfaction) [R22][R61] | in-game autonomy and competence (further subscales not verified this session) | [R22] (S-003 abstract): perceived autonomy and competence are associated with enjoyment; [R60]: PENS factor structure stable across two games (N = 447); [R73]: IEQ, Game Engagement Questionnaire and PENS show "considerable convergence" in a 270-response survey | `V-ABS` | Good theory fit with an encouragement/non-dictation design (autonomy, competence). |
| **PXI** — Player Experience Inventory [R64] | 10 constructs × 3 items = 30 items. Functional: Ease of Control, Challenge, Progress Feedback, Goals & Rules, Audiovisual Appeal. Psychosocial: Meaning, Mastery, Immersion, Autonomy, Curiosity | Means-End-theory scale; 64 experts over two iterations; validation across several studies (summary reports 529 participants combined). Combined-data fit CFI = .956, RMSEA = .045†; composite reliability ≥ .70 for all reported constructs†; AVE ≥ .50 except Ease of Control (.462)†; configural invariance held, metric invariance did not when immediate-recall data were included†; functional consequences predicted enjoyment (b = 0.791), partly mediated by psychosocial consequences†. Authors' limits: predominantly young adult male samples; criterion validity relied on other self-report scales. | `V-FULL†` | Broad, theory-based, now with independent validation ([R66] listing) and an 11-item short form ([R65] miniPXI). Strong candidate for a post-session PX profile. |
| **BANGS** — Basic Needs in Games Scale [R69] | satisfaction **and frustration** of autonomy, competence, relatedness (six subscales) | Five studies, 1,246 unique participants; results "supported the theorized structure" with discriminant/convergent/criterion validity and measurement invariance across single and multiple sessions; **lower reliability for autonomy frustration; relatedness satisfaction unexpectedly not correlated with relatedness frustration**. | `V-ABS` | Only instrument found that measures *frustration* as a first-class construct on the SDT needs, matches our "frustration / non-dictation" concerns and works across repeated sessions. Newest (2024) → little independent replication yet. |
| **GUESS / GUESS-18** [R67][R68] | 9 factors: Usability/Playability, Narratives, Play Engrossment, Enjoyment, Creative Freedom, Audio Aesthetics, Personal Gratification, Social Connectivity, Visual Aesthetics | [R67]: EFA N = 629, CFA N = 729, based on >450 game titles; item count / reliabilities not obtained. [R68] 18-item short form — listing only. | [R67] `V-ABS`; [R68] `V-SNIP` | Most subscales (audio, visual, narrative, creative freedom) are irrelevant to a *coaching overlay*; low fit. |
| **GameFlow** [R70] | enjoyment heuristics/criteria | Scholar lists the original (2005, cited by 3,969), a 2012 revisit with detailed heuristics and a 2020 "15 years" paper. **Whether it is a questionnaire or an evaluation heuristic set was not confirmed.** | `V-SNIP` | Unclear; do not cite as an instrument until read. |
| **Game Engagement Questionnaire** [R74] | engagement (absorption, flow, presence, immersion) | Scholar listing (cited by 1,592); venue truncated "Journal of experimenta…". | `V-SNIP` | Not Game *Experience* Questionnaire — see acronym trap. |
| **UEQ** | pragmatic/hedonic UX | used by [R07] (N = 13, authors declined significance testing) | `V-FULL` for use | Product UX, not game PX. |

**Measurement-methods reviews and the objective/behavioural side**

- **[R71] Mekler, Bopp, Tuch & Opwis (2014), CHI** `V-ABS`: systematic review of **87 quantitative studies** on game enjoyment; asks how enjoyment is operationalised and measured and how it relates to flow, presence, immersion. Their reading: enjoyment is the positive cognitive and affective appraisal of a game, may depend partly on need/value support, is "distinct from flow" (it can occur without challenge or cognitive involvement) and may be best seen as the *valence* of PX. *(Scholar's snippet for the same paper reports 17 studies evaluating a particular game and 15 developing/comparing assessment methods — `V-SNIP`; the two descriptions were not reconciled.)*
- **[R72] Caroux & Pujol (IJHCI; online 28 May 2023 per the HAL/lab record, listed by Scholar as 2024)** `V-ABS`: review + meta-analysis of which **design choices affect enjoyment**. Among the design factors tested, **only the presence of background music had a significant effect on enjoyment; difficulty and control mode, although studied more often, did not.** Multiplayer features were studied less. They recommend **standardised enjoyment scales, multidimensional measures and physiological measures**. Study/participant counts and effect sizes were **not** available on the page read.
- **[R75] Rashed, Shirmohammadi, Amer & Hefeeda (2025), ACM TOMM 21(7)** `V-ABS`: review of **player-engagement estimation** — engagement as cognitive, emotional and behavioural; a taxonomy of modalities (**physiological signals, observable behaviours, gameplay data**), ground-truth establishment and modelling methods; named challenges: representative subjective studies and reliable ground truth.
- Further measurement leads, `V-SNIP` only: Mandryk, Inkpen & Calvert (2006) *Using psychophysiological techniques to measure user experience with entertainment technologies* (*Behaviour & Information Technology*, cited by 778) [R76]; Siqueira et al. (2023) automated PX estimation from psychophysiological data [R104]; Nacke (2015) games user research & physiological evaluation [R105]; Wiemeyer et al. (2016) *Player experience* chapter [R106]; Aung (2022) non-disruptive measurement of immersive PX, White Rose thesis [R107]; McAllister et al. (2013) game & player metrics [R108]; frustration modelling — Wolterink & Bakkes (2021) explainable prediction of player frustration [R98], Melhárt et al. (2018) model of mediating frustration [R99]; assessment reviews — Gris (2021) game-based-learning assessment measures [R100], Perttula et al. (2017) flow in GBL [R101], Schaffer & Fang (2019) digital game enjoyment review [R102] *(author list of the last not confirmed)*.

**What the measurement literature supports, in one paragraph (our synthesis, not a finding).** There is no single agreed instrument: the sources we read are validation studies of different questionnaires built on different theories (needs/SDT, means-end, satisfaction factors) and two reviews ([R71], [R72]) that call for clearer operationalisation and standardised/multidimensional measurement. PENS looked structurally stable across two games ([R60]); the GEQ looked less so ([R60]); PXI and BANGS are newer, theory-grounded and report acceptable fit and reliability in their own abstracts but have less independent replication on record in what we read ([R66] is such a replication but only as a listing). Behavioural and physiological estimation exists ([R75]) but needs ground-truth subjective data to be interpretable — so questionnaires remain the primary measure for a bachelor-scale study.

### 28.3 How player experience can be enhanced — what the evidence says

**A. AI companions / assistance during play**
- **[R03] LeagueBot (LoL, voice LLM, N = 33 novices, within-subjects)** `V-FULL` — already in §5.1; re-confirmed this session: cognitive challenge 4.58 vs 5.26 (p = .002, d = 0.58), performative challenge 5.50 vs 6.08 (p = .003, d = 0.56), **tension 3.61 vs 4.08 (p = .043, d = 0.37), enjoyment 5.21 vs 5.13 (p = .724, d = −0.06)**; win rate / KDA / game time n.s.; qualitative "positive feedback and encouragement" theme 48 %, companionship 39 %, anxiety relief 30 %; SUS 76.7; limits: single short session, one game. The system answered on demand; proactive speech was switched off after the pilot.
- **[R80] Zhang, Zhao & Simeone (2026), arXiv:2609.13727** `V-ABS`: VR puzzle game with an AI companion in four modes (none / command-based / discussion-based / autonomous play), within-subjects, **N = 24**. AI assistance reduced workload; **autonomous play gave the lowest workload but substantially reduced challenge, autonomy, immersion and enjoyment**; players judged companions as tool / teammate / integrated character; four player types with different expectations. *Relevance (our reading):* help that takes over play erodes the experience — consistent with [R26] (players want control over AI support) and with Riot's "highlight, don't dictate" rule (§6.4). Different game (VR puzzle), small N.
- **[R81] Fu, Zhang, Li & Jiang (2026), *Information Technology & People*, doi:10.1108/itp-09-2025-1365** `V-ABS`: 20 interviews + survey with **326 valid responses** on AI-powered NPCs in virtual-world games; four affordances (interactivity, emotional support, aesthetics, narrative); interactivity and emotional support drive social identification, aesthetics and narrative drive game identification; both feed **subjective well-being**. Virtual-world (non-competitive) games; survey/self-report, correlational model.
- Leads, `V-SNIP`: Emmerich et al. (2018) *I'm glad you are on my side: How to design compelling game companions* (CHI PLAY, cited by 84) [R82]; Pretty et al. (2024) personalised NPC companion design [R109]; Khan et al. (2024) AI chatbots in gaming survey [R110]; Wei et al. (2026) F.A.C.U.L. language-based AI companions (AAAI) [R111].

**B. Onboarding / tutoring**
- [R26] Choong et al. (CHI 2025, n = 20, `V-ABS`, §5.3): players want control, choice of support level, transparency. Companion papers `V-SNIP`: Choong et al. (2024) *Using AI-supported onboarding systems in video games to improve player experience* [R86]; Czerwonka (2022) *The impact of tutorial design on the novice gaming experience* [R87]; ExInCOACH [R47] (Hua et al. 2026, *Information Fusion*, listing).

**C. Difficulty adaptation (DDA)**
- Several reviews exist, all `V-SNIP`: Zohaib (2018, *Adv. Hum.-Comput. Interact.*, cited by 457) [R83]; Mortazavi, Moradi & Vahabie (2024, *Multimed. Tools Appl.*) [R84]; Paraschos & Koulouriotis (2023, *IJHCI*) [R85]; also Seyderhelm (2021), Lopes (2022), Fisher (2025) (listing only). **We did not read what they conclude about enjoyment.** Note the counter-signal in [R72]: in a meta-analysis, game *difficulty* showed **no** significant effect on enjoyment. So "adaptive difficulty improves enjoyment" must not be asserted from this review. DDA is also not what our coach does (it changes advice, not game difficulty) — relevance is as a PX-design analogue only.

**D. Need satisfaction (SDT) as the design mechanism**
- **[R77] Peng, Lin, Pfeiffer & Winn (2012), *Media Psychology*** `V-ABS`: 2 × 2 experiment (autonomy-supportive features on/off × competence-supportive features on/off) in an exergame. Manipulated features produced the corresponding need satisfaction; both had main effects on most motivation/engagement outcomes (enjoyment, motivation for future play, effort, self-efficacy, likelihood to recommend, rating), and need satisfaction **mediated** the effects. N not on the page read. Exergame, not competitive.
- [R22] Ryan, Rigby & Przybylski (2006): autonomy and competence associated with enjoyment (abstract level, S-003). The Australian repository record (this session) gives *Motivation and Emotion* 30(4), **pp. 347–363** (our §14 [R22] says 344–360 from Springer; discrepancy unresolved).
- Leads `V-SNIP`: Deterding (2016) *Contextual autonomy support in video game play: a grounded theory* [R92]; Uysal (2016) SDT in digital games [R93]; Moller et al. (2026) *Competition and digital game design: a self-determination theory perspective* (*Interacting with Computers*) [R94].

**E. Feedback, praise and encouragement — the evidence closest to our post-match "encouragement" component**
- **[R79] Yoshioka, Narumi, Yang & Kuzuoka (2025), *ACM Trans. Appl. Percept.* 22(4)** `V-ABS` (Crossref abstract): losing in online competitive games can cause frustration and lower self-evaluation; a **virtual agent gave feedback after a loss**; controlled experiment, **N = 45**, three conditions — no feedback / praise of the player's good moves / praise of player *and* opponent emphasising social connection. **Both feedback conditions increased perceived competence, autonomy, intrinsic motivation and intention to play again versus no feedback.** *Caveats:* a single lab experiment, a virtual agent rather than an LLM coach, and the game used is not stated in the abstract we read.
- **[R78] Burgers, Eden, van Engelenburg & Buningh (2015), *Computers in Human Behavior*** `V-FULL†`: online 2 (positive/negative valence) × 3 (descriptive/comparative/evaluative) between-subjects experiment, **N = 157**, a memory game with **false** feedback. Positive feedback raised perceived competence (F(1,151) = 21.66, p < .001) and autonomy (F(1,151) = 7.60, p < .01); positive feedback's effect on intrinsic motivation was mediated by competence and autonomy (direct effect negative); **38.2 %** wanted to replay immediately and **42.0 %** were willing to play in the coming week; negative feedback made *immediate* replay more likely, comparative feedback made it less likely, evaluative feedback increased willingness to play in the coming week; no main effect of feedback *type* on need satisfaction or motivation, no valence × type interaction. Authors' conclusion: negative feedback may help short-term repair of poor performance, whereas positive feedback is "more powerful in fostering long-term motivation and play." Flag: the summary noted the abstract and the body differ on whether comparative feedback reduced *future* or *immediate* play — check the PDF. Sample 69.4 % female, mean age 32; a casual memory game — generalisation to competitive LoL players is **not** shown.
- [R03]: encouragement was valued qualitatively (48 %) and tension fell, but **enjoyment did not change**; [R37] reduced negative affect with **no** encouragement component. [R23] Hattie & Timperley: feedback type and delivery matter (abstract level).
- Leads, `V-SNIP`: Siemens et al. (2015) *Level up! progress feedback type for intrinsic motivation* [R95]; Lyons (2015) feedback/challenge/rewards in exergames [R96]; Phillips et al. (2018) rewards and reward responsiveness [R97].

**F. Social climate and toxicity (known PX driver in MOBAs)**
- `V-SNIP` titles only: Märtens et al. (2015) *Toxicity detection in multiplayer online games* [R89]; Zsila et al. (2022, *Aggressive Behavior*) *Toxic behaviors in online multiplayer games: prevalence, perception, risk factors of victimization, and psychological consequences* [R88]; de Mesquita Neto & Becker (2018) *Relating conversational topics and toxic behavior effects in a MOBA game* [R90]; Kordyaka et al. (2023) *The cycle of toxicity…* [R91]; Kordyaka et al. (2026) *Designed for hostility?*; Sun et al. (2026) systematic review of toxic behaviour. **We read none of their findings.** *Design consequence we can state without them:* Riot's APIs expose **no chat or ping data** (`V-OFF`, §6.6, S-017), so a Match-V5-based coach can neither measure nor moderate toxicity — a post-match coach can only offer **data-grounded team context** (D-008).

**G. LLM + PX analytics (not coaching):** Dutta et al. (2026) mining PX trends from game reviews with LLMs (listing, cited by 5) — already analogous to [R31]; not relevant to a player-facing coach.

### 28.4 Synthesis — what this means for our study (our reasoning; **PROPOSED, not findings**)

1. **What is established vs. only hypothesised.** Established in what we read: (a) AI assistance can reduce workload/challenge/tension ([R03], [R80]); (b) assistance that *takes over* reduces autonomy, challenge, immersion, enjoyment ([R80]); (c) praise/positive feedback raises perceived competence and autonomy in lab settings ([R78], [R79]); (d) need satisfaction mediates feature effects on enjoyment in an exergame ([R77]). **Not established:** that encouragement or coaching raises *enjoyment* in competitive games — [R03] found no enjoyment change after a single session; [R72]'s meta-analysis found no enjoyment effect of difficulty or control mode. The thesis should therefore register **enjoyment as a hypothesis, with tension/frustration/competence/autonomy as co-primary or secondary outcomes** (final choice: OQ-20).
2. **Instrument set for O5 (PROPOSED).** (i) *Keep* IMI (enjoyment, tension), CORGIS and SUS — same as [R03], giving a like-for-like comparison with the only published LoL experience study. (ii) *Add exactly one* theory-based instrument that captures needs and frustration: **BANGS** (frustration is first-class; works over repeated sessions; [R69]) or **PXI/miniPXI** (broader PX profile; independent validation exists per [R66] listing) — or **GEQ** if comparability with [R37] matters more than psychometric robustness (see [R60] caution). (iii) Record **intention to play again / return behaviour** as a behavioural secondary, as [R78] and [R79] did for motivation. (iv) Pre-register which single measure is primary, to limit the multiple-comparisons problem from running 4–5 instruments.
3. **Design mechanisms the literature points to (hypotheses to test, not claims):** support *competence* (specific, data-grounded praise of what the player did well, as in [R79]); support *autonomy* (offer choices / suggestions, never take over or dictate — [R80], [R26], and Riot's rule §6.4); pair positive framing with honest, actionable critique (positive feedback for long-term motivation vs. negative for short-term repair — [R78]); keep outputs concise ([R03] verbosity problem).
4. **Gaps these queries leave open (stated as "not found in these 19 Scholar queries", not "does not exist"):** (G-PX1) a post-match, LLM-generated, data-grounded coaching intervention in League of Legends evaluated on validated PX instruments — the live/in-game LoL experience studies are [R03] and [R37]; the closest encouragement experiment ([R79]) is a virtual-agent lab study of unspecified game and N = 45; (G-PX2) longer-than-one-session effects (every PX study we read on LoL is single-session; [R03] itself calls for longitudinal work); (G-PX3) no instrument for *perceived coaching quality / trust* surfaced in these results (SUS covers usability only); (G-PX4) no study of **attribution-style** comments ("your team underperformed") on experience surfaced; D-008 already constrains this to data-grounded statements.
5. **Risks to flag to the owner:** the instrument literature is unsettled (see §28.2 paragraph); most enhancement evidence comes from non-competitive or non-LoL settings; all evidence here is `V-ABS` or weaker except [R03], [R37] and the † items — **no numbers from §28 may be quoted in the thesis without re-checking against the paper.**

### 28.5 Next steps for this review (not done)

1. Read Law, Brühlmann & Mekler 2018 [R59] (open-access PDF/PsyArXiv) and Johnson et al. 2018 [R61]; confirm GEQ subscales and what is wrong with citation/reporting practice.
2. Read Perrig et al. 2024 [R66] and Haider et al. 2022 [R65] (PXI independent validation; miniPXI) and decide PXI vs. BANGS vs. GEQ (OQ-20).
3. Read GameFlow [R70] to decide whether it is usable as an instrument.
4. Open one DDA review ([R83] or [R84]) for what it says about enjoyment, and Choong 2024/2025 [R86][R26] for the autonomy findings.
5. Re-check † numbers ([R64], [R78]) in the PDFs; reconcile [R22] page range; find the game used in [R79].
6. Optionally search ACM DL / Scopus with the same strings as part of O2.

### 28.6 Candidate ranking for citing in the thesis background (PROPOSED)

Strongest for the Background chapter right now (read at abstract or better): [R03], [R37], [R64], [R69], [R67], [R71], [R72], [R75], [R77], [R78], [R79], [R80], [R60]. Everything marked `V-SNIP` in §14 is **leads only** and may not be cited for findings.

### 28.7 Scholar query log (all run 2026-10-13)

m1 `player experience questionnaire validation video games` · m2 `"game experience questionnaire" GEQ validation` · m3 `"player experience inventory" PXI` · m4 `GameFlow model player enjoyment evaluation` · m5 `"intrinsic motivation inventory" video games player experience` · m6 `"player experience of need satisfaction" PENS` · m7 `"game engagement questionnaire" OR "user engagement scale" video games` · m8 `"game user experience satisfaction scale" GUESS` · m9 `measuring player experience review methods questionnaires physiological telemetry` · m10 `frustration video games measurement player experience` · m11 `systematic review player experience measurement instruments games` · e1 `dynamic difficulty adjustment player experience review` · e2 `AI companion agent enhance player experience games user study` · e3 `adaptive feedback onboarding tutorial player experience games` · e4 `toxicity social experience online multiplayer games player experience MOBA` · e5 `large language model game coaching player enjoyment` · e6 `self-determination theory video games design player motivation enjoyment` · e7 `encouragement praise positive feedback video games motivation enjoyment` · e8 `AI assistant frustration novice players competitive games` (0 results).
**Notable e5 hits already on file:** [R03] LeagueBot, [R47] ExInCOACH, [R37] Koliçi. m5/m6/m7 were read at listing level only; IMI and PENS primary sources were not opened.

---

## 29. Overleaf thesis draft (S-029, 2026-10-13) — pointer

The complete draft thesis text (abstract, Introduction, Background, planned Methodology, Conclusion-status, acronyms, `references.bib` keyed by registry ID) is stored verbatim in the project doc **`claude/overleaf_draft_S029.md`** (one fenced block per file) and was compile-tested locally (33 pp., no errors). **It was pushed into the live Overleaf project later the same day (S-030)**; the history of why it was first blocked is in S-029 for why and for the five flags (AI declaration, D-008/D-009 scope conflict, unverified bib items, instrument choice, CLAUDE.md sync). Before pushing: re-read the live Overleaf files (§27.6), resolve OQ-19(a) and OQ-21, keep title page / certification / dates untouched.
