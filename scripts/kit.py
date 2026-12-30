"""Shared pieces for every picture on the profile: colours, fonts, panels and mountains."""
import base64
import random
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

NIGHT, PANEL, EDGE = "#070b20", "#0b1130", "#222c5c"
GOLD, IVORY, MUTED = "#f7c744", "#f1ede0", "#a3add0"
BLUE = "#2f6be0"


def _font(name):
    return base64.b64encode((ASSETS / "fonts" / f"{name}.woff2").read_bytes()).decode()


# Pictures in a README cannot load anything from outside, so each one carries its fonts.
STYLE = f"""
@font-face{{font-family:D;src:url(data:font/woff2;base64,{_font('display')}) format('woff2')}}
@font-face{{font-family:T;font-weight:400 700;src:url(data:font/woff2;base64,{_font('text')}) format('woff2')}}
text{{font-family:T,'Segoe UI',Helvetica,Arial,sans-serif;fill:{IVORY}}}
.d{{font-family:D,'Arial Narrow',Impact,sans-serif}}
.g{{fill:{GOLD}}}.m{{fill:{MUTED}}}.b{{font-weight:700}}
.draw{{stroke-dasharray:1;animation:draw 2.6s cubic-bezier(.5,0,.3,1) both}}
@keyframes draw{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}
.still{{display:none}}
@media (prefers-reduced-motion:reduce){{.draw{{animation:none}}.typed{{display:none}}.still{{display:inline}}}}
"""


def svg(name, w, h, body, title, frame=True):
    """Write one picture. `title` is what a screen reader says if the file is opened on its own."""
    box = f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="10" fill="{PANEL}" stroke="{EDGE}"/>' if frame else ""
    style = f"<style>{STYLE if '<text' in body else STYLE[STYLE.index('.draw'):]}</style>"
    out = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f"<title>{escape(title)}</title>{style}{box}{body}</svg>\n"
    )
    (ASSETS / f"{name}.svg").write_text(out, encoding="utf-8", newline="\n")


def text(x, y, words, size, cls="", anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" class="{cls}" text-anchor="{anchor}" {extra}>{escape(words)}</text>'


def icon(name, x, y, size, fill=IVORY):
    path = re.search(r'<path d="([^"]+)"', (ASSETS / "icons" / f"{name}.svg").read_text(encoding="utf-8")).group(1)
    return f'<path transform="translate({x} {y}) scale({size / 24})" d="{path}" fill="{fill}"/>'


def ridge(points, rough, seed, detail=3):
    """Turn a few summits into a rocky skyline: split every slope and knock each new point off line."""
    rng = random.Random(seed)
    for step in range(detail):
        out = [points[0]]
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            k = rng.uniform(0.35, 0.65)
            nudge = rng.uniform(-1, 1) * rough * abs(x1 - x0) / 2**step * 0.5
            out += [(x0 + (x1 - x0) * k, y0 + (y1 - y0) * k + nudge), (x1, y1)]
        points = out
    return points


def line(points):
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in points)


def ground(points, floor):
    return f"{line(points)} L{points[-1][0]:.1f} {floor} L{points[0][0]:.1f} {floor} Z"
