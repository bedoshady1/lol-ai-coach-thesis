"""Tests for the pure parts of train_qlora.py and train_env_check.py. No GPU, no Unsloth, no model download."""
import json, pathlib, sys, tempfile
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import train_env_check, train_qlora, testkit

GOOD = ("<|im_start|>system\nS<|im_end|>\n<|im_start|>user\nBRIEF<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"
        '{"a": 1}<|im_end|>\n')


def test_rendered_example_must_have_one_turn_each_and_the_empty_think_block():
    assert train_qlora.check_rendered(GOOD) == GOOD
    for bad in (GOOD.replace("<think>\n\n</think>\n\n", ""), GOOD + "<|im_start|>assistant\n<think>\n\n</think>\n\n{}"):
        try:
            train_qlora.check_rendered(bad)
        except ValueError:
            continue
        raise AssertionError("accepted a wrongly rendered example")


def test_long_examples_are_dropped_never_truncated():
    exs = [{"n": 100}, {"n": 2600}, {"n": 2560}]
    kept, dropped = train_qlora.fit(exs, lambda e: e["n"], 2560)
    assert kept == [{"n": 100}, {"n": 2560}] and dropped == [{"n": 2600}] and exs[1] == {"n": 2600}


def test_examples_filter_by_attempt_and_smoke_takes_the_longest():
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        (d / "train_report.jsonl").write_text("".join(json.dumps({"task": "report", "attempt": a, "n": n}) + "\n" for a, n in ((1, 5), (2, 9), (1, 7))), encoding="utf-8")
        (d / "train_fight.jsonl").write_text(json.dumps({"task": "fight", "attempt": 1, "n": 3}) + "\n", encoding="utf-8")
        first = train_qlora.load_examples(d)
        assert [e["n"] for e in first] == [5, 7, 3] and len(train_qlora.load_examples(d, max_attempt=3)) == 4
        assert [e["n"] for e in train_qlora.smoke_subset(first, lambda e: e["n"], k=2)] == [7, 5]


def test_step_count_and_length_summary():
    assert train_qlora.steps(2000, 1, 8, 2) == 500 and train_qlora.steps(1001, 1, 8, 1) == 126
    assert train_qlora.summary_lengths([5, 1, 3]) == {"n": 3, "median": 3, "p95": 5, "max": 5}


def info(**kw):
    base = {"python": (3, 12, 9), "versions": {"torch": "2.7.1", "unsloth": "2026.10.1", "trl": "0.22.0", "transformers": "4.56.2",
                                                 "peft": "0.17.0", "bitsandbytes": "0.47.0"},
            "cuda": True, "free_mb": 7000, "total_mb": 8192, "gpu_processes": [], "ollama_loaded": []}
    return {**base, **kw}


def test_env_check_passes_a_ready_machine_and_names_each_problem():
    assert all(ok for ok, _ in train_env_check.evaluate(info()))
    fails = lambda i: [m for ok, m in train_env_check.evaluate(i) if not ok]
    assert any("free GPU memory 5000" in m for m in fails(info(free_mb=5000)))
    assert any("Ollama holds" in m for m in fails(info(ollama_loaded=["qwen3:8b"])))
    assert any("unsloth MISSING" in m for m in fails(info(versions={**info()["versions"], "unsloth": None})))
    assert any("transformers >= 4.51" in m for m in fails(info(versions={**info()["versions"], "transformers": "4.50.2"})))
    assert any(m.startswith("python 3.13") for m in fails(info(python=(3, 13, 2))))
    assert any("CUDA NOT" in m for m in fails(info(cuda=False)))


testkit.run(globals())
