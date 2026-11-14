# Rule sanity check against public guides (2026-11-09, S-043)

Scope: a first, small plausibility check of the report rules (`demo/engine.py`) and their baselines (`demo/baselines.json`, Dataset v1, 20,000 matches). **Not an expert review and not a validation.** Web sources are coaching blogs / community guides (`V-COM`), found by web search; no page was scraped or bulk-fetched. Riot publishes no official win-rate or "good score" benchmarks (not found in any search; only Data Dragon item data and patch notes are official).

| Rule | Our data (Dataset v1, all ranks pooled unless stated) | Public guides say (`V-COM`) | Reading |
|---|---|---|---|
| Lane CS at minute 10 | medians: bottom 70, mid 71, top 67, jungle 67; Bronze bottom 63, Iron mid 60, Gold bottom 71, Diamond mid 77, Master+ bottom 77 | Iron/Bronze about 50-65; "7 CS/min" (70) called well above average; 8-9 CS/min at the top | Consistent in size and in the rise with rank. Supports have a median of 14 (not comparable with laners; the rule skips supports). |
| Support control wards | median-ish: 75th percentile 5, 90th 8 | high-elo supports 3-8 per game, low ranks 0-2 | Consistent. |
| Support vision score per minute | median 2.29 | 2.0-2.8 for Diamond+ (WOMBO COMBO), 2.8-3.5 "benchmark" (RFT.GG); guides disagree | Same range; sources disagree with each other, so no rule is based on a fixed value (ours uses our own percentiles). |
| Anti-heal | rule fires when the top enemy healer is above the 75th percentile of healing and the player's final items have no Grievous Wounds | Grievous Wounds cuts healing 40%, does not affect shields; buy it when the enemy has real in-combat healing; guides also warn it delays the core build and often adds little | Matches the guides' logic. Our own data: only a small association with winning (+3.5 points above the 75th percentile, +1.7 above the 90th, range crosses 0). |
| First item / boots timing | first item median minute 10.8-13.5 by role; boots 6.2-10.8 | no usable benchmark found in the guides | Not checkable from guides; rests on our data only. |
| Resistance match | rule uses the share of damage taken and the player's final armor/MR against the champion's group | general advice "build resists for the damage you take" | Matches the general advice; the exact threshold is ours. |

What this does and does not show: our baselines are of the same size as public rules of thumb, so they are not obviously wrong. It does not show that the advice improves play, and the thresholds (25th/75th percentile, 60% damage share, 8,000 healing before the percentile change) are still author-chosen.

Sources (all `V-COM`): wecoach.gg CS guide; expertbeacon.com 7 CS/min; rft.gg pro-stats guide; blog.loltheory.gg (Grievous Wounds, vision score); dodge.gg anti-heal guide (2026); wombocombo.gg vision guides; one Medium post on support wards. Guides conflict on some patch details (for example the 60% Grievous Wounds tier), so patch-dependent numbers must come from Data Dragon / official patch notes, not from guides.

Next (not done): have an experienced player or coach review a one-page list of the rules and thresholds; check each item rule against Data Dragon for the current patch.
