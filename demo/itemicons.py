"""Item pictures for the report page's item advice: for_names(names, items_db, version) -> {item name: data URI}.
Pictures come from Riot Data Dragon (https://ddragon.leagueoflegends.com/cdn/<version>/img/item/<id>.png) and are cached in demo/ddragon/icons/<version>/items/
(git-ignored). An item that cannot be loaded is left out; the page then shows its name without a picture."""
import base64, pathlib, urllib.request

HERE = pathlib.Path(__file__).parent
CACHE = HERE / "ddragon" / "icons"
URL = "https://ddragon.leagueoflegends.com/cdn/{v}/img/item/{id}.png"
MAX_BYTES = 40_000
FALLBACK = "16.20.1"      # the Data Dragon version the other name lists use; tried when a picture is missing in the match's own patch


def id_of(items_db, name):
    """Summoner's Rift item id for a name (ids below 10000; other modes copy names with 6-digit ids), smallest id first."""
    ids = sorted(i for i, v in items_db.items() if v["name"] == name and i < 10000)
    return ids[0] if ids else None


def _get(item_id, version, download):
    p = CACHE / version / "items" / f"{item_id}.png"
    if p.exists():
        return p.read_bytes()
    if not download:
        return None
    try:
        with urllib.request.urlopen(URL.format(v=version, id=item_id), timeout=6) as r:
            data = r.read(MAX_BYTES + 1)
    except (OSError, ValueError):
        return None
    if not data.startswith(b"\x89PNG") or len(data) > MAX_BYTES:
        return None
    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    except OSError:
        pass
    return data


def for_names(names, items_db, version, download=True):
    out = {}
    for n in sorted(set(names)):
        iid = id_of(items_db, n)
        if iid is None:
            continue
        data = _get(iid, version, download) or (_get(iid, FALLBACK, download) if version != FALLBACK else None)
        if data:
            out[n] = "data:image/png;base64," + base64.b64encode(data).decode("ascii")
    return out
