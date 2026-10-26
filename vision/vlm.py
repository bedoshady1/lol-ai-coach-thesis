"""One ask() for every model (EXECUTION_VLM_PLAN.md Section 4).

Model specs: "ollama:qwen3-vl:8b", "ollama:gemma4:e4b", "gemini:<model name>" (exact names confirmed in Task 10 step 6).
Every image must come from vision_data/redacted/ (names blurred), so all models see the same frames.

  python vision/vlm.py smoke <spec> <image.jpg>
"""
import base64, json, pathlib, shutil, sys, time, urllib.request
import config

OLLAMA = "http://127.0.0.1:11434/api/chat"
GEMINI = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
GEMINI_KEEP = {"type", "enum", "properties", "required", "items", "description", "nullable", "minItems", "maxItems"}


def parse_spec(spec):
    backend, _, model = spec.partition(":")
    if backend not in ("ollama", "gemini") or not model:
        raise ValueError(f"bad model spec {spec!r}")
    return backend, model


def slug(spec):
    return spec.replace(":", "_").replace("/", "_")


def _check_images(paths):
    root = (config.DATA / "redacted").resolve()
    for p in paths:
        if root not in pathlib.Path(p).resolve().parents:
            raise ValueError(f"{p} is not a redacted frame (must be under {root})")


def _b64(p):
    return base64.b64encode(pathlib.Path(p).read_bytes()).decode()


def ollama_body(model, q, seed):
    return {"model": model, "stream": False, "format": q["schema"], "think": False,
            "options": {"temperature": 0, "seed": seed, "num_ctx": 16384, "num_predict": 600},
            "messages": [{"role": "system", "content": q["system"]},
                         {"role": "user", "content": q["user"], "images": [_b64(p) for p in q["images"]]}]}


def gemini_schema(s):
    """JSON schema -> Gemini responseSchema: upper-case type names, unsupported keys dropped."""
    if not isinstance(s, dict):
        return s
    out = {}
    for k, v in s.items():
        if k not in GEMINI_KEEP:
            continue
        if k == "type":
            out[k] = v.upper()
        elif k == "properties":
            out[k] = {n: gemini_schema(x) for n, x in v.items()}
        elif k == "items":
            out[k] = gemini_schema(v)
        else:
            out[k] = v
    return out


def gemini_body(q):
    parts = [{"text": q["user"]}] + [{"inline_data": {"mime_type": "image/jpeg", "data": _b64(p)}} for p in q["images"]]
    return {"systemInstruction": {"parts": [{"text": q["system"]}]},
            "contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"temperature": 0, "responseMimeType": "application/json",
                                 "responseSchema": gemini_schema(q["schema"])}}


def _post(url, body, headers, timeout=900):
    h = dict(headers)
    h["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def ask(spec, q, seed=7, post=_post):
    backend, model = parse_spec(spec)
    _check_images(q["images"])
    key = config.GEMINI_KEY_FILE.read_text(encoding="utf-8").strip() if backend == "gemini" else None
    t0, raw, err = time.time(), "", None
    try:
        if backend == "ollama":
            raw = post(OLLAMA, ollama_body(model, q, seed), {}).get("message", {}).get("content", "")
        else:
            d = post(GEMINI.format(model=model), gemini_body(q), {"x-goog-api-key": key})
            raw = d["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:   # network or model errors are recorded with the answer, not hidden
        err = f"{type(e).__name__}: {e}"
    ans = None
    if raw:
        try:
            ans = json.loads(raw)
        except ValueError:
            err = err or "answer is not JSON"
    return {"answer": ans, "raw": raw, "seconds": round(time.time() - t0, 2), "error": err}


def smoke(spec, image):
    target = config.DATA / "redacted" / "_smoke" / pathlib.Path(image).name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(image, target)
    q = {"group": "smoke", "system": "Reply with JSON only.", "images": [str(target)],
         "user": "Is there a minimap (a small map of the whole game) in this image?",
         "schema": {"type": "object", "required": ["minimap"],
                    "properties": {"minimap": {"type": "string", "enum": ["yes", "no", "cant_tell"]}}}}
    print(ask(spec, q))


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "smoke":
        smoke(sys.argv[2], sys.argv[3])
    else:
        print(__doc__)
