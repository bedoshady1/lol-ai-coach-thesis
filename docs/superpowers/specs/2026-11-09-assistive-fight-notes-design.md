# Assistive fight notes: rules help the model, they do not force it (design, 2026-11-09)

Status: design agreed with the owner in chat on 2026-11-09 (decision D-019); nothing built yet. Supersedes the "rules force, model rewords" part of the 2026-11-07 spec (N9) for fight notes; reports get the same treatment later. The frozen v1 results (tuned Qwen3-4B Q8_0 KEEP verdict, `research/train/comparison_v1.json`) stay as the baseline.

## 1. Why (evidence, all `V-OBS` on match EUN1_4019803525 unless stated)

The owner stopped the blinded spot check after watching the clips: every note repeated the same generic findings. Two fights showed why:

- **Fight 1.** Fight window started 4 s after the enemy killed the owner's teammate (172.7 s); the owner died 23.9 s after that (196.6 s). Facts said "1 enemy kill" and "you died at second 0". The killer (Sett) was level 4 vs the owner's Kayn level 3 (exact, from `LEVEL_UP` events), but no level finding fired. In the last seconds Sett dealt 297 damage to Kayn and Kayn dealt 74 to Sett (kill-event damage lists). The owner's own account: both at about half health, Sett had the level lead, the owner chased and died.
- **Fight 6.** The owner killed 4 champions without dying (Leblanc 690.4 s, Zyra and Miss Fortune both 691.6 s, Gwen 704.8 s). (Correction: an earlier version of this bullet said the fight window ended 2.3 s before an ally's kill of Sett at 712.1 s that "finished the enemy team". That was wrong: Sett died at (2746, 12229), 11,671 map units from this fight, on the other side of the map, so that kill is not part of it and the window was fine for fight 6. The enemy side of this fight was four champions, all killed by the owner.) The facts said "4 kills to 1", only negative-looking findings were listed, and both notes wrote that the enemy's first kill "contributed to their success". Zyra and Miss Fortune died after only 345 and 178 damage from the owner, which suggests they were already weakened (inference; health at that moment is not in the data).
- Training examples are mostly the findings restated plus small embroidery the gate cannot check.

## 2. Principles

A1. **Rules assist, they do not force.** Rules compute facts and flag what looks important; the model may cite any fact in the fact sheet, combine facts, and judge.
A2. **Everything numeric stays checkable**: every number and name in a factor must exist in the fact sheet.
A3. **Result-aware**: wins get credit and "what helped", losses get "what may have worked against you", with the direction checked.
A4. **A labelled "coach's read"** may use general League knowledge and hedged judgement. It may not add numbers or names that are not in the sheet. It is shown to the player as opinion.
A5. **Handoff to the clip**: each note ends with 1 to 3 "check in the clip" questions that only the video can answer (health, position, who chased whom). The untuned vision model later answers them as tagged "from the clip" facts (still the last step).
A6. **Encouragement** when the player did something good (multikill, win while outnumbered, no deaths), written as a normal part of the note.
A7. Training notes are written by Claude from League knowledge and public resources (owner decision 2026-11-09; the thesis disclosure question is deferred by the owner, still OQ-19a).
A8. Fight notes first, reports afterwards.

## 3. What the owner wants a fight note to use, and what the data gives

| Owner's item | Available now | Estimate only | Needs the clip (VLM / image code) |
|---|---|---|---|
| 1. Level and gold difference between you and the enemy, and teammates and anyone in the fight | Level of all ten champions at any second (exact, `LEVEL_UP` events). | Gold: interpolated between minute snapshots (up to 59 s stale). | none |
| 2. Champion vs champion, itemization of both | Champions, roles, items owned at any second (exact, purchase/sell/undo events); completed-item counts; item names need the **match patch's** Data Dragon file (see 7). | Item value is not damage dealt; comparisons are descriptive. | none |
| 3. Health bars | Minute-snapshot `health` / `healthMax` (up to 59 s stale); per-kill damage lists (who dealt how much to the victim, and how much the victim dealt, in the last seconds). | A "was already low" inference from small kill damage, always hedged. | True health at the fight: HUD / health-bar reading by image code, VLM as judge. |
| 4. Fighting over an objective, your position in the fight | Objective kill events (exact time, killer, assists), victim position at each kill (exact). | Everyone else's position (interpolated per minute); distance to the objective. | Who engaged, who chased, where you stood in the fight. |
| 5. Vision around the fight | Ward events have only time, placer, ward type (no position); counts by team in a time window. | Placer's interpolated position at placement time. | Which areas were actually warded: minimap reading. |

## 4. Fight definition and window (fixes found in fights 1 and 6)

- Window start = first anchor kill minus 45 s (was 20 s); a kill inside it that is within 4,000 map units of the anchors joins the fight. Window end = last joined kill plus 15 s (was plus 5 s).
- A fight now lists a kill sequence with exact times and killers.
- A teammate killed less than 30 s earlier (`dead_s`, PROPOSED) is not counted as near at that moment, because the timeline keeps no position for a dead player.
- Time wording: "N seconds after the first kill we counted" is dropped. Notes use clock times ("minute 3.3") and spans ("24 seconds after your teammate fell").
- Flags computed: multikill (the player's kills in the fight; Match-V5 also has `doubleKills` ... `pentaKills`, `largestMultiKill`), all five enemy champions died in the window, win while outnumbered, no-death win, and a damage-trade ratio from kill events.

## 5. Fact sheet v2 (what the model receives)

1. Header: result by kills, the player's champion and role, the window, the minute.
2. Participants table for everyone in or near the fight: champion, team, level, estimated gold, completed items, listed items, alive or dead at the first kill.
3. Kill sequence with exact times, killers, assists, and the damage lists of the player's own kills and death.
4. Objective events in the window; ward counts by team (time window only).
5. Context facts from v1 where still correct (outnumbered, unspent gold).
6. Flags with labels "for you", "against you", "context", and a one-line reason. Flags are hints; every fact has an id (F1, F2, ...).

## 6. Note format v2 and gate v2

Fields: `headline` (one sentence, result-aware), `factors` (2 to 4, each cites one or more fact ids, at most 60 words), `read` (coach's read, labelled opinion, at most 40 words, hedged), `check` (1 to 3 questions for the clip), `encouragement` (one sentence, only when earned).

Gate v2 (as built in `demo/fightnote2.py`): a factor cites one to three fact ids and may combine them; its numbers and names must come from the facts it cites (so a swapped number is still caught); headline, read and check may use any number or name that is in the sheet; encouragement has no digits; each factor cites at least one id; no "because", "led to", blame or ordering language; `read` has no digits unless they appear in the sheet; direction check (a won fight may not be described as the enemy's success, and the reverse); a draft whose headline contradicts the kill result fails.

## 7. Known data problems to fix on the way

- Item names must come from the match's own patch: `items.load_items(game_version)` already does this and `demo/ddragon/items_16.21.1.json` is cached. (Correction: an earlier version of this line said the cache only held 16.10 to 16.16. That was wrong; my probe script loaded the first file alphabetically, 16.10.1, and so printed old item names. The data is fine, the probe was not.)
- Ward events carry no position; "vision around the fight" is a clip question until the clip is read.
- Health is not available at the fight time; any "low health" statement in a note comes from the owner's clip review or from a later image reading, never from this data.

## 8. Training data, model and evaluation

- Notes: about 200 fights from the brief set of Dataset v1 (not from the 600 frozen test briefs), stratified over wins, losses and even fights, roles, rank bands, and flags (multikill, outnumbered, no-death win). Written by Claude from the fact sheet; each must pass gate v2. The owner reads about 20 afterwards.
- Model: same QLoRA recipe on Qwen3-4B (the 8B does not fit the GPU), trained on these notes (and on nothing from stock Qwen3-8B). The size is small: LIMA used 1,000 curated examples [R146]; 200 may be enough for style, not for knowledge.
- Evaluation on a new set of 100 fight briefs: gate pass rate, direction consistency, speed, plus the owner's marks on a smaller sheet. The old v1 model and stock Qwen3-8B are the baselines.
- Compute estimate by this round's timings: training about 1 h, evaluation about 1 h. Writing 200 notes is the bulk of the work.

## 9. Order of work

1. Fight facts v2 (window, kill sequence, levels, items with the right patch, damage trades, flags) with tests.
2. Rules as flags (for-you and against-you, multikill, a wipe of either side, outnumbered win, no-death win, level and item gaps against the specific opponent).
3. Fact-sheet formatter, note schema and gate v2 with tests.
4. Three draft notes shown to the owner for style approval (the next chat message).
5. Write about 200 notes, pass them through the gate, owner reads about 20.
6. Retrain, evaluate, keep-or-drop against the v1 model with a rule committed before training.
7. Reports get the same treatment; the vision step comes last and answers the "check in the clip" questions.

## 10. Risks (honest)

- Claude-written notes can contain wrong League knowledge; the gate cannot check it. Mitigation: general claims go only in `read`, hedged; the owner reads a sample.
- A model trained on 200 notes may copy phrasing. Mitigation: vary the notes, check repetition.
- More freedom means more unverifiable statements; the user study is where that would show up.
- The frozen 600-brief test set uses v1 facts and cannot judge v2; a new test set is needed.


---

## Addendum 2026-11-11: facts v3 (after the owner's blind read of the v2 experiment)

The v2 experiment (tuned Qwen3-4B vs stock Qwen3-8B, 100 frozen sheets) ended with verdict DROP (the owner preferred stock in 12 of 20 blind pairs). The owner's written feedback showed that the weak points were in the facts, not only in the models. Changes (in `demo/fightfacts2.py` and `demo/fightsheet.py`; new themes are appended last so fact ids of existing notes do not move):

1. **Role of the player in the context line** and a **roles fact for all ten players** (positions from the match data) that names the direct lane opponent (the enemy with the player's own role). Reason: an ADC was called a jungler.
2. **Fight shape**: the context line says "It looks like a duel / a small fight / a team fight" and a fight-size fact lists who took part (a kill, an assist, or damage in a victim's last seconds): a duel is exactly one champion per side, a small fight at most three per side, otherwise a team fight. Reason: duels in top and mid lane were read as team fights (105 of the 200 pool fights are duels or small fights).
3. **Assists** appear in the kill sequence ("killed X (assisted by you, Y)") and a **kill-help fact** lists who assisted the kills the player got and marks solo kills (owner: "could signify an engage").
4. **Only kill**: "first kill" wording is used only when the fight has more than one kill.
5. **Presence fix**: the killer, victim and assisters of the first kill count as near the fight (the killer's interpolated position had put a 1v1 killer outside the radius and produced a false "outnumbered").
6. **Ultimate damage** (spell slot 3 in the damage lists of the kill events) as one fact; revives, shields and ultimates that dealt no damage are not in the data.
7. **System prompt** rules: describe the fight shape, use the given roles and never guess one, "only kill" vs "first kill"; encouragement is earned by a kill, assists, a multikill, a win while outnumbered, a win or an even result without dying, or surviving a bad fight while helping.

Consequences: all 200 pool sheets changed; 150 of the 200 Claude-written notes are rewritten (files `fix*.json`); the v2 test set and rule stay as a finished experiment; a v3 test set, a new keep-or-drop rule (committed before training), a retrain and a new blind read follow.
