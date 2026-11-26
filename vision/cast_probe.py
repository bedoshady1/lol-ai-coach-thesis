"""Experiment (2026-11-26): can plain image code find an ability cast and whether it hit, from the replay clip?

Idea 1 (cast): the player's mana bar in the side panel (the thin blue bar under the health bar) drops when an ability that costs mana is cast.
Idea 2 (hit): an enemy champion's health bar in the side panel drops shortly after a cast that hit.
Truth: the owner's pilot labels (research/vision_labels/*.json: cast time in clip seconds, key, outcome hit / missed / na).
Nothing here is a product feature; thresholds are tried, not tuned (a small sweep is reported as a sweep).

  python vision/cast_probe.py series      # reads the clips and caches the bar series (slow: decodes the clips)
  python vision/cast_probe.py score       # scores the cached series against the labels
"""
import json, pathlib, sys
import cv2
import numpy as np
import config, frames, hud

ROOT = pathlib.Path(__file__).resolve().parent.parent
LABELS = ROOT / "research" / "vision_labels"
CLIPS = config.DATA / "clips"
CACHE = config.DATA / "cast_probe"
MATCH = "EUN1_4019803525"
PLAYER_PID = 7
STEP = 0.1
MANA_DY = 9          # the mana bar starts 9 px below the health bar (measured on one frame, 1920x1080)
TOL_S = 0.3


def mana_box(pid):
    x, y, w, h = hud.health_bar_box(pid)
    return [x, y + MANA_DY, w, h]


def mana_fraction(bar_bgr):
    hsv = cv2.cvtColor(bar_bgr, cv2.COLOR_BGR2HSV)
    blue = (hsv[..., 0] >= 95) & (hsv[..., 0] <= 125) & (hsv[..., 1] >= 90) & (hsv[..., 2] >= 90)
    return float((blue.mean(axis=0) > 0.5).mean())


def read_series(clip):
    out = {"t": [], "mana": [], "enemy": {str(p): [] for p in range(1, 6)}}
    for t, fr in frames.iter_frames(clip, STEP):
        out["t"].append(round(t, 3))
        out["mana"].append(mana_fraction(frames.crop(fr, mana_box(PLAYER_PID))))
        for p in range(1, 6):
            out["enemy"][str(p)].append(hud.health_fraction(frames.crop(fr, hud.health_bar_box(p))))
    return out


def fights():
    return sorted(p.stem for p in LABELS.glob(f"{MATCH}_F*.json"))


def cmd_series():
    CACHE.mkdir(parents=True, exist_ok=True)
    for fid in fights():
        clip = CLIPS / f"{fid}.webm"
        if not clip.exists() or (CACHE / f"{fid}.json").exists():
            continue
        s = read_series(clip)
        (CACHE / f"{fid}.json").write_text(json.dumps(s), encoding="utf-8")
        print(fid, len(s["t"]), "samples", flush=True)


def drops(t, v, min_drop, within=0.2, gap=0.25):
    """Times where the value fell by at least min_drop compared with its maximum in the previous `within` seconds."""
    out = []
    for i in range(len(t)):
        prev = [v[j] for j in range(i) if t[i] - within - 1e-9 <= t[j] < t[i]]
        if prev and max(prev) - v[i] >= min_drop - 1e-9 and (not out or t[i] - out[-1] >= gap):
            out.append(t[i])
    return out


def match_times(truth, pred, tol):
    """Greedy one-to-one match of predicted to true times within tol; returns (matched pairs)."""
    used, pairs = set(), []
    for a in truth:
        best = None
        for k, b in enumerate(pred):
            if k not in used and abs(a - b) <= tol and (best is None or abs(a - b) < abs(a - pred[best])):
                best = k
        if best is not None:
            used.add(best)
            pairs.append((a, pred[best]))
    return pairs


def cmd_score():
    data = {fid: json.loads((CACHE / f"{fid}.json").read_text(encoding="utf-8")) for fid in fights() if (CACHE / f"{fid}.json").exists()}
    labels = {fid: json.loads((LABELS / f"{fid}.json").read_text(encoding="utf-8")) for fid in data}
    n_casts = sum(len(l["casts"]) for l in labels.values())
    print(f"fights {len(data)}, labelled casts {n_casts}")
    print("\nIDEA 1: casts from the player's mana bar (match within +-%.1f s)" % TOL_S)
    print("min_drop | casts found | recall | mana drops reported | precision")
    for md in (0.02, 0.03, 0.04, 0.06):
        found = rep = 0
        for fid, s in data.items():
            truth = [c["t"] for c in labels[fid]["casts"]]
            pred = drops(s["t"], s["mana"], md)
            rep += len(pred)
            found += len(match_times(truth, pred, TOL_S))
        print(f"{md:8.2f} | {found:4d}/{n_casts} | {found / n_casts:.2f} | {rep:4d} | {found / max(rep, 1):.2f}")
    print("\nby key (min_drop 0.03):")
    by = {}
    for fid, s in data.items():
        pred = drops(s["t"], s["mana"], 0.03)
        for c in labels[fid]["casts"]:
            ok = bool(match_times([c["t"]], pred, TOL_S))
            by.setdefault(c["key"], [0, 0])
            by[c["key"]][0] += ok
            by[c["key"]][1] += 1
    for k, (a, b) in sorted(by.items()):
        print(f"  {k}: {a}/{b}")
    print("\nIDEA 2: hit or missed from an enemy health drop in (t, t+W] after the labelled cast time")
    print("min_drop W(s) | hits called hit / hits | misses called hit / misses | accuracy | always-hit baseline")
    for md, W in ((0.03, 0.6), (0.03, 1.0), (0.05, 0.6), (0.05, 1.0), (0.02, 1.0)):
        th = tm = hh = hm = 0
        for fid, s in data.items():
            for c in labels[fid]["casts"]:
                if c["outcome"] not in ("hit", "missed"):
                    continue
                called = False
                for p in range(1, 6):
                    ds = drops(s["t"], s["enemy"][str(p)], md, within=0.4, gap=0.1)
                    if any(c["t"] < d <= c["t"] + W for d in ds):
                        called = True
                if c["outcome"] == "hit":
                    th += 1
                    hh += called
                else:
                    tm += 1
                    hm += called
        acc = ((hh + (tm - hm)) / max(th + tm, 1))
        print(f"{md:.2f} {W:3.1f} | {hh}/{th} | {hm}/{tm} | {acc:.2f} | {th / max(th + tm, 1):.2f}")


if __name__ == "__main__":
    {"series": cmd_series, "score": cmd_score}[sys.argv[1]]()
