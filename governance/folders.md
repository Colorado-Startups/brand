# Folders and checks

**Precedence.** `AGENTS.md` wins; it points here for these two tables.

## Folder map

| Folder | Area | What lives there |
|---|---|---|
| `data/strategy.yaml`, `research/strategy/` | Strategy | Purpose, mission, vision, values, promise, positioning, audiences, personas, messaging |
| `data/architecture.yaml`, `data/world.yaml`, `data/map-style.yaml` | Architecture and world | Brand tree, lockup rules, regions, towns, crests, keepers, influence map, and the map style built to `dist/map-style.json` (decision 94) |
| `data/voice.yaml`, `data/words.yaml` | Voice and words | Voice, tone by channel, lore vocabulary, boilerplates, banned words, glossary, style guidance |
| `concepts/` | Cut concepts (decision 49) | The three concepts were not built; `concepts/README.md` explains why |
| `art/` | Art and motion | Art direction, FIBO 2.0 prompt templates, keeper sheets, LTX-2.5 motion rules, licenses |
| `guide/` | Guide engine | The interactive guide on public GitHub Pages |
| `templates/` | Templates engine | Application templates, composited with Pillow (decision 49) |
| `tools/`, `.github/workflows/ci.yml`, `.github/workflows/cloud-test.yml`, `.github/cloud-test.json`, tool `package.json` files and lockfiles | Tooling and gates | Build scripts, checks with self-tests, and release kits |
| `governance/`, `data/kpis.yaml` | Governance and measurement | Owners, releases, KPIs, survey, audits |
| `research/color/` | Color research | The category color audit, heritage equity, and the color evidence review |
| `tokens/` | Design tokens | Token source YAML (`brand_tokens.yaml`, `type.yaml`, `code_theme.yaml`, `chart_theme.yaml`) |
| `logo/`, `data/emoji.yaml` | Logo and symbols | Logo notes and emoji source; shipped raster tiers live in `dist/logo/` (decisions 48 and 50) |
| `README.md`, `AGENTS.md`, `CLAUDE.md`, `baseline/`, root community and licence files, `.github/`, `.claude/`, `quality/`, `tools/vendor/`, `docs/` | Repo governance and docs | Root documentation, plans, Quality config, vendored checks, and read-only `baseline/v2/` |
| `plugin/`, `.claude-plugin/` | Generated skill plugin | Built by `tools/build_skill.py` from `data/` and `dist/`; never hand-edit (decision 87) |
| `decisions.md`, `dist/` | Shared outputs | Append decisions and rebuild `dist/` with `tools/` in every source-changing PR; rebase on conflict (decision 21) |

`baseline/v2/` is a read-only copy of the brand as it stood before the overhaul (public website `682db1b`, 2026-11-13). Read it; never edit it.

## Which checks fire and which wait

| Gate | When | Blocking |
|---|---|---|
| GitHub Actions `ci` (`.github/workflows/ci.yml`, Bastion CI standard running `bash tools/verify.sh`) | **Fires** on every pull request and on push to `main` | Yes. The ruleset requires `ci / ci-ok` |
| GitHub Actions `pages` (`.github/workflows/pages.yml`) | **Fires** on PRs that touch docs, `guide/` or `quality/`; deploys on `main`; daily | No, advisory |
| GitHub Actions `claude-review`, `scorecard`, DCO | `claude-review` is optional on code PRs when `CLAUDE_CODE_OAUTH_TOKEN` is set; `scorecard` on `main`; DCO on every PR | No, advisory |
| GitHub Actions `cloud-test` (`.github/workflows/cloud-test.yml`, caller of shared workflow in `Colorado-Startups/.github`) | **Waits** for a dispatch: `gh workflow run cloud-test.yml --ref <branch> -f script=<name>` runs a name from `.github/cloud-test.json` on a hosted runner. **Fires** on PRs changing the caller or allowlist | No, advisory |
| GitHub Actions `clip-check` (`.github/workflows/clip-check.yml`, same shared workflow running `clip-check`) | **Fires** on PRs changing `dist/clips/`, `tools/grade_clips.py`, `check_ink.py`, `navy_point.py`, or `requirements.txt`: every frame decoded as BT.709 and BT.601 (decision 93) | No in the ruleset; reviewers wait for it on clip changes |
