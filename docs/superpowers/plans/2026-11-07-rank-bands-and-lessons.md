# Rank Bands and Higher-Rank Lessons: Implementation Plan (Plan 2 of 5)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Give the post-match coach (1) baselines that compare a player with the same champion and role **at a similar rank** (rank bands, with a fallback ladder), and (2) a new brief section **H, "lessons from higher ranks"**: what winners in games above the player's rank usually did differently from losers, in the same matchup group, when the player's game sits on the losers' side.

**Architecture:** Pure rank logic (`rankbands.py`) → aggregate tables built offline from Dataset v1 (`rankbaselines.py` for baselines, `lessonrows.py` + `lessontable.py` for lessons) → runtime lookups (`baseline_lookup.py`, `lessons.py`) → the existing rule engine adds lesson insights → `coach.make_brief` puts them in section H (at most 2) → the existing gate checks numbers, names (now including runes, summoner spells, boots and Q/W/E) and tone (no causal wording in H). Tables are built only from the **table set** of Dataset v1 (a fixed hash split by match id); all briefs for training and testing come from the **brief set**, so no brief is compared with statistics that contain its own match.

**Tech Stack:** Python 3.13, standard library plus pandas (already used by `demo/baselines.py`), Riot Data Dragon JSON (cached in the git-ignored `demo/ddragon/`). Tests are scripts in the repo's own style (`vision/testkit.py`, `testkit.run(globals())`). No model, no Ollama, no GPU anywhere in this plan.

**Spec:** `docs/superpowers/specs/2026-11-07-finetuned-coach-fight-notes-design.md` section 3, row 2 (rank bands; lessons from higher ranks), and section 3's brief-length rule; the design details come from `docs/superpowers/specs/2026-10-20-rulebook-picks-finetune-design.md` sections 3.2 and 3.4 (thresholds marked PROPOSED there are kept as the defaults here).

**What was run while writing this plan (2026-11-07, `V-OBS`, in a scratch copy outside the repo, never in the repo):**
- Every code block below was run as written. New tests: `test_rankbands` 8/8, `test_rankbaselines` 7/7, `test_lessons` 10/10, `test_coach_lessons` 9/9, `test_engine_rank` 3/3. Existing tests against the edited `coach.py`/`engine.py`: `test_coach` 14/14, `test_coach_loop` 3/3, `test_fightfacts` 17/17, `test_fightrules` 14/14, `test_fightnote` 23/23, `test_fight_eval` 10/10.
- Real data, scratch output only: lesson-row extraction over the **whole table set** (15,154 matches → 151,531 rows, 0 errors, 259 s with 4 workers; a 400-match timing slice took 6 s); the band baseline table from the existing private `dataset/baselines/player_metrics.csv` (8 s); the lesson table (10 s); the brief-length measurement on 200 brief-set players (14 s). The numbers quoted in Tasks 5–7 are from those runs.
- **Not run:** anything in the repo (no file was created or changed except this plan), any commit of tables, any model or Ollama call (a GPU evaluation was running), the CLAUDE.md update. Task 5 repeats the builds inside the repo; the expected numbers are given so a difference is visible.

**Ground rules (from `CLAUDE.md`):** never present a planned thing as a result; label our own choices PROPOSED; never commit `.riot_key`, `dataset/`, clips, frames or anything with Riot IDs or PUUIDs (only aggregate tables are committed); every number in the thesis needs its source.

**Commit trailer:** every commit in this plan ends with `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>` (second `-m` argument).

**Line endings:** `demo/engine.py` has CRLF line endings on disk. Make the edits in Tasks 2 and 4 with the Edit tool (it keeps the file's line endings) or by copying a tested file; do not use `sed` or a script that rewrites line endings.

---

## Decisions taken in this plan (all PROPOSED, owner may change)

| # | Decision | Why |
|---|---|---|
| P2-1 | **Leakage rule: hash split by match id.** `sha1(match_id) % 4 == 0` → brief set (4,846 matches), else table set (15,154). Tables use only the table set; Plan 4 draws training briefs and the 300-brief test set only from the brief set. | Measured: the patch split (tables 16.14–16.18, briefs 16.19–16.20) leaves only **385 Master+ matches** in the table patches (Master+ games sit mostly in 16.19–16.20), so Diamond and Master+ players, whose lessons can only come from Master+ games, would get almost none; with the hash split the table set keeps 18,759 Master+ player rows and every group about 600 brief matches. Cost: tables mix patches 16.14–16.20 (the spec's per-patch window is a later plan). |
| P2-2 | **Rank group = the match's group** (`matches.grp`) for every participant. | Exact for the sampled player; for the other nine it is a proxy: 84% same group, 99% within one group (CLAUDE.md S-043). Bands merge 2–3 groups, so the error is smaller there than for lesson sources. |
| P2-3 | Bands as in the S-040 spec: Iron–Silver, Gold–Emerald, Diamond and above. Ladder thresholds n ≥ 100. When the band is unknown the old behaviour stays (champion × role at n ≥ 40, then role). | Measured on the table set: rows per band 56,915 / 56,837 / 37,779; 477 champion × role × band groups reach n ≥ 100 (83% of player rows covered at level 1). |
| P2-4 | Lesson thresholds exactly as the S-040 spec (≥ 30 winners and losers, ¼ IQR, 15 points). Lesson window = all table-set patches (not "up to 6 patches minus changed champions": buff/nerf tracking is Plan 3). | They fire often enough (Task 6: 118 of 200 brief players got at least one lesson), so no change is proposed. |
| P2-5 | "Player on the losers' side": numeric = strictly closer to the losers' median than to the winners'; choice = the player's option is seen in the group and has a losers' share ≥ winners' share. A lesson group is the **first** level with enough games, even if nothing fires there (spec 3.4). | Our reading of the spec's wording. |
| P2-6 | At most 2 lessons per brief (largest standardised difference first). Rune, summoner-spell, boots and Q/W/E names are added to the gate's vocabulary via `Vocab(..., extra=ddnames.vocab_extra(...))`. Causal wording is banned in section H only. | Prompt budget (Task 6: +58 tokens median, +124 max); the gate must see every name a lesson may quote. |

---

## File structure

| File | Create or modify | Responsibility |
|---|---|---|
| `demo/rankbands.py` | create | Groups, bands, lesson source, hash split, ladder helper, identifier guard (pure) |
| `demo/test_rankbands.py` | create | Tests for the above |
| `demo/rankbaselines.py` | create | Builds `demo/rulebook/tables/v1/baselines.json` from the private per-player CSV (table set) |
| `demo/baseline_lookup.py` | modify (replace) | Rank-band ladder; same keys as before plus `level`, `band` |
| `demo/test_rankbaselines.py` | create | Builder + ladder tests on synthetic rows |
| `demo/ddnames.py` | create | Data Dragon names: keystones, summoner spells, champion classes, boots; extra gate vocabulary |
| `demo/fixture_lessons.py` | create | Synthetic match, names and item data for the lesson tests |
| `demo/lessonrows.py` | create | Lesson measures per player; extraction over Dataset v1 → private CSV |
| `demo/lessontable.py` | create | Winners vs losers tables → `demo/rulebook/tables/v1/lessons.json` |
| `demo/lessons.py` | create | Lookup for one player, lesson insights (templates) |
| `demo/test_lessons.py` | create | Tests for the three modules above |
| `demo/coach.py` | modify (8 small edits) | Section H in schema, prompt, brief, gate; `Vocab(extra=...)` |
| `demo/engine.py` | modify (3 small edits) | Lesson insights in `rules`; `build_entry(..., rank_group, names)` |
| `demo/test_coach_lessons.py` | create | Gate and brief tests for section H |
| `demo/test_engine_rank.py` | create | `build_entry` with and without a rank (saved demo game) |
| `demo/measure_brief_h.py` | create | Offline brief-length and lesson-firing measurement (no model) |
| `demo/rulebook/tables/v1/baselines.json`, `lessons.json` | create (generated, committed) | Aggregate tables only |
| `dataset/rulebook/lesson_rows.csv` | create (generated, private, git-ignored) | One row per player with match id |
| `CLAUDE.md` | modify | S-043 results (Task 7) |

All commands run from the repo root `c:\Users\Bedon\Desktop\bachproj` (Git Bash).

---

### Task 0: Preflight

**Files:** none changed.

- [ ] **Step 1: Confirm the branch and that the existing tests pass**

Run: `git branch --show-current`
Expected: `fight-notes-week`
Run: `python demo/test_coach.py | tail -1` and `python demo/test_coach_loop.py | tail -1`
Expected: `14/14 tests passed` and `3/3 tests passed`.

- [ ] **Step 2: Confirm the private inputs exist (they are git-ignored)**

Run: `ls -la dataset/baselines/player_metrics.csv dataset/state.db`
Expected: both exist (the CSV is about 21 MB, written by `python demo/baselines.py` on 2026-10-20). If the CSV is missing, regenerate it with `python demo/baselines.py` (heavy: 10 workers, 10–20 min; do not run it while another heavy job is on the CPU).

- [ ] **Step 3: Confirm nothing is using the tables folder yet**

Run: `git check-ignore -v demo/rulebook/tables/v1/x.json || echo not-ignored`
Expected: `not-ignored` (the tables must be committable).

---

### Task 1: Rank groups, bands and the leakage split

**Files:**
- Create: `demo/test_rankbands.py`, `demo/rankbands.py`

- [ ] **Step 1: Write the failing test**

**File: demo/test_rankbands.py**
```python
"""Tests for rankbands.py (pure logic: bands, lesson source, leakage split, ladder, identifier guard)."""
import pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import rankbands, testkit


def test_every_group_has_a_band_and_the_bands_are_the_spec_ones():
    assert {rankbands.band_of(g) for g in rankbands.GROUPS} == {"iron_silver", "gold_emerald", "diamond_plus"}
    assert rankbands.band_of("SILVER") == "iron_silver" and rankbands.band_of("GOLD") == "gold_emerald"
    assert rankbands.band_of("MASTER_PLUS") == "diamond_plus" and rankbands.band_of("UNRANKED") is None


def test_band_labels_have_no_digits_so_rule_templates_stay_digit_free():
    assert not any(ch.isdigit() for label in rankbands.BAND_LABEL.values() for ch in label)


def test_league_tiers_map_to_groups():
    assert rankbands.tier_to_group("GRANDMASTER") == "MASTER_PLUS" and rankbands.tier_to_group("challenger") == "MASTER_PLUS"
    assert rankbands.tier_to_group("EMERALD") == "EMERALD" and rankbands.tier_to_group("") is None and rankbands.tier_to_group(None) is None


def test_lesson_source_is_the_next_group_up_and_master_plus_stays_master_plus():
    assert rankbands.lesson_source("IRON") == "BRONZE"
    assert rankbands.lesson_source("DIAMOND") == "MASTER_PLUS"
    assert rankbands.lesson_source("MASTER_PLUS") == "MASTER_PLUS"
    assert rankbands.lesson_source(None) is None
    assert rankbands.groups_from("DIAMOND") == ["DIAMOND", "MASTER_PLUS"]


def test_split_is_deterministic_and_about_one_quarter_brief():
    ids = [f"EUW1_{7000000000 + i}" for i in range(4000)]
    first = [rankbands.split_of(m) for m in ids]
    assert first == [rankbands.split_of(m) for m in ids]
    share = first.count("brief") / len(first)
    assert 0.22 < share < 0.28, share


def test_ladder_takes_the_first_group_that_is_big_enough():
    big, small = {"n": 150}, {"n": 60}
    enough = lambda g: g["n"] >= 100
    assert rankbands.first_enough([(1, "a", small), (2, "b", None), (3, "c", big)], enough) == (3, "c", big)
    assert rankbands.first_enough([(1, "a", small)], enough) is None


def test_set_rank_stores_group_and_band_and_ignores_unknown():
    f = {"player": {}}
    rankbands.set_rank(f, "PLATINUM")
    assert f["player"] == {"rank_group": "PLATINUM", "rank_band": "gold_emerald"}
    g = {"player": {}}
    rankbands.set_rank(g, None)
    rankbands.set_rank(g, "UNRANKED")
    assert g["player"] == {}


def test_identifier_fields_are_refused_anywhere_in_a_table():
    rankbands.assert_clean({"tables": {"GOLD": {"1": {"Ahri|MIDDLE|Zed": {"m": {"spells": {"best": "Flash and Ignite"}}}}}}})
    for bad in ({"puuid": "x"}, {"a": [{"riotIdGameName": "x"}]}, {"a": {"b": {"summonerName": "x"}}}, {"RiotIdTagline": 1}):
        try:
            rankbands.assert_clean(bad)
        except ValueError:
            continue
        raise AssertionError(f"not refused: {bad}")


testkit.run(globals())
```

- [ ] **Step 2: Run it to verify it fails**

Run: `python demo/test_rankbands.py`
Expected: `ModuleNotFoundError: No module named 'rankbands'`.

- [ ] **Step 3: Write the module**

**File: demo/rankbands.py**
```python
"""Rank groups, rank bands, the comparison ladder and the leakage split (pure logic, no files, no network).

Dataset v1 labels every match with the rank group of the ONE player it was sampled from (dataset/state.db, matches.grp). For the other
nine players that label is a proxy: where their rank is known, 84% are in the same group and 99% within one group (CLAUDE.md S-043).
Every threshold here is PROPOSED (our choice, S-040 spec 3.2 and 3.4), not a finding.
"""
import hashlib, re

GROUPS = ["IRON", "BRONZE", "SILVER", "GOLD", "PLATINUM", "EMERALD", "DIAMOND", "MASTER_PLUS"]
BAND_OF = {"IRON": "iron_silver", "BRONZE": "iron_silver", "SILVER": "iron_silver",
           "GOLD": "gold_emerald", "PLATINUM": "gold_emerald", "EMERALD": "gold_emerald",
           "DIAMOND": "diamond_plus", "MASTER_PLUS": "diamond_plus"}
BAND_LABEL = {"iron_silver": "Iron to Silver", "gold_emerald": "Gold to Emerald", "diamond_plus": "Diamond and above"}
GROUP_LABEL = {"IRON": "Iron", "BRONZE": "Bronze", "SILVER": "Silver", "GOLD": "Gold", "PLATINUM": "Platinum", "EMERALD": "Emerald",
               "DIAMOND": "Diamond", "MASTER_PLUS": "Master"}
PARAMS = {  # all PROPOSED
    "ladder_min_n": 100,      # first comparison group with at least this many players (S-040 spec 3.2)
    "lesson_min_side": 30,    # winners and losers needed on EACH side of a lesson group (S-040 spec 3.4)
    "lesson_iqr_frac": 0.25,  # numeric lesson: medians differ by at least this share of the group's interquartile range
    "lesson_choice_pp": 15,   # choice lesson: share differs by at least this many percentage points
    "max_lessons": 2,         # brief section H holds at most this many findings
    "brief_split_mod": 4,     # leakage split: a match is in the BRIEF set when sha1(match id) % 4 == 0, else in the TABLE set
}
FORBIDDEN = re.compile(r"^(puuid|riotid.*|summoner.*)$", re.I)


def band_of(grp):
    return BAND_OF.get(grp)


def tier_to_group(tier):
    """league-v4 tier ('GOLD', 'GRANDMASTER', ...) -> our rank group; None for unknown or unranked."""
    t = (tier or "").upper()
    if t in ("MASTER", "GRANDMASTER", "CHALLENGER"):
        return "MASTER_PLUS"
    return t if t in GROUPS else None


def lesson_source(grp):
    """Lessons for a player in grp come from games of every group ABOVE grp; Master+ players are compared with Master+.
    Returns the lowest source group (the table key), or None for an unknown group."""
    if grp not in GROUPS:
        return None
    return GROUPS[min(GROUPS.index(grp) + 1, len(GROUPS) - 1)]


def groups_from(start):
    """All groups at or above start (the games a lesson table keyed by start was built from)."""
    return GROUPS[GROUPS.index(start):]


def split_of(match_id, mod=None):
    """'brief' or 'table'. Tables are built only from the table set; briefs (training data and the 300-brief test) come only from the
    brief set, so no brief is ever compared with statistics that contain its own match."""
    mod = mod or PARAMS["brief_split_mod"]
    return "brief" if int(hashlib.sha1(match_id.encode()).hexdigest(), 16) % mod == 0 else "table"


def first_enough(candidates, enough):
    """Ladder: candidates = [(level, label, group or None), ...] in order; returns the first (level, label, group) whose group passes
    enough(group), else None."""
    for level, label, group in candidates:
        if group is not None and enough(group):
            return level, label, group
    return None


def set_rank(f, grp):
    """Store the player's rank on the facts. grp may be None (unknown): then nothing is stored and lookups fall back as before."""
    if grp in GROUPS:
        f["player"]["rank_group"] = grp
        f["player"]["rank_band"] = BAND_OF[grp]
    return f


def assert_clean(obj, path="table"):
    """Raise ValueError if any dict key anywhere in obj looks like a player identifier (puuid, riotId*, summoner*)."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if FORBIDDEN.match(str(k)):
                raise ValueError(f"identifier field {k!r} at {path}: tables hold aggregates only")
            assert_clean(v, f"{path}.{k}")
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            assert_clean(v, f"{path}[{i}]")
    return obj
```

- [ ] **Step 4: Run the test**

Run: `python demo/test_rankbands.py`
Expected: `8/8 tests passed`.

- [ ] **Step 5: Commit**

```bash
git add demo/rankbands.py demo/test_rankbands.py
git commit -m "rank bands: groups, bands, lesson source, hash leakage split, identifier guard" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
```

---

### Task 2: Rank-band baseline table and the lookup ladder

**Files:**
- Create: `demo/test_rankbaselines.py`, `demo/rankbaselines.py`
- Modify (replace whole file): `demo/baseline_lookup.py`

The rules in `demo/engine.py` read `baseline.scope`, `baseline.cs10.median`, `.pct_below`, `.pct_above`, `.n`, `baseline.no_boots_pct`, `baseline.enemy_heal.*` and so on. The new lookup returns exactly the old keys plus `level` and `band`, so `engine.py` needs no change for Task 2. **Behaviour change to note:** once `demo/rulebook/tables/v1/baselines.json` exists, the lookup reads it instead of `demo/baselines.json` even when the band is unknown; its champion × role numbers are then from the table set (15,154 matches) instead of all 20,000 (the leakage rule P2-1).

- [ ] **Step 1: Write the failing test**

**File: demo/test_rankbaselines.py**
```python
"""Tests for rankbaselines.py (table builder) and the rank-band ladder in baseline_lookup.py. Synthetic rows, temporary files, no dataset."""
import pathlib, sys, tempfile
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import pandas as pd
import baseline_lookup, baselines, rankbaselines, rankbands, testkit

OLD_KEYS = {"scope", "fallback", "n", "sample_matches", "win_rate_pct", "no_boots_pct", "cs10", "first_item", "boots", "comp15", "comp20",
            "resist", "control_wards", "enemy_heal"}


def rows(champion, role, grp, n, cs10, start=0):
    """n player rows with every column baselines.summarise needs; cs10 is constant so medians are easy to check."""
    out = []
    for i in range(n):
        r = {"match": f"M{grp}{champion}{start + i}", "grp": grp, "patch": "16.18", "champion": champion, "role": role, "win": i % 2,
             "enemy_top_heal": 10000 + i, "has_grievous": 0, "boots_min": 8.0, "first_item_min": 12.0}
        for m in baselines.METRICS:
            r.setdefault(m, 10.0)
        r["cs10"] = cs10
        out.append(r)
    return out


def table():
    df = pd.DataFrame(rows("Ahri", "MIDDLE", "GOLD", 120, 80) + rows("Ahri", "MIDDLE", "IRON", 60, 50) + rows("Lux", "MIDDLE", "IRON", 130, 40)
                      + rows("Lux", "MIDDLE", "GOLD", 30, 60))
    df["band"] = df["grp"].map(rankbands.band_of)
    return rankbaselines.build(df)


def facts(champion, band=None):
    p = {"champion": champion, "role": "MIDDLE", "control_wards": 2}
    if band:
        p["rank_band"] = band
    return {"player": p, "lane": {"cs_at_10_me": 60},
            "items": {"me": {"first_item_min": 12.0, "boots_min": 8.0, "completed_by_15": 1, "completed_by_20": 2},
                      "resist": {"dominant_type": "physical", "armor_end": 10, "mr_end": 10, "enemy_top_heal": 9000}}}


def use_table(res):
    d = tempfile.mkdtemp()
    p = pathlib.Path(d) / "baselines.json"
    rankbaselines.write(res, p)
    baseline_lookup.use(p)


def test_band_groups_need_100_players_and_champion_role_keeps_the_old_40():
    res = table()
    assert set(res["champ_role_band"]) == {"Ahri|MIDDLE|gold_emerald", "Lux|MIDDLE|iron_silver"}
    assert set(res["champ_role"]) == {"Ahri|MIDDLE", "Lux|MIDDLE"} and res["champ_role"]["Ahri|MIDDLE"]["n"] == 180
    assert set(res["role_band"]) == {"MIDDLE|gold_emerald", "MIDDLE|iron_silver"}
    assert res["meta"]["rows_per_band"] == {"gold_emerald": 150, "iron_silver": 190}


def test_band_known_uses_champion_role_band_first_and_names_the_band():
    use_table(table())
    b = baseline_lookup.context(facts("Ahri", "gold_emerald"))
    assert b["level"] == 1 and b["scope"] == "Ahri players in mid at Gold to Emerald rank" and b["band"] == "gold_emerald"
    assert b["cs10"]["median"] == 80 and b["n"] == 120 and b["fallback"] is False


def test_band_known_but_thin_falls_back_to_champion_role_then_role_band():
    use_table(table())
    b = baseline_lookup.context(facts("Ahri", "iron_silver"))  # Ahri at Iron-Silver has only 60 rows -> all-rank Ahri (180)
    assert b["level"] == 2 and b["scope"] == "Ahri players in mid" and b["band"] is None
    c = baseline_lookup.context(facts("Lux", "gold_emerald"))  # Lux Gold-Emerald 30 rows; Lux all ranks 160 -> level 2
    assert c["level"] == 2
    d = baseline_lookup.context(facts("Zed", "gold_emerald"))  # no Zed rows -> role x band
    assert d["level"] == 3 and d["scope"] == "mid players at Gold to Emerald rank" and d["fallback"] is True


def test_band_unknown_behaves_as_before_and_keeps_every_old_key():
    use_table(table())
    b = baseline_lookup.context(facts("Ahri"))
    assert b["scope"] == "Ahri players in mid" and b["fallback"] is False and b["level"] == 2
    assert OLD_KEYS <= set(b) and set(b) - OLD_KEYS == {"level", "band"}
    z = baseline_lookup.context(facts("Zed"))
    assert z["scope"] == "mid players" and z["fallback"] is True and z["level"] == 4


def test_old_pooled_table_without_band_sections_still_works_with_a_band():
    res = table()
    for k in ("champ_role_band", "role_band"):
        del res[k]
    use_table(res)
    b = baseline_lookup.context(facts("Ahri", "gold_emerald"))
    assert b["level"] == 2 and b["scope"] == "Ahri players in mid"


def test_table_rows_keeps_only_the_table_set():
    ids = [f"EUW1_{7100000000 + i}" for i in range(400)]
    df = pd.DataFrame({"match": ids, "grp": "GOLD"})
    kept = rankbaselines.table_rows(df)
    assert all(rankbands.split_of(m) == "table" for m in kept["match"]) and 0 < len(kept) < len(df)
    assert set(kept["band"]) == {"gold_emerald"}


def test_writer_refuses_identifier_fields():
    res = table()
    res["champ_role"]["Ahri|MIDDLE"]["puuid"] = "x"
    try:
        rankbaselines.write(res, pathlib.Path(tempfile.mkdtemp()) / "b.json")
    except ValueError:
        return
    raise AssertionError("identifier field was written")


testkit.run(globals())
```

- [ ] **Step 2: Run it to verify it fails**

Run: `python demo/test_rankbaselines.py`
Expected: `ModuleNotFoundError: No module named 'rankbaselines'`.

- [ ] **Step 3: Write the builder**

**File: demo/rankbaselines.py**
```python
"""Rank-band baselines: what is typical for a champion in a role, per rank band, from Dataset v1's TABLE set only (rankbands.split_of).

Input  dataset/baselines/player_metrics.csv (private; one row per player, written by baselines.py --extract; has match id, grp, patch)
Output demo/rulebook/tables/v1/baselines.json (aggregates only; committed). Same format as demo/baselines.json plus two sections:
  champ_role       champion x role, all ranks, n >= baselines.MIN_N (40), as before (used when the player's band is unknown)
  role             role, all ranks
  champ_role_band  champion x role x band, only groups with n >= PARAMS['ladder_min_n'] (100, PROPOSED)
  role_band        role x band
Usage: python demo/rankbaselines.py [--csv PATH] [--out PATH]
"""
import argparse, json, pathlib
import pandas as pd
import baselines, rankbands

HERE = pathlib.Path(__file__).parent
CSV = HERE.parent / "dataset" / "baselines" / "player_metrics.csv"
OUT = HERE / "rulebook" / "tables" / "v1" / "baselines.json"


def table_rows(df):
    """Only matches of the table set; adds the band column."""
    keep = df["match"].map(lambda m: rankbands.split_of(m) == "table")
    out = df[keep].copy()
    out["band"] = out["grp"].map(rankbands.band_of)
    return out


def build(df):
    """df: player rows of the table set with a 'band' column. Returns the table dict (aggregates only)."""
    min_band = rankbands.PARAMS["ladder_min_n"]
    res = {"meta": {"matches": int(df["match"].nunique()), "player_rows": int(len(df)), "grid_percentiles": baselines.GRID,
                    "min_n": baselines.MIN_N, "min_n_band": min_band, "patches": sorted(str(p) for p in df["patch"].unique()),
                    "split": "table set: sha1(match id) % 4 != 0", "bands": rankbands.BAND_LABEL,
                    "rows_per_band": {b: int(n) for b, n in df["band"].value_counts().items()},
                    "source": "Dataset v1, EUW ranked solo/duo; band = rank group of the sampled player (proxy for the other nine)"},
           "champ_role": {}, "role": {}, "champ_role_band": {}, "role_band": {}}
    for (c, r), g in df.groupby(["champion", "role"]):
        if len(g) >= baselines.MIN_N:
            res["champ_role"][f"{c}|{r}"] = baselines.summarise(g)
    for r, g in df.groupby("role"):
        res["role"][r] = baselines.summarise(g)
    for (c, r, b), g in df.groupby(["champion", "role", "band"]):
        if len(g) >= min_band:
            res["champ_role_band"][f"{c}|{r}|{b}"] = baselines.summarise(g)
    for (r, b), g in df.groupby(["role", "band"]):
        res["role_band"][f"{r}|{b}"] = baselines.summarise(g)
    res["global"] = {"enemy_top_heal_q": baselines.grid(df["enemy_top_heal"]), "grievous_share_pct": round(float(100 * df["has_grievous"].mean()), 1)}
    return rankbands.assert_clean(res)


def write(res, out):
    rankbands.assert_clean(res)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, separators=(",", ":")), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=str(CSV))
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    df = table_rows(pd.read_csv(a.csv, dtype={"patch": str}))
    res = build(df)
    write(res, pathlib.Path(a.out))
    m = res["meta"]
    print(f"table set: {m['matches']} matches, {m['player_rows']} player rows; rows per band {m['rows_per_band']}")
    print(f"champion x role (n >= {baselines.MIN_N}): {len(res['champ_role'])}; champion x role x band (n >= {m['min_n_band']}): "
          f"{len(res['champ_role_band'])}; role x band: {len(res['role_band'])}")
    print("wrote", a.out)


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Replace `demo/baseline_lookup.py` with the ladder version**

**File: demo/baseline_lookup.py**
```python
"""Look up what is typical for a champion in a role (Dataset v1 baselines).

context(facts) returns the numbers the data-driven rules need. Every number is a plain field so the report text can cite it.
Table: demo/rulebook/tables/v1/baselines.json (rankbaselines.py, rank bands, table set only) when it exists, else the older pooled
demo/baselines.json (baselines.py). Comparison group (PROPOSED ladder, S-040 spec 3.2):
  player's rank band known:   champion x role x band (n >= 100) -> champion x role (n >= 100) -> role x band -> role
  band unknown (as before):   champion x role (n >= MIN_N, 40) -> role
The returned keys are the same as before (scope, fallback, n, cs10, first_item, ...) plus level and band."""
import json, pathlib
import rankbands

HERE = pathlib.Path(__file__).parent
BAND_PATH = HERE / "rulebook" / "tables" / "v1" / "baselines.json"
POOLED_PATH = HERE / "baselines.json"
PATH = BAND_PATH if BAND_PATH.exists() else POOLED_PATH
ROLE_NAME = {"TOP": "top", "JUNGLE": "jungle", "MIDDLE": "mid", "BOTTOM": "bottom lane", "UTILITY": "support"}  # not "bot": the tone filter bans that word
_data = None


def use(path):
    """Switch the table (tests, or comparing the pooled and the band table)."""
    global PATH, _data
    PATH, _data = pathlib.Path(path), None


def data():
    global _data
    if _data is None:
        if not PATH.exists():
            raise FileNotFoundError(f"{PATH} is missing. Build it with: python demo/rankbaselines.py (or python demo/baselines.py)")
        _data = json.loads(PATH.read_text(encoding="utf-8"))
    return _data


def pct_below(q, v):
    """Share (0-100) of players whose value is lower than v, from the 21-point percentile grid (5% steps), ties counted half."""
    below = sum(1 for x in q if x < v)
    equal = sum(1 for x in q if x == v)
    return int(round(100 * (below + 0.5 * equal) / len(q) / 5.0) * 5)


def stat(group, metric, value):
    m = group.get(metric)
    if value is None or not m or not m["q"] or m["n"] < 30:
        return None
    q = m["q"]
    pb = pct_below(q, value)
    return {"value": round(value, 1) if isinstance(value, float) else value, "pct_below": pb, "pct_above": 100 - pb, "median": q[10], "p25": q[5], "p75": q[15], "n": m["n"]}


def choose_group(d, champ, role, band):
    """(level, scope text, group, fallback) or None. Levels: 1 champion+role+band, 2 champion+role, 3 role+band, 4 role."""
    rn = ROLE_NAME.get(role, role.lower())
    min_n = rankbands.PARAMS["ladder_min_n"]
    if band and "champ_role_band" in d:
        bl = rankbands.BAND_LABEL[band]
        hit = rankbands.first_enough([
            (1, f"{champ} players in {rn} at {bl} rank", d["champ_role_band"].get(f"{champ}|{role}|{band}")),
            (2, f"{champ} players in {rn}", d["champ_role"].get(f"{champ}|{role}")),
            (3, f"{rn} players at {bl} rank", d["role_band"].get(f"{role}|{band}")),
        ], lambda g: g["n"] >= min_n)
        if hit:
            return hit[0], hit[1], hit[2], hit[0] == 3
    g = d["champ_role"].get(f"{champ}|{role}")
    if g is not None:
        return 2, f"{champ} players in {rn}", g, False
    g = d["role"].get(role)
    return (4, f"{rn} players", g, True) if g is not None else None


def context(f):
    d = data()
    champ, role = f["player"]["champion"], f["player"]["role"]
    band = f["player"].get("rank_band")
    hit = choose_group(d, champ, role, band if band in rankbands.BAND_LABEL else None)
    if hit is None:
        return None
    level, scope, g, fallback = hit
    me, rs = f["items"]["me"], f["items"]["resist"]
    dom_physical = rs["dominant_type"] == "physical"
    out = {"scope": scope, "fallback": fallback, "level": level, "band": band if level in (1, 3) else None, "n": g["n"],
           "sample_matches": d["meta"]["matches"], "win_rate_pct": round(100 * g["win_rate"], 1), "no_boots_pct": g["no_boots_pct"],
           "cs10": stat(g, "cs10", f["lane"]["cs_at_10_me"]), "first_item": stat(g, "first_item_min", me["first_item_min"]),
           "boots": stat(g, "boots_min", me["boots_min"]), "comp15": stat(g, "comp15", me["completed_by_15"]), "comp20": stat(g, "comp20", me["completed_by_20"]),
           "resist": stat(g, "armor_end" if dom_physical else "mr_end", rs["armor_end"] if dom_physical else rs["mr_end"]),
           "control_wards": stat(g, "control_wards", f["player"]["control_wards"])}
    hq = d["global"]["enemy_top_heal_q"]  # the same for every champion: how much the enemy team's biggest healer healed, across all games
    out["enemy_heal"] = {"value": rs["enemy_top_heal"], "pct_below": pct_below(hq, rs["enemy_top_heal"]), "median": hq[10], "p75": hq[15]}
    return out
```

- [ ] **Step 5: Run the new tests and the old gate tests**

Run: `python demo/test_rankbaselines.py`
Expected: `7/7 tests passed`.
Run: `python demo/test_coach.py | tail -1`
Expected: `14/14 tests passed` (no band table exists yet, so the old `demo/baselines.json` is used; scope texts are unchanged).

- [ ] **Step 6: Commit**

```bash
git add demo/rankbaselines.py demo/baseline_lookup.py demo/test_rankbaselines.py
git commit -m "baselines: rank-band table builder (table set only) and the n>=100 ladder in the lookup" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
```

---

### Task 3: Lesson rows, lesson tables and the lookup

**Files:**
- Create: `demo/ddnames.py`, `demo/fixture_lessons.py`, `demo/lessonrows.py`, `demo/lessontable.py`, `demo/lessons.py`, `demo/test_lessons.py`

Data notes found while prototyping (`V-OBS`, Dataset v1): keystone = `perks.styles[0].selections[0].perk`; summoner spells = `summoner1Id`/`summoner2Id`; `SKILL_LEVEL_UP` events have `skillSlot` 1–4 and `levelUpType` (only `NORMAL` counted; some events carry `participantId` 0, which matches no player); wards counted only for SIGHT_WARD, CONTROL_WARD, YELLOW_TRINKET, BLUE_TRINKET (the Plan 1 ward fix; about half of `WARD_PLACED` events are `UNDEFINED` or mushrooms). Data Dragon 16.20.1 has 9 summoner spells with mode CLASSIC (Barrier, Cleanse, Ignite, Exhaust, Flash, Ghost, Heal, Smite, Teleport) and 16 keystones; champion classes = first tag (Fighter 50, Mage 35, Marksman 29, Tank 24, Support 18, Assassin 17 of 173).

- [ ] **Step 1: Write the Data Dragon helper and the test fixture**

**File: demo/ddnames.py**
```python
"""Names from Riot's Data Dragon for the lesson rows and lesson text: keystone runes, summoner spells, champion classes, boots.

Files are cached in demo/ddragon/ (git-ignored), like items.py and coach.champion_map do. Version 16.20.1 is the newest patch in Dataset v1.
Names, not ids, go into the lesson tables so a table is readable and the report can quote it directly."""
import json, pathlib, urllib.request

HERE = pathlib.Path(__file__).parent
CACHE = HERE / "ddragon"
VERSION = "16.20.1"
ABILITY = {1: "Q", 2: "W", 3: "E"}  # first ability maxed is one of the three basic abilities


def _load(kind, version):
    f = CACHE / f"{kind}_{version}.json"
    if not f.exists():
        CACHE.mkdir(exist_ok=True)
        url = f"https://ddragon.leagueoflegends.com/cdn/{version}/data/en_US/{kind}.json"
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "thesis-demo"}), timeout=30) as r:
            f.write_bytes(r.read())
    return json.loads(f.read_bytes().decode("utf-8"))


class Names:
    """keystone {rune id: name}, spell {summoner spell id: name}, champ_class {champion id as in match data: first Data Dragon tag}."""

    def __init__(self, keystone, spell, champ_class):
        self.keystone, self.spell, self.champ_class = keystone, spell, champ_class

    @classmethod
    def load(cls, version=VERSION):
        runes = _load("runesReforged", version)
        keystone = {r["id"]: r["name"] for tree in runes for r in tree["slots"][0]["runes"]}
        spell = {int(v["key"]): v["name"] for v in _load("summoner", version)["data"].values() if "CLASSIC" in v["modes"]}
        champ_class = {v["id"]: v["tags"][0] for v in _load("champion", version)["data"].values() if v.get("tags")}
        return cls(keystone, spell, champ_class)

    def spells(self, a, b):
        """A summoner-spell pair as one option, in a fixed (alphabetical) order: 'Flash and Ignite'."""
        x = sorted(self.spell.get(i, f"Spell {i}") for i in (a, b))
        return f"{x[0]} and {x[1]}"


def boots_names(items_db):
    """Upgraded boots names (not the basic Boots). items.item_names leaves boots out of the vocabulary, so the gate needs them here."""
    return sorted({v["name"] for i, v in items_db.items() if "Boots" in v["tags"] and i < 100000 and v["total"] >= 900})


def vocab_extra(names, items_db):
    """Extra names for coach.Vocab so the gate can see (and check) the names a lesson may quote."""
    return sorted(set(names.keystone.values()) | set(names.spell.values()) | set(boots_names(items_db)) | set(ABILITY.values()))
```

**File: demo/fixture_lessons.py**
```python
"""Synthetic data for the rank-band and lesson tests: no files, no network, no player identifiers beyond fake 'p1'..'p10'.

make_match(): a 10-player ranked match (blue 1-5, red 6-10, roles TOP..UTILITY) with a timeline of 31 one-minute frames. Player 3 (Ahri, MIDDLE)
is the one the tests look at; the lane opponent is player 8 (Zed). Everything a lesson row needs can be set per call."""
from ddnames import Names

ROLES = ["TOP", "JUNGLE", "MIDDLE", "BOTTOM", "UTILITY"]
CHAMPS = ["Garen", "Vi", "Ahri", "Jinx", "Lulu", "Darius", "Lee", "Zed", "Kaisa", "Nami"]
NAMES = Names({8010: "Conqueror", 8112: "Electrocute", 8214: "Summon Aery"}, {4: "Flash", 14: "Ignite", 12: "Teleport", 7: "Heal"},
              {"Ahri": "Mage", "Zed": "Assassin", "Garen": "Fighter", "Darius": "Fighter", "Lulu": "Support", "Nami": "Support",
               "Jinx": "Marksman", "Kaisa": "Marksman", "Vi": "Fighter", "Lee": "Fighter"})
DB = {1001: {"name": "Boots", "total": 300, "into": [3020], "tags": ["Boots"], "grievous": False},
      3020: {"name": "Sorcerer's Shoes", "total": 1100, "into": [], "tags": ["Boots"], "grievous": False},
      3047: {"name": "Plated Steelcaps", "total": 1200, "into": [], "tags": ["Boots"], "grievous": False},
      6655: {"name": "Luden's Echo", "total": 2900, "into": [], "tags": ["SpellDamage"], "grievous": False},
      1052: {"name": "Amplifying Tome", "total": 400, "into": [6655], "tags": ["SpellDamage"], "grievous": False}}


def buy(t_s, pid, item):
    return {"type": "ITEM_PURCHASED", "timestamp": int(t_s * 1000), "participantId": pid, "itemId": item}


def skill(t_s, pid, slot):
    return {"type": "SKILL_LEVEL_UP", "timestamp": int(t_s * 1000), "participantId": pid, "skillSlot": slot, "levelUpType": "NORMAL"}


def make_match(events=(), win_blue=False, kills=None, assists=None, cs10=None, gold10=None, keystone=8112, spells=(4, 14), duration=1800):
    kills = kills or {}
    assists = assists or {}
    ps = []
    for i, c in enumerate(CHAMPS):
        q = i + 1
        blue = q <= 5
        ps.append({"participantId": q, "puuid": f"p{q}", "championName": c, "teamId": 100 if blue else 200, "teamPosition": ROLES[i % 5],
                   "win": win_blue if blue else not win_blue, "kills": kills.get(q, 1), "assists": assists.get(q, 1),
                   "summoner1Id": spells[0] if q == 3 else 4, "summoner2Id": spells[1] if q == 3 else 12,
                   "perks": {"styles": [{"selections": [{"perk": keystone if q == 3 else 8010}]}]},
                   **{f"item{k}": 0 for k in range(7)}, "goldSpent": 10000, "goldEarned": 10000})
    frames = []
    for k in range(duration // 60 + 1):
        pf = {str(q): {"minionsKilled": (cs10 or {}).get(q, 70) if k == 10 else 7 * k, "jungleMinionsKilled": 0,
                       "totalGold": (gold10 or {}).get(q, 3500) if k == 10 else 350 * k} for q in range(1, 11)}
        frames.append({"timestamp": k * 60000, "participantFrames": pf, "events": []})
    for e in events:
        frames[min(int(e["timestamp"] // 60000), len(frames) - 1)]["events"].append(e)
    match = {"metadata": {"matchId": "TEST_LESSON_1"}, "info": {"gameDuration": duration, "gameVersion": "16.20.1", "participants": ps}}
    return match, {"info": {"frames": frames}}


def row(**over):
    """A lesson row (as lessonrows.rows returns) for table-builder tests."""
    base = {"match": "M", "grp": "GOLD", "patch": "16.20", "champion": "Ahri", "role": "MIDDLE", "opp": "Zed", "opp_class": "Assassin", "win": 1,
            "cs10": 70, "gold10": 3500, "deaths10": 0, "first_item_min": 12.0, "boots_min": 8.0, "kp": 50, "wards10": 4.0,
            "keystone": "Electrocute", "spells": "Flash and Ignite", "first_item": "Luden's Echo", "first_max": "Q", "boots": "Sorcerer's Shoes"}
    base.update(over)
    return base
```

- [ ] **Step 2: Write the failing tests**

**File: demo/test_lessons.py**
```python
"""Tests for lessonrows.py (row extraction), lessontable.py (winners vs losers tables) and lessons.py (lookup + insights). Synthetic data only."""
import pathlib, re, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import engine, lessonrows, lessons, lessontable, rankbands, testkit
from fixture_lessons import DB, NAMES, buy, make_match, row, skill


# ---------------------------------------------------------------- lessonrows
def test_rows_compute_every_measure_for_the_player():
    ev = [buy(30, 3, 1001), buy(300, 3, 3020), buy(500, 3, 1052), buy(700, 3, 6655)]
    ev += [skill(60 * k, 3, 3 if k in (1, 3) else 1) for k in range(1, 8)]  # Q reaches 5 points first
    ev += [{"type": "CHAMPION_KILL", "timestamp": 400000, "victimId": 3, "killerId": 8},
           {"type": "CHAMPION_KILL", "timestamp": 700000, "victimId": 3, "killerId": 8}]  # only the first is before minute 10
    ev += [{"type": "WARD_PLACED", "timestamp": 100000, "creatorId": 3, "wardType": "YELLOW_TRINKET"},
           {"type": "WARD_PLACED", "timestamp": 200000, "creatorId": 3, "wardType": "UNDEFINED"}]  # UNDEFINED is not a ward
    m, t = make_match(ev, kills={3: 3, 1: 2, 2: 1, 4: 1, 5: 1}, assists={3: 1}, cs10={3: 66}, gold10={3: 3300})
    r = lessonrows.row_for(m, t, DB, NAMES, "Ahri", "GOLD")
    assert (r["role"], r["opp"], r["opp_class"], r["grp"], r["patch"], r["win"]) == ("MIDDLE", "Zed", "Assassin", "GOLD", "16.20", 0)
    assert (r["cs10"], r["gold10"], r["deaths10"]) == (66, 3300, 1)
    assert r["kp"] == 50  # (3 kills + 1 assist) / 8 team kills
    assert r["wards10"] == round(10 * 1 / 30, 1)
    assert (r["keystone"], r["spells"], r["first_item"], r["first_max"], r["boots"]) == ("Electrocute", "Flash and Ignite", "Luden's Echo", "Q", "Sorcerer's Shoes")
    assert r["first_item_min"] == 11.7 and r["boots_min"] == 0.5


def test_rows_hold_no_identifier_fields_and_skip_missing_values():
    m, t = make_match()
    rs = lessonrows.rows(m, t, DB, NAMES)
    assert len(rs) == 10 and set(rs[0]) == set(lessonrows.FIELDS)
    rankbands.assert_clean(rs)
    r = next(x for x in rs if x["champion"] == "Ahri")
    assert r["first_item"] is None and r["boots"] is None and r["first_max"] is None and r["grp"] is None


# ---------------------------------------------------------------- lessontable
def test_numeric_difference_needs_a_quarter_iqr_and_30_per_side():
    w, l = [80.0] * 30, [70.0] * 30
    d = lessontable.numeric_diff(w, l)
    assert d["win"] == 80 and d["lose"] == 70 and d["nw"] == 30
    assert lessontable.numeric_diff(w[:29], l) is None
    assert lessontable.numeric_diff([70.0] * 30, [70.0] * 30) is None  # equal medians never fire, even with IQR 0
    spread = [float(x) for x in range(0, 100, 2)]  # IQR about 49; medians 49 vs 48 differ by 1 < 12
    assert lessontable.numeric_diff(spread, [x - 1 for x in spread]) is None


def test_choice_difference_needs_15_points_and_lists_the_losers_side():
    w = ["Electrocute"] * 20 + ["Summon Aery"] * 10
    l = ["Electrocute"] * 10 + ["Summon Aery"] * 20
    d = lessontable.choice_diff(w, l)
    assert d["best"] == "Electrocute" and d["win_share"] == 67 and d["lose_share"] == 33 and d["loser_side"] == ["Summon Aery"]
    assert lessontable.choice_diff(["A"] * 16 + ["B"] * 14, ["A"] * 15 + ["B"] * 15) is None  # 53% vs 50%


def group_rows(grp, opp="Zed", opp_class="Assassin", n=30, win_cs=80, lose_cs=70, champion="Ahri"):
    return ([row(grp=grp, opp=opp, opp_class=opp_class, win=1, cs10=win_cs, champion=champion) for _ in range(n)]
            + [row(grp=grp, opp=opp, opp_class=opp_class, win=0, cs10=lose_cs, keystone="Summon Aery", champion=champion) for _ in range(n)])


def test_table_keeps_only_groups_with_enough_winners_and_losers_and_only_games_above():
    rows = group_rows("PLATINUM") + group_rows("IRON", n=40, win_cs=50, lose_cs=90)
    tab = lessontable.build(rows)
    plat = tab["tables"]["PLATINUM"]["1"]["Ahri|MIDDLE|Zed"]
    assert plat["nw"] == 30 and plat["m"]["cs10"]["win"] == 80 and plat["m"]["keystone"]["best"] == "Electrocute"
    assert "Ahri|MIDDLE|Zed" not in tab["tables"]["EMERALD"]["1"]  # Platinum games are not above Emerald
    assert tab["tables"]["BRONZE"]["3"]["Ahri|MIDDLE"]["nw"] == 30  # Iron games never count (no group is below Iron)
    assert tab["meta"]["report"]["BRONZE"]["levels"]["1"]["groups_kept"] == 1
    rankbands.assert_clean(tab)


# ---------------------------------------------------------------- lessons lookup
def player(**over):
    return row(win=0, cs10=68, keystone="Summon Aery", **over)


def test_lesson_fires_only_on_the_losers_side():
    tab = lessontable.build(group_rows("PLATINUM"))
    got = {x["measure"]: x for x in lessons.find(tab, player(), "GOLD")}
    assert set(got) == {"cs10", "keystone"}
    assert got["cs10"]["level"] == 1 and got["cs10"]["win"] == 80 and got["cs10"]["you"] == 68
    assert got["keystone"]["best"] == "Electrocute" and got["keystone"]["you"] == "Summon Aery"
    assert lessons.find(tab, row(win=0, cs10=79, keystone="Electrocute"), "GOLD") == []  # winner-like game: nothing fires


def test_lessons_use_the_first_level_with_enough_games():
    rows = group_rows("PLATINUM", opp="Syndra", opp_class="Mage") + group_rows("PLATINUM", opp="Lux", opp_class="Mage")
    tab = lessontable.build(rows)
    assert "Ahri|MIDDLE|Zed" not in tab["tables"]["PLATINUM"]["1"]
    got = lessons.find(tab, player(), "GOLD")  # vs Zed: no exact matchup; Zed is an Assassin, no Assassin group -> champion in role
    assert {x["level"] for x in got} == {3} and got[0]["scope"] == "Ahri players in mid in games at Platinum rank and above"
    got2 = lessons.find(tab, player(opp="Annie", opp_class="Mage"), "GOLD")
    assert {x["level"] for x in got2} == {2} and "against Mage champions" in got2[0]["scope"]


def test_no_lessons_without_rank_or_table_and_master_plus_uses_master_plus():
    tab = lessontable.build(group_rows("MASTER_PLUS"))
    assert lessons.find(tab, player(), None) == [] and lessons.find(None, player(), "GOLD") == []
    assert lessons.find(tab, player(), "MASTER_PLUS")[0]["scope"].endswith("games at Master rank and above")
    assert lessons.find(tab, player(), "DIAMOND") != []


def test_attach_keeps_at_most_two_and_insights_are_templates_without_literal_numbers():
    rows = group_rows("PLATINUM")
    for r in rows:
        if r["win"]:
            r.update(gold10=3800, first_max="W")
        else:
            r.update(gold10=3200, first_max="Q")
    tab = lessontable.build(rows)
    f = {"player": {}}
    got = lessons.attach(f, player(gold10=3100, first_max="Q"), "GOLD", tab)
    assert len(got) == 2 and got == f["lessons"]
    ins = lessons.insights(f)
    assert [i["kind"] for i in ins] == ["lesson", "lesson"] and len({i["theme"] for i in ins}) == 2
    used = []
    for i in ins:
        assert not re.search(r"\d", re.sub(r"\{[^}]*\}", "", i["text"]))
        text = engine.fill(i["text"], f, used)  # the engine's own digit/placeholder gate
        assert not re.search(r"\bcaus|because|leads? to", text)


def test_insights_text_quotes_group_size_and_values():
    tab = lessontable.build(group_rows("PLATINUM"))
    f = {"player": {}}
    lessons.attach(f, player(), "GOLD", tab)
    import coach
    texts = [coach.plain(i["text"], f)[0] for i in lessons.insights(f)]
    assert any("(30 wins, 30 losses)" in t and "minute 10 was 80 and the losers' was 70; you had 68." in t for t in texts)
    assert any("Electrocute was the keystone rune in 100% of wins and 0% of losses; you went with Summon Aery." in t for t in texts)


testkit.run(globals())
```

- [ ] **Step 3: Run them to verify they fail**

Run: `python demo/test_lessons.py`
Expected: `ModuleNotFoundError: No module named 'lessonrows'`.

- [ ] **Step 4: Write the three modules**

**File: demo/lessonrows.py**
```python
"""One row of lesson measures per player of a match (S-040 spec 3.4). Used both to build the lesson tables and, for the player being
coached, to compare their game with the table, so both sides are computed by the same code.

Numeric: cs10, gold10, deaths10 (deaths before minute 10), first_item_min, boots_min, kp (kill participation %), wards10 (real wards
placed per 10 minutes; trinket/sight/control only, as fightfacts.REAL_WARDS). Choice: keystone, spells (pair), first_item (name),
first_max (first basic ability to reach 5 points: Q, W or E), boots (first upgraded boots).
A row holds champion names and Data Dragon names only: no puuid, Riot ID or summoner name."""
import concurrent.futures as cf, csv, gzip, json, pathlib, sqlite3, time
import items, rankbands
from ddnames import ABILITY

ROOT = pathlib.Path(__file__).resolve().parent.parent
DS = ROOT / "dataset"
OUT = DS / "rulebook" / "lesson_rows.csv"   # private (dataset/ is git-ignored): has match ids
REAL_WARDS = {"SIGHT_WARD", "CONTROL_WARD", "YELLOW_TRINKET", "BLUE_TRINKET"}
NUMERIC = ["cs10", "gold10", "deaths10", "first_item_min", "boots_min", "kp", "wards10"]
CHOICE = ["keystone", "spells", "first_item", "first_max", "boots"]
FIELDS = ["match", "grp", "patch", "champion", "role", "opp", "opp_class", "win"] + NUMERIC + CHOICE


def _purchases(events, q):
    """Item ids bought by participant q in time order, undone purchases removed (same logic as items.build_info)."""
    buys = []
    for e in events:
        if e.get("participantId") != q:
            continue
        if e["type"] == "ITEM_PURCHASED":
            buys.append(e["itemId"])
        elif e["type"] == "ITEM_UNDO" and e.get("beforeId"):
            for i in range(len(buys) - 1, -1, -1):
                if buys[i] == e["beforeId"]:
                    del buys[i]
                    break
    return buys


def _first_max(events, q):
    pts = {1: 0, 2: 0, 3: 0}
    for e in events:
        if e["type"] == "SKILL_LEVEL_UP" and e.get("participantId") == q and e.get("levelUpType") == "NORMAL" and e.get("skillSlot") in pts:
            pts[e["skillSlot"]] += 1
            if pts[e["skillSlot"]] == 5:
                return ABILITY[e["skillSlot"]]
    return None


def rows(match, timeline, db, names, grp=None):
    """[row dict] for every participant with a role. db = items.load_items(...)[0]; names = ddnames.Names."""
    info, frames = match["info"], timeline["info"]["frames"]
    events = [e for fr in frames for e in fr.get("events", [])]
    dur = info["gameDuration"] / 60
    ps = info["participants"]
    team_kills = {t: sum(p["kills"] for p in ps if p["teamId"] == t) for t in {p["teamId"] for p in ps}}
    out = []
    for p in ps:
        role = p["teamPosition"]
        if not role:
            continue
        q = p["participantId"]
        opp = next((o for o in ps if o["teamId"] != p["teamId"] and o["teamPosition"] == role), None)
        f10 = frames[10]["participantFrames"][str(q)] if len(frames) > 10 else None
        buys = _purchases(events, q)
        done = [db[i] for i in buys if items.kind(db, i) == "completed"]
        boots_all = [i for i in buys if items.kind(db, i) == "boots"]
        boots_up = [db[i]["name"] for i in boots_all if db[i]["total"] >= 900]
        bi = items.build_info(db, events, p, frames, dur)
        style = (p.get("perks") or {}).get("styles") or []
        key_id = style[0]["selections"][0]["perk"] if style and style[0].get("selections") else None
        wards = sum(1 for e in events if e["type"] == "WARD_PLACED" and e.get("creatorId") == q and e.get("wardType") in REAL_WARDS)
        out.append({
            "match": match["metadata"]["matchId"], "grp": grp, "patch": ".".join(info["gameVersion"].split(".")[:2]),
            "champion": p["championName"], "role": role, "opp": opp["championName"] if opp else None,
            "opp_class": names.champ_class.get(opp["championName"]) if opp else None, "win": int(p["win"]),
            "cs10": f10["minionsKilled"] + f10["jungleMinionsKilled"] if f10 else None, "gold10": f10["totalGold"] if f10 else None,
            "deaths10": sum(1 for e in events if e["type"] == "CHAMPION_KILL" and e.get("victimId") == q and e["timestamp"] < 600000) if f10 else None,
            "first_item_min": bi["first_item_min"], "boots_min": bi["boots_min"],
            "kp": round(100 * (p["kills"] + p["assists"]) / max(team_kills[p["teamId"]], 1)),
            "wards10": round(10 * wards / dur, 1) if dur > 0 else None,
            "keystone": names.keystone.get(key_id) if key_id else None, "spells": names.spells(p["summoner1Id"], p["summoner2Id"]),
            "first_item": done[0]["name"] if done else None, "first_max": _first_max(events, q), "boots": boots_up[0] if boots_up else None,
        })
    return out


def row_for(match, timeline, db, names, champion, grp=None):
    """The lesson row of the player on `champion` (a champion appears once per ranked match), or None if that player has no role."""
    return next((r for r in rows(match, timeline, db, names, grp) if r["champion"] == champion), None)


# ------------------------------------------------------------------ extraction over Dataset v1 (private output)
_ctx = {}


def _one(args):
    mid, grp = args
    try:
        if "names" not in _ctx:
            import ddnames
            _ctx["names"], _ctx["dbs"] = ddnames.Names.load(), {}
        m = json.loads(gzip.open(DS / "raw" / f"{mid}.match.json.gz").read())
        t = json.loads(gzip.open(DS / "raw" / f"{mid}.timeline.json.gz").read())
        k = ".".join(m["info"]["gameVersion"].split(".")[:2])
        if k not in _ctx["dbs"]:
            _ctx["dbs"][k] = items.load_items(m["info"]["gameVersion"])[0]
        return rows(m, t, _ctx["dbs"][k], _ctx["names"], grp)
    except Exception as e:
        return [{"error": f"{mid}: {type(e).__name__}: {e}"}]


def match_list(split="table", limit=None):
    db = sqlite3.connect(f"file:{DS / 'state.db'}?mode=ro", uri=True)
    try:
        todo = sorted(db.execute("select match_id, grp from matches where status='done'"))
    finally:
        db.close()
    todo = [(m, g) for m, g in todo if split is None or rankbands.split_of(m) == split]
    return todo[:limit] if limit else todo


def extract(todo, out=OUT, workers=4):
    """Writes the private CSV; returns (rows written, errors, seconds)."""
    import ddnames
    ddnames.Names.load()  # download/cache Data Dragon once before the workers start
    for v in sorted({"16.%s" % s for s in range(14, 21)}):
        items.load_items(v + ".1")
    out.parent.mkdir(parents=True, exist_ok=True)
    t0, n, errs = time.time(), 0, []
    with open(out, "w", newline="", encoding="utf-8") as fh, cf.ProcessPoolExecutor(max_workers=workers) as ex:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        for i, rs in enumerate(ex.map(_one, todo, chunksize=20), 1):
            for r in rs:
                if "error" in r:
                    errs.append(r["error"])
                else:
                    w.writerow(r)
                    n += 1
            if i % 1000 == 0:
                print(f"  {i}/{len(todo)} matches, {n} rows, {int(time.time() - t0)} s", flush=True)
    return n, errs, time.time() - t0


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None, help="first N matches of the table set (for a timing slice)")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    todo = match_list("table", a.limit)
    n, errs, sec = extract(todo, pathlib.Path(a.out), a.workers)
    print(f"{len(todo)} matches -> {n} rows, {len(errs)} match errors, {sec:.0f} s ({1000 * sec / max(len(todo), 1):.0f} ms per match)")
    for e in errs[:5]:
        print("  error:", e)
```

**File: demo/lessontable.py**
```python
"""Lesson tables (S-040 spec 3.4): winners vs losers of games ABOVE the player's rank, per comparison group.

For every source start s (a rank group; the table for s holds games of s and every group above it) and every group level
  1 exact lane matchup   key 'champion|role|opponent'
  2 champion vs class    key 'champion|role|@Class'   (opponent's first Data Dragon tag)
  3 champion in role     key 'champion|role'
a group is kept only if it has >= lesson_min_side winners AND losers (PROPOSED 30). For each kept group the measures where winners and
losers differ are stored (numeric: medians differ by >= lesson_iqr_frac x IQR of the group and are not equal; choice: the option most
favoured by winners has a share >= lesson_choice_pp points higher among winners than losers). Aggregates only.
Input  dataset/rulebook/lesson_rows.csv (lessonrows.py, table set).  Output demo/rulebook/tables/v1/lessons.json.
Usage: python demo/lessontable.py [--rows PATH] [--out PATH]
"""
import argparse, collections, csv, json, pathlib, statistics
import rankbands
from lessonrows import NUMERIC, CHOICE

HERE = pathlib.Path(__file__).parent
ROWS = HERE.parent / "dataset" / "rulebook" / "lesson_rows.csv"
OUT = HERE / "rulebook" / "tables" / "v1" / "lessons.json"
LEVELS = (1, 2, 3)


def group_keys(r):
    """{level: key} for one row; a level is missing when its field is unknown (no lane opponent, unknown class)."""
    base = f"{r['champion']}|{r['role']}"
    out = {3: base}
    if r.get("opp"):
        out[1] = f"{base}|{r['opp']}"
    if r.get("opp_class"):
        out[2] = f"{base}|@{r['opp_class']}"
    return out


def _num(v):
    if v is None or v == "":
        return None
    return float(v)


def numeric_diff(win_vals, lose_vals, p=None):
    """Stored stats for one numeric measure, or None when the measure does not differ (or has too few values on a side)."""
    p = p or rankbands.PARAMS
    w = [x for x in win_vals if x is not None]
    l = [x for x in lose_vals if x is not None]
    if len(w) < p["lesson_min_side"] or len(l) < p["lesson_min_side"]:
        return None
    q = statistics.quantiles(w + l, n=4, method="inclusive")
    iqr = q[2] - q[0]
    mw, ml = statistics.median(w), statistics.median(l)
    if mw == ml or abs(mw - ml) < p["lesson_iqr_frac"] * iqr:
        return None
    return {"win": round(mw, 1), "lose": round(ml, 1), "iqr": round(iqr, 2), "nw": len(w), "nl": len(l)}


def choice_diff(win_vals, lose_vals, p=None):
    """Stored stats for one choice measure, or None. 'loser_side' = options seen in the group whose share among losers >= winners'."""
    p = p or rankbands.PARAMS
    w = [x for x in win_vals if x]
    l = [x for x in lose_vals if x]
    if len(w) < p["lesson_min_side"] or len(l) < p["lesson_min_side"]:
        return None
    cw, cl = collections.Counter(w), collections.Counter(l)
    share = {o: (100 * cw[o] / len(w), 100 * cl[o] / len(l)) for o in set(cw) | set(cl)}
    best = max(sorted(share), key=lambda o: share[o][0] - share[o][1])
    sw, sl = share[best]
    if sw - sl < p["lesson_choice_pp"]:
        return None
    return {"best": best, "win_share": round(sw), "lose_share": round(sl), "nw": len(w), "nl": len(l),
            "loser_side": sorted(o for o, (a, b) in share.items() if b >= a and o != best)}


def build(rows, p=None):
    """rows: list of lesson-row dicts (table set). Returns the table dict."""
    p = p or rankbands.PARAMS
    tables, report = {}, {}
    for s in rankbands.GROUPS[1:]:  # IRON is never a source: every player has at least one group above, or is Master+
        allowed = set(rankbands.groups_from(s))
        src = [r for r in rows if r["grp"] in allowed]
        tab, rep = {}, {}
        for level in LEVELS:
            groups = collections.defaultdict(lambda: ([], []))
            for r in src:
                k = group_keys(r).get(level)
                if k:
                    groups[k][0 if int(r["win"]) else 1].append(r)
            kept, measures = {}, 0
            for k, (w, l) in groups.items():
                if len(w) < p["lesson_min_side"] or len(l) < p["lesson_min_side"]:
                    continue
                entry = {"nw": len(w), "nl": len(l), "m": {}}
                for m in NUMERIC:
                    d = numeric_diff([_num(r[m]) for r in w], [_num(r[m]) for r in l], p)
                    if d:
                        entry["m"][m] = d
                for m in CHOICE:
                    d = choice_diff([r[m] for r in w], [r[m] for r in l], p)
                    if d:
                        entry["m"][m] = d
                measures += len(entry["m"])
                kept[k] = entry
            tab[str(level)] = kept
            rep[str(level)] = {"groups_seen": len(groups), "groups_kept": len(kept), "measures_differing": measures}
        tables[s] = tab
        report[s] = {"source_rows": len(src), "levels": rep}
    res = {"meta": {"params": {k: p[k] for k in ("lesson_min_side", "lesson_iqr_frac", "lesson_choice_pp")},
                    "levels": {"1": "exact lane matchup", "2": "champion vs opponent class", "3": "champion in role"},
                    "split": "table set: sha1(match id) % 4 != 0", "patches": sorted({str(r["patch"]) for r in rows}),
                    "numeric": NUMERIC, "choice": CHOICE, "report": report},
           "tables": tables}
    return rankbands.assert_clean(res)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", default=str(ROWS))
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    with open(a.rows, encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh) if rankbands.split_of(r["match"]) == "table"]
    res = build(rows)
    out = pathlib.Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rankbands.assert_clean(res), separators=(",", ":")), encoding="utf-8")
    print(f"{len(rows)} table-set rows, patches {res['meta']['patches']}")
    print("source start | rows | level 1 kept/seen (measures) | level 2 | level 3")
    for s, r in res["meta"]["report"].items():
        lv = r["levels"]
        print(f"{s:12} | {r['source_rows']:6} | " + " | ".join(f"{lv[x]['groups_kept']}/{lv[x]['groups_seen']} ({lv[x]['measures_differing']})" for x in "123"))
    print("wrote", out, f"({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
```

**File: demo/lessons.py**
```python
"""Lessons from higher ranks for ONE player (brief section H). Reads demo/rulebook/tables/v1/lessons.json (lessontable.py).

find(table, row, grp): the player's lesson row (lessonrows.rows) and rank group -> lessons, using the first group level with enough
games (exact matchup -> champion vs class -> champion in role; spec 3.4) in the table of the games above the player's rank. A lesson fires
when the table says winners and losers differ on a measure AND the player's game sits on the losers' side:
  numeric  the player's value is strictly closer to the losers' median than to the winners' median
  choice   the player's option is one the table lists on the losers' side (seen in the group, losers' share >= winners')
insights(f) turns f['lessons'] into rule-engine insights (kind 'lesson'); text says what winners above the player's rank usually did,
with the group and its size, and never that the behaviour caused the win. Thresholds: rankbands.PARAMS (PROPOSED)."""
import json, pathlib
import rankbands

HERE = pathlib.Path(__file__).parent
PATH = HERE / "rulebook" / "tables" / "v1" / "lessons.json"
ROLE_NAME = {"TOP": "top", "JUNGLE": "jungle", "MIDDLE": "mid", "BOTTOM": "bottom lane", "UTILITY": "support"}
MINUTE = 10
# numeric measure -> (label template; {m} is replaced by a placeholder for the minute 10, so the number is citable)
NUM_LABEL = {"cs10": "CS at minute {m}", "gold10": "gold at minute {m}", "deaths10": "deaths before minute {m}",
             "first_item_min": "first completed item minute", "boots_min": "first boots minute",
             "kp": "kill participation (in %)", "wards10": "wards placed per {m} minutes"}
CHOICE_LABEL = {"keystone": "keystone rune", "spells": "summoner spell pair", "first_item": "first completed item",
                "first_max": "first ability maxed", "boots": "boots choice"}
_table = None


def table():
    global _table
    if _table is None:
        _table = json.loads(PATH.read_text(encoding="utf-8")) if PATH.exists() else None
    return _table


def _level_group(tab_s, row):
    """(level, key, entry) of the first level whose group exists in the table (it is only stored when it has enough games)."""
    base = f"{row['champion']}|{row['role']}"
    keys = {1: f"{base}|{row['opp']}" if row.get("opp") else None, 2: f"{base}|@{row['opp_class']}" if row.get("opp_class") else None, 3: base}
    for level in (1, 2, 3):
        k = keys[level]
        if k and k in tab_s.get(str(level), {}):
            return level, k, tab_s[str(level)][k]
    return None


def scope_text(level, row, source):
    rn = ROLE_NAME.get(row["role"], row["role"].lower())
    who = {1: f"{row['champion']} players in {rn} against {row['opp']}", 2: f"{row['champion']} players in {rn} against {row['opp_class']} champions",
           3: f"{row['champion']} players in {rn}"}[level]
    return f"{who} in games at {rankbands.GROUP_LABEL[source]} rank and above"


def find(tab, row, grp, p=None):
    """[lesson dict] sorted by score (largest first), or [] when the table, the group or the rank is unknown."""
    p = p or rankbands.PARAMS
    source = rankbands.lesson_source(grp)
    if tab is None or source is None or source not in tab["tables"]:
        return []
    hit = _level_group(tab["tables"][source], row)
    if hit is None:
        return []
    level, key, entry = hit
    scope, out = scope_text(level, row, source), []
    for m, d in entry["m"].items():
        you = row.get(m)
        if you is None or you == "":
            continue
        base = {"measure": m, "level": level, "scope": scope, "n_win": entry["nw"], "n_lose": entry["nl"], "minute": MINUTE}
        if "best" in d:
            if you in d["loser_side"]:
                out.append({**base, "kind": "choice", "label": CHOICE_LABEL[m], "best": d["best"], "win_share": d["win_share"],
                            "lose_share": d["lose_share"], "you": you, "score": (d["win_share"] - d["lose_share"]) / p["lesson_choice_pp"]})
        else:
            v = float(you)
            if abs(v - d["lose"]) < abs(v - d["win"]):
                out.append({**base, "kind": "numeric", "label": NUM_LABEL[m], "win": d["win"], "lose": d["lose"],
                            "you": round(v, 1), "score": abs(d["win"] - d["lose"]) / max(d["iqr"], 1e-9)})
    return sorted(out, key=lambda x: -x["score"])


def _num(v):
    return int(v) if float(v) == int(v) else v


def insights(f):
    """Insights of kind 'lesson' from f['lessons'] (missing or empty -> []). Numbers are {lessons.k.*} placeholders."""
    out = []
    for k, ls in enumerate(f.get("lessons") or []):
        for key in ("win", "lose", "you"):  # whole numbers are shown without a decimal point
            if isinstance(ls.get(key), float):
                ls[key] = _num(ls[key])
        L = f"lessons.{k}"
        head = f"Among {{{L}.scope}} ({{{L}.n_win}} wins, {{{L}.n_lose}} losses)"
        if ls["kind"] == "numeric":
            label = ls["label"].replace("{m}", f"{{{L}.minute}}")
            text = f"{head}, the winners' middle value for {label} was {{{L}.win}} and the losers' was {{{L}.lose}}; you had {{{L}.you}}."
        else:
            text = (f"{head}, {{{L}.best}} was the {ls['label']} in {{{L}.win_share}}% of wins and {{{L}.lose_share}}% of losses; "
                    f"you went with {{{L}.you}}.")
        out.append({"kind": "lesson", "theme": f"lesson_{ls['measure']}", "score": ls["score"], "title": None, "text": text})
    return out


def attach(f, row, grp, tab=None, p=None):
    """Store at most PARAMS['max_lessons'] lessons on the facts (f['lessons']) and return them."""
    p = p or rankbands.PARAMS
    f["lessons"] = find(tab if tab is not None else table(), row, grp, p)[: p["max_lessons"]]
    return f["lessons"]
```

- [ ] **Step 5: Run the tests**

Run: `python demo/test_lessons.py`
Expected: `10/10 tests passed`. (`test_insights_*` imports `coach` and `engine`, which import the unchanged repo modules; nothing from Task 4 is needed yet.)

- [ ] **Step 6: Timing slice on real data (private output, nothing committed)**

Run: `python demo/lessonrows.py --limit 400 --workers 4`
Expected: `400 matches -> 3999 rows, 0 match errors, ...` (prototype: 6 s, 14 ms per match). The file `dataset/rulebook/lesson_rows.csv` is git-ignored (it has match ids). If Data Dragon cannot be reached, the first run fails while caching `demo/ddragon/runesReforged_16.20.1.json`, `summoner_16.20.1.json`, `champion_16.20.1.json`; run it again when online.

- [ ] **Step 7: Commit**

```bash
git add demo/ddnames.py demo/fixture_lessons.py demo/lessonrows.py demo/lessontable.py demo/lessons.py demo/test_lessons.py
git commit -m "lessons from higher ranks: per-player lesson rows, winners-vs-losers tables, lookup and insights" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
```

---

### Task 4: Section H in the brief, the prompt and the gate; engine wiring

**Files:**
- Modify: `demo/coach.py` (8 edits below), `demo/engine.py` (3 edits below)
- Create: `demo/test_coach_lessons.py`, `demo/test_engine_rank.py`

What changes and why: H is a new finding kind `lesson` (ids `H1`, `H2`), at most 2 per brief. `SCHEMA` gets a required `lessons` list (the model always returns it, possibly empty); the gate accepts a report **without** `lessons` only when the brief has no H item (so old records and the 14 old tests are unaffected). Causal words are banned in H entries only. `Vocab` takes `extra` names so runes, summoner spells, upgraded boots and Q/W/E are seen by the name check; the default (no `extra`) is unchanged. **Prompt change:** `SYSTEM` grows from 1,530 to 1,794 characters (about 66 tokens by the chars/4 approximation) for every report, including those with no H item.

- [ ] **Step 1: Write the failing tests**

**File: demo/test_coach_lessons.py**
```python
"""Gate and brief tests for section H (lessons from higher ranks) in demo/coach.py. Synthetic facts and table, fake vocabulary, no model."""
import pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import coach, ddnames, lessons, lessontable, testkit
from engine import pick
from fixture_lessons import DB, NAMES, row

CHAMPS = {"Ahri": "Ahri", "Zed": "Zed", "Lux": "Lux"}
EXTRA = ddnames.vocab_extra(NAMES, DB)


def brief_with_lessons():
    rows = ([row(grp="PLATINUM", win=1, cs10=80) for _ in range(30)]
            + [row(grp="PLATINUM", win=0, cs10=70, keystone="Summon Aery") for _ in range(30)])
    tab = lessontable.build(rows)
    f = {"player": {"champion": "Ahri", "role": "MIDDLE", "kills": 2, "deaths": 5, "assists": 3}, "lane_opponent": {"champion": "Zed"},
         "match": {"won": False, "duration_min": 28.4}, "summary": {}}
    lessons.attach(f, row(win=0, cs10=68, keystone="Summon Aery"), "GOLD", tab)
    vocab = coach.Vocab({}, CHAMPS, extra=EXTRA)
    return coach.make_brief(f, lessons.insights(f), vocab, pick), vocab


def faithful(brief):
    r = {"opening": "A tough game on Ahri, with clear things to try.", "closing": "Keep going.", "went_well": [], "team_context": [],
         "work_on": [], "build_checks": [], "lessons": []}
    for i in brief["items"]:
        r[{"H": "lessons"}[i["id"][0]]].append({"ref": i["id"], "text": i["text"]})
    return r


def types(g):
    return {v["type"] for v in g["violations"]}


def test_lessons_become_section_h_with_their_numbers_and_rune_names():
    brief, _ = brief_with_lessons()
    ids = [i["id"] for i in brief["items"]]
    assert ids == ["H1", "H2"] and all(i["kind"] == "lesson" for i in brief["items"])
    k = next(i for i in brief["items"] if "keystone" in i["text"])
    assert {"Electrocute", "Summon Aery"} <= set(k["names"]) and {100.0, 0.0, 30.0} <= set(k["numbers"])
    text = coach.brief_text(brief)
    assert "LESSONS FROM HIGHER RANKS:" in text and "  H1: " in text


def test_faithful_lessons_pass_the_gate():
    brief, vocab = brief_with_lessons()
    g = coach.check(faithful(brief), brief, vocab)
    assert g["ok"], g["violations"]


def test_invented_rune_and_spell_in_a_lesson_are_caught():
    brief, vocab = brief_with_lessons()
    r = faithful(brief)
    r["lessons"][0]["text"] += " Conqueror with Teleport is common too."
    assert "name" in types(coach.check(r, brief, vocab))


def test_rune_name_from_another_finding_is_caught_per_finding():
    brief, vocab = brief_with_lessons()
    r = faithful(brief)
    other = next(e for e in r["lessons"] if "keystone" not in e["text"])
    other["text"] += " Winners took Electrocute."
    assert "name" in types(coach.check(r, brief, vocab))


def test_causal_wording_in_a_lesson_is_caught_but_not_elsewhere():
    brief, vocab = brief_with_lessons()
    r = faithful(brief)
    r["lessons"][0]["text"] = "Winning players took Electrocute, which is why they won."
    assert "tone" in types(coach.check(r, brief, vocab))
    r2 = faithful(brief)
    r2["closing"] = "This happened because the game was long."  # CAUSAL applies to section H only
    assert coach.check(r2, brief, vocab)["ok"]


def test_missing_lessons_section_is_flagged_only_when_the_brief_has_h():
    brief, vocab = brief_with_lessons()
    r = faithful(brief)
    del r["lessons"]
    assert "structure" in types(coach.check(r, brief, vocab))
    empty = {"context": "x", "ctx_numbers": [], "ctx_names": ["Ahri"], "items": []}
    old = {k: v for k, v in faithful(empty).items() if k != "lessons"}
    assert coach.check(old, empty, vocab)["ok"]


def test_uncovered_lesson_is_caught():
    brief, vocab = brief_with_lessons()
    r = faithful(brief)
    r["lessons"].pop()
    assert "coverage" in types(coach.check(r, brief, vocab))


def test_schema_and_prompt_know_section_h():
    assert "lessons" in coach.SCHEMA["required"] and coach.SECTIONS["lessons"] == "H"
    assert "H = lessons" in coach.SYSTEM and "Never say it caused" in coach.SYSTEM


def test_extra_names_are_seen_by_the_vocabulary_and_common_words_are_not():
    vocab = coach.Vocab({}, CHAMPS, extra=EXTRA)
    assert vocab.find("Flash and Ignite with Plated Steelcaps, maxing Q") == {"Flash", "Ignite", "Plated Steelcaps", "Q"}
    assert vocab.find("You healed and flashed; quick wards.") == set()
    assert coach.Vocab({}, CHAMPS).find("Flash and Ignite") == set()  # default vocabulary unchanged


testkit.run(globals())
```

**File: demo/test_engine_rank.py**
```python
"""engine.build_entry with and without a rank: on one of the saved demo games (probe_output/raw, as test_coach.py uses); synthetic lesson table."""
import pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import engine, lessons, lessontable, testkit
from analyze import load
from items import load_items
from fixture_lessons import NAMES, row

MID = "EUW1_7703819561"  # the seed player's Ahri (mid) against Teemo; 66 CS at minute 10 (CLAUDE.md S-033)
SEED = load(engine.RAW / "league_entries_sample.json")[0]["puuid"]
MATCH, TL = load(engine.RAW / f"{MID}_match.json"), load(engine.RAW / f"{MID}_timeline.json")
DB, VER = load_items(MATCH["info"]["gameVersion"])


def table():
    rows = ([row(grp="PLATINUM", opp="Teemo", opp_class="Marksman", win=1, cs10=80) for _ in range(30)]
            + [row(grp="PLATINUM", opp="Teemo", opp_class="Marksman", win=0, cs10=70) for _ in range(30)])
    return lessontable.build(rows)


def test_without_rank_nothing_changes_and_no_lessons():
    _, f, ins = engine.build_entry(MID, MATCH, TL, SEED, DB, VER)
    assert "rank_band" not in f["player"] and "lessons" not in f and not [i for i in ins if i["kind"] == "lesson"]


def test_rank_without_names_sets_the_band_but_no_lessons():
    _, f, ins = engine.build_entry(MID, MATCH, TL, SEED, DB, VER, rank_group="GOLD")
    assert f["player"]["rank_band"] == "gold_emerald" and "lessons" not in f


def test_rank_and_names_attach_lessons_that_become_lesson_insights():
    old = lessons._table
    lessons._table = table()
    try:
        entry, f, ins = engine.build_entry(MID, MATCH, TL, SEED, DB, VER, rank_group="GOLD", names=NAMES)
    finally:
        lessons._table = old
    cs = [x for x in f["lessons"] if x["measure"] == "cs10"]
    assert cs and cs[0]["you"] == 66 and cs[0]["level"] == 1
    assert [i for i in ins if i["kind"] == "lesson"] and entry["report"]["good"] is not None


testkit.run(globals())
```

- [ ] **Step 2: Run them to verify they fail**

Run: `python demo/test_coach_lessons.py`
Expected: FAILs, the first being `TypeError: Vocab.__init__() got an unexpected keyword argument 'extra'`; last line `0/9 tests passed` or close to it.
Run: `python demo/test_engine_rank.py`
Expected: `TypeError: build_entry() got an unexpected keyword argument 'rank_group'` in two tests.

- [ ] **Step 3: Edit `demo/coach.py` (use the Edit tool; each old block occurs once)**

**Edit: demo/coach.py** (1 of 8: schema, sections, causal wording list)
```python
        "build_checks": {"type": "array", "items": {"type": "object", "properties": {"ref": {"type": "string"}, "text": {"type": "string"}}, "required": ["ref", "text"]}},
        "closing": {"type": "string"},
    },
    "required": ["opening", "went_well", "team_context", "work_on", "build_checks", "closing"],
}
SECTIONS = {"went_well": "G", "team_context": "C", "work_on": "T", "build_checks": "B"}
```
replace with:
```python
        "build_checks": {"type": "array", "items": {"type": "object", "properties": {"ref": {"type": "string"}, "text": {"type": "string"}}, "required": ["ref", "text"]}},
        "lessons": {"type": "array", "items": {"type": "object", "properties": {"ref": {"type": "string"}, "text": {"type": "string"}}, "required": ["ref", "text"]}},
        "closing": {"type": "string"},
    },
    "required": ["opening", "went_well", "team_context", "work_on", "build_checks", "lessons", "closing"],
}
SECTIONS = {"went_well": "G", "team_context": "C", "work_on": "T", "build_checks": "B", "lessons": "H"}
OPTIONAL_SECTIONS = {"lessons"}  # may be missing from a report when the brief has no H finding (reports written before section H existed)
CAUSAL = [r"\bcaus\w*\b", r"\bbecause\b", r"\bleads? to\b", r"\bled to\b", r"\bresult(?:s|ed)? in\b", r"\bthe reason\b", r"\bis why\b",
          r"\bguarantee\w*\b", r"\bwins? (?:you|games)\b", r"\bso they won\b", r"\bmade them win\b", r"\bthe key to\b"]  # H: what winners did, never why they won
```

**Edit: demo/coach.py** (2 of 8: the prompt names section H)
```python
You receive a BRIEF: facts about the match and a numbered list of findings (G = went well, C = team context, T = things to work on, B = build checks). Each finding already contains the exact numbers and names you may use.
```
replace with:
```python
You receive a BRIEF: facts about the match and a numbered list of findings (G = went well, C = team context, T = things to work on, B = build checks, H = lessons from games above the player's rank). Each finding already contains the exact numbers and names you may use.
```

**Edit: demo/coach.py** (3 of 8: prompt rule 9)
```python
8. Keep each entry to 1-2 short sentences (at most 45 words). Opening: at most 30 words and NO digits at all (name the champion and the result in words only). Closing: at most 25 words, one encouraging sentence, no digits.
Return only JSON in the requested format."""
```
replace with:
```python
8. Keep each entry to 1-2 short sentences (at most 45 words). Opening: at most 30 words and NO digits at all (name the champion and the result in words only). Closing: at most 25 words, one encouraging sentence, no digits.
9. H findings describe what winners in higher-ranked games usually did. Name the group and its size. Never say it caused or explains a win ("because", "leads to", "the key to"); present it as something worth trying.
Return only JSON in the requested format."""
```

**Edit: demo/coach.py** (4 of 8: extra vocabulary)
```python
    def __init__(self, items_db, champ_map=None):
        self.champ_map = champ_map or champion_map()
        names = list(self.champ_map.values()) + item_names(items_db)
```
replace with:
```python
    def __init__(self, items_db, champ_map=None, extra=()):
        """extra: more names the gate must see, e.g. ddnames.vocab_extra(...) (runes, summoner spells, boots, Q/W/E) when briefs have section H."""
        self.champ_map = champ_map or champion_map()
        names = list(self.champ_map.values()) + item_names(items_db) + list(extra)
```

**Edit: demo/coach.py** (5 of 8: section H in the brief, at most 2)
```python
    items, counters = [], {"G": 0, "C": 0, "T": 0, "B": 0}
    spec = [("good", "G", 3), ("ctx", "C", 3), ("tip", "T", 4), ("item", "B", 6)]
```
replace with:
```python
    items, counters = [], {"G": 0, "C": 0, "T": 0, "B": 0, "H": 0}
    spec = [("good", "G", 3), ("ctx", "C", 3), ("tip", "T", 4), ("item", "B", 6), ("lesson", "H", 2)]  # H: at most 2 (PROPOSED, prompt length)
```

**Edit: demo/coach.py** (6 of 8: brief text heading)
```python
    heads = {"G": "WENT WELL", "C": "TEAM CONTEXT", "T": "THINGS TO WORK ON", "B": "BUILD CHECKS"}
    for pre in "GCTB":
```
replace with:
```python
    heads = {"G": "WENT WELL", "C": "TEAM CONTEXT", "T": "THINGS TO WORK ON", "B": "BUILD CHECKS", "H": "LESSONS FROM HIGHER RANKS"}
    for pre in "GCTBH":
```

**Edit: demo/coach.py** (7 of 8: causal wording banned in H only)
```python
        for rx in BANNED:
            m = re.search(rx, text, flags=re.I)
            if m:
                viol("tone", where, f"banned wording '{m.group(0)}'")
```
replace with:
```python
        for rx in BANNED + (CAUSAL if where.startswith("lessons") else []):
            m = re.search(rx, text, flags=re.I)
            if m:
                viol("tone", where, f"banned wording '{m.group(0)}'")
```

**Edit: demo/coach.py** (8 of 8: a missing `lessons` list is fine only when the brief has no H)
```python
        entries = report.get(sec)
        if not isinstance(entries, list):
            viol("structure", sec, "missing list")
```
replace with:
```python
        entries = report.get(sec)
        if entries is None and sec in OPTIONAL_SECTIONS and not any(i["id"].startswith(pre) for i in brief["items"]):
            continue
        if not isinstance(entries, list):
            viol("structure", sec, "missing list")
```

- [ ] **Step 4: Edit `demo/engine.py` (CRLF file: Edit tool only)**

**Edit: demo/engine.py** (1 of 3: imports)
```python
import baseline_lookup
```
replace with:
```python
import baseline_lookup, lessons, lessonrows, rankbands
```

**Edit: demo/engine.py** (2 of 3: lesson insights at the end of `rules`)
```python
        add("tip", "control", 7, "You placed {player.control_wards} control wards in a {match.duration_min}-minute game; the middle player among {baseline.scope} placed {baseline.control_wards.median}, and only {baseline.control_wards.pct_below}% placed fewer. Control wards reveal enemy wards and keep your team's vision safer.", "Place more control wards")
    return out
```
replace with:
```python
        add("tip", "control", 7, "You placed {player.control_wards} control wards in a {match.duration_min}-minute game; the middle player among {baseline.scope} placed {baseline.control_wards.median}, and only {baseline.control_wards.pct_below}% placed fewer. Control wards reveal enemy wards and keep your team's vision safer.", "Place more control wards")
    out.extend(lessons.insights(f))  # brief section H: only when lessons were attached to the facts (build_entry with a known rank)
    return out
```

**Edit: demo/engine.py** (3 of 3: `build_entry` takes the rank and the Data Dragon names)
```python
def build_entry(mid, match, timeline, puuid, items_db, ddver):
    """One page entry (rule-based report + chart data) for a player in a match. Returns (entry, facts, insights)."""
    f = analyze(match, timeline, puuid, items_db)
    f["params"]["cp1b"] = 20  # second build checkpoint (minute), shown in item text
    try:
```
replace with:
```python
def build_entry(mid, match, timeline, puuid, items_db, ddver, rank_group=None, names=None):
    """One page entry (rule-based report + chart data) for a player in a match. Returns (entry, facts, insights).
    rank_group (e.g. 'GOLD', optional) switches on rank-band baselines and lessons from higher ranks; names = ddnames.Names (needed for lessons)."""
    f = analyze(match, timeline, puuid, items_db)
    f["params"]["cp1b"] = 20  # second build checkpoint (minute), shown in item text
    rankbands.set_rank(f, rank_group)
    if rank_group and names is not None:
        row = lessonrows.row_for(match, timeline, items_db, names, f["player"]["champion"], rank_group)
        if row:
            lessons.attach(f, row, rank_group)
    try:
```

- [ ] **Step 5: Run every test**

Run each and check the last line:
```bash
for t in test_coach_lessons test_engine_rank test_lessons test_rankbaselines test_rankbands test_coach test_coach_loop test_fightfacts test_fightrules test_fightnote test_fight_eval; do printf "%s: " $t; python demo/$t.py 2>&1 | tail -1; done
```
Expected: `9/9`, `3/3`, `10/10`, `7/7`, `8/8`, `14/14`, `3/3`, `17/17`, `14/14`, `23/23`, `10/10` tests passed.
Then: `git diff --stat demo/engine.py` must show 3 hunks and no whole-file change (if every line shows as changed, the line endings were rewritten: undo with `git checkout demo/engine.py` and redo with the Edit tool).

- [ ] **Step 6: Commit**

```bash
git add demo/coach.py demo/engine.py demo/test_coach_lessons.py demo/test_engine_rank.py
git commit -m "coach: brief section H (lessons from higher ranks), extra gate vocabulary, causal wording banned in H; engine: rank-aware build_entry" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
```

**Not wired in this plan (on purpose, listed for the next plans):** `demo/eval_llm.py` still builds briefs without a rank and with the default vocabulary, so it never produces section H; `demo/app.py` calls `build_entry` without `rank_group`/`names` (a live user's rank needs a league-v4 call by puuid, then `rankbands.tier_to_group`). Plan 4 must, for every training and test brief: draw matches only from the brief set (`rankbands.split_of(mid) == "brief"`), set the rank from `matches.grp`, attach lessons, and build the vocabulary with `extra=ddnames.vocab_extra(names, items_db)`. `demo/measure_brief_h.py` (Task 6) shows the exact calls.

---

### Task 5: Build the tables on Dataset v1 and commit the aggregates

**Files:**
- Generate (committed): `demo/rulebook/tables/v1/baselines.json`, `demo/rulebook/tables/v1/lessons.json`
- Generate (private, git-ignored): `dataset/rulebook/lesson_rows.csv`

Expected time from the prototype (`V-OBS`, same machine, CPU only, 4 workers): baselines 8 s; lesson rows 259 s for the 15,154 table-set matches (17 ms per match); lesson table 10 s. Total about 5 minutes. Do not start it while another CPU-heavy job runs.

- [ ] **Step 1: Build the rank-band baseline table**

Run: `python demo/rankbaselines.py`
Expected (prototype output):
```
table set: 15154 matches, 151531 player rows; rows per band {'iron_silver': 56915, 'gold_emerald': 56837, 'diamond_plus': 37779}
champion x role (n >= 40): 319; champion x role x band (n >= 100): 477; role x band: 15
wrote ...\demo\rulebook\tables\v1\baselines.json
```
(about 1.3 MB). The numbers depend only on Dataset v1 and the split, so they should match exactly; if they do not, stop and find out why.

- [ ] **Step 2: Extract the lesson rows for the whole table set**

Run: `python demo/lessonrows.py --workers 4`
Expected: progress lines every 1,000 matches, then `15154 matches -> 151531 rows, 0 match errors, ... s`.

- [ ] **Step 3: Build the lesson table**

Run: `python demo/lessontable.py`
Expected (prototype output, groups kept / groups seen, and in brackets the number of differing measures stored):
```
151531 table-set rows, patches ['16.14', '16.15', '16.16', '16.17', '16.18', '16.19', '16.20']
source start | rows | level 1 kept/seen (measures) | level 2 | level 3
BRONZE       | 132723 | 106/22276 (335) | 454/2999 (1010) | 279/759 (533)
SILVER       | 113523 | 64/21004 (208) | 414/2903 (928) | 264/736 (504)
GOLD         |  94616 | 44/19478 (151) | 359/2782 (838) | 251/711 (496)
PLATINUM     |  75878 | 30/17586 (106) | 301/2635 (703) | 234/690 (491)
EMERALD      |  56888 | 12/15358 (44) | 232/2439 (581) | 207/656 (424)
DIAMOND      |  37779 | 0/12616 (0) | 150/2199 (420) | 176/611 (403)
MASTER_PLUS  |  18759 | 0/8574 (0) | 43/1818 (131) | 97/541 (256)
wrote ...\demo\rulebook\tables\v1\lessons.json (757 KB)
```
Reading: exact matchups almost never have 30 winners and 30 losers (0 for players whose source is Diamond or Master+), as the S-040 spec predicted; level 2 (champion vs class) carries most lessons.

- [ ] **Step 4: Check that nothing private is about to be committed**

Run: `git status --short`
Expected: only `?? demo/rulebook/` (the two JSON files) besides any unrelated untracked research files; `dataset/` must not appear.
Run: `python -c "import json,sys; sys.path.insert(0,'demo'); import rankbands; [rankbands.assert_clean(json.load(open(f'demo/rulebook/tables/v1/{n}.json',encoding='utf-8'))) for n in ('baselines','lessons')]; print('clean')"`
Expected: `clean`.
Run: `grep -c "EUW1_" demo/rulebook/tables/v1/*.json`
Expected: `0` for both files (no match ids in the tables).

- [ ] **Step 5: Re-run the gate tests now that the band table exists**

Run: `python demo/test_coach.py | tail -1`
Expected: `14/14 tests passed` (the lookup now reads the band table; the demo games have no rank, so the old ladder is used).

- [ ] **Step 6: Commit the tables only**

```bash
git add demo/rulebook/tables/v1/baselines.json demo/rulebook/tables/v1/lessons.json
git commit -m "rulebook tables v1: rank-band baselines and higher-rank lessons from the Dataset v1 table set (aggregates only)" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
```

---

### Task 6: Measure the effect of section H on brief length (no model)

**Files:**
- Create: `demo/measure_brief_h.py`

- [ ] **Step 1: Create the script**

**File: demo/measure_brief_h.py**
```python
"""Offline measurement (no model): how much longer does section H make the post-match prompt, and how often do lessons fire?

Samples N players from the BRIEF set only (rankbands.split_of == 'brief', never used to build the tables), one random participant per
match, rank group = the match's group in dataset/state.db (a proxy for nine of the ten players, CLAUDE.md S-043). For each player the
brief is built twice with the same rank-band baselines: without lessons and with lessons. Prompt = coach.SYSTEM + brief text (the system
prompt already includes rule 9 and the H mention in both cases, so the difference is the H items alone). Tokens ~ characters / 4
(an approximation; the real tokenizer is not run). Prints aggregates only; no identifiers.
Usage: python demo/measure_brief_h.py [--n 200] [--seed 11]
"""
import argparse, collections, gzip, json, random, sqlite3, statistics, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import baseline_lookup, coach, ddnames, lessonrows, lessons, rankbands
from analyze import analyze
from engine import rules, pick, classify_items
from items import load_items

ROOT = pathlib.Path(__file__).resolve().parent.parent
DS = ROOT / "dataset"


def brief_players(n, seed):
    db = sqlite3.connect(f"file:{DS / 'state.db'}?mode=ro", uri=True)
    try:
        ids = sorted(db.execute("select match_id, grp from matches where status='done'"))
    finally:
        db.close()
    ids = [(m, g) for m, g in ids if rankbands.split_of(m) == "brief"]
    rng = random.Random(seed)
    out = []
    for mid, grp in rng.sample(ids, n):
        match = json.loads(gzip.open(DS / "raw" / f"{mid}.match.json.gz").read())
        out.append((mid, grp, rng.choice(match["info"]["participants"])["participantId"]))
    return out


def q(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p * len(xs)))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--seed", type=int, default=11)
    a = ap.parse_args()
    tab = lessons.table()
    if tab is None:
        sys.exit(f"missing {lessons.PATH}: build it first (lessonrows.py, then lessontable.py)")
    names = ddnames.Names.load()
    dbs, vocab, rows_out, errors = {}, None, [], 0
    for mid, grp, pid in brief_players(a.n, a.seed):
        try:
            m = json.loads(gzip.open(DS / "raw" / f"{mid}.match.json.gz").read())
            t = json.loads(gzip.open(DS / "raw" / f"{mid}.timeline.json.gz").read())
            k = ".".join(m["info"]["gameVersion"].split(".")[:2])
            dbs.setdefault(k, load_items(m["info"]["gameVersion"])[0])
            if vocab is None:
                vocab = coach.Vocab(dbs[k], extra=ddnames.vocab_extra(names, dbs[k]))
            p = next(x for x in m["info"]["participants"] if x["participantId"] == pid)
            f = analyze(m, t, p["puuid"], dbs[k])
            f["params"]["cp1b"] = 20
            rankbands.set_rank(f, grp)
            f["baseline"] = baseline_lookup.context(f)
            before = coach.make_brief(f, classify_items(rules(f)), vocab, pick)
            row = lessonrows.row_for(m, t, dbs[k], names, f["player"]["champion"], grp)
            found = lessons.find(tab, row, grp) if row else []
            if row:
                lessons.attach(f, row, grp, tab)
            after = coach.make_brief(f, classify_items(rules(f)), vocab, pick)
            h = [i for i in after["items"] if i["id"].startswith("H")]
            echo = {"opening": "A game to learn from.", "closing": "Keep going.", "went_well": [], "team_context": [], "work_on": [],
                    "build_checks": [], "lessons": [{"ref": i["id"], "text": i["text"]} for i in h]}
            gate = coach.check(echo, {**after, "items": h}, vocab)  # the brief's own H sentences must pass the gate unchanged
            rows_out.append({"h_gate_violations": [v["type"] for v in gate["violations"]],
                             "before": len(coach.SYSTEM) + len(coach.brief_text(before)) + 1,
                             "after": len(coach.SYSTEM) + len(coach.brief_text(after)) + 1,
                             "words_before": len(coach.brief_text(before).split()), "words_after": len(coach.brief_text(after).split()),
                             "found": len(found), "shown": len([i for i in after["items"] if i["id"].startswith("H")]),
                             "levels": [x["level"] for x in found], "shown_levels": [x["level"] for x in f.get("lessons", [])],
                             "measures": [x["measure"] for x in f.get("lessons", [])], "band_level": (f["baseline"] or {}).get("level"),
                             "grp": grp})
        except Exception as e:
            errors += 1
            print("error:", type(e).__name__, str(e)[:80])
    n = len(rows_out)
    b, af = [r["before"] for r in rows_out], [r["after"] for r in rows_out]
    print(f"{n} brief-set players ({errors} errors); prompt = system ({len(coach.SYSTEM)} chars) + brief")
    print(f"prompt chars before H: median {statistics.median(b):.0f}, p95 {q(b, .95)}, max {max(b)}  (~tokens /4: {statistics.median(b) / 4:.0f}, {q(b, .95) / 4:.0f}, {max(b) / 4:.0f})")
    print(f"prompt chars with H:   median {statistics.median(af):.0f}, p95 {q(af, .95)}, max {max(af)}  (~tokens /4: {statistics.median(af) / 4:.0f}, {q(af, .95) / 4:.0f}, {max(af) / 4:.0f})")
    d = [x - y for x, y in zip(af, b)]
    print(f"added by H: median {statistics.median(d):.0f} chars, max {max(d)} (~{statistics.median(d) / 4:.0f} / {max(d) / 4:.0f} tokens); "
          f"brief words median {statistics.median(r['words_before'] for r in rows_out):.0f} -> {statistics.median(r['words_after'] for r in rows_out):.0f}")
    print(f"players with >= 1 lesson firing: {sum(r['found'] > 0 for r in rows_out)}/{n}; lessons firing per player: "
          f"{dict(sorted(collections.Counter(r['found'] for r in rows_out).items()))}; H items shown: {dict(sorted(collections.Counter(r['shown'] for r in rows_out).items()))}")
    print("group level of fired lessons (1 exact matchup, 2 vs class, 3 champion in role):", dict(sorted(collections.Counter(x for r in rows_out for x in r["levels"]).items())))
    print("group level of shown lessons:", dict(sorted(collections.Counter(x for r in rows_out for x in r["shown_levels"]).items())))
    print("measures shown:", dict(collections.Counter(x for r in rows_out for x in r["measures"]).most_common()))
    print("players with a lesson by rank group:", {g: f"{sum(r['found'] > 0 for r in rows_out if r['grp'] == g)}/{sum(r['grp'] == g for r in rows_out)}" for g in rankbands.GROUPS})
    print("gate on the brief's own H sentences (expect none):", dict(collections.Counter(v for r in rows_out for v in r["h_gate_violations"])) or "no violations")
    print("baseline ladder level used:", dict(sorted(collections.Counter(r["band_level"] for r in rows_out).items(), key=lambda kv: str(kv[0]))))


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Run it on 200 brief-set players**

Run: `python demo/measure_brief_h.py --n 200 --seed 11`
Expected (prototype output with exactly the code above, `V-OBS`, 14 s):
```
200 brief-set players (0 errors); prompt = system (1794 chars) + brief
prompt chars before H: median 3528, p95 4094, max 4302  (~tokens /4: 882, 1024, 1076)
prompt chars with H:   median 3745, p95 4438, max 4774  (~tokens /4: 936, 1110, 1194)
added by H: median 234 chars, max 498 (~58 / 124 tokens); brief words median 326 -> 360
players with >= 1 lesson firing: 118/200; lessons firing per player: {0: 82, 1: 55, 2: 36, 3: 18, 4: 8, 5: 1}; H items shown: {0: 82, 1: 55, 2: 63}
group level of fired lessons (1 exact matchup, 2 vs class, 3 champion in role): {1: 16, 2: 145, 3: 57}
group level of shown lessons: {1: 11, 2: 122, 3: 48}
measures shown: {'gold10': 59, 'deaths10': 29, 'cs10': 29, 'first_item_min': 28, 'kp': 13, 'wards10': 9, 'boots_min': 7, 'first_item': 3, 'boots': 2, 'spells': 1, 'keystone': 1}
players with a lesson by rank group: {'IRON': '21/30', 'BRONZE': '21/30', 'SILVER': '17/24', 'GOLD': '16/30', 'PLATINUM': '16/21', 'EMERALD': '11/20', 'DIAMOND': '9/25', 'MASTER_PLUS': '7/20'}
gate on the brief's own H sentences (expect none): no violations
baseline ladder level used: {1: 168, 2: 18, 3: 14}
```

**What it implies (chars/4 is an approximation, not a tokenizer count):** section H adds about 58 tokens at the median and at most about 124 per prompt; the longer `SYSTEM` adds about 66 more to every prompt (1,530 → 1,794 characters). The measured Qwen3-8B report prompt was 911 tokens on average (day-1 check) and the estimate here before H is 882 at the median, so the approximation is close. With H the largest prompt is about 1,194 tokens; with the largest output seen so far (918 tokens, S-041) that is about 2,110 tokens, below the roughly 2,972-token limit for QLoRA of an 8B model on 8 GB (Unsloth, `V-WEB`). Re-measure with the real tokenizer before training (Plan 4), as the spec requires.

**Things the owner should see (from this run, associations only):**
- Lessons fire for 59% of players (118/200), less often at high ranks (Diamond 9/25, Master+ 7/20), because their only source is Master+ games. The spec's thresholds were kept; no change is proposed.
- Exact-matchup lessons are rare (16 of 218 fired); most come from "champion vs opponent class" (145) and "champion in role" (57), as the S-040 spec predicted.
- The measures that fire most are `gold10` (59 of 181 shown), `deaths10` and `cs10`. Gold and deaths at minute 10 are partly **outcomes of the early game, not choices**; winners being ahead at minute 10 is close to the result itself. This is an association, and the text never claims cause, but the owner may want to drop `gold10` (and possibly `deaths10`) from the lesson measures before the briefs are frozen (new open question, see Task 7). Choice lessons (keystone, spells, items, boots, first max) fire rarely (7 of 181).

- [ ] **Step 3: Commit the script**

```bash
git add demo/measure_brief_h.py
git commit -m "measure_brief_h: offline brief-length and lesson-firing measurement on 200 brief-set players (no model)" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
```

---

### Task 7: Record the results in `CLAUDE.md`

**Files:**
- Modify: `CLAUDE.md` (S-043 entry; decision and open-question lists)

- [ ] **Step 1: Re-read `CLAUDE.md` right before editing** (it has been edited on two machines and by parallel sessions; S-028/S-029 record two overwrites). Find the S-043 entry and its line starting `- **Plan 2 (rank bands + higher-rank lessons), being written`.

- [ ] **Step 2: Replace that bullet with the following (copy the numbers from your own Task 5 and Task 6 output if they differ, and say so)**

```markdown
- **Plan 2 (rank bands + higher-rank lessons) BUILT** (`docs/superpowers/plans/2026-11-07-rank-bands-and-lessons.md`; owner chose this order 2026-11-07 because champion picks need per-player mastery that Dataset v1 lacks). New: `demo/rankbands.py`, `rankbaselines.py`, `ddnames.py`, `lessonrows.py`, `lessontable.py`, `lessons.py`, `measure_brief_h.py`; `baseline_lookup.py` replaced (rank-band ladder, same keys plus `level`, `band`); `coach.py` section H (kind `lesson`, ids H1–H2, at most 2; `lessons` list in the schema; causal wording banned in H; `Vocab(extra=...)` adds runes, summoner spells, upgraded boots, Q/W/E to the name check; `SYSTEM` 1,530 → 1,794 characters); `engine.build_entry(..., rank_group, names)`. Tests: `test_rankbands` 8, `test_rankbaselines` 7, `test_lessons` 10, `test_coach_lessons` 9, `test_engine_rank` 3; all older tests still pass (14, 3, 17, 14, 23, 10).
  - **Leakage rule (PROPOSED, P2-1):** hash split by match id, `sha1(match_id) % 4 == 0` = brief set (4,846 matches), else table set (15,154). Tables use only the table set; training briefs and the 300-brief test must come only from the brief set. The patch split (16.14–16.18 vs 16.19–16.20) was rejected after measuring that only 385 Master+ matches fall in 16.14–16.18 (Master+ games sit mostly in 16.19–16.20).
  - **Tables (`V-OBS`, committed, aggregates only, `demo/rulebook/tables/v1/`):** table set 15,154 matches / 151,531 player rows; rows per band Iron–Silver 56,915, Gold–Emerald 56,837, Diamond+ 37,779; 477 champion × role × band groups with n ≥ 100 (S-040 ladder), 319 champion × role groups with n ≥ 40. Lesson rows extracted in 259 s (0 errors). Lesson groups kept (≥ 30 winners and ≥ 30 losers): for Bronze-and-above sources 106 exact matchups / 454 champion-vs-class / 279 champion-in-role; for Master+ 0 / 43 / 97. Thresholds as in the S-040 spec (¼ IQR, 15 points), unchanged.
  - **Brief length (`V-OBS`, 200 brief-set players, no model; tokens = characters / 4, an approximation):** prompt median 882 → 936 tokens, p95 1,024 → 1,110, max 1,076 → 1,194; H adds about 58 tokens at the median, 124 at most. Fits the roughly 2,972-token QLoRA limit with room for the output; re-measure with the real tokenizer before training (Plan 4).
  - **Lesson firing (`V-OBS`, same 200):** 118/200 players get at least one lesson (Diamond 9/25, Master+ 7/20); fired lessons by level: exact matchup 16, vs class 145, champion in role 57; shown measures led by `gold10` 59, `deaths10` 29, `cs10` 29, `first_item_min` 28; choice measures (keystone, spells, items, boots, first max) only 7. The brief's own H sentences pass the gate (0 violations). Associations only; the text never says the behaviour caused the win.
  - **Not wired yet:** `eval_llm.py` and `app.py` do not pass a rank or the extra vocabulary (Plan 4 / Plan 5); a live user's rank needs league-v4 by puuid.
```

- [ ] **Step 3: Add the question after OQ-24 in §11 (use the next free number; it was OQ-25 when this plan was written). The owner already answered it on 2026-11-07 ("keep them"), so it is recorded as resolved**

```markdown
- **OQ-25** *(RESOLVED S-043, owner 2026-11-07: keep both as lesson measures)* (S-043, Plan 2) **Should `gold10` and `deaths10` stay lesson measures?** In 200 brief-set players they were 88 of the 181 lessons shown (`gold10` 59, `deaths10` 29). Gold and deaths at minute 10 are largely early-game outcomes rather than choices, so "winners above your rank had more gold at minute 10" says little the player can act on; the owner chose to keep them anyway. Revisit if the owner's spot check of the notes or the user study shows these lessons are not useful.
```

- [ ] **Step 4: Update the "Next free IDs" line at the end of S-043** (OQ-25 is now used → next open question OQ-26).

- [ ] **Step 5: Commit**

```bash
git add CLAUDE.md
git commit -m "CLAUDE.md: Plan 2 results (rank-band tables, lessons, brief length), leakage rule, OQ-25" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
```

Do not push without the owner's explicit OK.

---

## Self-review (done by the plan author)

**Brief/spec coverage:** A (rank-band baselines, ladder, unchanged keys, band in scope, identifier refusal) → Tasks 1–2; B (lessons from all groups above, Master+ with Master+, three group levels, numeric and choice measures with the spec thresholds, losers'-side rule, no causal text, per-level report, data-volume check, leakage rule) → Tasks 1, 3, 5, 6 and decision P2-1; C (section H in schema, sections, prompt, brief, gate; cap of 2; rune and spell names in the gate) → Task 4; D (brief length before/after on 200 players with the chars/4 caveat) → Task 6; E (full build with time from a measured slice, commit only aggregates, CLAUDE.md text) → Tasks 5 and 7.

**Deviations from the S-040 spec, stated plainly:** the lesson window is all table-set patches (16.14–16.20), not "up to 6 patches minus games before a champion or item change", because buff/nerf tracking is not built (Plan 3); the baseline table is one pooled window (`v1`), not per patch (per-patch windows were not in this plan's brief); the rank of nine of ten players is the match's group (a proxy, 84% exact).

**Placeholder scan:** every code step has complete code; the only values not known in advance are the run outputs, and those steps give the prototype output to compare with.

**Type and name consistency:** lesson rows carry `lessonrows.FIELDS`; `lessontable.build` reads exactly `NUMERIC` and `CHOICE` from them and writes `tables[source][level][key] = {nw, nl, m}`; `lessons.find` reads that structure and returns dicts with `measure, level, scope, n_win, n_lose, minute, kind, label, win/lose or best/win_share/lose_share, you, score`, which `lessons.insights` turns into `{lessons.k.*}` placeholders that `coach.plain` and `engine.fill` resolve; `coach.make_brief` picks kind `lesson` into ids `H1`, `H2`; `coach.check` maps section `lessons` to prefix `H`. `rankbands.PARAMS` holds every threshold used by the table builder, the lookup and the brief cap.
