r"""Steam Creator Home header banner: joystick stamp + CODE STUDIO + tagline on navy.

Usage:  python tools/make_banner.py
Writes \\nas\CodeStudio\Company\Graphics\logo\steam-banner-1880x470.png
"""
import os
import subprocess
import tempfile

from PIL import Image

import make_emblems as E
import make_logo as L

W, H = 1880, 470
OUT = os.path.join(E.OUT, "steam-banner-1880x470.png")


def banner():
    stamp = E.stamp_with(E.joystick()).replace(
        "<svg ", f'<svg x="70" y="35" width="400" height="400" ', 1)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">'
            f'<rect width="{W}" height="{H}" fill="{L.BLUE_DARK}"/>'
            f'<rect x="14" y="14" width="{W - 28}" height="{H - 28}" fill="none" stroke="{L.CREAM}" stroke-width="4"/>'
            f'<rect x="24" y="24" width="{W - 48}" height="{H - 48}" fill="none" stroke="{L.CREAM}" stroke-width="1.5"/>'
            + stamp
            + L.text_line("CODE STUDIO", 1150, 225, 150, 12, L.CREAM)
            + f'<rect x="640" y="268" width="1020" height="5" fill="{L.ORANGE}"/>'
            + L.text_line("MAKES FUN, POSITIVE GAMES THAT BRING OUT THE BEST IN PLAYERS", 1150, 345, 34, 3, L.CREAM, fit=1000)
            + "</svg>")


GAMES = ["blok-stock-and-barrel", "blokstar-hero", "vizzle"]     # same order as the website


def banner_games():
    """Tagline over the three game capsules: adds what the Steam header doesn't already show."""
    cw, ch, gap, y = 560, 262, 40, 150
    x0 = (W - (3 * cw + 2 * gap)) / 2
    caps = ""
    for i, slug in enumerate(GAMES):
        x = x0 + i * (cw + gap)
        href = "file:///" + os.path.join(L.IMG, slug, "capsule.jpg").replace("\\", "/")
        caps += (f'<rect x="{x - 5}" y="{y - 5}" width="{cw + 10}" height="{ch + 10}" fill="{L.CREAM}"/>'
                 f'<image href="{href}" x="{x}" y="{y}" width="{cw}" height="{ch}" preserveAspectRatio="xMidYMid slice"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">'
            f'<rect width="{W}" height="{H}" fill="{L.BLUE_DARK}"/>'
            f'<rect x="14" y="14" width="{W - 28}" height="{H - 28}" fill="none" stroke="{L.CREAM}" stroke-width="4"/>'
            f'<rect x="24" y="24" width="{W - 48}" height="{H - 48}" fill="none" stroke="{L.CREAM}" stroke-width="1.5"/>'
            + L.text_line("MAKES FUN, POSITIVE GAMES THAT BRING OUT THE BEST IN PLAYERS", W / 2, 100, 46, 4, L.CREAM, fit=1500)
            + caps + "</svg>")


def main():
    shoot(banner(), OUT)
    shoot(banner_games(), os.path.join(E.OUT, "steam-banner-games-1880x470.png"))


def shoot(svg_text, out):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        html = os.path.join(tmp, "b.html")
        open(html, "w", encoding="utf-8").write(
            '<html><body style="margin:0">' + svg_text.replace("<svg ", f'<svg width="{W}" height="{H}" ', 1)
            + "</body></html>")
        shot = os.path.join(tmp, "b.png")
        subprocess.run([L.EDGE, "--headless", "--disable-gpu", "--hide-scrollbars",
                        f"--user-data-dir={os.path.join(tmp, 'profile')}", f"--window-size={W},{H}",
                        f"--screenshot={shot}", "file:///" + html.replace("\\", "/")],
                       check=True, capture_output=True, timeout=60)
        Image.open(shot).convert("RGB").crop((0, 0, W, H)).save(out, optimize=True)
    print("  " + out)


if __name__ == "__main__":
    main()
