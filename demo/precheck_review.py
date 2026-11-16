"""Pre-check v4 notes against fightnote4.check_note4 using sheets rebuilt from the review markdown (no pool on this machine).

Usage: python demo/precheck_review.py research/train/notes_v4/review_batchN.md research/train/notes_v4/batchNN.json
The review file shows the compact sheet (caveat brackets removed; they hold no numbers), so numbers and names match the real sheet;
the restatement check sees slightly fewer sheet words than on the PC. Final check: `notepool.py check` on the PC.
"""
import json, pathlib, re, sys
ROOT = str(pathlib.Path(__file__).resolve().parent.parent)
sys.path[:0] = [ROOT + "/demo", ROOT + "/vision"]
import trainkit, fightnote4 as n4
from fightsheet import _nums

KIND = {"context": "ctx", "may have worked against your side": "cause", "may have helped your side": "help"}
BOILER = ("exact, from level-up events interpolated between minute snapshots positions are interpolated between minute snapshots, so this is approximate "
          "counts only; where the wards were placed is not in the data small numbers can mean a champion was already hurt, but health itself is not in the data "
          "your death position is exact; your teammates' positions are interpolated between minute snapshots, and a teammate killed in the last half minute is not counted")


def sheets_from_review(path, vocab):
    text = open(path, encoding="utf-8").read()
    out = {}
    for m in re.finditer(r"## Item (\d+) \((\w+)\)\s+```\n(.*?)```", text, re.S):
        n, block = int(m.group(1)), m.group(3)
        ctx = re.search(r"FIGHT: (.*)", block).group(1)
        items = []
        for fm in re.finditer(r"^  (F\d+) \[([^\]]+)\]: (.*)$", block, re.M):
            t = fm.group(3)
            theme = "died_alone" if "no teammate was within" in t else "absent" if "took no part in it" in t else "edge" if "Judged on levels and gold alone" in t else "?"
            items.append({"id": fm.group(1), "kind": KIND[fm.group(2)], "theme": theme, "text": t, "numbers": sorted(set(_nums(t))), "names": sorted(vocab.find(t))})
        first = float(re.search(r"came at minute ([\d.]+)", ctx).group(1))
        outcome = "won" if "your side got more kills" in ctx else "lost" if "the enemy got more kills" in ctx else "even"
        f1 = next(i["text"] for i in items if i["id"] == "F1")
        deaths = int(re.search(r"deaths in it: \d+, \d+ and (\d+)", f1).group(1))
        e = next((i["text"] for i in items if i["theme"] == "edge"), None)
        edge = None
        if e:
            side = "even" if "about even" in e else "us" if "your side had" in e else "them"
            strength = "even" if side == "even" else "clear" if "a clear edge" in e else "slight"
            n_us = int(re.search(r"gold on your side \((\d+) champion", e).group(1))
            n_them = int(re.search(r"gold on the enemy side \((\d+)\)", e).group(1))
            edge = {"side": side, "strength": strength, "n_us": n_us, "n_them": n_them}
        me = re.search(r"you played (.+?)(?: \(|\.)", ctx).group(1)
        out[n] = {"context": ctx + " " + BOILER, "outcome": outcome, "edge": edge, "died": deaths > 0, "involved": True,
                  "far": any(i["theme"] == "absent" for i in items), "ctx_numbers": sorted({first, float(round(first))}), "ctx_names": [me],
                  "items": items, "hints": []}
    return out


if __name__ == "__main__":
    vocab = trainkit.vocab_for("16.20")
    sheets = sheets_from_review(sys.argv[1], vocab)
    notes = json.load(open(sys.argv[2], encoding="utf-8"))
    ok = 0
    for e in notes:
        g = n4.check_note4(e["note"], sheets[e["n"]], vocab)
        ok += g["ok"]
        print(f"item {e['n']:>2}: {'pass' if g['ok'] else 'FAIL'}", "" if g["ok"] else [(v["where"], v["type"], v["detail"]) for v in g["violations"]])
    print(f"{ok}/{len(notes)} pass")
