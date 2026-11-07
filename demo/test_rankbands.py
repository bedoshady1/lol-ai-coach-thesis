"""Tests for rankbands.py (pure logic: bands, lesson source, leakage split, ladder, identifier guard)."""
import pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import rankbands, testkit


def test_every_group_has_a_band_and_the_bands_are_the_spec_ones():
    assert {rankbands.band_of(g) for g in rankbands.GROUPS} == {"iron_silver", "gold_emerald", "diamond_plus"}
    assert rankbands.band_of("SILVER") == "iron_silver" and rankbands.band_of("GOLD") == "gold_emerald"
    assert rankbands.band_of("MASTER_PLUS") == "diamond_plus" and rankbands.band_of("UNRANKED") is None


def test_band_labels_have_no_digits_so_rule_templates_stay_digit_free():
    assert not any(ch.isdigit() for label in rankbands.BAND_LABEL.values() for ch in label)


def test_league_tiers_map_to_groups():
    assert rankbands.tier_to_group("GRANDMASTER") == "MASTER_PLUS" and rankbands.tier_to_group("challenger") == "MASTER_PLUS"
    assert rankbands.tier_to_group("EMERALD") == "EMERALD" and rankbands.tier_to_group("") is None and rankbands.tier_to_group(None) is None


def test_lesson_source_is_the_next_group_up_and_master_plus_stays_master_plus():
    assert rankbands.lesson_source("IRON") == "BRONZE"
    assert rankbands.lesson_source("DIAMOND") == "MASTER_PLUS"
    assert rankbands.lesson_source("MASTER_PLUS") == "MASTER_PLUS"
    assert rankbands.lesson_source(None) is None
    assert rankbands.groups_from("DIAMOND") == ["DIAMOND", "MASTER_PLUS"]


def test_split_is_deterministic_and_about_one_quarter_brief():
    ids = [f"EUW1_{7000000000 + i}" for i in range(4000)]
    first = [rankbands.split_of(m) for m in ids]
    assert first == [rankbands.split_of(m) for m in ids]
    share = first.count("brief") / len(first)
    assert 0.22 < share < 0.28, share


def test_ladder_takes_the_first_group_that_is_big_enough():
    big, small = {"n": 150}, {"n": 60}
    enough = lambda g: g["n"] >= 100
    assert rankbands.first_enough([(1, "a", small), (2, "b", None), (3, "c", big)], enough) == (3, "c", big)
    assert rankbands.first_enough([(1, "a", small)], enough) is None


def test_set_rank_stores_group_and_band_and_ignores_unknown():
    f = {"player": {}}
    rankbands.set_rank(f, "PLATINUM")
    assert f["player"] == {"rank_group": "PLATINUM", "rank_band": "gold_emerald"}
    g = {"player": {}}
    rankbands.set_rank(g, None)
    rankbands.set_rank(g, "UNRANKED")
    assert g["player"] == {}


def test_identifier_fields_are_refused_anywhere_in_a_table():
    rankbands.assert_clean({"tables": {"GOLD": {"1": {"Ahri|MIDDLE|Zed": {"m": {"spells": {"best": "Flash and Ignite"}}}}}}})
    fake_puuid = "aB3_-" * 16   # 80 characters, the shape of a real puuid (the string itself is made up)
    for bad in ({"puuid": "x"}, {"a": [{"riotIdGameName": "x"}]}, {"a": {"b": {"summonerName": "x"}}}, {"RiotIdTagline": 1},
                {"accountId": 1}, {"gameName": "x"}, {"tagLine": "x"}, {"puuids": ["x"]}, {"puuid ": 1}, {"encryptedPUUID": 1},
                {"harmless": fake_puuid}, {fake_puuid: 1}, {"a": [fake_puuid]}):
        try:
            rankbands.assert_clean(bad)
        except ValueError:
            continue
        raise AssertionError(f"not refused: {bad}")


testkit.run(globals())
