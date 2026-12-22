# tools

| File | Does | Exit |
|---|---|---|
| `verify.sh` | Runs every check below and `node --test quality/collectors/*.test.mjs`; CI runs it | 1 on any finding |
| `franchise_gate.py` | Blocks franchise names in `data/`, `dist/`, `guide/`, `templates/`, `logo/`; `--dir DIR` scans a built site. Joins the vendored rule and `data/words.yaml` `never` (decisions 30 and 49) | 0 clean, 1 finding, 2 usage, 3 could not check |
| `check_ink.py` | Navy floor (decision 79): no color darker than `#001970`, no deep low-chroma color, no pure grey, no black paint/classes/dark-scheme selectors. Warn by default; `--block` fails on findings (`verify.sh` blocks on `tokens/` and `dist/`, decision 80). `--dir DIR` scans another folder; `--check-exempt` validates `check_ink_exempt.json`. `--raster` reads pixels (`verify.sh` blocks on shipped rasters, needs Pillow, decision 82) | warn: 0; `--block`: 0 clean, 1 finding, 2 usage, 3 could not check or no Pillow |
| `navy_point.py` | Last grade before encoding (decision 82): lifts tones under OKLab L 0.30 to 0.30 with navy hue (`#000000` -> `#001D7D`). `FILE...` grades in place; `--flat` snaps under-floor pixels to navy. Needs Pillow | 0 done, 1 self-test failure, 2 usage or ungradable file, 3 no Pillow |
| `photo_grade.py` | Real Colorado photos (decision 104). `ingest ID FILE` reads approved rows from `art/photos/starter-set.json`, grades non-people photos (people stay ungraded, decision 98), strips EXIF, writes IPTC/XMP credits to `dist/photos/ID.jpg` and `dist/photos/credits.json`. `--check` and `--self-test` need Pillow | 0 clean, 1 finding or self-test failure, 2 usage or refused photo, 3 no Pillow |
| `check_glb.py` | 3D crest check (decision 92): every `dist/3d/*.glb` parses as glTF 2.0, stays under size limit, keeps Meshy IDs in `asset.extras.coloradoStartups`, and shows no texel under navy. Needs Pillow | 0 clean, 1 finding or self-test failure, 2 usage, 3 no Pillow |
| `render-audit/` | Rendered color audit (cloud only, decision 16): `audit.mjs` builds `quality/dist/` and the site, loads pages at 375 and 1280 px in Playwright, captures computed colors and screenshots; `judge.py` scores colors and screenshots using `check_ink.py`. Run via `gh workflow run cloud-test.yml --ref <branch> -f script=rendered-audit` | warn: 0; `--block`: 0 clean, 1 finding, 2 usage, 3 could not check |
| `fibo_budget.py` | FIBO call guard: `reserve N` refuses past 1,950 a month (decision 35) | 0 clean, 1 finding, 2 usage, 3 could not check |
| `grade_clips.py` | Navy point for video clips (decisions 99 and 93). `--out DIR` grades and tags BT.709 via ffmpeg (cloud only when `CI` is set); `--check` validates shipped frames under BT.709 and BT.601; `--records REPORT` updates `dist/clips/*.json`. Needs numpy and Pillow | 0 pass, 1 frame or file failure, 2 usage or refused file, 3 no numpy, Pillow, or ffmpeg |
| `../art/render/ltx_clips.py` | LTX-2.5 clip rendering and export bookkeeping. `verify.sh` runs `--self-test` for duplicate `runs.json` handling (#214) | 0 pass, 1 self-test failure, 2 usage |
| `requirements.txt` | Exact pins for Pillow, numpy, and PyYAML used by CI and `cloud-test.json` | |
| `build_guide_data.py` | Builds `dist/brand.json` (with size and sha256 per download file), `dist/tokens.css`, and `dist/tokens.json`, plus `build_themes.py` and `build_exports.py`. Enforces OKLCH, contrast, and color-vision gates (decisions 51 and 80). Needs PyYAML | `--check`: 0 fresh, 1 stale or rule failed, 3 no PyYAML |
| `build_themes.py` | Loaded by `build_guide_data.py` (decision 94): builds `dist/code-theme/colorado-light.{shiki,vscode}.json`, `dist/chart-theme.json`, and `dist/map-style.json` with navy-floor, contrast, and map casing gates | through `build_guide_data.py` |
| `build_exports.py` | Loaded by `build_guide_data.py` (decision 95): builds `dist/tokens.tailwind.css` (v4), `dist/tailwind.preset.js` (v3), `dist/figma/*.tokens.json` (DTCG 2025.10), and `dist/quality-tokens.css` | through `build_guide_data.py` |
| `tailwind-check/` | Cloud-only Tailwind v4/v3 compile test (`gh workflow run cloud-test.yml --ref <branch> -f script=tailwind-exports`) | 0 pass, 1 finding, 3 packages missing |
| `build_skill.py` | Builds `dist/skill/colorado-startups-brand/SKILL.md`, `plugin/skills/colorado-startups-brand/SKILL.md`, `dist/skill/CLAUDE-block.md`, `plugin/.claude-plugin/plugin.json`, and `.claude-plugin/marketplace.json` (decision 87). Enforces navy floor, franchise gate, max 400 lines, and existing repo paths. Needs PyYAML | `--check`: 0 fresh, 1 stale or rule failed, 3 no PyYAML |
| `build_kits.py` | Release kits (decision 116): `--out DIR --tag vX.Y.Z` writes deterministic `brand-kit.zip`, `organizer-kit.zip`, `press-kit.zip`, and `SHA256SUMS`, verified against `dist/brand.json`. Run by `.github/workflows/release.yml` on signed tag pushes | 0 built, 1 mismatch or self-test failure, 2 usage |
| `../templates/` | `verify.sh` runs `qr.py --self-test`, `build.py --self-test`, `symbols.py --check`, and `lockups.py --self-test --check`. Cloud rebuild: `gh workflow run cloud-test.yml --ref <branch> -f script=templates` | 0 clean, 1 finding, 2 usage, 3 missing deps |
| `vendor/` | Byte copies from `website` at `b8d3a92`: `export_scan.py` (leak scan) and the franchise rule | 0 clean, 1 finding, 2 usage, 3 could not check |

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EBF5FE","primaryTextColor":"#001970","primaryBorderColor":"#001970","lineColor":"#001970","textColor":"#001970"}}}%%
flowchart LR
  V[verify.sh] --> F[franchise_gate.py]
  V --> I["check_ink.py warn, block on tokens/ and dist/"]
  V --> R["check_ink.py --raster, block on shipped rasters"]
  V --> G["grade_clips.py self-test, --check with ffmpeg"]
  CC[cloud-test grade-clips, clip-check] --> G
  V --> GLB["check_glb.py --self-test, --check"]
  V --> LTX["art/render/ltx_clips.py --self-test"]
  V --> N[navy_point.py --self-test]
  V --> PG["photo_grade.py --self-test, --check"] --> N
  V --> J[render-audit/judge.py self-test]
  C[cloud-test rendered-audit] --> A[render-audit/audit.mjs] --> J2[judge.py] --> I
  V --> Q[node --test quality/collectors/*.test.mjs]
  V --> B[fibo_budget.py check]
  V --> D2[build_guide_data.py --check] --> T[build_themes.py]
  D2 --> X[build_exports.py]
  TW[cloud-test tailwind-exports] --> W[tailwind-check/check.mjs]
  V --> S[build_skill.py --check]
  V --> TQ["templates/ qr and build self-tests"]
  V --> SYM["templates/symbols.py --check"]
  V --> LOCK["templates/lockups.py --self-test and --check"]
  V --> K["build_kits.py --self-test"]
  RL["release.yml, on signed tag push"] --> K2["build_kits.py --out"] --> UP["draft, 4 assets, publish"]
  CT[cloud-test templates] --> TB["templates/build.py --check"]
  V --> E[vendor/export_scan.py]
```

## What the rendered audit does not cover

The cloud entry runs with `--block` since `quality/process.html` draws in the brand's tokens (#196). These states stay out of its reach (#98).

| Not covered | Why | Covered instead |
|---|---|---|
| Closed shadow roots | Script cannot reach inside one; open ones are walked | Raster test on screenshots |
| `:hover` | No pass moves the pointer | `check_ink.py` on source CSS |
| `::selection` | Not read; walk reads `::before`, `::after`, `::marker`, `::placeholder`, and `::backdrop` | `check_ink.py` on source CSS |
| `::first-line` | Not read, same reason | `check_ink.py`; raster test |
| Scrollbars | No pass reads `scrollbar-color` or `::-webkit-scrollbar` | `check_ink.py` on source CSS |
| Clicks inside an iframe | Could navigate the frame | Frame walk, focus, and dialog passes |

`check_ink.py` reads this repo's source only. The Quality and Process pages' CSS comes from Bastion at the pinned commit, so for them the audit and raster test are the whole check.

Every check ships a self-test.
