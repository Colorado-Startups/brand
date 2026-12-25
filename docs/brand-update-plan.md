# Brand update: the land of light, one screen

Rev 4, approved by Paul on 2026-11-28; status on 2026-12-24. Full text: [`plan-r4.md`](brand-update/plan-r4.md), whose sections are the "plan section N" that `decisions.md` cites. Live status and the handoff: [`progress.md`](brand-update/progress.md). `decisions.md` wins where it differs from this plan.

**Core idea:** Colorado is the land of light; light makes color, so the brand has no black (decisions 68, 69, 77).

## Waves

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EBF5FE","primaryTextColor":"#001970","primaryBorderColor":"#001970","lineColor":"#001970","textColor":"#001970"}}}%%
flowchart LR
  W["✅ W0 to W2<br/>36 units"] --> B1(["✅ beta.1"])
  B1 --> F["✅ rc.1 fixes<br/>#223 · #225"] --> RC(["✅ rc.1"])
  RC --> SW["✅ audit sweep<br/>#239 to #244, #226, #249"] --> RC2(["✅ rc.2<br/>f30d325"]) --> RC3(["✅ rc.3 + D127..129<br/>e3a4d60 · 54ed853"]) --> W3["✅ 6 Places + C6/C7 + U41<br/>C5 · U40 (#314 · 49/49) · #317 · #320 · #321"] --> R(["✅ v5.10.0<br/>D145..147 · #327..#334"])
  R --> W4["✅ C4 (#467 · #474 · #487 · #501)<br/>Wave 1+2 Hero Agents · Post-plan: #308"]
```

## Metrics

| Metric | Now | Of | Source |
|---|---|---|---|
| Units done · doing · to do | 49 · 0 · 0 | 49 | `progress.md`, 2026-12-24; all 49 units Done (`U40` `#314`, `#317`, `#320`, `#321`, `#327`, `#331`, `#334` merged) |
| FIBO calls, December | 88 | 1,950 a month (decision 35) | `art/fibo-calls.yaml` |
| LTX calls | crest loops 9 of 12 (decisions 93, 144); place clips 9 of 10 (decision 119); region hero loops 7 of 7 (decision 146) | | `progress.md` Spend |
| Comfy Cloud credits | Signed out (`usage-guard check comfy-cloud` exit `2`; `0` used in `#331`) | stop at 210 (decision 120) | `usage-guard check comfy-cloud`, #222 |
| Meshy · Rive | 750 credits (600 monthly + 150 permanent) · 0 agent credits; both stay on (decision 118) | | `progress.md` Spend |
| Billed in dollars | $0 | | same |
| Tags published | 25 (`v5.0.0-alpha.2` through signed immutable `v5.10.0` at `dfb2244`, tag `3c276c50`; `v5.11.0` pending tag push) | | `git tag -l 'v5.*'` |

## What is left

| Unit | What | Waits for | Where |
|---|---|---|---|
| Open follow-ups | Pillow `CVE-2026-137940` upgrade tracker (`#308`, dismissed `not_used`; `#295`, `#326`, and Board `#5` 7-region video loops closed in `#327` and `#331`) | upstream Pillow fix | #308 |

Every finished unit, PR and sha: `progress.md`. Needs and done-when per unit: plan section 12.

## Gates and tags

| Gate | Tag | Passes when | Status |
|---|---|---|---|
| A1 to A2 | `alpha.2` to `alpha.7` | Verify, contrast, rasters, rendered audit; builder and franchise gate | ✅ `984718f` to `0d7a0af` |
| B1 | `beta.1` | Paul's picks; symbols pass rasters; templates rebuilt | ✅ `cd5a0cc`; shipped without kits (#216) |
| RC | `rc.1`, `rc.2`, `rc.3` | Rasters pass; 3D loads; clips pass the frame check | ✅ rc.1: `ae89516`, 4 assets ([run 47983032730](https://github.com/Colorado-Startups/brand/actions/runs/47983032730)). rc.2: `f30d325`, signed tag `7ba9319` (`true valid`), 4 verified assets ([run 48444350716](https://github.com/Colorado-Startups/brand/actions/runs/48444350716)); audit sweep + 6-region lock (#249, decision 125). rc.3: `e3a4d60`, signed tag `2276154` (`true valid`), 4 verified assets ([run 48448924994](https://github.com/Colorado-Startups/brand/actions/runs/48448924994)); Decision 126 ranking + 3 region social cards (#250, #252) |
| R | `v5.0.0` | Gate R cleared (Decisions 127 to 129 merged `#257`..`#260`; all 6 place repos + `C6` + `C7` live); `CHANGELOG.md` lists `Consumers must` | ✅ Released on signed `v5.0.0` tag |
| Done | | Plan section 15 | `v5.10.0` released (`#334` `dfb2244`, SSH-signed tag `3c276c50`, Decision 147 Hero Agents rename, `$0` billed / `0` render calls, published `2026-12-24T17:15:44Z`; `dist/brand.json` SHA-256 `aa0dec0fe7972fcd926b1c41bd700466b9e25ddca1a8f093bbf73cd5868bf744`; 4 immutable assets `brand-kit.zip`, `organizer-kit.zip`, `press-kit.zip`, `SHA256SUMS`). `website#501` (`67aeda2e`) pins `brand.lock.json` (`175` files) to `v5.10.0`; Wave 1 (`Boards #43, #48, #49`; `colympus#37` and `colympus-app#45` pin `v5.10.0`, `character-kit#108` rename), Wave 2 (`7/7` regional repos: `photon-mountain#165`, `fusion-canyon#59`, `space-peak#319`, `genome-basin#21`, `aero-plateau#22`, `therma-caldera#25`, `helios-mesa#6`), Wave 3 (`8` Data & MCP boards), Wave 4A (`8` boards), and Wave 4B (`15` boards: `webseidon#84`, `webseidon-app#51`, `guildalf#79`, `guildalf-app#42`, `perkules#32`, `perkules-app#28`, `guild#23`, `calendriel#52`, `calendriel-app#38`, `leaderbeard-app#32/#33`, `resourzeus#36`, `resourzeus-app#20`, `gameia#21`, `gameia-app#13`, `gameia-local#7`) are complete (`46/46` Hero Agents org boards `Done`, `website-private#1045` `30afd51f`, `$0` billed). Builds on `v5.9.0` (`#331` `56dcfdb`, `#332` `57f9556`, signed tag `6662b12e`, Decision 146; `449` `dist/` files, `444` downloads, `18` MP4/WebM loops including `7/7` region hero loops; `website#487` `4797b585`) |

## Paul's calls

| # | Call (2026-11-28) |
|---|---|
| 67 | Space Peak means "The peak of flight, the gateway to space." |
| 68 | The Prism palette on State anchors, refined |
| 69 | Light only: no dark mode |
| 70 | Prompts name their references; no trademarked word ships; echo names stay |
| 71 | City designs stay as they are; the work is the regions |
| 72 | The creature crest replaces each region site's mark |
| 73 | Images come only from FIBO 2.0, LTX-V 2.5, Meshy (3D) and Rive (animation) |
| 74 | Meshy Pro for one month, $20 |
| 75 | A partner's logo is shown as sent, even when black |
| 76 | "Built jointly by Colorado Startups and Colorado Compute." |
| 77 | Core wording researched and picked by Claude: "Where light breaks into color." |
| 78 | Meshy and Rive are recorded in the compute and logins repos; the overlay is untouched |
| 98 | Photos of real people and outside logos are kept as they are |
| 105 | (2026-12-07) Six regions; crest finals A, A, A; all five cities Solarpunk; the photos and renders approved |

## Regions

Seven regions, each "Industry" + "Type of Geography" (decisions 105, 140, and 144). One Prism hue per region map (decision 106; Space Peak moved to Columbine and Helios Mesa took Bluebird in decision 140).

| | 🐉 Photon Mountain | 🐦‍🔥 Fusion Canyon | 🦅 Space Peak | 🦕 Therma Caldera | 🪽 Aero Plateau | 🦄 Genome Basin | 🏜️ Helios Mesa |
|---|---|---|---|---|---|---|---|
| Towns | Boulder, Golden, Arvada, Denver | Fort Collins, Loveland, Windsor | Colorado Springs, Manitou Springs | Durango, Bayfield, Ignacio | Centennial, Watkins, Littleton, Lone Tree | Aurora | Grand Junction, Fruita, Palisade |
| Geography | Flatirons | Poudre Canyon | Pikes Peak | San Juan Calderas, Florida Mesa, and the San Juan Basin | Colorado High Plains plateau | Denver Basin | Grand Mesa and the Grand Valley |
| Crest | White dragon | Phoenix | Griffin | Sky brachiosaur | Pegasus | Dawn unicorn | Solar falcon (`#321`, `#327`, decisions 144 and 145) |
| People | Angels | Gnomes and halflings | Dwarves | Gentle giants | Valkyries | Elf healers | Sunward builders |
| Craft | Light | Fire and energy | Flight and stars | Geothermal energy, solar, space and AI | Wings and launch | Genomics, healing and growth | Solar energy, thermal networks, clean tech and Western Slope startups |
| Hue | Aspen Gold | Alpenglow | Columbine | Meadow | Red Rocks | Hanging Lake | Bluebird |
| Fill · ink | `#FFD100` · `#786101` | `#FF9B5A` · `#9A4901` | `#B296FF` · `#6D47B8` | `#75E07C` · `#03791F` | `#FD7276` · State Red `@Red` | `#14DFE0` · `#067272` | `#71BFFF` · `#0568A4` |
| Site | photonmountain.co | fusioncanyon.co | spacepeak.co | thermacaldera.co | aeroplateau.co | genomebasin.co | heliosmesa.co |

Fusion Canyon's ink moves from Red Rocks to Alpenglow in U33, so Aero Plateau alone is red (decisions 106, 125).

## Done means: the asset matrix

✅ Complete for the master and all seven regions: crest, hue, painting, templates, Rive scene, crest loop, and 3D crest (`#321` and `#327`, decisions 144 and 145; `8/8` GLBs including `helios-mesa.glb`). ✅ Complete for all five cities: Solarpunk painting, photo and town band (decision 105). Each cell's unit: plan section 12 and `progress.md`.

## Open for Paul

| Item | Status |
|---|---|
| Meshy's training opt-out | Sent 2026-12-07 at Paul's "Yes, send it"; Meshy's confirmation pending (decision 118) |
| The core line beside decision 46, "Southern Colorado" on spacepeak.co, Colorado Compute's kit, Git Crafter gaps | Defaults in plan section 14; outside this finish |
