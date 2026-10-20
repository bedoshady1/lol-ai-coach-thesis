# Do the rule metrics go with winning? (Dataset v1, 2026-10-20)

Within each champion x role group (at least 80 players, games of 15+ minutes), players in the better quartile of a metric are compared with players in the worse quartile (quartiles taken inside the group). Numbers are percentage points of win rate (better minus worse), averaged over groups weighted by size; 95% CI from 500 bootstrap resamples of matches.

| Rule metric | Win-rate difference (pts) | 95% CI | Groups | Players |
|---|---|---|---|---|
| CS at minute 10 (lane CS tip) | +11.4 | +10.9 to +12.0 | 288 | 101,432 |
| First completed item time (build-speed tip) | +15.4 | +14.9 to +16.0 | 288 | 96,964 |
| Completed items by minute 15 (build-speed tip) | +12.2 | +11.2 to +13.1 | 63 | 47,740 |
| Completed items by minute 20 (build-speed tip) | +17.5 | +17.0 to +18.1 | 216 | 135,596 |
| Boots time (boots tip) | +2.9 | +2.3 to +3.5 | 287 | 94,201 |
| Final armor (resist tip, physical-heavy games only: dom. share >= 60%) | +22.5 | +21.5 to +23.5 | 220 | 43,405 |
| Final magic resist (resist tip, magic-heavy games only: dom. share >= 60%) | +30.6 | +28.3 to +32.9 | 62 | 6,206 |
| Resist match: resist vs the damage taken minus the other resist (dom. share >= 60%; less tied to total gold than final armor/MR) | +13.7 | +12.6 to +14.6 | 237 | 50,827 |
| Control wards placed, supports only (control-ward tip) | +9.5 | +8.3 to +10.7 | 52 | 22,920 |
| Vision score per minute, supports only | +14.5 | +13.4 to +15.7 | 52 | 19,107 |

## Anti-heal tip

Non-support, non-healing players, champion x role held fixed. Difference in win rate between players who finished with a Grievous Wounds item and those who did not, when the enemy team's biggest healer healed more than the threshold:

| Condition | Threshold (healing) | With minus without anti-heal (pts) | 95% CI | Players with anti-heal | Players |
|---|---|---|---|---|---|
| enemy top healing above the median | 14,916 | +2.3 | +0.8 to +3.8 | 16.9% | 67,169 |
| above the 75th percentile | 21,176 | +3.5 | +1.8 to +5.2 | 20.4% | 31,741 |
| above the 90th percentile | 29,212 | +1.7 | -0.9 to +4.6 | 24.5% | 9,869 |

(The old hand-set threshold was 8,000 enemy healing; the median game's top enemy healing is about 14,800, so it fired in most games.)

**How to read this.** It is an association in observational data, not proof that changing the habit changes the result: winning also causes some of these (a winning team gets items sooner), and early leads snowball. A CI that includes 0 means no clear link to winning once champion and role are held fixed, which is a reason to demote that rule to general advice. Ranks are pooled (Iron to Master+). Rules based on within-match descriptions (deaths alone, fights missed, objectives) are not covered here. **Strong confounding to keep in mind:** final armor, magic resist and 'completed items by minute 20' largely track how much gold a player earned, and winning players earn more, so those rows overstate how much the habit itself matters; the resist-match row and the minute-10 / minute-15 rows are less affected but not free of it. Boots show the smallest link, which fits treating the boots tip as minor.