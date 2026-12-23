# logo

| Item | Value |
|---|---|
| Holds | Notes on the logo. The files are in [`dist/logo/`](../dist/logo/) (decision 50) |
| Made by | FIBO 2.0 for the emblem, banner and icon (decision 37: no SVG marks, except the six L0-L5 vector ascent crest badges under decisions 131 and 143). The wordmark is the name set in Aileron (CC0) |
| Decided by | Decision 48 set the method and decision 50 chose the tiers. Decision 59 made the emblem a loud clan crest and added the banner, on Paul's call. Paul sees the winner and the two runners-up and may override it |
| Built by | `art/render/fibo_cards.py`, entries `crest`, `banner`, `logo` and `logo_export` |
| Rights | All logo tiers and the 2014 shield are CC0 1.0 (decisions 65 and 124), and the mark is never enforced ([`TRADEMARKS.md`](../TRADEMARKS.md)). AI-made files keep their IPTC provenance ([`art/LICENSES.md`](../art/LICENSES.md)) |
| Status | Built. Paul kept the winged crest on 2026-11-15 (decision 59) |

| Tier | Files | Use |
|---|---|---|
| 1 Wordmark | `wordmark-blue.png`: Aileron under the State red rule, transparent (white RGB behind zero alpha) | Primary lockup for decks, banners, sponsors, State and press pieces on light grounds |
| 2 Icon | `icon-512.png`, `icon-192.png`, `icon-512-tile.png`, `icon-192-tile.png`, `favicon.ico`, `favicon-tile.ico`, `apple-touch-icon.png`: flat navy winged shield mark on transparent (white RGB behind zero alpha) or white tile | Banners, light slides, favicons, app icons and tiny avatars |
| 3 Emblem | `emblem-512.png`, `emblem-1024.png`: the winged crest on transparent ground with white RGB behind zero alpha (for light pages and white square tiles) | Website cards, light-page overlays, and `dist/templates/square-512.png` source; social avatars (LinkedIn Page/Group, GitHub org, Slack) must use opaque light-ground `dist/templates/square-512.png` |
| 4 Banner (legacy) | `banner-960x1200.png`, `banner-480x600.png`: legacy ceremonial vertical banner on transparent ground | Kept for compatibility; use Solarpunk Frontier templates for covers and banners |
| 5 Ascent badges (vector SVG) | `logo/ascent/l0-trailhead.svg` through `l5-14er.svg`, copied byte-for-byte to `dist/crests/ascent/` | Six founder ascent tier crest badges (Decision 131 and Decision 143): zero text, zero private dollar amounts, navy `#001970` floor, light grounds only |

One file cannot serve every size, so each tier fits one range. The icon drops the text. Source: `dist/README.md`.
