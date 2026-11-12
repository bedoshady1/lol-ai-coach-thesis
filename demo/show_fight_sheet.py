"""Print the v2 fact sheet of one fight of a saved match: python demo/show_fight_sheet.py EUN1_4019803525 F06
Reads demo/live_cache (git-ignored) and research/vision_eval/fights/<match>.json; prints champion names and numbers only."""
import gzip, json, pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import coach, fightfacts2, fightsheet, items as itemlib


def main(mid, fid):
    match = json.loads(gzip.open(HERE / "live_cache" / f"{mid}.match.json.gz").read())
    tl = json.loads(gzip.open(HERE / "live_cache" / f"{mid}.timeline.json.gz").read())
    ff = json.loads((HERE.parent / "research" / "vision_eval" / "fights" / f"{mid}.json").read_text(encoding="utf-8"))
    pid = next(p["participantId"] for p in match["info"]["participants"] if p["championName"] == ff["roster"]["player"])
    fight = next(f for f in ff["fights"] if f["fight_id"].endswith(fid))
    db, _ = itemlib.load_items(match["info"]["gameVersion"])
    sheet = fightsheet.build_sheet(fightfacts2.fight_facts2(match, tl, pid, fight, db, spell_names=fightfacts2.default_spell_names()), coach.Vocab(db))
    print(fightsheet.sheet_text(sheet) if sheet else "no kills in this window")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
