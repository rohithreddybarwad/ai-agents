#!/usr/bin/env python3
"""
build_carousel.py - LinkedIn carousel image engine
-------------------------------------------------------------------------
Data-driven: reads a slides JSON spec and renders each slide to a crisp PNG
(1080 x 1350, the LinkedIn-recommended 4:5 portrait), plus a combined PDF
(this PDF is what we publish as a LinkedIn document post).

Pipeline:  JSON spec -> HTML/CSS -> WeasyPrint -> PDF -> PyMuPDF -> PNG slides

Brand:  off-black #0f1012 / signal blue #5aa9ff / off-white #f2f2f4, amber #e8890c CTA, Lora (serif) + Poppins (sans)

Usage:
    python3 build_carousel.py <spec.json> <output_dir> [--scale 2]

Slide spec schema:
{
  "meta": { "handle": "...", "site": "...", "accent": "#5aa9ff" },
  "slides": [
     {"type":"cover", "eyebrow":"...", "title":"...", "subtitle":"...", "visual":"dashboard"},
     {"type":"point", "kicker":"...", "title":"...", "body":"...", "visual":"scale", "center":true},
     {"type":"visual","kicker":"...", "visual":"ask", "title":"...", "body":"..."},
     {"type":"stat",  "kicker":"...", "stat":"47%", "statlabel":"...", "body":"..."},
     {"type":"list",  "kicker":"...", "title":"...", "items":["**Lead** rest", "..."]},
     {"type":"quote", "text":"...", "attribution":"..."},
     {"type":"cta",   "title":"...", "body":"...", "cta":"Follow ...", "visual":"target"}
  ]
}

Inline emphasis in any text field:  *word* -> gold italic accent   **word** -> bold ink

Layout notes:
- A slide with ONLY a headline (no body/items/subtitle/visual) auto-centers horizontally.
  Pass "center": true / false to force it either way.
- "visual" is a named icon (see ICONS) or a raw <svg ...> string. Keep text light per page.
"""
import sys, json, html, re, argparse, base64
from pathlib import Path

import weasyprint
import fitz  # PyMuPDF

W, H = 1080, 1350  # LinkedIn 4:5 portrait
B64_LINE_WIDTH = 500  # chars per line in carousel.pdf.b64.txt (see write below)

# ---------------------------------------------------------------- helpers
def emphasize(text: str) -> str:
    """Escape HTML, then apply **bold** and *gold-italic* markup."""
    if text is None:
        return ""
    t = html.escape(str(text))
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\*(.+?)\*", r'<em class="accent">\1</em>', t)
    t = t.replace("\n", "<br>")
    return t

def counter(i, n):
    return f'<span class="count">{i:02d}<span class="slash"> / </span>{n:02d}</span>'

# ---------------------------------------------------------------- visuals (inline SVG)
_GOLD, _INK, _ROSE, _MUT = "#5aa9ff", "#6a6d75", "#e8890c", "#4a4d55"

ICONS = {
    # hero: a mock analytics dashboard - KPI tiles + bar chart + trend line
    "dashboard": f'''<svg viewBox="0 0 200 150" xmlns="http://www.w3.org/2000/svg" fill="none">
      <rect x="3" y="3" width="194" height="144" rx="10" stroke="{_GOLD}" stroke-width="2.5"/>
      <rect x="16" y="16" width="50" height="30" rx="5" stroke="{_INK}" stroke-width="2"/>
      <rect x="75" y="16" width="50" height="30" rx="5" stroke="{_INK}" stroke-width="2"/>
      <rect x="134" y="16" width="50" height="30" rx="5" stroke="{_GOLD}" stroke-width="2.5" fill="{_GOLD}" fill-opacity="0.12"/>
      <line x1="24" y1="34" x2="46" y2="34" stroke="{_MUT}" stroke-width="3" stroke-linecap="round"/>
      <line x1="83" y1="34" x2="105" y2="34" stroke="{_MUT}" stroke-width="3" stroke-linecap="round"/>
      <line x1="142" y1="34" x2="164" y2="34" stroke="{_GOLD}" stroke-width="3" stroke-linecap="round"/>
      <rect x="16" y="62" width="80" height="72" rx="5" stroke="{_INK}" stroke-width="2"/>
      <rect x="28" y="104" width="11" height="22" rx="2" fill="{_GOLD}" fill-opacity="0.35"/>
      <rect x="44" y="92" width="11" height="34" rx="2" fill="{_GOLD}" fill-opacity="0.55"/>
      <rect x="60" y="80" width="11" height="46" rx="2" fill="{_GOLD}" fill-opacity="0.75"/>
      <rect x="76" y="70" width="11" height="56" rx="2" fill="{_GOLD}"/>
      <rect x="104" y="62" width="80" height="72" rx="5" stroke="{_INK}" stroke-width="2"/>
      <polyline points="114,118 130,104 146,110 162,86 176,74" stroke="{_ROSE}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="176" cy="74" r="4" fill="{_ROSE}"/>
    </svg>''',
    # presentation screen someone else controls
    "screen": f'''<svg viewBox="0 0 200 150" xmlns="http://www.w3.org/2000/svg" fill="none">
      <rect x="14" y="14" width="172" height="104" rx="8" stroke="{_INK}" stroke-width="2.5"/>
      <line x1="100" y1="118" x2="100" y2="134" stroke="{_INK}" stroke-width="2.5"/>
      <line x1="74" y1="134" x2="126" y2="134" stroke="{_INK}" stroke-width="2.5" stroke-linecap="round"/>
      <polyline points="34,92 60,72 82,82 110,52 140,64" stroke="{_GOLD}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="150" cy="80" r="11" stroke="{_ROSE}" stroke-width="2.5"/>
      <line x1="158" y1="88" x2="168" y2="98" stroke="{_ROSE}" stroke-width="2.5" stroke-linecap="round"/>
    </svg>''',
    # balance scale - winners vs drains
    "scale": f'''<svg viewBox="0 0 200 150" xmlns="http://www.w3.org/2000/svg" fill="none">
      <line x1="100" y1="22" x2="100" y2="120" stroke="{_INK}" stroke-width="2.5"/>
      <line x1="46" y1="40" x2="154" y2="40" stroke="{_INK}" stroke-width="2.5" stroke-linecap="round"/>
      <circle cx="100" cy="22" r="5" fill="{_GOLD}"/>
      <path d="M46 40 L30 78 H62 Z" stroke="{_GOLD}" stroke-width="2.5" fill="{_GOLD}" fill-opacity="0.12" stroke-linejoin="round"/>
      <path d="M154 40 L138 78 H170 Z" stroke="{_ROSE}" stroke-width="2.5" fill="{_ROSE}" fill-opacity="0.10" stroke-linejoin="round"/>
      <line x1="70" y1="120" x2="130" y2="120" stroke="{_INK}" stroke-width="2.5" stroke-linecap="round"/>
    </svg>''',
    # magnifier over a box - SKU / product level
    "magnifier": f'''<svg viewBox="0 0 200 150" xmlns="http://www.w3.org/2000/svg" fill="none">
      <rect x="28" y="34" width="84" height="84" rx="8" stroke="{_INK}" stroke-width="2.5"/>
      <line x1="44" y1="58" x2="96" y2="58" stroke="{_MUT}" stroke-width="3" stroke-linecap="round"/>
      <line x1="44" y1="76" x2="96" y2="76" stroke="{_MUT}" stroke-width="3" stroke-linecap="round"/>
      <line x1="44" y1="94" x2="74" y2="94" stroke="{_MUT}" stroke-width="3" stroke-linecap="round"/>
      <circle cx="128" cy="92" r="30" stroke="{_GOLD}" stroke-width="3.5"/>
      <line x1="150" y1="114" x2="172" y2="136" stroke="{_GOLD}" stroke-width="4" stroke-linecap="round"/>
    </svg>''',
    # gauge - efficiency (ROAS/ACOS)
    "gauge": f'''<svg viewBox="0 0 200 150" xmlns="http://www.w3.org/2000/svg" fill="none">
      <path d="M30 116 A70 70 0 0 1 170 116" stroke="{_MUT}" stroke-width="9" stroke-linecap="round"/>
      <path d="M30 116 A70 70 0 0 1 128 52" stroke="{_GOLD}" stroke-width="9" stroke-linecap="round"/>
      <line x1="100" y1="116" x2="138" y2="74" stroke="{_INK}" stroke-width="4" stroke-linecap="round"/>
      <circle cx="100" cy="116" r="8" fill="{_INK}"/>
    </svg>''',
    # upward trend line
    "trend": f'''<svg viewBox="0 0 200 150" xmlns="http://www.w3.org/2000/svg" fill="none">
      <line x1="26" y1="22" x2="26" y2="124" stroke="{_INK}" stroke-width="2.5" stroke-linecap="round"/>
      <line x1="26" y1="124" x2="178" y2="124" stroke="{_INK}" stroke-width="2.5" stroke-linecap="round"/>
      <polyline points="40,104 74,86 104,96 136,58 168,40" stroke="{_GOLD}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="168" cy="40" r="5" fill="{_GOLD}"/>
      <polyline points="150,40 168,40 168,58" stroke="{_GOLD}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>''',
    # speech bubble with question
    "ask": f'''<svg viewBox="0 0 200 150" xmlns="http://www.w3.org/2000/svg" fill="none">
      <path d="M30 28 H170 a10 10 0 0 1 10 10 V96 a10 10 0 0 1 -10 10 H78 L50 132 V106 H30 a10 10 0 0 1 -10 -10 V38 a10 10 0 0 1 10 -10 Z" stroke="{_INK}" stroke-width="2.5" stroke-linejoin="round"/>
      <path d="M82 58 a18 18 0 1 1 24 24 c-6 5 -8 8 -8 14" stroke="{_GOLD}" stroke-width="4" stroke-linecap="round"/>
      <circle cx="98" cy="106" r="3.5" fill="{_GOLD}"/>
    </svg>''',
    # clock - built in an afternoon
    "clock": f'''<svg viewBox="0 0 200 150" xmlns="http://www.w3.org/2000/svg" fill="none">
      <circle cx="100" cy="75" r="52" stroke="{_INK}" stroke-width="2.5"/>
      <line x1="100" y1="75" x2="100" y2="44" stroke="{_GOLD}" stroke-width="4" stroke-linecap="round"/>
      <line x1="100" y1="75" x2="126" y2="86" stroke="{_GOLD}" stroke-width="4" stroke-linecap="round"/>
      <circle cx="100" cy="75" r="4" fill="{_INK}"/>
    </svg>''',
    # target
    "target": f'''<svg viewBox="0 0 200 150" xmlns="http://www.w3.org/2000/svg" fill="none">
      <circle cx="100" cy="75" r="52" stroke="{_INK}" stroke-width="2.5"/>
      <circle cx="100" cy="75" r="33" stroke="{_GOLD}" stroke-width="2.5"/>
      <circle cx="100" cy="75" r="13" fill="{_GOLD}"/>
    </svg>''',
    # leaf - natural health / botanical
    "leaf": f'''<svg viewBox="0 0 200 150" xmlns="http://www.w3.org/2000/svg" fill="none">
      <path d="M100 18 C150 34 156 96 116 130 C82 120 54 80 70 40 C82 30 92 24 100 18 Z" stroke="{_GOLD}" stroke-width="2.5" fill="{_GOLD}" fill-opacity="0.10" stroke-linejoin="round"/>
      <path d="M108 30 C92 66 88 102 100 132" stroke="{_INK}" stroke-width="2.5" stroke-linecap="round"/>
      <path d="M101 58 L80 50" stroke="{_INK}" stroke-width="2" stroke-linecap="round"/>
      <path d="M98 80 L78 76" stroke="{_INK}" stroke-width="2" stroke-linecap="round"/>
      <path d="M97 102 L82 103" stroke="{_INK}" stroke-width="2" stroke-linecap="round"/>
    </svg>''',
    # dna - biology / life sciences
    "dna": f'''<svg viewBox="0 0 200 150" xmlns="http://www.w3.org/2000/svg" fill="none">
      <path d="M76 22 C128 46 72 104 124 128" stroke="{_GOLD}" stroke-width="3" stroke-linecap="round"/>
      <path d="M124 22 C72 46 128 104 76 128" stroke="{_INK}" stroke-width="3" stroke-linecap="round"/>
      <line x1="86" y1="36" x2="114" y2="36" stroke="{_MUT}" stroke-width="2.5" stroke-linecap="round"/>
      <line x1="80" y1="58" x2="120" y2="58" stroke="{_MUT}" stroke-width="2.5" stroke-linecap="round"/>
      <line x1="80" y1="92" x2="120" y2="92" stroke="{_MUT}" stroke-width="2.5" stroke-linecap="round"/>
      <line x1="86" y1="114" x2="114" y2="114" stroke="{_MUT}" stroke-width="2.5" stroke-linecap="round"/>
    </svg>''',
    # flask - lab testing / COA
    "flask": f'''<svg viewBox="0 0 200 150" xmlns="http://www.w3.org/2000/svg" fill="none">
      <path d="M86 24 H114" stroke="{_INK}" stroke-width="2.5" stroke-linecap="round"/>
      <path d="M93 26 V66 L66 124 H134 L107 66 V26" stroke="{_INK}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>
      <path d="M78 98 H122 L134 124 H66 Z" fill="{_GOLD}" fill-opacity="0.18"/>
      <circle cx="95" cy="115" r="3" fill="{_GOLD}"/>
      <circle cx="111" cy="120" r="2.5" fill="{_GOLD}"/>
    </svg>''',
}

def _svg_for(v):
    if not v:
        return ""
    return ICONS.get(v, v if str(v).lstrip().startswith("<svg") else "")

def viz(s):
    """Centered SVG visual block if the slide has a 'visual' key; else empty."""
    svg = _svg_for(s.get("visual"))
    return f'<div class="visual">{svg}</div>' if svg else ""

def is_center(s):
    """Text-only slides (just a headline) center horizontally. 'center' key overrides."""
    if "center" in s:
        return bool(s["center"])
    has_extra = bool(s.get("body") or s.get("items") or s.get("subtitle") or s.get("visual"))
    return not has_extra

# ---------------------------------------------------------------- slide renderers
def top_bar(label, i, n):
    lbl = f'<span class="lbl">{html.escape(label)}</span>' if label else ""
    return (
        '<div class="top">'
        f'<span class="eyebrow">{lbl}</span>'
        f'{counter(i, n)}'
        '</div>'
    )

def footer(meta, show_swipe=False):
    handle = html.escape(meta.get("handle", "Your Name"))
    site = html.escape(meta.get("site", ""))
    swipe = '<span class="swipe">Swipe →</span>' if show_swipe else f'<span class="site">{site}</span>'
    return (
        '<div class="foot">'
        f'<span class="who"><span class="dot"></span>{handle}</span>'
        f'{swipe}'
        '</div>'
    )

def slide_cover(s, meta, i, n):
    if meta.get("_photo_uri"):
        return f'''
    <section class="slide cover photo">
      <div class="bgphoto" style="background-image:url({meta.get("_photo_uri")})"></div>
      <div class="scrim"></div>
      <div class="frame"></div>
      {top_bar(s.get("eyebrow",""), i, n)}
      <div class="mid"><div class="cell">
        <h1 class="display">{emphasize(s.get("title",""))}</h1>
        {f'<p class="lede">{emphasize(s.get("subtitle",""))}</p>' if s.get("subtitle") else ""}
      </div></div>
      {footer(meta, show_swipe=True)}
    </section>'''
    cc = " center" if is_center(s) else ""
    return f'''
    <section class="slide cover">
      <div class="frame"></div>
      {top_bar(s.get("eyebrow",""), i, n)}
      <div class="mid"><div class="cell{cc}">
        {viz(s)}
        <h1 class="display">{emphasize(s.get("title",""))}</h1>
        {f'<p class="lede">{emphasize(s.get("subtitle",""))}</p>' if s.get("subtitle") else ""}
      </div></div>
      {footer(meta, show_swipe=True)}
    </section>'''

def slide_point(s, meta, i, n):
    cc = " center" if is_center(s) else ""
    return f'''
    <section class="slide point">
      <div class="frame"></div>
      {top_bar(s.get("kicker",""), i, n)}
      <div class="mid"><div class="cell{cc}">
        {viz(s)}
        <h2 class="head">{emphasize(s.get("title",""))}</h2>
        {f'<p class="body">{emphasize(s.get("body",""))}</p>' if s.get("body") else ""}
      </div></div>
      {footer(meta)}
    </section>'''

def slide_visual(s, meta, i, n):
    """A big centered graphic with an optional short caption underneath."""
    svg = _svg_for(s.get("visual"))
    return f'''
    <section class="slide visual-slide">
      <div class="frame"></div>
      {top_bar(s.get("kicker",""), i, n)}
      <div class="mid"><div class="cell center">
        <div class="visual big">{svg}</div>
        {f'<h2 class="head sm">{emphasize(s.get("title",""))}</h2>' if s.get("title") else ""}
        {f'<p class="body center">{emphasize(s.get("body",""))}</p>' if s.get("body") else ""}
      </div></div>
      {footer(meta)}
    </section>'''

def slide_stat(s, meta, i, n):
    return f'''
    <section class="slide stat">
      <div class="frame"></div>
      {top_bar(s.get("kicker",""), i, n)}
      <div class="mid"><div class="cell">
        <div class="bignum">{emphasize(s.get("stat",""))}</div>
        <div class="statlabel">{emphasize(s.get("statlabel",""))}</div>
        {f'<p class="body center">{emphasize(s.get("body",""))}</p>' if s.get("body") else ""}
      </div></div>
      {footer(meta)}
    </section>'''

def slide_list(s, meta, i, n):
    items = "".join(
        f'<li><span class="num">{k+1:02d}</span><span class="it">{emphasize(it)}</span></li>'
        for k, it in enumerate(s.get("items", []))
    )
    return f'''
    <section class="slide list">
      <div class="frame"></div>
      {top_bar(s.get("kicker",""), i, n)}
      <div class="mid"><div class="cell">
        {f'<h2 class="head sm">{emphasize(s.get("title",""))}</h2>' if s.get("title") else ""}
        <ul class="items">{items}</ul>
      </div></div>
      {footer(meta)}
    </section>'''

def slide_quote(s, meta, i, n):
    return f'''
    <section class="slide quote">
      <div class="frame"></div>
      {top_bar(s.get("kicker","") , i, n)}
      <div class="mid"><div class="cell">
        <div class="qmark">&ldquo;</div>
        <p class="qtext">{emphasize(s.get("text",""))}</p>
        {f'<p class="attr">— {emphasize(s.get("attribution",""))}</p>' if s.get("attribution") else ""}
      </div></div>
      {footer(meta)}
    </section>'''

def slide_cta(s, meta, i, n):
    handle = html.escape(meta.get("handle", "Your Name"))
    site = html.escape(meta.get("site", ""))
    sitepart = (" &nbsp;&middot;&nbsp; " + site) if site else ""
    bodypart = f'<p class="body">{emphasize(s.get("body",""))}</p>' if s.get("body") else ""
    photo = meta.get("_photo_uri")
    bg = f'<div class="bgphoto" style="background-image:url({photo})"></div><div class="scrim"></div>' if photo else ""
    cls = "slide cta photo" if photo else "slide cta"
    cellcls = "cell" if photo else "cell center"
    return f'''
    <section class="{cls}">
      {bg}
      <div class="frame"></div>
      {top_bar(s.get("kicker","") , i, n)}
      <div class="mid"><div class="{cellcls}">
        <h2 class="head">{emphasize(s.get("title",""))}</h2>
        {bodypart}
        <div class="ctapill">{emphasize(s.get("cta","Follow for more"))}</div>
        <div class="ctameta">{handle}{sitepart}</div>
      </div></div>
    </section>'''

RENDERERS = {
    "cover": slide_cover, "point": slide_point, "stat": slide_stat,
    "list": slide_list, "quote": slide_quote, "cta": slide_cta,
    "visual": slide_visual,
}

# ---------------------------------------------------------------- CSS
CSS = f"""
@page {{ size: {W}px {H}px; margin: 0; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ background:#0f1012; }}

.slide {{
  position: relative;
  width: {W}px; height: {H}px;
  background:
    radial-gradient(circle at 82% 12%, rgba(90,169,255,0.09), transparent 46%),
    radial-gradient(circle at 12% 92%, rgba(90,169,255,0.05), transparent 52%),
    linear-gradient(158deg, #17181c, #0f1012);
  color:#f2f2f4;
  font-family:'Poppins', sans-serif;
  page-break-after: always;
  overflow: hidden;
}}
.frame {{ position:absolute; top:40px; left:40px; right:40px; bottom:40px;
  border:1px solid rgba(90,169,255,0.28); border-radius:4px; }}

/* top bar */
.top {{ position:absolute; top:92px; left:104px; right:104px;
  display:table; width: calc(100% - 208px); }}
.eyebrow {{ display:table-cell; text-align:left; vertical-align:middle; }}
.eyebrow .lbl {{ display:inline-block; background:#5aa9ff; color:#0f1012;
  font-size:32px; font-weight:700; letter-spacing:.06em; text-transform:uppercase;
  padding:14px 26px; border-radius:8px; }}
.count {{ display:table-cell; text-align:right; vertical-align:middle;
  color:#8f9095; font-size:24px; font-weight:600; letter-spacing:.12em; }}
.count .slash {{ color:#2a2b30; }}

/* mid (vertical-centered content area) */
.mid {{ position:absolute; top:170px; left:104px; right:104px; bottom:170px;
  display:flex; align-items:center; }}
.cell {{ width:100%; }}
/* text-only / visual slides: center horizontally too */
.cell.center {{ text-align:center; }}
.cell.center .body, .cell.center .lede {{ margin-left:auto; margin-right:auto; }}
.cell.center .items {{ display:inline-block; text-align:left; }}

/* visuals (inline SVG graphics) */
.visual {{ margin:0 auto 54px; }}
.visual svg {{ display:block; margin:0 auto; width:380px; height:auto; }}
.cell.center .visual svg {{ margin:0 auto; }}
.visual.big svg {{ width:760px; }}

/* type styles */
.display {{ font-family:'Poppins', sans-serif; font-weight:700; font-size:72px; line-height:1.08;
  letter-spacing:-1.2px; color:#f2f2f4; }}
.lede {{ margin-top:34px; font-size:31px; font-weight:400; line-height:1.5; color:#b9bcc4; max-width:860px; }}
.head {{ font-family:'Poppins', sans-serif; font-weight:700; font-size:62px; line-height:1.16;
  letter-spacing:-0.8px; color:#f2f2f4; }}
.head.sm {{ font-size:50px; }}
.body {{ margin-top:30px; font-size:31px; font-weight:400; line-height:1.55; color:#a6a9b0; max-width:860px; }}
.body.center {{ text-align:center; margin-left:auto; margin-right:auto; }}
.accent {{ color:#5aa9ff; font-style:italic; }}
.bgphoto {{ position:absolute; inset:0; background-size:cover; background-position:right center; }}
.scrim {{ position:absolute; inset:0; background:linear-gradient(95deg, #0f1012 0%, #0f1012 33%, rgba(15,16,18,0.80) 50%, rgba(15,16,18,0.12) 76%, rgba(15,16,18,0) 100%); }}
.cover.photo .display, .cta.photo .head {{ max-width:600px; }}
.cover.photo .cell, .cta.photo .cell {{ text-align:left; }}
.cta.photo .body {{ max-width:540px; }}
.cta.photo .ctapill {{ font-size:25px; padding:18px 30px; max-width:560px; white-space:normal; line-height:1.35; }}
strong {{ font-weight:600; color:#f2f2f4; }}

/* text-only / single-headline slides: scale the headline up so it fills the frame */
.point .cell.center .head, .cover .cell.center .head {{
  font-family:'Poppins', sans-serif; font-weight:700; font-size:80px; line-height:1.1; letter-spacing:-1.4px; }}

/* visual slides: larger graphic + caption to reduce dead space */
.visual-slide .head.sm {{ font-size:66px; line-height:1.12; margin-top:24px; }}
.visual-slide .body.center {{ margin-top:26px; font-size:35px; }}
.visual-slide .visual.big {{ margin-bottom:56px; }}

/* list */
.items {{ list-style:none; margin-top:18px; }}
.items li {{ display:table; width:100%; padding:26px 0; border-bottom:1px solid rgba(240,236,228,0.08); }}
.items li .num {{ display:table-cell; width:74px; vertical-align:top;
  font-family:'Lora', serif; font-size:36px; color:#5aa9ff; font-weight:600; }}
.items li .it {{ display:table-cell; vertical-align:top; font-size:34px; font-weight:300;
  line-height:1.42; color:#a6a9b0; }}
.items li .it strong {{ font-weight:600; color:#f2f2f4; }}

/* stat */
.bignum {{ font-family:'Lora', serif; font-weight:600; font-size:230px; line-height:0.9;
  color:#5aa9ff; text-align:center; letter-spacing:-2px; }}
.statlabel {{ text-align:center; margin-top:18px; font-size:30px; font-weight:500;
  letter-spacing:.06em; text-transform:uppercase; color:#8f8f95; }}

/* quote */
.qmark {{ font-family:'Lora', serif; font-size:170px; line-height:0.5; color:rgba(90,169,255,0.40);
  height:90px; }}
.qtext {{ font-family:'Poppins', sans-serif; font-weight:600; font-style:normal; font-size:52px;
  line-height:1.3; color:#f2f2f4; }}
.attr {{ margin-top:34px; font-size:25px; font-weight:500; letter-spacing:.04em; color:#5aa9ff; }}

/* cta */
.ctapill {{ display:inline-block; margin-top:40px; background:#e8890c; color:#0f1012;
  font-size:30px; font-weight:600; letter-spacing:.02em; padding:22px 46px; border-radius:3px; }}
.ctameta {{ margin-top:30px; font-size:24px; font-weight:400; letter-spacing:.04em; color:#8f9095; }}

/* footer */
.foot {{ position:absolute; bottom:92px; left:104px; right:104px;
  display:table; width: calc(100% - 208px); }}
.who {{ display:table-cell; text-align:left; vertical-align:middle;
  font-family:'Lora', serif; font-size:25px; font-weight:500; color:#8f9095; }}
.who .dot {{ display:inline-block; width:9px; height:9px; border-radius:50%;
  background:#5aa9ff; margin-right:14px; vertical-align:middle; }}
.swipe, .site {{ display:table-cell; text-align:right; vertical-align:middle;
  font-size:21px; font-weight:600; letter-spacing:.14em; text-transform:uppercase; color:#5aa9ff; }}
"""

HTML_DOC = """<!DOCTYPE html><html><head><meta charset="utf-8">
<style>{css}</style></head><body>{body}</body></html>"""

# ---------------------------------------------------------------- build
def build(spec_path, out_dir, scale=2):
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    meta = spec.get("meta", {})
    import base64 as _b64
    _ph = meta.get("photo")
    if _ph and Path(_ph).exists():
        _mime = "image/jpeg" if str(_ph).lower().endswith((".jpg",".jpeg")) else "image/png"
        meta["_photo_uri"] = f"data:{_mime};base64," + _b64.b64encode(Path(_ph).read_bytes()).decode()
    slides = spec.get("slides", [])
    n = len(slides)
    body = ""
    for idx, s in enumerate(slides, start=1):
        fn = RENDERERS.get(s.get("type", "point"), slide_point)
        body += fn(s, meta, idx, n)

    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    doc_html = HTML_DOC.format(css=CSS, body=body)
    (out / "_debug.html").write_text(doc_html, encoding="utf-8")

    pdf_path = out / "carousel.pdf"
    weasyprint.HTML(string=doc_html).write_pdf(str(pdf_path))

    doc = fitz.open(str(pdf_path))
    zoom = (96.0 / 72.0) * scale
    mat = fitz.Matrix(zoom, zoom)
    paths = []
    for p in range(doc.page_count):
        pix = doc.load_page(p).get_pixmap(matrix=mat, alpha=False)
        png = out / f"slide-{p+1:02d}.png"
        pix.save(str(png))
        paths.append(png)
    doc.close()

    # --- base64 sidecar (added 2026-09-10) -------------------------------
    # The daily publishing run attaches this PDF to LinkedIn by injecting its
    # bytes into the page (DataTransfer), which needs the PDF as base64. That
    # encoding used to happen at publish time via the sandbox shell -- and the
    # shell failed to mount for two entire sessions in a row (09-09, 09-10),
    # blocking publish both days even though the browser was working fine.
    # Writing the base64 HERE, at build time, removes the shell from the daily
    # critical path: the daily run can read this .b64.txt with the plain Read
    # file tool (it is text, not binary) and inject it directly.
    #
    # Written as fixed-width lines so the daily run can page through it with
    # Read offset/limit instead of blowing the tool's token cap on one call.
    # Strip newlines before decoding: b64 = raw.replace(/\s/g, "")
    b64_path = out / "carousel.pdf.b64.txt"
    raw_b64 = base64.b64encode(pdf_path.read_bytes()).decode("ascii")
    wrapped = "\n".join(raw_b64[i:i + B64_LINE_WIDTH]
                        for i in range(0, len(raw_b64), B64_LINE_WIDTH))
    b64_path.write_text(wrapped + "\n", encoding="ascii")

    print(f"OK  {n} slides -> {out}")
    for p in paths:
        print("   ", p.name, f"{p.stat().st_size//1024} KB")
    print("    carousel.pdf  (combined)")
    print(f"    carousel.pdf.b64.txt  ({len(raw_b64)} b64 chars, "
          f"{B64_LINE_WIDTH}-char lines) <- daily run reads this, no shell needed")
    return paths

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("out")
    ap.add_argument("--scale", type=float, default=2.0)
    a = ap.parse_args()
    build(a.spec, a.out, a.scale)
