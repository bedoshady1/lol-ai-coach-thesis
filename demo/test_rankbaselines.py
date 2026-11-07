"""Tests for rankbaselines.py (table builder) and the rank-band ladder in baseline_lookup.py. Synthetic rows, temporary files, no dataset."""
import pathlib, sys, tempfile
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import pandas as pd
import baseline_lookup, baselines, rankbaselines, rankbands, testkit

OLD_KEYS = {"scope", "fallback", "n", "sample_matches", "win_rate_pct", "no_boots_pct", "cs10", "first_item", "boots", "comp15", "comp20",
            "resist", "control_wards", "enemy_heal"}


def rows(champion, role, grp, n, cs10, start=0):
    """n player rows with every column baselines.summarise needs; cs10 is constant so medians are easy to check."""
    out = []
    for i in range(n):
        r = {"match": f"M{grp}{champion}{start + i}", "grp": grp, "patch": "16.18", "champion": champion, "role": role, "win": i % 2,
             "enemy_top_heal": 10000 + i, "has_grievous": 0, "boots_min": 8.0, "first_item_min": 12.0}
        for m in baselines.METRICS:
            r.setdefault(m, 10.0)
        r["cs10"] = cs10
        out.append(r)
    return out


def table():
    df = pd.DataFrame(rows("Ahri", "MIDDLE", "GOLD", 120, 80) + rows("Ahri", "MIDDLE", "IRON", 60, 50) + rows("Lux", "MIDDLE", "IRON", 130, 40)
                      + rows("Lux", "MIDDLE", "GOLD", 30, 60))
    df["band"] = df["grp"].map(rankbands.band_of)
    return rankbaselines.build(df)


def facts(champion, band=None):
    p = {"champion": champion, "role": "MIDDLE", "control_wards": 2}
    if band:
        p["rank_band"] = band
    return {"player": p, "lane": {"cs_at_10_me": 60},
            "items": {"me": {"first_item_min": 12.0, "boots_min": 8.0, "completed_by_15": 1, "completed_by_20": 2},
                      "resist": {"dominant_type": "physical", "armor_end": 10, "mr_end": 10, "enemy_top_heal": 9000}}}


def use_table(res):
    d = tempfile.mkdtemp()
    p = pathlib.Path(d) / "baselines.json"
    rankbaselines.write(res, p)
    baseline_lookup.use(p)


def test_band_groups_need_100_players_and_champion_role_keeps_the_old_40():
    res = table()
    assert set(res["champ_role_band"]) == {"Ahri|MIDDLE|gold_emerald", "Lux|MIDDLE|iron_silver"}
    assert set(res["champ_role"]) == {"Ahri|MIDDLE", "Lux|MIDDLE"} and res["champ_role"]["Ahri|MIDDLE"]["n"] == 180
    assert set(res["role_band"]) == {"MIDDLE|gold_emerald", "MIDDLE|iron_silver"}
    assert res["meta"]["rows_per_band"] == {"gold_emerald": 150, "iron_silver": 190}


def test_band_known_uses_champion_role_band_first_and_names_the_band():
    use_table(table())
    b = baseline_lookup.context(facts("Ahri", "gold_emerald"))
    assert b["level"] == 1 and b["scope"] == "Ahri players in mid at Gold to Emerald rank" and b["band"] == "gold_emerald"
    assert b["cs10"]["median"] == 80 and b["n"] == 120 and b["fallback"] is False


def test_band_known_but_thin_falls_back_to_champion_role_then_role_band():
    use_table(table())
    b = baseline_lookup.context(facts("Ahri", "iron_silver"))  # Ahri at Iron-Silver has only 60 rows -> all-rank Ahri (180)
    assert b["level"] == 2 and b["scope"] == "Ahri players in mid" and b["band"] is None
    c = baseline_lookup.context(facts("Lux", "gold_emerald"))  # Lux Gold-Emerald 30 rows; Lux all ranks 160 -> level 2
    assert c["level"] == 2
    d = baseline_lookup.context(facts("Zed", "gold_emerald"))  # no Zed rows -> role x band
    assert d["level"] == 3 and d["scope"] == "mid players at Gold to Emerald rank" and d["fallback"] is True


def test_band_unknown_behaves_as_before_and_keeps_every_old_key():
    use_table(table())
    b = baseline_lookup.context(facts("Ahri"))
    assert b["scope"] == "Ahri players in mid" and b["fallback"] is False and b["level"] == 2
    assert OLD_KEYS <= set(b) and set(b) - OLD_KEYS == {"level", "band"}
    z = baseline_lookup.context(facts("Zed"))
    assert z["scope"] == "mid players" and z["fallback"] is True and z["level"] == 4


def test_old_pooled_table_without_band_sections_still_works_with_a_band():
    res = table()
    for k in ("champ_role_band", "role_band"):
        del res[k]
    use_table(res)
    b = baseline_lookup.context(facts("Ahri", "gold_emerald"))
    assert b["level"] == 2 and b["scope"] == "Ahri players in mid"


def test_table_rows_keeps_only_the_table_set():
    ids = [f"EUW1_{7100000000 + i}" for i in range(400)]
    df = pd.DataFrame({"match": ids, "grp": "GOLD"})
    kept = rankbaselines.table_rows(df)
    assert all(rankbands.split_of(m) == "table" for m in kept["match"]) and 0 < len(kept) < len(df)
    assert set(kept["band"]) == {"gold_emerald"}


def test_writer_refuses_identifier_fields():
    res = table()
    res["champ_role"]["Ahri|MIDDLE"]["puuid"] = "x"
    try:
        rankbaselines.write(res, pathlib.Path(tempfile.mkdtemp()) / "b.json")
    except ValueError:
        return
    raise AssertionError("identifier field was written")


testkit.run(globals())
