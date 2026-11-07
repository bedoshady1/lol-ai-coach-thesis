"""Fight rules: turn one fight's facts (fightfacts.py) into numbered findings for the LLM.

Each rule is a condition on the facts plus a text whose numbers are {field} placeholders (no literal digits: checked in
make_fight_brief). kind = "cause" (a possible factor against the player's side), "help" (a possible factor for it) or
"ctx" (neutral context). Thresholds live in fightfacts.PARAMS and are PROPOSED, not findings; whether a rule says anything
true about winning is checked separately (validate_fight_rules.py) and is only an association.

"outnumbered" and "unspent" are always "ctx" (owner decision on OQ-24, 2026-11-07): in the 2,000-match check
(research/fight_rule_validity_2026-11-07.md) both moved AGAINST a "possible factor against your side" label, so they are shown as neutral facts.

Findings are numbered in a FIXED theme order (THEMES), never by score, so the id does not tell the model which finding the
rules consider most important. The score stays in the brief for the judgement check (fightnote.agrees) and is never printed.
"""
import re
import coach

THEMES = ["tally", "outnumbered", "first_kill", "died_alone", "absent", "gold", "level", "vision", "unspent", "objective"]
OUTCOME_WORDS = {"won": "your side got more kills", "lost": "the enemy got more kills", "even": "the kill count was even"}


def rules(f):
    """Returns [{'theme', 'kind', 'score', 'text'}] for the facts of one fight (empty when the window has no kills and no objective)."""
    X, P = f["fight"], f["params"]
    out = []

    def add(theme, kind, score, text):
        out.append({"theme": theme, "kind": kind, "score": score, "text": text})

    if X["has_kills"]:
        add("tally", "ctx", 1, "Kills in this fight: {fight.team_kills} for your side and {fight.enemy_kills} for the enemy. "
            "Your kills, assists and deaths in it: {fight.my_kills}, {fight.my_assists} and {fight.my_deaths}.")
        diff = X["side_them"] - X["side_us"]
        if diff != 0:
            add("outnumbered", "ctx", 5 + 2 * abs(diff),
                "When the first kill happened, your side had {fight.side_us} and the enemy side had {fight.side_them} champions within {params.r_near} map units "
                "of where the fight took place (positions are interpolated between minute snapshots, so this is approximate).")
        if X["first_kill_enemy"]:
            add("first_kill", "cause", 4, "The enemy team got the first kill of this fight, at minute {fight.first_kill_min}.")
        else:
            add("first_kill", "help", 4, "Your team got the first kill of this fight, at minute {fight.first_kill_min}.")
        if X["died"] and X.get("allies_near_death") == 0:
            add("died_alone", "cause", 8, "Counted from the fight's first kill, you died at second {fight.death_after_s}, with no teammate within {params.r_near} map units "
                "(your death position is exact; your teammates' positions are interpolated between minute snapshots).")
        if not X["involved"] and X.get("me_dist") is not None and X["me_dist"] > P["r_near"]:
            add("absent", "cause", 6, "You were {fight.me_dist} map units from the centre of this fight when it began and took no part in it (interpolated position).")
        if abs(X["team_gold_diff"]) >= P["gold_gap"]:
            side = "behind" if X["team_gold_diff"] < 0 else "ahead"
            add("gold", "cause" if side == "behind" else "help", 3 + abs(X["team_gold_diff"]) / 1000,
                "Just before the fight (minute snapshot) your team was {fight.team_gold_diff|abs} gold " + side + ".")
        if "level_gap" in X and abs(X["level_gap"]) >= P["level_gap"]:
            add("level", "cause" if X["level_gap"] > 0 else "help", 5 + abs(X["level_gap"]),
                "Champions near the fight at the last minute snapshot: your side averaged level {fight.ally_avg_level}, the enemy side {fight.enemy_avg_level}.")
        wd = X["wards_enemy_before"] - X["wards_team_before"]
        if abs(wd) >= P["ward_gap"]:
            add("vision", "cause" if wd > 0 else "help", 3,
                "In the {params.ward_window_s} seconds before the first kill, wards placed: {fight.wards_team_before} by your team and {fight.wards_enemy_before} by the enemy team.")
        if X["my_unspent_gold"] >= P["unspent_gold"]:
            add("unspent", "ctx", 4, "You were carrying {fight.my_unspent_gold} unspent gold into this fight (as of the last minute snapshot).")
    if X["objective_name"]:
        who = "Your team took" if X["objective_mine"] else "The enemy team took"
        add("objective", "ctx", 5, who + " the {fight.objective_name} during this window.")
    return sorted(out, key=lambda r: THEMES.index(r["theme"]))


def make_fight_brief(facts, vocab):
    """The brief the LLM sees: a context line plus numbered findings. Returns None for a window without kills (nothing to explain)."""
    X = facts["fight"]
    if not X["has_kills"]:
        return None
    me = vocab.display(facts["match"]["champion"])
    context = (f"A fight starting at minute {X['first_kill_min']:g} (a group of kills close in time and place); you played {me}. "
               f"By kills, {OUTCOME_WORDS[X['outcome']]}.")
    items = []
    for n, r in enumerate(rules(facts), start=1):
        stray = re.sub(r"\{[^}]*\}", "", r["text"])
        assert not re.search(r"\d", stray), f"literal number in template: {r['text']}"
        text, nums = coach.plain(r["text"], facts)
        text = vocab.display(text)
        items.append({"id": f"F{n}", "kind": r["kind"], "theme": r["theme"], "score": round(r["score"], 2), "text": text,
                      "numbers": sorted(set(nums)), "names": sorted(vocab.find(text))})
    return {"context": context, "outcome": X["outcome"], "ctx_numbers": sorted({float(X["first_kill_min"]), float(round(X["first_kill_min"]))}),
            "ctx_names": [me], "items": items}


LABELS = {"ctx": "context", "cause": "possible factor against your side", "help": "possible factor for your side"}


def fight_brief_text(brief):
    lines = ["FIGHT: " + brief["context"], "", "FINDINGS:"]
    lines += [f"  {i['id']} [{LABELS[i['kind']]}]: {i['text']}" for i in brief["items"]]
    return "\n".join(lines)
