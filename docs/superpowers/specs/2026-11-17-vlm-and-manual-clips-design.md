# VLM check and manual clips on the match page (2026-11-17)

Owner request (2026-11-17): "add the vlm to this app and the ability add clips manually". Owner answers: (1) the VLM answers the note's check-in-clip questions **and** confirms positioning of players; (2) manual clips are added by an upload button on the fight card with an optional start time (default: the clip starts where the fight window starts). Design approved by the owner in chat the same day.
Builds on `docs/superpowers/specs/2026-11-17-match-page-report-and-fights-design.md` (the clip slot) and the vision proof code in `vision/` (frames, name blur, `vlm.ask`). The VLM step stays untuned and last (D-018 N6).

## What the owner sees
- Fight card without a clip: a box "Add clip" with a file picker (mp4, webm, mov, mkv), a "clip starts at game time" box (m:ss or seconds, optional) and the range to record ("record game time 2:57 to 3:22").
- Fight card with a clip: the video, links "replace" and "remove" (the old file is moved to `vision_data/clips/replaced/`, never deleted), and a button "Run VLM check".
- After a run: each check-in-clip question shows the VLM answer under it (yes, no, a champion name or "can't tell") with a one-line reason; a "Positioning check" block lists three claims the data makes, what the VLM saw, and a verdict: consistent / contradicts / can't tell.
  1. Allies near: the data says how many allies were within 2,500 map units at the player's death (or at the first kill when the player did not die); the VLM is asked about ally icons on the minimap within about a sixth of the map width of the player's icon.
  2. Map area: the death zone (or fight zone) from the data against the area the VLM reads from the minimap (top lane, mid lane, bottom lane, river, own jungle, enemy jungle, base).
  3. Who is visible: the champions that took part (data) against the champions the VLM lists as visible (consistent when it names at least half of them; contradicts when it names champions but none of them; thresholds PROPOSED).
- A "contradicts" only asks the owner to check the clip. It never changes a fact or a note. Every result is labelled an untuned model's observation. Honest limits shown on the page: the pilot found Gemma 4 E4B detected none of 19 deaths, and the replay view has no cooldown bar, so questions about cooldowns will mostly be "can't tell".

## Components
- `demo/clips.py` (new, no network): `clip_path`, `clip_start` (sidecar `<fight_id>.start.json`, default = window start), `save_clip` (fight id must match `[A-Za-z0-9_]+`, extension in mp4/webm/mov/mkv, size limit 3 GB, written to a temp name, checked with OpenCV that it opens and has frames, then renamed; an existing clip is moved to `replaced/`), `remove_clip`.
- `demo/vlmcheck.py` (new): builds two model requests per fight (check-in questions in one request; positioning in one request), cuts and name-blurs frames with the existing vision code into `vision_data/redacted/<fight_id>/`, calls `vlm.ask("ollama:gemma4:e4b", ...)`, checks every answer (allowed values only; names must be in the match roster; reason at most 25 words, no digits, no causal wording; otherwise the answer is shown as "no usable answer"), compares with the data, writes `vision_data/app_vlm/<fight_id>.json` (keyed by clip size, modification time and start so a replaced clip invalidates it).
- `demo/matchpage.py`: each card gets the window (game seconds), the clip start, and the data side for the positioning claims (`vlm_ctx`).
- `demo/app.py`: routes `POST /api/clip` (raw body, headers `X-Filename`, query `rid`, `fight`, `start`), `POST /api/clip/remove`, `POST /api/vlm` (background job, shares the GPU lock) and `GET /api/vlm/<rid>/<fight>`; `/clips/` serves the new extensions with Range support; per-report fight state is kept in memory next to the page.
- `demo/template.html`: add-clip box, replace/remove, Run VLM button, answers under the questions, positioning block.

## Not in this step
Scoring the VLM against labels (that stays in `vision/score.py`), fine-tuning, Gemini or any hosted model, group B and C questions (missed skills, dodgeable hits), automatic recording, any change to the notes or the gate.

## Tests
Unit tests with a synthetic video (OpenCV writer), a fake `vlm.ask` and fake data: answer checks, comparison logic, clip rules (extension, size, path safety, replace keeps the old file), the sidecar start time; the older fight tests still pass. A real run with Gemma 4 E4B on 3 recorded fights of EUN1_4019803525, reporting seconds per fight, every "can't tell", and agreement with the data.
