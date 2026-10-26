"""G1 time-alignment check (EXECUTION_VLM_PLAN.md Section 2).

  python vision/align.py --match EUN1_4018767192 --select Lux

Needs the replay of that match open in the client and research/vision_eval/fights/<match>.json (record.py plan).
Writes vision_data/align/<match>/: kill<k>.<ext>, kill<k>_mid.jpg (the frame at the timeline's kill time) and
kill<k>_scan_<t>.jpg (every 0.25 s). Each mid frame should show the death. If not, find the first scan frame that shows
it: offset = that frame's time - 3.0. Put the median offset into vision/replay_fields.json values.time_offset_s
and run again until the mid frames show the deaths.
"""
import argparse, json
import config, frames, record, replay_api

HALF_S = 3.0


def kill_anchors(doc, k=3):
    out = []
    for f in doc["fights"]:
        out += [a for a in f["anchors"] if a["type"] == "kill"]
    return out[:k]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--match", required=True)
    ap.add_argument("--select", required=True)
    a = ap.parse_args()
    doc = json.loads((config.EVAL / "fights" / f"{a.match}.json").read_text(encoding="utf-8"))
    fields = replay_api.load_fields()
    out = config.DATA / "align" / a.match
    for k, an in enumerate(kill_anchors(doc), 1):
        clip = record.record_window(fields, an["t_s"] - HALF_S, an["t_s"] + HALF_S,
                                    out / f"kill{k}.{fields['values']['extension']}", a.select)
        mid = frames.frames_at(clip, [HALF_S]).get(HALF_S)
        if mid is not None:
            frames.save_jpg(mid, out / f"kill{k}_mid.jpg")
        for t, fr in frames.iter_frames(clip, 0.25):
            frames.save_jpg(fr, out / f"kill{k}_scan_{t:05.2f}.jpg", width=960)
        print(f"kill{k}: {an['killer']} -> {an['victim']} at {an['t_s']:.1f} s; frames in {out}")


if __name__ == "__main__":
    main()
