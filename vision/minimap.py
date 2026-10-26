"""Minimap reader (EXECUTION_VLM_PLAN.md Section 4): champion icon positions by template matching.

  python vision/minimap.py check <match_id>    # icon positions vs exact kill positions from the timeline (run in the pilot)
"""
import json, statistics, sys, urllib.request
import cv2
import numpy as np
import config, frames

MIN_SCORE = 0.6    # PROPOSED (TM_CCOEFF_NORMED with a circular mask)


def circle_mask(size):
    m = np.zeros((size, size), np.uint8)
    cv2.circle(m, (size // 2, size // 2), max(1, size // 2 - 1), 255, -1)
    return m


def fetch_icon(champion_id, version):
    """Data Dragon square icon (match data champion names are Data Dragon ids), cached in vision_data/icons/<version>/."""
    f = config.DATA / "icons" / version / f"{champion_id}.png"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        url = f"https://ddragon.leagueoflegends.com/cdn/{version}/img/champion/{champion_id}.png"
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "thesis-vision"}), timeout=30) as r:
            f.write_bytes(r.read())
    img = cv2.imread(str(f))
    if img is None:
        raise IOError(f"cannot read {f}")
    return img


def templates(champions, version, size_px):
    return {c: cv2.resize(fetch_icon(c, version), (size_px, size_px), interpolation=cv2.INTER_AREA) for c in champions}


def locate(minimap_bgr, tpls, min_score=MIN_SCORE):
    """{champion: (x_px, y_px, score)} for icons found with score >= min_score (x, y = icon centre)."""
    out = {}
    for name, tpl in tpls.items():
        size = tpl.shape[0]
        if minimap_bgr.shape[0] < size or minimap_bgr.shape[1] < size:
            continue
        res = cv2.matchTemplate(minimap_bgr, tpl, cv2.TM_CCOEFF_NORMED, mask=circle_mask(size))
        res = np.nan_to_num(res, nan=-1.0, posinf=-1.0, neginf=-1.0)
        _, score, _, (x, y) = cv2.minMaxLoc(res)
        if score >= min_score:
            out[name] = (x + size / 2.0, y + size / 2.0, float(score))
    return out


def to_map_units(x_px, y_px, w_px, h_px, map_max=config.MAP_MAX):
    """Minimap pixels (y grows downwards) -> game map units (y grows upwards)."""
    return x_px / w_px * map_max, (1.0 - y_px / h_px) * map_max


def check(match_id):
    import hud
    lay = hud.load_layout()
    doc = json.loads((config.EVAL / "fights" / f"{match_id}.json").read_text(encoding="utf-8"))
    tpls = templates(doc["roster"]["teams"]["100"] + doc["roster"]["teams"]["200"], doc["patch"] + ".1", lay["minimap_icon_px"])
    rows = []
    for f in doc["fights"]:
        clip = next((config.DATA / "clips").glob(f["fight_id"] + ".*"), None)
        if clip is None:
            continue
        for a in f["anchors"]:
            if a["type"] != "kill":
                continue
            t = round(a["t_s"] - f["start_s"] - 0.3, 3)      # just before the death, while the icon is still shown
            fr = frames.frames_at(clip, [t]).get(t)
            if fr is None:
                continue
            mm = frames.crop(fr, lay["minimap"])
            hit = locate(mm, {a["victim"]: tpls[a["victim"]]}).get(a["victim"])
            if hit is None:
                rows.append({"fight_id": f["fight_id"], "victim": a["victim"], "found": False})
                continue
            ux, uy = to_map_units(hit[0], hit[1], mm.shape[1], mm.shape[0])
            err = ((ux - a["position"][0]) ** 2 + (uy - a["position"][1]) ** 2) ** 0.5
            rows.append({"fight_id": f["fight_id"], "victim": a["victim"], "found": True, "score": round(hit[2], 3),
                         "error_units": round(err)})
    errs = [r["error_units"] for r in rows if r["found"]]
    summary = {"kills": len(rows), "found": len(errs), "median_error_units": statistics.median(errs) if errs else None,
               "min_score": MIN_SCORE, "rows": rows}
    out = config.EVAL / f"minimap_check_{match_id}.json"
    out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print({k: v for k, v in summary.items() if k != "rows"})
    return summary


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "check":
        check(sys.argv[2])
    else:
        print(__doc__)
