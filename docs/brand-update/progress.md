# Brand update: progress

The plan: [`../brand-update-plan.md`](../brand-update-plan.md), approved by Paul on 2026-11-28. Only the orchestrator writes this index, after each merge. Each unit's evidence is its own file in [`units/`](units/).

## Resume here

1. Read the plan, then this index, then `gh pr list --state open` in each repo the plan touches.
2. Continue the first unit below whose "Needs" are all done and that is not blocked.
3. Backup point: `main` at `96a1a82` (one commit past tag `v4.5.0`); `backup-dist-sha256.txt` holds every `dist/` file's sha256 at that commit.

## Units

| Unit | Status | PR | Next action |
|---|---|---|---|
| U00 Save plan, log, decisions, backup | done | [#53](https://github.com/Colorado-Startups/brand/pull/53) `1fc11a7` | None |
| U06 Record Meshy and Rive in compute and logins | done | compute [#33](https://github.com/Colorado-Startups/compute/pull/33) `7536dd4`, logins [#88](https://github.com/paul-co-startups/logins/pull/88) `f29a6b9`, issue compute#34 | None |
| U01 Navy floor lint, warn mode | done | [#56](https://github.com/Colorado-Startups/brand/pull/56) `080d455` | Blocking mode turns on per folder as each unit cleans it |
| U02 Plumbing: downloads, pages copy, dash `--dir`, feature form | done | [#54](https://github.com/Colorado-Startups/brand/pull/54) `508308a` | None |
| U03 Quality baseline: `color` tab, pins | done | [#93](https://github.com/Colorado-Startups/brand/pull/93) `c2b5f40` | None |
| U04 File issues, recolor black labels | done | No PR: 43 issues, label backup brand#58 | None |
| U05 Project fields, views, workflows, cards | done | No PR; see [`units/U05.md`](units/U05.md) | The four browser settings were set in Paul's Chrome on 2026-11-28 |
| U12 Guide goes light | done | [#57](https://github.com/Colorado-Startups/brand/pull/57) `c679b37` | A dark-mode device keeps old night values until U10 |
| U10 Prism tokens | done | [#96](https://github.com/Colorado-Startups/brand/pull/96) `5e9cb35` | Gate hardening moves to U11: issue [brand#100](https://github.com/Colorado-Startups/brand/issues/100) |
| U11 Exports and `quality-tokens.css` | done | [#102](https://github.com/Colorado-Startups/brand/pull/102) `f281f1a` | One `quality/` PR points `tokens_css` at the file |
| U13 Navy-point regrade | done | [#99](https://github.com/Colorado-Startups/brand/pull/99) `d7ea22d`; clips and CI in [#103](https://github.com/Colorado-Startups/brand/pull/103) `bba6289` | BT.709 for the clips: brand#107 |
| U14 Rendered audit | done | [#95](https://github.com/Colorado-Startups/brand/pull/95) `01d6ff2` | None |
| U15a Strategy data | done | [#59](https://github.com/Colorado-Startups/brand/pull/59) `c4d60ae` | None |
| U15b Architecture and world data | done | [#66](https://github.com/Colorado-Startups/brand/pull/66) `a08b487` | None |
| U15c Voice and words data | done | [#61](https://github.com/Colorado-Startups/brand/pull/61) `6ddc05a` | None |
| U16 Art direction v6 | done | [#97](https://github.com/Colorado-Startups/brand/pull/97) `d62cf44` | None |
| U17 Brand skill and `CLAUDE.md` block | done | [#94](https://github.com/Colorado-Startups/brand/pull/94) `cb21f2d` | None |
| U20 Master crest, banner, icon | done | [#106](https://github.com/Colorado-Startups/brand/pull/106) `ca4d577` | None |
| U21 Region crests | todo | | After U20 and Paul's pick |
| U22 Seals, favicons, channel kit, icon set | todo | | After U21 and Paul's pick |
| U23 Region art | todo | | After U21 |
| U24 3D with Meshy | todo | | After U21 and Paul's Meshy sign-in |
| U25 Motion | todo | | After U21 |
| U26 Templates | done | This PR | LinkedIn cover (`linkedin-cover-1128x191.png`), light slides (`slide-title-1920x1080.png`, `slide-closing-1920x1080.png`), `square-512.png`, `email-signature.html` (decisions 96 and 100) |
| U27 Co-brand lockups | todo | | After U22 |
| U28 Code theme, map style, chart theme, mono | done | [#104](https://github.com/Colorado-Startups/brand/pull/104) `c9d4990` | Chart gate floor: brand#105 |
| U29 Photography | todo | | After U13 |
| U30 Guide sections and interactive pieces | doing | This PR | Hero, light-only logo tiers open by default, light-only contrast matrix, Solarpunk Frontier copy |
| U31 Asset library and kits | todo | | After U22 to U30 |
| U32 Channel uploads | todo | | After U22 |
| C1 space-peak (canary, live) | todo | | After `v5.0.0-alpha.1` |
| C2 photon-mountain | todo | | After C1's first pass |
| C3 fusion-canyon | todo | | After C1's first pass |
| C4 coloradostartups.org | todo | | After C1's first pass |
| C5 coloradostartups-site | todo | | After C4 |
| C6 .github profile | todo | | After `alpha.2` |
| C7 startup-credits | done | startup-credits [#18](https://github.com/Colorado-Startups/startup-credits/pull/18) `314c8ee` | None |
| U40 Quality feature tabs | todo | | After `rc.1` |
| U41 Claude desktop, artifact, Figma, Canva | todo | | After `v5.0.0` |
| U42 Final scan and report | todo | | Last |

## Tags

| Tag | Status |
|---|---|
| `v5.0.0-alpha.1` | landed on `main` (`8aaefce`) |
| `v5.0.0-alpha.2` | landed on `main` (`984718f`) |
| `v5.0.0-alpha.3` | landed on `main` (`3bb9717`) | Solarpunk Frontier Boulder & Golden stills, LinkedIn banner, light slides, and guide updates (decision 100) |
| `v5.0.0-alpha.4` | this PR, then the tag | Restores the architectural Solarpunk Frontier cover master on LinkedIn, slides, social cards, and Boulder/Golden place art (decision 101) |
| `v5.0.0-beta.1` | todo |
| `v5.0.0-rc.1` | todo |
| `v5.0.0` | todo |

## Decision numbers reserved

| Number | Unit |
|---|---|
| 101 | Decision 101: Restore architectural Solarpunk Frontier cover master, templates, and place art |
| 100 | Decision 100: Solarpunk Frontier place art, light-only LinkedIn cover and slides, guide updates |
| 79 | U01 navy floor tests |
| 80 | U10 tokens and role map |
| 81 | U12 light guide |
| 82 | U13 navy point |
| 83 | U15a strategy |
| 84 | U15b architecture and world |
| 85 | U15c voice and words |
| 86 | U16 art direction |
| 87 | U17 brand skill |
| 88 | U20 master crest |
| 89 | U21 region crests |
| 90 | U22 seals and icons |
| 91 | U23 region art |
| 92 | U24 3D |
| 93 | U25 motion |
| 94 | U28 code theme, chart theme, map style, mono |
| 96 | U26 templates |
| 97 | U27 co-brand lockups |
| 98 | Paul: photos of real people and outside logos are kept as they are |
| 99 | U13b graded clips and raster checks in CI |
| 95 | U11 exports, or a spare |

## Spend

| Lane | Before | After | Note |
|---|---|---|---|
| FIBO calls (`2026-12`) | 0 of 1,950 (`art/fibo-calls.yaml`) | 0 of 1,950 (Boulder & Golden rendered via Apache-2.0 contributor lane) | `Qwen/Qwen-Image-Edit` on HF PRO (`Soul-Craft`), `$0` billed |
| FIBO calls (`2026-11`) | 136 of 1,950 (`art/fibo-calls.yaml`) | 148 after U20 (12 calls) | Standing yes: 120 for this plan; 12 used |
| Hugging Face billing, U20 batch | 13:37 MT: ZeroGPU 0 of 40 min, credit $1.72, recharge off, period $0.28 | ZeroGPU 2.9 of 40 min, credit $1.72, period $0.28 | $0 billed |
| LTX calls | | | Standing yes: 12 |
| Meshy credits | not subscribed | | Paul's step |
| Rive | not subscribed | | Paul's step |
