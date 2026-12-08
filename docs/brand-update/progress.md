# Brand update: progress

Plan: [`../brand-update-plan.md`](../brand-update-plan.md); full text in [`plan-r4.md`](plan-r4.md). Only the orchestrator writes this index, after merges. Each unit's evidence: [`units/`](units/).

```mermaid
%%{init: {"theme":"base","themeVariables":{"pie1":"#75E07C","pie2":"#FFD100","pie3":"#71BFFF","pieStrokeColor":"#001970","pieOuterStrokeColor":"#001970","pieTitleTextColor":"#001970","pieSectionTextColor":"#001970","pieLegendTextColor":"#001970"}}}%%
pie showData title 46 units on 2026-12-08
  "✅ Done" : 38
  "🔄 Doing" : 1
  "⬜ To do" : 7
```

## Resume here

1. Read the plan, this index, then `gh pr list --state open` in each repo the plan touches.
2. Continue the first unblocked unit below whose needs (plan section 12) are done.
3. Backup: `main` at `96a1a82`, one commit past `v4.5.0`; `backup-dist-sha256.txt` holds each `dist/` file's sha256.

## ✅ Done: 38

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
| U21 [#169](https://github.com/Colorado-Startups/brand/pull/169) `e5e0355`: Paul's A, A, A | U21b [#184](https://github.com/Colorado-Startups/brand/pull/184) `d247b3e`: three new crests | U29 [#161](https://github.com/Colorado-Startups/brand/pull/161), [#182](https://github.com/Colorado-Startups/brand/pull/182) `517447a`: 11 photos |
| U33 [#181](https://github.com/Colorado-Startups/brand/pull/181) `5229386`: six regions in data and tokens | U34 [#180](https://github.com/Colorado-Startups/brand/pull/180) `b21b951`: three Solarpunk cities | U22 [#199](https://github.com/Colorado-Startups/brand/pull/199) `9ede114`: seals, icons, favicons, channel kit, town bands (decision 90) |
| U23 [#183](https://github.com/Colorado-Startups/brand/pull/183) `5bc98fc`: six region paintings (decision 91) | U24 [#203](https://github.com/Colorado-Startups/brand/pull/203) `298ed2c`: seven 3D crests (decision 92) | U26b [#198](https://github.com/Colorado-Startups/brand/pull/198) `193c8f9`: templates in six regions (decision 112) |
| U27 [#201](https://github.com/Colorado-Startups/brand/pull/201) `1e3bc9e`: partner and sponsor lockups (decision 97) | U30 [#195](https://github.com/Colorado-Startups/brand/pull/195) `ec8a4b7`: guide sections and slots (decision 115) | U31 [#194](https://github.com/Colorado-Startups/brand/pull/194) `b6f0af7`: three kits on every release (decision 116) |
| U25 [#204](https://github.com/Colorado-Startups/brand/pull/204) `34fe4e8`, [#205](https://github.com/Colorado-Startups/brand/pull/205) `10d9cdd`, [#212](https://github.com/Colorado-Startups/brand/pull/212) `1585c30`, [#218](https://github.com/Colorado-Startups/brand/pull/218) `b1ccf9e`: crest loops, Rive states, three place clips (decisions 93, 117, 119) | U32 no PR: [`units/U32.md`](units/U32.md); crest and covers on GitHub, Slack and Luma, 2026-12-07 | |

## 🔄 Doing: 1

| Unit | Merged | Next |
|---|---|---|
| C1 | Space Peak session | space-peak on the v5 brand |

## ⬜ To do: 7

| Waits for | Units |
|---|---|
| `rc.1` | C2, C3, C4, then C5 |
| `v5.0.0` | U40, U41, U42 |

## Also merged, 2026-12-07

| PR | Sha | What |
|---|---|---|
| [#164](https://github.com/Colorado-Startups/brand/pull/164), [#174](https://github.com/Colorado-Startups/brand/pull/174) | `c8d3fbb`, `305f4e6` | Denver credit CC BY 2.0 in text and XMP; closes #162 |
| [#175](https://github.com/Colorado-Startups/brand/pull/175) | `0d7a0af` | `alpha.7` changelog and progress |
| [#179](https://github.com/Colorado-Startups/brand/pull/179) | `066194c` | Paul's calls: six regions, the asset matrix (decisions 105, 106) |
| [#178](https://github.com/Colorado-Startups/brand/pull/178) | `9e17551` | Hosted `verify` installs `tools/requirements.txt`: 12 more checks run; closes #177 |
| [#128](https://github.com/Colorado-Startups/brand/pull/128), [#138](https://github.com/Colorado-Startups/brand/pull/138) | `bff490b`, `8ba0d00` | Quality tokens-export tab; Dependabot pip |
| [#156](https://github.com/Colorado-Startups/brand/pull/156), [#157](https://github.com/Colorado-Startups/brand/pull/157) | `cb61da9`, `430aa76` | `check_ink` exception kinds; `verify.sh` runs every collector test |
| [#160](https://github.com/Colorado-Startups/brand/pull/160), [#163](https://github.com/Colorado-Startups/brand/pull/163), [#165](https://github.com/Colorado-Startups/brand/pull/165), [#166](https://github.com/Colorado-Startups/brand/pull/166), [#167](https://github.com/Colorado-Startups/brand/pull/167), [#168](https://github.com/Colorado-Startups/brand/pull/168) | `729e1dd`, `97932f4`, `5cabe0c`, `676e61a`, `8140028`, `2169148` | Visual pass |
| [#191](https://github.com/Colorado-Startups/brand/pull/191) | `326223e` | Decision 111: no A/B testing; U26b added |
| [#192](https://github.com/Colorado-Startups/brand/pull/192) | `c87aca7` | Fix sweep: six regions in live files, plan-r4 citations, signed tags from `alpha.7` (decision 113) |
| [#193](https://github.com/Colorado-Startups/brand/pull/193), [#200](https://github.com/Colorado-Startups/brand/pull/200) | `62793a8`, `8c26962` | Cloud-test lockups entry; the rendered audit walks the Quality and Process pages (decision 114) |
| [#208](https://github.com/Colorado-Startups/brand/pull/208) | `163b838` | `verify` runs one raster scan over every shipped folder (#206) |
| [#171](https://github.com/Colorado-Startups/brand/pull/171) | `2d4505e` | Actions group bump |
| [#209](https://github.com/Colorado-Startups/brand/pull/209) | `f21681e` | Fix sweep 2: the Process page in the brand's tokens, the rendered audit blocks, the dial fallback; fixes #196, #197 |
| [#213](https://github.com/Colorado-Startups/brand/pull/213) | `dd83c3c` | Quality: Pylon's Credits tab, the Consumption pack |
| [#215](https://github.com/Colorado-Startups/brand/pull/215), overlay [#36](https://github.com/Colorado-Startups/bastion-overlay/pull/36) | `f338a62`, `1fb58c2` | Comfy Cloud is render lane 2 on plan credits, stop 210 credits, `usage-guard` (decision 120) |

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
| `beta.1` | `cd5a0cc` | Gate B1: Paul's picks (decisions 88, 105, 111); symbols pass rasters (decision 90, #208); templates rebuilt (decision 112). Kits attach (decision 116) |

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

## Spend

$0 billed on every lane.

| Lane | Before | After | Note |
|---|---|---|---|
| FIBO calls, `2026-11` (`art/fibo-calls.yaml`) | 136 of 1,950 | 148 after U20 | Standing yes: 12 of 120 used |
| FIBO calls, `2026-12` | 0 of 1,950 | 70: U21 15 (decision 89); U21b 21, U34 7 and U23 12 under decision 105's 42; U24 7 (decision 92); U22 8 (decision 90) | U21b went 6 over its 15 at $0 (#188, decision 107) |
| Hugging Face, U20 batch | 13:37 MT: ZeroGPU 0 of 40 min, credit $1.72, period $0.28 | ZeroGPU 2.9 of 40 min, rest unchanged | Recharge off |
| Hugging Face, U21 batch, 2026-12-07 | 09:11 MT: ZeroGPU 0 of 40 min, credit $2.00, period $0.00 | ZeroGPU 3.4 of 40 min, rest unchanged | Recharge off |
| Hugging Face, U21b batch, 2026-12-07 | 11:43 MT: ZeroGPU 5.6 of 40 min, credit $2.00 | 11:59 MT: ZeroGPU 11.4 of 40 min, credit $2.00 | Recharge off |
| Hugging Face, U23 · U25 · U22 · U24, 2026-12-07 | ZeroGPU 7.4 · 11.4 · 16.0 · 19.3 of 40 min; credit $2.00 | 10.8 · 16.0 · 19.8 · 27.3 of 40 min; credit $2.00 | Recharge off; shared quota; decisions 91, 93, 90, 92 |
| LTX calls | 0 of 12 | 8 of 12: seven crest loops and one retry (decision 93) | Standing yes: 12 |
| LTX calls, place clips (decision 119) | 0 of 10 | 9 of 10: three clips, all pass the frame check | Call 10 unspent |
| Hugging Face, U25 place clips 7 to 9, 2026-12-07 | 17:29 MT: ZeroGPU 31.6 of 40 min, credit $2.00 | 17:32 MT: 34.2 of 40 min, credit $2.00 | Under the 35-minute stop; recharge off |
| Comfy Cloud (decision 120) | 4,188 credits, guard go, stop 210 | One test render next | Standard plan; no top-up |
| Meshy Pro | 1,400 credits | 1,340: 210 spent on 7 models, 150 from Meshy's task rewards; none bought (decision 92) | Stays on (decision 118) |
| Rive Cadet | flat seat | 0 agent credits (decision 117) | Stays on (decision 118) |
