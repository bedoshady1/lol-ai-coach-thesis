"""Tests for demo/clips.py: manual clip storage (temp folder, synthetic video, no network)."""
import io, pathlib, sys, tempfile
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import clips, testkit


def tmp():
    return pathlib.Path(tempfile.mkdtemp(prefix="clips_test_"))


def write_video(path, seconds=2, fps=10, size=(64, 48)):
    import cv2, numpy as np
    w = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), fps, size)   # always mp4v; OpenCV reads by content, so the same bytes can be uploaded as .webm
    for i in range(seconds * fps):
        w.write(np.full((size[1], size[0], 3), (i * 5) % 255, dtype="uint8"))
    w.release()
    return path


def upload(folder, fight="M1_F01", name="a.mp4", data=None, start=None, **kw):
    if data is None:
        data = write_video(tmp() / name).read_bytes()
    return clips.save_clip(fight, name, io.BytesIO(data), len(data), start_s=start, folder=folder, **kw)


def test_a_valid_upload_is_stored_and_found():
    d = tmp()
    r = upload(d, start=177.0)
    assert r["path"].name == "M1_F01.mp4" and clips.clip_path("M1_F01", d) == r["path"]
    assert clips.clip_start("M1_F01", 99.0, d) == 177.0


def test_without_a_start_time_the_window_start_is_used():
    d = tmp()
    upload(d)
    assert clips.clip_start("M1_F01", 176.6, d) == 176.6
    assert clips.clip_start("M1_F99", 5.0, d) == 5.0           # no clip, no sidecar


def test_bad_extension_empty_and_path_tricks_are_refused():
    d = tmp()
    for fight, name, data in [("M1_F01", "a.exe", b"x"), ("M1_F01", "a", b"x"), ("../x", "a.mp4", b"x"), ("M1/F01", "a.mp4", b"x"), ("M1_F01", "a.mp4", b"")]:
        try:
            clips.save_clip(fight, name, io.BytesIO(data), len(data), folder=d)
        except clips.ClipError:
            continue
        raise AssertionError(f"accepted {fight!r} {name!r}")
    assert not any(p.is_file() for p in d.iterdir())


def test_a_file_that_is_not_a_video_is_refused_and_leaves_nothing():
    d = tmp()
    try:
        upload(d, data=b"this is not a video at all" * 100)
    except clips.ClipError as e:
        assert "video" in str(e)
    else:
        raise AssertionError("accepted a non-video")
    assert not list(d.iterdir())


def test_a_short_upload_is_refused():
    d = tmp()
    try:
        clips.save_clip("M1_F01", "a.mp4", io.BytesIO(b"abc"), 10, folder=d, verify=lambda p: None)
    except clips.ClipError as e:
        assert "early" in str(e)
    else:
        raise AssertionError("accepted a short body")
    assert not list(d.iterdir())


def test_the_size_limit_is_enforced(monkey=None):
    d = tmp()
    old = clips.MAX_BYTES
    clips.MAX_BYTES = 10
    try:
        clips.save_clip("M1_F01", "a.mp4", io.BytesIO(b"x" * 11), 11, folder=d, verify=lambda p: None)
    except clips.ClipError as e:
        assert "larger" in str(e)
    else:
        raise AssertionError("accepted an oversized file")
    finally:
        clips.MAX_BYTES = old


def test_replacing_keeps_the_old_clip_in_replaced():
    d = tmp()
    upload(d, name="a.mp4", start=10.0)
    upload(d, name="b.webm", start=20.0, data=write_video(tmp() / "x.mp4").read_bytes())
    assert clips.clip_path("M1_F01", d).suffix == ".webm" and clips.clip_start("M1_F01", 0, d) == 20.0
    kept = list((d / "replaced").iterdir())
    assert any(p.name.endswith("M1_F01.mp4") for p in kept) and any(p.name.endswith(".start.json") for p in kept)


def test_removing_moves_the_clip_and_reports_whether_there_was_one():
    d = tmp()
    upload(d)
    assert clips.remove_clip("M1_F01", d) is True and clips.clip_path("M1_F01", d) is None
    assert clips.remove_clip("M1_F01", d) is False
    assert len(list((d / "replaced").iterdir())) == 1


def test_start_time_parsing():
    assert clips.parse_start("2:57") == 177.0 and clips.parse_start("177") == 177.0 and clips.parse_start("3:05.5") == 185.5
    assert clips.parse_start("") is None and clips.parse_start(None) is None
    for bad in ("abc", "-5", "99:99:99", "9999999"):
        try:
            clips.parse_start(bad)
        except clips.ClipError:
            continue
        raise AssertionError(f"accepted {bad!r}")


testkit.run(globals())
