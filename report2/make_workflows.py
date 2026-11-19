"""Generates report2/workflows.drawio (six pages) and PNG previews of the same layout.

Usage:  python report2/make_workflows.py            -> workflows.drawio
        python report2/make_workflows.py --preview  -> also report2/preview/<page>.png (a rough drawing of the layout, NOT draw.io's own rendering)

Each diagram is data: nodes (id, column, row, kind, text) and edges (source, target, label, dashed). The first line of a text is the node's title (bold),
the rest is its detail. Everything written in a box describes the system as it was built and measured (CLAUDE.md, sessions S-034 to S-044);
boxes marked 'planned' are not built.
Layout rule: at most 4 columns, so that a page exported as PNG stays readable when it is put on a landscape page of the thesis (about 7 pt text).
"""
import html, pathlib, sys

OUT = pathlib.Path(__file__).parent
COL, ROW, X0, Y0, W, H, FONT = 300, 140, 30, 70, 250, 92, 14
NCOLS = 4
KINDS = {  # kind: (fill, stroke, label in the legend)
    "ext": ("#f5f5f5", "#666666", "outside the system / a person"),
    "data": ("#dae8fc", "#6c8ebf", "data and tables"),
    "code": ("#e1d5e7", "#9673a6", "code (no model)"),
    "model": ("#ffe6cc", "#d79b00", "language or vision model"),
    "gate": ("#d5e8d4", "#82b366", "check / rule"),
    "out": ("#fff2cc", "#d6b656", "result shown to the player"),
    "planned": ("#ffffff", "#999999", "a note, or planned (dashed)"),
}


def N(i, col, row, kind, text, shape="box"):
    return {"id": i, "col": col, "row": row, "kind": kind, "text": text, "shape": shape}


def E(a, b, label="", dashed=False):
    return {"a": a, "b": b, "label": label, "dashed": dashed}


PAGES = []

PAGES.append({"name": "1 System overview", "title": "System overview: from a Riot match to a checked coaching page", "nodes": [
    N("tabs", 0, 0, "data", "Dataset v1 and tables\n20,000 ranked matches; baselines, rank bands, higher-rank lessons"),
    N("rules", 1, 0, "code", "Rule engine\nfindings with number placeholders"),
    N("rmodel", 2, 0, "model", "Report model\ntuned Qwen3-4B"),
    N("rgate", 3, 0, "gate", "Gate\nnumbers, names, tone, coverage; up to 2 retries"),
    N("player", 0, 1, "ext", "The player's match\nRiot ID (live) or a saved game"),
    N("ana", 1, 1, "code", "Analysis in code\nfacts, signals, fight windows"),
    N("page", 3, 1, "out", "Report page\nplayer view and how-it-works view"),
    N("sheets", 1, 2, "code", "Fight fact sheets\nkill sequence, levels, items, damage"),
    N("fmodel", 2, 2, "model", "Fight-note model\ntuned Qwen3-4B (v4)"),
    N("fgate", 3, 2, "gate", "Gate v4\nalso checks the verdict against the facts"),
    N("clips", 1, 3, "ext", "Fight clips\nrecorded from replays or uploaded"),
    N("cc", 2, 3, "code", "Clip check\nimage code first, then an untuned vision model"),
], "edges": [E("tabs", "rules", "baselines"), E("player", "ana"), E("ana", "rules"), E("ana", "sheets"), E("rules", "rmodel"), E("rmodel", "rgate"), E("rgate", "page"),
             E("sheets", "fmodel"), E("fmodel", "fgate"), E("fgate", "page"), E("clips", "cc"), E("fgate", "cc", "check questions", True), E("cc", "page")]})

PAGES.append({"name": "2 Data collection", "title": "Data collection: building Dataset v1", "nodes": [
    N("ladder", 0, 0, "ext", "league-v4\nranked solo entries per tier and division, with PUUIDs"),
    N("seed", 1, 0, "code", "Seed players\n8 rank groups, 800 per group (2,000 when a group ran dry)"),
    N("ids", 2, 0, "code", "Match ids per player\nqueue 420, 5 random recent games, last 90 days"),
    N("fetch", 3, 0, "code", "Download match and timeline\nround-robin over the groups; resumable (state and stop files)"),
    N("lim", 2, 1, "gate", "Rate limiter\n18 calls/s and 96 per 120 s; waits on 429; waits for a new key"),
    N("dec", 3, 1, "gate", "Usable?\nclassic map, at least 5 min, both files", "diamond"),
    N("skip", 2, 2, "ext", "Skipped\n3.2% of the sampled games"),
    N("store", 3, 2, "data", "Storage\ngzip files and a SQLite state file"),
    N("qual", 3, 3, "gate", "Quality report and integrity check\n20,000 unique ids, 0 unreadable files"),
], "edges": [E("ladder", "seed"), E("seed", "ids"), E("ids", "fetch"), E("fetch", "dec"), E("dec", "store", "yes"), E("dec", "skip", "no"), E("lim", "fetch", "limits the calls", True), E("store", "qual")]})

PAGES.append({"name": "3 Report generation", "title": "Report generation: rules find, a model words, a gate checks", "nodes": [
    N("m", 0, 0, "ext", "Match-V5 match and Timeline\nof the player's game"),
    N("an", 1, 0, "code", "Analysis\ngold, CS, deaths, fights, objectives, items"),
    N("rules", 2, 0, "code", "Rule engine\neach rule fires only when its condition holds"),
    N("brief", 3, 0, "code", "Brief\nfindings with ids (G C T B H), allowed numbers and names"),
    N("bl", 1, 1, "data", "Baselines\nchampion and role, rank band when known"),
    N("llm", 2, 1, "model", "Local model (Ollama)\nwords the findings as a JSON report"),
    N("prompt", 3, 1, "code", "Prompt and JSON schema per brief\na section without findings may hold no entry"),
    N("page", 0, 2, "out", "Report page\nnumbers link to their source field"),
    N("gate", 1, 2, "gate", "Gate passes?\nnumbers, names, tone, length, coverage", "diamond"),
    N("retry", 2, 2, "code", "Retry\nsend the exact violations back, at most 2 times"),
    N("fall", 1, 3, "code", "Fallback\nthe rule-based fixed wording"),
], "edges": [E("m", "an"), E("an", "rules"), E("bl", "rules"), E("rules", "brief"), E("brief", "prompt"), E("prompt", "llm"), E("llm", "gate"), E("gate", "page", "yes"),
             E("gate", "retry", "no"), E("retry", "llm"), E("gate", "fall", "still failing", True)]})

PAGES.append({"name": "4 Fight notes", "title": "Fight notes: from timeline events to a checked note on a fight card", "nodes": [
    N("tl", 0, 0, "ext", "Timeline events and match data"),
    N("win", 1, 0, "code", "Fight windows\nkill clusters and objectives, with a look-back"),
    N("sel", 2, 0, "code", "Fight selection\nthe player or the lane opponent took part"),
    N("facts", 3, 0, "code", "Facts v4\nkills, levels, items, damage, ultimates, roles, death zone, edge"),
    N("model", 2, 1, "model", "Fight-note model\nverdict, read, advice, check questions"),
    N("sheet", 3, 1, "code", "Fact sheet\nnumbered, labelled facts and hints"),
    N("card", 1, 2, "out", "Fight card\nheadline, factors, read, advice, questions, encouragement"),
    N("gate", 2, 2, "gate", "Gate v4 passes?\nnumbers, names, tone, hedge, verdict fits the facts", "diamond"),
    N("retry", 3, 2, "code", "Retry\nat most 2 times"),
    N("clip", 1, 3, "ext", "Clip slot\nrecorded or uploaded video"),
    N("fonly", 2, 3, "code", "Facts-only card\nno note is shown"),
], "edges": [E("tl", "win"), E("win", "sel"), E("sel", "facts"), E("facts", "sheet"), E("sheet", "model"), E("model", "gate"), E("gate", "card", "yes"), E("gate", "retry", "no"),
             E("retry", "model"), E("gate", "fonly", "still failing", True), E("clip", "card")]})

PAGES.append({"name": "5 Training and keep-or-drop", "title": "Training a tuned model and deciding whether to keep it", "nodes": [
    N("split", 0, 0, "data", "Table / brief split\nsha1(match id) mod 4"),
    N("brief", 1, 0, "code", "Briefs and fact sheets\nfrom table-set matches only"),
    N("notes", 2, 0, "model", "Training notes\nreports: stock Qwen3-8B; fight notes: written by Claude"),
    N("filt", 3, 0, "gate", "Gate filter\nfirst-attempt passes only"),
    N("run", 0, 1, "code", "Run tuned, stock and few-shot\non the frozen test"),
    N("gguf", 1, 1, "code", "Convert to GGUF Q8_0\nllama.cpp, imported into Ollama"),
    N("merge", 2, 1, "code", "Merge into the 16-bit base\nPEFT, on the CPU"),
    N("qlora", 3, 1, "code", "QLoRA\nUnsloth, Qwen3-4B (nf4), rank 16, learning rate 2e-4"),
    N("frozen", 0, 2, "data", "Frozen test set\nwritten before training"),
    N("verdict", 1, 2, "gate", "Verdict\nKEEP or DROP", "diamond"),
    N("rule", 2, 2, "gate", "Keep-or-drop rule\ncommitted before training"),
    N("blind", 1, 3, "ext", "Blind read\nthe owner judges 20 note pairs"),
], "edges": [E("split", "brief"), E("brief", "notes"), E("notes", "filt"), E("filt", "qlora"), E("qlora", "merge"), E("merge", "gguf"), E("gguf", "run"), E("frozen", "run"),
             E("run", "verdict", "automatic part"), E("rule", "verdict"), E("blind", "verdict")]})

PAGES.append({"name": "6 Clip check", "title": "Clip check: what image code reads, and what an untuned vision model may add", "nodes": [
    N("clip", 0, 0, "ext", "Clip of one fight\nand the game time where it starts"),
    N("data", 1, 0, "data", "Fight data\ndeath position, allies near, spells, the note's questions"),
    N("img", 1, 1, "code", "Image code on frames\nminimap camera, ally icons, health bars, spell icons"),
    N("ans", 2, 1, "out", "Answers read by code\nspell ready or on cooldown, health"),
    N("rem", 1, 2, "code", "Questions left\nfor example who engaged first"),
    N("show", 3, 2, "out", "Shown beside the data\nconsistent, check the clip, or can't tell"),
    N("auth", 0, 3, "planned", "The data stays the authority\na flag only asks the player to look at the clip"),
    N("cut", 1, 3, "code", "Cut frames and blur names\nseconds before the first kill and the death"),
    N("vlm", 2, 3, "model", "Untuned vision model\nGemma 4 E4B: closed answers or can't tell"),
    N("ag", 3, 3, "gate", "Answer gate\nallowed values, names in the roster, at most 25 words"),
], "edges": [E("clip", "img"), E("data", "img"), E("img", "ans"), E("img", "rem"), E("rem", "cut"), E("cut", "vlm"), E("vlm", "ag"), E("ag", "show"), E("ans", "show")]})


def pos(n):
    return X0 + n["col"] * COL, Y0 + n["row"] * ROW


def split_text(t):
    a, _, b = t.partition("\n")
    return a, b


def legend_xy(k, rows):
    return X0 + (k % 4) * COL, Y0 + rows * ROW + 10 + (k // 4) * 50


def cell_xml(page_id, page):
    out = []
    t = html.escape(page["title"])
    out.append(f'<mxCell id="{page_id}-title" value="{t}" style="text;html=1;fontSize=20;fontStyle=1;align=left;verticalAlign=middle;" vertex="1" parent="1"><mxGeometry x="{X0}" y="12" width="1150" height="40" as="geometry"/></mxCell>')
    for n in page["nodes"]:
        x, y = pos(n)
        fill, stroke, _ = KINDS[n["kind"]]
        title, detail = split_text(n["text"])
        val = html.escape(f"<b>{html.escape(title)}</b>" + (f"<br>{html.escape(detail)}" if detail else ""))
        base = f"whiteSpace=wrap;html=1;fontSize={FONT};fillColor={fill};strokeColor={stroke};"
        if n["shape"] == "diamond":
            style, w, h = "rhombus;" + base, W + 30, H + 30
            x, y = x - 15, y - 15
        else:
            style, w, h = "rounded=1;arcSize=12;" + base + ("dashed=1;" if n["kind"] == "planned" else ""), W, H
        out.append(f'<mxCell id="{page_id}-{n["id"]}" value="{val}" style="{style}" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    for i, e in enumerate(page["edges"]):
        style = f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=block;endFill=1;fontSize={FONT - 2};" + ("dashed=1;" if e["dashed"] else "")
        out.append(f'<mxCell id="{page_id}-e{i}" value="{html.escape(e["label"])}" style="{style}" edge="1" parent="1" source="{page_id}-{e["a"]}" target="{page_id}-{e["b"]}"><mxGeometry relative="1" as="geometry"/></mxCell>')
    rows = max(n["row"] for n in page["nodes"]) + 1
    for k, (kind, (fill, stroke, label)) in enumerate(KINDS.items()):
        lx, ly = legend_xy(k, rows)
        out.append(f'<mxCell id="{page_id}-lg{k}" value="{html.escape(label)}" style="rounded=1;whiteSpace=wrap;html=1;fontSize=11;fillColor={fill};strokeColor={stroke};{"dashed=1;" if kind == "planned" else ""}" vertex="1" parent="1"><mxGeometry x="{lx}" y="{ly}" width="250" height="36" as="geometry"/></mxCell>')
    return "".join(out)


def drawio():
    diagrams = []
    for k, p in enumerate(PAGES, start=1):
        pid = f"p{k}"
        diagrams.append(f'<diagram name="{html.escape(p["name"])}" id="{pid}"><mxGraphModel dx="1300" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" '
                        f'pageScale="1" pageWidth="1300" pageHeight="900" math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>{cell_xml(pid, p)}</root></mxGraphModel></diagram>')
    return '<?xml version="1.0" encoding="UTF-8"?>\n<mxfile host="app.diagrams.net">' + "".join(diagrams) + "</mxfile>\n"


def preview():
    from PIL import Image, ImageDraw, ImageFont
    import math
    fs = FONT + 1
    font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", fs)
    bold = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", fs)
    small = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 12)
    (OUT / "preview").mkdir(exist_ok=True)

    def wrap(d, text, f, width):
        lines, cur = [], ""
        for w in text.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= width:
                cur = t
            else:
                lines.append(cur)
                cur = w
        return lines + [cur] if cur else lines

    def edge_point(b, frm, to):
        x, y, w, h = b
        dx, dy = to[0] - frm[0], to[1] - frm[1]
        if dx == 0 and dy == 0:
            return frm
        s = min((w / 2) / abs(dx) if dx else 1e9, (h / 2) / abs(dy) if dy else 1e9)
        return frm[0] + dx * s, frm[1] + dy * s

    for k, p in enumerate(PAGES, start=1):
        rows = max(n["row"] for n in p["nodes"]) + 1
        img = Image.new("RGB", (X0 * 2 + NCOLS * COL, Y0 + rows * ROW + 130), "white")
        d = ImageDraw.Draw(img)
        d.text((X0, 16), p["title"], fill="black", font=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 20))
        box = {}
        for n in p["nodes"]:
            x, y = pos(n)
            w, h = (W + 30, H + 30) if n["shape"] == "diamond" else (W, H)
            if n["shape"] == "diamond":
                x, y = x - 15, y - 15
            box[n["id"]] = (x, y, w, h)
        for e in p["edges"]:
            ax, ay, aw, ah = box[e["a"]]
            bx, by, bw, bh = box[e["b"]]
            c1, c2 = (ax + aw / 2, ay + ah / 2), (bx + bw / 2, by + bh / 2)
            p1, p2 = edge_point(box[e["a"]], c1, c2), edge_point(box[e["b"]], c2, c1)
            d.line([p1, p2], fill="#444444", width=2)
            ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
            d.polygon([p2, (p2[0] - 12 * math.cos(ang - .4), p2[1] - 12 * math.sin(ang - .4)), (p2[0] - 12 * math.cos(ang + .4), p2[1] - 12 * math.sin(ang + .4))], fill="#444444")
            if e["label"]:
                d.text(((p1[0] + p2[0]) / 2 + 4, (p1[1] + p2[1]) / 2 - 14), e["label"], fill="#222222", font=small)
        for n in p["nodes"]:
            x, y, w, h = box[n["id"]]
            fill, stroke, _ = KINDS[n["kind"]]
            if n["shape"] == "diamond":
                d.polygon([(x + w / 2, y), (x + w, y + h / 2), (x + w / 2, y + h), (x, y + h / 2)], fill=fill, outline=stroke)
            else:
                d.rounded_rectangle([x, y, x + w, y + h], 10, fill=fill, outline=stroke, width=2)
            title, detail = split_text(n["text"])
            inner = w - (90 if n["shape"] == "diamond" else 16)
            lines = [(l, bold) for l in wrap(d, title, bold, inner)] + [(l, font) for l in wrap(d, detail, font, inner)]
            ty = y + (h - (fs + 3) * len(lines)) / 2
            for l, f in lines:
                d.text((x + w / 2 - d.textlength(l, font=f) / 2, ty), l, fill="black", font=f)
                ty += fs + 3
            if len(lines) * (fs + 3) > h - 4:
                print(f"  note: text of {p['name']} / {n['id']} needs {len(lines)} lines and may not fit its box")
        for j, (kind, (fill, stroke, label)) in enumerate(KINDS.items()):
            lx, ly = legend_xy(j, rows)
            d.rounded_rectangle([lx, ly, lx + 250, ly + 36], 6, fill=fill, outline=stroke)
            d.text((lx + 6, ly + 10), label, fill="black", font=small)
        img.save(OUT / "preview" / f"{k}_{p['name'].split(' ', 1)[1].replace(' ', '_').lower()}.png")


DECK_TITLES = {  # presentation diagrams: titles only, so the text can be large. (page number, node id) -> shorter label where the title is long
    (3, "m"): "Match and timeline", (3, "prompt"): "Prompt + JSON schema", (3, "llm"): "Local model (Ollama)",
    (5, "run"): "Run on the frozen test", (5, "merge"): "Merge LoRA into base",
}
DECK_GRAY = {"ext": "#FFFFFF", "data": "#EDEDED", "code": "#E2E2E2", "model": "#F4F4F4", "gate": "#CFCFCF", "out": "#FFFFFF", "planned": "#FFFFFF"}


def deck_images(pages=(1, 3, 5)):
    """Black-and-white, title-only diagrams for the presentation (no title bar, no legend; 26 px labels on a 1260 px canvas)."""
    from PIL import Image, ImageDraw, ImageFont
    import math
    bold = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 26)
    small = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 22)
    (OUT / "deck_assets").mkdir(exist_ok=True)

    def wrap(d, text, f, width):
        lines, cur = [], ""
        for w in text.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= width:
                cur = t
            else:
                lines.append(cur)
                cur = w
        return lines + [cur] if cur else lines

    def edge_point(b, frm, to):
        x, y, w, h = b
        dx, dy = to[0] - frm[0], to[1] - frm[1]
        s = min((w / 2) / abs(dx) if dx else 1e9, (h / 2) / abs(dy) if dy else 1e9)
        return frm[0] + dx * s, frm[1] + dy * s

    y0 = 24
    for k in pages:
        p = PAGES[k - 1]
        rows = max(n["row"] for n in p["nodes"]) + 1
        img = Image.new("RGB", (X0 * 2 + NCOLS * COL, y0 * 2 + (rows - 1) * ROW + H + 30), "white")
        d = ImageDraw.Draw(img)
        box = {}
        for n in p["nodes"]:
            box[n["id"]] = (X0 + n["col"] * COL, y0 + n["row"] * ROW, W, H)       # every node is a plain box here (diamonds read badly at this size)
        for e in p["edges"]:
            if k == 1 and e["a"] == "cc" and e["b"] == "page":
                continue                                                          # a diagonal through other boxes; the slide's text explains the clip check
            a, b = box[e["a"]], box[e["b"]]
            c1, c2 = (a[0] + a[2] / 2, a[1] + a[3] / 2), (b[0] + b[2] / 2, b[1] + b[3] / 2)
            p1, p2 = edge_point(a, c1, c2), edge_point(b, c2, c1)
            if e["dashed"]:
                length = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
                nseg = max(int(length // 18), 1)
                for s in range(0, nseg, 2):
                    t0, t1 = s / nseg, min((s + 1) / nseg, 1)
                    d.line([(p1[0] + (p2[0] - p1[0]) * t0, p1[1] + (p2[1] - p1[1]) * t0), (p1[0] + (p2[0] - p1[0]) * t1, p1[1] + (p2[1] - p1[1]) * t1)], fill="#111111", width=3)
            else:
                d.line([p1, p2], fill="#111111", width=3)
            ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
            d.polygon([p2, (p2[0] - 16 * math.cos(ang - .4), p2[1] - 16 * math.sin(ang - .4)), (p2[0] - 16 * math.cos(ang + .4), p2[1] - 16 * math.sin(ang + .4))], fill="#111111")
            if e["label"] in ("yes", "no", "still failing"):
                tw = d.textlength(e["label"], font=small)
                horizontal = abs(p2[0] - p1[0]) > abs(p2[1] - p1[1])
                lx = (p1[0] + p2[0]) / 2 - (tw / 2 if horizontal else -8)
                ly = (p1[1] + p2[1]) / 2 - (30 if horizontal else 12)
                d.text((lx, ly), e["label"], fill="#111111", font=small)
        for n in p["nodes"]:
            x, y, w, h = box[n["id"]]
            fill = DECK_GRAY[n["kind"]]
            d.rounded_rectangle([x, y, x + w, y + h], 12, fill=fill, outline="#111111", width=3)
            title = DECK_TITLES.get((k, n["id"]), split_text(n["text"])[0])
            inner = w - 20
            lines = wrap(d, title, bold, inner)
            ty = y + (h - 31 * len(lines)) / 2
            for l in lines:
                d.text((x + w / 2 - d.textlength(l, font=bold) / 2, ty), l, fill="#111111", font=bold)
                ty += 31
            if len(lines) * 31 > h - 6:
                print(f"  note: {p['name']} / {n['id']} needs {len(lines)} lines")
        name = {1: "system", 3: "report", 5: "training"}[k]
        img.save(OUT / "deck_assets" / f"deck_{name}.png")
        print("wrote deck_" + name + ".png", img.size)


if __name__ == "__main__":
    if "--deck" in sys.argv:
        deck_images()
        sys.exit(0)
    xml = drawio()
    import xml.etree.ElementTree as ET
    ET.fromstring(xml)          # well-formed check
    (OUT / "workflows.drawio").write_text(xml, encoding="utf-8")
    print("wrote", OUT / "workflows.drawio", f"({len(xml) // 1024} KB, {len(PAGES)} pages)")
    if "--preview" in sys.argv:
        preview()
        print("previews in", OUT / "preview")
