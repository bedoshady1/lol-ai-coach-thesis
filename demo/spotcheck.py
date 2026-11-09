"""Owner spot check (spec 4.5): fight notes of stock and tuned qwen3:8b for the 11 labelled pilot fights, on one markdown sheet where the
owner marks each chosen factor as reasonable / debatable / wrong. The two notes of a fight are shown as "Note 1" and "Note 2" in an order
drawn per fight from a fixed seed, so the owner does not know which model wrote which; the key is written to a separate file.

Inputs (read-only): research/vision_eval/sets/pilot.json (the 11 fight ids), research/vision_eval/fights/EUN1_4019803525.json (fight
windows and the player's champion and team; committed, no identifiers), demo/live_cache/EUN1_4019803525.match/.timeline.json.gz (private).
Usage: python demo/spotcheck.py notes --model qwen3:8b --tag p4_stock      (model needed)
       python demo/spotcheck.py notes --model coach-qwen3-8b-v1 --tag p4_tuned
       python demo/spotcheck.py sheet --a p4_stock --b p4_tuned               (no model)
"""
import argparse, gzip, json, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "vision"))
import fightfacts, fightrules, llm, trainkit

EVAL = trainkit.ROOT / "research" / "vision_eval"
CACHE = trainkit.ROOT / "demo" / "live_cache"
SEED = "plan4-spotcheck-v1"


def pilot_briefs(eval_dir=EVAL, cache=CACHE, vocab_for=trainkit.vocab_for):
    """[(fight_id, brief, patch)] for the pilot set, in set order. The player is found by champion and team from the fight file."""
    ids = json.loads((pathlib.Path(eval_dir) / "sets" / "pilot.json").read_text(encoding="utf-8"))["fights"]
    mid = ids[0].rsplit("_F", 1)[0]
    plan = json.loads((pathlib.Path(eval_dir) / "fights" / f"{mid}.json").read_text(encoding="utf-8"))
    match = json.loads(gzip.open(pathlib.Path(cache) / f"{mid}.match.json.gz").read())
    tl = json.loads(gzip.open(pathlib.Path(cache) / f"{mid}.timeline.json.gz").read())
    me = plan["roster"]
    pid = next(p["participantId"] for p in match["info"]["participants"] if p["championName"] == me["player"] and str(p["teamId"]) == me["player_team"])
    vocab = vocab_for(plan["patch"])
    windows = {w["fight_id"]: w for w in plan["fights"]}
    out = []
    for fid in ids:
        brief = fightrules.make_fight_brief(fightfacts.fight_facts(match, tl, pid, windows[fid]), vocab)
        if brief:
            out.append((fid, brief, plan["patch"]))
    return out


def notes_path(tag):
    return trainkit.PUBLIC / f"spotcheck_{tag}.jsonl"


def render_sheet(fights, notes_a, notes_b, tag_a, tag_b, seed=SEED):
    """(markdown, key). fights: [(fight_id, brief)]; notes_x: {fight_id: note or None}. Pure."""
    lines = ["# Spot check of fight notes (Plan 4)", "",
             "For every factor a note chose, tick ONE box: **reasonable** (a fair main factor for this fight), **debatable** (defensible, "
             "but not what you would pick first), **wrong** (does not fit this fight). The two notes are in random order per fight.", ""]
    key = {}
    for fid, brief in fights:
        first_a = random.Random(f"{seed}|{fid}").random() < 0.5
        order = [(tag_a, notes_a.get(fid)), (tag_b, notes_b.get(fid))] if first_a else [(tag_b, notes_b.get(fid)), (tag_a, notes_a.get(fid))]
        key[fid] = {"Note 1": order[0][0], "Note 2": order[1][0]}
        by_id = {i["id"]: i for i in brief["items"]}
        lines += [f"## {fid}", "", "```", fightrules.fight_brief_text(brief), "```", ""]
        for n, (_, note) in enumerate(order, start=1):
            lines.append(f"**Note {n}**")
            if not isinstance(note, dict) or not note.get("factors"):
                lines += ["", "(no note passed the gate)", ""]
                continue
            lines.append("")
            for f in note["factors"]:
                label = by_id.get(f.get("ref"), {}).get("text", "?")
                lines.append(f"- {f.get('ref')} ({label[:80]}): {f.get('text')}")
                lines.append("  - [ ] reasonable  [ ] debatable  [ ] wrong")
            lines += [f"- link: {note.get('link')}", f"- unknown: {note.get('unknown')}", ""]
    return "\n".join(lines) + "\n", key


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("notes")
    n.add_argument("--model", required=True)
    n.add_argument("--tag", required=True)
    n.add_argument("--seed", type=int, default=11)
    s = sub.add_parser("sheet")
    s.add_argument("--a", required=True)
    s.add_argument("--b", required=True)
    a = ap.parse_args()
    fights = pilot_briefs()
    if a.cmd == "notes":
        path = notes_path(a.tag)
        path.unlink(missing_ok=True)
        for i, (fid, brief, patch) in enumerate(fights):
            res, raws = trainkit.run_task("fight", brief, trainkit.vocab_for(patch), a.model, llm.chat, seed=a.seed + i)
            trainkit.append_jsonl(path, {"fight_id": fid, "first_ok": res["attempts"][0]["gate"]["ok"], "final_ok": not res["fallback"], "note": res["report"]})
            print(fid, "first_ok" if res["attempts"][0]["gate"]["ok"] else "first_FAIL", "final_ok" if not res["fallback"] else "no gate pass")
        return
    load = lambda tag: {r["fight_id"]: r["note"] for r in trainkit.read_jsonl(notes_path(tag))}
    md, key = render_sheet([(f, b) for f, b, _ in fights], load(a.a), load(a.b), a.a, a.b)
    (trainkit.PUBLIC / "spotcheck_sheet_v1.md").write_text(md, encoding="utf-8")
    (trainkit.PUBLIC / "spotcheck_key_v1.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    print(f"sheet: {len(fights)} fights -> {trainkit.PUBLIC / 'spotcheck_sheet_v1.md'} (key in spotcheck_key_v1.json: do not open before marking)")


if __name__ == "__main__":
    main()
