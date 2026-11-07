# Fight rule check on Dataset v1 (2026-11-07)

2000 matches (one random player each, 0 skipped with errors), 25060 decided fights, overall share where the player's side got more kills: 59.8%.

Association only. Rules marked * overlap with the outcome by construction (kill count); see the script header.

| rule | kind | fights where it fired | share won when fired | fights not fired | share won when not fired | difference (points) | 95% range |
|---|---|---|---|---|---|---|---|
| absent | cause | 314 | 52.2% | 24746 | 59.9% | -7.6 | -13.7 to -2.2 |
| died_alone | cause | 3506 | 5.2% | 21554 | 68.6% | -63.5 | -64.5 to -62.4 |
| first_kill* | cause | 10506 | 12.3% | 14554 | 94.0% | -81.8 | -82.5 to -80.9 |
| first_kill* | help | 14554 | 94.0% | 10506 | 12.3% | +81.8 | +80.9 to +82.5 |
| gold | cause | 7678 | 45.4% | 17382 | 66.1% | -20.7 | -22.2 to -19.1 |
| gold | help | 7868 | 72.6% | 17192 | 53.9% | +18.8 | +17.2 to +20.2 |
| level | cause | 4399 | 48.1% | 20661 | 62.2% | -14.1 | -16.0 to -12.3 |
| level | help | 4310 | 70.1% | 20750 | 57.6% | +12.5 | +10.8 to +14.1 |
| objective | ctx | 2240 | 62.1% | 22820 | 59.5% | +2.6 | +0.4 to +4.7 |
| outnumbered* | cause | 8081 | 63.0% | 16979 | 58.2% | +4.7 | +3.5 to +5.9 |
| outnumbered* | help | 8589 | 57.6% | 16471 | 60.9% | -3.4 | -4.8 to -2.0 |
| tally* | ctx | 25060 | – | 0 | – | – | – |
| unspent | cause | 1931 | 65.7% | 23129 | 59.3% | +6.5 | +4.2 to +8.8 |
| vision | cause | 4626 | 56.9% | 20434 | 60.4% | -3.5 | -5.3 to -1.7 |
| vision | help | 4758 | 63.2% | 20302 | 59.0% | +4.2 | +2.5 to +6.1 |

## Reading

- **How often each rule fires** (fired / 25,060 decided fights). `tally` is a context line shown in every fight (100%), so it carries nothing to compare. `first_kill` fires in every fight, as `help` (14,554, 58.1%) or `cause` (10,506, 41.9%). Everything else fires in fewer than half of the fights: `outnumbered` help 8,589 (34.3%) and cause 8,081 (32.2%); `gold` help 7,868 (31.4%) and cause 7,678 (30.6%); `vision` help 4,758 (19.0%) and cause 4,626 (18.5%), so some vision finding appears in 9,384 fights (37.4%; the two kinds cannot fire in the same fight); `level` cause 4,399 (17.6%) and help 4,310 (17.2%); `died_alone` 3,506 (14.0%); `objective` 2,240 (8.9%); `unspent` 1,931 (7.7%); `absent` 314 (1.3%). Thresholds in `demo/fightfacts.py` are PROPOSED and unchanged; a threshold should only be changed for how often its rule fires, never for which setting gives the best outcome difference.
- **Overlap with the outcome.** Rules marked * overlap it by construction (the outcome is the kill count, and "first kill" and "outnumbered" are measured at the start of those same kills). `died_alone` and `absent` overlap it too: the player's own death is one of the kills that decide the outcome, so a very low win share for `died_alone` (5.2% in 3,506 fights) is expected and says little about positioning.
- **Direction against the rule's label** (added after reading the table; nothing was changed because of it). `gold`, `level` and `vision` move the way their labels say. Team behind: 45.4% won against 66.1% when not fired; team ahead: 72.6% against 53.9%. Enemy side higher level near the fight: 48.1% against 62.2%; own side higher: 70.1% against 57.6%. Enemy side placed more wards in the 180 seconds before: 56.9% against 60.4% (-3.5, range -5.3 to -1.7); own side more: 63.2% against 59.0% (+4.2, range +2.5 to +6.1), small effects. `outnumbered` and `unspent` do not: when the enemy side had more champions near the first kill ("cause") the player's side won more often, 63.0% against 58.2% (+4.7, range +3.5 to +5.9), and when the player's side had more ("help") it won less often, 57.6% against 60.9% (-3.4); holding 1,500 or more unspent gold ("cause", 1,931 fights) went with 65.7% against 59.3% (+6.5, range +4.2 to +8.8). `outnumbered` is marked * (partly mechanical), so no conclusion is drawn about it, but the label "possible factor against your side" on `outnumbered` and `unspent` is NOT supported by this data as measured. The reason was not investigated (the counts use positions interpolated between minute snapshots; selection effects are possible). **Open decision for the owner before the briefs are frozen (Plan 4): keep these two rules as they are, relabel them as context, or drop them.**
- **History.** A first run of this table counted every `WARD_PLACED` event as a ward. About half of those events have wardType `UNDEFINED` (plants, traps and other champion-made objects) and a few are Teemo mushrooms, which inflated the counts (up to 100 per team in 3 minutes) and made the vision rule fire in 63% of fights. `demo/fightfacts.py` now counts only sight wards, control wards and the two trinkets (commit `57b5714`); the vision rows above are from the corrected run, and the other rows did not change.
- These are associations in one patch window (16.14 to 16.20) and one sample of 2,000 matches (one random player each); not causes.
