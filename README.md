# Code Studio website

Static site for codestudiocreation.com. Plain HTML and CSS: no PHP, no server code, no database.

## Deploy

Upload the **contents** of `site/` to the `CodeStudio` folder on the GoDaddy hosting account.
Nothing outside `site/` goes to the server.

## Pages

| File | Purpose |
|---|---|
| `index.html` | Mission line and games with Steam links |
| `about.html` | Mission and design principles, with test questions (send to people pitching ideas) |
| `press.html` | Press kit: fact sheets, assets |
| `creators.html` | Streamer policy and key requests |
| `contact.html` | Business email |
| `web.config` | IIS default document and security headers; HTTPS redirect ready to uncomment |

Items marked with the orange `todo` style still need real content.
Steam links carry `utm_source` tags so Steamworks shows which visits came from this site.
