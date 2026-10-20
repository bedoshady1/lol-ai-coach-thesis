# Per-patch rulebook, champion picks and fine-tuned coach: design

**Status (2026-10-20):** design agreed with the owner in chat, section by section. Nothing below is built. By owner instruction no software, runner or model was downloaded while planning; the only network use was web research (public pages, PDFs and small JSON files read into the session scratchpad) and one read-only champion-mastery API call for the owner's own account.

**Where things run.** The 20,000-match dataset, Ollama and Qwen3-8B are on the owner's Windows PC (`C:\Users\Bedon\Desktop\bachproj`). This Mac clone has neither. Code can be written anywhere; every step that reads `dataset/` or calls a model runs on the Windows PC. Only aggregate tables (no puuid, no Riot ID) are committed.

Verification tags follow CLAUDE.md §2 (`V-OBS` = observed in our own data or calls, `V-OFF` = official Riot page, `V-WEB` = other primary page, `V-COM` = community page, `V-ABS`/`V-FULL` = paper abstract/full text, `V-CALC` = our arithmetic, shown). Thresholds marked **PROPOSED** are our own choices, not findings.

## 1. Decisions (owner, 2026-10-20)

| ID | Decision | Owner's words / choice |
|---|---|---|
| D-011 | Fine-tune the coach LLM by **self-distillation**: stock Qwen3-8B writes reports from rule-built briefs, the grounding gate keeps passing ones, LoRA is trained on those. Replaces the S-035 conclusion "no tuning needed"; the reason is first-try reliability and speed, not number accuracy (already 99.3%). | "could we do a fine tuned llm that is further trained through the 20k matches?"; chose option A over a stronger hosted teacher and over A+preference training. |
| D-012 | Rules move into a **per-patch rulebook**: baselines recomputed from our own matches each patch, item/champion data reloaded, plus a small hand-edited override file; champion and item **buffs/nerfs** tracked per patch. | "Auto + small override"; "it should take into account as well champion buffs debuffs". |
| D-013 | **Rolling window**: collect about 5,000 matches per new patch, use the last 3 patches together. | Chose rolling window over 20k per patch and over no new collection. |
| D-014 | **Lessons from higher ranks**: compare the player with players from all rank groups above theirs who won the same matchup, against those who lost it. | "learn from higher rank games… same match up in 2 diff ranks"; chose "all ranks above yours". |
| D-015 | **Champion picks**: 3 suggestions after the match, 1 best pick for the role plus 2 from the player's own pool. | "should recommend 3 picks 1 best pick and 2 from players pool". |
| D-016 | **Build order**: rulebook, then picks, then fine-tuning (the model is trained once, on the final brief format). Training location: **Qwen3-8B with QLoRA on the owner's PC first**, then also Qwen3-4B locally and Qwen3-8B on a free cloud GPU, all compared with stock Qwen3-8B. | "Rules → picks → tune"; "try both but first try qwen 3 8b on my pc with lora or qlora". |

## 2. Facts this design rests on

**Our own data and code (`V-OBS`):**
- Dataset v1: 20,000 matches; per patch 16.14: 1,921 · 16.15: 2,052 · 16.16: 2,297 · 16.17: 2,445 · 16.18: 2,640 · 16.19: 4,263 · 16.20: 4,382 (S-034). Train/test split below uses 16.14–16.18 = 11,355 and 16.19–16.20 = 8,645 (`V-CALC`, sums of those counts).
- Stock Qwen3-8B, 63 matches (`research/llm_eval/qwen3_8b_n100.jsonl`): first-try gate pass 51/63, after retries 53/63, numbers verified 1,892/1,905, median 10.9 s per report.
- Sequence length of those 63 runs: prompt (system + brief) median 949 tokens, p95 1,042, max 1,065; output median 677, p95 799, max 849; **prompt + output median 1,643, max 1,893.** The 2,500–3,400-token figure in S-035 is the compact facts JSON, which the model never sees.
- Rule engine: about 0.04 s per (match, player) analysis (S-035 stress test, 1,500 matches).
- `champion-mastery-v4 …/by-puuid/{puuid}` with a dev key on eun1 returned 153 entries for the owner's account with fields `championId, championLevel, championPoints, championPointsSinceLastLevel, championPointsUntilNextLevel, championSeasonMilestone, lastPlayTime, markRequiredForNextLevel, milestoneGrades, nextSeasonMilestone, puuid, tokensEarned`; highest level 22 (levels are no longer capped at 7); 19 champions ≥ 20,000 points.

**Riot and patch data:**
- champion-mastery-v4 endpoints: `by-puuid`, `by-puuid/{puuid}/by-champion/{championId}`, `by-puuid/{puuid}/top?count=`, `scores/by-puuid`; the DTO has **no role, queue or win field** (`V-OFF`, developer.riotgames.com/api-details/champion-mastery-v4). Which queues earn mastery points is **not verified**.
- Data Dragon cannot detect most balance changes: in 16.20.1, 692 of 692 spell tooltips contain unresolved `{{ }}` placeholders, `vars`/`datavalues` are empty everywhere, and a 16.19.1→16.20.1 diff flagged 5 of the 16 champions changed in the 26.20 notes (`V-OFF` data, our diff). Base stats, cooldowns, costs, ranges and item stat lines are populated.
- CommunityDragon `raw.communitydragon.org/<16.20|16.19>/game/data/characters/<name>/<name>.bin.json` (and `game/items.cdtb.bin.json`, about 16 MB) holds full spell `DataValues`, `Cooldown.values`, mana costs and item values; a 16.19→16.20 diff flagged all 16 changed champions and 0 of 4 unchanged controls (`V-COM`, community-run). Use `Cooldown.values`, not the stale `cooldownTime`. Some raw values differ from the numbers printed in the notes (formulas in between).
- Official notes: `https://www.leagueoflegends.com/en-us/news/game-updates/league-of-legends-patch-26-20-notes/`; notes "26.20" = data "16.20". Server-rendered HTML, change lines as `old ⇒ new`, **no buff/nerf labels**; Classic/ARAM/Mayhem sections hold mode-only changes (`V-OFF`). Riot's ToS item 11 forbids "automation programs that interact with the Riot Services", and Riot Services include websites; whether that covers fetching patch notes is **not verified**, so the design never fetches leagueoflegends.com automatically.
- Riot policy (`V-OFF`, docs/lol and policies/general): products "may highlight decisions that are important and give multiple choices"; "should increase, and not decrease the diversity of game decisions (builds, compositions, characters, decks)"; unapproved: "Apps that dictate player decisions". Neither page mentions champion recommendations or separates post-game from champion select.

**Literature (full list with levels in CLAUDE.md §14):**
- Draft-only outcome prediction without leakage is weak: DraftRec (WWW '22) reaches 0.5535 accuracy for LoL against 0.5040 majority class; player history raised it from 0.5284 (`V-FULL`). Higher figures (Do et al. 2021 75.1%; Błaszczyk & Szajerman 2023 98.98%) come from designs where the player statistics may include the predicted match (our reading of the papers).
- Shrinking small-sample rates toward a prior cut total squared error from 17.56 to 5.01 for 18 batters (Efron & Morris 1975, `V-FULL`).
- Self-distillation: STaR, ReST/ReST-EM, RFT; closest data-to-text case Kedzie & McKeown (INLG 2019): parser-filtered self-training cut attribute errors from 0.72% to 0.14%/0.20%, "by sacrificing some expressivity" (`V-FULL`). Gains fade after 1–2 rounds (ReST-EM); training on unfiltered own output degrades models over generations (Shumailov et al., *Nature* 2024).
- Fine-tuning tool limits (`V-WEB`, Unsloth docs): 8B 4-bit QLoRA minimum 6 GB; Llama 3.1 8B 4-bit QLoRA, rank 32, batch 1, on 8 GB reached at most 2,972 tokens of context. LoRA guidance: 1–3 epochs, learning rate 2e-4, rank 16 or 32, training loss below 0.2 suggests overfitting, train on completions only. Ollama import: a Modelfile with `FROM <file>.gguf`, then `ollama create`; the v0.9.0 ADAPTER docs list Llama, Mistral and Gemma only. Qwen3-8B and Qwen3-4B are Apache 2.0.

## 3. Part 1: per-patch rulebook

### 3.1 Files (new folder `demo/rulebook/`)

| Path | Content | Edited by |
|---|---|---|
| `params.json` | percentile cut-offs, minimum sample sizes, rank bands, window length | hand |
| `overrides/<patch>.json` | rule switched off for a patch; item reclassified (e.g. support quest item is not a "completed" item); free-text note | hand |
| `changes/<patch>.json` | changed champions/items with old ⇒ new values and a label buff / nerf / adjusted | drafted by script, confirmed by owner |
| `tables/<window>/baselines.json` | per measure and group: n, p10, p25, p50, p75, p90 | script |
| `tables/<window>/meta.json` | champion-role games/wins/pick share; champion-in-role vs each enemy champion; lane matchups | script |
| `tables/<window>/lessons.json` | winners vs losers per matchup group and rank group | script |
| `tables/<window>/PATCH_REPORT.md` | what changed, what the override check found, table sizes | script |
| `build_tables.py` | one pass over `dataset/raw` for the window, writes the three tables | runs on Windows |
| `cdragon.py` | fetch and diff CommunityDragon champion and item data between two patches | |
| `update_patch.py` | the per-patch workflow (§3.5) | runs on Windows |

`tables/` holds aggregates only; `build_tables.py` must refuse to write any field named `puuid`, `riotId*`, `summoner*`.

### 3.2 Baselines

Measures: CS and gold at minute 10, deaths, kill participation, vision per minute, control wards, damage share, first-completed-item minute, boots minute, armor and magic resist at game end, maximum unspent gold, deaths with no ally near, time dead. All come from the existing `analyze()` output.

Comparison group, first one with n ≥ 100 (**PROPOSED**):
1. same champion, role and rank band (bands: Iron–Silver, Gold–Emerald, Diamond and Master+);
2. same champion and role, all ranks;
3. same role and rank band.

The group and its n go into the facts (`bench.<measure>.{p25,p50,p75,n,scope}`), so templates can cite them and the gate accepts the numbers. Rules fire against percentiles (e.g. a tip below p25, a strength above p75; **PROPOSED**) instead of fixed numbers; the lane-opponent comparison stays as a second fact. The resist rule compares the player's resist with the same champion's distribution, which removes the known false tip for mages such as Ahri (results summary §5).

Runtime (`V-CALC`): a 15,000-match window is 150,000 player-games × 0.04 s ≈ 6,000 s ≈ 1.7 h per rebuild.

### 3.3 Buffs and nerfs

1. `cdragon.py` diffs CommunityDragon champion and item data between the previous and new patch; Data Dragon is diffed as a cross-check (it catches base stats, cooldowns, costs and item stat lines).
2. Each changed value gets an automatic direction: damage, ratio, healing, shield or stat up = buff; cooldown or cost down = buff; the reverse = nerf; mixed within one champion or item = adjusted (**PROPOSED**, unvalidated). The draft goes to `changes/<patch>.json`.
3. The owner checks labels against the official notes (the script prints the link). If the owner saves the notes page as HTML, `update_patch.py --notes <file>` parses the Summoner's Rift "Champions" and "Items" sections and lists disagreements with the diff; it never fetches the site itself. Key on heading text, not heading ids (Yunara's heading has `id="patch-vayne"` in 26.20).
4. Effect on the tables: for a champion or item changed in patch P, its baselines, meta rows and lesson rows use only games from P onward once there are ≥ 100 such games; until then they use the full window and carry `changed_in: P, thin: true`. Reports may state a change only from `changes/<patch>.json` (e.g. "Swain's W was buffed in 26.20").

### 3.4 Lessons from higher ranks

Source games: all rank groups above the player's (Master+ players are compared with Master+). Window: up to 6 patches (**PROPOSED**), dropping games played before a relevant champion or item change; this is longer than the 3-patch window because each lesson needs both winners and losers in the same group.

Group, first one with enough games: exact lane matchup → player's champion against the opponent's Data Dragon class tag (Assassin, Mage, Fighter, Tank, Marksman, Support) → player's champion in the role.

Compared, winners vs losers in that group: CS and gold at 10, deaths before 10, first-item and boots minute, kill participation, wards; keystone rune, summoner spells, first completed item, first ability maxed (from `SKILL_LEVEL_UP` events), boots type.

A lesson fires (**PROPOSED** thresholds) when winners and losers differ (numeric: medians differ by at least a quarter of that group's interquartile range, with ≥ 30 games on each side; choice: share differs by ≥ 15 percentage points) **and** the player's game sits on the losers' side. Text describes what winners above the player's rank usually did, with group and n; it never says the behaviour caused the win. New brief section **H**.

Rough sparsity (an inference, not measured): Diamond + Master+ in a 3-patch window is about 3,750 matches (5,000 per patch ÷ 8 groups × 2 groups × 3 patches), about 18,750 lane pairs; spread over a few thousand distinct champion pairs that is a handful of games per exact matchup, so most lessons will come from the second or third group. `build_tables.py` must report how many lessons came from each group level.

### 3.5 Per-patch workflow (`update_patch.py`, Windows)

1. Collect about 5,000 matches of the new patch, 625 per rank group: `collector/collect.py --patch 16.21 --target 5000` (new `--patch` filter keeps only that patch's games). About 4.2 h at the observed 20 matches/min (`V-CALC`: 5,000 ÷ 20 = 250 min).
2. Fetch Data Dragon and CommunityDragon data for the new and previous patch; diff (§3.3); write the draft `changes/<patch>.json` and list items that disappeared.
3. Validate `overrides/<patch>.json`: a reference to an item id that no longer exists is an error.
4. Build the tables for the new window (§3.2, §3.4, §4.2).
5. Write `PATCH_REPORT.md`. The owner reviews changes and overrides, then commits `changes/`, `overrides/` and `tables/`.

A match whose patch has no table yet uses the newest window and the report says "based on patches X–Y".

## 4. Part 2: champion picks

### 4.1 Output

A new report section and brief section **P** with three entries, worded "next time against a similar team, consider…" ("you should have picked", "would have won" and "guaranteed" join the banned list):
1. **Best pick** for the role: highest score among all candidates; labelled "also in your pool" when it is.
2. **Two pool picks**: the two highest-scoring pool champions other than the best pick, each with mastery level and points.

If the player's own champion scored highest, the section says so. With fewer than 2 eligible pool champions it shows what exists and says the pool is small.

### 4.2 Data (`meta.json`, same build)

Per champion and role: games, wins, share of the role's games. Per (champion in role, enemy champion anywhere on the enemy team): games, wins. Per lane matchup: games, wins. Changed champions follow §3.3 step 4.

### 4.3 Scoring

- Candidate: champion with ≥ 100 games in the role in the window (**PROPOSED**; Lolalytics uses a 100-game minimum on counter pages, `V-COM`).
- Base: role win rate shrunk toward the role average with a beta prior fitted on all champions in the role (empirical Bayes).
- Enemy adjustment: for each of the 5 enemy champions faced, the shrunk log-odds difference between the candidate's win rate with that enemy present and its base; adjustments are summed. Summing ignores interactions between enemies (a simplification, stated in the thesis).
- Output per candidate: estimated win rate, a range (bootstrap over games, **PROPOSED**), and the n behind each part.

### 4.4 Pool

From one mastery call plus the player's recent ranked games: a champion is in the pool for the role if it has ≥ 20,000 mastery points **or** ≥ 2 of the player's last 20 ranked games in that role (**PROPOSED**), **and** its share of the role in `meta.json` is at least 5% of its own games (so an ARAM-only or off-role champion is not offered). Ties break on mastery points.

Pool picks need a Riot key and the player's own account. Saved dataset games get the best pick only; mastery of other players is not fetched. Measuring how much mastery should weigh (fetch mastery for a sample of about 5,000 dataset player-games, about 1.7 h of API calls at 0.8 calls/s, `V-CALC`) is deferred; until then mastery only defines the pool and breaks ties.

## 5. Part 3: fine-tuning by self-distillation

Starts only after Parts 1 and 2 are merged and the brief carries a `brief_version`.

**Split:** train on patches 16.14–16.18 (11,355 matches), test on 16.19–16.20 (8,645) and on newly collected patches as a second test. Players (puuid) who appear in test matches are removed from training. Briefs contain no identifiers.

**Data generation (`demo/finetune/gen_data.py`, Windows, Ollama + stock Qwen3-8B):** about 3,000 (match, player) pairs sampled across roles and rank groups; the stock model writes until the gate passes or the retry budget ends; keep one passing report per brief, deduplicated; store failed attempts as well (for a possible later preference step). Training input = the first-try prompt (system + brief, no retry feedback); target = the passing JSON. Time (`V-CALC`): 3,000 × about 15 s ≈ 12.5 h.

**Training order (D-016):**
1. **Qwen3-8B, QLoRA, owner's RTX 3070.** Measured sequences are ≤ 1,893 tokens today; Parts 1–2 add sections H and P and baseline numbers, so the final length must be re-measured before training (estimate 2,100–2,400 tokens, an inference). That is below Unsloth's 2,972-token result for an 8B model on a full 8 GB card, but only about 6.4 GB is free on this PC (S-035), so a short test run decides. Settings to stay inside memory: batch 1 with gradient accumulation, LoRA rank 16, gradient checkpointing, `max_seq_length` 2,560, other GPU programs closed. Unsloth runs natively on Windows (`V-WEB`). Installing it is a download and needs the owner's go-ahead.
2. **Qwen3-4B, QLoRA, same PC.**
3. **Qwen3-8B on a free cloud GPU** (Kaggle T4 16 GB, about 30 h/week quota per third-party pages, 12 h sessions, `V-COM`; Colab free sessions at most 12 h, `V-WEB`). Save checkpoints and resume across sessions.

Settings: 1–3 epochs, learning rate 2e-4, completions-only loss, stop and re-check if training loss drops below 0.2. One round only, starting from the base model.

**Export:** merge, convert to GGUF (q4_k_m), `ollama create` with the Qwen3 chat template and thinking disabled, same as the stock runs (`think: false`). The app's model list gains the tuned models; the flow is unchanged: rules build the brief, the model writes, the gate checks, up to 2 retries, then the templated fallback.

**Evaluation (frozen before any training):**
- 300 seeded test briefs; same gate version, prompt, decoding, quantisation and hardware for every model.
- Primary: first-try gate pass rate, stock vs each tuned model, McNemar test on the paired results, Wilson 95% intervals.
- Secondary: pass after retries, numbers verified, unsupported names, median and p95 time including retries, output tokens.
- Gate-gaming checks: numbers per report, coverage, length, distinct-n.
- Human check: 50 paired reports rated blind.
- Extra baseline: stock Qwen3-8B with a few worked examples in the prompt; if it closes the gap, tuning is not worth deploying.
- Keep a tuned model only if (**PROPOSED**): first-try pass rate is significantly higher, numbers verified ≥ 98%, and the human rating does not drop.

The player-experience study (O5) uses one fixed model throughout.

## 6. Rejected alternatives

| Alternative | Why not |
|---|---|
| Train the LLM on raw match JSON | No coaching text in the data; it would learn match structure, not coaching (S-035 §7). |
| Stronger hosted teacher (e.g. Gemma 4 31B on OpenRouter) | Owner chose self-distillation; free-tier daily caps unverified (`V-COM`); provider terms on training other models need checking. Remains an option if prose quality is judged too weak. |
| Preference training (DPO) on pass/fail pairs now | More complex; kept for later, failed attempts are stored for it. |
| Ollama `ADAPTER` with a Qwen LoRA | Not listed as supported in Ollama's v0.9.0 docs; current docs have no ADAPTER section. |
| 20,000 matches per patch | About 17 h of collection every patch; owner chose the rolling window. |
| No new collection | Statistics age every patch; owner rejected. |
| Detect balance changes from Data Dragon alone | Caught 5 of 16 changed champions in 26.20. |
| Fetch official patch notes automatically | ToS item 11 coverage unclear; the owner saves the page by hand instead. |
| Hand-written rules file without data | Owner chose automatic baselines plus overrides. |
| Learn only from Diamond+/Master+, or only from the next band up | Fewer games per matchup; owner chose all ranks above. |
| One "best pick" only, or picks ranked purely by win rate | Owner asked for 1 best + 2 pool; a single pick fits Riot's "multiple choices" wording worse (our reading). |

## 7. Costs accepted

- About 4.2 h of collection and 1.7 h of table building per patch on the owner's PC, plus a manual review of `changes/` and `overrides/`.
- About 12.5 h of report generation before training, plus training time (unmeasured).
- Lessons and matchup adjustments rest on few games for rare matchups; reports show n and fall back to broader groups.
- Self-distillation cannot write better than the stock model; the measured gain is reliability and speed only.

## 8. Open

- Whether Qwen3-8B QLoRA fits in the PC's free 6.4 GB at the final sequence length (test run).
- Final brief length after Parts 1–2.
- Which queues earn mastery points; how much mastery should weigh (deferred measurement, §4.4).
- Whether CommunityDragon keeps the same file layout across patches (it is community-run).
- All **PROPOSED** thresholds: percentile cut-offs, n ≥ 100, lesson thresholds, pool thresholds, the keep-the-tuned-model rule.
- Whether Riot reads post-match champion suggestions as acceptable "multiple choices" (our reading, not a Riot ruling).

## 9. Tests

- Rulebook: fallback ladder picks the right group; tables contain no identifier fields; override validation rejects removed items; CommunityDragon/Data Dragon diff on two saved snapshots (16.19 vs 16.20, expect the 16 champions of the 26.20 notes); patch fallback labelling.
- Lessons: fires only when winners and losers differ and the player is on the losers' side; respects n thresholds.
- Picks: shrinkage on a toy table; scoring order; pool selection (mastery-only, games-only, off-role champion excluded); empty pool; own champion already best; champion with no data.
- Gate: existing 14 tests plus new banned phrases and sections H and P.
- Re-run the 1,500-match stress test on Windows after Parts 1 and 2.
