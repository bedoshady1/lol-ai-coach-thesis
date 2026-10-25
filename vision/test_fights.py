"""Tests for vision/fights.py (no game client, no network)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import fights, testkit

CHAMPS = ["Lux", "Kayn", "Ezreal", "Morgana", "Gangplank", "Vex", "Caitlyn", "Rammus", "Malzahar", "Tryndamere"]


def make_match(duration=1800):
    ps = [{"participantId": i + 1, "championName": c, "teamId": 100 if i < 5 else 200} for i, c in enumerate(CHAMPS)]
    return {"metadata": {"matchId": "EUN1_1"}, "info": {"gameDuration": duration, "gameVersion": "16.21.123.4567", "participants": ps}}


def make_timeline(events, minutes=40):
    frames = []
    for k in range(minutes + 1):
        pf = {str(pid): {"position": {"x": 1000 + 100 * k, "y": 1000}} for pid in range(1, 11)}
        frames.append({"timestamp": k * 60000, "participantFrames": pf, "events": []})
    for e in events:
        frames[min(int(e["timestamp"] // 60000), minutes)]["events"].append(e)
    return {"info": {"frames": frames}}


def kill(t_s, killer, victim, assists=(), pos=(5000, 5000)):
    return {"type": "CHAMPION_KILL", "timestamp": int(t_s * 1000), "killerId": killer, "victimId": victim,
            "assistingParticipantIds": list(assists), "position": {"x": pos[0], "y": pos[1]}}


def elite(t_s, killer, pos, team=100, assists=()):
    return {"type": "ELITE_MONSTER_KILL", "timestamp": int(t_s * 1000), "killerId": killer, "killerTeamId": team,
            "assistingParticipantIds": list(assists), "monsterType": "DRAGON", "monsterSubType": "FIRE_DRAGON",
            "position": {"x": pos[0], "y": pos[1]}}


def test_only_kills_with_the_player_are_anchors():
    tl = make_timeline([kill(300, 1, 6), kill(400, 2, 7), kill(500, 8, 3, assists=[1])])
    an = fights.anchors(make_match(), tl, 1)
    assert [a["t_s"] for a in an] == [300.0, 500.0], an


def test_kills_within_15_s_merge_into_one_fight():
    tl = make_timeline([kill(100, 1, 6), kill(112, 7, 1), kill(150, 1, 8)])
    fw = fights.fight_windows(make_match(), tl, 1)
    assert [len(f["anchors"]) for f in fw] == [2, 1], fw


def test_a_gap_of_more_than_15_s_splits():
    tl = make_timeline([kill(100, 1, 6), kill(116, 1, 7)])
    assert len(fights.fight_windows(make_match(), tl, 1)) == 2


def test_window_is_20_s_before_and_5_s_after_and_clipped_to_the_game():
    tl = make_timeline([kill(10, 1, 6), kill(600, 1, 7), kill(1798, 1, 8)])
    fw = fights.fight_windows(make_match(duration=1800), tl, 1)
    assert (fw[0]["start_s"], fw[0]["end_s"]) == (0.0, 15.0)
    assert (fw[1]["start_s"], fw[1]["end_s"]) == (580.0, 605.0)
    assert (fw[2]["start_s"], fw[2]["end_s"]) == (1778.0, 1800.0)


def test_objective_counts_only_when_the_player_took_part_or_was_near():
    near = elite(300, 2, (2000, 1500))           # player 1 is at about (1500, 1000) at 300 s
    far = elite(900, 2, (12000, 12000))
    took_part = elite(1500, 1, (12000, 12000))
    an = fights.anchors(make_match(), make_timeline([near, far, took_part]), 1)
    assert [a["t_s"] for a in an] == [300.0, 1500.0], an
    assert an[0]["type"] == "objective" and an[0]["monster"] == "FIRE_DRAGON"


def test_anchors_use_champion_names_and_executed():
    an = fights.anchors(make_match(), make_timeline([kill(300, 0, 1, assists=[6, 7])]), 1)
    assert (an[0]["killer"], an[0]["victim"], an[0]["assists"]) == ("executed", "Lux", ["Caitlyn", "Vex"])


def test_fight_file_has_ids_patch_roster_and_no_identifiers():
    doc = fights.fight_file(make_match(), make_timeline([kill(100, 1, 6), kill(400, 1, 7)]), 1)
    assert [f["fight_id"] for f in doc["fights"]] == ["EUN1_1_F01", "EUN1_1_F02"]
    assert doc["patch"] == "16.21" and doc["duration_s"] == 1800
    assert doc["roster"] == {"player": "Lux", "player_team": "100", "teams": {"100": CHAMPS[:5], "200": CHAMPS[5:]}}
    assert "puuid" not in str(doc)


def test_position_is_interpolated_between_minutes():
    x, y = fights.position_at(make_timeline([]), 1, 90000)   # halfway between x=1100 (min 1) and x=1200 (min 2)
    assert abs(x - 1150) < 1e-6 and y == 1000


if __name__ == "__main__":
    testkit.run(globals())
