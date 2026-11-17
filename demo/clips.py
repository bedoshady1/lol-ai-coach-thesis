"""Clip files for the fight cards: the ones the recorder wrote and the ones the owner adds by hand (spec docs/superpowers/specs/2026-11-17-vlm-and-manual-clips-design.md).

A clip lives at vision_data/clips/<fight_id>.<ext>. An optional sidecar <fight_id>.start.json says at which GAME time (seconds) the clip starts;
without it the clip is assumed to start where the fight window starts (that is how the recorder cuts them). A clip that is replaced or removed is moved
to vision_data/clips/replaced/ and never deleted. No network and no HTTP in this module.
"""
import json, pathlib, re, shutil, sys, time
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "vision"))

CLIPS = HERE.parent / "vision_data" / "clips"
EXTS = (".webm", ".mp4", ".mov", ".mkv")
MIME = {".webm": "video/webm", ".mp4": "video/mp4", ".mov": "video/quicktime", ".mkv": "video/x-matroska"}
MAX_BYTES = 3 * 1024 ** 3
MAX_START_S = 7200.0
ID_RX = re.compile(r"[A-Za-z0-9_]+")


class ClipError(ValueError):
    """The request is refused; the message is meant for the owner."""


def _check_id(fight_id):
    if not isinstance(fight_id, str) or not ID_RX.fullmatch(fight_id):
        raise ClipError("bad fight id")
    return fight_id


def clip_path(fight_id, folder=None):
    folder = pathlib.Path(folder or CLIPS)
    _check_id(fight_id)
    for ext in EXTS:
        p = folder / f"{fight_id}{ext}"
        if p.is_file():
            return p
    return None


def clip_start(fight_id, window_start_s, folder=None):
    """Game seconds at which the clip starts: the sidecar value, else the window start."""
    side = pathlib.Path(folder or CLIPS) / f"{_check_id(fight_id)}.start.json"
    try:
        v = float(json.loads(side.read_text(encoding="utf-8"))["start_s"])
        if 0 <= v <= MAX_START_S:
            return v
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return float(window_start_s)


def parse_start(text):
    """'2:57', '3:05.5' or '177' -> seconds; empty -> None. Raises ClipError on anything else."""
    t = (text or "").strip()
    if not t:
        return None
    try:
        if ":" in t:
            m, s = t.split(":", 1)
            v = int(m) * 60 + float(s)
        else:
            v = float(t)
    except ValueError:
        raise ClipError("the start time must look like 2:57 or 177")
    if not 0 <= v <= MAX_START_S:
        raise ClipError("the start time is outside 0 to 2 hours")
    return v


def _archive(path, folder):
    """Move a file into replaced/ with a timestamp; nothing is ever deleted."""
    old = pathlib.Path(folder) / "replaced"
    old.mkdir(parents=True, exist_ok=True)
    shutil.move(str(path), str(old / f"{time.strftime('%Y%m%d-%H%M%S')}_{path.name}"))


def _archive_existing(fight_id, folder):
    for ext in EXTS + (".start.json",):
        p = pathlib.Path(folder) / f"{fight_id}{ext}"
        if p.is_file():
            _archive(p, folder)


def default_verify(path):
    import frames
    try:
        info = frames.video_info(path)
    except (OSError, ValueError):
        raise ClipError("the file could not be read as a video (no frames found)")
    if not info.get("duration_s") or info["duration_s"] <= 0:
        raise ClipError("the file could not be read as a video (no frames found)")


def save_clip(fight_id, filename, reader, length, start_s=None, folder=None, verify=default_verify):
    """Write an uploaded clip. reader.read(n) gives the body bytes; length is the declared size. Returns {'path', 'start_s'}."""
    folder = pathlib.Path(folder or CLIPS)
    _check_id(fight_id)
    ext = pathlib.Path(filename or "").suffix.lower()
    if ext not in EXTS:
        raise ClipError(f"only {', '.join(EXTS)} files are accepted")
    if not isinstance(length, int) or length <= 0:
        raise ClipError("the upload is empty")
    if length > MAX_BYTES:
        raise ClipError(f"the file is larger than {MAX_BYTES // 1024 ** 3} GB")
    folder.mkdir(parents=True, exist_ok=True)
    tmp = folder / f".upload_{fight_id}{ext}.part"
    try:
        left = length
        with open(tmp, "wb") as fh:
            while left > 0:
                chunk = reader.read(min(1 << 20, left))
                if not chunk:
                    raise ClipError("the upload ended early")
                fh.write(chunk)
                left -= len(chunk)
        verify(tmp)
    except Exception:
        tmp.unlink(missing_ok=True)
        raise
    _archive_existing(fight_id, folder)
    final = folder / f"{fight_id}{ext}"
    tmp.replace(final)
    if start_s is not None:
        (folder / f"{fight_id}.start.json").write_text(json.dumps({"start_s": float(start_s)}), encoding="utf-8")
    return {"path": final, "start_s": start_s}


def remove_clip(fight_id, folder=None):
    """Move the clip (and its sidecar) to replaced/. Returns True when there was a clip."""
    folder = pathlib.Path(folder or CLIPS)
    had = clip_path(fight_id, folder) is not None
    _archive_existing(fight_id, folder)
    return had
