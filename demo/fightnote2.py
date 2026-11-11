"""Fight note v2: schema, system prompt and gate (spec 2026-11-09-assistive-fight-notes-design.md, section 6).

The model gets a FIGHT sheet (fightsheet.py): numbered facts plus hints. It may combine facts, judge, and add a labelled "read" that may
use general League knowledge. The gate checks FACTS and TONE only (the "advice" entries, added 2026-11-11 at the owner's request, follow the same rules as the read):
- factors: every number and champion/item name must come from the facts the factor cites (up to three ids may be cited);
- headline, read, check: numbers and names must exist somewhere in the sheet; encouragement: no digits at all;
- the read must be hedged; no causal wording, blame or ordering words; event terms (dragon, baron ...) only if the sheet mentions them;
- direction: a won fight may not be described as lost (or as the enemy's success), and the reverse.
It cannot check whether the judgement or the general knowledge in the read is right; the owner and the user study do that.
"""
import re
import coach, llm
import fightnote as v1
from fightsheet import sheet_text

MAX_WORDS = {"headline": 30, "factor": 60, "read": 45, "advice": 40, "check": 25, "encouragement": 25}
WON_BAD = [r"\byou lost\b", r"\blost (?:this|the|that) fight\b", r"\b(?:enemy|their)(?: team| side)?(?:'s)? (?:success|victory|win)\b", r"\bcontributed to (?:their|the enemy)"]
LOST_BAD = [r"\byou won\b", r"\bwon (?:this|the|that) fight\b", r"\byour (?:team'?s? |side'?s? )?(?:success|victory)\b"]

SCHEMA = {
    "type": "object",
    "properties": {
        "headline": {"type": "string"},
        "factors": {"type": "array", "minItems": 2, "maxItems": 4, "items": {"type": "object", "properties": {
            "refs": {"type": "array", "minItems": 1, "maxItems": 3, "items": {"type": "string"}}, "text": {"type": "string"}}, "required": ["refs", "text"]}},
        "read": {"type": "string"},
        "advice": {"type": "array", "minItems": 1, "maxItems": 2, "items": {"type": "string"}},
        "check": {"type": "array", "minItems": 1, "maxItems": 3, "items": {"type": "string"}},
        "encouragement": {"type": "string"},
    },
    "required": ["headline", "factors", "read", "advice", "check", "encouragement"],
}

SYSTEM = """You are a warm, honest League of Legends coach explaining ONE team fight to ONE player. Address the player as "you".

You receive a FIGHT sheet: a context line, numbered FACTS and HINTS. Each fact already contains the exact numbers and names you may use; its label says whether it may have worked against the player's side, may have helped it, or is context. HINTS are what the rules think matters most; you may disagree and use any fact.

YOUR JOB
1. "headline": one sentence (at most 30 words) stating the result of the fight from the player's point of view. If the player's side won, say so and credit what the player did; if it lost, say what most plausibly worked against it.
2. "factors": two to four entries. Each has "refs" (the ids of the facts it is based on, one to three; you may combine facts) and "text" (at most 60 words) that uses ONLY numbers and names found in those facts. Choose what matters most for THIS fight.
3. "read": one sentence (at most 45 words) with your coach's judgement. You may use general League knowledge here (for example how level leads, numbers, items, health or chasing change fights), but do not add numbers or names that are not in the sheet. Hedge it with "may", "might" or "could".
4. "advice": one or two entries, each one sentence of at most 40 words, naming a concrete thing the player could have done differently (or could repeat, if the fight went well) that the facts make plausible: where to stand or who to stay near, when to engage or wait, whether to join or skip a fight, what to spend gold on, how to use the ultimate, which target to focus. Hedge each with "could have", "might have" or "could". Use only numbers and names from the sheet. Offer options, not orders.
5. "check": one to three short questions (each ends with "?") about things only the video clip can show, for example health, who chased whom, or where you stood.
6. "encouragement": one short sentence with no digits, ONLY if the player did something good (a kill, assists, a multikill, a win while outnumbered, a win or an even result without dying, surviving a fight that went badly while helping); otherwise an empty string.

FIGHT SHAPE AND ROLES
- The context line and the fight-size fact say whether this was a duel, a small fight or a team fight. Describe it that way: a duel between two champions is not a team fight, and an assist or a nearby teammate is not a reason to call it one.
- The roles fact gives every role. Use those roles and never guess one (a champion who takes a dragon is not automatically a jungler). When one enemy plays your own role, that champion is your lane opponent.
- If the sheet says "only kill", write "the only kill"; write "first kill" only when the sheet lists more than one kill.

HARD RULES
- Never invent or estimate a number, champion, item, objective or event. Copy numbers exactly as written (keep commas and decimals).
- These are possible contributing factors, not proven causes. Never write "because", "led to", "due to" or "resulted in", and never blame the player or teammates.
- Suggest, do not order. Never write "you must", "you have to", "always" or "never".
- Do not say a fight was won when the sheet says the enemy got more kills, or lost when your side got more kills.
Return only JSON in the requested format."""


def check_note2(note, sheet, vocab, require_advice=True):
    """Returns {'ok': bool, 'violations': [{type, where, detail}], 'stats': {...}} like fightnote.check_note(). Never raises on malformed model output."""
    V = []
    by_id = {i["id"]: i for i in sheet["items"]}
    sheet_nums, sheet_names = set(sheet["ctx_numbers"]), set(sheet["ctx_names"])
    for i in sheet["items"]:
        sheet_nums |= set(i["numbers"])
        sheet_names |= set(i["names"])
    sheet_low = (sheet["context"] + " " + " ".join(i["text"] for i in sheet["items"])).lower()
    stats = {"numbers": 0, "numbers_bad": 0, "names": 0, "names_bad": 0, "entries": 0}

    def viol(t, where, detail):
        V.append({"type": t, "where": where, "detail": detail})

    def check_text(text, where, kind, refs=None):
        words = len(text.split())
        if words > MAX_WORDS[kind]:
            viol("too_long", where, f"{words} words (limit {MAX_WORDS[kind]})")
        if refs is None:
            nums, names, backing, src = sheet_nums, sheet_names, sheet_low, "the sheet"
        else:
            nums, names, backing, src = set(sheet["ctx_numbers"]), set(sheet["ctx_names"]), sheet["context"].lower(), "the cited facts"
            for r in refs:
                nums |= set(by_id[r]["numbers"])
                names |= set(by_id[r]["names"])
                backing += " " + by_id[r]["text"].lower()
        for n in v1._numbers(text):
            stats["numbers"] += 1
            if kind == "encouragement":
                stats["numbers_bad"] += 1
                viol("number", where, f"digits are not allowed here ({n:g})")
            elif not any(abs(n - a) < 1e-9 for a in nums):
                stats["numbers_bad"] += 1
                viol("number", where, f"{n:g} is not a number of {src}")
        for w, n in v1._number_words(text):
            if kind == "encouragement":
                viol("number_word", where, f"'{w}' is not allowed here")
            elif not any(abs(n - a) < 1e-9 for a in nums):
                viol("number_word", where, f"'{w}' is not backed by {src}")
        for nm in vocab.find(text):
            stats["names"] += 1
            if nm not in names:
                stats["names_bad"] += 1
                viol("name", where, f"'{nm}' is not in {src}")
        for term in v1.EVENT_TERMS:
            if re.search(rf"\b{term}", text, flags=re.I) and term not in backing:
                viol("event", where, f"'{term}' is not mentioned in {src}")
        for rx in coach.BANNED + v1.CERTAIN:
            m = re.search(rx, text, flags=re.I)
            if m:
                viol("tone", where, f"banned wording '{m.group(0)}'")

    if not isinstance(note, dict):
        return {"ok": False, "violations": [{"type": "structure", "where": "-", "detail": "not a JSON object"}], "stats": stats}

    def text_of(key):
        t = note.get(key)
        return t if isinstance(t, str) and t.strip() else None

    spoken = []
    head = text_of("headline")
    if head is None:
        viol("structure", "headline", "missing")
    else:
        check_text(head, "headline", "headline")
        spoken.append(head)
    factors = note.get("factors")
    if not isinstance(factors, list) or not 2 <= len(factors) <= 4:
        viol("structure", "factors", "needs a list of two to four entries")
        factors = factors if isinstance(factors, list) else []
    for n, e in enumerate(factors, start=1):
        stats["entries"] += 1
        where = f"factors:{n}"
        refs, text = (e.get("refs"), e.get("text")) if isinstance(e, dict) else (None, None)
        if not isinstance(refs, list) or not 1 <= len(refs) <= 3 or not all(isinstance(r, str) for r in refs):
            viol("structure", where, "refs must be a list of one to three fact ids")
            continue
        bad = [r for r in refs if r not in by_id]
        if bad:
            viol("ref", where, f"unknown ref {bad[0]!r}")
            continue
        if not isinstance(text, str) or not text.strip():
            viol("structure", where, "text missing")
            continue
        check_text(text, where, "factor", refs)
        spoken.append(text)
    read = text_of("read")
    if read is None:
        viol("structure", "read", "missing")
    else:
        check_text(read, "read", "read")
        spoken.append(read)
        if not v1.HEDGE.search(read):
            viol("hedge", "read", "the read must be hedged (may, might, could ...)")
    if require_advice:
        advice = note.get("advice")
        if not isinstance(advice, list) or not 1 <= len(advice) <= 2 or not all(isinstance(a, str) and a.strip() for a in advice):
            viol("structure", "advice", "needs one or two non-empty sentences")
        else:
            for n, a in enumerate(advice, start=1):
                check_text(a, f"advice:{n}", "advice")
                spoken.append(a)
                if not v1.HEDGE.search(a):
                    viol("hedge", f"advice:{n}", "advice must be hedged (could have, might have, could ...)")
    checks = note.get("check")
    if not isinstance(checks, list) or not 1 <= len(checks) <= 3 or not all(isinstance(c, str) and c.strip() for c in checks):
        viol("structure", "check", "needs one to three non-empty questions")
    else:
        for n, c in enumerate(checks, start=1):
            if not c.strip().endswith("?"):
                viol("structure", f"check:{n}", "must be a question ending with ?")
            check_text(c, f"check:{n}", "check")
    enc = note.get("encouragement")
    if not isinstance(enc, str):
        viol("structure", "encouragement", "missing (use an empty string when there is nothing to praise)")
    elif enc.strip():
        check_text(enc, "encouragement", "encouragement")
    bad_words = WON_BAD if sheet["outcome"] == "won" else LOST_BAD if sheet["outcome"] == "lost" else []
    for t in spoken:
        for rx in bad_words:
            m = re.search(rx, t, flags=re.I)
            if m:
                viol("direction", "note", f"'{m.group(0)}' contradicts the kill result ({sheet['outcome']})")
    return {"ok": not V, "violations": V, "stats": stats}


def generate_note2(sheet, vocab, model, retries=2, seed=7, temperature=0.2, chat=llm.chat):
    """Same result shape as coach.generate: {'report': note, 'gate', 'attempts', 'fallback'}."""
    return coach.generate_task(sheet_text(sheet), SYSTEM, SCHEMA, lambda r: check_note2(r, sheet, vocab), model, retries, seed, temperature, chat)
