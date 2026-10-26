"""Local labelling page (EXECUTION_VLM_PLAN.md Section 3). Serves clips and saves labels; it never serves model output.

  python vision/label_server.py --set pilot      then open http://127.0.0.1:8810
"""
import argparse, http.server, json, pathlib, re
import config, labels

PAGE = pathlib.Path(__file__).parent / "label_page" / "label.html"
SAFE = re.compile(r"^[A-Za-z0-9_.-]+$")
PORT = 8810


def _load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def fight_list(set_name):
    out = []
    for fid in _load(config.EVAL / "sets" / f"{set_name}.json")["fights"]:
        doc = _load(config.EVAL / "fights" / f"{fid.rsplit('_F', 1)[0]}.json")
        f = next(x for x in doc["fights"] if x["fight_id"] == fid)
        clip = next((config.DATA / "clips").glob(fid + ".*"), None)
        ro = doc["roster"]
        out.append({"fight_id": fid, "clip": f"/clips/{clip.name}" if clip else None,
                    "clip_len": round(f["end_s"] - f["start_s"], 2), "player": ro["player"],
                    "enemies": ro["teams"]["200" if ro["player_team"] == "100" else "100"],
                    "done": (config.LABELS / f"{fid}.json").exists()})
    return out


def parse_range(header, size):
    """'bytes=a-b' -> (a, b) inclusive, clipped to the file; None when absent or unusable."""
    m = re.match(r"bytes=(\d*)-(\d*)$", header or "")
    if not m or (m.group(1) == "" and m.group(2) == ""):
        return None
    if m.group(1) == "":
        return (max(0, size - int(m.group(2))), size - 1)
    a = int(m.group(1))
    if a >= size:
        return None
    return (a, min(int(m.group(2)) if m.group(2) else size - 1, size - 1))


def save_labels(fid, doc, meta):
    """Checks, then writes research/vision_labels/<fid>.json. Returns the errors (empty list = saved)."""
    if doc.get("fight_id") != fid:
        return ["fight_id in the labels does not match the page"]
    errs = labels.validate(doc, meta["clip_len"], meta["enemies"])
    if errs:
        return errs
    config.LABELS.mkdir(parents=True, exist_ok=True)
    (config.LABELS / f"{fid}.json").write_text(json.dumps(doc, indent=2), encoding="utf-8")
    return []


def make_handler(set_name):
    class Handler(http.server.BaseHTTPRequestHandler):
        def _send(self, code, body, ctype="application/json", extra=None):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def _json(self, obj, code=200):
            self._send(code, json.dumps(obj).encode())

        def do_GET(self):
            p = self.path.split("?")[0]
            if p == "/":
                return self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
            if p == "/api/fights":
                return self._json(fight_list(set_name))
            if p.startswith("/api/labels/"):
                fid = p.rsplit("/", 1)[1]
                if not SAFE.match(fid):
                    return self._json({"error": "bad id"}, 400)
                f = config.LABELS / f"{fid}.json"
                return self._json(_load(f) if f.exists() else labels.empty(fid))
            if p.startswith("/clips/"):
                name = p.rsplit("/", 1)[1]
                f = config.DATA / "clips" / name
                if not SAFE.match(name) or not f.is_file():
                    return self._json({"error": "not found"}, 404)
                data = f.read_bytes()
                ctype = "video/webm" if name.endswith(".webm") else "video/mp4"
                rng = parse_range(self.headers.get("Range"), len(data))
                if rng is None:
                    return self._send(200, data, ctype, {"Accept-Ranges": "bytes"})
                a, b = rng
                return self._send(206, data[a:b + 1], ctype, {"Accept-Ranges": "bytes", "Content-Range": f"bytes {a}-{b}/{len(data)}"})
            return self._json({"error": "not found"}, 404)

        def do_POST(self):
            p = self.path.split("?")[0]
            fid = p.rsplit("/", 1)[1] if p.startswith("/api/labels/") else ""
            if not fid or not SAFE.match(fid):
                return self._json({"ok": False, "errors": ["bad id"]}, 400)
            meta = next((f for f in fight_list(set_name) if f["fight_id"] == fid), None)
            if meta is None:
                return self._json({"ok": False, "errors": ["this fight is not in the set"]}, 404)
            doc = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            errs = save_labels(fid, doc, meta)
            return self._json({"ok": not errs, "errors": errs})

        def log_message(self, *args):
            pass
    return Handler


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True)
    a = ap.parse_args()
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), make_handler(a.set))
    print(f"Labelling page: http://127.0.0.1:{PORT}  (Ctrl+C to stop)")
    srv.serve_forever()


if __name__ == "__main__":
    main()
