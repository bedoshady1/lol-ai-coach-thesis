"""Training data for the tuned coach (self-distillation, spec section 4): stock Qwen3-8B answers frozen TRAINING briefs; answers that pass
the gate are kept as chat examples. No judgement filter (owner, 2026-11-07): every gate pass is kept, whatever factors it chose.

Each example is exactly what the model sees and says at inference: the task's system prompt (coach.SYSTEM or fightnote.SYSTEM), the brief
text (coach.brief_text or fightrules.fight_brief_text) as the user message, and the model's RAW answer text (the JSON the gate accepted).
Retries run as in the eval harness (up to 2, with the gate's feedback); the attempt number is stored so training can use first-attempt
passes only (the Plan 4 default) or every pass. Retried answers are stored under the plain brief, without the feedback text.

Outputs: PRIVATE/train_<task>.jsonl (examples: opaque key, task, attempt, messages; refused if anything identifier-like is found),
PRIVATE/index_<task>.jsonl (one row per tried brief, with the match id: private), PUBLIC/train_data_stats_v1.json (aggregates).
Resumable: a brief already in the index is skipped. --fake answers from the brief without Ollama (dry run; writes nothing unless --out).
Usage: python demo/make_train_data.py --task report --target 1000 [--model qwen3:8b] [--seed 101] [--fake --out DIR] [--stats]
"""
import argparse, collections, json, pathlib, socket, statistics, sys, time, urllib.error
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "vision"))
import llm, trainkit
from trainkit import TASKS

TRANSIENT = (urllib.error.URLError, TimeoutError, ConnectionError, socket.timeout)


def fake_answer(task, brief):
    """What a perfectly faithful model would answer: the brief's own sentences (used by --fake and by the tests)."""
    if task == "fight":
        first = next((i for i in brief["items"] if i["kind"] != "ctx"), brief["items"][0])
        return {"factors": [{"ref": first["id"], "text": first["text"]}], "link": "This may have mattered most in this fight.",
                "unknown": "The data cannot show how abilities were used."}
    sec = {"G": "went_well", "C": "team_context", "T": "work_on", "B": "build_checks", "H": "lessons"}
    r = {"opening": "A game with clear things to build on.", "closing": "Keep going.", **{s: [] for s in sec.values()}}
    for i in brief["items"]:
        e = {"ref": i["id"], "text": i["text"]}
        if i["id"][0] == "T":
            e["title"] = i["title"] or "Focus"
        r[sec[i["id"][0]]].append(e)
    return r


def fake_chat(task, brief):
    def chat(model, system, user, schema, temperature=0.2, seed=7):
        ans = fake_answer(task, brief)
        return ans, json.dumps(ans, indent=2), {"seconds": 0.01, "prompt_tokens": None, "output_tokens": None, "tokens_per_s": None}
    return chat


def example_from(task, item, res, raws, system=None):
    """(example or None, reason). Kept only if a gate pass exists, its raw text parses to exactly the accepted answer, and nothing in it
    looks like an identifier."""
    if res["fallback"]:
        return None, "no gate pass"
    k = len(res["attempts"])
    raw = raws[k - 1]
    try:
        if json.loads(raw) != res["report"]:
            return None, "raw text differs from the accepted answer"
    except (TypeError, ValueError):
        return None, "raw text is not JSON"
    T = TASKS[task]
    ex = {"key": item["key"], "task": task, "attempt": k,
          "messages": [{"role": "system", "content": system or T["system"]}, {"role": "user", "content": T["text"](item["brief"])},
                       {"role": "assistant", "content": raw}]}
    problems = trainkit.identifier_problems(ex)
    if problems:
        return None, f"identifier guard: {problems[0]}"
    return ex, "kept"


def index_row(task, item, res, why, model, seed, temperature):
    first = res["attempts"][0]
    return {"key": item["key"], "match": item["match"], "task": task, "model": model, "seed": seed, "temperature": temperature,
            "attempts": len(res["attempts"]), "first_ok": first["gate"]["ok"], "final_ok": not res["fallback"], "kept": why == "kept",
            "why": why, "first_violations": [v["type"] for v in first["gate"]["violations"]],
            "seconds_first": first["stats"].get("seconds"), "seconds_total": round(sum(a["stats"].get("seconds") or 0 for a in res["attempts"]), 2),
            "prompt_tokens": first["stats"].get("prompt_tokens"), "output_tokens": first["stats"].get("output_tokens"),
            "time": time.strftime("%Y-%m-%d %H:%M:%S")}


def generate(task, items, target, model, seed, temperature, retries, private, chat_for, vocab_for, log=print):
    """Walk the frozen training items in order until `target` first-attempt examples exist. Returns the number of first-attempt examples."""
    ex_path, idx_path = private / f"train_{task}.jsonl", private / f"index_{task}.jsonl"
    done = {r["key"] for r in trainkit.read_jsonl(idx_path)}
    have = sum(1 for e in trainkit.read_jsonl(ex_path) if e["attempt"] == 1)
    transient = 0
    for n, item in enumerate(items):
        if have >= target:
            break
        if item["key"] in done:
            continue
        try:
            res, raws = trainkit.run_task(task, item["brief"], vocab_for(item["patch"]), model, chat_for(task, item["brief"]),
                                          retries=retries, seed=seed + n, temperature=temperature)
        except TRANSIENT as e:   # server down or timeout: not recorded, so a rerun tries this brief again
            transient += 1
            log(f"transient error ({type(e).__name__}) on item {n}; not recorded")
            if transient >= 3:
                raise SystemExit("three transient errors: is Ollama running? Rerun to resume.")
            continue
        transient = 0
        ex, why = example_from(task, item, res, raws)
        if ex:
            trainkit.append_jsonl(ex_path, ex)
            have += ex["attempt"] == 1
        trainkit.append_jsonl(idx_path, index_row(task, item, res, why, model, seed + n, temperature))
        log(f"[{task} {n}] {why} (attempts {len(res['attempts'])}); first-attempt examples {have}/{target}")
    return have


def q(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p * len(xs)))] if xs else None


def stats(private):
    """Aggregates only (no keys, no match ids) for PUBLIC/train_data_stats_v1.json."""
    out = {}
    for task in TASKS:
        idx = trainkit.read_jsonl(private / f"index_{task}.jsonl")
        exs = trainkit.read_jsonl(private / f"train_{task}.jsonl")
        if not idx:
            continue
        tok = [trainkit.est_tokens(len(e["messages"][0]["content"]) + len(e["messages"][1]["content"]), len(e["messages"][2]["content"])) for e in exs]
        secs = [r["seconds_first"] for r in idx if r["seconds_first"] is not None]
        out[task] = {"tried": len(idx), "first_ok": sum(r["first_ok"] for r in idx), "final_ok": sum(r["final_ok"] for r in idx),
                     "examples_first_attempt": sum(e["attempt"] == 1 for e in exs), "examples_after_retry": sum(e["attempt"] > 1 for e in exs),
                     "refused": dict(collections.Counter(r["why"] for r in idx if r["final_ok"] and not r["kept"])),
                     "first_yield": round(sum(r["first_ok"] for r in idx) / len(idx), 4),
                     "first_violations": dict(collections.Counter(v for r in idx for v in r["first_violations"])),
                     "user_chars_mean": round(statistics.mean(len(e["messages"][1]["content"]) for e in exs)) if exs else None,
                     "answer_chars_mean": round(statistics.mean(len(e["messages"][2]["content"]) for e in exs)) if exs else None,
                     "est_tokens_median": statistics.median(tok) if tok else None, "est_tokens_p95": q(tok, .95), "est_tokens_max": max(tok) if tok else None,
                     "seconds_first_mean": round(statistics.mean(secs), 2) if secs else None,
                     "models": sorted({r["model"] for r in idx}), "temperatures": sorted({r["temperature"] for r in idx})}
    out["_note"] = "est_tokens = characters / 3.9 (prompt) + characters / 2.6 (answer), an estimate that errs high, not the Qwen3 tokenizer"
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", choices=list(TASKS))
    ap.add_argument("--target", type=int, default=1000, help="first-attempt examples wanted (PROPOSED 1,000 per task)")
    ap.add_argument("--model", default="qwen3:8b")
    ap.add_argument("--seed", type=int, default=101)
    ap.add_argument("--temperature", type=float, default=0.2)
    ap.add_argument("--retries", type=int, default=2)
    ap.add_argument("--fake", action="store_true", help="answer from the brief, no Ollama (dry run)")
    ap.add_argument("--out", default=None, help="private output folder (default trainkit.PRIVATE); required with --fake")
    ap.add_argument("--stats", action="store_true", help="only (re)write the stats file")
    a = ap.parse_args()
    private = pathlib.Path(a.out) if a.out else trainkit.PRIVATE
    if a.stats:
        s = stats(private)
        trainkit.PUBLIC.mkdir(parents=True, exist_ok=True)
        if trainkit.identifier_problems(s):
            raise SystemExit("stats refused by the identifier guard")
        (trainkit.PUBLIC / f"train_data_stats_{trainkit.VERSION}.json").write_text(json.dumps(s, indent=1), encoding="utf-8")
        print(json.dumps(s, indent=1))
        return
    if a.fake and not a.out:
        raise SystemExit("--fake needs --out (a dry run must not write into the real private folder)")
    if not a.task:
        raise SystemExit("--task is required")
    items = trainkit.load_frozen("train", a.task)
    chat_for = fake_chat if a.fake else (lambda task, brief: llm.chat)
    have = generate(a.task, items, a.target, "fake" if a.fake else a.model, a.seed, a.temperature, a.retries, private, chat_for, trainkit.vocab_for)
    print(f"done: {have} first-attempt {a.task} examples in {private / f'train_{a.task}.jsonl'}")


if __name__ == "__main__":
    main()
