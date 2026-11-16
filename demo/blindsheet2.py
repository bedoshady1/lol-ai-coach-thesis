"""Blinded comparison sheet for the owner (rule v2, point 5): 20 of the 100 frozen test fights, each with the fact sheet and two notes (tuned and
stock, random order, no labels). The answer key goes to a separate private file and is opened only after every mark is given.

    python demo/blindsheet2.py --a p5_tuned --b p5_stock [--n 20] [--seed 5]

Writes research/train/blind_sheet_v2.md (NOT committed: it is the owner's working sheet) and dataset/train/v2/blind_key_v2.json (private).
A note is the first attempt's parsed answer; a first attempt that did not parse is shown as "(no valid answer)". Both notes are shown even when
the gate rejected them, because the owner judges what a user would see before the gate retries.
"""
import argparse, json, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "vision"))
import compare_runs, fightsheet, fight2set, trainkit

OUT = trainkit.PUBLIC / f"blind_sheet_v{fight2set.VERSION}.md"
KEY = fight2set.PRIVATE / f"blind_key_v{fight2set.VERSION}.json"


def render_note(note):
    if not isinstance(note, dict) or not note.get("headline"):
        return "(no valid answer)"
    lines = [f"**{note.get('headline', '')}**", ""]
    for f in note.get("factors", []):
        if isinstance(f, dict):
            lines.append(f"- [{', '.join(f.get('refs', []))}] {f.get('text', '')}")
    if note.get("verdict"):   # v4 notes
        lines += ["", f"*Verdict:* {str(note['verdict']).replace('_', ' ')}"]
    lines += ["", f"*Coach's read:* {note.get('read', '')}", ""] + ([f"*What you could have done differently:* {' '.join(note['advice'])}", ""] if note.get("advice") else []) + ["*Check in the clip:* " + " / ".join(note.get("check", []))]
    if note.get("encouragement"):
        lines += ["", f"*Encouragement:* {note['encouragement']}"]
    return "\n".join(lines)


def pick(keys, n, seed):
    """n keys chosen by a fixed seed, kept in test order. Pure."""
    rng = random.Random(seed)
    chosen = set(rng.sample(sorted(keys), min(n, len(keys))))
    return [k for k in keys if k in chosen]


def build(rows, a_rows, b_rows, a_tag, b_tag, n, seed, shown="first"):
    """(markdown, key). rows: frozen test rows in order; a_rows/b_rows: {(key, 1): record}. The A/B order is drawn per item from the seed."""
    field = "first_output" if shown == "first" else "final_output"
    ok = (lambda rec: True) if shown == "first" else (lambda rec: rec.get("final_ok") is True)   # "final": only fights where BOTH notes are the accepted ones a user would see
    keys = [r["key"] for r in rows if (r["key"], 1) in a_rows and (r["key"], 1) in b_rows and ok(a_rows[(r["key"], 1)]) and ok(b_rows[(r["key"], 1)])]
    by_key = {r["key"]: r for r in rows}
    rng = random.Random(seed + 1)
    md = ["# Blinded comparison: which note is better?\n",
          "For each fight read the FACTS, then NOTE A and NOTE B (in random order, no labels). Mark which one you would rather show a player, or TIE.",
          "Think about: does it read this fight, not a generic one? Is each factor supported by the facts? Is the coach's read sensible, and is the advice something you could really do differently? Would you want the questions asked?\n"]
    key = {"a": a_tag, "b": b_tag, "items": []}
    for i, k in enumerate(pick(keys, n, seed), start=1):
        flip = rng.random() < 0.5
        first, second = (b_rows, a_rows) if flip else (a_rows, b_rows)
        key["items"].append({"n": i, "key": k, "note_a": b_tag if flip else a_tag, "note_b": a_tag if flip else b_tag})
        r = by_key[k]
        md += [f"\n## Fight {i} ({r['role']})\n", "```", fightsheet.sheet_text(r["sheet"]), "```\n",
               "### NOTE A\n", render_note(first[(k, 1)].get(field)), "\n### NOTE B\n", render_note(second[(k, 1)].get(field)),
               "\n**Better: A / B / TIE**   comment:\n"]
    return "\n".join(md), key


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", default="p5_tuned")
    ap.add_argument("--b", default="p5_stock")
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--seed", type=int, default=5)
    ap.add_argument("--shown", choices=["first", "final"], default="first", help="final = the accepted note after retries, only fights where both models passed the gate (rule v3)")
    ap.add_argument("--suffix", default="", help="added to the output file names, e.g. _fewshot for a second sheet")
    ap.add_argument("--eval-dir", default=str(trainkit.ROOT / "research" / "llm_eval"))
    x = ap.parse_args()
    rows = fight2set.load_test()
    load = lambda tag: compare_runs.load(pathlib.Path(x.eval_dir) / f"{tag}_fight2.jsonl")
    md, key = build(rows, load(x.a), load(x.b), x.a, x.b, x.n, x.seed, x.shown)
    out, kf = OUT.with_name(f"blind_sheet_v{fight2set.VERSION}{x.suffix}.md"), KEY.with_name(f"blind_key_v{fight2set.VERSION}{x.suffix}.json")
    out.write_text(md, encoding="utf-8")
    kf.write_text(json.dumps(key, indent=1), encoding="utf-8")
    print(f"wrote {out} ({len(key['items'])} fights); key in {kf} (do not open before the marks are given)")


if __name__ == "__main__":
    main()
