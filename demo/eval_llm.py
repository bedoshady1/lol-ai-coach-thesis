"""Tuning-necessity test: run a local model over N random real matches and measure how faithful its RAW first attempt is.
Resumable (appends to research/llm_eval/<model>.jsonl). Prints aggregates only; no player identifiers are stored.
Usage: python demo/eval_llm.py --model qwen3:8b --n 100 [--seed 11] [--retries 2]
Decision rule (PROPOSED, owner's thresholds not yet set): no tuning needed if first-attempt numbers verified >= 98% and
unsupported names <= 2%; otherwise fix prompt/schema first, consider tuning only if it still fails."""
import argparse, gzip, json, pathlib, random, sqlite3, statistics, sys, time, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from analyze import analyze
from items import load_items
from engine import rules, pick, classify_items
import baseline_lookup
import coach
import itemadvice, itemrows, ddnames, rankbands

ap = argparse.ArgumentParser()
ap.add_argument("--model", required=True)
ap.add_argument("--n", type=int, default=100)
ap.add_argument("--seed", type=int, default=11)
ap.add_argument("--retries", type=int, default=2)
ap.add_argument("--tag", default=None, help="file label (default: model name)")
ap.add_argument("--split", choices=["all", "brief"], default="all", help="brief = only matches of the brief set (never in the item tables)")
ap.add_argument("--item-advice", action="store_true", help="attach the item advice (needs demo/rulebook/tables/v1/itemadvice.json)")
ap.add_argument("--pairs", default=None, help="file from item_pairs.py: run exactly these (match, player) pairs instead of a random sample")
a = ap.parse_args()

ROOT = pathlib.Path(__file__).resolve().parent.parent
DS = ROOT / "dataset"
OUT = ROOT / "research" / "llm_eval"
OUT.mkdir(parents=True, exist_ok=True)
tag = (a.tag or a.model).replace(":", "_").replace("/", "_")
jf = OUT / f"{tag}.jsonl"
done = {json.loads(l)["match"] for l in jf.read_text(encoding="utf-8").splitlines()} if jf.exists() else set()

db = sqlite3.connect(f"file:{DS / 'state.db'}?mode=ro", uri=True)
ids = [r[0] for r in db.execute("select match_id from matches where status='done'")]
if a.split == "brief":
    ids = [m for m in ids if rankbands.split_of(m) == "brief"]
NAMES = ddnames.Names.load() if a.item_advice else None
rng = random.Random(a.seed)
PAIRS = {x["match"]: x["puuid"] for x in json.loads(pathlib.Path(a.pairs).read_text(encoding="utf-8"))} if a.pairs else None
sample = list(PAIRS)[:a.n] if PAIRS else rng.sample(ids, a.n)
ddcache, vocab_cache = {}, {}


def items_for(version):
    k = ".".join(version.split(".")[:2])
    if k not in ddcache:
        ddcache[k] = load_items(version)[0]
    return ddcache[k]


vocab = None
t_start = time.time()
for idx, mid in enumerate(sample):
    # the participant is drawn for every sample slot so a resume stays deterministic
    m = json.loads(gzip.open(DS / "raw" / f"{mid}.match.json.gz").read())
    p = next(x for x in m["info"]["participants"] if x["puuid"] == PAIRS[mid]) if PAIRS else rng.choice(m["info"]["participants"])
    if mid in done:
        continue
    t = json.loads(gzip.open(DS / "raw" / f"{mid}.timeline.json.gz").read())
    try:
        idb = items_for(m["info"]["gameVersion"])
        if vocab is None:
            vocab = coach.make_vocab(idb)
        f = analyze(m, t, p["puuid"], idb)
        f["params"]["cp1b"] = 20
        f["baseline"] = baseline_lookup.context(f)  # data-driven checks (since 2026-10-20); the first 200-match run used the older hand-set rules
        if a.item_advice:
            itemadvice.attach(f, itemrows.row_for(m, t, idb, NAMES, f["player"]["champion"]))
        ins = classify_items(rules(f))
        brief = coach.make_brief(f, ins, vocab, pick)
        res = coach.generate(brief, vocab, a.model, retries=a.retries, seed=a.seed + idx)
    except Exception as e:
        rec = {"match": mid, "error": f"{type(e).__name__}: {str(e)[:100]}"}
    else:
        first = res["attempts"][0]
        rec = {"match": mid, "champion": f["player"]["champion"], "role": f["player"]["role"], "items": len(brief["items"]),
               "item_findings": sum(1 for i in ins if i["theme"] in itemadvice.THEMES),
               "first_ok": first["gate"]["ok"], "final_ok": not res["fallback"], "attempts": len(res["attempts"]),
               "first_stats": first["gate"]["stats"], "first_violations": [{k: v.get(k) for k in ("type", "where", "detail")} for v in first["gate"]["violations"]],
               "tokens_per_s": first["stats"].get("tokens_per_s"), "seconds_first": first["stats"]["seconds"],
               "seconds_total": round(sum(x["stats"]["seconds"] for x in res["attempts"]), 1),
               "prompt_tokens": first["stats"].get("prompt_tokens"), "output_tokens": first["stats"].get("output_tokens"),
               "brief": coach.brief_text(brief), "report": res["report"] or first.get("raw")}
    with jf.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec) + "\n")
    print(f"[{idx + 1}/{a.n}] {mid} {'ERR ' + rec['error'] if 'error' in rec else ('first_ok' if rec['first_ok'] else 'first_FAIL') + ' final_' + ('ok' if rec['final_ok'] else 'FALLBACK')} {rec.get('seconds_total', '')}s", flush=True)

# ------------------------------------------------------------------ summary
rows = [json.loads(l) for l in jf.read_text(encoding="utf-8").splitlines()]
ok = [r for r in rows if "error" not in r]
if ok:
    n = len(ok)
    nums, nbad = sum(r["first_stats"]["numbers"] for r in ok), sum(r["first_stats"]["numbers_bad"] for r in ok)
    names, nmbad = sum(r["first_stats"]["names"] for r in ok), sum(r["first_stats"]["names_bad"] for r in ok)
    vt = collections.Counter(v["type"] for r in ok for v in r["first_violations"])
    print(f"\n=== {a.model}: {n} reports ({len(rows) - n} pipeline errors) ===")
    print(f"first attempt passes the whole gate: {sum(r['first_ok'] for r in ok)}/{n} = {100 * sum(r['first_ok'] for r in ok) / n:.1f}%")
    print(f"after up to {a.retries} retries: {sum(r['final_ok'] for r in ok)}/{n} = {100 * sum(r['final_ok'] for r in ok) / n:.1f}% (rest would show the templated text)")
    print(f"numbers verified (first attempt): {nums - nbad}/{nums} = {100 * (nums - nbad) / max(nums, 1):.2f}%")
    print(f"names verified (first attempt): {names - nmbad}/{names} = {100 * (names - nmbad) / max(names, 1):.2f}%  (unsupported {100 * nmbad / max(names, 1):.2f}%)")
    print(f"first-attempt violation counts: {dict(vt)}")
    print(f"mean coverage of findings (first attempt): {statistics.mean(r['first_stats'].get('coverage', 0) for r in ok):.3f}")
    print(f"matches with at least one item-advice finding: {sum(1 for r in ok if r.get('item_findings'))}/{n}")
    print(f"speed: {statistics.mean(r['tokens_per_s'] for r in ok if r['tokens_per_s']):.1f} tokens/s, {statistics.mean(r['seconds_first'] for r in ok):.1f} s per first attempt, "
          f"{statistics.mean(r['prompt_tokens'] or 0 for r in ok):.0f} prompt tokens")
    verdict = (100 * (nums - nbad) / max(nums, 1) >= 98) and (100 * nmbad / max(names, 1) <= 2)
    print("decision rule (>= 98% numbers verified AND <= 2% unsupported names):", "MET -> no tuning needed for this model" if verdict else "NOT MET -> fix prompt/schema first; tuning only if it still fails")
