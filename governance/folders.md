# Folders and checks

**Precedence.** `CLAUDE.md` wins; it points here for these two tables.

## Folder ownership

| Folder | Owner | What lives there |
|---|---|---|
| `data/strategy.yaml`, `research/strategy/` | S1 Strategy | Purpose, mission, vision, values, promise, positioning, audiences, personas, messaging |
| `data/architecture.yaml`, `data/world.yaml`, `data/map-style.yaml` | S2 Architecture and world | Brand tree, lockup rules, regions, towns, crests, influence map, and the map style that draws the regions (unit U28, decision 94; built to `dist/map-style.json`) |
| `data/voice.yaml`, `data/words.yaml` | S3 Voice and words | Voice, tone by channel, lore vocabulary, boilerplates, banned words, glossary |
| `concepts/` | S4 to S6, cut (decision 49) | The three concepts are not built; `concepts/README.md` says why |
| `art/` | S7 Art and motion | Art direction, FIBO 2.0 prompt templates, keeper sheets, LTX-2.5 motion rules, licenses |
| `guide/` | S8 Guide engine | The interactive guide on public GitHub Pages |
| `templates/` | S9 Templates engine | Every application template, composited with Pillow (decision 49) |
| `tools/`, `tokens/` (until Wave 2), `.github/workflows/ci.yml`, `.github/workflows/cloud-test.yml`, `.github/cloud-test.json`, tool `package.json` files and lockfiles | S10 Tooling and gates | Build, checks with self-tests and release kits |
| `governance/`, `data/kpis.yaml` | S11 Governance and measurement | Owners, releases, KPIs, survey, audits |
| `research/color/` | S12c Color research | The category color audit, heritage equity and the color evidence review |
| `tokens/brand_tokens.yaml` (Wave 2) | S12 Tokens v3 | The v3 token values |
| `logo/`, `data/emoji.yaml` | S13 Logo system | Notes on the logo and the emoji source. The three raster tiers of decisions 48 and 50, emblem, wordmark and icon with the favicon set, ship from `dist/logo/` |
| `README.md`, `CLAUDE.md`, `AGENTS.md`, `baseline/`, root community and licence files, `.github/` (except S10's workflows), `.claude/`, `quality/`, `tools/vendor/` | The orchestrator | Only the orchestrator edits these |
| `plugin/`, `.claude-plugin/` | S10 Tooling and gates | The brand skill's plugin and marketplace entry, written by `tools/build_skill.py` from the data; never hand-edited (decision 87) |
| `docs/` | The orchestrator | Plans and their progress logs; each unit's evidence file is written by the PR that does the unit |
| `decisions.md`, `dist/` | Every session | Append your decisions and rebuild `dist/` with `tools/` in your own PR; rebase on conflict (decision 21) |

`baseline/v2/` is a read-only copy of the brand as it stood before the overhaul (public website `682db1b`, 2026-11-13). Read it; never edit it.

## Which checks fire and which wait

| Gate | When | Blocking |
|---|---|---|
| GitHub Actions `ci` (`.github/workflows/ci.yml`, Git Crafter's CI standard running `bash tools/verify.sh`) | **Fires** on every pull request and on push to `main` | Yes. The ruleset requires `ci / ci-ok` |
| GitHub Actions `pages` (`.github/workflows/pages.yml`) | **Fires** on PRs that touch docs, `guide/` or `quality/`; deploys on `main`; daily | No, advisory |
| GitHub Actions `claude-review`, `scorecard`, DCO | `claude-review` on code PRs (needs `CLAUDE_CODE_OAUTH_TOKEN`); `scorecard` on `main`; DCO on every PR | No, advisory |
| GitHub Actions `cloud-test` (`.github/workflows/cloud-test.yml`, a caller of the shared workflow in Colorado-Startups/.github) | **Waits** for a dispatch: `gh workflow run cloud-test.yml --ref <branch> -f script=<name>` runs a name from `.github/cloud-test.json` on a hosted runner. **Fires** on a pull request that changes the caller or the allowlist | No, advisory |
| GitHub Actions `clip-check` (`.github/workflows/clip-check.yml`, the same shared workflow running the allowlist's `clip-check`) | **Fires** on a pull request that changes `dist/clips/`, `tools/grade_clips.py`, `check_ink.py`, `navy_point.py` or `requirements.txt`: every frame of every clip, decoded as BT.709 and as BT.601 (decision 93) | No in the ruleset; the merging skill waits for it |
