# templates

| Item | Value |
|---|---|
| Builds | `dist/templates/`, by `templates/build.py` (Pillow and PyYAML, pinned in `tools/requirements.txt`; no model call; decisions 49, 96, 100, 101 and 102) |
| Inputs | Committed files only: `dist/tokens.json` (the Prism and region mode), the crest slot (`kit.yaml` `crest_slot`), `dist/places/`, `art/render/solarpunk-cover-master.png` and `linkedin-cover-master.png`, `guide/public/fonts/` (Aileron, CC0; Atkinson Hyperlegible, OFL), `data/` and `research/color/state.yaml` |
| Channel kit | The square avatar, the LinkedIn cover and the statewide title and closing slides are Paul's calls (decisions 96, 100 and 101, and the alpha.5 and alpha.6 avatar rules). `square()`, `linkedin_cover()` and `slides()` run as main has them, graded by `tools/navy_point.py` |
| Look | The land of light (plan section 6): white or a region mist as ground, a glow or the seven glows as the band, white cards with a navy shadow at 16%, navy type, no pixel under navy |
| Regions | The rest of the kit in four variants: statewide and the three regions, from the region mode roles (decision 102). Region pieces carry the joint line from `data/architecture.yaml`, word for word |
| HTML | `email-signature.html` and `newsletter.html` are light only: `color-scheme: only light` and its metas, navy text, underlined Bluebird links, a navy focus outline and tap highlight |
| Labels | Outputs built on AI-made art keep its IPTC label and every input's credit in their XMP (decisions 8 and 46) |
| Guide rows | `kit.yaml` `templates`; `build.py` fails if a row and the built files disagree |

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EBF5FE","primaryTextColor":"#001970","primaryBorderColor":"#001970","lineColor":"#001970","textColor":"#001970"}}}%%
flowchart LR
  T["dist/tokens.json"] --> B["build.py"]
  K["kit.yaml"] --> B
  C["crest slot"] --> B
  P["dist/places/"] --> B
  M["art/render/ masters"] --> B
  D["data/"] --> B
  B --> O["dist/templates/"]
  B --> S["slots.json"]
  O --> G["brand.json downloads"]
```

| Command | Does |
|---|---|
| `python3 templates/build.py` | Writes every template; a file whose pixels, XMP and density are unchanged is left as it is |
| `python3 templates/build.py --check` | Rebuilds in memory and diffs with `dist/templates/`; 0 same, 1 differs, 3 no Pillow or PyYAML. Runs in the cloud: `gh workflow run cloud-test.yml --ref <branch> -f script=templates` |
| `python3 templates/build.py --self-test` | The floor clamp, the crest cutout, text fitting, the XMP merge, the joint line and the light-only HTML; in `tools/verify.sh` |
| `python3 templates/build.py fill event-poster --region fusion-canyon --set title="Demo night" --out poster.png` | One template with its text slots filled. Slots and their samples are in `dist/templates/slots.json` |
| `python3 templates/build.py cutout space-peak --out crest.png` | A crest cut from its ground at 300 ppi, for a print vendor |
| `python3 templates/qr.py --self-test` | The QR encoder (byte mode, versions 1 to 10, level M), standard library only |

| File | Size | Where it goes |
|---|---|---|
| `square-512.png` | 512 × 512 | Slack, LinkedIn and GitHub avatars: the crest at 124% wing bleed on white (Paul's call) |
| `linkedin-cover-1128x191.png` | 1128 × 191 | LinkedIn Page cover: the Solarpunk Frontier Flatirons, crest and wordmark (Paul's call) |
| `slide-title-1920x1080.png`, `slide-closing-1920x1080.png` | 1920 × 1080 | The statewide deck's title and closing (Paul's call) |
| `email-signature.html` | 600 px wide | The signature: replace NAME and ROLE, then copy the table into the mail client |
| `social-square-*.png` | 1080 × 1080 | Posts: crest, name, a white card for the title |
| `social-landscape-*.png` | 1200 × 630 | Link posts: the title beside the region's painting, or its crest |
| `social-story-*.png` | 1080 × 1920 | Stories, words clear of the app's controls |
| `event-cover-*.png` | 1600 × 800 | An event page's 2:1 cover |
| `event-poster-*.png` | 1800 × 2400 | Print 18 × 24 in at 100 ppi; a white tile for the QR code |
| `event-signage-*.png` | 2700 × 1800 | Print 36 × 24 in at 75 ppi |
| `event-table-card-*.png` | 1800 × 1200 | Print 6 × 4 in at 300 ppi, twice, for a tent card |
| `slide-section-*`, `slide-content-*.png` | 1920 × 1080 | Section and content slides for any deck tool |
| `slide-title-<region>-*`, `slide-closing-<region>-*.png` | 1920 × 1080 | A region deck's title and closing, with its crest and the joint line |
| `name-badge-*.png` | 1200 × 900 | Print 4 × 3 in at 300 ppi |
| `member-badge-*.png` | 900 × 900 | A 3 in round sticker or button at 300 ppi; a profile badge |
| `swag-sheet-2400x1600.png` | 2400 × 1600 | Merch print specs: garments, stickers, inks |
| `qr-style-1700x1000.png`, `qr-<site>.png` | sheet; 660 to 740 px | The QR style and one code per site |
| `newsletter.html`, `newsletter-crest-192.png` | 600 px wide | The Startupers email; images load from the guide's site |
| `slots.json` | JSON | Each file's text slots, crest slot and art box |

A `*` is the statewide file, or `-photon-mountain`, `-fusion-canyon` or `-space-peak` before the size. Region pieces show the painting of a real place in the region beside the words, never behind them. Space Peak shows its crest instead: its painting repaints Tava (Pikes Peak), which is never a backdrop (`art/direction/13-photography.md`).
