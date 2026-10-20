"""Thin client for a local Ollama server (default http://127.0.0.1:11434). Structured output via a JSON schema.
Nothing is sent outside this machine. Usage: chat(model, system, user, schema) -> (parsed_json_or_None, raw_text, stats)."""
import json, time, urllib.request, urllib.error

BASE = "http://127.0.0.1:11434"


def available(base=BASE, timeout=3):
    try:
        with urllib.request.urlopen(base + "/api/tags", timeout=timeout) as r:
            return [m["name"] for m in json.load(r).get("models", [])]
    except Exception:
        return None


def chat(model, system, user, schema, base=BASE, temperature=0.2, seed=7, num_ctx=6144, num_predict=1400, timeout=600):
    body = {"model": model, "stream": False, "format": schema, "think": False,
            "options": {"temperature": temperature, "seed": seed, "num_ctx": num_ctx, "num_predict": num_predict},
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    req = urllib.request.Request(base + "/api/chat", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            d = json.load(r)
    except urllib.error.HTTPError as e:  # e.g. a model that does not support "think": retry once without it
        if e.code == 400 and "think" in body:
            body.pop("think")
            req = urllib.request.Request(base + "/api/chat", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                d = json.load(r)
        else:
            raise
    raw = d.get("message", {}).get("content", "")
    try:
        parsed = json.loads(raw)
    except ValueError:
        parsed = None
    ev = d.get("eval_count", 0)
    stats = {"seconds": round(time.time() - t0, 1), "prompt_tokens": d.get("prompt_eval_count"), "output_tokens": ev,
             "tokens_per_s": round(ev / (d.get("eval_duration", 1) / 1e9), 1) if d.get("eval_duration") else None}
    return parsed, raw, stats
