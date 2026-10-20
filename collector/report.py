#!/usr/bin/env python3
"""report.py - data-quality report for the collected dataset (reads only the state db; no player identifiers)."""
import argparse, pathlib, sqlite3, statistics
from datetime import datetime, timezone

ap = argparse.ArgumentParser()
ap.add_argument("--out", default="dataset")
a = ap.parse_args()
out = pathlib.Path(a.out)
db = sqlite3.connect(out / "state.db")
q = lambda s, *p: db.execute(s, p).fetchall()

status = dict(q("SELECT status, COUNT(*) FROM matches GROUP BY status"))
done = status.get("done", 0)
tried = done + status.get("no_timeline", 0)
rows = q("SELECT grp, COUNT(*) FROM matches WHERE status='done' GROUP BY grp")
patches = q("SELECT patch, COUNT(*) FROM matches WHERE status='done' GROUP BY patch ORDER BY patch")
dur = [r[0] for r in q("SELECT duration FROM matches WHERE status='done'")]
size = sum(r[0] or 0 for r in q("SELECT bytes FROM matches WHERE status='done'"))
cr = q("SELECT MIN(created), MAX(created) FROM matches WHERE status='done'")[0]
meta = dict(q("SELECT k, v FROM meta"))
d = lambda ms: datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d") if ms else "-"

lines = ["# Dataset v1 - data-quality report", "", f"Generated {datetime.now():%Y-%m-%d %H:%M}. Source: `{out}/state.db` (no player identifiers in this report).", "",
         "## Status of sampled matches", "", "| status | matches |", "|---|---|"]
lines += [f"| {k} | {v} |" for k, v in sorted(status.items())]
lines += ["", f"**Usable (match + timeline): {done}**. Timeline availability among matches that passed the filters: "
          f"{100 * done / tried:.1f}% ({done} of {tried})." if tried else "", "",
          "## Matches per sampling group", "", "Label = rank group of the player the match was sampled from (a stratum, not the skill of all 10 players).", "",
          "| group | usable matches |", "|---|---|"]
lines += [f"| {g} | {n} |" for g, n in rows]
lines += ["", "## Patch distribution (major.minor)", "", "| patch | usable matches |", "|---|---|"] + [f"| {p} | {n} |" for p, n in patches]
if dur:
    lines += ["", "## Game duration (minutes)", "",
              f"min {min(dur)/60:.1f} · median {statistics.median(dur)/60:.1f} · mean {statistics.mean(dur)/60:.1f} · max {max(dur)/60:.1f}"]
lines += ["", "## Coverage and cost", "",
          f"- Games played between {d(cr[0])} and {d(cr[1])} (UTC).",
          f"- Disk: {size/1e9:.2f} GB gzip-compressed (match + timeline files).",
          f"- API calls made: {meta.get('calls_total', '?')}. Started: {meta.get('started_at', '?')}."]
(out / "quality_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
