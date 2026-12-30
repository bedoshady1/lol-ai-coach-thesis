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
  iaVisible: vis(document.querySelector("#itemadvice")),
  iaRows: document.querySelectorAll("#iatable tr").length,
  champSpans: document.querySelectorAll(".champ").length,
  iaChips: document.querySelectorAll("#iaview .iitem").length,
  iaImgs: document.querySelectorAll("#iaview .iitem img").length,
  iaHave: document.querySelectorAll("#iaview .iitem.have").length,
  iaCheckText: (document.querySelector("#iacheck") || {}).textContent || "",
  champNames: [...new Set([...document.querySelectorAll(".champ")].map(e => e.dataset.champ))],
  view: document.documentElement.dataset.view || null,
  width: innerWidth, hscroll: document.documentElement.scrollWidth > document.documentElement.clientWidth,
  errors: window.__errors
 };
 const p = document.createElement("pre"); p.id = "probe"; p.textContent = JSON.stringify(r); document.body.appendChild(p);
})();</script>"""


def base_entry():
    t = EXAMPLE.read_text(encoding="utf-8")
    i = t.index("const DATA = ") + len("const DATA = ")
    data = json.JSONDecoder().raw_decode(t[i:])[0]
    return data[0] if isinstance(data, list) else data      # the page's DATA is a list of entries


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


def test_the_item_advice_panel_shows_only_with_rows():
    rows = [{"kind": "sustain", "situation": "Your lane opponent healed 14,156 over the game", "mine": "no anti-heal item",
             "winners": "100% of winners vs 0% of losers had anti-heal within their first 3 completed items (80 Garen top games; an association, not proof)"}]
    e = base_entry()
    e["itemadvice"] = rows
    p = run_page(e)
    assert p["iaVisible"] and p["iaRows"] == 2 and p["errors"] == []          # header row plus one row
    p = run_page(base_entry())
    assert not p["iaVisible"] and p["errors"] == []


def test_champion_names_get_a_hover_picture_only_when_the_report_carries_portraits():
    png = "data:image/png;base64,iVBORw0KGgo="
    e = base_entry()
    name = e["meta"]["player"]["champion"]
    e["champs"] = {name: png}
    p = run_page(e)
    assert p["champSpans"] > 0 and p["champNames"] == [name] and p["errors"] == [], p
    p = run_page(base_entry())
    assert p["champSpans"] == 0 and p["errors"] == []


def test_the_item_picture_view_shows_icons_and_marks_items_you_built():
    png = "data:image/png;base64,iVBORw0KGgo="
    e = base_entry()
    e["itemadvice_view"] = {"title": "Kayn (Rhaast) winners", "n": 218, "suggested": [{"item": "Alpha", "pct": 70, "have": True}, {"item": "Beta", "pct": 40, "have": False}],
                            "boots": {"item": "Mercury's Treads", "label": "Magic resist boots", "pct": 40, "have": False}, "yours": ["Alpha", "Delta"], "yours_boots": "armor",
                            "forms": {"Rhaast": [{"item": "Alpha", "pct": 66}], "Shadow Assassin": [{"item": "Gamma", "pct": 85}]}, "mine_form": "Rhaast", "win_pct": {"Rhaast": 49, "Shadow Assassin": 52}}
    e["item_icons"] = {"Alpha": png, "Beta": png, "Mercury's Treads": png, "Plated Steelcaps": png, "Delta": png}
    p = run_page(e)
    assert p["iaVisible"] and p["errors"] == [], p
    assert p["iaChips"] == 8, p            # suggested 2 + boots 1, yours: boots 1 + 2 items, forms 1 + 1
    assert p["iaImgs"] == 7 and p["iaHave"] == 3, p      # Gamma has no picture; Alpha is marked in the suggestions, in yours and in the Rhaast strip
    e2 = base_entry()
    assert not run_page(e2)["iaVisible"]


def test_a_reference_build_without_boots_and_without_a_finding_says_so_plainly():
    png = "data:image/png;base64,iVBORw0KGgo="
    e = base_entry()
    e["itemadvice"] = [{"kind": "common", "situation": "Any enemy damage mix (no single damage type reached 50% of the enemy's damage)", "mine": "Armor boots; completed: Alpha", "winners": "Garen top winners ..."}]
    e["itemadvice_checked"] = ["Enemy damage: 45% physical, 45% magic (mixed: neither reaches 60%)"]
    e["itemadvice_view"] = {"title": "Garen winners (any enemy damage mix)", "n": 300, "suggested": [{"item": "Alpha", "pct": 70, "have": True}, {"item": "Beta", "pct": 40, "have": False}],
                            "boots": None, "yours": ["Alpha"], "yours_boots": "armor", "forms": None, "mine_form": ""}
    e["item_icons"] = {"Alpha": png, "Beta": png, "Plated Steelcaps": png}
    p = run_page(e)
    assert p["iaVisible"] and p["errors"] == [], p
    assert p["iaChips"] == 4 and p["iaHave"] == 2, p                # suggested 2, yours: boots + 1 item; no boots chip among the suggestions
    assert "No item finding in this match was backed" in p["iaCheckText"] and "plain reference" in p["iaCheckText"], p["iaCheckText"]


if CHROME is None:
    print("SKIP: Chrome not found, layout tests not run")
    sys.exit(0)
testkit.run(globals())
