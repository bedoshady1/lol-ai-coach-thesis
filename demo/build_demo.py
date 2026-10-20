"""Build demo/index.html: one coaching report per match (rules live in engine.py)."""
import json, pathlib
from analyze import load
from items import load_items
from engine import build_entry, RAW, HERE

MATCHES = ["EUW1_7703819561", "EUW1_7844667762", "EUW1_7866570035"]
seed = load(RAW / "league_entries_sample.json")[0]["puuid"]

reports = []
for mid in MATCHES:
    m_raw = load(RAW / f"{mid}_match.json")
    db, ddver = load_items(m_raw["info"]["gameVersion"])
    entry, f, insights = build_entry(mid, m_raw, load(RAW / f"{mid}_timeline.json"), seed, db, ddver)
    reports.append(entry)
    rep = entry["report"]
    print(f"{mid} {f['player']['champion']:6} claims={entry['meta']['claims']:3} good={len(rep['good'])} ctx={len(rep['ctx'])} tips={len(rep['tips'])} "
          f"fights={f['summary']['fights_total']} moments={len(f['moments'])} rules fired={len(insights)}")

tpl = (HERE / "template.html").read_text(encoding="utf-8")
page = tpl.replace("__APPBAR__", "").replace("__DATA__", json.dumps(reports).replace("</", "<\\/"))
(HERE / "index.html").write_text(page, encoding="utf-8")
print("built demo/index.html")
