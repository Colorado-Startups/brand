# Changelog

All notable changes to this repo are in this file. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html) (`governance/releases.md`). Dates are Mountain Time, as in `decisions.md`. Every release's files and checksums are in its [GitHub release notes](https://github.com/Colorado-Startups/brand/releases).

## [Unreleased]

## [7.2.1] - 2026-12-31

Renames Ray Sunwalker's Open State Light Side title from `Jedidiah Openus` to **`Jedidiah Openah`** under Decision **161**. Zero images were re-rendered because neither `dist/open-state/light-side-512.png` nor the derived WebPs contain the title in their XMP metadata.

| Measure | `v7.2.0` | `v7.2.1` |
|---|---:|---:|
| Files in `dist/` (`dist/brand.json` downloads) | `486` (`481`) | `486` (`481`) |
| `dist/brand.json` SHA-256 | `365e94be...` | `687201d1...` |
| Render spend (`art/fibo-calls.yaml`) | `119` of `1,950` | `119` of `1,950` (`+0` calls) |
| Billed in dollars across all lanes | `$0.00` | `$0.00` |

### Consumers must

- Pin signed tag `v7.2.1` in `brand.lock.json` and verify every pulled file's SHA-256 against `dist/brand.json` (`481` tracked downloads; SHA-256 `687201d1b2a7d436201e93a84d65e17fead17a2b98494ee7857a4d97ff933dab`).
- **Decision 161**: Update display names and alt text for the Light Side mascot from `Ray Sunwalker (Jedidiah Openus)` to **`Ray Sunwalker (Jedidiah Openah)`**.

### Changed

| PR | Where | What |
|---|---|---|
| (this PR, decision 161) | `data/strategy.yaml`, `art/render/src/SOURCES.md`, `dist/avatars/manifest.json`, `dist/brand.json`, `dist/skill/`, `plugin/`, `decisions.md`, `CHANGELOG.md` | Rename Ray Sunwalker's Light Side title from `Jedidiah Openus` to `Jedidiah Openah`; bump `brandTag` to `v7.2.1` (`$0.00` spend, no re-renders) |

## [7.2.0] - 2026-12-30

Switches maintainer stills going forward to open-weights **FLUX 3 Image Klein** (`black-forest-labs/flux-3-image-klein` / `flux-3-image-klein-comfy`, FLUX Kommunity License v.1.0 `<$5M` revenue, `$0.00` HF PRO ZeroGPU + Comfy Cloud plan credits, mandatory prompt upsampler; never BFL pay-per-use API) under Decision **159** (superseding Decision 73 for stills), and updates the Decision 158 Open State characters to Paul's lawyer-cleared exact names and turnaround sheets under Decision **160**: **Ray Sunwalker (Jedidiah Openus)** and **Emperor Pimpletine (Darkth Closidius)**, re-rendered with FLUX 3 Image Klein, graded through `tools/navy_point.py` (`#001970` Navy Floor, `0` ink exemptions), and stamped with IPTC `trainedAlgorithmicMedia` XMP metadata.

| Measure | `v7.1.0` | `v7.2.0` |
|---|---:|---:|
| Files in `dist/` (`dist/brand.json` downloads) | `486` (`481`) | `486` (`481`) |
| `dist/brand.json` SHA-256 | `2fbadcbc...` | `365e94be...` |
| Maintainer still lane | FIBO 2.0 (Decision 73) | FLUX 3 Image Klein (Decision 159; FIBO 2.0 historical/fallback) |
| Render spend (`art/fibo-calls.yaml`) | `119` of `1,950` | `119` of `1,950` (`+0` FIBO calls, `2` HF PRO ZeroGPU FLUX 3 calls, `$0.00`) |
| Billed in dollars across all lanes | `$0.00` | `$0.00` |

### Consumers must

- Pin signed tag `v7.2.0` in `brand.lock.json` and verify every pulled file's SHA-256 against `dist/brand.json` (`481` tracked downloads; SHA-256 `365e94bea13165028b5178554a6e8c044649cda1686bb053ca5f2b7818616033`).
- **Decision 160**: Pull updated Open State portraits `dist/open-state/light-side-512.png` (`a35075c6...`, `4,433` pixels moved, `0` ink exemptions) and `dist/open-state/dark-side-512.png` (`639f68a7...`, `226,083` pixels moved, `0` ink exemptions), and update display names/alt text from `Rayla Sunstrider` / `Lord Silos` to **Ray Sunwalker (`Jedidiah Openus`)** and **Emperor Pimpletine (`Darkth Closidius`)**.
- **Decision 159**: Maintainer stills going forward use FLUX 3 Image Klein (`black-forest-labs/flux-3-image-klein` / `flux-3-image-klein-comfy`) under the FLUX Kommunity License v.1.0 (`<$5M` revenue) with mandatory prompt upsampling (`art/LICENSES.md`).

### Changed

| PR | Where | What |
|---|---|---|
| (this PR, decisions 159 and 160) | `art/LICENSES.md`, `art/DIRECTION.md`, `art/render/src/open-state/`, `art/render/src/SOURCES.md`, `art/render/comfy_lane.py`, `art/render/flux3_klein.py`, `art/render/out/runs.json`, `dist/open-state/`, `dist/avatars/manifest.json`, `data/strategy.yaml`, `tools/build_skill.py`, `dist/`, `plugin/`, `decisions.md`, `CHANGELOG.md` | Switch maintainer stills to FLUX 3 Image Klein (`$0.00` HF PRO ZeroGPU + Comfy Cloud lanes, mandatory prompt upsampler); add lawyer-cleared character sheets and re-render **Ray Sunwalker (Jedidiah Openus)** (`seed=101`) and **Emperor Pimpletine (Darkth Closidius)** (`seed=202`) with `tools/navy_point.py` grading (`0` ink exemptions) and IPTC `trainedAlgorithmicMedia` XMP (`AISystemUsed="FLUX 3 Image Klein (Black Forest Labs)"`, `csart:ModelLicense="FLUX Kommunity License"`); bump `brandTag` to `v7.2.0` |

## [7.1.0] - 2026-12-30

First published v7 major release (remote tag `v7.0.0` on `6f1d5f0` was cancelled prior to publication with no GitHub Release). Ships Decision 156 (`#354`, breaking `resourzeus` -> `knowstor` character ID rename) alongside Decisions 155 (`#353`), 157 (`#356`), 158 (`#357`, **Rayla Sunstrider** & **Lord Silos** Open State echo mascots), guide/release doc sync (`#355`), Knowstor social nameplate repaint (`#358`), and the interactive `#open-state` Brand Guide section (`#357`) at `$0.00` extra billed across all lanes.

| Measure | `v6.1.0` | `v7.1.0` |
|---|---:|---:|
| Files in `dist/` (`dist/brand.json` downloads) | `481` (`476`) | `486` (`481`) |
| `dist/brand.json` SHA-256 | `90e11844...` | `2fbadcbc...` |
| Render spend (`art/fibo-calls.yaml`) | `117` of `1,950` | `119` of `1,950` (`+2` free calls, `$0.00`) |
| Billed in dollars across all lanes | `$0.00` | `$0.00` |

### Consumers must

- Pin signed tag `v7.1.0` in `brand.lock.json` and verify every pulled file's SHA-256 against `dist/brand.json` (`481` tracked downloads; SHA-256 `2fbadcbc194421cf9919ec2bccd707331e8875a4b60cf28d781562c45288c0f3`).
- **Decision 156 (`#354`, breaking ID rename)**: Migrate character ID lookups from `resourzeus` to `knowstor` in `dist/avatars/manifest.json` (`id`, `engineRepo`, URLs, and file paths), `data/world.yaml`, `data/team-scenes.yaml`, and `dist/brand.json` (`Colorado-Startups/knowstor`, `dist/avatars/knowstor-{512,1024}.png`, `dist/social/knowstor.jpg`). Byte-identical `dist/avatars/resourzeus-{512,1024}.png` and `dist/social/resourzeus.jpg` files remain in `dist/` as compatibility copies for direct file downloads.
- **Decision 155 (`#353`)**: Pull refreshed `dist/avatars/calendriel-{512,1024}.png` (sunlit silver-blonde starlight elf Portrait A) and updated `dist/avatars/manifest.json` (`brandTag: "v7.1.0"`).
- **Knowstor social card (`#358`, closes `#352`)**: Pull repainted `dist/social/knowstor.jpg` (and byte-identical `dist/social/resourzeus.jpg`).
- **Decision 157 (`#356`)**: Adopt the canonical Open State anchor statement, two-tier Light Side vs. Dark Side wording, parent-style Dark Side nudge, Prism color roles (zero new `brand_tokens.yaml` keys), `Open Alignment` status label, and strict legal-page exclusion (`/privacy/`, `/terms/`, `/code-of-conduct/`). Consumers reading `dist/brand.json` can now read the structured `open_state` object directly.
- **Decision 158 (`#357`)**: Optionally pull the two original Decision 70 Open State echo mascots: **Rayla Sunstrider** (`dist/open-state/light-side-512.png`, `0` ink exemptions) and **Lord Silos** (`dist/open-state/dark-side-512.png`, `0` ink exemptions), both graded through `tools/navy_point.py` with IPTC `trainedAlgorithmicMedia` XMP metadata.

### Changed

| PR | Where | What |
|---|---|---|
| `#357` (decision 158) | `art/render/fibo_cards.py`, `art/fibo-calls.yaml`, `data/strategy.yaml`, `dist/open-state/`, `tools/build_guide_data.py`, `guide/public/`, `dist/brand.json`, `dist/avatars/manifest.json`, `decisions.md`, `CHANGELOG.md` | Render **Rayla Sunstrider** & **Lord Silos** on `$0` free FIBO 2.0 ZeroGPU (`+2` calls, Bria attribution `200`, `0` ink exemptions, XMP embedded), export `open_state` to `dist/brand.json`, add the interactive `#open-state` section (with mascot medallions, copyable Prism swatches, and CVD filter support) to the brand guide, bump `brandTag` to `v7.1.0`, and prepare `v7.1.0` major release notes |
| `#358` (closes `#352`) | `dist/social/knowstor.jpg`, `dist/social/resourzeus.jpg`, `dist/brand.json`, `CHANGELOG.md` | Repaint Knowstor social card nameplate from `Resourzeus` to `Knowstor` at `$0.00` render spend preserving XMP provenance verbatim |
| `#356` (decision 157) | `decisions.md`, `data/strategy.yaml`, `data/voice.yaml`, `tokens/role-map.md`, `tools/build_skill.py`, `dist/brand.json`, `dist/skill/`, `plugin/` | Lock Open State Light Side vs. Dark Side two-tier wording, parent-style Dark Side nudge, Prism color package, trademark hygiene (`Open Alignment`), and legal-page exclusion |
| `#355` | `guide/public/index.html`, `art/DIRECTION.md`, `governance/releases/02-release-steps.md`, `CHANGELOG.md` | Sync seven-region copy, `fluxon-ridge` release doc link, and Decision 155 changelog |
| `#354` (decision 156) | `data/world.yaml`, `data/team-scenes.yaml`, `art/characters/manifest.yaml`, `dist/avatars/`, `dist/social/`, `dist/README.md`, `dist/brand.json`, `decisions.md` | Migrate canonical Knowstor slug and assets from `resourzeus` while keeping byte-identical `resourzeus-*` compatibility copies |
| `#353` (decision 155) | `dist/avatars/calendriel-{512,1024}.png`, `dist/avatars/manifest.json`, `tools/check_ink_exempt.json`, `dist/brand.json`, `decisions.md` | Redesign Calendriel gold-octagon portrait medallions to sunlit silver-blonde starlight elf Portrait A and remove her 2 obsolete ink exemptions |

## [6.1.0] - 2026-12-28

Minor display-rename release shipping Decision 154 at `$0.00` extra spend across all lanes: renames the `Resourzeus` Hero Agent display name to **Knowstor** (`Know + Nestor`, Keeper of Guides & Resources; **Knowstor App**), matching the locked 2-engine split and pairing with `Colorado-Startups/website#654` (`7498b527`), while keeping internal slugs, routes, repos, store IDs, and `dist/` asset paths (`resourzeus` / `resourzeus-app`) stable.

| Measure | `v6.0.0` | `v6.1.0` |
|---|---:|---:|
| Files in `dist/` (`dist/brand.json` downloads) | `481` (`476`) | `481` (`476`) |
| `dist/brand.json` SHA-256 | `9bbfba31...` | `90e11844...` |
| Render spend (`art/fibo-calls.yaml`) | `117` of `1,950` | `117` of `1,950` (`+0` calls, `$0.00`) |
| Billed in dollars across all lanes | `$0.00` | `$0.00` |

### Consumer migration notes

- Pin signed tag `v6.1.0` in `brand.lock.json` and verify every pulled file's SHA-256 against `dist/brand.json` (`476` tracked downloads; SHA-256 `90e118444b28e0e8dc8b3daed869531f9c924da0a98197a4e8604503db20b81b`).
- **Decision 154**: `Colorado-Startups/resourzeus` in `data/world.yaml` / `dist/brand.json` `characters`, `data/team-scenes.yaml` / `team_scenes` captions and alts, `art/characters/manifest.yaml`, `TRADEMARKS.md`, `dist/avatars/manifest.json` (`brandTag: "v6.1.0"`), and `dist/README.md` now carry display name **`Knowstor`** (`what`: `A blue-robed alpine wisdom sage of guides and startup resources`; updated `disclosure` covering guides, listing links, categories, and coverage).
- All internal identifiers remain unchanged: `social/resourzeus.jpg`, `avatars/resourzeus-{512,1024}.png`, `id: "resourzeus"`, `cast:` entries (`resourzeus`), `repo: "Colorado-Startups/resourzeus"`, routes (`/mcp/resourzeus`, `/resourzeus-app/`, `/connect/#resourzeus`), and store IDs (`org.coloradostartups.resourzeus`, `org.coloradostartups.resourzeusapp`).
- Note for `Colorado-Startups/website`: when bumping `brand.lock.json` from `v6.0.0` to `v6.1.0`, keep the `/agents/#resourzeus` anchor keyed by repo slug (`resourzeus`) rather than `c.name.toLowerCase()` and remove the temporary `CHARACTER_DISPLAY_OVERRIDES` entry once synced.

### Changed

| PR | Where | What |
|---|---|---|
| (this PR, decision 154) | `data/world.yaml`, `data/team-scenes.yaml`, `art/characters/manifest.yaml`, `TRADEMARKS.md`, `dist/avatars/manifest.json`, `dist/README.md`, `dist/brand.json`, `decisions.md`, `CHANGELOG.md` | Rename `Resourzeus` Hero Agent display name to `Knowstor` (Keeper of Guides & Resources) while keeping internal slugs and `dist/` asset paths (`resourzeus`) stable at `$0.00` Brand render spend |

## [6.0.0] - 2026-12-28

Major release shipping Decisions 151 (`#347`), 152 (`#348`), and 153 (`#349`) plus Dependabot Actions update `#340` at `$0.00` extra billed across all lanes: redesigns Assistwen's canonical Hero Agent medallions to feminine starlight-elf Portrait B with zero navy-floor exemptions, locks the 7 USGS-verified region names and Photonic Computer rename across `data/`, `tokens/`, `dist/`, and `plugin/`, and re-renders paintings, crests, flat navy seals, Rive scenes, social repo cards, 3D GLBs, and BT.709 LTX-2.5 motion clips for the 5 prioritized renamed regions on `$0` free lanes.

| Measure | `v5.13.0` | `v6.0.0` |
|---|---:|---:|
| Files in `dist/` (`dist/brand.json` downloads) | `481` (`476`) | `481` (`476`) |
| `dist/brand.json` SHA-256 | `2e2827e3...` | `9bbfba31...` |
| Locked regions (7 distinct landforms) | `7` (legacy slugs) | `7` (USGS-verified lineup) |
| Assistwen avatars (`dist/avatars/assistwen-{512,1024}.png`) | Legacy (`2` ink exemptions) | Portrait B (`0` ink exemptions) |
| Re-rendered renamed regions (`art/` + `dist/`) | `0` | `5` + `therma-mesa.glb` metadata refresh |
| `art/fibo-calls.yaml` (`2026-12`) | `94` of `1,950` | `117` of `1,950` (`+23`, `$0`) |
| HF PRO ZeroGPU (`paul-co-startups`) | `0 / 40` min | `20.6 / 40` min (`$2.00` credit untouched, recharge off, `$0.00` billed) |
| Meshy Pro included credits | `528` (after `website#639`) | `378` (`-150` across `5` GLBs, `$0` extra billed) |
| Billed in dollars across all lanes | `$0.00` | `$0.00` |

### Consumers must

- Pin signed tag `v6.0.0` in `brand.lock.json` and verify every pulled file's SHA-256 against `dist/brand.json` (`476` tracked downloads; SHA-256 `9bbfba31ec9995f2d286b2f215cd353d39fc5b7ef75ec0be2354b1355645b613`).
- **Decision 152 (`#348`)**: Migrate all 6 renamed region slugs, `dist/` paths (`crests/`, `regions/`, `social/`, `3d/`, `clips/`, `rive/`, `figma/` including 6 renamed `<slug>.tokens.json` files, `favicons/`, `emoji/`, `channels/`, `templates/`), Rive artboards (`Crest Fluxon Ridge`, `Crest Plasma Prairie`, `Crest Neuron Basin`, `Crest Graviton Upland`, `Crest Therma Mesa`, `Crest Zeolite Plateau`), `dist/tokens.json` (`region-<slug>`, `on-region-<slug>`, `region.*` modes, and `separation.{marks,pairs}`), `dist/tokens.css` (`--c-region-*`, `[data-region]`), `dist/tokens.tailwind.css`, `dist/tailwind.preset.js`, and `dist/map-style.json` (`1.2.0`) from `space-peak` -> `fluxon-ridge`, `fusion-canyon` -> `plasma-prairie`, `genome-basin` -> `neuron-basin`, `aero-plateau` -> `graviton-upland`, `therma-caldera` -> `therma-mesa`, `helios-mesa` -> `zeolite-plateau` (`photon-mountain` unchanged). Adopt **Photonic Computer** (`Photon Computer` -> `Photonic Computer`, keeping `Photon Mountain` and `Photon Core` unchanged), retire obsolete Fusion Canyon / Poudre Canyon disclaimers, and remove stale legacy region asset files after pulling.
- **Decision 153 (`#349`)**: Pull all refreshed assets for the 5 re-rendered regions (`plasma-prairie`, `zeolite-plateau`, `neuron-basin`, `fluxon-ridge`, `graviton-upland`) plus refreshed `dist/3d/therma-mesa.glb` (`asset.extras.coloradoStartups.source` updated from `outdoor-mesa` to `therma-mesa`), update `/credits/` and alt text so all 6 renamed region paintings are credited as FIBO 2.0 text-to-image (removing obsolete source-photo attributions), and ensure `fluxon-ridge` depicts Mesa Ridge and Austin Bluffs with strictly no Pikes Peak / Tava as decoration.
- **Decision 151 (`#347`)**: Pull redesigned `dist/avatars/assistwen-{512,1024}.png` (`fa46ca3c...`, `666362a4...`) and `dist/avatars/manifest.json` (`23c33d4a...`) showing feminine starlight-elf Portrait B (Ledger & Quill), byte-identical to `Colorado-Startups/website#639` with zero navy-floor ink exemptions.

### Changed

| PR | Where | What |
|---|---|---|
| `#349` (decision 153) | `art/render/`, `art/prompts/`, `art/direction/`, `art/rive/`, `data/world.yaml`, `templates/`, `dist/`, `plugin/`, `decisions.md` | Re-render hero paintings, crests, flat navy seals, Rive scenes, social repo cards, 3D GLBs, and BT.709 LTX-2.5 motion clips for `plasma-prairie`, `zeolite-plateau`, `neuron-basin`, `fluxon-ridge` (no Pikes Peak / Tava), and `graviton-upland` on `$0` free lanes; refresh `therma-mesa.glb` metadata; clear `#348` non-blocking follow-ups |
| `#348` (decision 152, closes `#345` and `#346`) | `data/`, `tokens/`, `art/`, `tools/`, `templates/`, `dist/`, `plugin/`, `decisions.md` | Lock all 7 USGS-verified region names and slugs plus the **Photonic Computer** rename (`photonic-computer#18`), retire obsolete Fusion Canyon / Poudre Canyon disclaimers, rename `dist/` and `art/` assets in place, and recompile 5 renamed Rive crest `.riv` binaries locally at `$0` |
| `#347` (decision 151) | `dist/avatars/assistwen-{512,1024}.png`, `dist/avatars/manifest.json`, `tools/check_ink_exempt.json`, `dist/brand.json`, `decisions.md` | Redesign Assistwen's canonical gold-octagon portrait medallions to feminine starlight-elf Portrait B and remove her 2 obsolete `frozen-character-avatar` ink exemptions |

### Maintenance

| PR | Where | What |
|---|---|---|
| `#340` | `.github/workflows/claude-review.yml`, `.github/workflows/scorecard.yml`, `.github/workflows/actions.lock` | Bump `anthropics/claude-code-action` from `v1.0.294` to `v1.0.296` and `github/codeql-action/upload-sarif` from `v4.39.5` to `v4.39.6` |

## [5.13.0] - 2026-12-27

Assumes canonical custody of all 10/10 approved `512 x 512` and `1024 x 1024` gold-octagon Hero Agent avatar PNGs and SHA-256 `dist/avatars/manifest.json` from `Colorado-Startups/character-kit` (BR-1, Decision 150; paired with `character-kit` CK-5), preserving all 20 PNGs byte-for-byte with zero pixel edits at `$0` spend.

| Measure | `v5.12.0` | `v5.13.0` |
|---|---:|---:|
| Canonical Hero Agent avatar PNGs (`dist/avatars/*.png`) | `0` | `20` (`10` x `512px`, `10` x `1024px`) |
| Avatar manifest (`dist/avatars/manifest.json`) | None | `schemaVersion: 1`, `canonicalRepo: Colorado-Startups/brand` |
| Render spend (`art/fibo-calls.yaml`) | `94` of `1,950` | `94` of `1,950` (`+0` calls, `$0` billed) |

### Consumer migration notes

- `Colorado-Startups/character-kit` (CK-5) drops its 20 local PNG binaries (~19 MB) and repoints `avatars/manifest.json` to `https://raw.githubusercontent.com/Colorado-Startups/brand/main/dist/avatars/<id>-{512,1024}.png` with identical SHA-256 checksums.
- Downstream consumers (including `Colorado-Startups/website`) may pin `brand.lock.json` to signed tag `v5.13.0` to consume `dist/avatars/*` and `dist/avatars/manifest.json` verified against `dist/brand.json`.

### Added

| PR | Where | What |
|---|---|---|
| (this PR, decision 150) | `dist/avatars/*.png`, `dist/avatars/manifest.json`, `tools/check_ink.py`, `tools/check_ink_exempt.json`, `dist/brand.json`, `dist/README.md`, `decisions.md`, `CHANGELOG.md` | Assume canonical custody of 10/10 Hero Agent `512px`/`1024px` avatar PNGs from `character-kit` byte-for-byte (BR-1, `$0` spend) |

## [5.12.0] - 2026-12-26

Adds 5 sunlit, hand-painted Colympus Karma Tier mascot portraits (`dist/karma-tiers/karma-tier-*.jpg`, `data/karma-tiers.yaml`, and `dist/brand.json` `karma_tiers`; Decision 149) following Brand v6 Prism art direction (`Aspen Gold`, `Bluebird`, `Meadow`, `Alpenglow`, `Red Rocks`) at `$0` billed across all lanes. All 5 passed `tools/navy_point.py` settling and `tools/check_ink.py --raster --block dist/karma-tiers` (`0` findings) with IPTC XMP AI-made provenance embedded (`trainedAlgorithmicMedia`, `FIBO 2.0 (Bria), briaai/Fibo-2.0-dev`, `Bria FIBO 2 Free plan`).

| Measure | `v5.11.0` | `v5.12.0` |
|---|---:|---:|
| Karma Tier mascot portraits (`dist/karma-tiers/*.jpg`) | `0` | `5` (`512 x 512`, `59` to `81 KB`) |
| `art/fibo-calls.yaml` (`2026-12`) | `88` of `1,950` | `94` of `1,950` (`+6` calls) |
| HF PRO ZeroGPU (`paul-co-startups`) | `0 / 40` min (`$2.00` credit) | `6.4 / 40` min (`$2.00` credit, `$0.00` billed) |
| Comfy Cloud credits | Signed out (`0` used) | Signed out (`0` used, `$0`) |
| Billed in dollars across all lanes | `$0` | `$0` |

### Consumer migration notes

- Consumers (including `Colorado-Startups/website`, `Colorado-Startups/leaderbeard`, and `Colorado-Startups/leaderbeard-app`) may pin `brand.lock.json` to signed tag `v5.12.0`, pull all 5 `dist/karma-tiers/karma-tier-*.jpg` assets (`karma-tier-titan`, `karma-tier-dwarf`, `karma-tier-gnome`, `karma-tier-gremlin`, `karma-tier-goblin`), emit `128w`, `256w`, and `512w` metadata-preserving WebPs, and refresh `dist/brand.json`.

### Added

| PR | Where | What |
|---|---|---|
| (this PR, decision 149) | `dist/karma-tiers/karma-tier-*.jpg`, `data/karma-tiers.yaml`, `art/render/karma_tiers.py`, `art/prompts/karma-tiers.txt`, `tools/build_guide_data.py`, `dist/brand.json`, `dist/README.md`, `art/render-queue.yaml`, `art/fibo-calls.yaml`, `decisions.md` | Add 5 sunlit Colympus Karma Tier mascot portraits (`512 x 512` JPEG, `$0` billed) |

## [5.11.0] - 2026-12-24

Adds 6 original sunlit startup-comedy tableaux starring the 10 Colympus Hero Agents (`dist/scenes/scene-*.jpg`, `data/team-scenes.yaml`, and `dist/brand.json` `team_scenes`; Decision 148, Board `#5`) at `$0` billed across all lanes: all 6 passed `tools/navy_point.py` settling and `tools/check_ink.py --raster --block dist/scenes` (`0` findings) with IPTC XMP AI-made provenance embedded (`trainedAlgorithmicMedia`, `FIBO 2.0 (Bria), briaai/Fibo-2.0-dev`, `Bria FIBO 2 Free plan`).

| Measure | `v5.10.0` | `v5.11.0` |
|---|---:|---:|
| Sunlit Hero Agents scene tableaux (`dist/scenes/*.jpg`) | `0` | `6` (`1200 x 800`, `254` to `349 KB`) |
| `art/fibo-calls.yaml` (`2026-12`) | `79` of `1,950` | `88` of `1,950` (`+9` calls) |
| HF PRO ZeroGPU (`paul-co-startups`) | `0 / 40` min (`$2.00` credit) | `11.0 / 40` min (`$2.00` credit, `$0.00` billed) |
| Comfy Cloud credits | Signed out (`0` used) | Signed out (`0` used, `$0`) |
| Billed in dollars across all lanes | `$0` | `$0` |

### Consumer migration notes

- Consumers (including `Colorado-Startups/website`) may pin `brand.lock.json` to signed tag `v5.11.0`, pull all 6 `dist/scenes/scene-*.jpg` assets (`scene-incubator-standup`, `scene-demo-day-pitch`, `scene-whiteboard-algorithm`, `scene-pearl-street-vc-room`, `scene-garage-server-crunch`, `scene-incubator-couch-group`), emit `800w` and `1200w` metadata-preserving WebPs, and refresh `dist/brand.json`.

### Added

| PR | Where | What |
|---|---|---|
| (this PR, decision 148) | `dist/scenes/scene-*.jpg`, `data/team-scenes.yaml`, `art/render/team_scenes.py`, `art/prompts/team-scenes.txt`, `tools/build_guide_data.py`, `dist/brand.json`, `dist/README.md`, `art/render-queue.yaml`, `art/fibo-calls.yaml`, `decisions.md`, `docs/brand-update-plan.md`, `docs/brand-update/progress.md` | Add 6 sunlit Colympus Hero Agents startup-comedy tableaux (`1200 x 800` JPEG, `$0` billed) |

## [5.10.0] - 2026-12-24

Renames all Colorado Startups AI characters (the 9 keepers and the 10 open-source project characters / Colympus teammates) from `"AI agent"` / `"AI agents"` / `"AI teammates"` to **"Hero Agents"** (singular **"Hero Agent"**; Decision 147) while keeping explicit AI-powered transparency and human-review disclosures on every character, keeping `/agents/` canonical, and leaving coding-agent governance docs untouched (`$0` extra spend).

### Consumer migration notes

- Consumers (including `Colorado-Startups/website` and all 7 region sites) should pin `brand.lock.json` to signed tag `v5.10.0` and refresh `dist/brand.json` (plus `plugin/` / skill exports).
- Update keeper and character disclosures to the canonical **Hero Agent** wording from `data/world.yaml` (`keepers.list` and `characters`), keep `/agents/` as the canonical route (optionally adding `/hero-agents` -> `/agents/` 301 redirect), and keep coding-agent governance lines as-is.

### Changed

| PR | Where | What |
|---|---|---|
| (this PR, decision 147) | `data/world.yaml`, `data/voice.yaml`, `data/strategy.yaml`, `data/architecture.yaml`, `data/words.yaml`, `art/keepers/*.yaml`, `art/direction/09-the-keepers.md`, `art/README.md`, `guide/public/index.html`, `tools/build_skill.py`, `CONTRIBUTING.md`, `.github/pull_request_template.md`, `governance/audit/{after,rubric}.yaml`, `dist/`, `plugin/` | Rename all 9 keepers and 10 project characters to Hero Agents / Hero Agent with explicit AI-powered disclosure wording |

## [5.9.0] - 2026-12-23

Completes sunlit BT.709 LTX-2.5 ambient hero video loop parity for all 7 Colorado regions (`dist/regions/*.jpg`, including `helios-mesa.jpg` from `v5.8.1`; Decision 146, `#331`, Board `#5`) at `$0` billed across all lanes: all 7 loops passed the frame check on seed `12` (`strength 1.4`, latent pins `8,-1`, `camera 0.0 px`, `correlation 0.976` to `0.997`, `largest_luma_step 0.16` to `0.34`), exported via `paul-co-startups/brand-clips` (free CPU), and passed BT.709/BT.601 navy-floor grading in `cloud-test` `grade-clips` [run `51496997374`](https://github.com/Colorado-Startups/brand/actions/runs/51496997374) (`0.00%` headroom lifting, `1` to `4` settle rounds, `140` to `466 KB`, patches <= `16 px`, worst frame `<= 0.0995%`) plus `clip-check` on PR `#331`.

| Measure | `v5.8.1` | `v5.9.0` |
|---|---:|---:|
| Files in `dist/` (`dist/brand.json` downloads) | `428` (`423`) | `449` (`444`) |
| Total ambient MP4/WebM loops (`dist/clips/*.mp4`) | `11` (`3` place + `8` crest) | `18` (`3` place + `7` region + `8` crest) |
| HF PRO ZeroGPU (`paul-co-startups`) | `2.4 / 40` min (`19:48 MT`) | `8.5 / 40` min (`19:59 MT`, `+6.1` min, `$0`) |
| Comfy Cloud credits | Signed out (`0` used) | Signed out (`0` used, `$0`) |
| Billed in dollars across all lanes | `$0` | `$0` |

### Consumer migration notes

- Consumers (including `Colorado-Startups/website`) may pin `brand.lock.json` to signed tag `v5.9.0`, add the 7 `dist/clips/region-*.{webm,mp4,json}` sets (`region-photon-mountain`, `region-fusion-canyon`, `region-space-peak`, `region-therma-caldera`, `region-helios-mesa`, `region-aero-plateau`, `region-genome-basin`), and refresh `dist/brand.json`.
- Pair each region loop with its matching `dist/regions/<region>.jpg` poster (`1280x640`, `4.04 s`, `97` frames at `24 fps`, muted, `bt709` limited range).

### Added

| PR | Where | What |
|---|---|---|
| `#331` (decision 146) | `dist/clips/region-*.{webm,mp4,json}`, `art/render/ltx_clips.py`, `decisions.md`, `dist/README.md`, `art/render-queue.yaml`, `dist/brand.json` | Add 7 sunlit BT.709 LTX-2.5 ambient hero video loops for all 7 Colorado regions (`140` to `466 KB` each, `$0` billed) |

## [5.8.1] - 2026-12-23

Republishes `v5.8.0` (Decision 145, `#327`) via `.github/workflows/release.yml` so the signed immutable release carries all four release assets (`brand-kit.zip`, `organizer-kit.zip`, `press-kit.zip`, `SHA256SUMS`). `dist/` and `plugin/` are identical to `v5.8.0` (`428` files, `423` downloads in `dist/brand.json`, `8` 3D GLBs, `$0` extra spend).

### Consumer migration notes

- Consumers (including `Colorado-Startups/website`) should pin `brand.lock.json` to signed tag `v5.8.1`, add `dist/3d/helios-mesa.glb` and `dist/3d/helios-mesa-poster.jpg`, and refresh `dist/regions/helios-mesa.jpg` and `dist/brand.json`.

### Fixed

| PR | Where | What |
|---|---|---|
| `#329` | `CHANGELOG.md` | Republish signed immutable release `v5.8.1` via `release.yml` only (after a manual `gh release create` raced with `release.yml` on `v5.8.0`) |

## [5.8.0] - 2026-12-23

Completes Helios Mesa's 7/7 Brand parity (Decision 145, `#327`, closing `#326` and `#295`) at `$0` billed across all lanes: replaces the leftover brachiosaur hero painting with a custom Grand Mesa / Colorado National Monument / Grand Valley solar & thermal painting (`seed 7`), aligns the social card plate to top-right open sky, rebuilds regional templates (`focus: 0.25`), ships the 3D solar falcon crest statue (`dist/3d/helios-mesa.glb` + poster, `30` included Meshy Pro monthly credits), updates `dist/README.md`, `data/architecture.yaml`, and `data/world.yaml`.

| Measure | `v5.7.0` | `v5.8.0` |
|---|---:|---:|
| Files in `dist/` (`dist/brand.json` downloads) | `426` (`421`) | `428` (`423`) |
| 3D crest statues (`dist/3d/*.glb`) | `7` | `8` (`+ helios-mesa.glb`, 7/7 regions + master) |
| Monthly FIBO calls (`2026-12`) | `77 / 1950` | `79 / 1950` (`+2`, `$0`) |
| Meshy Pro included credits | `780` (`630` monthly + `150` permanent) | `750` (`600` monthly + `150` permanent, `-30`) |
| Billed in dollars across all lanes | `$0` | `$0` |

### Consumer migration notes

- Consumers (including `Colorado-Startups/website`) should pin `brand.lock.json` to signed tag `v5.8.0`, add `dist/3d/helios-mesa.glb` and `dist/3d/helios-mesa-poster.jpg`, and refresh `dist/regions/helios-mesa.jpg` and `dist/brand.json`.
- Helios Mesa now has full 7/7 3D crest statue parity; consumers can remove the 2D crest fallback.

### Added

| PR | Where | What |
|---|---|---|
| `#327` (decision 145, closes `#295`) | `dist/3d/helios-mesa.{glb,-poster.jpg}`, `art/render/statues.py`, `dist/README.md` | Add Helios Mesa 3D solar falcon crest statue (`2,980,852` bytes, `30,000` triangles, `check_glb` clean, `30` included Meshy Pro monthly credits) and poster (`37 KB`) |

### Changed

| PR | Where | What |
|---|---|---|
| `#327` (decision 145, fixes `#326`) | `art/render/region_art.py`, `art/render/fibo_cards.py`, `dist/regions/helios-mesa.jpg`, `dist/social/helios-mesa.jpg`, `templates/kit.yaml`, `dist/templates/`, `data/architecture.yaml`, `data/world.yaml`, `art/prompts/`, `art/render-queue.yaml`, `dist/brand.json`, `plugin/` | Replace legacy `outdoor-mesa.jpg` brachiosaur painting on Helios Mesa with custom Grand Mesa / Grand Valley solar & thermal painting (`seed 7`), add top-right social plate alignment (`REPO_CARD_ALIGN`), lower cover `focus` to `0.25`, and update stale placeholder notes |

## [5.7.0] - 2026-12-23

Bundles Decisions 143 and 144 at `$0` billed across all lanes: ships six `L0`-`L5` founder ascent vector SVG crest badges (`#317`), U40 per-feature quality tabs (`#314`), a cross-worktree atomic lock in `tools/fibo_budget.py` (`#318`), the 10/10 3D character manifest (`#320`), and the `$0` ZeroGPU custom region art pass for Helios Mesa, Therma Caldera, and Aero Plateau (`#321`, `#295`), plus doc and prose cleanup (`#310`, `#312`, `#313`, `#315`, `#319`, `#322`).

| Measure | `v5.6.1` | `v5.7.0` |
|---|---:|---:|
| Files in `dist/` (`dist/brand.json` downloads) | `413` (`408`) | `426` (`421`) |
| Rive scenes (`dist/rive/*.riv`) | `11` | `12` (`+ crest-helios-mesa`) |
| Cinemagraph crest loops (`dist/clips/crest-*.mp4`) | `7` | `8` (`+ crest-helios-mesa`, `11` clips total) |
| Founder ascent SVG badges (`dist/crests/ascent/*.svg`) | `0` | `6` (`L0`-`L5`) |
| Billed in dollars across all lanes | `$0` | `$0` |

### Consumer migration notes

- Consumers (including `Colorado-Startups/website`) should pin `brand.lock.json` to signed tag `v5.7.0`, add `dist/rive/crest-helios-mesa.{riv,json,-poster.jpg}` and `dist/clips/crest-helios-mesa.{webm,mp4,json,-poster.jpg}`, and refresh `dist/crests/helios-mesa-512.png`, `dist/regions/{therma-caldera,aero-plateau}.jpg` (`aero-plateau.jpg` is absent from `website`'s prior `brand.lock.json` and should be added there), `dist/rive/crest-therma-caldera.json`, `dist/favicons/helios-mesa/favicon.ico`, and `dist/brand.json` (plus `dist/crests/ascent/*.svg` when upgrading from `v5.6.1`).
- `dist/3d/helios-mesa.glb` remains deferred (optional 35 included Meshy Pro credits on `#295`); consumers keep the 2D solar falcon crest fallback.

### Added

| PR | Where | What |
|---|---|---|
| `#314` | `quality/`, `docs/brand-update/units/U40.md` | Add U40 per-feature quality, speed, and consumption tabs |
| `#317` (decisions 131, 143) | `logo/ascent/`, `dist/crests/ascent/`, `data/world.yaml`, `dist/brand.json`, `guide/public/guide.js`, `tools/build_guide_data.py` | Add six `L0`-`L5` founder ascent vector SVG crest badges with byte-parity and tier-name checks |
| `#320` | `art/characters/manifest.yaml`, `art/fibo-calls.yaml` | Add 10/10 3D character manifest and reconcile 2 FIBO 2.0 calls (`2026-12: 71 -> 73`) |
| `#321` (decision 144, `#295`) | `dist/crests/helios-mesa*`, `dist/rive/crest-helios-mesa*`, `dist/clips/crest-helios-mesa*`, `dist/regions/{therma-caldera,aero-plateau}.jpg`, `dist/social/{therma-caldera,aero-plateau}.jpg`, `dist/favicons/helios-mesa/`, `dist/emoji/`, `dist/channels/`, `dist/templates/`, `art/fibo-calls.yaml`, `data/world.yaml`, `dist/brand.json`, `plugin/` | Ship `$0` ZeroGPU custom region art pass for Helios Mesa (solar falcon crest, seal, Rive scene, Cinemagraph loop, derived kits), Therma Caldera, and Aero Plateau hero paintings (`+4` FIBO calls, `2026-12: 73 -> 77 / 1950`; HF ZeroGPU `5.2 -> 9.0 / 40 min`; `$0` billed) |

### Changed

| PR | Where | What |
|---|---|---|
| `#310` | `docs/brand-update-plan.md`, `docs/brand-update/progress.md` | Sync plan and progress to signed `v5.6.1` |
| `#312` | `data/voice.yaml`, `data/words.yaml`, `baseline/v2/voice.md`, `LICENSING.md`, `NOTICE`, `tools/build_skill.py`, `dist/brand.json`, `dist/skill/`, `plugin/` | Remove robotic marketing copy and prose-policing rules |
| `#313` | `docs/brand-update/` | Remove stale `v5.0.0` handoff steps after `v5.6.1` |
| `#315` | `docs/brand-update/progress.md` | Mark `49/49` units complete after U40 (`#314`) |
| `#319` | `docs/brand-update/progress.md` | Record `L0`-`L5` ascent badges (`#317`) complete |
| `#322` | `docs/brand-update-plan.md`, `docs/brand-update/progress.md` | Sync plan and progress to `#320` and `#321` (Decision 144) |

### Fixed

| PR | Where | What |
|---|---|---|
| `#318` (closes `#316`) | `tools/fibo_budget.py` | Add cross-worktree atomic lock for concurrent `fibo_budget.py` reservations |

## [5.6.1] - 2026-12-22

Patch release on `v5.6.0` at `$0` extra spend: publishes the compiled Guildalf `keeper-communitas.riv` scene (`#306`), records the Unit U42 final scan and fixes the `quality/process.html` favicon (`#304`), unifies `AGENTS.md` with Decision 22 style guidance and modernized governance docs (`#305`), and bumps `transformers` to `5.25.0` in `art/render/space/requirements.txt` (`#307`).

### Consumer migration notes

- Consumers pinned to `v5.6.0` or commit `ce98575` (including `Colorado-Startups/website`) should update `brand.lock.json` to signed tag `v5.6.1` and sync the updated `dist/brand.json` (plus `dist/rive/keeper-communitas.*` when upgrading from `v5.6.0`).

### Fixed

| PR | Where | What |
|---|---|---|
| `#304` (closes `#149`) | `docs/brand-update/units/U42.md`, `docs/brand-update/progress.md`, `docs/brand-update-plan.md`, `.github/workflows/pages.yml` | Record final U42 scan report for `v5.6.0` and inject `<link rel="icon" href="/brand/favicon.ico" sizes="32x32">` into `site/quality/process.html` |
| `#307` | `art/render/space/requirements.txt` | Bump `transformers` from `5.21.1` to `5.25.0`, clearing Dependabot alert `#2` (`CVE-2026-145808`) |

### Changed

| PR | Where | What |
|---|---|---|
| `#305` | `AGENTS.md`, `CLAUDE.md`, `data/`, `dist/brand.json`, `dist/skill/`, `plugin/skills/`, `governance/`, `quality/`, `tools/` | Unify `AGENTS.md`, align em-dash style guidance with Decision 22 (retiring `tools/check_dashes.py`), modernize governance docs, and rebuild `dist/brand.json` and the brand skill |
| `#306` (closes `#300`) | `dist/rive/keeper-communitas.riv`, `dist/rive/keeper-communitas-poster.jpg`, `dist/rive/keeper-communitas.json`, `art/rive/frame-check.json`, `dist/brand.json` | Publish compiled Guildalf `keeper-communitas.riv` (`272,321 B`, 5/5 states verified) |

## [5.6.0] - 2026-12-22

Bundles Decisions 137 to 142 at `$0` extra spend: expands the brand to `413` `dist/` files (`408` tracked downloads), `7` locked regions (`Therma Mesa` renamed to `Therma Caldera`, plus `Helios Mesa`), `10` active brand characters (`agents_page: true`), and `9` registered AI keepers, retires `Claudius` to `SoulCraft-Org/tekton`, reconciles character art under one source-of-truth pipeline, and includes dependency maintenance (`#277`, `#293`, `#298`).

| Measure | `v5.5.0` | `v5.6.0` |
|---|---:|---:|
| Files in `dist/` (`dist/brand.json` downloads) | `382` (`377`) | `413` (`408`) |
| Locked regions | `6` | `7` (`Therma Caldera`, `+ Helios Mesa`) |
| Active brand characters (`agents_page: true`) | `7` | `10` (`+ Calendriel`, `+ Resourzeus`, `+ Leaderbeard`, `+ Gameia`, `- Claudius` retired) |
| Registered AI keepers (`data/world.yaml`) | `3` | `9` (`+ Ascendus`, `+ Venturus`, `+ Sponsorus`, `+ Mentorus`, `+ Eventus`, `+ Perkus`) |
| Billed in dollars across all lanes | `$0` | `$0` |

### Consumer migration notes

- Shipped as `v5.6.0` per owner directive (`Colorado-Startups/website` already tracks commit `34f8ecf` with `therma-caldera`). Consumers upgrading from `v5.5.0` should update `brand.lock.json` and replace the `36` renamed `therma-mesa` `dist/` paths with `therma-caldera` (`Decision 140`, `#294`).
- Update Space Peak's map fill from `bluebird.glow` to `columbine.glow` (`#B296FF`); `bluebird` now belongs to `helios-mesa` (`Decision 140`, `#294`).
- Remove `Claudius` from active Brand character listings (`SoulCraft-Org/tekton`, `Decision 142`, `#302`).

### Added

| PR | Where | What |
|---|---|---|
| `#282` (decision 137) | `decisions.md`, `TRADEMARKS.md`, `data/words.yaml` | Register `Calendriel` / `Calendriel App` and expand the `data/words.yaml` franchise gate |
| `#284` (decision 138) | `decisions.md`, `data/world.yaml`, `TRADEMARKS.md`, `dist/brand.json`, skill exports | Register `Leaderbeard` / `Leaderbeard App` and leaderboard AI keepers `Ascendus`, `Venturus`, and `Sponsorus` |
| `#286` (decision 139) | `decisions.md`, `TRADEMARKS.md` | Register `Resourzeus` / `Resourzeus App` |
| `#287`, `#288` | `data/world.yaml`, `dist/social/calendriel.jpg`, `dist/social/resourzeus.jpg`, `dist/brand.json` | Render and navy-point grade `Calendriel` and `Resourzeus` social cards and enable both with `agents_page: true` |
| `#290` | `data/world.yaml`, `dist/social/gameia.jpg`, `dist/brand.json` | Register `Gameia` (`ga-MAY-uh`) character and graded social card |
| `#294` (decision 140) | `data/world.yaml`, `data/architecture.yaml`, `data/map-style.yaml`, `data/emoji.yaml`, `tokens/`, `dist/` | Rename `Therma Mesa` to `Therma Caldera` (`thermacaldera.co`) and add 7th region `Helios Mesa` (`heliosmesa.co`) with Bluebird palette, crests, social card, tokens, and `dist/` outputs |

### Changed

| PR | Where | What |
|---|---|---|
| `#289` | `data/world.yaml`, `dist/brand.json` | Sync Fusion Canyon (`+Greeley`) and Therma Mesa (`+Bayfield`, `+Ignacio`) cities |
| `#291`, `#292` | `CLAUDE.md`, `GOVERNANCE.md`, `MAINTAINERS.md` | Update work-tracking workflow and Devin seat alignment |
| `#296`, `#297` | `decisions.md`, `data/`, `dist/skill/`, `plugin/skills/` | Retire Decision 106, remove remaining active citations, and rebuild the brand skill |
| `#301` (decision 141) | `data/world.yaml`, `dist/social/`, `dist/website/`, `art/rive/keeper-communitas/`, `dist/rive/keeper-communitas-poster.jpg`, `dist/brand.json` | Reconcile Linken, Guildalf (`communitas`), Resourzeus, and Leaderbeard art under the single-source-of-truth pipeline; promote `Leaderbeard` (`agents_page: true`); update `art/rive/keeper-communitas/` RML and poster (`.riv` publish tracked in `#300`) |
| `#302` (decision 142) | `data/world.yaml`, `TRADEMARKS.md`, `dist/brand.json`, `dist/skill/`, `plugin/skills/` | Retire `Claudius` from active Brand characters (transferred to `SoulCraft-Org/tekton`, leaving 10 active characters) and register AI keepers `Mentorus`, `Eventus`, and `Perkus` (`9` keepers total) |
| `#277`, `#293`, `#298` | `.github/workflows/`, `art/render/ltx-space/requirements.txt` | Bump GitHub Actions workflow dependencies (`#277`, `#293`) and `diffusers` (`>=0.42.0`), `huggingface_hub` (`>=2.4.0,<3.0`), and `transformers` (`5.15.0` to `5.25.0`) (`#298`) |

## [5.5.0] - 2026-12-11

Enables `Legallas` (`Colorado-Startups/legallas`, decision 64, `#278`) with `agents_page: true` in `data/world.yaml` and rebuilds `dist/brand.json` so `/agents/` lists all 7 open-source characters.

| Measure | `v5.4.0` | `v5.5.0` |
|---|---:|---:|
| Brand characters flagged on `/agents/` (`agents_page: true`) | `6` | `7` (`+ Legallas`) |

### Changed

| PR | Where | What |
|---|---|---|
| `#278` (decision 64) | `data/world.yaml`, `dist/brand.json` | Set `Legallas` `agents_page: true`, update `agents_page_note` (`Colorado-Startups/legallas` public since `2026-11-17`), and regenerate `dist/brand.json` via `tools/build_guide_data.py` |

## [5.4.0] - 2026-12-10

Adds `Assistwen` (`Colorado-Startups/assistwen`, decision 135, `#269`) and `Perkules` (`Colorado-Startups/perkules`, decision 136, `#274`) with `agents_page: true` and ships navy-point graded social cards `dist/social/assistwen.jpg` and `dist/social/perkules.jpg`.

| Issue | Decision | Change |
|---|---|---|
| `#269`, `#274` | `135`, `136` | Render and navy-point grade `dist/social/assistwen.jpg` and `dist/social/perkules.jpg`, register `Assistwen` and `Perkules` in `data/world.yaml` with `agents_page: true`, update `dist/README.md`, and rebuild `dist/brand.json` and `dist/skill/` |

## [5.3.2] - 2026-12-10

Unifies the community AI keeper display identity under `Guildalf` (decision 134, `#271`) while keeping internal `id: communitas` and portraits unchanged at `$0` spend, and records decision 135 (`#272`) renaming `Mailadriel` / `Mailadriel App` to `Assistwen` / `Assistwen App`.

| PR | Decision | Change |
|---|---|---|
| `#271` | `134` | Retire the `Communitas` keeper display name across `data/`, `art/`, `guide/`, `TRADEMARKS.md`, and `dist/brand.json` while keeping internal `id: communitas` (`dist/website/communitas*.png`, `dist/rive/keeper-communitas.*`) at `$0` spend |
| `#272` | `135` | Rename `Mailadriel` / `Mailadriel App` to `Assistwen` / `Assistwen App` (`org.coloradostartups.assistwenapp`) in `decisions.md` and `TRADEMARKS.md` (deferred from `data/world.yaml` pending `dist/social/assistwen.jpg`, `#269`) |

## [5.2.0] - 2026-12-10

Adds Guildalf (`Colorado-Startups/guildalf`, decision 132) with its `/agents/` flagship card active (`agents_page: true`) and renders `dist/social/guildalf.jpg` graded through `tools/navy_point.py`.

## [5.1.0] - 2026-12-10

Adds Webseidon (`Colorado-Startups/webseidon`, decision 130) with its `/agents/` flagship card active (`agents_page: true`), and records decision 131 (canonical `L0` to `L5` founder tiers, resetting `Sparks` community karma, updated regional co-brand line, concise 5-tab top navigation, and `/perks/` as the canonical Credits route).

| Measure | `v5.0.0` | `v5.1.0` |
|---|---:|---:|
| Brand characters flagged on `/agents/` (`agents_page: true`) | `2` (`Claudius`, `Linken`) | `3` (`Claudius`, `Linken`, `Webseidon`) |
| Shipped character cards (`dist/social/`) | `3` | `4` (`+webseidon.jpg`) |

### Added

| PR | Where | What |
|---|---|---|
| #263 (decision 130) | `data/world.yaml`, `dist/social/webseidon.jpg`, `dist/README.md`, `decisions.md` | Registered `Webseidon` (`web-SY-dun`) open-source character and graded social card after transfer from `SoulCraft-Org/lighthouse` (`#262`) |

### Changed

| PR | Where | What |
|---|---|---|
| #264 (decision 131) | `decisions.md`, `data/voice.yaml` | Recorded `L0` to `L5` founder tiers, `Sparks` community karma, co-brand display line, 5-tab top navigation, and `/perks/` Credits route |
| release prep | `data/world.yaml`, `dist/brand.json`, `CHANGELOG.md` | Enabled `Webseidon` (`agents_page: true`) for `/agents/` and consumer `brand.lock.json` adoption (`website#231`) |

## [5.0.0] - 2026-12-09

Gate R passes on `v5.0.0` (decisions 67 to 129, `$0` billed across every lane): the Land of Light brand architecture, 6 locked regions under 100 sq mi, 378 shipped `dist/` assets (`373` tracked downloads), 5 public editable templates in `#templates`, 8 Figma DTCG token files, and 3 immutable release kits (`brand-kit.zip`, `organizer-kit.zip`, `press-kit.zip` with `SHA256SUMS`).

| Measure | `v4.5.0` | `v5.0.0` |
|---|---:|---:|
| Files in `dist/` (`dist/brand.json` downloads) | `59` (`57`) | `378` (`373`) |
| Locked regions (`< 100 sq mi`, soft `<= 8` road target) | `3` | `6` (live `.co` domains) |
| Region repo social cards | `3` | `6` |
| 3D `.glb` crests · Rive `.riv` replay scenes | `0 · 0` | `7 · 11` |
| Editable public templates (`#templates`) · Figma DTCG token files | `0 · 0` | `5 · 8` |
| Immutable release kits attached (`release.yml`) | `0` | `3` (`+ SHA256SUMS`) |
| Billed in dollars across all AI & cloud lanes | `$0` | `$0` |

### Consumers must

- Pin `v5.0.0` in `brand.lock.json` and check every pulled file against its sha256 in `dist/brand.json` (`373` downloads, decision 10).
- Use the Land of Light light-only palette: white grounds, State Navy `#001970` darkest color, zero black except outside partner logos shown as sent (decisions 68, 69, 75, 98).
- Adopt the 6 locked regions and live `.co` domains (`photon-mountain` `photonmountain.co`, `fusion-canyon` `fusioncanyon.co`, `space-peak` `spacepeak.co`, `therma-mesa` `thermamesa.co`, `aero-plateau` `aeroplateau.co`, `genome-basin` `genomebasin.co`; `biosciencebasin.co` 301-redirects to `genomebasin.co`; decisions 105, 125) plus `< 100 sq mi` major-road loop boundaries (`website#224`, decisions 127 to 129).
- Rank region figures `#1` to `#6` by verifiable activity (`Score = Startups + Investors + Upcoming Events + Non-Investor Resources`), keeping newcomer first-steps checklists and honor cards unranked (decision 126).
- Pull all 6 region repo social cards (`dist/social/*.jpg`, including `genome-basin.jpg`, `aero-plateau.jpg`, `therma-mesa.jpg`) and rebuilt Solarpunk Frontier place art (`space-peak.jpg` shows Cheyenne Mountain, never Pikes Peak/Tava; `#239`, `#252`).
- Pull rebuilt `dist/clips/photonics.*`, `fusion.*`, `space.*` (camera-locked, decision 119), pair every crest loop with `dist/clips/crest-*-poster.jpg` (decision 121), and pull `dist/rive/*.riv` + `*.json` for working native `replay` (`#242`, closes `#227`).
- Show photo and region painting credit lines from `dist/photos/credits.json` and kit `fact-sheet.md` (CC BY 3.0/2.0 required); note the 2014 shield and all derived Colorado Startups marks are CC0 1.0 (`#241`, decision 124).

### Added

| PR | Where | What |
|---|---|---|
| #256 (`#151`) | `templates/kit.yaml`, `tools/build_guide_data.py`, `dist/brand.json`, `guide/public/`, `docs/brand-update/units/U41.md` | Five public editable templates (Google Slides copy link, Canva Deck `#254` fixed, Canva Social, Canva Event Cover, and Adobe Express remix) wired into `#templates` (`$0` spend) |
| #251, #253 | `docs/`, `data/strategy.yaml` | `v5.0.0-rc.2` release proof + Luma `og:image` verification (`#226` closed) and 2026 strategy `state_of` pillar proofs refresh |

### Changed

| PR | Where | What |
|---|---|---|
| #257 (decision 127) | `decisions.md`, `data/world.yaml`, `data/architecture.yaml` | Locked all 6 region loops under `100 sq mi` (`0.75` to `1.05x` Silicon Valley) and centered Genome Basin on central Aurora (`CU Anschutz` / `Fitzsimons`), synced with `website#217` (`032238c`) |
| #259 (decision 128) | `decisions.md`, `data/world.yaml` | Recorded major-road loop refinements and continuous Central I-70 across Denver (`website#222` `7416a6b`) |
| #260 (decision 129) | `decisions.md`, `data/world.yaml` | Recorded soft `<= 8` major-road loop target under `100 sq mi` (`website#224` `15d8dd9`, closing `website#219`; `Therma Mesa` `71 sq mi` 7 roads, `Genome Basin` `76 sq mi` 8 roads, `Aero Plateau` `96 sq mi` 8 roads, `Photon Mountain` `99 sq mi` 10 roads, `Space Peak` `89 sq mi` 5 roads, `Fusion Canyon` `81 sq mi` 6 roads) |
| #255, #258 | `README.md`, `docs/`, `governance/owners/02-paul-s-queue.md`, `CHANGELOG.md` | Synced Brand Wiki & Project Board `#5` links, marked `U41` Done (`#91` closed, `#248` deferred post-`v5.0.0`, Figma `$0` Starter), and closed completed items in Paul's queue |

## [5.0.0-rc.3] - 2026-12-09

Region figures become a ranked, friendly competition by verifiable activity (decision 126, #250). The three missing region repo social cards ship at $0 from committed region paintings, and the long boilerplate names Durango.

| Measure | `rc.2` | `rc.3` |
|---|---|---|
| Files in `dist/` | 375 | 378 |
| Region repo social cards | 3 | 6 |
| Ranking rule for region figures | Never ranked | Ranked `#1` to `#6` by verifiable activity |
| New render calls | 0 | 0 |

### Added

| Where | What |
|---|---|
| `dist/social/genome-basin.jpg`, `dist/social/aero-plateau.jpg`, `dist/social/therma-mesa.jpg` | Region repo social cards composed locally from `dist/regions/*.jpg` with source XMP preserved, navy-point graded, raster check clean (#250) |

### Changed

| Where | What |
|---|---|
| `data/voice.yaml`, `decisions.md` | Decision 126: regions rank `#1` to `#6` by verifiable activity (`Score = Startups + Investors + Upcoming Events + Non-Investor Resources`); first steps and honor cards keep their no-points, no-ranks rules; long boilerplate updates `Grand Junction` to `Durango` |
| `art/render/fibo_cards.py`, `art/render-queue.yaml`, `dist/README.md` | `REPO_CARDS` and `repo_cards()` add `genome-basin`, `aero-plateau` and `therma-mesa` with `--cards-only` filtering so `rc.2` Solarpunk cards stay untouched |

## [5.0.0-rc.2] - 2026-12-09

Brand assets audit sweep and the `v5.0.0-rc.2` release ($0 spend).

| Measure | `rc.1` | `rc.2` |
|---|---|---|
| Files in `dist/` | 371 | 375 |
| Locked 6 regions and live `.co` domains | 3 sites (old slugs) | 6 sites: genomebasin.co, aeroplateau.co, thermamesa.co (decision 125) |
| Stale pre-Solarpunk repo social cards | 4 | 0 |
| CC BY region credits and URIs in release kits | 0 | 2 of 2 (plus 4 public domain) |
| 2014 shield and derived marks licence | Reserved exception | CC0 1.0 (decision 124) |
| Rive scenes supporting native `replay` | 0 of 11 | 11 of 11 (#227) |
| Undocumented shipped `dist/` folders in `dist/README.md` | 5 | 0 |

### Consumers must
- Re-pull `dist/social/space-peak.jpg`, `fusion-canyon.jpg`, `photon-mountain.jpg` and `startup-credits.jpg`: Solarpunk Frontier art with exact source XMP; Space Peak shows Cheyenne Mountain, never Pikes Peak/Tava (#239).
- Re-pull `dist/rive/*.riv` and `*.json` for working native `replay` state transitions (#242, closes #227).
- Pull release kits from `v5.0.0-rc.2` for complete CC BY 3.0/2.0 region painting credits and licence URIs in `fact-sheet.md` (#240).
- Update `bioscience-basin` to `genome-basin`, `aerospace-ridge` to `aero-plateau` and `outdoor-mesa` to `therma-mesa` (Durango and Southwest Colorado) across `brand.lock.json`, `[data-region]` selectors, maps and assets, and wire the three new `.co` domains (`biosciencebasin.co` 301-redirects to `genomebasin.co`) (#249, decision 125).

### Added

| PR | Where | What |
|---|---|---|
| #226 | `dist/channels/luma-sharing-1200x630.png`, `templates/symbols.py` | Luma social sharing preview, filled through the social-landscape template, never the blank file |

### Changed

| PR | Where | What |
|---|---|---|
| #239 (#234) | `dist/social/`, `art/render/fibo_cards.py` | The four repo social cards rebuilt on Solarpunk Frontier art with exact source XMP; Colorado Springs exports from `PLACE_ART` |
| #241 (#236, decision 124) | `LICENSING.md`, `TRADEMARKS.md`, `NOTICE`, `decisions.md` | The 2014 shield and every derived mark move to CC0 1.0; exception rows for the Rive runtime, Meshy 3D, Rive animations and CC BY photos |
| #243 (#238) | `dist/README.md`, root, art, data, governance and tools docs, `tools/build_skill.py` | Visual-first documentation sync: every shipped `dist/` folder documented, render queue current, the skill's file map complete |
| #249 (#247, decision 125) | `data/`, `tokens/`, `dist/`, `art/`, `templates/`, `tools/` | Three regions renamed: Genome Basin (Fitzsimons and CU Anschutz corridor), Aero Plateau (DIA and Watkins through Aurora to Centennial), Therma Mesa (Durango and Southwest Colorado); three live `.co` domains wired; the 7-site QR sheet lays out in 2 rows; `dist/`, the 11 Rive scenes and the skill rebuilt ($0 spend; #248 tracks the optional Therma Mesa art refresh) |

### Fixed

| PR | Where | What |
|---|---|---|
| #240 (#235) | `tools/build_kits.py` | Kit fact sheets bracket licence and source URLs, so Wikimedia underscores never read as italics; CC BY 3.0/2.0 credits complete |
| #242 (#227) | `art/rive/`, `dist/rive/` | All 11 scenes replay natively: idle or drift exits to rest, `replay` returns and moves pixels, proven frame by frame |
| #244 (#237) | `guide/` | Seals, icons, motion and 3D section; lockup sheet with accessible measures; `replay` wired natively with mid-play reset, boolean restore and reduced-motion handling |

## [5.0.0-rc.1] - 2026-12-07

Gate RC passes: rasters pass, the 3D crests load, and the clips pass the frame check. The three place clips pass with the still pinned (decision 119, #218). Every crest loop and Rive scene has a poster taken from its own file, the guide plays the 11 Rive scenes, and the 7 GLBs load (decision 121, #225). This is the first release the workflow publishes with its kits attached (decision 122, #223).

| Measure | `beta.1` | `rc.1` |
|---|---|---|
| Files in `dist/` | 353 | 371 |
| Posters: crest loops · Rive scenes | 0 · 0 | 7 · 11 |
| Place clips that pass the frame check | not checked | 3 of 3 |
| Kits on the release | 0 (#216) | 3, with `SHA256SUMS` |

### Consumers must
- Re-pull `dist/clips/photonics.*`, `fusion.*` and `space.*`: each is rendered again from its current painting, with the camera held still (decision 119, #207). Each record's `files` gives the new bytes and sha256.
- Show each crest loop with its `dist/clips/crest-*-poster.jpg` as the poster, so no dark box shows before the first frame (decision 121, #210).

### Added

| PR | Where | What |
|---|---|---|
| #225 (decision 121; closes #210, #219) | `dist/clips/crest-*-poster.jpg`, `dist/rive/*-poster.jpg`, `guide/`, `tools/grade_clips.py`, `art/rive/posters.py` | Crest loop posters, 7 of 7, each its graded MP4's frame 0. Rive scene posters, 11 of 11. The guide plays the 11 `.riv` files in Rive's own web runtime, and the 7 GLBs load. Proof: `docs/brand-update/units/RC1.md` |

### Changed

| PR | Where | What |
|---|---|---|
| #218 (U25, decision 119, #207) | `dist/clips/` | The three place clips, rendered from the current paintings with the still pinned at latent frames 8 and -1 |
| #212 (U25, decision 119) | `art/render/ltx_clips.py`, `art/render/ltx-space/app.py` | The frame check reads 2:1 tiles and gates the place clips too; export refuses a clip with no passing check; the Space can pin the still |
| #215 (decision 120), #222 (#217) | `art/render/comfy_lane.py`, `art/render/comfy/`, `art/render/space/app.py`, `art/LICENSES.md` | Comfy Cloud is render lane 2: open-weight FIBO 2.0 and LTX-2.5 on plan credits, stopped at 210. One parity icon sheet, 13 credits, nothing shipped |
| #213 | `quality/config.json` | Pylon's Credits tab, the Consumption pack |
| #220, #224, #228, #229, #230 | docs | Progress to 38 of 46 with U32 done, the wrap-up handoff, and progress and plan at `rc.1` |

### Fixed

| PR | Where | What |
|---|---|---|
| #223 (decision 122, #216) | `.github/workflows/release.yml`, `governance/releases/02-release-steps.md` | A signed tag's push makes the release: a draft, then the kits, then publish, so the kits attach while immutable releases stay on. The maintainer pushes the tag only. `beta.1` keeps no kits |
| #223 (decision 122, #214) | `art/render/ltx_clips.py`, `tools/verify.sh` | `frames`, `check` and `export` act on the newest `runs.json` row for a clip and seed, with a self-test in `verify.sh` |

## [5.0.0-beta.1] - 2026-12-07

Gate B1 passes: Paul's picks are in (decisions 88, 105 and 111), the symbols pass the raster check (decision 90, #208), and the templates are rebuilt in six regions (decision 112). Six regions ship, each with its crest, painting, templates, crest loop and 3D crest (decision 105). Photos of real Colorado ship (decision 108). Every release now attaches three kits (decision 116).

| Measure | `alpha.7` | `beta.1` |
|---|---|---|
| Files in `dist/` | 137 | 353 |
| Regions in the data and tokens | 3 | 6 |
| Region paintings · crest loops · 3D crests · Rive files | 0 · 0 · 0 · 0 | 6 · 7 · 7 · 11 |
| Photos shipped | 0 | 11 |

### Consumers must
- Show each photo's credit line from `dist/photos/credits.json` wherever the photo appears. The Chautauqua photo is CC BY 2.0, so its credit is required.
- Re-pull `dist/clips/photonics.*`, `fusion.*` and `space.*`: they are re-encoded and tagged BT.709, limited range (decision 93). Each record's `files` gives the new bytes and sha256.
- Re-pull `dist/tokens.*`, `dist/figma/` and `dist/map-style.json`: three regions join, and Fusion Canyon's ink is now Alpenglow `#9A4901`, so Red Rocks marks Aerospace Ridge alone (decisions 106 and 109).
- Re-pull `dist/templates/` and `dist/brand.json`: every template is rebuilt (decision 112).

### Added

| PR | Where | What |
|---|---|---|
| #181 (U33, decision 109) | `data/`, `tokens/`, `dist/tokens.*`, `dist/figma/` | Outdoor Mesa, Aerospace Ridge and Bioscience Basin in the data and tokens |
| #169 (U21, decision 89), #184 (U21b, decision 107) | `dist/crests/` | Region crests on light grounds: Paul's A, A, A, and the three new crests |
| #183 (U23, decision 91) | `dist/regions/` | Six region paintings |
| #180 (U34, decision 110) | `dist/places/` | Denver, Colorado Springs and Fort Collins in the Solarpunk Frontier style |
| #182 (U29, decision 108) | `dist/photos/`, `tools/photo_grade.py`, `art/photos/starter-set.json` | 11 photos, 11.1 MB, three cropped. The tool takes a crop box in the upright photo's pixels and needs the date of Paul's yes. `horsetooth-reservoir` is held for a person. `chautauqua-flatirons` is CC BY 2.0: credit Akos Kokai |
| #199 (U22, decision 90) | `dist/icons/`, `dist/favicons/`, `dist/emoji/`, `dist/channels/`, `dist/crests/` | Seals, the icon set, favicons, crest emoji, the emoji list, the channel kit and town bands |
| #198 (U26b, decision 112) | `templates/`, `dist/templates/` | Templates in six regions, each with its painting; 103 files |
| #201 (U27, decision 97) | `templates/lockups.py`, `dist/lockups/` | Partner and sponsor lockups; the partner-logo rule in `data/architecture.yaml` |
| #203 (U24, decision 92) | `dist/3d/`, `tools/check_glb.py` | Seven 3D crests as web GLBs with posters, and a GLB check |
| #204 (U25, decision 93) | `dist/clips/crest-*`, `art/render/ltx_clips.py`, `tools/grade_clips.py`, `.github/workflows/clip-check.yml` | Seven LTX-2.5 crest loops, 768 × 768 on white, 55 to 124 KB a file, 8 calls. Every clip tagged BT.709 and tested under BT.709 and BT.601. `clip-check` runs on every pull request that changes a clip. Fixes #107 |
| #205 (U25, decision 117) | `dist/rive/`, `art/rive/` | Crest states, three keeper rigs and the Golden hero: 11 `.riv` files |
| #195 (U30, decision 115) | `guide/` | Crests, Regions, Cities, Photos and Templates sections, with a marked slot for each file in work |
| #194 (U31, decision 116) | `.github/workflows/release.yml`, `tools/build_kits.py` | Brand, organizer and press kits on every release |

### Changed

| PR | Where | What |
|---|---|---|
| #179 (decisions 105 and 106), #191 (decision 111) | `decisions.md`, docs | Paul's calls: six regions, crest finals, the asset matrix; no A/B testing |
| #192 (decision 113) | `data/`, `art/`, `dist/figma/`, `governance/releases/` | Six regions in the live files, plan-r4 citations, signed tags from `alpha.7` on |
| #200 (decision 114), #193 | `.github/`, `tools/`, `quality/` | The rendered audit walks the Quality and Process pages and every iframe; a cloud-test entry for lockups |
| #209 (decision 114's reversal row) | `.github/workflows/pages.yml`, `.github/cloud-test.json`, `guide/public/guide.css`, `tools/build_exports.py`, `dist/quality-tokens.css` | The Process page wears the brand's tokens, the rendered audit blocks, and the Voice dial keeps above navy. Fixes #196 and #197 |
| #208 (#206), #178 | `tools/verify.sh`, `.github/cloud-test.json` | One raster scan over every shipped folder; the hosted `verify` installs `tools/requirements.txt` |
| #171 | `.github/` | Actions group bump |
| This release's PR (decision 118) | `decisions.md`, `art/LICENSES.md`, `governance/owners/`, docs | Meshy Pro and Rive Cadet stay on; Meshy's training opt-out sent; one board per repo; progress at `beta.1` |

## [5.0.0-alpha.7] - 2026-12-07

Gate A1 passes: the guide clears the rendered audit (decision 103). `dist/templates/` gains 59 light-only files (decision 102). The Denver photo is credited as CC BY 2.0. Photos of real Colorado get a first pass (decision 104).

| Measure | `alpha.6` | `alpha.7` |
|---|---|---|
| Files in `dist/` | 76 | 137 |
| Rendered audit findings | 68 text, 2 raster | 0 at `b20eae5` ([run 47871273107](https://github.com/Colorado-Startups/brand/actions/runs/47871273107)) |
| Photos shipped · candidates | 0 · 0 | 0 · 11, waiting for download approval |

### Consumers must
- Re-pull `dist/templates/`, `dist/brand.json` and `dist/README.md` at `v5.0.0-alpha.7` (decision 102).
- Re-pull `dist/places/denver.jpg` and `dist/social/photon-mountain.jpg`, and show the Denver credit as "Photo by Rich Keen / DPRA for USFWS Mountain-Prairie, CC BY 2.0, edited".

### Changed

| PR | Where | What |
|---|---|---|
| #159 (U26, decision 102) | `templates/`, `dist/templates/` | Event cover, poster, signage and table card; member and name badges; QR codes; slides; social cards; newsletter; swag sheet; `slots.json`. Most come in a version per region. The email signature is rewritten |
| #152 (U12b, decision 103) | `guide/` | Navy tap highlight and focus ring, `#384C8F` placeholder, no under-floor patch |
| #161 (U29, decision 104) | `art/photos/`, `tools/photo_grade.py`, `dist/photos/` | Shot list, 11 candidates, the grading tool and an empty `credits.json` |
| #164, #174 | `dist/places/denver.jpg`, `dist/social/photon-mountain.jpg`, two Photon Mountain templates | Denver credit as CC BY 2.0, in the text and the XMP |
| #156, #157 | `tools/` | `check_ink` exception kinds for real-person photos and outside logos (decision 98); `verify.sh` runs every collector test |
| #128 | `quality/` | `tokens_css` reads `dist/quality-tokens.css`; a tokens-export tab |
| #117, #138 | `.github/` | Actions group bump; a Dependabot pip entry |
| #118, #141, #144 | docs, `governance/`, `LICENSING.md` | Progress tags; an owner row for `data/map-style.yaml`; Atkinson Hyperlegible Mono and the U20 sheets |
| #160, #163, #165 to #168 | docs, README, PR template | Visual pass: one-screen plan, visual progress, README crest, brand Mermaid colors |

## [5.0.0-alpha.6] - 2026-12-01

Option B (`124%` wing-bleed) white-ground avatar, Brand Guide avatar pointer fix, and maintenance fixes across release configuration, chart gate hardening, and the render queue (`#68`, `#69`, `#105`).

### Consumers must
- Re-pull `dist/templates/square-512.png` and `dist/brand.json` at `v5.0.0-alpha.6` for the Option B `124%` wing-bleed social avatar (`#FFFFFF`, `~65%` inked fill).

### Changed
- `templates/build.py` `square()` and `dist/templates/square-512.png`: switched from double-padded `78%` framing (`26.9%` inked area) to Option B `124%` horizontal wing-bleed on `#FFFFFF` optically raised `1.5%` (`65%` inked fill, bold central shield at `32px` and `48px` LinkedIn circle crops).
- `guide/public/guide.js`: updated the `emblem` tier note to direct social avatars to opaque white-ground `templates/square-512.png`.
- `.github/release.yml` (`#68`): dropped stale reference to `.github/labels.json`.
- `art/render-queue.yaml` (`#69`): updated the `clips` row to reflect shipped regraded loops and queued LTX-V 2.5 region loops (decision 73).
- `tools/build_themes.py` (`#105`): gated `chart_theme.yaml` `minimum` against `SEPARATION_FLOOR` (`0.110`) and `separation_check.minimum` with a lowering self-test case.

## [5.0.0-alpha.5] - 2026-12-01

Full-bleed Solarpunk Frontier LinkedIn cover with full-color crest, white-RGB transparency safety across transparent `dist/logo/` PNGs, and social avatar guidance mandating opaque white-ground `square-512.png`.

### Consumers must
- Re-pull `dist/logo/`, `dist/templates/linkedin-cover-1128x191.png`, and `dist/brand.json` at `v5.0.0-alpha.5`.
- Use `dist/templates/square-512.png` (opaque `#FFFFFF`) for social and chat avatars instead of transparent `emblem-512.png`.

### Changed
- `dist/logo/` (`emblem-512.png`, `emblem-1024.png`, `banner-480x600.png`, `banner-960x1200.png`, `icon-192.png`, `icon-512.png`, `wordmark-blue.png`): replaced hidden `(0, 0, 0)` RGB behind `alpha == 0` pixels with `(255, 255, 255)` while keeping PNG transparency and `XML:com.adobe.xmp` metadata intact, preventing alpha-stripping uploaders from rendering black backgrounds.
- `logo/README.md`, `dist/README.md`, and `tools/build_skill.py`: documented opaque `dist/templates/square-512.png` for all LinkedIn Page/Group, GitHub, and Slack avatars and transparent `emblem-*.png` for light web overlays.
- `art/render/linkedin-cover-master.png` and `templates/build.py`: switched `dist/templates/linkedin-cover-1128x191.png` from the white-fade strip and monochrome icon to a full-bleed `1376x768` Solarpunk Frontier Flatirons panorama paired with the full-color `dist/logo/emblem-1024.png` winged crest and safe-zone `Colorado Startups` wordmark.
- `art/LICENSES.md`: added `art/render/linkedin-cover-master.png` to the Gemini Image Generation contributor lane.

## [5.0.0-alpha.4] - 2026-12-01

Restored the architectural ink-and-wash Solarpunk Frontier cover master across LinkedIn cover, slide templates, social cards, and Boulder/Golden place art (decision 101). Checksums for every file in `dist/` are in the GitHub release notes.

### Consumers must
- Re-pull `dist/places/boulder.jpg`, `dist/places/golden.jpg`, and `dist/brand.json` at `v5.0.0-alpha.4` (decision 101).
- Update LinkedIn Page cover with the rebuilt `dist/templates/linkedin-cover-1128x191.png` (showing full Flatirons peaks and glass halls beside the safe-zone lockup).

### Changed
- `art/render/solarpunk-cover-master.png` and `templates/build.py`: committed the graded Solarpunk Frontier cover master (`1376x768`) and rebuilt `linkedin-cover-1128x191.png`, `slide-title-1920x1080.png`, and `slide-closing-1920x1080.png` so the peaks, photonic arcs, and curved halls stay framed cleanly.
- `dist/places/boulder.jpg` and `dist/places/golden.jpg`: replaced the `alpha.3` renders with full-bleed architectural ink-and-wash Flatirons and Table Mountains scenes generated via `Gemini Image Generation (Google)` and graded with `tools/navy_point.py` (decision 101).
- `dist/social/coloradostartups.org.jpg` and `dist/social/brand.jpg`: rebuilt from `solarpunk-cover-master.png` (open mist wordmark) and `golden.jpg` (light plate).
- `art/LICENSES.md`, `tools/build_skill.py`, `art/DIRECTION.md`, and `dist/README.md`: documented the contributor `Gemini Image Generation (Google)` lane (decision 101).

## [5.0.0-alpha.3] - 2026-12-01

Solarpunk Frontier place art for Boulder and Golden, updated LinkedIn cover and light-only slides, updated brand guide, and Colorado-first plus real-world strategy hierarchy. Checksums for every file in `dist/` are in the GitHub release notes.

### Consumers must
- Re-pull `dist/places/boulder.jpg`, `dist/places/golden.jpg`, and `dist/brand.json` at `v5.0.0-alpha.3` (decision 100).
- Update LinkedIn Page cover with the rebuilt `dist/templates/linkedin-cover-1128x191.png` (flat navy mark + Aileron wordmark over Solarpunk Frontier Flatirons).

### Changed
- `dist/places/boulder.jpg` and `dist/places/golden.jpg`: rendered in welcoming morning light with Solarpunk Frontier sandstone, timber, and solar-glass campuses via Apache-2.0 `Qwen/Qwen-Image-Edit` (contributor lane), graded with `tools/navy_point.py` (decision 100).
- `art/LICENSES.md`, `tools/build_skill.py`, and `art/render/fibo_cards.py`: documented the Apache-2.0 `Qwen/Qwen-Image-Edit` contributor still lane alongside FIBO 2.0 and added `ModelLicense` / `AISystemUsed` XMP support.
- `dist/social/coloradostartups.org.jpg` and `dist/social/brand.jpg`: rebuilt from the new Boulder and Golden stills on light plates.
- `templates/build.py` and `dist/templates/`: updated LinkedIn cover (`linkedin-cover-1128x191.png`) and light-only deck slides (`slide-title-1920x1080.png`, `slide-closing-1920x1080.png`) with top Colorado Prism accent bar and flat navy winged mark.
- `guide/public/`, `data/world.yaml`, `logo/README.md`, and `art/`: aligned brand guide logo tiers, light-only grounds and contrast table, and art direction hierarchy.

## [5.0.0-alpha.2] - 2026-12-01

Light-ground master crest, banner, icons, white tiles and square social avatar. Checksums for every file in `dist/` are in the GitHub release notes.

### Consumers must
- Re-pull `dist/logo/` files: `emblem-512.png`, `emblem-1024.png`, `banner-480x600.png`, `banner-960x1200.png`, `icon-192.png`, `icon-512.png` and `favicon.ico` now ship on transparent grounds (#106, decision 88).
- Use white-tile `apple-touch-icon.png` and optional `-tile` icon files (`icon-192-tile.png`, `icon-512-tile.png`, `favicon-tile.ico`) where platforms fill transparency with black (#106, decision 88).
- Use the rebuilt `dist/templates/square-512.png` (crest on white) for Slack, LinkedIn and GitHub org avatars (decision 96).

### Added
- White-tile icon variants in `dist/logo/`: `icon-192-tile.png`, `icon-512-tile.png`, `favicon-tile.ico` (#106, decision 88).

### Changed
- Master crest, banner, favicon and app icon (`dist/logo/`) moved from dark navy grounds to transparent and white-tile grounds from Paul's picked finals (#106, decision 88).
- `templates/build.py` and `dist/templates/square-512.png`: composite the transparent emblem onto white instead of reading a dark background pixel (decision 96).

## [5.0.0-alpha.1] - 2026-11-28

Never tagged: the rendered audit at `8aaefce` failed gate A1 with 70 findings, so these changes first shipped in `5.0.0-alpha.2`. The entry stays as the record of what the land of light changed.

The land of light, first pre-release: light only, the Prism palette, a navy floor that no color, text or pixel we design goes under, and every shipped image and clip regraded. The plan is `docs/brand-update-plan.md`; Paul's calls are decisions 67 to 78 and 98. Checksums for every file in `dist/` are in the GitHub release notes.

### Consumers must
- Drop every dark theme: no `prefers-color-scheme: dark` and no `[data-theme="dark"]` block that reads brand values; set `color-scheme: only light` (decision 69).
- Expect new values in the seven `--c-night*` roles. They stay one major, deprecated: `night` is now a light band, `on-night` is navy and `gold-on-night` is gold ink. Tests that assert `#000A33` or a dark ground must flip (decision 80).
- Underline links: `--c-link` moved from State Red to Bluebird ink `#0568A4` (decision 80).
- Stop using `--co-web-primary-darker` (`#001049`): it is darker than navy and is gone (decision 80).
- Re-pull every image and clip: the file names stay, the bytes and checksums change (decisions 82 and 99).
- Run `tools/check_ink.py --dir <your source>` and fix what it finds: nothing you design goes under navy `#001970`. A photo of a real person and an outside logo are kept as they are (decisions 79 and 98).

### Added
- The Prism spectrum: seven hues in mist, glow, mark and ink steps as `--cs-<hue>-<step>`, plus `--cs-light` and `--cs-navy`, with a role map, region mode under `[data-region]`, a contrast matrix and a color-vision check in the build (#96, decision 80).
- Exports: Tailwind v4 `dist/tokens.tailwind.css`, the v3 preset `dist/tailwind.preset.js`, one DTCG 2025.10 file per Figma mode in `dist/figma/`, and `dist/quality-tokens.css` for Git Crafter's Quality page (#102, decision 95).
- The code theme "Colorado Light" for VS Code and Shiki, a chart theme, the map style and Atkinson Hyperlegible Mono (#104, decision 94).
- `tools/check_ink.py`, the navy floor lint in text and raster modes, blocking on `tokens/` and `dist/`; the raster checks run in CI with Pillow (#56, #99, #103, decisions 79, 82 and 99).
- The rendered audit, a cloud-test script that walks every computed color on the built guide (#95).
- `tools/navy_point.py` and `tools/grade_clips.py`, the last step before any picture or clip we design is encoded (#99, #103, decisions 82 and 99).
- The brand skill for Claude sessions, its `CLAUDE.md` block and its plugin (#94, decision 87).
- The Quality page's `color` tab and its baseline, on Git Crafter v7.2.0 (#93).
- The `feature.yml` issue form; `check_dashes.py --dir` (#54).

### Changed
- The guide is light only (#57, decision 81).
- Every image in `dist/` and the three clips are regraded by the navy point; no file we designed has a pixel under the floor (#99, #103, decisions 82 and 99).
- Strategy: the light idea and the six "state of" pillars (#59, decision 83). Regions as Paul wrote them, the joint line and the crest as each region's logo (#66, decision 84). Voice for the land of light and 20 example posts (#61, decision 85).
- Art direction v6, the land of light (#97, decision 86).
- The token gates hold fixed floors that a YAML edit cannot lower (#102, issue #100).

### Removed
- The dark theme and every night value (#96, decision 80).
- `--co-web-primary-darker` (#96, decision 80).

## [4.5.0] - 2026-11-20

Linken's repo moved from `Colorado-Startups/link` to `Colorado-Startups/linken`. Checksums for every file in `dist/` are in the GitHub release notes.

### Changed
- `data/world.yaml` `characters`: Linken's `repo` is `Colorado-Startups/linken`, also in `dist/brand.json` (#49). Sites that link a character's repo take the new one; the old URL redirects.
- Pins: Claudius v1.1.1 and Git Crafter v7.0.2 (#44, #45), and plugins, skills and connectors stay on app-wide (#46). Repo upkeep only: nothing in `dist/` changes for these.

## [4.4.0] - 2026-11-16

The brand's calls for the website engagement plan (decision 64), with the regions' new plain labels (decision 63). Checksums for every file in `dist/` are in the GitHub release notes.

### Added
- Region color tokens in `tokens/brand_tokens.yaml`, `dist/tokens.css` and `dist/tokens.json`: `region-photon-mountain`, `region-space-peak`, `region-fusion-canyon` and an `on-region-*` ink for each, with night values and 18 contrast pairs (#42, decision 64).
- `data/voice.yaml` `site_words`: "first steps", "honor card", the AI agents page at `/agents/` and "tallies", each with the words it never uses; four glossary terms and one do and don't pair, also in `dist/brand.json` (#42, decision 64).
- `data/world.yaml` `characters`: a disclosure line and an `agents_page` flag for Claudius, Linken and Legallas, also in `dist/brand.json`; Legallas is `false` until its repo is public (#42, decision 64).
- `data/world.yaml` `regions[].craft` and `art/render-queue.yaml` `places-v2`: place paintings v2, queued and not rendered (#42, decision 64).
- `art/LICENSES.md`: the Rive row (#42, decision 64).

### Changed
- Space Peak's plain label is "the Colorado Startups chapter for Colorado Springs and Fountain", and Fusion Canyon's drops Greeley, in `data/world.yaml`, `data/architecture.yaml`, the `region` glossary entry and `dist/brand.json` (#40, decision 63).
- `data/world.yaml` `regions.colors_status` and the crest `field` rule point to the region tokens (#42, decision 64).

## [4.3.0] - 2026-11-15

Theme clips for Fusion Canyon and Space Peak, with a still camera (decision 62). Checksums for every file in `dist/` are in the GitHub release notes.

### Added
- `dist/clips/fusion.webm`, `fusion.mp4`, `fusion.json`: a 4 s muted loop of the Fort Collins painting, teal cores pulsing and sparks drifting.
- `dist/clips/space.webm`, `space.mp4`, `space.json`: a 4 s muted loop of the Colorado Springs painting, stars and clouds shimmering, gryphon and gyrocopters in place.
- `art/render/ltx-space/`: the own ZeroGPU Space for LTX-2.5 with the Cinemagraph LoRA, and `ltx_clips.py cinemagraph`.

## [4.2.0] - 2026-11-15

The first theme clip for the website's region panels (decision 61). Checksums for every file in `dist/` are in the GitHub release notes.

### Added
- `dist/clips/photonics.webm`, `photonics.mp4`: a 4 s muted loop of the Boulder painting (Photon Mountain), with its provenance record `photonics.json`.
- `dist/brand.json` `downloads` lists `.webm` and `.mp4` files.
- The guide's site serves `dist/clips/`.

## [4.1.0] - 2026-11-15

One crest per region, in the master crest's loud clan style (decision 60). Checksums for every file in `dist/` are in the GitHub release notes.

### Added
- `dist/crests/photon-mountain-1024.png`, `-512.png`: fluorite violet, a white-and-gold light dragon.
- `dist/crests/space-peak-1024.png`, `-512.png`: Pikes Peak granite pink, a golden eagle under a white star.
- `dist/crests/fusion-canyon-1024.png`, `-512.png`: Stout sandstone red, a ring of fire in a canyon (the phoenix did not read at 48 px).

### Changed
- `dist/brand.json` lists the six crest files, and `dist/README.md` describes them.
- The guide's Family section shows the region crests in the region lockup and on the three region nodes.
- `data/world.yaml` `crests`: shipped; each crest keeps the master crest's frame and takes its region's field color and its own charge; the smallest crest is 32 px.

## [4.0.0] - 2026-11-15

No single Hall: the places are equals (decision 58). Checksums for every file in `dist/` are in the GitHub release notes.

### Changed
- **Breaking:** `dist/hall/` is now `dist/website/`, with the same file names.
- **Breaking:** in `dist/brand.json`, the register id `hall` is now `community`, and the lockup key `outpost` is now `region`. Architecture nodes `outpost-*` are now `region-*`, and the keepers sit under `colorado-startups`.
- The region lockup is "Colorado Startups · {Place}", with no "Outpost" (`naming.region-names`).
- Publicus is "Herald of Colorado Startups".

### Removed
- The Hall, as a place, a register name and a brand-tree node (`the-hall`).
- The Hall's rooms: the Great Hall of the Community, the Map Room, the Leaderboard gallery and the forge. Each website page takes its plain name.

## [3.2.0] - 2026-11-15

The logo as a loud clan crest, the banner that flies it, and Claudius's icon (decision 59). Checksums for every file in `dist/` are in the GitHub release notes.

### Added
- `dist/logo/banner-960x1200.png`, `banner-480x600.png`: the crest on a royal-blue war banner.
- `dist/logo/claudius-icon-1024.png`: Claudius's icon for the Claude Code plugin directory.

### Changed
- `dist/logo/emblem-512.png`, `emblem-1024.png` and `dist/templates/square-512.png`: the emblem is a loud winged crest in royal blue and gold, keeping the 2014 shield, the C and its peak.
- `dist/brand.json` and `dist/README.md` list the banner and the Claudius icon, and describe the new emblem.

## [3.1.1] - 2026-11-15

The two renders `v3.0.0` left open. Checksums for every file in `dist/` are in the GitHub release notes.

### Added
- `dist/hall/guides.jpg`: the guides scene, with a picture map that carries no writing (decision 57).

### Fixed
- The `coloradostartups.org` card, which `.github` reuses: the dragons no longer sit on the name, and the sky behind it is open (decision 57).
- Decision 53's spend record: per HF's billing page, 2 min 47 s past the ZeroGPU quota cost $0.28 of the included credit (decision 57).

## [3.1.0] - 2026-11-15

The State's latest guidance (decision 56).

### Added
- `--co-web-*` in `dist/tokens.css` and `palette.web` in `dist/tokens.json`: the State's 22 web color steps from its Digital Guidelines 1.8.
- Atkinson Hyperlegible (SIL OFL 1.1) as the `body` type role, shipped in `guide/public/fonts/` with its licence.

### Changed
- `research/color/state.yaml` cites the State's live brand pages, read 2026-11-15, in place of the 2024 PDF; the primaries are unchanged.
- The guide's body text is set in Atkinson Hyperlegible, with Trebuchet MS as the fallback.

## [3.0.0] - 2026-11-14

The brand overhaul's first full release: the guide, the logo, tokens, the Hall art, templates and every public repo branded. Checksums for every file in `dist/` are in the GitHub release notes.

### Added
- `governance/audit/after.yaml`: the surfaces this work changed, scored on the rubric against `v3.0.0-alpha.5`. Overall 1.77 over 118 scores, against the before-audit's 1.50 (decision 55).
- The emblem beside the name in the guide's header (decision 55).

### Changed
- Every social card has a soft navy fade behind the name, so white type keeps at least 3:1 on a pale sky (decision 55).
- The icon and favicon set are State Blue #001970 (decision 55).
- The guide's control borders, panels and muted text take their colours from `dist/tokens.css` (decision 55).

## [3.0.0-alpha.5] - 2026-11-14

The finish plan's kit.

### Added
- `dist/brand.json`, the guide's data, built by `tools/build_guide_data.py` from `data/`, `tokens/type.yaml`, `research/color/state.yaml` and `TRADEMARKS.md` (#20, decision 47).
- The brand guide: 14 interactive sections at colorado-startups.github.io/brand/, rendered from `dist/brand.json` (#21, decision 47).
- `tools/franchise_gate.py --dir`, which `pages.yml` runs on the built `site/`, and 33 more franchise names in the `never` list of `data/words.yaml` (#22, decision 49).
- The logo in three tiers in `dist/logo/`: the emblem, the wordmark and the icon with its favicon set (#23, decision 50).
- Cards for `photon-mountain`, `space-peak`, `fusion-canyon` and `startup-credits`, composed from the committed place paintings (#23, decision 50).
- Tokens v3: `tokens/brand_tokens.yaml` built into `dist/tokens.css` and `dist/tokens.json`, the State palette in the website's role names (#24, decision 51).
- `dist/hall/`: the three keepers, the passage and founders scenes and the stone tile, for the website (#27, decision 53).
- Four templates in `dist/templates/` by `templates/build.py`; the favicon set and a web manifest on the guide's site (#28, decision 54).
- Each place's people, creature and mount in `data/world.yaml`, shown in the guide's World section (#26, decision 52).
- Org repo branding: custom previews, the `colorado-startups` topic and a guide link on all nine public repos; the org profile shows the emblem (decision 50).

### Changed
- The Claudius, Linken and Legallas cards are in the game style (#23, decision 50).
- `data/voice.yaml` boilerplates and glossary say "founders" (#20, decision 47).
- `TRADEMARKS.md` names the logo and the characters (#23, decision 50).
- The guide meets its word goal, 817 visible words on first load, with detail behind controls (#26, decision 52).
- `dist/tokens.css` styles the guide and its 404 page; the hand-copied `guide/public/tokens.css` is gone (#28, decision 54).
- 25 docs say what decisions 37 to 50 say (#25).

## [3.0.0-alpha.4] - 2026-11-14

The seed-51 places and cards, with no taglines and no text on the images. Supersedes alpha.3's places and every card.

### Changed
- All five `dist/places/*.jpg` and all five `dist/social/*.jpg` are the seed-51 renders (#17, #18, decisions 44 and 45).
- Each image keeps its AI-made label (IPTC `DigitalSourceType`) and its photo credit (`csart:Source`) in its metadata (#19, decision 46).

### Removed
- The text chip on every image, and every tagline: each card shows only its name (#19, decision 46).

## [3.0.0-alpha.3] - 2026-11-14

Game-style place art and the Boulder and Golden cards. Supersedes alpha.2's cards for `coloradostartups.org` and `brand`; the character cards are unchanged.

### Added
- `dist/places/boulder.jpg`, `golden.jpg`, `denver.jpg`, `springs.jpg` and `fortcollins.jpg` (#16, decision 43).

### Changed
- `dist/social/coloradostartups.org.jpg` and `dist/social/brand.jpg` use the Boulder and Golden place art (#16, decision 43).
- Place art starts from scratch on Bria's prompting method, and Bria's free credit stops at $6.00 (#15, decision 42).
- FIBO 2.0 renders on an own ZeroGPU Space first and on Modal second (#14, decision 41).
- Claudius is a gnome, and each place also blends a Middle-earth place (#13, decision 40).

## [3.0.0-alpha.2] - 2026-11-13

FIBO 2.0 art. Supersedes alpha.1's rejected vector cards.

### Added
- `dist/social/claudius.jpg`, `link.jpg` and `legallas.jpg`: one character card for each project repo (#12, decision 39).

### Changed
- `dist/social/coloradostartups.org.jpg` and `brand.jpg` are FIBO 2.0 images, labelled AI-made on the image and in IPTC metadata (#12, decision 39).
- All artwork is FIBO 2.0, video is LTX-2.5 and image motion is Rive (#10, decision 37).
- The brand's own rules are deleted; what binds is Paul's calls, the house rules and the law (#11, decision 38).
- Dependabot pull requests follow the normal merge path (#9, decision 36).
- `anthropics/claude-code-action` is 1.0.265 (#1).

### Removed
- The vector cards `dist/social/brand.png` and `dist/social/coloradostartups.org.png` (#10, decision 37).

## [3.0.0-alpha.1] - 2026-11-13

The first public release (decision 28). A pre-release: the v3 tokens, logo and guide were still to come.

### Added
- Social cards, 1280 × 640: `dist/social/brand.png` and `dist/social/coloradostartups.org.png` (#8).
- The State of Colorado palette reference, `research/color/state.yaml` (#3, decision 29).
- Brand data: strategy, architecture, world, voice and words, in `data/`.
- A guide placeholder on the State tokens (#7).
- FIBO 2.0 on Bria's Free plan, capped at 2,000 calls a month (#5, decision 35).

### Changed
- Long docs are in parts, and READMEs are tables (#6).
- `actions.lock` holds SHA refs, as the workflows pin them (#4).
- Quick wins from the first Quality read (#2).

[Unreleased]: https://github.com/Colorado-Startups/brand/compare/v3.1.1...HEAD
[3.1.1]: https://github.com/Colorado-Startups/brand/compare/v3.1.0...v3.1.1
[3.1.0]: https://github.com/Colorado-Startups/brand/compare/v3.0.0...v3.1.0
[3.0.0]: https://github.com/Colorado-Startups/brand/compare/v3.0.0-alpha.5...v3.0.0
[3.0.0-alpha.5]: https://github.com/Colorado-Startups/brand/compare/v3.0.0-alpha.4...v3.0.0-alpha.5
[3.0.0-alpha.4]: https://github.com/Colorado-Startups/brand/compare/v3.0.0-alpha.3...v3.0.0-alpha.4
[3.0.0-alpha.3]: https://github.com/Colorado-Startups/brand/compare/v3.0.0-alpha.2...v3.0.0-alpha.3
[3.0.0-alpha.2]: https://github.com/Colorado-Startups/brand/compare/v3.0.0-alpha.1...v3.0.0-alpha.2
[3.0.0-alpha.1]: https://github.com/Colorado-Startups/brand/releases/tag/v3.0.0-alpha.1
