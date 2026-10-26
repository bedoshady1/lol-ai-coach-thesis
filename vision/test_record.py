"""Tests for vision/record.py with a fake Replay API (no game client)."""
import pathlib, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import record, testkit

FIELDS = {
    "render": {"camera_attached": "cameraAttached", "selection_name": "selectionName", "fog_of_war": "fogOfWar",
               "kill_callouts": "interfaceKillCallouts", "announcements": "interfaceAnnounce", "chat": "interfaceChat"},
    "playback": {"time": "time", "paused": "paused", "length": "length", "speed": "speed"},
    "recording": {"recording": "recording", "codec": "codec", "start": "startTime", "end": "endTime", "fps": "framesPerSecond",
                  "width": "width", "height": "height", "path": "path", "lossless": "lossless", "enforce_fps": "enforceFrameRate",
                  "speed": "replaySpeed"},
    "values": {"codec": "webm", "extension": "webm", "path_is_folder": False, "select_by": "champion", "fog": None,
               "time_offset_s": 0.5, "team_colors": {"100": "blue", "200": "red"}}}


class FakeClient:
    """Records calls; on POST /replay/recording writes the clip (optionally under another name); GET reports busy N times."""
    def __init__(self, write_as=None, busy_polls=1, not_started_polls=0):
        self.calls, self.write_as, self.busy, self.late = [], write_as, busy_polls, not_started_polls
        self.busy0 = busy_polls

    def __call__(self, method, path, body=None):
        self.calls.append((method, path, body))
        if method == "POST" and path == "/replay/recording":
            self.busy = self.busy0      # every new recording is busy again
            target = pathlib.Path(body["path"])
            folder = target if FIELDS["values"]["path_is_folder"] else target.parent
            (folder / (self.write_as or target.name)).write_bytes(b"x" * 10)
        if method == "GET" and path == "/replay/recording":
            if self.late > 0:    # the client seeks first and reports 'not recording' until it starts
                self.late -= 1
                return {"recording": False}
            self.busy -= 1
            return {"recording": self.busy >= 0}
        return {}


def test_render_body_hides_kill_feed_and_skips_unknown_fog():
    assert record.render_body(FIELDS, "Lux") == {"cameraAttached": True, "selectionName": "Lux", "interfaceKillCallouts": False,
                                                 "interfaceAnnounce": False, "interfaceChat": False}
    f2 = dict(FIELDS, values=dict(FIELDS["values"], fog="order"))
    assert record.render_body(f2, "Lux")["fogOfWar"] == "order"


def test_the_time_offset_is_added_to_every_time():
    assert record.playback_body(FIELDS, 100.0)["time"] == 100.5
    r = record.recording_body(FIELDS, 100.0, 130.0, "clip.webm")
    assert (r["startTime"], r["endTime"]) == (100.5, 130.5)
    assert r["framesPerSecond"] == 30 and (r["width"], r["height"]) == (1920, 1080)
    assert pathlib.Path(r["path"]).is_absolute() and r["path"].endswith("clip.webm")


def test_recording_path_can_be_a_folder():
    f2 = dict(FIELDS, values=dict(FIELDS["values"], path_is_folder=True))
    r = record.recording_body(f2, 1.0, 2.0, "clips/a.webm")
    assert r["path"].endswith("clips")


def test_select_value_uses_champion_or_riot_name():
    m = {"info": {"participants": [{"participantId": 3, "championName": "Lux", "riotIdGameName": "SomeName"}]}}
    assert record.select_value(m, 3, FIELDS) == "Lux"
    f2 = dict(FIELDS, values=dict(FIELDS["values"], select_by="riot_name"))
    assert record.select_value(m, 3, f2) == "SomeName"


def test_record_window_posts_in_order_and_waits_until_done():
    with tempfile.TemporaryDirectory() as d:
        fake = FakeClient(busy_polls=2)
        out = record.record_window(FIELDS, 10.0, 20.0, pathlib.Path(d) / "a.webm", "Lux", call=fake, poll_s=0, video_seconds=lambda p: 99.0)
        assert out.exists()
        assert [p for m, p, _ in fake.calls if m == "POST"] == ["/replay/render", "/replay/playback", "/replay/recording"]
        assert sum(1 for m, p, _ in fake.calls if m == "GET" and p == "/replay/recording") == 3


def test_a_slow_start_is_not_mistaken_for_a_finished_recording():
    with tempfile.TemporaryDirectory() as d:
        fake = FakeClient(busy_polls=2, not_started_polls=3)
        out = record.record_window(FIELDS, 10.0, 20.0, pathlib.Path(d) / "c.webm", "Lux", call=fake, poll_s=0, video_seconds=lambda p: 99.0)
        assert out.exists()
        assert sum(1 for m, p, _ in fake.calls if m == "GET" and p == "/replay/recording") == 3 + 3   # 3 'not started' + 3 until done


def test_a_recording_that_never_starts_raises():
    with tempfile.TemporaryDirectory() as d:
        fake = FakeClient(not_started_polls=10 ** 6)
        try:
            record.record_window(FIELDS, 10.0, 20.0, pathlib.Path(d) / "e.webm", "Lux", call=fake, poll_s=0, start_timeout_s=0.05, video_seconds=lambda p: 99.0)
        except TimeoutError:
            return
        raise AssertionError("expected TimeoutError")


def test_a_short_clip_is_re_recorded_with_a_longer_request():
    """G1 finding: the client stops at its own clock and the video covers only ~45% of the requested window."""
    with tempfile.TemporaryDirectory() as d:
        fake = FakeClient()
        lengths = iter([5.0, 9.0, 31.0])          # video seconds produced by attempt 1, 2, 3
        out = record.record_window(FIELDS, 100.0, 130.0, pathlib.Path(d) / "s.webm", "Lux", call=fake, poll_s=0,
                                   video_seconds=lambda p: next(lengths), overshoot=2.0)
        ends = [b["endTime"] for m, p, b in fake.calls if m == "POST" and p == "/replay/recording"]
        assert len(ends) == 3 and ends[0] == 100.5 + 60.0 and ends[1] > ends[0] and ends[2] > ends[1], ends
        assert out.exists()


def test_recording_gives_up_when_the_clip_stays_short():
    with tempfile.TemporaryDirectory() as d:
        try:
            record.record_window(FIELDS, 100.0, 130.0, pathlib.Path(d) / "x.webm", "Lux", call=FakeClient(), poll_s=0,
                                 video_seconds=lambda p: 1.0, max_tries=2)
        except RuntimeError:
            return
        raise AssertionError("expected RuntimeError")


def test_the_request_is_cut_at_the_end_of_the_replay():
    with tempfile.TemporaryDirectory() as d:
        class Short(FakeClient):
            def __call__(self, method, path, body=None):
                if method == "GET" and path == "/replay/playback":
                    return {"length": 140.0, "seeking": False}
                return super().__call__(method, path, body)
        fake = Short()
        record.record_window(FIELDS, 100.0, 130.0, pathlib.Path(d) / "y.webm", "Lux", call=fake, poll_s=0,
                             video_seconds=lambda p: 40.0, overshoot=3.0)
        ends = [b["endTime"] for m, p, b in fake.calls if m == "POST" and p == "/replay/recording"]
        assert ends == [140.0], ends


def test_it_waits_for_the_seek_before_recording():
    with tempfile.TemporaryDirectory() as d:
        class Seeky(FakeClient):
            def __init__(self):
                FakeClient.__init__(self)
                self.seeking = 3
            def __call__(self, method, path, body=None):
                if method == "GET" and path == "/replay/playback":
                    self.calls.append((method, path, body))
                    self.seeking -= 1
                    return {"seeking": self.seeking >= 0, "length": 1e9}
                return FakeClient.__call__(self, method, path, body)
        fake = Seeky()
        record.record_window(FIELDS, 10.0, 20.0, pathlib.Path(d) / "k.webm", "Lux", call=fake, poll_s=0, video_seconds=lambda p: 99.0)
        kinds = [(m, p) for m, p, _ in fake.calls]
        assert kinds.index(("POST", "/replay/recording")) > max(i for i, k in enumerate(kinds) if k == ("GET", "/replay/playback"))
        assert fake.seeking < 0


def test_a_file_saved_under_another_name_is_renamed():
    with tempfile.TemporaryDirectory() as d:
        fake = FakeClient(write_as="Replay-2026-10-24.webm")
        out = record.record_window(FIELDS, 10.0, 20.0, pathlib.Path(d) / "b.webm", "Lux", call=fake, poll_s=0, video_seconds=lambda p: 99.0)
        assert out.name == "b.webm" and out.exists()


if __name__ == "__main__":
    testkit.run(globals())
