"""Ask the vision questions for every fight in a set (EXECUTION_VLM_PLAN.md Section 4). Resumable: existing answer files are skipped.

  python vision/run_questions.py --set pilot --models ollama:qwen3-vl:8b,ollama:gemma4:e4b

Frames are cut and name-blurred once per fight into vision_data/redacted/<fight_id>/; every model reads the same files.
Answer files (champion names and times only) go to research/vision_eval/answers/<model>[__crop]/<fight_id>.json.

Changed by G2 (no HUD strip in the replay view): the E5 'crop' variant is not available; casts always come from the model
(casts_from = 'vlm'); the sensors read the health bar of the player's side panel, so the player's participant id is needed.
"""
import argparse, json
import config, questions

FRAME_CONFIG_KEYS = ("PIECE_S", "FRAMES_PER_PIECE", "B_BEFORE_S", "B_AFTER_S", "B_STEP_S", "C_BEFORE_S", "C_STEP_S",
                     "D_STEP_S", "IMG_WIDTH")


def _clamp(times, clip_len):
    return [round(t, 3) for t in times if -1e-9 <= t <= clip_len + 1e-9]


def plan_a(clip_len):
    step, out, s = config.PIECE_S / config.FRAMES_PER_PIECE, [], 0.0
    while s < clip_len - 1e-9:
        out.append({"start": round(s, 3), "times": _clamp([s + k * step for k in range(config.FRAMES_PER_PIECE)], clip_len)})
        s += config.PIECE_S
    return out


def plan_b(casts, clip_len):
    nb, na = int(round(config.B_BEFORE_S / config.B_STEP_S)), int(round(config.B_AFTER_S / config.B_STEP_S))
    return [{"t": c["t"], "key": c["key"],
             "times": _clamp([c["t"] + k * config.B_STEP_S for k in range(-nb, na + 1)], clip_len)} for c in casts]


def plan_c(drops, clip_len):
    n = int(round(config.C_BEFORE_S / config.C_STEP_S))
    return [{"t": t, "times": _clamp([t - config.C_BEFORE_S + k * config.C_STEP_S for k in range(n + 1)], clip_len)}
            for t in drops]


def plan_d(clip_len):
    return [round(k * config.D_STEP_S, 3) for k in range(int(clip_len / config.D_STEP_S + 1e-9) + 1)]


def plan_frames(clip_len, casts, drops):
    return {"clip_len": clip_len, "A": plan_a(clip_len), "B": plan_b(casts, clip_len),
            "C": plan_c(drops, clip_len), "D": plan_d(clip_len)}


def nearest_frame(times, t):
    """1-based index of the frame closest to t."""
    return min(range(len(times)), key=lambda i: abs(times[i] - t)) + 1


def player_pid(roster):
    """Participant id (1-10) from the roster: team 100 is 1-5, team 200 is 6-10, in the order the roster lists them."""
    base = 0 if roster["player_team"] == "100" else 5
    return base + roster["teams"][roster["player_team"]].index(roster["player"]) + 1


def ask_fight(fight_id, roster, colours, plan, casts_from, spec, ask_fn, frame_fn, variant="full"):
    """One model's answers for one fight. frame_fn(times, kind) -> image paths for kind 'full' or 'minimap'."""
    doc = {"model": spec, "fight_id": fight_id, "variant": variant,
           "config": {k: getattr(config, k) for k in FRAME_CONFIG_KEYS}, "A": [], "B": [], "C": [], "D": []}

    def run(build, wanted, imgs, **extra):
        if not wanted or len(imgs) != len(wanted):
            return dict(extra, answer=None, error="frames missing", seconds=0.0)
        r = ask_fn(spec, build(imgs))
        return dict(extra, answer=r["answer"], error=r["error"], seconds=r["seconds"])

    for pc in plan["A"]:
        doc["A"].append(run(lambda im: questions.group_a(roster, colours, im, pc["times"]), pc["times"],
                            frame_fn(pc["times"], "full"), start=pc["start"], times=pc["times"]))
    b_plan = plan["B"]
    if casts_from == "vlm":
        found = []
        for pc in plan["A"]:
            imgs = frame_fn(pc["times"], "full")
            if not pc["times"] or len(imgs) != len(pc["times"]):
                continue
            r = ask_fn(spec, questions.cast_finding(roster, colours, imgs, pc["times"]))
            for c in (r["answer"] or {}).get("casts", []):
                k = min(max(int(c.get("frame", 1)), 1), len(pc["times"])) - 1
                found.append({"t": pc["times"][k], "key": c["key"]})
        doc["vlm_casts"] = found
        b_plan = plan_b(found, plan["clip_len"])
    for b in b_plan:
        idx = nearest_frame(b["times"], b["t"]) if b["times"] else 1
        doc["B"].append(run(lambda im: questions.group_b(roster, colours, b["key"], idx, im, b["times"]), b["times"],
                            frame_fn(b["times"], "full"), t=b["t"], key=b["key"]))
    for c in plan["C"]:
        doc["C"].append(run(lambda im: questions.group_c(roster, colours, len(c["times"]), im, c["times"]), c["times"],
                            frame_fn(c["times"], "full"), t=c["t"]))
    first_kind, first_word = ("hud", "hud") if variant == "crop" else ("full", "screen")
    for t in plan["D"]:
        imgs = frame_fn([t], first_kind) + frame_fn([t], "minimap")
        doc["D"].append(run(lambda im: questions.group_d(roster, colours, im[0], im[1], first=first_word), [t, t], imgs, t=t))
    return doc


def make_frame_fn(fight_id, clip, layout):
    """Cuts frames once, blurs names on full frames, saves JPEGs under vision_data/redacted/<fight_id>/ and caches paths."""
    import frames, redact
    cache, out_dir = {}, config.DATA / "redacted" / fight_id

    def fn(times, kind):
        if kind not in ("full", "minimap"):
            raise ValueError(f"frame kind {kind!r} is not available: the replay view has no HUD strip (G2)")
        need = [t for t in times if (kind, t) not in cache]
        if need:
            got = frames.frames_at(clip, need)
            for t in need:
                fr = got.get(t)
                if fr is None:
                    continue
                if kind == "full":
                    img, width = redact.redact(fr, layout), config.IMG_WIDTH
                else:
                    img, width = frames.crop(fr, layout["minimap"]), None
                cache[(kind, t)] = str(frames.save_jpg(img, out_dir / f"{kind}_{t:08.3f}.jpg", width=width))
        return [cache[(kind, t)] for t in times if (kind, t) in cache]
    return fn


def main():
    import frames, hud, replay_api, vlm
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True)
    ap.add_argument("--models", required=True)
    a = ap.parse_args()
    layout = hud.load_layout()
    colours = replay_api.load_fields()["values"]["team_colors"]
    ids = json.loads((config.EVAL / "sets" / f"{a.set}.json").read_text(encoding="utf-8"))["fights"]
    # one model at a time: on an 8 GB GPU every switch of model reloads it (G1/Task 10 finding)
    for spec in a.models.split(","):
        for fid in ids:
            doc = json.loads((config.EVAL / "fights" / f"{fid.rsplit('_F', 1)[0]}.json").read_text(encoding="utf-8"))
            clip = next((config.DATA / "clips").glob(fid + ".*"), None)
            if clip is None:
                print("no clip for", fid)
                continue
            out = config.EVAL / "answers" / vlm.slug(spec) / f"{fid}.json"
            if out.exists():
                print("skip", out)
                continue
            info = frames.video_info(clip)
            fight = next(f for f in doc["fights"] if f["fight_id"] == fid)
            clip_len = min(info["duration_s"] - 1.0 / info["fps"], fight["end_s"] - fight["start_s"])   # clips are recorded longer than the window
            sen_file = config.EVAL / "sensors" / f"{fid}.json"
            sen = json.loads(sen_file.read_text(encoding="utf-8")) if sen_file.exists() else                 hud.write_sensors(clip, fid, player_pid(doc["roster"]))
            plan = plan_frames(clip_len, sen.get("casts") or [], [d for d in sen.get("drops", []) if d <= clip_len])
            ans = ask_fight(fid, doc["roster"], colours, plan, layout["casts_from"], spec, vlm.ask, make_frame_fn(fid, clip, layout))
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(ans, indent=2), encoding="utf-8")
            errors = sum(1 for g in "ABCD" for e in ans[g] if e["error"])
            print(f"done {spec} {fid}: {sum(len(ans[g]) for g in 'ABCD')} questions, {errors} with errors, {sum(e['seconds'] for g in 'ABCD' for e in ans[g]):.0f} s", flush=True)

if __name__ == "__main__":
    main()
