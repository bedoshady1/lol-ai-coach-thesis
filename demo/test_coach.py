"""Unit tests for the grounding gate (no model needed): a faithful report must pass; each kind of flaw must be caught."""
import copy, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from analyze import analyze, load
from items import load_items
from engine import rules, pick, classify_items, RAW
import coach

seed = load(RAW / "league_entries_sample.json")[0]["puuid"]
import baseline_lookup
for mid in ("EUW1_7703819561", "EUW1_7844667762", "EUW1_7866570035"):  # first demo game where at least one build check fires (they are data-driven now)
    m = load(RAW / f"{mid}_match.json")
    db, _ = load_items(m["info"]["gameVersion"])
    facts = analyze(m, load(RAW / f"{mid}_timeline.json"), seed, db)
    facts["params"]["cp1b"] = 20
    facts["baseline"] = baseline_lookup.context(facts)  # the data-driven build checks need the baseline, as in engine.build_entry
    ins = classify_items(rules(facts))
    vocab = coach.Vocab(db)
    brief = coach.make_brief(facts, ins, vocab, pick)
    if any(i["id"].startswith("B") for i in brief["items"]):
        break
by = {i["id"]: i for i in brief["items"]}
print("brief ids:", list(by))


def faithful():
    """A report built from the brief's own sentences (what a perfectly faithful model would return)."""
    r = {"opening": f"Tough game, but there is a lot to build on, {brief['context'].split('.')[0].split(' (')[0]}.", "closing": "Keep going, you are close to a breakthrough.",
         "went_well": [], "team_context": [], "work_on": [], "build_checks": []}
    for i in brief["items"]:
        sec = {"G": "went_well", "C": "team_context", "T": "work_on", "B": "build_checks"}[i["id"][0]]
        e = {"ref": i["id"], "text": i["text"]}
        if sec == "work_on":
            e["title"] = i["title"] or "Focus"
        r[sec].append(e)
    return r


def run(name, mutate, expect_type):
    r = copy.deepcopy(faithful())
    mutate(r)
    g = coach.check(r, brief, vocab)
    types = {v["type"] for v in g["violations"]}
    ok = (expect_type in types) if expect_type else g["ok"]
    print(("PASS" if ok else "FAIL"), "-", name, "| violations:", sorted(types) or "none")
    return ok


results = []
results.append(run("faithful report passes", lambda r: None, None))
first_good = next(i for i in brief["items"] if i["id"].startswith("G") and i["numbers"])
n0 = first_good["numbers"][0]
results.append(run("invented number caught", lambda r: r["went_well"][0].update(text=r["went_well"][0]["text"] + " You also got 99 assists."), "number"))
results.append(run("number from another finding caught (per-finding scoping)", lambda r: r["went_well"][0].update(text="You had 4,536 gold of impact."), "number"))
results.append(run("invented item caught", lambda r: r["build_checks"][0].update(text=r["build_checks"][0]["text"] + " Consider Rabadon's Deathcap."), "name"))
results.append(run("invented champion caught", lambda r: r["team_context"][0].update(text=r["team_context"][0]["text"] + " Yasuo ran it down."), "name"))
results.append(run("blame caught", lambda r: r["team_context"][0].update(text="Your teammates were trash and fed the enemy."), "tone"))
results.append(run("ordering language caught", lambda r: r["work_on"][0].update(text="You must always buy boots first."), "tone"))
results.append(run("number word caught", lambda r: r["work_on"][0].update(text="Try these three things next game."), "number_word"))
results.append(run("missing finding caught", lambda r: r["went_well"].pop(), "coverage"))
results.append(run("duplicate finding caught", lambda r: r["went_well"].append(copy.deepcopy(r["went_well"][0])), "coverage"))
results.append(run("unknown ref caught", lambda r: r["went_well"][0].update(ref="G99"), "ref"))
results.append(run("too long caught", lambda r: r["went_well"][0].update(text=" ".join(["word"] * 80)), "too_long"))
results.append(run("number in opening caught", lambda r: r.update(opening="You dealt 13,084 damage."), "number"))
# display names: match data says MonkeyKing, players say Wukong
ok = vocab.display("MonkeyKing took the lane") == "Wukong took the lane"
print(("PASS" if ok else "FAIL"), "- champion id shown as display name")
results.append(ok)
print(f"\n{sum(results)}/{len(results)} tests passed")
sys.exit(0 if all(results) else 1)
