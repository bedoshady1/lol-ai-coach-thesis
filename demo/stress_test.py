"""Stress test: run the full analysis + rule engine on N random matches from the collected dataset (random participant each).
Purpose: (1) find where the pipeline breaks on real diversity, (2) measure the size of the compact LLM input,
(3) measure how many facts/insights the rules produce. Prints aggregates only (no identifiers).
Usage: python demo/stress_test.py [N] [seed]"""
import collections, gzip, json, pathlib, random, sqlite3, statistics, sys, time, traceback
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from analyze import analyze
from items import load_items
from engine import rules, pick, fill

N = int(sys.argv[1]) if len(sys.argv) > 1 else 400
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 7
DS = pathlib.Path(__file__).resolve().parent.parent / "dataset"
db = sqlite3.connect(f"file:{DS / 'state.db'}?mode=ro", uri=True)
ids = [r[0] for r in db.execute("select match_id from matches where status='done'")]
rng = random.Random(SEED)
sample = rng.sample(ids, N)
ddcache = {}


def items_db(version):
    k = ".".join(version.split(".")[:2])
    if k not in ddcache:
        try:
            ddcache[k] = load_items(version)[0]
        except Exception:
            ddcache[k] = None
    return ddcache[k]


fails = collections.Counter()
examples = {}
rows = []
t0 = time.time()
for mid in sample:
    m = json.loads(gzip.open(DS / "raw" / f"{mid}.match.json.gz").read())
    t = json.loads(gzip.open(DS / "raw" / f"{mid}.timeline.json.gz").read())
    p = rng.choice(m["info"]["participants"])
    stage = "analyze"
    try:
        db_items = items_db(m["info"]["gameVersion"])
        f = analyze(m, t, p["puuid"], db_items)
        f["params"]["cp1b"] = 20
        stage = "rules"
        ins = rules(f)
        used = []
        stage = "fill"
        good = [fill(i["text"], f, used) for i in pick(ins, "good", 3)]
        tips = [fill(i["text"], f, used) for i in pick(ins, "tip", 4)]
        compact = {k: v for k, v in f.items() if k not in ("series", "moments", "params")}
        chars = len(json.dumps(compact, separators=(",", ":")))
        small = {k: compact[k] for k in ("match", "player", "lane_opponent", "lane", "team", "summary", "pings") if k in compact}
        rows.append({"role": f["player"]["role"], "champ": f["player"]["champion"], "chars": chars, "chars_core": len(json.dumps(small, separators=(",", ":"))),
                     "good": len(good), "tips": len(tips), "n_ins": len(ins), "claims": len(used), "fights": len(f["fights"]), "won": f["match"]["won"],
                     "items": "items" in f})
    except Exception as e:
        key = f"{stage}: {type(e).__name__}: {str(e)[:70]}"
        fails[key] += 1
        examples.setdefault(key, (p["teamPosition"], p["championName"]))

el = time.time() - t0
ok = len(rows)
print(f"matches tried {N} | pipeline OK {ok} ({100*ok/N:.1f}%) | failed {N-ok} | {el/N:.2f} s per match")
for k, v in fails.most_common():
    print(f"  FAIL x{v}: {k}   e.g. role/champion {examples[k]}")
if rows:
    ch = [r["chars"] for r in rows]
    cc = [r["chars_core"] for r in rows]
    q = lambda a, p: sorted(a)[int(p * (len(a) - 1))]
    print(f"compact input (all facts, JSON): median {statistics.median(ch):,.0f} chars (~{statistics.median(ch)/4:,.0f} tokens), p95 {q(ch,.95):,.0f} (~{q(ch,.95)/4:,.0f} tokens), max {max(ch):,.0f}")
    print(f"core input (summary/lane/team only): median {statistics.median(cc):,.0f} chars (~{statistics.median(cc)/4:,.0f} tokens)  [tokens ~ chars/4, an approximation]")
    print(f"roles: {dict(collections.Counter(r['role'] for r in rows))}")
    print(f"rules fired per match: median {statistics.median(r['n_ins'] for r in rows):.0f}; good shown {statistics.mean(r['good'] for r in rows):.2f}; tips shown {statistics.mean(r['tips'] for r in rows):.2f}; "
          f"grounded numbers per report: median {statistics.median(r['claims'] for r in rows):.0f}; team fights per match: median {statistics.median(r['fights'] for r in rows):.0f}")
    print(f"matches with <3 good insights: {sum(r['good']<3 for r in rows)}; with 0 tips: {sum(r['tips']==0 for r in rows)}; item section present: {sum(r['items'] for r in rows)}/{ok}")
    print(f"distinct champions covered: {len({r['champ'] for r in rows})}")
