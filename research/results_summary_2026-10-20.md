# Results so far (snapshot 2026-10-20) - what is measured and what is not

Everything below was observed on this project's own data and code. Nothing here is a player-experience result: **no user study has been run**.

## 1. Dataset v1 (collected from the Riot API, `V-OBS`)
- 20,000 ranked solo/duo matches from EUW, each with match detail **and** minute-by-minute timeline (100% timeline availability).
- 2,500 matches in each of 8 rank groups (Iron, Bronze, Silver, Gold, Platinum, Emerald, Diamond, Master+); patches 16.14-16.20; games from 2026-07-17 to 2026-10-16; median length 29.4 min; 1.53 GB compressed.
- Full integrity check passed on all 20,000 matches (0 unreadable files, 0 id mismatches, 10 participants in every match, no wrong-queue games, no games under 5 minutes).
- The dataset is private (contains player identifiers) and is not in the repository.

## 2. Pipeline robustness (rule engine, `V-OBS`)
- Stress test on 1,500 random dataset matches: 99.9% produced a report (1 failure: a match with no lane opponent in the same role); 0.04 s per match.

## 3. Local AI model writing the report (Qwen3-8B via Ollama, `V-OBS`)
Test: random dataset matches and players, rule engine picks the findings, the model only rewords them, a checker rejects any number not in the cited finding, any champion/item name not in the match, blame wording and orders. **Partial run: 63 of the planned 100 matches** (stopped early on purpose; the saved records are in `research/llm_eval/qwen3_8b_n100.jsonl`).

| Measure | Result |
|---|---|
| Numbers in the AI text that match the data | 1,892 of 1,905 (99.3%) |
| Champion/item names not in the match | 0 of 162 |
| Reports that pass the checker on the first try | 51 of 63 (81%) |
| Reports that pass after up to 2 retries | 53 of 63 (84%); the other 10 fall back to the plain rule-based text |
| Median time per report | 10.9 s (about 68 tokens/s, RTX 3070 8 GB) |
| Failure types on first try | 13 wrong numbers, 6 citations of non-existent findings, 4 findings left uncovered |

Reading: against our own pre-set bar (at least 98% of numbers verified, at most 2% unsupported names) the stock model clears it, which points to **no fine-tuning being needed**. The bar is our own choice, the run is partial, and only one model was tested (Gemma 4 E4B and Granite 4.2 8B are not yet tested).

### 3b. Full run: 200 matches (completed 2026-10-20, `research/llm_eval/qwen3_8b_n200.jsonl`)
Same test, stock Qwen3-8B (no tuning), 200 random dataset matches/players, 0 pipeline errors.

| Measure | Result |
|---|---|
| Reports that pass the whole checker on the first attempt | 168 of 200 (84.0%) |
| Pass after up to 2 retries | 181 of 200 (90.5%); the other 19 fall back to the plain rule-based text |
| Numbers in the AI text that match the data (first attempt) | 5,807 of 5,852 (99.23%) |
| Champion/item names not in the match | 0 of 514 (0.00% unsupported) |
| First-attempt violations | 45 wrong numbers, 14 citations of non-existent findings, 7 findings left uncovered, 1 too long |
| Mean share of findings covered | 99.7% |
| Speed | 10.2 s per first attempt (68.1 tokens/s), about 934 prompt tokens |
| First-attempt failures by role | Top 4/45, Mid 10/41, Support 6/34, Jungle 7/43, Bottom 5/37 |

Decision rule (our own: at least 98% of numbers verified and at most 2% unsupported names): **met**, so no fine-tuning is indicated for this model. Caveats: the thresholds are our choice; one model only; the gate checks numbers, names and a few banned phrases, not tone or advice quality; 9.5% of reports still need the rule-based fallback; the saved records keep the violation type but not the exact wrong number, so the 45 number errors have not yet been examined one by one (to do). The 63-match partial run above is a subset of the same kind of test and is superseded by this run.

## 4. Example reports (open in any browser) - `examples/`
- `3_demo_games_rule_based.html` - 3 games, rule engine only.
- `Ahri_EUN1_4017021587_loss_ai.html`, `Vex_EUN1_4017125997_loss_ai.html` - two real games of the project owner, text written by Qwen3-8B, both passed the checker on the first attempt (0 violations; 10.9 s and 30.1 s).

## 5. Known weaknesses (to be said openly)
- The coaching rules and their thresholds were written by us (not taken from Riot, a coach or a paper) and are not yet validated. Example: the resist check does not know that mages such as Ahri normally build little magic resist; a champion-aware baseline from the 20k matches is the planned fix.
- Positions between minute snapshots are interpolated, so "near / alone" statements are estimates.
- The checker verifies numbers, names and a few banned phrases, not the quality or tone of general advice.
- The rules compare a player with their lane opponent only (no rank/champion benchmark yet).
