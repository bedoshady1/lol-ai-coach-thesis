"""Tests for demo/matchpage.py: fight cards for one match page (synthetic world, fake chat, no model, no dataset)."""
import copy, pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import coach, fightfacts2, fightnote4, fightsheet, fights, fixture_fight as fx, matchpage, testkit

VOCAB = coach.Vocab({}, {c: c for c in fx.CHAMPS})
EV1 = [fx.levelup(500, 1, 3), fx.levelup(500, 6, 4), fx.item(300, 6, 3031), fx.kill(580, 6, 2), fx.kill(600, 6, 1, assists=[7], received=[(6, 220), (6, 77)], dealt=[(6, 74)])]
EV2 = [fx.kill(1300, 7, 2), fx.kill(1310, 6, 1, assists=[7])]
EV3 = [fx.kill(1900, 8, 2), fx.kill(1905, 6, 1, assists=[7])]
GOLD = {"total_gold": {1: 1245, 2: 1245, 6: 1418, 7: 1418, 8: 1418}}
PUUID = "puuid-1"


def world(events):
    match, tl = fx.make_world(events=events, **GOLD)
    for p in match["info"]["participants"]:
        p["puuid"] = f"puuid-{p['participantId']}"
    return match, tl


def sheets(match, tl):
    out = []
    for w in fights.fight_windows(match, tl, 1):
        f = fightfacts2.fight_facts2(match, tl, 1, w, fx.ITEMS, spell_names={})
        if fightfacts2.keep_fight(f):
            out.append(fightsheet.build_sheet(f, VOCAB))
    return out


def good_note(sheet):
    """A note that passes the real v4 gate for this sheet: two factors from the first two facts and the first verdict the gate accepts."""
    its = sheet["items"]
    for verdict in sorted(fightnote4.VERDICTS):
        n = {"headline": "Your side lost this fight, and the enemy took you down after your teammate had already fallen.",
             "factors": [{"refs": [its[0]["id"]], "text": its[0]["text"]}, {"refs": [its[1]["id"]], "text": its[1]["text"]}], "verdict": verdict,
             "read": "Fighting a lane opponent who may already be stronger could hand them a bigger lead, so farming and keeping the wave safe might have been the calmer plan.",
             "advice": ["You could have farmed under your turret and waited for your jungler before trading."], "check": ["Were you and the enemy both low on health before you committed?"],
             "encouragement": ""}
        if verdict == "good_fight":
            n["advice"] = []
        if fightnote4.check_note4(n, sheet, VOCAB)["ok"]:
            return n
    raise AssertionError("no verdict passes the gate for this sheet; adjust the test world")


def fake_chat_for(match, tl):
    notes = [good_note(s) for s in sheets(match, tl)]
    state = {"i": 0}

    def chat(model, system, user, schema, temperature=0.2, seed=7):
        # fight notes arrive in time order, one call each (the first attempt passes)
        n = notes[min(state["i"], len(notes) - 1)]
        state["i"] += 1
        return copy.deepcopy(n), "raw", {"seconds": 0.5}
    return chat


def run(events, **kw):
    match, tl = world(events)
    chat = kw.pop("chat", None) or fake_chat_for(match, tl)
    return matchpage.fight_cards(match, tl, PUUID, fx.ITEMS, VOCAB, kw.pop("model", "fake"), chat=chat, spell_names={}, **kw)


def test_a_card_has_the_note_the_facts_and_the_counts():
    r = run(EV1)
    assert len(r["cards"]) == 1 and r["extra"] == []
    c = r["cards"][0]
    assert c["note"] and c["reason"] is None and c["attempts"][0]["ok"]
    assert c["note"]["verdict_label"] == c["note"]["verdict"].replace("_", " ")
    assert c["facts"][0]["id"] == "F1" and c["facts"][0]["label"]
    assert all(ref in {f["id"] for f in c["facts"]} for f in c["note"]["factors"] for ref in f["refs"])
    assert c["minute"] == 9.7 and c["shape"] in ("duel", "small fight", "team fight") and c["fight_id"].endswith("_F01")
    assert r["counts"][c["outcome"]] == 1 and sum(r["counts"]["verdicts"].values()) == 1


def test_a_note_that_never_passes_gives_a_card_with_facts_and_no_note():
    r = run(EV1, chat=lambda *a, **k: ({}, "raw", {"seconds": 0.1}))
    c = r["cards"][0]
    assert c["note"] is None and c["reason"] == "rejected" and len(c["attempts"]) == 3 and not any(a["ok"] for a in c["attempts"])
    assert c["facts"] and r["counts"]["verdicts"] == {}


def test_without_a_model_the_cards_have_facts_only():
    r = run(EV1, model=None, chat=lambda *a, **k: (_ for _ in ()).throw(AssertionError("the model must not be called")))
    c = r["cards"][0]
    assert c["note"] is None and c["reason"] == "no_model" and c["facts"] and r["model"] is None


def test_fights_beyond_the_cap_are_listed_without_a_note():
    r = run(EV1 + EV2 + EV3, cap=2)
    assert [c["note"] is not None for c in r["cards"]] == [True, True]
    assert len(r["extra"]) == 1 and "note" not in r["extra"][0] and r["extra"][0]["minute"] > r["cards"][1]["minute"]
    assert sum(r["counts"][o] for o in matchpage.OUTCOME_ORDER) == 3


def test_a_card_carries_the_window_and_the_data_for_the_vlm_check():
    r = run(EV1)
    c = r["cards"][0]
    v = c["vlm_ctx"]
    assert c["window"]["end_s"] > c["window"]["start_s"] and v["fight_id"] == c["fight_id"]
    assert v["died"] and v["key_kind"] == "death" and v["t_key"] == 600.0 and isinstance(v["allies_near"], int) and isinstance(v["zone_where"], str)
    assert v["player"] == "Lux" and v["player_team"] == "100" and set(v["teams"]) == {"100", "200"} and "Lux" in v["took_part"]
    assert v["questions"] == ["Were you and the enemy both low on health before you committed?"]    # the note's own check questions, unescaped
    assert run(EV1, chat=lambda *a, **k: ({}, "raw", {"seconds": 0.1}))["cards"][0]["vlm_ctx"]["questions"] == []   # no note, no questions


def test_a_manual_clip_extension_is_used_for_the_clip_path():
    r = run(EV1, clip_exists=lambda fid: f"{fid}.mp4")
    assert r["cards"][0]["clip"].endswith(".mp4")


def test_an_objective_window_that_repeats_the_same_kills_is_not_a_second_fight():
    match, tl = world(EV1 + [fx.elite(640, 1, 100)])
    assert len(fights.fight_windows(match, tl, 1)) >= 2      # the objective is its own window...
    r = run(EV1 + [fx.elite(640, 1, 100)])
    assert len(r["cards"]) + len(r["extra"]) == 1             # ...but it describes the same kills, so it gets no card


def test_model_text_is_html_escaped():
    match, tl = world(EV1)
    note = good_note(sheets(match, tl)[0])
    note["headline"] = "Your side lost <b>this</b> fight, and the enemy took you down after your teammate had already fallen."
    r = run(EV1, chat=lambda *a, **k: (copy.deepcopy(note), "raw", {"seconds": 0.1}))
    c = r["cards"][0]
    if c["note"]:   # the gate may refuse the markup; if it accepts, nothing unescaped reaches the page
        assert "<b>" not in c["note"]["headline"] and "&lt;b&gt;" in c["note"]["headline"]
    assert all("<" not in f["text"] for f in c["facts"])


def test_the_clip_slot_follows_clip_exists():
    r = run(EV1, clip_exists=lambda fid: fid.endswith("_F01"))
    assert r["cards"][0]["clip"] == f"/clips/{r['cards'][0]['fight_id']}.webm"
    assert run(EV1)["cards"][0]["clip"] is None


def test_an_unreachable_model_stops_further_calls_and_marks_the_cards():
    calls = []

    def chat(*a, **k):
        calls.append(1)
        raise ConnectionRefusedError("ollama is down")
    r = run(EV1 + EV2, chat=chat)
    assert r["unreachable"] and len(calls) == 1
    assert [c["reason"] for c in r["cards"]] == ["unreachable", "unreachable"] and all(c["facts"] for c in r["cards"])


def test_stage_callback_reports_progress():
    seen = []
    run(EV1 + EV2, stage=seen.append)
    assert seen == ["Writing fight notes (1 of 2)", "Writing fight notes (2 of 2)"]


def test_rank_fight_follows_the_spec_formula():
    r = matchpage.rank_fight
    assert r("team fight", "lost", True, True) == 5      # 2 shape + 2 death + 1 lost
    assert r("team fight", "won", True, False) == 2
    assert r("small fight", "lost", True, False) == 2
    assert r("duel", "won", True, False) == 0
    assert r("team fight", "even", True, True) is None   # an even outcome is never a key fight
    assert r("team fight", "lost", False, False) is None  # the player took no part


def test_player_ids_takes_the_top_ranked_in_game_order():
    cards = [{"fight_id": f"F{i}", "minute": float(i), "rank": rk} for i, rk in enumerate([1, None, 4, 4, 0, 3, 2], start=1)]
    assert matchpage.player_ids(cards, limit=3) == ["F3", "F4", "F6"]            # ranks 4, 4, 3; shown in game order
    assert matchpage.player_ids(cards, limit=99) == ["F1", "F3", "F4", "F5", "F6", "F7"]   # F2 has no rank (not eligible)
    assert matchpage.player_ids([]) == []
    tie = [{"fight_id": "A", "minute": 9.0, "rank": 2}, {"fight_id": "B", "minute": 3.0, "rank": 2}]
    assert matchpage.player_ids(tie, limit=1) == ["B"]                             # ties go to the earlier minute


def test_cards_carry_involvement_and_rank():
    r = run(EV1)
    c = r["cards"][0]
    assert c["involved"] is True and c["died"] is True and isinstance(c["my_kills"], int) and isinstance(c["my_assists"], int)
    assert c["rank"] == matchpage.rank_fight(c["shape"], c["outcome"], True, True) and c["rank"] is not None
    assert r["player_ids"] == [c["fight_id"]]


def _c(fid, minute, outcome, rank, advice=("Try this.",), headline="H", kills=1, assists=0, died=False, involved=True):
    return {"fight_id": fid, "minute": minute, "outcome": outcome, "rank": rank, "note": {"headline": headline, "advice": list(advice)},
            "involved": involved, "my_kills": kills, "my_assists": assists, "died": died}


LLM = {"report": {"went_well": ["good <b>x</b>"], "work_on": [{"title": "T", "html": "body"}]}}
RULES = {"good": ["rule good"], "tips": [{"title": "RT", "body": "rule body"}]}


def test_top3_picks_from_the_visible_fights_and_the_report():
    cards = [_c("A", 3.0, "won", 3, headline="Won it"), _c("B", 6.0, "lost", 5, advice=("Do X.", "Do Y.")), _c("C", 9.0, "lost", 9)]
    e = {"fights": {"cards": cards, "player_ids": ["A", "B"]}, "llm": LLM, "report": RULES}
    t = matchpage.top3(e)
    assert [x["label"] for x in t] == ["Best moment", "Biggest lesson", "Try next game"]
    assert t[0]["html"] == "Won it" and t[0]["target"] == "A" and t[0]["from"] == "Fight at minute 3.0"
    assert t[1]["html"] == "<b>T</b> body" and t[1]["target"] == "coach"
    assert t[2]["html"] == "Do X." and t[2]["target"] == "B"       # C ranks higher but is not shown in the player view, so it is never chosen


def test_top3_falls_back_and_leaves_out_what_it_cannot_source():
    e = {"fights": {"cards": [_c("B", 6.0, "lost", 5)], "player_ids": ["B"]}, "llm": LLM, "report": RULES}
    t = matchpage.top3(e)
    assert [x["label"] for x in t] == ["Best moment", "Biggest lesson", "Try next game"] and t[0]["html"] == "good <b>x</b>" and t[0]["target"] == "coach"
    t = matchpage.top3({"report": RULES})                                  # no fights, no AI report: the rule-based text fills the first two lines
    assert [x["label"] for x in t] == ["Best moment", "Biggest lesson"] and t[0]["html"] == "rule good" and t[1]["html"] == "<b>RT</b> rule body"
    assert matchpage.top3({}) == [] and matchpage.top3({"report": {"good": [], "tips": []}}) == []
    noadvice = {"fights": {"cards": [_c("B", 6.0, "lost", 5, advice=())], "player_ids": ["B"]}}
    assert matchpage.top3(noadvice) == []                                  # a lost fight with no advice line gives no third line


def test_best_moment_is_the_fight_you_did_well_in_not_the_one_worth_reviewing():
    quadra = _c("Q", 11.3, "won", 2, headline="Four kills", kills=4)          # a won team fight, four kills, no death: low REVIEW rank
    death_win = _c("W", 7.7, "won", 4, headline="Won but died", kills=0, assists=2, died=True)
    lost = _c("L", 20.0, "lost", 5)
    cards = [death_win, quadra, lost]
    assert matchpage.best_moment_score(quadra) == 10 and matchpage.best_moment_score(death_win) == 2 and matchpage.best_moment_score(lost) is None
    assert matchpage.best_moment(cards)["fight_id"] == "Q"
    assert matchpage.player_ids(cards, limit=2) == ["W", "Q"] or matchpage.player_ids(cards, limit=2) == ["Q", "L"]   # the best moment always gets a slot
    assert "Q" in matchpage.player_ids(cards, limit=1) and matchpage.player_ids(cards, limit=1) == ["Q"]
    ids = matchpage.player_ids(cards)
    t = matchpage.top3({"fights": {"cards": cards, "player_ids": ids}})
    assert t[0]["label"] == "Best moment" and t[0]["html"] == "Four kills" and t[0]["target"] == "Q" and t[0]["from"] == "Fight at minute 11.3, 4 kills"


def test_a_won_fight_with_no_kill_or_assist_is_never_the_best_moment():
    assert matchpage.best_moment([_c("A", 3.0, "won", 3, kills=0, assists=0)]) is None
    assert matchpage.best_moment([_c("A", 3.0, "won", 3, involved=False)]) is None
    assert matchpage.best_moment([_c("A", 3.0, "even", None)]) is None


def test_top3_ignores_cards_without_a_note():
    c = _c("A", 3.0, "won", 3)
    c["note"] = None
    assert matchpage.top3({"fights": {"cards": [c], "player_ids": ["A"]}}) == []


testkit.run(globals())
