"""Tests for demo/vlmcheck.py: answer checks, frame times, the run with code answers first and the model for the rest (fake model, fake measurement, synthetic video)."""
import copy, json, pathlib, sys, tempfile
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import coach, testkit, vlmcheck as vc

TEAMS = {"100": ["Lux", "Kayn", "Ezreal", "Morgana", "Gangplank"], "200": ["Vex", "Caitlyn", "Rammus", "Malzahar", "Tryndamere"]}
NAMES = TEAMS["100"] + TEAMS["200"]
CTX = {"fight_id": "M1_F01", "window": {"start_s": 100.0, "end_s": 125.0}, "t_key": 120.0, "first_kill_s": 112.0, "key_kind": "death", "died": True, "allies_near": 0,
       "zone_where": "the top lane, on your own side of the map", "death_pos": [1500.0, 12000.0], "took_part": ["Lux", "Vex"], "player": "Lux", "player_team": "100", "teams": TEAMS,
       "pids": {"Lux": 1, "Vex": 6}, "spells": {"1": ["Flash", "Ignite"], "6": ["Flash", "Heal"]},
       "questions": ["Who engaged first, and on whom?", "Was Flash ready when Vex reached you?"]}
VOCAB = coach.Vocab({}, {c: c for c in NAMES + ["Zilean"]})
MEASURED = {"position": {"verdict": "consistent", "distance": 200, "camera_zone": "the top lane", "score": 0.9, "data_zone": "the top lane"}, "allies": None,
            "health": [{"champion": "Lux", "health": 0.5}], "spells": [{"champion": "Lux", "spells": [{"slot": 1, "v": 60, "state": "cooldown", "name": "Flash"}, {"slot": 2, "v": 140, "state": "ready", "name": "Ignite"}]}],
            "skipped": [], "game_times": {"position": 118.5, "start": 108.0, "spells": 118.5}}


def video(seconds=30, fps=5):
    import cv2, numpy as np
    p = pathlib.Path(tempfile.mkdtemp(prefix="vlm_test_")) / "c.mp4"
    w = cv2.VideoWriter(str(p), cv2.VideoWriter_fourcc(*"mp4v"), fps, (64, 48))
    for i in range(seconds * fps):
        w.write(np.full((48, 64, 3), i % 255, dtype="uint8"))
    w.release()
    return p


def fake_frames(times, kind):
    return [f"{kind}_{t}.jpg" for t in times]


class Fake:
    """A fake vlm.ask: records the requests, answers the check-in request."""
    def __init__(self, answer=None, error=None):
        self.calls, self.answer, self.error = [], answer, error

    def __call__(self, spec, q, seed=7):
        self.calls.append(q)
        if self.error:
            return {"answer": None, "raw": "", "seconds": 0.1, "error": self.error}
        return {"answer": copy.deepcopy(self.answer), "raw": json.dumps(self.answer), "seconds": 1.5, "error": None}


GOOD = {"answers": [{"question": 1, "answer": "Vex", "evidence": "Vex walks into your champion first."}]}


def measure_fake(m):
    return lambda ctx, clip, start, length=None: copy.deepcopy(m)


def test_gate_text_rules():
    ok = lambda t: vc.gate_text(t, NAMES, VOCAB)[0]
    assert ok("Vex walks up to your champion.") and not ok("") and not ok(None)
    assert not ok("x " * 26) and not ok("Vex at minute 5") and not ok("You died because of Vex") and not ok("Zilean is near your champion")


def test_checkin_answers_are_checked_one_by_one():
    qs = ["Who engaged first?", "Was it Flash?"]
    items = vc.check_checkin({"answers": [{"question": 1, "answer": "Vex", "evidence": "Vex walks in first."}, {"question": 2, "answer": "cant_tell", "evidence": ""}]}, qs, NAMES, VOCAB)
    assert [i["usable"] for i in items] == [True, True] and items[0]["answer"] == "Vex" and items[1]["answer"] == "cant_tell"
    bad = {"answers": [{"question": 1, "answer": "Zilean", "evidence": "x"}, {"question": 2, "answer": "yes", "evidence": "Flash is ready 5 seconds ago"}]}
    items = vc.check_checkin(bad, qs, NAMES, VOCAB)
    assert [i["usable"] for i in items] == [False, False] and all(i["answer"] == "cant_tell" for i in items) and "allowed" in items[0]["reason"] and "number" in items[1]["reason"]
    assert [i["reason"] for i in vc.check_checkin({"answers": []}, qs, NAMES)] == ["the model gave no answer"] * 2
    for junk in (None, "text", {"answers": "x"}, {"answers": [None, 3, {"question": "a"}]}):
        assert len(vc.check_checkin(junk, qs, NAMES)) == 2     # never raises


def test_frame_times_follow_the_first_kill_and_the_death():
    ts = vc.checkin_times(CTX, 100.0, 40.0)
    assert ts == [4.0, 6.0, 8.0, 10.0, 11.0, 12.0, 18.5]       # 8, 6, 4, 2, 1 and 0 s before the first kill (112 s) and 1.5 s before the death (120 s), as clip times
    assert vc.checkin_times(dict(CTX, died=False), 100.0, 40.0) == ts[:-1]
    ts = vc.checkin_times(CTX, 110.0, 40.0)                       # a clip that starts after the early frames: only the later ones exist
    assert ts == [0.0, 1.0, 2.0, 8.5]
    ts = vc.checkin_times(dict(CTX, first_kill_s=None), 100.0, 30.0)     # no event times: evenly spaced over the window
    assert len(ts) == 6 and ts[0] == 0.0 and abs(ts[-1] - 24.9) < 0.11
    assert vc.checkin_times(dict(CTX, first_kill_s=None), 200.0, 30.0) == []   # the clip does not cover the window


def test_code_answers_come_first_and_the_model_gets_only_the_rest():
    fake = Fake(GOOD)
    r = vc.run_check(CTX, video(), 100.0, ask=fake, frame_fn=fake_frames, vocab=VOCAB, measure=measure_fake(MEASURED))
    assert len(fake.calls) == 1 and "Question 1: Who engaged first" in fake.calls[0]["user"] and "Flash" not in fake.calls[0]["user"].split("Question 1")[1]
    assert fake.calls[0]["schema"]["properties"]["answers"]["maxItems"] == 1 and len(fake.calls[0]["images"]) == 7
    a, b = r["checkin"]["items"]
    assert a["asked"] and a["answer"] == "Vex" and a["code"] is None
    assert b["code"]["answer"].startswith("Your Flash looked on cooldown") and not b["asked"]
    assert r["measured"]["position"]["verdict"] == "consistent" and r["measured_error"] is None and r["model"] == vc.SPEC


def test_no_model_call_when_the_code_answered_everything():
    ctx = dict(CTX, questions=["Was Flash ready when Vex reached you?"])
    fake = Fake(GOOD)
    r = vc.run_check(ctx, video(), 100.0, ask=fake, frame_fn=fake_frames, vocab=VOCAB, measure=measure_fake(MEASURED))
    assert fake.calls == [] and "image code" in r["checkin"]["skipped"] and r["checkin"]["items"][0]["code"]


def test_a_fight_without_a_note_has_no_questions():
    r = vc.run_check(dict(CTX, questions=[]), video(), 100.0, ask=Fake(GOOD), frame_fn=fake_frames, vocab=VOCAB, measure=measure_fake(MEASURED))
    assert r["checkin"]["skipped"] and r["checkin"]["items"] == [] and r["measured"] is not None


def test_a_model_error_is_reported_and_the_measurements_survive():
    r = vc.run_check(CTX, video(), 100.0, ask=Fake(error="URLError: refused"), frame_fn=fake_frames, vocab=VOCAB, measure=measure_fake(MEASURED))
    assert "refused" in r["checkin"]["error"] and r["measured"] is not None
    assert r["checkin"]["items"][1]["code"] and r["checkin"]["items"][0]["answer"] is None      # the code answer is still there


def test_a_failing_measurement_is_reported_and_the_model_still_runs():
    def boom(ctx, clip, start, length=None):
        raise RuntimeError("no panel")
    fake = Fake({"answers": [{"question": 1, "answer": "cant_tell", "evidence": ""}, {"question": 2, "answer": "cant_tell", "evidence": ""}]})
    r = vc.run_check(CTX, video(), 100.0, ask=fake, frame_fn=fake_frames, vocab=VOCAB, measure=boom)
    assert "no panel" in r["measured_error"] and r["measured"] is None and len(fake.calls) == 1 and "Question 2" in fake.calls[0]["user"]


def test_a_clip_that_misses_the_fight_is_reported():
    r = vc.run_check(dict(CTX, first_kill_s=None), video(), 500.0, ask=Fake(GOOD), frame_fn=fake_frames, vocab=VOCAB, measure=measure_fake(dict(MEASURED, spells=None)))
    assert "does not cover" in r["checkin"]["skipped"]


def test_frames_that_cannot_be_cut_give_an_error_text():
    r = vc.run_check(CTX, video(), 100.0, ask=Fake(GOOD), frame_fn=lambda t, k: [], vocab=VOCAB, measure=measure_fake(MEASURED))
    assert "could not cut" in r["checkin"]["error"]


def test_results_are_saved_by_clip_signature():
    d = pathlib.Path(tempfile.mkdtemp(prefix="vlm_res_"))
    v = video()
    sig = vc.signature(v, 100.0)
    assert sig.startswith("v5-")
    vc.save_result("M1_F01", sig, {"x": 1}, d)
    assert vc.load_result("M1_F01", sig, d) == {"x": 1}
    assert vc.load_result("M1_F01", vc.signature(v, 101.0), d) is None and vc.load_result("M1_F02", sig, d) is None


testkit.run(globals())
