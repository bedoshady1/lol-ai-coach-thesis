"""Fight note: the LLM judges which findings of ONE fight matter most, ranks them and explains how they may connect.

The rules (fightrules.py) produce every finding and number; the model never invents facts. The gate below checks FACTS and TONE
(numbers, names, structure, hedging, banned wording). It cannot check whether the choice of factors was a good one: for that,
agrees() compares the model's top factor with the rules' own salience order (a consistency measure, not accuracy).
"""
import re
import coach, llm
from fightrules import fight_brief_text

MAX_WORDS = {"factor": 40, "link": 35, "unknown": 25}
HEDGE = re.compile(r"\b(?:may|might|could|possibly|perhaps|likely|seems?|appears?)\b", re.I)
CERTAIN = [r"\byou lost (?:this|the|that) fight because\b", r"\bbecause (?:you|of you)\b", r"\bthe reason (?:you|your team|your side) lost\b",
           r"\bcaused (?:you|your team|your side|the loss)\b", r"\b(?:was|is) (?:the|your) fault\b"]

SCHEMA = {
    "type": "object",
    "properties": {
        "factors": {"type": "array", "items": {"type": "object", "properties": {"ref": {"type": "string"}, "text": {"type": "string"}}, "required": ["ref", "text"]}},
        "link": {"type": "string"},
        "unknown": {"type": "string"},
    },
    "required": ["factors", "link", "unknown"],
}

SYSTEM = """You are a warm, honest League of Legends coach explaining ONE team fight to ONE player. Address the player as "you".

You receive a FIGHT brief: a context line and numbered FINDINGS about this fight. Each finding already contains the exact numbers and names you may use. The label on a finding says whether it is a possible factor against the player's side, a possible factor for it, or context.

YOUR JOB
1. Choose the one to three findings that most plausibly shaped the result of this fight and rank them, most important first. If the player's side lost, explain what most plausibly worked against it; if it won, what most plausibly helped; if the kill count was even, what mattered most. You do not have to use every finding.
2. For each chosen finding write one entry in "factors": put its id in "ref" and write one or two short sentences (at most 40 words) using ONLY the numbers and names of THAT finding.
3. In "link" write one sentence (at most 35 words, NO digits) saying how the factors you chose may connect. Hedge it with "may", "might" or "could".
4. In "unknown" write one sentence (at most 25 words, NO digits) saying what this data cannot show, for example how abilities were used, health, or positioning inside the fight.

HARD RULES
- Use ONLY facts in the brief. Never invent or estimate a number, champion, item, objective or event. Copy numbers exactly as written (keep commas, decimals and %).
- These are possible contributing factors, not proven causes. Never write that the player lost "because" of something, and never blame the player or teammates.
- Suggest, do not order. Never write "you must", "you have to", "always" or "never".
- Do not count things ("three reasons") and do not write numbers that are not in the brief.
Return only JSON in the requested format."""


def check_note(note, brief, vocab):
    """Returns {'ok': bool, 'violations': [{type, where, detail}], 'stats': {...}} like coach.check()."""
    V, by_id = [], {i["id"]: i for i in brief["items"]}
    ctx_nums, ctx_names = set(brief["ctx_numbers"]), set(brief["ctx_names"])
    stats = {"numbers": 0, "numbers_bad": 0, "names": 0, "names_bad": 0, "entries": 0}

    def viol(t, where, detail):
        V.append({"type": t, "where": where, "detail": detail})

    def check_text(text, where, kind, ref=None):
        words = len(text.split())
        if words > MAX_WORDS[kind]:
            viol("too_long", where, f"{words} words (limit {MAX_WORDS[kind]})")
        allowed = set(ctx_nums) | (set(by_id[ref]["numbers"]) if ref in by_id else set())
        names_ok = set(ctx_names) | (set(by_id[ref]["names"]) if ref in by_id else set())
        src = ref or "the context line"
        for n in coach.numbers_in(text):
            stats["numbers"] += 1
            if kind != "factor":
                stats["numbers_bad"] += 1
                viol("number", where, f"digits are not allowed here ({n:g})")
            elif not any(abs(n - a) < 1e-9 for a in allowed):
                stats["numbers_bad"] += 1
                viol("number", where, f"{n:g} is not a number of {src}")
        for w, n in coach.number_words_in(text):
            if not any(abs(n - a) < 1e-9 for a in allowed):
                viol("number_word", where, f"'{w}' is not backed by {src}")
        for nm in vocab.find(text):
            stats["names"] += 1
            if nm not in names_ok:
                stats["names_bad"] += 1
                viol("name", where, f"'{nm}' is not in {src}")
        for rx in coach.BANNED + CERTAIN:
            m = re.search(rx, text, flags=re.I)
            if m:
                viol("tone", where, f"banned wording '{m.group(0)}'")

    if not isinstance(note, dict):
        return {"ok": False, "violations": [{"type": "structure", "where": "-", "detail": "not a JSON object"}], "stats": stats}
    factors = note.get("factors")
    if not isinstance(factors, list) or not 1 <= len(factors) <= 3:
        viol("structure", "factors", "needs a list of one to three entries")
        factors = factors if isinstance(factors, list) else []
    seen = set()
    for e in factors:
        stats["entries"] += 1
        ref = e.get("ref") if isinstance(e, dict) else None
        if ref not in by_id:
            viol("ref", "factors", f"unknown ref {ref!r}")
            continue
        if ref in seen:
            viol("duplicate", ref, "finding used more than once")
        seen.add(ref)
        check_text(e.get("text", ""), f"factors:{ref}", "factor", ref)
    for key in ("link", "unknown"):
        text = note.get(key)
        if not isinstance(text, str) or not text.strip():
            viol("structure", key, "missing")
            continue
        check_text(text, key, key)
    if isinstance(note.get("link"), str) and note["link"].strip() and not HEDGE.search(note["link"]):
        viol("hedge", "link", "the link must be hedged (may, might, could ...)")
    return {"ok": not V, "violations": V, "stats": stats}


def salience_top(brief, n=3):
    """Ids of the n findings (never context) the rules score highest. Used only to judge the model's choice, never shown to it."""
    ranked = sorted([i for i in brief["items"] if i["kind"] != "ctx"], key=lambda i: -i["score"])
    return [i["id"] for i in ranked[:n]]


def agrees(note, brief, n=3):
    """True if the model's top-ranked factor is among the rules' top n by score; None when there is nothing to compare."""
    top = salience_top(brief, n)
    if not top or not note or not note.get("factors"):
        return None
    return note["factors"][0]["ref"] in top


def generate_note(brief, vocab, model, retries=2, seed=7, temperature=0.2, chat=llm.chat):
    """Same result shape as coach.generate: {'report': note, 'gate', 'attempts', 'fallback'}."""
    return coach.generate_task(fight_brief_text(brief), SYSTEM, SCHEMA, lambda r: check_note(r, brief, vocab), model, retries, seed, temperature, chat)
