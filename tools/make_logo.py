"""Generate the Code Studio stamp logo and door mark.

Usage:  python tools/make_logo.py          (from the repo root, Windows)

Writes:
  docs/img/logo-small.png  door stamp, 96 px (site header, shown at 40 px)
  docs/img/favicon.png     door mark, 64 px (browser tab)

The emblem stamps (press kit, NAS) come from make_emblems.py, which reuses this module.

Lettering is Rockwell Bold converted to outlines, so the SVG doesn't depend on installed fonts.
PNGs are rendered with headless Edge and downscaled with Pillow. Needs fontTools and Pillow.
"""
import math
import os
import subprocess
import tempfile

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "docs", "img")
FONT = TTFont(r"C:\Windows\Fonts\ROCKB.TTF")
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

BLUE_DARK, BLUE, CREAM, LIGHT, ORANGE, ORANGE_DARK, INK = (
    "#2f4766", "#3f5a7d", "#f3e6c8", "#ffd27a", "#ff8a3d", "#c9701f", "#1a2433")

GLYPHS = FONT.getGlyphSet()
CMAP = FONT.getBestCmap()
UPM = FONT["head"].unitsPerEm


def glyph(ch):
    """(svg path in font units, advance in font units)"""
    name = CMAP[ord(ch)]
    pen = SVGPathPen(GLYPHS)
    GLYPHS[name].draw(pen)
    return pen.getCommands(), GLYPHS[name].width


def layout(text, size, spacing):
    """[(path, x_offset, width)] in px, and total width."""
    k = size / UPM
    out, x = [], 0.0
    for ch in text:
        path, adv = glyph(ch)
        w = adv * k
        out.append((path, x, w))
        x += w + spacing
    return out, x - spacing


def text_line(text, cx, baseline, size, spacing, fill, fit=None):
    """Straight text centered on cx. fit = squeeze/stretch to this width."""
    items, total = layout(text, size, spacing)
    sx = fit / total if fit else 1
    k = size / UPM
    x0 = cx - total * sx / 2
    parts = [f'<path transform="translate({x0 + x * sx:.2f},{baseline}) scale({k * sx:.5f},{-k:.5f})" d="{p}"/>'
             for p, x, w in items if p]
    return f'<g fill="{fill}">' + "".join(parts) + "</g>"


def text_arc(text, r, size, spacing, fill, top=True, cx=100, cy=100):
    """Text on a circle: top arc reads clockwise, bottom arc reads left to right."""
    items, total = layout(text, size, spacing)
    k = size / UPM
    parts = []
    for p, x, w in items:
        if not p:
            continue
        mid = x + w / 2 - total / 2                     # distance from arc center point
        if top:
            th = -90 + math.degrees(mid / r)
            rot = th + 90
        else:
            th = 90 - math.degrees(mid / r)
            rot = th - 90
        px, py = cx + r * math.cos(math.radians(th)), cy + r * math.sin(math.radians(th))
        parts.append(f'<path transform="translate({px:.2f},{py:.2f}) rotate({rot:.2f}) '
                     f'translate({-w / 2:.2f},0) scale({k:.5f},{-k:.5f})" d="{p}"/>')
    return f'<g fill="{fill}">' + "".join(parts) + "</g>"


def star(cx, cy, r, fill):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.42
        a = math.radians(-90 + i * 36)
        pts.append(f"{cx + rr * math.cos(a):.2f},{cy + rr * math.sin(a):.2f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}"/>'


def door(x, y, w, h, swing):
    """Open door: warm light in the frame, cream leaf swung toward the viewer from the left hinge."""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{LIGHT}"/>'
            f'<polygon points="{x},{y} {x + swing},{y + h * 0.11} {x + swing},{y + h * 1.11} {x},{y + h}" fill="{CREAM}"/>'
            f'<circle cx="{x + swing * 0.8:.2f}" cy="{y + h * 0.6:.2f}" r="{w * 0.06:.2f}" fill="{BLUE_DARK}"/>')


def svg(body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">'
            '<title>Code Studio</title>' + body + "</svg>\n")


def stamp():
    return svg(
        f'<circle cx="100" cy="100" r="98" fill="{BLUE_DARK}"/>'
        f'<circle cx="100" cy="100" r="93" fill="none" stroke="{CREAM}" stroke-width="3.2"/>'
        f'<circle cx="100" cy="100" r="87" fill="none" stroke="{CREAM}" stroke-width="1"/>'
        f'<circle cx="100" cy="100" r="58" fill="{BLUE}" stroke="{CREAM}" stroke-width="2.6"/>'
        f'<circle cx="100" cy="100" r="54" fill="none" stroke="{CREAM}" stroke-width="0.8"/>'
        + text_arc("CODE STUDIO", 70, 19, 3, CREAM, top=True)
        + text_arc("GAMES", 84, 19, 6, CREAM, top=False)
        + star(19, 100, 6, CREAM) + star(181, 100, 6, CREAM)
        + text_line("EST. 2013", 100, 62, 8, 2, CREAM)
        + door(84, 68, 32, 50, 19)
        # ribbon
        + f'<polygon points="36,130 52,130 52,149 36,149 43,139.5" fill="{ORANGE_DARK}"/>'
        + f'<polygon points="164,130 148,130 148,149 164,149 157,139.5" fill="{ORANGE_DARK}"/>'
        + f'<rect x="46" y="126" width="108" height="19" fill="{ORANGE}" stroke="{CREAM}" stroke-width="1.2"/>'
        + text_line("BRINGING IT BACK", 100, 139, 8.6, 1, INK, fit=94)
    )


def mark():
    return svg(
        f'<circle cx="100" cy="100" r="96" fill="{BLUE}" stroke="{CREAM}" stroke-width="8"/>'
        + door(62, 34, 70, 112, 40)
    )


def render(svg_text, path, sizes, out_dir=IMG):
    """Render SVG to a 1024 px transparent PNG with headless Edge, then save each size."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        html = os.path.join(tmp, "r.html")
        open(html, "w", encoding="utf-8").write(
            '<html><body style="margin:0;background:transparent">'
            + svg_text.replace("<svg ", '<svg width="1024" height="1024" ', 1) + "</body></html>")
        shot = os.path.join(tmp, "r.png")
        cmd = [EDGE, "--headless", "--disable-gpu", "--hide-scrollbars",
               "--default-background-color=00000000", "--window-size=1024,1024",
               f"--user-data-dir={os.path.join(tmp, 'profile')}",   # own profile: don't collide with a running Edge
               f"--screenshot={shot}", "file:///" + html.replace("\\", "/")]
        for attempt in range(3):                                     # headless Edge occasionally hangs
            try:
                subprocess.run(cmd, check=True, capture_output=True, timeout=60)
                break
            except subprocess.TimeoutExpired:
                print(f"  Edge timed out, retry {attempt + 1}")
        else:
            raise RuntimeError("headless Edge hung 3 times")
        big = Image.open(shot).convert("RGBA").crop((0, 0, 1024, 1024))
    for name, size in sizes:
        im = big if size == 1024 else big.resize((size, size), Image.LANCZOS)
        im.save(os.path.join(out_dir, name), optimize=True)
        print("  " + os.path.join(out_dir, name))


def main():
    render(stamp(), "logo", [("logo-small.png", 96)])
    render(mark(), "mark", [("favicon.png", 64)])


if __name__ == "__main__":
    main()
