# Can code or the vision model tell that an ability was cast and whether it hit? (tried 2026-11-26, did not work)

**Question (owner):** can plain code, or the vision model, check from a replay clip that an ability was used and that it hit?
**Answer:** not reliably. Nothing tried beats a simple baseline. The owner decided to stop here.
Script: `vision/cast_probe.py` (`python vision/cast_probe.py series`, then `score`). All numbers are `V-OBS`, one match (EUN1_4019803525, the owner's Kayn, patch 16.21), scored against the owner's pilot labels: 41 labelled casts in 11 fights (35 hit, 3 missed, 3 not aimed at a champion; times in clip seconds). Thresholds were swept, not tuned.

## What was tried and what came out

| # | Method | Result | Why it falls short |
|---|---|---|---|
| 1 | Vision model (Gemma 4 E4B) finds the casts in frames (pilot run, `research/vision_eval/results_pilot.md`) | found 8 of 41 casts (recall 0.195, 95% range 0.083 to 0.333); 220 casts reported, precision 0.036 | The model cannot see a cast in a few sampled frames; it reports casts that did not happen. |
| 2 | Casts from the player's **mana bar** (blue bar under the health bar in the side panel, read every 0.1 s; a drop of at least 2 to 6 % within 0.2 s = a cast; match within 0.3 s) | drop 0.02: 19 of 41 found (0.46), 138 drops reported, precision 0.14; drop 0.03: 15 of 41 (0.37), 86 reported, precision 0.17; by key at 0.03: Q 7 of 20, W 8 of 15, R 1 of 6 | The bar is 41 px wide, so a cast is a 2 to 4 px change. Mana also drops for reasons other than casts, and regenerates between casts. R costs no mana, so it never shows. |
| 3 | **Hit or missed** from an enemy champion's side-panel health bar dropping within 0.6 to 1.0 s after the labelled cast time (the cast time was taken from the labels, so this is an upper bound) | hits called hit 27 to 32 of 35; misses called hit 0 to 2 of 3; accuracy 0.79 to 0.87 against 0.92 for always answering "hit" | The 41 px bars hide small hits, and other damage in the fight also lowers enemy health. With 3 misses in the labels, no conclusion about misses is possible. |
| 4 | **Match data** (Match-V5 and timeline) | Per match only totals: `abilityUses` 268; casts Q 151, W 67, E 36, R 14; `skillshotsHit` 0 (unreliable for Kayn); `skillshotsDodged` 50. Kill events list damage by spell slot (0 to 3 = Q to R): 14 of 89 kills had Kayn ability damage; a kill within 3 s confirmed 10 of the 35 labelled hits and none of the 3 misses | There are no per-cast times, and hits are visible only when they contributed to a kill. |

## Why it fails (summary)

1. **The replay view has no ability bar** (gate G2 in `EXECUTION_VLM_PLAN.md`, 2026-10-26). The cooldown icons that would show a cast exist only in the player's own game view, not in the replay.
2. **The side panel is tiny** (bars 41 x 6 px), so casts and hits are a few pixels of change, lost among other effects.
3. **Too few misses** in the labels (3) to test a hit-or-miss classifier. The majority answer "hit" is right 92% of the time, so any classifier must beat that, and none did.
4. **The vision model's cast finding** is the weak link in the plan's pipeline (casts first, then hit or missed): its recall (0.195) caps everything after it.

## What the page can honestly say today

Ability totals for the match (from the match data), and a hit only when it contributed to a kill. It should not claim per-cast hits or misses.

## Not tried

- Recording the player's own screen while playing (shows the ability bar with cooldowns) instead of a replay.
- Removing mana regeneration and non-cast mana drops before looking for casts; excluding drops that match item or potion use.
- A hosted vision model as a ceiling, or a vision model on cropped panel frames.
