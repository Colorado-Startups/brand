# Brand update: progress

Plan: [`../brand-update-plan.md`](../brand-update-plan.md); full text in [`plan-r4.md`](plan-r4.md). Only the orchestrator writes this index, after merges. Each unit's evidence: [`units/`](units/).

```mermaid
%%{init: {"theme":"base","themeVariables":{"pie1":"#75E07C","pie2":"#FFD100","pie3":"#71BFFF","pieStrokeColor":"#001970","pieOuterStrokeColor":"#001970","pieTitleTextColor":"#001970","pieSectionTextColor":"#001970","pieLegendTextColor":"#001970"}}}%%
pie showData title 49 units on 2026-12-24
  "✅ Done" : 49
```

## Resume here: the handoff

State on 2026-12-24: **All `49/49` units of the brand update plan are Done.** **`v5.10.0` (`dfb2244`, SSH-signed tag `3c276c50`, Decision 147 Hero Agents rename) released and verified** (`brand#334`, published `2026-12-24T17:15:44Z`, `$0` billed / `0` render calls, `dist/brand.json` SHA-256 `aa0dec0fe7972fcd926b1c41bd700466b9e25ddca1a8f093bbf73cd5868bf744`, 4 immutable assets: `brand-kit.zip`, `organizer-kit.zip`, `press-kit.zip`, `SHA256SUMS`), renaming all 9 keepers and 10 active Colympus characters to **Hero Agents** while preserving explicit AI-powered disclosures and human review. Pinned by `website#501` (`67aeda2e`, `175` files), `colympus#37`, `colympus-app#45`, Wave 2 (`7/7` regional repos: `photon-mountain#165`, `fusion-canyon#59`, `space-peak#319`, `genome-basin#21`, `aero-plateau#22`, `therma-caldera#25`, `helios-mesa#6`), Wave 3 (`8` Data & MCP boards), Wave 4A (`8` boards), and Wave 4B (`15` boards: `webseidon#84`, `webseidon-app#51`, `guildalf#79`, `guildalf-app#42`, `perkules#32`, `perkules-app#28`, `guild#23`, `calendriel#52`, `calendriel-app#38`, `leaderbeard-app#32/#33`, `resourzeus#36`, `resourzeus-app#20`, `gameia#21`, `gameia-app#13`, `gameia-local#7`; `leaderbeard-app#33` pins `product.lock` to `leaderbeard@e0ce6cd`); Wave 1 also completed `character-kit#108` rename (Boards `#43`, `#48`, `#49`). **All `46/46` Hero Agents org boards are `Done`** (`website-private#1045` `30afd51f`, `$0` billed). Earlier signed **`v5.9.0`** (`57f9556`, SSH-signed tag `6662b12e`, `verified: true`, `449` `dist/` files, `444` downloads, `18` MP4/WebM loops, 4 immutable assets via `SHA256SUMS`) shipped [`#331`](https://github.com/Colorado-Startups/brand/pull/331) (`56dcfdb`, Decision 146) sunlit BT.709 LTX-2.5 ambient hero video loops for all 7 Colorado regions (`grade-clips` [run `51496997374`](https://github.com/Colorado-Startups/brand/actions/runs/51496997374), `clip-check` green, `$0` billed; HF PRO ZeroGPU `2.4 -> 8.5 / 40` min, Comfy Cloud signed out / `0` credits) and `#332` (`57f9556`). Earlier signed **`v5.8.1`** (`38dabe2`, SSH-signed tag `7f9d719d`, `verified: true`, `428` `dist/` files, `423` downloads, 4 immutable assets via `SHA256SUMS`) shipped Decision 145 (`#327` `37f4298`, closing `#295` and `#326`: custom Grand Mesa / Colorado National Monument / Grand Valley hero painting, top-right social card, `focus: 0.25` templates, and 3D solar falcon statue completing `8/8` 3D crest parity), `#328` (`9850989`), and `#329` (`38dabe2`). Earlier `v5.7.0` (`47bb8c1`, signed tag `7878237b`) bundled `#314` (`U40`, closing `#92`), `#317` (six `L0`-`L5` ascent SVG badges, Decision 143, [`website#450`](https://github.com/Colorado-Startups/website/pull/450)), `#318`, `#320`, `#321` (Decision 144 `$0` ZeroGPU region art pass), and doc cleanup (`#310`, `#312`, `#313`, `#315`, `#319`, `#322`); followed by doc cleanup `#324` (`24fd2af`). `C4` (`website`) added `?v=<sha8>` brand art cache-busting and pre-v5 crest alt fixes in [`website#467`](https://github.com/Colorado-Startups/website/pull/467) (`a09c2f1`, closing `#465` and `#466`, filing `#473`), pinned `brand.lock.json` to signed `v5.8.1` (`150` files, `8/8` 3D crest viewers live) in [`website#474`](https://github.com/Colorado-Startups/website/pull/474) (`75ff3f0`), pinned `brand.lock.json` to signed `v5.9.0` (`175` files, all `7/7` sunlit BT.709 region hero loops live paired with `dist/regions/<region>.jpg` posters and realigned hotspots on `coloradostartups.org`) in [`website#487`](https://github.com/Colorado-Startups/website/pull/487) (`4797b585`), and pinned `v5.10.0` in [`website#501`](https://github.com/Colorado-Startups/website/pull/501) (`67aeda2e`). `C5` (`coloradostartups-site`, Board `#5` `PVTI_lADOE8y6T84BrhKKzhPTMR4`) is Done. Only remaining post-plan issue outside the `49`-unit count: `#308` (Pillow `CVE-2026-137940` upgrade tracker; dismissed `not_used`, `0` open Dependabot alerts).

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EBF5FE","primaryTextColor":"#001970","primaryBorderColor":"#001970","lineColor":"#001970","textColor":"#001970"}}}%%
flowchart LR
  RC3(["✅ rc.3 + D127..129<br/>#252 · #257 · #259 · #260"]) --> W3P["✅ 6 Places + C6/C7 + U41<br/>#303 · #143 · #44 · #11"] --> W4C["✅ U42 (#149) · C5 · U40 (#314 · 49/49)<br/>#304..#324"] --> V581(["✅ v5.8.1 Release<br/>D145 · #327..#329"]) --> V5100(["✅ v5.10.0 Released<br/>D146..147 · #331..#334"]) --> W4["✅ C4 (#501) · 46/46 Done<br/>Post-plan: #308 (Pillow)"]
```

| Step | Do | Check |
|---|---|---|
| 1 | Read `CLAUDE.md`, `decisions.md`, your row in `governance/folders.md`, then this page | |
| 2 | Helios Mesa painting/social/templates/3D (`#327`, decision 145) and all 7 region hero video loops (`#331`, decision 146) shipped; `#295` and `#326` closed | balances logged in `decisions.md` |
| 3 | Watch for an upstream Pillow release past `13.0.0` fixing `CVE-2026-137940` ([#308](https://github.com/Colorado-Startups/brand/issues/308), dismissed `not_used`) | `gh api repos/Colorado-Startups/brand/dependabot/alerts` |
| 4 | Confirm signed release `v5.10.0` immutable assets (`brand-kit.zip`, `organizer-kit.zip`, `press-kit.zip`, `SHA256SUMS`) pass `shasum -a 256 -c` | `gh release view v5.10.0 --json assets`: 4 assets |

Backup: `main` at `96a1a82`, one commit past `v4.5.0`; `backup-dist-sha256.txt` holds each `dist/` file's sha256.

## ✅ Done: 49

| Unit, PR, sha | | |
|---|---|---|
| U00 [#53](https://github.com/Colorado-Startups/brand/pull/53) `1fc11a7` | U06 compute [#33](https://github.com/Colorado-Startups/compute/pull/33) `7536dd4`, logins [#88](https://github.com/paul-co-startups/logins/pull/88) `f29a6b9`, issue compute#34 | U01 [#56](https://github.com/Colorado-Startups/brand/pull/56) `080d455`; blocking mode turns on per folder once clean |
| U02 [#54](https://github.com/Colorado-Startups/brand/pull/54) `508308a` | U03 [#93](https://github.com/Colorado-Startups/brand/pull/93) `c2b5f40` | U04 no PR: 43 issues, label backup brand#58 |
| U05 no PR: [`units/U05.md`](units/U05.md); four Chrome settings set 2026-11-28 | U12 [#57](https://github.com/Colorado-Startups/brand/pull/57) `c679b37` | U10 [#96](https://github.com/Colorado-Startups/brand/pull/96) `5e9cb35` |
| U11 [#102](https://github.com/Colorado-Startups/brand/pull/102) `f281f1a` | U13 [#99](https://github.com/Colorado-Startups/brand/pull/99) `d7ea22d` | U13b [#103](https://github.com/Colorado-Startups/brand/pull/103) `bba6289`; BT.709: brand#107 |
| U14 [#95](https://github.com/Colorado-Startups/brand/pull/95) `01d6ff2` | U15a [#59](https://github.com/Colorado-Startups/brand/pull/59) `c4d60ae` | U15b [#66](https://github.com/Colorado-Startups/brand/pull/66) `a08b487` |
| U15c [#61](https://github.com/Colorado-Startups/brand/pull/61) `6ddc05a` | U16 [#97](https://github.com/Colorado-Startups/brand/pull/97) `d62cf44` | U17 [#94](https://github.com/Colorado-Startups/brand/pull/94) `cb21f2d` |
| U20 [#106](https://github.com/Colorado-Startups/brand/pull/106) `ca4d577` | U28 [#104](https://github.com/Colorado-Startups/brand/pull/104) `c9d4990` | C7 startup-credits [#18](https://github.com/Colorado-Startups/startup-credits/pull/18) `314c8ee` |
| U12b [#152](https://github.com/Colorado-Startups/brand/pull/152) `493bc28`: [`units/U12b.md`](units/U12b.md) | U26 [#110](https://github.com/Colorado-Startups/brand/pull/110) `984718f`, [#111](https://github.com/Colorado-Startups/brand/pull/111) `3bb9717`, [#113](https://github.com/Colorado-Startups/brand/pull/113) `0393d52`, [#115](https://github.com/Colorado-Startups/brand/pull/115) `f3d897b`, [#159](https://github.com/Colorado-Startups/brand/pull/159) `151bf5e`: [`units/U26.md`](units/U26.md) | C6 .github [#22](https://github.com/Colorado-Startups/.github/pull/22) `91e7a7b`, [#42](https://github.com/Colorado-Startups/.github/pull/42) `a967a6f`, [#44](https://github.com/Colorado-Startups/.github/pull/44) `2bb6be2` (`rc.3`) |
| U21 [#169](https://github.com/Colorado-Startups/brand/pull/169) `e5e0355`: Paul's A, A, A | U21b [#184](https://github.com/Colorado-Startups/brand/pull/184) `d247b3e`: three new crests | U29 [#161](https://github.com/Colorado-Startups/brand/pull/161), [#182](https://github.com/Colorado-Startups/brand/pull/182) `517447a`: 11 photos |
| U33 [#181](https://github.com/Colorado-Startups/brand/pull/181) `5229386`: six regions in data and tokens | U34 [#180](https://github.com/Colorado-Startups/brand/pull/180) `b21b951`: three Solarpunk cities | U22 [#199](https://github.com/Colorado-Startups/brand/pull/199) `9ede114`: seals, icons, favicons, channel kit, town bands (decision 90) |
| U23 [#183](https://github.com/Colorado-Startups/brand/pull/183) `5bc98fc`: six region paintings (decision 91) | U24 [#203](https://github.com/Colorado-Startups/brand/pull/203) `298ed2c`: seven 3D crests (decision 92) | U26b [#198](https://github.com/Colorado-Startups/brand/pull/198) `193c8f9`: templates in six regions (decision 112) |
| U27 [#201](https://github.com/Colorado-Startups/brand/pull/201) `1e3bc9e`: partner and sponsor lockups (decision 97) | U30 [#195](https://github.com/Colorado-Startups/brand/pull/195) `ec8a4b7`: guide sections and slots (decision 115) | U31 [#194](https://github.com/Colorado-Startups/brand/pull/194) `b6f0af7`: three kits on every release (decision 116) |
| U25 [#204](https://github.com/Colorado-Startups/brand/pull/204) `34fe4e8`, [#205](https://github.com/Colorado-Startups/brand/pull/205) `10d9cdd`, [#212](https://github.com/Colorado-Startups/brand/pull/212) `1585c30`, [#218](https://github.com/Colorado-Startups/brand/pull/218) `b1ccf9e`: crest loops, Rive states, three place clips (decisions 93, 117, 119) | U32 no PR: [`units/U32.md`](units/U32.md); crest and covers on GitHub, Slack and Luma, 2026-12-07 (`#226` Luma preview `#245` / `#251`) | U41 [#256](https://github.com/Colorado-Startups/brand/pull/256) `874c91b`: 5 editable templates live in `#templates` (`#151`, `#254`, `#91` closed; Figma `$0` Starter; [`units/U41.md`](units/U41.md)) |
| C1 space-peak [#302](https://github.com/Colorado-Startups/space-peak/pull/302), [#303](https://github.com/Colorado-Startups/space-peak/pull/303) `3e64e9c` (`rc.3` + D129) | C2 photon-mountain [#140](https://github.com/Colorado-Startups/photon-mountain/pull/140), [#143](https://github.com/Colorado-Startups/photon-mountain/pull/143) `00598b4` (`rc.3` + D129) | C3 fusion-canyon [#43](https://github.com/Colorado-Startups/fusion-canyon/pull/43), [#44](https://github.com/Colorado-Startups/fusion-canyon/pull/44) `eb088fd` (`rc.3` + D129) |
| C8 genome-basin [#10](https://github.com/Colorado-Startups/genome-basin/pull/10), [#11](https://github.com/Colorado-Startups/genome-basin/pull/11) `8ed12de` (`rc.3` + D129) | C9 aero-plateau [#10](https://github.com/Colorado-Startups/aero-plateau/pull/10), [#11](https://github.com/Colorado-Startups/aero-plateau/pull/11) `ae27b44` (`rc.3` + D129) | C10 therma-mesa [#10](https://github.com/Colorado-Startups/therma-mesa/pull/10), [#11](https://github.com/Colorado-Startups/therma-mesa/pull/11) `b13321a` (`rc.3` + D129) |
| U42 [#149](https://github.com/Colorado-Startups/brand/issues/149) `v5.6.0` final scan: `5/5` `cloud-test.yml` green, `413` `dist/` files, `4` kits verified, live DevTools audit clean + `process.html` favicon fix ([`units/U42.md`](units/U42.md)) | C4 `website` pinned to `v5.10.0` ([`website#501`](https://github.com/Colorado-Startups/website/pull/501), `67aeda2e`, `175` files, after `website#487` `4797b585`, `#474`, `#467`, `#458`, `#455`, and `#417`); Wave 1 (Boards `#43`, `#48`, `#49`; `colympus#37` and `colympus-app#45` pin `v5.10.0`, `character-kit#108` rename), Wave 2 (`7/7` regions), Wave 3 (`8`), Wave 4A (`8`), and Wave 4B (`15`) complete (`46/46` Hero Agents boards `Done`, `website-private#1045` `30afd51f`) | C5 `coloradostartups-site` (Board `#5` `PVTI_lADOE8y6T84BrhKKzhPTMR4` Done) |
| U40 [#314](https://github.com/Colorado-Startups/brand/pull/314) `73cc1e7`: 10 brand feature tabs (30 metrics, 10 process maps, 54 collector tests), closes [`#92`](https://github.com/Colorado-Startups/brand/issues/92) ([`units/U40.md`](units/U40.md)) | | |

## 🔄 Doing: 0

| Unit | State | Next |
|---|---|---|
| None | `49/49` complete (`73cc1e7`); `v5.10.0` released (`dfb2244`, tag `3c276c50`, D147); `website#501` and all `46/46` Hero Agents boards `Done` (`website-private#1045` `30afd51f`) | Post-plan: `#308` (`#295`, `#326`, `#327` to `#334` Done) |

## ⬜ To do: 0

None; all 49 brand update plan units are complete.

Open issues outside the `49`-unit count: `#308` (Pillow `CVE-2026-137940` upgrade tracker; `#295` and `#326` closed in `#327`, decision 145; `#300` closed via `#306`).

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
| `rc.3` | `e3a4d60` | Tag object `2276154` (`true valid`); [run 48448924994](https://github.com/Colorado-Startups/brand/actions/runs/48448924994) published 4 assets. Decision 126 region activity ranking, Durango voice fix, and 3 missing region repo social cards (#250, #252). Followed by `state_of` 2026 strategy proof refresh (#253 at `c4054a3`), editable templates (#256 at `874c91b`), Decision 127 (#257 at `8a6ec81`), handoff sync (#258 at `b328351`), Decision 128 (#259 at `1c5b354`), and Decision 129 (#260 at `54ed853`) |
| `v5.0.0` | release PR | Gate R: major release entry (`CHANGELOG.md`), signed SSH tag pushed after merge, and 4 immutable kits published via `release.yml` |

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
| 121 · 122 · 123 · 124 · 125 · 126 · 127 · 128 · 129 | #225 (rc.1 media) · #223 (release on a signed tag push) · #233 (Hall history) · #236 (2014 shield -> CC0 1.0) · #247 (6-region rename) · #250/#252 (region ranking + 3 social cards) · #257 `8a6ec81` (under-100 sq mi regions) · #259 `1c5b354` (major-road loops) · #260 `54ed853` (soft `<= 8` road target) |
| 130 to 149 | 130 Webseidon · 131 founder ascent tiers · 132 to 139 characters & keepers (Guildalf, Assistwen, Perkules, Calendriel, Leaderbeard, Resourzeus) · 140 7 regions (`Therma Caldera`, `Helios Mesa`) · 141 character art sync · 142 retire Claudius, register Mentorus/Eventus/Perkus · 143 `L0`-`L5` ascent SVG badges (`#317`) · 144 `$0` ZeroGPU region art pass for Helios Mesa, Therma Caldera, and Aero Plateau (`#321`) · 145 Helios Mesa Grand Mesa painting, social/template alignment, and 3D solar falcon statue (`#327`, closes `#295` and `#326`) · 146 7-region sunlit BT.709 LTX-2.5 ambient hero video loops (`#331`, `56dcfdb`, Board `#5`) · 147 Hero Agents rename for 9 keepers and 10 active Colympus characters (`#334`, `dfb2244`, `v5.10.0`) · 148 6 sunlit Colympus Hero Agents startup-comedy tableaux (`dist/scenes/`, `data/team-scenes.yaml`, `v5.11.0`, Board `#5`) · 149 5 sunlit Colympus Karma Tier mascot portraits (`dist/karma-tiers/`, `data/karma-tiers.yaml`, `#342`, `7387d58`, signed immutable `v5.12.0`); `150` next free |

## Spend

$0 billed on every lane. Each batch's before and after: its PR and `units/` file.

| Lane | Now | Cap | Source |
|---|---|---|---|
| FIBO calls (Bria Free plan count) | `2026-11` 148; `2026-12` 94 | 1,950 a month (decision 35) | `art/fibo-calls.yaml` |
| LTX calls | Crest loops 9 of 12; place clips 9 of 10; region hero loops 7 of 7 | Standing yeses (decisions 93, 119, 144, 146) | #204, #218, #321, #331 |
| Hugging Face ZeroGPU | `6.4` of 40 min on 2026-12-26 (Decision 149, `0 -> 6.4` min); credit $2.00 | 35-minute stop, recharge off (`art/LICENSES.md`) | huggingface.co billing (read in Chrome) |
| Comfy Cloud | Signed out (`usage-guard check comfy-cloud` exit `2`; `0` credits used in `#331`) | Stop at 210 (decision 120) | `usage-guard check comfy-cloud`, #222 |
| Meshy Pro | 750 credits (600 monthly + 150 permanent, checked 2026-12-23) | 1,000 a month; stays on (decisions 92, 118) | Meshy account |
| Rive Cadet | 0 agent credits | Flat seat; stays on (decisions 117, 118) | Rive account |
