"""Download a model through the local Ollama server and log real progress (resumes if interrupted). Usage: python demo/pull_model.py qwen3:8b"""
import json, sys, time, urllib.request

model = sys.argv[1]
req = urllib.request.Request("http://127.0.0.1:11434/api/pull", data=json.dumps({"name": model, "stream": True}).encode(), headers={"Content-Type": "application/json"})
last, t0 = -1, time.time()
with urllib.request.urlopen(req, timeout=3600) as r:
    for line in r:
        d = json.loads(line)
        if d.get("error"):
            print("ERROR:", d["error"], flush=True)
            sys.exit(1)
        if d.get("total") and d.get("completed"):
            pct = int(100 * d["completed"] / d["total"])
            if pct >= last + 5 or pct == 100:
                last = pct
                mb = d["completed"] / 1e6
                print(f"{model}: {pct}% ({mb:,.0f} of {d['total']/1e6:,.0f} MB) {mb/max(time.time()-t0,1):.1f} MB/s avg since start", flush=True)
        elif d.get("status") and d["status"] not in ("pulling manifest",):
            print(d["status"], flush=True)
print("DONE", model, flush=True)
