# tools

| File | Does | Exit |
|---|---|---|
| `verify.sh` | Runs every check below, and the Quality page's color collector test (`quality/collectors/color.test.mjs`); CI runs it | 1 on any finding |
| `check_dashes.py` | No em dash or spaced en dash | 0 clean, 1 finding, 2 usage, 3 could not check |
| `franchise_gate.py` | No franchise name in `data/`, `dist/`, `guide/`, `templates/`, `logo/`; `--dir site` scans the built site. Joins the vendored rule and `data/words.yaml` `never`, and self-tests every sample there (decisions 30 and 49) | same |
| `check_ink.py` | The navy floor (decision 79): no color darker than navy `#001970`, no deep color without chroma, no pure grey; black by name or alpha, SVG black paint, Tailwind black and dark-grey classes, dark-scheme selectors. Scans `tokens/`, `dist/`, `guide/`, `templates/`, `data/`, `logo/`; `--dir DIR` for a built site or consumer repo. Warn mode by default; `--block` exits 1 on a finding, and `verify.sh` runs it on `tokens/` and `dist/` (decision 80). Exceptions: `check_ink_exempt.json`, kept honest by `--check-exempt`. `--raster` reads pixels instead, on each file as shipped (decision 82): under-floor pixels 0.1% or less, no connected under-floor patch over 16 px, and with `--ground` a mean lightness of 0.70 for an image behind text. Video is a note (needs ffmpeg). Raster mode needs Pillow | warn: 0; `--block`: 0 clean, 1 finding; 2 usage, 3 could not check or no Pillow in raster mode |
| `navy_point.py` | The navy point (decision 82), the last step before a picture is encoded: tones under OKLab lightness 0.30 lift to 0.30 and take navy's hue by depth; black becomes `#001D7D`. `FILE...` grades in place (PNG and ICO lossless, JPEG at quality 92, settled so the encode does not push pixels back under the floor; metadata copied byte for byte). `--flat` for icons drawn in State Blue and white: only under-floor pixels move, to navy itself. Needs Pillow | 0 done, 1 self-test failure, 2 usage or a file it cannot grade, 3 no Pillow |
| `render-audit/` | The rendered audit (U14). `audit.mjs` builds the site with `pages.yml`'s own "Assemble the site" commands, loads each page at 375 and 1280 px in Playwright (pinned in its `package.json`), and collects every visible element's computed colors with their selectors: text, background, border, outline, fill, stroke, shadows, gradients, pseudo-elements, with dark preferred too, on focus, after each click, dialog backdrops, form-control system colors, theme-color, manifest and WebGL clear colors. It saves full-page screenshots and video posters. `judge.py` judges each color with `check_ink.py`'s own functions, adds the ground, system-color and color-scheme page rules, and runs `check_ink.py --raster` on the screenshots. Cloud only (decision 16): `gh workflow run cloud-test.yml --ref <branch> -f script=rendered-audit`; output in the run's artifact. `--site DIR --base PATH` audits another built site | warn: 0; `--block`: 0 clean, 1 finding; 2 usage, 3 could not check. `judge.py --self-test` runs in `verify.sh`; `audit.mjs --self-test` runs first in the cloud |
| `fibo_budget.py` | FIBO call guard: `reserve N` refuses past 1,950 a month (decision 35) | same |
| `build_guide_data.py` | Builds `dist/brand.json` (the guide's data, from `data/`, `tokens/type.yaml`, `research/color/state.yaml` and `TRADEMARKS.md`), `dist/tokens.css` and `dist/tokens.json` (from `tokens/`, decisions 51 and 80). `brand.json` lists every `dist/` file but itself with its sha256. Fails if a recorded OKLCH value, contrast ratio or color-vision distance is wrong; if a role pair is under its min; if any ink or mark in the contrast matrix is under 4.5 or 3 on a ground; or if the region map marks come closer than 0.110 in normal vision, protan, deutan, tritan or grayscale. Uses `check_ink.py`'s color math. Needs PyYAML, so `verify.sh` runs `--check` and reports a missing PyYAML as a note. It also runs `build_themes.py`, below | `--check`: 0 fresh, 1 stale or a token rule failed, 3 no PyYAML |
| `build_themes.py` | The code theme, chart theme and map style (decision 94): `dist/code-theme/colorado-light.{shiki,vscode}.json`, `dist/chart-theme.json` and `dist/map-style.json`, from `tokens/code_theme.yaml`, `tokens/chart_theme.yaml` and `data/map-style.yaml`. No command line: `build_guide_data.py` loads it, so its `--check` covers these files and its `--self-test` runs this file's 26 bad samples. Fails on a color under the navy floor, a syntax color under 4.5:1 on a ground it sits on, a chrome pair under its min, an area darker than lightness 0.70, chart neighbors under 0.110 apart in any of five visions or 0.150 in normal vision, a map line without its navy casing, or a map value that disagrees with region mode or `data/world.yaml` | through `build_guide_data.py` |
| `build_skill.py` | Builds the brand skill for Claude sessions (decision 87): `dist/skill/colorado-startups-brand/SKILL.md`, its byte copy in `plugin/skills/`, `dist/skill/CLAUDE-block.md` for consumer `CLAUDE.md` files, and the plugin's `plugin/.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`. Reads `data/`, `dist/brand.json`, `dist/tokens.json` and `dist/tokens.css`; imports the navy floor, franchise and dash rules from the tools above, so a color under navy never reaches the skill. Fails on a path that does not exist, more than 400 lines, a dash, a franchise name or a flagged color. Rerun it in any PR that changes `data/` or `dist/tokens.*`. Needs PyYAML | `--check`: 0 fresh, 1 stale or a rule failed, 3 no PyYAML |
| `vendor/` | Byte copies from the website at `b8d3a92`: `export_scan.py` (leak scan) and the franchise rule | same |

```mermaid
flowchart LR
  V[verify.sh] --> D[check_dashes.py]
  V --> F[franchise_gate.py]
  V --> I["check_ink.py warn, block on tokens/ and dist/"]
  V --> R[check_ink.py --raster warn]
  V --> N[navy_point.py --self-test]
  V --> J[render-audit/judge.py self-test]
  C[cloud-test rendered-audit] --> A[render-audit/audit.mjs] --> J2[judge.py] --> I
  V --> Q[node --test color collector]
  V --> B[fibo_budget.py check]
  V --> D2[build_guide_data.py --check] --> T[build_themes.py]
  V --> S[build_skill.py --check]
  V --> E[vendor/export_scan.py]
```

Owner: S10. Every check ships a self-test.
