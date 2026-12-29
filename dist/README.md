# dist

| Item | Value |
|---|---|
| Built by | `tools/` |
| Rebuilt | In every PR that changes a source |
| Guard | The drift check blocks a stale `dist/` (decision 21) |
| Pulled by | Consumers, at a release tag (decision 10) |
| Pictures | Graded with the navy point as the last step before encoding, and tested as shipped by `tools/check_ink.py --raster` (decision 82). Clips get the same grade in `tools/grade_clips.py`, tagged BT.709 and tested as BT.709 and BT.601 (decisions 99 and 93) |

## Guide data (`brand.json`)

Everything the [brand guide](https://colorado-startups.github.io/brand/) shows, one top-level key per line, with each image's sha256. The `downloads` list puts one file per line, so two PRs that add files do not conflict. Built by `tools/build_guide_data.py` (decision 47).

## Tokens (`tokens.css`, `tokens.json`)

The design tokens, built by `tools/build_guide_data.py` from `tokens/` (decisions 51, 68, 69 and 80). The Prism leads: seven hues in four steps on white, with navy the darkest color. Light only. Every role name, space, radius, line and size value is the website's v2; `tokens/role-map.md` gives each role's new value.

| File | Holds |
|---|---|
| `tokens.css` | `:root` custom properties with `color-scheme: only light`: `--co-*` State primaries, `--co-web-*` the State's web steps minus the one darker than navy (21, decision 56), `--cs-*` the Prism (28 steps, light and navy), `--c-*` roles and aliases, `--s-*`, `--r-*`, `--line-*`, `--size-*`, `--sh-*`, `--t-*` and the statewide region mode; then one `[data-region]` block per region |
| `tokens.json` | The same tokens in the Design Tokens format (DTCG 2025.10), with OKLCH, the role contrast records, the contrast matrix and the color-vision check in `$extensions` |

## Code theme, chart theme and map style (decision 94)

Built by `tools/build_themes.py`, which `tools/build_guide_data.py` runs, from `tokens/code_theme.yaml`, `tokens/chart_theme.yaml` and `data/map-style.yaml`. Every hex comes from the tokens, and nothing is darker than navy.

| File | Use |
|---|---|
| `code-theme/colorado-light.vscode.json` | Colorado Light for VS Code: white ground, navy text, the seven inks for syntax, light chrome. Every syntax color clears 4.5:1 on every ground it sits on. Load it from an extension's `contributes.themes` with `"uiTheme": "vs"` |
| `code-theme/colorado-light.shiki.json` | The same theme for Shiki, the highlighter the sites and the guide can use: `createHighlighter({ themes: [theme] })`, then `theme: "colorado-light"` |
| `chart-theme.json` | Seven series in fixed order: mark and ink alternate, and each has its own pattern, dash and marker. Neighbors stay 0.111 or more apart in normal vision, three color-vision deficiencies and grayscale. A pie or donut stops at 6 series. Chrome, status and a one-hue ramp as hex |
| `map-style.json` | A light basemap. Each region: its mist fill, its map mark as a line in a navy casing, and its own pattern, dash and label, so hue is never the only cue |

Set code in Atkinson Hyperlegible Mono (`tokens/type.yaml` `mono`), for example `"editor.fontFamily": "'Atkinson Hyperlegible Mono', ui-monospace, Menlo, monospace"`.

## Exports (decision 95)

Built from the same checked tokens by `tools/build_exports.py`, through `tools/build_guide_data.py`. Each carries the Prism and the 35 live roles; the deprecated night names and old aliases stay in `tokens.css`.

| File | Use |
|---|---|
| `tokens.tailwind.css` | Tailwind v4: `@import "tailwindcss";` then `@import` this file. Its `@theme` drops Tailwind's default palette, so `bg-bluebird-mist`, `text-navy` and `bg-region-fill` compile and black never does |
| `tailwind.preset.js` | Tailwind v3: `presets: [require("./tailwind.preset.js")]`. The same colors; `theme.colors` replaces the default palette |
| `figma/base.tokens.json` | Figma: import into a new collection named "Colorado Startups" (one mode) |
| `figma/statewide.tokens.json`, `photon-mountain`, `plasma-prairie`, `fluxon-ridge`, `therma-mesa`, `graviton-upland`, `neuron-basin`, `zeolite-plateau` | Figma: drop all eight into a second collection, "Region", for its eight modes. Each value aliases a base variable |
| `quality-tokens.css` | Bastion's Quality and Process pages: a repo's `quality/config.json` names it in `tokens_css`. Navy text on white; the page's strong fill is navy |

## Brand skill (`skill/`, decision 87)

The brand as a skill any AI session loads, built by `tools/build_skill.py` from `data/`, `brand.json` and `tokens.json`. Every hex in it is read from the tokens, and a color under navy is left out by name.

| File | Use |
|---|---|
| `skill/colorado-startups-brand/SKILL.md` | The skill. The plugin ships a byte copy in `plugin/skills/`, because a plugin loads nothing outside its own folder |
| `skill/CLAUDE-block.md` | The block a consumer repo pastes into its `AGENTS.md` (or `CLAUDE.md`): this repo is the source and wins, and the plugin's install line |

Install in a session: `/plugin marketplace add Colorado-Startups/brand`, then `/plugin install colorado-startups-brand@colorado-startups-brand`.

## Social cards (`social/`, 1280×640 JPEG)

Every card is AI-made (FIBO 2.0 for maintainers, Gemini Image Generation or Apache-2.0 `Qwen/Qwen-Image-Edit` for external contributors; decisions 37, 100, and 101) and shows only its name: no tagline (decision 46). Names sit on white open mist or the light 85% plate in navy (decision 82). The AI-made label and photo credit are in each card's IPTC metadata (decisions 8 and 46). Photo sources in `art/render/src/SOURCES.md`.

| Card | Image | Credit |
|---|---|---|
| `coloradostartups.org.jpg` | Boulder: the Flatirons above a sunlit sandstone, timber and solar-glass Colorado innovation campus with photonic energy arcs; open white mist behind the name (decisions 57, 100, and 101) | AI-made (`Gemini Image Generation (Google)`), no photo |
| `brand.jpg` | Golden: North and South Table Mountains above a terraced Colorado clean-energy and robotics campus in sandstone, timber and solar glass (decisions 100 and 101) | Photo by James St. John, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) ([source](https://commons.wikimedia.org/wiki/File:Lava_flows_capping_North_Table_Mountain_%26_South_Table_Mountain_(Denver_Formation,_Upper_Cretaceous;_Golden,_Colorado,_USA).jpg)), edited |
| `claudius.jpg` | Retired/archived (decision 142, transferred to `SoulCraft-Org/tekton`): Claudius, a gnome engineer and loyal companion, in the game style (decision 50) | AI-made, no photo |
| `link.jpg` | Linken, a cobalt-tunic elf scout hero on a sunlit Colorado foothills trail with golden aspens, in the game style (decision 141) | AI-made (`Gemini Image Generation (Google)`), no photo |
| `legallas.jpg` | Legallas, an elf ranger, in the game style | AI-made, no photo |
| `webseidon.jpg` | Webseidon, a harbor warden, in the game style | AI-made, no photo |
| `guildalf.jpg` | Guildalf, a mountain wizard, in the game style | AI-made, no photo |
| `assistwen.jpg` | Assistwen, a starlight elf steward holding a brass astrolabe and sealed scroll in a sunlit crystal observatory, in the game style | AI-made, no photo |
| `perkules.jpg` | Perkules, a mountain-forge vault champion holding credit tokens and a golden vault key in a sandstone hall, in the game style | AI-made, no photo |
| `calendriel.jpg` | Calendriel, a starlight calendar keeper holding a golden astrolabe and sundial beside a constellation mirror basin in golden Colorado aspens, in the game style | AI-made, no photo |
| `gameia.jpg` | Gameia (`ga-MAY-uh`), a primordial game-forge creator cradling a glowing holographic 3D polyhedron overlooking a sunlit Colorado mountain valley, in the game style | AI-made, no photo |
| `knowstor.jpg` | Knowstor, a blue-robed alpine wisdom sage of guides and startup resources holding a glowing golden lightning-halo staff overlooking a sunlit Colorado mountain valley, in the game style (decisions 141, 154, and 156; `resourzeus.jpg` kept as a byte-identical compatibility copy) | AI-made (`Gemini Image Generation (Google)`), no photo |
| `resourzeus.jpg` | Byte-identical compatibility copy of `knowstor.jpg` kept for pinned consumers referencing the legacy `resourzeus` slug (decisions 141, 154, and 156) | AI-made (`Gemini Image Generation (Google)`), no photo |
| `leaderbeard.jpg` | Leaderbeard, a braided red-beard mountain blacksmith and leaderboard keeper holding a golden trophy in a sunlit stone hall, in the game style (decisions 138 and 141) | AI-made (`Gemini Image Generation (Google)`), no photo |
| `photon-mountain.jpg` | Denver: the downtown skyline under the Front Range, behind a sunlit sandstone, timber and solar-glass innovation campus with an electric light rail | Photo by Rich Keen / DPRA for USFWS Mountain-Prairie, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) ([source](https://commons.wikimedia.org/wiki/File:Denver_Skyline_(15242286069).jpg)), edited |
| `fluxon-ridge.jpg` | Fluxon Ridge: Mesa Ridge and Austin Bluffs with electromagnetic fluxon launch rings, golden griffins, dwarves in brass gyrocopters and a ridge telescope (decision 153) | AI-made (FIBO 2.0, Bria), text-to-image |
| `plasma-prairie.jpg` | Plasma Prairie: Front Range shortgrass prairie near Fort Collins with a brass laser-fusion plasma pavilion, rising plasma phoenix, gnomes and halflings (decision 153) | AI-made (FIBO 2.0, Bria), text-to-image |
| `neuron-basin.jpg` | Neuron Basin: Denver Basin prairie at dawn with glowing glass bio-neural domes, grazing bison, a dawn unicorn and elf healers (decision 153) | AI-made (FIBO 2.0, Bria), text-to-image |
| `graviton-upland.jpg` | Graviton Upland: Cherry Creek Uplands southeast of Denver with horizontal-launch hangars, graviton lift rings, red sandstone outcrops, pegasi launching and Valkyries signaling with gold horns (decision 153) | AI-made (FIBO 2.0, Bria), text-to-image |
| `therma-mesa.jpg` | Therma Mesa: Durango and Florida Mesa with geothermal steam pools, solar arrays, sky brachiosaurs and gentle giants (decision 144, #295) | AI-made (FIBO 2.0, Bria), text-to-image |
| `zeolite-plateau.jpg` | Zeolite Plateau: Colorado Plateau and sunlit Grand Valley below Grand Mesa with crystalline zeolite atmospheric water-harvesting towers, desert solar arrays, golden solar falcons and sunward builders (decision 153) | AI-made (FIBO 2.0, Bria), text-to-image |
| `startup-credits.jpg` | Golden: North and South Table Mountains above a terraced Colorado clean-energy and robotics campus in sandstone, timber and solar glass | Photo by James St. John, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) ([source](https://commons.wikimedia.org/wiki/File:Lava_flows_capping_North_Table_Mountain_%26_South_Table_Mountain_(Denver_Formation,_Upper_Cretaceous;_Golden,_Colorado,_USA).jpg)), edited |

## Logo (`logo/`, decisions 50, 59 and 88)

Three tiers and the banner, built by `art/render/fibo_cards.py` (`crest`, `banner` and `icon`, then `logo_export_light`). The emblem, banner and icon are FIBO 2.0 edits of the 2014 shield, labelled AI-made in each PNG's XMP; the wordmark is type. Since decision 88 they sit on light grounds: each file's ground is transparent, so it sits on white or any mist, and app icons come on a white tile. The mark is never enforced (`TRADEMARKS.md`); the shield and every file drawn from it are CC0 1.0 (decisions 65 and 124).

| File | Tier | Use |
|---|---|---|
| `emblem-512.png`, `emblem-1024.png` | Emblem: the 2014 shield as a loud winged crest in royal-blue enamel and gold, navy outlines, a transparent ground with white RGB behind zero alpha, no text | Website cards and light overlays; platform avatars (LinkedIn Page/Group, GitHub org, Slack) use opaque `dist/templates/square-512.png` |
| `banner-960x1200.png`, `banner-480x600.png` | Banner: the crest on a royal-blue war banner, as a game faction flies its crest, on a transparent ground | Event roll-ups, covers and the guide |
| `wordmark-blue.png` (primary; `wordmark-white.png` kept for compatibility) | Wordmark: Aileron under the State red rule, transparent | Decks, banners, sponsor, State and press pieces on light grounds, any width |
| `favicon.ico` (16, 32, 48), `icon-192.png`, `icon-512.png` | Icon: the winged shield in navy `#001970` with a white C, on a transparent ground | Favicon, the web manifest, tiny avatars |
| `apple-touch-icon.png` (180), `icon-192-tile.png`, `icon-512-tile.png`, `favicon-tile.ico` (16, 32, 48) | Icon on a plain white tile, the mark 78% of the width | App icons and home screens. iOS fills a transparent touch icon with black, so it is always a tile |
| `claudius-icon-1024.png` | Retired/archived (decision 142, transferred to `SoulCraft-Org/tekton`): Claudius's icon on navy (decision 50) | Retained for compatibility; transferred to Tekton |

## Region crests (`crests/`, decisions 60, 89, 90, 107 and 144)

One creature crest per region, on a light ground. Each ships as `<region>-1024.png`, `<region>-512.png`, `<region>-seal-1024.png` and `<region>-seal-512.png`: 28 files. `crests/towns/` adds Boulder, Denver, Golden, Fort Collins and Colorado Springs at 1024 and 512 px: 10 files. All are CC0 1.0 (decisions 65, 124, 140 and 144).

| Region | Charge | Slice |
|---|---|---|
| Photon Mountain | White dragon | White and Aspen Gold |
| Plasma Prairie | Phoenix | Alpenglow |
| Fluxon Ridge | Griffin | Columbine |
| Therma Mesa | Sky brachiosaur | Meadow |
| Graviton Upland | Pegasus | Red Rocks |
| Neuron Basin | Dawn unicorn | Hanging Lake |
| Zeolite Plateau | Solar falcon (decision 144, #295) | Bluebird |

| Use | Rule |
|---|---|
| Region lockups, event cards and channel headers | 32 px and up |
| Small sizes, print and merch | The flat navy seal |
| Below 32 px | The seal or the logo's icon |
| Frame | The master crest's gold rim, wings and shield outline; no letters or project mark |

## Ascent crest badges (`crests/ascent/`, decisions 131 and 143)

Six standalone vector SVG crest badges representing the canonical `L0` to `L5` founder ascent tiers (`data/voice.yaml` `site_words.founder_levels`, `data/world.yaml` `ascent_badges`). Each is authored in `logo/ascent/` and copied byte-for-byte into `dist/crests/ascent/`, sharing the gold-rimmed beveled shield silhouette with progressive 0-to-5 feather wings. Public badges and hideable Honor Cards display tier crest only, never raw private dollar figures. Light grounds only, navy `#001970` floor, zero text, zero sun disc, CC0 1.0 (decisions 65 and 124).

| Tier | Name | File | Elevation | Prism hue | Wings | Motif |
|---|---|---|---|---|---|---|
| `L0` | Trailhead | `crests/ascent/l0-trailhead.svg` | `5,280 ft` | Meadow | `0` | Winding trail to stacked stone cairn and green foothill slope |
| `L1` | Foothills | `crests/ascent/l1-foothills.svg` | `7,500 ft` | Red Rocks | `1` | Tilted sandstone foothill slabs |
| `L2` | Basecamp | `crests/ascent/l2-basecamp.svg` | `9,800 ft` | Alpenglow | `2` | Alpine peaked tent with Aspen Gold beacon below ridge |
| `L3` | Timberline | `crests/ascent/l3-timberline.svg` | `11,500 ft` | Hanging Lake | `3` | High-country treeline spruces and glacier-teal basin |
| `L4` | Alpine | `crests/ascent/l4-alpine.svg` | `12,800 ft` | Bluebird | `4` | Snow-mantled alpine ridge under Bluebird compass star |
| `L5` | 14er | `crests/ascent/l5-14er.svg` | `14,440 ft` | Aspen Gold and Columbine | `5` | Snow-capped summit peak, prism light rays (no disc), Columbine crown star |

## Website art (`website/`, decisions 53, 57 and 58)

The website's art in the game look, text to image with FIBO 2.0 (`art/render/fibo_cards.py`, `hall` then `hall_export`), each labelled AI-made in its XMP. Sizes follow the website's finals (coloradostartups.org `art/concepts/finals.md`).

| File | What | Size |
|---|---|---|
| `communitas.png`, `communitas-small.png` | Guildalf (formerly Communitas), Keeper of the Doors: a mountain wizard in slate-grey hat, brown-grey cloak, and gold-trimmed royal-blue robes holding a glowing brass lantern staff (decision 141) | 960 × 1200; 320 × 320 |
| `resourcus.png`, `resourcus-small.png` | Resourcus: an elder gnome mapkeeper, white beard, tall brass hat with goggles, pine-green coat, compass and blank map | 960 × 1200; 320 × 320 |
| `publicus.png`, `publicus-small.png` | Publicus, Herald of Colorado Startups: a dwarf herald, copper braided beard, feathered red cap, ember tabard, blank broadsheet | 960 × 1200; 320 × 320 |
| `passage.jpg` | The 404 scene: a cog railway in a pink-granite passage ends at a blank wall | 1344 × 756 |
| `founders.jpg` | Founders build a glowing fusion core in a red sandstone workshop below red rock spires | 1344 × 756 |
| `guides.jpg` | Two founders plan a route on a picture map with no writing, in a study above Denver and the Front Range | 1344 × 756 |
| `stone.png` | A warm sandstone texture tile | 1024 × 1024 |

The keepers are Hero Agents powered by AI (`9` total in `data/world.yaml`, decisions 142 and 147): every surface that shows one also shows its disclosure line (`data/world.yaml` `keepers`).

## Templates (`templates/`, decisions 54, 96, 100, 101, 102 and 112)

Built by `templates/build.py` from committed files (`art/render/solarpunk-cover-master.png`, `art/render/linkedin-cover-master.png`, `dist/logo/`, `dist/places/`, `dist/regions/`, `dist/crests/`), with no model call. Every file is on a light ground with navy type and no pixel under navy. The square avatar, the LinkedIn cover and the statewide title and closing slides are Paul's calls (decisions 96, 100 and 101). The rest of the kit comes statewide and in the seven regions, from the region mode roles, each region with its crest and its painting from `dist/regions/`; a region with a site carries the joint line (decisions 102 and 112). The guide's Files section lists them from `templates/kit.yaml`; `templates/README.md` has every file, size and command.

| Files | Size | Where it goes |
|---|---|---|
| `square-512.png` | 512 × 512 | Slack workspace icon, LinkedIn Page logo, LinkedIn Group logo, GitHub org avatar (opaque `#FFFFFF` ground so uploaders never turn transparency black) |
| `linkedin-cover-1128x191.png` | 1128 × 191 | LinkedIn Page cover (Solarpunk Frontier Flatirons, safe-zone mark and wordmark) |
| `slide-title-1920x1080.png`, `slide-closing-1920x1080.png` | 1920 × 1080 | Light-only deck backgrounds with Solarpunk Frontier art |
| `email-signature.html` | 600 px wide | Mail client signature; replace NAME and ROLE. Light only: navy text, underlined Bluebird links |
| `social-square-*`, `social-landscape-*`, `social-story-*` | 1080 × 1080, 1200 × 630, 1080 × 1920 | Posts, link posts and stories |
| `event-cover-*`, `event-poster-*`, `event-signage-*`, `event-table-card-*` | 1600 × 800; print at 100, 75 and 300 ppi | Event pages, posters, signs and tent cards |
| `slide-section-*`, `slide-content-*`; `slide-title-<region>-*`, `slide-closing-<region>-*` | 1920 × 1080 | Deck backgrounds: section and content slides, and each region's title and closing |
| `name-badge-*`, `member-badge-*` | 4 × 3 in and 3 in round at 300 ppi | Badges, stickers and profile badges |
| `swag-sheet-2400x1600.png`, `qr-style-1700x1000.png`, `qr-<site>.png` | | Merch print specs; the QR style and one code per site |
| `newsletter.html`, `newsletter-crest-192.png` | 600 px wide | The Startupers email, light only |
| `slots.json` | | Every file's text slots, crest slot and art box |

## Lockups (`lockups/`, decision 97)

Built by `templates/lockups.py` from `logo/emblem-1024.png` and `logo/wordmark-blue.png`, with no model call. Every size is a number in x, the crest's drawn height, read from `data/architecture.yaml` (`lockups.sponsor`, `co-host` and `partner-logo`). Each file is drawn at x = 200 px on a clear ground and carries the ½x clear space as its margin. The partner slot is empty: a white plate, a dashed outline and the words "Sponsor logo" or "Partner logo". No partner's logo ships here.

| File | Size | What it is |
|---|---|---|
| `sponsor-presenting.png` | 1816 × 422 | Colorado Startups, the divider, "Presented by" and one ¾x by 2¼x box |
| `sponsor-presenting-stacked.png` | 1147 × 838 | The same, stacked on one center axis |
| `sponsor-supporting.png` | 1726 × 401 | "Supported by" and one 0.6x by 1.8x box |
| `sponsor-community.png` | 2866 × 400 | "With thanks to" and a group row of four ½x by 1½x boxes |
| `co-host.png` | 2266 × 425 | Two hosts as equals: a box x high and 4½x wide |
| `partner-lockup-rule-1920x1080.png` | 1920 × 1080 | The rule in one picture, for the guide: clear space, measures, order and every box |
| `slots.json` | | Every file's parts, logo boxes and plates, in pixels |

Fill a slot with the owner's file: `python3 templates/lockups.py fill sponsor-presenting --logo partner.png --out event.png`. The logo goes in as sent, scaled to fit its box. A file that ships a partner's logo needs that owner's permission and a third-party-logo row in `tools/check_ink_exempt.json` (decisions 75 and 98).

## Clips (`clips/`, decisions 61, 62, 93, 99, 119, 146, 153)

Muted ambient loops, LTX-2.5 image-to-video (decision 37): three of place paintings in `places/`, seven of region paintings in `regions/`, and eight of the crests. Each loop's last second dissolves into its first, so it repeats with no cut. WebM (VP9) first, MP4 (H.264) second, no audio, the AI-made label in each file's `comment` tag. Give a loop a pause control (`art/motion.md`). Built by `art/render/ltx_clips.py`, then every frame graded with the navy point and tested as shipped by `tools/grade_clips.py` (decisions 99 and 93). Every file is tagged BT.709, limited range, and every frame passes the raster test decoded as BT.709 and as BT.601, so no frame goes under navy in any player. `<clip>.json` beside each clip is its provenance record: source still, model, lane, prompt, seed, seam check, billing and the grade.

| File | Region and theme | Size | Length |
|---|---|---|---|
| `photonics.webm`, `photonics.mp4` | Photon Mountain, light: thin arcs of blue and gold light shimmer over Boulder's Flatirons (camera still) | 1280 × 640; 175 KB and 254 KB | 4.04 s, 97 frames at 24 fps |
| `fusion.webm`, `fusion.mp4` | Plasma Prairie, river light: ribbons of blue and gold light shimmer over Fort Collins' river (camera still) | 1280 × 640; 684 KB and 748 KB | 4.04 s, 97 frames at 24 fps |
| `space.webm`, `space.mp4` | Fluxon Ridge, sky light: thin arcs of gold and blue light shimmer over Colorado Springs' domes and dishes (camera still) | 1280 × 640; 359 KB and 478 KB | 4.04 s, 97 frames at 24 fps |

All three use Lightricks' Cinemagraph LoRA (decision 62), with the still pinned again at latent frames 8 and -1. The camera holds at 0.0 px in each (decision 119).

The seven region hero loops (decisions 146 and 153) animate each painting in `dist/regions/` with the same pinned Cinemagraph settings (`seed 12`, `strength 1.4`, latent pins `8,-1`, camera `0.0 px`). Use `dist/regions/<region>.jpg` as each loop's poster. Each is 1280 × 640, 4.04 s, 97 frames at 24 fps.

| File | Region and ambient motion | WebM, MP4 | Poster |
|---|---|---|---|
| `region-photon-mountain.webm`, `.mp4` | Photon Mountain: rainbow ribbon shimmers, mirror beams and lantern glow, meadow sways | 192 KB, 305 KB | `regions/photon-mountain.jpg` |
| `region-plasma-prairie.webm`, `.mp4` | Plasma Prairie: teal plasma containment arcs shimmer, river ripples, hearth fire glows, prairie grass sways (decision 153) | 181 KB, 286 KB | `regions/plasma-prairie.jpg` |
| `region-fluxon-ridge.webm`, `.mp4` | Fluxon Ridge: Bluebird and Columbine flux ribbons arc and shimmer, white-gold contrails glint, foreground pines stir (decision 153; no Pikes Peak / Tava) | 188 KB, 282 KB | `regions/fluxon-ridge.jpg` |
| `region-therma-mesa.webm`, `.mp4` | Therma Mesa: sunlit steam rises from hot-spring pools, pool and river water ripples | 187 KB, 287 KB | `regions/therma-mesa.jpg` |
| `region-zeolite-plateau.webm`, `.mp4` | Zeolite Plateau: sunlight glints across crystalline zeolite water-harvesting facets and solar arrays, river ripples, high wisps drift (decision 153) | 221 KB, 325 KB | `regions/zeolite-plateau.jpg` |
| `region-graviton-upland.webm`, `.mp4` | Graviton Upland: white-gold graviton lift rings and contrails shimmer, gold horns and roofs glint, upland grass ripples (decision 153) | 196 KB, 278 KB | `regions/graviton-upland.jpg` |
| `region-neuron-basin.webm`, `.mp4` | Neuron Basin: synaptic light filaments inside bio-neural domes pulse, teal horn spiral glints, prairie grass sways (decision 153) | 181 KB, 287 KB | `regions/neuron-basin.jpg` |

The crest loops (decisions 93 and 153) are square, on a white ground, with the shield and the camera still (`crest-plasma-prairie` uses `seed 19` with pins `8,-1`; all other crests use `seed 12`). Use each clip's frame-0 poster `dist/clips/crest-<id>-poster.jpg` (decision 121). Each is 768 × 768, 4.04 s, 97 frames at 24 fps.

| File | Crest and motion | WebM, MP4 | Poster |
|---|---|---|---|
| `crest-master.webm`, `.mp4` | Colorado Startups (`logo/emblem-1024.png`): a gleam slides along the gold rim, the snow glints | 104 KB, 93 KB | `crest-master-poster.jpg` |
| `crest-photon-mountain.webm`, `.mp4` | Photon Mountain, the white dragon: the rays behind it brighten, the wings sweep | 110 KB, 124 KB | `crest-photon-mountain-poster.jpg` |
| `crest-plasma-prairie.webm`, `.mp4` | Plasma Prairie, the phoenix: teal plasma sparks shimmer, the chest star glows, a gleam slides along the rim (decision 153) | 98 KB, 117 KB | `crest-plasma-prairie-poster.jpg` |
| `crest-fluxon-ridge.webm`, `.mp4` | Fluxon Ridge, the griffin: the orbital fluxon ring and white star shimmer, a gleam slides along the rim (decision 153) | 76 KB, 86 KB | `crest-fluxon-ridge-poster.jpg` |
| `crest-therma-mesa.webm`, `.mp4` | Therma Mesa, the brachiosaur: the cloud billows in place, a gleam slides along the rim | 76 KB, 91 KB | `crest-therma-mesa-poster.jpg` |
| `crest-graviton-upland.webm`, `.mp4` | Graviton Upland, the pegasus: the thin gold graviton arc shimmers, mane and tail stir, a gleam slides along the rim (decision 153) | 78 KB, 88 KB | `crest-graviton-upland-poster.jpg` |
| `crest-neuron-basin.webm`, `.mp4` | Neuron Basin, the unicorn: delicate teal synaptic filigree pulses, the golden horn glints, a gleam slides along the rim (decision 153) | 72 KB, 85 KB | `crest-neuron-basin-poster.jpg` |
| `crest-zeolite-plateau.webm`, `.mp4` | Zeolite Plateau, the solar falcon: the pale gold rays and crystal facets brighten and soften, a gleam slides along the rim (decision 153) | 114 KB, 111 KB | `crest-zeolite-plateau-poster.jpg` |

## Photos (`photos/`, decisions 104 and 108)

Real photographs of Colorado, graded with the navy point and credited in their IPTC metadata and in `photos/credits.json`; the rules and status are in `photos/README.md`. 11 ship, 11.1 MB in all. Show each credit line where the photo appears.

| File | Shot | Place | Credit | Licence | Pixels |
|---|---|---|---|---|---|
| `chautauqua-flatirons.jpg` | PM-01 | The Flatirons from Chautauqua Park's meadow, Boulder | Photo: "Chautauqua Park" by Akos Kokai, CC BY 2.0, via Flickr and Wikimedia Commons, edited ([source](https://commons.wikimedia.org/wiki/File:Chautauqua_Park_(9712391194).jpg)), cropped | [CC BY](https://creativecommons.org/licenses/by/2.0/) | 2400 × 831 |
| `mount-zion-m.jpg` | PM-04 | The M on Mount Zion, Golden | Photo: Nolabob, own work, Wikimedia Commons ([source](https://commons.wikimedia.org/wiki/File:Mount_Zion_near_Golden,_Colorado.jpg)) | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | 2400 × 1600 |
| `denver-from-orbit.jpg` | PM-08 | Denver and the Front Range, from orbit | Image: NASA Earth Observatory, from Landsat 7 and SRTM data ([source](https://commons.wikimedia.org/wiki/File:Denver_Skyline_(4801).jpg)) | [Public domain (US federal work)](https://www.nasa.gov/nasa-brand-center/images-and-media/) | 2400 × 1600 |
| `horsetooth-trail.jpg` | FC-07 | Horsetooth Mountain trail, Fort Collins | Photo: Jamesmartin111, own work, Wikimedia Commons ([source](https://commons.wikimedia.org/wiki/File:Horsetooth_mtn6.jpg)) | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | 2400 × 1834 |
| `cheyenne-mountain.jpg` | SP-01 | Cheyenne Mountain, Colorado Springs | Photo: Thomson200, own work, Wikimedia Commons ([source](https://commons.wikimedia.org/wiki/File:Cheyenne_Mountain_viewed_from_Colorado_Springs,_July_2016.jpg)), cropped | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | 2400 × 1000 |
| `usopc-training-center.jpg` | SP-04 | U.S. Olympic and Paralympic Training Center, Colorado Springs | Photo: Carol M. Highsmith, Library of Congress, Prints and Photographs Division ([source](https://commons.wikimedia.org/wiki/File:The_U.S._Olympic_Training_Center_in_Colorado_Springs,_Colorado_LCCN2015633979.jpg)), cropped | [Public domain](https://www.loc.gov/pictures/item/2015633979/) | 2400 × 1112 |
| `aspens-autumn.jpg` | SW-01 | Aspens in autumn, Colorado | Photo: Mshuang2, own work, Wikimedia Commons ([source](https://commons.wikimedia.org/wiki/File:Yellow_Aspen_trees_in_Fall.jpg)) | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | 2400 × 1800 |
| `colorado-columbine.jpg` | SW-02 | Colorado columbine, Great Sand Dunes | Photo: Patrick Myers, National Park Service, Great Sand Dunes National Park and Preserve ([source](https://commons.wikimedia.org/wiki/File:Colorado_Columbine_(43424374962).jpg)) | [Public domain (US federal work)](https://www.nps.gov/aboutus/disclaimer.htm) | 2400 × 1800 |
| `bighorn-sheep-medano.jpg` | SW-04 | Rocky Mountain bighorn sheep, Medano Pass | Photo: National Park Service, Great Sand Dunes National Park and Preserve ([source](https://commons.wikimedia.org/wiki/File:Bighorn_Sheep_(53647694548).jpg)) | [Public domain (US federal work)](https://www.nps.gov/aboutus/disclaimer.htm) | 2400 × 1843 |
| `golden-eagle-arsenal.jpg` | SW-05 | Golden eagle, Rocky Mountain Arsenal National Wildlife Refuge | Photo: Vic Schendel, U.S. Fish and Wildlife Service, Mountain-Prairie Region ([source](https://commons.wikimedia.org/wiki/File:Vic_Schendel-_Golden_eagle_(48804576076).jpg)) | [Public domain (US federal work)](https://www.usa.gov/government-works) | 2400 × 1464 |
| `great-sand-dunes-alpenglow.jpg` | SW-06 | Great Sand Dunes and the Sangre de Cristo Mountains | Photo: Patrick Myers, National Park Service, Great Sand Dunes National Park and Preserve ([source](https://commons.wikimedia.org/wiki/File:Alpenglow_on_Dunes_and_Sangre_de_Cristo_Mountains_(33885689791).jpg)) | [Public domain (US federal work)](https://www.nps.gov/aboutus/disclaimer.htm) | 2400 × 1250 |

## Places (`places/`, 1440×720 JPEG)

Each real Colorado landmark in welcoming daylight; Boulder and Golden lead the Solarpunk Frontier shift with Colorado first, technology second, and real-world strategy clarity on top (decisions 43 to 46, 100, and 101). Boulder and Golden (`1440×720`) are rendered in the architectural ink-and-wash Solarpunk Frontier style via `Gemini Image Generation (Google)` under contributor tooling (decision 101). Denver, Colorado Springs and Fort Collins follow in the same style on FIBO 2.0 (decision 110), with no creatures, castles or peoples (decision 105). No image carries text; the AI-made label and photo credit are in each file's IPTC metadata (decision 46).

| File | Place | Credit |
|---|---|---|
| `boulder.jpg` | Boulder (Photon Mountain): the Flatirons above a sunlit sandstone, timber and solar-glass Colorado innovation campus with photonic energy arcs | Photo by Jimbo Herndan, [public domain](https://commons.wikimedia.org/wiki/File:Flatirons_2007.jpg), edited |
| `golden.jpg` | Golden (Photon Mountain): North and South Table Mountains above a terraced Colorado clean-energy and robotics campus in sandstone, timber and solar glass | Photo by James St. John, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) ([source](https://commons.wikimedia.org/wiki/File:Lava_flows_capping_North_Table_Mountain_%26_South_Table_Mountain_(Denver_Formation,_Upper_Cretaceous;_Golden,_Colorado,_USA).jpg)), edited |
| `denver.jpg` | Denver (Photon Mountain): the downtown skyline under the Front Range, behind a sunlit sandstone, timber and solar-glass innovation campus with an electric light rail | Photo by Rich Keen / DPRA for USFWS Mountain-Prairie, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) ([source](https://commons.wikimedia.org/wiki/File:Denver_Skyline_(15242286069).jpg)), edited |
| `springs.jpg` | Colorado Springs (Fluxon Ridge): Cheyenne Mountain above a sandstone and solar-glass aerospace campus, with an observatory dome, satellite dishes and an electric glider | Photo by Thomson200, [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) ([source](https://commons.wikimedia.org/wiki/File:Cheyenne_Mountain_viewed_from_Colorado_Springs,_July_2016.jpg)), edited |
| `fortcollins.jpg` | Fort Collins (Plasma Prairie): Poudre Canyon's rock walls and pines above a riverside clean-energy research campus in sandstone, timber and solar glass | Photo by Charles Willgren, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) ([source](https://commons.wikimedia.org/wiki/File:Poudre_Canyon,_Greyrock_trail.jpg)), edited |

## Regions (`regions/`, 1440×720 JPEG, decision 91)

One hero painting per region: the real place first and largest, the region's creature second, its people small and at work on its craft (decision 106), in daylight on a light ground. Each is a FIBO 2.0 edit of a credited real photo, graded with the navy point, with no text on the image; the AI-made label, seed and credit ride in each file's XMP. Built by `art/render/region_art.py ship` from Paul's picks (`PICKS`); the other seeds are on the U23 pick sheet only.

| File | Region | Credit |
|---|---|---|
| `photon-mountain.jpg` | Photon Mountain: the Flatirons above Boulder, a white dragon of light, angels with a prism and mirrors | Photo by Arjun Gopalakrishna, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) ([source](https://commons.wikimedia.org/wiki/File:Boulder_Flatirons_Wiknic.png)), cropped and edited |
| `plasma-prairie.jpg` | Plasma Prairie: Front Range shortgrass prairie near Fort Collins with a brass laser-fusion plasma pavilion, rising plasma phoenix, gnomes tuning fusion coils and halflings tending sunlit prairie gardens (decision 153) | AI-made (FIBO 2.0, Bria), text-to-image |
| `fluxon-ridge.jpg` | Fluxon Ridge: Mesa Ridge and Austin Bluffs in Southern Colorado with electromagnetic fluxon launch rings, golden griffins, dwarves in brass gyrocopters and a ridge telescope (decision 153; no Pikes Peak / Tava) | AI-made (FIBO 2.0, Bria), text-to-image |
| `therma-mesa.jpg` | Therma Mesa: Durango and Florida Mesa with geothermal steam pools, solar arrays, sky brachiosaurs and gentle giants (decision 144, #295) | AI-made (FIBO 2.0, Bria), text-to-image |
| `zeolite-plateau.jpg` | Zeolite Plateau: Colorado Plateau and sunlit Grand Valley below Grand Mesa with crystalline zeolite atmospheric water-harvesting towers, desert solar arrays, golden solar falcons and sunward builders (decision 153) | AI-made (FIBO 2.0, Bria), text-to-image |
| `graviton-upland.jpg` | Graviton Upland: Cherry Creek Uplands southeast of Denver with horizontal-launch hangars, graviton lift rings, red sandstone outcrops, pegasi launching and Valkyries signaling with gold horns (decision 153) | AI-made (FIBO 2.0, Bria), text-to-image |
| `neuron-basin.jpg` | Neuron Basin: Denver Basin prairie at dawn with glowing glass bio-neural conservatories and synaptic domes, grazing bison, a dawn unicorn and elf healers tending glowing herb beds (decision 153) | AI-made (FIBO 2.0, Bria), text-to-image |

## Rive motion (`rive/`, decisions 117 and 121)

Twelve shipped scenes: 8 crests, 3 keepers and `hero-golden`. Each scene ships its `.riv`, provenance sidecar `.json` and first-frame `-poster.jpg`. Note (decision 141): `art/rive/keeper-communitas/` RML and `keeper-communitas-poster.jpg` are rebuilt for the Guildalf mountain wizard still; republishing `keeper-communitas.riv` awaits one `rive login` run.

| Files | Count | Holds |
|---|---:|---|
| `<scene>.riv` | 12 | The compiled Rive scene |
| `<scene>.json` | 12 | Artboard, state machine, ViewModel, source, hashes and frame-check results |
| `<scene>-poster.jpg` | 12 | The first frame over white, shown until the runtime draws |

## Icons (`icons/`, decision 90)

Twelve flat navy `#001970` icons, each at 256 and 64 px, with `icons.json` as the manifest.

| File set | Count | Use |
|---|---:|---|
| `<id>-256.png`, `<id>-64.png` | 24 | Events, places, registration, announcements, members, threads, launches, stages, jobs, partners, guides and ideas |
| `icons.json` | 1 | Meanings and file paths |

## Favicons (`favicons/`, decision 90)

Seven region folders, one per region.

| File | Use |
|---|---|
| `<region>/favicon.ico` | Browser tab icon |
| `<region>/apple-touch-icon.png` | Apple home screen |
| `<region>/icon-192.png`, `<region>/icon-512.png` | Web app manifest icons |

## Emoji (`emoji/`, decision 90)

Eight transparent 128 px Slack crest emoji PNGs plus `emoji.json`, built from `data/emoji.yaml`.

| File | Holds |
|---|---|
| `colorado-startups.png` and the seven `<region>.png` files | Slack custom emoji |
| `emoji.json` | Slack names, plain-emoji stand-ins and meanings |

## Channels (`channels/`, decision 90)

Channel avatars and the Luma cover, with `channels.json` as the manifest.

| File | Use |
|---|---|
| `<region>-avatar-512.png` | Seven region 512 px square avatars |
| `luma-cover-1400x400.png` | Luma calendar cover |
| `luma-sharing-1200x630.png` | Luma calendar social sharing preview, 1200 x 630, 1.91:1 |
| `channels.json` | Channel rules, file paths and sources |

## 3D crests (`3d/`, glTF binary, decision 92)

One model per symbol: the master crest and each region's creature, standing on a round plinth. Each is Meshy's image-to-3D model of a FIBO 2.0 statue (`art/render/statues.py`), remeshed to 30,000 triangles, its maps at most 1024 px, the base color map graded with the navy point. The AI-made label rides in `asset.extras.coloradoStartups`, beside Meshy's own asset fields. `tools/check_glb.py` checks that each loads, stays under 8 MB and shows no tone darker than navy. The guide draws them with `guide/public/turntable.js`.

| File | Model |
|---|---|
| `colorado-startups.glb` | The winged shield crest |
| `photon-mountain.glb` | The white dragon of light |
| `plasma-prairie.glb` | The plasma phoenix rising (decision 153) |
| `fluxon-ridge.glb` | The griffin rampant on flat Bluebird drum (decision 153) |
| `therma-mesa.glb` | The sky brachiosaur (`asset.extras` refreshed decision 153) |
| `graviton-upland.glb` | The pegasus rearing on smooth Red Rocks coral plinth (decision 153) |
| `neuron-basin.glb` | The dawn unicorn with pale-teal spiral horn (decision 153) |
| `zeolite-plateau.glb` | The solar falcon on crystalline zeolite plinth (decision 153) |
| `<symbol>-poster.jpg` | The graded statue the model was made from, 512 px, AI-made label in its XMP: the still a page shows while the model loads or where WebGL2 is missing |

## `scenes/`

Six original sunlit startup-comedy tableaux starring the 10 Colympus Hero Agents (Decision 148, `data/team-scenes.yaml`), rendered with FIBO 2.0 (`briaai/Fibo-2.0-dev`) on Lane 1 (`paul-co-startups/brand-fibo` ZeroGPU Space, `$0` billed). Each file is `1200 x 800` (3:2) progressive JPEG (quality 92), settled through `tools/navy_point.py`, verified by `tools/check_ink.py --raster --block`, and carries IPTC XMP AI-made provenance (`trainedAlgorithmicMedia`, `FIBO 2.0 (Bria), briaai/Fibo-2.0-dev`, seed, attribution ID, `Bria FIBO 2 Free plan`).

| File | Size | Cast |
| --- | --- | --- |
| `scenes/scene-incubator-standup.jpg` | `1200 x 800` (`331 KB`) | Guildalf, Gameia, Webseidon, Knowstor |
| `scenes/scene-demo-day-pitch.jpg` | `1200 x 800` (`254 KB`) | Linken, Perkules |
| `scenes/scene-whiteboard-algorithm.jpg` | `1200 x 800` (`296 KB`) | Knowstor, Leaderbeard, Legallas |
| `scenes/scene-pearl-street-vc-room.jpg` | `1200 x 800` (`316 KB`) | Assistwen, Legallas, Perkules |
| `scenes/scene-garage-server-crunch.jpg` | `1200 x 800` (`291 KB`) | Webseidon, Gameia, Calendriel |
| `scenes/scene-incubator-couch-group.jpg` | `1200 x 800` (`349 KB`) | All 10 Hero Agents |

## `karma-tiers/`

Five sunlit, hand-painted Colympus Karma Tier mascot portraits (Decision 149, `data/karma-tiers.yaml`), rendered with FIBO 2.0 (`briaai/Fibo-2.0-dev`) on Lane 1 (`paul-co-startups/brand-fibo` ZeroGPU Space, `$0` billed). Each file is `512 x 512` (1:1 medallion framing) progressive JPEG (quality 92), settled through `tools/navy_point.py`, verified by `tools/check_ink.py --raster --block`, and carries IPTC XMP AI-made provenance (`trainedAlgorithmicMedia`, `FIBO 2.0 (Bria), briaai/Fibo-2.0-dev`, seed, attribution ID, `Bria FIBO 2 Free plan`).

| File | Size | Tier & Prism hue |
| --- | --- | --- |
| `karma-tiers/karma-tier-titan.jpg` | `512 x 512` (`76 KB`) | Titan, Aspen Gold (`#FFD100`) |
| `karma-tiers/karma-tier-dwarf.jpg` | `512 x 512` (`81 KB`) | Dwarf, Bluebird (`#71BFFF`) |
| `karma-tiers/karma-tier-gnome.jpg` | `512 x 512` (`80 KB`) | Gnome, Meadow (`#75E07C`) |
| `karma-tiers/karma-tier-gremlin.jpg` | `512 x 512` (`59 KB`) | Gremlin, Alpenglow (`#FF9B5A`) |
| `karma-tiers/karma-tier-goblin.jpg` | `512 x 512` (`66 KB`) | Goblin, Red Rocks (`#FD7276`) |

## `avatars/`

Canonical custody of all 10 gold-octagon Hero Agent avatar portraits (8 transferred byte-for-byte from `Colorado-Startups/character-kit` under Decision 150, BR-1, `v5.13.0`, `$0` render spend, zero pixel edits; Assistwen redesigned as feminine starlight-elf Portrait B under Decision 151, graded through `tools/navy_point.py`, synced with `website#639`; Calendriel redesigned as luminous sunlit silver-blonde starlight high-elf Portrait A under Decision 155, graded through `tools/navy_point.py`, synced with `website#665`). `avatars/manifest.json` records each character's `id`, `name`, `engineRepo`, `publicUrl`, `githubRaw512Url`, `githubRaw1024Url`, `files`, exact byte counts, and SHA-256 checksums, matched by `dist/brand.json`. Assistwen's and Calendriel's 4 redesigned PNGs pass `tools/check_ink.py --raster --block` with `0` exemptions; the other 16 PNGs (8 Hero Agents) carry literal-path `frozen-character-avatar` exemptions pinned to Decision 150 in `tools/check_ink_exempt.json`.

| Hero Agent | `512 x 512` PNG | `1024 x 1024` Master PNG | Engine Repo |
| --- | --- | --- | --- |
| Assistwen | `avatars/assistwen-512.png` (`407,579` bytes) | `avatars/assistwen-1024.png` (`1,424,263` bytes) | `Colorado-Startups/assistwen` |
| Calendriel | `avatars/calendriel-512.png` (`463,829` bytes) | `avatars/calendriel-1024.png` (`1,586,314` bytes) | `Colorado-Startups/calendriel` |
| Gameia | `avatars/gameia-512.png` (`542,460` bytes) | `avatars/gameia-1024.png` (`1,830,044` bytes) | `Colorado-Startups/gameia` |
| Guildalf | `avatars/guildalf-512.png` (`472,634` bytes) | `avatars/guildalf-1024.png` (`1,458,085` bytes) | `Colorado-Startups/guildalf` |
| Leaderbeard | `avatars/leaderbeard-512.png` (`511,350` bytes) | `avatars/leaderbeard-1024.png` (`1,571,962` bytes) | `Colorado-Startups/leaderbeard` |
| Legallas | `avatars/legallas-512.png` (`469,255` bytes) | `avatars/legallas-1024.png` (`1,438,469` bytes) | `Colorado-Startups/legallas` |
| Linken | `avatars/linken-512.png` (`422,035` bytes) | `avatars/linken-1024.png` (`1,435,931` bytes) | `Colorado-Startups/linken` |
| Perkules | `avatars/perkules-512.png` (`455,393` bytes) | `avatars/perkules-1024.png` (`1,394,761` bytes) | `Colorado-Startups/perkules` |
| Knowstor | `avatars/knowstor-512.png` (`523,239` bytes; `resourzeus-512.png` kept as compat copy) | `avatars/knowstor-1024.png` (`1,612,159` bytes; `resourzeus-1024.png` kept as compat copy) | `Colorado-Startups/knowstor` |
| Webseidon | `avatars/webseidon-512.png` (`531,032` bytes) | `avatars/webseidon-1024.png` (`1,640,173` bytes) | `Colorado-Startups/webseidon` |
