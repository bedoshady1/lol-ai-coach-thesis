# Item advice from the matchup and the team composition (design)

Date: 2026-11-18. Status: design approved in chat by the owner (sources, situations, output path); this file is waiting for the owner's read. Nothing is built.
Owner request (2026-11-18): the report should suggest better items depending on the matchup and the team composition, take into account WHEN items are built (example: against a lane opponent with lifesteal, anti-heal should come first, before continuing the build), and explain why the items the player built were bad or wrong in this match when they were.

## 1. Decisions already made

- **Source of the advice (owner): the data-backed hybrid.** Code detects the situation from the match, then looks up in Dataset v1 (20,000 ranked matches) what winners and losers of the same champion and role built in the same situation, and when. The model only words what the data backs. The model never proposes an item from its own knowledge.
- **First-version situations (owner):** lane-opponent sustain, enemy damage type, boots against the opponent. Enemy tanks/burst and enemy crowd control as item drivers are not in this version.
- **Timing is part of the advice:** every item measure is about the minute or the order of purchase, not only about owning the item at the end.
- **Policy:** post-match only; wording is "consider" / "may have been", never an instruction (our reading of Riot's "highlight, don't dictate" rule, not confirmed by Riot).

## 2. Data facts this design relies on (checked 2026-11-18)

- Dataset v1: 195,105 player rows in 352 champion×role groups (`demo/baselines.json`); median group 380 rows, 261 groups have at least 120 rows, 152 at least 480. A situation present in about a quarter of games leaves about 95 rows for a median group (about 45 winners and 45 losers), so champion-level claims are only possible for popular champions. Role level has about 40,000 rows per role.
- Match-V5 participant fields present in the data: `totalHeal`, `totalTimeCCDealt`, `timeCCingOthers`, `physicalDamageDealtToChampions`, `magicDamageDealtToChampions`, `trueDamageDealtToChampions`, `physicalDamageTaken`, `magicDamageTaken`, `itemsPurchased`, `item0`-`item6`. There is no per-player lifesteal field; lifesteal comes from the items (Data Dragon `PercentLifeStealMod`, 17 items in the cached patch) and sustain from `totalHeal`.
- Timeline events give the minute of every purchase (`ITEM_PURCHASED`, `ITEM_UNDO`, already used by `demo/items.py`).
- Data Dragon item data (cached in `demo/ddragon/items_<patch>.json`, stats such as `FlatArmorMod`, `FlatSpellBlockMod`, `PercentLifeStealMod`, tags, text with "Wounds" for anti-heal) and champion data (`stats.attackrange`, cached for 16.20.1) are available. Item ids and stats change between patches; Dataset v1 covers patches 16.14 to 16.20 and a player's match can be newer.
- The report brief takes at most 6 findings of kind `item` (section B, "Build checks"); the model's entry limit is 60 words (`coach.MAX_WORDS`).

## 3. What the code detects (from the match itself)

All thresholds below are PROPOSED (our choices), to be checked in step 1 of the plan.

- **Lane-opponent sustain:** the lane opponent's `totalHeal` is above the 75th percentile of players of the same champion and role in Dataset v1, or the opponent's final items include a lifesteal item. The player's own anti-heal timing is read from the purchase events (existing "Wounds" check on item text).
- **Enemy damage type:** the existing signal: the enemy team's physical or magic share of damage dealt to champions is at least `resist_share` (`items.resist_info`, `dominant_label`). The player's armor and magic resist items and the minute of each come from the purchase events and the timeline stats.
- **Boots against the opponent:** the opponent's shape: ranged when Data Dragon `attackrange` is at least 300, melee otherwise (the 300 limit is checked against the champion list in step 1); the enemy team's crowd control is the sum of `totalTimeCCDealt`. The player's boots type (armor boots, magic-resist boots, other, from item stats) and the minute they were bought come from the purchase events.

## 4. What the data lookup measures

For one player row and one situation, tables built from Dataset v1 compare winners with losers in the same champion×role (tier 1) or the same role (tier 2):

- **Owned by minute T:** the share of winners and losers who had the item type (anti-heal, armor item, magic-resist item, armor boots, magic-resist boots) as a completed purchase by minute T.
- **Order:** the share who bought the item type before their third completed item. Order is preferred to counts because items owned by minute 20 mostly track gold (winners earn more; seen in the rule validity check of 2026-10-20), and a purchase order is less tied to gold than a count.
- **Rule for a claim (same as the existing higher-rank lessons):** at least 30 winners and 30 losers in the cell, and a difference of at least 15 percentage points between winners and losers. Tables use only the table side of the hash split (`sha1(match_id) % 4 != 0`), so the 4,846 brief-set matches stay out of the tables (leakage rule P2-1).
- **Two tiers:** tier 1 (champion and role, item names allowed, only for items whose id exists in both the table patches and the match patch); tier 2 (role only, item TYPES only, never single items). With no cell passing, the situation produces no advice.
- All claims are associations, not causes. The text always says so.

## 5. What the report gets

Findings of kind `item` (so they reach section B, "Build checks", with no schema change):

- **Need findings** (one per detected situation that passes the data rule): the situation with its numbers from the match, what winners did in the data (share, number of games, which measure), what the player did (item and minute, or "none"), and a hedged "consider". Example of the wording the rule engine would fill (illustrative): "Your lane opponent healed for {opp.heal}, more than {pct}% of {opp.champion} players. Among {n} {champion} games with such an opponent, {share_w}% of winners had an anti-heal item before their third completed item against {share_l}% of losers. You bought yours at minute {min}."
- **Wrong-build findings** (fire when the player built something the data or the situation argues against, always hedged "may have been"): (a) a mismatch with the situation, for example two or more armor items while the enemy's damage was mostly magic (extends the existing resist rule); (b) data: the player completed an item that winners in this champion×role×situation built in 10% or fewer of games while losers built it at least twice as often, with at least 30 games on each side (PROPOSED).
- These findings replace the existing generic `resist` and `antiheal` rules when a data-backed version exists; otherwise the existing rules keep working as they do today (no duplicate advice, no gap).
- All new texts use number placeholders only; the build fails on a literal digit, like the other rules.
- `ITEM_THEMES` gets the new themes so louder rules cannot crowd them out.

**Page:** a small "Item advice" panel in the "Your build" section, built by code from the same findings (never by the model): one row per situation: what the match showed, what the player built with minutes, what winners built (share, games), and the word "association". No data, no row. Numbers carry the existing hover source.

## 6. What the model does

Nothing new in its prompt or schema: it words the item findings as it words today's build checks, and the gate checks every number and name against the cited finding. The tuned report model (`coach-qwen3-4b-v1`) was trained on the old finding texts and has not seen these; whether it still passes the gate is measured, not assumed:

- Rebuild briefs for the 300 frozen report-test matches with the new rules and run the tuned model and stock Qwen3-8B on them (same per-brief schema as before).
- Decision rule for the owner: if the tuned model's first-attempt gate pass falls by more than 5 points compared with its own result on the old briefs of the same matches, report it with the options (stock model for the report, or a retrain). Not decided here.

## 7. Limits to state honestly

- Advice quality is unproven; only the user study can measure whether it helps. The gate checks numbers, names and tone, not whether the advice is right.
- Winners differ from losers in gold and skill; the comparison within champion×role×situation reduces this but does not remove it.
- Item balance changes between patches; tier 1 only uses items that exist in both the table patches and the match patch and cannot see stat changes to an item that kept its id.
- The same lane opponent threshold (75th percentile) is our choice; step 1 checks how often each situation fires.

## 8. Order of work (becomes the plan)

1. **Feasibility measurement** (no product code): per situation, how often it fires in Dataset v1 and how many cells pass the 30/30 and 15-point rule at tier 1 and tier 2. Result to the owner before anything else is built; a situation with no passing cells is dropped or limited to tier 2.
2. Tables from the table side of the split (script like `lessonrows`/`lessontable`), committed as aggregates only (no identifiers).
3. Situation detectors and the lookup (pure Python, tested on the synthetic fixture world).
4. The findings and their wording rules in `demo/engine.py`; brief integration (`ITEM_THEMES`).
5. The "Item advice" panel in `demo/template.html` and its data in `build_entry`.
6. The gate measurement of section 6 and a report to the owner.

## 9. Not in this work

Enemy tank/burst and crowd-control item drivers, rank-specific item tables, item advice during a match, changing the tuned model, the fight notes.
