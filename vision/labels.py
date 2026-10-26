"""Owner label files (EXECUTION_VLM_PLAN.md Section 3): format and checks. Times are seconds from the clip start."""
import config


def empty(fight_id):
    return {"fight_id": fight_id, "fight_start": None, "casts": [], "dodgeable": [], "positioning": []}


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def validate(doc, clip_len, enemies):
    errs = [f"missing '{k}'" for k in ("fight_id", "fight_start", "casts", "dodgeable", "positioning") if k not in doc]
    if errs:
        return errs

    def time_ok(t, where):
        if not _num(t) or not (0 <= t <= clip_len + 1e-6):
            errs.append(f"{where}: time {t!r} is outside 0..{clip_len:.2f}")

    def sure_ok(x, where):
        if not isinstance(x.get("sure"), bool):
            errs.append(f"{where}: sure must be true or false")
    if doc["fight_start"] is not None:
        time_ok(doc["fight_start"], "fight_start")
    for i, c in enumerate(doc["casts"]):
        w = f"casts[{i}]"
        time_ok(c.get("t"), w)
        sure_ok(c, w)
        if c.get("key") not in config.ABILITY_KEYS:
            errs.append(f"{w}: key {c.get('key')!r} is not Q, W, E or R")
        if c.get("outcome") not in config.CAST_OUTCOMES:
            errs.append(f"{w}: outcome {c.get('outcome')!r} is not hit, missed or na")
    for i, d in enumerate(doc["dodgeable"]):
        w = f"dodgeable[{i}]"
        time_ok(d.get("t"), w)
        sure_ok(d, w)
        if d.get("enemy") not in enemies:
            errs.append(f"{w}: {d.get('enemy')!r} is not on the enemy team")
        if d.get("key") not in config.ABILITY_KEYS + [None]:
            errs.append(f"{w}: key {d.get('key')!r} is not Q, W, E, R or empty")
    for i, p in enumerate(doc["positioning"]):
        w = f"positioning[{i}]"
        time_ok(p.get("start"), w)
        time_ok(p.get("end"), w)
        sure_ok(p, w)
        if _num(p.get("start")) and _num(p.get("end")) and p["end"] <= p["start"]:
            errs.append(f"{w}: end must be after start")
        if p.get("category") not in config.POS_CATEGORIES:
            errs.append(f"{w}: category {p.get('category')!r} is unknown")
        if p.get("category") == "other" and not (p.get("note") or "").strip():
            errs.append(f"{w}: 'other' needs a note")
    return errs
