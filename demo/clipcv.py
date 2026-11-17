"""Measurements read from a replay clip with plain image code (no AI model): where the camera is on the minimap, how many team-coloured icons are near it,
the health bars and the summoner-spell icons in the side panels. Spec: docs/superpowers/specs/2026-11-18-clip-measurements-design.md.

Why: the untuned VLM (Gemma 4 E4B) could not read the minimap or the side panels (1 of 6 map areas right, 6 of 6 "everyone is visible"), while this geometry is
fixed by the game's UI. All numbers below were measured on 1920x1080 frames of patch 16.21 replays recorded with the Replay API (the same layout as
vision/hud_layout.json); other resolutions or interface settings are not supported and give None, not a guess.
"""
import math, pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import cv2
import numpy as np

MAP = 14870.0                 # map width and height in game units (same as demo/analyze.py)
MINI = 256                    # minimap crop size in pixels (vision/hud_layout.json)
BOX_W, BOX_H = 72, 41         # the camera rectangle on the minimap, measured on real frames (70-72 x 39-41)
WHITE = 230                   # grey level above which a minimap pixel counts as the rectangle's white line
MIN_MATCH = 0.55              # PROPOSED: normalised template score below which no rectangle is reported


# ---------------------------------------------------------------- minimap: camera rectangle
def _template():
    t = np.zeros((BOX_H, BOX_W), np.float32)
    t[:2, :] = 1
    t[-2:, :] = 1
    t[:, :2] = 1
    t[:, -2:] = 1
    return t


def viewport_center(mini_bgr):
    """Centre (x, y) of the camera rectangle in minimap pixels, plus a match score in 0..1, or None. The rectangle may be cut off by the minimap's edge
    (the camera near the map border), so the mask is padded and the match may lie partly outside the crop."""
    g = cv2.cvtColor(mini_bgr, cv2.COLOR_BGR2GRAY)
    mask = (g >= WHITE).astype(np.float32)
    pad = max(BOX_W, BOX_H)
    mask = cv2.copyMakeBorder(mask, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
    t = _template()
    res = cv2.matchTemplate(mask, t, cv2.TM_CCORR)
    # white pixels inside the rectangle (turret and ward icons are white too) lower the score: score = line coverage - 0.5 * interior clutter
    inner = np.zeros_like(t)
    inner[4:-4, 4:-4] = 1
    clutter = cv2.matchTemplate(mask, inner, cv2.TM_CCORR)
    score = res / t.sum() - 0.5 * clutter / inner.sum()
    h, w = score.shape
    # require the match to cover the minimap area at least in part (positions far outside the crop are noise)
    ys, xs = np.mgrid[0:h, 0:w]
    cx_all, cy_all = xs + BOX_W / 2 - pad, ys + BOX_H / 2 - pad
    score[(cx_all < -BOX_W / 3) | (cx_all > MINI + BOX_W / 3) | (cy_all < -BOX_H / 3) | (cy_all > MINI + BOX_H / 3)] = -1
    iy, ix = np.unravel_index(int(np.argmax(score)), score.shape)
    best = float(score[iy, ix])
    if best < MIN_MATCH:
        return None
    return float(ix + BOX_W / 2 - pad), float(iy + BOX_H / 2 - pad), best


def to_map(cx, cy):
    """Minimap pixels -> game units (x to the right, y up), clamped to the map."""
    x = min(max(cx / MINI, 0.0), 1.0) * MAP
    y = min(max(1 - cy / MINI, 0.0), 1.0) * MAP
    return x, y


def from_map(x, y):
    return x / MAP * MINI, (1 - y / MAP) * MINI


# ---------------------------------------------------------------- minimap: team-coloured champion icons
ICON_R = 12                   # champion icon radius on the minimap crop, in pixels (measured on real frames)
UPSCALE = 3


def champion_icons(mini_bgr):
    """[(x, y, team)] for the round champion icons on the minimap crop; team is 'blue' or 'red' from the ring colour, others are left out.
    Hough circles on a 3x upscaled grey image, ring colour sampled just inside the edge. Icons hidden under other icons are missed."""
    big = cv2.resize(mini_bgr, None, fx=UPSCALE, fy=UPSCALE, interpolation=cv2.INTER_CUBIC)
    g = cv2.medianBlur(cv2.cvtColor(big, cv2.COLOR_BGR2GRAY), 5)
    circles = cv2.HoughCircles(g, cv2.HOUGH_GRADIENT, dp=1.2, minDist=ICON_R * UPSCALE * 1.2, param1=100, param2=22,
                               minRadius=int(ICON_R * UPSCALE * 0.8), maxRadius=int(ICON_R * UPSCALE * 1.2))
    out = []
    if circles is None:
        return out
    for x, y, r in circles[0]:
        pts = []
        for a in np.linspace(0, 2 * math.pi, 24, endpoint=False):
            px, py = int(round(x + (r - 2) * math.cos(a))), int(round(y + (r - 2) * math.sin(a)))
            if 0 <= px < big.shape[1] and 0 <= py < big.shape[0]:
                pts.append(big[py, px])
        if len(pts) < 12:
            continue
        b, gr, rd = np.mean(pts, axis=0)
        team = "blue" if b > rd + 35 else "red" if rd > b + 35 else None
        if team:
            out.append((float(x) / UPSCALE, float(y) / UPSCALE, team))
    return out


def icons_near(icons, cx, cy, radius_px):
    """Counts of blue and red icons within radius_px of (cx, cy), leaving out the icon closest to the centre when it lies within ICON_R (the player's own)."""
    d = sorted(((math.hypot(x - cx, y - cy), t) for x, y, t in icons))
    if d and d[0][0] <= ICON_R:
        d = d[1:]
    near = [t for dist, t in d if dist <= radius_px]
    return {"blue": near.count("blue"), "red": near.count("red")}


# ---------------------------------------------------------------- side panels: health bar and summoner-spell icons
SPELL_BOX_W = SPELL_BOX_H = 20
SPELL_X = {"left": 5, "right": 1920 - 25}
SPELL_Y0, SPELL_DY = 157, 21           # first icon of slot 0; the second icon is SPELL_DY lower; slots are 103 px apart (hud.SLOT_PITCH)
READY_V = 110                          # mean HSV brightness of a 20x20 icon: at or above = ready (ready icons read 121-154 on real frames)
COOLDOWN_V = 95                        # below = on cooldown (icons on cooldown read 46-90); in between = unclear. Thresholds read off one match (PROPOSED)


def spell_boxes(pid):
    """The two summoner-spell icons of a participant's side panel, in 1920x1080 coordinates. Icon 1 is summoner spell 1, icon 2 is spell 2."""
    import hud
    side, slot = hud.slot_of(pid)
    y = SPELL_Y0 + slot * hud.SLOT_PITCH
    return [[SPELL_X[side], y, SPELL_BOX_W, SPELL_BOX_H], [SPELL_X[side], y + SPELL_DY, SPELL_BOX_W, SPELL_BOX_H]]


def spell_state(v):
    return "ready" if v >= READY_V else "cooldown" if v < COOLDOWN_V else "unclear"


def read_spells(frame, pid):
    import frames
    out = []
    for n, box in enumerate(spell_boxes(pid), start=1):
        roi = frames.crop(frame, box)
        v = float(cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)[..., 2].mean())
        out.append({"slot": n, "v": round(v), "state": spell_state(v)})
    return out


def read_health(frame, pid):
    """Health as a fraction 0..1 from the thin bar in the participant's side panel (vision/hud.py)."""
    import frames, hud
    return round(hud.health_fraction(frames.crop(frame, hud.health_bar_box(pid))), 2)


# ---------------------------------------------------------------- one fight
CAMERA_NEAR = 1500            # map units: the camera counts as "on the death spot" within this distance (PROPOSED)
ALLY_RADIUS = 2500            # the data's "teammate near" radius (fightfacts2)
POS_BACK_S = 1.5              # the minimap is read this long before the death, while the champion still moves with the camera
START_BACK_S = 4.0            # health and spells are read this long before the first kill of the fight


def mmss(t):
    t = max(0, int(round(t)))
    return f"{t // 60}:{t % 60:02d}"


def _clamp(t, length):
    return round(min(max(t, 0.0), max(length - 0.1, 0.0)), 3)


def measure(ctx, clip, clip_start_s, frame_source=None, length=None):
    """Everything the image code can read for one fight. ctx comes from matchpage._vlm_ctx. frame_source(times) -> {time: BGR frame} (default: the clip).
    Returns {'position', 'allies', 'health', 'spells', 'skipped', 'game_times'}; a part that cannot be read is None and says why in 'skipped'."""
    import frames, hud, fightfacts2
    L = length if length is not None else frames.video_info(clip)["duration_s"]
    src = frame_source or (lambda ts: frames.frames_at(clip, ts))
    layout = hud.load_layout()
    out = {"position": None, "allies": None, "health": None, "spells": None, "skipped": [], "game_times": {}}
    t_pos = ctx["t_key"] - clip_start_s - POS_BACK_S if ctx.get("died") else None
    t_start = ctx.get("first_kill_s", ctx["t_key"]) - START_BACK_S - clip_start_s
    if t_pos is not None and not (0 <= t_pos <= L - 0.1):
        t_pos = None
    # a clip that starts after the fight began is read at its first moment (the page shows the real game time); one that ends before the fight is not read
    t_start = _clamp(max(t_start, 0.2), L) if t_start <= L - 0.1 else None
    tp = _clamp(t_pos, L) if t_pos is not None else None
    want = sorted({t for t in (tp, t_start) if t is not None})
    got = src(want) if want else {}

    if tp is not None and tp in got and ctx.get("death_pos"):
        mini = frames.crop(got[tp], layout["minimap"])
        out["game_times"]["position"] = clip_start_s + tp
        v = viewport_center(mini)
        dx, dy = ctx["death_pos"]
        if v is None:
            out["position"] = {"verdict": "cant_tell", "note": "the camera rectangle was not found on the minimap"}
        else:
            x, y = to_map(v[0], v[1])
            dist = math.hypot(x - dx, y - dy)
            zone = fightfacts2.zone_of(x, y, int(ctx["player_team"]))
            out["position"] = {"camera_zone": zone["where"], "distance": round(dist), "score": round(v[2], 2),
                               "verdict": "consistent" if dist <= CAMERA_NEAR else "elsewhere", "data_zone": ctx.get("zone_where")}
        icons = champion_icons(mini)
        tx, ty = from_map(dx, dy)
        near = icons_near(icons, tx, ty, ALLY_RADIUS / MAP * MINI)
        mine = "blue" if int(ctx["player_team"]) == 100 else "red"
        n_ally, data_n = near[mine], ctx.get("allies_near")
        # the result is reported as found: an ally icon where the data has none is flagged, "none found" is stated as such (icons can hide under each other,
        # about 7 of 10 champion icons are found per frame, so the page adds that caution in small print)
        verdict = "contradicts" if (data_n == 0 and n_ally > 0) else "consistent" if (data_n is not None and data_n > 0 and n_ally > 0) else "none_found"
        out["allies"] = {"data": data_n, "found": n_ally, "icons_found": len(icons), "verdict": verdict}
    else:
        out["skipped"].append("position and allies: need your death moment inside the clip")

    if t_start is not None and t_start in got:
        fr = got[t_start]
        out["game_times"]["start"] = clip_start_s + t_start
        names = [ctx["player"]] + [n for n in ctx["took_part"] if n != ctx["player"]]
        pids = ctx.get("pids", {})
        out["health"] = [{"champion": n, "health": read_health(fr, pids[n])} for n in names if n in pids]
        sfr, st = (got[tp], tp) if tp is not None and tp in got else (fr, t_start)
        out["game_times"]["spells"] = clip_start_s + st
        out["spells"] = []
        for n in names:
            pid = pids.get(n)
            if pid is None:
                continue
            nm = (ctx.get("spells") or {}).get(str(pid)) or ["spell 1", "spell 2"]
            out["spells"].append({"champion": n, "spells": [dict(r, name=nm[r["slot"] - 1]) for r in read_spells(sfr, pid)]})
    else:
        out["skipped"].append("health and spells: the clip ends before the fight starts")
    return out


SPELL_WORDS = ("Flash", "Ignite", "Heal", "Barrier", "Teleport", "Ghost", "Cleanse", "Exhaust", "Smite")


def answer_questions(ctx, questions, measured):
    """For each note question, an answer read by code when it is about a summoner spell or about health (else None).
    Spell questions are answered for the player's own spell; health questions list the readings at the start of the fight."""
    import re
    out = []
    for q in questions:
        a = None
        word = next((w for w in SPELL_WORDS if re.search(rf"\b{w}\b", q)), None)
        if word and measured.get("spells"):
            mine = next((s for s in measured["spells"] if s["champion"] == ctx["player"]), None)
            sp = next((s for s in (mine["spells"] if mine else []) if s["name"] == word), None)
            if sp:
                state = {"ready": "ready", "cooldown": "on cooldown"}.get(sp["state"], "unclear (between ready and on cooldown)")
                a = {"answer": f"Your {word} looked {state} at game time {mmss(measured['game_times']['spells'])}.",
                     "source": "read from the spell icon in your side panel"}
        elif re.search(r"\bhealth\b|\blow on\b", q) and measured.get("health"):
            a = {"answer": f"Health at game time {mmss(measured['game_times']['start'])}: " + ", ".join(f"{h['champion']} {round(h['health'] * 100)}%" for h in measured["health"]) + ".",
                 "source": "read from the side-panel health bars"}
        out.append(a)
    return out
