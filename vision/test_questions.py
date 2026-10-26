"""Tests for vision/questions.py (pure)."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import config, questions, testkit

ROSTER = {"player": "Lux", "player_team": "100",
          "teams": {"100": ["Lux", "Kayn", "Ezreal", "Morgana", "Gangplank"], "200": ["Vex", "Caitlyn", "Rammus", "Malzahar", "Tryndamere"]}}
COLOURS = {"100": "blue", "200": "red"}


def test_group_a_offers_every_champion_and_cant_tell():
    q = questions.group_a(ROSTER, COLOURS, ["a.jpg", "b.jpg"], [0.0, 0.5])
    item = q["schema"]["properties"]["deaths"]["items"]["properties"]
    assert item["victim"]["enum"] == ROSTER["teams"]["100"] + ROSTER["teams"]["200"] + ["cant_tell"]
    assert "minion_or_tower" in item["killer"]["enum"] and item["frame"]["maximum"] == 2
    assert "Frame 2 is at 0.50 s." in q["user"] and q["images"] == ["a.jpg", "b.jpg"]


def test_roster_text_names_the_player_and_team_colour():
    assert questions.roster_text(ROSTER, COLOURS).startswith("Your champion: Lux (blue team).")


def test_group_b_says_which_frame_and_key():
    q = questions.group_b(ROSTER, COLOURS, "Q", 4, ["x.jpg"] * 16, [round(0.1 * k, 1) for k in range(16)])
    assert "casts its Q ability at frame 4" in q["user"]
    assert set(q["schema"]["properties"]) == {"aimed_at_enemy_champion", "hit_enemy_champion"}


def test_group_c_caster_is_an_enemy_or_cant_tell():
    q = questions.group_c(ROSTER, COLOURS, 9, ["x.jpg"] * 9, [0.125 * k for k in range(9)])
    assert q["schema"]["properties"]["caster"]["enum"] == ROSTER["teams"]["200"] + ["cant_tell"]


def test_group_d_categories_match_the_label_categories():
    q = questions.group_d(ROSTER, COLOURS, "s.jpg", "m.jpg")
    assert q["schema"]["properties"]["problems"]["items"]["enum"] == config.POS_CATEGORIES[:-1]
    assert sorted(questions.POS_HELP) == sorted(config.POS_CATEGORIES[:-1])
    assert q["images"] == ["s.jpg", "m.jpg"] and "game screen" in q["user"]
    assert "HUD strip" in questions.group_d(ROSTER, COLOURS, "h.jpg", "m.jpg", first="hud")["user"]


def test_every_question_allows_cant_tell():
    qs = [questions.group_a(ROSTER, COLOURS, ["a"], [0.0]), questions.group_b(ROSTER, COLOURS, "W", 1, ["a"], [0.0]),
          questions.group_c(ROSTER, COLOURS, 1, ["a"], [0.0]), questions.group_d(ROSTER, COLOURS, "a", "b")]
    for q in qs:
        assert "cant_tell" in json.dumps(q["schema"]), q["group"]
    assert questions.cast_finding(ROSTER, COLOURS, ["a"], [0.0])["schema"]["properties"]["casts"]["items"]["properties"]["key"]["enum"] == config.ABILITY_KEYS


if __name__ == "__main__":
    testkit.run(globals())
