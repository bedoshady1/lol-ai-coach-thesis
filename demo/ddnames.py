"""Names from Riot's Data Dragon for the lesson rows and lesson text: keystone runes, summoner spells, champion classes, boots.

Files are cached in demo/ddragon/ (git-ignored), like items.py and coach.champion_map do. Version 16.20.1 is the newest patch in Dataset v1.
Names, not ids, go into the lesson tables so a table is readable and the report can quote it directly."""
import json, pathlib, urllib.request

HERE = pathlib.Path(__file__).parent
CACHE = HERE / "ddragon"
VERSION = "16.20.1"
ABILITY = {1: "Q", 2: "W", 3: "E"}  # first ability maxed is one of the three basic abilities


def _load(kind, version):
    f = CACHE / f"{kind}_{version}.json"
    if not f.exists():
        CACHE.mkdir(exist_ok=True)
        url = f"https://ddragon.leagueoflegends.com/cdn/{version}/data/en_US/{kind}.json"
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "thesis-demo"}), timeout=30) as r:
            f.write_bytes(r.read())
    return json.loads(f.read_bytes().decode("utf-8"))


class Names:
    """keystone {rune id: name}, spell {summoner spell id: name}, champ_class {champion id as in match data: first Data Dragon tag},
    champ_range {champion id: attack range} (optional; empty when not given)."""

    def __init__(self, keystone, spell, champ_class, champ_range=None):
        self.keystone, self.spell, self.champ_class = keystone, spell, champ_class
        self.champ_range = champ_range or {}

    @classmethod
    def load(cls, version=VERSION):
        runes = _load("runesReforged", version)
        keystone = {r["id"]: r["name"] for tree in runes for r in tree["slots"][0]["runes"]}
        spell = {int(v["key"]): v["name"] for v in _load("summoner", version)["data"].values() if "CLASSIC" in v["modes"]}
        champs = _load("champion", version)["data"].values()
        champ_class = {v["id"]: v["tags"][0] for v in champs if v.get("tags")}
        champ_range = {v["id"]: v["stats"]["attackrange"] for v in champs if v.get("stats") and "attackrange" in v["stats"]}
        return cls(keystone, spell, champ_class, champ_range)

    def spells(self, a, b):
        """A summoner-spell pair as one option, in a fixed (alphabetical) order: 'Flash and Ignite'.
        None when either id is unknown (no 'Spell 54' placeholder: its digits would be rejected by the number gate)."""
        if a not in self.spell or b not in self.spell:
            return None
        x = sorted((self.spell[a], self.spell[b]))
        return f"{x[0]} and {x[1]}"


def boots_names(items_db):
    """Upgraded boots names (not the basic Boots). items.item_names leaves boots out of the vocabulary, so the gate needs them here."""
    return sorted({v["name"] for i, v in items_db.items() if "Boots" in v["tags"] and i < 100000 and v["total"] >= 900})


def vocab_extra(names, items_db):
    """Extra names for coach.Vocab so the gate can see (and check) the names a lesson may quote."""
    return sorted(set(names.keystone.values()) | set(names.spell.values()) | set(boots_names(items_db)) | set(ABILITY.values()))
