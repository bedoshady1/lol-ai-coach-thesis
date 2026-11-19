# Item Advice Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** The report suggests items that fit the matchup and the enemy team, says when winners bought them, and explains what was wrong with the items the player built, all backed by Dataset v1 numbers.

**Architecture:** One row per player per match with item-advice measures (`itemrows.py`, same pattern as `lessonrows.py`), aggregated into winners-vs-losers tables per situation and champion/role (`itemtable.py`, table side of the hash split only), looked up for the coached player (`itemadvice.py`), turned into findings of kind `item` that reach the existing "Build checks" section (rules in `itemadvice.insights`, wired in `engine.py`), plus a code-built "Item advice" panel on the page. No change to the model prompt or schema.

**Tech Stack:** Python 3 stdlib, the repo's `vision/testkit.py` test runner, Riot Data Dragon item/champion data (cached in `demo/ddragon/`), Dataset v1 (`dataset/`, git-ignored), headless Chrome for the page test.

**Spec:** `docs/superpowers/specs/2026-11-18-item-advice-design.md`

**Commit steps:** each task ends with a commit step; the owner asks for commits explicitly, so the executor asks first.

**Test running:** `python demo/<file>.py` (each test file runs itself and prints `N/N tests passed`).

**STOP POINT:** after Task 3 the executor reports the feasibility numbers to the owner and waits. Tasks 4-7 build on which situations the data supports; the owner may drop situations first.

**Spec deviations to tell the owner:** (1) the enemy damage type is measured from the enemy team's damage dealt to champions (`enemy_dmg_share_pct`), not from the damage the player took; (2) the "Item advice" panel shows its numbers as plain text, without the hover source of the report text; (3) item names in the finding text are the only item names the model may quote, as with all findings.

---

## File structure

| File | Change | Responsibility |
|---|---|---|
| `demo/items.py` | modify | item flags `armor`, `mr`, `lifesteal` from Data Dragon stats |
| `demo/ddnames.py` | modify | `Names.champ_range` (attack range per champion) |
| `demo/itemrows.py` | create | one row of item measures per player (table rows and live row) |
| `demo/itemtable.py` | create | winners-vs-losers tables and the feasibility report |
| `demo/itemadvice.py` | create | lookup, facts (`f["itemadvice"]`), insight rules, panel rows |
| `demo/engine.py` | modify | call `itemadvice.insights`, skip generic rules when data-backed, `ITEM_THEMES`, `build_entry` wiring |
| `demo/app.py` | modify | pass `names` to `build_entry` |
| `demo/template.html` | modify | "Item advice" panel in "Your build" |
| `demo/eval_llm.py` | modify | `--split brief`, `--item-advice` for the gate measurement |
| `demo/rulebook/tables/v1/itemadvice.json` | create (generated) | aggregates only, committed after the owner's go |
| `demo/fixture_items.py` | create | synthetic item rows shared by the table and advice tests |
| tests | create | `test_items_flags.py`, `test_itemrows.py`, `test_itemtable.py`, `test_itemadvice.py`; extend `test_report_layout.py` |

---

### Task 1: Item flags and champion attack range

**Files:** modify `demo/items.py`, `demo/ddnames.py`; create `demo/test_items_flags.py`

- [ ] **Step 1: Write the failing tests**

Create `demo/test_items_flags.py`:

```python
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
```

- [ ] **Step 2: Run it to verify it fails**

Run: `python demo/test_items_flags.py`
Expected: both tests FAIL (`KeyError: 'armor'`, `AttributeError: ... champ_range`).

- [ ] **Step 3: Implement**

In `demo/items.py`, replace the loop body in `load_items`:

```python
    for k, v in raw["data"].items():
        db[int(k)] = {"name": v["name"], "total": v["gold"]["total"], "into": v.get("into", []), "tags": v.get("tags", []),
                      "grievous": "Wounds" in v.get("description", "")}  # wording varies: "Grievous Wounds" / "40% Wounds"
```

with:

```python
    for k, v in raw["data"].items():
        st = v.get("stats", {})
        db[int(k)] = {"name": v["name"], "total": v["gold"]["total"], "into": v.get("into", []), "tags": v.get("tags", []),
                      "grievous": "Wounds" in v.get("description", ""),  # wording varies: "Grievous Wounds" / "40% Wounds"
                      "armor": st.get("FlatArmorMod", 0) > 0, "mr": st.get("FlatSpellBlockMod", 0) > 0, "lifesteal": st.get("PercentLifeStealMod", 0) > 0}
```

In `demo/ddnames.py`, replace the `Names` class header and `load` method's last lines:

```python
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
```

(the `spells` method below stays unchanged).

- [ ] **Step 4: Run the tests**

Run: `python demo/test_items_flags.py && python demo/test_lessons.py && python demo/test_rankbands.py`
Expected: `2/2 tests passed`, and the two older files still end with all tests passing.

- [ ] **Step 5: Commit (ask the owner first)**

```bash
git add demo/items.py demo/ddnames.py demo/test_items_flags.py
git commit -m "Item stat flags and champion attack range for the item advice"
```

---

### Task 2: Item rows (one row of measures per player)

**Files:** create `demo/itemrows.py`, `demo/test_itemrows.py`

- [ ] **Step 1: Write the failing tests**

Create `demo/test_itemrows.py`:

```python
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


testkit.run(globals())
```

- [ ] **Step 2: Run to verify it fails**

Run: `python demo/test_itemrows.py`
Expected: FAIL with `ModuleNotFoundError: No module named 'itemrows'`.

- [ ] **Step 3: Implement `demo/itemrows.py`**

```python
"""One row of item-advice measures per player of a match (spec docs/superpowers/specs/2026-11-18-item-advice-design.md sections 3-4).
Used both to build the winners-vs-losers tables (itemtable.py) and, for the player being coached, to look the game up in the tables
(itemadvice.py), so both sides are computed by the same code.

Situation fields (about the lane opponent and the enemy team): opp_heal, opp_lifesteal, phys_pct, magic_pct, dmg, opp_ranged.
Player measures (about the player's own build): antiheal_min, antiheal_early, armor_early, mr_early, resist_first, armor_items, mr_items,
boots_type, boots_early, done_items. 'Early' = within the player's first ORDER_N completed items (order, not counts: counts track gold).
A row holds champion names and Data Dragon item names only: no puuid, Riot ID or summoner name."""
import concurrent.futures as cf, csv, gzip, json, pathlib, time
import items

ROOT = pathlib.Path(__file__).resolve().parent.parent
DS = ROOT / "dataset"
OUT = DS / "rulebook" / "item_rows.csv"       # private (dataset/ is git-ignored): has match ids
RANGED_MIN = 300      # PROPOSED: Data Dragon attack range at or above this counts as a ranged champion
DMG_SHARE = 60        # PROPOSED: % of the enemy team's damage to champions at which one damage type counts as dominant (same as items.RESIST_SHARE)
ORDER_N = 3           # PROPOSED: 'early' = within the first ORDER_N completed items
FIELDS = ["match", "patch", "champion", "role", "opp", "win",
          "opp_heal", "opp_lifesteal", "phys_pct", "magic_pct", "dmg", "opp_ranged",
          "antiheal_min", "antiheal_early", "armor_early", "mr_early", "resist_first", "armor_items", "mr_items",
          "boots_type", "boots_early", "done_items"]


def _flag(db, iid, key):
    return bool(db.get(iid, {}).get(key))


def purchases_timed(events, q):
    """[(timestamp ms, item id)] bought by participant q in time order, undone purchases removed (same logic as items.build_info)."""
    buys = []
    for e in events:
        if e.get("participantId") != q:
            continue
        if e["type"] == "ITEM_PURCHASED":
            buys.append((e["timestamp"], e["itemId"]))
        elif e["type"] == "ITEM_UNDO" and e.get("beforeId"):
            for i in range(len(buys) - 1, -1, -1):
                if buys[i][1] == e["beforeId"]:
                    del buys[i]
                    break
    return buys


def player_measures(db, buys):
    done = [(t, i) for t, i in buys if items.kind(db, i) == "completed"]
    first = done[:ORDER_N]
    anti = [t for t, i in done if _flag(db, i, "grievous")]
    resist_first = "none"
    for _, i in done:
        a, m = _flag(db, i, "armor"), _flag(db, i, "mr")
        if a or m:
            resist_first = "both" if a and m else "armor" if a else "mr"
            break
    boots = [(t, i) for t, i in buys if items.kind(db, i) == "boots"]
    up = next((i for _, i in boots if db[i]["total"] >= 900), None)
    if not boots:
        boots_type = "none"
    elif up is None:
        boots_type = "basic"
    else:
        boots_type = "armor" if _flag(db, up, "armor") else "mr" if _flag(db, up, "mr") else "other"
    return {"antiheal_min": round(min(anti) / 60000, 1) if anti else "",
            "antiheal_early": int(any(_flag(db, i, "grievous") for _, i in first)),
            "armor_early": int(any(_flag(db, i, "armor") for _, i in first)), "mr_early": int(any(_flag(db, i, "mr") for _, i in first)),
            "resist_first": resist_first,
            "armor_items": sum(1 for _, i in done if _flag(db, i, "armor")), "mr_items": sum(1 for _, i in done if _flag(db, i, "mr")),
            "boots_type": boots_type, "boots_early": int(bool(boots) and (not done or boots[0][0] < done[0][0])),
            "done_items": "|".join(sorted({db[i]["name"] for _, i in done}))}


def enemy_side(ps, p):
    """Damage split of the enemy team (damage dealt to champions)."""
    foes = [o for o in ps if o["teamId"] != p["teamId"]]
    phys = sum(o.get("physicalDamageDealtToChampions", 0) for o in foes)
    mag = sum(o.get("magicDamageDealtToChampions", 0) for o in foes)
    tru = sum(o.get("trueDamageDealtToChampions", 0) for o in foes)
    tot = max(phys + mag + tru, 1)
    pp, mp = round(100 * phys / tot), round(100 * mag / tot)
    return {"phys_pct": pp, "magic_pct": mp, "dmg": "physical" if pp >= DMG_SHARE else "magic" if mp >= DMG_SHARE else "mixed"}


def rows(match, timeline, db, names):
    """[row dict] for every participant with a role. db = items.load_items(...)[0]; names = ddnames.Names."""
    info, frames = match["info"], timeline["info"]["frames"]
    events = [e for fr in frames for e in fr.get("events", [])]
    ps = info["participants"]
    out = []
    for p in ps:
        role = p["teamPosition"]
        if not role:
            continue
        opp = next((o for o in ps if o["teamId"] != p["teamId"] and o["teamPosition"] == role), None)
        rng = names.champ_range.get(opp["championName"]) if opp else None
        row = {"match": match["metadata"]["matchId"], "patch": ".".join(info["gameVersion"].split(".")[:2]),
               "champion": p["championName"], "role": role, "opp": opp["championName"] if opp else "", "win": int(p["win"]),
               "opp_heal": opp.get("totalHeal", 0) if opp else "",
               "opp_lifesteal": int(any(_flag(db, opp.get(f"item{k}", 0), "lifesteal") for k in range(7))) if opp else "",
               "opp_ranged": int(rng >= RANGED_MIN) if rng is not None else ""}
        row.update(enemy_side(ps, p))
        row.update(player_measures(db, purchases_timed(events, p["participantId"])))
        out.append(row)
    return out


def row_for(match, timeline, db, names, champion):
    """The row of the player on `champion` (a champion appears once per ranked match), or None if that player has no role."""
    return next((r for r in rows(match, timeline, db, names) if r["champion"] == champion), None)


# ------------------------------------------------------------------ extraction over Dataset v1 (private output)
_ctx = {}


def _one(mid):
    try:
        if "names" not in _ctx:
            import ddnames
            _ctx["names"], _ctx["dbs"] = ddnames.Names.load(), {}
        m = json.loads(gzip.open(DS / "raw" / f"{mid}.match.json.gz").read())
        t = json.loads(gzip.open(DS / "raw" / f"{mid}.timeline.json.gz").read())
        k = ".".join(m["info"]["gameVersion"].split(".")[:2])
        if k not in _ctx["dbs"]:
            _ctx["dbs"][k] = items.load_items(m["info"]["gameVersion"])[0]
        return rows(m, t, _ctx["dbs"][k], _ctx["names"])
    except Exception as e:
        return [{"error": f"{mid}: {type(e).__name__}: {e}"}]


def extract(match_ids, out=OUT, workers=4):
    """Writes the private CSV; returns (rows written, errors, seconds)."""
    import ddnames
    ddnames.Names.load()  # download/cache Data Dragon once before the workers start
    for v in sorted({"16.%s" % s for s in range(14, 21)}):
        items.load_items(v + ".1")
    out.parent.mkdir(parents=True, exist_ok=True)
    t0, n, errs = time.time(), 0, []
    with open(out, "w", newline="", encoding="utf-8") as fh, cf.ProcessPoolExecutor(max_workers=workers) as ex:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        for i, rs in enumerate(ex.map(_one, match_ids, chunksize=20), 1):
            for r in rs:
                if "error" in r:
                    errs.append(r["error"])
                else:
                    w.writerow(r)
                    n += 1
            if i % 1000 == 0:
                print(f"  {i}/{len(match_ids)} matches, {n} rows, {int(time.time() - t0)} s", flush=True)
    return n, errs, time.time() - t0


if __name__ == "__main__":
    import argparse, lessonrows
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None, help="first N matches of the table set (for a timing slice)")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    todo = [m for m, _ in lessonrows.match_list("table", a.limit)]
    n, errs, sec = extract(todo, pathlib.Path(a.out), a.workers)
    print(f"{len(todo)} matches -> {n} rows, {len(errs)} match errors, {sec:.0f} s ({1000 * sec / max(len(todo), 1):.0f} ms per match)")
    for e in errs[:5]:
        print("  error:", e)
```

- [ ] **Step 4: Run the tests**

Run: `python demo/test_itemrows.py`
Expected: `5/5 tests passed`. If an expected value is off, first check the arithmetic against the fixture (items 6655 and 1052 come from `fixture_lessons.DB`; the fixture match is 1800 s long; 800 s = minute 13.3); fix the test only if the arithmetic in the test was wrong, never the logic to fit a wrong expectation, and report what you changed.

- [ ] **Step 5: Commit (ask the owner first)**

```bash
git add demo/itemrows.py demo/test_itemrows.py
git commit -m "Item rows: situation and build measures per player"
```

---

### Task 3: Tables, extraction on Dataset v1 and the feasibility report (STOP POINT)

**Files:** create `demo/itemtable.py`, `demo/fixture_items.py`, `demo/test_itemtable.py`; generate `dataset/rulebook/item_rows.csv` (private) and `demo/rulebook/tables/v1/itemadvice.json`

- [ ] **Step 1: Write the failing tests**

First create the shared helper module `demo/fixture_items.py` (test files must not import each other: importing a test file would run its tests):

```python
"""Synthetic item rows for the item-advice tests (itemrows format; no files, no network)."""


def row(win, champion="Garen", role="TOP", **kw):
    r = {"match": "M", "patch": "16.20", "champion": champion, "role": role, "opp": "Zed", "win": win, "opp_heal": 1000, "opp_lifesteal": 0, "phys_pct": 50, "magic_pct": 50,
         "dmg": "mixed", "opp_ranged": 0, "antiheal_min": "", "antiheal_early": 0, "armor_early": 0, "mr_early": 0, "resist_first": "none", "armor_items": 0, "mr_items": 0,
         "boots_type": "none", "boots_early": 0, "done_items": ""}
    r.update(kw)
    return r


def side(n, win, **kw):
    return [row(win, **kw) for _ in range(n)]
```

Then create `demo/test_itemtable.py`:

```python
"""Tests for itemtable.py (winners vs losers per situation). Synthetic rows only."""
import pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import itemtable, rankbands, testkit
from fixture_items import row, side


def test_heal_threshold_is_the_75th_percentile_per_role():
    rows = side(30, 1, opp_heal=1000) + side(10, 0, opp_heal=9000)
    assert itemtable.heal_thresholds(rows) == {"TOP": 3000.0}
    assert itemtable.heal_thresholds(side(3, 1)) == {}                      # fewer than 4 values: no threshold


def test_situations_follow_the_row_fields():
    th = {"heal_p75": {"TOP": 5000.0}}
    f = lambda s, **kw: itemtable.in_situation(s, row(1, **kw), th)
    assert f("sustain", opp_heal=6000) and f("sustain", opp_lifesteal=1) and not f("sustain", opp_heal=4000)
    assert f("physical", dmg="physical") and not f("physical", dmg="magic") and f("magic", dmg="magic")
    assert f("ranged", opp_ranged=1) and not f("ranged", opp_ranged=0) and f("melee", opp_ranged=0) and not f("melee", opp_ranged="")


def test_a_cell_needs_enough_winners_and_losers_and_a_big_enough_gap():
    rows = side(35, 1, opp_lifesteal=1, antiheal_early=1) + side(35, 0, opp_lifesteal=1, antiheal_early=0)
    t = itemtable.build(rows)["tables"]["sustain"]
    assert t["1"]["Garen|TOP"]["m"] == {"antiheal_early": {"w": 100, "l": 0}} and t["1"]["Garen|TOP"]["nw"] == 35
    assert t["2"]["TOP"]["m"]["antiheal_early"] == {"w": 100, "l": 0} and "items" not in t["2"]["TOP"]
    few = side(29, 1, opp_lifesteal=1, antiheal_early=1) + side(35, 0, opp_lifesteal=1)
    assert itemtable.build(few)["tables"]["sustain"]["1"] == {}              # 29 winners: no cell
    small = side(15, 1, opp_lifesteal=1, antiheal_early=1) + side(15, 0, opp_lifesteal=1) + side(15, 1, opp_lifesteal=1) + side(15, 0, opp_lifesteal=1, antiheal_early=1)
    assert itemtable.build(small)["tables"]["sustain"]["1"] == {}            # 50% against 50%: the gap is below 15 points


def test_item_shares_find_favoured_and_rare_items_at_tier_one_only():
    rows = side(40, 1, opp_lifesteal=1, done_items="Alpha|Beta") + side(40, 0, opp_lifesteal=1, done_items="Alpha|Gamma")
    cell = itemtable.build(rows)["tables"]["sustain"]["1"]["Garen|TOP"]
    assert cell["items"]["favoured"] == {"Beta": {"w": 100, "l": 0}}
    assert cell["items"]["rare"] == {"Gamma": {"w": 0, "l": 100}}
    assert "Alpha" not in cell["items"]["favoured"] and "Alpha" not in cell["items"]["rare"]


def test_boots_type_measures_and_report_numbers():
    rows = side(40, 1, dmg="physical", boots_type="armor") + side(40, 0, dmg="physical", boots_type="mr") + side(40, 1, dmg="magic") + side(40, 0, dmg="magic")
    res = itemtable.build(rows)
    assert res["tables"]["physical"]["2"]["TOP"]["m"]["boots_armor"] == {"w": 100, "l": 0}
    assert res["tables"]["magic"]["2"] == {}
    rep = res["meta"]["report"]["physical"]
    assert rep["rows_in_situation"] == 80 and rep["share_of_rows_pct"] == 25.0 and rep["rows_covered_pct"] == 100.0 and rep["levels"]["1"]["cells_seen"] == 1


def test_a_table_holds_aggregates_only():
    res = itemtable.build(side(40, 1, opp_lifesteal=1, antiheal_early=1) + side(40, 0, opp_lifesteal=1))
    assert rankbands.assert_clean(res) is res and res["meta"]["params"]["min_side"] == 30 and res["meta"]["thresholds"]["heal_p75"] == {"TOP": 1000.0}


testkit.run(globals())
```

- [ ] **Step 2: Run to verify it fails**

Run: `python demo/test_itemtable.py`
Expected: FAIL (`ModuleNotFoundError: No module named 'itemtable'`).

- [ ] **Step 3: Implement `demo/itemtable.py`**

```python
"""Item-advice tables (spec section 4): winners vs losers per situation and comparison group, from the TABLE side of the hash split only.

Situations (about the lane opponent or the enemy team): sustain, physical, magic, ranged, melee. For each situation and each comparison group
  tier 1  'champion|role'  (item-level shares allowed)      tier 2  'role'  (item TYPES only)
a cell is kept only if it has >= min_side winners AND losers and at least one measure differs by >= min_pp points (tier 1 also: item shares).
Aggregates only. All parameters PROPOSED.
Input  dataset/rulebook/item_rows.csv (itemrows.py).  Output demo/rulebook/tables/v1/itemadvice.json.
Usage: python demo/itemtable.py [--rows PATH] [--out PATH]"""
import argparse, collections, csv, json, pathlib, statistics
import rankbands

HERE = pathlib.Path(__file__).parent
ROWS = HERE.parent / "dataset" / "rulebook" / "item_rows.csv"
OUT = HERE / "rulebook" / "tables" / "v1" / "itemadvice.json"
PARAMS = {"min_side": 30, "min_pp": 15, "rare_win_pct": 10, "rare_ratio": 2}
MEASURES = {"sustain": ["antiheal_early"], "physical": ["armor_early", "boots_armor"], "magic": ["mr_early", "boots_mr"],
            "ranged": ["boots_early", "boots_armor", "boots_mr"], "melee": ["boots_early", "boots_armor", "boots_mr"]}
KEYS = {"1": lambda r: f"{r['champion']}|{r['role']}", "2": lambda r: r["role"]}


def _num(v):
    return None if v in (None, "") else float(v)


def heal_thresholds(rows):
    """75th percentile of the lane opponent's healing per role (the role of the coached player = the opponent's role)."""
    by = collections.defaultdict(list)
    for r in rows:
        v = _num(r["opp_heal"])
        if v is not None:
            by[r["role"]].append(v)
    return {role: round(statistics.quantiles(v, n=4, method="inclusive")[2], 1) for role, v in by.items() if len(v) >= 4}


def in_situation(name, r, th):
    if name == "sustain":
        heal, limit = _num(r["opp_heal"]), th["heal_p75"].get(r["role"])
        return (heal is not None and limit is not None and heal >= limit) or str(r["opp_lifesteal"]) == "1"
    if name in ("physical", "magic"):
        return r["dmg"] == name
    if name == "ranged":
        return str(r["opp_ranged"]) == "1"
    if name == "melee":
        return str(r["opp_ranged"]) == "0"
    raise KeyError(name)


def measure_value(r, m):
    if m == "boots_armor":
        return r["boots_type"] == "armor"
    if m == "boots_mr":
        return r["boots_type"] == "mr"
    return str(r[m]) == "1"


def _pct(rs, f):
    return round(100 * sum(1 for r in rs if f(r)) / len(rs))


def cell_entry(win, lose, measures, p):
    """None when a side has fewer than min_side rows. 'm' holds only the measures whose shares differ by >= min_pp points."""
    if len(win) < p["min_side"] or len(lose) < p["min_side"]:
        return None
    entry = {"nw": len(win), "nl": len(lose), "m": {}, "items": {"favoured": {}, "rare": {}}}
    for m in measures:
        w, l = _pct(win, lambda r: measure_value(r, m)), _pct(lose, lambda r: measure_value(r, m))
        if abs(w - l) >= p["min_pp"]:
            entry["m"][m] = {"w": w, "l": l}
    return entry


def item_shares(win, lose, p):
    """Completed items that winners favour (share gap >= min_pp) and items that are rare among winners (<= rare_win_pct) but common among losers
    (>= rare_ratio times as often and at least min_pp percent)."""
    names = lambda r: set(filter(None, str(r["done_items"]).split("|")))
    cw, cl = collections.Counter(), collections.Counter()
    for r in win:
        cw.update(names(r))
    for r in lose:
        cl.update(names(r))
    fav, rare = {}, {}
    for n in sorted(set(cw) | set(cl)):
        w, l = round(100 * cw[n] / len(win)), round(100 * cl[n] / len(lose))
        if w - l >= p["min_pp"]:
            fav[n] = {"w": w, "l": l}
        elif w <= p["rare_win_pct"] and l >= p["rare_ratio"] * w and l >= p["min_pp"]:
            rare[n] = {"w": w, "l": l}
    return fav, rare


def build(rows, p=None):
    p = p or PARAMS
    th = {"heal_p75": heal_thresholds(rows)}
    tables, report = {}, {}
    for sit, measures in MEASURES.items():
        sit_rows = [r for r in rows if in_situation(sit, r, th)]
        tab, rep = {}, {"rows_in_situation": len(sit_rows), "share_of_rows_pct": round(100 * len(sit_rows) / max(len(rows), 1), 1), "levels": {}}
        for level, key in KEYS.items():
            groups = collections.defaultdict(lambda: ([], []))
            for r in sit_rows:
                groups[key(r)][0 if int(r["win"]) else 1].append(r)
            tab[level] = {}
            for k, (w, l) in groups.items():
                e = cell_entry(w, l, measures, p)
                if e is None:
                    continue
                if level == "1":
                    e["items"]["favoured"], e["items"]["rare"] = item_shares(w, l, p)
                    has = e["m"] or e["items"]["favoured"] or e["items"]["rare"]
                else:
                    del e["items"]
                    has = e["m"]
                if has:
                    tab[level][k] = e
            rep["levels"][level] = {"cells_seen": len(groups), "cells_with_signal": len(tab[level])}
        rep["rows_covered_pct"] = round(100 * sum(1 for r in sit_rows if KEYS["1"](r) in tab["1"] or KEYS["2"](r) in tab["2"]) / max(len(sit_rows), 1), 1)
        rep["rows_with_measure_pct"] = round(100 * sum(1 for r in sit_rows if tab["1"].get(KEYS["1"](r), {}).get("m") or tab["2"].get(KEYS["2"](r), {}).get("m")) / max(len(sit_rows), 1), 1)
        tables[sit], report[sit] = tab, rep
    res = {"meta": {"params": dict(p), "thresholds": th, "split": "table set: sha1(match id) % 4 != 0", "patches": sorted({str(r["patch"]) for r in rows}),
                    "measures": MEASURES, "report": report},
           "tables": tables}
    return rankbands.assert_clean(res)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", default=str(ROWS))
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    with open(a.rows, encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh) if rankbands.split_of(r["match"]) == "table"]
    res = build(rows)
    out = pathlib.Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, separators=(",", ":")), encoding="utf-8")
    print(f"{len(rows)} table-set rows, patches {res['meta']['patches']}, heal p75 per role {res['meta']['thresholds']['heal_p75']}")
    print("situation | rows (share) | tier 1 cells seen/with signal | tier 2 | rows covered % | rows with a measure %")
    for s, r in res["meta"]["report"].items():
        lv = r["levels"]
        print(f"{s:9} | {r['rows_in_situation']:6} ({r['share_of_rows_pct']}%) | {lv['1']['cells_seen']}/{lv['1']['cells_with_signal']} | {lv['2']['cells_seen']}/{lv['2']['cells_with_signal']} | {r['rows_covered_pct']} | {r['rows_with_measure_pct']}")
    print("wrote", out, f"({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run the tests**

Run: `python demo/test_itemtable.py`
Expected: `6/6 tests passed`.

- [ ] **Step 5: Extract the rows from Dataset v1 and build the table (needs `dataset/`, takes minutes)**

Run (about 5 minutes with 4 workers; use a long timeout):

```bash
python demo/itemrows.py --workers 4
python demo/itemtable.py
```

Expected: the first prints `15154 matches -> ~151,000 rows, 0 match errors` (the exact numbers come from the run; a few errors are acceptable, report them); the second prints a table with one line per situation and writes `demo/rulebook/tables/v1/itemadvice.json`. Check `git status`: `dataset/rulebook/item_rows.csv` must NOT appear (git-ignored); the JSON is new but is not committed yet.

- [ ] **Step 6: Report to the owner and STOP**

Write the table printout, the heal thresholds and your reading of it to the owner in plain words: for each situation, how often it fires, how many cells have a signal at tier 1 and tier 2, the share of rows covered, and the share with a measure. Say which situations look usable and which look too thin. Do NOT start Task 4 until the owner has answered which situations to keep. Do not commit the JSON until then. With the owner's go, commit the code (not the JSON):

```bash
git add demo/itemtable.py demo/fixture_items.py demo/test_itemtable.py
git commit -m "Item advice tables: winners vs losers per situation"
```

---

### Task 4: Lookup and facts for one player (`itemadvice.py`, part 1)

**Files:** create `demo/itemadvice.py`, `demo/test_itemadvice.py`

Scope for this task: `attach(f, row, tables)` fills `f["itemadvice"]` (numbers for the rules and the panel rows). The rules (`insights`) come in Task 5. If the owner dropped a situation at the STOP point, remove it from `itemtable.MEASURES` before this task and delete its branch and tests here.

- [ ] **Step 1: Write the failing tests**

Create `demo/test_itemadvice.py`:

```python
"""Tests for itemadvice.py (lookup, facts, rules, panel rows). Tables are built in memory from synthetic rows; no files."""
import pathlib, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "vision"))
import itemadvice, itemtable, testkit
from fixture_items import row, side


def player(**kw):
    """The coached player's row (itemrows format)."""
    return row(0, **kw)


def tables_for(rows):
    return itemtable.build(rows)


SUSTAIN = side(40, 1, opp_lifesteal=1, antiheal_early=1, antiheal_min=12.0) + side(40, 0, opp_lifesteal=1, antiheal_early=0)
PHYS = side(40, 1, dmg="physical", armor_early=1, boots_type="armor") + side(40, 0, dmg="physical", armor_early=0, boots_type="mr")
RANGED = side(40, 1, opp_ranged=1, boots_early=1) + side(40, 0, opp_ranged=1, boots_early=0)


def test_sustain_facts_use_tier_one_when_the_cell_exists():
    f = {}
    itemadvice.attach(f, player(opp_lifesteal=1, opp_heal=14156, antiheal_early=0, antiheal_min=""), tables_for(SUSTAIN))
    s = f["itemadvice"]["sustain"]
    assert (s["tier"], s["win_pct"], s["lose_pct"], s["n"], s["opp_heal"], s["early"], s["mine_min"]) == (1, 100, 0, 80, 14156, False, None)
    assert s["scope"] == "Garen top games" and f["itemadvice"]["order_n"] == 3


def test_tier_two_is_used_when_the_champion_has_no_cell():
    f = {}
    itemadvice.attach(f, player(champion="Darius", opp_lifesteal=1, opp_heal=9000, antiheal_early=1, antiheal_min=11.5), tables_for(SUSTAIN))
    s = f["itemadvice"]["sustain"]
    assert (s["tier"], s["scope"], s["early"], s["mine_min"]) == (2, "top games with any champion", True, 11.5)


def test_a_measure_where_losers_do_it_more_gives_no_advice():
    rev = side(40, 1, opp_lifesteal=1, antiheal_early=0) + side(40, 0, opp_lifesteal=1, antiheal_early=1)
    f = {}
    itemadvice.attach(f, player(opp_lifesteal=1, opp_heal=9000), tables_for(rev))
    assert "sustain" not in f["itemadvice"]


def test_no_situation_or_no_table_leaves_the_facts_alone():
    f = {}
    itemadvice.attach(f, player(), tables_for(SUSTAIN))
    assert f["itemadvice"].get("sustain") is None and f["itemadvice"]["rows"] == []
    g = {}
    assert itemadvice.attach(g, player(opp_lifesteal=1), None) is g and "itemadvice" not in g
    assert itemadvice.attach({}, None, tables_for(SUSTAIN)) == {}


def test_resist_facts_name_the_matching_item_type():
    f = {}
    itemadvice.attach(f, player(dmg="physical", phys_pct=72, magic_pct=28, armor_early=0), tables_for(PHYS))
    r = f["itemadvice"]["resist"]
    assert (r["dmg_label"], r["resist_name"], r["enemy_pct"], r["win_pct"], r["lose_pct"], r["early"]) == ("physical", "armor", 72, 100, 0, False)


def test_boots_facts_choose_the_larger_gap_and_label_the_choice():
    rows = RANGED + side(40, 1, dmg="physical", boots_type="armor") + side(40, 0, dmg="physical", boots_type="mr")
    f = {}
    itemadvice.attach(f, player(opp_ranged=1, dmg="physical", boots_early=0, boots_type="other"), tables_for(rows))
    b = f["itemadvice"]["boots"]
    assert b["kind"] in ("early", "type") and b["win_pct"] - b["lose_pct"] >= 15 and b["mine_label"] == "boots without resistances"
    only_early = {}
    itemadvice.attach(only_early, player(opp_ranged=1, boots_early=0, boots_type="none"), tables_for(RANGED))
    assert only_early["itemadvice"]["boots"] == dict(only_early["itemadvice"]["boots"], kind="early", shape="ranged", mine_label="no boots", mine_early=False)


def test_mismatch_and_rare_item_facts():
    rows = side(40, 1, opp_lifesteal=1, done_items="Alpha") + side(40, 0, opp_lifesteal=1, done_items="Gamma")
    f = {}
    itemadvice.attach(f, player(opp_lifesteal=1, dmg="magic", magic_pct=70, armor_items=2, mr_items=0, done_items="Gamma|Delta"), tables_for(rows))
    m, r = f["itemadvice"]["mismatch"], f["itemadvice"]["rare"]
    assert (m["n_wrong"], m["wrong_name"], m["right_name"], m["dmg_label"], m["enemy_pct"]) == (2, "armor", "magic resist", "magic", 70)
    assert (r["item"], r["win_pct"], r["lose_pct"], r["n"], r["when"]) == ("Gamma", 0, 100, 80, "against a healing lane opponent")


def test_panel_rows_describe_what_was_found():
    f = {}
    itemadvice.attach(f, player(opp_lifesteal=1, opp_heal=14156, antiheal_early=0), tables_for(SUSTAIN))
    rows = f["itemadvice"]["rows"]
    assert len(rows) == 1 and rows[0]["kind"] == "sustain"
    assert "14,156" in rows[0]["situation"] and "no anti-heal" in rows[0]["mine"] and "100% of winners" in rows[0]["winners"] and "association" in rows[0]["winners"]


testkit.run(globals())
```

- [ ] **Step 2: Run to verify it fails**

Run: `python demo/test_itemadvice.py`
Expected: FAIL (`ModuleNotFoundError: No module named 'itemadvice'`).

- [ ] **Step 3: Implement `demo/itemadvice.py` (lookup and facts)**

```python
"""Item advice for one coached player (spec docs/superpowers/specs/2026-11-18-item-advice-design.md).

attach(f, row, tables) puts the numbers for the rules and the page panel into f["itemadvice"]; insights(f) (Task 5) turns them into findings.
`row` is the player's itemrows row; `tables` is the dict of itemtable.build / demo/rulebook/tables/v1/itemadvice.json.
Nothing is invented: a situation with no table cell that shows winners doing MORE of something than losers gives no advice.
All claims are associations in our ranked sample, not proof."""
import json, pathlib
import itemrows, itemtable
from baseline_lookup import ROLE_NAME

HERE = pathlib.Path(__file__).parent
PATH = HERE / "rulebook" / "tables" / "v1" / "itemadvice.json"
THEMES = ("item_sustain", "item_resist", "item_boots", "item_mismatch", "item_rare")
BOOTS_LABEL = {"armor": "armor boots", "mr": "magic resist boots", "other": "boots without resistances", "basic": "only the basic boots", "none": "no boots"}
WHEN = {"sustain": "against a healing lane opponent", "physical": "against mostly physical damage", "magic": "against mostly magic damage",
        "ranged": "against a ranged lane opponent", "melee": "against a melee lane opponent"}
_data = None


def use(path):
    """Switch the table file (tests)."""
    global PATH, _data
    PATH, _data = pathlib.Path(path), None


def data():
    """The table, or None when the file does not exist (a machine without it simply gets no item advice)."""
    global _data
    if _data is None and PATH.exists():
        _data = json.loads(PATH.read_text(encoding="utf-8"))
    return _data


def _scope(tier, row):
    role = ROLE_NAME.get(row["role"], row["role"].lower())
    return f"{row['champion']} {role} games" if tier == 1 else f"{role} games with any champion"


def _cells(tables, sit, row):
    """[(tier, cell)] in lookup order: tier 1 (champion and role), then tier 2 (role)."""
    t = tables["tables"].get(sit) or {}
    out = []
    if f"{row['champion']}|{row['role']}" in t.get("1", {}):
        out.append((1, t["1"][f"{row['champion']}|{row['role']}"]))
    if row["role"] in t.get("2", {}):
        out.append((2, t["2"][row["role"]]))
    return out


def best_measure(tables, sit, row, measure):
    """(tier, cell, {'w','l'}) for the first tier whose cell has `measure` with winners ABOVE losers, else None."""
    for tier, cell in _cells(tables, sit, row):
        m = cell["m"].get(measure)
        if m and m["w"] > m["l"]:
            return tier, cell, m
    return None


def _i(v):
    return None if v in ("", None) else int(float(v))


def attach(f, row, tables=None):
    tables = tables if tables is not None else data()
    if not row or not tables:
        return f
    th = tables["meta"]["thresholds"]
    ia = {"order_n": itemrows.ORDER_N, "rows": []}
    sits = [s for s in itemtable.MEASURES if itemtable.in_situation(s, row, th)]

    def base(tier, cell, m):
        return {"tier": tier, "scope": _scope(tier, row), "n": cell["nw"] + cell["nl"], "win_pct": m["w"], "lose_pct": m["l"]}

    if "sustain" in sits and (hit := best_measure(tables, "sustain", row, "antiheal_early")):
        tier, cell, m = hit
        mine = row["antiheal_min"] if row["antiheal_min"] != "" else None
        ia["sustain"] = dict(base(tier, cell, m), opp_heal=_i(row["opp_heal"]) or 0, early=bool(int(row["antiheal_early"])), mine_min=mine)
        ia["rows"].append({"kind": "sustain", "situation": f"Your lane opponent healed {(_i(row['opp_heal']) or 0):,} over the game",
                           "mine": ("no anti-heal item" if mine is None else f"anti-heal at minute {mine}") + (", within your first completed items" if ia["sustain"]["early"] else ""),
                           "winners": f"{m['w']}% of winners vs {m['l']}% of losers had anti-heal within their first {itemrows.ORDER_N} completed items ({ia['sustain']['n']} {ia['sustain']['scope']}; an association, not proof)"})

    for sit, key, name, other in (("physical", "armor_early", "armor", "magic resist"), ("magic", "mr_early", "magic resist", "armor")):
        if sit in sits and (hit := best_measure(tables, sit, row, key)):
            tier, cell, m = hit
            pct = row["phys_pct"] if sit == "physical" else row["magic_pct"]
            ia["resist"] = dict(base(tier, cell, m), dmg_label=sit, resist_name=name, enemy_pct=_i(pct), early=bool(int(row[key])))
            ia["rows"].append({"kind": "resist", "situation": f"{_i(pct)}% of the enemy team's damage was {sit}",
                               "mine": f"{name} item within your first {itemrows.ORDER_N} completed items: " + ("yes" if ia["resist"]["early"] else "no"),
                               "winners": f"{m['w']}% of winners vs {m['l']}% of losers had {name} within their first {itemrows.ORDER_N} completed items ({ia['resist']['n']} {ia['resist']['scope']}; an association, not proof)"})
            break

    cands = []
    for sit in ("ranged", "melee"):
        if sit in sits:
            for measure in ("boots_early", "boots_armor", "boots_mr"):
                if hit := best_measure(tables, sit, row, measure):
                    cands.append((hit[2]["w"] - hit[2]["l"], sit, measure, hit))
    for sit in ("physical", "magic"):
        if sit in sits:
            measure = "boots_armor" if sit == "physical" else "boots_mr"
            if hit := best_measure(tables, sit, row, measure):
                cands.append((hit[2]["w"] - hit[2]["l"], sit, measure, hit))
    if cands:
        gap, sit, measure, (tier, cell, m) = max(cands, key=lambda c: c[0])
        kind = "early" if measure == "boots_early" else "type"
        label = {"boots_armor": "armor boots", "boots_mr": "magic resist boots", "boots_early": "boots before their first completed item"}[measure]
        ia["boots"] = dict(base(tier, cell, m), kind=kind, shape=sit if sit in ("ranged", "melee") else "", why=WHEN[sit].replace("against ", ""), label=label,
                           mine_label=BOOTS_LABEL[row["boots_type"]], mine_early=bool(int(row["boots_early"])))
        ia["rows"].append({"kind": "boots", "situation": WHEN[sit].replace("against ", "").capitalize(),
                           "mine": BOOTS_LABEL[row["boots_type"]] + ("; bought before your first completed item" if ia["boots"]["mine_early"] else ""),
                           "winners": f"{m['w']}% of winners vs {m['l']}% of losers chose {label} ({ia['boots']['n']} {ia['boots']['scope']}; an association, not proof)"})

    for dmg, wrong_key, wrong_name, right_name, pct_key in (("physical", "mr_items", "magic resist", "armor", "phys_pct"), ("magic", "armor_items", "armor", "magic resist", "magic_pct")):
        other = "armor_items" if wrong_key == "mr_items" else "mr_items"
        if row["dmg"] == dmg and int(row[wrong_key]) >= 2 and int(row[other]) == 0:
            ia["mismatch"] = {"n_wrong": int(row[wrong_key]), "wrong_name": wrong_name, "right_name": right_name, "dmg_label": dmg, "enemy_pct": _i(row[pct_key])}
            ia["rows"].append({"kind": "mismatch", "situation": f"{_i(row[pct_key])}% of the enemy team's damage was {dmg}",
                               "mine": f"{int(row[wrong_key])} {wrong_name} items and none with {right_name}", "winners": "resistances only help against the damage type they match"})

    mine_items = set(filter(None, str(row["done_items"]).split("|")))
    rare = None
    for sit in sits:
        for tier, cell in _cells(tables, sit, row):
            if tier != 1:
                continue
            for item, v in cell["items"]["rare"].items():
                if item in mine_items and (rare is None or v["l"] - v["w"] > rare["lose_pct"] - rare["win_pct"]):
                    rare = {"item": item, "win_pct": v["w"], "lose_pct": v["l"], "n": cell["nw"] + cell["nl"], "scope": _scope(1, row), "when": WHEN[sit]}
    if rare:
        ia["rare"] = rare
        ia["rows"].append({"kind": "rare", "situation": rare["when"].replace("against ", "").capitalize(), "mine": f"you completed {rare['item']}",
                           "winners": f"{rare['win_pct']}% of winners vs {rare['lose_pct']}% of losers built it ({rare['n']} {rare['scope']}; an association, not proof)"})
    f["itemadvice"] = ia
    return f
```

Notes for the implementer: the code uses the walrus operator (`:=`), so it needs Python 3.8 or newer (the repo runs 3.12). `test_itemtable.row` builds rows whose numeric fields are ints; `itemrows` rows are the same shape, so `attach` works on both.

- [ ] **Step 4: Run the tests**

Run: `python demo/test_itemadvice.py`
Expected: `8/8 tests passed`. If a test expectation is wrong because of the arithmetic of the synthetic rows (for example the boots candidate choice when two gaps tie), fix the test only after checking the arithmetic by hand and say what you changed.

- [ ] **Step 5: Commit (ask the owner first)**

```bash
git add demo/itemadvice.py demo/test_itemadvice.py
git commit -m "Item advice: lookup, facts and panel rows for one player"
```

---

### Task 5: The finding rules and the engine wiring

**Files:** modify `demo/itemadvice.py` (add `insights`), `demo/engine.py`; extend `demo/test_itemadvice.py`

- [ ] **Step 1: Write the failing tests**

Add to `demo/test_itemadvice.py` above `testkit.run(globals())`:

```python
import engine


FACTS = {"lane_opponent": {"champion": "Zed"}, "items": {"me": {"boots_min": 6.1}}}


def facts_for(rows, **kw):
    f = dict(FACTS)
    itemadvice.attach(f, player(**kw), tables_for(rows))
    return f


def themes(f):
    return {i["theme"]: i for i in itemadvice.insights(f)}


def test_sustain_rules_cover_never_late_and_early():
    never = themes(facts_for(SUSTAIN, opp_lifesteal=1, opp_heal=14156, antiheal_early=0))["item_sustain"]
    assert never["kind"] == "tip" and never["title"] and "You did not buy one" in never["text"]
    late = themes(facts_for(SUSTAIN, opp_lifesteal=1, opp_heal=14156, antiheal_early=0, antiheal_min=21.5))["item_sustain"]
    assert late["kind"] == "tip" and "{itemadvice.sustain.mine_min}" in late["text"]
    early = themes(facts_for(SUSTAIN, opp_lifesteal=1, opp_heal=14156, antiheal_early=1, antiheal_min=12.0))["item_sustain"]
    assert early["kind"] == "good" and early["score"] < never["score"]


def test_every_rule_text_resolves_and_has_no_literal_digit():
    cases = [facts_for(SUSTAIN, opp_lifesteal=1, opp_heal=14156, antiheal_early=0),
             facts_for(PHYS, dmg="physical", phys_pct=72, armor_early=0),
             facts_for(RANGED, opp_ranged=1, boots_early=0, boots_type="none"),
             facts_for(side(40, 1, opp_lifesteal=1, done_items="Alpha") + side(40, 0, opp_lifesteal=1, done_items="Gamma"),
                       opp_lifesteal=1, dmg="magic", magic_pct=70, armor_items=2, mr_items=0, done_items="Gamma")]
    seen = set()
    for f in cases:
        for ins in itemadvice.insights(f):
            used = []
            text = engine.fill(ins["text"], f, used)        # raises on a literal digit or an unresolved placeholder
            assert used and "{" not in text
            seen.add(ins["theme"])
    assert seen == set(itemadvice.THEMES)


def test_boots_rule_handles_a_player_with_no_boots():
    f = facts_for(RANGED, opp_ranged=1, boots_early=0, boots_type="none")
    f["items"]["me"]["boots_min"] = None
    ins = themes(f)["item_boots"]
    assert "You did not buy boots" in ins["text"] and "items.me.boots_min" not in ins["text"]


def test_a_player_without_data_backed_advice_gets_no_insights():
    assert itemadvice.insights({"itemadvice": {"rows": [], "order_n": 3}}) == [] and itemadvice.insights({}) == []


def test_item_themes_are_classified_as_item_findings():
    assert set(itemadvice.THEMES) <= set(engine.ITEM_THEMES)
```

- [ ] **Step 2: Run to verify they fail**

Run: `python demo/test_itemadvice.py`
Expected: the five new tests FAIL (`AttributeError: module 'itemadvice' has no attribute 'insights'`, `ITEM_THEMES`).

- [ ] **Step 3: Implement the rules**

Append to `demo/itemadvice.py`:

```python
def insights(f):
    """Findings (engine format: kind, theme, score, title, text). Texts hold {placeholders} only; engine.fill fails on a literal digit.
    Wording is hedged and says what the data shows (winners vs losers in our ranked sample), never an instruction."""
    IA = f.get("itemadvice") or {}
    out = []

    def add(kind, theme, score, text, title=None):
        out.append({"kind": kind, "theme": theme, "score": score, "title": title, "text": text})

    s = IA.get("sustain")
    if s:
        head = ("{lane_opponent.champion} healed for {itemadvice.sustain.opp_heal} this game. In {itemadvice.sustain.n} {itemadvice.sustain.scope} against a healing opponent, "
                "{itemadvice.sustain.win_pct}% of winners had an anti-heal item within their first {itemadvice.order_n} completed items, against {itemadvice.sustain.lose_pct}% of losers. ")
        if s["early"]:
            add("good", "item_sustain", 9, "{lane_opponent.champion} healed for {itemadvice.sustain.opp_heal} this game. You had an anti-heal item within your first {itemadvice.order_n} completed items, "
                "as {itemadvice.sustain.win_pct}% of winners did in {itemadvice.sustain.n} {itemadvice.sustain.scope} against a healing opponent (losers: {itemadvice.sustain.lose_pct}%).")
        elif s["mine_min"] is None:
            add("tip", "item_sustain", 11, head + "You did not buy one. This is an association in our ranked sample, not proof.", "Build anti-heal early against a healing opponent")
        else:
            add("tip", "item_sustain", 11, head + "You bought yours at minute {itemadvice.sustain.mine_min}, later than that. This is an association in our ranked sample, not proof.",
                "Build anti-heal early against a healing opponent")

    r = IA.get("resist")
    if r:
        head = ("{itemadvice.resist.enemy_pct}% of the enemy team's damage was {itemadvice.resist.dmg_label}. In {itemadvice.resist.n} {itemadvice.resist.scope} against such teams, "
                "{itemadvice.resist.win_pct}% of winners had an item with {itemadvice.resist.resist_name} within their first {itemadvice.order_n} completed items, against {itemadvice.resist.lose_pct}% of losers. ")
        if r["early"]:
            add("good", "item_resist", 6, head + "You had one within your first {itemadvice.order_n} completed items.")
        else:
            add("tip", "item_resist", 12, head + "You had none in your first {itemadvice.order_n}. This is an association in our ranked sample, not proof.", "Match your first items to the enemy's damage")

    b = IA.get("boots")
    if b:
        no_boots = (f.get("items") or {}).get("me", {}).get("boots_min") is None
        if b["kind"] == "early":
            head = ("Against a {itemadvice.boots.shape} lane opponent ({lane_opponent.champion}), {itemadvice.boots.win_pct}% of winners in {itemadvice.boots.n} {itemadvice.boots.scope} bought boots "
                    "before their first completed item, against {itemadvice.boots.lose_pct}% of losers. ")
            if no_boots:
                add("tip", "item_boots", 6, head + "You did not buy boots. This is an association in our ranked sample, not proof.", "Consider boots earlier in this matchup")
            elif b["mine_early"]:
                add("good", "item_boots", 4, head + "You bought yours at minute {items.me.boots_min}, before your first completed item.")
            else:
                add("tip", "item_boots", 6, head + "You bought yours at minute {items.me.boots_min}, after your first completed item. This is an association in our ranked sample, not proof.",
                    "Consider boots earlier in this matchup")
        else:
            head = ("Against {itemadvice.boots.why} in {itemadvice.boots.n} {itemadvice.boots.scope}, {itemadvice.boots.win_pct}% of winners chose {itemadvice.boots.label}, "
                    "against {itemadvice.boots.lose_pct}% of losers. You chose {itemadvice.boots.mine_label}. This is an association in our ranked sample, not proof.")
            add("tip", "item_boots", 6, head, "Consider your boots choice for this matchup")

    m = IA.get("mismatch")
    if m:
        add("tip", "item_mismatch", 13, "{itemadvice.mismatch.enemy_pct}% of the enemy team's damage was {itemadvice.mismatch.dmg_label}, but your build had {itemadvice.mismatch.n_wrong} items with "
            "{itemadvice.mismatch.wrong_name} and none with {itemadvice.mismatch.right_name}. Resistances only help against the damage type they match.", "Your resistances did not match the enemy's damage")

    rare = IA.get("rare")
    if rare:
        add("tip", "item_rare", 7, "You completed {itemadvice.rare.item}. In {itemadvice.rare.n} {itemadvice.rare.scope} {itemadvice.rare.when}, {itemadvice.rare.win_pct}% of winners built it, "
            "against {itemadvice.rare.lose_pct}% of losers. It may have been a weaker choice here, though this is only an association in our ranked sample.", "An item few winners built in this situation")
    return out
```

In `demo/engine.py`:

1. Add `itemadvice` and `itemrows` to the import line: `import baseline_lookup, itemadvice, itemrows, lessons, lessonrows, rankbands`.
2. In `rules(f)`, directly after the line `I = f["items"]; Me, Op, Cmp, Rs = I["me"], I["opp"], I["compare"], I["resist"]` add `IA = f.get("itemadvice") or {}`.
3. Change the generic resist condition `if rz and Rs["dominant_share_pct"] >= I["params"]["resist_share"]:` to `if rz and Rs["dominant_share_pct"] >= I["params"]["resist_share"] and not IA.get("resist"):`.
4. Change the generic anti-heal condition `if B and B["enemy_heal"]["pct_below"] >= 75 and not Me["final_has_grievous"] and P["heals_on_teammates"] + P["shields_on_teammates"] == 0:` to `if B and B["enemy_heal"]["pct_below"] >= 75 and not Me["final_has_grievous"] and P["heals_on_teammates"] + P["shields_on_teammates"] == 0 and not IA.get("sustain"):`.
5. Directly above the line `out.extend(lessons.insights(f))` add `out.extend(itemadvice.insights(f))`.
6. Change `ITEM_THEMES = ("buildspeed", "boots", "resist", "antiheal")` to `ITEM_THEMES = ("buildspeed", "boots", "resist", "antiheal") + itemadvice.THEMES`.
7. In `build_entry`, directly after the line `rankbands.set_rank(f, rank_group)` add:

```python
    if names is not None:
        itemadvice.attach(f, itemrows.row_for(match, timeline, items_db, names, f["player"]["champion"]))
```

8. In `build_entry`, in the returned dict, add the key `"itemadvice": (f.get("itemadvice") or {}).get("rows", [])` next to `"compact"`: change the final return line to

```python
    return {"id": mid, "report": rep, "chart": chart, "meta": meta, "compact": json.dumps(compact, indent=1), "itemadvice": (f.get("itemadvice") or {}).get("rows", [])}, f, insights
```

- [ ] **Step 4: Run the tests**

Run: `python demo/test_itemadvice.py && python demo/test_lessons.py && python demo/test_coach.py && python demo/test_engine_rank.py`
Expected: `13/13 tests passed` for the first; the other three end with all tests passing (`test_engine_rank` needs git-ignored `probe_output/raw`; if it errors only because those files are missing, say so and treat it as skipped).

- [ ] **Step 5: Commit (ask the owner first)**

```bash
git add demo/itemadvice.py demo/engine.py demo/test_itemadvice.py
git commit -m "Item advice: finding rules and engine wiring"
```

---

### Task 6: App wiring and the "Item advice" panel

**Files:** modify `demo/app.py`, `demo/template.html`, `demo/test_report_layout.py`

- [ ] **Step 1: Write the failing page test**

In `demo/test_report_layout.py`: add to the `PROBE` script's object, after the line `gloss: document.querySelectorAll(".gl").length,`, the two entries

```js
  iaVisible: vis(document.querySelector("#itemadvice")),
  iaRows: document.querySelectorAll("#iatable tr").length,
```

and add this test above the line `if CHROME is None:`:

```python
def test_the_item_advice_panel_shows_only_with_rows():
    rows = [{"kind": "sustain", "situation": "Your lane opponent healed 14,156 over the game", "mine": "no anti-heal item",
             "winners": "100% of winners vs 0% of losers had anti-heal within their first 3 completed items (80 Garen top games; an association, not proof)"}]
    e = base_entry()
    e["itemadvice"] = rows
    p = run_page(e)
    assert p["iaVisible"] and p["iaRows"] == 2 and p["errors"] == []          # header row plus one row
    p = run_page(base_entry())
    assert not p["iaVisible"] and p["errors"] == []
```

Run: `python demo/test_report_layout.py`
Expected: the new test FAILS (no `#itemadvice` in the page yet).

- [ ] **Step 2: Template: panel markup, CSS and JS**

In `demo/template.html`, directly after the line `<div id="resist"></div>` (inside the "Your build" card) add:

```html
    <div id="itemadvice" hidden>
      <p class="title" style="margin-top:16px">Item advice for this matchup</p>
      <p class="note">Built from what winners and losers of the same champion and role built in similar games in our 20,000 ranked matches. An association, not proof; it is a suggestion to consider, not an instruction.</p>
      <div class="tablewrap"><table id="iatable"></table></div>
    </div>
```

Add this CSS next to the other table CSS (for example directly below the line starting `.tablewrap{`):

```css
#iatable th,#iatable td{text-align:left;vertical-align:top}
```

Add this function directly above `function drawItems(){`:

```js
function drawItemAdvice(D){
  const R = D.itemadvice || [], box = $("#itemadvice");
  box.hidden = !R.length;
  $("#iatable").innerHTML = R.length ? "<tr><th>Situation</th><th>What you built</th><th>Winners in similar games</th></tr>" + R.map(r=>`<tr><td>${esc(r.situation)}</td><td>${esc(r.mine)}</td><td>${esc(r.winners)}</td></tr>`).join("") : "";
}
```

and in `render`, change `drawCharts(); drawItems(); drawMoments();` to `drawCharts(); drawItems(); drawItemAdvice(D); drawMoments();`.

- [ ] **Step 3: App: pass the names**

In `demo/app.py`: change the import line `import clips, coach, llm, matchpage, riot_live, vlmcheck` to `import clips, coach, ddnames, llm, matchpage, riot_live, vlmcheck`; add below `_items, _vocab = {}, {}`:

```python
_names = {}


def names_for():
    """Data Dragon names and champion attack ranges (cached files). None when they cannot be loaded: the item advice is then skipped."""
    if "n" not in _names:
        try:
            _names["n"] = ddnames.Names.load()
        except Exception:
            _names["n"] = None
    return _names["n"]
```

and change the call `entry, facts, insights = build_entry(req["match_id"], match, tl, req["puuid"], idb, ddver)` to `entry, facts, insights = build_entry(req["match_id"], match, tl, req["puuid"], idb, ddver, names=names_for())`.

- [ ] **Step 4: Run the tests**

Run: `python demo/test_report_layout.py && python demo/test_app_clips.py && python demo/test_matchpage.py`
Expected: `8/8 tests passed` for the layout file (7 old + 1 new), and the others pass. Then run `python -c "import sys; sys.path.insert(0,'demo'); import app; print('app imports')"`.

- [ ] **Step 5: Look at a real report**

With Ollama running, start the app (`python demo/app.py --no-browser`) and open the recorded Kayn match with "Tuned coach", or build the page without a model by choosing "No AI model". In "Your build" look for the "Item advice for this matchup" table, and in "Build checks" for the new findings. Report what appears; if the table shows no rows for this match, say whether that is because no situation passed the data rule (check `entry["itemadvice"]` and the situation flags of the row) or because of a bug.

- [ ] **Step 6: Commit (ask the owner first)**

```bash
git add demo/app.py demo/template.html demo/test_report_layout.py
git commit -m "Report page: item advice panel and names for the item rows"
```

---

### Task 7: Gate measurement with the tuned and the stock model

**Files:** modify `demo/eval_llm.py`

- [ ] **Step 1: Add the two options**

In `demo/eval_llm.py`:

1. After `ap.add_argument("--tag", default=None, help="file label (default: model name)")` add:

```python
ap.add_argument("--split", choices=["all", "brief"], default="all", help="brief = only matches of the brief set (never in the item tables)")
ap.add_argument("--item-advice", action="store_true", help="attach the item advice (needs demo/rulebook/tables/v1/itemadvice.json)")
```

2. Add `import itemadvice, itemrows, ddnames, rankbands` to the imports (after `import coach`).
3. After the line `ids = [r[0] for r in db.execute("select match_id from matches where status='done'")]` add:

```python
if a.split == "brief":
    ids = [m for m in ids if rankbands.split_of(m) == "brief"]
NAMES = ddnames.Names.load() if a.item_advice else None
```

4. After the line `f["baseline"] = baseline_lookup.context(f)  # data-driven checks ...` (keep that line) add:

```python
        if a.item_advice:
            itemadvice.attach(f, itemrows.row_for(m, t, idb, NAMES, f["player"]["champion"]))
```

(`f["items"]["data_dragon_version"]` is not set by this script; the item rules do not need it.)

5. In the record dict, add `"item_findings": sum(1 for i in ins if i["theme"] in itemadvice.THEMES)` before `"first_ok"`.

6. In the printed summary, add a line after the `mean coverage` line:

```python
    print(f"matches with at least one item-advice finding: {sum(1 for r in ok if r.get('item_findings'))}/{n}")
```

- [ ] **Step 2: Run the measurements (needs Ollama and the models; each run takes tens of minutes)**

Same 200 brief-set matches and the same seed for all four runs (tags are file labels):

```bash
python demo/eval_llm.py --model coach-qwen3-4b-v1 --n 200 --seed 11 --split brief --tag item_off_tuned
python demo/eval_llm.py --model coach-qwen3-4b-v1 --n 200 --seed 11 --split brief --item-advice --tag item_on_tuned
python demo/eval_llm.py --model qwen3:8b --n 200 --seed 11 --split brief --tag item_off_stock
python demo/eval_llm.py --model qwen3:8b --n 200 --seed 11 --split brief --item-advice --tag item_on_stock
```

Do not run Ollama inference while another job uses the GPU.

- [ ] **Step 3: Report to the owner**

Give, per run: first-attempt gate pass, pass after retries, numbers verified, names verified, how many matches had at least one item-advice finding, and the first-attempt violation types. State the decision rule of spec section 6: if the tuned model's first-attempt pass with item advice is more than 5 points below its own "off" result, say so and list the options (stock model for the report, or a retrain), without choosing. Also read ten of the new report texts yourself (the `report` field of `research/llm_eval/item_on_tuned.jsonl`) and say whether the item advice reads sensibly, or invents causes, or repeats itself.

- [ ] **Step 4: Record (after the owner's go)**

Add one paragraph to `CLAUDE.md` (session S-044 entry, before the "Next free IDs" line): what was built, the feasibility numbers from Task 3, the gate numbers from this task, what was not checked, and the open decisions. Commit only on the owner's go: `git add demo/eval_llm.py demo/rulebook/tables/v1/itemadvice.json CLAUDE.md`.

---

## Self-review

**Spec coverage:** section 1 decisions (data-backed hybrid, situations, timing, post-match wording) are Tasks 2-5; section 2 data facts are the base of Tasks 1-3; section 3 detection is `itemrows` (situation fields) and `itemtable.in_situation`; section 4 measures, the 30/30 and 15-point rule, the hash-split table side, the two tiers and "no data, no advice" are `itemtable` and `itemadvice.best_measure`; section 5 findings (need findings, wrong-build a and b, replacing the generic rules, number placeholders only, `ITEM_THEMES`, the panel) are Tasks 4-6; section 6 (model unchanged, gate measurement, 5-point rule) is Task 7; section 7 limits are in the finding texts ("an association, not proof") and the panel note; section 8 order of work is the task order with the stop point after step 1; section 9 exclusions are respected.

**Deviations (also at the top):** damage type from the enemy team's dealt damage; the panel numbers are plain text; the rare-item rule adds a floor of `min_pp` percent for losers (PROPOSED) so a one-percent difference cannot flag an item.

**Known risks:** the model's 60-word entry limit may be tight for the longer finding texts (Task 7 shows it as `too_long` violations); the boots finding mixes two kinds of claim and picks the larger gap; tier 1 item names are only valid for patches where the item kept its id; the synthetic test expectations are computed by hand and may need a one-off correction when run, which the steps allow with a stated reason.

**Type consistency:** row fields are defined once (`itemrows.FIELDS`) and used by `itemtable` (`opp_heal`, `opp_lifesteal`, `dmg`, `opp_ranged`, `boots_type`, `boots_early`, `antiheal_early`, `armor_early`, `mr_early`, `done_items`) and `itemadvice` (the same plus `phys_pct`, `magic_pct`, `armor_items`, `mr_items`, `antiheal_min`); the facts keys `sustain`, `resist`, `boots`, `mismatch`, `rare`, `rows`, `order_n` are defined in Task 4 and used in Task 5's templates and Task 6's panel.
