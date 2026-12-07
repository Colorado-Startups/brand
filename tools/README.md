# tools

| File | Does | Exit |
|---|---|---|
| `verify.sh` | Runs every check below, and the Quality page's color collector test (`quality/collectors/color.test.mjs`); CI runs it | 1 on any finding |
| `check_dashes.py` | No em dash or spaced en dash | 0 clean, 1 finding, 2 usage, 3 could not check |
| `franchise_gate.py` | No franchise name in `data/`, `dist/`, `guide/`, `templates/`, `logo/`; `--dir site` scans the built site. Joins the vendored rule and `data/words.yaml` `never`, and self-tests every sample there (decisions 30 and 49) | same |
| `check_ink.py` | The navy floor (decision 79): no color darker than navy `#001970`, no deep color without chroma, no pure grey; black by name or alpha, SVG black paint, Tailwind black and dark-grey classes, dark-scheme selectors. Scans `tokens/`, `dist/`, `guide/`, `templates/`, `data/`, `logo/`; `--dir DIR` for a built site or consumer repo. Warn mode by default; `--block` exits 1 on a finding, and `verify.sh` runs it on `tokens/` and `dist/` (decision 80). Exceptions: `check_ink_exempt.json`, kept honest by `--check-exempt`. `--raster` reads pixels instead, on each file as shipped (decision 82): under-floor pixels 0.1% or less, no connected under-floor patch over 16 px, and with `--ground` a mean lightness of 0.70 for an image behind text. Video is a note here; `grade_clips.py --check` reads its every frame. `verify.sh` blocks on `--raster --dir dist` (decision 99). Raster mode needs Pillow | warn: 0; `--block`: 0 clean, 1 finding; 2 usage, 3 could not check or no Pillow in raster mode |
| `navy_point.py` | The navy point (decision 82), the last step before a picture is encoded: tones under OKLab lightness 0.30 lift to 0.30 and take navy's hue by depth; black becomes `#001D7D`. `FILE...` grades in place (PNG and ICO lossless, JPEG at quality 92, settled so the encode does not push pixels back under the floor; metadata copied byte for byte). `--flat` for icons drawn in State Blue and white: only under-floor pixels move, to navy itself. Needs Pillow | 0 done, 1 self-test failure, 2 usage or a file it cannot grade, 3 no Pillow |
| `photo_grade.py` | Photos of real Colorado (U29, decision 104). `ingest ID FILE` takes a photo the owner approved for a candidate in `art/photos/starter-set.json` (its `approved` date) and writes `dist/photos/ID.jpg` plus its row in `dist/photos/credits.json`. No people: the candidate's `crop` box if any, in the upright photo's pixels (decision 108), the navy point (`navy_point.py`'s curve and settle), long edge 2400 px, quality 92, EXIF dropped. People: never graded and never re-encoded (decision 98), scan data copied byte for byte. Credit goes in IPTC (Creator, Credit Line, Copyright Notice, Source) and the capture label plus `csart:Source` in XMP, the only XMP the public-tree scan passes. Refuses a licence off the allowlist, a sacred place, a file that is not the one reviewed, a candidate with no `approved` date, a crop outside the upright photo or on a people photo, a turned or non-JPEG people photo. `--check` tests the candidate list, the credits file and `dist/photos/` against each other and the rules; `--self-test` runs a synthetic photo through both paths. Needs Pillow | 0 clean, 1 finding or self-test failure, 2 usage or a refused photo, 3 no Pillow |
| `render-audit/` | The rendered audit (U14). `audit.mjs` builds `quality/dist/` with the Git Crafter pages action's own steps at the commit `pages.yml` pins (#130), then the site with `pages.yml`'s own "Assemble the site" commands, loads each page at 375 and 1280 px in Playwright (pinned in its `package.json`), and collects every visible element's computed colors with their selectors: text, background, border, outline, fill, stroke, shadows, gradients, pseudo-elements, with dark preferred too, on focus, after each click, dialog backdrops, form-control system colors, theme-color, manifest and WebGL clear colors, and the same inside every iframe but clicks (#98). It saves full-page screenshots and video posters. `judge.py` judges each color with `check_ink.py`'s own functions, adds the ground, system-color and color-scheme page rules, and runs `check_ink.py --raster` on the screenshots. Cloud only (decision 16): `gh workflow run cloud-test.yml --ref <branch> -f script=rendered-audit`; output in the run's artifact. `--site DIR --base PATH` audits another built site | warn: 0; `--block`: 0 clean, 1 finding; 2 usage, 3 could not check, a page or frame not read included. `judge.py --self-test` runs in `verify.sh`; `audit.mjs --self-test` runs first in the cloud |
| `fibo_budget.py` | FIBO call guard: `reserve N` refuses past 1,950 a month (decision 35) | same |
| `grade_clips.py` | The navy point for the theme clips (decision 99). `--out DIR` decodes each `dist/clips/` file with ffmpeg, grades every frame with `navy_point.py`'s curve, encodes with the export's codec and settings (`art/render/clip-space/app.py`), settles as `navy_point.py` does a JPEG, and tests every frame of the file as written; `DIR/report.json` holds every figure. `--check` runs that raster test on every frame of the shipped clips; `--records REPORT` writes the hashes, sizes and seam into `dist/clips/*.json`. Its curve and floor tables match `navy_point.py` and `check_ink.py` exactly (self-test). ffmpeg is used only where `CI` is set: cloud only, `gh workflow run cloud-test.yml --ref <branch> -f script=grade-clips` or `-f script=clip-check`. Needs numpy and Pillow | 0 pass, 1 a frame or file fails, 2 usage or a refused file, 3 no numpy, Pillow or ffmpeg |
| `requirements.txt` | Pillow, numpy and PyYAML, pinned exactly. CI installs them (`ci.yml`), as do the two clip entries in `.github/cloud-test.json` (decision 99) | |
| `build_guide_data.py` | Builds `dist/brand.json` (the guide's data, from `data/`, `tokens/type.yaml`, `research/color/state.yaml` and `TRADEMARKS.md`), `dist/tokens.css` and `dist/tokens.json` (from `tokens/`, decisions 51 and 80). `brand.json` lists every `dist/` file but itself with its sha256. Fails if a recorded OKLCH value, contrast ratio or color-vision distance is wrong; if a role pair is under its min; if any ink or mark in the contrast matrix is under 4.5 or 3 on a ground; or if the region map marks come closer than 0.110 in normal vision, protan, deutan, tritan or grayscale. Those floors are fixed in the tool (issue #100): each gate takes the stricter of its floor and the YAML value, and the matrix must measure white, every mist, `surface`, `surface-2` and `stone`. Uses `check_ink.py`'s color math. Needs PyYAML, so `verify.sh` runs `--check` and reports a missing PyYAML as a note. It also runs `build_themes.py` and `build_exports.py`, below | `--check`: 0 fresh, 1 stale or a token rule failed, 3 no PyYAML |
| `build_themes.py` | The code theme, chart theme and map style (decision 94): `dist/code-theme/colorado-light.{shiki,vscode}.json`, `dist/chart-theme.json` and `dist/map-style.json`, from `tokens/code_theme.yaml`, `tokens/chart_theme.yaml` and `data/map-style.yaml`. No command line: `build_guide_data.py` loads it, so its `--check` covers these files and its `--self-test` runs this file's 26 bad samples. Fails on a color under the navy floor, a syntax color under 4.5:1 on a ground it sits on, a chrome pair under its min, an area darker than lightness 0.70, chart neighbors under 0.110 apart in any of five visions or 0.150 in normal vision, a map line without its navy casing, or a map value that disagrees with region mode or `data/world.yaml` | through `build_guide_data.py` |
| `build_exports.py` | The token exports (decision 95), called by `build_guide_data.py` on the checked token model, so they are written, `--check`ed and hashed with `dist/tokens.css`: `dist/tokens.tailwind.css` (Tailwind v4 `@theme`), `dist/tailwind.preset.js` (Tailwind v3, plain CommonJS), `dist/figma/` (one DTCG 2025.10 file per Figma mode) and `dist/quality-tokens.css` (every name Git Crafter's Quality page draws with, from a brand role or step). Gates each file; its self-test runs inside `build_guide_data.py --self-test` | as `build_guide_data.py` |
| `tailwind-check/` | Proves the Tailwind exports compile (U11). `check.mjs` builds a page with every brand color as `bg-`, `text-` and `border-` classes, compiles it with Tailwind v4 (the CSS file) and v3 (the preset), checks every class against its value, that Tailwind's black and dark greys do not compile, and the region blocks. Cloud only (decision 16): `gh workflow run cloud-test.yml --ref <branch> -f script=tailwind-exports`; output in the run's artifact. No lockfile: this Mac's npm sets `allow-remote = none`, and with it `npm install --package-lock-only` refused to fetch the optional `@tailwindcss/oxide-wasm32-wasi` tarball, so the cloud entry runs `npm install` on the exact pins in `package.json` and keeps the lockfile it resolved in `out/` | 0 pass, 1 finding, 3 packages missing |
| `build_skill.py` | Builds the brand skill for Claude sessions (decision 87): `dist/skill/colorado-startups-brand/SKILL.md`, its byte copy in `plugin/skills/`, `dist/skill/CLAUDE-block.md` for consumer `CLAUDE.md` files, and the plugin's `plugin/.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`. Reads `data/`, `dist/brand.json`, `dist/tokens.json` and `dist/tokens.css`; imports the navy floor, franchise and dash rules from the tools above, so a color under navy never reaches the skill. Fails on a path that does not exist, more than 400 lines, a dash, a franchise name or a flagged color. Rerun it in any PR that changes `data/` or `dist/tokens.*`. Needs PyYAML | `--check`: 0 fresh, 1 stale or a rule failed, 3 no PyYAML |
| `../templates/` | Not a tool here, but `verify.sh` runs its two self-tests: `qr.py` (standard library) and `build.py` (Pillow and PyYAML, else a note). The rebuild-and-diff of `dist/templates/` runs in the cloud: `gh workflow run cloud-test.yml --ref <branch> -f script=templates` (decision 102; `templates/README.md`) | same |
| `vendor/` | Byte copies from the website at `b8d3a92`: `export_scan.py` (leak scan) and the franchise rule | same |

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EBF5FE","primaryTextColor":"#001970","primaryBorderColor":"#001970","lineColor":"#001970","textColor":"#001970"}}}%%
flowchart LR
  V[verify.sh] --> D[check_dashes.py]
  V --> F[franchise_gate.py]
  V --> I["check_ink.py warn, block on tokens/ and dist/"]
  V --> R["check_ink.py --raster warn, block on dist/"]
  V --> G["grade_clips.py self-test, --check where CI has ffmpeg"]
  C2[cloud-test grade-clips, clip-check] --> G
  V --> N[navy_point.py --self-test]
  V --> PG["photo_grade.py --self-test, --check"] --> N
  V --> J[render-audit/judge.py self-test]
  C[cloud-test rendered-audit] --> A[render-audit/audit.mjs] --> J2[judge.py] --> I
  V --> Q[node --test color collector]
  V --> B[fibo_budget.py check]
  V --> D2[build_guide_data.py --check] --> T[build_themes.py]
  D2 --> X[build_exports.py]
  TW[cloud-test tailwind-exports] --> W[tailwind-check/check.mjs]
  V --> S[build_skill.py --check]
  V --> TQ["templates/ self-tests"]
  C2[cloud-test templates] --> TB["templates/build.py --check"]
  V --> E[vendor/export_scan.py]
```

## What the rendered audit does not cover

The cloud entry runs in warn mode until `quality/process.html` is clean (#196), then with `--block`. These states stay out of its reach (#98).

| Not covered | Why | Covered instead |
|---|---|---|
| Closed shadow roots | Script cannot reach inside one; the walk enters open ones | The raster test on the screenshots |
| `:hover` | No pass moves the pointer | `check_ink.py` on the source CSS |
| `::selection` | Nothing is selected; the walk reads `::before`, `::after`, `::marker`, `::placeholder` and `::backdrop` only | `check_ink.py` on the source CSS |
| `::first-line` | Not read, for the same reason | `check_ink.py`; the raster test |
| Scrollbars | No pass reads `scrollbar-color` or `::-webkit-scrollbar` | `check_ink.py` on the source CSS |
| Clicks inside an iframe | A click there could navigate the frame | The frame's walk, focus and dialog passes |

`check_ink.py` reads this repo's own source only. The Quality and Process pages' CSS comes from Git Crafter at the pinned commit, so for them the audit and the raster test are the whole check.

Owner: S10. Every check ships a self-test.
