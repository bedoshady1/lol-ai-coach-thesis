"""Pick (match, player) pairs from the BRIEF set whose brief gets at least one data-backed item-advice finding (no model needed).
Why: item advice fires for only about 4% of players, so a random 200-match run has too few such briefs to measure anything.
One pair per match; deterministic from the seed. The output holds player ids, so it stays in the git-ignored dataset/ folder.
Usage: python demo/item_pairs.py --n 150 --seed 11     -> dataset/item_pairs_s11.json"""
import argparse, gzip, json, pathlib, random, sqlite3, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from analyze import analyze
from items import load_items
from engine import rules, classify_items
import baseline_lookup, itemadvice, itemrows, ddnames, rankbands

ap = argparse.ArgumentParser()
ap.add_argument("--n", type=int, default=150)
ap.add_argument("--seed", type=int, default=11)
a = ap.parse_args()

ROOT = pathlib.Path(__file__).resolve().parent.parent
DS = ROOT / "dataset"
db = sqlite3.connect(f"file:{DS / 'state.db'}?mode=ro", uri=True)
ids = [r[0] for r in db.execute("select match_id from matches where status='done'")]
ids = [m for m in ids if rankbands.split_of(m) == "brief"]
rng = random.Random(a.seed)
rng.shuffle(ids)
names = ddnames.Names.load()
cache, pairs, tried, players = {}, [], 0, 0
for mid in ids:
    if len(pairs) >= a.n:
        break
    m = json.loads(gzip.open(DS / "raw" / f"{mid}.match.json.gz").read())
    t = json.loads(gzip.open(DS / "raw" / f"{mid}.timeline.json.gz").read())
    k = ".".join(m["info"]["gameVersion"].split(".")[:2])
    if k not in cache:
        cache[k] = load_items(m["info"]["gameVersion"])[0]
    idb = cache[k]
    tried += 1
    ps = list(m["info"]["participants"])
    rng.shuffle(ps)
    for p in ps:
        try:
            f = analyze(m, t, p["puuid"], idb)
            f["params"]["cp1b"] = 20
            f["baseline"] = baseline_lookup.context(f)
            itemadvice.attach(f, itemrows.row_for(m, t, idb, names, f["player"]["champion"]))
            ins = classify_items(rules(f))
        except Exception:
            continue
        players += 1
        n = sum(1 for i in ins if i["theme"] in itemadvice.THEMES)
        if n:
            pairs.append({"match": mid, "puuid": p["puuid"], "champion": f["player"]["champion"], "role": f["player"]["role"], "item_findings": n})
            break
out = DS / f"item_pairs_s{a.seed}.json"
out.write_text(json.dumps(pairs), encoding="utf-8")
print(f"{len(pairs)} pairs from {tried} brief-set matches ({players} player briefs built, one pair per match) -> {out}")
print("share of player briefs with item findings (all players tried, stops at the first hit per match):", f"{len(pairs)}/{players}")
