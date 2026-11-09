"""Merge the LoRA adapter into Qwen3-8B and export it for Ollama (training venv only; needs the GPU and Unsloth, so it has no unit test).
Route A (default): Unsloth writes a Q4_K_M GGUF directly (it builds llama.cpp itself; on Windows this needs CMake and a C++ compiler and may fail).
Route B (--merged-only): write the merged 16-bit model (about 16 GB) and convert it with a llama.cpp release (see the plan, Task 5).
Usage: <venv python> demo/export_gguf.py --adapter dataset/train/v1/run1/adapter --out dataset/train/v1/gguf [--merged-only]
"""
import argparse


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--adapter", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-seq", type=int, default=2560)
    ap.add_argument("--merged-only", action="store_true")
    a = ap.parse_args()
    from unsloth import FastLanguageModel
    model, tokenizer = FastLanguageModel.from_pretrained(model_name=a.adapter, max_seq_length=a.max_seq, load_in_4bit=True, dtype=None)
    if a.merged_only:
        model.save_pretrained_merged(a.out, tokenizer, save_method="merged_16bit")
    else:
        model.save_pretrained_gguf(a.out, tokenizer, quantization_method="q4_k_m")   # same quantisation as stock qwen3:8b in Ollama
    print(f"written to {a.out}")


if __name__ == "__main__":
    main()
