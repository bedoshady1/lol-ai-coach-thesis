"""Write the Ollama Modelfile for the tuned GGUF from the STOCK qwen3:8b Modelfile, so the tuned model gets exactly the same chat template
(including the think:false handling the demo uses), stop tokens and default parameters. Only the FROM line changes.
Usage (Git Bash; PowerShell's > would write UTF-16):
  ollama show qwen3:8b --modelfile > dataset/train/v1/stock.Modelfile
  python demo/make_modelfile.py dataset/train/v1/stock.Modelfile dataset/train/v1/gguf/<file>.gguf dataset/train/v1/tuned.Modelfile
"""
import pathlib, sys


def tuned_modelfile(stock_text, gguf_path):
    """Replace the single FROM line; drop the comment header `ollama show` writes; keep TEMPLATE, PARAMETER, SYSTEM and LICENSE as they are."""
    lines = stock_text.splitlines()
    froms = [i for i, l in enumerate(lines) if l.startswith("FROM ")]
    if len(froms) != 1:
        raise ValueError(f"expected exactly one FROM line in the stock Modelfile, found {len(froms)}")
    if not any(l.startswith("TEMPLATE") for l in lines):
        raise ValueError("stock Modelfile has no TEMPLATE: refusing (the tuned model would get a different chat format)")
    lines[froms[0]] = f"FROM {pathlib.Path(gguf_path).resolve()}"
    head = 0
    while head < froms[0] and (lines[head].startswith("#") or not lines[head].strip()):
        head += 1
    return "\n".join(lines[head:]) + "\n"


if __name__ == "__main__":
    stock, gguf, out = sys.argv[1:4]
    pathlib.Path(out).write_text(tuned_modelfile(pathlib.Path(stock).read_text(encoding="utf-8-sig"), gguf), encoding="utf-8")
    print(f"wrote {out}")
