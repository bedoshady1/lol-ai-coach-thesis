"""Champion pictures for the report page: hover a champion's name to see the portrait.

for_match(match, version) -> {display name: data URI} for the ten champions of the match, so the page works offline and as a single file.
Portraits come from Riot Data Dragon (champion square, https://ddragon.leagueoflegends.com/cdn/<version>/img/champion/<id>.png) and are cached in
demo/ddragon/icons/<version>/ (git-ignored) or, if already there, in vision_data/icons/<version>/. A portrait that cannot be loaded is simply left out
(the name then shows without a picture). Display names (Kai'Sa, Miss Fortune) come from the Data Dragon champion list; the match data holds ids (Kaisa)."""
import base64, pathlib, urllib.request

HERE = pathlib.Path(__file__).parent
CACHES = [HERE / "ddragon" / "icons", HERE.parent / "vision_data" / "icons"]
URL = "https://ddragon.leagueoflegends.com/cdn/{v}/img/champion/{id}.png"
MAX_BYTES = 60_000     # a champion square is about 15-25 KB; anything far bigger is not a portrait


def _read(champ_id, version):
    for root in CACHES:
        p = root / version / f"{champ_id}.png"
        if p.exists():
            return p.read_bytes()
    return None


def _download(champ_id, version, timeout=6):
    try:
        with urllib.request.urlopen(URL.format(v=version, id=champ_id), timeout=timeout) as r:
            data = r.read(MAX_BYTES + 1)
    except (OSError, ValueError):
        return None
    if not data.startswith(b"\x89PNG") or len(data) > MAX_BYTES:
        return None
    try:
        d = CACHES[0] / version
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{champ_id}.png").write_bytes(data)
    except OSError:
        pass
    return data


def display_names(champ_data):
    """{champion id: display name} from Data Dragon champion.json['data']."""
    return {k: v.get("name", k) for k, v in champ_data.items()}


def for_match(match, version, names=None, download=True):
    """{display name: 'data:image/png;base64,...'}. names = {id: display name} (default: the cached Data Dragon list)."""
    if names is None:
        try:
            import ddnames
            names = display_names(ddnames._load("champion", ddnames.VERSION)["data"])
        except Exception:
            names = {}
    out = {}
    for cid in sorted({p["championName"] for p in match["info"]["participants"]}):
        data = _read(cid, version) or (_download(cid, version) if download else None)
        if data:
            out[names.get(cid, cid)] = "data:image/png;base64," + base64.b64encode(data).decode("ascii")
    return out
