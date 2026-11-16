# NEXT STEPS — v4 fight notes (written 2026-11-14, end of the chat that built facts v4 and note gate v4)

**Read this first in the next session, then `CLAUDE.md` (S-043, newest paragraph "v4 verdict notes"). Branch: `fight-notes-week`.**
Job of the next session: **read the owner's marks on `research/train/notes_v4/review_batch1.md`, fix the style, then write the remaining 388 notes (items 13–400) in batches, gate each batch, export.** After that, the test set / rule / retrain steps below.

## 0a. DONE ON THE PC 2026-11-16 (steps 1-4 below): pulled; `resheet` ran (400 sheets changed; 16 pool items now have a fact id pointing at a different fact: 5, 72, 103, 107, 112, 130, 142, 148, 163, 165, 190, 199, 239, 255, 323, 341, so re-check those when their notes are written); `checkall` first gave 11/12 (item 5 failed: its died-alone fact disappeared); item 5 was rewritten (verdict should_have_skipped, the sheet shows 5 teammates near and the damage comparison; the owner's view was "I died in a team fight with my own team, almost last") and `checkall` now gives 12/12. Still open: the owner's marks on items 11 and 12, the owner's read of `review_batch1_round2.md` (and item 5's new note), then batches 2-34.

## 0. UPDATE 2026-11-16 (Mac, S-044): the owner marked items 1-10; do these on the PC FIRST
1. Pull `fight-notes-week` (the Mac changes are local until they are committed and pushed).
2. `NOTE_VER=v4 python demo/notepool.py resheet` (backs up the pool first). Facts changed: (a) teammates near your death now also count when they died, or got a kill, within 10 s of your death close to where you died (owner, item 5: "how were there no teammates near me"); (b) a new LAST fact `fight_damage` compares your damage with your lane opponent's (owner, item 5). The command prints the sheets where a fact id now points at a different fact (a died-alone fact that disappeared): re-check those notes.
3. `NOTE_VER=v4 python demo/notepool.py checkall`. Items 1, 2, 4, 6, 9 were rewritten on the Mac and passed a pre-check against sheets rebuilt from the review file (12/12); this is the real check.
4. Look at item 5's new sheet (did the died-alone fact disappear? what does the damage fact say?) and rewrite its note (a `fix01.json` or edit `batch01.json`); the owner's view: "I died in a team fight with my own team, almost last".
5. Owner reads `research/train/notes_v4/review_batch1_round2.md` (items 1, 2, 4, 6, 9) and still has to mark items 11 and 12 in `review_batch1.md`.
6. New rules for every later batch (gate `demo/fightnote4.py` and its SYSTEM prompt): a `good_fight` gets NO "what you could have done differently" (advice `[]`, or at most one "You could repeat this by ..." line; "could/might/should/would have" is rejected); in a fight the player took part in, one check question asks who engaged first and on whom; judge a trade by who survived and who was outnumbered, not only the kill count; a pick followed by a collapse may mean the pick was taken without sight of the other enemies.
7. Item 4 kill-gold question: RESOLVED (owner, 2026-11-16: "I must have read it wrong"). The facts stand (Thresh killed Blitzcrank, Veigar killed Thresh); the read makes no kill-gold claim.
8. **Scope:** in-game encouragement is OUT OF SCOPE (D-021, owner 2026-11-16); the project is post-match only (report + fight notes with clips).
9. **Links and files from the Mac session:** whole-system diagram https://claude.ai/artifact/67NZKSEFxsV2XqrhFAdCy1 (source `docs/system_map/coach_system_map.html`); pre-check without the pool: `python demo/precheck_review.py <review.md> <batch.json>`; thesis LaTeX copy folder `thesis_latex/` (empty until the Overleaf Source zip is downloaded, see its README).

10. **Order of work (owner, 2026-11-16):** first finish all 400 fight notes and their training, test and blind read (target 2026-11-17; section 5 below lists the steps after the notes); then the post-match reports; then check whether both tasks can go into ONE model (background in `CLAUDE.md` S-044, "Order of work").

## 1. Where things stand (all committed and pushed to the private GitHub repo)

| Piece | State |
|---|---|
| Facts v4 (`demo/fightfacts2.py`, `demo/fightsheet.py`) | **Done, 9 tests** (`test_fightfacts3.py`). New facts, appended last so old ids do not move: `death_zone` (where you died: lane / river / jungle / base, own or enemy side), `spells` (each player's two summoner spells and whole-match cast counts; timing and "was Flash up" are NOT in the data), `edge` (level + gold average of the champions that took part, before the first kill: clear / slight / even, thresholds PROPOSED 1000 gold, 3.0 and 1.5). Also `lane_opp_took_part` and the selection rule `keep_fight` (drop fights the player took no part in and was far from, unless the direct lane opponent took part; about 1% of fights). |
| Note gate v4 (`demo/fightnote4.py`) | **Done, 9 tests** (`test_fightnote4.py`). Schema: headline, factors, **verdict**, read, advice, check, encouragement. Verdicts: `good_fight`, `should_have_skipped`, `even_trade`, `caught_out_of_position`, `not_your_fight`. Gate = fightnote2 gate + verdict checks + restatement check on the read. |
| Pool | **400 fights built** (private: `dataset/train/v4/note_pool.jsonl`, git-ignored, deterministic: rebuild with `NOTE_VER=v4 python demo/notepool.py build --matches 1800 --n 400` gives the same pool). 168 won / 168 lost / 64 even; 80 per role; 61 duels, 161 small fights, 178 team fights; 15 far-away fights. |
| Notes | **Batch 1 = items 1–12 written, 12/12 pass the gate** (`research/train/notes_v4/batch01.json`). Review sheet for the owner: `research/train/notes_v4/review_batch1.md`. **The owner has NOT marked it yet.** Items 13–400 are not written. |

## 2. Owner's requirements that drive v4 (2026-11-12, keep them in mind for every note)
1. 400 notes (up from 200). 2. The **coach's read is the coach's OPINION**: was the fight worth taking, was it wasted, what it risked or gained; it must not restate the facts ("not pointing out the most obvious facts"). 3. A **verdict** says whether the fight should have been taken, especially 1v1 and bot 2v2 where one side clearly had the edge and the fight probably should have been skipped for farming / playing safe. 4. "Nothing could be done" fights (caught alone and weak) become **"you may have been out of position"** plus general positioning advice for where you died (death-zone fact); a VLM later checks the clip. 5. Summoner spells (Flash) are in the facts. 6. Health bars / poke are NOT in the data: put them in the **check questions** (for the later VLM step), never as facts. 7. Far-away fights stay only when the lane opponent took part.

## 3. How to write the rest of the batches (procedure that worked for batch 1)
```
cd C:\Users\Bedon\Desktop\bachproj
$env:NOTE_VER = "v4"                                   # PowerShell; bash: NOTE_VER=v4 python ...
python demo/notepool.py show 13 24 --compact           # 12 sheets ≈ 42 KB, the output is saved to a file: read it with the Read tool
# write research/train/notes_v4/batch02.json = [{"n": 13, "note": {...}}, ...]   (same format as batch01.json)
python demo/notepool.py check research/train/notes_v4/batch02.json
```
Fix every FAIL by rewording, re-check, then commit each batch. Suggested batch size 12 (items 13–24, 25–36, …). `fixNN.json` files replace the note of the same item (the way `notepool.batches()` applies them). When all 400 are done: `python demo/notepool.py checkall` (gate over everything) then `python demo/notepool.py export` (writes `research/train/notes_v4/train_notes_v4.jsonl` in chat format with the v4 system prompt, and `manifest.json`).

**Keep the verdict mix honest, not formulaic:** in batch 1 the verdicts were good_fight 5, caught_out_of_position 4, even_trade 2, should_have_skipped 1, not_your_fight 1 (13 tallies for 12 notes; one note was counted twice, ignore). Expect many more `should_have_skipped` in the remaining pool (duels and 2v2s with a clear or slight enemy edge, fights lost while behind); do not pad.

## 4. Gate rules that bit while writing (so the next batches pass first time)
- **Verdict rules (checked against the sheet):** `far` (player took no part and was far) ⇒ must be `not_your_fight`, and `not_your_fight` only then; `caught_out_of_position` needs a death AND the died-alone fact (no teammate within 2,500 units) in the sheet; `good_fight` is rejected when the enemy side had a CLEAR edge and your side was not the larger one; `should_have_skipped` is rejected when YOUR side had the edge (slight or clear); `even_trade` is rejected when one side had a clear edge with equal numbers.
- **Read:** at most 55 words, **at most 1 number**, at least 3 words that are not in the sheet, hedged (may / might / could). No restating the kill list.
- **Factors:** cite 1–3 fact ids; every number and name must be in the cited facts (copy numbers exactly, commas and decimals).
- **Banned wording:** because / due to / led to / resulted in; you must / have to / always / never; blame words. **Number words are rejected** (one, two, three, twice, third, fifth, …) unless backed by a digit in the cited fact; do not use them in encouragement at all. "double kill" is OK only when the cited fact contains the digit 2. Avoid pronouns for champions (write the name). Event words (dragon, baron, herald, tower, flash, ignite, ultimate, summoner, nexus, inhibitor, grubs) only when the sheet mentions them.
- **Advice:** 1–2 hedged sentences ("could have", "might have", "could"); for `caught_out_of_position` start with "you may have been out of position" and give general positioning advice for the zone named in the death-zone fact; for `should_have_skipped` say what to do instead (farm, keep the wave and vision, wait).
- **Check questions:** 1–3, each ends with `?`; use them for health bars (poke), whether Flash/another spell was ready, who started it, what you could see.
- **Encouragement:** no digits, no number words; empty string when the player did nothing good (a kill, an assist, a multikill, a win while outnumbered, a win/even without dying, surviving while helping).
- Result direction: never call a won fight lost or the reverse.

## 5. After the notes are done (not started; do in this order, commit the rule BEFORE training)
1. **Freeze a new test set** with facts v4: `demo/fight2set.py` is parameterised by `FIGHT_SET_VERSION` (use `4`) but still reads `notepool.PUBLIC / "train_notes_v2.jsonl"` for few-shot and the manifest keys: point it at `train_notes_v4.jsonl` (with `NOTE_VER=v4`, `notepool.PUBLIC` is already `notes_v4`). It takes one fight per match from the TEST side of the v1 freeze and applies `keep_fight`. 100 fights, balanced by outcome and role. Check `load_test()` hash protection still works.
2. **Commit a keep-or-drop rule v4** (`research/train/keep_or_drop_rule_v4.json` + `.md`) BEFORE training, as for v2/v3: gate part is a floor, plus the owner's blind read (tuned preferred in at least 60% of at least 15 non-tie pairs). Add to the gate part a **verdict agreement** report (share of verdicts consistent with the edge) and report few-shot separately.
3. **Adapt the eval and blind-sheet scripts to v4:** `demo/eval_fight2.py` and `demo/blindsheet2.py` still use `fightnote2` (schema, SYSTEM, `check_note2`); switch them to `fightnote4` (`SCHEMA`, `SYSTEM`, `generate_note4`, `check_note4`). The blind sheet must show **verdict + read + advice** for both notes and should show each note as the ACCEPTED note after retries (the v3 sheet did this); note the blinding leak (stock often writes "because"/"due to").
4. **Retrain:** copy `demo/train_chain6.ps1` → `train_chain7.ps1` with `$DATA = research\train\notes_v4\train_notes_v4.jsonl`, `FIGHT_SET_VERSION=4`, tuned model name `coach-fight-v4`, rule v4. The base is the local Qwen3-4B nf4 copy; 400 notes × 3 epochs ≈ 150 steps (~30 min at v2/v3 speeds, an estimate). The chain needs the GPU free (stops Ollama), Windows scheduled task, `chain.done` marker. The tuned model is Q8_0 and stock is Q4_K_M (same size/quantisation confound as before, say so in the thesis).
5. Blind read by the owner (do not open the key before marking), then verdict KEEP/DROP.

## 6. Open items and cautions to carry forward
- **The notes are Claude's opinions.** The tuned model learns them; the gate checks consistency with computed facts, not whether an opinion is right. The owner's marks are the real check. Disclosure that the training notes are AI-written is deferred by the owner but needed in the thesis (OQ-19a).
- **Edge is level + gold averages only**: it ignores champion matchups, health, who started the fight, cooldowns. Say "may" instead of claiming.
- **Death zones are coarse geometry** (checked only by role on 150 matches: top/bottom/mid deaths landed in the right lane); not exact lane polygons.
- **VLM:** untested for health bars and spell icons (the earlier pilot found 0 of 19 deaths with Gemma 4 E4B; Qwen3-VL-8B was too slow on the 8 GB GPU). All VLM claims stay as check questions.
- **Known small leftovers:** six Dataset v1 matches have missing files (loader error, unrelated); `show_fight_sheet.py` builds its vocabulary without spell names; the old v2/v3 pools, notes, test sets and blind sheets are finished experiments and are not updated for facts v4.
- **Do not commit** files with match ids or the answer keys: `research/train/spotcheck_*`, `research/vision_eval/day1_qwen3vl_run.log` contain identifiers (left untracked on purpose); answer keys live in git-ignored `dataset/`.
- IDs: next free S-044, D-020 (the v4 verdict-note design, owner 2026-11-12), OQ-26, [R150], [S60].
