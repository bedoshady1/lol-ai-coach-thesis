"""Tests for the app's clip and VLM routes (a real HTTP server on a free port, a temp clip folder, a fake VLM run; no Ollama, no model)."""
import http.client, json, pathlib, sys, tempfile, threading, time, urllib.parse
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import app, clips, testkit, vlmcheck
from http.server import ThreadingHTTPServer

FOLDER = pathlib.Path(tempfile.mkdtemp(prefix="app_clips_"))
clips.CLIPS = FOLDER
app.CLIPS = FOLDER
CTX = {"fight_id": "M1_F01", "window": {"start_s": 100.0, "end_s": 125.0}, "t_key": 120.0, "key_kind": "death", "died": True, "allies_near": 0, "zone_where": "the river",
       "took_part": ["Lux", "Vex"], "player": "Lux", "player_team": "100", "teams": {"100": ["Lux"], "200": ["Vex"]}, "questions": ["Who engaged first?"]}
app.STATE["rid1"] = {"ctx": {"M1_F01": CTX}, "vocab": None}


def video_bytes(seconds=3, fps=5):
    import cv2, numpy as np
    p = pathlib.Path(tempfile.mkdtemp()) / "c.mp4"
    w = cv2.VideoWriter(str(p), cv2.VideoWriter_fourcc(*"mp4v"), fps, (64, 48))
    for i in range(seconds * fps):
        w.write(np.full((48, 64, 3), i * 9 % 255, dtype="uint8"))
    w.release()
    return p.read_bytes()


srv = ThreadingHTTPServer(("127.0.0.1", 0), app.H)
PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()


def call(method, path, body=None, headers=None):
    c = http.client.HTTPConnection("127.0.0.1", PORT, timeout=20)
    c.request(method, path, body=body, headers=headers or {})
    r = c.getresponse()
    data = r.read()
    out = (r.status, dict(r.getheaders()), data)
    c.close()
    return out


def post_json(path, obj):
    s, h, d = call("POST", path, json.dumps(obj).encode(), {"Content-Type": "application/json"})
    return s, json.loads(d)


def upload(fight="M1_F01", name="a.mp4", data=None, start="", rid="rid1"):
    data = video_bytes() if data is None else data
    q = urllib.parse.urlencode({"rid": rid, "fight": fight, "start": start})
    s, h, d = call("POST", "/api/clip?" + q, data, {"X-Filename": urllib.parse.quote(name), "Content-Type": "application/octet-stream"})
    return s, json.loads(d)


def test_upload_stores_the_clip_and_reports_the_start():
    s, j = upload(start="1:45")
    assert s == 200 and j["clip"] == "/clips/M1_F01.mp4" and j["start_s"] == 105.0
    assert (FOLDER / "M1_F01.mp4").is_file()


def test_upload_without_a_start_uses_the_window_start():
    clips.remove_clip("M1_F01", FOLDER)       # other tests may have left a clip and a sidecar
    s, j = upload()
    assert s == 200 and j["start_s"] == 100.0


def test_bad_requests_are_refused_with_a_message():
    for kw in ({"rid": "nope"}, {"fight": "M9_F09"}, {"name": "a.exe"}, {"start": "abc"}, {"data": b"not a video" * 50}):
        s, j = upload(**kw)
        assert s == 400 and j["error"], kw


def test_the_clip_is_served_with_range_support_and_its_own_type():
    upload()
    s, h, d = call("GET", "/clips/M1_F01.mp4")
    assert s == 200 and h["Content-Type"].startswith("video/mp4") and len(d) == (FOLDER / "M1_F01.mp4").stat().st_size
    s, h, d = call("GET", "/clips/M1_F01.mp4", headers={"Range": "bytes=0-99"})
    assert s == 206 and len(d) == 100 and h["Content-Range"].startswith("bytes 0-99/")
    for bad in ("/clips/..%2Fapp.py", "/clips/a.txt", "/clips/nothere.mp4"):
        assert call("GET", bad)[0] == 404


def test_remove_moves_the_clip_away():
    upload()
    s, j = post_json("/api/clip/remove", {"rid": "rid1", "fight": "M1_F01"})
    assert j["had_clip"] is True and not (FOLDER / "M1_F01.mp4").exists() and any((FOLDER / "replaced").iterdir())
    assert "unknown" in post_json("/api/clip/remove", {"rid": "zzz", "fight": "M1_F01"})[1]["error"]


def wait(jid):
    for _ in range(100):
        s, h, d = call("GET", "/api/job/" + jid)
        j = json.loads(d)
        if j.get("done"):
            return j
        time.sleep(0.05)
    raise AssertionError("job did not finish")


def test_the_vlm_job_runs_the_check_and_saves_the_result():
    upload(start="1:40")
    seen = {}
    old_run, old_ok, old_save = vlmcheck.run_check, app.vlm_models_ok, vlmcheck.save_result
    vlmcheck.run_check = lambda ctx, clip, start, **kw: seen.update(ctx=ctx, clip=clip, start=start) or {"model": "m", "seconds": 1.0, "checkin": {"items": []}}
    app.vlm_models_ok = lambda: True
    vlmcheck.save_result = lambda fid, sig, res, folder=None: old_save(fid, sig, res, FOLDER / "vlm")
    try:
        s, j = post_json("/api/vlm", {"rid": "rid1", "fight": "M1_F01"})
        job = wait(j["job"])
    finally:
        vlmcheck.run_check, app.vlm_models_ok, vlmcheck.save_result = old_run, old_ok, old_save
    assert job.get("error") is None and job["result"]["model"] == "m" and seen["start"] == 100.0 and seen["clip"].name == "M1_F01.mp4" and seen["ctx"]["fight_id"] == "M1_F01"
    assert (FOLDER / "vlm" / "M1_F01.json").is_file()


def test_the_vlm_job_refuses_without_a_clip_or_model_or_report():
    clips.remove_clip("M1_F01", FOLDER)
    old = app.vlm_models_ok
    app.vlm_models_ok = lambda: True
    try:
        job = wait(post_json("/api/vlm", {"rid": "rid1", "fight": "M1_F01"})[1]["job"])
        assert "no clip" in job["error"]
        app.vlm_models_ok = lambda: False
        upload()
        seen = {}
        old_run = vlmcheck.run_check
        vlmcheck.run_check = lambda ctx, clip, start, **kw: seen.update(ask=kw["ask"]) or {"model": "m", "checkin": {"items": []}}
        try:
            job = wait(post_json("/api/vlm", {"rid": "rid1", "fight": "M1_F01"})[1]["job"])
        finally:
            vlmcheck.run_check = old_run
        assert job.get("error") is None and "not installed" in seen["ask"]("spec", {})["error"]     # the measurements still run; the model part reports the problem
    finally:
        app.vlm_models_ok = old
    assert "unknown" in post_json("/api/vlm", {"rid": "zzz", "fight": "M1_F01"})[1]["error"]


def test_a_card_gets_its_clip_start_and_saved_result():
    clips.remove_clip("M1_F01", FOLDER)
    card = {"fight_id": "M1_F01"}
    app.attach_clip_state(card, CTX)
    assert card["clip_start_s"] is None and card["vlm"] is None
    upload(start="1:40")
    clip = clips.clip_path("M1_F01", FOLDER)
    vlmcheck.save_result("M1_F01", vlmcheck.signature(clip, 100.0), {"model": "m"}, folder=vlmcheck.APP_VLM)
    try:
        app.attach_clip_state(card, CTX)
        assert card["clip_start_s"] == 100.0 and card["vlm"] == {"model": "m"}
    finally:
        (vlmcheck.APP_VLM / "M1_F01.json").unlink(missing_ok=True)


testkit.run(globals())
srv.shutdown()
