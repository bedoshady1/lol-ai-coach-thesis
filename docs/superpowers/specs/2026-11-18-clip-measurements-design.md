# Clip measurements by image code (2026-11-18)

Owner request (2026-11-18): the VLM was "useless" (it contradicted the data or said can't tell); steps 1 to 3 of the proposed plan were approved: (1) code for geometry, (2) code for health and spells, (3) better frames for the VLM questions. Step 4 (comparing other vision models, optional hosted ceiling) is NOT done.
Supersedes the positioning part of `2026-11-17-vlm-and-manual-clips-design.md`: the VLM's positioning request was removed because on 6 real deaths it read the map area correctly once and named every champion as visible every time.

## What the page now shows after "Run clip check"
A block "Measured in the clip (image code, no AI model)":
- **Camera:** the white rectangle on the minimap is where the replay camera looks. The page says whether the clip's camera was on the data's death spot (within 1,500 map units, PROPOSED) or elsewhere (then the clip does not show where the data says the player died; this is not a claim that the data is wrong). Only for fights where the player died (only a death position is exact).
- **Allies near:** team-coloured champion icons within 2,500 map units of the death spot on the minimap. One-sided: icons can hide under each other, so "none found" says nothing; an ally found where the data counts none is flagged "check the clip".
- **Health** of the player and the champions in the fight, from the thin bars in the side panels, read about 4 seconds before the first kill (at the clip's first moment when the clip starts later).
- **Summoner spells** (ready / on cooldown / unclear) from the two small icons in each side panel, read just before the death (else at the fight start).
- **Note questions:** a question that names a summoner spell ("Was Flash ready when Sett reached you?") is answered for the player's own spell from the spell icon; a question about health is answered with the health readings. Only the other questions go to the vision model, with frames taken at 8, 6, 4, 2, 1 and 0 seconds before the first kill and 1.5 seconds before the death (when the clip covers them), not evenly spread.

## Components
`demo/clipcv.py` (new, no model, no network): `viewport_center` (template match of the 72x41 outline on a padded white mask, so a rectangle cut off by the minimap edge still matches), `champion_icons` / `icons_near` (Hough circles + ring colour), `read_health` (uses `vision/hud.py`), `read_spells` (mean brightness of the two 20x20 icons; ready at 110 or more, on cooldown below 95, PROPOSED), `measure(ctx, clip, clip_start_s)`, `answer_questions`. `demo/vlmcheck.py` runs `measure` first and asks the model only the questions the code could not answer. `demo/matchpage.py` adds participant ids, summoner spells, the death position and the first kill time to the per-fight context.
Layout numbers (minimap box, side-panel slots, icon positions) were measured on 1920x1080 frames of patch 16.21 replays recorded with the Replay API; other sizes or interface settings are not supported.

## Measured (`V-OBS`, one recorded match EUN1_4019803525, 2026-11-18)
- Camera rectangle: found on 10 of 11 death frames (before the death); within 1,500 map units of the exact death position on 9 of those 10 (median error 632 map units; part of that is the 1.5 s between frame and death). The two frames I looked at where it landed far from the death (F09 and F10 in other samples) showed the camera rectangle really elsewhere on the minimap, not a detection error; I did not check the others by eye.
- Ally icons around the death spot: 0 false allies in the 7 deaths where the data counts none; at least one ally found in 2 of the 4 deaths where the data counts allies (about 7 of 10 champion icons are found per frame).
- Health bars vs the timeline's health at 103 snapshot instants: mean absolute error 0.007, maximum 0.077.
- Spell icons: no side-panel test has a direct truth; consistency check on 61 ready-to-cooldown changes: in 266 later samples inside a cooldown window (at least 150 s) the icon was never "ready". The match's own cast counts were never exceeded by the changes seen (sampling covered about 30% of the match).
- Vision model (Gemma 4 E4B) on what is left: "can't tell" on the 5 questions of 5 fights where it was asked ("who engaged first").

## Not done
A true test of "was Flash ready" against labelled data; allies near for fights where the player did not die; step 4 (other vision models); using the measurements to write or correct the notes.
