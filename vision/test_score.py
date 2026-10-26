"""Tests for vision/score.py (pure)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import score, testkit


def unit(A=None, B=None, C=None, D=None, player="Lux"):
    return {"fight_id": "EUN1_1_F01", "game": "EUN1_1", "player": player,
            "A": A or {"true": [], "pred": [], "true_start": None, "pred_start": None},
            "B": B or {"owner": [], "hud": [], "judged": []},
            "C": C or {"owner": [], "candidates": [], "judged": []},
            "D": D or {"owner": [], "flags": [], "assessed": [], "cant_tell": 0}}


def test_match_times_is_one_to_one_closest_first():
    pairs, up, ut = score.match_times([1.0, 1.25], [1.2], 0.3)
    assert pairs == [(1, 0)] and up == [0] and ut == []
    assert score.match_times([5.0], [5.5], 0.3) == ([], [0], [0])


def test_majority_share_and_ratio():
    assert abs(score.majority_share(["hit", "hit", "missed"]) - 2 / 3) < 1e-9
    assert score.majority_share([]) is None and score.ratio(1, 0) is None


def test_bootstrap_range_brackets_the_value_and_repeats():
    units = [{"v": 1}] * 10 + [{"v": 0}] * 10
    stat = lambda s: sum(u["v"] for u in s) / len(s)
    lo, hi = score.bootstrap_ci(units, stat, n=500)
    assert lo < 0.5 < hi and score.bootstrap_ci(units, stat, n=500) == [lo, hi]


def test_aggregate_a_dedupes_and_finds_the_start():
    pieces = [{"start": 0.0, "times": [0.0, 0.5, 1.0, 1.5], "answer": {"fight_happening": "no", "deaths": []}},
              {"start": 2.0, "times": [2.0, 2.5, 3.0, 3.5],
               "answer": {"fight_happening": "yes", "deaths": [{"victim": "Lux", "killer": "Kayn", "frame": 3}]}},
              {"start": 4.0, "times": [4.0, 4.5, 5.0, 5.5],
               "answer": {"fight_happening": "yes", "deaths": [{"victim": "Lux", "killer": "Kayn", "frame": 1},
                                                              {"victim": "cant_tell", "killer": "Kayn", "frame": 2}]}},
              {"start": 6.0, "times": [6.0, 6.5, 7.0, 7.5], "answer": None}]
    assert score.aggregate_a(pieces) == ([{"t": 3.0, "victim": "Lux", "killer": "Kayn"}], 2.0)


def test_score_a():
    u = unit(A={"true": [{"t": 3.0, "victim": "Lux", "killer": "Kayn"}, {"t": 10.0, "victim": "Vex", "killer": "Lux"}],
                "pred": [{"t": 3.5, "victim": "Lux", "killer": "cant_tell"}, {"t": 20.0, "victim": "Kayn", "killer": "Lux"}],
                "true_start": 1.0, "pred_start": 2.5})
    m = score.score_a([u])
    assert (m["deaths_matched"], m["death_recall"], m["death_precision"]) == (1, 0.5, 0.5)
    assert (m["victim_acc"], m["victim_baseline"], m["killer_acc"], m["start_err_median_s"]) == (1.0, 0.5, None, 1.5)


def B_UNIT():
    return unit(B={"owner": [{"t": 1.0, "key": "Q", "outcome": "missed", "sure": True},
                             {"t": 4.0, "key": "Q", "outcome": "hit", "sure": True},
                             {"t": 2.0, "key": "W", "outcome": "na", "sure": True},
                             {"t": 6.0, "key": "E", "outcome": "missed", "sure": False}],
                   "hud": [{"t": 1.1, "key": "Q"}, {"t": 4.2, "key": "Q"}, {"t": 2.0, "key": "W"}, {"t": 8.0, "key": "R"}],
                   "judged": [{"t": 1.1, "key": "Q", "aimed": "yes", "hit": "no"}, {"t": 4.2, "key": "Q", "aimed": "yes", "hit": "yes"},
                              {"t": 2.0, "key": "W", "aimed": "no", "hit": "no"}, {"t": 8.0, "key": "R", "aimed": "yes", "hit": "no"}]})


def test_score_b_counts_casts_calls_and_false_missed_claims():
    m = score.score_b([B_UNIT()])
    assert (m["cast_recall"], m["cast_precision"], m["hit_miss_acc"], m["hit_miss_baseline"]) == (0.75, 0.75, 1.0, 0.5)
    assert (m["missed_precision"], m["missed_recall_stage2"], m["missed_recall_e2e"], m["cant_tell_rate"]) == (0.5, 1.0, 0.5, 0.0)
    sure = score.score_b([B_UNIT()], sure_only=True)
    assert (sure["cast_recall"], sure["missed_recall_e2e"]) == (1.0, 1.0)


def test_score_c():
    u = unit(C={"owner": [{"t": 5.0, "enemy": "Lux", "sure": True}, {"t": 12.0, "enemy": "Vex", "sure": True}],
                "candidates": [5.3, 9.0],
                "judged": [{"t": 5.3, "hit_by_ability": "yes", "visible": "yes", "could_avoid": "yes", "caster": "Lux"},
                           {"t": 9.0, "hit_by_ability": "yes", "visible": "no", "could_avoid": "no", "caster": "cant_tell"}]})
    m = score.score_c([u])
    assert (m["candidate_coverage"], m["dodge_precision"], m["dodge_recall_stage2"], m["dodge_recall_e2e"]) == (0.5, 1.0, 1.0, 0.5)
    assert (m["candidate_acc"], m["candidate_baseline"], m["caster_acc"], m["cant_tell_rate"]) == (1.0, 0.5, 1.0, 0.0)


def test_score_d():
    u = unit(D={"owner": [{"start": 4.0, "end": 6.0, "category": "ahead_of_team", "sure": True}],
                "flags": [{"t": 5.0, "category": "ahead_of_team"}, {"t": 5.0, "category": "alone"}, {"t": 9.0, "category": "ahead_of_team"}],
                "assessed": [k * 0.5 for k in range(21)], "cant_tell": 2})
    m = score.score_d([u])
    assert (m["recall_ahead_of_team"], m["precision_ahead_of_team"], m["precision_alone"], m["recall_alone"]) == (1.0, 0.5, 0.0, None)
    assert m["recall_all"] == 1.0 and abs(m["precision_all"] - 1 / 3) < 1e-9
    assert abs(m["flag_all_precision_ahead_of_team"] - 9 / 21) < 1e-9 and abs(m["cant_tell_rate"] - 2 / 21) < 1e-9


def test_build_unit_turns_files_into_a_unit():
    fight = {"fight_id": "EUN1_1_F01", "start_s": 100.0,
             "anchors": [{"t_s": 112.0, "type": "kill", "victim": "Lux", "killer": "Kayn"}, {"t_s": 115.0, "type": "objective"}]}
    labels = {"fight_id": "EUN1_1_F01", "fight_start": 8.0, "casts": [], "dodgeable": [], "positioning": []}
    answers = {"A": [{"start": 10.0, "times": [10.0, 10.5, 11.0, 11.5],
                      "answer": {"fight_happening": "yes", "deaths": [{"victim": "Lux", "killer": "Kayn", "frame": 4}]}}],
               "B": [{"t": 3.0, "key": "Q", "answer": None}],
               "C": [{"t": 4.0, "answer": {"hit_by_enemy_ability": "yes", "visible_before_hit": "yes", "could_have_moved_out": "no", "caster": "Kayn"}}],
               "D": [{"t": 0.0, "answer": {"assessment": "problem", "problems": ["alone"]}}, {"t": 0.5, "answer": None},
                     {"t": 1.0, "answer": {"assessment": "fine", "problems": []}}]}
    sensors = {"casts": [{"t": 3.0, "key": "Q"}], "drops": [4.0]}
    u = score.build_unit(fight, "Lux", labels, answers, sensors)
    assert u["A"]["true"] == [{"t": 12.0, "victim": "Lux", "killer": "Kayn"}]
    assert u["A"]["pred"] == [{"t": 11.5, "victim": "Lux", "killer": "Kayn"}] and u["A"]["pred_start"] == 10.0 and u["A"]["true_start"] == 8.0
    assert u["B"]["judged"] == [{"t": 3.0, "key": "Q", "aimed": "cant_tell", "hit": "cant_tell"}] and u["B"]["hud"] == sensors["casts"]
    assert u["C"]["judged"][0]["could_avoid"] == "no" and u["C"]["candidates"] == [4.0]
    assert u["D"]["flags"] == [{"t": 0.0, "category": "alone"}] and u["D"]["cant_tell"] == 1 and u["D"]["assessed"] == [0.0, 0.5, 1.0]


def test_check_bar_passes_and_fails_with_reasons():
    results = {"A": {"metrics": {"death_recall": 0.8, "victim_acc": 0.9, "victim_baseline": 0.5},
                     "ci": {"death_recall": [0.6, 0.95], "victim_acc": [0.7, 1.0]}},
               "B": {"metrics": {"missed_precision": None}, "ci": {}}}
    bar = {"groups": {"A": [{"metric": "death_recall", "min": 0.7}, {"metric": "victim_acc", "beat": "victim_baseline"}],
                      "B": [{"metric": "missed_precision", "min": 0.6}]}}
    out = score.check_bar(results, bar)
    assert out["A"] == {"pass": True, "reasons": []}
    assert out["B"]["pass"] is False and "no value" in out["B"]["reasons"][0]
    strict = {"groups": {"A": [{"metric": "death_recall", "min": 0.9}]}}
    assert score.check_bar(results, strict)["A"]["pass"] is False


def test_score_all_and_markdown_cover_every_group():
    res = score.score_all([B_UNIT()])
    assert set(res) == {"A", "B", "C", "D"} and set(res["B"]["ci"]) == set(score.CI_METRICS["B"])
    md = score.to_markdown("pilot", {"ollama:m": {"n_units": 1, "missing": [], "all": res, "sure": score.score_all([B_UNIT()], True)}}, {})
    assert "## ollama:m" in md and md.count("### Group") == 4


if __name__ == "__main__":
    testkit.run(globals())
