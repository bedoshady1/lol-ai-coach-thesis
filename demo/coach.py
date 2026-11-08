"""LLM coach: turns the rule engine's selected insights into a brief, asks a local LLM to write the report, and checks the
text against the facts (grounding gate). The LLM never sees raw match data and never chooses the facts: code selects them.

Gate (all must hold, per report):
  1. valid structure; every item cites a brief id that exists, and every brief item is covered
  2. every number in a sentence is one of the numbers of the item(s) that sentence cites (or the match context)
  3. no champion or item name that is not in the cited item(s) / match context
  4. no blaming or ordering language; length limits
On failure the model gets the exact violations and one more try; after that the templated text is shown instead (and flagged)."""
import json, pathlib, re, urllib.request

import llm
from engine import get, fmt, fill

HERE = pathlib.Path(__file__).parent
CACHE = HERE / "ddragon"

NUMBER_WORDS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split())}
NUMBER_WORDS.update({"thirty": 30, "forty": 40, "fifty": 50, "hundred": 100, "thousand": 1000})
NUMBER_WORD_ALLOWED_GENERIC = {"one", "zero"}  # "one thing to try" is idiomatic; every other number word must be backed by data
BANNED = [r"\btrash\b", r"\buseless\b", r"\bfeed(?:er|ing)?\b", r"\bnoobs?\b", r"\bbots?\b", r"\bgarbage\b", r"\bterrible\b", r"\bawful\b",
          r"\bstupid\b", r"\bidiots?\b", r"\bthrew\b", r"\bgriefing\b", r"\bit'?s (?:all )?(?:their|your teammates'?) fault\b", r"\bblame\b",
          r"\byou must\b", r"\byou have to\b", r"\balways buy\b", r"\bnever (?:buy|go|fight|take)\b", r"\byou should have\b"]
MAX_WORDS = {"opening": 40, "closing": 30, "item": 60}

SCHEMA = {
    "type": "object",
    "properties": {
        "opening": {"type": "string"},
        "went_well": {"type": "array", "items": {"type": "object", "properties": {"ref": {"type": "string"}, "text": {"type": "string"}}, "required": ["ref", "text"]}},
        "team_context": {"type": "array", "items": {"type": "object", "properties": {"ref": {"type": "string"}, "text": {"type": "string"}}, "required": ["ref", "text"]}},
        "work_on": {"type": "array", "items": {"type": "object", "properties": {"ref": {"type": "string"}, "title": {"type": "string"}, "text": {"type": "string"}}, "required": ["ref", "title", "text"]}},
        "build_checks": {"type": "array", "items": {"type": "object", "properties": {"ref": {"type": "string"}, "text": {"type": "string"}}, "required": ["ref", "text"]}},
        "lessons": {"type": "array", "items": {"type": "object", "properties": {"ref": {"type": "string"}, "text": {"type": "string"}}, "required": ["ref", "text"]}},
        "closing": {"type": "string"},
    },
    "required": ["opening", "went_well", "team_context", "work_on", "build_checks", "lessons", "closing"],
}
SECTIONS = {"went_well": "G", "team_context": "C", "work_on": "T", "build_checks": "B", "lessons": "H"}
OPTIONAL_SECTIONS = {"lessons"}  # may be missing from a report when the brief has no H finding (reports written before section H existed)
CAUSAL = [r"\bcaus\w*\b", r"\bbecause\b", r"\bleads? to\b", r"\bled to\b", r"\bresult(?:s|ed)? in\b", r"\bthe reason\b", r"\bis why\b",
          r"\bguarantee\w*\b", r"\bwins? (?:you|games)\b", r"\bso they won\b", r"\bmade them win\b", r"\bthe key to\b",
          r"\bresulting in\b", r"\bleading to\b", r"\bdue to\b", r"\bthanks to\b", r"\bexplain\w*\b", r"\ba reason\b",
          r"\bimproves? (?:your|their|the) chances\b"]  # H: what winners did, never why they won
SAME_RANK_BANNED = [r"\bhigher\b", r"\babove your\b"]  # an H finding drawn from the player's own rank (Master+) must not be called higher

SYSTEM = """You are a warm, honest League of Legends coach writing a short post-match report for ONE player. Address the player as "you".

You receive a BRIEF: facts about the match and a numbered list of findings (G = went well, C = team context, T = things to work on, B = build checks, H = lessons from games at or above the player's rank, named in each finding). Each finding already contains the exact numbers and names you may use.

HARD RULES
1. Use ONLY the facts in the brief. Never invent or estimate a number, champion, item, objective or event. Copy numbers exactly as written (keep commas, decimals and %).
2. Write about each finding in its own entry and put its id in "ref" (for example "G1"). Cover every finding once. Do not merge two findings into one entry.
3. In an entry, use only the numbers and names from THAT finding (plus the match line in the brief).
4. Never blame or insult teammates. Team context is described as facts, then you give the player something they control.
5. Suggest, do not order: use "consider", "try", "it may help". Never write "you must", "you have to", "always" or "never".
6. Be encouraging and specific. Praise real strengths first. Be honest about problems without harshness.
7. Do not count findings ("three things") and do not write numbers that are not in the brief. Say "one" only as a normal word.
8. Keep each entry to 1-2 short sentences (at most 45 words). Opening: at most 30 words and NO digits at all (name the champion and whether it was a win or a loss, in words only). Closing: at most 25 words, one encouraging sentence, no digits.
9. H findings describe what winners in games at or above the stated rank usually did. Name the group and its size. If a finding says "at your own rank", never call those games higher or above you. Describe the behaviour only as a difference between winners and losers, never as what made someone win or lose; present it as something worth trying.
10. Write an entry only for a finding that is in the brief. If the brief has no finding of a kind (for example no H), return an empty list for that section; never invent an id.
Return only JSON in the requested format."""


# ---------------------------------------------------------------- vocabulary (champions, items) -----------------------
def _get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "thesis-demo"}), timeout=30) as r:
        return json.load(r)


def champion_map(version="16.20.1"):
    """{id used in match data: display name}, e.g. {'MonkeyKing': 'Wukong', 'Kaisa': "Kai'Sa"}."""
    f = CACHE / f"champions_{version}.json"
    if not f.exists():
        CACHE.mkdir(exist_ok=True)
        f.write_text(json.dumps(_get(f"https://ddragon.leagueoflegends.com/cdn/{version}/data/en_US/champion.json")), encoding="utf-8")
    return {v["id"]: v["name"] for v in json.loads(f.read_text(encoding="utf-8"))["data"].values()}


def item_names(db):
    """Completed-item names only: components such as 'Long Sword' or 'Boots' are normal words in advice."""
    return sorted({v["name"] for v in db.values() if not v["into"] and v["total"] >= 1600 and "Boots" not in v["tags"] and len(v["name"]) >= 6})


class Vocab:
    def __init__(self, items_db, champ_map=None, extra=()):
        """extra: more names the gate must see, e.g. ddnames.vocab_extra(...) (runes, summoner spells, boots, Q/W/E) when briefs have section H."""
        self.has_extra = bool(extra)  # False -> section H cannot be checked (rune/spell/boots names are unknown to the gate)
        self.champ_map = champ_map or champion_map()
        names = list(self.champ_map.values()) + item_names(items_db) + list(extra)
        self.names = sorted(set(names), key=len, reverse=True)
        self.rx = re.compile(r"(?<![\w'])(" + "|".join(re.escape(n) for n in self.names) + r")(?![\w])")
        diff = {i: n for i, n in self.champ_map.items() if i != n}  # match data says "MonkeyKing", players say "Wukong"
        self.id_rx = re.compile(r"(?<![\w'])(" + "|".join(re.escape(i) for i in sorted(diff, key=len, reverse=True)) + r")(?![\w'])") if diff else None
        self.diff = diff

    def find(self, text):
        return set(self.rx.findall(text))

    def display(self, text):
        return self.id_rx.sub(lambda m: self.diff[m.group(1)], text) if self.id_rx else text


_names = None


def make_vocab(items_db, names=None, champ_map=None):
    """THE way to build the gate vocabulary: champions + completed items + the names a lesson may quote (runes, summoner spells, boots, Q/W/E).
    names = ddnames.Names (loaded once from Data Dragon when omitted)."""
    global _names
    import ddnames
    if names is None:
        _names = _names or ddnames.Names.load()
        names = _names
    return Vocab(items_db, champ_map, extra=ddnames.vocab_extra(names, items_db))


def require_extra(has_h, vocab):
    if has_h and not getattr(vocab, "has_extra", False):
        raise ValueError("brief has section H (lessons) but the Vocab has no extra names (runes, spells, boots): build it with coach.make_vocab")


# ---------------------------------------------------------------- brief -----------------------------------------------
def plain(tpl, facts):
    """Resolve {field} placeholders to plain text; returns (text, numbers used)."""
    nums = []

    def sub(m):
        path, _, f = m.group(1).partition("|")
        v = get(facts, path)
        s = fmt(v, f)
        if not isinstance(v, str):
            nums.append(float(abs(v)) if f == "abs" else float(v))
        return s
    return re.sub(r"\{([^}]+)\}", sub, tpl), nums


def numbers_in(text):
    """Digits in text -> floats (commas and % removed). Also number words (two..), reported separately."""
    out = []
    for m in re.finditer(r"(?<![\w.])\d[\d,]*(?:\.\d+)?%?", text):
        out.append(float(m.group(0).replace(",", "").rstrip("%")))
    return out


def number_words_in(text):
    return [(w, NUMBER_WORDS[w]) for w in re.findall(r"\b([a-z]+)\b", text.lower()) if w in NUMBER_WORDS and w not in NUMBER_WORD_ALLOWED_GENERIC]


def make_brief(facts, insights, vocab, pick):
    P, L, M, S = facts["player"], facts["lane_opponent"], facts["match"], facts["summary"]
    me, opp = vocab.display(P["champion"]), vocab.display(L["champion"])
    context = (f"{me} ({'support' if P['role'] == 'UTILITY' else P['role'].lower()}), against {opp}. "
               f"{'Victory' if M['won'] else 'Defeat'}, {M['duration_min']} minutes. KDA {P['kills']}/{P['deaths']}/{P['assists']}.")
    ctx_nums = {float(M["duration_min"]), float(round(M["duration_min"])), float(P["kills"]), float(P["deaths"]), float(P["assists"])}  # rounding the game length ("28-minute") is not an invention
    ctx_names = {me, opp}
    items, counters = [], {"G": 0, "C": 0, "T": 0, "B": 0, "H": 0}
    spec = [("good", "G", 3), ("ctx", "C", 3), ("tip", "T", 4), ("item", "B", 6), ("lesson", "H", 2)]  # H: at most 2 (PROPOSED, prompt length)
    for kind, pre, k in spec:
        for ins in pick(insights, kind, k):
            counters[pre] += 1
            text, nums = plain(ins["text"], facts)
            text = vocab.display(text)
            items.append({"id": f"{pre}{counters[pre]}", "kind": kind, "theme": ins["theme"], "sign": ins.get("sign"), "title": ins.get("title"),
                          "text": text, "numbers": sorted(set(nums)), "names": sorted(vocab.find(text)),
                          "same_rank": bool(ins.get("same_rank"))})
    require_extra(counters["H"] > 0, vocab)
    return {"context": context, "ctx_numbers": sorted(ctx_nums), "ctx_names": sorted(ctx_names), "items": items}


def brief_text(brief):
    lines = ["MATCH: " + brief["context"], ""]
    heads = {"G": "WENT WELL", "C": "TEAM CONTEXT", "T": "THINGS TO WORK ON", "B": "BUILD CHECKS", "H": "LESSONS FROM GAMES AT OR ABOVE THE STATED RANK"}
    for pre in "GCTBH":
        its = [i for i in brief["items"] if i["id"].startswith(pre)]
        if its:
            lines.append(heads[pre] + ":")
            for i in its:
                tag = ""
                if pre == "B":
                    tag = " [positive]" if i["sign"] == "good" else " [to improve]"
                title = f" ({i['title']})" if i["title"] else ""
                lines.append(f"  {i['id']}{title}{tag}: {i['text']}")
            lines.append("")
    return "\n".join(lines).strip()


# ---------------------------------------------------------------- gate ------------------------------------------------
def check(report, brief, vocab):
    """Returns {'ok': bool, 'violations': [{type, where, detail}], 'stats': {...}}."""
    require_extra(any(i["id"].startswith("H") for i in brief["items"]), vocab)
    V, by_id = [], {i["id"]: i for i in brief["items"]}
    ctx_nums, ctx_names = set(brief["ctx_numbers"]), set(brief["ctx_names"])
    stats = {"numbers": 0, "numbers_bad": 0, "names": 0, "names_bad": 0, "entries": 0}

    def viol(t, where, detail):
        V.append({"type": t, "where": where, "detail": detail})

    def check_text(text, where, refs, allow_item_facts=True):
        same_rank = where.startswith("lessons") and any(by_id[r].get("same_rank") for r in refs if r in by_id)
        words = len(text.split())
        limit = MAX_WORDS["opening"] if where == "opening" else MAX_WORDS["closing"] if where == "closing" else MAX_WORDS["item"]
        if words > limit:
            viol("too_long", where, f"{words} words (limit {limit})")
        allowed = set(ctx_nums)
        names_ok = set(ctx_names)
        for r in refs:
            if r in by_id and allow_item_facts:
                allowed |= set(by_id[r]["numbers"])
                names_ok |= set(by_id[r]["names"])
        for n in numbers_in(text):
            stats["numbers"] += 1
            if not any(abs(n - a) < 1e-9 for a in allowed):
                stats["numbers_bad"] += 1
                viol("number", where, f"{n:g} is not a number of {'/'.join(refs) or 'the match line'}")
        for w, n in number_words_in(text):
            if not any(abs(n - a) < 1e-9 for a in allowed):
                viol("number_word", where, f"'{w}' is not backed by {'/'.join(refs) or 'the match line'}")
        for nm in vocab.find(text):
            stats["names"] += 1
            if nm not in names_ok:
                stats["names_bad"] += 1
                viol("name", where, f"'{nm}' is not in {'/'.join(refs) or 'the match line'}")
        for rx in BANNED + (CAUSAL if where.startswith("lessons") else []) + (SAME_RANK_BANNED if same_rank else []):
            m = re.search(rx, text, flags=re.I)
            if m:
                viol("tone", where, f"banned wording '{m.group(0)}'")

    if not isinstance(report, dict):
        return {"ok": False, "violations": [{"type": "structure", "where": "-", "detail": "not a JSON object"}], "stats": stats}
    for key in ("opening", "closing"):
        if not isinstance(report.get(key), str) or not report.get(key).strip():
            viol("structure", key, "missing")
        else:
            check_text(report[key], key, [])
    seen = collections_counter()
    for sec, pre in SECTIONS.items():
        entries = report.get(sec)
        if entries is None and sec in OPTIONAL_SECTIONS and not any(i["id"].startswith(pre) for i in brief["items"]):
            continue
        if not isinstance(entries, list):
            viol("structure", sec, "missing list")
            continue
        for e in entries:
            stats["entries"] += 1
            ref = e.get("ref") if isinstance(e, dict) else None
            if ref not in by_id or not ref.startswith(pre):
                viol("ref", sec, f"unknown or misplaced ref {ref!r}")
                continue
            seen[ref] += 1
            check_text(e.get("text", ""), f"{sec}:{ref}", [ref])
            if sec == "work_on":
                check_text(e.get("title", ""), f"{sec}:{ref}:title", [ref])
    for i in brief["items"]:
        if seen[i["id"]] == 0:
            viol("coverage", i["id"], "finding not covered")
        elif seen[i["id"]] > 1:
            viol("coverage", i["id"], "finding covered more than once")
    stats["coverage"] = round(sum(1 for i in brief["items"] if seen[i["id"]] >= 1) / max(len(brief["items"]), 1), 3)
    return {"ok": not V, "violations": V, "stats": stats}


def collections_counter():
    import collections
    return collections.Counter()


# ---------------------------------------------------------------- generation loop -------------------------------------
def generate_task(user, system, schema, check_fn, model, retries=2, seed=7, temperature=0.2, chat=llm.chat):
    """The retry loop shared by every task (report, fight note). check_fn(parsed) -> gate dict like check().
    Returns {'report', 'gate', 'attempts': [...], 'fallback': bool}. attempts[0] is the model's raw first try."""
    attempts, feedback = [], ""
    for k in range(retries + 1):
        msg = user + (f"\n\nYOUR PREVIOUS ANSWER BROKE THESE RULES, fix them and keep everything else:\n{feedback}" if feedback else "")
        parsed, raw, st = chat(model, system, msg, schema, temperature=temperature, seed=seed + k)
        gate = check_fn(parsed)
        attempts.append({"gate": gate, "stats": st, "raw": raw if not gate["ok"] else None})
        if gate["ok"]:
            return {"report": parsed, "gate": gate, "attempts": attempts, "fallback": False}
        feedback = "\n".join(f"- [{v['where']}] {v['type']}: {v['detail']}" for v in gate["violations"][:8])
    return {"report": None, "gate": attempts[-1]["gate"], "attempts": attempts, "fallback": True}


def schema_for(brief):
    """SCHEMA for one brief: a section the brief has no finding for may hold no entry (maxItems 0). Measured 2026-11-08 on stock Qwen3-8B:
    without this, 5 of 7 first-attempt 'ref' failures were an invented H1/H2 in 'lessons' for a brief with no H finding (a prompt rule did not stop it)."""
    schema = json.loads(json.dumps(SCHEMA))
    for sec, pre in SECTIONS.items():
        if not any(i["id"].startswith(pre) for i in brief["items"]):
            schema["properties"][sec]["maxItems"] = 0
    return schema


def generate(brief, vocab, model, retries=2, seed=7, temperature=0.2, chat=llm.chat):
    """Post-match report: same result and behaviour as before the loop was shared."""
    return generate_task(brief_text(brief), SYSTEM, schema_for(brief), lambda r: check(r, brief, vocab), model, retries, seed, temperature, chat)
