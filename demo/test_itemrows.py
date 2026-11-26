"""Tests for itemrows.py on the synthetic match of fixture_lessons (no files, no network)."""
import pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import itemrows, testkit
from ddnames import Names
from fixture_lessons import CHAMPS, DB as BASE_DB, NAMES as BASE_NAMES, buy, make_match

DB = dict(BASE_DB)
DB.update({
    3047: {"name": "Plated Steelcaps", "total": 1200, "into": [], "tags": ["Boots"], "grievous": False, "armor": True, "mr": False, "lifesteal": False},
    3111: {"name": "Mercury's Treads", "total": 1100, "into": [], "tags": ["Boots"], "grievous": False, "armor": False, "mr": True, "lifesteal": False},
    3157: {"name": "Zhonya's Hourglass", "total": 3000, "into": [], "tags": [], "grievous": False, "armor": True, "mr": False, "lifesteal": False},
    3102: {"name": "Banshee's Veil", "total": 2600, "into": [], "tags": [], "grievous": False, "armor": False, "mr": True, "lifesteal": False},
    3165: {"name": "Morellonomicon", "total": 2200, "into": [], "tags": [], "grievous": True, "armor": False, "mr": False, "lifesteal": False},
    3072: {"name": "Bloodthirster", "total": 3400, "into": [], "tags": [], "grievous": False, "armor": False, "mr": False, "lifesteal": True}})
NAMES = Names(BASE_NAMES.keystone, BASE_NAMES.spell, BASE_NAMES.champ_class, {"Zed": 125, "Ahri": 550, "Jinx": 525, "Garen": 175})


def world(events=(), opp_heal=15000, opp_phys=9000, opp_magic=1000, opp_item=3072):
    m, t = make_match(list(events))
    p8 = m["info"]["participants"][7]          # the lane opponent of player 3 (Ahri, MIDDLE) is player 8 (Zed)
    p8.update(totalHeal=opp_heal, physicalDamageDealtToChampions=opp_phys, magicDamageDealtToChampions=opp_magic, trueDamageDealtToChampions=0, item0=opp_item)
    return m, t


AHRI = [buy(30, 3, 1001), buy(500, 3, 3157), buy(800, 3, 3165), buy(1100, 3, 6655), buy(1200, 3, 3047)]


def test_rows_measure_the_build_and_the_situation():
    m, t = world(AHRI)
    r = itemrows.row_for(m, t, DB, NAMES, "Ahri")
    assert (r["role"], r["opp"], r["win"], r["patch"]) == ("MIDDLE", "Zed", 0, "16.20")
    assert (r["antiheal_early"], r["antiheal_min"]) == (1, 13.3)            # Morellonomicon is the 2nd completed item, bought at 800 s
    assert (r["armor_early"], r["mr_early"], r["resist_first"], r["armor_items"], r["mr_items"]) == (1, 0, "armor", 1, 0)
    assert (r["boots_type"], r["boots_early"]) == ("armor", 1)               # Plated Steelcaps (upgraded, armor); basic boots came before the first completed item
    assert r["done_items"] == "Luden's Echo|Morellonomicon|Zhonya's Hourglass"
    assert (r["opp_heal"], r["opp_lifesteal"], r["opp_ranged"]) == (15000, 1, 0)
    assert (r["phys_pct"], r["magic_pct"], r["dmg"]) == (90, 10, "physical")


def test_early_means_within_the_first_three_completed_items():
    ev = [buy(500, 3, 6655), buy(700, 3, 3157), buy(900, 3, 3102), buy(1100, 3, 3165)]      # the anti-heal item is the 4th completed item
    m, t = world(ev)
    r = itemrows.row_for(m, t, DB, NAMES, "Ahri")
    assert (r["antiheal_early"], r["antiheal_min"]) == (0, 18.3)
    assert (r["armor_early"], r["mr_early"], r["mr_items"]) == (1, 1, 1)
    assert r["boots_type"] == "none" and r["boots_early"] == 0


def test_a_missing_value_is_an_empty_string_not_a_crash():
    m, t = make_match([])
    r = itemrows.row_for(m, t, DB, Names({}, {}, {}), "Ahri")
    assert r["antiheal_min"] == "" and r["opp_ranged"] == "" and r["done_items"] == "" and r["boots_type"] == "none"
    assert r["opp_heal"] == 0 and r["dmg"] == "mixed"                         # the fixture has no heal or damage fields: .get(..., 0)


def test_rows_hold_exactly_the_documented_fields_and_no_identifiers():
    rs = itemrows.rows(*world(AHRI), DB, NAMES)
    assert len(rs) == 10 and all(set(r) == set(itemrows.FIELDS) for r in rs)
    assert not any("puuid" in k.lower() or "name" in k.lower() for k in itemrows.FIELDS)


def test_ranged_follows_the_attack_range_limit():
    m, t = world(AHRI)
    at_limit = Names({}, {}, {}, {"Zed": itemrows.RANGED_MIN})
    below = Names({}, {}, {}, {"Zed": itemrows.RANGED_MIN - 1})
    assert itemrows.row_for(m, t, DB, at_limit, "Ahri")["opp_ranged"] == 1
    assert itemrows.row_for(m, t, DB, below, "Ahri")["opp_ranged"] == 0


def test_kayn_form_comes_from_championtransform_and_the_transform_event():
    assert itemrows.form_of({"championName": "Kayn", "championTransform": 1}) == "Rhaast"
    assert itemrows.form_of({"championName": "Kayn", "championTransform": 2}) == "Shadow Assassin"
    assert itemrows.form_of({"championName": "Kayn", "championTransform": 0}) == "" and itemrows.form_of({"championName": "Kayn"}) == ""
    assert itemrows.form_of({"championName": "Ahri", "championTransform": 1}) == ""            # only champions listed in FORMS have forms
    ev = [{"type": "CHAMPION_TRANSFORM", "participantId": 7, "timestamp": 617312, "transformType": "SLAYER"}, {"type": "KILL", "participantId": 7}]
    assert itemrows.transform_minute(ev, 7) == 10.3 and itemrows.transform_minute(ev, 3) == ""


testkit.run(globals())
