# Brand update: progress

Plan: [`../brand-update-plan.md`](../brand-update-plan.md); full text in [`plan-r4.md`](plan-r4.md). Only the orchestrator writes this index, after merges. Each unit's evidence: [`units/`](units/).

```mermaid
%%{init: {"theme":"base","themeVariables":{"pie1":"#75E07C","pie2":"#FFD100","pie3":"#71BFFF","pieStrokeColor":"#001970","pieOuterStrokeColor":"#001970","pieTitleTextColor":"#001970","pieSectionTextColor":"#001970","pieLegendTextColor":"#001970"}}}%%
pie showData title 45 units on 2026-12-07
  "✅ Done" : 24
  "🔄 Doing" : 4
  "⬜ To do" : 17
```

## Resume here

1. Read the plan, this index, then `gh pr list --state open` in each repo the plan touches.
2. Continue the first unblocked unit below whose needs (plan section 12) are done.
3. Backup: `main` at `96a1a82`, one commit past `v4.5.0`; `backup-dist-sha256.txt` holds each `dist/` file's sha256.

## ✅ Done: 24

| Unit, PR, sha | | |
|---|---|---|
| U00 [#53](https://github.com/Colorado-Startups/brand/pull/53) `1fc11a7` | U06 compute [#33](https://github.com/Colorado-Startups/compute/pull/33) `7536dd4`, logins [#88](https://github.com/paul-co-startups/logins/pull/88) `f29a6b9`, issue compute#34 | U01 [#56](https://github.com/Colorado-Startups/brand/pull/56) `080d455`; blocking mode turns on per folder once clean |
| U02 [#54](https://github.com/Colorado-Startups/brand/pull/54) `508308a` | U03 [#93](https://github.com/Colorado-Startups/brand/pull/93) `c2b5f40` | U04 no PR: 43 issues, label backup brand#58 |
| U05 no PR: [`units/U05.md`](units/U05.md); four Chrome settings set 2026-11-28 | U12 [#57](https://github.com/Colorado-Startups/brand/pull/57) `c679b37` | U10 [#96](https://github.com/Colorado-Startups/brand/pull/96) `5e9cb35` |
| U11 [#102](https://github.com/Colorado-Startups/brand/pull/102) `f281f1a` | U13 [#99](https://github.com/Colorado-Startups/brand/pull/99) `d7ea22d` | U13b [#103](https://github.com/Colorado-Startups/brand/pull/103) `bba6289`; BT.709: brand#107 |
| U14 [#95](https://github.com/Colorado-Startups/brand/pull/95) `01d6ff2` | U15a [#59](https://github.com/Colorado-Startups/brand/pull/59) `c4d60ae` | U15b [#66](https://github.com/Colorado-Startups/brand/pull/66) `a08b487` |
| U15c [#61](https://github.com/Colorado-Startups/brand/pull/61) `6ddc05a` | U16 [#97](https://github.com/Colorado-Startups/brand/pull/97) `d62cf44` | U17 [#94](https://github.com/Colorado-Startups/brand/pull/94) `cb21f2d` |
| U20 [#106](https://github.com/Colorado-Startups/brand/pull/106) `ca4d577` | U28 [#104](https://github.com/Colorado-Startups/brand/pull/104) `c9d4990` | C7 startup-credits [#18](https://github.com/Colorado-Startups/startup-credits/pull/18) `314c8ee` |
| U12b [#152](https://github.com/Colorado-Startups/brand/pull/152) `493bc28`: [`units/U12b.md`](units/U12b.md) | U26 [#110](https://github.com/Colorado-Startups/brand/pull/110) `984718f`, [#111](https://github.com/Colorado-Startups/brand/pull/111) `3bb9717`, [#113](https://github.com/Colorado-Startups/brand/pull/113) `0393d52`, [#115](https://github.com/Colorado-Startups/brand/pull/115) `f3d897b`, [#159](https://github.com/Colorado-Startups/brand/pull/159) `151bf5e`: [`units/U26.md`](units/U26.md) | C6 .github [#22](https://github.com/Colorado-Startups/.github/pull/22) `91e7a7b` |

## 🔄 Doing: 4

| Unit | PR | Next |
|---|---|---|
| U21 | [#169](https://github.com/Colorado-Startups/brand/pull/169) open | Paul picked A, A, A (decision 105); export to `dist/crests/` next |
| U29 | [#161](https://github.com/Colorado-Startups/brand/pull/161) `b20eae5` | First pass: shot list, 11 candidates, `photo_grade.py` (decision 104). Downloads approved (decision 105) |
| U30 | #111, #115 | Shipped hero, light-only logo tiers, light contrast matrix, Solarpunk Frontier copy. After U22: new sections, interactive pieces |
| C1 | Space Peak session | Planned after `alpha.2` |

## ⬜ To do: 14

| Waits for | Units |
|---|---|
| U21 | U23, U25 |
| U21 and Paul's pick | U22 |
| U21 and Paul's Meshy sign-in | U24 |
| U22 | U27, U32 |
| U22 to U30 | U31 |
| C1's first pass | C2, C3, C4 |
| C4 | C5 |
| `rc.1`, `v5.0.0`, all | U40, U41, U42 |

## Also merged, 2026-12-07

| PR | Sha | What |
|---|---|---|
| [#164](https://github.com/Colorado-Startups/brand/pull/164), [#174](https://github.com/Colorado-Startups/brand/pull/174) | `c8d3fbb`, `305f4e6` | Denver credit CC BY 2.0 in text and XMP; closes #162 |
| [#175](https://github.com/Colorado-Startups/brand/pull/175) | `0d7a0af` | `alpha.7` changelog and progress |
| [#178](https://github.com/Colorado-Startups/brand/pull/178) | `9e17551` | Hosted `verify` installs `tools/requirements.txt`: 12 more checks run; closes #177 |
| [#128](https://github.com/Colorado-Startups/brand/pull/128), [#138](https://github.com/Colorado-Startups/brand/pull/138) | `bff490b`, `8ba0d00` | Quality tokens-export tab; Dependabot pip |
| [#156](https://github.com/Colorado-Startups/brand/pull/156), [#157](https://github.com/Colorado-Startups/brand/pull/157) | `cb61da9`, `430aa76` | `check_ink` exception kinds; `verify.sh` runs every collector test |
| [#160](https://github.com/Colorado-Startups/brand/pull/160), [#163](https://github.com/Colorado-Startups/brand/pull/163), [#165](https://github.com/Colorado-Startups/brand/pull/165), [#166](https://github.com/Colorado-Startups/brand/pull/166), [#167](https://github.com/Colorado-Startups/brand/pull/167), [#168](https://github.com/Colorado-Startups/brand/pull/168) | `729e1dd`, `97932f4`, `5cabe0c`, `676e61a`, `8140028`, `2169148` | Visual pass |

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

## Decision numbers

| Decisions | Units |
|---|---|
| 79 to 88 | U01, U10, U12, U13, U15a, U15b, U15c, U16, U17, U20 |
| 94, 95, 96, 99, 102, 103, 104 | U28, U11, U26, U13b, U26, U12b, U29 |
| 98 · 100, 101 | Paul's portrait and outside-logo call · Solarpunk Frontier art |
| Reserved: 89 to 93, 97 | U21 to U25, U27 |

## Spend

$0 billed on every lane.

| Lane | Before | After | Note |
|---|---|---|---|
| FIBO calls, `2026-11` (`art/fibo-calls.yaml`) | 136 of 1,950 | 148 after U20 | Standing yes: 12 of 120 used |
| FIBO calls, `2026-12` | 0 of 1,950 | 15 used by U21; the ledger lands with open #169 | Boulder and Golden: Apache-2.0 `Qwen/Qwen-Image-Edit` on HF PRO (`Soul-Craft`) |
| Hugging Face, U20 batch | 13:37 MT: ZeroGPU 0 of 40 min, credit $1.72, period $0.28 | ZeroGPU 2.9 of 40 min, rest unchanged | Recharge off |
| Hugging Face, U21 batch, 2026-12-07 | 09:11 MT: ZeroGPU 0 of 40 min, credit $2.00, period $0.00 | ZeroGPU 3.4 of 40 min, rest unchanged | Recharge off |
| LTX calls | | | Standing yes: 12 |
| Meshy · Rive | not subscribed | | Paul's steps |
