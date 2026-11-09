"""Check the training environment BEFORE any QLoRA run (run it with the training venv's python). Prints versions, free GPU memory and
what else holds the GPU, and exits 1 with a clear message if training should not start. It installs nothing and loads no model.
Usage: <venv python> demo/train_env_check.py [--min-free-mb 6000]
"""
import argparse, importlib.metadata as md, json, platform, subprocess, sys, urllib.request

PACKAGES = ["torch", "unsloth", "unsloth_zoo", "trl", "transformers", "peft", "bitsandbytes", "datasets", "accelerate", "triton-windows"]
MIN_TRANSFORMERS = (4, 51)   # first transformers release with the Qwen3 architecture


def version_tuple(v):
    out = []
    for part in (v or "").split(".")[:2]:
        digits = "".join(ch for ch in part if ch.isdigit())
        out.append(int(digits) if digits else 0)
    return tuple(out)


def evaluate(info, min_free_mb=6000):
    """[(ok, message)] for the gathered facts. Pure, so it can be tested without a GPU."""
    v = info["versions"]
    out = [(info["python"][:2] in ((3, 10), (3, 11), (3, 12)), f"python {'.'.join(map(str, info['python']))} (3.10 to 3.12 expected for the training venv)")]
    for p in ("torch", "unsloth", "trl", "transformers", "peft", "bitsandbytes"):
        out.append((v.get(p) is not None, f"{p} {v.get(p) or 'MISSING'}"))
    if v.get("transformers"):
        out.append((version_tuple(v["transformers"]) >= MIN_TRANSFORMERS, f"transformers >= 4.51 for Qwen3 (have {v['transformers']})"))
    out.append((info["cuda"], "CUDA available to torch" if info["cuda"] else "CUDA NOT available to torch (CPU-only torch build?)"))
    free = info.get("free_mb")
    out.append((free is not None and free >= min_free_mb, f"free GPU memory {free} MB of {info.get('total_mb')} MB (need {min_free_mb})"))
    loaded = info.get("ollama_loaded") or []
    out.append((not loaded, "no model loaded in Ollama" if not loaded else f"Ollama holds {loaded}: run `ollama stop <model>` or quit Ollama"))
    others = [p for p in info.get("gpu_processes", []) if "python" not in p.lower()]
    out.append((True, f"other GPU processes (close the heavy ones): {others or 'none listed'}"))
    return out


def gather():
    versions = {}
    for p in PACKAGES:
        try:
            versions[p] = md.version(p)
        except md.PackageNotFoundError:
            versions[p] = None
    info = {"python": sys.version_info[:3], "platform": platform.platform(), "versions": versions, "cuda": False, "free_mb": None, "total_mb": None}
    try:
        import torch
        info["cuda"] = torch.cuda.is_available()
        if info["cuda"]:
            free, total = torch.cuda.mem_get_info()
            info["free_mb"], info["total_mb"] = free // 2**20, total // 2**20
            info["gpu"] = torch.cuda.get_device_name(0)
    except Exception as e:
        info["torch_error"] = f"{type(e).__name__}: {e}"
    try:
        q = subprocess.run(["nvidia-smi", "--query-compute-apps=process_name,used_memory", "--format=csv,noheader"], capture_output=True, text=True, timeout=20)
        info["gpu_processes"] = [l.strip() for l in q.stdout.splitlines() if l.strip()]
    except Exception:
        info["gpu_processes"] = []
    try:
        with urllib.request.urlopen("http://127.0.0.1:11434/api/ps", timeout=3) as r:
            info["ollama_loaded"] = [m["name"] for m in json.load(r).get("models", [])]
    except Exception:
        info["ollama_loaded"] = []   # server not running: nothing loaded
    return info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-free-mb", type=int, default=6000)
    a = ap.parse_args()
    info = gather()
    checks = evaluate(info, a.min_free_mb)
    print(json.dumps({k: info[k] for k in info if k != "versions"}, default=str))
    for ok, msg in checks:
        print("OK  " if ok else "FAIL", msg)
    if not all(ok for ok, _ in checks):
        sys.exit("environment not ready for training (see FAIL lines)")
    print("environment ready")


if __name__ == "__main__":
    main()
