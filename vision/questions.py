"""Closed questions for the vision models (EXECUTION_VLM_PLAN.md Section 4). Every question allows cant_tell.

Each function returns {"group", "system", "user", "schema", "images"}; vlm.ask() sends it to any of the models.
"""
import config

YN = {"type": "string", "enum": ["yes", "no", "cant_tell"]}
POS_ANSWERS = [c for c in config.POS_CATEGORIES if c != "other"]
POS_HELP = {"ahead_of_team": "further forward towards the enemies than all of its allies",
            "alone": "no allied champion near it",
            "in_range_of_several": "within reach of three or more enemy champions",
            "unwarded_bush_or_fog": "walking into a bush or a dark (fogged) area without vision",
            "cut_off": "enemies stand between it and its team or its escape path"}
SYSTEM = ("You look at frames from a League of Legends replay. The camera follows one champion, called 'your champion'. "
          "Answer only from what is visible in the frames. If something is not clearly visible, answer cant_tell. "
          "Do not guess from game knowledge. Reply with JSON only.")


def all_names(roster):
    return roster["teams"]["100"] + roster["teams"]["200"]


def enemies(roster):
    return roster["teams"]["200" if roster["player_team"] == "100" else "100"]


def roster_text(roster, colours):
    parts = [f"Your champion: {roster['player']} ({colours[roster['player_team']]} team)."]
    for t in ("100", "200"):
        parts.append(f"{colours[t].capitalize()} team: {', '.join(roster['teams'][t])}.")
    return " ".join(parts)


def frames_text(times):
    return " ".join(f"Frame {i + 1} is at {t:.2f} s." for i, t in enumerate(times))


def _q(group, user, schema, images):
    return {"group": group, "system": SYSTEM, "user": user, "schema": schema, "images": list(images)}


def group_a(roster, colours, images, times):
    names = all_names(roster)
    schema = {"type": "object", "required": ["fight_happening", "deaths"], "properties": {
        "fight_happening": YN,
        "deaths": {"type": "array", "items": {"type": "object", "required": ["victim", "killer", "frame"], "properties": {
            "victim": {"type": "string", "enum": names + ["cant_tell"]},
            "killer": {"type": "string", "enum": names + ["minion_or_tower", "cant_tell"]},
            "frame": {"type": "integer", "minimum": 1, "maximum": len(images)}}}}}}
    user = (f"{roster_text(roster, colours)} {frames_text(times)}\n"
            "Question 1 (fight_happening): are champions of both teams fighting each other in these frames "
            "(abilities or attacks on each other)?\n"
            "Question 2 (deaths): does any champion die in these frames? For each death give the champion that died, "
            "the champion that got the kill, and the first frame where the death is visible. Use only the names listed above. "
            "If no one dies, give an empty list.")
    return _q("A", user, schema, images)


def group_b(roster, colours, key, cast_frame, images, times):
    schema = {"type": "object", "required": ["aimed_at_enemy_champion", "hit_enemy_champion"],
              "properties": {"aimed_at_enemy_champion": YN, "hit_enemy_champion": YN}}
    user = (f"{roster_text(roster, colours)} {frames_text(times)}\n"
            f"Your champion casts its {key} ability at frame {cast_frame}.\n"
            "Question 1 (aimed_at_enemy_champion): was this ability aimed at an enemy champion "
            "(not at minions, monsters or walls, and not used only to move)?\n"
            "Question 2 (hit_enemy_champion): did it hit an enemy champion?")
    return _q("B", user, schema, images)


def group_c(roster, colours, hit_frame, images, times):
    schema = {"type": "object", "required": ["hit_by_enemy_ability", "visible_before_hit", "could_have_moved_out", "caster"],
              "properties": {"hit_by_enemy_ability": YN, "visible_before_hit": YN, "could_have_moved_out": YN,
                             "caster": {"type": "string", "enum": enemies(roster) + ["cant_tell"]}}}
    user = (f"{roster_text(roster, colours)} {frames_text(times)}\n"
            f"Your champion loses health at frame {hit_frame}.\n"
            "Question 1 (hit_by_enemy_ability): was it hit by an enemy champion's ability (not a basic attack, minion or tower)?\n"
            "Question 2 (visible_before_hit): was that ability visible coming towards your champion before it hit "
            "(for example a projectile or a marked area on the ground)?\n"
            "Question 3 (could_have_moved_out): could your champion have moved out of it in time?\n"
            "Question 4 (caster): which enemy champion cast it?")
    return _q("C", user, schema, images)


def group_d(roster, colours, first_image, minimap_image, first="screen"):
    schema = {"type": "object", "required": ["assessment", "problems"], "properties": {
        "assessment": {"type": "string", "enum": ["fine", "problem", "cant_tell"]},
        "problems": {"type": "array", "items": {"type": "string", "enum": POS_ANSWERS}}}}
    what = "the game screen" if first == "screen" else "the bottom HUD strip"
    options = " ".join(f"{k}: {v}." for k, v in POS_HELP.items())
    user = (f"{roster_text(roster, colours)}\nThe first image is {what}; the second image is the minimap.\n"
            f"Is your champion badly positioned at this moment? Options: {options}\n"
            "Answer assessment = fine if none apply, problem with the list of options that apply, or cant_tell.")
    return _q("D", user, schema, [first_image, minimap_image])


def cast_finding(roster, colours, images, times):
    """Used only when G2 failed (casts_from = 'vlm'): the model finds the casts itself (approach A for that part)."""
    schema = {"type": "object", "required": ["casts"], "properties": {"casts": {"type": "array", "items": {
        "type": "object", "required": ["key", "frame"], "properties": {
            "key": {"type": "string", "enum": config.ABILITY_KEYS},
            "frame": {"type": "integer", "minimum": 1, "maximum": len(images)}}}}}}
    user = (f"{roster_text(roster, colours)} {frames_text(times)}\n"
            "Which of your champion's abilities (Q, W, E, R) does it cast in these frames? For each cast give the key and "
            "the first frame where it is visible. If you cannot tell, give an empty list.")
    return _q("cast_finding", user, schema, images)
