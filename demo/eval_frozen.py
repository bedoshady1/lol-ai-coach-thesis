"""Run one model variant over the FROZEN briefs (Plan 4): the 300 test reports and 300 test fight notes, identical for every variant.

Variants: plain (the task's own system prompt; used for stock qwen3:8b and for the tuned model) and fewshot (system prompt plus the two
fixed training examples of research/train/fewshot_v1.json). Records go to research/llm_eval/<tag>_<task>.jsonl in the format
demo/compare_runs.py reads; "match" holds the OPAQUE key (never the match id) and "fight_id" the fight number. Every record keeps the
first attempt's parsed answer, so judgement measures use the first attempt like every other first-attempt figure.
A transient error (server down, timeout) writes no record, so a rerun retries that brief. Same --seed for every variant: attempt k of
item i always uses seed + i + k.
Usage: python demo/eval_frozen.py --task report --model qwen3:8b --variant plain --tag p4_stock [--split test] [--limit N]
"""
import argparse, functools, json, pathlib, socket, sys, urllib.error
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "vision"))
import fewshot, fightnote, llm, trainkit

OUT = trainkit.ROOT / "research" / "llm_eval"
TRANSIENT = (urllib.error.URLError, TimeoutError, ConnectionError, socket.timeout)


def parsed(raw):
    try:
        return json.loads(raw)
    except (TypeError, ValueError):
        return None


def record(task, item, res, raws):
    first = res["attempts"][0]
    out = parsed(raws[0]) if raws else None
    rec = {"match": item["key"], "fight_id": item["fight_no"], "first_ok": first["gate"]["ok"], "final_ok": not res["fallback"],
           "attempts": len(res["attempts"]), "first_stats": first["gate"]["stats"],
           "first_violations": [{k: v.get(k) for k in ("type", "where", "detail")} for v in first["gate"]["violations"]],
           "seconds_first": first["stats"].get("seconds"), "seconds_total": round(sum(a["stats"].get("seconds") or 0 for a in res["attempts"]), 2),
           "prompt_tokens": first["stats"].get("prompt_tokens"), "output_tokens": first["stats"].get("output_tokens"),
           "first_words": len(" ".join(_texts(out)).split()) if out else None,
           "brief": trainkit.TASKS[task]["text"](item["brief"]), "first_output": out, "final_output": res["report"]}
    if task == "fight":
        rec["scored"] = sum(1 for i in item["brief"]["items"] if i["kind"] != "ctx")
        rec["agrees_top3"] = fightnote.agrees(out, item["brief"], 3) if out else None
        rec["first_refs"] = [f.get("ref") for f in out.get("factors", []) if isinstance(f, dict)] if isinstance(out, dict) else []
    return rec


def _texts(obj):
    if isinstance(obj, str):
        return [obj]
    if isinstance(obj, dict):
        return [t for k, v in obj.items() if k not in ("ref",) for t in _texts(v)]
    if isinstance(obj, list):
        return [t for v in obj for t in _texts(v)]
    return []


def run(task, items, model, system, tag, seed, retries, chat=llm.chat, vocab_for=trainkit.vocab_for, out_dir=OUT, log=print):
    jf = pathlib.Path(out_dir) / f"{tag}_{task}.jsonl"
    done = {(r["match"], r.get("fight_id")) for r in trainkit.read_jsonl(jf)}
    transient = 0
    for i, item in enumerate(items):
        if (item["key"], item["fight_no"]) in done:
            continue
        try:
            res, raws = trainkit.run_task(task, item["brief"], vocab_for(item["patch"]), model, chat, system=system, retries=retries, seed=seed + i)
            rec = record(task, item, res, raws)
        except TRANSIENT as e:
            transient += 1
            log(f"transient error ({type(e).__name__}) on item {i}; not recorded")
            if transient >= 3:
                raise SystemExit("three transient errors in a row: is Ollama running? Rerun to resume.")
            continue
        except Exception as e:
            rec = {"match": item["key"], "fight_id": item["fight_no"], "error": f"{type(e).__name__}: {str(e)[:100]}"}
        transient = 0
        trainkit.append_jsonl(jf, rec)
        log(f"[{tag} {task} {i + 1}/{len(items)}] {rec.get('error') or ('first_ok' if rec['first_ok'] else 'first_FAIL')}")
    return jf


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", choices=list(trainkit.TASKS), required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--variant", choices=["plain", "fewshot"], default="plain")
    ap.add_argument("--tag", required=True, help="p4_stock, p4_fewshot or p4_tuned for the comparison")
    ap.add_argument("--split", choices=["test", "train"], default="test")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--retries", type=int, default=2)
    ap.add_argument("--num-ctx", type=int, default=None, help="context window; default 6144 (llm.chat), 8192 for --variant fewshot")
    a = ap.parse_args()
    items = trainkit.load_frozen(a.split, a.task)[: a.limit]
    system = fewshot.system_prompt(a.task, fewshot.load()[a.task]) if a.variant == "fewshot" else None
    num_ctx = a.num_ctx or (8192 if a.variant == "fewshot" else None)   # two worked reports push the prompt near 6,144 tokens
    chat = functools.partial(llm.chat, num_ctx=num_ctx) if num_ctx else llm.chat
    OUT.mkdir(parents=True, exist_ok=True)
    jf = run(a.task, items, a.model, system, a.tag, a.seed, a.retries, chat=chat)
    rows = [r for r in trainkit.read_jsonl(jf) if "error" not in r]
    if rows:
        n = len(rows)
        print(f"\n{a.tag} {a.task}: {n} records; first attempt passes {sum(r['first_ok'] for r in rows)}/{n}; "
              f"after retries {sum(r['final_ok'] for r in rows)}/{n}; {sum(r['seconds_first'] or 0 for r in rows) / n:.1f} s per first attempt; "
              f"largest prompt {max(r['prompt_tokens'] or 0 for r in rows)} tokens (context {num_ctx or 6144})")


if __name__ == "__main__":
    main()
