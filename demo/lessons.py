"""Lessons from higher ranks for ONE player (brief section H). Reads demo/rulebook/tables/v1/lessons.json (lessontable.py).

find(table, row, grp): the player's lesson row (lessonrows.rows) and rank group -> lessons, using the first group level with enough
games (exact matchup -> champion vs class -> champion in role; spec 3.4) in the table of the games above the player's rank. A lesson fires
when the table says winners and losers differ on a measure AND the player's game sits on the losers' side:
  numeric  the player's value is strictly closer to the losers' median than to the winners' median
  choice   the player's option is one the table lists on the losers' side (seen in the group, losers' share >= winners')
insights(f) turns f['lessons'] into rule-engine insights (kind 'lesson'); text says what winners at or above the player's rank usually did (own rank for Master+),
with the group and its size, and never that the behaviour caused the win. Thresholds: rankbands.PARAMS (PROPOSED)."""
import json, pathlib
import rankbands

HERE = pathlib.Path(__file__).parent
PATH = HERE / "rulebook" / "tables" / "v1" / "lessons.json"
ROLE_NAME = {"TOP": "top", "JUNGLE": "jungle", "MIDDLE": "mid", "BOTTOM": "bottom lane", "UTILITY": "support"}
MINUTE = 10
# numeric measure -> (label template; {m} is replaced by a placeholder for the minute 10, so the number is citable)
NUM_LABEL = {"cs10": "CS at minute {m}", "gold10": "gold at minute {m}", "deaths10": "deaths before minute {m}",
             "first_item_min": "first completed item minute", "boots_min": "first boots minute",
             "kp": "kill participation (in %)", "wards10": "wards placed per {m} minutes"}
CHOICE_LABEL = {"keystone": "keystone rune", "spells": "summoner spell pair", "first_item": "first completed item",
                "first_max": "first ability maxed", "boots": "boots choice"}
_table = None


def table():
    global _table
    if _table is None:
        _table = json.loads(PATH.read_text(encoding="utf-8")) if PATH.exists() else None
    return _table


def _level_group(tab_s, row):
    """(level, key, entry) of the first level whose group exists in the table (it is only stored when it has enough games)."""
    base = f"{row['champion']}|{row['role']}"
    keys = {1: f"{base}|{row['opp']}" if row.get("opp") else None, 2: f"{base}|@{row['opp_class']}" if row.get("opp_class") else None, 3: base}
    for level in (1, 2, 3):
        k = keys[level]
        if k and k in tab_s.get(str(level), {}):
            return level, k, tab_s[str(level)][k]
    return None


def scope_text(level, row, source, grp=None):
    rn = ROLE_NAME.get(row["role"], row["role"].lower())
    who = {1: f"{row['champion']} players in {rn} against {row['opp']}", 2: f"{row['champion']} players in {rn} against {row['opp_class']} champions",
           3: f"{row['champion']} players in {rn}"}[level]
    if grp is not None and source == grp:  # only Master+: its lessons come from Master+ games, the player's own group, so they are not "higher"
        return f"{who} in games at your own rank ({rankbands.GROUP_LABEL[source]} and above)"
    return f"{who} in games at {rankbands.GROUP_LABEL[source]} rank and above"


def find(tab, row, grp, p=None):
    """[lesson dict] sorted by score (largest first), or [] when the table, the group or the rank is unknown."""
    p = p or rankbands.PARAMS
    source = rankbands.lesson_source(grp)
    if tab is None or source is None or source not in tab["tables"]:
        return []
    hit = _level_group(tab["tables"][source], row)
    if hit is None:
        return []
    level, key, entry = hit
    scope, out, same = scope_text(level, row, source, grp), [], source == grp
    for m, d in entry["m"].items():
        you = row.get(m)
        if you is None or you == "":
            continue
        base = {"measure": m, "level": level, "scope": scope, "same_rank": same, "n_win": entry["nw"], "n_lose": entry["nl"], "minute": MINUTE}
        if "best" in d:
            if you in d["loser_side"]:
                out.append({**base, "kind": "choice", "label": CHOICE_LABEL[m], "best": d["best"], "win_share": d["win_share"],
                            "lose_share": d["lose_share"], "you": you, "score": (d["win_share"] - d["lose_share"]) / p["lesson_choice_pp"]})
        else:
            v = float(you)
            if abs(v - d["lose"]) < abs(v - d["win"]):
                out.append({**base, "kind": "numeric", "label": NUM_LABEL[m], "win": d["win"], "lose": d["lose"],
                            "you": round(v, 1), "score": abs(d["win"] - d["lose"]) / max(d["iqr"], 1e-9)})
    return sorted(out, key=lambda x: -x["score"])


def _num(v):
    return int(v) if float(v) == int(v) else v


def insights(f):
    """Insights of kind 'lesson' from f['lessons'] (missing or empty -> []). Numbers are {lessons.k.*} placeholders."""
    out = []
    for k, ls in enumerate(f.get("lessons") or []):
        for key in ("win", "lose", "you"):  # whole numbers are shown without a decimal point
            if isinstance(ls.get(key), float):
                ls[key] = _num(ls[key])
        L = f"lessons.{k}"
        head = f"Among {{{L}.scope}} ({{{L}.n_win}} wins, {{{L}.n_lose}} losses)"
        if ls["kind"] == "numeric":
            label = ls["label"].replace("{m}", f"{{{L}.minute}}")
            text = f"{head}, the winners' middle value for {label} was {{{L}.win}} and the losers' was {{{L}.lose}}; you had {{{L}.you}}."
        else:
            text = (f"{head}, {{{L}.best}} was the {ls['label']} in {{{L}.win_share}}% of wins and {{{L}.lose_share}}% of losses; "
                    f"you went with {{{L}.you}}.")
        out.append({"kind": "lesson", "theme": f"lesson_{ls['measure']}", "score": ls["score"], "title": None, "text": text,
                    "same_rank": bool(ls.get("same_rank"))})
    return out


def attach(f, row, grp, tab=None, p=None):
    """Store at most PARAMS['max_lessons'] lessons on the facts (f['lessons']) and return them."""
    p = p or rankbands.PARAMS
    f["lessons"] = find(tab if tab is not None else table(), row, grp, p)[: p["max_lessons"]]
    return f["lessons"]
