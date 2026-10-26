"""Tests for vision/redact.py on a synthetic frame (OpenCV needed)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np
import redact, testkit

LAYOUT = {"resolution": [1920, 1080], "minimap": [1654, 812, 256, 256], "nameplate": {"bar_h": [5, 12], "bar_w": [60, 150], "blur_above_px": 18},
          "blur_boxes": [[0, 0, 100, 100]]}


def frame():
    rng = np.random.default_rng(1)
    fr = np.zeros((1080, 1920, 3), np.uint8)
    fr[300:308, 500:600] = (0, 0, 220)                                    # a red health bar, 100 x 8
    fr[282:298, 500:600] = rng.integers(0, 2, (16, 100, 1)) * 255         # 'name' pixels above it
    fr[0:100, 0:100] = rng.integers(0, 2, (100, 100, 1)) * 255            # a fixed panel with names
    return fr


def test_finds_exactly_the_health_bar():
    assert redact.bar_boxes(frame(), (5, 12), (60, 150)) == [(500, 300, 100, 8)]


def test_blurs_the_name_strip_and_fixed_boxes_but_not_the_bar():
    fr = frame()
    out = redact.redact(fr, LAYOUT)
    assert out[282:298, 500:600].std() < 0.5 * fr[282:298, 500:600].std()
    assert out[0:100, 0:100].std() < 0.5 * fr[0:100, 0:100].std()
    assert (out[300:308, 500:600] == fr[300:308, 500:600]).all()
    assert (fr[282:298, 500:600] != out[282:298, 500:600]).any()     # the input frame itself is not changed



def test_bars_inside_the_minimap_are_left_alone():
    fr = frame()
    fr[900:908, 1700:1800] = (0, 0, 220)                                  # a bar-shaped red patch inside the minimap
    fr[882:898, 1700:1800] = np.random.default_rng(3).integers(0, 2, (16, 100, 1)) * 255
    out = redact.redact(fr, LAYOUT)
    assert (out[882:898, 1700:1800] == fr[882:898, 1700:1800]).all()


if __name__ == "__main__":
    testkit.run(globals())
