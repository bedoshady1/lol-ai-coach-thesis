"""Tests for vision/labels.py, vision/sample.py and the pure parts of vision/label_server.py."""
import collections, pathlib, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import config, label_server, labels, sample, testkit

ENEMIES = ["Vex", "Caitlyn", "Rammus", "Malzahar", "Tryndamere"]


def good():
    return {"fight_id": "EUN1_1_F01", "fight_start": 3.2,
            "casts": [{"t": 4.2, "key": "Q", "outcome": "missed", "sure": True}],
            "dodgeable": [{"t": 7.1, "enemy": "Vex", "key": "Q", "sure": False}],
            "positioning": [{"start": 9.0, "end": 11.5, "category": "ahead_of_team", "note": "", "sure": True}]}


def test_a_good_label_file_passes():
    assert labels.validate(good(), 25.0, ENEMIES) == []
    assert labels.validate(labels.empty("EUN1_1_F01"), 25.0, ENEMIES) == []


def test_each_kind_of_mistake_is_caught():
    cases = [("casts", "key", "X", "key"), ("casts", "outcome", "maybe", "outcome"), ("casts", "t", 99.0, "outside"),
             ("casts", "sure", "yes", "sure"), ("dodgeable", "enemy", "Lux", "enemy team"),
             ("positioning", "end", 8.0, "after start"), ("positioning", "category", "other", "note")]
    for section, key, value, word in cases:
        d = good()
        d[section][0][key] = value
        errs = labels.validate(d, 25.0, ENEMIES)
        assert any(word in e for e in errs), (section, key, errs)


def test_a_missing_section_is_caught():
    d = good()
    del d["casts"]
    assert labels.validate(d, 25.0, ENEMIES) == ["missing 'casts'"]


def games(n_games=4, per=10):
    return {f"EUN1_{g}": [f"EUN1_{g}_F{i:02d}" for i in range(1, per + 1)] for g in range(n_games)}


def test_main_set_excludes_the_pilot_and_repeats_with_the_same_seed():
    a, b = sample.draw_main_set(games(), "EUN1_0"), sample.draw_main_set(games(), "EUN1_0")
    assert a == b and len(a) == 20 and len(set(a)) == 20 and not any(x.startswith("EUN1_0_") for x in a)


def test_main_set_is_spread_across_games():
    counts = collections.Counter(x.rsplit("_F", 1)[0] for x in sample.draw_main_set(games(), "EUN1_0"))
    assert sorted(counts.values()) == [6, 7, 7], counts


def test_main_set_takes_everything_when_there_are_fewer_than_20():
    assert len(sample.draw_main_set(games(2, per=5), "EUN1_0")) == 5


def test_parse_range():
    assert label_server.parse_range("bytes=0-99", 1000) == (0, 99)
    assert label_server.parse_range("bytes=900-", 1000) == (900, 999)
    assert label_server.parse_range("bytes=-100", 1000) == (900, 999)
    assert label_server.parse_range("bytes=2000-", 1000) is None
    assert label_server.parse_range(None, 1000) is None


def test_save_labels_checks_before_writing():
    with tempfile.TemporaryDirectory() as d:
        old, config.LABELS = config.LABELS, pathlib.Path(d)
        try:
            meta = {"clip_len": 25.0, "enemies": ENEMIES}
            assert label_server.save_labels("EUN1_1_F01", good(), meta) == []
            assert (pathlib.Path(d) / "EUN1_1_F01.json").exists()
            assert label_server.save_labels("EUN1_1_F02", good(), meta) == ["fight_id in the labels does not match the page"]
            bad = good()
            bad["casts"][0]["key"] = "Z"
            assert label_server.save_labels("EUN1_1_F01", bad, meta)
        finally:
            config.LABELS = old


def test_safe_names_reject_paths():
    assert label_server.SAFE.match("EUN1_1_F01") and not label_server.SAFE.match("../x")


if __name__ == "__main__":
    testkit.run(globals())
