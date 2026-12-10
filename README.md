# Code Studio website

Static site for codestudiocreation.com. Plain HTML and CSS: no PHP, no server code, no database.

## Deploy

Hosted on **GitHub Pages** from the `docs/` folder on `main`. Pushing to `main` publishes the site.
`docs/CNAME` holds the custom domain; GitHub provides free HTTPS.
The domain is registered at GoDaddy; only the web DNS records point at GitHub.

## Pages

| File | Purpose |
|---|---|
| `index.html` | Mission line and game cards: button goes to Steam, rest of the card to the game page |
| `<slug>.html` | One page per game (generated): pitch, Steam button, trailer, screenshots, fact sheet |
| `about.html` | Mission and design principles (send to people pitching ideas) |
| `press.html` | Press kit: links to each game's fact sheet, studio facts |
| `creators.html` | Streamer policy and key requests |
| `contact.html` | Support (Steam group), press email, and "All our links" (game rows generated) |
| `CNAME` | Custom domain for GitHub Pages |

Items marked with the orange `todo` style still need real content.
Steam links carry `utm_source` tags so Steamworks shows which visits came from this site.

## Building from Steam

`python tools/build.py` pulls each game's pitch, release date, price, platforms, genres,
player modes, capsule and screenshots from its Steam store page, writes a page per game (`docs/<slug>.html`, header and footer copied from `index.html`),
and rewrites only the blocks between `<!-- STEAM:...:BEGIN/END -->` markers in `docs/index.html`, `docs/press.html` and `docs/contact.html`.
Edit the game list and order (left to right) in `tools/games.json`; `slug` is the page name and image folder. Add `"youtube": "<video id>"` to a game to embed its trailer on its game page (Steam doesn't expose YouTube links, so this is set by hand). Requires Pillow (`pip install pillow`).
Steam is the source of truth: change text or images on Steam, run the script, review, push.

## Logo

The site header logo (`docs/img/logo.png`, round CODE STUDIO logo) is not generated; `favicon.png` is the pixel-heart `mark-64.png` from make_emblems.py.
`python tools/make_emblems.py` generates the four emblem stamps (joystick, gamepad, pixel heart, dice) in every size to
`\\nas\CodeStudio\Company\Graphics\logo`, and copies the press-kit downloads to `docs/img/stamps/`.
Colors, text and layout are at the top of `make_logo.py` (shared drawing helpers). Lettering is Rockwell Bold converted to outlines.
