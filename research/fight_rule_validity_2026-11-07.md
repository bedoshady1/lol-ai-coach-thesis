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
| vision | cause | 7617 | 57.7% | 17443 | 60.7% | -3.0 | -4.7 to -1.2 |
| vision | help | 8162 | 61.5% | 16898 | 58.9% | +2.6 | +0.8 to +4.2 |

## Reading (written by the person who ran it)

- Share of fights where each rule fired (fired / 25,060 decided fights). Two rules fire in more than half of the decided fights: `tally` (context line) in 25,060 of 25,060 (100%), and `first_kill` kind `help` in 14,554 (58.1%; its `cause` counterpart fires in 10,506, 41.9%). `tally` is shown in every fight, so it carries no information to compare. All other rows fire in fewer than half: `outnumbered` help 8,589 (34.3%) and cause 8,081 (32.2%), `vision` help 8,162 (32.6%) and cause 7,617 (30.4%), `gold` help 7,868 (31.4%) and cause 7,678 (30.6%), `level` cause 4,399 (17.6%) and help 4,310 (17.2%), `died_alone` 3,506 (14.0%), `objective` 2,240 (8.9%), `unspent` 1,931 (7.7%), `absent` 314 (1.3%). The vision rule does not fire in more than half of the fights in the full run (each kind fires in about a third); the 150-match smoke run's 63% figure came from before the fight-window fix. The threshold `ward_gap` in `demo/fightfacts.py` is PROPOSED; no change is suggested from this run. Do not change a threshold after looking at which setting gives the best outcome difference; change it only for how often the rule fires.
- Rules marked * overlap the outcome by construction.
- These are associations in one patch window (16.14 to 16.20) and one sample; not causes.
