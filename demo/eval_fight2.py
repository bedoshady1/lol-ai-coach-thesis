"""Run one model variant over the FROZEN v2 fight-note test sheets (identical for every variant) and write records in the format
demo/compare_runs.py and demo/keep_or_drop.py read.

Variants: plain (fightnote2.SYSTEM) and fewshot (SYSTEM plus the three fixed worked examples of research/train/fewshot_v2.json).
Records go to research/llm_eval/<tag>_fight2.jsonl; "match" holds the OPAQUE key, "fight_id" 1. Every record keeps the first attempt's parsed
answer. A transient error (server down, timeout) writes no record, so a rerun retries that sheet. Same --seed for every variant.
Usage: python demo/eval_fight2.py --model qwen3:8b --variant plain --tag p5_stock [--limit N] [--split test|train]
"""
import argparse, json, pathlib, socket, sys, urllib.error
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "vision"))
import coach, fightnote2, fightsheet, fight2set, llm, trainkit   # fightnote4 is picked by fight2set.note_mod() when NOTE_VER=v4

OUT = trainkit.ROOT / "research" / "llm_eval"
TRANSIENT = (urllib.error.URLError, TimeoutError, ConnectionError, socket.timeout)


def parsed(raw):
    try:
        return json.loads(raw)
    except (TypeError, ValueError):
        return None


def texts(obj):
    if isinstance(obj, str):
        return [obj]
    if isinstance(obj, dict):
        return [t for k, v in obj.items() if k != "refs" for t in texts(v)]
    if isinstance(obj, list):
        return [t for v in obj for t in texts(v)]
    return []


def record(row, sheet_text, res, raws):
    first = res["attempts"][0]
    out = parsed(raws[0]) if raws else None
    return {"match": row["key"], "fight_id": 1, "first_ok": first["gate"]["ok"], "final_ok": not res["fallback"], "attempts": len(res["attempts"]),
            "first_stats": first["gate"]["stats"],
            "first_violations": [{k: v.get(k) for k in ("type", "where", "detail")} for v in first["gate"]["violations"]],
            "seconds_first": first["stats"].get("seconds"), "seconds_total": round(sum(a["stats"].get("seconds") or 0 for a in res["attempts"]), 2),
            "prompt_tokens": first["stats"].get("prompt_tokens"), "output_tokens": first["stats"].get("output_tokens"),
            "first_words": len(" ".join(texts(out)).split()) if out else None, "brief": sheet_text,
            "first_output": out, "final_output": res["report"], "outcome": row["sheet"]["outcome"], "role": row["role"]}


def run(rows, model, system, tag, seed, retries, chat=llm.chat, vocab_for=trainkit.vocab_for, out_dir=OUT, log=print, mod=None):
    mod = mod or fightnote2
    check = fight2set.check_fn(mod)
    jf = pathlib.Path(out_dir) / f"{tag}_fight2.jsonl"
    done = {r["match"] for r in trainkit.read_jsonl(jf)}
    transient = 0
    for i, row in enumerate(rows):
        if row["key"] in done:
            continue
        sheet = row["sheet"]
        text = fightsheet.sheet_text(sheet)
        cap = trainkit.capturing(chat)
        try:
            vocab = vocab_for(row["patch"])
            res = coach.generate_task(text, system, mod.SCHEMA, lambda r: check(r, sheet, vocab), model, retries, seed + i, 0.2, cap)
            rec = record(row, text, res, cap.raws)
        except TRANSIENT as e:
            transient += 1
            log(f"transient error ({type(e).__name__}) on item {i}; not recorded")
            if transient >= 3:
                raise SystemExit("three transient errors in a row: is Ollama running? Rerun to resume.")
            continue
        except Exception as e:
            rec = {"match": row["key"], "fight_id": 1, "error": f"{type(e).__name__}: {str(e)[:100]}"}
        transient = 0
        trainkit.append_jsonl(jf, rec)
        log(f"[{tag} {i + 1}/{len(rows)}] {rec.get('error') or ('first_ok' if rec['first_ok'] else 'first_FAIL')}")
    return jf


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--variant", choices=["plain", "fewshot"], default="plain")
    ap.add_argument("--tag", required=True)
    ap.add_argument("--split", choices=["test", "train"], default="test", help="train = the 200-note pool, only for a sanity check (never a result)")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--retries", type=int, default=2)
    a = ap.parse_args()
    if a.split == "test":
        rows = fight2set.load_test()
    else:
        import notepool
        rows = [notepool.load_pool()[n] for n in sorted(notepool.load_pool())]
    if a.limit:
        rows = rows[:a.limit]
    mod = fight2set.note_mod()
    system = mod.SYSTEM if a.variant == "plain" else fight2set.system_prompt(json.loads(fight2set.FEWSHOT.read_text(encoding="utf-8")))
    jf = run(rows, a.model, system, a.tag, a.seed, a.retries, mod=mod)
    print("records in", jf)


if __name__ == "__main__":
    main()
