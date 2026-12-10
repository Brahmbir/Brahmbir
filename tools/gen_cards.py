import json, textwrap, html, pathlib

ROOT = pathlib.Path(__file__).parent
OUT = ROOT.parent / "asset/cards"
ICONS = json.loads((ROOT / "icons.json").read_text())
DATA = json.loads((ROOT / "projects.json").read_text())

OUT = pathlib.Path(__file__).parent.parent / "asset/cards"
GAP = 0

# W=wide  T=tall  S=small  I=icon (4 icons fill one S cell)
SIZES = {"W": (600, 260), "T": (300, 540), "S": (300, 260), "I": (150, 130)}
MONO = "'Fira Code',Consolas,monospace"


CARDS = [
    dict(file="gedit", size="S", num="03", title="GEDIT", accent="#f472b6",
         desc="Graph editor. Add what it does, who it's for and what was hard.",
         tags=["JavaScript", "Graphs"]),
]


def glyph(key, x, y, size, fill):
    if key.startswith("txt:"):
        t = html.escape(key[4:])
        fs = size * (0.62 if len(t) == 1 else 0.5)
        return (f'<text x="{x+size/2}" y="{y+size/2+fs*0.35}" text-anchor="middle" font-family="{MONO}" '
                f'font-weight="700" font-size="{fs:.1f}" fill="{fill}">{t}</text>')
    return f'<path transform="translate({x} {y}) scale({size/24})" d="{ICONS[key]["path"]}" fill="{fill}"/>'


def head(w, h, a, rx):
    return f'''<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg">
<defs>
<linearGradient id="b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="#0b0f1a"/></linearGradient>
<radialGradient id="o"><stop offset="0" stop-color="{a}" stop-opacity=".35"/><stop offset="1" stop-color="{a}" stop-opacity="0"/></radialGradient>
<pattern id="g" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="#1e293b" stroke-width="1"/></pattern>
<clipPath id="c"><rect x="6" y="6" width="{w-12}" height="{h-12}" rx="{rx}"/></clipPath>
</defs>
<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="#0b0f1a"/><rect width="{w}" height="{h}" fill="url(#g)"/>'''


def tail(w, h, rx):
    return f'</g><rect x="6" y="6" width="{w-12}" height="{h-12}" rx="{rx}" fill="none" stroke="url(#b)" stroke-width="2"/></svg>'

def card(c):
    w, h = SIZES[c["size"]]
    a, big = c["accent"], c["size"] != "S"
    title_y = 120 if c["size"] == "T" else 108
    lines = textwrap.wrap(c["desc"], int((w - 64) / 8.6))[: 6 if c["size"] == "T" else 3]
    desc = "".join(f'<text x="32" y="{title_y+34+i*22}" class="d">{html.escape(l)}</text>' for i, l in enumerate(lines))
    tx, ty, tags = 32, h - 44, ""
    for t in c.get("tags", []):
        ic = t.get("icon")
        tw = int(len(t["label"]) * 7 + 26 + (18 if ic else 0))
        if tx + tw > w - 32:
            tx, ty = 32, ty - 32
        tags += f'<rect x="{tx}" y="{ty}" width="{tw}" height="26" rx="13" fill="{a}" fill-opacity=".12" stroke="{a}" stroke-opacity=".5"/>'
        lx = tx + tw / 2
        if ic:
            tags += glyph(ic, tx + 10, ty + 6, 14, a)
            lx += 9
        tags += f'<text x="{lx}" y="{ty+17}" text-anchor="middle" class="t">{html.escape(t["label"])}</text>'
        tx += tw + 8
    return (head(w, h, a, 22) + f'''
<style>text{{font-family:{MONO}}}.n{{fill:{a};font-size:14px;letter-spacing:3px}}.h{{fill:#f1f5f9;font-size:{34 if big else 28}px;font-weight:700}}.d{{fill:#94a3b8;font-size:14px}}.t{{fill:{a};font-size:11px}}</style>
<circle cx="{w-40}" cy="40" r="{150 if big else 110}" fill="url(#o)"><animate attributeName="r" values="{150 if big else 110};{190 if big else 140};{150 if big else 110}" dur="6s" repeatCount="indefinite"/></circle>
<text x="32" y="56" class="n">{c["num"]} / PROJECT</text>
<text x="32" y="{title_y}" class="h">{html.escape(c["title"])}</text>{desc}{tags}
<text x="{w-32}" y="{h-24}" text-anchor="end" class="n" font-size="20">↗</text>''' + tail(w, h, 22))

def icon(l):
    w, h = SIZES["I"]
    a = l["accent"]
    return (head(w, h, a, 26) + f'''
<style>text{{font-family:{MONO}}}.k{{fill:#94a3b8;font-size:11px;letter-spacing:2px}}</style>
<circle cx="{w/2}" cy="52" r="60" fill="url(#o)"><animate attributeName="r" values="60;78;60" dur="5s" repeatCount="indefinite"/></circle>
{glyph(l["icon"], w/2-22, 28, 44, a)}
<text x="{w/2}" y="{h-26}" text-anchor="middle" class="k">{html.escape(l["title"].upper())}</text>''' + tail(w, h, 26))

def img(name, w, h):
    return f'<img src="./asset/{name}.svg" width="{w}" height="{h}" />'

def link(url, inner):
    return f'<a href="{url}">{inner}</a>'

cards, links = DATA["cards"], DATA["links"]
for c in cards:
    (OUT / f'{c["file"]}.svg').write_text(card(c), encoding="utf-8")
for l in links:
    (OUT / f'{l["file"]}.svg').write_text(icon(l), encoding="utf-8")

# README snippet: bento (1 W + 1 T + 2 S) and the icon row
by = lambda s: [c for c in cards if c["size"] == s]
W, T, S = by("W")[0], by("T")[0], by("S")[:2]
cell = lambda c: link(c["url"], img(c["file"], *SIZES[c["size"]]))
snippet = f'''<table>
  <tr>
    <td colspan="2">{cell(W)}</td>
    <td rowspan="2">{cell(T)}</td>
  </tr>
  <tr>
    <td>{cell(S[0])}</td>
    <td>{cell(S[1])}</td>
  </tr>
</table>

<p>
{chr(10).join("  " + link(l["url"], img(l["file"], *SIZES["I"])) for l in links)}
</p>
'''
(ROOT / "snippet.md").write_text(snippet, encoding="utf-8")
print(f"{len(cards)} cards, {len(links)} icons -> asset/, snippet.md")
