# Brand update: the land of light, one screen

Rev 4, approved by Paul on 2026-11-28; status on 2026-12-07. Full text: [`plan-r4.md`](brand-update/plan-r4.md), whose sections are the "plan section N" that `decisions.md` cites. Live status: [`progress.md`](brand-update/progress.md). `decisions.md` wins where it differs from this plan.

**Core idea:** Colorado is the land of light; light makes color, so the brand has no black (decisions 68, 69, 77).

## Waves

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EBF5FE","primaryTextColor":"#001970","primaryBorderColor":"#001970","lineColor":"#001970","textColor":"#001970"}}}%%
flowchart LR
  W0["W0 · U00 to U06<br/>✅ 7 of 7"] --> W1["W1 · U10 to U14<br/>✅ 7 of 7"]
  W1 --> A1(["✅ Gate A1"])
  W0 --> W1b["W1 alongside · U15a to U17<br/>✅ 5 of 5"] --> A2(["✅ alpha.2 to alpha.6"])
  W1b --> W2["W2 renders · U20 to U25, U21b, U34<br/>✅ U20 to U24, U21b, U34 · 🔄 U25"]
  A1 --> W2b["W2 alongside · U26 to U33<br/>✅ U26, U26b, U27 to U30, U33 · ⬜ U32"]
  W2 --> P{{"Paul's calls<br/>✅ master · ✅ regions A A A<br/>✅ no A/B: Claude picks"}} --> B1(["✅ beta.1"])
  W2b --> B1
  B1 --> U31["✅ U31"] --> RC(["⬜ rc.1"]) --> R(["⬜ v5.0.0"])
  W2 --> RC
  W2 --> U32["⬜ U32, ready"]
  A1 --> W3["W3 consumers · C1 to C7<br/>✅ C6, C7 · 🔄 C1 · ⬜ 4"]
  RC --> W3 --> R
  R --> W4["W4 · U40 to U42<br/>⬜ 3"]
```

## Metrics

| Metric | Now | Of | Source |
|---|---|---|---|
| Units done · doing · to do | 36 · 2 · 8 | 46 | `progress.md`, 2026-12-07; U21b, U33, U34 added (decision 106); U26b added (decision 111) |
| FIBO calls, standing yes | 82 used: U20 12, U21 15, U22 8 and U24 7; U21b 21, U34 7 and U23 12 of decision 105's 42 | 162: 120, plus 42 on 2026-12-07 (decision 105) | `progress.md` Spend; `art/fibo-calls.yaml` |
| LTX calls, standing yes | 8: seven loops and one retry (decision 93) | 12, covering the 7 crest loops (decision 105) | same |
| Meshy credits | 210 spent; balance 1,340 (decision 92) | 1,000 a month (Pro, $20, decision 74); stays on (decision 118) | same |
| Rive Cadet | active; 0 agent credits (decision 117) | $17 a month, approved 2026-11-16; stays on (decision 118) | same; plan section 3 |
| Billed in dollars | $0 | | same |
| Tags published | 6 (`alpha.2` to `alpha.7`); `beta.1` goes on this PR's merge | | `gh release list`, 2026-12-07 |

## Units

| Unit | What | Status | PR |
|---|---|---|---|
| U00 | Plan, log, decisions, backup | ✅ | [#53](https://github.com/Colorado-Startups/brand/pull/53) |
| U06 | Meshy and Rive records | ✅ | [compute#33](https://github.com/Colorado-Startups/compute/pull/33), [logins#88](https://github.com/paul-co-startups/logins/pull/88) |
| U01 | Navy floor lint | ✅ | [#56](https://github.com/Colorado-Startups/brand/pull/56) |
| U02 | Plumbing | ✅ | [#54](https://github.com/Colorado-Startups/brand/pull/54) |
| U03 | Quality baseline | ✅ | [#93](https://github.com/Colorado-Startups/brand/pull/93) |
| U04 | Issues, label recolors | ✅ | no PR |
| U05 | Project fields, views, cards | ✅ | no PR |
| U12 | Guide goes light | ✅ | [#57](https://github.com/Colorado-Startups/brand/pull/57) |
| U12b | Guide clears the rendered audit | ✅ | [#152](https://github.com/Colorado-Startups/brand/pull/152) |
| U10 | Prism tokens | ✅ | [#96](https://github.com/Colorado-Startups/brand/pull/96) |
| U11 | Tailwind, Figma, Quality exports | ✅ | [#102](https://github.com/Colorado-Startups/brand/pull/102) |
| U13 | Navy-point regrade | ✅ | [#99](https://github.com/Colorado-Startups/brand/pull/99) |
| U13b | Clips graded, raster checks in CI | ✅ | [#103](https://github.com/Colorado-Startups/brand/pull/103) |
| U14 | Rendered audit | ✅ | [#95](https://github.com/Colorado-Startups/brand/pull/95) |
| U15a | Strategy data | ✅ | [#59](https://github.com/Colorado-Startups/brand/pull/59) |
| U15b | Architecture and world data | ✅ | [#66](https://github.com/Colorado-Startups/brand/pull/66) |
| U15c | Voice and words data | ✅ | [#61](https://github.com/Colorado-Startups/brand/pull/61) |
| U16 | Art direction v6 | ✅ | [#97](https://github.com/Colorado-Startups/brand/pull/97) |
| U17 | Brand skill | ✅ | [#94](https://github.com/Colorado-Startups/brand/pull/94) |
| U20 | Master crest, banner, icon | ✅ | [#106](https://github.com/Colorado-Startups/brand/pull/106) |
| U21 | Region crests | ✅ | [#169](https://github.com/Colorado-Startups/brand/pull/169): Paul's A, A, A |
| U21b | Three new region crests | ✅ | [#184](https://github.com/Colorado-Startups/brand/pull/184) |
| U22 | Seals, favicons, channel kit, icons, town bands | ✅ | [#199](https://github.com/Colorado-Startups/brand/pull/199) |
| U23 | Region art, six paintings | ✅ | [#183](https://github.com/Colorado-Startups/brand/pull/183) |
| U24 | 3D with Meshy, seven crests | ✅ | [#203](https://github.com/Colorado-Startups/brand/pull/203) |
| U25 | Motion: crest loops, Rive states, place clips | 🔄 | [#204](https://github.com/Colorado-Startups/brand/pull/204), [#205](https://github.com/Colorado-Startups/brand/pull/205); place clips #207 |
| U26 | Templates | ✅ | [#159](https://github.com/Colorado-Startups/brand/pull/159) |
| U26b | Templates for the three new regions; rebuild for Alpenglow | ✅ | [#198](https://github.com/Colorado-Startups/brand/pull/198) |
| U27 | Co-brand lockups | ✅ | [#201](https://github.com/Colorado-Startups/brand/pull/201) |
| U28 | Code, chart, map themes, mono | ✅ | [#104](https://github.com/Colorado-Startups/brand/pull/104) |
| U29 | Photography | ✅ | [#161](https://github.com/Colorado-Startups/brand/pull/161), [#182](https://github.com/Colorado-Startups/brand/pull/182): 11 photos |
| U30 | Guide sections, interactive pieces | ✅ | [#195](https://github.com/Colorado-Startups/brand/pull/195) |
| U31 | Asset library and kits | ✅ | [#194](https://github.com/Colorado-Startups/brand/pull/194) |
| U32 | Channel uploads | ⬜ | ready: U22 shipped |
| U33 | New regions: data and tokens | ✅ | [#181](https://github.com/Colorado-Startups/brand/pull/181) |
| U34 | City paintings: Solarpunk pass for Denver, Colorado Springs, Fort Collins | ✅ | [#180](https://github.com/Colorado-Startups/brand/pull/180) |
| C1 | space-peak, canary, live | 🔄 | Space Peak session |
| C2 | photon-mountain | ⬜ | |
| C3 | fusion-canyon | ⬜ | |
| C4 | coloradostartups.org | ⬜ | |
| C5 | coloradostartups-site | ⬜ | |
| C6 | `.github` profile | ✅ | [.github#22](https://github.com/Colorado-Startups/.github/pull/22) |
| C7 | startup-credits | ✅ | [startup-credits#18](https://github.com/Colorado-Startups/startup-credits/pull/18) |
| U40 | Quality feature tabs | ⬜ | |
| U41 | Claude desktop, artifact, Figma, Canva | ⬜ | |
| U42 | Final scan and report | ⬜ | |

Every merged PR and sha: [`progress.md`](brand-update/progress.md). Needs and done-when per unit: plan section 12.

## Gates and tags

| Gate | Tag | Passes when | Status |
|---|---|---|---|
| G0 | | Lint self-test, baseline counts, issues and cards | ✅ |
| A1 | `alpha.1` | Verify, contrast matrix, rasters and rendered audit green | ✅ `b20eae5`, [run 47871273107](https://github.com/Colorado-Startups/brand/actions/runs/47871273107): 0 site findings of 561 colors; 70 (68 text, 2 raster) at `8aaefce`; never tagged |
| A2 | `alpha.2` | Builder and franchise gate pass; every figure sourced | ✅ `984718f` |
| | `alpha.3` to `alpha.6` | Pre-releases between gates | ✅ `3bb9717`, `dc85e48`, `2882b4d`, `29caca3` |
| | `alpha.7` | After the template credit fix (#162) | ✅ `0d7a0af` |
| B1 | `beta.1` | Paul's picks; symbols pass rasters; templates rebuilt | ✅ gate met: decisions 88, 105, 111; 90 and #208; 112. Tag on this PR's merge |
| RC | `rc.1` | Rasters pass; 3D loads; clips pass the frame check | ⬜ |
| R | `v5.0.0` | Every consumer green on `rc.1`; changelog lists "Consumers must" | ⬜ |
| Done | | Plan section 15 | ⬜ |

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

Six regions, each "Industry" + "Type of Geography" (decision 105). One Prism hue per region map (decision 106).

| | 🐉 Photon Mountain | 🐦‍🔥 Fusion Canyon | 🦅 Space Peak | 🦕 Outdoor Mesa | 🪽 Aerospace Ridge | 🦄 Bioscience Basin |
|---|---|---|---|---|---|---|
| Towns | Boulder, Golden, Arvada, Denver | Fort Collins | Colorado Springs, Manitou Springs | Grand Junction, Fruita, Palisade | Centennial, Littleton, Lone Tree | Aurora |
| Geography | Flatirons | Poudre Canyon | Pikes Peak | Grand Mesa | Dakota Hogback | Denver Basin |
| Crest | White dragon | Phoenix | Griffin | Sky Brachiosaur | Pegasus | Dawn unicorn |
| People | Angels | Gnomes and halflings | Dwarves | Gentle giants | Valkyries | Elf healers |
| Craft | Light | Fire and energy | Flight and stars | Trails and the open land | Wings and launch | Healing and growth |
| Hue | Aspen Gold | Alpenglow | Bluebird, Columbine | Meadow | Red Rocks | Hanging Lake |
| Fill · ink | `#FFD100` · `#786101` | `#FF9B5A` · `#9A4901` | `#71BFFF` · `#6D47B8` | `#75E07C` · `#03791F` | `#FD7276` · State Red `@Red` | `#14DFE0` · `#067272` |
| Site | photonmountain.co | fusioncanyon.co | spacepeak.co | none yet | none yet | none yet |

Fusion Canyon's ink moves from Red Rocks to Alpenglow in U33, so Aerospace Ridge alone is red (decision 106).

## Done means: the asset matrix

✅ shipped · 🔄 in work · ⬜ to do (decision 105).

| | Crest | Hue | Painting | Templates | Crest loop | 3D crest | Unit |
|---|---|---|---|---|---|---|---|
| Colorado Startups | ✅ | ✅ | ✅ Golden master | ✅ | ✅ | ✅ | U20, U25, U24 |
| 🐉 Photon Mountain | ✅ A | ✅ | ✅ | ✅ | ✅ | ✅ | U21, U23 |
| 🐦‍🔥 Fusion Canyon | ✅ A | ✅ Alpenglow | ✅ | ✅ rebuilt | ✅ | ✅ | U21, U33, U23, U26b |
| 🦅 Space Peak | ✅ A | ✅ | ✅ | ✅ | ✅ | ✅ | U21, U23 |
| 🦕 Outdoor Mesa | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | U21b, U33, U23, U26b |
| 🪽 Aerospace Ridge | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | same |
| 🦄 Bioscience Basin | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | same |

| City | Painting | Photo | Town band | Unit |
|---|---|---|---|---|
| Boulder | ✅ Solarpunk | ✅ Chautauqua Flatirons | ✅ | U29, U22 |
| Golden | ✅ Solarpunk | ✅ Mount Zion M | ✅ | U29, U22 |
| Denver | ✅ Solarpunk | ✅ from orbit | ✅ | U34, U29, U22 |
| Colorado Springs | ✅ Solarpunk | ✅ Cheyenne Mountain, Olympic center | ✅ | U34, U29, U22 |
| Fort Collins | ✅ Solarpunk | ✅ Horsetooth trail | ✅ | U34, U29, U22 |

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EBF5FE","primaryTextColor":"#001970","primaryBorderColor":"#001970","lineColor":"#001970","textColor":"#001970"}}}%%
flowchart LR
  P["✅ Paul's calls<br/>decision 105"] --> D["U33 data, tokens"]
  P --> X["U21 export A A A"]
  P --> C["U34 city Solarpunk"]
  P --> F["U29 photos"]
  D --> N["U21b 3 new crests"]
  X --> R["U23 6 region paintings"]
  N --> R
  N --> T["U26b templates, new regions"]
  R --> L["U25 7 crest loops"]
  N --> M["U24 7 3D crests<br/>after Meshy"]
  L --> B(["beta.1"])
  M --> B
  C --> B
  F --> B
  T --> B
```

## Open for Paul

| Question | Status |
|---|---|
| Symbol finals | ✅ master (decision 88); ✅ regions A, A, A (decision 105) |
| Pick sheets | ✅ none: Claude picks one version and ships it (decision 111) |
| City paintings and their pass | ✅ all five Solarpunk (decision 105) |
| Black hair in a graded portrait | ✅ decision 98: a real person's photo is never regraded |
| The core line beside decision 46, "Southern Colorado" on spacepeak.co, Colorado Compute's kit, Git Crafter gaps | Defaults in plan section 14; outside this finish |

| Paul's step | Before | If skipped |
|---|---|---|
| ✅ Meshy Pro, $20 a month: active 2026-12-07; stays on (decision 118) | U24 | Shipped (decision 92) |
| ✅ Rive Cadet, $17 a month: active 2026-12-07; stays on (decision 118) | Rive part of U25 | Shipped (decision 117) |
| Meshy's training opt-out: sent 2026-12-07 at Paul's "Yes, send it"; Meshy's confirmation pending | Nothing waits | Decision 118 |
