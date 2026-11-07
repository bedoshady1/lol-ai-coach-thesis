"""engine.build_entry with and without a rank: on one of the saved demo games (probe_output/raw, as test_coach.py uses); synthetic lesson table."""
import pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import engine, lessons, lessontable, testkit
from analyze import load
from items import load_items
from fixture_lessons import NAMES, row

MID = "EUW1_7703819561"  # the seed player's Ahri (mid) against Teemo; 66 CS at minute 10 (CLAUDE.md S-033)
SEED = load(engine.RAW / "league_entries_sample.json")[0]["puuid"]
MATCH, TL = load(engine.RAW / f"{MID}_match.json"), load(engine.RAW / f"{MID}_timeline.json")
DB, VER = load_items(MATCH["info"]["gameVersion"])


def table():
    rows = ([row(grp="PLATINUM", opp="Teemo", opp_class="Marksman", win=1, cs10=80) for _ in range(30)]
            + [row(grp="PLATINUM", opp="Teemo", opp_class="Marksman", win=0, cs10=70) for _ in range(30)])
    return lessontable.build(rows)


def test_without_rank_nothing_changes_and_no_lessons():
    _, f, ins = engine.build_entry(MID, MATCH, TL, SEED, DB, VER)
    assert "rank_band" not in f["player"] and "lessons" not in f and not [i for i in ins if i["kind"] == "lesson"]


def test_rank_without_names_sets_the_band_but_no_lessons():
    _, f, ins = engine.build_entry(MID, MATCH, TL, SEED, DB, VER, rank_group="GOLD")
    assert f["player"]["rank_band"] == "gold_emerald" and "lessons" not in f


def test_rank_and_names_attach_lessons_that_become_lesson_insights():
    old = lessons._table
    lessons._table = table()
    try:
        entry, f, ins = engine.build_entry(MID, MATCH, TL, SEED, DB, VER, rank_group="GOLD", names=NAMES)
    finally:
        lessons._table = old
    cs = [x for x in f["lessons"] if x["measure"] == "cs10"]
    assert cs and cs[0]["you"] == 66 and cs[0]["level"] == 1
    assert [i for i in ins if i["kind"] == "lesson"] and entry["report"]["good"] is not None


testkit.run(globals())
