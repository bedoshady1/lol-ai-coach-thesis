"""Client for the League game client's local Replay API (https://127.0.0.1:2999), EXECUTION_VLM_PLAN.md G1.

Works only while a replay is open in the client and game.cfg has EnableReplayApi=1 under [General].
The client serves a self-signed certificate on localhost, so certificate checks are off for 127.0.0.1 only.

  python vision/replay_api.py discover
"""
import json, ssl, sys, urllib.error, urllib.request
import config

BASE = "https://127.0.0.1:2999"
_CTX = ssl.create_default_context()
_CTX.check_hostname = False
_CTX.verify_mode = ssl.CERT_NONE


def call(method, path, body=None, timeout=15):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(BASE + path, data=data, method=method, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, context=_CTX, timeout=timeout) as r:
        raw = r.read()
    return json.loads(raw) if raw else None


def load_fields(path=None):
    return json.loads((path or config.FIELDS_FILE).read_text(encoding="utf-8"))


def missing_fields(fields, observed):
    """observed = {"render": <GET /replay/render>, "playback": ..., "recording": ...}."""
    out = []
    for section in ("render", "playback", "recording"):
        got = observed.get(section) or {}
        for logical, actual in fields[section].items():
            if actual not in got:
                out.append((section, logical, actual))
    return out


def discover():
    out = {}
    for path in ("/swagger/v3/openapi.json", "/swagger/v2/swagger.json"):
        try:
            out["spec"], out["spec_path"] = call("GET", path), path
            break
        except urllib.error.HTTPError as e:
            out.setdefault("spec_errors", []).append(f"{path}: HTTP {e.code}")
    for section in ("game", "playback", "render", "recording", "sequence"):
        try:
            out[section] = call("GET", "/replay/" + section)
        except urllib.error.HTTPError as e:
            out[section] = None
            out.setdefault("errors", []).append(f"/replay/{section}: HTTP {e.code}")
    config.DATA.mkdir(exist_ok=True)
    target = config.DATA / "replay_api_discovery.json"
    target.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("saved", target)
    for s in ("render", "playback", "recording"):
        print(f"{s}: {sorted((out.get(s) or {}).keys())}")
    miss = missing_fields(load_fields(), out)
    print("MISSING, fix vision/replay_fields.json:" if miss else "All mapped fields found.")
    for m in miss:
        print("  ", m)
    return out, miss


if __name__ == "__main__":
    if sys.argv[1:] == ["discover"]:
        try:
            discover()
        except urllib.error.URLError as e:
            sys.exit(f"Cannot reach the Replay API ({e.reason}). Is a replay open, with EnableReplayApi=1 in game.cfg?")
    else:
        print(__doc__)
