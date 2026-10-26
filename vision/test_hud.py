"""Tests for vision/hud.py on synthetic images and series (OpenCV needed, no game client).

G2 (2026-10-26): the replay view has no ability bar or own-health HUD, so the HUD reader only reads the thin health bar
in the player's side panel (frames at the left and right edge of the screen).
"""
import json, pathlib, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np
import hud, testkit


def test_slot_follows_participant_order_and_team():
    assert hud.slot_of(1) == ("left", 0) and hud.slot_of(5) == ("left", 4)
    assert hud.slot_of(6) == ("right", 0) and hud.slot_of(7) == ("right", 1) and hud.slot_of(10) == ("right", 4)


def test_health_bar_boxes_are_spaced_by_the_slot_pitch():
    a, b = hud.health_bar_box(7), hud.health_bar_box(8)
    assert b[1] - a[1] == hud.SLOT_PITCH and a[0] == b[0] == hud.BAR_X["right"] and a[2:] == [hud.BAR_W, hud.BAR_H]
    assert hud.health_bar_box(1)[0] == hud.BAR_X["left"]


def test_health_fraction_counts_green_columns():
    bar = np.full((6, 41, 3), 30, np.uint8)
    bar[:, :16] = (30, 200, 30)
    assert abs(hud.health_fraction(bar) - 16 / 41) < 0.03


def test_an_empty_or_dark_bar_is_zero_and_a_full_one_is_one():
    assert hud.health_fraction(np.full((6, 41, 3), 20, np.uint8)) == 0.0
    full = np.zeros((6, 41, 3), np.uint8)
    full[:] = (30, 200, 30)
    assert hud.health_fraction(full) == 1.0


def test_health_drops_finds_sudden_loss_only():
    sudden = [(round(k * 0.1, 2), 1.0 if k < 20 else 0.85) for k in range(40)]
    assert hud.health_drops(sudden) == [2.0]
    slow = [(round(k * 0.1, 2), 1.0 - 0.01 * k) for k in range(40)]
    assert hud.health_drops(slow) == []


def test_two_hits_close_together_count_once():
    s = [(round(k * 0.1, 2), 1.0) for k in range(10)] + [(1.0, 0.85), (1.1, 0.85), (1.2, 0.7)] + [(round(1.3 + k * 0.1, 2), 0.7) for k in range(10)]
    assert hud.health_drops(s) == [1.0]


def _layout(**over):
    lay = {"resolution": [1920, 1080], "minimap": [1654, 812, 256, 256], "minimap_icon_px": 26,
           "nameplate": {"bar_h": [9, 12], "bar_w": [20, 110], "blur_above_px": 30}, "blur_boxes": [[0, 134, 100, 18]], "casts_from": "vlm"}
    lay.update(over)
    return lay


def test_load_layout_accepts_a_complete_file_and_rejects_bad_ones():
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "hud.json"
        p.write_text(json.dumps(_layout()))
        assert hud.load_layout(p)["casts_from"] == "vlm"
        for bad in (_layout(minimap=[1800, 900, 280, 280]), _layout(casts_from="hud"), {"resolution": [1920, 1080]},
                    _layout(resolution=[1280, 720])):
            p.write_text(json.dumps(bad))
            try:
                hud.load_layout(p)
                raise AssertionError(f"accepted a bad layout: {bad}")
            except ValueError:
                pass


if __name__ == "__main__":
    testkit.run(globals())
