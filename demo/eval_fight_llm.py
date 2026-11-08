"""Run a local model over fight briefs sampled from Dataset v1 and measure how faithful its RAW first attempt is.
Resumable: records are appended to research/llm_eval/fight_<tag>.jsonl (champion names and numbers only, no identifiers).
Usage: python demo/eval_fight_llm.py --model qwen3:8b --n 200 [--seed 11] [--retries 2] [--tag NAME]
"""
import argparse, collections, json, pathlib, random, statistics, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "vision"))
import coach, fightdata, fightnote, fightrules, llm


def evaluate_one(match, timeline, pid, rng, vocab, model, retries=2, seed=7, chat=llm.chat):
    """One record for one randomly chosen fight (with kills) of the player, or None when the player has no such fight."""
    briefs = []
    for window, facts in fightdata.fights_of(match, timeline, pid):
        brief = fightrules.make_fight_brief(facts, vocab)
        if brief:
            briefs.append((window, facts, brief))
    if not briefs:
        return None
    window, facts, brief = rng.choice(briefs)
    res = fightnote.generate_note(brief, vocab, model, retries=retries, seed=seed, chat=chat)
    first = res["attempts"][0]
    return {"match": match["metadata"]["matchId"], "fight_id": window["fight_id"], "champion": facts["match"]["champion"], "outcome": brief["outcome"],
            "items": len(brief["items"]), "first_ok": first["gate"]["ok"], "final_ok": not res["fallback"], "attempts": len(res["attempts"]),
            "first_stats": first["gate"]["stats"], "first_violations": [{k: v.get(k) for k in ("type", "where", "detail")} for v in first["gate"]["violations"]],
            "agrees_top3": fightnote.agrees(res["report"], brief, 3),
            "seconds_first": first["stats"]["seconds"], "tokens_per_s": first["stats"].get("tokens_per_s"),
            "prompt_tokens": first["stats"].get("prompt_tokens"), "output_tokens": first["stats"].get("output_tokens"),
            "brief": fightrules.fight_brief_text(brief), "note": res["report"]}


def summarise(rows, retries=2):
    """Aggregate numbers for a list of records (errors excluded)."""
    ok = [r for r in rows if "error" not in r]
    n = len(ok)
    if not n:
        return {"n": 0}
    nums, nbad = sum(r["first_stats"]["numbers"] for r in ok), sum(r["first_stats"]["numbers_bad"] for r in ok)
    names, nmbad = sum(r["first_stats"]["names"] for r in ok), sum(r["first_stats"]["names_bad"] for r in ok)
    agree = [r["agrees_top3"] for r in ok if r["agrees_top3"] is not None]
    return {"n": n, "errors": len(rows) - n,
            "first_ok": sum(r["first_ok"] for r in ok), "final_ok": sum(r["final_ok"] for r in ok),
            "numbers": nums, "numbers_bad": nbad, "names": names, "names_bad": nmbad,
            "violations": dict(collections.Counter(v["type"] for r in ok for v in r["first_violations"])),
            "agree_top3": f"{sum(agree)}/{len(agree)}" if agree else "n/a",
            "seconds_first": round(statistics.mean(r["seconds_first"] for r in ok), 1),
            "prompt_tokens": round(statistics.mean(r["prompt_tokens"] or 0 for r in ok))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--retries", type=int, default=2)
    ap.add_argument("--tag", default=None)
    a = ap.parse_args()
    from items import load_items
    out = fightdata.ROOT / "research" / "llm_eval"
    out.mkdir(parents=True, exist_ok=True)
    jf = out / f"fight_{(a.tag or a.model).replace(':', '_').replace('/', '_')}.jsonl"
    done = {json.loads(l)["match"] for l in jf.read_text(encoding="utf-8").splitlines()} if jf.exists() else set()
    vocab = None
    for idx, (mid, pid) in enumerate(fightdata.sample_players(a.n, a.seed)):
        pick = random.Random(f"{a.seed}-{mid}")   # per-match draw: a resume picks the same fight
        if mid in done:
            continue
        try:
            match, tl = fightdata.load(mid)
            if vocab is None:
                vocab = coach.make_vocab(load_items(match["info"]["gameVersion"])[0])
            rec = evaluate_one(match, tl, pid, pick, vocab, a.model, a.retries, a.seed + idx)
            rec = rec or {"match": mid, "error": "no fight with kills"}
        except Exception as e:
            rec = {"match": mid, "error": f"{type(e).__name__}: {str(e)[:100]}"}
        with jf.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec) + "\n")
        print(f"[{idx + 1}/{a.n}] {mid} {rec.get('error') or ('first_ok' if rec['first_ok'] else 'first_FAIL')}", flush=True)
    rows = [json.loads(l) for l in jf.read_text(encoding="utf-8").splitlines()]
    s = summarise(rows, a.retries)
    if s["n"]:
        print(f"\n=== {a.model}: {s['n']} fight notes ({s['errors']} without a usable fight or with errors) ===")
        print(f"first attempt passes the gate: {s['first_ok']}/{s['n']} = {100 * s['first_ok'] / s['n']:.1f}%")
        print(f"after up to {a.retries} retries: {s['final_ok']}/{s['n']} = {100 * s['final_ok'] / s['n']:.1f}%")
        print(f"numbers verified (first attempt): {s['numbers'] - s['numbers_bad']}/{s['numbers']}")
        print(f"names verified (first attempt): {s['names'] - s['names_bad']}/{s['names']}")
        print(f"first-attempt violations: {s['violations']}")
        print(f"top factor within the rules' top 3 by salience: {s['agree_top3']} (a consistency measure, not accuracy)")
        print(f"{s['seconds_first']} s per first attempt, {s['prompt_tokens']} prompt tokens")


if __name__ == "__main__":
    main()
