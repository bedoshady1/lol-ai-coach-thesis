"""Live fetch for the demo: Riot ID -> PUUID -> recent ranked matches (+ timelines), cached on disk so the demo still works offline.
Key: env RIOT_API_KEY or bachproj/.riot_key (never logged). Cache dir demo/live_cache contains player identifiers: keep private."""
import gzip, json, os, pathlib, re, time, urllib.parse, urllib.request, urllib.error

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = pathlib.Path(__file__).resolve().parent / "live_cache"
REGION = {"euw1": "europe", "eun1": "europe", "tr1": "europe", "ru": "europe", "na1": "americas", "br1": "americas", "la1": "americas", "la2": "americas",
          "kr": "asia", "jp1": "asia", "oc1": "sea", "ph2": "sea", "sg2": "sea", "th2": "sea", "tw2": "sea", "vn2": "sea"}


class LiveError(Exception):
    """Message is safe to show to the user."""


def key():
    f = ROOT / ".riot_key"
    if f.exists() and f.read_text().strip():
        return f.read_text().strip()
    return (os.environ.get("RIOT_API_KEY") or "").strip()


def _get(host, path, params=None, retries=2):
    k = key()
    if not k:
        raise LiveError("No Riot API key found. Paste a fresh development key into bachproj\\.riot_key (it expires every 24 h).")
    url = f"https://{host}.api.riotgames.com{path}" + (("?" + urllib.parse.urlencode(params)) if params else "")
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"X-Riot-Token": k, "User-Agent": "bachproj-coach-demo/1.0"}), timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                raise LiveError("Riot rejected the API key (expired or invalid). Generate a new development key and paste it into bachproj\\.riot_key. "
                                "A brand-new key can need a few seconds before it works.")
            if e.code == 404:
                raise LiveError("Not found (check the Riot ID spelling and the platform).")
            if e.code == 429 and attempt < retries:
                time.sleep(int(e.headers.get("Retry-After", "5")) + 1)
                continue
            raise LiveError(f"Riot API error {e.code}.")
        except (urllib.error.URLError, TimeoutError):
            if attempt == retries:
                raise LiveError("Could not reach Riot's API (network problem).")
            time.sleep(2)


def parse_riot_id(s):
    m = re.match(r"^\s*(.+?)\s*#\s*([A-Za-z0-9]{2,5})\s*$", s or "")
    if not m:
        raise LiveError('Enter the Riot ID as "GameName#TAG".')
    return m.group(1), m.group(2)


def puuid_for(riot_id, platform):
    name, tag = parse_riot_id(riot_id)
    if platform not in REGION:
        raise LiveError("Unknown platform.")
    d = _get(REGION[platform], f"/riot/account/v1/accounts/by-riot-id/{urllib.parse.quote(name)}/{urllib.parse.quote(tag)}")
    return d["puuid"]


def _save(name, data):
    CACHE.mkdir(exist_ok=True)
    with gzip.open(CACHE / name, "wb") as f:
        f.write(json.dumps(data, separators=(",", ":")).encode())


def _load(name):
    p = CACHE / name
    return json.loads(gzip.open(p).read()) if p.exists() else None


def recent_matches(puuid, platform, count=10, queue=(420, 400)):
    """Returns a list of summaries for the player's last matches (fetches and caches match + timeline).
    Default queues: ranked solo/duo (420) and normal draft (400); newest first."""
    region = REGION[platform]
    queues = (queue,) if isinstance(queue, int) else tuple(queue)
    ids = []
    for q in queues:
        ids += _get(region, f"/lol/match/v5/matches/by-puuid/{puuid}/ids", {"queue": q, "count": count})
    out = []
    for mid in ids:
        m = _load(f"{mid}.match.json.gz") or _get(region, f"/lol/match/v5/matches/{mid}")
        _save(f"{mid}.match.json.gz", m)
        me = next((p for p in m["info"]["participants"] if p["puuid"] == puuid), None)
        if me is None or m["info"]["gameDuration"] < 300:
            continue
        out.append({"match_id": mid, "champion": me["championName"], "role": me["teamPosition"], "won": me["win"], "minutes": round(m["info"]["gameDuration"] / 60, 1),
                    "kda": f"{me['kills']}/{me['deaths']}/{me['assists']}", "started": m["info"]["gameCreation"], "patch": ".".join(m["info"]["gameVersion"].split(".")[:2])})
    out.sort(key=lambda g: g["started"], reverse=True)
    return out[:count]


def load_match(match_id, platform):
    """(match, timeline) from cache, else from Riot."""
    region = REGION[platform]
    m = _load(f"{match_id}.match.json.gz") or _get(region, f"/lol/match/v5/matches/{match_id}")
    t = _load(f"{match_id}.timeline.json.gz") or _get(region, f"/lol/match/v5/matches/{match_id}/timeline")
    _save(f"{match_id}.match.json.gz", m)
    _save(f"{match_id}.timeline.json.gz", t)
    return m, t
