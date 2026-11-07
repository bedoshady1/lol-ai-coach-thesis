# Next steps (handoff from the Mac session, 2026-10-24)

> **PARTLY SUPERSEDED on 2026-11-07 (S-043).** The owner changed direction: the main system is now rules + a fine-tuned LLM + a gate, with fight notes for the recorded clips, and the VLM is the last, optional step (decision D-018). The vision-proof task list below (section 2) is **no longer the main task**; the Qwen3-VL-8B vs Gemma 4 E4B comparison on the 11 labelled pilot fights is kept as a small day-1 check. For the current status, the live "running / pending" list and the plan, read **S-043 in `CLAUDE.md`**, `docs/superpowers/specs/2026-11-07-finetuned-coach-fight-notes-design.md` and `docs/superpowers/plans/2026-11-07-fight-brief-note-and-model-checks.md`. Work is on branch `fight-notes-week`. Sections 0, 1 and 5 below (pull, replay expiry, house rules) still apply.

**For:** the Claude session on the owner's Windows PC (and the owner). The Mac session ended at S-042; nothing below has been started.

## 0. Before anything else (PC)

1. `git pull` in the PC clone. Two commits arrived since the PC last pushed `0c9a347`:
   - `881006d`: design spec for the per-patch rulebook, champion picks and fine-tuned coach (`docs/superpowers/specs/2026-10-20-rulebook-picks-finetune-design.md`, S-040).
   - `6624e0c`: `EXECUTION_VLM_PLAN.md` (vision-proof plan, S-042) and `CLAUDE.md` updates (S-041, S-042).
   Your local-only folders (`dataset/`, `probe_output/raw/`, `demo/live_cache/`, `.riot_key`) are git-ignored, so the pull does not touch them.
2. Read, in this order: `CLAUDE.md` §1 (working rules), §24 (scope and gap), S-041 and S-042 in §4, then `EXECUTION_VLM_PLAN.md` (Part 1 = the approved design, Part 2 = the build tasks).
3. **IDs:** `CLAUDE.md` was edited on two machines at once and IDs clashed (fixed in S-041). Re-read it right before writing. Next free IDs: session **S-043**, decision **D-018**, open question **OQ-24**, paper **[R148]**, source **[S59]**.

## 1. Time-sensitive: replays expire

- A League replay (`.rofl`) only plays on the patch it was recorded on. The proof needs 4–5 of the owner's ranked games on **16.21**.
- **Owner:** download 3–4 more recent ranked games from Match History now, before patch 16.22 arrives (probably early November; the exact date has not been checked). One is already downloaded: `EUN1-4018767192.rofl` in `C:\Users\Bedon\OneDrive\Documents\League of Legends\Replays\`.
- Already done on the PC (S-039): `EnableReplayApi=1` under `[General]` in `C:\Riot Games\League of Legends\Config\game.cfg` (backup `game.cfg.bak_2026-10-23`).

## 2. Main task: build and run the vision proof

Goal (owner, S-042): concrete, measured proof that a vision model can see what happens in fights, spot missed skills, dodgeable hits and bad positioning, and show fight clips with explanations. Everything is in `EXECUTION_VLM_PLAN.md`:

- **Part 2 has 18 tasks, each with full code, tests, exact commands and expected output.** Follow it task by task. Suggested skill: `superpowers:subagent-driven-development` (fresh helper per task, review between tasks) or `superpowers:executing-plans`.
- The 12 pure-Python modules were dry-run on the Mac (69/69 tests passed). The OpenCV modules (`frames`, `align`, `hud`, `minimap`, `redact`) have never run; Tasks 5–8 are their first test.
- Fill in the **Results log** at the top of Part 2 as each check happens, never before.

| Order | Tasks | Needs |
|---|---|---|
| 1 | 1, 2 (scaffold, fight windows) | Python only |
| 2 | 3, 4, 5: **G1** (Replay API field names, test clip, file size E1, time alignment) | League client with the 16.21 replay open; `pip install opencv-python numpy` (owner OK); a fresh Riot dev key in `.riot_key` |
| 3 | 6: **G2** (are cooldowns visible on the replay HUD?) | test clip from step 2 |
| 4 | 7–13 (minimap, name blur, questions, model client, scoring, labelling page, question runner) | Ollama models `qwen3-vl:8b` and `gemma4:e4b` (about 6 GB each, owner OK; check exact tags first); Gemini key in `.gemini_key` (git-ignored) after the terms check in Task 10 |
| 5 | 14: pilot game (owner labels it blind, commit labels, run, measure E2/E5, tune, **commit the pass bar**) | owner at the PC for labelling (about 30–45 min) |
| 6 | 15: main set (record other games, draw 20 fights, owner labels, commit, run, score) | owner for labelling (about 1–1.5 h) |
| 7 | 16, 17 (explanations, report pages), 18 (write results into `CLAUDE.md` and the defence brief) | Ollama `qwen3:8b` (already installed) |

**Stop rules from the plan:** if G1 fails (recording does not work) or G2 fails in a way the plan's fallback does not cover, stop and re-plan with the owner. Labels are committed before any model sees those fights; the pass bar is committed before the main set is scored; PROPOSED settings are frozen after that.

## 3. Owner decisions still open

| Item | What is needed | Where |
|---|---|---|
| Two simplifications made while writing the plan | Confirm or reject: (a) recasts/charges that keep an ability icon bright are not detected; (b) minimap positions are measured but not fed to the vision model in this proof | `EXECUTION_VLM_PLAN.md` Part 1 §4, `CLAUDE.md` S-042 |
| Second labeller | Optional; not decided | Part 1 §3 |
| Gemini data terms | Read before any frame is uploaded; if uploads may be used for training, choose paid tier, accept, or drop the hosted ceiling | Plan Task 10 step 6 |
| OQ-23: fine-tuning | The S-040 design (D-011) plans self-distillation, but the 200-match run (91% first-try pass) and the defence brief say "no fine-tuning needed". Keep as a comparison, drop, or defer | `CLAUDE.md` §11 |
| OQ-19a: AI-use declaration | Title page says AI was used only for language; the Overleaf chapters were AI-drafted. Owner and supervisors decide | `CLAUDE.md` §27.7 |
| OQ-21 follow-up | Overleaf draft still describes the older scope (post-match only); update needs owner OK | `CLAUDE.md` S-031 |

## 4. Other workstreams (paused, not part of the vision proof)

- **Rulebook / champion picks / fine-tuning** (spec `docs/superpowers/specs/2026-10-20-rulebook-picks-finetune-design.md`, D-011–D-016). Read it as an extension of the already-built Option C baselines (`demo/baselines.py`), not a fresh start (S-041). Not started.
- **User study** (the thesis's primary outcome, player experience): instrument choice OQ-20, ethics OQ-7 and recruitment OQ-6 are still open.

## 5. House rules (from `CLAUDE.md`)

- Never present a planned thing as a result; tag facts with verification levels; label own choices PROPOSED.
- Never commit `.riot_key`, `.gemini_key`, `dataset/`, clips, frames, or anything with Riot IDs or PUUIDs.
- Ask the owner before installs, downloads of models, pushes, or anything hard to undo.
- Append a session entry (S-043 onward) to `CLAUDE.md` at the end of the session.
