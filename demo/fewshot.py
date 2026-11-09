"""The few-shot baseline for the 300-brief comparison: the stock model with two fixed worked examples in its system prompt.

Examples come ONLY from the training examples (first-attempt gate passes, never a test item) and are chosen by a fixed rule, before the
comparison is run:
  report: one example whose brief has section H and one without; in each group the example whose brief length is closest to the group's
          median brief length (ties: smaller key).
  fight:  one example from a fight the player's side lost and one it won, by the same closest-to-median rule.
Written once to research/train/fewshot_v1.json (brief and answer text only, opaque keys, no identifiers) and read by eval_frozen.py.
Usage: python demo/fewshot.py   (after make_train_data.py)
"""
import json, statistics, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import trainkit

PATH = trainkit.PUBLIC / f"fewshot_{trainkit.VERSION}.json"
GROUPS = {   # (label, test on the brief text the user message holds)
    "report": [("with H", lambda u: "LESSONS FROM GAMES" in u), ("without H", lambda u: "LESSONS FROM GAMES" not in u)],
    "fight": [("lost", lambda u: "the enemy got more kills" in u), ("won", lambda u: "your side got more kills" in u)],
}


def choose(examples, task):
    """[{key, group, user, answer}] chosen from first-attempt examples of one task by the rule above. Pure."""
    first = sorted((e for e in examples if e["task"] == task and e["attempt"] == 1), key=lambda e: e["key"])
    out = []
    for label, test in GROUPS[task]:
        group = [e for e in first if test(e["messages"][1]["content"])]
        if not group:
            raise ValueError(f"no {task} training example in group {label!r}")
        med = statistics.median(len(e["messages"][1]["content"]) for e in group)
        best = min(group, key=lambda e: (abs(len(e["messages"][1]["content"]) - med), e["key"]))
        out.append({"key": best["key"], "group": label, "user": best["messages"][1]["content"], "answer": best["messages"][2]["content"]})
    return out


def system_prompt(task, chosen):
    """The task's own system prompt followed by the worked examples."""
    parts = [trainkit.TASKS[task]["system"], "",
             "WORKED EXAMPLES. Each shows a brief and an answer that passed every check. They are about OTHER games: never copy their "
             "numbers, names or findings; answer the new brief in the same way."]
    for n, ex in enumerate(chosen, start=1):
        parts += ["", f"EXAMPLE {n} BRIEF:", ex["user"], "", f"EXAMPLE {n} ANSWER:", ex["answer"]]
    return "\n".join(parts)


def load(path=PATH):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def main():
    exs = {t: trainkit.read_jsonl(trainkit.PRIVATE / f"train_{t}.jsonl") for t in trainkit.TASKS}
    test_keys = {k for t in trainkit.TASKS for k, _, _ in json.loads(trainkit.MANIFEST.read_text(encoding="utf-8"))["test"][t]}
    doc = {t: choose(exs[t], t) for t in trainkit.TASKS}
    if any(c["key"] in test_keys for t in doc for c in doc[t]):
        raise SystemExit("a few-shot example is a test item: refused")
    if trainkit.identifier_problems(doc):
        raise SystemExit("few-shot file refused by the identifier guard")
    PATH.parent.mkdir(parents=True, exist_ok=True)
    PATH.write_text(json.dumps(doc, indent=1, ensure_ascii=False), encoding="utf-8")
    for t in doc:
        print(t, [(c["group"], c["key"], len(c["user"])) for c in doc[t]], f"system prompt {len(system_prompt(t, doc[t]))} chars")


if __name__ == "__main__":
    main()
