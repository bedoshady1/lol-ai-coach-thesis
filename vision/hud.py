"""HUD reader (EXECUTION_VLM_PLAN.md Section 4, changed by the G2 result).

G2 (2026-10-26): the replay view has no ability bar and no own-health HUD, so casts are found by the vision model
(casts_from = "vlm") and this module only reads the thin health bar in the player's side panel: the champion frames
at the left (team 100) and right (team 200) edge of the screen, five slots in participant order, 103 px apart.

  python vision/hud.py grab <clip> <seconds>              # saves vision_data/g2/frame_<seconds>.jpg
  python vision/hud.py read <clip> <fight_id> <pid>        # writes research/vision_eval/sensors/<fight_id>.json

Thresholds are PROPOSED and may be tuned only in the pilot (Task 14).
"""
import json, pathlib, sys
import cv2
import numpy as np
import config, frames

HEALTH_MIN_DROP = 0.08    # share of health lost within HEALTH_WITHIN_S that counts as a hit
HEALTH_WITHIN_S = 0.4
HEALTH_MIN_GAP_S = 0.5
# Measured on 1920x1080 frames (V-OBS, 2026-10-26): bar of slot 1 starts at y=206; full bar is 41x6 px.
SLOT_PITCH = 103
SLOT_Y0 = 206
BAR_X = {"left": 31, "right": 1847}
BAR_W, BAR_H = 41, 6
LAYOUT_KEYS = ("resolution", "minimap", "minimap_icon_px", "nameplate", "blur_boxes", "casts_from")


def slot_of(pid):
    """(side, slot index 0-4) of a participant's panel: team 100 on the left, 200 on the right, in participant order."""
    return ("left" if pid <= 5 else "right"), (pid - 1) % 5


def health_bar_box(pid):
    side, slot = slot_of(pid)
    return [BAR_X[side], SLOT_Y0 + slot * SLOT_PITCH, BAR_W, BAR_H]


def load_layout(path=None):
    lay = json.loads(pathlib.Path(path or config.HUD_FILE).read_text(encoding="utf-8"))
    miss = [k for k in LAYOUT_KEYS if k not in lay]
    if miss:
        raise ValueError(f"hud_layout.json is missing {miss}")
    if list(lay["resolution"]) != [config.RECORD_W, config.RECORD_H]:
        raise ValueError(f"layout must be measured on {config.RECORD_W}x{config.RECORD_H} frames")
    W, H = lay["resolution"]
    for x, y, w, h in [lay["minimap"]] + lay["blur_boxes"]:
        if w <= 0 or h <= 0 or x < 0 or y < 0 or x + w > W or y + h > H:
            raise ValueError(f"box {[x, y, w, h]} is outside {W}x{H}")
    for k in ("bar_h", "bar_w", "blur_above_px"):
        if k not in lay["nameplate"]:
            raise ValueError(f"nameplate needs '{k}'")
    if lay["casts_from"] != "vlm":
        raise ValueError("casts_from must be 'vlm': the replay view has no ability icons (G2)")
    return lay


def health_fraction(bar_bgr):
    hsv = cv2.cvtColor(bar_bgr, cv2.COLOR_BGR2HSV)
    green = (hsv[..., 0] >= 35) & (hsv[..., 0] <= 85) & (hsv[..., 1] >= 80) & (hsv[..., 2] >= 80)
    return float((green.mean(axis=0) > 0.5).mean())


def health_drops(series, min_drop=HEALTH_MIN_DROP, within_s=HEALTH_WITHIN_S, min_gap_s=HEALTH_MIN_GAP_S):
    """series = [(t, fraction), ...] -> times where health fell by at least min_drop within within_s."""
    out = []
    for i, (t, f) in enumerate(series):
        # after a hit, look only at samples from min_gap_s later on, so one hit is not reported twice
        prev = [g for (u, g) in series[:i] if t - within_s - 1e-9 <= u < t and (not out or u >= out[-1] + min_gap_s - 1e-9)]
        if prev and max(prev) - f >= min_drop - 1e-9 and (not out or t - out[-1] >= min_gap_s):
            out.append(t)
    return out


def read_health(clip, pid, step=None):
    box = health_bar_box(pid)
    return [(t, health_fraction(frames.crop(fr, box))) for t, fr in frames.iter_frames(clip, step or config.HUD_STEP_S)]


def write_sensors(clip, fight_id, pid):
    health = read_health(clip, pid)
    doc = {"fight_id": fight_id, "casts": None,    # casts come from the vision model (G2)
           "drops": health_drops(health), "health": [[t, round(f, 3)] for t, f in health],
           "thresholds": {"HEALTH_MIN_DROP": HEALTH_MIN_DROP, "HEALTH_WITHIN_S": HEALTH_WITHIN_S,
                          "HEALTH_MIN_GAP_S": HEALTH_MIN_GAP_S}}
    out = config.EVAL / "sensors" / f"{fight_id}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(doc), encoding="utf-8")
    return doc


def main(argv):
    if len(argv) == 3 and argv[0] == "grab":
        t = float(argv[2])
        fr = frames.frames_at(argv[1], [t]).get(t)
        if fr is None:
            sys.exit("no frame at that time")
        print(frames.save_jpg(fr, config.DATA / "g2" / f"frame_{t:07.2f}.jpg"))
    elif len(argv) == 4 and argv[0] == "read":
        doc = write_sensors(argv[1], argv[2], int(argv[3]))
        print(f"hits (health drops): {doc['drops']}")
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
