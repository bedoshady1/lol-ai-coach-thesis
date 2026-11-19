# Report page: layout cleanup and enhancements (design)

Date: 2026-11-18. Status: design approved in chat by the owner (layout structure, cut rules, top-3 summary, readability polish); this file is waiting for the owner's read.
Files in scope: `demo/template.html` (the page), `demo/matchpage.py` (fight cards), `demo/app.py` (app bar, report data), `demo/build_demo.py` (static example page, shares the template).

## 1. Goal

The report page grew out of the three-game demo and now carries developer material, duplicate text and views the player cannot act on. It must read as one coaching report for a player in the user study, while the supervisor and the defence can still see how it works. Two views, one switch:

- **Player view** (default): what a study participant sees.
- **How it works view**: the player view plus the developer sections.

The choice is a button in the app bar and the query string `?view=dev`; it is remembered in `localStorage` (every access in try/catch, the page must work without it).

## 2. Player view, top to bottom

1. **Header:** the match header and the stat tiles (unchanged). The title is "AI Post-Match Coach" without "- demo". The three-game subtitle and the "Honest status" banner are removed; one line replaces them: "Written by an AI and checked against your match data. These are suggestions, not verdicts."
2. **Top 3 (new):** three lines, see section 4.
3. **Coach report:** the LLM report (opening, what went well, team context, things to work on, build checks, closing, the grounding badge). Moved up from position 7. If there is no LLM report, the rule-based text is shown in its place; the two are never shown together.
4. **Fights:** the overview strip, then at most 5 full cards (section 3), then a collapsed "Other fights" list.
5. **Charts:** two blocks only: the team gold lead chart with the fight bands, and the build timeline with the resistance check.
6. Footer: unchanged.

Tabs are shown only when the page holds more than one match (the static example page).

## 3. Removals

Removed from the player view and kept in the How it works view:

- the wards/CS chart (`#c2`), the nearest-ally distance chart (`#c3`), the table view of the chart data, the schematic map with the moments list;
- the status banner, "How it works", "Definitions used", "What the LLM would receive", "What this demo cannot do";
- the "Build checks" list of the rule-based report when the LLM report is shown (the build timeline and the LLM's build checks already cover it).

Fight cards in the player view:

- **Eligible:** the player took part (a kill, an assist or the player's death: `fight.involved`) and the outcome is not `even`.
- **Rank score (PROPOSED, our choice, not a finding):** shape points (team fight 2, small fight 1, duel or other 0) + 2 if the player died + 1 if the outcome is `lost`. Ties are broken by the earlier minute.
- The top 5 by score get a full card, shown in game order. All other fights (not eligible, or beyond 5) become one line each in a collapsed "Other fights" list: minute, shape, outcome. No note, clip slot or facts for them.
- Far-away objective windows the player did not join are not eligible, so they only appear in "Other fights".
- The How it works view shows every card as today (cap 12); its "Other fights" list then holds only the fights beyond the cap.

The fight notes are still generated for up to 12 fights as now (the How it works view needs them); only what the player view shows changes. Whether to skip generating notes for fights the player view hides, to save time, is a later optimisation and not part of this work.

## 4. Top 3

Three lines above the coach report. Each is selected by code from text that has already passed the gate. No new model call, so nothing new needs gating.

1. **Best moment:** the headline of the highest-ranked card that is `won`, shown in the player view and has an accepted note; otherwise the first item of "What went well" in the LLM report; otherwise the first item of the rule-based "What you did well"; otherwise the line is left out.
2. **Biggest lesson:** the first item of "Things to work on" in the LLM report; otherwise the first item of the rule-based "Things to work on"; otherwise left out.
3. **Try next game:** the first advice line of the highest-ranked card that is `lost`, shown in the player view and has an accepted note with at least one advice line; otherwise left out.

The selection lives in Python (`matchpage.top3`) so it can be tested without a browser; the page only displays it.

A missing line is omitted, never filled with generated text. If all three are missing the block is not shown. Each line says where it comes from (a small "from Fight 3" or "from the report" tag that scrolls to the source).

## 5. Readability polish

- Plainer wording for fixed page text (headings, notes, button labels, empty states). Model-written text is not touched.
- Hover/tap glossary for a fixed list of terms (CS, bounty, wave, out of position, vision score, Flash, engage, trade); the list lives in one object in the template. Shown with `title` text and keyboard focus, not as a popup library.
- Phone layout: single column below 640 px, fight cards stack the clip under the note, no horizontal page scroll, minimum 16 px body text.
- Dark mode: the existing tokens are checked on the new blocks (Top 3, Other fights).
- Print: `@media print` hides the app bar, the toggle, buttons, the add-clip boxes, the clip check, the How it works sections and videos, opens the "Other fights" list (the "Facts used" lists stay closed so the printout stays short), and avoids page breaks inside a card.

## 6. Data and code changes

- `matchpage.fight_cards`: each card (and extra) gets `involved`, `died`, `my_kills`, `my_assists` (all already computed in `facts["fight"]`) and a `rank` field (the score above, or `null` when not eligible). It adds no rules and no checks.
- `template.html`: view switch and CSS classes `.dev-only`; Top 3 block and its JS; fight selection by `rank`; "Other fights" list; print and phone CSS; glossary. The old text of "What this demo cannot do" is rewritten to today's system (single match chosen by the player, tuned model notes, clip measurements by image code, no chat or pings, positions approximate, no rank-based benchmark for lane comparisons) and its limits stay true to what the project has measured.
- `app.py`: one line that adds `entry["top3"]`; nothing else. The view toggle lives in the template (top right, under the app bar) so the static example page gets it too.
- `build_demo.py`: unchanged apart from the shared template.

## 7. Tests

- `test_matchpage.py`: cards carry `involved`/`died`/`my_kills`/`my_assists`/`rank`; the rank formula on a synthetic fight; `even` and uninvolved fights get `rank = None`.
- A new `test_report_layout.py` on the template with a small data file: runs the page's JavaScript through the existing headless Chrome check (the page has been parsed this way before) and asserts: player view has no `.dev-only` section visible, at most 5 fight cards, an "Other fights" list holding the rest, a Top 3 line only when its source exists, and the dev view shows everything.
- Older fight tests keep passing.

## 8. Not in this work

- Player feedback buttons (not chosen).
- Changing what the fight notes or the report say.
- Choosing the thresholds by evidence: the cap of 5 and the rank score are the owner-approved starting point and can be changed in one constant each (`PLAYER_CARDS`, `shape` points).
- A real browser click-test of upload, replace and run-clip-check (still open from the clip work).

## 9. Open items for the owner

- The glossary term list (section 5) is my draft; the owner may add or remove terms.
- "Other fights" is a collapsed list in both views; that is my choice.
