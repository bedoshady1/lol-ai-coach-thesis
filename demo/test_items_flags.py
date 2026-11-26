"""Tests for the item stat flags (items.load_items) and the champion attack range (ddnames.Names). No network: a temp cache folder and a fake loader."""
import json, pathlib, sys, tempfile
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import ddnames, items, testkit


def test_load_items_reads_armor_mr_and_lifesteal_flags():
    d = pathlib.Path(tempfile.mkdtemp(prefix="items_flags_"))
    raw = {"data": {
        "3047": {"name": "Plated Steelcaps", "gold": {"total": 1200}, "tags": ["Boots"], "stats": {"FlatArmorMod": 20}, "description": ""},
        "3111": {"name": "Mercury's Treads", "gold": {"total": 1100}, "tags": ["Boots"], "stats": {"FlatSpellBlockMod": 25}, "description": ""},
        "3072": {"name": "Bloodthirster", "gold": {"total": 3400}, "tags": [], "stats": {"PercentLifeStealMod": 0.15}, "description": ""},
        "3165": {"name": "Morellonomicon", "gold": {"total": 2200}, "tags": [], "stats": {}, "description": "applies 40% Wounds"}}}
    (d / "items_16.99.1.json").write_text(json.dumps(raw), encoding="utf-8")
    old, items.CACHE = items.CACHE, d
    try:
        db, ver = items.load_items("16.99.1.1")
    finally:
        items.CACHE = old
    assert ver == "16.99.1"
    assert (db[3047]["armor"], db[3047]["mr"], db[3047]["lifesteal"]) == (True, False, False)
    assert (db[3111]["armor"], db[3111]["mr"]) == (False, True)
    assert db[3072]["lifesteal"] is True and db[3072]["grievous"] is False
    assert db[3165]["grievous"] is True and db[3165]["armor"] is False


def test_names_hold_champion_attack_range():
    assert ddnames.Names({}, {}, {}).champ_range == {}
    assert ddnames.Names({}, {}, {}, {"Zed": 125}).champ_range == {"Zed": 125}
    fake = {"runesReforged": [{"slots": [{"runes": [{"id": 1, "name": "K"}]}]}], "summoner": {"data": {}},
            "champion": {"data": {"Zed": {"id": "Zed", "tags": ["Assassin"], "stats": {"attackrange": 125}},
                                  "Ashe": {"id": "Ashe", "tags": ["Marksman"], "stats": {"attackrange": 600}}, "NoStats": {"id": "NoStats", "tags": []}}}}
    old, ddnames._load = ddnames._load, lambda kind, version: fake[kind]
    try:
        n = ddnames.Names.load("16.99.1")
    finally:
        ddnames._load = old
    assert n.champ_range == {"Zed": 125, "Ashe": 600} and n.champ_class == {"Zed": "Assassin", "Ashe": "Marksman"}


testkit.run(globals())
