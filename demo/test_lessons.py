"""Tests for lessonrows.py (row extraction), lessontable.py (winners vs losers tables) and lessons.py (lookup + insights). Synthetic data only."""
import pathlib, re, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import engine, lessonrows, lessons, lessontable, rankbands, testkit
from fixture_lessons import DB, NAMES, buy, make_match, row, skill


# ---------------------------------------------------------------- lessonrows
def test_rows_compute_every_measure_for_the_player():
    ev = [buy(30, 3, 1001), buy(300, 3, 3020), buy(500, 3, 1052), buy(700, 3, 6655)]
    ev += [skill(60 * k, 3, 3 if k in (1, 3) else 1) for k in range(1, 8)]  # Q reaches 5 points first
    ev += [{"type": "CHAMPION_KILL", "timestamp": 400000, "victimId": 3, "killerId": 8},
           {"type": "CHAMPION_KILL", "timestamp": 700000, "victimId": 3, "killerId": 8}]  # only the first is before minute 10
    ev += [{"type": "WARD_PLACED", "timestamp": 100000, "creatorId": 3, "wardType": "YELLOW_TRINKET"},
           {"type": "WARD_PLACED", "timestamp": 200000, "creatorId": 3, "wardType": "UNDEFINED"}]  # UNDEFINED is not a ward
    m, t = make_match(ev, kills={3: 3, 1: 2, 2: 1, 4: 1, 5: 1}, assists={3: 1}, cs10={3: 66}, gold10={3: 3300})
    r = lessonrows.row_for(m, t, DB, NAMES, "Ahri", "GOLD")
    assert (r["role"], r["opp"], r["opp_class"], r["grp"], r["patch"], r["win"]) == ("MIDDLE", "Zed", "Assassin", "GOLD", "16.20", 0)
    assert (r["cs10"], r["gold10"], r["deaths10"]) == (66, 3300, 1)
    assert r["kp"] == 50  # (3 kills + 1 assist) / 8 team kills
    assert r["wards10"] == round(10 * 1 / 30, 1)
    assert (r["keystone"], r["spells"], r["first_item"], r["first_max"], r["boots"]) == ("Electrocute", "Flash and Ignite", "Luden's Echo", "Q", "Sorcerer's Shoes")
    assert r["first_item_min"] == 11.7 and r["boots_min"] == 0.5


def test_rows_hold_no_identifier_fields_and_skip_missing_values():
    m, t = make_match()
    rs = lessonrows.rows(m, t, DB, NAMES)
    assert len(rs) == 10 and set(rs[0]) == set(lessonrows.FIELDS)
    rankbands.assert_clean(rs)
    r = next(x for x in rs if x["champion"] == "Ahri")
    assert r["first_item"] is None and r["boots"] is None and r["first_max"] is None and r["grp"] is None


# ---------------------------------------------------------------- lessontable
def test_numeric_difference_needs_a_quarter_iqr_and_30_per_side():
    w, l = [80.0] * 30, [70.0] * 30
    d = lessontable.numeric_diff(w, l)
    assert d["win"] == 80 and d["lose"] == 70 and d["nw"] == 30
    assert lessontable.numeric_diff(w[:29], l) is None
    assert lessontable.numeric_diff([70.0] * 30, [70.0] * 30) is None  # equal medians never fire, even with IQR 0
    spread = [float(x) for x in range(0, 100, 2)]  # IQR about 49; medians 49 vs 48 differ by 1 < 12
    assert lessontable.numeric_diff(spread, [x - 1 for x in spread]) is None


def test_choice_difference_needs_15_points_and_lists_the_losers_side():
    w = ["Electrocute"] * 20 + ["Summon Aery"] * 10
    l = ["Electrocute"] * 10 + ["Summon Aery"] * 20
    d = lessontable.choice_diff(w, l)
    assert d["best"] == "Electrocute" and d["win_share"] == 67 and d["lose_share"] == 33 and d["loser_side"] == ["Summon Aery"]
    assert lessontable.choice_diff(["A"] * 16 + ["B"] * 14, ["A"] * 15 + ["B"] * 15) is None  # 53% vs 50%


def group_rows(grp, opp="Zed", opp_class="Assassin", n=30, win_cs=80, lose_cs=70, champion="Ahri"):
    return ([row(grp=grp, opp=opp, opp_class=opp_class, win=1, cs10=win_cs, champion=champion) for _ in range(n)]
            + [row(grp=grp, opp=opp, opp_class=opp_class, win=0, cs10=lose_cs, keystone="Summon Aery", champion=champion) for _ in range(n)])


def test_table_keeps_only_groups_with_enough_winners_and_losers_and_only_games_above():
    rows = group_rows("PLATINUM") + group_rows("IRON", n=40, win_cs=50, lose_cs=90)
    tab = lessontable.build(rows)
    plat = tab["tables"]["PLATINUM"]["1"]["Ahri|MIDDLE|Zed"]
    assert plat["nw"] == 30 and plat["m"]["cs10"]["win"] == 80 and plat["m"]["keystone"]["best"] == "Electrocute"
    assert "Ahri|MIDDLE|Zed" not in tab["tables"]["EMERALD"]["1"]  # Platinum games are not above Emerald
    assert tab["tables"]["BRONZE"]["3"]["Ahri|MIDDLE"]["nw"] == 30  # Iron games never count (no group is below Iron)
    assert tab["meta"]["report"]["BRONZE"]["levels"]["1"]["groups_kept"] == 1
    rankbands.assert_clean(tab)


# ---------------------------------------------------------------- lessons lookup
def player(**over):
    return row(win=0, cs10=68, keystone="Summon Aery", **over)


def test_lesson_fires_only_on_the_losers_side():
    tab = lessontable.build(group_rows("PLATINUM"))
    got = {x["measure"]: x for x in lessons.find(tab, player(), "GOLD")}
    assert set(got) == {"cs10", "keystone"}
    assert got["cs10"]["level"] == 1 and got["cs10"]["win"] == 80 and got["cs10"]["you"] == 68
    assert got["keystone"]["best"] == "Electrocute" and got["keystone"]["you"] == "Summon Aery"
    assert lessons.find(tab, row(win=0, cs10=79, keystone="Electrocute"), "GOLD") == []  # winner-like game: nothing fires


def test_lessons_use_the_first_level_with_enough_games():
    rows = group_rows("PLATINUM", opp="Syndra", opp_class="Mage") + group_rows("PLATINUM", opp="Lux", opp_class="Mage")
    tab = lessontable.build(rows)
    assert "Ahri|MIDDLE|Zed" not in tab["tables"]["PLATINUM"]["1"]
    got = lessons.find(tab, player(), "GOLD")  # vs Zed: no exact matchup; Zed is an Assassin, no Assassin group -> champion in role
    assert {x["level"] for x in got} == {3} and got[0]["scope"] == "Ahri players in mid in games at Platinum rank and above"
    got2 = lessons.find(tab, player(opp="Annie", opp_class="Mage"), "GOLD")
    assert {x["level"] for x in got2} == {2} and "against Mage champions" in got2[0]["scope"]


def test_no_lessons_without_rank_or_table_and_master_plus_uses_master_plus():
    tab = lessontable.build(group_rows("MASTER_PLUS"))
    assert lessons.find(tab, player(), None) == [] and lessons.find(None, player(), "GOLD") == []
    same = lessons.find(tab, player(), "MASTER_PLUS")[0]
    assert same["scope"].endswith("in games at your own rank (Master and above)") and same["same_rank"] is True  # Master+ is not "higher"
    above = lessons.find(tab, player(), "DIAMOND")[0]
    assert above["scope"].endswith("games at Master rank and above") and above["same_rank"] is False


def test_attach_keeps_at_most_two_and_insights_are_templates_without_literal_numbers():
    rows = group_rows("PLATINUM")
    for r in rows:
        if r["win"]:
            r.update(gold10=3800, first_max="W")
        else:
            r.update(gold10=3200, first_max="Q")
    tab = lessontable.build(rows)
    f = {"player": {}}
    got = lessons.attach(f, player(gold10=3100, first_max="Q"), "GOLD", tab)
    assert len(got) == 2 and got == f["lessons"]
    ins = lessons.insights(f)
    assert [i["kind"] for i in ins] == ["lesson", "lesson"] and len({i["theme"] for i in ins}) == 2
    used = []
    for i in ins:
        assert not re.search(r"\d", re.sub(r"\{[^}]*\}", "", i["text"]))
        text = engine.fill(i["text"], f, used)  # the engine's own digit/placeholder gate
        assert not re.search(r"\bcaus|because|leads? to", text)


def test_insights_text_quotes_group_size_and_values():
    tab = lessontable.build(group_rows("PLATINUM"))
    f = {"player": {}}
    lessons.attach(f, player(), "GOLD", tab)
    import coach
    texts = [coach.plain(i["text"], f)[0] for i in lessons.insights(f)]
    assert any("(30 wins, 30 losses)" in t and "minute 10 was 80 and the losers' was 70; you had 68." in t for t in texts)
    assert any("Electrocute was the keystone rune in 100% of wins and 0% of losses; you went with Summon Aery." in t for t in texts)


def test_unknown_summoner_spell_gives_no_option_instead_of_text_with_digits():
    assert NAMES.spells(4, 14) == "Flash and Ignite" and NAMES.spells(14, 4) == "Flash and Ignite"
    assert NAMES.spells(4, 54) is None and NAMES.spells(54, 55) is None  # unknown id: no 'Spell 54' (digits the number gate would reject)
    m, t = make_match(spells=(4, 54))
    r = lessonrows.row_for(m, t, DB, NAMES, "Ahri", "GOLD")
    assert r is not None and r["spells"] is None and r["keystone"] == "Electrocute"
    tab = lessontable.build([row(win=1, spells="Flash and Ignite") for _ in range(30)] + [row(win=0, spells="Flash and Teleport") for _ in range(30)]
                            + [row(win=0, spells=None) for _ in range(5)])
    assert all(x["measure"] != "spells" for x in lessons.find(tab, r, "GOLD"))  # a missing option never fires a lesson
    assert "None" not in str(tab)


testkit.run(globals())
