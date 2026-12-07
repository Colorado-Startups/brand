# templates

| Item | Value |
|---|---|
| Builds | `dist/templates/`, by `templates/build.py` (Pillow and PyYAML, pinned in `tools/requirements.txt`; about 15 s on the Mac, no model call; decisions 49 and 96) |
| Inputs | Committed files only: `dist/tokens.json` (the Prism and region mode), the crest slot (`kit.yaml` `crest_slot`), `dist/places/`, `guide/public/fonts/` (Aileron, CC0; Atkinson Hyperlegible, OFL), `data/` and `research/color/state.yaml` |
| Look | The land of light (plan section 6): white or a region mist as ground, a glow or the seven glows as the band, white cards with a navy shadow at 16%, navy type, no pixel under navy |
| Regions | Each template in four variants: statewide and the three regions, from the region mode roles. Region pieces carry the joint line from `data/architecture.yaml`, word for word |
| Labels | Outputs built on AI-made art keep its IPTC label and every input's credit in their XMP (decisions 8 and 46) |
| Guide rows | `kit.yaml` `templates`; `build.py` fails if a row and the built files disagree |

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EBF5FE","primaryTextColor":"#001970","primaryBorderColor":"#001970","lineColor":"#001970","textColor":"#001970"}}}%%
flowchart LR
  T["dist/tokens.json"] --> B["build.py"]
  K["kit.yaml"] --> B
  C["crest slot"] --> B
  P["dist/places/"] --> B
  D["data/"] --> B
  B --> O["dist/templates/"]
  B --> S["slots.json"]
  O --> G["brand.json downloads"]
```

| Command | Does |
|---|---|
| `python3 templates/build.py` | Writes every template; a file whose pixels, XMP and density are unchanged is left as it is |
| `python3 templates/build.py --check` | Rebuilds in memory and diffs with `dist/templates/`; 0 same, 1 differs, 3 no Pillow or PyYAML. Runs in the cloud: `gh workflow run cloud-test.yml --ref <branch> -f script=templates` |
| `python3 templates/build.py --self-test` | The floor clamp, the crest cutout, text fitting, the XMP merge and the joint line; in `tools/verify.sh` |
| `python3 templates/build.py fill event-poster --region fusion-canyon --set title="Demo night" --out poster.png` | One template with its text slots filled. Slots and their samples are in `dist/templates/slots.json` |
| `python3 templates/build.py cutout space-peak --out crest.png` | A crest cut from its ground at 300 ppi, for a print vendor |
| `python3 templates/qr.py --self-test` | The QR encoder (byte mode, versions 1 to 10, level M), standard library only |

| File | Size | Where it goes |
|---|---|---|
| `social-square-*.png` | 1080 × 1080 | Posts: crest, name, a white card for the title |
| `social-landscape-*.png` | 1200 × 630 | Link posts: the title beside the region's painting, or its crest |
| `social-story-*.png` | 1080 × 1920 | Stories, words clear of the app's controls |
| `event-cover-*.png` | 1600 × 800 | An event page's 2:1 cover |
| `event-poster-*.png` | 1800 × 2400 | Print 18 × 24 in at 100 ppi; a white tile for the QR code |
| `event-signage-*.png` | 2700 × 1800 | Print 36 × 24 in at 75 ppi |
| `event-table-card-*.png` | 1800 × 1200 | Print 6 × 4 in at 300 ppi, twice, for a tent card |
| `slide-title-*`, `slide-section-*`, `slide-content-*`, `slide-closing-*.png` | 1920 × 1080 | Deck backgrounds for any deck tool |
| `name-badge-*.png` | 1200 × 900 | Print 4 × 3 in at 300 ppi |
| `member-badge-*.png` | 900 × 900 | A 3 in round sticker or button at 300 ppi; a profile badge |
| `swag-sheet-2400x1600.png` | 2400 × 1600 | Merch print specs: garments, stickers, inks |
| `qr-style-1700x1000.png`, `qr-<site>.png` | sheet; 660 to 740 px | The QR style and one code per site |
| `newsletter.html`, `newsletter-crest-192.png` | 600 px wide | The Startupers email; images load from the guide's site |
| `slots.json` | JSON | Each file's text slots, crest slot and art box |
| `square-512.png`, `linkedin-cover-1128x191.png`, `email-signature.html` | as named | The channel kit as it stood. The two images are kept as U13 graded them, never rebuilt here; the signature is rebuilt. U22 redraws the kit |

A `*` is the statewide file, or `-photon-mountain`, `-fusion-canyon` or `-space-peak` before the size. Region pieces show the painting of a real place in the region beside the words, never behind them. Space Peak shows its crest instead: its painting repaints Tava (Pikes Peak), which is never a backdrop (`art/direction/13-photography.md`).
