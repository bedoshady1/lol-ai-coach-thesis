"""QLoRA fine-tuning of Qwen3-8B on the self-distilled examples (Unsloth, 4-bit base, LoRA adapters). Runs in the training venv only.

Data: PRIVATE/train_report.jsonl + train_fight.jsonl from make_train_data.py; first-attempt examples only by default (--max-attempt 1).
An example longer than --max-seq tokens (real Qwen3 tokenizer) is DROPPED and counted, never truncated (a cut answer would teach broken
JSON). Loss is on the assistant answer only (Unsloth train_on_responses_only). The rendered chat text must contain the empty think block
that Ollama's think:false inference uses; the run refuses to start otherwise.
Modes: --measure (token lengths only, no training), --smoke (50 longest examples, 20 steps: VRAM peak and seconds per step), full run.
Writes to --out: adapter/ (LoRA weights + tokenizer), train_log.jsonl (loss per logging step), summary.json (config, counts, VRAM, time).
Usage: <venv python> demo/train_qlora.py --out dataset/train/v1/run1 [--smoke | --measure] [--epochs 2] [--max-seq 2560]
"""
import argparse, json, math, pathlib, random, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import trainkit

BASE_MODEL = "unsloth/Qwen3-8B-unsloth-bnb-4bit"   # Unsloth's 4-bit Qwen3-8B (Apache 2.0); downloaded on first use (about 6 GB)
CONFIG = {   # all PROPOSED; ranges from the Unsloth docs ([S45]: 1-3 epochs, lr 2e-4, rank 16/32)
    "max_seq": 2560,          # measured: report prompt <= 1,406 est. tokens + answer <= 918 (+ H) -> worst sum about 2,484; see the plan
    "rank": 16, "alpha": 16, "dropout": 0.0,
    "target_modules": ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    "lr": 2e-4, "epochs": 2, "batch": 1, "grad_accum": 8, "warmup_steps": 10, "weight_decay": 0.01,
    "scheduler": "linear", "optim": "adamw_8bit", "seed": 3407, "logging_steps": 5,
}
USER_PART, ASSISTANT_PART = "<|im_start|>user\n", "<|im_start|>assistant\n"
EMPTY_THINK = "<think>\n\n</think>\n\n"


def load_examples(private, max_attempt=1, tasks=("report", "fight")):
    """Examples of the given tasks with attempt <= max_attempt, in file order."""
    out = []
    for t in tasks:
        out += [e for e in trainkit.read_jsonl(pathlib.Path(private) / f"train_{t}.jsonl") if e["attempt"] <= max_attempt]
    return out


def check_rendered(text):
    """Raise if the rendered chat text is not one system, one user and one assistant turn whose answer starts with the empty think block."""
    if text.count(ASSISTANT_PART) != 1 or text.count(USER_PART) != 1:
        raise ValueError("rendered example must hold exactly one user and one assistant turn")
    if not text.split(ASSISTANT_PART, 1)[1].startswith(EMPTY_THINK):
        raise ValueError("assistant turn does not start with the empty think block: the training text would not match Ollama's think:false prompt")
    return text


def fit(examples, n_tokens, max_seq):
    """(kept, dropped): an example whose token count exceeds max_seq is dropped, never truncated. n_tokens(example) -> int."""
    kept, dropped = [], []
    for e in examples:
        (kept if n_tokens(e) <= max_seq else dropped).append(e)
    return kept, dropped


def steps(n_examples, batch, grad_accum, epochs):
    return math.ceil(n_examples / (batch * grad_accum)) * epochs


def smoke_subset(examples, n_tokens, k=50):
    """The k LONGEST examples: the smoke run then measures the worst-case memory."""
    return sorted(examples, key=n_tokens, reverse=True)[:k]


def summary_lengths(lengths):
    s = sorted(lengths)
    pick = lambda p: s[min(len(s) - 1, int(p * len(s)))]
    return {"n": len(s), "median": pick(0.5), "p95": pick(0.95), "max": s[-1]} if s else {"n": 0}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--private", default=str(trainkit.PRIVATE))
    ap.add_argument("--data", help="a messages JSONL used as it is (e.g. research/train/notes_v2/train_notes_v2.jsonl); replaces train_report/train_fight")
    ap.add_argument("--max-attempt", type=int, default=1)
    ap.add_argument("--max-seq", type=int, default=CONFIG["max_seq"])
    ap.add_argument("--epochs", type=float, default=CONFIG["epochs"])
    ap.add_argument("--rank", type=int, default=CONFIG["rank"])
    ap.add_argument("--base", default=BASE_MODEL)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--measure", action="store_true")
    a = ap.parse_args()
    cfg = {**CONFIG, "max_seq": a.max_seq, "epochs": a.epochs, "rank": a.rank, "alpha": a.rank, "base": a.base, "max_attempt": a.max_attempt}
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    examples = trainkit.read_jsonl(a.data) if a.data else load_examples(a.private, a.max_attempt)
    cfg["data"] = a.data
    if not examples:
        raise SystemExit(f"no examples in {a.private}")

    from unsloth import FastLanguageModel                      # heavy imports only here, so the tests above run without them
    from unsloth.chat_templates import train_on_responses_only
    import torch
    from datasets import Dataset
    from trl import SFTTrainer, SFTConfig

    model, tokenizer = FastLanguageModel.from_pretrained(model_name=a.base, max_seq_length=a.max_seq, load_in_4bit=True, dtype=None)
    render = lambda e: check_rendered(tokenizer.apply_chat_template(e["messages"], tokenize=False, enable_thinking=False))
    cache = {}

    def n_tokens(e):
        k = id(e)
        if k not in cache:
            cache[k] = len(tokenizer(render(e), add_special_tokens=False)["input_ids"])
        return cache[k]

    lengths = {t: summary_lengths([n_tokens(e) for e in examples if e["task"] == t]) for t in sorted({e["task"] for e in examples})}
    kept, dropped = fit(examples, n_tokens, a.max_seq)
    print("token lengths (real tokenizer):", json.dumps(lengths), f"| kept {len(kept)}, dropped (> {a.max_seq}) {len(dropped)}")
    if a.measure:
        (out / "lengths.json").write_text(json.dumps({"lengths": lengths, "kept": len(kept), "dropped": len(dropped)}, indent=1), encoding="utf-8")
        return
    if len(dropped) > 0.02 * len(examples):
        raise SystemExit(f"{len(dropped)} examples (> 2%) are longer than {a.max_seq} tokens: decide before training (raise --max-seq after a smoke run, or shorten briefs)")
    data = smoke_subset(kept, n_tokens) if a.smoke else kept
    random.Random(cfg["seed"]).shuffle(data)
    ds = Dataset.from_list([{"text": render(e)} for e in data])

    model = FastLanguageModel.get_peft_model(model, r=cfg["rank"], lora_alpha=cfg["alpha"], lora_dropout=cfg["dropout"],
                                             target_modules=cfg["target_modules"], bias="none",
                                             use_gradient_checkpointing="unsloth", random_state=cfg["seed"])
    import inspect   # trl renamed max_seq_length -> max_length and tokenizer -> processing_class across versions
    seq_key = "max_seq_length" if "max_seq_length" in inspect.signature(SFTConfig).parameters else "max_length"
    tok_key = "tokenizer" if "tokenizer" in inspect.signature(SFTTrainer.__init__).parameters else "processing_class"
    args = SFTConfig(output_dir=str(out / "checkpoints"), dataset_text_field="text", **{seq_key: a.max_seq},
                     per_device_train_batch_size=cfg["batch"], gradient_accumulation_steps=cfg["grad_accum"],
                     warmup_steps=cfg["warmup_steps"], learning_rate=cfg["lr"], weight_decay=cfg["weight_decay"],
                     lr_scheduler_type=cfg["scheduler"], optim=cfg["optim"], seed=cfg["seed"], logging_steps=cfg["logging_steps"],
                     report_to="none", save_strategy="no",
                     **({"max_steps": 20} if a.smoke else {"num_train_epochs": cfg["epochs"]}))
    trainer = SFTTrainer(model=model, train_dataset=ds, args=args, **{tok_key: tokenizer})
    trainer = train_on_responses_only(trainer, instruction_part=USER_PART, response_part=ASSISTANT_PART)
    torch.cuda.reset_peak_memory_stats()
    t0 = time.time()
    trainer.train()
    secs = time.time() - t0
    log = [h for h in trainer.state.log_history if "loss" in h]
    with (out / "train_log.jsonl").open("w", encoding="utf-8") as fh:
        for h in log:
            fh.write(json.dumps(h) + "\n")
    model.save_pretrained(str(out / "adapter"))
    tokenizer.save_pretrained(str(out / "adapter"))
    done_steps = trainer.state.global_step
    summ = {"config": cfg, "smoke": a.smoke, "examples": len(data), "dropped_too_long": len(dropped), "lengths": lengths,
            "steps": done_steps, "seconds": round(secs), "seconds_per_step": round(secs / max(done_steps, 1), 2),
            "vram_peak_mb": torch.cuda.max_memory_reserved() // 2**20, "final_loss": log[-1]["loss"] if log else None,
            "planned_full_steps": steps(len(kept), cfg["batch"], cfg["grad_accum"], cfg["epochs"])}
    (out / "summary.json").write_text(json.dumps(summ, indent=1), encoding="utf-8")
    print(json.dumps(summ, indent=1))
    if summ["final_loss"] is not None and summ["final_loss"] < 0.2 and not a.smoke:
        print("NOTE: final training loss below 0.2: the Unsloth docs call this a likely sign of overfitting ([S45]); check the comparison closely")


if __name__ == "__main__":
    main()
