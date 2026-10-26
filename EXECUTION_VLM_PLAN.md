# Execution plan: proving the vision layer (VLM) on League fights

**Status (2026-10-24):** design approved by the owner, all six sections. Nothing is built, installed or recorded. The step-by-step implementation tasks are in Part 2 at the end of this file.
**Belongs to:** vision layer D-010 (`CLAUDE.md` §11, S-037–S-039; background in `research/vision_and_rulebook_review_2026-10-22.md`). This plan turns that file's experiments E1–E5 into one measured proof.
**Tags** follow `CLAUDE.md` §2: `V-OFF` official Riot page, `V-COM` community/third-party page, `V-OBS` observed by us, `V-CALC` our arithmetic. **PROPOSED** = our design choice, not a finding.

## What the owner asked for

Concrete proof that a vision-language model (VLM) can:
1. see what is happening in a team fight;
2. spot missed skills, hits the player could have dodged, and bad positioning in that fight;
3. show clips of the fights together with the explanation.

The result is reported as measured, whether positive or negative. A negative result (for example "it understands fights but cannot track skillshots") is still a valid outcome and is reported as such.

## Decisions (owner, 2026-10-24)

| ID | Decision |
|---|---|
| V1 | **Proof = measured against truth.** "What is happening" is scored automatically against Riot's match timeline (who died, who killed whom, assists, time). Missed skills, dodgeable hits and bad positioning are scored against the owner's own labels on about 20 fight clips, made **before** any model output exists. Report precision and recall per question type. |
| V2 | **Models:** Qwen3-VL-8B and Gemma 4 E4B run locally (free, private, the thesis design), plus one strong hosted model as a ceiling (Gemini, which reads video natively) on the same clips with other players' names blurred or cropped before upload. |
| V3 | **Data:** 4–5 of the owner's recent ranked games on patch 16.21, including the existing replay EUN1_4018767192, ideally on 2–3 different champions. They must be downloaded before the next patch, because a replay only plays on its own patch. |
| V4 | **Output:** a report page per game. Each fight's clip plays inline with timed explanation steps beside it; clicking a step jumps the video there; every claim shows its evidence type and whether it was checked. |
| V5 | **Approach B: code reads the fixed parts of the screen, the VLM judges.** Plain image code reads the HUD (ability cooldowns → cast times, health) and the minimap (positions); the VLM judges short windows around those moments (hit or missed, dodgeable or not, positioned badly or not). The HUD reader and the VLM are scored separately, so no claim credits the VLM for work the code did. |
| V6 | **Video comes from replays, not live capture.** The player downloads the replay (`.rofl`) themselves from the end-of-game screen or Match History; the tool plays it back through Riot's Replay API and records the clips. Nothing runs while the player is in a game, and the League Client API is not used. |

## Section 1: overall shape and where things run (approved 2026-10-24)

### Stages

| # | Stage | Input → output | Runs on |
|---|---|---|---|
| 1 | **Capture** | downloaded replay + its Match-V5 timeline → fight windows → one video clip per fight, camera locked on the player's champion, kill feed and kill announcements hidden, the player's team's fog of war if the API allows it | owner's PC (needs League) |
| 2 | **Ground truth** | (a) automatic, from the timeline: deaths, killer, assists, time, position; (b) the owner's labels from a small local labelling page: missed skills, dodgeable hits, positioning mistakes, each with a timestamp. Labels are made blind, before stage 4 runs. | (a) any machine; (b) Mac or PC browser |
| 3 | **Sensors** | clip frames → HUD reading (cooldowns → cast times, health) and minimap reading (positions), by plain image code | owner's PC |
| 4 | **Vision questions** | frames around each moment + sensor output → closed questions to the three models (answers allow "can't tell") → scores against stage 2 | owner's PC (local models, RTX 3070, Ollama already installed); hosted model via its API |
| 5 | **Report page** | clips + scored answers + data facts → one page per game | any machine |

Code is written on either machine and moved through the private GitHub repo. Recordings, replays and anything with player identifiers stay off GitHub (same rule as `dataset/` and `probe_output/raw/`).

### Scoring "what is happening" fairly

- The kill feed and kill announcements are switched off in the replay, so the model has to see the fight instead of reading "X has slain Y".
- Automatic scoring uses only kills the player's champion took part in (killer, victim or assist, exact from the timeline). With the camera locked on the player, those kills are on screen.

### Go/no-go checks before the rest is built

| Check | What it confirms | If it fails |
|---|---|---|
| **G1** | With a replay open, read the Replay API spec file the client generates and record one test clip. Confirms the exact field names for camera lock, interface toggles (kill feed, announcements), fog of war and recording, and measures a real clip's file size (experiment E1). | Adjust stage 1 to whatever the API really offers. If the kill feed cannot be hidden, crop it out of the frames. |
| **G2** | The replay HUD shows the selected champion's ability cooldowns. | Cast-finding falls back to the VLM (approach A for that part only), and the HUD reader is dropped. |

### When the pass/fail bar is set

The owner decided earlier (S-038) that no accuracy bar is set before experiments. So the bar is set **after a pilot on one game and before scoring the other 3–4**, and written into this file at that point, so it cannot be moved to fit the results.

## Section 2: finding the fights and cutting the clips (approved 2026-10-24)

### Fight windows (data gives the anchors; the window is wide on purpose)

- **Anchors** from the Match-V5 timeline: every `CHAMPION_KILL` the player's champion took part in (killer, victim or assist), plus dragon, baron, herald and grub kills (`ELITE_MONSTER_KILL`) with the player nearby.
- **Merge:** anchors within 15 s of each other form one fight. This is looser than the existing team-fight rule in `demo/analyze.py` (≥ 3 kills within 15 s and 4,000 units), because 1v1 and 2v2 skirmishes are where missed skills and dodges matter most.
- **Window:** from 20 s before the first anchor to 5 s after the last (**PROPOSED**). The timeline has no "fight started" event, so the lead-in is generous. Finding the real start inside the window is the VLM's job (owner instruction, S-039). The owner marks the real start while labelling (Section 3), which measures how well the VLM finds it (experiment E3) and whether 20 s is enough.

### Recording (numbers PROPOSED until G1 measures them)

- 1080p at 30 fps, so any frame rate can be extracted later (for example 8–10 per second inside a fight) without recording again.
- Camera locked on the player's champion; that champion selected, so the HUD shows its abilities; kill feed and kill announcements off; the player's team's fog of war if the API allows it.
- The tool seeks to each window and records only that stretch: about 10 fights × 30 s ≈ 5 minutes of recording per game, not the whole match (`V-CALC`, assumed fight count).
- Clips stay on the owner's PC (not in git). Real file sizes are measured in G1 (E1).

### Time alignment (part of G1)

The timeline counts milliseconds from game start; the replay has its own clock. Before any clip is trusted, three kills are checked: seek to each kill's timeline time and confirm the frame shows that death. Any offset is measured and corrected in code.

### Which fights are labelled

- Expected about 40–60 player-involved fights across 4–5 games (estimate, not measured).
- **Pilot:** one whole game (its fights are used to fix the pass/fail bar, Section 1).
- **Main set:** 20 fights drawn at random from the other games, spread across games, with a fixed random seed, **before** any labelling, so nobody picks easy fights.

### Out of scope for this proof (owner, 2026-10-24)

Fights where nobody died. Finding them needs a visual scan of the whole match (part of E3); it is a follow-up, not part of this proof.

## Section 3: the truth the models are scored against (approved 2026-10-24)

### Automatic truth (from the timeline)

Per fight: who died, in what order, who killed whom, who assisted, whether the player survived. A model's death counts as matched if it is placed within ±2 s of the timeline time (**PROPOSED** tolerance).
**Limit:** champions who were in the fight but got no kill or assist are not in the timeline. For "which champions took part", recall on credited champions is measurable; precision is not fully measurable (a champion the model names may have been present without credit). Reported as a limit.

### Owner's labels (local labelling page)

The page plays each clip with pause, frame-by-frame stepping and slow motion. The owner marks:

| Label | Content |
|---|---|
| Fight start | one timestamp |
| Own ability cast | key (Q/W/E/R), time, and **hit** / **missed** / **n/a** (self-buffs, movement dashes, other casts not aimed at a champion). "Missed" = aimed at an enemy champion and hit none. |
| Dodgeable hit | an enemy ability that hit the player and could reasonably have been avoided: time, enemy champion, key (optional). Judged only on what the player could see (team fog of war). |
| Positioning mistake | start and end time, one category: too far ahead of the team; alone, no ally near; in range of several enemies; walked into an unwarded bush or fog; cut off from team or escape route; other (with a note) |
| Confidence | sure / unsure, on every label |

### Blind and provable

- The labelling page never shows model output.
- Labels are saved as a file with champion names and times only (no player names) and **committed to GitHub before any model runs**; the commit time records that labels came first.

### Effort and limits

- About 3–5 minutes per 30-second clip, roughly 1.5–2 hours for the pilot game plus the 20 main fights (estimate).
- "Dodgeable" and "bad positioning" are judgement calls; results for these two are reported as **agreement with the owner**, not as absolute truth.
- **Optional, not decided:** a second player labels 5 clips, to show how much two humans agree and put the model's agreement in context.

## Section 4: what the code reads and what the VLM is asked (approved 2026-10-24)

### Sensors (plain image code)

| Sensor | What it does | How it is checked |
|---|---|---|
| **HUD reader** | Watches the selected champion's four ability icons; a change from "ready" to "on cooldown" is a cast (key + time). Icons tinted by missing mana are not counted as ready. **Limit (added while writing Part 2):** recasts or charges that leave the icon bright are not detected; they count against cast recall, they are not hidden. Depends on G2. | Against the owner's cast labels, matched within ±0.3 s (**PROPOSED**): precision and recall. |
| **Health reader** | Reads the player's health bar each frame; a sudden drop marks a moment the player was hit. These are the candidates for dodgeable hits. | Indirectly: how many of the owner's dodgeable-hit labels fall on a detected drop (candidate recall). |
| **Minimap reader** | Finds champion icons on the minimap: rough positions. | Against exact positions in the timeline at every kill (free truth), reported in the Results log. **Simplified while writing Part 2:** in this proof the VLM always gets the minimap crop; feeding the reader's positions to the VLM as text is a follow-up, worth doing only if the check shows them reliable. |

### VLM questions

Every answer is a fixed JSON form; every question allows "can't tell". Each prompt lists the 10 champions in the match and their teams (known from Match-V5).

| Group | Frames given | Question | Scored against |
|---|---|---|---|
| **A. What is happening** (no sensor help) | The fight window cut into 2-second pieces, frames evenly spaced (more frames near kills would leak where the kills are) | Has a fight started? Did anyone die? Who? Who got the kill? → assembled into a fight timeline | Timeline deaths/killers; owner's fight-start mark |
| **B. Missed skills** | About 15 frames from just before to just after each cast found by the HUD reader | Was it aimed at an enemy champion? Did it hit one? | Owner's hit/missed labels |
| **C. Dodgeable hits** | The second before each health drop | Did an enemy ability hit you? Was it visible coming? Could you have moved out of it? Which champion cast it? | Owner's dodgeable-hit labels |
| **D. Positioning** | One frame per half-second plus the minimap | The same five categories the owner labels with | Owner's positioning labels |

### Same conditions for all three models

- Identical frames, sent as still images (the hosted model too, not video), identical prompts.
- Randomness off (temperature 0); exact model names, versions and quantisation recorded.
- Prompts, frame rate and image size are **fixed after the pilot game, then frozen** for the main set.
- The pilot also measures seconds per question and memory at three image sizes (E2) and full frames vs crops of the minimap, HUD and centre (E5).

### Scoring the chain in parts

For B and C the VLM only judges moments the code hands it, so a missed skill the HUD reader never noticed cannot be found. Each is scored as: (1) share of the owner's labelled moments the code found; (2) share of those the VLM judged correctly; (3) the two multiplied (end-to-end).

## Section 5: scoring, the pass bar, and what each outcome means (approved 2026-10-24)

### What is reported per group

| Group | Reported |
|---|---|
| A. What is happening | Share of real deaths found and share of reported deaths that were real (±2 s); right victim; right killer; seconds between the VLM's fight start and the owner's mark |
| B. Missed skills | (1) HUD reader: casts found / casts falsely reported; (2) VLM hit-or-miss calls on found casts; (3) end-to-end |
| C. Dodgeable hits | (1) share of the owner's labels covered by health-drop candidates; (2) VLM calls on those; (3) end-to-end |
| D. Positioning | Per category: VLM flags overlapping the owner's marked stretch (±1 s), share of the owner's stretches flagged, share of VLM flags the owner agrees with |

### Rules that keep the numbers honest

- **Dumb baseline next to every number.** For example, if 70% of casts hit, a model that always answers "hit" scores 70% without seeing anything. Each result is shown next to the majority-answer baseline and only counts if it clearly beats it.
- **"Can't tell"** is reported as its own rate. It counts as not found when measuring how much the model finds, and is left out when measuring how often its claims are right.
- **95% ranges** on every number, from resampling whole fights (fights are not independent). With about 20 fights the ranges will be wide; this is stated.
- **Sure vs unsure labels** are reported both ways.

### The pass bar

After the pilot game, a minimum per group is written into this file (for example "B passes if the VLM's 'missed' calls are right at least X% of the time and beat the baseline") and **committed to GitHub before the main 20 fights are scored**. The values are not chosen now (owner decision, S-038).

### What each outcome means (per group, independently)

- **Pass:** that kind of claim may appear in the coach, worded as a hedged "possible contributing factor" (S-039).
- **Fail:** that kind of claim is switched off. The clip is still shown with explanation from match data only (the D-010 fallback). Example: "sees fights and positioning, cannot track skillshots" still yields clips with explanations, without skillshot claims.
- **Local vs hosted gap** is reported either way. If only the hosted model passes, that is itself a finding: the task is possible, but not yet with a free 8B model.

## Section 6: report page, privacy, testing, order of work (approved 2026-10-24)

### Report page (one per game)

Each fight's clip plays inline with timed steps beside it, for example "0:04 · Possible missed skill: your Q did not hit an enemy champion · seen by: HUD reader + vision model". Clicking a step seeks the video. Two views:

| View | Audience | Shows |
|---|---|---|
| **Proof view** | supervisors, thesis | For labelled fights: the model's claim next to the owner's label (agree / disagree), per-group scores with the baseline and 95% range |
| **Coach view** | a player | Only claim types that passed the bar (Section 5), worded as hedged suggestions ("the line came from fog; stepping sideways early might have avoided it"); never "you died because…" |

- Text is written by the existing local writer (Qwen3-8B via Ollama) from data facts, sensor facts and VLM answers, each with an id, and checked by the existing grounding gate (`demo/coach.py`).
- **New gate rule:** every visual claim must cite a VLM answer id and may not say more than that answer did. On failure, the plain template text is used, as today.
- **Out of scope for this proof:** "could the game have been won?" (needs the win-probability estimate from S-039, not built).

### Privacy and policy

- Clips and frames stay on the owner's PC, never in git. Label and score files hold champion names and times only.
- Only frames from labelled fights go to the hosted model, with other players' names blurred or cropped. **Open item before sending anything:** the hosted model's free-tier data terms (whether uploads may be used for training).
- Riot policy for screen-analysis tools is unchecked (D-010). Low concern for analysing the owner's own replays for research; must be checked before any tool goes to other players.

### Testing the code

- Automatic tests for: fight-window builder (anchor merging, windows); timeline-truth extraction; scoring maths (time tolerances, majority baseline, resampling ranges); label-file format; the new gate rule.
- One fight run end-to-end before anything is scaled up.

### Order of work

| Step | Who | What | Gate |
|---|---|---|---|
| 1 | Owner, now | Download 3–4 more ranked replays on 16.21 before the patch changes | — |
| 2 | PC session | **G1** (spec file, test clip, time alignment, real file size) and **G2** (cooldowns visible) | stop and re-plan if either fails badly |
| 3 | PC session, then owner | Record the pilot game; owner labels it | — |
| 4 | PC session | Sensors + three models on the pilot; fix prompts, frame rate and image size; measure E2 (speed, memory) and E5 (crops); **write and commit the pass bar** | bar committed before step 6 |
| 5 | PC session, then owner | Record the other games; draw 20 fights at random (fixed seed); owner labels them; **commit the labels** | labels committed before step 6 |
| 6 | PC session | Run all three models on the 20 fights; score | — |
| 7 | any machine | Build the report pages (proof view, coach view) | — |

### Installs needed when building starts (each needs the owner's OK at that point)

OpenCV and NumPy (Python; `opencv-python` also decodes the recorded video, so ffmpeg is needed only if G1 shows a codec OpenCV cannot read); the two local vision models through Ollama (roughly 6 GB each, from the sizes in `research/vision_and_rulebook_review_2026-10-22.md` §4c); a hosted-model API key on the owner's account.

## Facts this plan rests on (checked 2026-10-24)

- **Replay API** (`V-OFF`, developer.riotgames.com/docs/lol): endpoints `GET /replay/game`; `GET`/`POST /replay/playback` (pause, seek); `GET`/`POST /replay/render` (render properties); `GET`/`POST /replay/recording` ("begins a recording with a codec and output file path"; GET polls progress); `GET`/`POST /replay/sequence` (keyframe sequences), all on `https://127.0.0.1:2999`. Disabled by default; enabled with `EnableReplayApi=1` under `[General]` in `game.cfg` (already done on the owner's PC, S-039). **The page does not list the request fields** for render or recording; it says the client generates Swagger v2 / OpenAPI v3 specs once the API is enabled (general spec paths given: `/swagger/v2/swagger.json`, `/swagger/v3/openapi.json`). Field names are therefore read in G1, not assumed.
- **Replays play only on the patch they were made on** (Riot support page, read in S-039).
- **Gemini video input** (`V-COM`, Google developer forum and a third-party tutorial, not the official docs): samples video at 1 frame per second by default, which is too slow to see a skillshot; a custom rate can reportedly be set through a video-metadata `fps` field; about 258 tokens per frame. To be confirmed against the official docs before use.
- **Local models and several frames** (`V-COM`, Ollama's Qwen3-VL post): several images can go into one prompt; native video input through Ollama was not confirmed. The plan sends a short burst of frames as separate images in one question.
- **Hardware** (`V-OBS`): owner's PC RTX 3070 8 GB (about 6.4 GB free, S-035); Mac clone Apple M2, 16 GB, no League client, no Ollama, no ffmpeg.
- **Riot data cannot verify skill use per fight**: Match-V5 has spell-cast totals per match and skill-level-up events, no per-cast times (S-039). Missed skills, dodgeable hits and positioning therefore need the owner's labels.

## Open items (from Section 1)

- Exact Replay API field names, and whether fog of war and name plates can be controlled (G1).
- Whether the replay HUD shows cooldowns (G2).
- Official confirmation of Gemini's frame-rate setting and limits.
- Date of patch 16.22 (deadline for downloading and recording 16.21 replays; likely early November, not checked).
- How other players' names are removed before frames go to the hosted model (blur or crop; depends on G1).

---

# Part 2: Implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build and run the measured proof in Part 1: fight clips from the owner's replays, the owner's blind labels, image code for the HUD, minimap and name blurring, three vision models on identical frames, scores with 95% ranges and baselines, and per-game report pages with explanations.

**Architecture:** A new `vision/` folder of small single-purpose Python modules, run as scripts from the repo root (same style as `demo/`). Pure logic (fight windows, labels, sampling, questions, scoring, explanation checks) is kept apart from code that touches the game client, video files or models, so most of it can be tested without League. Anything with clips or player identifiers lives in `vision_data/` (git-ignored); fight files, labels, answers and scores (champion names and times only) live in `research/vision_labels/` and `research/vision_eval/` and are committed.

**Tech Stack:** Python 3.11 on the owner's Windows PC, written in 3.9-compatible syntax so the pure modules also run on the Mac; standard library (`urllib`, `ssl`, `http.server`, `json`, `random`, `statistics`, `threading`); `opencv-python` and `numpy` for video and image code; the League client's Replay API; Ollama for the local models; the Gemini REST API for the hosted ceiling; existing `demo/coach.py`, `demo/llm.py`, `demo/items.py`, `demo/riot_live.py`.

**Spec:** Part 1 of this file (Sections 1–6). Read it first.

## Global Constraints

- Every result is reported as measured, including negative results; a planned item is never presented as a result (`CLAUDE.md` §1).
- Labels are made blind and committed **before** any model runs on those fights; the pass bar is committed **before** the main set is scored (Sections 1, 3, 5).
- All three models get identical frames (name-blurred), identical prompts, temperature 0; exact model names are recorded (Section 4).
- Every vision question allows the answer `cant_tell` (Section 4).
- Never in git: clips, frames, `.riot_key`, `.gemini_key`, anything with Riot IDs or PUUIDs. Committed files hold champion names and times only (Sections 1, 6).
- The League Client API is not used; the player downloads replays themselves (V6).
- Kill feed and kill announcements are hidden in every recording (Section 1).
- Values marked PROPOSED in `vision/config.py`, `vision/hud.py` and `vision/minimap.py` may change only during the pilot (Task 14) and are frozen once `research/vision_eval/bar.json` is committed.
- Tests follow the repo's existing style: plain scripts, `python vision/test_<name>.py`, printing PASS/FAIL and exiting non-zero on any failure.
- Python syntax must run on 3.9 (no `X | Y` type unions, no `match`).
- Installs (OpenCV, Ollama models, a Gemini key) happen only with the owner's OK at the step that needs them.
- Replays play only on their own patch: Tasks 3–5, 14 and 15 must finish recording before patch 16.22 replaces 16.21.

## Where each task runs

| Task | Runs on | Needs |
|---|---|---|
| 1, 2, 9, 11, 12 | any machine | Python only |
| 3, 4, 5 | owner's PC | League client with a replay open; Task 5 also OpenCV |
| 6, 7, 8 | any machine for code and tests (OpenCV); owner's PC for the G2 check | a recorded test clip |
| 10 | any machine for code and tests; owner's PC for the model smoke test | Ollama models, Gemini key |
| 13, 14, 15 | owner's PC | everything above |
| 16, 17 | any machine for code and tests; owner's PC to build real pages | Ollama `qwen3:8b` for real text |
| 18 | any machine | — |

## File structure

| Path | Responsibility | Task |
|---|---|---|
| `vision/config.py` | paths and every fixed number from Part 1 | 1 |
| `vision/testkit.py` | tiny test runner (repo style) | 1 |
| `vision/fights.py` | timeline → anchors → fight windows; roster; fight file | 2 |
| `vision/replay_fields.json` | Replay API field names and G1 decisions | 3 |
| `vision/replay_api.py` | local Replay API client, `discover` command | 3 |
| `vision/record.py` | record one window or all fights of a match | 4 |
| `vision/frames.py` | read frames, crop, save JPEG, clip info (E1) | 5 |
| `vision/align.py` | G1 time-alignment check | 5 |
| `vision/hud_layout.json` | measured HUD boxes (G2) | 6 |
| `vision/hud.py` | cast detection, health reading, sensors file | 6 |
| `vision/minimap.py` | champion icon positions, check against kill positions | 7 |
| `vision/redact.py` | blur names above health bars and fixed boxes | 8 |
| `vision/questions.py` | prompts and JSON schemas for groups A–D | 9 |
| `vision/vlm.py` | one `ask()` for Ollama and Gemini | 10 |
| `vision/score.py` | matching, metrics, baselines, ranges, bar check, results files | 11 |
| `vision/labels.py`, `vision/sample.py` | label format check; random draw of the main set | 12 |
| `vision/label_server.py`, `vision/label_page/label.html` | local labelling page | 12 |
| `vision/run_questions.py` | frames once per fight, questions per model, answer files | 13 |
| `vision/bench.py` | E2 speed and GPU memory | 14 |
| `vision/explain.py` | findings, writer prompt, visual gate | 16 |
| `vision/report.py`, `vision/report_template.html` | per-game pages (coach view, proof view) | 17 |
| `vision/test_*.py` | one test script per module | each task |
| `research/vision_eval/` | fights, sets, sensors, answers, results, bar (committed) | 2–15 |
| `research/vision_labels/` | owner's labels (committed) | 12, 14, 15 |
| `vision_data/` | clips, frames, icons, reports (git-ignored) | 4–17 |

## Results log (filled in during execution, never before)

| Check | Result | Date / commit |
|---|---|---|
| G1: spec file read; field names corrected in `replay_fields.json` | Spec read from `/swagger/v3/openapi.json`. **All mapped names exist unchanged**: render (6 of 70+ fields used), playback (`time`, `paused`, `length`, `speed`, plus `seeking`), recording (11). No corrections needed. `V-OBS` | 2026-10-26 |
| G1: codec, file extension, whether `path` is a file or a folder | Codec enum `webm`, `png`, `pngAndDepth`; `webm` used. `path` as a **file path works** (clip written exactly there; a `.tmp` file grows while recording). `V-OBS` | 2026-10-26 |
| G1: what `selectionName` expects (champion or Riot game name) | Champion name (`Kayn`) worked: the camera followed the owner's champion in the clip. `GET /replay/render` still reads `selectionName` back as empty, so judge by the picture, not by the readback. `V-OBS` | 2026-10-26 |
| G1: fog-of-war option (exists? values?) and name plates (can they be hidden?) | `fogOfWar` is a **boolean** only (default true); no per-team value, so `values.fog` stays `null`. The client's own on-screen dropdown (bottom left) was on "All": enemies the player could not see are visible in the clip, so "judged only on what the player could see" needs a manual step: the owner selects the player's team in that dropdown before recording (not tested yet). Player names are shown in the side panels (`interfaceFrames`) and above champions (`healthBarChampions`): they must be blurred before any hosted upload (Task 8). `V-OBS` | 2026-10-26 |
| G1: kill feed and announcements hidden in the test clip | Yes: kill feed, announcements and chat are absent in the clip frames. `V-OBS` | 2026-10-26 |
| G1: time offset between timeline and replay (s) | **About 0 s** (clip time 19.6 s showed game clock 03:15 = 195 s, expected 195.6; clip 21.8 s showed 03:17). The owner's champion died at timeline 196.634 s: the death timer appears and the score goes 4-1 to 5-1 between those frames. One death checked, to the clock's 1 s resolution; the full 3-kill check is Task 5. Game confirmed as `EUN1_4019803525` by the kill count at 176 s (4-1) and replay length 1,775 s vs match 1,769 s. `V-OBS` | 2026-10-26 |
| E1: clip size (MB per minute at 1080p30) | One clip: 29.2 MB for 37.5 s of video = **about 47 MB per minute** (webm, 1080p, 30 fps). Earlier clips 4.2 MB / 5.3 s and 15.6 MB / 20 s (= 47 and 47 MB/min). 18 fights of about 30 s per game would be roughly 0.4 GB per game. `V-OBS`, `V-CALC` | 2026-10-26 |
| G2: cooldowns visible on the replay HUD; `casts_from` | **NO.** The replay view has no bottom champion HUD at all: the bottom centre holds only the replay controls and timeline, with no Q/W/E/R icons, no own health/mana bar. Tried in short clips: default; `interfaceReplay`+`interfaceTimeline` off; `interfaceScoreboard` on; `interfaceTarget`+`interfaceFrames` on: none shows an ability bar. The side champion frames (left/right edges) show only a portrait, level, two thin bars (health, mana) and small spell icons per champion. So `casts_from` = `vlm` (the plan's fallback). **Not covered by the plan's fallback:** the health reader (`health_bar` is a HUD box) and group C candidates need another source, e.g. the thin health bar in the player's side-frame slot or the bar above the champion. Decision with the owner before Task 6. `V-OBS` | 2026-10-26 |
| G2: cast detection on a known cast in the test clip | Not applicable (no ability icons to read). | 2026-10-26 |
| Side-panel health reader vs the timeline (replaces the HUD health bar) | Bars are 41x6 px, panels 103 px apart (left team 100, right team 200, participant order). At the 3:00 snapshot, all 10 champions: **mean absolute error 0.006, max 0.019** against timeline `health/healthMax` (frame at 180.0 s, snapshot at 180.16 s; one instant only). Owner's Kayn through the test clip: 0.34, 0.24 (195.5 s), 0.15 (196.5 s), 0.0 (197.0 s); timeline death at 196.634 s. Detected hits in the 37 s clip: 6 (176.9, 178.0, 179.3, 195.5, 196.1, 196.7); not yet compared with labels. `V-OBS` | 2026-10-26 |
| Time alignment, three-kill check (Task 5 step 7) | **Offset 0 s kept.** Three kills in `EUN1_4019803525`, victim's side-panel health bar vs timeline kill time (clip time 3.0 s): bar reaches 0 at +0.03 s (Sett kills Kayn, 196.6 s), -0.53 s (Neeko kills Gwen, 464.1 s) and 0.00 s (Zyra kills Kayn, 477.7 s); median 0.0 s. The -0.53 s case is probably a nearly empty bar before the final hit (not checked). `V-OBS` | 2026-10-26 |
| Pilot game recorded | `EUN1_4019803525` (owner's Kayn, patch 16.21, Defeat 8/10/3, 29.5 min): **16 fight windows planned, 15 clips complete**, 506 MB for 16 clips. **`F16` is short**: 19.8 s of video for a 25.0 s window (the fight is near the end of the replay, so the longer request was cut at the replay length); labels there can only cover the first 19.8 s. Plan file `research/vision_eval/fights/EUN1_4019803525.json`, set `research/vision_eval/sets/pilot.json`. | 2026-10-26 |
| Minimap check: found rate, median error (map units) | **Reader NOT reliable, positions not used** (as the plan's simplification allowed). Minimap box `[1654, 812, 256, 256]` is right (map fills the crop). Template matching of Data Dragon portraits against the minimap, victims at 0.3 s before 13 timeline kills (game `EUN1_4019803525`): at the plan's 26 px, found 9/13 (6/11 in the first run), median error 3,569-4,555 units (map is 14,870 wide); sweep of icon size 16-30 px: **at most 2 of 13 within 1,500 units**, best median error 3,569 (24 px), found rate falls from 13/13 (16 px, but at 8,710 median error) to 8/13 (30 px). The one clearly right hit (Kayn) had error 101 units. Cause not investigated (small ring-framed portraits, occlusion by other icons). `V-OBS` | 2026-10-26 |
| Gemini free-tier data terms (may uploads be used for training?) | | |
| Exact models: `ollama show` version and quantisation lines for both local tags; Gemini model name | | |
| E2: seconds per question and peak GPU memory, per model and image width | | |
| E5: group D full frame vs crops | | |
| Redaction audit (Task 8) | Names above champions are found by bar colour and size; audited by eye on 3 real frames. Findings fixed on the way: segmented/mixed-colour bars (Neeko), pale low-health fill (Sett), blur strip must span the full bar width not just the fill, minimap must be excluded. Side-panel names are blurred by fixed boxes. **Still only audited on a handful of frames: audit again on every frame set before any hosted upload.** `V-OBS` | 2026-10-26 |
| Pilot labels committed | 11 of 16 fights of `EUN1_4019803525` labelled by the owner (41 casts: 35 hit, 3 missed, 3 n/a; 3 dodgeable hits; 4 positioning stretches), committed locally before any model run (commit `9a3a8bf`, not pushed yet). Unlabelled: F03, F05, F10, F14, F16. | 2026-10-26 |
| Pass bar committed | | |
| Main-set labels committed | | |

### Changes to this plan found while executing (2026-10-26)

1. **Recorder (Task 4):** the client stops a recording at its own clock, which runs ahead of the video, so a request for N seconds gives only about N/2 s of video (ratios 1.9-2.5). Also a recording started while the client is seeking stalls. `record.record_window` now waits for the seek, requests `RECORD_OVERSHOOT` (3x) the window, measures the real video length and retries longer if needed. Clip time 0 is the window start; frames after the window end are ignored. Tried without effect: fps 15/60, `enforceFrameRate` off, playback speed, `replaySpeed`.
2. **HUD reader (Task 6) is changed by G2:** `vision/hud.py` has no ability icons and no `hud_strip`; it reads the thin health bar in the player's side panel (for any of the 10 champions, from the participant id). `hud_layout.json` holds only `resolution`, `minimap`, `minimap_icon_px`, `blur_boxes`, `casts_from: vlm`. Later tasks that mention `abilities`, `hud_strip`, `health_bar` or `nameplate` in the layout must be adapted: `nameplate` (floating health bars above champions) is still to be measured in Task 8; `casts_from` is always `vlm`.
3. **Fog of war:** the API only has an on/off flag. The client's own dropdown (bottom left of the replay window) showed "All"; for "judged only on what the player could see" the owner picks the player's team there before recording. Not yet tested.
4. **Player names** are visible in the side panels and above champions; blur boxes for the panels are in `hud_layout.json` (provisional until Task 8 checks them on a frame).

5. **Question runner (Task 13):** the sensors need the player's participant id (derived from the roster: team 100 = 1-5, team 200 = 6-10, in roster order; `run_questions.player_pid`). The E5 "crop" variant (group D on a HUD-strip crop) is **not available** because the replay view has no HUD strip; `make_frame_fn` refuses kind `hud`. Clips are recorded longer than the fight window, so the runner limits frames and sensor hits to the window (`min(video length, window)`).
6. **Labelling page (Task 12):** the player stops at the end of the fight window (clips run longer). Server tested over HTTP (page, fight list, range streaming, bad label rejected, good label saved); the page's buttons were **not** tested in a browser by the assistant.
7. **Minimap reader (Task 7) failed its check** (see Results log): positions are not used, the minimap crop still goes to the model. **Name redaction (Task 8)** needed four fixes and has only been audited on a few frames.

---

### Task 1: Scaffold `vision/` and its settings

**Files:**
- Create: `vision/config.py`, `vision/testkit.py`, `vision/test_config.py`, `research/vision_labels/.gitkeep`, `research/vision_eval/.gitkeep`
- Modify: `.gitignore` (append two lines)

**Interfaces:**
- Produces: `config.ROOT`, `config.DATA`, `config.LABELS`, `config.EVAL`, `config.FIELDS_FILE`, `config.HUD_FILE`, `config.GEMINI_KEY_FILE` (pathlib paths); all constants listed in the file; `testkit.run(namespace)`.

- [ ] **Step 1: Write the failing test `vision/test_config.py`**

```python
"""Tests for vision/config.py."""
import pathlib, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import config, testkit


def test_paths_are_inside_the_repo():
    for p in (config.DATA, config.LABELS, config.EVAL):
        assert config.ROOT in p.parents, p


def test_private_files_are_git_ignored():
    for rel in ("vision_data/clips/x.webm", ".gemini_key"):
        r = subprocess.run(["git", "check-ignore", "-q", rel], cwd=config.ROOT)
        assert r.returncode == 0, f"{rel} is not ignored by .gitignore"


def test_label_vocabulary():
    assert config.ABILITY_KEYS == ["Q", "W", "E", "R"]
    assert config.CAST_OUTCOMES == ["hit", "missed", "na"]
    assert config.POS_CATEGORIES[-1] == "other" and len(config.POS_CATEGORIES) == 6


if __name__ == "__main__":
    testkit.run(globals())
```

- [ ] **Step 2: Run it and see it fail**

Run: `python vision/test_config.py`
Expected: `ModuleNotFoundError: No module named 'config'`

- [ ] **Step 3: Create `vision/testkit.py`**

```python
"""Tiny test runner in the style of demo/test_coach.py: runs every test_* function, prints PASS/FAIL, exits 1 on failure."""
import sys, traceback


def run(namespace):
    tests = [(n, f) for n, f in sorted(namespace.items()) if n.startswith("test_") and callable(f)]
    failed = 0
    for name, fn in tests:
        try:
            fn()
            print("PASS -", name)
        except Exception:
            failed += 1
            print("FAIL -", name)
            traceback.print_exc()
    print(f"\n{len(tests) - failed}/{len(tests)} tests passed")
    sys.exit(1 if failed else 0)
```

- [ ] **Step 4: Create `vision/config.py`**

```python
"""Paths and fixed numbers for the vision proof (EXECUTION_VLM_PLAN.md).

Values marked PROPOSED are our own choices. They may change only during the pilot (Task 14);
once research/vision_eval/bar.json is committed they are frozen.
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "vision_data"                    # clips, frames, icons, reports: never in git
LABELS = ROOT / "research" / "vision_labels"   # owner's labels: committed (champion names and times only)
EVAL = ROOT / "research" / "vision_eval"       # fights, sets, sensors, answers, results, bar: committed
FIELDS_FILE = pathlib.Path(__file__).parent / "replay_fields.json"
HUD_FILE = pathlib.Path(__file__).parent / "hud_layout.json"
GEMINI_KEY_FILE = ROOT / ".gemini_key"

# Section 2: fight windows
MERGE_GAP_S = 15.0
LEAD_S = 20.0           # PROPOSED
TAIL_S = 5.0            # PROPOSED
NEAR_UNITS = 2500       # same radius as demo/analyze.py PARAMS["r_near"]
MAP_MAX = 14870         # same as demo/analyze.py PARAMS["map_max"]

# Recording
RECORD_FPS = 30
RECORD_W, RECORD_H = 1920, 1080

# Sections 3 and 5: matching tolerances (PROPOSED)
DEATH_TOL_S = 2.0
CAST_TOL_S = 0.3
DODGE_TOL_S = 1.0
POS_TOL_S = 1.0
DEDUPE_DEATH_S = 3.0    # the same victim reported again within this gap is the same death

# Section 4: frame plan (PROPOSED, fixed after the pilot)
PIECE_S = 2.0
FRAMES_PER_PIECE = 4
B_BEFORE_S, B_AFTER_S, B_STEP_S = 0.3, 1.2, 0.1
C_BEFORE_S, C_STEP_S = 1.0, 0.125
D_STEP_S = 0.5
HUD_STEP_S = 0.1
IMG_WIDTH = 960

# Labels and sampling
ABILITY_KEYS = ["Q", "W", "E", "R"]
CAST_OUTCOMES = ["hit", "missed", "na"]
POS_CATEGORIES = ["ahead_of_team", "alone", "in_range_of_several", "unwarded_bush_or_fog", "cut_off", "other"]
MAIN_SET_N = 20
SAMPLE_SEED = 2026
BOOT_N = 2000
```

- [ ] **Step 5: Append to `.gitignore`**

```
# Vision proof (EXECUTION_VLM_PLAN.md): clips, frames, raw files, hosted-model key
vision_data/
.gemini_key
```

Then create the two empty folders' markers: `research/vision_labels/.gitkeep` and `research/vision_eval/.gitkeep` (empty files).

- [ ] **Step 6: Run the test and see it pass**

Run: `python vision/test_config.py`
Expected: `3/3 tests passed`

- [ ] **Step 7: Commit**

```bash
git add vision/config.py vision/testkit.py vision/test_config.py .gitignore research/vision_labels/.gitkeep research/vision_eval/.gitkeep
git commit -m "Vision proof: scaffold vision/ with settings and test runner"
```

---

### Task 2: Fight windows from the timeline

**Files:**
- Create: `vision/fights.py`, `vision/test_fights.py`

**Interfaces:**
- Consumes: `config.MERGE_GAP_S`, `config.LEAD_S`, `config.TAIL_S`, `config.NEAR_UNITS`.
- Produces:
  - `fights.roster(match, pid) -> {"player": str, "player_team": "100"|"200", "teams": {"100": [str x5], "200": [str x5]}}`
  - `fights.position_at(timeline, pid, t_ms) -> (x, y) | None`
  - `fights.anchors(match, timeline, pid) -> [anchor]`, where a kill anchor is `{"t_s", "type": "kill", "victim", "killer", "assists": [str], "position": [x, y]}` and an objective anchor is `{"t_s", "type": "objective", "monster", "killer_team", "position"}`
  - `fights.fight_windows(match, timeline, pid) -> [{"fight_id": "<matchId>_F01", "start_s", "end_s", "anchors": [...]}]`
  - `fights.fight_file(match, timeline, pid) -> {"match_id", "patch": "16.21", "duration_s", "roster", "fights"}`. This is the content of `research/vision_eval/fights/<match_id>.json`.

- [ ] **Step 1: Write the failing test `vision/test_fights.py`**

```python
"""Tests for vision/fights.py (no game client, no network)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import fights, testkit

CHAMPS = ["Lux", "Kayn", "Ezreal", "Morgana", "Gangplank", "Vex", "Caitlyn", "Rammus", "Malzahar", "Tryndamere"]


def make_match(duration=1800):
    ps = [{"participantId": i + 1, "championName": c, "teamId": 100 if i < 5 else 200} for i, c in enumerate(CHAMPS)]
    return {"metadata": {"matchId": "EUN1_1"}, "info": {"gameDuration": duration, "gameVersion": "16.21.123.4567", "participants": ps}}


def make_timeline(events, minutes=40):
    frames = []
    for k in range(minutes + 1):
        pf = {str(pid): {"position": {"x": 1000 + 100 * k, "y": 1000}} for pid in range(1, 11)}
        frames.append({"timestamp": k * 60000, "participantFrames": pf, "events": []})
    for e in events:
        frames[min(int(e["timestamp"] // 60000), minutes)]["events"].append(e)
    return {"info": {"frames": frames}}


def kill(t_s, killer, victim, assists=(), pos=(5000, 5000)):
    return {"type": "CHAMPION_KILL", "timestamp": int(t_s * 1000), "killerId": killer, "victimId": victim,
            "assistingParticipantIds": list(assists), "position": {"x": pos[0], "y": pos[1]}}


def elite(t_s, killer, pos, team=100, assists=()):
    return {"type": "ELITE_MONSTER_KILL", "timestamp": int(t_s * 1000), "killerId": killer, "killerTeamId": team,
            "assistingParticipantIds": list(assists), "monsterType": "DRAGON", "monsterSubType": "FIRE_DRAGON",
            "position": {"x": pos[0], "y": pos[1]}}


def test_only_kills_with_the_player_are_anchors():
    tl = make_timeline([kill(300, 1, 6), kill(400, 2, 7), kill(500, 8, 3, assists=[1])])
    an = fights.anchors(make_match(), tl, 1)
    assert [a["t_s"] for a in an] == [300.0, 500.0], an


def test_kills_within_15_s_merge_into_one_fight():
    tl = make_timeline([kill(100, 1, 6), kill(112, 7, 1), kill(150, 1, 8)])
    fw = fights.fight_windows(make_match(), tl, 1)
    assert [len(f["anchors"]) for f in fw] == [2, 1], fw


def test_a_gap_of_more_than_15_s_splits():
    tl = make_timeline([kill(100, 1, 6), kill(116, 1, 7)])
    assert len(fights.fight_windows(make_match(), tl, 1)) == 2


def test_window_is_20_s_before_and_5_s_after_and_clipped_to_the_game():
    tl = make_timeline([kill(10, 1, 6), kill(600, 1, 7), kill(1798, 1, 8)])
    fw = fights.fight_windows(make_match(duration=1800), tl, 1)
    assert (fw[0]["start_s"], fw[0]["end_s"]) == (0.0, 15.0)
    assert (fw[1]["start_s"], fw[1]["end_s"]) == (580.0, 605.0)
    assert (fw[2]["start_s"], fw[2]["end_s"]) == (1778.0, 1800.0)


def test_objective_counts_only_when_the_player_took_part_or_was_near():
    near = elite(300, 2, (2000, 1500))           # player 1 is at about (1500, 1000) at 300 s
    far = elite(900, 2, (12000, 12000))
    took_part = elite(1500, 1, (12000, 12000))
    an = fights.anchors(make_match(), make_timeline([near, far, took_part]), 1)
    assert [a["t_s"] for a in an] == [300.0, 1500.0], an
    assert an[0]["type"] == "objective" and an[0]["monster"] == "FIRE_DRAGON"


def test_anchors_use_champion_names_and_executed():
    an = fights.anchors(make_match(), make_timeline([kill(300, 0, 1, assists=[6, 7])]), 1)
    assert (an[0]["killer"], an[0]["victim"], an[0]["assists"]) == ("executed", "Lux", ["Caitlyn", "Vex"])


def test_fight_file_has_ids_patch_roster_and_no_identifiers():
    doc = fights.fight_file(make_match(), make_timeline([kill(100, 1, 6), kill(400, 1, 7)]), 1)
    assert [f["fight_id"] for f in doc["fights"]] == ["EUN1_1_F01", "EUN1_1_F02"]
    assert doc["patch"] == "16.21" and doc["duration_s"] == 1800
    assert doc["roster"] == {"player": "Lux", "player_team": "100", "teams": {"100": CHAMPS[:5], "200": CHAMPS[5:]}}
    assert "puuid" not in str(doc)


def test_position_is_interpolated_between_minutes():
    x, y = fights.position_at(make_timeline([]), 1, 90000)   # halfway between x=1100 (min 1) and x=1200 (min 2)
    assert abs(x - 1150) < 1e-6 and y == 1000


if __name__ == "__main__":
    testkit.run(globals())
```

- [ ] **Step 2: Run it and see it fail**

Run: `python vision/test_fights.py`
Expected: `ModuleNotFoundError: No module named 'fights'`

- [ ] **Step 3: Create `vision/fights.py`**

```python
"""Fight windows from a Match-V5 timeline (EXECUTION_VLM_PLAN.md, Section 2).

Outputs use champion names, never player identifiers, so fight files can be committed.
"""
import bisect, math
import config


def champ_names(match):
    return {p["participantId"]: p["championName"] for p in match["info"]["participants"]}


def roster(match, pid):
    ps = match["info"]["participants"]
    me = next(p for p in ps if p["participantId"] == pid)
    teams = {"100": [], "200": []}
    for p in ps:
        teams[str(p["teamId"])].append(p["championName"])
    return {"player": me["championName"], "player_team": str(me["teamId"]), "teams": teams}


def position_at(timeline, pid, t_ms):
    """Linear interpolation between the once-per-minute snapshots (approximate, as in demo/analyze.py)."""
    frames = timeline["info"]["frames"]
    ts = [f["timestamp"] for f in frames]

    def at(i):
        p = frames[i]["participantFrames"].get(str(pid), {}).get("position")
        return None if p is None else (p["x"], p["y"])
    i = bisect.bisect_right(ts, t_ms) - 1
    if i < 0:
        return at(0)
    if i >= len(frames) - 1:
        return at(len(frames) - 1)
    a, b = at(i), at(i + 1)
    if a is None or b is None:
        return a or b
    f = (t_ms - ts[i]) / (ts[i + 1] - ts[i])
    return (a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1]))


def _dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def anchors(match, timeline, pid):
    names = champ_names(match)
    out = []
    for fr in timeline["info"]["frames"]:
        for e in fr.get("events", []):
            pos = e.get("position")
            if e["type"] == "CHAMPION_KILL":
                helpers = e.get("assistingParticipantIds", [])
                if pid in (e["killerId"], e["victimId"]) or pid in helpers:
                    out.append({"t_s": e["timestamp"] / 1000, "type": "kill", "victim": names[e["victimId"]],
                                "killer": names.get(e["killerId"], "executed"),
                                "assists": sorted(names[a] for a in helpers), "position": [pos["x"], pos["y"]]})
            elif e["type"] == "ELITE_MONSTER_KILL":
                took_part = e.get("killerId") == pid or pid in e.get("assistingParticipantIds", [])
                me = position_at(timeline, pid, e["timestamp"])
                near = me is not None and _dist(me, (pos["x"], pos["y"])) <= config.NEAR_UNITS
                if took_part or near:
                    out.append({"t_s": e["timestamp"] / 1000, "type": "objective",
                                "monster": e.get("monsterSubType") or e.get("monsterType"),
                                "killer_team": str(e.get("killerTeamId")), "position": [pos["x"], pos["y"]]})
    return sorted(out, key=lambda a: a["t_s"])


def fight_windows(match, timeline, pid):
    groups = []
    for a in anchors(match, timeline, pid):
        if groups and a["t_s"] - groups[-1][-1]["t_s"] <= config.MERGE_GAP_S:
            groups[-1].append(a)
        else:
            groups.append([a])
    mid, end = match["metadata"]["matchId"], float(match["info"]["gameDuration"])
    return [{"fight_id": f"{mid}_F{i + 1:02d}", "start_s": max(0.0, g[0]["t_s"] - config.LEAD_S),
             "end_s": min(end, g[-1]["t_s"] + config.TAIL_S), "anchors": g} for i, g in enumerate(groups)]


def fight_file(match, timeline, pid):
    info = match["info"]
    return {"match_id": match["metadata"]["matchId"], "patch": ".".join(info["gameVersion"].split(".")[:2]),
            "duration_s": info["gameDuration"], "roster": roster(match, pid), "fights": fight_windows(match, timeline, pid)}
```

- [ ] **Step 4: Run the test and see it pass**

Run: `python vision/test_fights.py`
Expected: `8/8 tests passed`

- [ ] **Step 5: Commit**

```bash
git add vision/fights.py vision/test_fights.py
git commit -m "Vision proof: fight windows from timeline anchors"
```

---

### Task 3: Replay API client and G1 discovery

**Files:**
- Create: `vision/replay_fields.json`, `vision/replay_api.py`, `vision/test_replay_api.py`

**Interfaces:**
- Produces:
  - `replay_api.call(method, path, body=None, timeout=15) -> dict | None` (HTTPS to `127.0.0.1:2999`)
  - `replay_api.load_fields(path=config.FIELDS_FILE) -> dict` with sections `render`, `playback`, `recording` (logical name → real field name) and `values` (`codec`, `extension`, `path_is_folder`, `select_by`, `fog`, `time_offset_s`, `team_colors`)
  - `replay_api.missing_fields(fields, observed) -> [(section, logical, actual)]`
  - CLI `python vision/replay_api.py discover` → writes `vision_data/replay_api_discovery.json`

- [ ] **Step 1: Write the failing test `vision/test_replay_api.py`**

```python
"""Tests for vision/replay_api.py (no game client needed)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import replay_api, testkit


def test_fields_file_has_every_section_and_value():
    f = replay_api.load_fields()
    for s in ("render", "playback", "recording", "values"):
        assert s in f, s
    for k in ("codec", "extension", "path_is_folder", "select_by", "fog", "time_offset_s", "team_colors"):
        assert k in f["values"], k
    assert f["values"]["select_by"] in ("champion", "riot_name")
    assert set(f["values"]["team_colors"]) == {"100", "200"}


def test_missing_fields_lists_names_the_client_does_not_have():
    fields = {"render": {"camera_attached": "cameraAttached", "kill_callouts": "interfaceKillCallouts"},
              "playback": {"time": "time"}, "recording": {"codec": "codec"}}
    observed = {"render": {"cameraAttached": False}, "playback": {"time": 12.0}, "recording": None}
    assert replay_api.missing_fields(fields, observed) == [
        ("render", "kill_callouts", "interfaceKillCallouts"), ("recording", "codec", "codec")]


if __name__ == "__main__":
    testkit.run(globals())
```

- [ ] **Step 2: Run it and see it fail**

Run: `python vision/test_replay_api.py`
Expected: `ModuleNotFoundError: No module named 'replay_api'`

- [ ] **Step 3: Create `vision/replay_fields.json`**

These are the names we **expect** (community knowledge, unverified). Step 6 compares them with what the real client returns and corrects any that differ.

```json
{
  "_note": "Expected Replay API field names (unverified until G1). Task 3 step 6 compares them with the client's GET responses and corrects any that differ. 'values' holds decisions made in G1.",
  "render": {
    "camera_attached": "cameraAttached",
    "selection_name": "selectionName",
    "fog_of_war": "fogOfWar",
    "kill_callouts": "interfaceKillCallouts",
    "announcements": "interfaceAnnounce",
    "chat": "interfaceChat"
  },
  "playback": {"time": "time", "paused": "paused", "length": "length", "speed": "speed"},
  "recording": {
    "recording": "recording", "codec": "codec", "start": "startTime", "end": "endTime",
    "fps": "framesPerSecond", "width": "width", "height": "height", "path": "path",
    "lossless": "lossless", "enforce_fps": "enforceFrameRate", "speed": "replaySpeed"
  },
  "values": {
    "codec": "webm",
    "extension": "webm",
    "path_is_folder": false,
    "select_by": "champion",
    "fog": null,
    "time_offset_s": 0.0,
    "team_colors": {"100": "blue", "200": "red"}
  }
}
```

- [ ] **Step 4: Create `vision/replay_api.py`**

```python
"""Client for the League game client's local Replay API (https://127.0.0.1:2999), EXECUTION_VLM_PLAN.md G1.

Works only while a replay is open in the client and game.cfg has EnableReplayApi=1 under [General].
The client serves a self-signed certificate on localhost, so certificate checks are off for 127.0.0.1 only.

  python vision/replay_api.py discover
"""
import json, ssl, sys, urllib.error, urllib.request
import config

BASE = "https://127.0.0.1:2999"
_CTX = ssl.create_default_context()
_CTX.check_hostname = False
_CTX.verify_mode = ssl.CERT_NONE


def call(method, path, body=None, timeout=15):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(BASE + path, data=data, method=method, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, context=_CTX, timeout=timeout) as r:
        raw = r.read()
    return json.loads(raw) if raw else None


def load_fields(path=None):
    return json.loads((path or config.FIELDS_FILE).read_text(encoding="utf-8"))


def missing_fields(fields, observed):
    """observed = {"render": <GET /replay/render>, "playback": ..., "recording": ...}."""
    out = []
    for section in ("render", "playback", "recording"):
        got = observed.get(section) or {}
        for logical, actual in fields[section].items():
            if actual not in got:
                out.append((section, logical, actual))
    return out


def discover():
    out = {}
    for path in ("/swagger/v3/openapi.json", "/swagger/v2/swagger.json"):
        try:
            out["spec"], out["spec_path"] = call("GET", path), path
            break
        except urllib.error.HTTPError as e:
            out.setdefault("spec_errors", []).append(f"{path}: HTTP {e.code}")
    for section in ("game", "playback", "render", "recording", "sequence"):
        try:
            out[section] = call("GET", "/replay/" + section)
        except urllib.error.HTTPError as e:
            out[section] = None
            out.setdefault("errors", []).append(f"/replay/{section}: HTTP {e.code}")
    config.DATA.mkdir(exist_ok=True)
    target = config.DATA / "replay_api_discovery.json"
    target.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("saved", target)
    for s in ("render", "playback", "recording"):
        print(f"{s}: {sorted((out.get(s) or {}).keys())}")
    miss = missing_fields(load_fields(), out)
    print("MISSING, fix vision/replay_fields.json:" if miss else "All mapped fields found.")
    for m in miss:
        print("  ", m)
    return out, miss


if __name__ == "__main__":
    if sys.argv[1:] == ["discover"]:
        try:
            discover()
        except urllib.error.URLError as e:
            sys.exit(f"Cannot reach the Replay API ({e.reason}). Is a replay open, with EnableReplayApi=1 in game.cfg?")
    else:
        print(__doc__)
```

- [ ] **Step 5: Run the test and see it pass**

Run: `python vision/test_replay_api.py`
Expected: `2/2 tests passed`

- [ ] **Step 6: G1 discovery on the owner's PC (manual, with the owner)**

1. Owner opens the League client → Profile → Match History → the 16.21 game `EUN1_4018767192` → Watch (replay downloaded in S-039). Wait until the game view shows.
2. Run: `python vision/replay_api.py discover`
   Expected: `saved ...replay_api_discovery.json`, three lines listing the real field names, then either `All mapped fields found.` or a `MISSING` list.
3. For every `MISSING` entry, open `vision_data/replay_api_discovery.json`, find the real name in the `render`/`playback`/`recording` objects (or in the `spec` schemas), and correct `vision/replay_fields.json`. Re-run until `All mapped fields found.`
4. From the spec's schema for the recording body, set `values.codec` and `values.extension` to a supported video codec (prefer webm), and set `values.path_is_folder` to `true` only if the spec describes `path` as a folder.
5. From the render schema, note whether a fog-of-war setting exists and which values it takes; if a value means "player's team only", set `values.fog` to it; otherwise leave `null`. Note whether any setting hides champion name plates.
6. Write all findings into the **Results log** (G1 rows) at the top of Part 2.

- [ ] **Step 7: Commit**

```bash
git add vision/replay_fields.json vision/replay_api.py vision/test_replay_api.py EXECUTION_VLM_PLAN.md
git commit -m "Vision proof: Replay API client, G1 discovery and confirmed field names"
```

---

### Task 4: Recorder

**Files:**
- Create: `vision/record.py`, `vision/test_record.py`

**Interfaces:**
- Consumes: `replay_api.call`, `replay_api.load_fields`, `fights.fight_file`, `demo/riot_live.load_match(match_id, platform) -> (match, timeline)`, `demo/riot_live.puuid_for(riot_id, platform) -> str`.
- Produces:
  - `record.render_body(fields, select_value) -> dict`
  - `record.playback_body(fields, t_s, paused=True) -> dict`
  - `record.recording_body(fields, start_s, end_s, out_path) -> dict`
  - `record.select_value(match, pid, fields) -> str`
  - `record.record_window(fields, start_s, end_s, out_path, select_value, call=replay_api.call, poll_s=1.0, timeout_s=None) -> pathlib.Path`
  - CLI `test`, `plan`, `fights` (see the module docstring). `plan` writes `research/vision_eval/fights/<match_id>.json`.

- [ ] **Step 1: Write the failing test `vision/test_record.py`**

```python
"""Tests for vision/record.py with a fake Replay API (no game client)."""
import pathlib, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import record, testkit

FIELDS = {
    "render": {"camera_attached": "cameraAttached", "selection_name": "selectionName", "fog_of_war": "fogOfWar",
               "kill_callouts": "interfaceKillCallouts", "announcements": "interfaceAnnounce", "chat": "interfaceChat"},
    "playback": {"time": "time", "paused": "paused", "length": "length", "speed": "speed"},
    "recording": {"recording": "recording", "codec": "codec", "start": "startTime", "end": "endTime", "fps": "framesPerSecond",
                  "width": "width", "height": "height", "path": "path", "lossless": "lossless", "enforce_fps": "enforceFrameRate",
                  "speed": "replaySpeed"},
    "values": {"codec": "webm", "extension": "webm", "path_is_folder": False, "select_by": "champion", "fog": None,
               "time_offset_s": 0.5, "team_colors": {"100": "blue", "200": "red"}}}


class FakeClient:
    """Records calls; on POST /replay/recording writes the clip (optionally under another name); GET reports busy N times."""
    def __init__(self, write_as=None, busy_polls=1):
        self.calls, self.write_as, self.busy = [], write_as, busy_polls

    def __call__(self, method, path, body=None):
        self.calls.append((method, path, body))
        if method == "POST" and path == "/replay/recording":
            target = pathlib.Path(body["path"])
            folder = target if FIELDS["values"]["path_is_folder"] else target.parent
            (folder / (self.write_as or target.name)).write_bytes(b"x" * 10)
        if method == "GET" and path == "/replay/recording":
            self.busy -= 1
            return {"recording": self.busy >= 0}
        return {}


def test_render_body_hides_kill_feed_and_skips_unknown_fog():
    assert record.render_body(FIELDS, "Lux") == {"cameraAttached": True, "selectionName": "Lux", "interfaceKillCallouts": False,
                                                 "interfaceAnnounce": False, "interfaceChat": False}
    f2 = dict(FIELDS, values=dict(FIELDS["values"], fog="order"))
    assert record.render_body(f2, "Lux")["fogOfWar"] == "order"


def test_the_time_offset_is_added_to_every_time():
    assert record.playback_body(FIELDS, 100.0)["time"] == 100.5
    r = record.recording_body(FIELDS, 100.0, 130.0, "clip.webm")
    assert (r["startTime"], r["endTime"]) == (100.5, 130.5)
    assert r["framesPerSecond"] == 30 and (r["width"], r["height"]) == (1920, 1080)
    assert pathlib.Path(r["path"]).is_absolute() and r["path"].endswith("clip.webm")


def test_recording_path_can_be_a_folder():
    f2 = dict(FIELDS, values=dict(FIELDS["values"], path_is_folder=True))
    r = record.recording_body(f2, 1.0, 2.0, "clips/a.webm")
    assert r["path"].endswith("clips")


def test_select_value_uses_champion_or_riot_name():
    m = {"info": {"participants": [{"participantId": 3, "championName": "Lux", "riotIdGameName": "SomeName"}]}}
    assert record.select_value(m, 3, FIELDS) == "Lux"
    f2 = dict(FIELDS, values=dict(FIELDS["values"], select_by="riot_name"))
    assert record.select_value(m, 3, f2) == "SomeName"


def test_record_window_posts_in_order_and_waits_until_done():
    with tempfile.TemporaryDirectory() as d:
        fake = FakeClient(busy_polls=2)
        out = record.record_window(FIELDS, 10.0, 20.0, pathlib.Path(d) / "a.webm", "Lux", call=fake, poll_s=0)
        assert out.exists()
        assert [p for m, p, _ in fake.calls if m == "POST"] == ["/replay/render", "/replay/playback", "/replay/recording"]
        assert sum(1 for m, _, _ in fake.calls if m == "GET") == 3


def test_a_file_saved_under_another_name_is_renamed():
    with tempfile.TemporaryDirectory() as d:
        fake = FakeClient(write_as="Replay-2026-10-24.webm")
        out = record.record_window(FIELDS, 10.0, 20.0, pathlib.Path(d) / "b.webm", "Lux", call=fake, poll_s=0)
        assert out.name == "b.webm" and out.exists()


if __name__ == "__main__":
    testkit.run(globals())
```

- [ ] **Step 2: Run it and see it fail**

Run: `python vision/test_record.py`
Expected: `ModuleNotFoundError: No module named 'record'`

- [ ] **Step 3: Create `vision/record.py`**

```python
"""Record fight clips from an open replay (EXECUTION_VLM_PLAN.md Section 2 and G1).

  python vision/record.py test --start 600 --end 630 --select Lux
  python vision/record.py plan   --match EUN1_4018767192 --platform eun1 --riot-id "Name#TAG"
  python vision/record.py fights --match EUN1_4018767192 --platform eun1 --riot-id "Name#TAG"

'plan' fetches the match and timeline (needs a fresh key in .riot_key) and writes research/vision_eval/fights/<match>.json.
'fights' does the same and then records every fight; the replay of that match must be open in the client.
The Riot ID is used only to find the player's participant id; it is never written to a file.
"""
import argparse, json, pathlib, sys, time
import config, fights, replay_api


def render_body(fields, select_value):
    R, v = fields["render"], fields["values"]
    body = {R["camera_attached"]: True, R["selection_name"]: select_value,
            R["kill_callouts"]: False, R["announcements"]: False, R["chat"]: False}
    if v.get("fog") is not None:
        body[R["fog_of_war"]] = v["fog"]
    return body


def playback_body(fields, t_s, paused=True):
    P = fields["playback"]
    return {P["time"]: t_s + fields["values"]["time_offset_s"], P["paused"]: paused}


def recording_body(fields, start_s, end_s, out_path):
    C, v = fields["recording"], fields["values"]
    off = v["time_offset_s"]
    target = pathlib.Path(out_path).resolve()
    return {C["recording"]: True, C["codec"]: v["codec"], C["start"]: start_s + off, C["end"]: end_s + off,
            C["fps"]: config.RECORD_FPS, C["width"]: config.RECORD_W, C["height"]: config.RECORD_H,
            C["path"]: str(target.parent if v.get("path_is_folder") else target),
            C["lossless"]: False, C["enforce_fps"]: True, C["speed"]: 1.0}


def select_value(match, pid, fields):
    p = next(x for x in match["info"]["participants"] if x["participantId"] == pid)
    return p["championName"] if fields["values"]["select_by"] == "champion" else p["riotIdGameName"]


def record_window(fields, start_s, end_s, out_path, select_value, call=replay_api.call, poll_s=1.0, timeout_s=None):
    out_path = pathlib.Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    call("POST", "/replay/render", render_body(fields, select_value))
    call("POST", "/replay/playback", playback_body(fields, start_s))
    call("POST", "/replay/recording", recording_body(fields, start_s, end_s, out_path))
    flag = fields["recording"]["recording"]
    deadline = time.time() + (timeout_s or (end_s - start_s) * 6 + 60)
    while True:
        if time.time() > deadline:
            raise TimeoutError(f"recording of {out_path.name} did not finish in time")
        time.sleep(poll_s)
        if not (call("GET", "/replay/recording") or {}).get(flag):
            break
    if not out_path.exists():   # the client may choose its own file name in that folder
        fresh = [p for p in out_path.parent.iterdir() if p.is_file() and p.stat().st_mtime >= t0 - 1]
        if not fresh:
            raise FileNotFoundError(f"recording finished but no new file appeared in {out_path.parent}")
        max(fresh, key=lambda p: p.stat().st_mtime).rename(out_path)
    return out_path


def _player(match_id, platform, riot_id):
    sys.path.insert(0, str(config.ROOT / "demo"))
    import riot_live
    match, timeline = riot_live.load_match(match_id, platform)
    puuid = riot_live.puuid_for(riot_id, platform)
    pid = next(p["participantId"] for p in match["info"]["participants"] if p["puuid"] == puuid)
    return match, timeline, pid


def write_plan(match, timeline, pid):
    doc = fights.fight_file(match, timeline, pid)
    out = config.EVAL / "fights" / f"{doc['match_id']}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(doc, indent=2), encoding="utf-8")
    print(f"{len(doc['fights'])} fights -> {out}")
    return doc


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("test")
    t.add_argument("--start", type=float, required=True)
    t.add_argument("--end", type=float, required=True)
    t.add_argument("--select", required=True)
    for name in ("plan", "fights"):
        p = sub.add_parser(name)
        p.add_argument("--match", required=True)
        p.add_argument("--platform", required=True)
        p.add_argument("--riot-id", required=True)
    a = ap.parse_args()
    fields = replay_api.load_fields()
    ext = fields["values"]["extension"]
    if a.cmd == "test":
        out = record_window(fields, a.start, a.end, config.DATA / "clips" / f"test_g1.{ext}", a.select)
        print("recorded", out, out.stat().st_size, "bytes")
        return
    match, timeline, pid = _player(a.match, a.platform, a.riot_id)
    doc = write_plan(match, timeline, pid)
    if a.cmd == "fights":
        sel = select_value(match, pid, fields)
        for f in doc["fights"]:
            out = config.DATA / "clips" / f"{f['fight_id']}.{ext}"
            if out.exists():
                print("skip", out.name)
                continue
            record_window(fields, f["start_s"], f["end_s"], out, sel)
            print("recorded", out.name)


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run the test and see it pass**

Run: `python vision/test_record.py`
Expected: `6/6 tests passed`

- [ ] **Step 5: G1 test clip on the owner's PC (manual)**

With the replay of `EUN1_4018767192` open:
1. Run: `python vision/record.py test --start 600 --end 630 --select Lux`. **Lux is an example; use the champion the owner played** (the owner says which). If the camera does not lock on the champion, set `values.select_by` to `riot_name` and use the owner's Riot game name.
   Expected: `recorded ...test_g1.webm <size> bytes`
2. Open the clip in a browser and check: camera follows the owner's champion, no kill feed, no kill announcements, picture is 1920×1080.
3. Record the outcome in the Results log. If the recording endpoint does not work at all: **stop and re-plan with the owner** (G1 failed).

- [ ] **Step 6: Commit**

```bash
git add vision/record.py vision/test_record.py vision/replay_fields.json EXECUTION_VLM_PLAN.md
git commit -m "Vision proof: recorder and G1 test clip"
```

---

### Task 5: Frames, clip size (E1) and time alignment (G1)

**Files:**
- Create: `vision/frames.py`, `vision/test_frames.py`, `vision/align.py`

**Interfaces:**
- Consumes: `record.record_window`, `replay_api.load_fields`, fights file from Task 4 (`plan`).
- Produces:
  - `frames.video_info(path) -> {"fps", "frames", "duration_s", "width", "height", "bytes"}`
  - `frames.iter_frames(path, every_s, start_s=0.0, end_s=None)` yields `(t, frame)`
  - `frames.frames_at(path, times) -> {t: frame}` (times past the end are left out)
  - `frames.scale_box(box, frame)`, `frames.crop(frame, box)` (box = `[x, y, w, h]` in 1920×1080 coordinates)
  - `frames.save_jpg(frame, path, width=None, quality=90) -> pathlib.Path`
  - `align.kill_anchors(doc, k=3) -> [kill anchor]`

- [ ] **Step 1: Install OpenCV (owner's OK first)**

Run: `python -m pip install opencv-python numpy`
Expected: `Successfully installed ...` (or "already satisfied").

- [ ] **Step 2: Write the failing test `vision/test_frames.py`**

```python
"""Tests for vision/frames.py and align.kill_anchors on a synthetic video (OpenCV needed, no game client)."""
import pathlib, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import cv2
import numpy as np
import align, frames, testkit


def make_clip(path, n=90, fps=30, size=(320, 180)):
    vw = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), fps, size)
    for i in range(n):
        vw.write(np.full((size[1], size[0], 3), (i * 2) % 256, np.uint8))
    vw.release()


def test_info_counts_frames_and_length():
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "c.avi"
        make_clip(p)
        info = frames.video_info(p)
        assert info["frames"] == 90 and abs(info["duration_s"] - 3.0) < 1e-6
        assert (info["width"], info["height"]) == (320, 180) and info["bytes"] > 0


def test_iter_frames_every_half_second():
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "c.avi"
        make_clip(p)
        assert [t for t, _ in frames.iter_frames(p, 0.5)] == [0.0, 0.5, 1.0, 1.5, 2.0, 2.5]


def test_frames_at_returns_the_right_frame_and_skips_past_the_end():
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "c.avi"
        make_clip(p)
        got = frames.frames_at(p, [1.0, 9.0])
        assert set(got) == {1.0}
        assert abs(float(got[1.0].mean()) - 60) < 4       # frame 30 was filled with 60


def test_crop_scales_1080p_boxes_to_the_frame():
    assert frames.crop(np.zeros((540, 960, 3), np.uint8), [0, 0, 192, 108]).shape[:2] == (54, 96)


def test_save_jpg_resizes_and_creates_folders():
    with tempfile.TemporaryDirectory() as d:
        out = frames.save_jpg(np.zeros((540, 960, 3), np.uint8), pathlib.Path(d) / "x" / "f.jpg", width=480)
        assert cv2.imread(str(out)).shape[:2] == (270, 480)


def test_kill_anchors_skips_objectives_and_takes_the_first_three():
    doc = {"fights": [{"anchors": [{"type": "objective", "t_s": 1}, {"type": "kill", "t_s": 2}]},
                      {"anchors": [{"type": "kill", "t_s": 3}, {"type": "kill", "t_s": 4}, {"type": "kill", "t_s": 5}]}]}
    assert [a["t_s"] for a in align.kill_anchors(doc)] == [2, 3, 4]


if __name__ == "__main__":
    testkit.run(globals())
```

- [ ] **Step 3: Run it and see it fail**

Run: `python vision/test_frames.py`
Expected: `ModuleNotFoundError: No module named 'align'` (or `frames`)

- [ ] **Step 4: Create `vision/frames.py`**

```python
"""Frames from recorded clips with OpenCV (opencv-python decodes webm/mp4 itself; no ffmpeg needed).

  python vision/frames.py info <clip>     # E1: file size, length, frame rate, resolution
"""
import pathlib, sys
import cv2
import config


def _open(path):
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise IOError(f"OpenCV cannot open {path}")
    return cap


def _fps(cap):
    return cap.get(cv2.CAP_PROP_FPS) or float(config.RECORD_FPS)


def video_info(path):
    """Counts frames by reading them (webm files often report no frame count)."""
    cap = _open(path)
    fps = _fps(cap)
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    n = 0
    while cap.grab():
        n += 1
    cap.release()
    return {"fps": fps, "frames": n, "duration_s": round(n / fps, 3), "width": w, "height": h,
            "bytes": pathlib.Path(path).stat().st_size}


def iter_frames(path, every_s, start_s=0.0, end_s=None):
    """Yields (t, frame) every `every_s` seconds of clip time, reading the file in order."""
    cap = _open(path)
    fps = _fps(cap)
    i, next_t = 0, start_s
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                return
            t = i / fps
            i += 1
            if end_s is not None and t > end_s + 1e-9:
                return
            if t + 1e-9 >= next_t:
                yield round(t, 3), frame
                next_t += every_s
    finally:
        cap.release()


def frames_at(path, times):
    """{t: frame} for each requested clip time (nearest frame). Times past the end are left out."""
    times = list(times)
    if not times:
        return {}
    cap = _open(path)
    fps = _fps(cap)
    want = {}
    for t in times:
        want.setdefault(int(round(t * fps)), []).append(t)
    out, i, last = {}, 0, max(want)
    try:
        while i <= last:
            ok, frame = cap.read()
            if not ok:
                break
            for t in want.get(i, []):
                out[t] = frame
            i += 1
    finally:
        cap.release()
    return out


def scale_box(box, frame):
    h, w = frame.shape[:2]
    sx, sy = w / config.RECORD_W, h / config.RECORD_H
    x, y, bw, bh = box
    return int(round(x * sx)), int(round(y * sy)), int(round(bw * sx)), int(round(bh * sy))


def crop(frame, box):
    """box = [x, y, w, h] in 1920x1080 coordinates, scaled to the frame's real size."""
    x, y, w, h = scale_box(box, frame)
    return frame[y:y + h, x:x + w]


def save_jpg(frame, path, width=None, quality=90):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if width and frame.shape[1] != width:
        h = int(round(frame.shape[0] * width / frame.shape[1]))
        frame = cv2.resize(frame, (width, h), interpolation=cv2.INTER_AREA)
    if not cv2.imwrite(str(path), frame, [cv2.IMWRITE_JPEG_QUALITY, quality]):
        raise IOError(f"could not write {path}")
    return path


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "info":
        info = video_info(sys.argv[2])
        info["mb"] = round(info["bytes"] / 1e6, 2)
        info["mb_per_min"] = round(info["mb"] / (info["duration_s"] / 60), 2) if info["duration_s"] else None
        print(info)
    else:
        print(__doc__)
```

- [ ] **Step 5: Create `vision/align.py`**

```python
"""G1 time-alignment check (EXECUTION_VLM_PLAN.md Section 2).

  python vision/align.py --match EUN1_4018767192 --select Lux

Needs the replay of that match open in the client and research/vision_eval/fights/<match>.json (record.py plan).
Writes vision_data/align/<match>/: kill<k>.<ext>, kill<k>_mid.jpg (the frame at the timeline's kill time) and
kill<k>_scan_<t>.jpg (every 0.25 s). Each mid frame should show the death. If not, find the first scan frame that shows
it: offset = that frame's time - 3.0. Put the median offset into vision/replay_fields.json values.time_offset_s
and run again until the mid frames show the deaths.
"""
import argparse, json
import config, frames, record, replay_api

HALF_S = 3.0


def kill_anchors(doc, k=3):
    out = []
    for f in doc["fights"]:
        out += [a for a in f["anchors"] if a["type"] == "kill"]
    return out[:k]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--match", required=True)
    ap.add_argument("--select", required=True)
    a = ap.parse_args()
    doc = json.loads((config.EVAL / "fights" / f"{a.match}.json").read_text(encoding="utf-8"))
    fields = replay_api.load_fields()
    out = config.DATA / "align" / a.match
    for k, an in enumerate(kill_anchors(doc), 1):
        clip = record.record_window(fields, an["t_s"] - HALF_S, an["t_s"] + HALF_S,
                                    out / f"kill{k}.{fields['values']['extension']}", a.select)
        mid = frames.frames_at(clip, [HALF_S]).get(HALF_S)
        if mid is not None:
            frames.save_jpg(mid, out / f"kill{k}_mid.jpg")
        for t, fr in frames.iter_frames(clip, 0.25):
            frames.save_jpg(fr, out / f"kill{k}_scan_{t:05.2f}.jpg", width=960)
        print(f"kill{k}: {an['killer']} -> {an['victim']} at {an['t_s']:.1f} s; frames in {out}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 6: Run the test and see it pass**

Run: `python vision/test_frames.py`
Expected: `6/6 tests passed`

- [ ] **Step 7: E1 and alignment on the owner's PC (manual)**

1. Run: `python vision/frames.py info vision_data/clips/test_g1.webm`
   Expected: a dict with `width 1920`, `height 1080`, about 30 fps, about 30 s, and `mb_per_min`. Write `mb_per_min` into the Results log (E1).
2. Run (owner's Riot ID, never saved): `python vision/record.py plan --match EUN1_4018767192 --platform eun1 --riot-id "<owner's Riot ID>"`
   Expected: `<n> fights -> ...research/vision_eval/fights/EUN1_4018767192.json`
3. Run: `python vision/align.py --match EUN1_4018767192 --select <owner's champion>`
4. Look at the three `kill<k>_mid.jpg` frames (the session can open them with its image viewer). If a death is not visible, find the first scan frame that shows it, compute offset = its time − 3.0, put the median offset into `values.time_offset_s`, and run step 3 again.
5. Write the final offset into the Results log.

- [ ] **Step 8: Commit**

```bash
git add vision/frames.py vision/test_frames.py vision/align.py vision/replay_fields.json research/vision_eval/fights/EUN1_4018767192.json EXECUTION_VLM_PLAN.md
git commit -m "Vision proof: frame reading, E1 clip size, G1 time alignment"
```

---

### Task 6: HUD reader and the G2 check

**Files:**
- Create: `vision/hud.py`, `vision/test_hud.py`, `vision/hud_layout.json` (measured in step 6)

**Interfaces:**
- Consumes: `frames.iter_frames`, `frames.frames_at`, `frames.crop`, `frames.save_jpg`.
- Produces:
  - `hud.load_layout(path=None) -> dict` with keys `resolution`, `abilities` (`{"Q": [x,y,w,h], ...}`), `health_bar`, `minimap`, `hud_strip`, `minimap_icon_px`, `nameplate` (`bar_h`, `bar_w`, `blur_above_px`), `blur_boxes`, `casts_from` (`"hud"` or `"vlm"`)
  - `hud.icon_state(icon_bgr) -> (v_mean, blue_ratio)`
  - `hud.detect_casts(series) -> [{"key", "t"}]`, where `series = {key: [(t, v, blue), ...]}`
  - `hud.health_fraction(bar_bgr) -> float`, `hud.health_drops(series) -> [t]`, where `series = [(t, fraction), ...]`
  - `hud.write_sensors(clip, fight_id, layout) -> dict`, written to `research/vision_eval/sensors/<fight_id>.json` as `{"fight_id", "casts": [...] | null, "drops": [t], "health": [[t, f]], "icons": {...}, "thresholds": {...}}`
  - CLI `grab`, `grid`, `draw`, `read`

- [ ] **Step 1: Write the failing test `vision/test_hud.py`**

```python
"""Tests for vision/hud.py on synthetic images and series (OpenCV needed, no game client)."""
import json, pathlib, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np
import hud, testkit


def series(spec, step=0.1, end=5.0):
    """spec(t) -> (v, blue); returns [(t, v, blue)] every `step` seconds up to `end`."""
    out, k = [], 0
    while k * step <= end + 1e-9:
        t = round(k * step, 2)
        out.append((t,) + spec(t))
        k += 1
    return out


def test_icon_state_reads_brightness_and_blueness():
    v, b = hud.icon_state(np.full((40, 40, 3), 200, np.uint8))
    assert abs(v - 200) < 1 and abs(b - 1 / 3) < 0.01
    blue = np.dstack([np.full((40, 40), 200, np.uint8), np.full((40, 40), 60, np.uint8), np.full((40, 40), 60, np.uint8)])
    assert hud.icon_state(blue)[1] > hud.BLUE_MAX


def test_one_clean_cast_is_found_at_the_drop():
    s = series(lambda t: (60, 0.33) if 1.0 <= t < 3.0 else (200, 0.33))
    assert hud.detect_casts({"Q": s}) == [{"key": "Q", "t": 1.0}]


def test_a_short_flicker_is_not_a_cast():
    s = series(lambda t: (60, 0.33) if t == 1.0 else (200, 0.33))
    assert hud.detect_casts({"Q": s}) == []


def test_an_icon_that_never_changes_has_no_cast():
    assert hud.detect_casts({"W": series(lambda t: (180, 0.33))}) == []


def test_a_blue_no_mana_icon_is_not_ready():
    def spec(t):
        if t < 1.0:
            return (180, 0.6)    # blue: not enough mana
        if t < 3.0:
            return (60, 0.33)
        if t < 4.0:
            return (200, 0.33)   # ready
        return (60, 0.33)        # cast at 4.0
    assert hud.detect_casts({"E": series(spec)}) == [{"key": "E", "t": 4.0}]


def test_health_fraction_counts_green_columns():
    bar = np.full((10, 100, 3), 40, np.uint8)
    bar[:, :40] = (0, 200, 0)
    assert abs(hud.health_fraction(bar) - 0.4) < 0.02


def test_health_drops_finds_sudden_loss_only():
    sudden = [(round(k * 0.1, 2), 1.0 if k < 20 else 0.85) for k in range(40)]
    assert hud.health_drops(sudden) == [2.0]
    slow = [(round(k * 0.1, 2), 1.0 - 0.01 * k) for k in range(40)]
    assert hud.health_drops(slow) == []


def _layout(**over):
    lay = {"resolution": [1920, 1080],
           "abilities": {"Q": [700, 980, 50, 50], "W": [760, 980, 50, 50], "E": [820, 980, 50, 50], "R": [880, 980, 50, 50]},
           "health_bar": [700, 1040, 300, 15], "minimap": [1640, 800, 280, 280], "hud_strip": [600, 960, 700, 120],
           "minimap_icon_px": 26, "nameplate": {"bar_h": [5, 12], "bar_w": [60, 150], "blur_above_px": 18},
           "blur_boxes": [], "casts_from": "hud"}
    lay.update(over)
    return lay


def test_load_layout_accepts_a_complete_file_and_rejects_bad_ones():
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "hud.json"
        p.write_text(json.dumps(_layout()))
        assert hud.load_layout(p)["casts_from"] == "hud"
        for bad in (_layout(minimap=[1800, 900, 280, 280]), _layout(casts_from="maybe"), {"resolution": [1920, 1080]}):
            p.write_text(json.dumps(bad))
            try:
                hud.load_layout(p)
                raise AssertionError(f"accepted a bad layout: {bad}")
            except ValueError:
                pass


if __name__ == "__main__":
    testkit.run(globals())
```

- [ ] **Step 2: Run it and see it fail**

Run: `python vision/test_hud.py`
Expected: `ModuleNotFoundError: No module named 'hud'`

- [ ] **Step 3: Create `vision/hud.py`**

```python
"""HUD reader (EXECUTION_VLM_PLAN.md Section 4): casts from the ability icons, health from the health bar.

  python vision/hud.py grab <clip> <seconds>        # saves vision_data/g2/frame_<seconds>.jpg
  python vision/hud.py grid <frame.jpg>             # labelled pixel grid, to measure boxes for hud_layout.json
  python vision/hud.py draw <frame.jpg>             # draws the boxes from hud_layout.json, to check them
  python vision/hud.py read <clip> <fight_id>       # writes research/vision_eval/sensors/<fight_id>.json

The thresholds below are PROPOSED and may be tuned only in the pilot (Task 14).
"""
import json, pathlib, sys
import cv2
import numpy as np
import config, frames

DROP_FRAC = 0.35          # a cast = brightness falls by more than this share of the icon's own range ...
MIN_LOW_S = 0.2           # ... and stays low at least this long
BLUE_MAX = 0.45           # an icon this blue is 'no mana', not 'ready'
HEALTH_MIN_DROP = 0.08    # share of health lost within HEALTH_WITHIN_S that counts as a hit
HEALTH_WITHIN_S = 0.4
HEALTH_MIN_GAP_S = 0.5
LAYOUT_KEYS = ("resolution", "abilities", "health_bar", "minimap", "hud_strip", "minimap_icon_px", "nameplate",
               "blur_boxes", "casts_from")


def load_layout(path=None):
    lay = json.loads(pathlib.Path(path or config.HUD_FILE).read_text(encoding="utf-8"))
    miss = [k for k in LAYOUT_KEYS if k not in lay]
    if miss:
        raise ValueError(f"hud_layout.json is missing {miss}")
    if list(lay["resolution"]) != [config.RECORD_W, config.RECORD_H]:
        raise ValueError(f"layout must be measured on {config.RECORD_W}x{config.RECORD_H} frames")
    W, H = lay["resolution"]
    for box in list(lay["abilities"].values()) + [lay["health_bar"], lay["minimap"], lay["hud_strip"]] + lay["blur_boxes"]:
        x, y, w, h = box
        if w <= 0 or h <= 0 or x < 0 or y < 0 or x + w > W or y + h > H:
            raise ValueError(f"box {box} is outside {W}x{H}")
    if sorted(lay["abilities"]) != sorted(config.ABILITY_KEYS):
        raise ValueError("abilities must be exactly Q, W, E, R")
    if lay["casts_from"] not in ("hud", "vlm"):
        raise ValueError("casts_from must be 'hud' or 'vlm'")
    for k in ("bar_h", "bar_w", "blur_above_px"):
        if k not in lay["nameplate"]:
            raise ValueError(f"nameplate needs '{k}'")
    return lay


def icon_state(icon_bgr):
    hsv = cv2.cvtColor(icon_bgr, cv2.COLOR_BGR2HSV)
    b, g, r = (float(icon_bgr[..., c].mean()) for c in range(3))
    return float(hsv[..., 2].mean()), b / (b + g + r + 1e-6)


def _stays_low(pts, i, thr, min_low_s):
    t0 = pts[i][0]
    for t, v, _ in pts[i:]:
        if v >= thr:
            return False
        if t - t0 >= min_low_s - 1e-9:
            return True
    return False


def detect_casts(series, drop_frac=DROP_FRAC, min_low_s=MIN_LOW_S, blue_max=BLUE_MAX):
    """series = {key: [(t, v, blue), ...]} in time order -> [{'key', 't'}] sorted by time."""
    casts = []
    for key, pts in series.items():
        vs = [v for _, v, _ in pts]
        if not vs or max(vs) - min(vs) < 10:   # never changed: never cast, or on cooldown the whole clip
            continue
        thr = max(vs) - drop_frac * (max(vs) - min(vs))
        ready = False
        for i, (t, v, b) in enumerate(pts):
            low = v < thr
            if ready and low and _stays_low(pts, i, thr, min_low_s):
                casts.append({"key": key, "t": t})
            ready = (not low) and b <= blue_max
    return sorted(casts, key=lambda c: (c["t"], c["key"]))


def health_fraction(bar_bgr):
    hsv = cv2.cvtColor(bar_bgr, cv2.COLOR_BGR2HSV)
    green = (hsv[..., 0] >= 35) & (hsv[..., 0] <= 85) & (hsv[..., 1] >= 80) & (hsv[..., 2] >= 80)
    return float((green.mean(axis=0) > 0.5).mean())


def health_drops(series, min_drop=HEALTH_MIN_DROP, within_s=HEALTH_WITHIN_S, min_gap_s=HEALTH_MIN_GAP_S):
    """series = [(t, fraction), ...] -> times where health fell by at least min_drop within within_s."""
    out = []
    for i, (t, f) in enumerate(series):
        prev = [g for (u, g) in series[:i] if t - within_s - 1e-9 <= u < t]
        if prev and max(prev) - f >= min_drop - 1e-9 and (not out or t - out[-1] >= min_gap_s):
            out.append(t)
    return out


def read_series(clip, lay, step=None):
    icons, health = {k: [] for k in config.ABILITY_KEYS}, []
    for t, fr in frames.iter_frames(clip, step or config.HUD_STEP_S):
        for k, box in lay["abilities"].items():
            v, b = icon_state(frames.crop(fr, box))
            icons[k].append((t, v, b))
        health.append((t, health_fraction(frames.crop(fr, lay["health_bar"]))))
    return icons, health


def write_sensors(clip, fight_id, lay):
    icons, health = read_series(clip, lay)
    doc = {"fight_id": fight_id,
           "casts": detect_casts(icons) if lay["casts_from"] == "hud" else None,
           "drops": health_drops(health),
           "health": [[t, round(f, 3)] for t, f in health],
           "icons": {k: [[t, round(v, 1), round(b, 3)] for t, v, b in s] for k, s in icons.items()},
           "thresholds": {"DROP_FRAC": DROP_FRAC, "MIN_LOW_S": MIN_LOW_S, "BLUE_MAX": BLUE_MAX,
                          "HEALTH_MIN_DROP": HEALTH_MIN_DROP, "HEALTH_WITHIN_S": HEALTH_WITHIN_S, "HEALTH_MIN_GAP_S": HEALTH_MIN_GAP_S}}
    out = config.EVAL / "sensors" / f"{fight_id}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(doc), encoding="utf-8")
    return doc


def draw_grid(img, step=20, label_every=100):
    out = img.copy()
    h, w = out.shape[:2]
    for x in range(0, w, step):
        major = x % label_every == 0
        cv2.line(out, (x, 0), (x, h - 1), (0, 255, 255) if major else (90, 90, 90), 1)
        if major:
            cv2.putText(out, str(x), (x + 2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
    for y in range(0, h, step):
        major = y % label_every == 0
        cv2.line(out, (0, y), (w - 1, y), (0, 255, 255) if major else (90, 90, 90), 1)
        if major:
            cv2.putText(out, str(y), (2, y + 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
    return out


def draw_boxes(img, lay):
    out = img.copy()
    named = [(f"ability {k}", b) for k, b in lay["abilities"].items()]
    named += [("health_bar", lay["health_bar"]), ("minimap", lay["minimap"]), ("hud_strip", lay["hud_strip"])]
    named += [(f"blur {i}", b) for i, b in enumerate(lay["blur_boxes"])]
    for name, box in named:
        x, y, w, h = frames.scale_box(box, out)
        cv2.rectangle(out, (x, y), (x + w, y + h), (0, 0, 255), 2)
        cv2.putText(out, name, (x, max(12, y - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 255), 1)
    return out


def main(argv):
    if len(argv) == 3 and argv[0] == "grab":
        t = float(argv[2])
        fr = frames.frames_at(argv[1], [t]).get(t)
        if fr is None:
            sys.exit("no frame at that time")
        print(frames.save_jpg(fr, config.DATA / "g2" / f"frame_{t:07.2f}.jpg"))
    elif len(argv) == 2 and argv[0] in ("grid", "draw"):
        img = cv2.imread(argv[1])
        out = draw_grid(img) if argv[0] == "grid" else draw_boxes(img, load_layout())
        target = pathlib.Path(argv[1]).with_name(pathlib.Path(argv[1]).stem + f"_{argv[0]}.png")
        cv2.imwrite(str(target), out)
        print(target)
    elif len(argv) == 3 and argv[0] == "read":
        doc = write_sensors(argv[1], argv[2], load_layout())
        print(f"casts: {doc['casts']}\ndrops: {doc['drops']}")
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
```

- [ ] **Step 4: Run the test and see it pass**

Run: `python vision/test_hud.py`
Expected: `8/8 tests passed`

- [ ] **Step 5: Commit the code**

```bash
git add vision/hud.py vision/test_hud.py
git commit -m "Vision proof: HUD reader (casts, health) with tests"
```

- [ ] **Step 6: G2 on the owner's PC: measure the layout and check that cooldowns are visible (manual)**

1. `python vision/hud.py grab vision_data/clips/test_g1.webm 10` then `python vision/hud.py grid vision_data/g2/frame_0010.00.jpg`. Open the `_grid.png` image (the session can view it).
2. Read off, in 1920×1080 pixels: each ability icon Q/W/E/R; the champion's own health bar on the HUD; the minimap; a `hud_strip` box covering the ability bar plus health bar; the minimap icon diameter (`minimap_icon_px`); the height and width range of the coloured health bars floating above champions (`nameplate.bar_h`, `nameplate.bar_w`); how far above those bars the names sit (`blur_above_px`); and any fixed panel that shows player names (`blur_boxes`, may be empty).
3. Write `vision/hud_layout.json` with exactly these keys, filling in the measured numbers. **Use the measured numbers, not the example numbers from `test_hud.py`.**

```json
{
  "resolution": [1920, 1080],
  "abilities": {"Q": [x, y, w, h], "W": [x, y, w, h], "E": [x, y, w, h], "R": [x, y, w, h]},
  "health_bar": [x, y, w, h],
  "minimap": [x, y, w, h],
  "hud_strip": [x, y, w, h],
  "minimap_icon_px": 26,
  "nameplate": {"bar_h": [min, max], "bar_w": [min, max], "blur_above_px": 18},
  "blur_boxes": [],
  "casts_from": "hud"
}
```

4. `python vision/hud.py draw vision_data/g2/frame_0010.00.jpg` and confirm that every box sits on its target. Fix and repeat until it does.
5. **G2 check:** grab one frame just before and one just after a cast that is visible in the test clip. Look at that ability icon: does it go dark or show a cooldown number? If it does, keep `"casts_from": "hud"`. If it does not, set `"casts_from": "vlm"`: casts will then be found by the vision model (approach A for that part only, Section 1).
6. If `casts_from` is `hud`: `python vision/hud.py read vision_data/clips/test_g1.webm test_g1`, and check that the cast from step 5 is listed within 0.3 s. If it is not, look at the `icons` series in `research/vision_eval/sensors/test_g1.json` and adjust `DROP_FRAC` / `MIN_LOW_S` / `BLUE_MAX` (this is still pre-pilot calibration on a non-scored clip). Delete `research/vision_eval/sensors/test_g1.json` afterwards; it is not part of any set.
7. Write the G2 rows of the Results log.

- [ ] **Step 7: Commit the layout**

```bash
git add vision/hud_layout.json vision/hud.py EXECUTION_VLM_PLAN.md
git commit -m "Vision proof: measured HUD layout and G2 result"
```

---

### Task 7: Minimap reader

**Files:**
- Create: `vision/minimap.py`, `vision/test_minimap.py`

**Interfaces:**
- Consumes: `hud.load_layout`, `frames.frames_at`, `frames.crop`, fights files.
- Produces:
  - `minimap.locate(minimap_bgr, templates, min_score=MIN_SCORE) -> {champion: (x_px, y_px, score)}`
  - `minimap.templates(champions, version, size_px) -> {champion: icon_bgr}` (Data Dragon icons cached in `vision_data/icons/`)
  - `minimap.to_map_units(x_px, y_px, w_px, h_px) -> (x, y)`
  - CLI `python vision/minimap.py check <match_id>` → `research/vision_eval/minimap_check_<match_id>.json` (run in Task 14)

- [ ] **Step 1: Write the failing test `vision/test_minimap.py`**

```python
"""Tests for vision/minimap.py on a synthetic minimap (OpenCV needed, no network)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np
import minimap, testkit


def test_locate_finds_a_pasted_icon_and_ignores_an_absent_one():
    rng = np.random.default_rng(7)
    mm = rng.integers(0, 256, (200, 200, 3), dtype=np.uint8)
    a = rng.integers(0, 256, (20, 20, 3), dtype=np.uint8)
    b = rng.integers(0, 256, (20, 20, 3), dtype=np.uint8)
    mm[60:80, 50:70] = a
    found = minimap.locate(mm, {"Lux": a, "Kayn": b})
    assert "Kayn" not in found, found
    x, y, score = found["Lux"]
    assert abs(x - 60) <= 1 and abs(y - 70) <= 1 and score > 0.95


def test_minimap_pixels_to_map_units():
    assert minimap.to_map_units(100, 0, 200, 200) == (7435.0, 14870.0)
    assert minimap.to_map_units(0, 200, 200, 200) == (0.0, 0.0)


if __name__ == "__main__":
    testkit.run(globals())
```

- [ ] **Step 2: Run it and see it fail**

Run: `python vision/test_minimap.py`
Expected: `ModuleNotFoundError: No module named 'minimap'`

- [ ] **Step 3: Create `vision/minimap.py`**

```python
"""Minimap reader (EXECUTION_VLM_PLAN.md Section 4): champion icon positions by template matching.

  python vision/minimap.py check <match_id>    # icon positions vs exact kill positions from the timeline (run in the pilot)
"""
import json, statistics, sys, urllib.request
import cv2
import numpy as np
import config, frames

MIN_SCORE = 0.6    # PROPOSED (TM_CCOEFF_NORMED with a circular mask)


def circle_mask(size):
    m = np.zeros((size, size), np.uint8)
    cv2.circle(m, (size // 2, size // 2), max(1, size // 2 - 1), 255, -1)
    return m


def fetch_icon(champion_id, version):
    """Data Dragon square icon (match data champion names are Data Dragon ids), cached in vision_data/icons/<version>/."""
    f = config.DATA / "icons" / version / f"{champion_id}.png"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        url = f"https://ddragon.leagueoflegends.com/cdn/{version}/img/champion/{champion_id}.png"
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "thesis-vision"}), timeout=30) as r:
            f.write_bytes(r.read())
    img = cv2.imread(str(f))
    if img is None:
        raise IOError(f"cannot read {f}")
    return img


def templates(champions, version, size_px):
    return {c: cv2.resize(fetch_icon(c, version), (size_px, size_px), interpolation=cv2.INTER_AREA) for c in champions}


def locate(minimap_bgr, tpls, min_score=MIN_SCORE):
    """{champion: (x_px, y_px, score)} for icons found with score >= min_score (x, y = icon centre)."""
    out = {}
    for name, tpl in tpls.items():
        size = tpl.shape[0]
        if minimap_bgr.shape[0] < size or minimap_bgr.shape[1] < size:
            continue
        res = cv2.matchTemplate(minimap_bgr, tpl, cv2.TM_CCOEFF_NORMED, mask=circle_mask(size))
        res = np.nan_to_num(res, nan=-1.0, posinf=-1.0, neginf=-1.0)
        _, score, _, (x, y) = cv2.minMaxLoc(res)
        if score >= min_score:
            out[name] = (x + size / 2.0, y + size / 2.0, float(score))
    return out


def to_map_units(x_px, y_px, w_px, h_px, map_max=config.MAP_MAX):
    """Minimap pixels (y grows downwards) -> game map units (y grows upwards)."""
    return x_px / w_px * map_max, (1.0 - y_px / h_px) * map_max


def check(match_id):
    import hud
    lay = hud.load_layout()
    doc = json.loads((config.EVAL / "fights" / f"{match_id}.json").read_text(encoding="utf-8"))
    tpls = templates(doc["roster"]["teams"]["100"] + doc["roster"]["teams"]["200"], doc["patch"] + ".1", lay["minimap_icon_px"])
    rows = []
    for f in doc["fights"]:
        clip = next((config.DATA / "clips").glob(f["fight_id"] + ".*"), None)
        if clip is None:
            continue
        for a in f["anchors"]:
            if a["type"] != "kill":
                continue
            t = round(a["t_s"] - f["start_s"] - 0.3, 3)      # just before the death, while the icon is still shown
            fr = frames.frames_at(clip, [t]).get(t)
            if fr is None:
                continue
            mm = frames.crop(fr, lay["minimap"])
            hit = locate(mm, {a["victim"]: tpls[a["victim"]]}).get(a["victim"])
            if hit is None:
                rows.append({"fight_id": f["fight_id"], "victim": a["victim"], "found": False})
                continue
            ux, uy = to_map_units(hit[0], hit[1], mm.shape[1], mm.shape[0])
            err = ((ux - a["position"][0]) ** 2 + (uy - a["position"][1]) ** 2) ** 0.5
            rows.append({"fight_id": f["fight_id"], "victim": a["victim"], "found": True, "score": round(hit[2], 3),
                         "error_units": round(err)})
    errs = [r["error_units"] for r in rows if r["found"]]
    summary = {"kills": len(rows), "found": len(errs), "median_error_units": statistics.median(errs) if errs else None,
               "min_score": MIN_SCORE, "rows": rows}
    out = config.EVAL / f"minimap_check_{match_id}.json"
    out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print({k: v for k, v in summary.items() if k != "rows"})
    return summary


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "check":
        check(sys.argv[2])
    else:
        print(__doc__)
```

- [ ] **Step 4: Run the test and see it pass**

Run: `python vision/test_minimap.py`
Expected: `2/2 tests passed`

- [ ] **Step 5: Commit**

```bash
git add vision/minimap.py vision/test_minimap.py
git commit -m "Vision proof: minimap icon reader and timeline check"
```

---

### Task 8: Blur names before frames go to any model

**Files:**
- Create: `vision/redact.py`, `vision/test_redact.py`

**Interfaces:**
- Consumes: layout keys `resolution`, `nameplate`, `blur_boxes`.
- Produces: `redact.bar_boxes(frame_bgr, bar_h, bar_w) -> [(x, y, w, h)]`; `redact.redact(frame_bgr, layout) -> frame_bgr` (a blurred copy).

- [ ] **Step 1: Write the failing test `vision/test_redact.py`**

```python
"""Tests for vision/redact.py on a synthetic frame (OpenCV needed)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np
import redact, testkit

LAYOUT = {"resolution": [1920, 1080], "nameplate": {"bar_h": [5, 12], "bar_w": [60, 150], "blur_above_px": 18},
          "blur_boxes": [[0, 0, 100, 100]]}


def frame():
    rng = np.random.default_rng(1)
    fr = np.zeros((1080, 1920, 3), np.uint8)
    fr[300:308, 500:600] = (0, 0, 220)                                    # a red health bar, 100 x 8
    fr[282:298, 500:600] = rng.integers(0, 2, (16, 100, 1)) * 255         # 'name' pixels above it
    fr[0:100, 0:100] = rng.integers(0, 2, (100, 100, 1)) * 255            # a fixed panel with names
    return fr


def test_finds_exactly_the_health_bar():
    assert redact.bar_boxes(frame(), (5, 12), (60, 150)) == [(500, 300, 100, 8)]


def test_blurs_the_name_strip_and_fixed_boxes_but_not_the_bar():
    fr = frame()
    out = redact.redact(fr, LAYOUT)
    assert out[282:298, 500:600].std() < 0.5 * fr[282:298, 500:600].std()
    assert out[0:100, 0:100].std() < 0.5 * fr[0:100, 0:100].std()
    assert (out[300:308, 500:600] == fr[300:308, 500:600]).all()
    assert (fr[282:298, 500:600] != out[282:298, 500:600]).any()     # the input frame itself is not changed


if __name__ == "__main__":
    testkit.run(globals())
```

- [ ] **Step 2: Run it and see it fail**

Run: `python vision/test_redact.py`
Expected: `ModuleNotFoundError: No module named 'redact'`

- [ ] **Step 3: Create `vision/redact.py`**

```python
"""Blur other players' names before frames go to any model (EXECUTION_VLM_PLAN.md Section 6).

All three models get the same blurred frames. Names sit just above the coloured health bars over champions:
the bars are found by colour and size (sizes from hud_layout.json 'nameplate') and a strip above each is blurred,
plus any fixed boxes listed in 'blur_boxes'.
"""
import cv2
import numpy as np

BAR_COLOURS = [((35, 80, 80), (85, 255, 255)),      # green
               ((95, 80, 80), (130, 255, 255)),     # blue
               ((0, 80, 80), (10, 255, 255)),       # red (hue wraps around 0)
               ((170, 80, 80), (179, 255, 255))]


def bar_boxes(frame_bgr, bar_h, bar_w):
    hsv = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2HSV)
    mask = np.zeros(hsv.shape[:2], np.uint8)
    for lo, hi in BAR_COLOURS:
        mask |= cv2.inRange(hsv, np.array(lo, np.uint8), np.array(hi, np.uint8))
    n, _, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    out = []
    for i in range(1, n):
        x, y, w, h, area = (int(v) for v in stats[i])
        if bar_h[0] <= h <= bar_h[1] and bar_w[0] <= w <= bar_w[1] and area >= 0.6 * w * h:
            out.append((x, y, w, h))
    return out


def redact(frame_bgr, layout):
    """A copy of the frame with name strips and fixed boxes blurred. Layout sizes are scaled to the frame."""
    out = frame_bgr.copy()
    H, W = out.shape[:2]
    sx, sy = W / layout["resolution"][0], H / layout["resolution"][1]
    npl = layout["nameplate"]
    bar_h = (npl["bar_h"][0] * sy, npl["bar_h"][1] * sy)
    bar_w = (npl["bar_w"][0] * sx, npl["bar_w"][1] * sx)
    above = int(round(npl["blur_above_px"] * sy))
    boxes = [(x - 4, y - above, w + 8, above) for x, y, w, h in bar_boxes(out, bar_h, bar_w)]
    boxes += [(int(x * sx), int(y * sy), int(w * sx), int(h * sy)) for x, y, w, h in layout["blur_boxes"]]
    for x, y, w, h in boxes:
        x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
        if x1 > x0 and y1 > y0:
            out[y0:y1, x0:x1] = cv2.GaussianBlur(out[y0:y1, x0:x1], (0, 0), sigmaX=6)
    return out
```

- [ ] **Step 4: Run the test and see it pass**

Run: `python vision/test_redact.py`
Expected: `2/2 tests passed`

- [ ] **Step 5: Check on a real frame (owner's PC)**

`python -c "import sys; sys.path.insert(0,'vision'); import cv2, hud, redact; f=cv2.imread('vision_data/g2/frame_0010.00.jpg'); cv2.imwrite('vision_data/g2/frame_redacted.jpg', redact.redact(f, hud.load_layout()))"`. Open `frame_redacted.jpg`: names above health bars must be unreadable and the health bars still visible. If names stay readable, adjust `nameplate` in `hud_layout.json` and repeat.

- [ ] **Step 6: Commit**

```bash
git add vision/redact.py vision/test_redact.py vision/hud_layout.json
git commit -m "Vision proof: blur player names before frames reach any model"
```

---

### Task 9: The questions (groups A–D)

**Files:**
- Create: `vision/questions.py`, `vision/test_questions.py`

**Interfaces:**
- Consumes: `config.POS_CATEGORIES`, `config.ABILITY_KEYS`; roster from `fights.roster`; colours from `replay_fields.json` `values.team_colors`.
- Produces (each returns `{"group", "system", "user", "schema", "images"}`):
  - `questions.group_a(roster, colours, images, times)` → answer `{"fight_happening": yes|no|cant_tell, "deaths": [{"victim", "killer", "frame"}]}`
  - `questions.group_b(roster, colours, key, cast_frame, images, times)` → `{"aimed_at_enemy_champion", "hit_enemy_champion"}`
  - `questions.group_c(roster, colours, hit_frame, images, times)` → `{"hit_by_enemy_ability", "visible_before_hit", "could_have_moved_out", "caster"}`
  - `questions.group_d(roster, colours, first_image, minimap_image, first="screen")` → `{"assessment": fine|problem|cant_tell, "problems": [category]}`
  - `questions.cast_finding(roster, colours, images, times)` → `{"casts": [{"key", "frame"}]}` (used only if `casts_from` is `vlm`)
  - `questions.enemies(roster) -> [str]`, `questions.POS_ANSWERS`

- [ ] **Step 1: Write the failing test `vision/test_questions.py`**

```python
"""Tests for vision/questions.py (pure)."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import config, questions, testkit

ROSTER = {"player": "Lux", "player_team": "100",
          "teams": {"100": ["Lux", "Kayn", "Ezreal", "Morgana", "Gangplank"], "200": ["Vex", "Caitlyn", "Rammus", "Malzahar", "Tryndamere"]}}
COLOURS = {"100": "blue", "200": "red"}


def test_group_a_offers_every_champion_and_cant_tell():
    q = questions.group_a(ROSTER, COLOURS, ["a.jpg", "b.jpg"], [0.0, 0.5])
    item = q["schema"]["properties"]["deaths"]["items"]["properties"]
    assert item["victim"]["enum"] == ROSTER["teams"]["100"] + ROSTER["teams"]["200"] + ["cant_tell"]
    assert "minion_or_tower" in item["killer"]["enum"] and item["frame"]["maximum"] == 2
    assert "Frame 2 is at 0.50 s." in q["user"] and q["images"] == ["a.jpg", "b.jpg"]


def test_roster_text_names_the_player_and_team_colour():
    assert questions.roster_text(ROSTER, COLOURS).startswith("Your champion: Lux (blue team).")


def test_group_b_says_which_frame_and_key():
    q = questions.group_b(ROSTER, COLOURS, "Q", 4, ["x.jpg"] * 16, [round(0.1 * k, 1) for k in range(16)])
    assert "casts its Q ability at frame 4" in q["user"]
    assert set(q["schema"]["properties"]) == {"aimed_at_enemy_champion", "hit_enemy_champion"}


def test_group_c_caster_is_an_enemy_or_cant_tell():
    q = questions.group_c(ROSTER, COLOURS, 9, ["x.jpg"] * 9, [0.125 * k for k in range(9)])
    assert q["schema"]["properties"]["caster"]["enum"] == ROSTER["teams"]["200"] + ["cant_tell"]


def test_group_d_categories_match_the_label_categories():
    q = questions.group_d(ROSTER, COLOURS, "s.jpg", "m.jpg")
    assert q["schema"]["properties"]["problems"]["items"]["enum"] == config.POS_CATEGORIES[:-1]
    assert sorted(questions.POS_HELP) == sorted(config.POS_CATEGORIES[:-1])
    assert q["images"] == ["s.jpg", "m.jpg"] and "game screen" in q["user"]
    assert "HUD strip" in questions.group_d(ROSTER, COLOURS, "h.jpg", "m.jpg", first="hud")["user"]


def test_every_question_allows_cant_tell():
    qs = [questions.group_a(ROSTER, COLOURS, ["a"], [0.0]), questions.group_b(ROSTER, COLOURS, "W", 1, ["a"], [0.0]),
          questions.group_c(ROSTER, COLOURS, 1, ["a"], [0.0]), questions.group_d(ROSTER, COLOURS, "a", "b")]
    for q in qs:
        assert "cant_tell" in json.dumps(q["schema"]), q["group"]
    assert questions.cast_finding(ROSTER, COLOURS, ["a"], [0.0])["schema"]["properties"]["casts"]["items"]["properties"]["key"]["enum"] == config.ABILITY_KEYS


if __name__ == "__main__":
    testkit.run(globals())
```

- [ ] **Step 2: Run it and see it fail**

Run: `python vision/test_questions.py`
Expected: `ModuleNotFoundError: No module named 'questions'`

- [ ] **Step 3: Create `vision/questions.py`**

```python
"""Closed questions for the vision models (EXECUTION_VLM_PLAN.md Section 4). Every question allows cant_tell.

Each function returns {"group", "system", "user", "schema", "images"}; vlm.ask() sends it to any of the models.
"""
import config

YN = {"type": "string", "enum": ["yes", "no", "cant_tell"]}
POS_ANSWERS = [c for c in config.POS_CATEGORIES if c != "other"]
POS_HELP = {"ahead_of_team": "further forward towards the enemies than all of its allies",
            "alone": "no allied champion near it",
            "in_range_of_several": "within reach of three or more enemy champions",
            "unwarded_bush_or_fog": "walking into a bush or a dark (fogged) area without vision",
            "cut_off": "enemies stand between it and its team or its escape path"}
SYSTEM = ("You look at frames from a League of Legends replay. The camera follows one champion, called 'your champion'. "
          "Answer only from what is visible in the frames. If something is not clearly visible, answer cant_tell. "
          "Do not guess from game knowledge. Reply with JSON only.")


def all_names(roster):
    return roster["teams"]["100"] + roster["teams"]["200"]


def enemies(roster):
    return roster["teams"]["200" if roster["player_team"] == "100" else "100"]


def roster_text(roster, colours):
    parts = [f"Your champion: {roster['player']} ({colours[roster['player_team']]} team)."]
    for t in ("100", "200"):
        parts.append(f"{colours[t].capitalize()} team: {', '.join(roster['teams'][t])}.")
    return " ".join(parts)


def frames_text(times):
    return " ".join(f"Frame {i + 1} is at {t:.2f} s." for i, t in enumerate(times))


def _q(group, user, schema, images):
    return {"group": group, "system": SYSTEM, "user": user, "schema": schema, "images": list(images)}


def group_a(roster, colours, images, times):
    names = all_names(roster)
    schema = {"type": "object", "required": ["fight_happening", "deaths"], "properties": {
        "fight_happening": YN,
        "deaths": {"type": "array", "items": {"type": "object", "required": ["victim", "killer", "frame"], "properties": {
            "victim": {"type": "string", "enum": names + ["cant_tell"]},
            "killer": {"type": "string", "enum": names + ["minion_or_tower", "cant_tell"]},
            "frame": {"type": "integer", "minimum": 1, "maximum": len(images)}}}}}}
    user = (f"{roster_text(roster, colours)} {frames_text(times)}\n"
            "Question 1 (fight_happening): are champions of both teams fighting each other in these frames "
            "(abilities or attacks on each other)?\n"
            "Question 2 (deaths): does any champion die in these frames? For each death give the champion that died, "
            "the champion that got the kill, and the first frame where the death is visible. Use only the names listed above. "
            "If no one dies, give an empty list.")
    return _q("A", user, schema, images)


def group_b(roster, colours, key, cast_frame, images, times):
    schema = {"type": "object", "required": ["aimed_at_enemy_champion", "hit_enemy_champion"],
              "properties": {"aimed_at_enemy_champion": YN, "hit_enemy_champion": YN}}
    user = (f"{roster_text(roster, colours)} {frames_text(times)}\n"
            f"Your champion casts its {key} ability at frame {cast_frame}.\n"
            "Question 1 (aimed_at_enemy_champion): was this ability aimed at an enemy champion "
            "(not at minions, monsters or walls, and not used only to move)?\n"
            "Question 2 (hit_enemy_champion): did it hit an enemy champion?")
    return _q("B", user, schema, images)


def group_c(roster, colours, hit_frame, images, times):
    schema = {"type": "object", "required": ["hit_by_enemy_ability", "visible_before_hit", "could_have_moved_out", "caster"],
              "properties": {"hit_by_enemy_ability": YN, "visible_before_hit": YN, "could_have_moved_out": YN,
                             "caster": {"type": "string", "enum": enemies(roster) + ["cant_tell"]}}}
    user = (f"{roster_text(roster, colours)} {frames_text(times)}\n"
            f"Your champion loses health at frame {hit_frame}.\n"
            "Question 1 (hit_by_enemy_ability): was it hit by an enemy champion's ability (not a basic attack, minion or tower)?\n"
            "Question 2 (visible_before_hit): was that ability visible coming towards your champion before it hit "
            "(for example a projectile or a marked area on the ground)?\n"
            "Question 3 (could_have_moved_out): could your champion have moved out of it in time?\n"
            "Question 4 (caster): which enemy champion cast it?")
    return _q("C", user, schema, images)


def group_d(roster, colours, first_image, minimap_image, first="screen"):
    schema = {"type": "object", "required": ["assessment", "problems"], "properties": {
        "assessment": {"type": "string", "enum": ["fine", "problem", "cant_tell"]},
        "problems": {"type": "array", "items": {"type": "string", "enum": POS_ANSWERS}}}}
    what = "the game screen" if first == "screen" else "the bottom HUD strip"
    options = " ".join(f"{k}: {v}." for k, v in POS_HELP.items())
    user = (f"{roster_text(roster, colours)}\nThe first image is {what}; the second image is the minimap.\n"
            f"Is your champion badly positioned at this moment? Options: {options}\n"
            "Answer assessment = fine if none apply, problem with the list of options that apply, or cant_tell.")
    return _q("D", user, schema, [first_image, minimap_image])


def cast_finding(roster, colours, images, times):
    """Used only when G2 failed (casts_from = 'vlm'): the model finds the casts itself (approach A for that part)."""
    schema = {"type": "object", "required": ["casts"], "properties": {"casts": {"type": "array", "items": {
        "type": "object", "required": ["key", "frame"], "properties": {
            "key": {"type": "string", "enum": config.ABILITY_KEYS},
            "frame": {"type": "integer", "minimum": 1, "maximum": len(images)}}}}}}
    user = (f"{roster_text(roster, colours)} {frames_text(times)}\n"
            "Which of your champion's abilities (Q, W, E, R) does it cast in these frames? For each cast give the key and "
            "the first frame where it is visible. If you cannot tell, give an empty list.")
    return _q("cast_finding", user, schema, images)
```

- [ ] **Step 4: Run the test and see it pass**

Run: `python vision/test_questions.py`
Expected: `6/6 tests passed`

- [ ] **Step 5: Commit**

```bash
git add vision/questions.py vision/test_questions.py
git commit -m "Vision proof: closed questions and schemas for groups A-D"
```

---

### Task 10: One client for all three models

**Files:**
- Create: `vision/vlm.py`, `vision/test_vlm.py`

**Interfaces:**
- Consumes: question dicts from Task 9; `config.DATA`, `config.GEMINI_KEY_FILE`.
- Produces:
  - `vlm.parse_spec(spec) -> (backend, model)` for `"ollama:<tag>"` or `"gemini:<model>"`
  - `vlm.slug(spec) -> str` (folder name for answer files)
  - `vlm.gemini_schema(schema) -> dict`
  - `vlm.ask(spec, q, seed=7, post=_post) -> {"answer": dict | None, "raw": str, "seconds": float, "error": str | None}`. It raises `ValueError` if any image is outside `vision_data/redacted/`.
  - CLI `python vision/vlm.py smoke <spec> <image.jpg>`

- [ ] **Step 1: Write the failing test `vision/test_vlm.py`**

```python
"""Tests for vision/vlm.py with a fake transport (no network, no model)."""
import json, pathlib, shutil, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import config, testkit, vlm

TEST_DIR = config.DATA / "redacted" / "_test_vlm"


def frames(n):
    TEST_DIR.mkdir(parents=True, exist_ok=True)
    out = []
    for i in range(n):
        p = TEST_DIR / f"f{i}.jpg"
        p.write_bytes(b"\xff\xd8fake" + bytes([i]))
        out.append(p)
    return out


def question(images):
    return {"group": "B", "system": "sys", "user": "usr", "images": images,
            "schema": {"type": "object", "required": ["x"], "properties": {"x": {"type": "integer", "minimum": 1, "maximum": 3}}}}


class Fake:
    def __init__(self, reply):
        self.reply, self.seen = reply, []

    def __call__(self, url, body, headers):
        self.seen.append((url, body, headers))
        return self.reply


def test_parse_spec_and_slug():
    assert vlm.parse_spec("ollama:qwen3-vl:8b") == ("ollama", "qwen3-vl:8b")
    assert vlm.slug("gemini:gemini-2.5-flash") == "gemini_gemini-2.5-flash"


def test_unredacted_images_are_refused():
    try:
        vlm.ask("ollama:x", question([config.ROOT / "README.md"]), post=Fake({}))
        raise AssertionError("an image outside vision_data/redacted was accepted")
    except ValueError:
        pass


def test_ollama_request_has_images_schema_and_zero_temperature():
    fake = Fake({"message": {"content": json.dumps({"x": 2})}})
    r = vlm.ask("ollama:qwen3-vl:8b", question(frames(2)), post=fake)
    url, body, _ = fake.seen[0]
    assert url == vlm.OLLAMA and body["model"] == "qwen3-vl:8b" and body["options"]["temperature"] == 0
    assert len(body["messages"][1]["images"]) == 2 and body["format"]["properties"]["x"]["type"] == "integer"
    assert r["answer"] == {"x": 2} and r["error"] is None


def test_gemini_schema_is_uppercased_and_drops_unsupported_keys():
    s = vlm.gemini_schema({"type": "object", "required": ["x"],
                           "properties": {"x": {"type": "integer", "minimum": 1, "enum": [1, 2]}}})
    assert s == {"type": "OBJECT", "required": ["x"], "properties": {"x": {"type": "INTEGER", "enum": [1, 2]}}}


def test_gemini_request_uses_the_key_header():
    TEST_DIR.mkdir(parents=True, exist_ok=True)
    key_file = TEST_DIR / "key.txt"
    key_file.write_text("k123")
    old, config.GEMINI_KEY_FILE = config.GEMINI_KEY_FILE, key_file
    try:
        fake = Fake({"candidates": [{"content": {"parts": [{"text": json.dumps({"x": 1})}]}}]})
        r = vlm.ask("gemini:gemini-2.5-flash", question(frames(1)), post=fake)
        url, body, headers = fake.seen[0]
        assert url.endswith("/gemini-2.5-flash:generateContent") and headers == {"x-goog-api-key": "k123"}
        assert body["generationConfig"]["temperature"] == 0 and len(body["contents"][0]["parts"]) == 2
        assert r["answer"] == {"x": 1}
    finally:
        config.GEMINI_KEY_FILE = old


def test_a_non_json_answer_is_recorded_as_an_error():
    r = vlm.ask("ollama:m", question(frames(1)), post=Fake({"message": {"content": "not json"}}))
    assert r["answer"] is None and "JSON" in r["error"]


def test_zz_cleanup():
    shutil.rmtree(TEST_DIR, ignore_errors=True)


if __name__ == "__main__":
    testkit.run(globals())
```

- [ ] **Step 2: Run it and see it fail**

Run: `python vision/test_vlm.py`
Expected: `ModuleNotFoundError: No module named 'vlm'`

- [ ] **Step 3: Create `vision/vlm.py`**

```python
"""One ask() for every model (EXECUTION_VLM_PLAN.md Section 4).

Model specs: "ollama:qwen3-vl:8b", "ollama:gemma4:e4b", "gemini:<model name>" (exact names confirmed in Task 10 step 6).
Every image must come from vision_data/redacted/ (names blurred), so all models see the same frames.

  python vision/vlm.py smoke <spec> <image.jpg>
"""
import base64, json, pathlib, shutil, sys, time, urllib.request
import config

OLLAMA = "http://127.0.0.1:11434/api/chat"
GEMINI = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
GEMINI_KEEP = {"type", "enum", "properties", "required", "items", "description", "nullable", "minItems", "maxItems"}


def parse_spec(spec):
    backend, _, model = spec.partition(":")
    if backend not in ("ollama", "gemini") or not model:
        raise ValueError(f"bad model spec {spec!r}")
    return backend, model


def slug(spec):
    return spec.replace(":", "_").replace("/", "_")


def _check_images(paths):
    root = (config.DATA / "redacted").resolve()
    for p in paths:
        if root not in pathlib.Path(p).resolve().parents:
            raise ValueError(f"{p} is not a redacted frame (must be under {root})")


def _b64(p):
    return base64.b64encode(pathlib.Path(p).read_bytes()).decode()


def ollama_body(model, q, seed):
    return {"model": model, "stream": False, "format": q["schema"], "think": False,
            "options": {"temperature": 0, "seed": seed, "num_ctx": 16384, "num_predict": 600},
            "messages": [{"role": "system", "content": q["system"]},
                         {"role": "user", "content": q["user"], "images": [_b64(p) for p in q["images"]]}]}


def gemini_schema(s):
    """JSON schema -> Gemini responseSchema: upper-case type names, unsupported keys dropped."""
    if not isinstance(s, dict):
        return s
    out = {}
    for k, v in s.items():
        if k not in GEMINI_KEEP:
            continue
        if k == "type":
            out[k] = v.upper()
        elif k == "properties":
            out[k] = {n: gemini_schema(x) for n, x in v.items()}
        elif k == "items":
            out[k] = gemini_schema(v)
        else:
            out[k] = v
    return out


def gemini_body(q):
    parts = [{"text": q["user"]}] + [{"inline_data": {"mime_type": "image/jpeg", "data": _b64(p)}} for p in q["images"]]
    return {"systemInstruction": {"parts": [{"text": q["system"]}]},
            "contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"temperature": 0, "responseMimeType": "application/json",
                                 "responseSchema": gemini_schema(q["schema"])}}


def _post(url, body, headers, timeout=900):
    h = dict(headers)
    h["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def ask(spec, q, seed=7, post=_post):
    backend, model = parse_spec(spec)
    _check_images(q["images"])
    key = config.GEMINI_KEY_FILE.read_text(encoding="utf-8").strip() if backend == "gemini" else None
    t0, raw, err = time.time(), "", None
    try:
        if backend == "ollama":
            raw = post(OLLAMA, ollama_body(model, q, seed), {}).get("message", {}).get("content", "")
        else:
            d = post(GEMINI.format(model=model), gemini_body(q), {"x-goog-api-key": key})
            raw = d["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:   # network or model errors are recorded with the answer, not hidden
        err = f"{type(e).__name__}: {e}"
    ans = None
    if raw:
        try:
            ans = json.loads(raw)
        except ValueError:
            err = err or "answer is not JSON"
    return {"answer": ans, "raw": raw, "seconds": round(time.time() - t0, 2), "error": err}


def smoke(spec, image):
    target = config.DATA / "redacted" / "_smoke" / pathlib.Path(image).name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(image, target)
    q = {"group": "smoke", "system": "Reply with JSON only.", "images": [str(target)],
         "user": "Is there a minimap (a small map of the whole game) in this image?",
         "schema": {"type": "object", "required": ["minimap"],
                    "properties": {"minimap": {"type": "string", "enum": ["yes", "no", "cant_tell"]}}}}
    print(ask(spec, q))


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "smoke":
        smoke(sys.argv[2], sys.argv[3])
    else:
        print(__doc__)
```

- [ ] **Step 4: Run the test and see it pass**

Run: `python vision/test_vlm.py`
Expected: `7/7 tests passed`

- [ ] **Step 5: Commit the code**

```bash
git add vision/vlm.py vision/test_vlm.py
git commit -m "Vision proof: one client for Ollama and Gemini vision models"
```

- [ ] **Step 6: Install and smoke-test the models (owner's PC, owner's OK for each download)**

1. Check the exact tags on the Ollama library pages for Qwen3-VL 8B and Gemma 4 E4B. The expected tags are `qwen3-vl:8b` and `gemma4:e4b`; use whatever the pages show and use the same tags everywhere below.
2. `ollama pull qwen3-vl:8b` and `ollama pull gemma4:e4b`, then `ollama show <tag>`: the capabilities must include vision. Copy the version and quantisation lines into the Results log ("Exact models"). Close League before running models (8 GB GPU, Part 1 §4c).
3. **Gemini terms (before any upload):** read https://ai.google.dev/gemini-api/terms and record in the Results log whether content sent on the owner's tier may be used to improve Google's products. If it may, the owner decides: paid tier, accept it for these name-blurred frames, or drop the hosted model (the plan then reports "no ceiling measured").
4. Owner creates a Gemini API key on their own account and saves it as `.gemini_key` in the repo root (git-ignored; never paste it into chat). List the models with `curl -H "x-goog-api-key: $(cat .gemini_key)" https://generativelanguage.googleapis.com/v1beta/models`, pick the strongest image-capable model available on the owner's tier, and write its exact name into the Results log.
5. Smoke test each model on the redacted G2 frame: `python vision/vlm.py smoke ollama:qwen3-vl:8b vision_data/g2/frame_redacted.jpg`, then the same for `ollama:gemma4:e4b` and `gemini:<model>`.
   Expected: `{'answer': {'minimap': 'yes'}, ... 'error': None}`. A different answer is a result, not a failure: note it. An `error` means fix the setup before continuing.
6. If the Gemini call fails because of the schema format, read the official structured-output docs and change only `gemini_schema()` and `gemini_body()`; re-run `python vision/test_vlm.py` after the change.

- [ ] **Step 7: Commit the notes**

```bash
git add EXECUTION_VLM_PLAN.md vision/vlm.py vision/test_vlm.py
git commit -m "Vision proof: models installed and smoke-tested; Gemini terms checked"
```

---

### Task 11: Scoring

**Files:**
- Create: `vision/score.py`, `vision/test_score.py`

**Interfaces:**
- Consumes: fights files (Task 2/4), label files (Task 12 format), sensors files (Task 6), answer files (Task 13 format), `vlm.slug`.
- Produces:
  - `score.match_times(pred, true, tol) -> (pairs, unmatched_pred, unmatched_true)`
  - `score.majority_share(labels)`, `score.ratio(a, b)`, `score.bootstrap_ci(units, stat, n=None, seed=...) -> [lo, hi]`
  - `score.aggregate_a(pieces) -> (deaths, fight_start)`
  - `score.build_unit(fight, player, labels, answers, sensors) -> unit`, where a unit is `{"fight_id", "game", "player", "A": {...}, "B": {...}, "C": {...}, "D": {...}}` (shapes in the code)
  - `score.score_a/score_b/score_c/score_d(units, sure_only=False) -> {metric: value}`
  - `score.score_all(units, sure_only=False) -> {"A": {"metrics", "ci"}, ...}`
  - `score._call_b(judged) -> "hit"|"missed"|"na"|None`, `score._claim_c(judged) -> True|False|None` (also used by Task 17)
  - `score.check_bar(results, bar) -> {group: {"pass", "reasons"}}`
  - CLI writes `research/vision_eval/results_<set>.json` and `.md`

- [ ] **Step 1: Write the failing test `vision/test_score.py`**

```python
"""Tests for vision/score.py (pure)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import score, testkit


def unit(A=None, B=None, C=None, D=None, player="Lux"):
    return {"fight_id": "EUN1_1_F01", "game": "EUN1_1", "player": player,
            "A": A or {"true": [], "pred": [], "true_start": None, "pred_start": None},
            "B": B or {"owner": [], "hud": [], "judged": []},
            "C": C or {"owner": [], "candidates": [], "judged": []},
            "D": D or {"owner": [], "flags": [], "assessed": [], "cant_tell": 0}}


def test_match_times_is_one_to_one_closest_first():
    pairs, up, ut = score.match_times([1.0, 1.25], [1.2], 0.3)
    assert pairs == [(1, 0)] and up == [0] and ut == []
    assert score.match_times([5.0], [5.5], 0.3) == ([], [0], [0])


def test_majority_share_and_ratio():
    assert abs(score.majority_share(["hit", "hit", "missed"]) - 2 / 3) < 1e-9
    assert score.majority_share([]) is None and score.ratio(1, 0) is None


def test_bootstrap_range_brackets_the_value_and_repeats():
    units = [{"v": 1}] * 10 + [{"v": 0}] * 10
    stat = lambda s: sum(u["v"] for u in s) / len(s)
    lo, hi = score.bootstrap_ci(units, stat, n=500)
    assert lo < 0.5 < hi and score.bootstrap_ci(units, stat, n=500) == [lo, hi]


def test_aggregate_a_dedupes_and_finds_the_start():
    pieces = [{"start": 0.0, "times": [0.0, 0.5, 1.0, 1.5], "answer": {"fight_happening": "no", "deaths": []}},
              {"start": 2.0, "times": [2.0, 2.5, 3.0, 3.5],
               "answer": {"fight_happening": "yes", "deaths": [{"victim": "Lux", "killer": "Kayn", "frame": 3}]}},
              {"start": 4.0, "times": [4.0, 4.5, 5.0, 5.5],
               "answer": {"fight_happening": "yes", "deaths": [{"victim": "Lux", "killer": "Kayn", "frame": 1},
                                                              {"victim": "cant_tell", "killer": "Kayn", "frame": 2}]}},
              {"start": 6.0, "times": [6.0, 6.5, 7.0, 7.5], "answer": None}]
    assert score.aggregate_a(pieces) == ([{"t": 3.0, "victim": "Lux", "killer": "Kayn"}], 2.0)


def test_score_a():
    u = unit(A={"true": [{"t": 3.0, "victim": "Lux", "killer": "Kayn"}, {"t": 10.0, "victim": "Vex", "killer": "Lux"}],
                "pred": [{"t": 3.5, "victim": "Lux", "killer": "cant_tell"}, {"t": 20.0, "victim": "Kayn", "killer": "Lux"}],
                "true_start": 1.0, "pred_start": 2.5})
    m = score.score_a([u])
    assert (m["deaths_matched"], m["death_recall"], m["death_precision"]) == (1, 0.5, 0.5)
    assert (m["victim_acc"], m["victim_baseline"], m["killer_acc"], m["start_err_median_s"]) == (1.0, 0.5, None, 1.5)


def B_UNIT():
    return unit(B={"owner": [{"t": 1.0, "key": "Q", "outcome": "missed", "sure": True},
                             {"t": 4.0, "key": "Q", "outcome": "hit", "sure": True},
                             {"t": 2.0, "key": "W", "outcome": "na", "sure": True},
                             {"t": 6.0, "key": "E", "outcome": "missed", "sure": False}],
                   "hud": [{"t": 1.1, "key": "Q"}, {"t": 4.2, "key": "Q"}, {"t": 2.0, "key": "W"}, {"t": 8.0, "key": "R"}],
                   "judged": [{"t": 1.1, "key": "Q", "aimed": "yes", "hit": "no"}, {"t": 4.2, "key": "Q", "aimed": "yes", "hit": "yes"},
                              {"t": 2.0, "key": "W", "aimed": "no", "hit": "no"}, {"t": 8.0, "key": "R", "aimed": "yes", "hit": "no"}]})


def test_score_b_counts_casts_calls_and_false_missed_claims():
    m = score.score_b([B_UNIT()])
    assert (m["cast_recall"], m["cast_precision"], m["hit_miss_acc"], m["hit_miss_baseline"]) == (0.75, 0.75, 1.0, 0.5)
    assert (m["missed_precision"], m["missed_recall_stage2"], m["missed_recall_e2e"], m["cant_tell_rate"]) == (0.5, 1.0, 0.5, 0.0)
    sure = score.score_b([B_UNIT()], sure_only=True)
    assert (sure["cast_recall"], sure["missed_recall_e2e"]) == (1.0, 1.0)


def test_score_c():
    u = unit(C={"owner": [{"t": 5.0, "enemy": "Lux", "sure": True}, {"t": 12.0, "enemy": "Vex", "sure": True}],
                "candidates": [5.3, 9.0],
                "judged": [{"t": 5.3, "hit_by_ability": "yes", "visible": "yes", "could_avoid": "yes", "caster": "Lux"},
                           {"t": 9.0, "hit_by_ability": "yes", "visible": "no", "could_avoid": "no", "caster": "cant_tell"}]})
    m = score.score_c([u])
    assert (m["candidate_coverage"], m["dodge_precision"], m["dodge_recall_stage2"], m["dodge_recall_e2e"]) == (0.5, 1.0, 1.0, 0.5)
    assert (m["candidate_acc"], m["candidate_baseline"], m["caster_acc"], m["cant_tell_rate"]) == (1.0, 0.5, 1.0, 0.0)


def test_score_d():
    u = unit(D={"owner": [{"start": 4.0, "end": 6.0, "category": "ahead_of_team", "sure": True}],
                "flags": [{"t": 5.0, "category": "ahead_of_team"}, {"t": 5.0, "category": "alone"}, {"t": 9.0, "category": "ahead_of_team"}],
                "assessed": [k * 0.5 for k in range(21)], "cant_tell": 2})
    m = score.score_d([u])
    assert (m["recall_ahead_of_team"], m["precision_ahead_of_team"], m["precision_alone"], m["recall_alone"]) == (1.0, 0.5, 0.0, None)
    assert m["recall_all"] == 1.0 and abs(m["precision_all"] - 1 / 3) < 1e-9
    assert abs(m["flag_all_precision_ahead_of_team"] - 9 / 21) < 1e-9 and abs(m["cant_tell_rate"] - 2 / 21) < 1e-9


def test_build_unit_turns_files_into_a_unit():
    fight = {"fight_id": "EUN1_1_F01", "start_s": 100.0,
             "anchors": [{"t_s": 112.0, "type": "kill", "victim": "Lux", "killer": "Kayn"}, {"t_s": 115.0, "type": "objective"}]}
    labels = {"fight_id": "EUN1_1_F01", "fight_start": 8.0, "casts": [], "dodgeable": [], "positioning": []}
    answers = {"A": [{"start": 10.0, "times": [10.0, 10.5, 11.0, 11.5],
                      "answer": {"fight_happening": "yes", "deaths": [{"victim": "Lux", "killer": "Kayn", "frame": 4}]}}],
               "B": [{"t": 3.0, "key": "Q", "answer": None}],
               "C": [{"t": 4.0, "answer": {"hit_by_enemy_ability": "yes", "visible_before_hit": "yes", "could_have_moved_out": "no", "caster": "Kayn"}}],
               "D": [{"t": 0.0, "answer": {"assessment": "problem", "problems": ["alone"]}}, {"t": 0.5, "answer": None},
                     {"t": 1.0, "answer": {"assessment": "fine", "problems": []}}]}
    sensors = {"casts": [{"t": 3.0, "key": "Q"}], "drops": [4.0]}
    u = score.build_unit(fight, "Lux", labels, answers, sensors)
    assert u["A"]["true"] == [{"t": 12.0, "victim": "Lux", "killer": "Kayn"}]
    assert u["A"]["pred"] == [{"t": 11.5, "victim": "Lux", "killer": "Kayn"}] and u["A"]["pred_start"] == 10.0 and u["A"]["true_start"] == 8.0
    assert u["B"]["judged"] == [{"t": 3.0, "key": "Q", "aimed": "cant_tell", "hit": "cant_tell"}] and u["B"]["hud"] == sensors["casts"]
    assert u["C"]["judged"][0]["could_avoid"] == "no" and u["C"]["candidates"] == [4.0]
    assert u["D"]["flags"] == [{"t": 0.0, "category": "alone"}] and u["D"]["cant_tell"] == 1 and u["D"]["assessed"] == [0.0, 0.5, 1.0]


def test_check_bar_passes_and_fails_with_reasons():
    results = {"A": {"metrics": {"death_recall": 0.8, "victim_acc": 0.9, "victim_baseline": 0.5},
                     "ci": {"death_recall": [0.6, 0.95], "victim_acc": [0.7, 1.0]}},
               "B": {"metrics": {"missed_precision": None}, "ci": {}}}
    bar = {"groups": {"A": [{"metric": "death_recall", "min": 0.7}, {"metric": "victim_acc", "beat": "victim_baseline"}],
                      "B": [{"metric": "missed_precision", "min": 0.6}]}}
    out = score.check_bar(results, bar)
    assert out["A"] == {"pass": True, "reasons": []}
    assert out["B"]["pass"] is False and "no value" in out["B"]["reasons"][0]
    strict = {"groups": {"A": [{"metric": "death_recall", "min": 0.9}]}}
    assert score.check_bar(results, strict)["A"]["pass"] is False


def test_score_all_and_markdown_cover_every_group():
    res = score.score_all([B_UNIT()])
    assert set(res) == {"A", "B", "C", "D"} and set(res["B"]["ci"]) == set(score.CI_METRICS["B"])
    md = score.to_markdown("pilot", {"ollama:m": {"n_units": 1, "missing": [], "all": res, "sure": score.score_all([B_UNIT()], True)}}, {})
    assert "## ollama:m" in md and md.count("### Group") == 4


if __name__ == "__main__":
    testkit.run(globals())
```

- [ ] **Step 2: Run it and see it fail**

Run: `python vision/test_score.py`
Expected: `ModuleNotFoundError: No module named 'score'`

- [ ] **Step 3: Create `vision/score.py`**

```python
"""Scoring against the truth (EXECUTION_VLM_PLAN.md Section 5). Pure Python: no model, no video, no network.

  python vision/score.py --set pilot --models ollama:qwen3-vl:8b,ollama:gemma4:e4b
  python vision/score.py --set main  --models ollama:qwen3-vl:8b,ollama:gemma4:e4b,gemini:<model>

A model name may end in '__crop' to score the E5 crop variant. Writes research/vision_eval/results_<set>.json and .md.
All times are seconds from the clip start. 'cant_tell' and model errors count as not found when measuring how much
is found, and are left out when measuring how often claims are right.
"""
import argparse, collections, json, random, statistics, sys
import config

CI_METRICS = {"A": ["death_recall", "death_precision", "victim_acc", "killer_acc"],
              "B": ["cast_recall", "cast_precision", "hit_miss_acc", "missed_precision", "missed_recall_e2e"],
              "C": ["candidate_coverage", "dodge_precision", "dodge_recall_e2e", "candidate_acc"],
              "D": ["recall_all", "precision_all"]}


def match_times(pred, true, tol):
    """One-to-one matching, closest pairs first. Returns (pairs [(i_pred, j_true)], unmatched pred, unmatched true)."""
    cands = sorted((abs(p - t), i, j) for i, p in enumerate(pred) for j, t in enumerate(true) if abs(p - t) <= tol + 1e-9)
    used_p, used_t, pairs = set(), set(), []
    for _, i, j in cands:
        if i not in used_p and j not in used_t:
            pairs.append((i, j))
            used_p.add(i)
            used_t.add(j)
    return sorted(pairs), [i for i in range(len(pred)) if i not in used_p], [j for j in range(len(true)) if j not in used_t]


def ratio(a, b):
    return None if not b else a / b


def majority_share(labels):
    labels = list(labels)
    return collections.Counter(labels).most_common(1)[0][1] / len(labels) if labels else None


def bootstrap_ci(units, stat, n=None, seed=config.SAMPLE_SEED):
    """95% range of stat(units) from resampling whole fights with replacement."""
    n = n or config.BOOT_N
    if not units:
        return [None, None]
    rng, vals = random.Random(seed), []
    for _ in range(n):
        v = stat([units[rng.randrange(len(units))] for _ in units])
        if v is not None:
            vals.append(v)
    if not vals:
        return [None, None]
    vals.sort()
    return [vals[int(0.025 * (len(vals) - 1))], vals[int(round(0.975 * (len(vals) - 1)))]]


def _keep(xs, sure_only):
    return [x for x in xs if x.get("sure", True) or not sure_only]


# ------------------------------------------------------------------ building units from files
def aggregate_a(pieces, dedupe_s=None):
    """Group A piece answers -> (deaths [{'t','victim','killer'}], first time a fight was seen or None)."""
    dedupe_s = config.DEDUPE_DEATH_S if dedupe_s is None else dedupe_s
    deaths, start = [], None
    for pc in sorted(pieces, key=lambda p: p["start"]):
        ans = pc.get("answer") or {}
        if start is None and ans.get("fight_happening") == "yes":
            start = pc["start"]
        for d in ans.get("deaths", []):
            if d.get("victim") in (None, "cant_tell") or not pc["times"]:
                continue
            k = min(max(int(d.get("frame", 1)), 1), len(pc["times"])) - 1
            deaths.append({"t": pc["times"][k], "victim": d["victim"], "killer": d.get("killer", "cant_tell")})
    deaths.sort(key=lambda d: d["t"])
    kept = []
    for d in deaths:
        if not any(k["victim"] == d["victim"] and d["t"] - k["t"] <= dedupe_s for k in kept):
            kept.append(d)
    return kept, start


def build_unit(fight, player, labels, answers, sensors):
    s0 = fight["start_s"]

    def get(x, k):
        return (x.get("answer") or {}).get(k, "cant_tell")
    true = [{"t": round(a["t_s"] - s0, 3), "victim": a["victim"], "killer": a["killer"]}
            for a in fight["anchors"] if a["type"] == "kill"]
    pred, pred_start = aggregate_a(answers["A"])
    hud = sensors["casts"] if sensors.get("casts") is not None else answers.get("vlm_casts", [])
    flags, assessed, cant = [], [], 0
    for x in answers["D"]:
        assessed.append(x["t"])
        a = x.get("answer") or {}
        if a.get("assessment") not in ("fine", "problem"):
            cant += 1
        elif a["assessment"] == "problem":
            flags += [{"t": x["t"], "category": c} for c in a.get("problems", [])]
    return {"fight_id": fight["fight_id"], "game": fight["fight_id"].rsplit("_F", 1)[0], "player": player,
            "A": {"true": true, "pred": pred, "true_start": labels.get("fight_start"), "pred_start": pred_start},
            "B": {"owner": labels["casts"], "hud": hud,
                  "judged": [{"t": x["t"], "key": x["key"], "aimed": get(x, "aimed_at_enemy_champion"),
                              "hit": get(x, "hit_enemy_champion")} for x in answers["B"]]},
            "C": {"owner": labels["dodgeable"], "candidates": sensors.get("drops", []),
                  "judged": [{"t": x["t"], "hit_by_ability": get(x, "hit_by_enemy_ability"), "visible": get(x, "visible_before_hit"),
                              "could_avoid": get(x, "could_have_moved_out"), "caster": get(x, "caster")} for x in answers["C"]]},
            "D": {"owner": labels["positioning"], "flags": flags, "assessed": assessed, "cant_tell": cant}}


# ------------------------------------------------------------------ group scores
def score_a(units, sure_only=False):
    c, errs = collections.Counter(), []
    for u in units:
        a = u["A"]
        pairs, _, _ = match_times([d["t"] for d in a["pred"]], [d["t"] for d in a["true"]], config.DEATH_TOL_S)
        c["true"] += len(a["true"])
        c["pred"] += len(a["pred"])
        c["matched"] += len(pairs)
        c["player_victim"] += sum(1 for t in a["true"] if t["victim"] == u["player"])
        for i, j in pairs:
            p, t = a["pred"][i], a["true"][j]
            c["victim_ok"] += p["victim"] == t["victim"]
            if p["killer"] != "cant_tell":
                c["killer_answered"] += 1
                c["killer_ok"] += p["killer"] == t["killer"]
        if a["true_start"] is not None:
            if a["pred_start"] is None:
                c["start_missing"] += 1
            else:
                errs.append(abs(a["pred_start"] - a["true_start"]))
    return {"deaths_true": c["true"], "deaths_pred": c["pred"], "deaths_matched": c["matched"],
            "death_recall": ratio(c["matched"], c["true"]), "death_precision": ratio(c["matched"], c["pred"]),
            "victim_acc": ratio(c["victim_ok"], c["matched"]), "victim_baseline": ratio(c["player_victim"], c["true"]),
            "killer_acc": ratio(c["killer_ok"], c["killer_answered"]),
            "start_err_median_s": statistics.median(errs) if errs else None, "start_missing": c["start_missing"]}


def _call_b(j):
    if j is None or "cant_tell" in (j["aimed"], j["hit"]):
        return None
    if j["aimed"] == "no":
        return "na"
    return "hit" if j["hit"] == "yes" else "missed"


def score_b(units, sure_only=False):
    c, outcomes = collections.Counter(), []
    for u in units:
        b = u["B"]
        owner = _keep(b["owner"], sure_only)
        judged = {(x["key"], round(x["t"], 3)): x for x in b["judged"]}
        for key in config.ABILITY_KEYS:
            o = [x for x in owner if x["key"] == key]
            h = [x for x in b["hud"] if x["key"] == key]
            pairs, fp, _ = match_times([x["t"] for x in h], [x["t"] for x in o], config.CAST_TOL_S)
            c["owner_casts"] += len(o)
            c["hud_casts"] += len(h)
            c["found"] += len(pairs)
            c["owner_missed"] += sum(1 for x in o if x["outcome"] == "missed")
            for i, j in pairs:
                truth = o[j]["outcome"]
                if truth not in ("hit", "missed"):
                    continue
                outcomes.append(truth)
                c["hm_found"] += 1
                c["missed_found"] += truth == "missed"
                call = _call_b(judged.get((key, round(h[i]["t"], 3))))
                if call is None:
                    c["cant_tell"] += 1
                    continue
                c["answered"] += 1
                c["correct"] += call == truth
                if call == "missed":
                    c["vlm_missed"] += 1
                    c["vlm_missed_ok"] += truth == "missed"
            for i in fp:   # a 'missed' claim on a cast the owner did not mark is a wrong claim
                if _call_b(judged.get((key, round(h[i]["t"], 3)))) == "missed":
                    c["vlm_missed"] += 1
    return {"owner_casts": c["owner_casts"], "hud_casts": c["hud_casts"], "casts_found": c["found"],
            "cast_recall": ratio(c["found"], c["owner_casts"]), "cast_precision": ratio(c["found"], c["hud_casts"]),
            "hit_miss_acc": ratio(c["correct"], c["answered"]), "hit_miss_baseline": majority_share(outcomes),
            "missed_precision": ratio(c["vlm_missed_ok"], c["vlm_missed"]),
            "missed_recall_stage2": ratio(c["vlm_missed_ok"], c["missed_found"]),
            "missed_recall_e2e": ratio(c["vlm_missed_ok"], c["owner_missed"]),
            "cant_tell_rate": ratio(c["cant_tell"], c["hm_found"])}


def _claim_c(j):
    vals = (j["hit_by_ability"], j["visible"], j["could_avoid"])
    if "cant_tell" in vals:
        return None
    return all(v == "yes" for v in vals)


def score_c(units, sure_only=False):
    tol, c, truths = config.DODGE_TOL_S, collections.Counter(), []
    for u in units:
        cc = u["C"]
        owner = _keep(cc["owner"], sure_only)
        otimes = [x["t"] for x in owner]
        covered, _, _ = match_times(cc["candidates"], otimes, tol)
        c["owner"] += len(owner)
        c["covered"] += len(covered)
        claims = []
        for j in cc["judged"]:
            c["judged"] += 1
            truth = any(abs(j["t"] - t) <= tol + 1e-9 for t in otimes)
            truths.append(truth)
            r = _claim_c(j)
            if r is None:
                c["cant_tell"] += 1
                continue
            c["answered"] += 1
            c["correct"] += r == truth
            if r:
                claims.append(j)
        pairs, _, _ = match_times([x["t"] for x in claims], otimes, tol)
        c["claims"] += len(claims)
        c["claims_ok"] += len(pairs)
        for i, k in pairs:
            if owner[k].get("enemy"):
                c["caster_n"] += 1
                c["caster_ok"] += claims[i]["caster"] == owner[k]["enemy"]
    return {"owner_labels": c["owner"], "candidate_coverage": ratio(c["covered"], c["owner"]),
            "dodge_precision": ratio(c["claims_ok"], c["claims"]), "dodge_recall_stage2": ratio(c["claims_ok"], c["covered"]),
            "dodge_recall_e2e": ratio(c["claims_ok"], c["owner"]), "candidate_acc": ratio(c["correct"], c["answered"]),
            "candidate_baseline": majority_share(truths), "caster_acc": ratio(c["caster_ok"], c["caster_n"]),
            "cant_tell_rate": ratio(c["cant_tell"], c["judged"])}


def score_d(units, sure_only=False):
    tol = config.POS_TOL_S
    cats = [c for c in config.POS_CATEGORIES if c != "other"]   # the model has no 'other' answer
    per = {c: collections.Counter() for c in cats}
    cant = assessed = 0

    def inside(t, stretches):
        return any(x["start"] - tol <= t <= x["end"] + tol for x in stretches)
    for u in units:
        d = u["D"]
        owner = _keep(d["owner"], sure_only)
        cant += d["cant_tell"]
        assessed += len(d["assessed"])
        for cat in cats:
            o = [x for x in owner if x["category"] == cat]
            f = [y for y in d["flags"] if y["category"] == cat]
            p = per[cat]
            p["owner"] += len(o)
            p["owner_hit"] += sum(1 for x in o if any(inside(y["t"], [x]) for y in f))
            p["flags"] += len(f)
            p["flags_ok"] += sum(1 for y in f if inside(y["t"], o))
            p["assessed"] += len(d["assessed"])
            p["assessed_inside"] += sum(1 for t in d["assessed"] if inside(t, o))
    out, tot = {"cant_tell_rate": ratio(cant, assessed)}, collections.Counter()
    for cat in cats:
        p = per[cat]
        tot.update(p)
        out[f"recall_{cat}"] = ratio(p["owner_hit"], p["owner"])
        out[f"precision_{cat}"] = ratio(p["flags_ok"], p["flags"])
        out[f"flag_all_precision_{cat}"] = ratio(p["assessed_inside"], p["assessed"])
    out["recall_all"] = ratio(tot["owner_hit"], tot["owner"])
    out["precision_all"] = ratio(tot["flags_ok"], tot["flags"])
    out["flag_all_precision_all"] = ratio(tot["assessed_inside"], tot["assessed"])
    out["owner_stretches"] = tot["owner"]
    return out


SCORERS = {"A": score_a, "B": score_b, "C": score_c, "D": score_d}


def score_all(units, sure_only=False):
    out = {}
    for g, fn in SCORERS.items():
        out[g] = {"metrics": fn(units, sure_only),
                  "ci": {m: bootstrap_ci(units, lambda s, m=m, fn=fn: fn(s, sure_only)[m]) for m in CI_METRICS[g]}}
    return out


def check_bar(results, bar):
    """bar = {"groups": {"A": [{"metric": "death_recall", "min": 0.7}, {"metric": "victim_acc", "beat": "victim_baseline"}], ...}}.
    'beat' requires the low end of the metric's 95% range to be above the baseline value."""
    out = {}
    for g, rules in bar["groups"].items():
        reasons, m, ci = [], results[g]["metrics"], results[g]["ci"]
        for r in rules:
            v = m.get(r["metric"])
            if v is None:
                reasons.append(f"{r['metric']} has no value")
                continue
            if "min" in r and v < r["min"]:
                reasons.append(f"{r['metric']} = {v:.3f} is below {r['min']}")
            if "beat" in r:
                base, lo = m.get(r["beat"]), (ci.get(r["metric"]) or [None])[0]
                if base is None or lo is None or lo <= base:
                    reasons.append(f"{r['metric']} 95% range low end {lo} does not beat {r['beat']} = {base}")
        out[g] = {"pass": not reasons, "reasons": reasons}
    return out


# ------------------------------------------------------------------ files and report
def _fmt(v):
    if v is None:
        return "–"
    return f"{v:.3f}" if isinstance(v, float) else str(v)


def _fmt_ci(ci):
    return "–" if not ci or ci[0] is None else f"{ci[0]:.3f} – {ci[1]:.3f}"


def to_markdown(set_name, per_model, bar_check):
    lines = [f"# Vision proof results: {set_name} set", "",
             "Generated by vision/score.py. Ranges are 95% from resampling whole fights. '–' = no data.", ""]
    for spec, res in per_model.items():
        lines += [f"## {spec}", "", f"Fights scored: {res['n_units']}; missing inputs: {', '.join(res['missing']) or 'none'}", ""]
        for g in "ABCD":
            verdict = ""
            if bar_check.get(spec) and g in bar_check[spec]:
                verdict = " PASS" if bar_check[spec][g]["pass"] else " FAIL: " + "; ".join(bar_check[spec][g]["reasons"])
            lines += [f"### Group {g}{verdict}", "", "| metric | all labels | 95% range | sure labels only |", "|---|---|---|---|"]
            for k, v in res["all"][g]["metrics"].items():
                lines.append(f"| {k} | {_fmt(v)} | {_fmt_ci(res['all'][g]['ci'].get(k))} | {_fmt(res['sure'][g]['metrics'].get(k))} |")
            lines.append("")
    return "\n".join(lines)


def _load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def units_for(set_name, model):
    import vlm
    ids = _load(config.EVAL / "sets" / f"{set_name}.json")["fights"]
    units, missing = [], []
    for fid in ids:
        doc = _load(config.EVAL / "fights" / f"{fid.rsplit('_F', 1)[0]}.json")
        fight = next(f for f in doc["fights"] if f["fight_id"] == fid)
        paths = [config.LABELS / f"{fid}.json", config.EVAL / "answers" / vlm.slug(model) / f"{fid}.json",
                 config.EVAL / "sensors" / f"{fid}.json"]
        if not all(p.exists() for p in paths):
            missing.append(fid)
            continue
        labels, answers, sensors = (_load(p) for p in paths)
        units.append(build_unit(fight, doc["roster"]["player"], labels, answers, sensors))
    return units, missing


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True)
    ap.add_argument("--models", required=True)
    a = ap.parse_args()
    bar_file = config.EVAL / "bar.json"
    if a.set == "main" and not bar_file.exists():
        sys.exit("research/vision_eval/bar.json must be written and committed before the main set is scored (Section 5).")
    per_model, bar_check = {}, {}
    for model in a.models.split(","):
        units, missing = units_for(a.set, model)
        per_model[model] = {"n_units": len(units), "missing": missing, "all": score_all(units), "sure": score_all(units, True)}
        if a.set == "main":
            bar_check[model] = check_bar(per_model[model]["all"], _load(bar_file))
    out = {"set": a.set, "results": per_model, "bar_check": bar_check}
    (config.EVAL / f"results_{a.set}.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    (config.EVAL / f"results_{a.set}.md").write_text(to_markdown(a.set, per_model, bar_check), encoding="utf-8")
    print(f"wrote results_{a.set}.json and .md for {len(per_model)} model(s)")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run the test and see it pass**

Run: `python vision/test_score.py`
Expected: `11/11 tests passed`

- [ ] **Step 5: Commit**

```bash
git add vision/score.py vision/test_score.py
git commit -m "Vision proof: scoring with baselines, 95% ranges and the bar check"
```

---

### Task 12: Labelling page, label checks and the random draw

**Files:**
- Create: `vision/labels.py`, `vision/sample.py`, `vision/label_server.py`, `vision/label_page/label.html`, `vision/test_labels.py`

**Interfaces:**
- Consumes: fights files, clips in `vision_data/clips/`, `config.ABILITY_KEYS`, `config.CAST_OUTCOMES`, `config.POS_CATEGORIES`.
- Produces:
  - Label file `research/vision_labels/<fight_id>.json`: `{"fight_id", "fight_start": t|null, "casts": [{"t", "key", "outcome", "sure"}], "dodgeable": [{"t", "enemy", "key"|null, "sure"}], "positioning": [{"start", "end", "category", "note", "sure"}]}` (seconds from clip start)
  - `labels.empty(fight_id)`, `labels.validate(doc, clip_len, enemies) -> [error]`
  - `sample.draw_main_set(fights_by_game, pilot_game, n, seed) -> [fight_id]`; sets files `research/vision_eval/sets/{pilot,main}.json` = `{"name", "fights": [...], ...}`
  - `label_server.parse_range(header, size)`, `label_server.save_labels(fid, doc, meta)`, `label_server.SAFE`, `label_server.fight_list(set_name)`

- [ ] **Step 1: Write the failing test `vision/test_labels.py`**

```python
"""Tests for vision/labels.py, vision/sample.py and the pure parts of vision/label_server.py."""
import collections, pathlib, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import config, label_server, labels, sample, testkit

ENEMIES = ["Vex", "Caitlyn", "Rammus", "Malzahar", "Tryndamere"]


def good():
    return {"fight_id": "EUN1_1_F01", "fight_start": 3.2,
            "casts": [{"t": 4.2, "key": "Q", "outcome": "missed", "sure": True}],
            "dodgeable": [{"t": 7.1, "enemy": "Vex", "key": "Q", "sure": False}],
            "positioning": [{"start": 9.0, "end": 11.5, "category": "ahead_of_team", "note": "", "sure": True}]}


def test_a_good_label_file_passes():
    assert labels.validate(good(), 25.0, ENEMIES) == []
    assert labels.validate(labels.empty("EUN1_1_F01"), 25.0, ENEMIES) == []


def test_each_kind_of_mistake_is_caught():
    cases = [("casts", "key", "X", "key"), ("casts", "outcome", "maybe", "outcome"), ("casts", "t", 99.0, "outside"),
             ("casts", "sure", "yes", "sure"), ("dodgeable", "enemy", "Lux", "enemy team"),
             ("positioning", "end", 8.0, "after start"), ("positioning", "category", "other", "note")]
    for section, key, value, word in cases:
        d = good()
        d[section][0][key] = value
        errs = labels.validate(d, 25.0, ENEMIES)
        assert any(word in e for e in errs), (section, key, errs)


def test_a_missing_section_is_caught():
    d = good()
    del d["casts"]
    assert labels.validate(d, 25.0, ENEMIES) == ["missing 'casts'"]


def games(n_games=4, per=10):
    return {f"EUN1_{g}": [f"EUN1_{g}_F{i:02d}" for i in range(1, per + 1)] for g in range(n_games)}


def test_main_set_excludes_the_pilot_and_repeats_with_the_same_seed():
    a, b = sample.draw_main_set(games(), "EUN1_0"), sample.draw_main_set(games(), "EUN1_0")
    assert a == b and len(a) == 20 and len(set(a)) == 20 and not any(x.startswith("EUN1_0_") for x in a)


def test_main_set_is_spread_across_games():
    counts = collections.Counter(x.rsplit("_F", 1)[0] for x in sample.draw_main_set(games(), "EUN1_0"))
    assert sorted(counts.values()) == [6, 7, 7], counts


def test_main_set_takes_everything_when_there_are_fewer_than_20():
    assert len(sample.draw_main_set(games(2, per=5), "EUN1_0")) == 5


def test_parse_range():
    assert label_server.parse_range("bytes=0-99", 1000) == (0, 99)
    assert label_server.parse_range("bytes=900-", 1000) == (900, 999)
    assert label_server.parse_range("bytes=-100", 1000) == (900, 999)
    assert label_server.parse_range("bytes=2000-", 1000) is None
    assert label_server.parse_range(None, 1000) is None


def test_save_labels_checks_before_writing():
    with tempfile.TemporaryDirectory() as d:
        old, config.LABELS = config.LABELS, pathlib.Path(d)
        try:
            meta = {"clip_len": 25.0, "enemies": ENEMIES}
            assert label_server.save_labels("EUN1_1_F01", good(), meta) == []
            assert (pathlib.Path(d) / "EUN1_1_F01.json").exists()
            assert label_server.save_labels("EUN1_1_F02", good(), meta) == ["fight_id in the labels does not match the page"]
            bad = good()
            bad["casts"][0]["key"] = "Z"
            assert label_server.save_labels("EUN1_1_F01", bad, meta)
        finally:
            config.LABELS = old


def test_safe_names_reject_paths():
    assert label_server.SAFE.match("EUN1_1_F01") and not label_server.SAFE.match("../x")


if __name__ == "__main__":
    testkit.run(globals())
```

- [ ] **Step 2: Run it and see it fail**

Run: `python vision/test_labels.py`
Expected: `ModuleNotFoundError: No module named 'label_server'` (or `labels`)

- [ ] **Step 3: Create `vision/labels.py`**

```python
"""Owner label files (EXECUTION_VLM_PLAN.md Section 3): format and checks. Times are seconds from the clip start."""
import config


def empty(fight_id):
    return {"fight_id": fight_id, "fight_start": None, "casts": [], "dodgeable": [], "positioning": []}


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def validate(doc, clip_len, enemies):
    errs = [f"missing '{k}'" for k in ("fight_id", "fight_start", "casts", "dodgeable", "positioning") if k not in doc]
    if errs:
        return errs

    def time_ok(t, where):
        if not _num(t) or not (0 <= t <= clip_len + 1e-6):
            errs.append(f"{where}: time {t!r} is outside 0..{clip_len:.2f}")

    def sure_ok(x, where):
        if not isinstance(x.get("sure"), bool):
            errs.append(f"{where}: sure must be true or false")
    if doc["fight_start"] is not None:
        time_ok(doc["fight_start"], "fight_start")
    for i, c in enumerate(doc["casts"]):
        w = f"casts[{i}]"
        time_ok(c.get("t"), w)
        sure_ok(c, w)
        if c.get("key") not in config.ABILITY_KEYS:
            errs.append(f"{w}: key {c.get('key')!r} is not Q, W, E or R")
        if c.get("outcome") not in config.CAST_OUTCOMES:
            errs.append(f"{w}: outcome {c.get('outcome')!r} is not hit, missed or na")
    for i, d in enumerate(doc["dodgeable"]):
        w = f"dodgeable[{i}]"
        time_ok(d.get("t"), w)
        sure_ok(d, w)
        if d.get("enemy") not in enemies:
            errs.append(f"{w}: {d.get('enemy')!r} is not on the enemy team")
        if d.get("key") not in config.ABILITY_KEYS + [None]:
            errs.append(f"{w}: key {d.get('key')!r} is not Q, W, E, R or empty")
    for i, p in enumerate(doc["positioning"]):
        w = f"positioning[{i}]"
        time_ok(p.get("start"), w)
        time_ok(p.get("end"), w)
        sure_ok(p, w)
        if _num(p.get("start")) and _num(p.get("end")) and p["end"] <= p["start"]:
            errs.append(f"{w}: end must be after start")
        if p.get("category") not in config.POS_CATEGORIES:
            errs.append(f"{w}: category {p.get('category')!r} is unknown")
        if p.get("category") == "other" and not (p.get("note") or "").strip():
            errs.append(f"{w}: 'other' needs a note")
    return errs
```

- [ ] **Step 4: Create `vision/sample.py`**

```python
"""Sets of fights (EXECUTION_VLM_PLAN.md Section 2): the pilot game, and 20 main-set fights drawn at random before labelling.

  python vision/sample.py pilot --game EUN1_4018767192
  python vision/sample.py main  --pilot EUN1_4018767192        (after every game's fights are recorded)
Reads research/vision_eval/fights/*.json, writes research/vision_eval/sets/pilot.json or main.json.
"""
import argparse, json, random, sys
import config


def draw_main_set(fights_by_game, pilot_game, n=config.MAIN_SET_N, seed=config.SAMPLE_SEED):
    """Shuffle each non-pilot game's fights, then take them round-robin across games, so the draw is spread out."""
    rng = random.Random(seed)
    pools = {g: sorted(ids) for g, ids in sorted(fights_by_game.items()) if g != pilot_game}
    for g in sorted(pools):
        rng.shuffle(pools[g])
    order = sorted(pools)
    rng.shuffle(order)
    out = []
    while len(out) < n and any(pools.values()):
        for g in order:
            if pools[g] and len(out) < n:
                out.append(pools[g].pop())
    return out


def _fights_by_game():
    out = {}
    for f in sorted((config.EVAL / "fights").glob("*.json")):
        doc = json.loads(f.read_text(encoding="utf-8"))
        out[doc["match_id"]] = [x["fight_id"] for x in doc["fights"]]
    return out


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pilot")
    p.add_argument("--game", required=True)
    m = sub.add_parser("main")
    m.add_argument("--pilot", required=True)
    m.add_argument("--force", action="store_true")
    a = ap.parse_args()
    by_game = _fights_by_game()
    sets = config.EVAL / "sets"
    sets.mkdir(parents=True, exist_ok=True)
    if a.cmd == "pilot":
        if a.game not in by_game:
            sys.exit(f"no fight file for {a.game}")
        (sets / "pilot.json").write_text(json.dumps({"name": "pilot", "fights": by_game[a.game]}, indent=2), encoding="utf-8")
        print(f"pilot: {len(by_game[a.game])} fights")
        return
    target = sets / "main.json"
    if target.exists() and not a.force:
        sys.exit("main.json exists; it must not be redrawn once labelling has started (--force only if no fight in it was labelled)")
    ids = draw_main_set(by_game, a.pilot)
    doc = {"name": "main", "seed": config.SAMPLE_SEED, "games": sorted(g for g in by_game if g != a.pilot), "fights": ids}
    target.write_text(json.dumps(doc, indent=2), encoding="utf-8")
    print(f"main: {len(ids)} fights from {len(doc['games'])} games")


if __name__ == "__main__":
    main()
```

- [ ] **Step 5: Create `vision/label_server.py`**

```python
"""Local labelling page (EXECUTION_VLM_PLAN.md Section 3). Serves clips and saves labels; it never serves model output.

  python vision/label_server.py --set pilot      then open http://127.0.0.1:8810
"""
import argparse, http.server, json, pathlib, re
import config, labels

PAGE = pathlib.Path(__file__).parent / "label_page" / "label.html"
SAFE = re.compile(r"^[A-Za-z0-9_.-]+$")
PORT = 8810


def _load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def fight_list(set_name):
    out = []
    for fid in _load(config.EVAL / "sets" / f"{set_name}.json")["fights"]:
        doc = _load(config.EVAL / "fights" / f"{fid.rsplit('_F', 1)[0]}.json")
        f = next(x for x in doc["fights"] if x["fight_id"] == fid)
        clip = next((config.DATA / "clips").glob(fid + ".*"), None)
        ro = doc["roster"]
        out.append({"fight_id": fid, "clip": f"/clips/{clip.name}" if clip else None,
                    "clip_len": round(f["end_s"] - f["start_s"], 2), "player": ro["player"],
                    "enemies": ro["teams"]["200" if ro["player_team"] == "100" else "100"],
                    "done": (config.LABELS / f"{fid}.json").exists()})
    return out


def parse_range(header, size):
    """'bytes=a-b' -> (a, b) inclusive, clipped to the file; None when absent or unusable."""
    m = re.match(r"bytes=(\d*)-(\d*)$", header or "")
    if not m or (m.group(1) == "" and m.group(2) == ""):
        return None
    if m.group(1) == "":
        return (max(0, size - int(m.group(2))), size - 1)
    a = int(m.group(1))
    if a >= size:
        return None
    return (a, min(int(m.group(2)) if m.group(2) else size - 1, size - 1))


def save_labels(fid, doc, meta):
    """Checks, then writes research/vision_labels/<fid>.json. Returns the errors (empty list = saved)."""
    if doc.get("fight_id") != fid:
        return ["fight_id in the labels does not match the page"]
    errs = labels.validate(doc, meta["clip_len"], meta["enemies"])
    if errs:
        return errs
    config.LABELS.mkdir(parents=True, exist_ok=True)
    (config.LABELS / f"{fid}.json").write_text(json.dumps(doc, indent=2), encoding="utf-8")
    return []


def make_handler(set_name):
    class Handler(http.server.BaseHTTPRequestHandler):
        def _send(self, code, body, ctype="application/json", extra=None):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def _json(self, obj, code=200):
            self._send(code, json.dumps(obj).encode())

        def do_GET(self):
            p = self.path.split("?")[0]
            if p == "/":
                return self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
            if p == "/api/fights":
                return self._json(fight_list(set_name))
            if p.startswith("/api/labels/"):
                fid = p.rsplit("/", 1)[1]
                if not SAFE.match(fid):
                    return self._json({"error": "bad id"}, 400)
                f = config.LABELS / f"{fid}.json"
                return self._json(_load(f) if f.exists() else labels.empty(fid))
            if p.startswith("/clips/"):
                name = p.rsplit("/", 1)[1]
                f = config.DATA / "clips" / name
                if not SAFE.match(name) or not f.is_file():
                    return self._json({"error": "not found"}, 404)
                data = f.read_bytes()
                ctype = "video/webm" if name.endswith(".webm") else "video/mp4"
                rng = parse_range(self.headers.get("Range"), len(data))
                if rng is None:
                    return self._send(200, data, ctype, {"Accept-Ranges": "bytes"})
                a, b = rng
                return self._send(206, data[a:b + 1], ctype, {"Accept-Ranges": "bytes", "Content-Range": f"bytes {a}-{b}/{len(data)}"})
            return self._json({"error": "not found"}, 404)

        def do_POST(self):
            p = self.path.split("?")[0]
            fid = p.rsplit("/", 1)[1] if p.startswith("/api/labels/") else ""
            if not fid or not SAFE.match(fid):
                return self._json({"ok": False, "errors": ["bad id"]}, 400)
            meta = next((f for f in fight_list(set_name) if f["fight_id"] == fid), None)
            if meta is None:
                return self._json({"ok": False, "errors": ["this fight is not in the set"]}, 404)
            doc = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            errs = save_labels(fid, doc, meta)
            return self._json({"ok": not errs, "errors": errs})

        def log_message(self, *args):
            pass
    return Handler


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True)
    a = ap.parse_args()
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), make_handler(a.set))
    print(f"Labelling page: http://127.0.0.1:{PORT}  (Ctrl+C to stop)")
    srv.serve_forever()


if __name__ == "__main__":
    main()
```

- [ ] **Step 6: Create `vision/label_page/label.html`**

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Fight labelling</title>
<style>
  :root { --bg:#f6f6f4; --fg:#16181d; --card:#fff; --line:#cfcfca; --muted:#5f6368; }
  @media (prefers-color-scheme: dark) { :root { --bg:#141518; --fg:#e8e8e6; --card:#1d1f23; --line:#3a3d43; --muted:#a0a4ab; } }
  body { margin:0; padding:16px; background:var(--bg); color:var(--fg); font:15px/1.45 system-ui, sans-serif; }
  #wrap { display:flex; gap:16px; flex-wrap:wrap; align-items:flex-start; }
  video { width:960px; max-width:100%; background:#000; }
  .panel { background:var(--card); border:1px solid var(--line); border-radius:8px; padding:12px; min-width:300px; max-width:460px; }
  button, select, input { font:inherit; margin:2px; }
  small { color:var(--muted); }
  li { margin:3px 0; }
</style>
</head>
<body>
<h1>Fight labelling</h1>
<p><small>Label what you see; no model output is shown here. Keys: Space play/pause · , and . one frame back/forward ·
1 / 2 / 3 speed 0.25× / 0.5× / 1×. Times are seconds from the start of the clip.</small></p>
<label>Fight <select id="fight"></select></label> <span id="status"></span>
<div id="wrap">
  <div><video id="v" controls preload="auto"></video><div>Time <b id="t">0.00</b> s</div></div>
  <div class="panel">
    <div><button id="start">Fight starts here</button> <span id="startv">not set</span></div>
    <hr>
    <div>My cast:
      <button data-key="Q">Q</button><button data-key="W">W</button><button data-key="E">E</button><button data-key="R">R</button>
      <select id="outcome"><option value="missed">missed</option><option value="hit">hit</option><option value="na">n/a (not aimed at a champion)</option></select>
    </div>
    <hr>
    <div>Hit I could have dodged, from <select id="enemy"></select>
      key <select id="dkey"><option value="">?</option><option>Q</option><option>W</option><option>E</option><option>R</option></select>
      <button id="dodge">Add at this time</button></div>
    <hr>
    <div>Positioning <select id="cat"></select> <input id="note" placeholder="note (needed for other)">
      <button id="pstart">Start</button><button id="pend">End</button> <span id="popen"></span></div>
    <hr>
    <label><input type="checkbox" id="sure" checked> sure</label>
    <ul id="list"></ul>
    <button id="save">Save labels</button>
  </div>
</div>
<script>
const CATS = ["ahead_of_team", "alone", "in_range_of_several", "unwarded_bush_or_fog", "cut_off", "other"];
const FRAME = 1 / 30;
let fights = [], cur = null, doc = null, openPos = null;
const $ = id => document.getElementById(id), v = $("v");
const now = () => Math.round(v.currentTime * 100) / 100;
CATS.forEach(c => $("cat").add(new Option(c, c)));
v.addEventListener("timeupdate", () => { $("t").textContent = v.currentTime.toFixed(2); });
document.addEventListener("keydown", e => {
  if (["INPUT", "SELECT"].includes(e.target.tagName)) return;
  if (e.key === " ") { e.preventDefault(); v.paused ? v.play() : v.pause(); }
  if (e.key === ",") { v.pause(); v.currentTime = Math.max(0, v.currentTime - FRAME); }
  if (e.key === ".") { v.pause(); v.currentTime = v.currentTime + FRAME; }
  if (e.key === "1") v.playbackRate = 0.25;
  if (e.key === "2") v.playbackRate = 0.5;
  if (e.key === "3") v.playbackRate = 1;
});
function render() {
  $("startv").textContent = doc.fight_start == null ? "not set" : doc.fight_start.toFixed(2) + " s";
  const rows = [
    ...doc.casts.map((c, i) => ["casts", i, `${c.t.toFixed(2)} s · cast ${c.key} · ${c.outcome}`, c.sure]),
    ...doc.dodgeable.map((d, i) => ["dodgeable", i, `${d.t.toFixed(2)} s · dodgeable from ${d.enemy} ${d.key || ""}`, d.sure]),
    ...doc.positioning.map((p, i) => ["positioning", i, `${p.start.toFixed(2)}–${p.end.toFixed(2)} s · ${p.category} ${p.note || ""}`, p.sure])];
  const ul = $("list");
  ul.textContent = "";
  rows.forEach(([k, i, text, sure]) => {
    const li = document.createElement("li");
    li.textContent = text + (sure ? " " : " (unsure) ");
    const b = document.createElement("button");
    b.textContent = "delete";
    b.onclick = () => { doc[k].splice(i, 1); render(); };
    li.append(b);
    ul.append(li);
  });
  $("popen").textContent = openPos == null ? "" : `open from ${openPos.toFixed(2)} s`;
}
async function load(fid) {
  cur = fights.find(f => f.fight_id === fid);
  v.src = cur.clip;
  openPos = null;
  doc = await (await fetch(`/api/labels/${fid}`)).json();
  const en = $("enemy");
  en.textContent = "";
  cur.enemies.forEach(n => en.add(new Option(n, n)));
  $("status").textContent = `your champion: ${cur.player} · clip ${cur.clip_len} s`;
  render();
}
function fill() {
  const s = $("fight"), keep = s.value;
  s.textContent = "";
  fights.forEach(f => s.add(new Option((f.done ? "✓ " : "") + f.fight_id, f.fight_id)));
  if (keep) s.value = keep;
}
$("start").onclick = () => { doc.fight_start = now(); render(); };
document.querySelectorAll("[data-key]").forEach(b => b.onclick = () => {
  doc.casts.push({t: now(), key: b.dataset.key, outcome: $("outcome").value, sure: $("sure").checked}); render(); });
$("dodge").onclick = () => {
  doc.dodgeable.push({t: now(), enemy: $("enemy").value, key: $("dkey").value || null, sure: $("sure").checked}); render(); };
$("pstart").onclick = () => { openPos = now(); render(); };
$("pend").onclick = () => {
  if (openPos == null) return;
  doc.positioning.push({start: openPos, end: now(), category: $("cat").value, note: $("note").value, sure: $("sure").checked});
  openPos = null; render(); };
$("save").onclick = async () => {
  const r = await (await fetch(`/api/labels/${cur.fight_id}`, {method: "POST", headers: {"Content-Type": "application/json"},
                                                              body: JSON.stringify(doc)})).json();
  $("status").textContent = r.ok ? "saved" : "NOT saved: " + r.errors.join("; ");
  if (r.ok) { cur.done = true; fill(); }
};
$("fight").onchange = e => load(e.target.value);
(async () => { fights = await (await fetch("/api/fights")).json(); fill(); if (fights.length) load(fights[0].fight_id); })();
</script>
</body>
</html>
```

- [ ] **Step 7: Run the test and see it pass**

Run: `python vision/test_labels.py`
Expected: `9/9 tests passed`

- [ ] **Step 8: Commit**

```bash
git add vision/labels.py vision/sample.py vision/label_server.py vision/label_page/label.html vision/test_labels.py
git commit -m "Vision proof: labelling page, label checks and random main-set draw"
```

---

### Task 13: Ask the questions for a set of fights

**Files:**
- Create: `vision/run_questions.py`, `vision/test_run_questions.py`

**Interfaces:**
- Consumes: `questions.*` (Task 9), `vlm.ask`, `vlm.slug` (Task 10), `hud.load_layout`, `hud.write_sensors` (Task 6), `frames.*` (Task 5), `redact.redact` (Task 8), `replay_api.load_fields` (Task 3), sets and fights files.
- Produces:
  - `run_questions.plan_frames(clip_len, casts, drops) -> {"clip_len", "A": [{"start", "times"}], "B": [{"t", "key", "times"}], "C": [{"t", "times"}], "D": [t]}`
  - `run_questions.nearest_frame(times, t) -> int` (1-based)
  - `run_questions.ask_fight(fight_id, roster, colours, plan, casts_from, spec, ask_fn, frame_fn, variant="full") -> answers doc`
  - Answer file `research/vision_eval/answers/<slug>[__crop]/<fight_id>.json`: `{"model", "fight_id", "variant", "config", "A": [{"start", "times", "answer", "error", "seconds"}], "B": [{"t", "key", ...}], "C": [{"t", ...}], "D": [{"t", ...}], "vlm_casts"?: [...]}`

- [ ] **Step 1: Write the failing test `vision/test_run_questions.py`**

```python
"""Tests for vision/run_questions.py with a fake model and fake frames (no video, no model)."""
import collections, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_questions as rq
import testkit

ROSTER = {"player": "Lux", "player_team": "100",
          "teams": {"100": ["Lux", "Kayn", "Ezreal", "Morgana", "Gangplank"], "200": ["Vex", "Caitlyn", "Rammus", "Malzahar", "Tryndamere"]}}
COLOURS = {"100": "blue", "200": "red"}


def fake_frames(times, kind):
    return [f"{kind}_{t}.jpg" for t in times]


def test_plan_a_cuts_two_second_pieces_and_clamps_to_the_clip():
    p = rq.plan_a(7.0)
    assert [x["start"] for x in p] == [0.0, 2.0, 4.0, 6.0] and p[-1]["times"] == [6.0, 6.5, 7.0]


def test_plan_b_window_and_cast_frame():
    b = rq.plan_b([{"t": 5.0, "key": "Q"}], 30.0)[0]
    assert len(b["times"]) == 16 and b["times"][0] == 4.7 and b["times"][-1] == 6.2
    assert rq.nearest_frame(b["times"], 5.0) == 4
    early = rq.plan_b([{"t": 0.1, "key": "Q"}], 30.0)[0]
    assert early["times"][0] == 0.0 and rq.nearest_frame(early["times"], 0.1) == 2


def test_plan_c_and_d():
    c = rq.plan_c([3.0], 30.0)[0]
    assert len(c["times"]) == 9 and (c["times"][0], c["times"][-1]) == (2.0, 3.0)
    assert len(rq.plan_d(7.0)) == 15


def test_ask_fight_asks_every_group():
    plan = rq.plan_frames(4.0, [{"t": 1.0, "key": "Q"}], [2.0])
    calls = []

    def fake_ask(spec, q):
        calls.append(q["group"])
        return {"answer": {"ok": True}, "error": None, "seconds": 0.1}
    doc = rq.ask_fight("EUN1_1_F01", ROSTER, COLOURS, plan, "hud", "ollama:m", fake_ask, fake_frames)
    assert collections.Counter(calls) == {"A": 2, "B": 1, "C": 1, "D": 9}
    assert doc["B"][0]["key"] == "Q" and doc["config"]["FRAMES_PER_PIECE"] == 4 and doc["model"] == "ollama:m"


def test_missing_frames_are_recorded_not_asked():
    def never(spec, q):
        raise AssertionError("asked without frames")
    doc = rq.ask_fight("EUN1_1_F01", ROSTER, COLOURS, rq.plan_frames(2.0, [{"t": 1.0, "key": "W"}], []), "hud", "ollama:m",
                       never, lambda times, kind: [])
    entries = doc["A"] + doc["B"] + doc["D"]
    assert entries and all(e["error"] == "frames missing" and e["answer"] is None for e in entries)


def test_cast_finding_feeds_group_b_when_the_hud_cannot():
    def fake_ask(spec, q):
        if q["group"] == "cast_finding":
            return {"answer": {"casts": [{"key": "W", "frame": 2}]}, "error": None, "seconds": 0}
        return {"answer": {}, "error": None, "seconds": 0}
    doc = rq.ask_fight("EUN1_1_F01", ROSTER, COLOURS, rq.plan_frames(2.0, [], []), "vlm", "ollama:m", fake_ask, fake_frames)
    assert doc["vlm_casts"] == [{"t": 0.5, "key": "W"}] and [b["key"] for b in doc["B"]] == ["W"]


if __name__ == "__main__":
    testkit.run(globals())
```

- [ ] **Step 2: Run it and see it fail**

Run: `python vision/test_run_questions.py`
Expected: `ModuleNotFoundError: No module named 'run_questions'`

- [ ] **Step 3: Create `vision/run_questions.py`**

```python
"""Ask the vision questions for every fight in a set (EXECUTION_VLM_PLAN.md Section 4). Resumable: existing answer files are skipped.

  python vision/run_questions.py --set pilot --models ollama:qwen3-vl:8b,ollama:gemma4:e4b
  python vision/run_questions.py --set pilot --models ollama:qwen3-vl:8b --variant crop    # E5: group D on HUD + minimap crops

Frames are cut and name-blurred once per fight into vision_data/redacted/<fight_id>/; every model reads the same files.
Answer files (champion names and times only) go to research/vision_eval/answers/<model>[__crop]/<fight_id>.json.
"""
import argparse, json
import config, questions

FRAME_CONFIG_KEYS = ("PIECE_S", "FRAMES_PER_PIECE", "B_BEFORE_S", "B_AFTER_S", "B_STEP_S", "C_BEFORE_S", "C_STEP_S",
                     "D_STEP_S", "IMG_WIDTH")


def _clamp(times, clip_len):
    return [round(t, 3) for t in times if -1e-9 <= t <= clip_len + 1e-9]


def plan_a(clip_len):
    step, out, s = config.PIECE_S / config.FRAMES_PER_PIECE, [], 0.0
    while s < clip_len - 1e-9:
        out.append({"start": round(s, 3), "times": _clamp([s + k * step for k in range(config.FRAMES_PER_PIECE)], clip_len)})
        s += config.PIECE_S
    return out


def plan_b(casts, clip_len):
    nb, na = int(round(config.B_BEFORE_S / config.B_STEP_S)), int(round(config.B_AFTER_S / config.B_STEP_S))
    return [{"t": c["t"], "key": c["key"],
             "times": _clamp([c["t"] + k * config.B_STEP_S for k in range(-nb, na + 1)], clip_len)} for c in casts]


def plan_c(drops, clip_len):
    n = int(round(config.C_BEFORE_S / config.C_STEP_S))
    return [{"t": t, "times": _clamp([t - config.C_BEFORE_S + k * config.C_STEP_S for k in range(n + 1)], clip_len)}
            for t in drops]


def plan_d(clip_len):
    return [round(k * config.D_STEP_S, 3) for k in range(int(clip_len / config.D_STEP_S + 1e-9) + 1)]


def plan_frames(clip_len, casts, drops):
    return {"clip_len": clip_len, "A": plan_a(clip_len), "B": plan_b(casts, clip_len),
            "C": plan_c(drops, clip_len), "D": plan_d(clip_len)}


def nearest_frame(times, t):
    """1-based index of the frame closest to t."""
    return min(range(len(times)), key=lambda i: abs(times[i] - t)) + 1


def ask_fight(fight_id, roster, colours, plan, casts_from, spec, ask_fn, frame_fn, variant="full"):
    """One model's answers for one fight. frame_fn(times, kind) -> image paths for kind 'full', 'minimap' or 'hud'."""
    doc = {"model": spec, "fight_id": fight_id, "variant": variant,
           "config": {k: getattr(config, k) for k in FRAME_CONFIG_KEYS}, "A": [], "B": [], "C": [], "D": []}

    def run(build, wanted, imgs, **extra):
        if not wanted or len(imgs) != len(wanted):
            return dict(extra, answer=None, error="frames missing", seconds=0.0)
        r = ask_fn(spec, build(imgs))
        return dict(extra, answer=r["answer"], error=r["error"], seconds=r["seconds"])

    for pc in plan["A"]:
        doc["A"].append(run(lambda im: questions.group_a(roster, colours, im, pc["times"]), pc["times"],
                            frame_fn(pc["times"], "full"), start=pc["start"], times=pc["times"]))
    b_plan = plan["B"]
    if casts_from == "vlm":
        found = []
        for pc in plan["A"]:
            imgs = frame_fn(pc["times"], "full")
            if not pc["times"] or len(imgs) != len(pc["times"]):
                continue
            r = ask_fn(spec, questions.cast_finding(roster, colours, imgs, pc["times"]))
            for c in (r["answer"] or {}).get("casts", []):
                k = min(max(int(c.get("frame", 1)), 1), len(pc["times"])) - 1
                found.append({"t": pc["times"][k], "key": c["key"]})
        doc["vlm_casts"] = found
        b_plan = plan_b(found, plan["clip_len"])
    for b in b_plan:
        idx = nearest_frame(b["times"], b["t"]) if b["times"] else 1
        doc["B"].append(run(lambda im: questions.group_b(roster, colours, b["key"], idx, im, b["times"]), b["times"],
                            frame_fn(b["times"], "full"), t=b["t"], key=b["key"]))
    for c in plan["C"]:
        doc["C"].append(run(lambda im: questions.group_c(roster, colours, len(c["times"]), im, c["times"]), c["times"],
                            frame_fn(c["times"], "full"), t=c["t"]))
    first_kind, first_word = ("hud", "hud") if variant == "crop" else ("full", "screen")
    for t in plan["D"]:
        imgs = frame_fn([t], first_kind) + frame_fn([t], "minimap")
        doc["D"].append(run(lambda im: questions.group_d(roster, colours, im[0], im[1], first=first_word), [t, t], imgs, t=t))
    return doc


def make_frame_fn(fight_id, clip, layout):
    """Cuts frames once, blurs names on full frames, saves JPEGs under vision_data/redacted/<fight_id>/ and caches paths."""
    import frames, redact
    cache, out_dir = {}, config.DATA / "redacted" / fight_id

    def fn(times, kind):
        need = [t for t in times if (kind, t) not in cache]
        if need:
            got = frames.frames_at(clip, need)
            for t in need:
                fr = got.get(t)
                if fr is None:
                    continue
                if kind == "full":
                    img, width = redact.redact(fr, layout), config.IMG_WIDTH
                elif kind == "minimap":
                    img, width = frames.crop(fr, layout["minimap"]), None
                else:
                    img, width = frames.crop(fr, layout["hud_strip"]), None
                cache[(kind, t)] = str(frames.save_jpg(img, out_dir / f"{kind}_{t:08.3f}.jpg", width=width))
        return [cache[(kind, t)] for t in times if (kind, t) in cache]
    return fn


def main():
    import frames, hud, replay_api, vlm
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True)
    ap.add_argument("--models", required=True)
    ap.add_argument("--variant", choices=["full", "crop"], default="full")
    a = ap.parse_args()
    layout = hud.load_layout()
    colours = replay_api.load_fields()["values"]["team_colors"]
    ids = json.loads((config.EVAL / "sets" / f"{a.set}.json").read_text(encoding="utf-8"))["fights"]
    for fid in ids:
        doc = json.loads((config.EVAL / "fights" / f"{fid.rsplit('_F', 1)[0]}.json").read_text(encoding="utf-8"))
        clip = next((config.DATA / "clips").glob(fid + ".*"), None)
        if clip is None:
            print("no clip for", fid)
            continue
        info = frames.video_info(clip)
        clip_len = info["duration_s"] - 1.0 / info["fps"]
        sen_file = config.EVAL / "sensors" / f"{fid}.json"
        sen = json.loads(sen_file.read_text(encoding="utf-8")) if sen_file.exists() else hud.write_sensors(clip, fid, layout)
        plan = plan_frames(clip_len, sen.get("casts") or [], sen.get("drops", []))
        fn = make_frame_fn(fid, clip, layout)
        for spec in a.models.split(","):
            folder = vlm.slug(spec) + ("" if a.variant == "full" else "__" + a.variant)
            out = config.EVAL / "answers" / folder / f"{fid}.json"
            if out.exists():
                print("skip", out)
                continue
            ans = ask_fight(fid, doc["roster"], colours, plan, layout["casts_from"], spec, vlm.ask, fn, a.variant)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(ans, indent=2), encoding="utf-8")
            errors = sum(1 for g in "ABCD" for e in ans[g] if e["error"])
            print(f"done {spec} {fid}: {sum(len(ans[g]) for g in 'ABCD')} questions, {errors} with errors")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run the test and see it pass**

Run: `python vision/test_run_questions.py`
Expected: `6/6 tests passed`

- [ ] **Step 5: Commit**

```bash
git add vision/run_questions.py vision/test_run_questions.py
git commit -m "Vision proof: question runner with shared frames per fight"
```

---

### Task 14: Pilot game: label, run, measure, tune, set the bar

**Files:**
- Create: `vision/bench.py`, `vision/test_bench.py`, `research/vision_eval/bar.json` (step 13), `research/vision_eval/sets/one.json` (step 6, temporary)
- Modify (allowed only in this task): PROPOSED values in `vision/config.py`, `vision/hud.py`, `vision/minimap.py`

**Interfaces:**
- Consumes: everything above.
- Produces: `bench.parse_mem(text) -> int | None`; `bench.peak_vram(fn, every_s=0.2) -> (result, peak_mib | None)`; `research/vision_eval/bench_e2_<slug>.json`; `research/vision_eval/results_pilot.{json,md}`; `research/vision_eval/bar.json` = `{"committed_before_main_set": true, "groups": {"A": [rules], "B": [...], "C": [...], "D": [...]}}`.

- [ ] **Step 1: Write the failing test `vision/test_bench.py`**

```python
"""Tests for vision/bench.py (no GPU needed)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bench, testkit


def test_parse_mem_takes_the_largest_gpu_value():
    assert bench.parse_mem("5123\n") == 5123
    assert bench.parse_mem("100\n200\n") == 200
    assert bench.parse_mem("") is None


def test_peak_vram_returns_the_result_even_without_nvidia_smi():
    result, _ = bench.peak_vram(lambda: 42, every_s=0.01)
    assert result == 42


if __name__ == "__main__":
    testkit.run(globals())
```

- [ ] **Step 2: Run it and see it fail**

Run: `python vision/test_bench.py`
Expected: `ModuleNotFoundError: No module named 'bench'`

- [ ] **Step 3: Create `vision/bench.py`**

```python
"""E2 for the pilot (EXECUTION_VLM_PLAN.md Section 4): seconds and peak GPU memory per question at three image widths.

  python vision/bench.py --model ollama:qwen3-vl:8b --fight EUN1_4018767192_F01
Writes research/vision_eval/bench_e2_<model>.json. Close League first: the models need the GPU.
"""
import argparse, json, subprocess, threading, time
import config

WIDTHS = (640, 960, 1280)   # PROPOSED candidates; the pilot picks one for config.IMG_WIDTH


def parse_mem(text):
    vals = [int(x) for x in text.split() if x.strip().isdigit()]
    return max(vals) if vals else None


def peak_vram(fn, every_s=0.2):
    """Runs fn() while sampling nvidia-smi; returns (fn's result, peak MiB or None if nvidia-smi is unavailable)."""
    peak, stop = [None], threading.Event()

    def sample():
        while not stop.is_set():
            try:
                out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                                     capture_output=True, text=True, timeout=5).stdout
            except (OSError, subprocess.SubprocessError):
                return
            m = parse_mem(out)
            if m is not None:
                peak[0] = m if peak[0] is None else max(peak[0], m)
            time.sleep(every_s)
    th = threading.Thread(target=sample, daemon=True)
    th.start()
    try:
        result = fn()
    finally:
        stop.set()
        th.join(timeout=10)
    return result, peak[0]


def main():
    import frames, hud, questions, redact, replay_api, run_questions, vlm
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--fight", required=True)
    a = ap.parse_args()
    layout = hud.load_layout()
    colours = replay_api.load_fields()["values"]["team_colors"]
    doc = json.loads((config.EVAL / "fights" / f"{a.fight.rsplit('_F', 1)[0]}.json").read_text(encoding="utf-8"))
    clip = next((config.DATA / "clips").glob(a.fight + ".*"))
    piece = run_questions.plan_a(4.0)[0]
    got = frames.frames_at(clip, piece["times"])
    rows = []
    for w in WIDTHS:
        imgs = [str(frames.save_jpg(redact.redact(got[t], layout), config.DATA / "redacted" / "bench" / str(w) / f"{t:06.3f}.jpg", width=w))
                for t in piece["times"]]
        q = questions.group_a(doc["roster"], colours, imgs, piece["times"])
        res, peak = peak_vram(lambda: vlm.ask(a.model, q))
        rows.append({"width": w, "seconds": res["seconds"], "peak_vram_mib": peak, "error": res["error"], "answer": res["answer"]})
        print(rows[-1])
    out = config.EVAL / f"bench_e2_{vlm.slug(a.model)}.json"
    out.write_text(json.dumps({"model": a.model, "fight": a.fight, "frames": len(piece["times"]), "rows": rows}, indent=2), encoding="utf-8")
    print("saved", out)


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run the test and see it pass**

Run: `python vision/test_bench.py`
Expected: `2/2 tests passed`

- [ ] **Step 5: Record the pilot game and make the pilot set (owner's PC)**

1. Owner confirms which extra 16.21 replays are downloaded (Part 1 order of work, step 1); list their match ids in the Results log.
2. Open the replay of `EUN1_4018767192`. Run: `python vision/record.py fights --match EUN1_4018767192 --platform eun1 --riot-id "<owner's Riot ID>"`
   Expected: `<n> fights -> ...` and then `recorded EUN1_4018767192_F01.webm` and so on.
3. Run: `python vision/sample.py pilot --game EUN1_4018767192`
   Expected: `pilot: <n> fights`

- [ ] **Step 6: Owner labels the pilot fights, blind, and the labels are committed (before any model run)**

1. Run: `python vision/label_server.py --set pilot`, open http://127.0.0.1:8810, label every fight (Section 3), and save each one. The page shows "saved" or the exact problems.
2. Commit before running any model:

```bash
git add research/vision_labels research/vision_eval/sets/pilot.json research/vision_eval/fights
git commit -m "Vision proof: pilot labels (blind, before any model run)"
```

3. Write the commit hash into the Results log ("Pilot labels committed").

- [ ] **Step 7: One fight end to end, then the whole pilot**

1. Create `research/vision_eval/sets/one.json` containing `{"name": "one", "fights": ["EUN1_4018767192_F01"]}`.
2. Run: `python vision/run_questions.py --set one --models ollama:qwen3-vl:8b`
   Expected: `done ollama:qwen3-vl:8b EUN1_4018767192_F01: <k> questions, <e> with errors`. Open the answer file and a few frames in `vision_data/redacted/EUN1_4018767192_F01/`. Errors other than model mistakes (crashes, empty frames, schema rejections) must be fixed before going on. Then delete `sets/one.json`.
3. Run all models on the pilot. Leave out the hosted model if the Gemini terms check (Task 10) ruled it out:
   `python vision/run_questions.py --set pilot --models ollama:qwen3-vl:8b,ollama:gemma4:e4b,gemini:<model>`
4. Run: `python vision/minimap.py check EUN1_4018767192` and copy the found rate and median error into the Results log.

- [ ] **Step 8: E2 and E5**

1. `python vision/bench.py --model ollama:qwen3-vl:8b --fight EUN1_4018767192_F01`, then the same with `ollama:gemma4:e4b`. Copy seconds and peak MiB per width into the Results log (E2).
2. `python vision/run_questions.py --set pilot --models ollama:qwen3-vl:8b,ollama:gemma4:e4b --variant crop`
3. Score the pilot, including the crop variants:
   `python vision/score.py --set pilot --models ollama:qwen3-vl:8b,ollama:qwen3-vl:8b__crop,ollama:gemma4:e4b,ollama:gemma4:e4b__crop,gemini:<model>`
   Expected: `wrote results_pilot.json and .md for 5 model(s)`. Copy group D full vs crop into the Results log (E5).

- [ ] **Step 9: Tune (the only point where PROPOSED values may change)**

Read `research/vision_eval/results_pilot.md` with the owner. Change PROPOSED values only for a stated reason, recorded in the Results log: `IMG_WIDTH` (from E2), `FRAMES_PER_PIECE`, the group D variant (from E5), HUD thresholds, `minimap.MIN_SCORE`, tolerances. After any change to frame settings, delete the pilot answers and frames (`research/vision_eval/answers/*/EUN1_4018767192_*.json` and `vision_data/redacted/EUN1_4018767192_*`) and repeat step 7.3 and step 8.3. **State in the thesis that pilot numbers are optimistic after tuning; the main set is the real test.**

- [ ] **Step 10: Write and commit the pass bar (before the main set)**

The owner chooses the `min` values from the pilot results; the `beat` rules are fixed by Section 5. Write `research/vision_eval/bar.json`, for example:

```json
{
  "committed_before_main_set": true,
  "chosen_from": "results_pilot.md",
  "groups": {
    "A": [{"metric": "death_recall", "min": 0.0}, {"metric": "victim_acc", "beat": "victim_baseline"}],
    "B": [{"metric": "missed_precision", "min": 0.0}, {"metric": "hit_miss_acc", "beat": "hit_miss_baseline"}],
    "C": [{"metric": "dodge_precision", "min": 0.0}, {"metric": "candidate_acc", "beat": "candidate_baseline"}],
    "D": [{"metric": "precision_all", "min": 0.0}, {"metric": "precision_all", "beat": "flag_all_precision_all"}]
  }
}
```

**Every `0.0` above must be replaced by the owner's chosen minimum before committing**; more `min` rules may be added per group. Then:

```bash
git add vision/bench.py vision/test_bench.py vision/config.py vision/hud.py vision/minimap.py research/vision_eval EXECUTION_VLM_PLAN.md
git commit -m "Vision proof: pilot results, E2/E5, tuned settings and the pass bar (before main set)"
```

Write the commit hash into the Results log ("Pass bar committed"). From here on, the PROPOSED values are frozen.

---

### Task 15: Main set: record, draw, label, run, score

**Files:**
- Create: `research/vision_eval/sets/main.json`, `research/vision_labels/<fight_id>.json` (20), `research/vision_eval/results_main.{json,md}`

**Interfaces:**
- Consumes: Tasks 4, 12, 13, 11 tools; `bar.json` from Task 14.
- Produces: the measured proof, `results_main.md` with PASS/FAIL per group and model.

- [ ] **Step 1: Record the other games (owner's PC)**

For each extra 16.21 replay: open it in the client, then run
`python vision/record.py fights --match <match_id> --platform eun1 --riot-id "<owner's Riot ID>"`.

- [ ] **Step 2: Draw the main set and commit it before labelling**

```bash
python vision/sample.py main --pilot EUN1_4018767192
git add research/vision_eval/sets/main.json research/vision_eval/fights
git commit -m "Vision proof: main set drawn at random (seed 2026) before labelling"
```

Expected output of the first command: `main: 20 fights from <g> games` (fewer than 20 if the games have fewer fights; report the real number).

- [ ] **Step 3: Owner labels the 20 fights, blind; commit before any model run**

`python vision/label_server.py --set main`, label and save each fight, then:

```bash
git add research/vision_labels
git commit -m "Vision proof: main-set labels (blind, before any model run)"
```

Write the hash into the Results log.

- [ ] **Step 4: Run all models and score**

```bash
python vision/run_questions.py --set main --models ollama:qwen3-vl:8b,ollama:gemma4:e4b,gemini:<model>
python vision/score.py --set main --models ollama:qwen3-vl:8b,ollama:gemma4:e4b,gemini:<model>
```

Expected: `wrote results_main.json and .md for 3 model(s)`. Add `--variant crop` and `__crop` names only if the pilot (step 9) chose the crop variant for group D.

- [ ] **Step 5: Commit the results exactly as produced**

```bash
git add research/vision_eval
git commit -m "Vision proof: main-set answers, sensors and results"
```

Do not change any setting after this commit. A second run with different settings is a new experiment and must be reported as one.

---

### Task 16: Explanations with the visual gate

**Files:**
- Create: `vision/explain.py`, `vision/test_explain.py`

**Interfaces:**
- Consumes: `coach.numbers_in`, `coach.BANNED`, `coach.Vocab`, `coach.champion_map`, `items.load_items`, `llm.chat` (all in `demo/`); units from `score.build_unit`.
- Produces:
  - `explain.findings(fight, player, unit, passed, vocab) -> [{"id": "V1", "t", "evidence": "data"|"frame", "claim": "death"|"missed_skill"|"dodgeable"|"positioning", "text", "names", "numbers"}]`
  - `explain.check_steps(report, finds, vocab) -> {"ok", "violations": [{"type", "where", "detail"}]}`
  - `explain.fallback(finds) -> report`, `explain.generate_steps(finds, vocab, model="qwen3:8b", chat=llm.chat, retries=2) -> {"report", "gate", "fallback"}`
  - `explain.default_vocab(patch) -> coach.Vocab`

- [ ] **Step 1: Write the failing test `vision/test_explain.py`**

```python
"""Tests for vision/explain.py (no model: the writer is faked)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import explain, testkit
from explain import coach

FIGHT = {"fight_id": "EUN1_1_F01", "start_s": 100.0, "anchors": [
    {"t_s": 110.0, "type": "kill", "victim": "Lux", "killer": "Kayn"},
    {"t_s": 112.0, "type": "kill", "victim": "Vex", "killer": "Lux"},
    {"t_s": 113.0, "type": "objective"}]}
UNIT = {"B": {"judged": [{"t": 4.0, "key": "Q", "aimed": "yes", "hit": "no"}, {"t": 6.0, "key": "W", "aimed": "yes", "hit": "yes"}]},
        "C": {"judged": [{"t": 9.5, "hit_by_ability": "yes", "visible": "yes", "could_avoid": "yes", "caster": "MonkeyKing"}]},
        "D": {"flags": [{"t": 2.0, "category": "alone"}, {"t": 2.5, "category": "alone"}, {"t": 5.0, "category": "alone"}]}}
VOCAB = coach.Vocab({}, {"Lux": "Lux", "Kayn": "Kayn", "Vex": "Vex", "MonkeyKing": "Wukong"})


def test_only_groups_that_passed_become_findings():
    assert [x["claim"] for x in explain.findings(FIGHT, "Lux", UNIT, set(), VOCAB)] == ["death", "death"]
    f = explain.findings(FIGHT, "Lux", UNIT, {"B", "C", "D"}, VOCAB)
    assert [x["claim"] for x in f] == ["positioning", "missed_skill", "positioning", "dodgeable", "death", "death"]
    assert [x["id"] for x in f] == ["V1", "V2", "V3", "V4", "V5", "V6"]


def test_findings_use_display_names():
    dodge = [x for x in explain.findings(FIGHT, "Lux", UNIT, {"C"}, VOCAB) if x["claim"] == "dodgeable"][0]
    assert "Wukong" in dodge["text"] and dodge["names"] == ["Wukong"]


def test_the_fallback_text_passes_the_gate():
    finds = explain.findings(FIGHT, "Lux", UNIT, {"B", "C", "D"}, VOCAB)
    assert explain.check_steps(explain.fallback(finds), finds, VOCAB)["ok"]


def test_the_gate_catches_each_kind_of_problem():
    finds = explain.findings(FIGHT, "Lux", UNIT, {"B", "D"}, VOCAB)
    miss = next(f["id"] for f in finds if f["claim"] == "missed_skill")
    death = next(f["id"] for f in finds if f["claim"] == "death")

    def report_with(ref, text):
        r = explain.fallback(finds)
        for s in r["steps"]:
            if s["ref"] == ref:
                s["text"] = text
        return r
    cases = [(miss, "Your Q missed its target.", "hedge"),
             (miss, "Your Q possibly missed, and you could dodge more.", "claim"),
             (death, "You were killed by Kayn after 3 hits.", "number"),
             (death, "You were killed by Vex.", "name"),
             (death, "You died because Kayn was ahead.", "tone")]
    for ref, text, kind in cases:
        gate = explain.check_steps(report_with(ref, text), finds, VOCAB)
        assert any(v["type"] == kind for v in gate["violations"]), (text, gate)
    r = explain.fallback(finds)
    r["steps"].pop()
    assert any(v["type"] == "coverage" for v in explain.check_steps(r, finds, VOCAB)["violations"])


def test_generate_accepts_a_good_answer_and_falls_back_after_bad_ones():
    finds = explain.findings(FIGHT, "Lux", UNIT, {"B"}, VOCAB)
    calls = []

    def chat_good(model, system, user, schema, temperature, seed):
        calls.append(seed)
        return explain.fallback(finds), "", {}
    r = explain.generate_steps(finds, VOCAB, chat=chat_good)
    assert r["fallback"] is False and len(calls) == 1

    def chat_bad(model, system, user, schema, temperature, seed):
        return {"steps": [], "summary": "x"}, "", {}
    r = explain.generate_steps(finds, VOCAB, chat=chat_bad)
    assert r["fallback"] is True and r["report"] == explain.fallback(finds)


if __name__ == "__main__":
    testkit.run(globals())
```

- [ ] **Step 2: Run it and see it fail**

Run: `python vision/test_explain.py`
Expected: `ModuleNotFoundError: No module named 'explain'`

- [ ] **Step 3: Create `vision/explain.py`**

```python
"""Fight explanations for the report (EXECUTION_VLM_PLAN.md Section 6): findings -> local writer -> visual gate.

Reuses demo/coach.py (numbers_in, BANNED, Vocab) and demo/llm.py. Only claim types whose group passed the bar become
findings. Every visual claim must be hedged and may not use the words of another claim type ("no more than the answer said").
"""
import collections, re, sys
import config
sys.path.insert(0, str(config.ROOT / "demo"))
import coach  # noqa: E402
import llm    # noqa: E402

HEDGES = r"\b(?:possible|possibly|might|may|maybe|appears?|seems?|likely|looks like)\b"
EXTRA_BANNED = [r"\bdied because\b", r"\bbecause of you\b", r"\bwould have (?:won|survived)\b", r"\bguarantee", r"\bshould have\b"]
CLAIM_WORDS = {"missed_skill": r"\bmiss(?:ed|es|ing)?\b",
               "dodgeable": r"\b(?:dodg\w*|sidestep\w*|step(?:ped|ping)? (?:out|aside|sideways))\b",
               "positioning": r"\b(?:position\w*|ahead|alone|bush\w*|fog\w*|cut off|surrounded)\b"}
POS_TEXT = {"ahead_of_team": "You may have been further forward than the rest of your team here.",
            "alone": "You might have had no allies nearby at this moment.",
            "in_range_of_several": "You may have been within reach of several enemies here.",
            "unwarded_bush_or_fog": "You possibly walked into an area without vision here.",
            "cut_off": "Enemies may have been between you and your team here."}
MAX_WORDS = 40
FALLBACK_SUMMARY = "Watch these moments again in your replay and pick one thing to try next game."
SYSTEM = ("You write short coaching notes for ONE League of Legends player about one fight in their replay. Address the player as "
          "'you'. You get numbered findings. Write exactly one step per finding and put its id in 'ref'. Keep each finding's meaning; "
          "add no facts, names or numbers that are not in that finding. Findings marked POSSIBLE must stay hedged (possibly, might, "
          "may). Never say why the player died and never say the game would have been won. Then write a one-sentence encouraging "
          "'summary' with no names and no numbers.")
SCHEMA = {"type": "object", "required": ["steps", "summary"], "properties": {
    "steps": {"type": "array", "items": {"type": "object", "required": ["ref", "text"],
                                         "properties": {"ref": {"type": "string"}, "text": {"type": "string"}}}},
    "summary": {"type": "string"}}}


def merge_flags(flags, gap=None):
    """Consecutive flags of one category (at most 1.5 sampling steps apart) become one finding at the first time."""
    gap = config.D_STEP_S * 1.5 if gap is None else gap
    out, last = [], {}
    for f in sorted(flags, key=lambda x: x["t"]):
        prev = last.get(f["category"])
        if prev is None or f["t"] - prev > gap + 1e-9:
            out.append(dict(f))
        last[f["category"]] = f["t"]
    return out


def findings(fight, player, unit, passed, vocab):
    disp, s0, out = vocab.display, fight["start_s"], []

    def add(t, evidence, claim, text, names):
        out.append({"t": round(t, 1), "evidence": evidence, "claim": claim, "text": text, "names": names, "numbers": []})
    for a in fight["anchors"]:
        if a["type"] != "kill":
            continue
        killer, victim = disp(a["killer"]), disp(a["victim"])
        if a["victim"] == player:
            if a["killer"] == "executed":
                add(a["t_s"] - s0, "data", "death", "You were killed by a tower or minions.", [])
            else:
                add(a["t_s"] - s0, "data", "death", f"You were killed by {killer}.", [killer])
        elif a["killer"] == player:
            add(a["t_s"] - s0, "data", "death", f"You took down {victim}.", [victim])
        else:
            add(a["t_s"] - s0, "data", "death", f"{victim} went down while you helped.", [victim])
    if "B" in passed:
        for j in unit["B"]["judged"]:
            if j["aimed"] == "yes" and j["hit"] == "no":
                add(j["t"], "frame", "missed_skill", f"Your {j['key']} possibly missed its target.", [])
    if "C" in passed:
        for j in unit["C"]["judged"]:
            if all(j[k] == "yes" for k in ("hit_by_ability", "visible", "could_avoid")):
                who = disp(j["caster"]) if j["caster"] != "cant_tell" else None
                text = (f"An ability from {who} that was visible coming might have been avoidable." if who
                        else "An enemy ability that was visible coming might have been avoidable.")
                add(j["t"], "frame", "dodgeable", text, [who] if who else [])
    if "D" in passed:
        for f in merge_flags(unit["D"]["flags"]):
            add(f["t"], "frame", "positioning", POS_TEXT[f["category"]], [])
    out.sort(key=lambda f: f["t"])
    for i, f in enumerate(out, 1):
        f["id"] = f"V{i}"
    return out


def check_steps(report, finds, vocab):
    V, by = [], {f["id"]: f for f in finds}

    def viol(t, where, detail):
        V.append({"type": t, "where": where, "detail": detail})
    if not isinstance(report, dict) or not isinstance(report.get("steps"), list) or not isinstance(report.get("summary"), str):
        return {"ok": False, "violations": [{"type": "structure", "where": "-", "detail": "steps or summary missing"}]}

    def rules(text, where, f):
        if len(text.split()) > MAX_WORDS:
            viol("too_long", where, f"{len(text.split())} words (limit {MAX_WORDS})")
        allowed = set(f["numbers"]) if f else set()
        for n in coach.numbers_in(text):
            if n not in allowed:
                viol("number", where, f"{n:g} is not in the finding")
        names = set(f["names"]) if f else set()
        for nm in vocab.find(text):
            if nm not in names:
                viol("name", where, f"'{nm}' is not in the finding")
        for rx in coach.BANNED + EXTRA_BANNED:
            m = re.search(rx, text, flags=re.I)
            if m:
                viol("tone", where, f"banned wording '{m.group(0)}'")
        own = f["claim"] if f else None
        for claim, rx in CLAIM_WORDS.items():
            if claim != own and re.search(rx, text, flags=re.I):
                viol("claim", where, f"wording of a '{claim}' claim, which this finding does not make")
        if f and f["evidence"] == "frame" and not re.search(HEDGES, text, flags=re.I):
            viol("hedge", where, "a possible (video) finding must stay hedged")
    seen = collections.Counter()
    for s in report["steps"]:
        ref = s.get("ref") if isinstance(s, dict) else None
        if ref not in by:
            viol("ref", "steps", f"unknown ref {ref!r}")
            continue
        seen[ref] += 1
        rules(s.get("text", ""), ref, by[ref])
    rules(report["summary"], "summary", None)
    for f in finds:
        if seen[f["id"]] != 1:
            viol("coverage", f["id"], f"covered {seen[f['id']]} times (must be exactly once)")
    return {"ok": not V, "violations": V}


def brief_text(finds):
    return "\n".join(f"{f['id']} [{'POSSIBLE' if f['evidence'] == 'frame' else 'FACT'}]: {f['text']}" for f in finds)


def fallback(finds):
    return {"steps": [{"ref": f["id"], "text": f["text"]} for f in finds], "summary": FALLBACK_SUMMARY}


def generate_steps(finds, vocab, model="qwen3:8b", chat=llm.chat, retries=2):
    if not finds:
        return {"report": fallback(finds), "gate": {"ok": True, "violations": []}, "fallback": False}
    user, feedback, gate = brief_text(finds), "", None
    for k in range(retries + 1):
        msg = user + (f"\n\nYOUR PREVIOUS ANSWER BROKE THESE RULES, fix them and keep everything else:\n{feedback}" if feedback else "")
        parsed, _, _ = chat(model, SYSTEM, msg, SCHEMA, temperature=0.2, seed=7 + k)
        gate = check_steps(parsed, finds, vocab)
        if gate["ok"]:
            return {"report": parsed, "gate": gate, "fallback": False}
        feedback = "\n".join(f"- [{v['where']}] {v['type']}: {v['detail']}" for v in gate["violations"][:8])
    return {"report": fallback(finds), "gate": gate, "fallback": True}


def default_vocab(patch):
    import items
    db, ver = items.load_items(patch + ".1")
    return coach.Vocab(db, coach.champion_map(ver))
```

- [ ] **Step 4: Run the test and see it pass**

Run: `python vision/test_explain.py`
Expected: `5/5 tests passed`

- [ ] **Step 5: Commit**

```bash
git add vision/explain.py vision/test_explain.py
git commit -m "Vision proof: fight explanations with the visual gate rule"
```

---

### Task 17: Report pages (coach view and proof view)

**Files:**
- Create: `vision/report.py`, `vision/report_template.html`, `vision/test_report.py`

**Interfaces:**
- Consumes: `score.build_unit`, `score.match_times`, `score._call_b`, `score._claim_c`, `explain.findings`, `explain.generate_steps`, `explain.default_vocab`, `labels.empty`, `vlm.slug`; fights, answers, sensors, labels and `results_<set>.json`.
- Produces: `report.proof_rows(unit) -> [{"t", "what", "model", "owner", "agree"}]`; `report.render(data, template_text) -> html`; `report.build(game, spec, set_name, vocab=None, gen=None) -> path` (`vision_data/reports/<game>__<slug>.html`).

- [ ] **Step 1: Write the failing test `vision/test_report.py`**

```python
"""Tests for vision/report.py with temporary folders and a fake writer (no model, no video)."""
import json, pathlib, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import config, explain, report, testkit
from explain import coach

VOCAB = coach.Vocab({}, {"Lux": "Lux", "Kayn": "Kayn", "Vex": "Vex"})


def test_proof_rows_mark_agreement_and_misses():
    unit = {"B": {"owner": [{"t": 1.0, "key": "Q", "outcome": "missed", "sure": True}, {"t": 6.0, "key": "E", "outcome": "hit", "sure": True}],
                  "hud": [{"t": 1.1, "key": "Q"}], "judged": [{"t": 1.1, "key": "Q", "aimed": "yes", "hit": "no"}]},
            "C": {"owner": [{"t": 9.0, "enemy": "Vex", "sure": True}], "candidates": [3.0],
                  "judged": [{"t": 3.0, "hit_by_ability": "yes", "visible": "yes", "could_avoid": "yes", "caster": "Vex"}]},
            "D": {"owner": [{"start": 4.0, "end": 5.0, "category": "alone", "sure": True}],
                  "flags": [{"t": 4.5, "category": "alone"}], "assessed": [4.5], "cant_tell": 0}}
    rows = [(r["what"], r["model"], r["owner"], r["agree"]) for r in report.proof_rows(unit)]
    for expected in [("Q cast", "missed", "missed", True), ("E cast", "not found", "hit", False),
                     ("hit taken", "dodgeable", "not marked", False), ("hit taken", "not found", "dodgeable", False),
                     ("positioning", "alone", "alone", True)]:
        assert expected in rows, (expected, rows)


def test_render_embeds_data_safely():
    html = report.render({"x": "</script><b>"}, "<script>const DATA = /*DATA*/null;</script>")
    assert "<\\/script>" in html and "/*DATA*/" not in html


def test_template_has_the_marker_and_no_outside_scripts():
    t = report.TEMPLATE.read_text(encoding="utf-8")
    assert report.MARK in t and "<script src" not in t


def test_build_shows_only_data_claims_when_no_group_passed():
    with tempfile.TemporaryDirectory() as d:
        root = pathlib.Path(d)
        old = (config.EVAL, config.LABELS, config.DATA)
        config.EVAL, config.LABELS, config.DATA = root / "eval", root / "labels", root / "data"
        try:
            fight = {"fight_id": "EUN1_1_F01", "start_s": 100.0, "end_s": 125.0,
                     "anchors": [{"t_s": 110.0, "type": "kill", "victim": "Lux", "killer": "Kayn", "assists": [], "position": [1, 1]}]}
            doc = {"match_id": "EUN1_1", "patch": "16.21", "duration_s": 1800, "fights": [fight],
                   "roster": {"player": "Lux", "player_team": "100", "teams": {"100": ["Lux"], "200": ["Kayn", "Vex"]}}}
            answers = {"A": [], "B": [{"t": 4.0, "key": "Q", "answer": {"aimed_at_enemy_champion": "yes", "hit_enemy_champion": "no"}}],
                       "C": [], "D": []}
            for path, content in [(config.EVAL / "fights" / "EUN1_1.json", doc),
                                  (config.EVAL / "answers" / "ollama_m" / "EUN1_1_F01.json", answers),
                                  (config.EVAL / "sensors" / "EUN1_1_F01.json", {"casts": [{"t": 4.0, "key": "Q"}], "drops": []})]:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(json.dumps(content))
            (config.DATA / "clips").mkdir(parents=True)
            (config.DATA / "clips" / "EUN1_1_F01.webm").write_bytes(b"")
            fake = lambda finds, vocab: {"report": explain.fallback(finds), "fallback": False}
            out = report.build("EUN1_1", "ollama:m", "main", vocab=VOCAB, gen=fake)
            html = out.read_text(encoding="utf-8")
            assert "You were killed by Kayn." in html and "possibly missed" not in html
            assert "../clips/EUN1_1_F01.webm" in html and "puuid" not in html
        finally:
            config.EVAL, config.LABELS, config.DATA = old


if __name__ == "__main__":
    testkit.run(globals())
```

- [ ] **Step 2: Run it and see it fail**

Run: `python vision/test_report.py`
Expected: `ModuleNotFoundError: No module named 'report'`

- [ ] **Step 3: Create `vision/report.py`**

```python
"""Per-game report pages (EXECUTION_VLM_PLAN.md Section 6): coach view and proof view.
Pages link to the local clips, so they are written to vision_data/reports/ (never committed).

  python vision/report.py --game EUN1_4018767192 --model ollama:qwen3-vl:8b --set main
"""
import argparse, json, pathlib
import config, explain, labels, score

TEMPLATE = pathlib.Path(__file__).parent / "report_template.html"
MARK = "/*DATA*/null"


def _load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def proof_rows(unit):
    """Each model claim next to the owner's label, plus labels the model did not find."""
    rows, b = [], unit["B"]
    judged = {(x["key"], round(x["t"], 3)): x for x in b["judged"]}
    for key in config.ABILITY_KEYS:
        o = [x for x in b["owner"] if x["key"] == key and x["outcome"] in ("hit", "missed")]
        h = [x for x in b["hud"] if x["key"] == key]
        pairs, _, unmatched = score.match_times([x["t"] for x in h], [x["t"] for x in o], config.CAST_TOL_S)
        for i, j in pairs:
            call = score._call_b(judged.get((key, round(h[i]["t"], 3)))) or "cant_tell"
            rows.append({"t": h[i]["t"], "what": f"{key} cast", "model": call, "owner": o[j]["outcome"], "agree": call == o[j]["outcome"]})
        for j in unmatched:
            rows.append({"t": o[j]["t"], "what": f"{key} cast", "model": "not found", "owner": o[j]["outcome"], "agree": False})
    c, tol = unit["C"], config.DODGE_TOL_S
    otimes, covered = [x["t"] for x in c["owner"]], set()
    for j in c["judged"]:
        near = [k for k, t in enumerate(otimes) if abs(j["t"] - t) <= tol + 1e-9]
        covered.update(near)
        claim = score._claim_c(j)
        model = "cant_tell" if claim is None else ("dodgeable" if claim else "not dodgeable")
        rows.append({"t": j["t"], "what": "hit taken", "model": model, "owner": "dodgeable" if near else "not marked",
                     "agree": claim is not None and claim == bool(near)})
    for k, t in enumerate(otimes):
        if k not in covered:
            rows.append({"t": t, "what": "hit taken", "model": "not found", "owner": "dodgeable", "agree": False})
    d, ptol = unit["D"], config.POS_TOL_S

    def inside(t, x):
        return x["start"] - ptol <= t <= x["end"] + ptol
    for f in d["flags"]:
        ok = any(x["category"] == f["category"] and inside(f["t"], x) for x in d["owner"])
        rows.append({"t": f["t"], "what": "positioning", "model": f["category"], "owner": f["category"] if ok else "not marked", "agree": ok})
    for x in d["owner"]:
        if not any(f["category"] == x["category"] and inside(f["t"], x) for f in d["flags"]):
            rows.append({"t": x["start"], "what": "positioning", "model": "not flagged", "owner": x["category"], "agree": False})
    return sorted(rows, key=lambda r: r["t"])


def group_status(spec, set_name):
    f = config.EVAL / f"results_{set_name}.json"
    if not f.exists():
        return {g: {"pass": None, "metrics": {}} for g in "ABCD"}
    res = _load(f)
    r, bar = res["results"].get(spec), res.get("bar_check", {}).get(spec, {})
    return {g: {"pass": bar[g]["pass"] if g in bar else None, "metrics": r["all"][g]["metrics"] if r else {}} for g in "ABCD"}


def render(data, template_text):
    if MARK not in template_text:
        raise ValueError("the template has no data marker")
    return template_text.replace(MARK, json.dumps(data).replace("</", "<\\/"))


def build(game, spec, set_name, vocab=None, gen=None):
    import vlm
    gen = gen or explain.generate_steps
    doc = _load(config.EVAL / "fights" / f"{game}.json")
    status = group_status(spec, set_name)
    passed = {g for g, s in status.items() if s.get("pass")}
    vocab = vocab or explain.default_vocab(doc["patch"])
    player, fights_out = doc["roster"]["player"], []
    for f in doc["fights"]:
        fid = f["fight_id"]
        ans_p = config.EVAL / "answers" / vlm.slug(spec) / f"{fid}.json"
        sen_p, lab_p = config.EVAL / "sensors" / f"{fid}.json", config.LABELS / f"{fid}.json"
        clip = next((config.DATA / "clips").glob(fid + ".*"), None)
        if not ans_p.exists() or not sen_p.exists() or clip is None:
            continue
        lab = _load(lab_p) if lab_p.exists() else labels.empty(fid)
        unit = score.build_unit(f, player, lab, _load(ans_p), _load(sen_p))
        finds = explain.findings(f, player, unit, passed, vocab)
        by_id = {x["id"]: x for x in finds}
        out = gen(finds, vocab)
        steps = [{"t": by_id[s["ref"]]["t"], "text": s["text"], "evidence": by_id[s["ref"]]["evidence"], "claim": by_id[s["ref"]]["claim"]}
                 for s in out["report"]["steps"] if s.get("ref") in by_id]
        fights_out.append({"fight_id": fid, "clip": f"../clips/{clip.name}", "steps": sorted(steps, key=lambda s: s["t"]),
                           "summary": out["report"]["summary"], "fallback": out["fallback"], "labelled": lab_p.exists(),
                           "proof": proof_rows(unit) if lab_p.exists() else []})
    data = {"game": doc["match_id"], "patch": doc["patch"], "player": player, "model": spec, "set": set_name,
            "groups": status, "fights": fights_out}
    target = config.DATA / "reports" / f"{game}__{vlm.slug(spec)}.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(render(data, TEMPLATE.read_text(encoding="utf-8")), encoding="utf-8")
    return target


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--set", required=True)
    a = ap.parse_args()
    print("wrote", build(a.game, a.model, a.set))


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Create `vision/report_template.html`**

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Fight review</title>
<style>
  :root { --bg:#f7f7f5; --fg:#16181d; --card:#ffffff; --line:#d9d9d4; --muted:#5f6368; --ok:#1e7a3c; --bad:#b3261e;
          --frame:#5b45a8; --data:#1f5fa8; }
  @media (prefers-color-scheme: dark) { :root { --bg:#141518; --fg:#e8e8e6; --card:#1d1f23; --line:#33363c; --muted:#a0a4ab;
          --ok:#5cc27e; --bad:#f28b82; --frame:#b39ddb; --data:#8ab4f8; } }
  * { box-sizing:border-box; }
  body { margin:0; padding:16px; background:var(--bg); color:var(--fg); font:15px/1.5 system-ui, sans-serif; }
  header, section, article { max-width:1100px; margin:0 auto 16px; }
  .tabs button { font:inherit; padding:6px 12px; border:1px solid var(--line); background:var(--card); color:var(--fg);
                 border-radius:6px; cursor:pointer; }
  .tabs button[aria-pressed="true"] { border-color:var(--fg); font-weight:600; }
  article, section { background:var(--card); border:1px solid var(--line); border-radius:10px; padding:12px; }
  .row { display:flex; gap:16px; flex-wrap:wrap; align-items:flex-start; }
  video { width:640px; max-width:100%; background:#000; border-radius:6px; }
  ol { padding:0; margin:0; list-style:none; flex:1; min-width:260px; }
  li.step { padding:6px 8px; border-radius:6px; cursor:pointer; }
  li.step:hover, li.step:focus { background:var(--bg); outline:none; }
  .time { font-variant-numeric:tabular-nums; color:var(--muted); margin-right:6px; }
  .tag { font-size:12px; border:1px solid currentColor; border-radius:4px; padding:0 6px; margin-left:6px; white-space:nowrap; }
  .tag.frame { color:var(--frame); } .tag.data { color:var(--data); }
  table { border-collapse:collapse; width:100%; font-size:14px; }
  th, td { text-align:left; padding:4px 6px; border-bottom:1px solid var(--line); }
  .ok { color:var(--ok); } .bad { color:var(--bad); } .muted { color:var(--muted); }
</style>
</head>
<body>
<header>
  <h1>Fight review</h1>
  <p id="meta" class="muted"></p>
  <div class="tabs" role="group" aria-label="View">
    <button id="coachBtn" aria-pressed="true">Coach view</button>
    <button id="proofBtn" aria-pressed="false">Proof view</button>
  </div>
</header>
<section id="scores" hidden></section>
<div id="fights"></div>
<script>
const DATA = /*DATA*/null;
let view = "coach";
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
const secs = t => t.toFixed(1) + " s";
const STATUS = {true: "passed the bar", false: "did not pass the bar: switched off in the coach view", null: "no bar applied"};
const GROUP = {A: "What is happening", B: "Missed skills", C: "Dodgeable hits", D: "Positioning"};

function scores() {
  const s = document.getElementById("scores");
  s.textContent = "";
  s.append(el("h2", null, `Scores (${DATA.set} set, ${DATA.model})`));
  for (const g of "ABCD") {
    const info = DATA.groups[g] || {pass: null, metrics: {}};
    const pass = info.pass === undefined ? null : info.pass;
    s.append(el("h3", pass === true ? "ok" : pass === false ? "bad" : "muted", `${g}. ${GROUP[g]}: ${STATUS[pass]}`));
    const rows = Object.entries(info.metrics || {}).filter(([, v]) => v !== null);
    if (!rows.length) { s.append(el("p", "muted", "No scores yet.")); continue; }
    const t = el("table");
    t.append(el("tr")).append(el("th", null, "metric"), el("th", null, "value"));
    rows.forEach(([k, v]) => { const tr = el("tr"); tr.append(el("td", null, k), el("td", null, typeof v === "number" ? (Number.isInteger(v) ? v : v.toFixed(3)) : v)); t.append(tr); });
    s.append(t);
  }
}

function fightCard(f) {
  const a = el("article");
  a.append(el("h2", null, f.fight_id));
  const row = el("div", "row"), video = el("video");
  video.src = f.clip; video.controls = true; video.preload = "metadata";
  row.append(video);
  if (view === "coach") {
    const ol = el("ol");
    f.steps.forEach(s => {
      const li = el("li", "step");
      li.tabIndex = 0;
      li.append(el("span", "time", secs(s.t)), document.createTextNode(s.text),
                el("span", "tag " + s.evidence, s.evidence === "frame" ? "seen in the video, possible" : "from match data"));
      const seek = () => { video.currentTime = s.t; video.play(); };
      li.onclick = seek;
      li.onkeydown = e => { if (e.key === "Enter") seek(); };
      ol.append(li);
    });
    if (!f.steps.length) ol.append(el("li", "muted", "Nothing to point out in this fight."));
    row.append(ol);
    a.append(row, el("p", null, f.summary));
    if (f.fallback) a.append(el("p", "muted", "Template text: the writer's own text did not pass the checker."));
  } else {
    a.append(row);
    if (!f.labelled) { a.append(el("p", "muted", "This fight is not in the labelled set.")); return a; }
    const t = el("table"), head = el("tr");
    ["time", "what", "model says", "your label", "agree"].forEach(h => head.append(el("th", null, h)));
    t.append(head);
    f.proof.forEach(r => {
      const tr = el("tr");
      tr.append(el("td", "time", secs(r.t)), el("td", null, r.what), el("td", null, r.model), el("td", null, r.owner),
                el("td", r.agree ? "ok" : "bad", r.agree ? "yes" : "no"));
      tr.onclick = () => { video.currentTime = r.t; };
      t.append(tr);
    });
    a.append(t);
  }
  return a;
}

function draw() {
  document.getElementById("meta").textContent = `Game ${DATA.game} · patch ${DATA.patch} · your champion ${DATA.player} · vision model ${DATA.model}`;
  document.getElementById("coachBtn").setAttribute("aria-pressed", view === "coach");
  document.getElementById("proofBtn").setAttribute("aria-pressed", view === "proof");
  const sc = document.getElementById("scores");
  sc.hidden = view !== "proof";
  if (view === "proof") scores();
  const box = document.getElementById("fights");
  box.textContent = "";
  DATA.fights.forEach(f => box.append(fightCard(f)));
}
document.getElementById("coachBtn").onclick = () => { view = "coach"; draw(); };
document.getElementById("proofBtn").onclick = () => { view = "proof"; draw(); };
draw();
</script>
</body>
</html>
```

- [ ] **Step 5: Run the test and see it pass**

Run: `python vision/test_report.py`
Expected: `4/4 tests passed`

- [ ] **Step 6: Build the real pages (owner's PC, after Task 15)**

For each game and model:
`python vision/report.py --game <match_id> --model ollama:qwen3-vl:8b --set main`
Expected: `wrote ...vision_data/reports/<match_id>__ollama_qwen3-vl_8b.html`. Open it in a browser. Check that clips play, that clicking a step seeks the video, that the proof view shows the labelled fights, and that claim types which failed the bar do not appear in the coach view.

- [ ] **Step 7: Commit**

```bash
git add vision/report.py vision/report_template.html vision/test_report.py
git commit -m "Vision proof: per-game report pages with coach and proof views"
```

---

### Task 18: Write the results into the project record

**Files:**
- Modify: `CLAUDE.md` (new session entry, D-010 status, §14 entries for any new sources such as the Gemini terms page), `DEFENCE_PRESENTATION_BRIEF.md` (§7b), `EXECUTION_VLM_PLAN.md` (status line, Results log complete)

- [ ] **Step 1: Run every test once more**

Run, from the repo root: `for f in vision/test_*.py; do python "$f" || echo "FAILED: $f"; done` (PowerShell: `Get-ChildItem vision/test_*.py | ForEach-Object { python $_.FullName }`)
Expected: every script ends with `n/n tests passed`; no `FAILED` line.

- [ ] **Step 2: Update the record**

- `CLAUDE.md` §4: a new session entry with every Results-log row, the commit hashes of the pilot labels, the bar and the main labels, and `results_main.md` per group and model. Say plainly which groups passed and which failed; failures are results.
- `CLAUDE.md` §11: D-010 note (which claim types are switched on in the coach); new open questions if any.
- `DEFENCE_PRESENTATION_BRIEF.md` §7b: replace "nothing built or tested" with the measured results and their limits (one labeller, about 20 fights, pilot tuned).
- `EXECUTION_VLM_PLAN.md`: status line → "executed", with the date.

- [ ] **Step 3: Commit, and push only with the owner's OK**

```bash
git add CLAUDE.md DEFENCE_PRESENTATION_BRIEF.md EXECUTION_VLM_PLAN.md
git commit -m "Vision proof: results recorded"
```

---

## Execution notes

- Order: Tasks 1–2 and 9, 11, 12 can be done on any machine first; Tasks 3–5 need the owner at the PC with a replay open; Task 14 and Task 15 need the owner for labelling (about 1.5–2 hours in total) and for every installation.
- Every task leaves the repo with all existing tests passing; nothing in `demo/` is changed by this plan.
- If G1 or G2 fails in a way the plan's fallbacks do not cover, stop and re-plan with the owner rather than improvising.
- Plan check (2026-10-24, on the Mac, scratch copy only): every pure-Python file was extracted from this plan and its tests run under Python 3.9: 69 of 69 tests passed (config, fights, replay_api, record, questions, vlm, score, labels, run_questions, bench, explain, report). One bug found this way (a parameter-name clash in `run_questions.ask_fight`) was fixed in the plan. The OpenCV modules (`frames`, `align`, `hud`, `minimap`, `redact`) were only compile-checked; their tests first run on the owner's PC in Tasks 5–8.
- Not covered by any task, on purpose: the optional second labeller (Section 3, not decided by the owner) and fights where nobody died (Section 2, out of scope).
