"""Tests for vision/replay_api.py (no game client needed)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import replay_api, testkit


def test_fields_file_has_every_section_and_value():
    f = replay_api.load_fields()
    for s in ("render", "playback", "recording", "values"):
        assert s in f, s
    for k in ("codec", "extension", "path_is_folder", "select_by", "fog", "time_offset_s", "team_colors"):
        assert k in f["values"], k
    assert f["values"]["select_by"] in ("champion", "riot_name")
    assert set(f["values"]["team_colors"]) == {"100", "200"}


def test_missing_fields_lists_names_the_client_does_not_have():
    fields = {"render": {"camera_attached": "cameraAttached", "kill_callouts": "interfaceKillCallouts"},
              "playback": {"time": "time"}, "recording": {"codec": "codec"}}
    observed = {"render": {"cameraAttached": False}, "playback": {"time": 12.0}, "recording": None}
    assert replay_api.missing_fields(fields, observed) == [
        ("render", "kill_callouts", "interfaceKillCallouts"), ("recording", "codec", "codec")]


if __name__ == "__main__":
    testkit.run(globals())
