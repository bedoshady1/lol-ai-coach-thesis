"""Record fight clips from an open replay (EXECUTION_VLM_PLAN.md Section 2 and G1).

  python vision/record.py test --start 600 --end 630 --select Lux
  python vision/record.py plan   --match EUN1_4018767192 --platform eun1 --riot-id "Name#TAG"
  python vision/record.py fights --match EUN1_4018767192 --platform eun1 --riot-id "Name#TAG"

'plan' fetches the match and timeline (needs a fresh key in .riot_key) and writes research/vision_eval/fights/<match>.json.
'fights' does the same and then records every fight; the replay of that match must be open in the client.
The Riot ID is used only to find the player's participant id; it is never written to a file.
"""
import argparse, json, pathlib, sys, time
import config, fights, replay_api


def render_body(fields, select_value):
    R, v = fields["render"], fields["values"]
    body = {R["camera_attached"]: True, R["selection_name"]: select_value,
            R["kill_callouts"]: False, R["announcements"]: False, R["chat"]: False}
    if v.get("fog") is not None:
        body[R["fog_of_war"]] = v["fog"]
    return body


def playback_body(fields, t_s, paused=True):
    P = fields["playback"]
    return {P["time"]: t_s + fields["values"]["time_offset_s"], P["paused"]: paused}


def recording_body(fields, start_s, end_s, out_path):
    C, v = fields["recording"], fields["values"]
    off = v["time_offset_s"]
    target = pathlib.Path(out_path).resolve()
    return {C["recording"]: True, C["codec"]: v["codec"], C["start"]: start_s + off, C["end"]: end_s + off,
            C["fps"]: config.RECORD_FPS, C["width"]: config.RECORD_W, C["height"]: config.RECORD_H,
            C["path"]: str(target.parent if v.get("path_is_folder") else target),
            C["lossless"]: False, C["enforce_fps"]: True, C["speed"]: 1.0}


def select_value(match, pid, fields):
    p = next(x for x in match["info"]["participants"] if x["participantId"] == pid)
    return p["championName"] if fields["values"]["select_by"] == "champion" else p["riotIdGameName"]


def record_window(fields, start_s, end_s, out_path, select_value, call=replay_api.call, poll_s=1.0, timeout_s=None):
    out_path = pathlib.Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    call("POST", "/replay/render", render_body(fields, select_value))
    call("POST", "/replay/playback", playback_body(fields, start_s))
    call("POST", "/replay/recording", recording_body(fields, start_s, end_s, out_path))
    flag = fields["recording"]["recording"]
    deadline = time.time() + (timeout_s or (end_s - start_s) * 6 + 60)
    while True:
        if time.time() > deadline:
            raise TimeoutError(f"recording of {out_path.name} did not finish in time")
        time.sleep(poll_s)
        if not (call("GET", "/replay/recording") or {}).get(flag):
            break
    if not out_path.exists():   # the client may choose its own file name in that folder
        fresh = [p for p in out_path.parent.iterdir() if p.is_file() and p.stat().st_mtime >= t0 - 1]
        if not fresh:
            raise FileNotFoundError(f"recording finished but no new file appeared in {out_path.parent}")
        max(fresh, key=lambda p: p.stat().st_mtime).rename(out_path)
    return out_path


def _player(match_id, platform, riot_id):
    sys.path.insert(0, str(config.ROOT / "demo"))
    import riot_live
    match, timeline = riot_live.load_match(match_id, platform)
    puuid = riot_live.puuid_for(riot_id, platform)
    pid = next(p["participantId"] for p in match["info"]["participants"] if p["puuid"] == puuid)
    return match, timeline, pid


def write_plan(match, timeline, pid):
    doc = fights.fight_file(match, timeline, pid)
    out = config.EVAL / "fights" / f"{doc['match_id']}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(doc, indent=2), encoding="utf-8")
    print(f"{len(doc['fights'])} fights -> {out}")
    return doc


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("test")
    t.add_argument("--start", type=float, required=True)
    t.add_argument("--end", type=float, required=True)
    t.add_argument("--select", required=True)
    for name in ("plan", "fights"):
        p = sub.add_parser(name)
        p.add_argument("--match", required=True)
        p.add_argument("--platform", required=True)
        p.add_argument("--riot-id", required=True)
    a = ap.parse_args()
    fields = replay_api.load_fields()
    ext = fields["values"]["extension"]
    if a.cmd == "test":
        out = record_window(fields, a.start, a.end, config.DATA / "clips" / f"test_g1.{ext}", a.select)
        print("recorded", out, out.stat().st_size, "bytes")
        return
    match, timeline, pid = _player(a.match, a.platform, a.riot_id)
    doc = write_plan(match, timeline, pid)
    if a.cmd == "fights":
        sel = select_value(match, pid, fields)
        for f in doc["fights"]:
            out = config.DATA / "clips" / f"{f['fight_id']}.{ext}"
            if out.exists():
                print("skip", out.name)
                continue
            record_window(fields, f["start_s"], f["end_s"], out, sel)
            print("recorded", out.name)


if __name__ == "__main__":
    main()
