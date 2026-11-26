"""Build demo/index.html: one coaching report per match, selected by rules from each match's own data.

Insight engine: every rule has a CONDITION on the facts and a TEMPLATE whose numbers are {field} placeholders.
A rule only fires if its condition holds in that match, so nothing is tuned per match. The build fails if a
template contains a literal digit or a placeholder that does not resolve (a minimal grounding gate).
In the thesis pipeline an LLM would rephrase the selected facts; here the wording is templated, so the page shows
what is *selected and measured*, not LLM prose quality."""
import json, re, html, pathlib
from analyze import analyze, load
from items import load_items
import baseline_lookup, itemadvice, itemrows, lessons, lessonrows, rankbands

HERE = pathlib.Path(__file__).parent
RAW = HERE.parent / "probe_output" / "raw"

ORD = {1: "highest", 2: "second-highest", 3: "third-highest", 4: "fourth-highest", 5: "fifth-highest"}


def get(facts, path):
    cur = facts
    for part in path.split("."):
        cur = cur[int(part)] if isinstance(cur, list) else cur[part]
    return cur


def fmt(v, f):
    if isinstance(v, str):
        return v
    if f == "abs":
        v = abs(v)
    if f == "ord":
        return ORD[v]
    if isinstance(v, float) and v != int(v):
        return str(v)
    return f"{int(v):,}"


def fill(tpl, facts, used):
    stray = re.sub(r"\{[^}]*\}", "", tpl)
    assert not re.search(r"\d", stray), f"literal number in template: {tpl}"

    def sub(m):
        path, _, f = m.group(1).partition("|")
        v = get(facts, path)
        used.append(path)
        return f'<span class="num" tabindex="0" data-src="{html.escape(path)}">{html.escape(fmt(v, f))}</span>'
    return re.sub(r"\{([^}]+)\}", sub, tpl)


def rules(f):
    S, P, T, L, M, PA = f["summary"], f["player"], f["team"], f["lane"], f["match"], f["params"]
    supp = P["role"] == "UTILITY"
    out = []

    def add(kind, theme, score, text, title=None):
        out.append({"kind": kind, "theme": theme, "score": score, "title": title, "text": text})

    # ---------------- strengths (what went well) ----------------
    if not supp and S["damage_rank_team"] <= 2:
        add("good", "damage", 12 - 3 * S["damage_rank_team"], "You dealt the {summary.damage_rank_team|ord} damage on your team ({player.damage_to_champs} to champions, {summary.damage_share_pct}% of the team total).")
    if S["kill_participation_pct"] >= 50:
        add("good", "kp", S["kill_participation_pct"] / 10, "You were part of {summary.kill_participation_pct}% of your team's kills ({player.kills} kills and {player.assists} assists).")
    if S["fights_total"] >= 3 and S["fights_involved"] / S["fights_total"] >= 0.6:
        extra = ", and you survived {summary.fights_survived} of them" if S["fights_survived"] > 0 else ""
        add("good", "fights", 10 + S["fights_involved"] / S["fights_total"], "You were involved in {summary.fights_involved} of your team's {summary.fights_total} team fights" + extra + ".")
    if S["vision_rank_team"] == 1:
        add("good", "vision", 11, "Your vision score of {player.vision_score} was the highest on your team: {player.wards_placed} wards placed and {player.wards_killed} enemy wards destroyed.")
    if supp and P["heals_on_teammates"] + P["shields_on_teammates"] > 0:
        add("good", "support", 9, "You healed your teammates for {player.heals_on_teammates} and shielded {player.shields_on_teammates} damage.")
    if S["deaths_rank_fewest"] <= 2 and P["deaths"] < S["mates_avg_deaths"]:
        add("good", "deaths", 9, "You died {player.deaths} times, fewer than your teammates' average of {summary.mates_avg_deaths}.")
    B = f.get("baseline")  # what is typical for this champion in this role, from Dataset v1 (baselines.py); None if the file is missing
    cs = B["cs10"] if B else None
    if not supp and cs and cs["pct_below"] >= 75:
        add("good", "cs", 7, "At minute {params.cp1} you had {lane.cs_at_10_me} CS, more than {baseline.cs10.pct_below}% of {baseline.scope} in our ranked sample (middle player: {baseline.cs10.median}); {lane_opponent.champion} had {lane.cs_at_10_opp}.")
    if M["won"] and S["max_deficit"]["gold"] >= 2000:
        add("good", "comeback", 13, "Your team was {summary.max_deficit.gold} gold behind at minute {summary.max_deficit.min} and still won the game.")
    if S["obj_mine_took_part"] >= 2:
        add("good", "objectives", 8, "You took part in {summary.obj_mine_took_part} of the {summary.obj_mine_total} objectives your team secured.")
    if S["isolation_rank_closest"] == 1:
        add("good", "closeness", 7, "You stayed closest to your teammates: on average {summary.isolation_avg_me} map units from your nearest ally at the minute snapshots, against {summary.isolation_avg_team} for your teammates.")
    if f["pings"].get("onMyWayPings", 0) >= 5:
        add("good", "pings", 3, "You sent {pings.onMyWayPings} on-my-way pings, a sign you were trying to join your team.")
    if sum(1 for o in out if o["kind"] == "good") < 3 and S["kill_participation_pct"] > 0:
        add("good", "kp", 1, "You were part of {summary.kill_participation_pct}% of your team's kills ({player.kills} kills and {player.assists} assists).")

    # ---------------- team context (measurable, never blame) ----------------
    add("ctx", "tally", 5, "Your team took {team.dragons_mine} dragons and {team.towers_mine} towers; the enemy team took {team.dragons_theirs} dragons, {team.barons_theirs} barons and {team.towers_theirs} towers. Kills: {team.kills} to {team.enemy_kills}.")
    if S["worst_window"]["gold_swing"] <= -2500:
        w = S["worst_window"]
        extra = " You were killed {summary.worst_window.my_deaths} times in that window." if w["my_deaths"] else ""
        add("ctx", "swing", abs(w["gold_swing"]) / 1000 + 3, "The biggest swing against your team came between minutes {summary.worst_window.start_min} and {summary.worst_window.end_min}: it lost {summary.worst_window.gold_swing|abs} gold of lead, with {summary.worst_window.enemy_kills} enemy kills to {summary.worst_window.team_kills} for your team." + extra)
    if M["won"] and S["best_window"]["gold_swing"] >= 2500:
        add("ctx", "best", S["best_window"]["gold_swing"] / 1000 + 2, "Your team's strongest stretch was minutes {summary.best_window.start_min} to {summary.best_window.end_min}: +{summary.best_window.gold_swing} gold, with {summary.best_window.team_kills} kills to {summary.best_window.enemy_kills}.")
    if S["fights_total"] >= 3:
        add("ctx", "fights", 6, "Your team won {summary.fights_team_won} and lost {summary.fights_team_lost} of its {summary.fights_total} team fights (a fight is a group of {params.fight_min_kills} or more kills close in time and place).")
    if abs(S["mates_avg_deaths"] - S["enemy_avg_deaths"]) >= 1.5:
        add("ctx", "deaths", 4, "Your teammates averaged {summary.mates_avg_deaths} deaths each; the enemy team averaged {summary.enemy_avg_deaths}.")
    if T["gold_diff_at_10"] <= 0 and T["gold_diff_at_15"] <= 0 and S["swing_10_15"] >= 1500:
        add("ctx", "early", S["swing_10_15"] / 1000 + 3, "At minute {params.cp1} your team was {team.gold_diff_at_10|abs} gold behind; by minute {params.cp2} it was {team.gold_diff_at_15|abs} behind.")

    # ---------------- advice (what to work on; self-focused) ----------------
    if not supp and cs and cs["pct_below"] <= 25:
        add("tip", "cs", (100 - cs["pct_below"]) / 10, "At minute {params.cp1} you had {lane.cs_at_10_me} CS. The middle player among {baseline.scope} in our ranked sample had {baseline.cs10.median}, and only {baseline.cs10.pct_below}% had fewer than you; {lane_opponent.champion} had {lane.cs_at_10_opp}. Make this your one lane number next game.", "Make your lane CS the number to track")
    if S["deaths_alone"] >= 2:
        add("tip", "alone", 12 + S["deaths_alone"], "{summary.deaths_alone} of your {summary.deaths_total} deaths happened with no teammate within {params.r_near} map units (positions are interpolated between minute snapshots, so this is approximate). Before moving up, check where your nearest ally is.", "Stay within reach of your team")
    if S["deaths_deep"] >= 2:
        add("tip", "deep", 11 + S["deaths_deep"], "{summary.deaths_deep} of your {summary.deaths_total} deaths were deep in the enemy half of the map (past {params.deep_pct}% of the way from your base to theirs).", "Watch how far forward you walk")
    if S["deaths_total"] >= 4 and S["deaths_outside_fights"] >= 4:
        add("tip", "picks", 8 + S["deaths_outside_fights"] / 2, "{summary.deaths_outside_fights} of your {summary.deaths_total} deaths were not part of a team fight (no group of {params.fight_min_kills} or more kills), so they were pick-offs or skirmishes. Start your replay review with those deaths.", "Look at the deaths outside team fights first")
    if S["bounty_given_total"] >= 1500:
        add("tip", "bounty", S["bounty_given_total"] / 150, "Your {summary.deaths_total} deaths gave the enemy team {summary.bounty_given_total} gold in kill bounties. Each death you avoid keeps that gold out of their hands.", "Every death hands the enemy gold")
    if S["obj_enemy_total"] >= 3 and S["obj_enemy_far"] >= 0.6 * S["obj_enemy_total"]:
        add("tip", "obj", min(2 * S["obj_enemy_far"], 10), "When {summary.obj_enemy_far} of the {summary.obj_enemy_total} enemy objectives fell, you were more than {params.r_near} map units away (approximate; objectives within {params.dead_window_s} seconds after one of your deaths are not counted). Decide before an objective timer whether you will contest it, trade for another objective, or accept the loss.", "Decide early about enemy objectives")
    if S["fights_absent"] >= 2:
        add("tip", "absent", 4 + 2 * S["fights_absent"], "You were away from {summary.fights_absent} of {summary.fights_total} team fights (more than {params.r_near} map units from the fight and not involved). Use the moments list below to see what pulled you away.", "Be there when the fight starts")
    if S["max_unspent_gold"] >= PA["unspent_gold"]:
        add("tip", "gold", 6, "At minute {summary.max_unspent_min} you were holding {summary.max_unspent_gold} unspent gold. Recalling to spend it turns that gold into item power for the next fight.", "Spend your gold")
    # ---------------- item build checks ----------------
    I = f["items"]; Me, Op, Cmp, Rs = I["me"], I["opp"], I["compare"], I["resist"]
    IA = f.get("itemadvice") or {}
    # Data-driven: each check compares the player with what is typical for the same champion in the same role in Dataset v1 (see baselines.py),
    # instead of a threshold we picked by hand. Firing needs the player to be in the worse quarter (tips) or better quarter (strengths) of that group.
    fi, c20, bt, rz = (B["first_item"], B["comp20"], B["boots"], B["resist"]) if B else (None, None, None, None)
    if fi and fi["pct_below"] >= 75:
        add("tip", "buildspeed", 4 + (fi["pct_below"] - 75) / 5 + (2 if c20 and c20["pct_below"] <= 25 else 0),
            "Your first completed item ({items.me.first_item_name}) came at minute {items.me.first_item_min}; the middle player among {baseline.scope} had theirs at minute {baseline.first_item.median}, and only {baseline.first_item.pct_above}% were later than you. "
            "By minute {params.cp1b} you had {items.me.completed_by_20} completed items to {lane_opponent.champion}'s {items.opp.completed_by_20}.", "Complete your first item sooner")
    elif fi and fi["pct_below"] <= 25:
        add("good", "buildspeed", 8, "Your first completed item ({items.me.first_item_name}) came at minute {items.me.first_item_min}, earlier than {baseline.first_item.pct_below}% of {baseline.scope} in our ranked sample (middle player: minute {baseline.first_item.median}).")
    if bt and bt["pct_below"] <= 20:
        add("good", "boots", 4, "You bought boots at minute {items.me.boots_min}, earlier than {baseline.boots.pct_below}% of {baseline.scope} in our ranked sample (middle player: minute {baseline.boots.median}).")
    if Me["boots_min"] is None and B and B["no_boots_pct"] <= 25:
        add("tip", "boots", 6, "You did not buy boots this game; only {baseline.no_boots_pct}% of {baseline.scope} in our ranked sample finished without them. Boots are cheap movement speed for every fight and rotation.", "Buy boots")
    elif bt and bt["pct_below"] >= 80:
        add("tip", "boots", 6, "Your first boots came at minute {items.me.boots_min}; the middle player among {baseline.scope} bought theirs at minute {baseline.boots.median}, and only {baseline.boots.pct_above}% were later than you. Boots are cheap movement speed for every fight.", "Buy boots earlier")
    if rz and Rs["dominant_share_pct"] >= I["params"]["resist_share"] and not IA.get("resist"):
        if rz["pct_below"] <= 25:
            add("tip", "resist", 12, "{items.resist.dominant_share_pct}% of the damage you took was {items.resist.dominant_label}. You ended with {items.resist.dominant_resist_name} {baseline.resist.value}; the middle player among {baseline.scope} ended with {baseline.resist.median}, and only {baseline.resist.pct_below}% had less than you. Your {items.resist.other_resist_name} was {items.resist.other_resist_end}.", "Match your resistances to the damage you take")
        elif rz["pct_below"] >= 70:
            add("good", "resist", 6, "{items.resist.dominant_share_pct}% of the damage you took was {items.resist.dominant_label}, and you ended with {items.resist.dominant_resist_name} {baseline.resist.value}, more than {baseline.resist.pct_below}% of {baseline.scope} in our ranked sample (middle player: {baseline.resist.median}).")
    # threshold = the 75th percentile of enemy top-healing over Dataset v1; in that data, damage dealers who owned an anti-heal item against such healing won slightly more often (research/rule_validity_2026-10-20.md; association only)
    if B and B["enemy_heal"]["pct_below"] >= 75 and not Me["final_has_grievous"] and P["heals_on_teammates"] + P["shields_on_teammates"] == 0 and not IA.get("sustain"):
        add("tip", "antiheal", 8, "{items.resist.enemy_top_heal_champion} healed for {items.resist.enemy_top_heal} over the game, more than {baseline.enemy_heal.pct_below}% of games in our ranked sample (middle game: {baseline.enemy_heal.median}), and none of your final items reduces healing (Grievous Wounds). Consider one when an enemy out-sustains your damage.", "Consider anti-heal")
    cw = B["control_wards"] if B else None
    if supp and cw and cw["pct_below"] <= 25:
        add("tip", "control", 7, "You placed {player.control_wards} control wards in a {match.duration_min}-minute game; the middle player among {baseline.scope} placed {baseline.control_wards.median}, and only {baseline.control_wards.pct_below}% placed fewer. Control wards reveal enemy wards and keep your team's vision safer.", "Place more control wards")
    out.extend(itemadvice.insights(f))
    out.extend(lessons.insights(f))  # brief section H: only when lessons were attached to the facts (build_entry with a known rank)
    return out


def pick(items, kind, k, distinct=True):
    chosen, themes = [], set()
    for it in sorted([i for i in items if i["kind"] == kind], key=lambda i: -i["score"]):
        if distinct and it["theme"] in themes:
            continue
        chosen.append(it)
        themes.add(it["theme"])
        if len(chosen) == k:
            break
    return chosen




ITEM_THEMES = ("buildspeed", "boots", "resist", "antiheal") + itemadvice.THEMES


def classify_items(insights):
    """Build-check rules get their own kind ("item") so louder rules never crowd them out; the original kind is kept as "sign"."""
    for i in insights:
        if i["theme"] in ITEM_THEMES and i["kind"] != "item":
            i["sign"], i["kind"] = i["kind"], "item"
    return insights


def build_entry(mid, match, timeline, puuid, items_db, ddver, rank_group=None, names=None):
    """One page entry (rule-based report + chart data) for a player in a match. Returns (entry, facts, insights).
    rank_group (e.g. 'GOLD', optional) switches on rank-band baselines and lessons from higher ranks; names = ddnames.Names (needed for lessons)."""
    f = analyze(match, timeline, puuid, items_db)
    f["params"]["cp1b"] = 20  # second build checkpoint (minute), shown in item text
    rankbands.set_rank(f, rank_group)
    if names is not None:
        itemadvice.attach(f, itemrows.row_for(match, timeline, items_db, names, f["player"]["champion"]))
    if rank_group and names is not None:
        row = lessonrows.row_for(match, timeline, items_db, names, f["player"]["champion"], rank_group)
        if row:
            lessons.attach(f, row, rank_group)
    try:
        f["baseline"] = baseline_lookup.context(f)
    except FileNotFoundError:  # laptop without baselines.json: the data-driven checks simply do not fire
        f["baseline"] = None
    f["items"]["data_dragon_version"] = ddver
    insights = classify_items(rules(f))
    used = []
    rep = {
        "build": [{"sign": i["sign"], "title": i["title"], "body": fill(i["text"], f, used)} for i in sorted(pick(insights, "item", 6), key=lambda i: (i["sign"] != "good", -i["score"]))],
        "good": [fill(i["text"], f, used) for i in pick(insights, "good", 3)],
        "ctx": [fill(i["text"], f, used) for i in pick(insights, "ctx", 3)],
        "tips": [{"title": i["title"], "body": fill(i["text"], f, used)} for i in pick(insights, "tip", 4)],
    }
    compact = {k: v for k, v in f.items() if k not in ("series", "moments")}
    chart = {"series": f["series"], "fights": f["fights"], "deaths": [{"min": d["min"]} for d in f["deaths"]],
             "objectives": [{"min": o["min"], "what": o["what"], "mine": o["mine"], "dist": o["my_dist"], "took_part": o["i_took_part"]} for o in f["objectives"]],
             "items": f["items"], "moments": f["moments"], "champ": f["player"]["champion"], "opp": f["lane_opponent"]["champion"], "role": f["player"]["role"]}
    meta = {"match": f["match"], "player": f["player"], "opp": f["lane_opponent"], "summary": f["summary"], "claims": len(used), "unique": len(set(used)), "params": f["params"],
            "fired": [{"kind": i["kind"], "theme": i["theme"], "score": round(i["score"], 1)} for i in insights]}
    return {"id": mid, "report": rep, "chart": chart, "meta": meta, "compact": json.dumps(compact, indent=1), "itemadvice": (f.get("itemadvice") or {}).get("rows", []), "itemadvice_checked": (f.get("itemadvice") or {}).get("checked", []), "itemadvice_view": (f.get("itemadvice") or {}).get("view")}, f, insights
