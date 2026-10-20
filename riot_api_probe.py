#!/usr/bin/env python3
"""
riot_api_probe.py -- Feasibility probe for the LoL AI-coaching bachelor project.

PURPOSE
    Record what the Riot API ACTUALLY returns for OUR key, so that every
    statement about data availability in the thesis is backed by observed data
    (project rule #1 and #2: no assumptions, everything backed by data).

WHAT IT DOES (in order)
    1. account-v1   : Riot ID (GameName#TAG) -> PUUID
    2. match-v5     : list of recent match IDs for that PUUID
    3. match-v5     : full match detail for the first N matches
    4. match-v5     : timeline for the same matches
    5. (optional)   : league-v4 ranked entries page  (--probe-league)   <- checks whether entries expose a PUUID
    6. (optional)   : match-v5 /replays endpoint     (--try-replays)    <- purpose unverified, just record the response
    7. writes raw JSON, a flattened schema (data dictionary draft) and a report.

USAGE
    pip install requests
    export RIOT_API_KEY="RGAPI-xxxxxxxx"      # NEVER hard-code or commit the key
    python riot_api_probe.py --riot-id "GameName#TAG" --platform euw1 --count 5
    python riot_api_probe.py --riot-id "GameName#TAG" --platform euw1 --count 5 --probe-league --tier GOLD --division II

OUTPUT   ./probe_output/
    raw/*.json                 raw responses (do not publish: contain player identifiers)
    schema_match.json          every JSON path seen in match detail + types
    schema_timeline.json       every JSON path seen in timeline + types
    probe_report.json/.md      what worked, status codes, rate-limit headers, counts

NOTES
    * Regional routing map below is the commonly used mapping. It is NOT copied
      from an official table (the official page lists the hosts but the mapping
      was not in the text we fetched). If you get 403/404 on a region host,
      override with --region and check the API reference page.
    * Riot only guarantees a JSON body on HTTP 200 (developer portal docs).
    * Respect the rate limit: this script sleeps between calls and honours
      Retry-After on HTTP 429.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

try:
    import requests
except ImportError:  # pragma: no cover
    sys.exit("Missing dependency. Run:  pip install requests")

# platform -> regional routing value (common mapping; verify on the API reference page)
PLATFORM_TO_REGION = {
    "na1": "americas", "br1": "americas", "la1": "americas", "la2": "americas",
    "kr": "asia", "jp1": "asia",
    "euw1": "europe", "eun1": "europe", "tr1": "europe", "ru": "europe",
    "oc1": "sea", "ph2": "sea", "sg2": "sea", "th2": "sea", "tw2": "sea", "vn2": "sea",
}


# --------------------------------------------------------------------------- #
# HTTP helper
# --------------------------------------------------------------------------- #
class Client:
    def __init__(self, api_key: str, delay: float, log: list):
        self.s = requests.Session()
        self.s.headers.update({"X-Riot-Token": api_key})
        self.delay = delay
        self.log = log  # every call is recorded here

    def get(self, url: str, params: dict | None = None, label: str = ""):
        for attempt in range(1, 4):
            t0 = time.time()
            try:
                r = self.s.get(url, params=params, timeout=30)
            except requests.RequestException as e:
                self.log.append({"label": label, "url": url, "error": repr(e)})
                return None, None, {}
            dt = round(time.time() - t0, 3)
            hdrs = {k: v for k, v in r.headers.items()
                    if k.lower().startswith("x-") or k.lower() == "retry-after"}
            body = None
            if r.headers.get("content-type", "").startswith("application/json"):
                try:
                    body = r.json()
                except ValueError:
                    body = None
            self.log.append({
                "label": label, "url": r.url.replace(self.s.headers["X-Riot-Token"], "***"),
                "status": r.status_code, "seconds": dt, "headers": hdrs,
                "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            })
            if r.status_code == 429:
                wait = int(r.headers.get("Retry-After", "5")) + 1
                print(f"  429 rate limited on {label}; sleeping {wait}s (attempt {attempt}/3)")
                time.sleep(wait)
                continue
            time.sleep(self.delay)
            return r.status_code, body, hdrs
        return 429, None, {}


# --------------------------------------------------------------------------- #
# Schema flattening (draft data dictionary from what we actually receive)
# --------------------------------------------------------------------------- #
def flatten_schema(obj, prefix: str = "", out: dict | None = None) -> dict:
    """Return {json_path: set(type names)}. Lists collapse to path[]; dict keys that
    are numeric strings (participantFrames '1'..'10') collapse to path.{n}."""
    if out is None:
        out = defaultdict(set)
    if isinstance(obj, dict):
        out[prefix or "$"].add("object")
        for k, v in obj.items():
            key = "{n}" if str(k).isdigit() else str(k)
            flatten_schema(v, f"{prefix}.{key}" if prefix else key, out)
    elif isinstance(obj, list):
        out[prefix or "$"].add("array")
        for item in obj:
            flatten_schema(item, f"{prefix}[]", out)
    elif obj is None:
        out[prefix].add("null")
    else:
        out[prefix].add(type(obj).__name__)
    return out


def merge_schema(target: dict, new: dict) -> None:
    for k, v in new.items():
        target.setdefault(k, set()).update(v)


def schema_to_json(schema: dict) -> dict:
    return {k: sorted(v) for k, v in sorted(schema.items())}


# --------------------------------------------------------------------------- #
# Analysis of one match + timeline
# --------------------------------------------------------------------------- #
def summarize_match(match: dict) -> dict:
    info = match.get("info", {})
    parts = info.get("participants", [])
    return {
        "matchId": match.get("metadata", {}).get("matchId"),
        "dataVersion": match.get("metadata", {}).get("dataVersion"),
        "gameVersion": info.get("gameVersion"),
        "gameMode": info.get("gameMode"),
        "gameType": info.get("gameType"),
        "queueId": info.get("queueId"),
        "mapId": info.get("mapId"),
        "gameDuration": info.get("gameDuration"),
        "n_participants": len(parts),
        "n_participant_fields": len(parts[0]) if parts else 0,
        "info_keys": sorted(info.keys()),
        "participant_keys_sample": sorted(parts[0].keys()) if parts else [],
        "team_keys_sample": sorted(info.get("teams", [{}])[0].keys()) if info.get("teams") else [],
    }


def summarize_timeline(tl: dict) -> dict:
    info = tl.get("info", {})
    frames = info.get("frames", [])
    ev_types: Counter = Counter()
    ev_with_position = 0
    ev_total = 0
    for f in frames:
        for e in f.get("events", []):
            ev_types[e.get("type", "?")] += 1
            ev_total += 1
            if "position" in e:
                ev_with_position += 1
    pf0 = frames[0].get("participantFrames", {}) if frames else {}
    pf_sample = next(iter(pf0.values()), {}) if pf0 else {}
    last_ts = frames[-1].get("timestamp") if frames else None
    return {
        "frameInterval_ms": info.get("frameInterval"),
        "n_frames": len(frames),
        "last_frame_timestamp_ms": last_ts,
        "n_participantFrames_in_frame0": len(pf0),
        "participantFrame_keys": sorted(pf_sample.keys()),
        "has_position_in_participantFrame": "position" in pf_sample,
        "has_championStats": "championStats" in pf_sample,
        "has_damageStats": "damageStats" in pf_sample,
        "n_events_total": ev_total,
        "events_with_position": ev_with_position,
        "event_type_counts": dict(ev_types.most_common()),
        "info_keys": sorted(info.keys()),
    }


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--riot-id", required=True, help='e.g. "GameName#TAG"')
    ap.add_argument("--platform", default="euw1", help="platform routing value, e.g. euw1, eun1, tr1, na1, kr")
    ap.add_argument("--region", default=None, help="override regional routing value (americas/asia/europe/sea)")
    ap.add_argument("--count", type=int, default=5, help="how many recent matches to fetch in full (default 5)")
    ap.add_argument("--queue", type=int, default=None, help="optional queue id filter for the match-id list")
    ap.add_argument("--delay", type=float, default=1.3, help="seconds between calls (personal/dev limit = 100 req / 2 min)")
    ap.add_argument("--probe-league", action="store_true", help="also call league-v4 entries (seed-list feasibility)")
    ap.add_argument("--tier", default="GOLD")
    ap.add_argument("--division", default="II")
    ap.add_argument("--try-replays", action="store_true", help="also record the response of match-v5 .../replays (purpose unverified)")
    ap.add_argument("--out", default="probe_output")
    args = ap.parse_args()

    key = os.environ.get("RIOT_API_KEY")
    if not key:
        print("ERROR: set RIOT_API_KEY in your environment (do not put the key in code).", file=sys.stderr)
        return 2
    if "#" not in args.riot_id:
        print('ERROR: --riot-id must look like "GameName#TAG"', file=sys.stderr)
        return 2

    platform = args.platform.lower()
    region = (args.region or PLATFORM_TO_REGION.get(platform))
    if not region:
        print(f"ERROR: unknown platform '{platform}'. Use --region to set the regional host.", file=sys.stderr)
        return 2
    game_name, tag = args.riot_id.rsplit("#", 1)

    out = Path(args.out)
    (out / "raw").mkdir(parents=True, exist_ok=True)
    calls: list = []
    c = Client(key, args.delay, calls)
    report: dict = {
        "started_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "platform": platform, "region": region, "steps": {},
    }
    reg_host = f"https://{region}.api.riotgames.com"
    plat_host = f"https://{platform}.api.riotgames.com"

    # 1) account-v1 ---------------------------------------------------------- #
    print("[1/4] account-v1 by-riot-id")
    st, body, _ = c.get(f"{reg_host}/riot/account/v1/accounts/by-riot-id/{quote(game_name)}/{quote(tag)}", label="account-v1")
    report["steps"]["account_v1"] = {"status": st, "response_keys": sorted(body.keys()) if isinstance(body, dict) else None}
    if st != 200 or not body or "puuid" not in body:
        print(f"  FAILED (status {st}). 401/403 = bad/expired key or wrong host; 404 = Riot ID not found.")
        report["ok"] = False
        _finish(out, report, calls)
        return 1
    puuid = body["puuid"]

    # 2) match ids ----------------------------------------------------------- #
    print("[2/4] match-v5 by-puuid ids")
    params = {"start": 0, "count": min(max(args.count, 1), 100)}
    if args.queue is not None:
        params["queue"] = args.queue
    st, ids, _ = c.get(f"{reg_host}/lol/match/v5/matches/by-puuid/{puuid}/ids", params=params, label="match-v5 ids")
    report["steps"]["match_ids"] = {"status": st, "n_ids": len(ids) if isinstance(ids, list) else None,
                                    "id_format_sample": ids[0] if isinstance(ids, list) and ids else None}
    if st != 200 or not ids:
        print(f"  FAILED or empty (status {st}).")
        report["ok"] = False
        _finish(out, report, calls)
        return 1

    # 3+4) match detail + timeline ------------------------------------------- #
    print(f"[3/4] match + timeline for {min(len(ids), args.count)} matches")
    schema_m: dict = {}
    schema_t: dict = {}
    per_match = []
    for i, mid in enumerate(ids[: args.count], 1):
        print(f"  ({i}) {mid}")
        s1, m, _ = c.get(f"{reg_host}/lol/match/v5/matches/{mid}", label="match-v5 match")
        s2, t, _ = c.get(f"{reg_host}/lol/match/v5/matches/{mid}/timeline", label="match-v5 timeline")
        row = {"matchId": mid, "match_status": s1, "timeline_status": s2}
        if s1 == 200 and m:
            (out / "raw" / f"{mid}_match.json").write_text(json.dumps(m))
            merge_schema(schema_m, flatten_schema(m))
            row["match_summary"] = summarize_match(m)
        if s2 == 200 and t:
            (out / "raw" / f"{mid}_timeline.json").write_text(json.dumps(t))
            merge_schema(schema_t, flatten_schema(t))
            row["timeline_summary"] = summarize_timeline(t)
        per_match.append(row)
    report["steps"]["matches"] = per_match
    (out / "schema_match.json").write_text(json.dumps(schema_to_json(schema_m), indent=1))
    (out / "schema_timeline.json").write_text(json.dumps(schema_to_json(schema_t), indent=1))
    report["schema_paths"] = {"match": len(schema_m), "timeline": len(schema_t)}

    # 5) optional league-v4 --------------------------------------------------- #
    print("[4/4] optional probes")
    if args.probe_league:
        url = f"{plat_host}/lol/league/v4/entries/RANKED_SOLO_5x5/{args.tier}/{args.division}"
        st, entries, _ = c.get(url, params={"page": 1}, label="league-v4 entries")
        info = {"status": st}
        if st == 200 and isinstance(entries, list) and entries:
            info.update({"n_entries": len(entries), "entry_keys": sorted(entries[0].keys()),
                         "entry_has_puuid": "puuid" in entries[0]})
            (out / "raw" / "league_entries_sample.json").write_text(json.dumps(entries[:5]))
        report["steps"]["league_v4_entries"] = info

    if args.try_replays:
        st, rep, _ = c.get(f"{reg_host}/lol/match/v5/matches/by-puuid/{puuid}/replays", label="match-v5 replays")
        report["steps"]["match_v5_replays"] = {"status": st, "type": type(rep).__name__,
                                               "sample": (json.dumps(rep)[:300] if rep is not None else None)}

    report["ok"] = True
    _finish(out, report, calls)
    return 0


def _finish(out: Path, report: dict, calls: list) -> None:
    report["finished_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    # rate-limit headers actually observed (do not assume documented values)
    seen: dict = defaultdict(set)
    for call in calls:
        for k, v in (call.get("headers") or {}).items():
            seen[k].add(v)
    report["observed_response_headers"] = {k: sorted(v)[:6] for k, v in seen.items()}
    report["calls"] = calls
    (out / "probe_report.json").write_text(json.dumps(report, indent=1, default=str))

    md = ["# Riot API probe report", "",
          f"- started (UTC): {report.get('started_utc')}", f"- platform/region: {report.get('platform')}/{report.get('region')}",
          f"- overall ok: {report.get('ok')}", "", "## Calls", "", "| # | label | status | seconds |", "|---|---|---|---|"]
    for i, cl in enumerate(calls, 1):
        md.append(f"| {i} | {cl.get('label')} | {cl.get('status', cl.get('error'))} | {cl.get('seconds', '')} |")
    md += ["", "## Observed rate-limit / X-* headers (record these in CLAUDE.md)", ""]
    for k, v in report["observed_response_headers"].items():
        md.append(f"- `{k}`: {', '.join(v)}")
    md += ["", "## Timeline summary per match", ""]
    for row in report.get("steps", {}).get("matches", []) or []:
        ts = row.get("timeline_summary")
        if ts:
            md.append(f"- {row['matchId']}: frameInterval={ts['frameInterval_ms']} ms, frames={ts['n_frames']}, "
                      f"events={ts['n_events_total']}, position_in_participantFrame={ts['has_position_in_participantFrame']}, "
                      f"championStats={ts['has_championStats']}, damageStats={ts['has_damageStats']}")
        else:
            md.append(f"- {row['matchId']}: timeline_status={row['timeline_status']} (no timeline summary)")
    (out / "probe_report.md").write_text("\n".join(md) + "\n")
    print(f"\nDone. Report: {out/'probe_report.md'}  (paste it into the chat so we can log the real results)")


if __name__ == "__main__":
    sys.exit(main())
