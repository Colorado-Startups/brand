# Brand update: progress

Plan: [`../brand-update-plan.md`](../brand-update-plan.md); full text in [`plan-r4.md`](plan-r4.md). Only the orchestrator writes this index, after merges. Each unit's evidence: [`units/`](units/).

```mermaid
%%{init: {"theme":"base","themeVariables":{"pie1":"#75E07C","pie2":"#FFD100","pie3":"#71BFFF","pieStrokeColor":"#001970","pieOuterStrokeColor":"#001970","pieTitleTextColor":"#001970","pieSectionTextColor":"#001970","pieLegendTextColor":"#001970"}}}%%
pie showData title 49 units on 2026-12-09
  "✅ Done" : 39
  "🔄 Doing" : 1
  "⬜ To do" : 9
```

## Resume here: the handoff

State on 2026-12-09: `v5.0.0-rc.3` is out at `e3a4d60` (`2276154` `true valid`, [release run 48448924994](https://github.com/Colorado-Startups/brand/actions/runs/48448924994)), with 4 assets verified and Decision 126 region ranking, Durango voice update, and 3 missing region repo social cards (`#250`, `#252`), building on `v5.0.0-rc.2` (`f30d325`, `7ba9319` `true valid`, [release run 48444350716](https://github.com/Colorado-Startups/brand/actions/runs/48444350716), Luma `#226`/`#245`/`#251`, audit sweep `#239` to `#244`, 6-region lock `#249`). Also landed: 2026 strategy `state_of` pillar proofs (`#253` at `c4054a3`), editable Slides/Canva/Express templates wired in `#templates` (`#256` at `874c91b`, closing `#151`; `#254` & `#91` closed, Figma confirmed `$0` Starter, [`units/U41.md`](units/U41.md)), and `.github` `C6` pinned to `rc.3` (`.github#42` at `a967a6f`). Next: [`#257`](https://github.com/Colorado-Startups/brand/pull/257) (`Decision 127` geo boundary) + `C1` to `C5` and `C8` to `C10` on `rc.3` (6 place PRs open under `Lane 3`).

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EBF5FE","primaryTextColor":"#001970","primaryBorderColor":"#001970","lineColor":"#001970","textColor":"#001970"}}}%%
flowchart LR
  A(["✅ rc.1<br/>4 assets"]) --> S["✅ audit sweep<br/>#239 to #244, #226, #249"] --> R2(["✅ rc.2<br/>f30d325 · 4 assets"]) --> R3(["✅ rc.3<br/>e3a4d60 · Dec 126"]) --> B["#257 Geo + C1..C5, C8..C10<br/>pin rc.3"] --> C["every consumer<br/>green on rc.3"] --> D(["v5.0.0"]) --> E["U40 · U42 (#149 · #92)<br/>#248 deferred $0"]
```

| Step | Do | Check |
|---|---|---|
| 1 | Read `CLAUDE.md`, `decisions.md`, your row in `governance/folders.md`, then this page | |
| 2 | Start C2 to C5 (`photon-mountain`, `fusion-canyon`, `coloradostartups.org`, `coloradostartups-site`) and C8 to C10 (`genome-basin`, `aero-plateau`, `therma-mesa`), each pinned to `rc.3` (`.github` `C6` is already on `rc.3` via `.github#42` `a967a6f`; `Lane 3` opened all 6 place PRs). Each takes the release by steps 7 and 8 of `governance/releases/02-release-steps.md`, and acts on every "Consumers must" line in `CHANGELOG.md` | board 5; each consumer's CI |
| 3 | Deferred / post-`v5.0.0` follow-up: [#248](https://github.com/Colorado-Startups/brand/issues/248) (optional Therma Mesa art refresh, deferred post-`v5.0.0` on `$0` lane per Paul `2026-12-09`) and `#91` (closed per decision 123) are not `rc.3`/`v5.0.0` gates; [`#257`](https://github.com/Colorado-Startups/brand/pull/257) (`Decision 127`) merges before `#150` `v5.0.0` | `gh issue list --label bug`; `gh pr list --state open` |
| 4 | Gate R: every consumer green on `rc.3`. Then the `v5.0.0` PR, its changelog listing every "Consumers must" line, and the signed tag on its merge, as for `rc.3` | `gh release view v5.0.0 --json assets`: 4 assets |
| 5 | Renders, if any: own ZeroGPU Spaces first, then Comfy Cloud open weights while `usage-guard check comfy-cloud` prints its go line (decision 120), then Modal, then Bria hosted | balances before and after |

Backup: `main` at `96a1a82`, one commit past `v4.5.0`; `backup-dist-sha256.txt` holds each `dist/` file's sha256.

## ✅ Done: 39

| Unit, PR, sha | | |
|---|---|---|
| U00 [#53](https://github.com/Colorado-Startups/brand/pull/53) `1fc11a7` | U06 compute [#33](https://github.com/Colorado-Startups/compute/pull/33) `7536dd4`, logins [#88](https://github.com/paul-co-startups/logins/pull/88) `f29a6b9`, issue compute#34 | U01 [#56](https://github.com/Colorado-Startups/brand/pull/56) `080d455`; blocking mode turns on per folder once clean |
| U02 [#54](https://github.com/Colorado-Startups/brand/pull/54) `508308a` | U03 [#93](https://github.com/Colorado-Startups/brand/pull/93) `c2b5f40` | U04 no PR: 43 issues, label backup brand#58 |
| U05 no PR: [`units/U05.md`](units/U05.md); four Chrome settings set 2026-11-28 | U12 [#57](https://github.com/Colorado-Startups/brand/pull/57) `c679b37` | U10 [#96](https://github.com/Colorado-Startups/brand/pull/96) `5e9cb35` |
| U11 [#102](https://github.com/Colorado-Startups/brand/pull/102) `f281f1a` | U13 [#99](https://github.com/Colorado-Startups/brand/pull/99) `d7ea22d` | U13b [#103](https://github.com/Colorado-Startups/brand/pull/103) `bba6289`; BT.709: brand#107 |
| U14 [#95](https://github.com/Colorado-Startups/brand/pull/95) `01d6ff2` | U15a [#59](https://github.com/Colorado-Startups/brand/pull/59) `c4d60ae` | U15b [#66](https://github.com/Colorado-Startups/brand/pull/66) `a08b487` |
| U15c [#61](https://github.com/Colorado-Startups/brand/pull/61) `6ddc05a` | U16 [#97](https://github.com/Colorado-Startups/brand/pull/97) `d62cf44` | U17 [#94](https://github.com/Colorado-Startups/brand/pull/94) `cb21f2d` |
| U20 [#106](https://github.com/Colorado-Startups/brand/pull/106) `ca4d577` | U28 [#104](https://github.com/Colorado-Startups/brand/pull/104) `c9d4990` | C7 startup-credits [#18](https://github.com/Colorado-Startups/startup-credits/pull/18) `314c8ee` |
| U12b [#152](https://github.com/Colorado-Startups/brand/pull/152) `493bc28`: [`units/U12b.md`](units/U12b.md) | U26 [#110](https://github.com/Colorado-Startups/brand/pull/110) `984718f`, [#111](https://github.com/Colorado-Startups/brand/pull/111) `3bb9717`, [#113](https://github.com/Colorado-Startups/brand/pull/113) `0393d52`, [#115](https://github.com/Colorado-Startups/brand/pull/115) `f3d897b`, [#159](https://github.com/Colorado-Startups/brand/pull/159) `151bf5e`: [`units/U26.md`](units/U26.md) | C6 .github [#22](https://github.com/Colorado-Startups/.github/pull/22) `91e7a7b`, [#42](https://github.com/Colorado-Startups/.github/pull/42) `a967a6f` (`rc.3`) |
| U21 [#169](https://github.com/Colorado-Startups/brand/pull/169) `e5e0355`: Paul's A, A, A | U21b [#184](https://github.com/Colorado-Startups/brand/pull/184) `d247b3e`: three new crests | U29 [#161](https://github.com/Colorado-Startups/brand/pull/161), [#182](https://github.com/Colorado-Startups/brand/pull/182) `517447a`: 11 photos |
| U33 [#181](https://github.com/Colorado-Startups/brand/pull/181) `5229386`: six regions in data and tokens | U34 [#180](https://github.com/Colorado-Startups/brand/pull/180) `b21b951`: three Solarpunk cities | U22 [#199](https://github.com/Colorado-Startups/brand/pull/199) `9ede114`: seals, icons, favicons, channel kit, town bands (decision 90) |
| U23 [#183](https://github.com/Colorado-Startups/brand/pull/183) `5bc98fc`: six region paintings (decision 91) | U24 [#203](https://github.com/Colorado-Startups/brand/pull/203) `298ed2c`: seven 3D crests (decision 92) | U26b [#198](https://github.com/Colorado-Startups/brand/pull/198) `193c8f9`: templates in six regions (decision 112) |
| U27 [#201](https://github.com/Colorado-Startups/brand/pull/201) `1e3bc9e`: partner and sponsor lockups (decision 97) | U30 [#195](https://github.com/Colorado-Startups/brand/pull/195) `ec8a4b7`: guide sections and slots (decision 115) | U31 [#194](https://github.com/Colorado-Startups/brand/pull/194) `b6f0af7`: three kits on every release (decision 116) |
| U25 [#204](https://github.com/Colorado-Startups/brand/pull/204) `34fe4e8`, [#205](https://github.com/Colorado-Startups/brand/pull/205) `10d9cdd`, [#212](https://github.com/Colorado-Startups/brand/pull/212) `1585c30`, [#218](https://github.com/Colorado-Startups/brand/pull/218) `b1ccf9e`: crest loops, Rive states, three place clips (decisions 93, 117, 119) | U32 no PR: [`units/U32.md`](units/U32.md); crest and covers on GitHub, Slack and Luma, 2026-12-07 (`#226` Luma preview `#245` / `#251`) | U41 [#256](https://github.com/Colorado-Startups/brand/pull/256) `874c91b`: 5 editable templates live in `#templates` (`#151`, `#254`, `#91` closed; Figma `$0` Starter; [`units/U41.md`](units/U41.md)) |

## 🔄 Doing: 1

| Unit | Merged / State | Next |
|---|---|---|
| C1 | Space Peak session (`Lane 3`, `space-peak#302` open) | `space-peak` on `v5.0.0-rc.3` |

## ⬜ To do: 9

| Waits for | Units |
|---|---|
| Nothing: next up (`rc.3`) | C2, C3, C4, C5, C8, C9, C10 |
| `v5.0.0` | U40 (`#92`), U42 (`#149`) |

## Tags

| `v5.0.0-` | Commit | Note |
|---|---|---|
| `alpha.1` | never tagged | Gate A1 failed at `8aaefce`, 70 (68 text, 2 raster); passed at `b20eae5`, [run 47871273107](https://github.com/Colorado-Startups/brand/actions/runs/47871273107), 0 site findings. Changes shipped in `alpha.2` |
| `alpha.2` | `984718f` | Paul's crest finals (U20, decision 88), the white-ground avatar (decision 96) |
| `alpha.3` | `3bb9717` | Solarpunk Frontier Boulder and Golden art, LinkedIn cover, light slides, guide updates (decision 100) |
| `alpha.4` | `dc85e48` | Architectural Solarpunk Frontier cover master (decision 101) |
| `alpha.5` | `2882b4d` | White RGB behind transparent pixels in `dist/logo/`; social avatars use `square-512.png` |
| `alpha.6` | `29caca3` | Option B avatar; brand#68, brand#69, brand#105 fixed |
| `alpha.7` | `0d7a0af` | U12b, U26, U29 first pass; gate A1 passed; Denver credit fixed |
| `beta.1` | `cd5a0cc` | Gate B1: Paul's picks (decisions 88, 105, 111); symbols pass rasters (decision 90, #208); templates rebuilt (decision 112). No kits: immutable releases refused them (#216) |
| `rc.1` | `ae89516` | Gate RC: rasters pass; 3D loads; clips pass the frame check (decisions 119 and 121). The first release `release.yml` publishes, with three kits and `SHA256SUMS` (decision 122) |
| `rc.2` | `f30d325` | Tag object `7ba9319` (`true valid`); [run 48444350716](https://github.com/Colorado-Startups/brand/actions/runs/48444350716) published 4 assets (`shasum -a 256 -c` OK). Audit sweep (#239 to #244), Luma sharing preview (#245, #226), and 6-region lock with live `.co` domains (#249, decision 125) |
| `rc.3` | `e3a4d60` | Tag object `2276154` (`true valid`); [run 48448924994](https://github.com/Colorado-Startups/brand/actions/runs/48448924994) published 4 assets. Decision 126 region activity ranking, Durango voice fix, and 3 missing region repo social cards (#250, #252). Followed by `state_of` 2026 strategy proof refresh (#253 at `c4054a3`) |

## Decision numbers

| Decisions | Units |
|---|---|
| 79 to 88 | U01, U10, U12, U13, U15a, U15b, U15c, U16, U17, U20 |
| 94, 95, 96, 99, 102, 103, 104 | U28, U11, U26, U13b, U26, U12b, U29 |
| 98 · 100, 101 | Paul's portrait and outside-logo call · Solarpunk Frontier art |
| 89, 107, 108, 109, 110 | U21, U21b, U29, U33, U34 |
| 111 | Paul: no A/B testing; U26b added |
| 90, 91, 92, 93, 97 · 112 to 117 | U22, U23, U24, U25, U27 · U26b, fix sweep, CI gates, U30, U31, U25 Rive |
| 118 | Paul: memberships that are a good deal stay; Meshy opt-out sent; one board per repo |
| 119 · 120 | U25 place clips (#207) · Comfy Cloud lane 2 |
| 121 · 122 · 123 · 124 · 125 · 126 | #225 (rc.1 media) · #223 (release on a signed tag push) · #233 (Hall history) · #236 (2014 shield -> CC0 1.0) · #247 (6-region rename) · #250/#252 (region ranking + 3 social cards); 127 in flight ([#257](https://github.com/Colorado-Startups/brand/pull/257)) |

## Spend

$0 billed on every lane. Each batch's before and after: its PR and `units/` file.

| Lane | Now | Cap | Source |
|---|---|---|---|
| FIBO calls (Bria Free plan count) | `2026-11` 148; `2026-12` 71 | 1,950 a month (decision 35) | `art/fibo-calls.yaml` |
| LTX calls | Crest loops 8 of 12; place clips 9 of 10 | Standing yeses (decisions 93, 119) | #204, #218 |
| Hugging Face ZeroGPU | 34.2 of 40 min on 2026-12-07; credit $2.00 | 35-minute stop, recharge off (`art/LICENSES.md`) | huggingface.co billing, read in Chrome |
| Comfy Cloud | 4,175 credits | Stop at 210 (decision 120) | `usage-guard check comfy-cloud`, #222 |
| Meshy Pro | 1,340 credits | 1,000 a month; stays on (decisions 92, 118) | Meshy account |
| Rive Cadet | 0 agent credits | Flat seat; stays on (decisions 117, 118) | Rive account |
