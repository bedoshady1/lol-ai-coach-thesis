"""Blur other players' names before frames go to any model (EXECUTION_VLM_PLAN.md Section 6).

All three models get the same blurred frames. Names sit just above the coloured health bars over champions:
the bars are found by colour and size (sizes from hud_layout.json 'nameplate') and a strip above each is blurred,
plus any fixed boxes listed in 'blur_boxes'.
"""
import cv2
import numpy as np

BAR_COLOURS = [((35, 80, 80), (85, 255, 255)),      # green
               ((90, 30, 90), (130, 255, 255)),     # blue (pale when health is low)
               ((0, 80, 80), (10, 255, 255)),       # red (hue wraps around 0)
               ((170, 80, 80), (179, 255, 255)),
               ((130, 60, 60), (170, 255, 255))]    # purple (some champions' bars, e.g. Neeko)


def bar_boxes(frame_bgr, bar_h, bar_w):
    hsv = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2HSV)
    mask = np.zeros(hsv.shape[:2], np.uint8)
    for lo, hi in BAR_COLOURS:
        mask |= cv2.inRange(hsv, np.array(lo, np.uint8), np.array(hi, np.uint8))
    # bars are segmented by dark tick marks and may mix colours: join them sideways before measuring
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (5, 1)))
    n, _, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    out = []
    for i in range(1, n):
        x, y, w, h, area = (int(v) for v in stats[i])
        if bar_h[0] <= h <= bar_h[1] and bar_w[0] <= w <= bar_w[1] and area >= 0.6 * w * h:
            out.append((x, y, w, h))
    return out


def redact(frame_bgr, layout):
    """A copy of the frame with name strips and fixed boxes blurred. Layout sizes are scaled to the frame."""
    out = frame_bgr.copy()
    H, W = out.shape[:2]
    sx, sy = W / layout["resolution"][0], H / layout["resolution"][1]
    npl = layout["nameplate"]
    bar_h = (npl["bar_h"][0] * sy, npl["bar_h"][1] * sy)
    bar_w = (npl["bar_w"][0] * sx, npl["bar_w"][1] * sx)
    above = int(round(npl["blur_above_px"] * sy))
    # the name is centred over the whole bar frame, not over its coloured part (which shrinks with health): blur the
    # full bar width, starting at the left edge of the fill
    full_w = int(round(bar_w[1]))
    mx, my, mw, mh = (int(layout["minimap"][0] * sx), int(layout["minimap"][1] * sy),
                      int(layout["minimap"][2] * sx), int(layout["minimap"][3] * sy))
    inside_minimap = lambda x, y, w, h: mx <= x + w / 2 <= mx + mw and my <= y + h / 2 <= my + mh   # no names there
    boxes = [(x - 8, y - above, full_w + 16, above) for x, y, w, h in bar_boxes(out, bar_h, bar_w)
             if not inside_minimap(x, y, w, h)]
    boxes += [(int(x * sx), int(y * sy), int(w * sx), int(h * sy)) for x, y, w, h in layout["blur_boxes"]]
    for x, y, w, h in boxes:
        x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
        if x1 > x0 and y1 > y0:
            out[y0:y1, x0:x1] = cv2.GaussianBlur(out[y0:y1, x0:x1], (0, 0), sigmaX=6)
    return out
