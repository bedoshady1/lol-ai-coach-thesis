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
    def __init__(self, write_as=None, busy_polls=1):
        self.calls, self.write_as, self.busy = [], write_as, busy_polls

    def __call__(self, method, path, body=None):
        self.calls.append((method, path, body))
        if method == "POST" and path == "/replay/recording":
            target = pathlib.Path(body["path"])
            folder = target if FIELDS["values"]["path_is_folder"] else target.parent
            (folder / (self.write_as or target.name)).write_bytes(b"x" * 10)
        if method == "GET" and path == "/replay/recording":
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
        out = record.record_window(FIELDS, 10.0, 20.0, pathlib.Path(d) / "a.webm", "Lux", call=fake, poll_s=0)
        assert out.exists()
        assert [p for m, p, _ in fake.calls if m == "POST"] == ["/replay/render", "/replay/playback", "/replay/recording"]
        assert sum(1 for m, _, _ in fake.calls if m == "GET") == 3


def test_a_file_saved_under_another_name_is_renamed():
    with tempfile.TemporaryDirectory() as d:
        fake = FakeClient(write_as="Replay-2026-10-24.webm")
        out = record.record_window(FIELDS, 10.0, 20.0, pathlib.Path(d) / "b.webm", "Lux", call=fake, poll_s=0)
        assert out.name == "b.webm" and out.exists()


if __name__ == "__main__":
    testkit.run(globals())
