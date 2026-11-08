"""Shared pieces for Plan 4 (freeze, training data, comparison): paths, opaque keys, the identifier guard, the two tasks, token estimate.

Private (git-ignored, under dataset/): frozen briefs with their match ids, the private index of generated examples, the training JSONL,
adapters and GGUF files. Public (committed, research/train/): the manifest with opaque keys and brief hashes, the keep-or-drop rule,
stats, the few-shot examples, the spot-check sheet. No committed file and no training text holds a match id, puuid or Riot ID.
"""
import hashlib, json, os, pathlib, re
import coach, fightnote, fightrules, rankbands

ROOT = pathlib.Path(__file__).resolve().parent.parent
VERSION = "v1"
PRIVATE = pathlib.Path(os.environ.get("PLAN4_PRIVATE_DIR") or ROOT / "dataset" / "train" / VERSION)
PUBLIC = pathlib.Path(os.environ.get("PLAN4_PUBLIC_DIR") or ROOT / "research" / "train")
MANIFEST = PUBLIC / f"freeze_{VERSION}.json"
SALT = f"plan4-{VERSION}"

ID_PATTERNS = {   # identifier-like strings that must never appear in a training example or a committed file
    "riot id": re.compile(r"\w+#\w+"),
    "puuid-like": re.compile(r"[A-Za-z0-9_-]{60,}"),
    "match id": re.compile(r"\b[A-Z]{2,4}\d?_\d{6,}\b"),
}

TASKS = {   # everything a task needs; the prompt, schema, brief text and gate are the existing ones, never copies
    "report": {"system": coach.SYSTEM, "schema": coach.SCHEMA, "schema_for": coach.schema_for, "text": coach.brief_text, "check": coach.check},
    "fight": {"system": fightnote.SYSTEM, "schema": fightnote.SCHEMA, "schema_for": lambda brief: fightnote.SCHEMA,
              "text": fightrules.fight_brief_text, "check": fightnote.check_note},
}


def opaque(mid):
    """Committed stand-in for a match id (anyone holding the private index can map it back; nobody else can)."""
    return hashlib.sha256(mid.encode()).hexdigest()[:16]


def order_key(mid, salt=SALT):
    """Deterministic shuffle key: sorting by it orders the brief set the same way on every machine."""
    return hashlib.sha256(f"{salt}|{mid}".encode()).hexdigest()


def sha(text):
    """First 32 hex characters of sha256 (a full 64-character hash would look like a puuid to the identifier guard)."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:32]


def identifier_problems(obj):
    """[] when obj is clean; else a list of problems (dict keys like puuid/riotId, puuid-like values, Riot IDs, match ids)."""
    problems = []
    try:
        rankbands.assert_clean(obj)
    except ValueError as e:
        problems.append(str(e))
    text = obj if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False)
    for name, rx in ID_PATTERNS.items():
        m = rx.search(text)
        if m:
            problems.append(f"{name}: {m.group(0)[:24]!r}")
    return problems


def est_tokens(prompt_chars, output_chars):
    """Token estimate from characters. Ratios are the LOWEST characters-per-token seen in the day-1 Qwen3-8B records (Ollama's own counts):
    prompt 3.89 (fight) to 3.94 (report), output JSON 2.66; rounded down to 3.9 and 2.6 so the estimate errs high. Not the real tokenizer."""
    return round(prompt_chars / 3.9 + output_chars / 2.6)


def read_jsonl(path):
    """Records of a JSONL file; a cut-off last line (a run killed mid-write) is skipped."""
    p = pathlib.Path(path)
    if not p.exists():
        return []
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try:
                out.append(json.loads(line))
            except ValueError:
                pass
    return out


def append_jsonl(path, rec):
    p = pathlib.Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")


def load_frozen(split, task, private=None, manifest=None):
    """Frozen items of one split and task, in manifest order. Refuses items whose brief text no longer matches the committed hash
    (the private file was rebuilt with different code) and test items that are not in the manifest."""
    private = pathlib.Path(private or PRIVATE)
    man = json.loads(pathlib.Path(manifest or MANIFEST).read_text(encoding="utf-8"))
    items = [r for r in read_jsonl(private / f"frozen_{split}.jsonl") if r["task"] == task]
    if split == "test":
        want = {k: h for k, _, h in man["test"][task]}
        for r in items:
            if want.get(r["key"]) != sha(TASKS[task]["text"](r["brief"])):
                raise ValueError(f"test item {r['key']} does not match the committed manifest: rebuild nothing, restore the frozen file")
        if len(items) != len(want):
            raise ValueError(f"{len(items)} {task} test items in the private file, {len(want)} in the manifest")
    else:
        train_keys = set(man["train_matches"])
        if any(r["key"] not in train_keys for r in items):
            raise ValueError("a training item is not in the committed training list")
    return items


_vocabs = {}


def vocab_for(patch):
    """Gate vocabulary for a patch ('16.19'), built once (coach.make_vocab: champions, completed items, runes, spells, boots, Q/W/E)."""
    if patch not in _vocabs:
        from items import load_items
        _vocabs[patch] = coach.make_vocab(load_items(patch)[0])
    return _vocabs[patch]


def capturing(chat):
    """Wrap a chat function so the raw text of every call is kept (generate_task stores the raw text only for failed attempts)."""
    raws = []

    def wrapped(*args, **kwargs):
        out = chat(*args, **kwargs)
        raws.append(out[1])
        return out
    wrapped.raws = raws
    return wrapped


def run_task(task, brief, vocab, model, chat, system=None, retries=2, seed=7, temperature=0.2):
    """One generation through the existing retry loop (coach.generate_task). Returns (result, raw texts of every attempt)."""
    T = TASKS[task]
    cap = capturing(chat)
    res = coach.generate_task(T["text"](brief), system or T["system"], T["schema_for"](brief), lambda r: T["check"](r, brief, vocab),
                              model, retries, seed, temperature, cap)
    return res, cap.raws
