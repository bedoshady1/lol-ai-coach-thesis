"""Tests for demo/clipcv.py on synthetic 1920x1080 frames (no clip files, no model): camera rectangle, icons, health bars, spell icons, measure(), answers."""
import math, pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import cv2, numpy as np
import clipcv as cc, hud, testkit

MX, MY = 1654, 812                                   # minimap box origin in the 1920x1080 frame (vision/hud_layout.json)
BLUE, RED = (255, 150, 50), (60, 70, 255)            # BGR ring colours


def blank():
    f = np.full((1080, 1920, 3), 20, np.uint8)
    f[MY:MY + 256, MX:MX + 256] = (40, 60, 50)       # dark minimap background (nothing at or above the white threshold)
    return f


def rect(f, cx, cy, thick=2):
    x0, y0 = int(round(cx - cc.BOX_W / 2)), int(round(cy - cc.BOX_H / 2))
    sub = f[MY:MY + 256, MX:MX + 256]
    cv2.rectangle(sub, (x0, y0), (x0 + cc.BOX_W - 1, y0 + cc.BOX_H - 1), (255, 255, 255), thick)


def icon(f, cx, cy, color):
    sub = f[MY:MY + 256, MX:MX + 256]
    cv2.circle(sub, (int(cx), int(cy)), cc.ICON_R, (90, 70, 60), -1)
    cv2.circle(sub, (int(cx), int(cy)), cc.ICON_R, color, 3)
    cv2.circle(sub, (int(cx), int(cy)), 5, (40, 120, 200), -1)


def mini(f):
    return f[MY:MY + 256, MX:MX + 256]


def test_the_camera_rectangle_is_found_inside_and_cut_off_by_the_edge():
    for cx, cy in ((128, 100), (60, 200), (200, 60)):
        f = blank()
        rect(f, cx, cy)
        v = cc.viewport_center(mini(f))
        assert v is not None and abs(v[0] - cx) <= 2 and abs(v[1] - cy) <= 2, (cx, cy, v)
    f = blank()
    rect(f, 125, 12)                                   # the top line of the rectangle lies outside the minimap crop
    v = cc.viewport_center(mini(f))
    assert v is not None and abs(v[0] - 125) <= 3 and abs(v[1] - 12) <= 4, v


def test_no_rectangle_and_clutter_give_none_or_the_rectangle():
    assert cc.viewport_center(mini(blank())) is None
    f = blank()
    for x, y in ((30, 30), (200, 40), (60, 220), (150, 150)):
        cv2.circle(mini(f), (x, y), 3, (255, 255, 255), -1)      # white dots (turrets, wards) are not a rectangle
    assert cc.viewport_center(mini(f)) is None
    rect(f, 100, 120)
    v = cc.viewport_center(mini(f))
    assert v is not None and abs(v[0] - 100) <= 2 and abs(v[1] - 120) <= 2


def test_map_pixel_conversion_round_trips():
    x, y = cc.to_map(128, 64)
    assert abs(x - cc.MAP / 2) < 1 and abs(y - cc.MAP * 0.75) < 1
    assert cc.from_map(x, y) == (128.0, 64.0) or all(abs(a - b) < 1e-6 for a, b in zip(cc.from_map(x, y), (128, 64)))
    assert cc.to_map(-50, 400) == (0.0, 0.0)           # clamped to the map


def test_icons_are_found_with_their_team():
    f = blank()
    for x, y, c in ((50, 60, BLUE), (200, 100, RED), (120, 200, BLUE)):
        icon(f, x, y, c)
    found = cc.champion_icons(mini(f))
    for x, y, team in ((50, 60, "blue"), (200, 100, "red"), (120, 200, "blue")):
        assert any(abs(a - x) <= 3 and abs(b - y) <= 3 and t == team for a, b, t in found), (x, y, team, found)


def test_icons_near_leaves_out_the_players_own_icon():
    icons = [(100, 100, "blue"), (110, 100, "blue"), (130, 100, "red"), (200, 200, "blue")]
    assert cc.icons_near(icons, 100, 100, 43) == {"blue": 1, "red": 1}       # the icon at the centre is the player's own
    assert cc.icons_near(icons, 100, 100, 5) == {"blue": 0, "red": 0}
    assert cc.icons_near(icons, 160, 160, 20) == {"blue": 0, "red": 0}      # no icon within the radius, none dropped as 'own'


def test_spell_states_follow_the_thresholds():
    assert [cc.spell_state(v) for v in (150, 110, 109, 96, 95, 94, 50)] == ["ready", "ready", "unclear", "unclear", "unclear", "cooldown", "cooldown"]


def put_spells(f, pid, v1, v2):
    for box, v in zip(cc.spell_boxes(pid), (v1, v2)):
        x, y, w, h = box
        f[y:y + h, x:x + w] = (v, v, v)


def put_health(f, pid, frac):
    x, y, w, h = hud.health_bar_box(pid)
    f[y:y + h, x:x + w] = (20, 20, 20)
    f[y:y + h, x:x + int(round(w * frac))] = (0, 200, 0)


def test_spells_and_health_are_read_from_the_side_panels():
    f = blank()
    put_spells(f, 3, 140, 60)           # left panel, slot 2
    put_spells(f, 8, 60, 140)           # right panel, slot 2
    put_health(f, 3, 0.5)
    put_health(f, 8, 1.0)
    assert [r["state"] for r in cc.read_spells(f, 3)] == ["ready", "cooldown"] and [r["state"] for r in cc.read_spells(f, 8)] == ["cooldown", "ready"]
    assert abs(cc.read_health(f, 3) - 0.5) <= 0.03 and cc.read_health(f, 8) >= 0.97


CTX = {"fight_id": "M1_F01", "window": {"start_s": 100.0, "end_s": 125.0}, "t_key": 120.0, "first_kill_s": 112.0, "key_kind": "death", "died": True, "allies_near": 0,
       "zone_where": "the top lane, on your own side of the map", "death_pos": [1500.0, 12000.0], "took_part": ["Kayn", "Sett"], "player": "Kayn", "player_team": "200",
       "teams": {"100": ["Sett"], "200": ["Kayn"]}, "pids": {"Kayn": 7, "Sett": 1}, "spells": {"7": ["Smite", "Flash"], "1": ["Flash", "Ignite"]}, "questions": []}


def synth(cam=None, ally_icon=False):
    f = blank()
    cx, cy = cc.from_map(*CTX["death_pos"])
    rect(f, *(cam or (cx, cy)))
    icon(f, cx, cy, RED)                                  # the player's own icon (team 200 = red)
    if ally_icon:
        icon(f, cx + 20, cy + 10, RED)
    put_health(f, 7, 0.4)
    put_health(f, 1, 0.9)
    put_spells(f, 7, 140, 60)                              # Kayn: Smite ready, Flash on cooldown
    put_spells(f, 1, 130, 130)
    return f


def run_measure(frame, ctx=CTX, clip_start=100.0, length=40.0):
    return cc.measure(ctx, "unused.mp4", clip_start, frame_source=lambda ts: {t: frame for t in ts}, length=length)


def test_measure_reads_position_health_and_spells():
    m = run_measure(synth())
    assert m["position"]["verdict"] == "consistent" and m["position"]["distance"] < 500 and "top lane" in m["position"]["camera_zone"]
    assert m["allies"]["data"] == 0 and m["allies"]["found"] == 0 and m["allies"]["verdict"] == "none_found"
    assert {h["champion"]: h["health"] for h in m["health"]} == {"Kayn": 0.4, "Sett": 0.9} or all(abs(h["health"] - {"Kayn": 0.4, "Sett": 0.9}[h["champion"]]) <= 0.05 for h in m["health"])
    kayn = next(s for s in m["spells"] if s["champion"] == "Kayn")["spells"]
    assert [(s["name"], s["state"]) for s in kayn] == [("Smite", "ready"), ("Flash", "cooldown")]
    assert m["skipped"] == [] and m["game_times"]["position"] == 100.0 + (120.0 - 100.0 - cc.POS_BACK_S)


def test_a_camera_that_is_elsewhere_is_reported_not_called_wrong():
    m = run_measure(synth(cam=(200, 200)))
    assert m["position"]["verdict"] == "elsewhere" and m["position"]["distance"] > cc.CAMERA_NEAR


def test_an_ally_icon_near_the_death_spot_where_the_data_has_none_is_flagged():
    m = run_measure(synth(ally_icon=True))
    assert m["allies"]["found"] == 1 and m["allies"]["verdict"] == "contradicts"
    ctx = dict(CTX, allies_near=2)
    assert run_measure(synth(ally_icon=True), ctx=ctx)["allies"]["verdict"] == "consistent"


def test_a_death_outside_the_clip_skips_position_but_not_health():
    m = run_measure(synth(), clip_start=200.0, length=40.0)       # the clip starts after the death
    assert m["position"] is None and m["allies"] is None and any("death moment" in s for s in m["skipped"])
    assert m["health"] and abs(m["game_times"]["start"] - 200.2) < 1e-6      # health and spells are read at the clip's first moment instead
    m = run_measure(synth(), clip_start=100.0, length=5.0)         # a clip that ends before the fight (first kill at 112 s)
    assert m["health"] is None and any("ends before the fight" in s for s in m["skipped"])


def test_questions_about_spells_and_health_are_answered_from_the_readings():
    m = run_measure(synth())
    qs = ["Was Flash ready when Sett reached you?", "Were you and Sett both low on health before you committed?", "Who engaged first, and on whom?", "Was Zilean's Smite ready?"]
    a = cc.answer_questions(CTX, qs, m)
    assert "Your Flash looked on cooldown" in a[0]["answer"] and a[0]["source"].startswith("read from the spell icon")
    assert a[1]["answer"].startswith("Health at game time 1:48: Kayn ") and "Sett 90%" in a[1]["answer"]
    assert a[2] is None
    assert "Your Smite looked ready" in a[3]["answer"]                 # a spell the player has, named in the question
    assert cc.answer_questions(CTX, ["Was Ignite ready?"], m) == [None]    # the player does not have Ignite: no answer


testkit.run(globals())
