"""Figures for Chapter 5 of interim report 2, drawn from our own logs (no numbers typed by hand).

 fig_gate_pass.png   first-attempt gate pass of tuned / stock / few-shot models in each experiment (research/llm_eval/p4..p7 records)
 fig_training_loss.png  training loss of the four QLoRA runs (dataset/train/*/run*/train_log.jsonl)
Run: python report2/make_figures.py   (prints every number it plots so they can be checked against the text)"""
import json, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = pathlib.Path(__file__).parent / "figures"
OUT.mkdir(exist_ok=True)
EV = ROOT / "research" / "llm_eval"
BLUE, ORANGE, GREY = "#2a6fdb", "#d9730d", "#8a867d"


def rate(tag):
    rows = [json.loads(l) for l in (EV / f"{tag}.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    rows = [r for r in rows if "error" not in r]
    return sum(1 for r in rows if r["first_ok"]), len(rows)


def gate_pass():
    exps = [("Reports\n(v1, 300)", "p4_{}_report"), ("Fight notes\nold style\n(v1, 300)", "p4_{}_fight"), ("Fight notes\nv2 (100)", "p5_{}_fight2"),
            ("Fight notes\nv3 (100)", "p6_{}_fight2"), ("Fight notes\nv4 (100)", "p7_{}_fight2")]
    models = [("tuned", "Tuned Qwen3-4B (Q8_0)", BLUE), ("stock", "Stock Qwen3-8B (Q4_K_M)", ORANGE), ("fewshot", "Stock + worked examples", GREY)]
    fig, ax = plt.subplots(figsize=(9.2, 4.4), dpi=200)
    w = 0.26
    print("first-attempt gate pass (passes / items):")
    for j, (key, label, col) in enumerate(models):
        vals = []
        for name, pat in exps:
            ok, n = rate(pat.format(key))
            vals.append(100 * ok / n)
            print(f"  {name.replace(chr(10), ' ')} | {key}: {ok}/{n} = {100 * ok / n:.1f}%")
        xs = [i + (j - 1) * w for i in range(len(exps))]
        bars = ax.bar(xs, vals, w, label=label, color=col)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 1.2, f"{v:.0f}", ha="center", fontsize=8)
    ax.set_xticks(range(len(exps)))
    ax.set_xticklabels([e[0] for e in exps], fontsize=8.5)
    ax.set_ylabel("first attempt passes the gate (%)")
    ax.set_ylim(0, 108)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=8.5, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.12))
    fig.tight_layout()
    fig.savefig(OUT / "fig_gate_pass.png")
    plt.close(fig)


def gate_pass_bw():
    """Black-and-white version for the presentation (solid black, grey, hatched white), larger type."""
    exps = [("Reports\n(300)", "p4_{}_report"), ("Fight notes\nold style (300)", "p4_{}_fight"), ("Fight notes\nv2 (100)", "p5_{}_fight2"),
            ("Fight notes\nv3 (100)", "p6_{}_fight2"), ("Fight notes\nv4 (100)", "p7_{}_fight2")]
    models = [("tuned", "Tuned Qwen3-4B", "#111111", None), ("stock", "Stock Qwen3-8B", "#9A9A9A", None), ("fewshot", "Stock + examples", "#FFFFFF", "////")]
    fig, ax = plt.subplots(figsize=(11, 5.6), dpi=200)
    w = 0.27
    for j, (key, label, col, hatch) in enumerate(models):
        vals = []
        for name, pat in exps:
            ok, n = rate(pat.format(key))
            vals.append(100 * ok / n)
        xs = [i + (j - 1) * w for i in range(len(exps))]
        bars = ax.bar(xs, vals, w, label=label, color=col, edgecolor="#111111", linewidth=1.4, hatch=hatch)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v:.0f}", ha="center", fontsize=13, fontweight="bold")
    ax.set_xticks(range(len(exps)))
    ax.set_xticklabels([e[0] for e in exps], fontsize=13)
    ax.set_ylabel("first attempt passes the gate (%)", fontsize=14)
    ax.tick_params(axis="y", labelsize=13)
    ax.set_ylim(0, 112)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=13, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.13))
    fig.tight_layout()
    fig.savefig(OUT / "fig_gate_pass_bw.png")
    plt.close(fig)


def training_loss():
    runs = [("v1: reports and old-style fight notes (2,000 examples, 500 steps)", "v1/run1", BLUE), ("v2: 200 fight notes (75 steps)", "v2/run2", GREY),
            ("v3: 200 fight notes with advice (75 steps)", "v3/run3", "#7a5aa6"), ("v4: 400 verdict notes (150 steps)", "v4/run7", ORANGE)]
    fig, ax = plt.subplots(figsize=(8.6, 4.0), dpi=200)
    print("training loss (first logged, last logged, steps):")
    for label, path, col in runs:
        rows = [json.loads(l) for l in (ROOT / "dataset" / "train" / path / "train_log.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
        pts = [(r["step"], r["loss"]) for r in rows if "loss" in r and "step" in r]
        print(f"  {path}: first {pts[0][1]:.3f}, last {pts[-1][1]:.3f}, last step {pts[-1][0]}")
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=col, lw=2, label=label)
    ax.set_xlabel("training step")
    ax.set_ylabel("training loss")
    ax.set_yscale("log")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "fig_training_loss.png")
    plt.close(fig)


if __name__ == "__main__":
    gate_pass()
    gate_pass_bw()
    training_loss()
    print("wrote", OUT)
