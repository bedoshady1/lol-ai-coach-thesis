"""Clip check for one fight (specs docs/superpowers/specs/2026-11-17-vlm-and-manual-clips-design.md and 2026-11-18-clip-measurements-design.md).

Two layers, code first:
  1. clipcv.measure: what plain image code can read from the clip (camera position on the minimap, team icons near the death spot, health bars and summoner-spell
     icons in the side panels). Questions of the note about a summoner spell or about health are answered from these readings.
  2. an untuned local vision model (Gemma 4 E4B) answers only the note questions the code could not answer ("who engaged first, and on whom?").
The VLM's old positioning request was removed on 2026-11-18: on 6 real deaths it read the map area correctly once and named every champion as visible every time.
The data stays the authority: a flag only asks the owner to look at the clip; it never changes a fact or a note.
Every model answer is checked here before it is shown (allowed values only; names must be in the match roster; the reason is at most 25 words, has no digits and no
causal wording). Frames for the model are cut and name-blurred by the vision code. No network of its own: the model call is a parameter (vlm.ask by default).
"""
import json, pathlib, re, sys, time
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))

SPEC = "ollama:gemma4:e4b"
YN = ["yes", "no", "cant_tell"]
N_CHECK_FRAMES = 6                     # frames spread over the fight window when the exact event times are not usable
EVENT_BACK_S = (8.0, 6.0, 4.0, 2.0, 1.0, 0.0)   # frames before the first kill of the fight (step 3, 2026-11-18)
DEATH_BACK_S = 1.5                     # and one frame before the player's death
MIN_EVENT_FRAMES = 4
MAX_EVIDENCE_WORDS = 25
CAUSAL = re.compile(r"\b(?:because|due to|led to|resulted in|caused by)\b", re.I)
APP_VLM = HERE.parent / "vision_data" / "app_vlm"
SYSTEM = ("You look at frames from a League of Legends replay. The camera follows one champion, called 'your champion'. "
          "Answer only from what is visible in the frames. If something is not clearly visible, answer cant_tell. "
          "Do not guess from game knowledge. Reply with JSON only.")


# ---------------------------------------------------------------- checks on what the model says
def gate_text(text, roster_names=(), vocab=None):
    """(ok, reason) for a model's one-line reason."""
    if not isinstance(text, str) or not text.strip():
        return False, "no reason given"
    if len(text.split()) > MAX_EVIDENCE_WORDS:
        return False, f"reason longer than {MAX_EVIDENCE_WORDS} words"
    if re.search(r"\d", text):
        return False, "reason contains a number"
    if CAUSAL.search(text):
        return False, "reason uses causal wording"
    if vocab is not None:
        stray = sorted(set(vocab.find(text)) - set(roster_names))
        if stray:
            return False, f"reason names a champion or item that is not in this match ({', '.join(stray[:3])})"
    return True, ""


def check_checkin(ans, questions, roster_names, vocab=None):
    """One dict per question: question, answer, evidence, usable, reason (why it is not usable). Never raises on a malformed model answer."""
    allowed = set(YN) | set(roster_names)
    got = {}
    items = ans.get("answers") if isinstance(ans, dict) else None
    for it in items if isinstance(items, list) else []:
        if isinstance(it, dict) and isinstance(it.get("question"), int) and 1 <= it["question"] <= len(questions):
            got.setdefault(it["question"], it)
    out = []
    for n, q in enumerate(questions, start=1):
        it = got.get(n)
        rec = {"question": q, "answer": "cant_tell", "evidence": "", "usable": False, "reason": ""}
        if it is None:
            rec["reason"] = "the model gave no answer"
        elif it.get("answer") not in allowed:
            rec["reason"] = "the answer is not one of the allowed values"
        else:
            rec["answer"] = it["answer"]
            if it["answer"] == "cant_tell":
                rec.update(usable=True)
            else:
                ok, why = gate_text(it.get("evidence"), roster_names, vocab)
                if ok:
                    rec.update(evidence=it["evidence"].strip(), usable=True)
                else:
                    rec.update(answer="cant_tell", reason=why)
        out.append(rec)
    return out


# ---------------------------------------------------------------- requests
def roster_text(ctx):
    cols = ctx.get("colours") or {"100": "blue", "200": "red"}
    parts = [f"Your champion: {ctx['player']} ({cols[ctx['player_team']]} team)."]
    for t in ("100", "200"):
        parts.append(f"{cols[t].capitalize()} team: {', '.join(ctx['teams'][t])}.")
    return " ".join(parts)


def roster_names(ctx):
    return ctx["teams"]["100"] + ctx["teams"]["200"]


def mmss(t):
    t = max(0, int(round(t)))
    return f"{t // 60}:{t % 60:02d}"


def checkin_times(ctx, clip_start_s, clip_len_s, n=N_CHECK_FRAMES):
    """Clip times of the frames for the model. Preferred: the seconds before the first kill (the data gives its exact time) and one frame before the player's
    death, so the frames show how the fight began. Fallback (no usable event times): n frames spread evenly over the part of the fight window the clip covers."""
    fk = ctx.get("first_kill_s")
    if fk is not None:
        game = [fk - b for b in EVENT_BACK_S]
        if ctx.get("died"):
            game.append(ctx["t_key"] - DEATH_BACK_S)
        ts = sorted({round(g - clip_start_s, 3) for g in game if 0 <= g - clip_start_s <= clip_len_s - 0.1})
        if len(ts) >= MIN_EVENT_FRAMES:
            return ts
    lo = max(0.0, ctx["window"]["start_s"] - clip_start_s)
    hi = min(clip_len_s - 0.1, ctx["window"]["end_s"] - clip_start_s)
    if hi <= lo:
        return []
    return [round(lo + i * (hi - lo) / (n - 1), 3) for i in range(n)]


def checkin_request(ctx, questions, clip_start_s, times, images):
    names = roster_names(ctx)
    n = len(questions)
    schema = {"type": "object", "required": ["answers"], "properties": {"answers": {"type": "array", "maxItems": n, "items": {
        "type": "object", "required": ["question", "answer", "evidence"], "properties": {
            "question": {"type": "integer", "minimum": 1, "maximum": n},
            "answer": {"type": "string", "enum": YN + names},
            "evidence": {"type": "string"}}}}}}
    frames = " ".join(f"Frame {i + 1} is at game time {mmss(t + clip_start_s)}." for i, t in enumerate(times))
    qs = "\n".join(f"Question {i}: {q}" for i, q in enumerate(questions, start=1))
    user = (f"{roster_text(ctx)} {frames}\n"
            "Answer each question from what is visible in the frames. For a who or which question answer with a champion's name from the lists above; "
            "for a yes or no question answer yes or no; if the frames do not show it, answer cant_tell. "
            "For every answer give a short reason (at most 20 words) saying what you see, without numbers.\n" + qs)
    return {"group": "app_checkin", "system": SYSTEM, "user": user, "schema": schema, "images": list(images)}


# ---------------------------------------------------------------- saved results
RESULT_VERSION = 5     # bump when the questions, the measurements or the comparison logic change: results saved under an older version are not shown


def signature(clip, clip_start_s):
    st = pathlib.Path(clip).stat()
    return f"v{RESULT_VERSION}-{st.st_size}-{int(st.st_mtime)}-{clip_start_s:.2f}"


def save_result(fight_id, sig, result, folder=None):
    folder = pathlib.Path(folder or APP_VLM)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{fight_id}.json").write_text(json.dumps({"signature": sig, "result": result}, ensure_ascii=False), encoding="utf-8")


def load_result(fight_id, sig, folder=None):
    try:
        d = json.loads((pathlib.Path(folder or APP_VLM) / f"{fight_id}.json").read_text(encoding="utf-8"))
        return d["result"] if d.get("signature") == sig else None
    except (OSError, ValueError, KeyError):
        return None


def default_frame_fn(fight_id, clip):
    import hud, run_questions
    return run_questions.make_frame_fn(fight_id, clip, hud.load_layout())


# ---------------------------------------------------------------- run
def run_check(ctx, clip, clip_start_s, *, spec=SPEC, ask=None, frame_fn=None, vocab=None, stage=None, measure=None):
    """Both layers for one fight. Returns the result shown on the card. A failure in one part becomes an 'error' text in that part."""
    import clipcv, frames, vlm
    ask = ask or vlm.ask
    measure = measure or clipcv.measure
    t0 = time.time()
    info = frames.video_info(clip)
    clip_len = info["duration_s"]
    questions = list(ctx.get("questions") or [])
    res = {"model": spec, "clip": {"start_s": clip_start_s, "len_s": round(clip_len, 1)}, "measured": None, "measured_error": None,
           "checkin": {"items": [], "frames": 0, "error": None, "skipped": None}}

    if stage:
        stage("Reading the clip with image code")
    try:
        res["measured"] = measure(ctx, clip, clip_start_s, length=clip_len)
    except Exception as e:
        res["measured_error"] = f"{type(e).__name__}: {str(e)[:150]}"
    code = clipcv.answer_questions(ctx, questions, res["measured"]) if res["measured"] else [None] * len(questions)
    items = [{"question": q, "code": c, "answer": None, "evidence": "", "usable": False, "reason": "", "asked": False} for q, c in zip(questions, code)]
    todo = [i for i, c in enumerate(code) if c is None]

    if not questions:
        res["checkin"]["skipped"] = "this fight has no note, so there are no questions to answer"
    elif not todo:
        res["checkin"]["skipped"] = "every question was answered by reading the clip with image code"
    else:
        times = checkin_times(ctx, clip_start_s, clip_len)
        if not times:
            res["checkin"]["skipped"] = "the clip does not cover this fight's time window"
        else:
            try:
                frame_fn = frame_fn or default_frame_fn(ctx["fight_id"], clip)
                if stage:
                    stage("Cutting frames for the vision model")
                imgs = frame_fn(times, "full")
                if len(imgs) != len(times):
                    raise RuntimeError("could not cut all frames from the clip")
                if stage:
                    stage("The vision model is answering the note's questions")
                asked = [questions[i] for i in todo]
                r = ask(spec, checkin_request(ctx, asked, clip_start_s, times, imgs))
                res["checkin"]["frames"] = len(times)
                if r["error"]:
                    res["checkin"]["error"] = r["error"]
                else:
                    for i, rec in zip(todo, check_checkin(r["answer"], asked, roster_names(ctx), vocab)):
                        items[i].update(answer=rec["answer"], evidence=rec["evidence"], usable=rec["usable"], reason=rec["reason"], asked=True)
                    res["checkin"]["seconds"] = r["seconds"]
            except Exception as e:
                res["checkin"]["error"] = f"{type(e).__name__}: {str(e)[:150]}"
    res["checkin"]["items"] = items
    res["seconds"] = round(time.time() - t0, 1)
    return res
