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
        base = {"fight_id": w["fight_id"], "minute": round(F["first_kill_s"] / 60, 1), "outcome": sheet["outcome"], "shape": _shape(F["took_part"]),
                "context": _e(sheet["context"])}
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
    return {"model": fight_model, "counts": counts, "cards": cards, "extra": extra, "unreachable": unreachable}
