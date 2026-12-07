# Code Studio website

Static site for codestudiocreation.com. Plain HTML and CSS: no PHP, no server code, no database.

## Deploy

Hosted on **GitHub Pages** from the `docs/` folder on `main`. Pushing to `main` publishes the site.
`docs/CNAME` holds the custom domain; GitHub provides free HTTPS.
The domain is registered at GoDaddy; only the web DNS records point at GitHub.

## Pages

| File | Purpose |
|---|---|
| `index.html` | Mission line and games with Steam links |
| `about.html` | Mission and design principles, with test questions (send to people pitching ideas) |
| `press.html` | Press kit: fact sheets, assets |
| `creators.html` | Streamer policy and key requests |
| `contact.html` | Business email |
| `CNAME` | Custom domain for GitHub Pages |

Items marked with the orange `todo` style still need real content.
Steam links carry `utm_source` tags so Steamworks shows which visits came from this site.

## Syncing with Steam

`python tools/sync_steam.py` pulls each game's pitch, release date, price, platforms, genres,
player modes, capsule and screenshots from its Steam store page and rewrites only the blocks
between `<!-- STEAM:...:BEGIN/END -->` markers in `docs/index.html` and `docs/press.html`.
Edit the game list and order in `tools/games.json`. Add `"youtube": "<video id>"` to a game to embed its trailer in the press kit (Steam doesn't expose YouTube links, so this is set by hand). Requires Pillow (`pip install pillow`).
Steam is the source of truth: change text or images on Steam, run the script, review, push.
