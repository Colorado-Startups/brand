# Brand update: the land of light, one screen

Rev 4, approved by Paul on 2026-11-28; status on 2026-12-09. Full text: [`plan-r4.md`](brand-update/plan-r4.md), whose sections are the "plan section N" that `decisions.md` cites. Live status and the handoff: [`progress.md`](brand-update/progress.md). `decisions.md` wins where it differs from this plan.

**Core idea:** Colorado is the land of light; light makes color, so the brand has no black (decisions 68, 69, 77).

## Waves

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EBF5FE","primaryTextColor":"#001970","primaryBorderColor":"#001970","lineColor":"#001970","textColor":"#001970"}}}%%
flowchart LR
  W["✅ W0 to W2<br/>36 units"] --> B1(["✅ beta.1"])
  B1 --> F["✅ rc.1 fixes<br/>#223 · #225"] --> RC(["✅ rc.1"])
  RC --> SW["✅ audit sweep<br/>#239 to #244, #226, #249"] --> RC2(["✅ rc.2<br/>f30d325"]) --> RC3(["✅ rc.3<br/>e3a4d60"]) --> W3["W3 consumers<br/>✅ C6, C7 · ⬜ C1 to C5, C8 to C10 on rc.3"] --> R(["⬜ v5.0.0"])
  R --> W4["⬜ W4 · U40, U42 (U41 ✅)"]
```

## Metrics

| Metric | Now | Of | Source |
|---|---|---|---|
| Units done · doing · to do | 39 · 1 · 9 | 49 | `progress.md`, 2026-12-09 (`C1` doing; `U41` Done via `#256` `874c91b`; `C8` to `C10` in `rc.3` W3 backlog) |
| FIBO calls, December | 71 | 1,950 a month (decision 35) | `art/fibo-calls.yaml` |
| LTX calls | crest loops 8 of 12 (decision 93); place clips 9 of 10 (decision 119) | | `progress.md` Spend |
| Comfy Cloud credits | 4,175 after one 13-credit test render | stop at 210 (decision 120) | `usage-guard check comfy-cloud`, #222 |
| Meshy · Rive | 1,340 credits · 0 agent credits; both stay on (decision 118) | | `progress.md` Spend |
| Billed in dollars | $0 | | same |
| Tags published | 10: `alpha.2` to `alpha.7`, `beta.1`, `rc.1` (`ae89516`, 4 assets), `rc.2` (`f30d325`, 4 assets), `rc.3` (`e3a4d60`, 4 assets) | | `git tag -l 'v5.0.0-*'` |

## What is left

| Unit | What | Waits for | Where |
|---|---|---|---|
| C1 | space-peak, canary, live | Space Peak session (`Lane 3`, `space-peak#302` open) | board 5 |
| C2 to C5, C8 to C10 | photon-mountain, fusion-canyon, coloradostartups.org, coloradostartups-site, genome-basin, aero-plateau, therma-mesa on `rc.3` (`.github` `C6` already on `rc.3` via `.github#42` `a967a6f`) | `Lane 3` opened all 6 place PRs (`space-peak#302` in `C1`, `photon-mountain#140`, `fusion-canyon#43`, `genome-basin#10`, `aero-plateau#10`, `therma-mesa#10`); `C4` (`coloradostartups.org`) + `C5` open | board 5; `progress.md` Resume here |
| U40 · U42 | Quality feature tabs · final scan (`U41` Done via `#256` `874c91b`; `#91` closed; Figma `$0` Starter) | `v5.0.0` | #92 · #149 |
| Follow-up | Optional Therma Mesa art refresh: Durango and Florida Mesa geothermal painting | Deferred post-`v5.0.0` (`$0` lane, Paul `2026-12-09`) | #248 |

Every finished unit, PR and sha: `progress.md`. Needs and done-when per unit: plan section 12.

## Gates and tags

| Gate | Tag | Passes when | Status |
|---|---|---|---|
| A1 to A2 | `alpha.2` to `alpha.7` | Verify, contrast, rasters, rendered audit; builder and franchise gate | ✅ `984718f` to `0d7a0af` |
| B1 | `beta.1` | Paul's picks; symbols pass rasters; templates rebuilt | ✅ `cd5a0cc`; shipped without kits (#216) |
| RC | `rc.1`, `rc.2`, `rc.3` | Rasters pass; 3D loads; clips pass the frame check | ✅ rc.1: `ae89516`, 4 assets ([run 47983032730](https://github.com/Colorado-Startups/brand/actions/runs/47983032730)). rc.2: `f30d325`, signed tag `7ba9319` (`true valid`), 4 verified assets ([run 48444350716](https://github.com/Colorado-Startups/brand/actions/runs/48444350716)); audit sweep + 6-region lock (#249, decision 125). rc.3: `e3a4d60`, signed tag `2276154` (`true valid`), 4 verified assets ([run 48448924994](https://github.com/Colorado-Startups/brand/actions/runs/48448924994)); Decision 126 ranking + 3 region social cards (#250, #252) |
| R | `v5.0.0` | [`#257`](https://github.com/Colorado-Startups/brand/pull/257) (`Decision 127`) merged & every consumer green on `rc.3`; changelog lists "Consumers must" | ⬜ |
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

| | 🐉 Photon Mountain | 🐦‍🔥 Fusion Canyon | 🦅 Space Peak | 🦕 Therma Mesa | 🪽 Aero Plateau | 🦄 Genome Basin |
|---|---|---|---|---|---|---|
| Towns | Boulder, Golden, Arvada, Denver | Fort Collins, Loveland, Windsor | Colorado Springs, Manitou Springs | Durango, Pagosa Springs | Centennial, Watkins, Littleton, Lone Tree | Aurora |
| Geography | Flatirons | Poudre Canyon | Pikes Peak | Florida Mesa and the San Juan Basin | Colorado High Plains plateau | Denver Basin |
| Crest | White dragon | Phoenix | Griffin | Sky brachiosaur | Pegasus | Dawn unicorn |
| People | Angels | Gnomes and halflings | Dwarves | Gentle giants | Valkyries | Elf healers |
| Craft | Light | Fire and energy | Flight and stars | Geothermal energy, solar, space and AI | Wings and launch | Genomics, healing and growth |
| Hue | Aspen Gold | Alpenglow | Bluebird, Columbine | Meadow | Red Rocks | Hanging Lake |
| Fill · ink | `#FFD100` · `#786101` | `#FF9B5A` · `#9A4901` | `#71BFFF` · `#6D47B8` | `#75E07C` · `#03791F` | `#FD7276` · State Red `@Red` | `#14DFE0` · `#067272` |
| Site | photonmountain.co | fusioncanyon.co | spacepeak.co | thermamesa.co | aeroplateau.co | genomebasin.co |

Fusion Canyon's ink moves from Red Rocks to Alpenglow in U33, so Aero Plateau alone is red (decisions 106, 125).

## Done means: the asset matrix

✅ Complete for the master and all six regions: crest, hue, painting, templates, crest loop and 3D crest. ✅ Complete for all five cities: Solarpunk painting, photo and town band (decision 105). Each cell's unit: plan section 12 and `progress.md`.

## Open for Paul

| Item | Status |
|---|---|
| Meshy's training opt-out | Sent 2026-12-07 at Paul's "Yes, send it"; Meshy's confirmation pending (decision 118) |
| The core line beside decision 46, "Southern Colorado" on spacepeak.co, Colorado Compute's kit, Git Crafter gaps | Defaults in plan section 14; outside this finish |
