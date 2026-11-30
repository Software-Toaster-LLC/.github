"""Build the animated SVGs for the Software Toaster organization profile.

Run from anywhere:

    python3 profile/scripts/make_assets.py

Outputs land in profile/assets/. Motion is CSS inside each SVG, which GitHub
renders through <img>. prefers-reduced-motion turns it off. Every animation
starts on the finished frame, so a renderer that freezes the first frame
still shows the logo, the headline and the gold marker.
"""

from __future__ import annotations

import base64
import io
from pathlib import Path

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
FONT_PATH = SCRIPTS / "onest-latin.woff2"

# Brand, sampled from softwaretoaster.com (theme color, page background, ink).
INK = "#0B0B0B"
CREAM = "#FBF9F4"
GOLD = "#FFC224"
MUTED = "#5E5A52"
HAIRLINE = "#E6E0D4"
DOT = "#E4DDD2"

DARK_BG = "#16130F"
DARK_INK = "#F7F4EE"
DARK_MUTED = "#C4BBA8"
DARK_HAIRLINE = "#3A342C"
DARK_DOT = "#2A261F"
DARK_FRAME = "#F4EFE4"

GREEN = "#1F7A45"
GREEN_BG = "#E5F6EA"
AMBER = "#A16207"
AMBER_BG = "#FFF3D0"
CLAY = "#A8482A"
CLAY_BG = "#F8EBE3"

FRAME_D = (
    "M121 52 H40 C17.909 52 0 69.909 0 92 V212 "
    "C0 234.091 17.909 252 40 252 H162 "
    "C184.091 252 202 234.091 202 212 V123 H162 V192 "
    "C162 203.046 153.046 212 142 212 H60 "
    "C48.954 212 40 203.046 40 192 V112 "
    "C40 100.954 48.954 92 60 92 H121 Z"
)

# Shared motion. The toast leaves the slot and drops back; crumbs only exist mid-hop.
MOTION_CSS = """
.toast{transform-box:fill-box;transform-origin:50% 100%;animation:hop 4.6s cubic-bezier(.3,1.15,.4,1) infinite}
@keyframes hop{
  0%,60%,100%{transform:translateY(0) rotate(0)}
  70%{transform:translateY(-26px) rotate(-7deg)}
  78%{transform:translateY(-16px) rotate(4deg)}
  86%{transform:translateY(0) rotate(0)}
  91%{transform:translateY(-5px) rotate(-1deg)}
  96%{transform:translateY(0) rotate(0)}
}
.sheen{opacity:0;animation:sheen 5.2s ease-in-out infinite}
@keyframes sheen{
  0%,18%{transform:translateX(-120px);opacity:0}
  34%{opacity:.45}
  52%,100%{transform:translateX(640px);opacity:0}
}
@media (prefers-reduced-motion: reduce){
  *{animation:none !important}
}
"""


def subset_font() -> str:
    """Latin variable Onest, cut down to the characters these SVGs draw."""
    font = TTFont(FONT_PATH)
    text = "".join(chr(c) for c in range(32, 127)) + "·—–’“”áéíóúñÁÉÍÓÚ¿¡"
    options = Options()
    options.layout_features = ["kern", "liga", "calt"]
    options.desubroutinize = True
    options.name_IDs = ["*"]
    options.name_languages = ["*"]
    options.notdef_outline = True
    subsetter = Subsetter(options=options)
    subsetter.populate(text=text)
    subsetter.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    return base64.b64encode(buf.getvalue()).decode()


def measure(text: str, weight: float, size: float, tracking_em: float = 0) -> float:
    font = instancer.instantiateVariableFont(TTFont(FONT_PATH), {"wght": weight})
    cmap = font.getBestCmap()
    hmtx = font["hmtx"]
    upem = font["head"].unitsPerEm
    extra = tracking_em * size
    width = 0.0
    for ch in text:
        name = cmap.get(ord(ch), ".notdef")
        width += hmtx[name][0] * size / upem + extra
    # letter-spacing is not added after the last glyph
    if text:
        width -= extra
    return width


def font_face(font_b64: str) -> str:
    return (
        "@font-face{font-family:Onest;"
        f"src:url(data:font/woff2;base64,{font_b64}) format('woff2');"
        "font-weight:100 900;font-display:block}"
    )


def symbol(frame: str, uid: str) -> str:
    """Official mark. The frame stays put; the gold module is the toast."""
    return f"""
<g id="{uid}">
  <path fill="{frame}" d="{FRAME_D}"/>
  <g class="toast">
    <rect x="145" y="0" width="98" height="98" rx="22" fill="{GOLD}"/>
  </g>
</g>"""


def hero(theme: str, font_b64: str) -> str:
    dark = theme == "dark"
    bg = DARK_BG if dark else CREAM
    ink = DARK_INK if dark else INK
    muted = DARK_MUTED if dark else MUTED
    hair = DARK_HAIRLINE if dark else HAIRLINE
    dot = DARK_DOT if dark else DOT
    frame = DARK_FRAME if dark else INK

    W, H = 1200, 560
    size = 72
    gap = 86
    tracking = -0.032
    left = 68
    lines = [
        "We build digital",
        "products for the",
        "work companies",
        "do every day.",
    ]
    base0 = 178
    widths = [measure(line, 780, size, tracking) for line in lines]
    mark_line = lines[3]
    mark_w = widths[3]
    # Sit the marker a little loose, the way the site paints it.
    hx = left - 14
    hy = base0 + 3 * gap - size * 0.72
    hw = mark_w + 32
    hh = size * 1.08

    text_css = (
        "font-family:Onest, 'Segoe UI', Helvetica, Arial, sans-serif;"
        f"font-weight:780;font-size:{size}px;letter-spacing:{tracking}em"
    )
    kicker_css = (
        "font-family:Onest, 'Segoe UI', Helvetica, Arial, sans-serif;"
        "font-weight:650;font-size:14px;letter-spacing:0.16em"
    )
    foot_css = (
        "font-family:Onest, 'Segoe UI', Helvetica, Arial, sans-serif;"
        "font-weight:560;font-size:18px;letter-spacing:-0.01em"
    )

    texts = []
    for i, line in enumerate(lines):
        y = base0 + i * gap
        if i == 3:
            texts.append(
                f'<text x="{left}" y="{y}" fill="{INK}" style="{text_css}">{line}</text>'
            )
        else:
            texts.append(
                f'<text x="{left}" y="{y}" fill="{ink}" style="{text_css}">{line}</text>'
            )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Software Toaster. We build digital products for the work companies do every day. A product studio in Panama.">
<title>Software Toaster</title>
<style>
{font_face(font_b64)}
{MOTION_CSS}
</style>
<rect width="{W}" height="{H}" fill="{bg}"/>
<pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse">
  <circle cx="1" cy="1" r="0.85" fill="{dot}"/>
</pattern>
<rect width="{W}" height="{H}" fill="url(#dots)"/>
<text x="{left}" y="86" fill="{muted}" style="{kicker_css}">SOFTWARE TOASTER LLC  ·  PRODUCT STUDIO</text>
<rect x="{hx}" y="{hy:.1f}" width="{hw:.1f}" height="{hh:.1f}" rx="8" fill="{GOLD}"/>
<g clip-path="url(#markclip)">
  <rect class="sheen" x="{hx}" y="{hy:.1f}" width="90" height="{hh:.1f}" fill="#fff"/>
</g>
<clipPath id="markclip"><rect x="{hx}" y="{hy:.1f}" width="{hw:.1f}" height="{hh:.1f}" rx="8"/></clipPath>
{''.join(texts)}
<text x="{left}" y="516" fill="{muted}" style="{foot_css}">A product studio in Panama.</text>
<g transform="translate(748 100) scale(1.4)">
{symbol(frame, "mark")}
</g>
<line x1="0" y1="{H - 1}" x2="{W}" y2="{H - 1}" stroke="{hair}" stroke-width="1"/>
</svg>"""


def motto(theme: str, font_b64: str) -> str:
    dark = theme == "dark"
    bg = DARK_BG if dark else CREAM
    ink = DARK_INK if dark else INK
    muted = DARK_MUTED if dark else MUTED
    dot = DARK_DOT if dark else DOT
    W, H = 1100, 196
    line = "We build whole products, not demos."
    size = 40
    width = measure(line, 760, size, -0.02)
    x = (W - width) / 2
    underline_y = 118
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="We build whole products, not demos. A person confirms what matters. We say what is not ready.">
<title>We build whole products, not demos.</title>
<style>
{font_face(font_b64)}
@media (prefers-reduced-motion: reduce){{
  *{{animation:none !important}}
}}
</style>
<rect width="{W}" height="{H}" fill="{bg}"/>
<pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse">
  <circle cx="1" cy="1" r="0.85" fill="{dot}"/>
</pattern>
<rect width="{W}" height="{H}" fill="url(#dots)"/>
<text x="{W/2:.1f}" y="84" text-anchor="middle" fill="{ink}" style="font-family:Onest, 'Segoe UI', Helvetica, Arial, sans-serif;font-weight:760;font-size:{size}px;letter-spacing:-0.02em">{line}</text>
<rect x="{x:.1f}" y="{underline_y - 5}" width="{width:.1f}" height="8" rx="4" fill="{GOLD}"/>
<text x="{W/2:.1f}" y="156" text-anchor="middle" fill="{muted}" style="font-family:Onest, 'Segoe UI', Helvetica, Arial, sans-serif;font-weight:500;font-size:18px">A person confirms what matters. We say what is not ready.</text>
</svg>"""


def toast_bullet() -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24" role="img" aria-label="">
<style>
rect{{transform-box:fill-box;transform-origin:50% 100%;animation:hop 4.6s cubic-bezier(.3,1.15,.4,1) infinite}}
@keyframes hop{{
  0%,60%,100%{{transform:translateY(0) rotate(0)}}
  70%{{transform:translateY(-3px) rotate(-6deg)}}
  78%{{transform:translateY(-1px) rotate(3deg)}}
  86%{{transform:translateY(0)}}
}}
@media (prefers-reduced-motion: reduce){{rect{{animation:none}}}}
</style>
<rect x="2" y="2" width="20" height="20" rx="5" fill="{GOLD}"/>
</svg>"""


def status_chip(label: str, dot: str, bg: str, pulse: bool) -> str:
    # 12px semibold system UI. Generous so the label never clips.
    w = 26 + round(len(label) * 7.15) + 16
    ring = ""
    if pulse:
        ring = (
            f'<circle cx="13" cy="11" r="4" fill="{dot}" opacity=".45">'
            '<animate attributeName="r" values="4;9;4" dur="2.2s" repeatCount="indefinite"/>'
            '<animate attributeName="opacity" values=".45;0;.45" dur="2.2s" repeatCount="indefinite"/>'
            "</circle>"
        )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="22" viewBox="0 0 {w} 22" role="img" aria-label="{label}">'
        f'<rect width="{w}" height="22" rx="11" fill="{bg}"/>'
        f"{ring}"
        f'<circle cx="13" cy="11" r="4" fill="{dot}"/>'
        f'<text x="24" y="15" fill="{INK}" style="font:600 12px -apple-system,BlinkMacSystemFont,\'Segoe UI\',Helvetica,Arial,sans-serif">{label}</text>'
        "</svg>"
    )


def footer_mark() -> str:
    """The symbol on a cream plate, so it reads on GitHub light and dark."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="84" height="96" viewBox="0 0 280 320" role="img" aria-label="Software Toaster">
<style>
{MOTION_CSS}
</style>
<rect width="280" height="320" rx="48" fill="{CREAM}"/>
<g transform="translate(22 36) scale(0.96)">
{symbol(INK, "foot")}
</g>
</svg>"""


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    font_b64 = subset_font()
    files = {
        "hero-light.svg": hero("light", font_b64),
        "hero-dark.svg": hero("dark", font_b64),
        "motto-light.svg": motto("light", font_b64),
        "motto-dark.svg": motto("dark", font_b64),
        "toast.svg": toast_bullet(),
        "mark.svg": footer_mark(),
        "status-live.svg": status_chip("Live", GREEN, GREEN_BG, True),
        "status-web.svg": status_chip("Live on the web", GREEN, GREEN_BG, True),
        "status-development.svg": status_chip("In development", AMBER, AMBER_BG, True),
        "status-soon.svg": status_chip("Coming soon", CLAY, CLAY_BG, False),
    }
    for name, body in files.items():
        path = ASSETS / name
        path.write_text(body, encoding="utf-8")
        print(f"{name}: {path.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
