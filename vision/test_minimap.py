"""Tests for vision/minimap.py on a synthetic minimap (OpenCV needed, no network)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np
import minimap, testkit


def test_locate_finds_a_pasted_icon_and_ignores_an_absent_one():
    rng = np.random.default_rng(7)
    mm = rng.integers(0, 256, (200, 200, 3), dtype=np.uint8)
    a = rng.integers(0, 256, (20, 20, 3), dtype=np.uint8)
    b = rng.integers(0, 256, (20, 20, 3), dtype=np.uint8)
    mm[60:80, 50:70] = a
    found = minimap.locate(mm, {"Lux": a, "Kayn": b})
    assert "Kayn" not in found, found
    x, y, score = found["Lux"]
    assert abs(x - 60) <= 1 and abs(y - 70) <= 1 and score > 0.95


def test_minimap_pixels_to_map_units():
    assert minimap.to_map_units(100, 0, 200, 200) == (7435.0, 14870.0)
    assert minimap.to_map_units(0, 200, 200, 200) == (0.0, 0.0)


if __name__ == "__main__":
    testkit.run(globals())
