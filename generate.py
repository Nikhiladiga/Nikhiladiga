#!/usr/bin/env python3
"""Generate assets/hero.svg: an animated terminal "search" session for the GitHub profile.

GitHub strips scripts and <style> from READMEs, but CSS animations inside an SVG
embedded with <img> still run. Edit the CONTENT section, then run:

    python3 generate.py
"""
from html import escape
from pathlib import Path

# ---------------------------------------------------------------- CONTENT --

PROMPT = "nikhil@search"
QUERY_TYPO = "nikhl adga"
COMMAND = [  # typed after the prompt: (text, css class)
    ("typesense search ", "fg"),
    (f'"{QUERY_TYPO}"', "amber"),
    (" --query-by=everything", "dim"),
]
TAGLINE = "software engineer  ·  search / ai / developer tooling  ·  india"

# (field, document, relevance score)
RESULTS = [
    ("role",    "Software Engineer · Developer Experience @ Typesense", 0.99),
    ("exp",     "6+ years shipping software in search, AI and tooling", 0.97),
    ("project", "create-typesense-app · search app scaffolds, 8 frameworks", 0.94),
    ("docs",    "typesense.org/docs · guides, migrations, reference code", 0.91),
    ("writing", "Semantic vs. Keyword vs. Hybrid Search", 0.88),
    ("stack",   "TypeScript · Go · Java · Python · React · Node.js", 0.85),
    ("based",   "India · building in the open", 0.82),
]

# ANSI Shadow figlet glyphs, only the letters we need.
GLYPHS = {
    "N": ["███╗   ██╗", "████╗  ██║", "██╔██╗ ██║", "██║╚██╗██║", "██║ ╚████║", "╚═╝  ╚═══╝"],
    "I": ["██╗", "██║", "██║", "██║", "██║", "╚═╝"],
    "K": ["██╗  ██╗", "██║ ██╔╝", "█████╔╝ ", "██╔═██╗ ", "██║  ██╗", "╚═╝  ╚═╝"],
    "H": ["██╗  ██╗", "██║  ██║", "███████║", "██╔══██║", "██║  ██║", "╚═╝  ╚═╝"],
    "L": ["██╗     ", "██║     ", "██║     ", "██║     ", "███████╗", "╚══════╝"],
    "A": [" █████╗ ", "██╔══██╗", "███████║", "██╔══██║", "██║  ██║", "╚═╝  ╚═╝"],
    "D": ["██████╗ ", "██╔══██╗", "██║  ██║", "██║  ██║", "██████╔╝", "╚═════╝ "],
    "G": [" ██████╗ ", "██╔════╝ ", "██║  ███╗", "██║   ██║", "╚██████╔╝", " ╚═════╝ "],
}
NAME = "NIKHIL ADIGA"

# ----------------------------------------------------------------- LAYOUT --

W = 880
FONT = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"
FS, CW, LH = 14, 8.4, 21          # session font size, cell width, line height
BFS, BCW, BLH = 14, 8.4, 16       # banner font size, cell width, row height
X0 = 38                           # left edge of session text
BG = "#0b0e14"                    # terminal background (also used by typing masks)

# Every character gets an explicit x so the grid holds even when a fallback
# font draws box-drawing or symbol glyphs at a different width.


def text(x, y, segs, cw=CW, attrs=""):
    """segs: list of (col, string, css class). Spaces are skipped, not drawn."""
    out = []
    for col, s, cls in segs:
        xs, chars = [], []
        for i, ch in enumerate(s):
            if ch != " ":
                xs.append(f"{x + (col + i) * cw:.1f}")
                chars.append(escape(ch))
        if chars:
            out.append(f'<tspan class="{cls}" x="{" ".join(xs)}">{"".join(chars)}</tspan>')
    return f'<text y="{y:.1f}"{attrs}>{"".join(out)}</text>'


def flow(segs):
    """Turn [(string, cls), ...] into positioned segs laid end to end."""
    col, out = 0, []
    for s, cls in segs:
        out.append((col, s, cls))
        col += len(s)
    return out, col


def banner_rows():
    rows = [""] * 6
    for i, ch in enumerate(NAME):
        for r in range(6):
            if ch == " ":
                rows[r] += "  "
            else:
                g = GLYPHS[ch]
                width = max(len(line) for line in g)
                rows[r] += g[r].ljust(width) + ("" if i == len(NAME) - 1 else " ")
    return rows


# ------------------------------------------------------------------ BUILD --

css_extra, body = [], []
t = 0.25  # timeline cursor, seconds

# Banner ---------------------------------------------------------------------
rows = banner_rows()
bcols = max(len(r) for r in rows)
bx = (W - bcols * BCW) / 2
banner_top = 68
banner_w = bcols * BCW
banner_h = 6 * BLH


def banner_shapes():
    """Draw the figlet art as vectors (█ = block, box-drawing = double lines),
    so it renders identically whatever monospace font the viewer has."""
    rects, path, d = [], [], 1.6
    for r, row in enumerate(rows):
        y0 = banner_top + r * BLH
        y1, cy = y0 + BLH, y0 + BLH / 2
        c = 0
        while c < len(row):  # merge runs of █ into one rect
            if row[c] == "█":
                start = c
                while c < len(row) and row[c] == "█":
                    c += 1
                rects.append(f'<rect x="{bx + start * BCW:.1f}" y="{y0}" width="{(c - start) * BCW:.1f}" height="{BLH}"/>')
                continue
            x0 = bx + c * BCW
            x1, cx = x0 + BCW, x0 + BCW / 2
            ch = row[c]
            segs = {
                "═": [((x0, cy - d), (x1, cy - d)), ((x0, cy + d), (x1, cy + d))],
                "║": [((cx - d, y0), (cx - d, y1)), ((cx + d, y0), (cx + d, y1))],
                "╗": [((x0, cy - d), (cx + d, cy - d), (cx + d, y1)), ((x0, cy + d), (cx - d, cy + d), (cx - d, y1))],
                "╔": [((x1, cy - d), (cx - d, cy - d), (cx - d, y1)), ((x1, cy + d), (cx + d, cy + d), (cx + d, y1))],
                "╝": [((x0, cy + d), (cx + d, cy + d), (cx + d, y0)), ((x0, cy - d), (cx - d, cy - d), (cx - d, y0))],
                "╚": [((x1, cy + d), (cx - d, cy + d), (cx - d, y0)), ((x1, cy - d), (cx + d, cy - d), (cx + d, y0))],
            }.get(ch, [])
            for pts in segs:
                path.append("M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in pts))
            c += 1
    return "".join(rects), " ".join(path)


banner_rects, banner_path = banner_shapes()
banner_dur = 1.3
css_extra.append(
    f"@keyframes bscan{{from{{transform:translateX(0)}}to{{transform:translateX({banner_w + 24:.1f}px)}}}}"
)
body.append(
    f'<g filter="url(#glow)"><g fill="#e6edf3">{banner_rects}</g>'
    f'<path d="{banner_path}" fill="none" stroke="#6e7681" stroke-width="1.1"/></g>'
)
# shine sweep, clipped to the banner letters
body.append(
    f'<g clip-path="url(#bclip)"><rect class="shine" x="{bx - 140:.1f}" y="{banner_top}" '
    f'width="90" height="{banner_h}" fill="url(#shine)"/></g>'
)
# reveal mask + scan line
body.append(
    f'<g class="mask" style="animation:bscan {banner_dur}s steps({bcols}) {t}s both">'
    f'<rect x="{bx - 2:.1f}" y="{banner_top - 10}" width="{banner_w + 30:.1f}" height="{banner_h + 20}" fill="{BG}"/>'
    f'<rect x="{bx - 2:.1f}" y="{banner_top}" width="2" height="{banner_h}" class="scanbar"/></g>'
)
css_extra.append(f".scanbar{{fill:#5eead4;animation:fade .2s linear {t + banner_dur}s forwards}}")
t += banner_dur + 0.15

y = banner_top + banner_h + 30
tag_x = (W - len(TAGLINE) * CW) / 2
body.append(
    f'<g class="in" style="animation-delay:{t:.2f}s">'
    + text(tag_x, y, [(0, TAGLINE, "dim")])
    + "</g>"
)
t += 0.5
y += 20
body.append(
    f'<g class="in" style="animation-delay:{t - 0.3:.2f}s"><line x1="{X0}" y1="{y}" x2="{W - X0}" y2="{y}" class="rule"/></g>'
)
y += 32

# Typed command ---------------------------------------------------------------
prompt_segs, pcols = flow([(PROMPT, "teal"), (":", "fg"), ("~", "violet"), ("$ ", "fg")])
cmd_segs, ccols = flow(COMMAND)
cmd_segs = [(c + pcols, s, cls) for c, s, cls in cmd_segs]
type_speed = 0.032
type_dur = ccols * type_speed
cx = X0 + pcols * CW
dist = ccols * CW
css_extra.append(f"@keyframes type1{{from{{transform:translateX(0)}}to{{transform:translateX({dist:.1f}px)}}}}")
body.append(
    f'<g class="in" style="animation-delay:{t:.2f}s">'
    + text(X0, y, prompt_segs + cmd_segs)
    + f'<rect class="mask" x="{cx - 1:.1f}" y="{y - 15}" width="{dist + CW + 2:.1f}" height="{LH}" fill="{BG}" '
    f'style="animation:type1 {type_dur:.2f}s steps({ccols}) {t + 0.35:.2f}s both"/>'
    f'<rect class="cur" x="{cx:.1f}" y="{y - 13}" width="{CW:.1f}" height="16" '
    f'style="animation:type1 {type_dur:.2f}s steps({ccols}) {t + 0.35:.2f}s both, fade .01s linear {t + 0.5 + type_dur:.2f}s forwards"/>'
    + "</g>"
)
t += 0.35 + type_dur + 0.35
y += LH


def line(segs, delay, cls="in", extra=""):
    return f'<g class="{cls}" style="animation-delay:{delay:.2f}s">{extra}{text(X0, y, segs)}</g>'


# Typo recovery -------------------------------------------------------------
fixed = []
for ch_seg in ['  ✓ matched "nikh', "i", "l ad", "i", 'ga"', "  ·  2 typos corrected"]:
    fixed.append((ch_seg, "amber" if ch_seg == "i" else ("green" if "✓" in ch_seg else "fg")))
fixed[-1] = (fixed[-1][0], "dim")
steps = [
    (flow([("  ✗ ", "red"), (f'0 exact hits for "{QUERY_TYPO}"', "dim")])[0], 0.0),
    (flow([("  ↻ ", "violet"), ("typo tolerance on · num_typos=2 · retrying", "dim"), ("...", "dim blinkdots")])[0], 0.35),
    (flow(fixed)[0], 0.75),
]
for segs, d in steps:
    body.append(line(segs, t + d))
    y += LH
t += 0.75 + 0.45
y += 8

body.append(line(flow([("  found ", "dim"), (f"{len(RESULTS)} hits", "fg"), (" in ", "dim"), ("0.42ms", "teal"),
                       ("  ·  sorted by _text_match:desc", "dim")])[0], t))
t += 0.3
y += LH + 6

# Results table -------------------------------------------------------------
COL_IDX, COL_BAR, COL_SCORE, COL_FIELD, COL_DOC = 2, 6, 20, 26, 36
BAR = 12
body.append(line([(COL_IDX, "#", "dim2"), (COL_BAR, "relevance", "dim2"), (COL_SCORE, "score", "dim2"),
                  (COL_FIELD, "field", "dim2"), (COL_DOC, "document", "dim2")], t))
y += LH
for i, (field, doc, score) in enumerate(RESULTS):
    d = t + 0.15 + i * 0.16
    filled = max(1, min(BAR, round((score - 0.6) / 0.4 * BAR)))
    hl = ""
    if i == 0:
        hl = f'<rect x="{X0 - 8}" y="{y - 15}" width="{W - 2 * X0 + 16}" height="{LH}" rx="4" class="hl"/>'
    segs = [
        (COL_IDX, f"{i + 1:02d}", "dim"),
        (COL_BAR, "░" * BAR, "track"),
        (COL_SCORE, f"{score:.2f}", "pink"),
        (COL_FIELD, field, "violet"),
        (COL_DOC, doc, "fg" if i else "bright"),
    ]
    cells = "".join(
        f'<text y="{y}" class="cell" style="animation-delay:{d + 0.12 + c * 0.03:.2f}s">'
        f'<tspan class="teal" x="{X0 + (COL_BAR + c) * CW:.1f}">█</tspan></text>'
        for c in range(filled)
    )
    body.append(f'<g class="in" style="animation-delay:{d:.2f}s">{hl}{text(X0, y, segs)}{cells}</g>')
    y += LH
t += 0.15 + len(RESULTS) * 0.16 + 0.5
y += 12

body.append(line(flow([("  ↓ ", "teal"), ("scroll for projects, writing and how to reach me", "dim")])[0], t))
y += LH + 6
t += 0.3
body.append(line(prompt_segs, t, extra=f'<rect class="blink" x="{X0 + pcols * CW:.1f}" y="{y - 13}" width="{CW:.1f}" height="16"/>'))

H = int(y + 34)

# Assemble ------------------------------------------------------------------
style = f"""
text{{font-family:{FONT};font-size:{FS}px}}
.fg{{fill:#c9d1d9}} .bright{{fill:#f0f6fc}} .dim{{fill:#7d8590}} .dim2{{fill:#484f58}}
.teal{{fill:#2dd4bf}} .violet{{fill:#a78bfa}} .amber{{fill:#fbbf24}} .pink{{fill:#f472b6}}
.green{{fill:#3fb950}} .red{{fill:#f85149}} .track{{fill:#1f2a37}}
.rule{{stroke:#21262d;stroke-width:1;stroke-dasharray:2 4}}
.hl{{fill:#2dd4bf;fill-opacity:.07}}
.cur,.blink{{fill:#2dd4bf}}
.in{{animation:in .35s ease-out both}}
.cell{{animation:pop .12s steps(1) both}}
.blink{{animation:blink 1.05s steps(1) infinite}}
.blinkdots{{animation:blink .6s steps(1) 4 both}}
.shine{{animation:shine 7s ease-in-out {t + 0.5:.1f}s infinite}}
@keyframes in{{from{{opacity:0;transform:translateY(5px)}}to{{opacity:1;transform:none}}}}
@keyframes pop{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes fade{{to{{opacity:0}}}}
@keyframes blink{{50%{{opacity:0}}}}
@keyframes shine{{0%{{transform:translateX(0)}}22%,100%{{transform:translateX({banner_w + 260:.0f}px)}}}}
{chr(10).join(css_extra)}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.mask,.cur,.scanbar,.shine{{display:none}}}}
"""

alt = f"{NAME.title()}: terminal searching for '{QUERY_TYPO}', typo-corrected, ranking results about role, experience, projects and writing."

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(alt)}">
<title>{escape(alt)}</title>
<defs>
<linearGradient id="shine" x1="0" y1="0" x2="1" y2="0">
<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
</linearGradient>
<filter id="glow" x="-5%" y="-30%" width="110%" height="160%">
<feGaussianBlur stdDeviation="3.5" result="b"/><feColorMatrix in="b" type="matrix" values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 .55 0"/>
<feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<clipPath id="bclip">{banner_rects}</clipPath>
<clipPath id="win"><rect x="11" y="11" width="{W - 22}" height="{H - 22}" rx="11"/></clipPath>
<pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#fff" fill-opacity=".022"/></pattern>
<radialGradient id="vig" cx=".5" cy=".42" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".35"/></radialGradient>
</defs>
<style>{style}</style>
<rect x="10.5" y="10.5" width="{W - 21}" height="{H - 21}" rx="12" fill="{BG}" stroke="#30363d"/>
<g clip-path="url(#win)">
<rect x="11" y="11" width="{W - 22}" height="32" fill="#11161f"/>
<line x1="11" y1="43.5" x2="{W - 11}" y2="43.5" stroke="#21262d"/>
<circle cx="34" cy="27" r="6" fill="#ff5f57"/><circle cx="54" cy="27" r="6" fill="#febc2e"/><circle cx="74" cy="27" r="6" fill="#28c840"/>
{text((W - 19 * 7.2) / 2, 31, [(0, "nikhil@search — zsh", "dim")], cw=7.2, attrs=' font-size="12"')}
{chr(10).join(body)}
<rect x="11" y="11" width="{W - 22}" height="{H - 22}" fill="url(#scan)"/>
<rect x="11" y="11" width="{W - 22}" height="{H - 22}" fill="url(#vig)"/>
</g>
</svg>
"""

out = Path(__file__).parent / "assets" / "hero.svg"
out.parent.mkdir(exist_ok=True)
out.write_text(svg, encoding="utf-8")
print(f"wrote {out} ({len(svg.encode()) / 1024:.1f} KB, {W}x{H}, animation ~{t:.1f}s)")
