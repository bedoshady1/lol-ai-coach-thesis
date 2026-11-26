"""Fight analysis for ONE match page (spec docs/superpowers/specs/2026-11-17-match-page-report-and-fights-design.md).

fight_cards() runs the existing chain for every fight of one player in one match:
  fights.fight_windows -> fightfacts2.fight_facts2 -> fightsheet.build_sheet -> fightnote4.generate_note4 (the model + the gate)
and returns plain data for the page. It adds no rules and no checks of its own; every piece of model text is HTML-escaped here so the page can insert it as is.
No network and no HTTP in this module: the chat function is a parameter (the app passes llm.chat, the tests pass a fake).
"""
import html, pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import fights, fightfacts2, fightnote4, fightsheet, llm

CAP = 12
VERDICT_LABEL = {k: k.replace("_", " ") for k in fightnote4.VERDICTS}
OUTCOME_ORDER = ("won", "lost", "even")
PLAYER_CARDS = 5                                  # PROPOSED (owner-approved starting point): how many full fight cards the player view shows
SHAPE_POINTS = {"team fight": 2, "small fight": 1}   # a duel or an unknown shape scores 0


def rank_fight(shape, outcome, involved, died):
    """Score of a fight for the player view (PROPOSED, our choice, not a finding). None = not eligible: the player took no part, or the outcome was even."""
    if not involved or outcome == "even":
        return None
    return SHAPE_POINTS.get(shape, 0) + (2 if died else 0) + (1 if outcome == "lost" else 0)


def best_moment_score(c):
    """How good a fight was for the player (PROPOSED, our choice): only won fights the player took part in with at least one kill or assist;
    kills count double, surviving adds 2. The review rank above is about what to LEARN from (it rewards deaths and losses), so it cannot pick this."""
    if not c.get("note") or not c.get("involved") or c.get("outcome") != "won":
        return None
    k, a = c.get("my_kills") or 0, c.get("my_assists") or 0
    if k + a == 0:
        return None
    return 2 * k + a + (0 if c.get("died") else 2)


def best_moment(cards):
    """The card of the player's best fight (highest score, ties to the earlier minute), or None."""
    scored = [(best_moment_score(c), c) for c in cards]
    scored = [(s, c) for s, c in scored if s is not None]
    return max(scored, key=lambda sc: (sc[0], -sc[1]["minute"]))[1] if scored else None


def player_ids(cards, limit=PLAYER_CARDS):
    """Ids of the cards the player view shows in full: the best moment first (so the Top 3 can point at it), then the highest review ranks
    (ties go to the earlier minute) up to `limit`, returned in game order. Only cards (the fights that got a note slot) are ranked; fights
    beyond the generation cap never get here."""
    best = best_moment(cards)
    keep = {best["fight_id"]} if best else set()
    for c in sorted((c for c in cards if c.get("rank") is not None), key=lambda c: (-c["rank"], c["minute"])):
        if len(keep) >= limit:
            break
        keep.add(c["fight_id"])
    return [c["fight_id"] for c in cards if c["fight_id"] in keep]


def top3(entry):
    """The three lines above the coach report (spec section 4). Each line is chosen from text that already passed its gate; nothing is generated here.
    A line with no source is left out. `target` is a fight id or "coach" (the page scrolls to the visible coach report)."""
    F = entry.get("fights") or {}
    shown = set(F.get("player_ids") or [])
    ranked = sorted((c for c in F.get("cards", []) if c.get("note") and c.get("rank") is not None and c["fight_id"] in shown), key=lambda c: (-c["rank"], c["minute"]))
    L = (entry.get("llm") or {}).get("report")
    rep = entry.get("report") or {}
    out = []
    won = best_moment([c for c in F.get("cards", []) if c["fight_id"] in shown])
    if won:
        kills = won.get("my_kills") or 0
        out.append({"label": "Best moment", "html": won["note"]["headline"], "from": f"Fight at minute {won['minute']}" + (f", {kills} kills" if kills >= 2 else ""), "target": won["fight_id"]})
    else:
        text = (L["went_well"][0] if L and L.get("went_well") else None) or ((rep.get("good") or [None])[0])
        if text:
            out.append({"label": "Best moment", "html": text, "from": "Coach report", "target": "coach"})
    if L and L.get("work_on"):
        w = L["work_on"][0]
        out.append({"label": "Biggest lesson", "html": f"<b>{w['title']}</b> {w['html']}", "from": "Coach report", "target": "coach"})
    elif rep.get("tips"):
        t = rep["tips"][0]
        out.append({"label": "Biggest lesson", "html": f"<b>{t['title']}</b> {t['body']}", "from": "Coach report", "target": "coach"})
    lost = next((c for c in ranked if c["outcome"] == "lost" and c["note"].get("advice")), None)
    if lost:
        out.append({"label": "Try next game", "html": lost["note"]["advice"][0], "from": f"Fight at minute {lost['minute']}", "target": lost["fight_id"]})
    return out


def _e(text):
    return html.escape(text if isinstance(text, str) else "")


def _shape(took_part):
    n_us, n_them = len(took_part["us"]), len(took_part["them"])
    if not (n_us or n_them):
        return "fight"
    if n_us == 1 and n_them == 1:
        return "duel"
    return "small fight" if max(n_us, n_them) <= 3 else "team fight"


def _note_view(note):
    """The accepted note with every string escaped. Refs are kept as ids (the page links them to the facts)."""
    return {"headline": _e(note["headline"]),
            "factors": [{"refs": [r for r in f["refs"] if isinstance(r, str)], "text": _e(f["text"])} for f in note["factors"]],
            "verdict": note["verdict"], "verdict_label": VERDICT_LABEL.get(note["verdict"], note["verdict"]),
            "read": _e(note["read"]), "advice": [_e(a) for a in note["advice"]], "check": [_e(c) for c in note["check"]],
            "encouragement": _e(note["encouragement"])}


def _facts_view(sheet):
    return [{"id": i["id"], "kind": i["kind"], "label": fightsheet.LABELS[i["kind"]], "text": _e(i["text"])} for i in sheet["items"]]


def _vlm_ctx(match, pid, w, facts):
    """What the VLM check needs from the data (plain values, nothing escaped; the app keeps it server-side). Position claims are only made for a death,
    because only the position of a death is exact in the data."""
    F, death = facts["fight"], facts.get("death")
    died = bool(F["died"] and death)
    ros = fights.roster(match, pid)
    names = fightfacts2.default_spell_names()
    return {"fight_id": w["fight_id"], "window": {"start_s": w["start_s"], "end_s": w["end_s"]}, "died": died,
            "key_kind": "death" if died else "first_kill", "t_key": death["t_s"] if died else F["first_kill_s"],
            "allies_near": death.get("allies_near") if died else None, "zone_where": (death.get("zone") or {}).get("where") if died else None,
            "took_part": list(F["took_part"]["us"]) + list(F["took_part"]["them"]), "player": ros["player"], "player_team": ros["player_team"], "teams": ros["teams"],
            "questions": [], "first_kill_s": F["first_kill_s"], "death_pos": list(death["pos"]) if died and death.get("pos") else None,
            "pids": {p["championName"]: p["participantId"] for p in match["info"]["participants"]},
            "spells": {str(p["participantId"]): [names.get(p.get("summoner1Id"), "spell 1"), names.get(p.get("summoner2Id"), "spell 2")] for p in match["info"]["participants"]}}


def participant_id(match, puuid):
    return next(p["participantId"] for p in match["info"]["participants"] if p["puuid"] == puuid)


def fight_cards(match, timeline, puuid, items_db, vocab, fight_model, *, chat=llm.chat, cap=CAP, retries=2, seed=7, stage=None, clip_exists=None, spell_names=None):
    """{"model", "counts": {outcome: n, verdicts: {...}}, "cards": [...], "extra": [...], "unreachable": bool}.
    fight_model None -> no notes (facts only). clip_exists(fight_id) -> bool decides whether a card gets a clip path (default: never)."""
    pid = participant_id(match, puuid)
    spell_names = spell_names if spell_names is not None else fightfacts2.default_spell_names()
    kept, spans = [], []
    for w in fights.fight_windows(match, timeline, pid):
        facts = fightfacts2.fight_facts2(match, timeline, pid, w, items_db, spell_names=spell_names)
        if not fightfacts2.keep_fight(facts):
            continue
        F = facts["fight"]
        first, last = F["first_kill_s"], F["last_kill_s"]
        if any(a <= first and last <= b for a, b in spans):   # an objective window whose look-back finds only kills an earlier window already covers would repeat that fight (seen 2026-11-17: F04 and F05 of EUN1_4019803525)
            continue
        spans.append((first, last))
        sheet = fightsheet.build_sheet(facts, vocab)
        if sheet is not None:
            kept.append((w, facts, sheet))
    cards, extra, unreachable = [], [], False
    todo = min(len(kept), cap)
    for n, (w, facts, sheet) in enumerate(kept, start=1):
        F = facts["fight"]
        shape = _shape(F["took_part"])
        base = {"fight_id": w["fight_id"], "minute": round(F["first_kill_s"] / 60, 1), "outcome": sheet["outcome"], "shape": shape,
                "context": _e(sheet["context"]), "involved": bool(F["involved"]), "died": bool(F["died"]), "my_kills": int(F["my_kills"]), "my_assists": int(F["my_assists"]),
                "rank": rank_fight(shape, sheet["outcome"], bool(F["involved"]), bool(F["died"]))}
        if n > cap:
            extra.append(base)
            continue
        card = dict(base, facts=_facts_view(sheet), hints=list(sheet["hints"]), note=None, reason=None, attempts=[], clip=None,
                    window={"start_s": round(w["start_s"], 1), "end_s": round(w["end_s"], 1)}, vlm_ctx=_vlm_ctx(match, pid, w, facts))
        got = clip_exists(w["fight_id"]) if clip_exists else None
        if got:
            card["clip"] = f"/clips/{got if isinstance(got, str) else w['fight_id'] + '.webm'}"
        if fight_model is None:
            card["reason"] = "no_model"
        elif unreachable:
            card["reason"] = "unreachable"
        else:
            if stage:
                stage(f"Writing fight notes ({n} of {todo})")
            try:
                res = fightnote4.generate_note4(sheet, vocab, fight_model, retries=retries, seed=seed + n, chat=chat)
            except OSError:
                unreachable, card["reason"] = True, "unreachable"
            else:
                card["attempts"] = [{"ok": a["gate"]["ok"], "problems": len(a["gate"]["violations"]), "seconds": a["stats"].get("seconds")} for a in res["attempts"]]
                if res["report"] and not res["fallback"]:
                    card["note"] = _note_view(res["report"])
                    card["vlm_ctx"]["questions"] = [c for c in res["report"]["check"] if isinstance(c, str)]
                else:
                    card["reason"] = "rejected"
        cards.append(card)
    verdicts = {}
    for c in cards:
        if c["note"]:
            verdicts[c["note"]["verdict_label"]] = verdicts.get(c["note"]["verdict_label"], 0) + 1
    counts = {o: sum(1 for x in cards + extra if x["outcome"] == o) for o in OUTCOME_ORDER}
    counts["verdicts"] = verdicts
    return {"model": fight_model, "counts": counts, "cards": cards, "extra": extra, "unreachable": unreachable, "player_ids": player_ids(cards)}
