# Brand update: progress

Plan: [`../brand-update-plan.md`](../brand-update-plan.md), approved by Paul on 2026-11-28; full text in [`plan-r4.md`](plan-r4.md). Only the orchestrator writes this index, after each merge. Each unit's evidence: [`units/`](units/).

```mermaid
%%{init: {"theme":"base","themeVariables":{"pie1":"#75E07C","pie2":"#FFD100","pie3":"#71BFFF","pieStrokeColor":"#001970","pieOuterStrokeColor":"#001970","pieTitleTextColor":"#001970","pieSectionTextColor":"#001970","pieLegendTextColor":"#001970"}}}%%
pie showData title 42 units on 2026-12-07
  "✅ Done" : 21
  "🔄 Doing" : 7
  "⬜ To do" : 14
```

## Resume here

1. Read the plan, then this index, then `gh pr list --state open` in each repo the plan touches.
2. Continue the first unit below whose needs (plan section 12) are done and that is not blocked.
3. Backup point: `main` at `96a1a82`, one commit past tag `v4.5.0`; `backup-dist-sha256.txt` holds every `dist/` file's sha256 there.

## ✅ Done: 21

| Unit, PR, sha | | |
|---|---|---|
| U00 [#53](https://github.com/Colorado-Startups/brand/pull/53) `1fc11a7` | U06 compute [#33](https://github.com/Colorado-Startups/compute/pull/33) `7536dd4`, logins [#88](https://github.com/paul-co-startups/logins/pull/88) `f29a6b9`, issue compute#34 | U01 [#56](https://github.com/Colorado-Startups/brand/pull/56) `080d455`; blocking mode turns on per folder as each unit cleans it |
| U02 [#54](https://github.com/Colorado-Startups/brand/pull/54) `508308a` | U03 [#93](https://github.com/Colorado-Startups/brand/pull/93) `c2b5f40` | U04 no PR: 43 issues, label backup brand#58 |
| U05 no PR: [`units/U05.md`](units/U05.md); four browser settings set in Paul's Chrome, 2026-11-28 | U12 [#57](https://github.com/Colorado-Startups/brand/pull/57) `c679b37` | U10 [#96](https://github.com/Colorado-Startups/brand/pull/96) `5e9cb35` |
| U11 [#102](https://github.com/Colorado-Startups/brand/pull/102) `f281f1a`; one `quality/` PR points `tokens_css` at the file | U13 [#99](https://github.com/Colorado-Startups/brand/pull/99) `d7ea22d` | U13b [#103](https://github.com/Colorado-Startups/brand/pull/103) `bba6289`; BT.709 for the clips: brand#107 |
| U14 [#95](https://github.com/Colorado-Startups/brand/pull/95) `01d6ff2` | U15a [#59](https://github.com/Colorado-Startups/brand/pull/59) `c4d60ae` | U15b [#66](https://github.com/Colorado-Startups/brand/pull/66) `a08b487` |
| U15c [#61](https://github.com/Colorado-Startups/brand/pull/61) `6ddc05a` | U16 [#97](https://github.com/Colorado-Startups/brand/pull/97) `d62cf44` | U17 [#94](https://github.com/Colorado-Startups/brand/pull/94) `cb21f2d` |
| U20 [#106](https://github.com/Colorado-Startups/brand/pull/106) `ca4d577` | U28 [#104](https://github.com/Colorado-Startups/brand/pull/104) `c9d4990` | C7 startup-credits [#18](https://github.com/Colorado-Startups/startup-credits/pull/18) `314c8ee` |

## 🔄 Doing: 7

| Unit | PR | Next |
|---|---|---|
| U12b | [#152](https://github.com/Colorado-Startups/brand/pull/152) open | Run 47861535890 on `29caca3`, 2026-12-07: last findings are the default tap highlight, focus outline and placeholder grey (decision 103) |
| U21 | | After U20 and Paul's pick |
| U26 | [#110](https://github.com/Colorado-Startups/brand/pull/110) `984718f`, [#111](https://github.com/Colorado-Startups/brand/pull/111) `3bb9717`, [#113](https://github.com/Colorado-Startups/brand/pull/113) `0393d52`, [#115](https://github.com/Colorado-Startups/brand/pull/115) `f3d897b`; [#159](https://github.com/Colorado-Startups/brand/pull/159) open | Shipped `square-512.png`, LinkedIn cover, light slides (decisions 96, 100, 101). #159: social, events, cover, newsletter, badges, swag, QR, email signature (decision 102) |
| U29 | | After U13 |
| U30 | #111, #115 | Shipped hero, light-only logo tiers, light contrast matrix, Solarpunk Frontier copy. After U22: new sections, interactive pieces |
| C1 | Space Peak session | Planned after `v5.0.0-alpha.1` |
| C6 | [.github#22](https://github.com/Colorado-Startups/.github/pull/22) open | After `alpha.2` |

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

Unit names: the plan's units table.

## Tags

| `v5.0.0-` | | Commit | Note |
|---|---|---|---|
| `alpha.1` | never tagged | | Gate A1 failed at `8aaefce`: 70 rendered-audit findings. Its changes shipped in `alpha.2` |
| `alpha.2` | ✅ | `984718f` | Paul's crest finals (U20, decision 88), the white-ground avatar (decision 96) |
| `alpha.3` | ✅ | `3bb9717` | Solarpunk Frontier Boulder and Golden art, LinkedIn cover, light slides, guide updates (decision 100) |
| `alpha.4` | ✅ | `dc85e48` | The architectural Solarpunk Frontier cover master (decision 101) |
| `alpha.5` | ✅ | `2882b4d` | White RGB behind transparent pixels in `dist/logo/`; social avatars use `square-512.png` |
| `alpha.6` | ✅ | `29caca3` | Option B avatar; brand#68, brand#69, brand#105 fixed |

✅ published. `beta.1`, `rc.1` and `v5.0.0` wait for gates B1, RC and R.

## Decision numbers

| Decisions | Units |
|---|---|
| 79, 80, 81, 82, 83, 84, 85, 86, 87, 88 | U01, U10, U12, U13, U15a, U15b, U15c, U16, U17, U20 |
| 94, 95, 96, 99 | U28, U11, U26, U13b |
| 98 · 100, 101 | Paul's portrait and outside-logo call · Solarpunk Frontier art |
| Reserved: 89, 90, 91, 92, 93, 97 | U21, U22, U23, U24, U25, U27 |
| Reserved: 102, 103 | U26 kit, extending 96; U12b |

## Spend

$0 billed on every lane.

| Lane | Before | After | Note |
|---|---|---|---|
| FIBO calls, `2026-11` (`art/fibo-calls.yaml`) | 136 of 1,950 | 148 after U20 (12 calls) | Standing yes: 120 for this plan; 12 used |
| FIBO calls, `2026-12` | 0 of 1,950 | 0 of 1,950 | Boulder and Golden rendered via the Apache-2.0 contributor lane: `Qwen/Qwen-Image-Edit` on HF PRO (`Soul-Craft`) |
| Hugging Face, U20 batch | 13:37 MT: ZeroGPU 0 of 40 min, credit $1.72, recharge off, period $0.28 | ZeroGPU 2.9 of 40 min, credit $1.72, period $0.28 | |
| LTX calls | | | Standing yes: 12 |
| Meshy · Rive | not subscribed | | Paul's steps |
