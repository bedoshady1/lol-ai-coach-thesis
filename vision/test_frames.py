"""Tests for vision/frames.py and align.kill_anchors on a synthetic video (OpenCV needed, no game client)."""
import pathlib, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import cv2
import numpy as np
import align, frames, testkit


def make_clip(path, n=90, fps=30, size=(320, 180)):
    vw = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), fps, size)
    for i in range(n):
        vw.write(np.full((size[1], size[0], 3), (i * 2) % 256, np.uint8))
    vw.release()


def test_info_counts_frames_and_length():
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "c.avi"
        make_clip(p)
        info = frames.video_info(p)
        assert info["frames"] == 90 and abs(info["duration_s"] - 3.0) < 1e-6
        assert (info["width"], info["height"]) == (320, 180) and info["bytes"] > 0


def test_iter_frames_every_half_second():
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "c.avi"
        make_clip(p)
        assert [t for t, _ in frames.iter_frames(p, 0.5)] == [0.0, 0.5, 1.0, 1.5, 2.0, 2.5]


def test_frames_at_returns_the_right_frame_and_skips_past_the_end():
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "c.avi"
        make_clip(p)
        got = frames.frames_at(p, [1.0, 9.0])
        assert set(got) == {1.0}
        assert abs(float(got[1.0].mean()) - 60) < 4       # frame 30 was filled with 60


def test_crop_scales_1080p_boxes_to_the_frame():
    assert frames.crop(np.zeros((540, 960, 3), np.uint8), [0, 0, 192, 108]).shape[:2] == (54, 96)


def test_save_jpg_resizes_and_creates_folders():
    with tempfile.TemporaryDirectory() as d:
        out = frames.save_jpg(np.zeros((540, 960, 3), np.uint8), pathlib.Path(d) / "x" / "f.jpg", width=480)
        assert cv2.imread(str(out)).shape[:2] == (270, 480)


def test_kill_anchors_skips_objectives_and_takes_the_first_three():
    doc = {"fights": [{"anchors": [{"type": "objective", "t_s": 1}, {"type": "kill", "t_s": 2}]},
                      {"anchors": [{"type": "kill", "t_s": 3}, {"type": "kill", "t_s": 4}, {"type": "kill", "t_s": 5}]}]}
    assert [a["t_s"] for a in align.kill_anchors(doc)] == [2, 3, 4]


if __name__ == "__main__":
    testkit.run(globals())
