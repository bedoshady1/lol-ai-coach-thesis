"""Full integrity check of the collected dataset (every match + timeline file). Prints aggregates only.
Usage: python collector/verify_dataset.py [dataset_dir]"""
import collections, gzip, json, pathlib, sqlite3, sys, time

ds = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "dataset")
raw = ds / "raw"
t0 = time.time()
db = sqlite3.connect(f"file:{ds / 'state.db'}?mode=ro", uri=True)
ids = [r[0] for r in db.execute("select match_id from matches where status='done'")]
on_disk = {p.name.split(".")[0] for p in raw.glob("*.match.json.gz")} & {p.name.split(".")[0] for p in raw.glob("*.timeline.json.gz")}
bad, wrong_q, short = collections.Counter(), 0, 0
for mid in ids:
    try:
        m = json.loads(gzip.open(raw / f"{mid}.match.json.gz").read())
        t = json.loads(gzip.open(raw / f"{mid}.timeline.json.gz").read())
        i = m["info"]
        bad["id mismatch"] += m["metadata"]["matchId"] != mid
        bad["not 10 players"] += len(i["participants"]) != 10
        bad["few frames"] += len(t["info"]["frames"]) < 5
        wrong_q += i["queueId"] != 420
        short += i["gameDuration"] < 300
    except Exception as e:
        bad[type(e).__name__] += 1
bad = {k: v for k, v in bad.items() if v}
print(f"db usable: {len(ids)} | unique ids: {len(set(ids))} | with both files on disk: {len(set(ids) & on_disk)} | missing files: {len(set(ids) - on_disk)}")
print(f"problems: {bad or 'none'} | wrong queue: {wrong_q} | under 5 min: {short} | checked in {time.time() - t0:.0f} s")
