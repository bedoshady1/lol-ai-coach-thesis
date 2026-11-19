# Report Page Layout and Enhancements Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn the report page into a clean player view (Top 3, coach report, at most 5 key fights, two charts) with a switch that shows the developer sections, plus readability polish.

**Architecture:** Selection logic (fight rank, which fights the player sees, the Top 3 lines) lives in Python in `demo/matchpage.py` and is unit-tested without a browser. `demo/template.html` only displays it: a `data-view` attribute on `<html>` plus a `.dev-only` class hides developer material in the player view, and `drawFights`/`drawTop3` render from the Python fields. A headless-Chrome probe test (`demo/test_report_layout.py`) checks what is actually visible, using a committed example page as base data.

**Tech Stack:** Python 3 (stdlib, existing `vision/testkit.py` runner), vanilla JS and CSS in one HTML template, headless Chrome for the layout test (skipped when Chrome is not installed).

**Spec:** `docs/superpowers/specs/2026-11-18-report-layout-and-enhancements-design.md`

**Commit steps:** each task ends with a commit step. The owner asks for commits explicitly, so the executor asks before running them.

**How tests run in this repo:** `python demo/test_matchpage.py` (each test file runs itself through `testkit.run` and prints PASS/FAIL per test, then `N/N tests passed`).

---

## File structure

| File | Change | Responsibility |
|---|---|---|
| `demo/matchpage.py` | modify | `rank_fight`, `player_ids`, `top3`; cards get `involved`, `died`, `my_kills`, `my_assists`, `rank`; result gets `player_ids` |
| `demo/test_matchpage.py` | modify | tests for the above |
| `demo/app.py` | modify (1 line) | `entry["top3"] = matchpage.top3(entry)` |
| `demo/template.html` | modify | view switch, new body order, `.dev-only`, Top 3, fight selection, glossary, phone and print CSS, rewritten fixed text |
| `demo/test_report_layout.py` | create | headless-Chrome probe test of the rendered page |

---

### Task 1: Fight rank, player-view ids and the card fields

**Files:**
- Modify: `demo/matchpage.py`
- Test: `demo/test_matchpage.py`

- [ ] **Step 1: Write the failing tests**

Add these tests to `demo/test_matchpage.py` directly above the line `testkit.run(globals())`:

```python
def test_rank_fight_follows_the_spec_formula():
    r = matchpage.rank_fight
    assert r("team fight", "lost", True, True) == 5      # 2 shape + 2 death + 1 lost
    assert r("team fight", "won", True, False) == 2
    assert r("small fight", "lost", True, False) == 2
    assert r("duel", "won", True, False) == 0
    assert r("team fight", "even", True, True) is None   # an even outcome is never a key fight
    assert r("team fight", "lost", False, False) is None  # the player took no part


def test_player_ids_takes_the_top_ranked_in_game_order():
    cards = [{"fight_id": f"F{i}", "minute": float(i), "rank": rk} for i, rk in enumerate([1, None, 4, 4, 0, 3, 2], start=1)]
    assert matchpage.player_ids(cards, limit=3) == ["F3", "F4", "F6"]            # ranks 4, 4, 3; shown in game order
    assert matchpage.player_ids(cards, limit=99) == ["F1", "F3", "F4", "F5", "F6", "F7"]   # F2 has no rank (not eligible)
    assert matchpage.player_ids([]) == []
    tie = [{"fight_id": "A", "minute": 9.0, "rank": 2}, {"fight_id": "B", "minute": 3.0, "rank": 2}]
    assert matchpage.player_ids(tie, limit=1) == ["B"]                             # ties go to the earlier minute


def test_cards_carry_involvement_and_rank():
    r = run(EV1)
    c = r["cards"][0]
    assert c["involved"] is True and c["died"] is True and isinstance(c["my_kills"], int) and isinstance(c["my_assists"], int)
    assert c["rank"] == matchpage.rank_fight(c["shape"], c["outcome"], True, True) and c["rank"] is not None
    assert r["player_ids"] == [c["fight_id"]]
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `python demo/test_matchpage.py`
Expected: the three new tests FAIL (`AttributeError: module 'matchpage' has no attribute 'rank_fight'` and a `KeyError: 'involved'`); the older tests still PASS.

- [ ] **Step 3: Implement**

In `demo/matchpage.py`, after the line `OUTCOME_ORDER = ("won", "lost", "even")` add:

```python
PLAYER_CARDS = 5                                  # PROPOSED (owner-approved starting point): how many full fight cards the player view shows
SHAPE_POINTS = {"team fight": 2, "small fight": 1}   # a duel or an unknown shape scores 0


def rank_fight(shape, outcome, involved, died):
    """Score of a fight for the player view (PROPOSED, our choice, not a finding). None = not eligible: the player took no part, or the outcome was even."""
    if not involved or outcome == "even":
        return None
    return SHAPE_POINTS.get(shape, 0) + (2 if died else 0) + (1 if outcome == "lost" else 0)


def player_ids(cards, limit=PLAYER_CARDS):
    """Ids of the cards the player view shows in full: the `limit` highest ranks (ties go to the earlier minute), returned in game order.
    Only cards (the fights that got a note slot) are ranked; fights beyond the generation cap never get here."""
    ranked = sorted((c for c in cards if c.get("rank") is not None), key=lambda c: (-c["rank"], c["minute"]))[:limit]
    keep = {c["fight_id"] for c in ranked}
    return [c["fight_id"] for c in cards if c["fight_id"] in keep]
```

In `fight_cards`, replace the `base = {...}` assignment

```python
        base = {"fight_id": w["fight_id"], "minute": round(F["first_kill_s"] / 60, 1), "outcome": sheet["outcome"], "shape": _shape(F["took_part"]),
                "context": _e(sheet["context"])}
```

with

```python
        shape = _shape(F["took_part"])
        base = {"fight_id": w["fight_id"], "minute": round(F["first_kill_s"] / 60, 1), "outcome": sheet["outcome"], "shape": shape,
                "context": _e(sheet["context"]), "involved": bool(F["involved"]), "died": bool(F["died"]), "my_kills": int(F["my_kills"]), "my_assists": int(F["my_assists"]),
                "rank": rank_fight(shape, sheet["outcome"], bool(F["involved"]), bool(F["died"]))}
```

and replace the final return line

```python
    return {"model": fight_model, "counts": counts, "cards": cards, "extra": extra, "unreachable": unreachable}
```

with

```python
    return {"model": fight_model, "counts": counts, "cards": cards, "extra": extra, "unreachable": unreachable, "player_ids": player_ids(cards)}
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `python demo/test_matchpage.py`
Expected: all tests PASS (the previous 11 plus 3 new = `14/14 tests passed`).

- [ ] **Step 5: Commit (ask the owner first)**

```bash
git add demo/matchpage.py demo/test_matchpage.py
git commit -m "Fight cards: involvement fields, rank score and player-view ids"
```

---

### Task 2: Top 3 selection and wiring

**Files:**
- Modify: `demo/matchpage.py`, `demo/app.py:186` (line numbers as of 2026-11-18)
- Test: `demo/test_matchpage.py`

- [ ] **Step 1: Write the failing tests**

Add above `testkit.run(globals())` in `demo/test_matchpage.py`:

```python
def _c(fid, minute, outcome, rank, advice=("Try this.",), headline="H"):
    return {"fight_id": fid, "minute": minute, "outcome": outcome, "rank": rank, "note": {"headline": headline, "advice": list(advice)}}


LLM = {"report": {"went_well": ["good <b>x</b>"], "work_on": [{"title": "T", "html": "body"}]}}
RULES = {"good": ["rule good"], "tips": [{"title": "RT", "body": "rule body"}]}


def test_top3_picks_from_the_visible_fights_and_the_report():
    cards = [_c("A", 3.0, "won", 3, headline="Won it"), _c("B", 6.0, "lost", 5, advice=("Do X.", "Do Y.")), _c("C", 9.0, "lost", 9)]
    e = {"fights": {"cards": cards, "player_ids": ["A", "B"]}, "llm": LLM, "report": RULES}
    t = matchpage.top3(e)
    assert [x["label"] for x in t] == ["Best moment", "Biggest lesson", "Try next game"]
    assert t[0]["html"] == "Won it" and t[0]["target"] == "A" and t[0]["from"] == "Fight at minute 3.0"
    assert t[1]["html"] == "<b>T</b> body" and t[1]["target"] == "coach"
    assert t[2]["html"] == "Do X." and t[2]["target"] == "B"       # C ranks higher but is not shown in the player view, so it is never chosen


def test_top3_falls_back_and_leaves_out_what_it_cannot_source():
    e = {"fights": {"cards": [_c("B", 6.0, "lost", 5)], "player_ids": ["B"]}, "llm": LLM, "report": RULES}
    t = matchpage.top3(e)
    assert [x["label"] for x in t] == ["Best moment", "Biggest lesson", "Try next game"] and t[0]["html"] == "good <b>x</b>" and t[0]["target"] == "coach"
    t = matchpage.top3({"report": RULES})                                  # no fights, no AI report: the rule-based text fills the first two lines
    assert [x["label"] for x in t] == ["Best moment", "Biggest lesson"] and t[0]["html"] == "rule good" and t[1]["html"] == "<b>RT</b> rule body"
    assert matchpage.top3({}) == [] and matchpage.top3({"report": {"good": [], "tips": []}}) == []
    noadvice = {"fights": {"cards": [_c("B", 6.0, "lost", 5, advice=())], "player_ids": ["B"]}}
    assert matchpage.top3(noadvice) == []                                  # a lost fight with no advice line gives no third line


def test_top3_ignores_cards_without_a_note():
    c = _c("A", 3.0, "won", 3)
    c["note"] = None
    assert matchpage.top3({"fights": {"cards": [c], "player_ids": ["A"]}}) == []
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `python demo/test_matchpage.py`
Expected: the three new tests FAIL with `AttributeError: module 'matchpage' has no attribute 'top3'`.

- [ ] **Step 3: Implement**

Add to `demo/matchpage.py` below `player_ids`:

```python
def top3(entry):
    """The three lines above the coach report (spec section 4). Each line is chosen from text that already passed its gate; nothing is generated here.
    A line with no source is left out. `target` is a fight id or "coach" (the page scrolls to the visible coach report)."""
    F = entry.get("fights") or {}
    shown = set(F.get("player_ids") or [])
    ranked = sorted((c for c in F.get("cards", []) if c.get("note") and c.get("rank") is not None and c["fight_id"] in shown), key=lambda c: (-c["rank"], c["minute"]))
    L = (entry.get("llm") or {}).get("report")
    rep = entry.get("report") or {}
    out = []
    won = next((c for c in ranked if c["outcome"] == "won"), None)
    if won:
        out.append({"label": "Best moment", "html": won["note"]["headline"], "from": f"Fight at minute {won['minute']}", "target": won["fight_id"]})
    else:
        text = (L["went_well"][0] if L and L.get("went_well") else None) or ((rep.get("good") or [None])[0])
        if text:
            out.append({"label": "Best moment", "html": text, "from": "Coach report", "target": "coach"})
    if L and L.get("work_on"):
        w = L["work_on"][0]
        out.append({"label": "Biggest lesson", "html": f"<b>{w['title']}</b> {w['html']}", "from": "Coach report", "target": "coach"})
    elif rep.get("tips"):
        t = rep["tips"][0]
        out.append({"label": "Biggest lesson", "html": f"<b>{t['title']}</b> {t['body']}", "from": "Coach report", "target": "coach"})
    lost = next((c for c in ranked if c["outcome"] == "lost" and c["note"].get("advice")), None)
    if lost:
        out.append({"label": "Try next game", "html": lost["note"]["advice"][0], "from": f"Fight at minute {lost['minute']}", "target": lost["fight_id"]})
    return out
```

In `demo/app.py`, in `make_report`, directly before the line `rid = uuid.uuid4().hex[:10]` add:

```python
    entry["top3"] = matchpage.top3(entry)
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `python demo/test_matchpage.py && python -c "import sys; sys.path.insert(0,'demo'); import app; print('app imports')"`
Expected: `17/17 tests passed` and `app imports`.

- [ ] **Step 5: Commit (ask the owner first)**

```bash
git add demo/matchpage.py demo/app.py demo/test_matchpage.py
git commit -m "Report page: Top 3 selection from gated text"
```

---

### Task 3: The layout probe test (written first, fails until Tasks 4 and 5)

**Files:**
- Create: `demo/test_report_layout.py`

The test fills `demo/template.html` with data, loads it in headless Chrome and reads back what is really visible, via a small probe script appended to the page. The base data is the committed example page `examples/Ahri_EUN1_4017021587_loss_ai.html` (it has an AI report). Fights and Top 3 are added synthetically.

- [ ] **Step 1: Write the test file**

Create `demo/test_report_layout.py`:

```python
"""Layout tests for demo/template.html in headless Chrome: what is visible in the player view and in the How it works view.
Base data: the committed example page (AI report included); fights and the Top 3 are synthetic. Skipped when Chrome is not installed."""
import html as htmlmod, json, pathlib, re, shutil, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "vision"))
import testkit

TPL = (HERE / "template.html").read_text(encoding="utf-8")
EXAMPLE = HERE.parent / "examples" / "Ahri_EUN1_4017021587_loss_ai.html"
CHROME = next((p for p in (shutil.which("chrome"), shutil.which("google-chrome"), r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                           r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe") if p and pathlib.Path(p).exists()), None)

ERRORS = "<script>window.__errors=[];window.addEventListener('error',function(e){window.__errors.push(e.message)});</script>"
PROBE = """<script>(function(){
 const vis = e => !!e && e.getClientRects().length > 0;
 const r = {
  rendered: document.querySelectorAll("#stats .stat").length,
  visibleDev: [...document.querySelectorAll(".dev-only")].filter(vis).length,
  devTotal: document.querySelectorAll(".dev-only").length,
  cards: [...document.querySelectorAll("#fcards .fcard")].map(e => e.id),
  other: document.querySelectorAll("#fextra li").length,
  top3: [...document.querySelectorAll("#top3list li")].map(e => e.querySelector("b").textContent),
  top3Visible: vis(document.querySelector("#top3")),
  tabsVisible: vis(document.querySelector("#tabs")),
  llmVisible: vis(document.querySelector("#llmsec")),
  ruleVisible: vis(document.querySelector("#rulesec")),
  gloss: document.querySelectorAll(".gl").length,
  view: document.documentElement.dataset.view || null,
  width: innerWidth, hscroll: document.documentElement.scrollWidth > document.documentElement.clientWidth,
  errors: window.__errors
 };
 const p = document.createElement("pre"); p.id = "probe"; p.textContent = JSON.stringify(r); document.body.appendChild(p);
})();</script>"""


def base_entry():
    t = EXAMPLE.read_text(encoding="utf-8")
    i = t.index("const DATA = ") + len("const DATA = ")
    data = json.JSONDecoder().raw_decode(t[i:])[0]      # the page's DATA is a list with one entry per match
    return data[0] if isinstance(data, list) else data


def card(n, rank, outcome="lost", shape="team fight", note=True):
    k = {"fight_id": f"M_F{n:02d}", "minute": float(n * 3), "outcome": outcome, "shape": shape, "context": f"Context {n}",
         "facts": [{"id": "F1", "kind": "context", "label": "Context", "text": "a fact"}], "hints": [], "note": None, "reason": "rejected", "attempts": [],
         "clip": None, "window": {"start_s": n * 180.0, "end_s": n * 180.0 + 25}, "clip_start_s": None, "vlm": None,
         "involved": rank is not None, "died": False, "my_kills": 0, "my_assists": 0, "rank": rank}
    if note:
        k["note"] = {"headline": f"Headline {n}", "factors": [{"refs": ["F1"], "text": "a factor"}], "verdict": "even_trade", "verdict_label": "even trade",
                     "read": "A read.", "advice": ["An advice."], "check": ["A question?"], "encouragement": ""}
        k["reason"] = None
    return k


def entry_with(cards, player_ids, extra=(), top3=None, llm="keep"):
    e = base_entry()
    e["fights"] = {"model": "fake", "counts": {"won": 1, "lost": max(len(cards) - 1, 0), "even": 0, "verdicts": {"even trade": len(cards)}}, "cards": cards,
                   "extra": list(extra), "unreachable": False, "player_ids": player_ids}
    if top3 is not None:
        e["top3"] = top3
    if llm != "keep":
        e["llm"] = llm
    return e


def run_page(entry, view="player", width=1200):
    page = TPL.replace("__APPBAR__", "").replace("__RID__", "t").replace("__DATA__", json.dumps([entry]).replace("</", "<\\/"))
    page = page.replace("<body>", "<body>" + ERRORS).replace("</body>", PROBE + "</body>")
    d = pathlib.Path(tempfile.mkdtemp(prefix="layout_"))
    f = d / "page.html"
    f.write_text(page, encoding="utf-8")
    out = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-sandbox", f"--user-data-dir={d / 'profile'}", f"--window-size={width},900",
                          "--virtual-time-budget=4000", "--dump-dom", f.as_uri() + "?view=" + view], capture_output=True, text=True, timeout=120).stdout
    m = re.search(r'<pre id="probe">(.*?)</pre>', out, re.S)
    assert m, "no probe in the page dump: " + out[:300]
    return json.loads(htmlmod.unescape(m.group(1)))


SEVEN = [card(n, rank=8 - n) for n in range(1, 8)]            # ranks 7..1; the five best are fights 1-5
FIVE_IDS = [c["fight_id"] for c in SEVEN[:5]]
EXTRA = [{"fight_id": "M_F09", "minute": 27.0, "outcome": "even", "shape": "duel", "context": "Context 9", "involved": False, "died": False, "my_kills": 0, "my_assists": 0, "rank": None}]
TOP3 = [{"label": "Best moment", "html": "Nice <b>fight</b>", "from": "Fight at minute 3.0", "target": "M_F01"}, {"label": "Biggest lesson", "html": "Lesson", "from": "Coach report", "target": "coach"}]


def test_the_base_page_renders_without_script_errors():
    p = run_page(base_entry())
    assert p["rendered"] == 6 and p["errors"] == [], p


def test_the_player_view_hides_developer_material_and_extra_fights():
    p = run_page(entry_with(SEVEN, FIVE_IDS, EXTRA), view="player")
    assert p["view"] == "player" and p["devTotal"] >= 3 and p["visibleDev"] == 0
    assert p["cards"] == FIVE_IDS and p["other"] == 3          # two ranked-out cards plus one fight beyond the cap
    assert not p["tabsVisible"] and p["gloss"] > 0 and p["errors"] == []


def test_the_how_it_works_view_shows_everything():
    p = run_page(entry_with(SEVEN, FIVE_IDS, EXTRA), view="dev")
    assert p["view"] == "dev" and p["visibleDev"] == p["devTotal"] > 0
    assert len(p["cards"]) == 7 and p["other"] == 1 and p["errors"] == []


def test_top3_shows_only_the_lines_it_has():
    p = run_page(entry_with(SEVEN, FIVE_IDS, top3=TOP3))
    assert p["top3Visible"] and p["top3"] == ["Best moment", "Biggest lesson"]
    assert not run_page(entry_with(SEVEN, FIVE_IDS))["top3Visible"]


def test_the_rule_based_report_only_shows_when_there_is_no_ai_report():
    p = run_page(base_entry(), view="player")
    assert p["llmVisible"] and not p["ruleVisible"]
    p = run_page(base_entry(), view="dev")
    assert p["llmVisible"] and p["ruleVisible"]
    p = run_page(entry_with(SEVEN, FIVE_IDS, llm=None), view="player")
    assert p["ruleVisible"] and not p["llmVisible"]


def test_a_phone_width_page_does_not_scroll_sideways():
    p = run_page(entry_with(SEVEN, FIVE_IDS, top3=TOP3), width=390)
    if p["width"] > 600:
        print("note: this Chrome did not honour a 390 px window; sideways-scroll check skipped")
        return
    assert not p["hscroll"], p


def test_the_template_has_print_rules_for_the_developer_sections():
    block = TPL[TPL.index("@media print"):]
    assert ".dev-only" in block.split("}")[0] or ".dev-only" in block[:600]


if CHROME is None:
    print("SKIP: Chrome not found, layout tests not run")
    sys.exit(0)
testkit.run(globals())
```

- [ ] **Step 2: Run the test to verify the state before the template changes**

Run: `python demo/test_report_layout.py`
Expected: `test_the_base_page_renders_without_script_errors` PASSES (the old template renders the example); the player-view, dev-view, top-3, rule-based and print tests FAIL (no `#top3`, `.dev-only` or `#rulesec` yet). If the base-page test fails with script errors, stop and read `errors` in the assertion message: the example data is older than the current template and the base entry needs the missing field added in `base_entry()`.

- [ ] **Step 3: Commit (ask the owner first)**

```bash
git add demo/test_report_layout.py
git commit -m "Layout test for the report page (headless Chrome probe)"
```

---

### Task 4: Template markup, view switch and the developer-section class

**Files:**
- Modify: `demo/template.html` (title; the CSS block end; the whole `<main>` body, lines 116-236; the JS top; `drawLlm`; `render` tab hiding)

- [ ] **Step 1: Title and CSS**

In `demo/template.html` change line 6 to `<title>AI Post-Match Coach</title>`.

Add this CSS directly above the line `footer{margin-top:36px;color:var(--muted);font-size:12.5px}`:

```css
html:not([data-view="dev"]) .dev-only{display:none!important}
.tabs[hidden]{display:none}
.viewbar{display:flex;justify-content:flex-end;margin-bottom:6px}
.trust{color:var(--ink2);margin:0 0 6px;font-size:14px}
.top3{margin-top:18px}
.top3 ol{list-style:none;margin:0;padding:0;display:grid;gap:10px}
.top3 li{display:grid;grid-template-columns:8em minmax(0,1fr);gap:4px 12px;align-items:baseline;background:var(--card);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:12px;padding:12px 16px}
.top3 li b.lab{color:var(--ink2);font-size:12.5px;text-transform:uppercase;letter-spacing:.05em}
.top3 .from{grid-column:2;font-size:12.5px;color:var(--accent);text-decoration:none}
.top3 .from:hover{text-decoration:underline}
```

- [ ] **Step 2: Replace the page body**

Replace everything from the line `<main>` through the line `</main>` (lines 116-236 as of 2026-11-18) with the block below. The ids `head`, `stats`, `c1`, `l1`, `t2`, `n2`, `c2`, `l2`, `c3`, `l3`, `table`, `citem`, `litem`, `itemlists`, `resist`, `map`, `lmap`, `mapnote`, `chips`, `moments`, `llmsec` and its children, `fightsec`, `fstrip`, `fcards`, `fextra`, `ffoot`, `rulehead`, `enc`, `ctx`, `adv`, `build`, `ground`, `defs`, `compact`, `mid` are unchanged because the JS uses them.

```html
<main>
__APPBAR__
  <div class="viewbar"><button class="btn" id="viewbtn" type="button" aria-pressed="false">Show how it works</button></div>
  <h1>AI Post-Match Coach</h1>
  <p class="trust">Written by an AI and checked against your match data. These are suggestions, not verdicts.</p>
  <div class="banner dev-only"><b>Status:</b> a research prototype. Findings are selected by rules from the match's own data. The report and the fight notes are written by local models and then checked by code: every number, champion and item name must match the data, and the tone rules must hold. The checks cannot tell whether the advice is right. Whether this kind of feedback improves players' experience is what the thesis study will measure; no result exists yet. Player names are removed.</div>
  <div class="tabs" id="tabs" role="tablist"></div>

  <div id="view">
  <h2>The match</h2>
  <div class="card" id="head"></div>
  <div class="stats" id="stats"></div>

  <section class="top3" id="top3" hidden>
    <h2>Top 3 for this match</h2>
    <ol id="top3list"></ol>
  </section>

  <div id="llmsec" hidden>
  <h2>Coach report <span style="text-transform:none;letter-spacing:0;font-weight:500">- written by <span id="llmmodel"></span>, checked against your match data</span></h2>
  <div class="card llm">
    <p id="llmopen" class="lead"></p>
    <div class="llmgrid">
      <div id="llmgood"><h3>What went well</h3><ul></ul></div>
      <div id="llmctx"><h3>Team context</h3><ul></ul></div>
      <div id="llmtips"><h3>Things to work on</h3><ol class="advice"></ol></div>
      <div id="llmbuild"><h3>Build checks</h3><ul></ul></div>
    </div>
    <p id="llmclose" class="lead" style="margin-top:12px"></p>
    <div><span class="badge" id="llmgate"></span></div>
    <details><summary>How this text is checked</summary><div class="note" id="llmhow"></div></details>
  </div>
  </div>

  <div id="rulesec">
  <h2 id="rulehead">Coach's report</h2>
  <div class="report">
    <div class="card enc"><h3>What you did well</h3><ul id="enc"></ul></div>
    <div class="col">
      <div class="card ctx"><h3>Team context</h3><ul id="ctx"></ul>
        <p class="note" style="margin-top:10px">Context is limited to measurable team data, and always paired with advice about what you control.</p></div>
      <div class="card adv"><h3>Things to work on</h3><ol class="advice" id="adv"></ol></div>
    </div>
    <div class="card bld"><h3>Build checks</h3><ul class="checks" id="build"></ul>
      <p class="note" style="margin-top:8px">Compared with your lane opponent and the damage you actually took. The full timelines are in "Your build" below.</p></div>
    <div><span class="badge">&#10003; <span id="ground"></span></span></div>
  </div>
  </div>

  <div id="fightsec" hidden>
  <h2>Key fights <span style="text-transform:none;letter-spacing:0;font-weight:500">- <span id="fightmodel"></span></span></h2>
  <div class="fstrip" id="fstrip"></div>
  <div id="fcards"></div>
  <div id="fextra"></div>
  <p class="note" id="ffoot"></p>
  </div>

  <h2>How the game went</h2>
  <div class="charts">
    <div class="card">
      <p class="title">Team gold lead, team fights and key moments</p>
      <p class="note">Above zero your team is ahead. Shaded bands are team fights (green: your team won, red: lost). Hover or tap for details.</p>
      <div class="chartwrap" id="c1"></div>
      <div class="legend" id="l1"></div>
    </div>
  </div>

  <h2>Your build</h2>
  <div class="card">
    <p class="title">Build timeline: you vs your lane opponent</p>
    <p class="note">Each marker is a completed item or boots purchase, from the match timeline. Hover a marker for its name.</p>
    <div class="chartwrap" id="citem"></div>
    <div class="legend" id="litem"></div>
    <div class="itemgrid" id="itemlists"></div>
    <p class="title" style="margin-top:16px">Damage you took vs your resistances</p>
    <div id="resist"></div>
  </div>

  <div class="dev-only" id="devsec">
  <h2>More charts</h2>
  <div class="charts">
    <div class="card">
      <p class="title" id="t2"></p><p class="note" id="n2"></p>
      <div class="chartwrap" id="c2"></div><div class="legend" id="l2"></div>
    </div>
    <div class="card">
      <p class="title">Distance to your nearest ally</p>
      <p class="note">Map units at each minute snapshot (exact, not interpolated). Lower means closer to your team.</p>
      <div class="chartwrap" id="c3"></div><div class="legend" id="l3"></div>
    </div>
  </div>
  <details><summary>Table view of the chart data</summary><div class="tablewrap" id="table"></div></details>

  <h2>Where was everyone? Objectives, fights and deaths</h2>
  <div class="card">
    <div class="mapgrid">
      <div>
        <div class="mapbox"><svg id="map" viewBox="0 0 360 360" role="img" aria-label="Schematic map with player positions at the selected moment"></svg></div>
        <div class="legend" id="lmap"></div>
        <p class="note" id="mapnote"></p>
      </div>
      <div>
        <div class="chips" id="chips"></div>
        <div class="moments" id="moments"></div>
      </div>
    </div>
  </div>

  <h2>How it works</h2>
  <div class="pipeline">
    <div class="step"><b>1 · Riot API</b>Match summary and minute-by-minute timeline<br><em>about 150 fields per player</em></div>
    <div class="step"><b>2 · Signals</b>Gold, CS, deaths, objectives, fights, positions<br><em>computed in code</em></div>
    <div class="step"><b>3 · Rules pick findings</b>Only those the data supports<br><em>thresholds from 20,000 ranked matches</em></div>
    <div class="step"><b>4 · A local model writes</b>The report and the fight notes<br><em>from the findings and fact sheets</em></div>
    <div class="step"><b>5 · Checks</b>Numbers and names traced to fields<br><em>hover a dotted number</em></div>
  </div>

  <h2>Definitions used</h2>
  <div class="card defs" id="defs"></div>

  <h2>Compact fact summary of the match</h2>
  <details><summary>Facts only, no raw match data</summary><pre id="compact"></pre></details>

  <h2>What this report cannot do</h2>
  <ul class="limits card" style="padding-left:34px">
    <li><b>Positions are approximate.</b> The Timeline stores one position per player per minute. Positions at an objective, fight or death are interpolated between two snapshots, so "near" and "alone" are estimates. Exact positions exist only where the game records them (the victim at a kill, the monster at an objective).</li>
    <li>It cannot tell whether a decision was <i>correct</i>, only what happened around it. Advice is framed as suggestions, which is our reading of Riot's "highlight, don't dictate" rule (not confirmed by Riot).</li>
    <li>No chat text and no ping locations (the match data has only ping counts per match). Nothing about mechanical skill. Wards have no positions in the events.</li>
    <li>The verdict, read and advice in a fight note are a model's opinion, learned from notes written by an AI. The checker verifies numbers, names, tone and that the verdict does not contradict the computed facts. In the owner's blind read of 20 note pairs the tuned fight model was preferred in 9 and the stock model in 10 (1 tie), so the notes' quality is not established.</li>
    <li>Clip measurements (camera, ally icons, health bars, summoner spells) are read by image code and were checked on one recorded match; the thresholds are our own choices.</li>
    <li>Benchmarks come from 20,000 ranked matches pooled by champion and role, not by the player's own rank.</li>
    <li>Whether encouragement raises enjoyment is a hypothesis: earlier work found it was valued and reduced tension but did not raise enjoyment in one session. Measuring it is the thesis study.</li>
  </ul>
  </div>
  </div>
  <footer>Data: Riot Games API, match <span id="mid"></span>. This product is not endorsed by Riot Games and does not reflect the views of Riot Games or anyone officially involved in producing or managing League of Legends.</footer>
</main>
```

- [ ] **Step 3: View switch and tab hiding**

In the script, directly after the line `$("#tabs").addEventListener("click",e=>{const b=e.target.closest(".tab"); if(b){cur=+b.dataset.i; selMoment=null; render();}});` add:

```js
$("#tabs").hidden = DATA.length < 2;

/* view: "player" (default) or "dev" (How it works). The query string wins; localStorage remembers the last choice. */
const VIEW_KEY = "coachView";
function getView(){
  const q = new URLSearchParams(location.search).get("view");
  if(q==="dev" || q==="player") return q;
  try{ return localStorage.getItem(VIEW_KEY)==="dev" ? "dev" : "player"; }catch(e){ return "player"; }
}
const isDev = () => document.documentElement.dataset.view === "dev";
function setView(v){
  document.documentElement.dataset.view = v;
  try{ localStorage.setItem(VIEW_KEY, v); }catch(e){}
  $("#viewbtn").textContent = v==="dev" ? "Back to the player view" : "Show how it works";
  $("#viewbtn").setAttribute("aria-pressed", v==="dev");
}
$("#viewbtn").addEventListener("click",()=>{ setView(isDev()?"player":"dev"); drawFights(DATA[cur]); });
setView(getView());
```

- [ ] **Step 4: The coach report and the rule-based report are never shown together**

Replace the first three lines of `drawLlm`:

```js
function drawLlm(D){
  const L = D.llm, sec = $("#llmsec");
  if(!L){ sec.hidden = true; $("#rulehead").textContent = "Coach's report"; return; }
  sec.hidden = false;
```

with:

```js
function drawLlm(D){
  const L = D.llm, sec = $("#llmsec"), rule = $("#rulesec");
  rule.classList.toggle("dev-only", !!(L && L.report));        // the rule-based text repeats the AI report, so only the How it works view shows both
  sec.classList.toggle("dev-only", !!(L && !L.report));       // a rejected AI text is a developer detail; the player gets the rule-based report
  if(!L){ sec.hidden = true; $("#rulehead").textContent = "Coach's report"; return; }
  sec.hidden = false;
```

- [ ] **Step 5: Run the layout tests**

Run: `python demo/test_report_layout.py`
Expected: PASS for `test_the_base_page_renders_without_script_errors`, `test_the_how_it_works_view_shows_everything` and `test_the_rule_based_report_only_shows_when_there_is_no_ai_report`. Still FAIL: `test_the_player_view_hides_developer_material_and_extra_fights` and `test_top3_shows_only_the_lines_it_has` (Task 5), `test_the_template_has_print_rules_for_the_developer_sections` (Task 6). `test_a_phone_width_page_does_not_scroll_sideways` may pass or fail at this point. If the base-page test now reports script errors, one of the replaced ids is missing from the new body; compare the id list in Step 2.

- [ ] **Step 6: Commit (ask the owner first)**

```bash
git add demo/template.html
git commit -m "Report page: player view and How it works view, new section order"
```

---

### Task 5: Top 3 block and fight selection in the page

**Files:**
- Modify: `demo/template.html` (`drawFights`, new `drawTop3`, `render`, a click handler)

- [ ] **Step 1: Replace `drawFights`**

Replace the whole function `drawFights` (from `function drawFights(D){` through its closing `}` before the `document.addEventListener("click",e=>{ const b = e.target.closest(".ref")` block) with:

```js
function drawFights(D){
  const F = D.fights, sec = $("#fightsec");
  if(!F || !(F.cards.length || F.extra.length)){ sec.hidden = true; return; }
  sec.hidden = false;
  const dev = isDev();
  const pids = F.player_ids || F.cards.map(c=>c.fight_id);      // data without player_ids (older pages): every card counts as key
  const shown = dev ? F.cards : F.cards.filter(c=>pids.includes(c.fight_id));
  const others = (dev ? [] : F.cards.filter(c=>!pids.includes(c.fight_id))).concat(F.extra);
  $("#fightmodel").textContent = F.model ? "notes written by "+F.model+", checked against the match data" : "facts only (no AI model)";
  const c = F.counts, total = c.won + c.lost + c.even;
  if(dev){
    $("#fstrip").innerHTML = `<span class="chip won">won ${c.won}</span><span class="chip lost">lost ${c.lost}</span><span class="chip">even ${c.even}</span>`
      + Object.entries(c.verdicts).map(([v,x])=>`<span class="chip verdict">${gl(v)} ${x}</span>`).join("");
  } else {
    const tally = o => shown.filter(k=>k.outcome===o).length;
    const verdicts = {}; shown.forEach(k=>{ if(k.note) verdicts[k.note.verdict_label] = (verdicts[k.note.verdict_label]||0)+1; });
    $("#fstrip").innerHTML = `<span class="chip">${shown.length} key fight${shown.length===1?"":"s"} of ${total}</span><span class="chip won">won ${tally("won")}</span><span class="chip lost">lost ${tally("lost")}</span>`
      + Object.entries(verdicts).map(([v,x])=>`<span class="chip verdict">${gl(v)} ${x}</span>`).join("");
  }
  $("#fcards").innerHTML = shown.map(fightCard).join("");
  $("#fextra").innerHTML = others.length ? `<details class="card fcard"><summary>${others.length} other fight${others.length===1?"":"s"}</summary><ul>${others.map(x=>`<li><b>Minute ${x.minute}</b> ${x.shape}, ${OUTW[x.outcome].toLowerCase()}. <span class="fmut">${x.context}</span></li>`).join("")}</ul></details>` : "";
  $("#ffoot").textContent = "The verdict, the read and the advice are the model's opinion. The checker verifies numbers, champion and item names, tone, and that the verdict does not contradict the computed facts; it cannot tell whether the advice is right. Positions are estimated between minute snapshots. Click a fact id to see the fact it cites.";
}
function drawTop3(D){
  const T = D.top3 || [], sec = $("#top3");
  sec.hidden = !T.length;
  $("#top3list").innerHTML = T.map(t=>`<li><b class="lab">${esc(t.label)}</b><span>${t.html}</span><a class="from" href="#" data-target="${esc(t.target)}">${esc(t.from)}</a></li>`).join("");
}
document.addEventListener("click",e=>{
  const a = e.target.closest("a[data-target]"); if(!a) return;
  e.preventDefault();
  let id = a.dataset.target;
  if(id==="coach"){ const l = $("#llmsec"); id = (l && l.getClientRects().length) ? "llmsec" : "rulesec"; }
  const el = document.getElementById(id); if(el) el.scrollIntoView({behavior:"smooth", block:"start"});
});
```

`gl` is defined in Task 6; until then the page throws. Do Task 6 Step 1 before running the tests, or add this temporary line at the top of the script and remove it in Task 6: `const gl = t => t;`. The plan uses the second option: add `const gl = t => t;` directly above `const OUTW`.

- [ ] **Step 2: Card chip and the render call**

In `fightCard`, change `${n?`<span class="chip verdict">${n.verdict_label}</span>`:""}` to `${n?`<span class="chip verdict">${gl(n.verdict_label)}</span>`:""}`.

In `render`, change `drawLlm(D); drawFights(D);` to `drawLlm(D); drawFights(D); drawTop3(D);`.

- [ ] **Step 3: Run the layout tests**

Run: `python demo/test_report_layout.py`
Expected: all tests PASS except `test_the_template_has_print_rules_for_the_developer_sections` and the glossary assertion `p["gloss"] > 0` inside `test_the_player_view_hides_developer_material_and_extra_fights` (Task 6). If `test_the_player_view...` fails on anything other than `gloss`, read the assertion message: `cards` is the list of rendered card ids, `other` the count of lines in the other-fights list.

- [ ] **Step 4: Commit (ask the owner first)**

```bash
git add demo/template.html
git commit -m "Report page: Top 3 block and key-fight selection"
```

---

### Task 6: Glossary, phone layout, print and the dark-mode check

**Files:**
- Modify: `demo/template.html`

- [ ] **Step 1: Glossary (CSS and JS)**

Add this CSS next to the Task 4 CSS:

```css
.gl{border-bottom:1.5px dotted var(--muted);cursor:help;position:relative}
.gl:hover::after,.gl:focus::after{content:attr(data-tip);position:absolute;left:0;top:100%;margin-top:4px;width:max-content;max-width:min(260px,80vw);white-space:normal;background:var(--ink);color:var(--bg);font-size:12.5px;font-weight:400;line-height:1.4;padding:6px 9px;border-radius:8px;z-index:6;text-align:left;text-transform:none;letter-spacing:0}
```

In the script, replace the temporary line `const gl = t => t;` with:

```js
/* glossary: fixed page text only; model-written text is never touched */
const GLOSS = {
  "KDA": "Kills, deaths and assists.",
  "CS": "Creep score: the minions and jungle monsters you killed. They give gold.",
  "kill participation": "The share of your team's kills you took part in, as the killer or with an assist.",
  "vision score": "Riot's score for wards you placed and enemy wards you destroyed.",
  "out of position": "Standing where the enemy could reach you and no teammate was close enough to help.",
  "forced fight": "A defence that could not reasonably be skipped, for example in your own base.",
  "even trade": "Both sides lost about the same.",
  "bounty": "Extra gold the enemy gets for killing a champion that is ahead."
};
const GL_KEYS = Object.keys(GLOSS).sort((a,b)=>b.length-a.length);
const GL_RX = new RegExp("\\b(" + GL_KEYS.map(k=>k.replace(/[.*+?^${}()|[\]\\]/g,"\\$&")).join("|") + ")\\b", "gi");
const gl = t => String(t).replace(GL_RX, m => { const k = GL_KEYS.find(x=>x.toLowerCase()===m.toLowerCase()); return `<span class="gl" tabindex="0" data-tip="${GLOSS[k].replace(/"/g,"&quot;")}">${m}</span>`; });
```

In `render`, change the stats line

```js
  $("#stats").innerHTML = stats.map(([v,l])=>`<div class="stat"><b>${v}</b><span>${l}</span></div>`).join("");
```

to

```js
  $("#stats").innerHTML = stats.map(([v,l])=>`<div class="stat"><b>${v}</b><span>${gl(l)}</span></div>`).join("");
```

- [ ] **Step 2: Phone layout and print CSS**

Add this CSS after the glossary CSS:

```css
@media(max-width:640px){
  body{font-size:16px}
  h2{margin-top:26px}
  .top3 li{grid-template-columns:minmax(0,1fr)}.top3 .from{grid-column:1}
  .fgrid.clip{grid-template-columns:minmax(0,1fr)}
  .stats{grid-template-columns:repeat(2,minmax(0,1fr))}
  .viewbar{justify-content:flex-start}
}
@media print{
  .appbar,.viewbar,.btn,.lnk,.addclip,.vpos,video,#src,.warnbox,.dev-only{display:none!important}
  body{background:#fff;padding:0}
  .card,.fcard,.top3 li{break-inside:avoid}
}
```

Add to the script, just above the final line `render(); matchMedia(...)`:

```js
window.addEventListener("beforeprint",()=>{ const d = document.querySelector("#fextra details"); if(d) d.open = true; });
```

- [ ] **Step 3: Run all layout tests**

Run: `python demo/test_report_layout.py`
Expected: `7/7 tests passed` (or `6/7` plus the note line if this Chrome ignores a 390 px window: that test passes and prints the note).

- [ ] **Step 4: Run the other page tests**

Run: `python demo/test_matchpage.py && python demo/test_app_clips.py && python demo/test_vlmcheck.py && python demo/test_clipcv.py && python demo/test_clips.py`
Expected: every file ends with `N/N tests passed`.

- [ ] **Step 5: Look at the page**

The test cannot judge taste, so check by eye. Importing `test_report_layout` would run its tests at module end, so use this script (create it in the scratchpad, not the repo); it reuses the test helpers without running the tests and takes two screenshots:

```python
import importlib.util, json, pathlib, subprocess, sys, tempfile
sys.path.insert(0, r"c:\Users\Bedon\Desktop\bachproj\demo"); sys.path.insert(0, r"c:\Users\Bedon\Desktop\bachproj\vision")
src = pathlib.Path(r"c:\Users\Bedon\Desktop\bachproj\demo\test_report_layout.py").read_text(encoding="utf-8").replace("testkit.run(globals())", "")
f = pathlib.Path(r"c:\Users\Bedon\Desktop\bachproj\demo\test_report_layout.py")
ns = {"__file__": str(f)}
exec(compile(src, "layout", "exec"), ns)
page = ns["TPL"].replace("__APPBAR__", "").replace("__RID__", "t").replace("__DATA__", json.dumps([ns["entry_with"](ns["SEVEN"], ns["FIVE_IDS"], ns["EXTRA"], ns["TOP3"])]).replace("</", "<\\/"))
d = pathlib.Path(tempfile.mkdtemp(prefix="shot_"))
(d / "page.html").write_text(page, encoding="utf-8")
for name, w in (("desktop", 1200), ("phone", 390)):
    subprocess.run([ns["CHROME"], "--headless=new", "--disable-gpu", f"--user-data-dir={d/'p'}", f"--window-size={w},2400", "--virtual-time-budget=4000", f"--screenshot={d/(name+'.png')}", (d / "page.html").as_uri() + "?view=player"], timeout=120)
    print(d / (name + ".png"))
```

Open each printed PNG with the Read tool and check: Top 3 sits right under the stat tiles, the coach report follows, five fight cards and a collapsed "Other fights", only the gold chart and the build block after that, nothing from the How it works view. Fix anything that looks off before committing.

- [ ] **Step 6: Commit (ask the owner first)**

```bash
git add demo/template.html
git commit -m "Report page: glossary, phone layout and print rules"
```

---

### Task 7: Check it in the real app and record it

**Files:**
- Modify: `CLAUDE.md` (S-044 paragraph; the header "Last updated" line stays, add one paragraph at the end of S-044)

- [ ] **Step 1: Run the app on the recorded match**

Run the app (`python demo/app.py`), open http://127.0.0.1:8800, choose the recorded Kayn match with "Tuned coach" (Ollama must be running with `coach-qwen3-4b-v1` and `coach-fight-v4`). Check by hand:
- The player view shows: header, Top 3 (up to three lines, each link scrolls to its source), the coach report, at most 5 fight cards, an "Other fights" list, the gold chart and the build block.
- "Show how it works" shows all fight cards, the extra charts, the map, definitions, compact summary and the limits list; the choice survives a reload.
- Hover a term like CS in a stat tile: a short definition appears. Tab to it with the keyboard: it appears too.
- Print preview (Ctrl+P): no buttons, no add-clip boxes, no developer sections.
- A clip upload and "Run clip check" still work on a card (the controls are unchanged, but this is the first real-browser click-test of them and was still open).

- [ ] **Step 2: Record it in CLAUDE.md**

Append to the end of the S-044 entry (before the "Next free IDs" line) one paragraph with the facts only: what changed (two views, Top 3, rank score and the cap of 5, charts and sections moved to the developer view, glossary, phone and print CSS), the spec and plan paths, the test counts actually observed in Task 6 Step 3 and Step 4, and what was checked by hand in Step 1 above. State anything that was not checked.

- [ ] **Step 3: Commit (ask the owner first)**

```bash
git add CLAUDE.md
git commit -m "CLAUDE.md: report page layout and enhancements"
```

---

## Self-review

**Spec coverage:** section 1 (two views, switch, `?view=dev`, localStorage in try/catch) is Task 4 Step 3. Section 2 (player view order, header text, tabs only when more than one match, no banner) is Task 4 Steps 1-3. Section 3 (removals, eligibility, rank score, top 5, "Other fights", developer view cap) is Tasks 1, 4 and 5. Section 4 (Top 3 sources, fallbacks, omitted lines, source tag that scrolls) is Tasks 2 and 5. Section 5 (plain wording, glossary, phone, dark mode, print) is Tasks 4 and 6; the dark-mode check is the by-eye step because the new blocks only use existing colour tokens (`--card`, `--line`, `--accent`, `--ink2`), which the dark theme already redefines. Section 6 (data and code changes) is Tasks 1, 2 and 4. Section 7 (tests) is Tasks 1-3. The text of "What this demo cannot do" is rewritten in Task 4 Step 2.

**Spec deviations to tell the owner:** (1) the "Table view of the chart data" is in the developer view, not in a player-view block, because the charts block it belongs to is now two charts; (2) the glossary list in Task 6 is my draft; (3) the player-view fight ranking only considers fights that got a note slot (the first 12 in game order); with more than 12 fights a high-ranked late fight could be missed.

**Type consistency:** card fields `involved`, `died`, `my_kills`, `my_assists`, `rank` and result key `player_ids` are defined in Task 1 and used in Tasks 2, 3 and 5. `top3` entries use `label`, `html`, `from`, `target` in Tasks 2, 3 and 5. The `isDev`, `setView`, `gl` helpers are defined before their first use at page load (`gl` is a `const` in Task 6 and a temporary stand-in in Task 5, replaced in Task 6 Step 1).
