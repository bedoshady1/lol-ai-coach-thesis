"""Tests for vision/run_questions.py with a fake model and fake frames (no video, no model)."""
import collections, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_questions as rq
import testkit

ROSTER = {"player": "Lux", "player_team": "100",
          "teams": {"100": ["Lux", "Kayn", "Ezreal", "Morgana", "Gangplank"], "200": ["Vex", "Caitlyn", "Rammus", "Malzahar", "Tryndamere"]}}
COLOURS = {"100": "blue", "200": "red"}


def fake_frames(times, kind):
    return [f"{kind}_{t}.jpg" for t in times]


def test_plan_a_cuts_two_second_pieces_and_clamps_to_the_clip():
    p = rq.plan_a(7.0)
    assert [x["start"] for x in p] == [0.0, 2.0, 4.0, 6.0] and p[-1]["times"] == [6.0, 6.5, 7.0]


def test_plan_b_window_and_cast_frame():
    b = rq.plan_b([{"t": 5.0, "key": "Q"}], 30.0)[0]
    assert len(b["times"]) == 16 and b["times"][0] == 4.7 and b["times"][-1] == 6.2
    assert rq.nearest_frame(b["times"], 5.0) == 4
    early = rq.plan_b([{"t": 0.1, "key": "Q"}], 30.0)[0]
    assert early["times"][0] == 0.0 and rq.nearest_frame(early["times"], 0.1) == 2


def test_plan_c_and_d():
    c = rq.plan_c([3.0], 30.0)[0]
    assert len(c["times"]) == 9 and (c["times"][0], c["times"][-1]) == (2.0, 3.0)
    assert len(rq.plan_d(7.0)) == 15


def test_ask_fight_asks_every_group():
    plan = rq.plan_frames(4.0, [{"t": 1.0, "key": "Q"}], [2.0])
    calls = []

    def fake_ask(spec, q):
        calls.append(q["group"])
        return {"answer": {"ok": True}, "error": None, "seconds": 0.1}
    doc = rq.ask_fight("EUN1_1_F01", ROSTER, COLOURS, plan, "hud", "ollama:m", fake_ask, fake_frames)
    assert collections.Counter(calls) == {"A": 2, "B": 1, "C": 1, "D": 9}
    assert doc["B"][0]["key"] == "Q" and doc["config"]["FRAMES_PER_PIECE"] == 4 and doc["model"] == "ollama:m"


def test_missing_frames_are_recorded_not_asked():
    def never(spec, q):
        raise AssertionError("asked without frames")
    doc = rq.ask_fight("EUN1_1_F01", ROSTER, COLOURS, rq.plan_frames(2.0, [{"t": 1.0, "key": "W"}], []), "hud", "ollama:m",
                       never, lambda times, kind: [])
    entries = doc["A"] + doc["B"] + doc["D"]
    assert entries and all(e["error"] == "frames missing" and e["answer"] is None for e in entries)


def test_cast_finding_feeds_group_b_when_the_hud_cannot():
    def fake_ask(spec, q):
        if q["group"] == "cast_finding":
            return {"answer": {"casts": [{"key": "W", "frame": 2}]}, "error": None, "seconds": 0}
        return {"answer": {}, "error": None, "seconds": 0}
    doc = rq.ask_fight("EUN1_1_F01", ROSTER, COLOURS, rq.plan_frames(2.0, [], []), "vlm", "ollama:m", fake_ask, fake_frames)
    assert doc["vlm_casts"] == [{"t": 0.5, "key": "W"}] and [b["key"] for b in doc["B"]] == ["W"]


def test_player_pid_comes_from_team_and_roster_order():
    assert rq.player_pid(ROSTER) == 1
    red = dict(ROSTER, player="Rammus", player_team="200")
    assert rq.player_pid(red) == 8


if __name__ == "__main__":
    testkit.run(globals())
