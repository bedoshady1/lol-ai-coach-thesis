"""Quick progress check for the running collector (read-only)."""
import pathlib, sqlite3, sys, time
out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "dataset")
db = sqlite3.connect(f"file:{out / 'state.db'}?mode=ro", uri=True)
q = lambda s: db.execute(s).fetchall()
done = q("select count(*) from matches where status='done'")[0][0]
print("usable matches:", done, "| statuses:", dict(q("select status,count(*) from matches group by status")))
print("per group:", dict(q("select grp,count(*) from matches where status='done' group by grp")))
print("patches:", dict(q("select patch,count(*) from matches where status='done' group by patch")))
calls = int(q("select v from meta where k='calls_total'")[0][0])
started = q("select v from meta where k='started_at'")[0][0]
print("API calls:", calls, "| started:", started)
log = out / "collector.log"
if log.exists():
    print("last log line:", log.read_text(errors="ignore").strip().splitlines()[-1])
