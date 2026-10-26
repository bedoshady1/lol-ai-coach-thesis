"""Frames from recorded clips with OpenCV (opencv-python decodes webm/mp4 itself; no ffmpeg needed).

  python vision/frames.py info <clip>     # E1: file size, length, frame rate, resolution
"""
import pathlib, sys
import cv2
import config


def _open(path):
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise IOError(f"OpenCV cannot open {path}")
    return cap


def _fps(cap):
    return cap.get(cv2.CAP_PROP_FPS) or float(config.RECORD_FPS)


def video_info(path):
    """Counts frames by reading them (webm files often report no frame count)."""
    cap = _open(path)
    fps = _fps(cap)
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    n = 0
    while cap.grab():
        n += 1
    cap.release()
    return {"fps": fps, "frames": n, "duration_s": round(n / fps, 3), "width": w, "height": h,
            "bytes": pathlib.Path(path).stat().st_size}


def iter_frames(path, every_s, start_s=0.0, end_s=None):
    """Yields (t, frame) every `every_s` seconds of clip time, reading the file in order."""
    cap = _open(path)
    fps = _fps(cap)
    i, next_t = 0, start_s
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                return
            t = i / fps
            i += 1
            if end_s is not None and t > end_s + 1e-9:
                return
            if t + 1e-9 >= next_t:
                yield round(t, 3), frame
                next_t += every_s
    finally:
        cap.release()


def frames_at(path, times):
    """{t: frame} for each requested clip time (nearest frame). Times past the end are left out."""
    times = list(times)
    if not times:
        return {}
    cap = _open(path)
    fps = _fps(cap)
    want = {}
    for t in times:
        want.setdefault(int(round(t * fps)), []).append(t)
    out, i, last = {}, 0, max(want)
    try:
        while i <= last:
            ok, frame = cap.read()
            if not ok:
                break
            for t in want.get(i, []):
                out[t] = frame
            i += 1
    finally:
        cap.release()
    return out


def scale_box(box, frame):
    h, w = frame.shape[:2]
    sx, sy = w / config.RECORD_W, h / config.RECORD_H
    x, y, bw, bh = box
    return int(round(x * sx)), int(round(y * sy)), int(round(bw * sx)), int(round(bh * sy))


def crop(frame, box):
    """box = [x, y, w, h] in 1920x1080 coordinates, scaled to the frame's real size."""
    x, y, w, h = scale_box(box, frame)
    return frame[y:y + h, x:x + w]


def save_jpg(frame, path, width=None, quality=90):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if width and frame.shape[1] != width:
        h = int(round(frame.shape[0] * width / frame.shape[1]))
        frame = cv2.resize(frame, (width, h), interpolation=cv2.INTER_AREA)
    if not cv2.imwrite(str(path), frame, [cv2.IMWRITE_JPEG_QUALITY, quality]):
        raise IOError(f"could not write {path}")
    return path


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "info":
        info = video_info(sys.argv[2])
        info["mb"] = round(info["bytes"] / 1e6, 2)
        info["mb_per_min"] = round(info["mb"] / (info["duration_s"] / 60), 2) if info["duration_s"] else None
        print(info)
    else:
        print(__doc__)
