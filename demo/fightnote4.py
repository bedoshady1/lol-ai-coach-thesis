"""Fight note v4 (owner, 2026-11-12): the coach's read is an OPINION with a verdict, not a restatement of the facts.

Adds to fightnote2 (which keeps its schema and gate for the finished v2/v3 experiments):
- "verdict": one of a closed list, checked against the sheet (edge before the fight, whether the player died alone, whether the player was far away);
- "read": at most 55 words, at most one number, and at least three content words that are not in the sheet (a proxy for "goes beyond the facts"; thresholds PROPOSED);
- everything else is the fightnote2 gate: numbers/names/events/tone/hedge/direction, advice, check questions, encouragement.
- "advice" for a good_fight (owner, 2026-11-15, batch 1 items 1 and 9: "the could have done is useless since the fight was good and he won"):
  may be empty, and must not say what could have been done differently (no "could have" / "might have" / "should have"); a line on what is
  worth repeating ("You could repeat this by ...") is still allowed (items 7, 8 and 10, marked ok).
The gate cannot say whether the opinion is RIGHT; it only rejects verdicts that contradict the computed facts and reads that merely repeat them.
"""
import re
import coach, llm
import fightnote2 as v2
from fightsheet import sheet_text

VERDICTS = {
    "good_fight": "taking this fight was right",
    "should_have_skipped": "the fight probably should not have been taken: farming or playing safe was likely better",
    "even_trade": "the sides were close; it could have gone either way",
    "caught_out_of_position": "you may have been caught out of position, which is a positioning problem more than a fight choice",
    "not_your_fight": "you took no part and were far away",
    "forced_fight": "this was a defence that could not reasonably be skipped, so judge the execution, not the decision to fight",
}
READ_MAX_WORDS, READ_MAX_NUMBERS, READ_MIN_NEW_WORDS = 55, 1, 3
HINDSIGHT = re.compile(r"\b(?:could|might|should|would) have\b", re.I)   # "what you could have done differently": not for a fight that went well
STOP = set("this that with from your have been were they them their there what when which while would could might more than into also very some just only then about over after before again being does yours here other each same".split())

SCHEMA = {
    "type": "object",
    "properties": {
        "headline": v2.SCHEMA["properties"]["headline"],
        "factors": v2.SCHEMA["properties"]["factors"],
        "verdict": {"type": "string", "enum": sorted(VERDICTS)},
        "read": v2.SCHEMA["properties"]["read"],
        "advice": {**v2.SCHEMA["properties"]["advice"], "minItems": 0},   # empty is allowed for a good_fight only (check_note4)
        "check": v2.SCHEMA["properties"]["check"],
        "encouragement": v2.SCHEMA["properties"]["encouragement"],
    },
    "required": ["headline", "factors", "verdict", "read", "advice", "check", "encouragement"],
}

SYSTEM = """You are a warm, honest League of Legends coach explaining ONE fight to ONE player. Address the player as "you".

You receive a FIGHT sheet: a context line, numbered FACTS and HINTS. Each fact already contains the exact numbers and names you may use; its label says whether it may have worked against the player's side, may have helped it, or is context. HINTS are what the rules think matters most; you may disagree and use any fact.

YOUR JOB
1. "headline": one sentence (at most 30 words) stating the result of the fight from the player's point of view. If the player's side won, say so and credit what the player did; if it lost, say what most plausibly worked against it.
2. "factors": two to four entries. Each has "refs" (the ids of the facts it is based on, one to three) and "text" (at most 60 words) that uses ONLY numbers and names found in those facts. Choose what matters most for THIS fight.
3. "verdict": pick exactly one:
   - "good_fight": taking this fight was right.
   - "should_have_skipped": the fight probably should not have been taken; farming or playing safe was likely better.
   - "even_trade": the sides were close.
   - "caught_out_of_position": you died alone or weak and may have been out of position.
   - "not_your_fight": you took no part and were far away.
   - "forced_fight": a defence that could not reasonably be skipped (the DEFENCE fact says so: your own base area, or your team's inhibitor or tower falling right around the fight). Judge the execution, not the decision to fight: positioning, who engaged, what could have been traded.
   Base it on the EDGE fact (levels and gold of the champions that took part, before the first kill), the fight shape and where you stood, NOT on who won: a lost fight can still have been worth taking, and a won fight can have been a bad idea.
4. "read": your opinion as a coach, one or two sentences (at most 55 words): was this fight worth taking or wasted, what did it risk or gain for the rest of the game (for example handing a champion that was already ahead a bigger lead, or giving the enemy a free pick). It must go beyond what the facts already say: do not repeat the kill list, use at most one number, and use your general League knowledge. Do not add numbers or names that are not in the sheet. Hedge it with "may", "might" or "could".
   - Judge a trade by more than the kill count: who survived (a marksman or carry walking away alive is worth more than a support), which side was outnumbered, and how little the side with more champions gained.
   - Look at what happened after your side's first kill: if your side then lost more champions as the rest of the enemy team arrived, the pick may have been taken too far from your team or without sight of the other enemies.
   - Call a death lonely or out of position only when the died-alone fact says no teammate was near; a death in a team fight where teammates died around you is a lost team fight, not a positioning mistake.
5. "advice": what the player could do differently or repeat, as an array of sentences (each at most 40 words): where to stand or who to stay near, when to engage or wait, whether to join or skip a fight, what to spend gold on, how to use the ultimate, which target to focus. Hedge each with "could have", "might have" or "could". Use only numbers and names from the sheet. Offer options, not orders.
   - If the verdict is "good_fight", do not say what could have been done differently: give an empty array, or at most one line on what is worth repeating ("You could repeat this by ...").
   - Otherwise give one or two entries.
   - If the verdict is "should_have_skipped", say what to do instead (for example farm, keep the wave and vision, wait for a better moment).
   - If the verdict is "caught_out_of_position", say that you may have been out of position and give general positioning advice for the zone in the death-zone fact (for example stay near an ally or a ward in the river, do not walk into the enemy jungle alone), without claiming to know what you could see.
6. "check": one to three short questions (each ends with "?") about things only the video clip can show. If you took part in the fight, one question asks who engaged first and on whom. Others can ask about the health bars at the start (an enemy who was poked down can make a fight worth taking), whether Flash or another summoner spell was ready, who chased whom, where you stood and what you could see.
7. "encouragement": one short sentence with no digits, ONLY if the player did something good (a kill, assists, a multikill, a win while outnumbered, a win or an even result without dying, surviving a fight that went badly while helping); otherwise an empty string.

FIGHT SHAPE AND ROLES
- The context line and the fight-size fact say whether this was a duel, a small fight or a team fight. Describe it that way: a duel between two champions is not a team fight.
- The roles fact gives every role. Use those roles and never guess one. When one enemy plays your own role, that champion is your lane opponent.
- If the sheet says "only kill", write "the only kill"; write "first kill" only when the sheet lists more than one kill.
- The not-in-fight fact says which champions took no part and whether each was dead (killed shortly before the first kill, so it may still have been dead) or alive and how far away. A dead teammate cannot join: do not suggest waiting for one or arriving with one who may have been dead. The objectives fact lists objectives taken close to the fight in time; the data does not say where the fight was relative to them.
- The sheet cannot say who started the fight or how much health anyone had. Say "may" instead of claiming it. The summoner-spell counts cover the whole match, not this fight.

HARD RULES
- Never invent or estimate a number, champion, item, objective or event. Copy numbers exactly as written (keep commas and decimals).
- These are possible contributing factors, not proven causes. Never write "because", "led to", "due to" or "resulted in", and never blame the player or teammates.
- Suggest, do not order. Never write "you must", "you have to", "always" or "never".
- Do not say a fight was won when the sheet says the enemy got more kills, or lost when your side got more kills.
Return only JSON in the requested format."""


def _words(text):
    return {w for w in re.findall(r"[a-z]{4,}", text.lower()) if w not in STOP}


def check_note4(note, sheet, vocab):
    """fightnote2.check_note2 plus the verdict checks, the restatement check and the good-fight advice rule. Never raises on malformed output."""
    good = isinstance(note, dict) and note.get("verdict") == "good_fight"
    res = v2.check_note2(note, sheet, vocab, require_advice=not (good and note.get("advice") == []))
    V = [v for v in res["violations"] if not (v["type"] == "too_long" and v["where"] == "read" and int(v["detail"].split()[0]) <= READ_MAX_WORDS)]

    def viol(t, where, detail):
        V.append({"type": t, "where": where, "detail": detail})

    if good and isinstance(note.get("advice"), list):
        if len(note["advice"]) > 1:
            viol("advice", "advice", "a good fight gets no advice or at most one line on what is worth repeating")
        for n, a in enumerate(note["advice"], start=1):
            m = HINDSIGHT.search(a) if isinstance(a, str) else None
            if m:
                viol("advice", f"advice:{n}", f"'{m.group(0)}': a good fight needs no 'what you could have done differently'; leave advice empty or say what is worth repeating")

    if isinstance(note, dict):
        verdict = note.get("verdict")
        if verdict not in VERDICTS:
            viol("verdict", "verdict", f"must be one of {sorted(VERDICTS)}")
        else:
            edge, themes = sheet.get("edge"), {i["theme"] for i in sheet["items"]}
            far, died = bool(sheet.get("far")), bool(sheet.get("died"))
            side, strength = (edge["side"], edge["strength"]) if edge else (None, None)
            n_us, n_them = (edge.get("n_us", 0), edge.get("n_them", 0)) if edge else (0, 0)   # the edge compares AVERAGES: a 4 against 1 fight can be worth taking against one far stronger champion
            forced = bool(sheet.get("forced"))
            if verdict == "forced_fight" and not forced:
                viol("verdict", "verdict", "forced_fight needs the DEFENCE fact (your own base area, or your inhibitor or tower lost right around the fight)")
            if forced and verdict == "should_have_skipped":
                viol("verdict", "verdict", "a defence could not be skipped: use forced_fight (or good_fight when it went well), not should_have_skipped")
            if far and verdict != "not_your_fight":
                viol("verdict", "verdict", "the player took no part and was far away: the verdict must be not_your_fight")
            if verdict == "not_your_fight" and not far:
                viol("verdict", "verdict", "not_your_fight needs a player who took no part and was far from the fight")
            won = sheet.get("outcome") == "won"           # beating a clearly stronger side is not a contradiction: the fight WAS won
            if verdict == "good_fight" and side == "them" and strength == "clear" and n_us <= n_them and not won:
                viol("verdict", "verdict", "good_fight contradicts the EDGE fact (the enemy side had a clear edge and your side was not the larger one, and your side did not win the fight)")
            if verdict == "should_have_skipped" and side == "us" and n_us >= n_them:       # an average edge does not excuse fighting while clearly outnumbered
                viol("verdict", "verdict", "should_have_skipped contradicts the EDGE fact (your side had the edge and was not outnumbered)")
            if verdict == "even_trade" and strength == "clear" and n_us == n_them and sheet.get("outcome") != "won":
                viol("verdict", "verdict", "even_trade contradicts the EDGE fact (one side had a clear edge with equal numbers)")
            if verdict == "caught_out_of_position" and not (died and "died_alone" in themes):
                viol("verdict", "verdict", "caught_out_of_position needs a death with no teammate near (the died-alone fact)")
        read = note.get("read")
        if isinstance(read, str) and read.strip():
            nums = [n for n in v2.v1._numbers(read)]
            if len(nums) > READ_MAX_NUMBERS:
                viol("restates", "read", f"{len(nums)} numbers in the read (at most {READ_MAX_NUMBERS}): give an opinion, not the facts again")
            sheet_words = _words(sheet["context"] + " " + " ".join(i["text"] for i in sheet["items"]))
            new = _words(read) - sheet_words
            if len(new) < READ_MIN_NEW_WORDS:
                viol("restates", "read", f"only {len(new)} words that are not in the sheet (need {READ_MIN_NEW_WORDS}): the read repeats the facts")
    return {"ok": not V, "violations": V, "stats": res["stats"]}


def generate_note4(sheet, vocab, model, retries=2, seed=7, temperature=0.2, chat=llm.chat):
    """Same result shape as coach.generate: {'report': note, 'gate', 'attempts', 'fallback'}."""
    return coach.generate_task(sheet_text(sheet), SYSTEM, SCHEMA, lambda r: check_note4(r, sheet, vocab), model, retries, seed, temperature, chat)
