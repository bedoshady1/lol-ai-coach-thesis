"""Merge the QLoRA adapter into the 16-bit Qwen3-4B with plain PEFT (training venv). Unsloth refused to merge into the nf4 copy, so this loads the
16-bit base from dataset/train/v1/qwen3-4b-16bit, applies the adapter and writes a normal bf16 model that Ollama can import.
CPU only (about 8 GB of RAM), so it does not need the GPU. The adapter was trained on the nf4 copy of the same weights; merging into the 16-bit
original is the standard QLoRA merge.
Usage: <venv python> demo/merge_peft.py --base dataset/train/v1/qwen3-4b-16bit --adapter dataset/train/v1/run1/adapter --out dataset/train/v1/merged
"""
import argparse


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--adapter", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(a.base)
    base = AutoModelForCausalLM.from_pretrained(a.base, torch_dtype=torch.bfloat16, device_map="cpu", low_cpu_mem_usage=True)
    model = PeftModel.from_pretrained(base, a.adapter)
    merged = model.merge_and_unload()
    merged.save_pretrained(a.out, safe_serialization=True)
    tok.save_pretrained(a.out)
    print(f"merged model written to {a.out}")


if __name__ == "__main__":
    main()
