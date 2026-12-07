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
  W1b --> W2["W2 renders · U20 to U25<br/>✅ U20 · 🔄 U21 · ⬜ 4"]
  A1 --> W2b["W2 alongside · U26 to U30<br/>✅ U26, U28 · 🔄 U29, U30 · ⬜ U27"]
  W2 --> P{{"Paul picks<br/>✅ master · ⬜ regions"}} --> B1(["⬜ beta.1"])
  W2b --> B1
  B1 --> U31["⬜ U31"] --> RC(["⬜ rc.1"]) --> R(["⬜ v5.0.0"])
  W2 --> RC
  W2 --> U32["⬜ U32"]
  A1 --> W3["W3 consumers · C1 to C7<br/>✅ C6, C7 · 🔄 C1 · ⬜ 4"]
  RC --> W3 --> R
  R --> W4["W4 · U40 to U42<br/>⬜ 3"]
```

## Metrics

| Metric | Now | Of | Source |
|---|---|---|---|
| Units done · doing · to do | 24 · 4 · 14 | 42 | `progress.md`, 2026-12-07 |
| FIBO calls, standing yes | 12 used | 120 | `progress.md` Spend (U20) |
| LTX calls, standing yes | none logged | 12 | same |
| Meshy credits | 0, not subscribed | 1,000 (Pro, $20, decision 74) | same |
| Rive Cadet | not subscribed | $17 a month, approved 2026-11-16 | same; plan section 3 |
| Billed in dollars | $0 | | same |
| Tags published | 5 (`alpha.2` to `alpha.6`) | | `gh release list`, 2026-12-07 |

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
| U21 | Region crests | 🔄 | [#169](https://github.com/Colorado-Startups/brand/pull/169), waits for Paul's A or B picks |
| U22 | Seals, favicons, channel kit, icons | ⬜ | |
| U23 | Region art | ⬜ | |
| U24 | 3D with Meshy | ⬜ | |
| U25 | Motion | ⬜ | |
| U26 | Templates | ✅ | [#159](https://github.com/Colorado-Startups/brand/pull/159) |
| U27 | Co-brand lockups | ⬜ | |
| U28 | Code, chart, map themes, mono | ✅ | [#104](https://github.com/Colorado-Startups/brand/pull/104) |
| U29 | Photography | 🔄 | [#161](https://github.com/Colorado-Startups/brand/pull/161) first pass; downloads wait for Paul |
| U30 | Guide sections, interactive pieces | 🔄 | waits for U22 |
| U31 | Asset library and kits | ⬜ | |
| U32 | Channel uploads | ⬜ | |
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
| | `alpha.7` | After the template credit fix (#162) | ⬜ next |
| B1 | `beta.1` | Paul's picks; symbols pass rasters; templates rebuilt | ⬜ |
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

## Regions

| | 🐉 Photon Mountain | 🐦‍🔥 Fusion Canyon | 🦅 Space Peak |
|---|---|---|---|
| Site | photonmountain.co | fusioncanyon.co | spacepeak.co |
| Live, 2026-11-28 | workers.dev only | no site | ✅ live |
| Where | Boulder, Golden, Denver corridor | Fort Collins | Southern Colorado |
| Meaning | The mountain of light | The place of fusion energy, the place of stars | The peak of flight, the gateway to space |
| Crest | White dragon | Phoenix | Griffin |
| Theme | The dragon and angels | Gnomes and halflings | Dwarves, flying machines, griffins |
| Slice | White and Aspen Gold | Red Rocks and Alpenglow | Bluebird and Columbine |
| Fill · ink | `#FFD100` · `#786101` | `#FF9B5A` · `#C3002F` | `#71BFFF` · `#6D47B8` |

## Open for Paul

| Question | Default | Status |
|---|---|---|
| Symbol finals, two rounds | Everything else continues | ✅ master crest picked (decision 88); ⬜ region crests (U21) |
| Black hair turns slate navy in a graded portrait | Paul sees one graded portrait first | ✅ settled by decision 98: a photo of a real person is never regraded |
| Six more: city paintings, the core line beside decision 46, "Southern Colorado" on spacepeak.co, Colorado Compute's kit, Git Crafter gaps, the city designs' pass | Plan section 14 | open |

| Paul's step | Before | If skipped |
|---|---|---|
| Subscribe to Meshy Pro, $20, one month | U24 | 3D waits |
| Subscribe to Rive Cadet, $17 a month | Rive part of U25 | Motion ships as LTX loops |
| Pick the region crest finals, A or B (#169) | U21 to U25 | `beta.1` waits |
| Approve the U29 photo downloads | U29 | Photos wait |
