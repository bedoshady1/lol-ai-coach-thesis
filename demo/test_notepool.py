"""Tests for demo/notepool.py: the selection logic and the batch check (no dataset, no model)."""
import pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import coach, fights, fightfacts2, fightsheet, fixture_fight as fx, notepool, testkit

VOCAB = coach.Vocab({}, {c: c for c in fx.CHAMPS})


def cand(i, outcome="lost", role="top", themes=()):
    return {"key": f"k{i:03d}", "match": f"m{i:03d}", "outcome": outcome, "role": role, "themes": set(themes)}


def test_select_is_deterministic_and_has_one_fight_per_match():
    cands = [cand(i, ["won", "lost", "even"][i % 3], ["top", "jungle", "middle"][i % 3]) for i in range(60)] + [cand(100, "won", "top", ["wipe"]), cand(100 + 1000, "won")]
    cands[-1]["match"] = "m100"   # a second fight of the same match
    a, b = notepool.select(cands, 30, seed=3), notepool.select(cands, 30, seed=3)
    assert [c["key"] for c in a] == [c["key"] for c in b]
    assert len({c["match"] for c in a}) == len(a) == 30


def test_special_quotas_come_first():
    cands = [cand(i, themes=["multikill"] if i < 20 else []) for i in range(100)]
    chosen = notepool.select(cands, 40, seed=1)
    assert sum("multikill" in c["themes"] for c in chosen) == notepool.SPECIAL["multikill"]


def test_fill_balances_outcomes():
    cands = [cand(i, "lost") for i in range(100)] + [cand(200 + i, "won") for i in range(100)] + [cand(400 + i, "even") for i in range(100)]
    chosen = notepool.select(cands, 100, seed=2)
    counts = {o: sum(c["outcome"] == o for c in chosen) for o in ("won", "lost", "even")}
    assert counts["won"] >= 38 and counts["lost"] >= 38 and 12 <= counts["even"] <= 20, counts


def test_select_returns_fewer_when_the_pool_is_small():
    assert len(notepool.select([cand(i) for i in range(5)], 20)) == 5


def test_check_batch_runs_the_gate_and_reports_unknown_items():
    match, tl = fx.make_world(events=[fx.kill(600, 1, 6), fx.kill(601, 1, 7)])
    sheet = fightsheet.build_sheet(fightfacts2.fight_facts2(match, tl, 1, fights.fight_windows(match, tl, 1)[0], fx.ITEMS), VOCAB)
    T = {i["theme"]: i for i in sheet["items"]}
    note = {"headline": "Your side won this fight and you took part in both kills.",
            "factors": [{"refs": [T["multikill"]["id"]], "text": T["multikill"]["text"]}, {"refs": [T["no_death_win"]["id"]], "text": T["no_death_win"]["text"]}],
            "read": "Taking the first target quickly could be what made this fight easy.", "advice": ["You could repeat this by hitting the first target quickly."], "check": ["How low were they when you engaged?"], "encouragement": "Nicely done."}
    pool = {1: {"sheet": sheet, "patch": "16.21"}}
    res = notepool.check_batch([{"n": 1, "note": note}, {"n": 2, "note": note}], pool, lambda patch: VOCAB)
    assert res[0][0] == 1 and res[0][1]["ok"], res[0][1]["violations"]
    assert res[1][1]["ok"] is False and res[1][1]["violations"][0]["type"] == "pool"


testkit.run(globals())
