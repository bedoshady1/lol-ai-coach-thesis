# One match page: post-match report plus fight analysis (2026-11-17)

Owner request (2026-11-17): "a full report about a match" with "fights analysis" built now; testing the VLM on the owner's matches comes after.
Owner answers: (1) fight cards show notes now and keep a **clip slot for later** (plays `clips/<fight_id>.webm` if that file exists, otherwise empty); (2) the post-match **report is written by the tuned v1 report model** (`coach-qwen3-4b-v1`), the fight notes by `coach-fight-v4`.
Status of the fight model: the v4 keep-or-drop rule says DROP (owner blind read 9 vs 10, `research/train/blind_result_v4.json`); the owner chose to keep `coach-fight-v4` for now. The page must not claim more than that: the notes are AI opinions checked for numbers, names, tone and verdict consistency, not for being right.

## What the owner sees
One page per match, produced by the existing demo app (`demo/app.py`): pick a game (Riot ID or saved game), get the current report page (charts, AI coach text, rule-based report) with a new **Fights** section after the AI coach text:
- Overview strip: fights won / lost / even, and the count of each verdict.
- One card per fight, in time order: minute, shape (duel / small fight / team fight), outcome, verdict chip; headline; factors with the ids of the facts they cite (hover or click a chip to read the fact); the coach's read; what you could have done differently (empty for a good fight); check-in-clip questions; encouragement line; a collapsible numbered "facts used" block; a clip slot.
- At most 12 fights get a note (chronological, selected by the existing `fightfacts2.keep_fight` rule); any further fights are listed as one-line rows with no note.
- If a note fails the gate after up to 2 retries, the card shows the facts and hints with the text "No note passed the checks for this fight". Nothing unverified is shown.
- If no model is available the cards show facts only.
- One footnote: verdict, read and advice are AI opinions; the checker verifies numbers, names, tone and that the verdict does not contradict the facts, not whether the advice is right.

## Components
- `demo/matchpage.py` (new, no network, no HTTP): `fight_cards(match, timeline, puuid, items_db, vocab, fight_model, *, chat, cap=12, retries=2, stage=None, clip_exists=None)` runs `fights.fight_windows` -> `fightfacts2.fight_facts2` -> `fightsheet.build_sheet` (skip when `keep_fight` is false or the sheet is None) -> `fightnote4.generate_note4`. Returns plain data (all model text HTML-escaped): `{"model", "counts", "cards", "extra"}`.
- `demo/app.py`: model choice "Tuned coach" (default when both tuned models exist in Ollama) = report model `coach-qwen3-4b-v1` + fight model `coach-fight-v4`; a missing tuned model falls back to `qwen3:8b`; "No AI model" = rule report and fact-only fight cards. A new GET route serves `vision_data/clips/<name>.webm` (name must match `^[A-Za-z0-9_]+\.webm$`).
- `demo/template.html`: the Fights section and cards (CSS variables of the existing theme, dark mode, phone width).
- `entry["fights"]` is added to the page data next to `entry["llm"]`.

## Not in this step
Report text in the v4 style, one model for both tasks, VLM clip highlights, recording clips for a new match, any change to the gate or the rules, any retraining.

## Tests
Unit tests on the synthetic fixture world with a fake chat function (cards, cap, fallback card, HTML escaping, clip slot, counts); a real run on the recorded match EUN1_4019803525 and two dataset matches reporting gate pass rate, seconds, and a scan of the page for leftover placeholders or raw fact ids outside chips.
