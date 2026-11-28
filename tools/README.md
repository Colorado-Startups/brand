# tools

| File | Does | Exit |
|---|---|---|
| `verify.sh` | Runs every check below, and the Quality page's color collector test (`quality/collectors/color.test.mjs`); CI runs it | 1 on any finding |
| `check_dashes.py` | No em dash or spaced en dash | 0 clean, 1 finding, 2 usage, 3 could not check |
| `franchise_gate.py` | No franchise name in `data/`, `dist/`, `guide/`, `templates/`, `logo/`; `--dir site` scans the built site. Joins the vendored rule and `data/words.yaml` `never`, and self-tests every sample there (decisions 30 and 49) | same |
| `check_ink.py` | The navy floor (decision 79): no color darker than navy `#001970`, no deep color without chroma, no pure grey; black by name or alpha, SVG black paint, Tailwind black and dark-grey classes, dark-scheme selectors. Scans `tokens/`, `dist/`, `guide/`, `templates/`, `data/`, `logo/`; `--dir DIR` for a built site or consumer repo. Warn mode by default; `--block` exits 1 on a finding, and `verify.sh` runs it on `tokens/` and `dist/` (decision 80). Exceptions: `check_ink_exempt.json`, kept honest by `--check-exempt`. `--raster` reads pixels instead, on each file as shipped (decision 82): under-floor pixels 0.1% or less, no connected under-floor patch over 16 px, and with `--ground` a mean lightness of 0.70 for an image behind text. Video is a note here; `grade_clips.py --check` reads its every frame. `verify.sh` blocks on `--raster --dir dist` (decision 99). Raster mode needs Pillow | warn: 0; `--block`: 0 clean, 1 finding; 2 usage, 3 could not check or no Pillow in raster mode |
| `navy_point.py` | The navy point (decision 82), the last step before a picture is encoded: tones under OKLab lightness 0.30 lift to 0.30 and take navy's hue by depth; black becomes `#001D7D`. `FILE...` grades in place (PNG and ICO lossless, JPEG at quality 92, settled so the encode does not push pixels back under the floor; metadata copied byte for byte). `--flat` for icons drawn in State Blue and white: only under-floor pixels move, to navy itself. Needs Pillow | 0 done, 1 self-test failure, 2 usage or a file it cannot grade, 3 no Pillow |
| `render-audit/` | The rendered audit (U14). `audit.mjs` builds the site with `pages.yml`'s own "Assemble the site" commands, loads each page at 375 and 1280 px in Playwright (pinned in its `package.json`), and collects every visible element's computed colors with their selectors: text, background, border, outline, fill, stroke, shadows, gradients, pseudo-elements, with dark preferred too, on focus, after each click, dialog backdrops, form-control system colors, theme-color, manifest and WebGL clear colors. It saves full-page screenshots and video posters. `judge.py` judges each color with `check_ink.py`'s own functions, adds the ground, system-color and color-scheme page rules, and runs `check_ink.py --raster` on the screenshots. Cloud only (decision 16): `gh workflow run cloud-test.yml --ref <branch> -f script=rendered-audit`; output in the run's artifact. `--site DIR --base PATH` audits another built site | warn: 0; `--block`: 0 clean, 1 finding; 2 usage, 3 could not check. `judge.py --self-test` runs in `verify.sh`; `audit.mjs --self-test` runs first in the cloud |
| `fibo_budget.py` | FIBO call guard: `reserve N` refuses past 1,950 a month (decision 35) | same |
| `grade_clips.py` | The navy point for the theme clips (decision 99). `--out DIR` decodes each `dist/clips/` file with ffmpeg, grades every frame with `navy_point.py`'s curve, encodes with the export's codec and settings (`art/render/clip-space/app.py`), settles as `navy_point.py` does a JPEG, and tests every frame of the file as written; `DIR/report.json` holds every figure. `--check` runs that raster test on every frame of the shipped clips; `--records REPORT` writes the hashes, sizes and seam into `dist/clips/*.json`. Its curve and floor tables match `navy_point.py` and `check_ink.py` exactly (self-test). ffmpeg is used only where `CI` is set: cloud only, `gh workflow run cloud-test.yml --ref <branch> -f script=grade-clips` or `-f script=clip-check`. Needs numpy and Pillow | 0 pass, 1 a frame or file fails, 2 usage or a refused file, 3 no numpy, Pillow or ffmpeg |
| `requirements.txt` | Pillow, numpy and PyYAML, pinned exactly. CI installs them (`ci.yml`), as do the two clip entries in `.github/cloud-test.json` (decision 99) | |
| `build_guide_data.py` | Builds `dist/brand.json` (the guide's data, from `data/`, `tokens/type.yaml`, `research/color/state.yaml` and `TRADEMARKS.md`), `dist/tokens.css` and `dist/tokens.json` (from `tokens/`, decisions 51 and 80). `brand.json` lists every `dist/` file but itself with its sha256. Fails if a recorded OKLCH value, contrast ratio or color-vision distance is wrong; if a role pair is under its min; if any ink or mark in the contrast matrix is under 4.5 or 3 on a ground; or if the region map marks come closer than 0.110 in normal vision, protan, deutan, tritan or grayscale. Uses `check_ink.py`'s color math. Needs PyYAML, so `verify.sh` runs `--check` and reports a missing PyYAML as a note | `--check`: 0 fresh, 1 stale or a token rule failed, 3 no PyYAML |
| `build_skill.py` | Builds the brand skill for Claude sessions (decision 87): `dist/skill/colorado-startups-brand/SKILL.md`, its byte copy in `plugin/skills/`, `dist/skill/CLAUDE-block.md` for consumer `CLAUDE.md` files, and the plugin's `plugin/.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`. Reads `data/`, `dist/brand.json`, `dist/tokens.json` and `dist/tokens.css`; imports the navy floor, franchise and dash rules from the tools above, so a color under navy never reaches the skill. Fails on a path that does not exist, more than 400 lines, a dash, a franchise name or a flagged color. Rerun it in any PR that changes `data/` or `dist/tokens.*`. Needs PyYAML | `--check`: 0 fresh, 1 stale or a rule failed, 3 no PyYAML |
| `vendor/` | Byte copies from the website at `b8d3a92`: `export_scan.py` (leak scan) and the franchise rule | same |

```mermaid
flowchart LR
  V[verify.sh] --> D[check_dashes.py]
  V --> F[franchise_gate.py]
  V --> I["check_ink.py warn, block on tokens/ and dist/"]
  V --> R["check_ink.py --raster warn, block on dist/"]
  V --> G["grade_clips.py self-test, --check where CI has ffmpeg"]
  C2[cloud-test grade-clips, clip-check] --> G
  V --> N[navy_point.py --self-test]
  V --> J[render-audit/judge.py self-test]
  C[cloud-test rendered-audit] --> A[render-audit/audit.mjs] --> J2[judge.py] --> I
  V --> Q[node --test color collector]
  V --> B[fibo_budget.py check]
  V --> D2[build_guide_data.py --check]
  V --> S[build_skill.py --check]
  V --> E[vendor/export_scan.py]
```

Owner: S10. Every check ships a self-test.
