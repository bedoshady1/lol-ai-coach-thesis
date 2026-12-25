"""Generates report2/lifecycle.drawio: one page, the life of one match from the player to the finished report page (high level).

Usage:  python report2/make_lifecycle.py            -> lifecycle.drawio
        python report2/make_lifecycle.py --preview  -> also preview/1_life_of_a_match.png (rough drawing, NOT draw.io's own rendering)

Reuses the node/edge format, colours and drawing code of make_workflows.py. Describes the system as built (CLAUDE.md, S-034 to S-044):
three models, the report writer (coach-qwen3-4b-v1), the fight-note writer (coach-fight-v4) and the untuned vision model (gemma4:e4b).
"""
import pathlib, sys, xml.etree.ElementTree as ET
import make_workflows as mw

N, E = mw.N, mw.E
PAGE = {"name": "7 Life of a match", "title": "Life of one match: from the player's game to the finished report page", "nodes": [
    N("player", 0, 0, "ext", "1. The player plays\na ranked game on a Riot server", "actor"),
    N("riot", 1, 0, "ext", "2. Riot stores it\nmatch result and a timeline: one snapshot a minute plus every kill, item, objective", "cloud"),
    N("fetch", 2, 0, "code", "3. We fetch it\nRiot ID to player id to match id, then match and timeline (API key)"),
    N("author", 3, 0, "ext", "The rule book\nwritten by the author with AI help; not yet reviewed by a coach", "actor"),
    N("tabs", 0, 1, "data", "Baselines from 20,000 matches\nmedians by champion, role and rank; lessons from higher ranks", "cyl"),
    N("rules", 1, 1, "code", "4a. Rule engine\nfacts and rules give a brief of numbered findings"),
    N("ana", 2, 1, "code", "4. Analysis in code\nfacts, fight windows, who took part, levels, items, damage"),
    N("sheets", 3, 1, "code", "4b. Fight fact sheets\none numbered sheet per fight"),
    N("rmodel", 1, 2, "model", "MODEL 1: report writer\ntuned Qwen3-4B; writes the whole-match report", "hex"),
    N("note", 2, 2, "planned", "Models 1 and 2 never see each other\nthey meet only on the page; model 3 is asked by model 2's note"),
    N("fmodel", 3, 2, "model", "MODEL 2: fight-note writer\ntuned Qwen3-4B; verdict, read, advice, questions", "hex"),
    N("rgate", 1, 3, "gate", "Gate\nnumbers, names, tone, coverage; up to 2 retries, else rule text"),
    N("replay", 0, 3, "ext", "Replay file (.rofl)\nsaved from the end-of-game screen", "doc"),
    N("fgate", 3, 3, "gate", "Gate v4\nalso checks the verdict against the facts; else facts only"),
    N("saver", 0, 2, "ext", "The player saves the replay\nbefore the next patch", "actor"),
    N("clips", 0, 4, "code", "5. Fight clips\nrecorded with the Replay API, or uploaded by the player"),
    N("cc", 2, 4, "code", "6. Clip check, image code\ncamera, health bars, summoner spells, allies near"),
    N("vlm", 3, 4, "model", "MODEL 3: vision model\nuntuned Gemma 4 E4B; closed answers or can't tell; answer gate", "hex"),
    N("page", 1, 5, "out", "7. Report page\ncharts, checked AI report, Top 3 and key fights"),
    N("cards", 2, 5, "out", "Fight cards\nclip, note, facts used, clip-check results"),
    N("reader", 0, 5, "ext", "8. The player reads it\nwhat the user study will measure (planned)", "actor"),
], "edges": [
    E("player", "riot", "game ends"), E("riot", "fetch", "API call"), E("fetch", "ana", "match + timeline"),
    E("tabs", "rules", "baselines"), E("author", "ana", "", True), E("ana", "rules", "facts"), E("ana", "sheets", "fights"),
    E("rules", "rmodel", "brief"), E("sheets", "fmodel", "sheet"),
    E("rmodel", "rgate", "report"), E("fmodel", "fgate", "note"),
    E("rgate", "page", "checked report"),
    E("saver", "replay"), E("replay", "clips", "replay"), E("clips", "cc", "clip"),
    E("fgate", "vlm", "check questions", True), E("cc", "vlm", "frames"),
    E("fgate", "cards", "checked note"), E("vlm", "cards", "answers vs data"), E("cc", "cards", "readings"),
    E("cards", "page", "same page"), E("page", "reader"),
]}

import html, math
mwa = mw


def geom(n):
    x, y = mw.pos(n)
    if n["shape"] == "actor":
        return x + 105, y - 6, 40, 64          # a stick figure; its label sits underneath
    return x, y, mw.W, mw.H


def style_of(n):
    fill, stroke, _ = mw.KINDS[n["kind"]]
    base = f"whiteSpace=wrap;html=1;fontSize={mw.FONT};fillColor={fill};strokeColor={stroke};"
    sh = n["shape"]
    if sh == "actor":
        return f"shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;fontSize={mw.FONT};strokeWidth=2;fillColor={fill};strokeColor=#333333;labelBackgroundColor=none;"
    if sh == "cloud":
        return "ellipse;shape=cloud;" + base
    if sh == "cyl":
        return "shape=cylinder3;boundedLbl=1;backgroundOutline=1;size=12;" + base
    if sh == "doc":
        return "shape=document;boundedLbl=1;" + base
    if sh == "hex":
        return "shape=hexagon;perimeter=hexagonPerimeter2;size=0.1;fixedSize=0;" + base + "strokeWidth=2;"
    return "rounded=1;arcSize=12;" + base + ("dashed=1;" if n["kind"] == "planned" else "")


def cells(pid, page):
    out = [f'<mxCell id="{pid}-title" value="{html.escape(page["title"])}" style="text;html=1;fontSize=20;fontStyle=1;align=left;verticalAlign=middle;" vertex="1" parent="1"><mxGeometry x="{mw.X0}" y="12" width="1150" height="40" as="geometry"/></mxCell>']
    for n in page["nodes"]:
        x, y, w, h = geom(n)
        t, d = mw.split_text(n["text"])
        val = html.escape(f"<b>{html.escape(t)}</b>" + (f"<br>{html.escape(d)}" if d else ""))
        if n["shape"] == "actor":   # the label of a figure is a separate wide text cell, so it can use the column width
            out.append(f'<mxCell id="{pid}-{n["id"]}" value="" style="{style_of(n)}" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
            out.append(f'<mxCell id="{pid}-{n["id"]}-lbl" value="{val}" style="text;html=1;whiteSpace=wrap;fontSize={mw.FONT};align=center;verticalAlign=top;" vertex="1" parent="1"><mxGeometry x="{mw.pos(n)[0]}" y="{y + h + 2}" width="{mw.W}" height="90" as="geometry"/></mxCell>')
        else:
            out.append(f'<mxCell id="{pid}-{n["id"]}" value="{val}" style="{style_of(n)}" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    for i, e in enumerate(page["edges"]):
        st = f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=block;endFill=1;fontSize={mw.FONT - 2};" + ("dashed=1;" if e["dashed"] else "")
        out.append(f'<mxCell id="{pid}-e{i}" value="{html.escape(e["label"])}" style="{st}" edge="1" parent="1" source="{pid}-{e["a"]}" target="{pid}-{e["b"]}"><mxGeometry relative="1" as="geometry"/></mxCell>')
    rows = max(n["row"] for n in page["nodes"]) + 1
    for k, (kind, (fill, stroke, label)) in enumerate(mw.KINDS.items()):
        lx, ly = mw.legend_xy(k, rows)
        out.append(f'<mxCell id="{pid}-lg{k}" value="{html.escape(label)}" style="rounded=1;whiteSpace=wrap;html=1;fontSize=11;fillColor={fill};strokeColor={stroke};{"dashed=1;" if kind == "planned" else ""}" vertex="1" parent="1"><mxGeometry x="{lx}" y="{ly}" width="250" height="36" as="geometry"/></mxCell>')
    return "".join(out)


def drawio2(page):
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<mxfile host="app.diagrams.net"><diagram name="%s" id="p1"><mxGraphModel dx="1300" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1300" pageHeight="1000" math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>%s</root></mxGraphModel></diagram></mxfile>\n'
            % (html.escape(page["name"]), cells("p1", page)))


def preview2(page, path):
    from PIL import Image, ImageDraw, ImageFont
    sup = "/System/Library/Fonts/Supplemental/"
    font, bold, small = (ImageFont.truetype(sup + "Arial.ttf", 15), ImageFont.truetype(sup + "Arial Bold.ttf", 15), ImageFont.truetype(sup + "Arial.ttf", 12))
    rows = max(n["row"] for n in page["nodes"]) + 1
    img = Image.new("RGB", (mw.X0 * 2 + mw.NCOLS * mw.COL, mw.Y0 + rows * mw.ROW + 130), "white")
    d = ImageDraw.Draw(img)
    d.text((mw.X0, 16), page["title"], fill="black", font=ImageFont.truetype(sup + "Arial Bold.ttf", 20))

    def wrap(text, f, width):
        lines, cur = [], ""
        for w in text.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= width:
                cur = t
            else:
                lines.append(cur); cur = w
        return lines + [cur] if cur else lines

    box = {n["id"]: geom(n) for n in page["nodes"]}

    def edge_point(b, frm, to):
        x, y, w, h = b
        dx, dy = to[0] - frm[0], to[1] - frm[1]
        s = min((w / 2) / abs(dx) if dx else 1e9, (h / 2) / abs(dy) if dy else 1e9)
        return frm[0] + dx * s, frm[1] + dy * s

    for e in page["edges"]:
        a, b = box[e["a"]], box[e["b"]]
        c1, c2 = (a[0] + a[2] / 2, a[1] + a[3] / 2), (b[0] + b[2] / 2, b[1] + b[3] / 2)
        p1, p2 = edge_point(a, c1, c2), edge_point(b, c2, c1)
        d.line([p1, p2], fill="#444444", width=2)
        ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
        d.polygon([p2, (p2[0] - 12 * math.cos(ang - .4), p2[1] - 12 * math.sin(ang - .4)), (p2[0] - 12 * math.cos(ang + .4), p2[1] - 12 * math.sin(ang + .4))], fill="#444444")
        if e["label"]:
            d.text(((p1[0] + p2[0]) / 2 + 4, (p1[1] + p2[1]) / 2 - 14), e["label"], fill="#222222", font=small)
    for n in page["nodes"]:
        x, y, w, h = box[n["id"]]
        fill, stroke, _ = mw.KINDS[n["kind"]]
        sh = n["shape"]
        t, dd = mw.split_text(n["text"])
        if sh == "actor":
            cx = x + w / 2
            d.ellipse([cx - 9, y, cx + 9, y + 18], fill=fill, outline="#333333", width=2)
            d.line([cx, y + 18, cx, y + 42], fill="#333333", width=2)
            d.line([cx - 18, y + 28, cx + 18, y + 28], fill="#333333", width=2)
            d.line([cx, y + 42, cx - 14, y + 62], fill="#333333", width=2)
            d.line([cx, y + 42, cx + 14, y + 62], fill="#333333", width=2)
            lines = [(l, bold) for l in wrap(t, bold, mw.W - 16)] + [(l, font) for l in wrap(dd, font, mw.W - 16)]
            ty = y + h + 4
            for l, f in lines:
                d.text((mw.pos(n)[0] + mw.W / 2 - d.textlength(l, font=f) / 2, ty), l, fill="black", font=f); ty += 18
            continue
        if sh == "cloud":
            d.ellipse([x, y, x + w, y + h], fill=fill, outline=stroke, width=2)
        elif sh == "cyl":
            d.rounded_rectangle([x, y + 8, x + w, y + h - 8], 6, fill=fill, outline=stroke, width=2)
            d.ellipse([x, y, x + w, y + 20], fill=fill, outline=stroke, width=2)
            d.ellipse([x, y + h - 20, x + w, y + h], fill=fill, outline=stroke, width=2)
            d.rectangle([x + 2, y + 10, x + w - 2, y + h - 10], fill=fill)
            d.line([x, y + 10, x, y + h - 10], fill=stroke, width=2); d.line([x + w, y + 10, x + w, y + h - 10], fill=stroke, width=2)
            d.arc([x, y, x + w, y + 20], 0, 180, fill=stroke, width=2)
        elif sh == "doc":
            d.polygon([(x, y), (x + w - 26, y), (x + w, y + 26), (x + w, y + h), (x, y + h)], fill=fill, outline=stroke)
            d.polygon([(x + w - 26, y), (x + w - 26, y + 26), (x + w, y + 26)], fill="#dddddd", outline=stroke)
        elif sh == "hex":
            k = 26
            d.polygon([(x + k, y), (x + w - k, y), (x + w, y + h / 2), (x + w - k, y + h), (x + k, y + h), (x, y + h / 2)], fill=fill, outline=stroke, width=3)
        else:
            d.rounded_rectangle([x, y, x + w, y + h], 10, fill=fill, outline=stroke, width=2)
        inner = w - (70 if sh in ("cloud", "hex") else 20)
        lines = [(l, bold) for l in wrap(t, bold, inner)] + [(l, font) for l in wrap(dd, font, inner)]
        ty = y + (h - 18 * len(lines)) / 2
        for l, f in lines:
            d.text((x + w / 2 - d.textlength(l, font=f) / 2, ty), l, fill="black", font=f); ty += 18
        if len(lines) * 18 > h - 4:
            print("  note: text of", n["id"], "needs", len(lines), "lines")
    for j, (kind, (fill, stroke, label)) in enumerate(mw.KINDS.items()):
        lx, ly = mw.legend_xy(j, rows)
        d.rounded_rectangle([lx, ly, lx + 250, ly + 36], 6, fill=fill, outline=stroke)
        d.text((lx + 6, ly + 10), label, fill="black", font=small)
    img.save(path)


if __name__ == "__main__":
    xml = drawio2(PAGE)
    ET.fromstring(xml)
    out = pathlib.Path(__file__).parent / "lifecycle.drawio"
    out.write_text(xml, encoding="utf-8")
    print("wrote", out, f"({len(xml) // 1024} KB)")
    if "--preview" in sys.argv:
        pv = pathlib.Path(__file__).parent / "preview" / "7_life_of_a_match.png"
        preview2(PAGE, pv)
        print("preview", pv)
