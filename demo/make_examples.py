"""Write standalone report pages (open in any browser, no server needed) for chosen games.
Usage: python demo/make_examples.py <riot_id> <platform> <model> <index> [<index> ...]
  index = position in the player's recent ranked list (0 = newest). Output: examples/<champion>_<matchid>_ai.html
The pages contain champion names and a match id only (no Riot ID), but the data behind them is private: do not publish raw files."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import app, riot_live

riot_id, platform, model, picks = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
puuid = riot_live.puuid_for(riot_id, platform)
games = riot_live.recent_matches(puuid, platform, count=20)
by_id = {g["match_id"]: g for g in games}
idx = []
for p in picks:  # a position in the recent list (0 = newest) or a match id such as EUN1_4017021587
    idx.append(p if p in by_id else int(p))
out = app.ROOT / "examples"
out.mkdir(exist_ok=True)
for i in idx:
    g = dict(by_id[i] if isinstance(i, str) else games[i], source="live", puuid=puuid, platform=platform, model=model)
    rid = app.make_report(g, lambda s: print(f"[{i}] {s}", flush=True))
    page = app.REPORTS[rid].replace("__APPBAR__", "")
    name = f"{g['champion']}_{g['match_id']}_{'win' if g['won'] else 'loss'}_ai.html"
    (out / name).write_text(page, encoding="utf-8")
    print("wrote", out / name, flush=True)
