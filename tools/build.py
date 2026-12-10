"""Build the Code Studio website's game content from Steam.

Usage:  python tools/build.py          (from the repo root)

Reads tools/games.json (optional "youtube" = trailer video id per game), pulls each game's public
store data from Steam, downloads the header capsule and screenshots (resized to web JPGs in
docs/img/<slug>/), then:
  - writes one page per game, docs/<slug>.html (fully generated; header and footer are copied
    from docs/index.html so the nav lives in one place)
  - rewrites the blocks between <!-- STEAM:...:BEGIN --> / <!-- STEAM:...:END --> markers in
    docs/index.html and docs/press.html. Everything outside the markers is hand-written.
Files are only rewritten when their content changes.

Needs Python 3 and Pillow (pip install pillow).
"""
import hashlib
import html
import io
import json
import os
import re
import sys
import time
import urllib.request

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
CONFIG = os.path.join(ROOT, "tools", "games.json")
UA = {"User-Agent": "CodeStudioSiteBuild/1.0"}

# Steam categories worth showing under "Players", in display order.
PLAYER_CATEGORIES = [
    "Single-player", "Multi-player", "PvP", "Online PvP", "LAN PvP", "Shared/Split Screen PvP",
    "Co-op", "Online Co-op", "LAN Co-op", "Shared/Split Screen Co-op", "Cross-Platform Multiplayer",
]

changes = []


def fetch(url, binary=False):
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                data = r.read()
                return data if binary else data.decode("utf-8")
        except Exception as e:  # network hiccup or Steam rate limit
            if attempt == 2:
                raise
            print(f"  retrying {url} ({e})")
            time.sleep(3)


def steam_app(appid):
    url = f"https://store.steampowered.com/api/appdetails?appids={appid}&cc=us&l=en"
    d = json.loads(fetch(url))[str(appid)]
    if not d.get("success"):
        sys.exit(f"Steam returned no data for app {appid} (page hidden or wrong id?)")
    return d["data"]


def write_if_changed(path, data):
    """Write bytes or text only when different. Returns True if written."""
    if isinstance(data, str):
        data = data.encode("utf-8")
    if os.path.exists(path) and open(path, "rb").read() == data:
        return False
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "wb").write(data)
    changes.append(os.path.relpath(path, ROOT))
    return True


def save_image(url, path, width):
    """Download, resize to `width`, save as JPG. Skips the write if the result is identical."""
    im = Image.open(io.BytesIO(fetch(url, binary=True)))
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.convert("RGB").save(buf, "JPEG", quality=82, optimize=True, progressive=True)
    write_if_changed(path, buf.getvalue())
    return im.width, im.height


def text(s):
    """Steam text -> safe HTML text."""
    return html.escape(html.unescape(s or "").strip())


def game_info(cfg, settings):
    appid, slug = cfg["appid"], cfg["slug"]
    a = steam_app(appid)
    print(f"{a['name']} ({appid})")
    img_dir = os.path.join(DOCS, "img", slug)

    capsule = save_image(a["header_image"], os.path.join(img_dir, "capsule.jpg"), 920)
    shots = []
    for i, s in enumerate(a.get("screenshots", [])[: settings["screenshots"]], 1):
        save_image(s["path_full"], os.path.join(img_dir, f"{i}.jpg"), 1280)
        shots.append(f"{i}.jpg")

    # Remove screenshots Steam no longer has.
    keep = set(shots) | {"capsule.jpg"}
    for f in os.listdir(img_dir):
        if f.endswith(".jpg") and f not in keep:
            os.remove(os.path.join(img_dir, f))
            changes.append(f"deleted docs/img/{slug}/{f}")

    rd = a.get("release_date", {})
    coming = rd.get("coming_soon", False)
    price = (a.get("price_overview") or {}).get("final_formatted")
    if a.get("is_free"):
        price = "Free"
    platforms = [n for k, n in (("windows", "Windows"), ("mac", "macOS"), ("linux", "Linux"))
                 if a.get("platforms", {}).get(k)]
    cats = [c["description"] for c in a.get("categories", [])]
    players = [c for c in PLAYER_CATEGORIES if c in cats]

    return {
        "slug": slug,
        "name": text(a["name"]),
        "pitch": text(a.get("short_description")),
        "coming": coming,
        "release": text(rd.get("date")) or "TBA",
        "price": price or ("TBA" if coming else "Free"),
        "platforms": ", ".join(platforms) + " (Steam)" if platforms else "Steam",
        "genres": ", ".join(text(g["description"]) for g in a.get("genres", [])),
        "players": ", ".join(players),
        "developer": ", ".join(text(d) for d in a.get("developers", [])),
        "publisher": ", ".join(text(d) for d in a.get("publishers", [])),
        "videos": len(a.get("movies", [])),
        "appid": appid,
        "url": f"https://store.steampowered.com/app/{appid}/",
        "youtube": cfg.get("youtube", ""),
        "shots": shots,
        "capsule_size": capsule,
    }


def card(g, utm):
    """Home page card. The Steam button goes to Steam; anywhere else on the card opens the game page."""
    status = "Wishlist now" if g["coming"] else "Out now"
    button = "Wishlist on Steam" if g["coming"] else "Buy on Steam"
    return f"""    <article class="card">
      <div class="art"><img src="img/{g['slug']}/capsule.jpg" alt="" width="920" height="430" loading="lazy"></div>
      <div class="body">
        <div class="status">{status}</div>
        <h3><a class="stretch" href="{g['slug']}.html">{g['name']}</a></h3>
        <p>{g['pitch']}</p>
        <a class="btn" href="{g['url']}?utm_source={utm}">{button}</a>
      </div>
    </article>
"""


def press_item(g):
    return f"""    <article class="card">
      <div class="art"><img src="img/{g['slug']}/capsule.jpg" alt="" width="920" height="430" loading="lazy"></div>
      <div class="body">
        <h3><a class="stretch" href="{g['slug']}.html#facts">{g['name']}</a></h3>
        <p class="muted">Fact sheet, screenshots{", trailer" if g["youtube"] else ""} and capsule art</p>
      </div>
    </article>
"""


def game_page(g, utm, header, footer):
    status = "Wishlist now" if g["coming"] else "Out now"
    button = "Wishlist on Steam" if g["coming"] else "Buy on Steam"
    link = f'{g["url"]}?utm_source={utm.replace("_site", "_game")}'
    rows = [("Developer", g["developer"]), ("Publisher", g["publisher"]), ("Release", g["release"]), ("Price", g["price"]),
            ("Platforms", g["platforms"]), ("Genre", g["genres"]), ("Players", g["players"])]
    table = "".join(f"    <tr><td>{k}</td><td>{v}</td></tr>\n" for k, v in rows if v)
    table += f'    <tr><td>Steam</td><td><a href="{link}">{g["url"].replace("https://", "").rstrip("/")}</a></td></tr>\n'
    if g["youtube"]:
        table += f'    <tr><td>Trailer</td><td><a href="https://www.youtube.com/watch?v={g["youtube"]}">Watch on YouTube</a></td></tr>\n'
    elif g["videos"]:
        n = g["videos"]
        table += f'    <tr><td>Video</td><td><a href="{link}">{n} trailer{"s" if n > 1 else ""} on Steam</a></td></tr>\n'
    shots = "".join(
        f'    <a href="img/{g["slug"]}/{s}"><img src="img/{g["slug"]}/{s}" alt="{g["name"]} screenshot {i}" width="1280" height="720" loading="lazy"></a>\n'
        for i, s in enumerate(g["shots"], 1))
    video = ""
    if g["youtube"]:
        video = (f'  <div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{g["youtube"]}" '
                 f'title="{g["name"]} trailer" loading="lazy" allowfullscreen '
                 f'allow="encrypted-media; picture-in-picture"></iframe></div>\n')
    return f"""<!DOCTYPE html>
<!-- Generated by tools/build.py from Steam. Do not edit; change Steam or tools/games.json and rebuild. -->
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{g['name']} - Code Studio</title>
  <meta name="description" content="{g['pitch']}">
  <link rel="icon" type="image/png" href="img/favicon.png">
  <link rel="stylesheet" href="style.css">
</head>
<body>
{header}

<main class="wrap">
  <section class="game-head">
    <img src="img/{g['slug']}/capsule.jpg" alt="{g['name']}" width="920" height="430">
    <div>
      <div class="status">{status}</div>
      <h1>{g['name']}</h1>
      <p>{g['pitch']}</p>
      <a class="btn" href="{link}">{button}</a>
      <p class="join">Questions, bugs or ideas? <a href="https://steamcommunity.com/app/{g['appid']}/discussions/">{g['name']} discussion board</a></p>
    </div>
  </section>

{video}  <div class="shots">
{shots}  </div>

  <h2 id="facts">Fact Sheet</h2>
  <p class="muted">Free to use in coverage, reviews and videos. Need something else? Email <a href="mailto:contact@codestudiocreation.com">contact@codestudiocreation.com</a>.</p>
  <table class="facts">
{table}  </table>
  <p>Capsule art: <a href="img/{g['slug']}/capsule.jpg">header (920 × 430)</a>. Click any screenshot to enlarge.</p>
</main>

{footer}
<script src="lightbox.js"></script>
</body>
</html>
"""


def link_rows(g, utm):
    """Contact page: each game's store page."""
    store = g["url"].replace("https://", "").rstrip("/")
    return f'    <tr><td>{g["name"]} on Steam</td><td><a href="{g["url"]}?utm_source={utm}">{store}</a></td></tr>' + chr(10)


def discuss_item(g):
    """Contact page: each game's Steam discussion board."""
    return (f'    <li><a href="https://steamcommunity.com/app/{g["appid"]}/discussions/">'
            f'{g["name"]} discussion board</a></li>\n')


def site_chrome():
    """Header (with Games marked active) and footer, copied from index.html."""
    s = open(os.path.join(DOCS, "index.html"), encoding="utf-8").read()
    header = re.search(r'<header class="site">.*?</header>', s, re.S).group(0)
    footer = re.search(r'<footer class="site">.*?</footer>', s, re.S).group(0)
    return header, footer


def replace_block(path, name, content):
    s = open(path, encoding="utf-8").read()
    begin, end = f"<!-- STEAM:{name}:BEGIN -->", f"<!-- STEAM:{name}:END -->"
    pat = re.compile(re.escape(begin) + r".*?" + re.escape(end), re.S)
    if not pat.search(s):
        sys.exit(f"Markers {begin} / {end} not found in {path}")
    new = pat.sub(lambda m: f"{begin}\n{content}  {end}", s)
    write_if_changed(path, new)


def main():
    settings = json.load(open(CONFIG, encoding="utf-8"))
    games = [game_info(g, settings) for g in settings["games"]]
    utm = settings.get("utm", "codestudio_site")
    replace_block(os.path.join(DOCS, "index.html"), "GAMES", "".join(card(g, utm) for g in games))
    replace_block(os.path.join(DOCS, "press.html"), "PRESS",
                  '  <section class="games">\n' + "".join(press_item(g) for g in games) + "  </section>\n")
    replace_block(os.path.join(DOCS, "contact.html"), "LINKS", "".join(link_rows(g, utm) for g in games))
    replace_block(os.path.join(DOCS, "contact.html"), "DISCUSS", "".join(discuss_item(g) for g in games))
    header, footer = site_chrome()
    for g in games:
        write_if_changed(os.path.join(DOCS, f"{g['slug']}.html"), game_page(g, utm, header, footer))
    print()
    if changes:
        print("Changed:")
        for c in changes:
            print("  " + c)
    else:
        print("Already in sync with Steam. Nothing changed.")


if __name__ == "__main__":
    main()
