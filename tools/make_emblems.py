r"""Generate the alternate stamp logos (center emblem instead of the door).

Usage:  python tools/make_emblems.py          (from the repo root, Windows)

Writes \\nas\CodeStudio\Company\Graphics\logo\<emblem>\ for joystick, gamepad, pixel-heart, dice:
  stamp.svg                full stamp, scalable
  mark.svg                 emblem alone in a circle, scalable (for small sizes)
  stamp-1024/512/256/128.png
  avatar-184.png           184 px avatar, transparent
  avatar-184-steam.png     184 px avatar on solid navy (Steam turns transparent into black)
  mark-64/32/16.png        favicon / small icon sizes

and copies stamp SVG + 1024/512 PNGs to docs/img/stamps/ for the press page.
"""
import os
import shutil

from PIL import Image

import make_logo as L

C, BD, OR = L.CREAM, L.BLUE_DARK, L.ORANGE
OUT = r"\\nas\CodeStudio\Company\Graphics\logo"
WEB = os.path.join(L.IMG, "stamps")             # press-kit copies on the website


def joystick(cx=100, cy=92, s=1.0):
    return (f'<g transform="translate({cx},{cy}) scale({s})">'
            f'<rect x="-24" y="10" width="48" height="16" rx="3" fill="{C}"/>'
            f'<rect x="-24" y="22" width="48" height="4" fill="#d9c9a6"/>'
            f'<rect x="-3" y="-14" width="6" height="26" fill="{C}" transform="rotate(14 0 12)"/>'
            f'<circle cx="5.5" cy="-17" r="9.5" fill="{OR}"/>'
            f'<circle cx="2.5" cy="-20" r="3" fill="#ffb27d"/>'
            f'<circle cx="-13" cy="13" r="3.4" fill="{OR}"/></g>')


def gamepad(cx=100, cy=92, s=1.0):
    return (f'<g transform="translate({cx},{cy}) scale({s})">'
            f'<path d="M-22,-10 H22 C32,-10 36,0 37,10 C38,20 33,24 28,24 C23,24 20,19 16,14 H-16 C-20,19 -23,24 -28,24 '
            f'C-33,24 -38,20 -37,10 C-36,0 -32,-10 -22,-10 Z" fill="{C}"/>'
            f'<rect x="-25" y="1" width="14" height="4.5" fill="{BD}"/><rect x="-20.25" y="-4" width="4.5" height="14.5" fill="{BD}"/>'
            f'<circle cx="17" cy="-1" r="3.6" fill="{OR}"/><circle cx="24" cy="6" r="3.6" fill="{OR}"/></g>')


def pixel_heart(cx=100, cy=92, s=1.0):
    rows = ["0110110", "1111111", "1111111", "0111110", "0011100", "0001000"]
    u = 7
    out = [f'<g transform="translate({cx - 3.5 * u * s},{cy - 3 * u * s}) scale({s})">']
    for y, row in enumerate(rows):
        for x, b in enumerate(row):
            if b == "1":
                out.append(f'<rect x="{x * u}" y="{y * u}" width="{u + 0.2}" height="{u + 0.2}" fill="{OR}"/>')
    out.append(f'<rect x="{1 * u}" y="{1 * u}" width="{u}" height="{u}" fill="#ffb27d"/>')
    out.append("</g>")
    return "".join(out)


def dice(cx=100, cy=92, s=1.0):
    def die(x, y, rot, pips):
        d = f'<g transform="translate({x},{y}) rotate({rot})"><rect x="-13" y="-13" width="26" height="26" rx="4.5" fill="{C}"/>'
        for px, py in pips:
            d += f'<circle cx="{px}" cy="{py}" r="2.6" fill="{BD}"/>'
        return d + "</g>"
    five = [(-6.5, -6.5), (6.5, -6.5), (0, 0), (-6.5, 6.5), (6.5, 6.5)]
    three = [(-6.5, -6.5), (0, 0), (6.5, 6.5)]
    return (f'<g transform="translate({cx},{cy}) scale({s})">'
            + die(-13, 4, -14, five) + die(14, -4, 12, three) + "</g>")


def stamp_with(emblem):
    s = L.stamp()
    start = s.index('<rect x="84" y="68"')          # the door's first element
    end = s.index('<polygon points="36,130')        # ribbon starts here
    return s[:start] + emblem + s[end:]


def mark_with(emblem):
    return L.svg(f'<circle cx="100" cy="100" r="96" fill="{L.BLUE}" stroke="{C}" stroke-width="8"/>' + emblem)


EMBLEMS = [("joystick", joystick), ("gamepad", gamepad), ("pixel-heart", pixel_heart), ("dice", dice)]


def main():
    for name, fn in EMBLEMS:
        d = os.path.join(OUT, name)
        os.makedirs(d, exist_ok=True)
        s, m = stamp_with(fn()), mark_with(fn(100, 104, 2.0))
        open(os.path.join(d, "stamp.svg"), "w", encoding="utf-8").write(s)
        open(os.path.join(d, "mark.svg"), "w", encoding="utf-8").write(m)
        L.render(s, "stamp", [("stamp-1024.png", 1024), ("stamp-512.png", 512), ("stamp-256.png", 256),
                              ("stamp-128.png", 128), ("avatar-184.png", 184)], out_dir=d)
        L.render(m, "mark", [("mark-64.png", 64), ("mark-32.png", 32), ("mark-16.png", 16)], out_dir=d)
        steam_avatar(d)
        publish(d, name)


def publish(d, name):
    """Copy the press-kit subset to the website: docs/img/stamps/<emblem>-stamp.svg / -1024.png / -512.png."""
    os.makedirs(WEB, exist_ok=True)
    for src, dst in [("stamp.svg", ".svg"), ("stamp-1024.png", "-1024.png"), ("stamp-512.png", "-512.png")]:
        shutil.copyfile(os.path.join(d, src), os.path.join(WEB, f"{name}-stamp{dst}"))
    print(f"  docs/img/stamps/{name}-stamp.svg/-1024.png/-512.png")


def steam_avatar(d):
    """Steam flattens avatars to JPG (transparent -> black), so give it a solid navy background."""
    av = Image.open(os.path.join(d, "avatar-184.png")).convert("RGBA")
    bg = Image.new("RGBA", av.size, BD)
    Image.alpha_composite(bg, av).convert("RGB").save(os.path.join(d, "avatar-184-steam.png"), optimize=True)
    print("  " + os.path.join(d, "avatar-184-steam.png"))


if __name__ == "__main__":
    main()
