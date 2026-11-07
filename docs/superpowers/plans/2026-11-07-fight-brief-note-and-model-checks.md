# Fight Brief, Fight Note and Day-1 Model Checks: Implementation Plan (Plan 1 of 5)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the fight-level reasoning input and output (fight facts, fight rules, fight brief, fight-note gate), a way to evaluate any local model on them, and run the day-1 model checks (N10) that confirm or change the models the rest of the week builds on.

**Architecture:** Rules in code turn one fight window of a Match-V5 timeline into numbered findings (`fightfacts.py`, `fightrules.py`). A local LLM picks and ranks the main factors and explains how they may connect (`fightnote.py`); a gate checks facts and tone, not judgement. The retry loop in `demo/coach.py` is shared by the post-match report and the fight note. Evaluation and comparison scripts work on resumable JSONL records, as `demo/eval_llm.py` already does.

**Tech Stack:** Python 3.13 (standard library only for everything new), Ollama (local server, models `qwen3:8b`, `qwen3:4b`, `gemma4:e4b`, `qwen3-vl:8b`), the existing `vision/` and `demo/` modules. Tests use the repo's own style: a test file is a script that prints PASS/FAIL (`vision/testkit.py`).

**Spec:** `docs/superpowers/specs/2026-11-07-finetuned-coach-fight-notes-design.md` (decisions N1 to N10). This plan covers its sections 1a, 2, the fight half of 3, the model-check half of 4, and day 1 of 5.

**Not in this plan (written when reached, each produces working software on its own):**
- Plan 2: rank bands, higher-rank lessons, per-patch baselines and rolling window (spec section 3, rows 2 and 3).
- Plan 3: champion picks, then buff/nerf tracking (rows 4 and 5, first to be cut).
- Plan 4: brief-length measurement, freeze, training-data generation, QLoRA, the 300-brief comparison and the keep-or-drop rule (spec section 4).
- Plan 5: report page with clips and fight notes, then the untuned VLM highlight step (spec section 6).

**Ground rules (from `CLAUDE.md`):** never present a planned thing as a result; label our own choices PROPOSED; never commit `.riot_key`, `dataset/`, clips, frames or anything with Riot IDs or PUUIDs; ask before installs or model downloads beyond those named here (the owner approved the day-1 downloads); append a session entry to `CLAUDE.md` at the end (Task 10).

**Commit trailer:** every commit in this plan ends with `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>` (shown as a second `-m` argument).

---

## File structure

| File | Create or modify | Responsibility |
|---|---|---|
| `demo/coach.py` | modify | Split the retry loop out of `generate` into `generate_task` (shared by report and fight note) |
| `demo/test_coach_loop.py` | create | Tests for the shared loop |
| `demo/fixture_fight.py` | create | Synthetic 10-player match + timeline used by all fight tests |
| `demo/fightfacts.py` | create | Facts for one fight window (exact vs approximate numbers) |
| `demo/test_fightfacts.py` | create | Tests for the above |
| `demo/fightrules.py` | create | Rules, numbered findings, brief and brief text |
| `demo/test_fightrules.py` | create | Tests for the above |
| `demo/fightnote.py` | create | Prompt, schema, gate (`check_note`), `agrees`, `generate_note` |
| `demo/test_fightnote.py` | create | Tests for the above |
| `demo/fightdata.py` | create | Sampling fight windows from Dataset v1 |
| `demo/validate_fight_rules.py` | create | Association check of each fight rule on Dataset v1 |
| `demo/eval_fight_llm.py` | create | Resumable fight-note evaluation of a local model |
| `demo/compare_runs.py` | create | Paired comparison of two evaluation runs with the N10 rule |
| `demo/test_fight_eval.py` | create | Tests for the two scripts above |
| `research/fight_rule_validity_<date>.md` | create (generated) | Output of the validation script |
| `research/llm_eval/day1_*.jsonl`, `research/llm_eval/fight_day1_*.jsonl` | create (generated) | Day-1 evaluation records |
| `research/vision_eval/results_pilot.*`, `research/vision_eval/answers/ollama_qwen3-vl_8b/` | modify/create (generated) | Qwen3-VL-8B on the pilot fights |
| `docs/superpowers/specs/2026-11-07-finetuned-coach-fight-notes-design.md` | modify | Section 1b: day-1 results |
| `CLAUDE.md` | modify | Session entry, decision, resolved open questions |

All commands run from the repo root `c:\Users\Bedon\Desktop\bachproj` (Git Bash). Test files are run as `python demo/test_x.py`.

---

### Task 0: Preflight (Ollama server, one model download, GPU)

**Files:** none changed.

- [ ] **Step 1: Start the Ollama server (it is installed but not running)**

Run (PowerShell):
```powershell
Start-Process -FilePath "$env:LOCALAPPDATA\Microsoft\WinGet\Links\ollama.exe" -ArgumentList "serve" -WindowStyle Hidden
Start-Sleep -Seconds 5
ollama list
```
Expected: a table that includes `qwen3:8b`, `gemma4:e4b` and `qwen3-vl:8b`. If `ollama list` still says it cannot connect, wait 10 seconds and run it again. The server is local only; nothing is sent outside this machine.

- [ ] **Step 2: Download Qwen3-4B (the only model not yet on this machine)**

Run: `ollama pull qwen3:4b`
Expected: ends with `success`. Then `ollama list` shows `qwen3:4b`.

- [ ] **Step 3: Check the GPU is free enough**

Run: `nvidia-smi --query-gpu=memory.used,memory.total --format=csv`
Expected: memory used below about 3,000 MiB of 8,192 MiB (it was 2,534 MiB on 2026-11-07). If a game, browser or other GPU app is open, close it before Task 8; evaluation speed and out-of-memory errors depend on it.

- [ ] **Step 4: Confirm the baseline tests pass before changing anything**

Run: `python demo/test_coach.py`
Expected: last line `14/14 tests passed`.
Run: `python vision/test_fights.py`
Expected: last line ends `tests passed` with no FAIL.

---

### Task 1: Share the retry loop between report and fight note

**Files:**
- Modify: `demo/coach.py` (the `generate` function at the end of the file)
- Create: `demo/test_coach_loop.py`

- [ ] **Step 1: Write the failing test**

**File: demo/test_coach_loop.py**
```python
"""Tests for the retry loop shared by every task in demo/coach.py (generate_task) and for coach.generate on top of it. Fake model, no GPU."""
import pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import coach, testkit

VOCAB = coach.Vocab({}, {"Lux": "Lux"})
BRIEF = {"context": "Test match.", "ctx_numbers": [], "ctx_names": [], "items": []}
REPORT = {"opening": "A good game to learn from.", "closing": "Keep going.", "went_well": [], "team_context": [], "work_on": [], "build_checks": []}


def test_report_generate_still_works_after_the_loop_was_shared():
    res = coach.generate(BRIEF, VOCAB, "fake", chat=lambda *a, **k: (REPORT, "raw", {"seconds": 0.1}))
    assert res["fallback"] is False and res["report"] == REPORT and len(res["attempts"]) == 1


def test_generate_task_retries_with_the_violations_then_succeeds():
    calls = []

    def chat(model, system, user, schema, temperature=0.2, seed=7):
        calls.append((system, user, seed))
        return ({"answer": "bad"} if len(calls) == 1 else {"answer": "good"}), "raw", {"seconds": 0.1}
    check = lambda r: {"ok": r == {"answer": "good"}, "violations": [{"type": "demo", "where": "answer", "detail": "not good"}], "stats": {}}
    res = coach.generate_task("USER", "SYSTEM", {}, check, "fake", chat=chat)
    assert res["fallback"] is False and len(res["attempts"]) == 2 and res["report"] == {"answer": "good"}
    assert calls[0][:2] == ("SYSTEM", "USER") and "demo: not good" in calls[1][1] and calls[1][2] == calls[0][2] + 1


def test_generate_task_falls_back_when_every_attempt_fails():
    check = lambda r: {"ok": False, "violations": [{"type": "demo", "where": "x", "detail": "no"}], "stats": {}}
    res = coach.generate_task("U", "S", {}, check, "fake", retries=1, chat=lambda *a, **k: ({}, "raw", {"seconds": 0.1}))
    assert res["fallback"] is True and res["report"] is None and len(res["attempts"]) == 2


testkit.run(globals())
```

- [ ] **Step 2: Run it to verify it fails**

Run: `python demo/test_coach_loop.py`
Expected: `test_generate_task_*` FAIL with `AttributeError: module 'coach' has no attribute 'generate_task'`; the first test PASSES (the old `generate` works); last line `1/3 tests passed`.

- [ ] **Step 3: Refactor `generate` in `demo/coach.py`**

Replace this block (the whole old `generate` function header and the lines down to the `gate = check(...)` line):
```python
def generate(brief, vocab, model, retries=2, seed=7, temperature=0.2, chat=llm.chat):
    """Returns {'report', 'gate', 'attempts': [...], 'fallback': bool}. attempts[0] is the model's raw first try."""
    user = brief_text(brief)
    attempts, feedback = [], ""
    for k in range(retries + 1):
        msg = user + (f"\n\nYOUR PREVIOUS ANSWER BROKE THESE RULES, fix them and keep everything else:\n{feedback}" if feedback else "")
        parsed, raw, st = chat(model, SYSTEM, msg, SCHEMA, temperature=temperature, seed=seed + k)
        gate = check(parsed, brief, vocab)
```
with:
```python
def generate_task(user, system, schema, check_fn, model, retries=2, seed=7, temperature=0.2, chat=llm.chat):
    """The retry loop shared by every task (report, fight note). check_fn(parsed) -> gate dict like check().
    Returns {'report', 'gate', 'attempts': [...], 'fallback': bool}. attempts[0] is the model's raw first try."""
    attempts, feedback = [], ""
    for k in range(retries + 1):
        msg = user + (f"\n\nYOUR PREVIOUS ANSWER BROKE THESE RULES, fix them and keep everything else:\n{feedback}" if feedback else "")
        parsed, raw, st = chat(model, system, msg, schema, temperature=temperature, seed=seed + k)
        gate = check_fn(parsed)
```
Then replace the last line of the file:
```python
    return {"report": None, "gate": attempts[-1]["gate"], "attempts": attempts, "fallback": True}
```
with:
```python
    return {"report": None, "gate": attempts[-1]["gate"], "attempts": attempts, "fallback": True}


def generate(brief, vocab, model, retries=2, seed=7, temperature=0.2, chat=llm.chat):
    """Post-match report: same result and behaviour as before the loop was shared."""
    return generate_task(brief_text(brief), SYSTEM, SCHEMA, lambda r: check(r, brief, vocab), model, retries, seed, temperature, chat)
```

- [ ] **Step 4: Run both test files**

Run: `python demo/test_coach_loop.py`
Expected: `3/3 tests passed`.
Run: `python demo/test_coach.py`
Expected: `14/14 tests passed` (the existing gate tests are unchanged).

- [ ] **Step 5: Commit**

```bash
git add demo/coach.py demo/test_coach_loop.py
git commit -m "coach: share the retry loop between report and fight note (generate_task)" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
```

---

### Task 2: Fight facts

**Files:**
- Create: `demo/fixture_fight.py`, `demo/test_fightfacts.py`, `demo/fightfacts.py`

- [ ] **Step 1: Write the fixture and the failing tests**

**File: demo/fixture_fight.py**
```python
"""Synthetic match + timeline for the fight tests: 10 players, one fight at about minute 10, no files, no network.

Players 1-5 are the player's team (the player is 1, Lux); 6-10 are the enemy team. Positions are constant over the whole game, so
interpolation is trivial and every expectation in the tests can be checked by hand.
Default layout: the fight is at (8000, 8000). The player (1) and ally 2 are there, allies 3-5 are far away; enemies 6-8 are there,
9-10 are far away. So 2 champions of the player's side are near against 3 enemies.
"""
CHAMPS = ["Lux", "Kayn", "Ezreal", "Morgana", "Gangplank", "Vex", "Caitlyn", "Rammus", "Malzahar", "Tryndamere"]
FAR_US, FAR_THEM, FIGHT = (1000, 1000), (14000, 14000), (8000, 8000)
DEFAULT_POS = {1: FIGHT, 2: (8200, 8000), 3: FAR_US, 4: FAR_US, 5: FAR_US, 6: (8100, 8100), 7: (8100, 7900), 8: (7900, 8100), 9: FAR_THEM, 10: FAR_THEM}


def make_world(positions=None, levels=None, total_gold=None, current_gold=None, events=(), minutes=30, duration=1800):
    pos = {**DEFAULT_POS, **(positions or {})}
    lvl = {q: 9 for q in range(1, 11)}
    lvl.update(levels or {})
    gold = {q: 5000 for q in range(1, 11)}
    gold.update(total_gold or {})
    cur = {q: 100 for q in range(1, 11)}
    cur.update(current_gold or {})
    ps = [{"participantId": i + 1, "championName": c, "teamId": 100 if i < 5 else 200, "puuid": f"p{i + 1}"} for i, c in enumerate(CHAMPS)]
    match = {"metadata": {"matchId": "TEST_1"}, "info": {"gameDuration": duration, "gameVersion": "16.21.1", "participants": ps}}
    frames = []
    for k in range(minutes + 1):
        pf = {str(q): {"position": {"x": pos[q][0], "y": pos[q][1]}, "level": lvl[q], "totalGold": gold[q], "currentGold": cur[q]} for q in range(1, 11)}
        frames.append({"timestamp": k * 60000, "participantFrames": pf, "events": []})
    for e in events:
        frames[min(int(e["timestamp"] // 60000), minutes)]["events"].append(e)
    return match, {"info": {"frames": frames}}


def kill(t_s, killer, victim, assists=(), pos=FIGHT):
    return {"type": "CHAMPION_KILL", "timestamp": int(t_s * 1000), "killerId": killer, "victimId": victim,
            "assistingParticipantIds": list(assists), "position": {"x": pos[0], "y": pos[1]}}


def ward(t_s, creator):
    return {"type": "WARD_PLACED", "timestamp": int(t_s * 1000), "creatorId": creator}


def elite(t_s, killer, team, pos=FIGHT, kind="DRAGON", sub="FIRE_DRAGON"):
    return {"type": "ELITE_MONSTER_KILL", "timestamp": int(t_s * 1000), "killerId": killer, "killerTeamId": team,
            "assistingParticipantIds": [], "monsterType": kind, "monsterSubType": sub, "position": {"x": pos[0], "y": pos[1]}}


# the standard lost fight: the enemy kills the player first (t=600), then an ally (t=602); the team gets one kill back (t=604)
LOST_FIGHT = [kill(600, 6, 1, assists=[7]), kill(602, 7, 2), kill(604, 3, 6)]
```

**File: demo/test_fightfacts.py**
```python
"""Tests for demo/fightfacts.py on the synthetic world (no dataset, no model)."""
import pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import fights, fightfacts, fixture_fight as fx, testkit


def facts_for(**world):
    match, tl = fx.make_world(**world)
    wins = fights.fight_windows(match, tl, 1)
    assert wins, "the scenario must produce a fight window for player 1"
    return fightfacts.fight_facts(match, tl, 1, wins[0])["fight"]


def test_counts_and_outcome():
    f = facts_for(events=fx.LOST_FIGHT)
    assert (f["team_kills"], f["enemy_kills"], f["outcome"]) == (1, 2, "lost")
    assert (f["my_kills"], f["my_assists"], f["my_deaths"], f["died"], f["involved"]) == (0, 0, 1, True, True)


def test_first_kill_goes_to_the_enemy():
    f = facts_for(events=fx.LOST_FIGHT)
    assert f["first_kill_enemy"] is True and f["first_kill_min"] == 10.0


def test_first_kill_goes_to_the_team():
    f = facts_for(events=[fx.kill(600, 2, 6, assists=[1]), fx.kill(603, 7, 2)])
    assert f["first_kill_enemy"] is False and f["my_assists"] == 1


def test_sides_near_the_fight():
    f = facts_for(events=fx.LOST_FIGHT)
    assert (f["allies_near"], f["enemies_near"], f["side_us"], f["side_them"]) == (1, 3, 2, 3)


def test_player_far_from_the_fight_is_not_counted_on_the_side():
    f = facts_for(events=[fx.kill(600, 2, 6), fx.kill(601, 7, 2), fx.kill(602, 7, 3), fx.kill(603, 6, 1, pos=fx.FAR_US)],
                  positions={1: fx.FAR_US})
    assert f["side_us"] == f["allies_near"]


def test_death_with_an_ally_near_and_alone():
    assert facts_for(events=fx.LOST_FIGHT)["allies_near_death"] == 1
    assert facts_for(events=fx.LOST_FIGHT, positions={2: fx.FAR_US})["allies_near_death"] == 0
    assert facts_for(events=fx.LOST_FIGHT)["death_after_s"] == 0


def test_gold_gap_and_unspent_gold():
    gold = {1: 4000, 2: 4000, 3: 4000, 4: 4000, 5: 4000}
    f = facts_for(events=fx.LOST_FIGHT, total_gold=gold, current_gold={1: 1800})
    assert f["team_gold_diff"] == -5000 and f["my_unspent_gold"] == 1800


def test_level_gap_uses_the_champions_near_the_fight():
    f = facts_for(events=fx.LOST_FIGHT, levels={1: 8, 2: 8, 6: 10, 7: 10, 8: 10, 3: 18})
    assert (f["ally_avg_level"], f["enemy_avg_level"], f["level_gap"]) == (8.0, 10.0, 2.0)


def test_wards_before_the_fight_only():
    ev = fx.LOST_FIGHT + [fx.ward(500, 3), fx.ward(520, 6), fx.ward(530, 7), fx.ward(540, 8), fx.ward(300, 9)]
    f = facts_for(events=ev)
    assert (f["wards_team_before"], f["wards_enemy_before"]) == (1, 3)


def test_objective_in_the_window():
    f = facts_for(events=[fx.kill(600, 6, 1), fx.elite(606, 6, 200)])
    assert f["objective_name"] == "Fire Dragon" and f["objective_mine"] is False


def test_window_without_kills_has_no_fight_facts():
    match, tl = fx.make_world(events=[fx.elite(600, 1, 100)])
    wins = fights.fight_windows(match, tl, 1)
    f = fightfacts.fight_facts(match, tl, 1, wins[0])["fight"]
    assert f["has_kills"] is False and f["objective_name"] == "Fire Dragon" and f["objective_mine"] is True


testkit.run(globals())
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `python demo/test_fightfacts.py`
Expected: `ModuleNotFoundError: No module named 'fightfacts'`.

- [ ] **Step 3: Implement `demo/fightfacts.py`**

**File: demo/fightfacts.py**
```python
"""Facts for ONE fight window, from a Match-V5 match + timeline (post-match data only, no video).

A fight window comes from vision/fights.py (fight_windows): the player's kills, deaths and assists plus nearby objectives,
merged when they are close in time, with a lead before and a tail after. Every number here is either exact (taken from an
event or a minute snapshot) or approximate; the approximate ones say so in the rule text (the Timeline stores positions
only once per minute, so a position at any other moment is linear interpolation, as in demo/analyze.py).

Nothing here contains a player identifier: champion names and numbers only.
"""
import math, pathlib, sys
sys.path.append(str(pathlib.Path(__file__).resolve().parent.parent / "vision"))   # appended, so demo/ modules are never shadowed
import fights   # vision/fights.py: position_at

MIN_MS = 60000
PARAMS = {
    "r_near": 2500,        # map units: "near" the centre of a fight (same radius as demo/analyze.py and vision/config.py)
    "gold_gap": 1500,      # team gold gap before the fight that is worth saying (PROPOSED)
    "level_gap": 1.0,      # average level gap near the fight that is worth saying (PROPOSED)
    "ward_window_s": 180,  # seconds before the first kill in which wards placed are counted (PROPOSED)
    "ward_gap": 3,         # difference in wards placed that is worth saying (PROPOSED)
    "unspent_gold": 1500,  # same level as demo/analyze.py PARAMS["unspent_gold"]
}


def _dist(a, b):
    if a is None or b is None:
        return float("inf")
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _title(s):
    return s.replace("_", " ").title()


def fight_facts(match, timeline, pid, fight):
    """Returns {'params', 'match', 'fight'} for one window dict from fights.fight_windows (same pid)."""
    ps = match["info"]["participants"]
    team_of = {p["participantId"]: p["teamId"] for p in ps}
    me_team = team_of[pid]
    me_champ = next(p["championName"] for p in ps if p["participantId"] == pid)
    frames = timeline["info"]["frames"]
    R = PARAMS["r_near"]
    a, b = fight["start_s"] * 1000, fight["end_s"] * 1000
    events = [e for f in frames for e in f.get("events", [])]
    kills = sorted([e for e in events if e["type"] == "CHAMPION_KILL" and a <= e["timestamp"] <= b and e.get("position")], key=lambda e: e["timestamp"])
    objectives = [x for x in fight["anchors"] if x["type"] == "objective"]
    out = {"has_kills": bool(kills), "fight_id": fight["fight_id"], "outcome": "even",
           "team_kills": 0, "enemy_kills": 0, "my_kills": 0, "my_assists": 0, "my_deaths": 0, "died": False, "involved": False,
           "objective_name": objectives[0]["monster"] and _title(objectives[0]["monster"]) if objectives else None,
           "objective_mine": bool(objectives) and objectives[0]["killer_team"] == str(me_team)}
    facts = {"params": PARAMS, "match": {"id": match["metadata"]["matchId"], "champion": me_champ}, "fight": out}
    if not kills:
        return facts

    t_ref = kills[0]["timestamp"]
    idx = min(t_ref // MIN_MS, len(frames) - 1)
    out["team_kills"] = sum(1 for k in kills if team_of[k["victimId"]] != me_team)
    out["enemy_kills"] = len(kills) - out["team_kills"]
    out["outcome"] = "won" if out["team_kills"] > out["enemy_kills"] else "lost" if out["team_kills"] < out["enemy_kills"] else "even"
    out["my_kills"] = sum(1 for k in kills if k["killerId"] == pid)
    out["my_assists"] = sum(1 for k in kills if pid in k.get("assistingParticipantIds", []))
    out["my_deaths"] = sum(1 for k in kills if k["victimId"] == pid)
    out["died"], out["involved"] = bool(out["my_deaths"]), bool(out["my_kills"] or out["my_assists"] or out["my_deaths"])
    out["first_kill_min"] = round(t_ref / MIN_MS, 1)
    out["first_kill_enemy"] = team_of[kills[0]["victimId"]] == me_team

    centre = (sum(k["position"]["x"] for k in kills) / len(kills), sum(k["position"]["y"] for k in kills) / len(kills))

    def at(q, t):
        return fights.position_at(timeline, q, t)

    allies = [p["participantId"] for p in ps if team_of[p["participantId"]] == me_team and p["participantId"] != pid]
    foes = [p["participantId"] for p in ps if team_of[p["participantId"]] != me_team]
    near_allies = [q for q in allies if _dist(at(q, t_ref), centre) <= R]
    near_foes = [q for q in foes if _dist(at(q, t_ref), centre) <= R]
    me_dist = _dist(at(pid, t_ref), centre)
    me_near = me_dist <= R
    out["me_dist"] = round(me_dist) if me_dist != float("inf") else None
    out["allies_near"], out["enemies_near"] = len(near_allies), len(near_foes)
    out["side_us"], out["side_them"] = len(near_allies) + (1 if me_near else 0), len(near_foes)

    death = next((k for k in kills if k["victimId"] == pid), None)
    if death:
        dpos = (death["position"]["x"], death["position"]["y"])
        out["death_after_s"] = round((death["timestamp"] - t_ref) / 1000)
        out["allies_near_death"] = sum(1 for q in allies if _dist(at(q, death["timestamp"]), dpos) <= R)

    fr = frames[idx]["participantFrames"]
    out["team_gold_diff"] = sum(fr[str(p["participantId"])]["totalGold"] * (1 if team_of[p["participantId"]] == me_team else -1) for p in ps)
    out["my_unspent_gold"] = fr[str(pid)].get("currentGold", 0)
    mine = near_allies + ([pid] if me_near else [])
    if mine and near_foes:
        out["ally_avg_level"] = round(sum(fr[str(q)]["level"] for q in mine) / len(mine), 1)
        out["enemy_avg_level"] = round(sum(fr[str(q)]["level"] for q in near_foes) / len(near_foes), 1)
        out["level_gap"] = round(out["enemy_avg_level"] - out["ally_avg_level"], 1)
    w0 = t_ref - PARAMS["ward_window_s"] * 1000
    wards = [e for e in events if e["type"] == "WARD_PLACED" and w0 <= e["timestamp"] <= t_ref and e.get("creatorId")]
    out["wards_team_before"] = sum(1 for e in wards if team_of[e["creatorId"]] == me_team)
    out["wards_enemy_before"] = len(wards) - out["wards_team_before"]
    return facts
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `python demo/test_fightfacts.py`
Expected: `11/11 tests passed`.

- [ ] **Step 5: Commit**

```bash
git add demo/fixture_fight.py demo/test_fightfacts.py demo/fightfacts.py
git commit -m "fight facts: per-window numbers from the timeline, with a synthetic test world" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
```

---

### Task 3: Fight rules and the fight brief

**Files:**
- Create: `demo/test_fightrules.py`, `demo/fightrules.py`

- [ ] **Step 1: Write the failing tests**

**File: demo/test_fightrules.py**
```python
"""Tests for demo/fightrules.py on the synthetic world (no dataset, no model)."""
import pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import coach, fights, fightfacts, fightrules, fixture_fight as fx, testkit

CHAMP_MAP = {c: c for c in fx.CHAMPS}
VOCAB = coach.Vocab({}, CHAMP_MAP)   # champion names only: no item database needed in these tests


def facts_for(**world):
    match, tl = fx.make_world(**world)
    wins = fights.fight_windows(match, tl, 1)
    return fightfacts.fight_facts(match, tl, 1, wins[0])


def fired(facts):
    return {(r["theme"], r["kind"]) for r in fightrules.rules(facts)}


def test_standard_lost_fight_says_outnumbered_and_first_kill():
    got = fired(facts_for(events=fx.LOST_FIGHT))
    assert ("tally", "ctx") in got and ("outnumbered", "cause") in got and ("first_kill", "cause") in got


def test_quiet_facts_do_not_fire_threshold_rules():
    got = {t for t, _ in fired(facts_for(events=fx.LOST_FIGHT))}
    assert not got & {"gold", "level", "vision", "unspent", "died_alone", "absent", "objective"}


def test_died_alone_only_without_an_ally_near():
    assert ("died_alone", "cause") not in fired(facts_for(events=fx.LOST_FIGHT))
    assert ("died_alone", "cause") in fired(facts_for(events=fx.LOST_FIGHT, positions={2: fx.FAR_US}))


def test_gold_behind_is_a_cause_and_ahead_is_a_help():
    behind = fired(facts_for(events=fx.LOST_FIGHT, total_gold={1: 4000, 2: 4000, 3: 4000, 4: 4000, 5: 4000}))
    ahead = fired(facts_for(events=fx.LOST_FIGHT, total_gold={6: 4000, 7: 4000, 8: 4000, 9: 4000, 10: 4000}))
    assert ("gold", "cause") in behind and ("gold", "help") in ahead


def test_level_gap_sign():
    assert ("level", "cause") in fired(facts_for(events=fx.LOST_FIGHT, levels={1: 8, 2: 8, 6: 10, 7: 10, 8: 10}))
    assert ("level", "help") in fired(facts_for(events=fx.LOST_FIGHT, levels={1: 10, 2: 10, 6: 8, 7: 8, 8: 8}))


def test_vision_and_unspent_gold_and_objective():
    ev = fx.LOST_FIGHT + [fx.ward(520, 6), fx.ward(530, 7), fx.ward(540, 8), fx.elite(606, 6, 200)]
    got = fired(facts_for(events=ev, current_gold={1: 1800}))
    assert ("vision", "cause") in got and ("unspent", "cause") in got and ("objective", "ctx") in got


def test_absent_player_far_from_the_fight():
    ev = [fx.kill(600, 6, 2), fx.kill(601, 7, 3), fx.kill(602, 2, 6, assists=[1], pos=fx.FAR_US)]
    facts = facts_for(events=ev, positions={1: fx.FAR_US})
    assert facts["fight"]["involved"] is True   # an assist at a far spot still counts as involved
    ev = [fx.kill(600, 6, 2), fx.kill(601, 7, 3), fx.elite(603, 1, 100, pos=fx.FAR_US)]
    facts = facts_for(events=ev, positions={1: fx.FAR_US})
    assert ("absent", "cause") in fired(facts)


def test_brief_ids_follow_theme_order_not_score():
    facts = facts_for(events=fx.LOST_FIGHT, positions={2: fx.FAR_US})
    brief = fightrules.make_fight_brief(facts, VOCAB)
    themes = [i["theme"] for i in brief["items"]]
    assert themes == sorted(themes, key=fightrules.THEMES.index)
    assert [i["id"] for i in brief["items"]] == [f"F{n}" for n in range(1, len(themes) + 1)]


def test_brief_numbers_come_from_the_facts():
    facts = facts_for(events=fx.LOST_FIGHT)
    brief = fightrules.make_fight_brief(facts, VOCAB)
    tally = next(i for i in brief["items"] if i["theme"] == "tally")
    assert set(tally["numbers"]) == {1.0, 2.0, 0.0}   # team kills 1, enemy kills 2, my kills/assists 0, my deaths 1 -> {0, 1, 2}
    assert "1 for your side and 2 for the enemy" in tally["text"]
    assert brief["ctx_names"] == ["Lux"] and 10.0 in brief["ctx_numbers"]


def test_brief_text_does_not_print_scores_and_labels_kinds():
    brief = fightrules.make_fight_brief(facts_for(events=fx.LOST_FIGHT), VOCAB)
    text = fightrules.fight_brief_text(brief)
    assert "score" not in text and "[possible factor against your side]" in text and text.startswith("FIGHT: ")


def test_window_without_kills_has_no_brief():
    match, tl = fx.make_world(events=[fx.elite(600, 1, 100)])
    facts = fightfacts.fight_facts(match, tl, 1, fights.fight_windows(match, tl, 1)[0])
    assert fightrules.make_fight_brief(facts, VOCAB) is None
    assert [r["theme"] for r in fightrules.rules(facts)] == ["objective"]


def test_literal_digit_in_a_template_is_refused():
    facts = facts_for(events=fx.LOST_FIGHT)
    original = fightrules.rules
    fightrules.rules = lambda f: [{"theme": "tally", "kind": "ctx", "score": 1, "text": "You had 5 kills."}]
    try:
        fightrules.make_fight_brief(facts, VOCAB)
        raised = False
    except AssertionError:
        raised = True
    finally:
        fightrules.rules = original
    assert raised


testkit.run(globals())
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `python demo/test_fightrules.py`
Expected: `ModuleNotFoundError: No module named 'fightrules'`.

- [ ] **Step 3: Implement `demo/fightrules.py`**

**File: demo/fightrules.py**
```python
"""Fight rules: turn one fight's facts (fightfacts.py) into numbered findings for the LLM.

Each rule is a condition on the facts plus a text whose numbers are {field} placeholders (no literal digits: checked in
make_fight_brief). kind = "cause" (a possible factor against the player's side), "help" (a possible factor for it) or
"ctx" (neutral context). Thresholds live in fightfacts.PARAMS and are PROPOSED, not findings; whether a rule says anything
true about winning is checked separately (validate_fight_rules.py) and is only an association.

Findings are numbered in a FIXED theme order (THEMES), never by score, so the id does not tell the model which finding the
rules consider most important. The score stays in the brief for the judgement check (fightnote.agrees) and is never printed.
"""
import re
import coach

THEMES = ["tally", "outnumbered", "first_kill", "died_alone", "absent", "gold", "level", "vision", "unspent", "objective"]
OUTCOME_WORDS = {"won": "your side got more kills", "lost": "the enemy got more kills", "even": "the kill count was even"}


def rules(f):
    """Returns [{'theme', 'kind', 'score', 'text'}] for the facts of one fight (empty when the window has no kills and no objective)."""
    X, P = f["fight"], f["params"]
    out = []

    def add(theme, kind, score, text):
        out.append({"theme": theme, "kind": kind, "score": score, "text": text})

    if X["has_kills"]:
        add("tally", "ctx", 1, "Kills in this fight: {fight.team_kills} for your side and {fight.enemy_kills} for the enemy. "
            "You had {fight.my_kills} kills, {fight.my_assists} assists and {fight.my_deaths} deaths in it.")
        diff = X["side_them"] - X["side_us"]
        if diff != 0:
            add("outnumbered", "cause" if diff > 0 else "help", 5 + 2 * abs(diff),
                "When the first kill happened, {fight.side_us} champions from your side and {fight.side_them} enemy champions were within {params.r_near} map units "
                "of where the fight took place (positions are interpolated between minute snapshots, so this is approximate).")
        if X["first_kill_enemy"]:
            add("first_kill", "cause", 4, "The enemy team got the first kill of this fight, at minute {fight.first_kill_min}.")
        else:
            add("first_kill", "help", 4, "Your team got the first kill of this fight, at minute {fight.first_kill_min}.")
        if X["died"] and X.get("allies_near_death") == 0:
            add("died_alone", "cause", 8, "You died {fight.death_after_s} seconds into the fight (counted from its first kill) with no teammate within {params.r_near} map units "
                "(your death position is exact; your teammates' positions are interpolated between minute snapshots).")
        if not X["involved"] and X.get("me_dist") is not None and X["me_dist"] > P["r_near"]:
            add("absent", "cause", 6, "You were {fight.me_dist} map units from the centre of this fight when it began and took no part in it (interpolated position).")
        if abs(X["team_gold_diff"]) >= P["gold_gap"]:
            side = "behind" if X["team_gold_diff"] < 0 else "ahead"
            add("gold", "cause" if side == "behind" else "help", 3 + abs(X["team_gold_diff"]) / 1000,
                "Just before the fight (minute snapshot) your team was {fight.team_gold_diff|abs} gold " + side + ".")
        if "level_gap" in X and abs(X["level_gap"]) >= P["level_gap"]:
            add("level", "cause" if X["level_gap"] > 0 else "help", 5 + abs(X["level_gap"]),
                "Champions near the fight at the last minute snapshot: your side averaged level {fight.ally_avg_level}, the enemy side {fight.enemy_avg_level}.")
        wd = X["wards_enemy_before"] - X["wards_team_before"]
        if abs(wd) >= P["ward_gap"]:
            add("vision", "cause" if wd > 0 else "help", 3,
                "In the {params.ward_window_s} seconds before the first kill your team placed {fight.wards_team_before} wards and the enemy team placed {fight.wards_enemy_before}.")
        if X["my_unspent_gold"] >= P["unspent_gold"]:
            add("unspent", "cause", 4, "You were carrying {fight.my_unspent_gold} unspent gold into this fight (as of the last minute snapshot).")
    if X["objective_name"]:
        who = "Your team took" if X["objective_mine"] else "The enemy team took"
        add("objective", "ctx", 5, who + " the {fight.objective_name} during this window.")
    return sorted(out, key=lambda r: THEMES.index(r["theme"]))


def make_fight_brief(facts, vocab):
    """The brief the LLM sees: a context line plus numbered findings. Returns None for a window without kills (nothing to explain)."""
    X = facts["fight"]
    if not X["has_kills"]:
        return None
    me = vocab.display(facts["match"]["champion"])
    context = (f"A fight starting at minute {X['first_kill_min']} (a group of kills close in time and place); you played {me}. "
               f"By kills, {OUTCOME_WORDS[X['outcome']]}.")
    items = []
    for n, r in enumerate(rules(facts), start=1):
        stray = re.sub(r"\{[^}]*\}", "", r["text"])
        assert not re.search(r"\d", stray), f"literal number in template: {r['text']}"
        text, nums = coach.plain(r["text"], facts)
        text = vocab.display(text)
        items.append({"id": f"F{n}", "kind": r["kind"], "theme": r["theme"], "score": round(r["score"], 2), "text": text,
                      "numbers": sorted(set(nums)), "names": sorted(vocab.find(text))})
    return {"context": context, "outcome": X["outcome"], "ctx_numbers": sorted({float(X["first_kill_min"]), float(round(X["first_kill_min"]))}),
            "ctx_names": [me], "items": items}


LABELS = {"ctx": "context", "cause": "possible factor against your side", "help": "possible factor for your side"}


def fight_brief_text(brief):
    lines = ["FIGHT: " + brief["context"], "", "FINDINGS:"]
    lines += [f"  {i['id']} [{LABELS[i['kind']]}]: {i['text']}" for i in brief["items"]]
    return "\n".join(lines)
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `python demo/test_fightrules.py`
Expected: `12/12 tests passed`.

- [ ] **Step 5: Commit**

```bash
git add demo/test_fightrules.py demo/fightrules.py
git commit -m "fight rules: numbered findings and brief for one fight (theme-ordered ids, no scores shown)" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
```

---

### Task 4: Fight note: prompt, schema, gate, judgement check

**Files:**
- Create: `demo/test_fightnote.py`, `demo/fightnote.py`

- [ ] **Step 1: Write the failing tests**

**File: demo/test_fightnote.py**
```python
"""Tests for demo/fightnote.py (no model, no dataset): a faithful note passes, each flaw is caught."""
import copy, pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import coach, fights, fightfacts, fightrules, fightnote, fixture_fight as fx, testkit

VOCAB = coach.Vocab({}, {c: c for c in fx.CHAMPS})
match, tl = fx.make_world(events=fx.LOST_FIGHT, positions={2: fx.FAR_US}, levels={1: 8, 2: 8, 6: 10, 7: 10, 8: 10},
                          total_gold={1: 4000, 2: 4000, 3: 4000, 4: 4000, 5: 4000})
FACTS = fightfacts.fight_facts(match, tl, 1, fights.fight_windows(match, tl, 1)[0])
BRIEF = fightrules.make_fight_brief(FACTS, VOCAB)
BY = {i["id"]: i for i in BRIEF["items"]}
CAUSES = [i for i in BRIEF["items"] if i["kind"] == "cause"]


def faithful():
    return {"factors": [{"ref": i["id"], "text": i["text"]} for i in CAUSES[:2]],
            "link": "These factors may have combined to leave your side short-handed early.",
            "unknown": "The data cannot show how abilities were used or how much health anyone had."}


def run(mutate):
    n = copy.deepcopy(faithful())
    mutate(n)
    return fightnote.check_note(n, BRIEF, VOCAB)


def types(gate):
    return {v["type"] for v in gate["violations"]}


def test_there_are_enough_causes_to_test_with():
    assert len(CAUSES) >= 3, [i["theme"] for i in BRIEF["items"]]


def test_faithful_note_passes():
    g = fightnote.check_note(faithful(), BRIEF, VOCAB)
    assert g["ok"], g["violations"]


def test_invented_number_caught():
    assert "number" in types(run(lambda n: n["factors"][0].update(text=n["factors"][0]["text"] + " You also had 99 assists.")))


def test_number_from_another_finding_caught():
    other = next(i for i in BRIEF["items"] if i["id"] != CAUSES[0]["id"] and i["numbers"] and not set(i["numbers"]) <= set(CAUSES[0]["numbers"]))
    stolen = [x for x in other["numbers"] if x not in CAUSES[0]["numbers"]][0]
    assert "number" in types(run(lambda n: n["factors"][0].update(text=f"There were {stolen:,.0f} of them.")))


def test_champion_not_in_the_brief_caught():
    assert "name" in types(run(lambda n: n["factors"][0].update(text=n["factors"][0]["text"] + " Vex was there.")))


def test_digits_in_link_and_unknown_caught():
    assert "number" in types(run(lambda n: n.update(link="This may have mattered after 10 minutes.")))
    assert "number" in types(run(lambda n: n.update(unknown="It cannot show 3 things.")))


def test_unhedged_link_caught():
    assert "hedge" in types(run(lambda n: n.update(link="These factors decided the fight.")))


def test_certain_cause_and_blame_caught():
    assert "tone" in types(run(lambda n: n.update(link="You lost this fight because you were alone, which may be fixable.")))
    assert "tone" in types(run(lambda n: n["factors"][0].update(text="Your teammates were trash.")))


def test_ordering_language_caught():
    assert "tone" in types(run(lambda n: n["factors"][0].update(text="You must always stay near allies.")))


def test_unknown_and_duplicate_refs_caught():
    assert "ref" in types(run(lambda n: n["factors"][0].update(ref="F99")))
    assert "duplicate" in types(run(lambda n: n["factors"].append(copy.deepcopy(n["factors"][0]))))


def test_factor_count_must_be_one_to_three():
    assert "structure" in types(run(lambda n: n.update(factors=[])))
    many = [{"ref": i["id"], "text": i["text"]} for i in BRIEF["items"][:4]]
    assert "structure" in types(run(lambda n: n.update(factors=many)))


def test_too_long_caught():
    assert "too_long" in types(run(lambda n: n.update(unknown=" ".join(["word"] * 40))))


def test_salience_top_skips_context_and_agrees_compares_the_first_factor():
    top = fightnote.salience_top(BRIEF, 2)
    assert len(top) == 2 and all(BY[t]["kind"] != "ctx" for t in top)
    assert fightnote.agrees({"factors": [{"ref": top[0], "text": ""}]}, BRIEF, 2) is True
    worst = min((i for i in BRIEF["items"] if i["kind"] != "ctx"), key=lambda i: i["score"])["id"]
    assert fightnote.agrees({"factors": [{"ref": worst, "text": ""}]}, BRIEF, 1) is False
    assert fightnote.agrees(None, BRIEF) is None


def test_generate_note_retries_with_the_violations_then_succeeds():
    calls = []

    def chat(model, system, user, schema, temperature=0.2, seed=7):
        calls.append(user)
        bad = copy.deepcopy(faithful())
        bad["link"] = "These factors decided the fight."
        return (bad if len(calls) == 1 else faithful()), "raw", {"seconds": 0.1}
    res = fightnote.generate_note(BRIEF, VOCAB, "fake", chat=chat)
    assert res["fallback"] is False and len(res["attempts"]) == 2
    assert "hedge" in calls[1] and calls[0].startswith("FIGHT: ")


def test_generate_note_falls_back_after_all_retries_fail():
    chat = lambda model, system, user, schema, temperature=0.2, seed=7: ({"factors": []}, "raw", {"seconds": 0.1})
    res = fightnote.generate_note(BRIEF, VOCAB, "fake", retries=1, chat=chat)
    assert res["fallback"] is True and res["report"] is None and len(res["attempts"]) == 2


testkit.run(globals())
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `python demo/test_fightnote.py`
Expected: `ModuleNotFoundError: No module named 'fightnote'`.

- [ ] **Step 3: Implement `demo/fightnote.py`**

**File: demo/fightnote.py**
```python
"""Fight note: the LLM judges which findings of ONE fight matter most, ranks them and explains how they may connect.

The rules (fightrules.py) produce every finding and number; the model never invents facts. The gate below checks FACTS and TONE
(numbers, names, structure, hedging, banned wording). It cannot check whether the choice of factors was a good one: for that,
agrees() compares the model's top factor with the rules' own salience order (a consistency measure, not accuracy).
"""
import re
import coach, llm
from fightrules import fight_brief_text

MAX_WORDS = {"factor": 40, "link": 35, "unknown": 25}
HEDGE = re.compile(r"\b(?:may|might|could|possibly|perhaps|likely|seems?|appears?)\b", re.I)
CERTAIN = [r"\byou lost (?:this|the|that) fight because\b", r"\bbecause (?:you|of you)\b", r"\bthe reason (?:you|your team|your side) lost\b",
           r"\bcaused (?:you|your team|your side|the loss)\b", r"\b(?:was|is) (?:the|your) fault\b"]

SCHEMA = {
    "type": "object",
    "properties": {
        "factors": {"type": "array", "items": {"type": "object", "properties": {"ref": {"type": "string"}, "text": {"type": "string"}}, "required": ["ref", "text"]}},
        "link": {"type": "string"},
        "unknown": {"type": "string"},
    },
    "required": ["factors", "link", "unknown"],
}

SYSTEM = """You are a warm, honest League of Legends coach explaining ONE team fight to ONE player. Address the player as "you".

You receive a FIGHT brief: a context line and numbered FINDINGS about this fight. Each finding already contains the exact numbers and names you may use. The label on a finding says whether it is a possible factor against the player's side, a possible factor for it, or context.

YOUR JOB
1. Choose the one to three findings that most plausibly shaped the result of this fight and rank them, most important first. If the player's side lost, explain what most plausibly worked against it; if it won, what most plausibly helped; if the kill count was even, what mattered most. You do not have to use every finding.
2. For each chosen finding write one entry in "factors": put its id in "ref" and write one or two short sentences (at most 40 words) using ONLY the numbers and names of THAT finding.
3. In "link" write one sentence (at most 35 words, NO digits) saying how the factors you chose may connect. Hedge it with "may", "might" or "could".
4. In "unknown" write one sentence (at most 25 words, NO digits) saying what this data cannot show, for example how abilities were used, health, or positioning inside the fight.

HARD RULES
- Use ONLY facts in the brief. Never invent or estimate a number, champion, item, objective or event. Copy numbers exactly as written (keep commas, decimals and %).
- These are possible contributing factors, not proven causes. Never write that the player lost "because" of something, and never blame the player or teammates.
- Suggest, do not order. Never write "you must", "you have to", "always" or "never".
- Do not count things ("three reasons") and do not write numbers that are not in the brief.
Return only JSON in the requested format."""


def check_note(note, brief, vocab):
    """Returns {'ok': bool, 'violations': [{type, where, detail}], 'stats': {...}} like coach.check()."""
    V, by_id = [], {i["id"]: i for i in brief["items"]}
    ctx_nums, ctx_names = set(brief["ctx_numbers"]), set(brief["ctx_names"])
    stats = {"numbers": 0, "numbers_bad": 0, "names": 0, "names_bad": 0, "entries": 0}

    def viol(t, where, detail):
        V.append({"type": t, "where": where, "detail": detail})

    def check_text(text, where, kind, ref=None):
        words = len(text.split())
        if words > MAX_WORDS[kind]:
            viol("too_long", where, f"{words} words (limit {MAX_WORDS[kind]})")
        allowed = set(ctx_nums) | (set(by_id[ref]["numbers"]) if ref in by_id else set())
        names_ok = set(ctx_names) | (set(by_id[ref]["names"]) if ref in by_id else set())
        src = ref or "the context line"
        for n in coach.numbers_in(text):
            stats["numbers"] += 1
            if kind != "factor":
                stats["numbers_bad"] += 1
                viol("number", where, f"digits are not allowed here ({n:g})")
            elif not any(abs(n - a) < 1e-9 for a in allowed):
                stats["numbers_bad"] += 1
                viol("number", where, f"{n:g} is not a number of {src}")
        for w, n in coach.number_words_in(text):
            if not any(abs(n - a) < 1e-9 for a in allowed):
                viol("number_word", where, f"'{w}' is not backed by {src}")
        for nm in vocab.find(text):
            stats["names"] += 1
            if nm not in names_ok:
                stats["names_bad"] += 1
                viol("name", where, f"'{nm}' is not in {src}")
        for rx in coach.BANNED + CERTAIN:
            m = re.search(rx, text, flags=re.I)
            if m:
                viol("tone", where, f"banned wording '{m.group(0)}'")

    if not isinstance(note, dict):
        return {"ok": False, "violations": [{"type": "structure", "where": "-", "detail": "not a JSON object"}], "stats": stats}
    factors = note.get("factors")
    if not isinstance(factors, list) or not 1 <= len(factors) <= 3:
        viol("structure", "factors", "needs a list of one to three entries")
        factors = factors if isinstance(factors, list) else []
    seen = set()
    for e in factors:
        stats["entries"] += 1
        ref = e.get("ref") if isinstance(e, dict) else None
        if ref not in by_id:
            viol("ref", "factors", f"unknown ref {ref!r}")
            continue
        if ref in seen:
            viol("duplicate", ref, "finding used more than once")
        seen.add(ref)
        check_text(e.get("text", ""), f"factors:{ref}", "factor", ref)
    for key in ("link", "unknown"):
        text = note.get(key)
        if not isinstance(text, str) or not text.strip():
            viol("structure", key, "missing")
            continue
        check_text(text, key, key)
    if isinstance(note.get("link"), str) and note["link"].strip() and not HEDGE.search(note["link"]):
        viol("hedge", "link", "the link must be hedged (may, might, could ...)")
    return {"ok": not V, "violations": V, "stats": stats}


def salience_top(brief, n=3):
    """Ids of the n findings (never context) the rules score highest. Used only to judge the model's choice, never shown to it."""
    ranked = sorted([i for i in brief["items"] if i["kind"] != "ctx"], key=lambda i: -i["score"])
    return [i["id"] for i in ranked[:n]]


def agrees(note, brief, n=3):
    """True if the model's top-ranked factor is among the rules' top n by score; None when there is nothing to compare."""
    top = salience_top(brief, n)
    if not top or not note or not note.get("factors"):
        return None
    return note["factors"][0]["ref"] in top


def generate_note(brief, vocab, model, retries=2, seed=7, temperature=0.2, chat=llm.chat):
    """Same result shape as coach.generate: {'report': note, 'gate', 'attempts', 'fallback'}."""
    return coach.generate_task(fight_brief_text(brief), SYSTEM, SCHEMA, lambda r: check_note(r, brief, vocab), model, retries, seed, temperature, chat)
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `python demo/test_fightnote.py`
Expected: `15/15 tests passed`.
Also run: `python demo/test_coach.py` and `python demo/test_coach_loop.py`. Expected: `14/14` and `3/3`.

- [ ] **Step 5: Commit**

```bash
git add demo/test_fightnote.py demo/fightnote.py
git commit -m "fight note: ranked-factors schema, gate for facts and tone, judgement-agreement check" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
```

---

### Task 5: Check the fight rules on Dataset v1

**Files:**
- Create: `demo/fightdata.py`, `demo/validate_fight_rules.py`
- Generate: `research/fight_rule_validity_<today>.md`

- [ ] **Step 1: Create the dataset sampler**

**File: demo/fightdata.py**
```python
"""Fight windows from Dataset v1 (dataset/raw/*.gz, git-ignored, holds player identifiers): sampling for validation and evaluation.

Nothing yielded here carries an identifier except the match id and participant id, which the callers never write to files that are committed
except as the match id (the eval records already do that).
"""
import gzip, json, pathlib, random, sqlite3
import fights, fightfacts

ROOT = pathlib.Path(__file__).resolve().parent.parent
DS = ROOT / "dataset"


def match_ids():
    db = sqlite3.connect(f"file:{DS / 'state.db'}?mode=ro", uri=True)
    try:
        return sorted(r[0] for r in db.execute("select match_id from matches where status='done'"))
    finally:
        db.close()


def load(mid):
    match = json.loads(gzip.open(DS / "raw" / f"{mid}.match.json.gz").read())
    timeline = json.loads(gzip.open(DS / "raw" / f"{mid}.timeline.json.gz").read())
    return match, timeline


def sample_players(n, seed):
    """[(match_id, participant_id)]: n random matches, one random participant each (the draw is made for every slot so a resume stays deterministic)."""
    rng = random.Random(seed)
    out = []
    for mid in rng.sample(match_ids(), n):
        match, _ = load(mid)
        out.append((mid, rng.choice(match["info"]["participants"])["participantId"]))
    return out


def fights_of(match, timeline, pid):
    """[(window, facts)] for every fight window of the player; windows with no kills have has_kills False in their facts."""
    return [(w, fightfacts.fight_facts(match, timeline, pid, w)) for w in fights.fight_windows(match, timeline, pid)]
```

- [ ] **Step 2: Create the validation script**

**File: demo/validate_fight_rules.py**
```python
"""Check each fight rule against Dataset v1: when a rule fires, how often did the player's side get more kills in that fight?

ASSOCIATION ONLY. Two rules overlap with the outcome by construction (the outcome is decided by the kill count; "first kill" and
"outnumbered" are measured at the start of those same kills), so a large difference there is expected and proves nothing causal.
The rules about gold, level, vision and unspent gold are the informative ones. Ties are left out. Ranges are 95% from resampling
whole matches (fights in one match are not independent). No identifiers are written.
Usage: python demo/validate_fight_rules.py [--n 2000] [--seed 5]
"""
import argparse, collections, datetime, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "vision"))
import fightdata, fightrules


def collect(players):
    """[(match_id, [(set of (theme, kind) fired, won flag), ...]), ...] for decided fights only."""
    out, errors = [], 0
    for mid, pid in players:
        try:
            match, tl = fightdata.load(mid)
            rows = []
            for _, facts in fightdata.fights_of(match, tl, pid):
                if not facts["fight"]["has_kills"] or facts["fight"]["outcome"] == "even":
                    continue
                fired = {(r["theme"], r["kind"]) for r in fightrules.rules(facts)}
                rows.append((fired, facts["fight"]["outcome"] == "won"))
            out.append((mid, rows))
        except Exception:
            errors += 1
    return out, errors


def rates(matches, key):
    a = [w for _, rows in matches for fired, w in rows if key in fired]
    b = [w for _, rows in matches for fired, w in rows if key not in fired]
    return len(a), len(b), (sum(a) / len(a) if a else None), (sum(b) / len(b) if b else None)


def diff_ci(matches, key, boots, rng):
    ds = []
    for _ in range(boots):
        sample = [matches[rng.randrange(len(matches))] for _ in matches]
        _, _, ra, rb = rates(sample, key)
        if ra is not None and rb is not None:
            ds.append(100 * (ra - rb))
    ds.sort()
    return (ds[int(0.025 * len(ds))], ds[int(0.975 * len(ds))]) if len(ds) > 20 else (None, None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=5)
    ap.add_argument("--boots", type=int, default=500)
    a = ap.parse_args()
    matches, errors = collect(fightdata.sample_players(a.n, a.seed))
    allrows = [x for _, rows in matches for x in rows]
    keys = sorted({k for fired, _ in allrows for k in fired})
    rng = random.Random(a.seed)
    day = datetime.date.today().isoformat()
    lines = [f"# Fight rule check on Dataset v1 ({day})", "",
             f"{len(matches)} matches (one random player each, {errors} skipped with errors), {len(allrows)} decided fights, "
             f"overall share where the player's side got more kills: {100 * sum(w for _, w in allrows) / max(len(allrows), 1):.1f}%.", "",
             "Association only. Rules marked * overlap with the outcome by construction (kill count); see the script header.", "",
             "| rule | kind | fights where it fired | share won when fired | fights not fired | share won when not fired | difference (points) | 95% range |", "|---|---|---|---|---|---|---|---|"]
    for theme, kind in keys:
        na, nb, ra, rb = rates(matches, (theme, kind))
        lo, hi = diff_ci(matches, (theme, kind), a.boots, rng)
        star = "*" if theme in ("tally", "first_kill", "outnumbered") else ""
        d = f"{100 * (ra - rb):+.1f}" if ra is not None and rb is not None else "–"
        rng_s = f"{lo:+.1f} to {hi:+.1f}" if lo is not None else "–"
        lines.append(f"| {theme}{star} | {kind} | {na} | {100 * ra:.1f}% | {nb} | {100 * rb:.1f}% | {d} | {rng_s} |" if ra is not None and rb is not None
                     else f"| {theme}{star} | {kind} | {na} | – | {nb} | – | – | – |")
    out = pathlib.Path(__file__).resolve().parent.parent / "research" / f"fight_rule_validity_{day}.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print("\nwrote", out)


if __name__ == "__main__":
    main()
```

- [ ] **Step 3: Smoke-run on 150 real matches**

Run: `python demo/validate_fight_rules.py --n 150 --boots 50`
Expected: a table is printed, the last line is `wrote ...research\fight_rule_validity_<today>.md`, the header line says `150 matches ... 0 skipped with errors` (a handful skipped would also be acceptable; hundreds would not) and about 1,800 decided fights. The 2026-11-07 prototype run on the same sampler gave 1,795 decided fights and 0 errors.
If `ModuleNotFoundError: No module named 'fights'`: the `vision/` folder is not on the path; check that `sys.path.insert(... "vision")` is in the script.

- [ ] **Step 4: Full run on 2,000 matches**

Run: `python demo/validate_fight_rules.py --n 2000 --boots 500`
Expected: takes a few minutes (150 matches took 6.5 s in the prototype, so about 90 s of loading plus the bootstrap), writes the same file again with the larger sample.

- [ ] **Step 5: Read the table and add a short reading below it**

Open `research/fight_rule_validity_<today>.md`. Append (with the real numbers from the table):
```markdown

## Reading (written by the person who ran it)

- Share of fights where each rule fired: note any rule that fires in more than half of the decided fights. In the 150-match smoke run the vision rule fired in about 63% of fights (1,139 of 1,795), which makes it a weak signal; the threshold `ward_gap` in `demo/fightfacts.py` is PROPOSED and may be raised before the briefs are frozen (Plan 4). Do not change a threshold after looking at which setting gives the best outcome difference; change it only for how often the rule fires.
- Rules marked * overlap the outcome by construction.
- These are associations in one patch window (16.14 to 16.20) and one sample; not causes.
```
Keep the sentence about the vision rule only if the full run confirms it; otherwise replace it with what the full run shows.

- [ ] **Step 6: Commit**

```bash
git add demo/fightdata.py demo/validate_fight_rules.py research/fight_rule_validity_*.md
git commit -m "fight rules: Dataset v1 sampler and association check (2,000 matches)" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
```

---

### Task 6: Fight-note evaluation and run comparison

**Files:**
- Create: `demo/eval_fight_llm.py`, `demo/compare_runs.py`, `demo/test_fight_eval.py`

- [ ] **Step 1: Write the failing tests**

**File: demo/test_fight_eval.py**
```python
"""Tests for demo/eval_fight_llm.py (record building and summary) and demo/compare_runs.py, with a fake model: no GPU, no dataset."""
import copy, pathlib, random, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import coach, compare_runs, eval_fight_llm, fightfacts, fightrules, fixture_fight as fx, testkit

VOCAB = coach.Vocab({}, {c: c for c in fx.CHAMPS})
match, tl = fx.make_world(events=fx.LOST_FIGHT, positions={2: fx.FAR_US})


def fake_chat(good=True):
    """A model that copies the first 'possible factor against' finding of the brief it is given."""
    def chat(model, system, user, schema, temperature=0.2, seed=7):
        line = next(l for l in user.splitlines() if "possible factor against" in l)
        note = {"factors": [{"ref": line.split()[0], "text": line.split("]: ", 1)[1]}],
                "link": "This may have mattered early." if good else "This decided it.", "unknown": "The data cannot show how abilities were used."}
        return note, "raw", {"seconds": 0.5, "tokens_per_s": 50.0, "prompt_tokens": 300, "output_tokens": 80}
    return chat


def test_evaluate_one_builds_a_record():
    rec = eval_fight_llm.evaluate_one(match, tl, 1, random.Random(1), VOCAB, "fake", chat=fake_chat())
    assert rec["match"] == "TEST_1" and rec["fight_id"].endswith("_F01") and rec["outcome"] == "lost"
    assert rec["first_ok"] is True and rec["final_ok"] is True and rec["attempts"] == 1
    assert rec["agrees_top3"] in (True, False) and rec["brief"].startswith("FIGHT: ") and rec["note"]["factors"]


def test_evaluate_one_records_a_failing_first_attempt():
    rec = eval_fight_llm.evaluate_one(match, tl, 1, random.Random(1), VOCAB, "fake", retries=0, chat=fake_chat(good=False))
    assert rec["first_ok"] is False and rec["final_ok"] is False and rec["agrees_top3"] is None
    assert {v["type"] for v in rec["first_violations"]} == {"hedge"}


def test_evaluate_one_returns_none_without_a_fight_with_kills():
    m, t = fx.make_world(events=[fx.elite(600, 1, 100)])
    assert eval_fight_llm.evaluate_one(m, t, 1, random.Random(1), VOCAB, "fake", chat=fake_chat()) is None


def test_summarise_counts():
    rec = eval_fight_llm.evaluate_one(match, tl, 1, random.Random(1), VOCAB, "fake", chat=fake_chat())
    s = eval_fight_llm.summarise([rec, copy.deepcopy(rec), {"match": "X", "error": "boom"}])
    assert s["n"] == 2 and s["errors"] == 1 and s["first_ok"] == 2 and s["agree_top3"].endswith("/2") and s["violations"] == {}


def rows(first_oks, bad_numbers=0):
    return {(f"M{i}", None): {"match": f"M{i}", "first_ok": ok, "first_stats": {"numbers": 10, "numbers_bad": bad_numbers}} for i, ok in enumerate(first_oks)}


def test_compare_detects_a_clear_improvement():
    res = compare_runs.compare(rows([False] * 40 + [True] * 10), rows([True] * 50))
    assert res["n"] == 50 and res["first_ok_range"][0] > 0 and res["b_clearly_better"] is True


def test_compare_does_not_call_equal_runs_better_and_needs_numbers_not_worse():
    assert compare_runs.compare(rows([True, False] * 25), rows([True, False] * 25))["b_clearly_better"] is False
    worse_numbers = compare_runs.compare(rows([False] * 40 + [True] * 10), rows([True] * 50, bad_numbers=2))
    assert worse_numbers["first_ok_range"][0] > 0 and worse_numbers["b_clearly_better"] is False


def test_compare_with_no_shared_items():
    assert compare_runs.compare(rows([True]), {("Z", None): rows([True])[("M0", None)]})["n"] == 0


testkit.run(globals())
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `python demo/test_fight_eval.py`
Expected: `ModuleNotFoundError: No module named 'compare_runs'`.

- [ ] **Step 3: Implement the comparison script**

**File: demo/compare_runs.py**
```python
"""Compare two evaluation runs (research/llm_eval/*.jsonl) on the matches (or fights) they share.

Reads the records written by demo/eval_llm.py (post-match reports) and demo/eval_fight_llm.py (fight notes). For every shared item:
first-attempt gate pass (0/1) and the share of numbers verified on the first attempt. Prints the paired mean differences (B minus A)
with a 95% bootstrap range, and the day-1 model-check rule (docs/superpowers/specs/2026-11-07-finetuned-coach-fight-notes-design.md, N10):
B counts as clearly better than A only if the first-attempt pass difference has a 95% range above zero AND the numbers-verified difference is not negative.
Usage: python demo/compare_runs.py research/llm_eval/A.jsonl research/llm_eval/B.jsonl
"""
import json, pathlib, random, sys


def load(path):
    rows = {}
    for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        if "error" in r:
            continue
        rows[(r["match"], r.get("fight_id"))] = r
    return rows


def numbers_rate(r):
    s = r["first_stats"]
    return 1.0 if not s["numbers"] else 1 - s["numbers_bad"] / s["numbers"]


def bootstrap(diffs, boots=2000, seed=1):
    rng = random.Random(seed)
    means = sorted(sum(diffs[rng.randrange(len(diffs))] for _ in diffs) / len(diffs) for _ in range(boots))
    return means[int(0.025 * boots)], means[int(0.975 * boots)]


def compare(rows_a, rows_b):
    shared = sorted(set(rows_a) & set(rows_b), key=str)
    if not shared:
        return {"n": 0}
    d_ok = [float(rows_b[k]["first_ok"]) - float(rows_a[k]["first_ok"]) for k in shared]
    d_num = [numbers_rate(rows_b[k]) - numbers_rate(rows_a[k]) for k in shared]
    lo, hi = bootstrap(d_ok)
    nlo, nhi = bootstrap(d_num)
    mean = lambda xs: sum(xs) / len(xs)
    return {"n": len(shared), "first_ok_diff": mean(d_ok), "first_ok_range": (lo, hi), "numbers_diff": mean(d_num), "numbers_range": (nlo, nhi),
            "b_clearly_better": lo > 0 and mean(d_num) >= 0}


def main():
    a, b = sys.argv[1], sys.argv[2]
    res = compare(load(a), load(b))
    if not res["n"]:
        sys.exit("no shared matches or fights: the two runs used different samples (use the same --n and --seed)")
    print(f"A = {a}\nB = {b}\nshared items: {res['n']}")
    print(f"first-attempt gate pass, B minus A: {100 * res['first_ok_diff']:+.1f} points (95% range {100 * res['first_ok_range'][0]:+.1f} to {100 * res['first_ok_range'][1]:+.1f})")
    print(f"numbers verified, B minus A: {100 * res['numbers_diff']:+.2f} points (95% range {100 * res['numbers_range'][0]:+.2f} to {100 * res['numbers_range'][1]:+.2f})")
    print("B is clearly better than A under the N10 rule:", "YES" if res["b_clearly_better"] else "NO")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Implement the fight evaluation script**

**File: demo/eval_fight_llm.py**
```python
"""Run a local model over fight briefs sampled from Dataset v1 and measure how faithful its RAW first attempt is.
Resumable: records are appended to research/llm_eval/fight_<tag>.jsonl (champion names and numbers only, no identifiers).
Usage: python demo/eval_fight_llm.py --model qwen3:8b --n 200 [--seed 11] [--retries 2] [--tag NAME]
"""
import argparse, collections, json, pathlib, random, statistics, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "vision"))
import coach, fightdata, fightnote, fightrules, llm


def evaluate_one(match, timeline, pid, rng, vocab, model, retries=2, seed=7, chat=llm.chat):
    """One record for one randomly chosen fight (with kills) of the player, or None when the player has no such fight."""
    briefs = []
    for window, facts in fightdata.fights_of(match, timeline, pid):
        brief = fightrules.make_fight_brief(facts, vocab)
        if brief:
            briefs.append((window, facts, brief))
    if not briefs:
        return None
    window, facts, brief = rng.choice(briefs)
    res = fightnote.generate_note(brief, vocab, model, retries=retries, seed=seed, chat=chat)
    first = res["attempts"][0]
    return {"match": match["metadata"]["matchId"], "fight_id": window["fight_id"], "champion": facts["match"]["champion"], "outcome": brief["outcome"],
            "items": len(brief["items"]), "first_ok": first["gate"]["ok"], "final_ok": not res["fallback"], "attempts": len(res["attempts"]),
            "first_stats": first["gate"]["stats"], "first_violations": [{k: v.get(k) for k in ("type", "where", "detail")} for v in first["gate"]["violations"]],
            "agrees_top3": fightnote.agrees(res["report"], brief, 3),
            "seconds_first": first["stats"]["seconds"], "tokens_per_s": first["stats"].get("tokens_per_s"),
            "prompt_tokens": first["stats"].get("prompt_tokens"), "output_tokens": first["stats"].get("output_tokens"),
            "brief": fightrules.fight_brief_text(brief), "note": res["report"]}


def summarise(rows, retries=2):
    """Aggregate numbers for a list of records (errors excluded)."""
    ok = [r for r in rows if "error" not in r]
    n = len(ok)
    if not n:
        return {"n": 0}
    nums, nbad = sum(r["first_stats"]["numbers"] for r in ok), sum(r["first_stats"]["numbers_bad"] for r in ok)
    names, nmbad = sum(r["first_stats"]["names"] for r in ok), sum(r["first_stats"]["names_bad"] for r in ok)
    agree = [r["agrees_top3"] for r in ok if r["agrees_top3"] is not None]
    return {"n": n, "errors": len(rows) - n,
            "first_ok": sum(r["first_ok"] for r in ok), "final_ok": sum(r["final_ok"] for r in ok),
            "numbers": nums, "numbers_bad": nbad, "names": names, "names_bad": nmbad,
            "violations": dict(collections.Counter(v["type"] for r in ok for v in r["first_violations"])),
            "agree_top3": f"{sum(agree)}/{len(agree)}" if agree else "n/a",
            "seconds_first": round(statistics.mean(r["seconds_first"] for r in ok), 1),
            "prompt_tokens": round(statistics.mean(r["prompt_tokens"] or 0 for r in ok))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--retries", type=int, default=2)
    ap.add_argument("--tag", default=None)
    a = ap.parse_args()
    from items import load_items
    out = fightdata.ROOT / "research" / "llm_eval"
    out.mkdir(parents=True, exist_ok=True)
    jf = out / f"fight_{(a.tag or a.model).replace(':', '_').replace('/', '_')}.jsonl"
    done = {json.loads(l)["match"] for l in jf.read_text(encoding="utf-8").splitlines()} if jf.exists() else set()
    vocab = None
    for idx, (mid, pid) in enumerate(fightdata.sample_players(a.n, a.seed)):
        pick = random.Random(f"{a.seed}-{mid}")   # per-match draw: a resume picks the same fight
        if mid in done:
            continue
        try:
            match, tl = fightdata.load(mid)
            if vocab is None:
                vocab = coach.Vocab(load_items(match["info"]["gameVersion"])[0])
            rec = evaluate_one(match, tl, pid, pick, vocab, a.model, a.retries, a.seed + idx)
            rec = rec or {"match": mid, "error": "no fight with kills"}
        except Exception as e:
            rec = {"match": mid, "error": f"{type(e).__name__}: {str(e)[:100]}"}
        with jf.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec) + "\n")
        print(f"[{idx + 1}/{a.n}] {mid} {rec.get('error') or ('first_ok' if rec['first_ok'] else 'first_FAIL')}", flush=True)
    rows = [json.loads(l) for l in jf.read_text(encoding="utf-8").splitlines()]
    s = summarise(rows, a.retries)
    if s["n"]:
        print(f"\n=== {a.model}: {s['n']} fight notes ({s['errors']} without a usable fight or with errors) ===")
        print(f"first attempt passes the gate: {s['first_ok']}/{s['n']} = {100 * s['first_ok'] / s['n']:.1f}%")
        print(f"after up to {a.retries} retries: {s['final_ok']}/{s['n']} = {100 * s['final_ok'] / s['n']:.1f}%")
        print(f"numbers verified (first attempt): {s['numbers'] - s['numbers_bad']}/{s['numbers']}")
        print(f"names verified (first attempt): {s['names'] - s['names_bad']}/{s['names']}")
        print(f"first-attempt violations: {s['violations']}")
        print(f"top factor within the rules' top 3 by salience: {s['agree_top3']} (a consistency measure, not accuracy)")
        print(f"{s['seconds_first']} s per first attempt, {s['prompt_tokens']} prompt tokens")


if __name__ == "__main__":
    main()
```

- [ ] **Step 5: Run the tests to verify they pass**

Run: `python demo/test_fight_eval.py`
Expected: `7/7 tests passed`.

- [ ] **Step 6: Run the whole test set once**

Run:
```bash
for t in test_coach test_coach_loop test_fightfacts test_fightrules test_fightnote test_fight_eval; do python demo/$t.py 2>&1 | tail -1; done
```
Expected, in order: `14/14 tests passed`, `3/3 tests passed`, `11/11 tests passed`, `12/12 tests passed`, `15/15 tests passed`, `7/7 tests passed`.

- [ ] **Step 7: Commit**

```bash
git add demo/eval_fight_llm.py demo/compare_runs.py demo/test_fight_eval.py
git commit -m "fight notes: resumable model evaluation and paired run comparison (N10 rule)" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
```

---

### Task 7: Smoke-run the fight note on the real model (stop rule)

**Files:** none committed (the smoke records are deleted after reading).

- [ ] **Step 1: Run 10 fights on Qwen3-8B**

Run: `python demo/eval_fight_llm.py --model qwen3:8b --n 10 --seed 11 --tag smoke`
Expected: ten lines like `[3/10] EUW1_... first_ok` or `first_FAIL`, then a summary block. Takes roughly one to two minutes if the model answers in about 10 s (the report task measured 10.2 s on 2026-10-20; the fight task is unmeasured).

- [ ] **Step 2: Read three notes with your own eyes**

Run:
```bash
python - <<'EOF'
import json
rows = [json.loads(l) for l in open("research/llm_eval/fight_smoke.jsonl", encoding="utf-8")]
for r in [x for x in rows if "error" not in x][:3]:
    print(r["brief"]); print("NOTE:", json.dumps(r["note"], indent=1)); print("first_ok:", r["first_ok"], [v["type"] for v in r["first_violations"]]); print("-" * 60)
EOF
```
Check by reading: does each factor use only its own finding's numbers? Is the `link` hedged and free of digits? Does `unknown` name something the data really cannot show?

- [ ] **Step 3: Apply the stop rule**

If **fewer than 5 of 10** first attempts pass the gate, stop and do not start Task 8. Print the violations (`first_violations` in the file), decide with the owner whether the cause is the prompt (edit `SYSTEM` in `demo/fightnote.py`, re-run the tests, repeat Step 1), a too-strict gate rule (change it only with a test that shows why), or the model. Record what was changed in the commit message. If 5 or more pass, go on.

- [ ] **Step 4: Delete the smoke records**

Run: `rm research/llm_eval/fight_smoke.jsonl`

---

### Task 8: Day-1 LLM check (N10a)

**Files:**
- Generate: `research/llm_eval/day1_qwen3_8b.jsonl`, `day1_qwen3_4b.jsonl`, `day1_gemma4_e4b.jsonl`, and the same three with the prefix `fight_`

The rule for changing the base model is fixed in `demo/compare_runs.py` and the spec (N10) and is **not** changed after seeing results: another model replaces Qwen3-8B only if its first-attempt gate pass is higher with a 95% range above zero and its numbers-verified rate is not lower.

- [ ] **Step 1: Make sure nothing else is using the GPU, then run the three models on the same 200 matches (reports)**

The same `--n 200 --seed 11` gives the same matches and players for every model. Qwen3-8B is run again (instead of reusing the October file) so all three share code version, rules and sample. Run them one after the other in the background:
```bash
python demo/eval_llm.py --model qwen3:8b --n 200 --seed 11 --tag day1_qwen3_8b > research/llm_eval/day1_qwen3_8b.log 2>&1 && python demo/eval_llm.py --model qwen3:4b --n 200 --seed 11 --tag day1_qwen3_4b > research/llm_eval/day1_qwen3_4b.log 2>&1 && python demo/eval_llm.py --model gemma4:e4b --n 200 --seed 11 --tag day1_gemma4_e4b > research/llm_eval/day1_gemma4_e4b.log 2>&1
```
Use `run_in_background`. Expected duration: about 35 minutes for Qwen3-8B (10.2 s per report, measured 2026-10-20); the other two are unmeasured. Do not poll in a loop; you are notified when it exits. The runs are resumable: if the process dies, run the same command again.
Expected end of each log: a block starting `=== <model>: 200 reports (0 pipeline errors) ===` (a few pipeline errors are tolerable; more than 5 means stop and read the log).

- [ ] **Step 2: Compare each challenger with Qwen3-8B**

Run:
```bash
python demo/compare_runs.py research/llm_eval/day1_qwen3_8b.jsonl research/llm_eval/day1_qwen3_4b.jsonl
python demo/compare_runs.py research/llm_eval/day1_qwen3_8b.jsonl research/llm_eval/day1_gemma4_e4b.jsonl
```
Expected: for each, `shared items: 200` (or the number of matches both finished), two paired differences with 95% ranges, and a final line `B is clearly better than A under the N10 rule: YES` or `NO`. Copy all lines into your notes for Task 10.

- [ ] **Step 3: Run the same three models on 200 fight notes**

```bash
python demo/eval_fight_llm.py --model qwen3:8b --n 200 --seed 11 --tag day1_qwen3_8b > research/llm_eval/fight_day1_qwen3_8b.log 2>&1 && python demo/eval_fight_llm.py --model qwen3:4b --n 200 --seed 11 --tag day1_qwen3_4b > research/llm_eval/fight_day1_qwen3_4b.log 2>&1 && python demo/eval_fight_llm.py --model gemma4:e4b --n 200 --seed 11 --tag day1_gemma4_e4b > research/llm_eval/fight_day1_gemma4_e4b.log 2>&1
```
Use `run_in_background`. Then compare as in Step 2 with the `fight_day1_*.jsonl` files. If a model has more than 20 of 200 records with `no fight with kills` or errors, note it.

- [ ] **Step 4: Decide and record**

- If neither challenger is clearly better on reports **and** fight notes: the base stays Qwen3-8B. Say so in Task 10.
- If one is clearly better on **both**: tell the owner before any change; the training plan (Plan 4) names the base model, and Gemma 4 E4B cannot be QLoRA-tuned on this 8 GB GPU (Unsloth: about 10 GB needed), so a Gemma win would mean a different training route, which is an owner decision.
- If one is clearly better on only one task: report it, keep Qwen3-8B, and let the owner decide.

- [ ] **Step 5: Commit the records and logs**

```bash
git add research/llm_eval/day1_*.jsonl research/llm_eval/fight_day1_*.jsonl research/llm_eval/day1_*.log research/llm_eval/fight_day1_*.log
git commit -m "day-1 LLM check: Qwen3-8B vs Qwen3-4B vs Gemma 4 E4B on 200 reports and 200 fight notes" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
```
(The records hold champion names, numbers and match ids only, as the October eval files do. If `git status` shows any file you did not expect, do not add it.)

---

### Task 9: Day-1 VLM check (N10b)

**Files:**
- Generate: `research/vision_eval/answers/ollama_qwen3-vl_8b/*.json`
- Modify (regenerated): `research/vision_eval/results_pilot.json`, `research/vision_eval/results_pilot.md`

Run this only after Task 8 has finished: one model at a time on the 8 GB GPU.

- [ ] **Step 1: Run Qwen3-VL-8B on the 11 pilot fights**

Run: `python vision/run_questions.py --set pilot --models ollama:qwen3-vl:8b`
Expected: eleven lines `done ollama:qwen3-vl:8b EUN1_4019803525_F01: ... questions, N with errors, S s`. Gemma 4 E4B's answers already exist and are not re-run. If every question has errors, stop and read the first error (a VRAM problem would say so); do not edit the question prompts, they are frozen for the pilot.

- [ ] **Step 2: Score both models side by side**

Run: `python vision/score.py --set pilot --models ollama:gemma4:e4b,ollama:qwen3-vl:8b`
Expected: `wrote results_pilot.json and .md for 2 model(s)`. The Gemma numbers in the regenerated file should equal the ones from 2026-10-26 (death recall 0.000, hit_miss_acc 0.857, candidate_acc 0.262, group D can't-tell 0.789); if they differ, say so.

- [ ] **Step 3: Read the two models against the baselines**

Open `research/vision_eval/results_pilot.md`. For each model note: group A death recall and precision, group B hit_miss_acc against hit_miss_baseline, group C candidate_acc against candidate_baseline, group D cant_tell_rate. A model only counts as seeing something where it clearly beats the baseline next to it. With 11 fights the 95% ranges are wide: say so.

- [ ] **Step 4: Commit**

```bash
git add research/vision_eval/answers research/vision_eval/results_pilot.json research/vision_eval/results_pilot.md
git commit -m "day-1 VLM check: Qwen3-VL-8B beside Gemma 4 E4B on the 11 labelled pilot fights" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
```

---

### Task 10: Record the results and update the project memory

**Files:**
- Modify: `docs/superpowers/specs/2026-11-07-finetuned-coach-fight-notes-design.md`
- Modify: `CLAUDE.md`

- [ ] **Step 1: Add the results to the spec (section 1b)**

In the spec, directly after the table in section 1a, add a section `### 1b. Day-1 check results (date of the run)` with: the three `=== ... ===` summary blocks for reports and for fight notes (first-attempt pass, after retries, numbers verified, invented names, seconds per report), the four `compare_runs.py` outputs, the two sentences from Task 8 Step 4 (what was decided), and from `results_pilot.md` one line per model per group (Task 9 Step 3). Copy the printed numbers; do not round them differently. State the sample (`--n 200 --seed 11`), that the fight-note rules are PROPOSED, and that the gate cannot judge whether the chosen factors were good.

- [ ] **Step 2: Re-read `CLAUDE.md` immediately before editing**

`CLAUDE.md` has been edited from two machines at once (S-041). Run `git pull` if a remote is configured, then read the file fresh. Next free IDs at the time of writing: session **S-043**, decision **D-018**, open question **OQ-24**.

- [ ] **Step 3: Edit `CLAUDE.md`**

(a) In the header, update **Last updated** to `2026-11-07 (S-043 — direction change: LLM + rulebook + fine-tuning as the main system, fight notes with clips, VLM as the last step; design, Plan 1 and day-1 model checks)` ahead of the S-042 text, and add under the existing pointers: `**→ Current direction (2026-11-07)? Read docs/superpowers/specs/2026-11-07-finetuned-coach-fight-notes-design.md and docs/superpowers/plans/2026-11-07-fight-brief-note-and-model-checks.md first** (decisions N1–N10 there, recorded as D-018).`

(b) Append to §4 after the S-042 entries:
```markdown
### S-043 — 2026-11-07 — Direction change: LLM + rulebook + fine-tuning is the main system; fight notes with clips; VLM last (design, Plan 1, day-1 model checks)

**Owner request:** abandon the VLM as the main tool; go back to an LLM fine-tuned on the data from the Riot API, with the rules as a reasoning layer (and enhanced); write LLM context for the recorded fight clips (why the fight was lost, from the data); add a generic untuned VLM at the end that takes the LLM's note and highlights what it can in the clips, after the LLM is finished.
**Corrections found while designing (rule 1):** "VGBench" is the website name of VideoGameBench (Princeton, 2025), a benchmark of VLMs playing retro games, not a model (`V-WEB`); its VG-Agent is a ReAct game-playing scaffold, so only its pattern (scratchpad memory, recent frames, fixed prompt) is copied. The first spec draft said "rules compute, the LLM only words"; the owner meant the LLM reasons on top of the rules: now "rules find, the LLM judges and explains, the gate checks facts" (N9). Model checks showed the LLM and VLM choices had not been tested against alternatives: only Qwen3-8B had ever run on our task; only Gemma 4 E4B had run on the pilot fights (0 of 19 deaths found), Qwen3-VL-8B never.
**Written:** spec `docs/superpowers/specs/2026-11-07-finetuned-coach-fight-notes-design.md` (N1–N10, evidence table 1a, results 1b) and Plan 1 (`docs/superpowers/plans/2026-11-07-fight-brief-note-and-model-checks.md`). Built and tested (48 new tests, all passing, plus the 14 existing gate tests): `demo/fightfacts.py`, `fightrules.py`, `fightnote.py`, `fightdata.py`, `eval_fight_llm.py`, `compare_runs.py`, `validate_fight_rules.py`; `coach.generate` now sits on a shared `generate_task`. Fight rules checked on Dataset v1 (`research/fight_rule_validity_<date>.md`, association only).
**Day-1 model checks (`V-OBS`, 200 matches/fights, seed 11):** (copy the one-line result per model from spec 1b: first-attempt pass, numbers verified, and the N10 verdicts; and the Qwen3-VL-8B vs Gemma 4 E4B pilot lines).
**Not done:** rank bands, per-patch baselines, picks, buff/nerf tracking (Plans 2–3); training data, QLoRA and the 300-brief comparison (Plan 4); report page with clips and the VLM highlight step (Plan 5). No user study or experience result exists.
```

(c) In §11 add a row after D-017:
```markdown
| D-018 | **Direction change (owner, 2026-11-07):** the VLM is no longer the main tool (D-010 and D-017 superseded in emphasis, not deleted). Main system: rules in code as the reasoning layer, a Qwen3-8B fine-tuned by self-distillation on both tasks (post-match report and fight note), a gate that checks facts. Fight clips from the recorded games get an LLM note; an untuned VLM (picked by measured score) highlights last. Full S-040 rulebook scope kept, with a cut line. See the spec, N1–N10. | 2026-11-07 | Owner, S-043. |
```

(d) In §11 mark OQ-22 and OQ-23 resolved: prefix each with `*(RESOLVED S-043 by D-018: ...)*` — OQ-22: "middle direction: rules find, the LLM judges and explains, the gate checks facts"; OQ-23: "fine-tuning kept, with a keep-or-drop rule committed before the run".

(e) In §14 add under the research sources: `- **[S59]** VideoGameBench / VGBench (Zhang, Griffiths, Narasimhan, Press, arXiv:2505.18134; github.com/alexzhang13/VideoGameBench, MIT) — benchmark and VG-Agent scaffold, not a model — V-WEB (README and search summaries; vgagent.py not read, 2026-11-07).` and `- **[R148]** Wang et al. (2026), EgoEsportsQA, arXiv:2604.12320 — V-WEB (html read: best model GPT-5 74.36% perception / 67.98% reasoning; open-source about 21 points lower; Qwen3-VL-8B QLoRA 56.37% → 58.68% on the CS2 subset) — and **[R149]** Wang et al. (2026), GameplayQA, arXiv:2603.24329 — V-ABS.`

- [ ] **Step 4: Commit and (only if the owner says so) push**

```bash
git add docs/superpowers/specs/2026-11-07-finetuned-coach-fight-notes-design.md CLAUDE.md
git commit -m "S-043: day-1 model check results, direction change D-018, VideoGameBench noted" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
```
Do not push without the owner's explicit OK (it goes to the private GitHub repo; ask first).

---

## Amendments made during execution (2026-11-07) — READ BEFORE RE-RUNNING THIS PLAN

The code blocks above are the plan as first written. Code review during execution found real defects, so the files in the repo (branch `fight-notes-week`) now differ from the blocks in Tasks 2, 3, 4 and 6. **The repo files are the source of truth; do not paste the old blocks back.** Each fix was prototyped outside the repo, tested, and installed by a helper; the commit SHAs are in `git log`.

| Commit | Files | What changed and why |
|---|---|---|
| `7eeaa05` | `demo/fightfacts.py`, `demo/test_fightfacts.py` | Only kills within 4,000 map units (`PARAMS["fight_link"]`) of the window's anchors count as part of the fight; before, every kill on the map inside the time window counted (in a probe 21% of windows held a distant kill, outcome changed in about 9%). Docstring lists keys that exist only in some windows. Five new tests; two scenarios rewritten because they relied on the old behaviour. Test count 11 → 16. |
| `7eeaa05` | `demo/fightrules.py`, `demo/test_fightrules.py` | Rule texts reworded so no number is directly followed by a plural noun ("1 champions", "1 wards", "1 deaths"); context line prints whole minutes without a decimal. Two new tests. 12 → 14. |
| `fb539d8` | `demo/fightnote.py`, `demo/test_fightnote.py` | Gate never raises on malformed output; a factor without text is a `structure` violation; extra number words, ordinals, glued digits, invented events and objectives (`EVENT_TERMS`), broader certainty wording; number words not allowed in `link` and `unknown`; factor word limit 40 → 50 (the prompt says 50 too); `agrees` tolerates odd notes. 15 → 23. |
| `57b5714` | `demo/fightfacts.py`, `demo/fixture_fight.py`, `demo/test_fightfacts.py` | Only real wards are counted (`REAL_WARDS`): about half of the `WARD_PLACED` events have wardType `UNDEFINED` or are Teemo mushrooms. The fixture's `ward()` takes a `ward_type`. 16 → 17. The Task 5 table was regenerated after this fix. |
| `bb6b34a` | `demo/compare_runs.py`, `demo/test_fight_eval.py` | Skips a cut-off last line; counts error records and unshared items; prints a warning if the stored briefs differ between runs; refuses the N10 verdict below 100 shared items (`MIN_SHARED`). 7 → 10. |
| `3ec742d`, `3ed2d08` | `research/fight_rule_validity_2026-11-07.md` | Reading section corrected and extended (overlap with the outcome; `outnumbered` and `unspent` move against their labels, OQ-24). |

Current test counts: `test_coach` 14, `test_coach_loop` 3, `test_fightfacts` 17, `test_fightrules` 14, `test_fightnote` 23, `test_fight_eval` 10. Task 0 note: the Qwen3-4B download (2.50 GB) is slow and restarts stalled parts (an earlier note called it "stalled at 2,382 MB", which was wrong: that is the pre-allocated file size, not progress; check real progress with a POST to `http://127.0.0.1:11434/api/pull`, see `CLAUDE.md` S-043); `qwen3-vl:8b` and `gemma4:e4b` were already on the machine. Task 7 result: 9 of 10 fight notes passed the gate on the first try (before and after the ward fix). Task 8 started with Qwen3-8B and Gemma 4 E4B only (Qwen3-4B not yet installed). Status of Tasks 8–10 is kept in `CLAUDE.md` S-043.

## Self-review (done by the plan author)

**Spec coverage** (spec section → task): N9 (rules find, LLM judges, gate checks facts) → Tasks 3–4; section 2 fight brief → Tasks 2–3; section 2 fight-note format → Task 4; section 3 row 1 (fight rules, brief, gate, validation on Dataset v1) → Tasks 2–5; section 4 step 5 comparison machinery (first-try pass, numbers, names, speed, judgement agreement) → Tasks 4 and 6 (`agrees`, `summarise`, `compare_runs`); N10a/N10b day-1 checks → Tasks 8–9; section 7 bookkeeping → Task 10. Not covered here on purpose (listed at the top): section 3 rows 2–5, section 4 steps 1–4 and 6, section 6. The spec's owner spot check of the 11 pilot-fight notes belongs to Plan 5 (it needs the clips and the tuned model).

**Placeholder scan:** no step says "implement later" or "handle edge cases"; every code step has the complete code. The only blanks are values that exist only after a run (numbers printed by the scripts, the date in generated file names), and those steps say where to copy them from.

**Type and name consistency:** `fight_facts(match, timeline, pid, fight)` returns `{'params','match','fight'}` and is used that way in `fightdata.fights_of`, `fightrules.rules/make_fight_brief` and the tests; brief items carry `id, kind, theme, score, text, numbers, names` and `check_note`, `salience_top`, `agrees` read exactly those keys; `coach.generate_task(user, system, schema, check_fn, model, retries, seed, temperature, chat)` is called positionally in `coach.generate` and `fightnote.generate_note` in the same order; `evaluate_one(match, timeline, pid, rng, vocab, model, retries, seed, chat)` matches its call in `main()` and the tests; record keys written by `evaluate_one` (`match, fight_id, first_ok, final_ok, first_stats, first_violations, agrees_top3, seconds_first, prompt_tokens`) are the ones `summarise` and `compare_runs.load` read. All of the code in this plan was run as written in a scratch copy on 2026-11-07: 48 new tests passed and the 14 existing gate tests passed against the refactored `coach.py`; the fight facts and rules ran on 150 real Dataset v1 matches with 0 errors. The model runs (Tasks 7–9) have not been run.
