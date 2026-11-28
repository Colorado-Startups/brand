# tools

| File | Does | Exit |
|---|---|---|
| `verify.sh` | Runs every check below, and the Quality page's color collector test (`quality/collectors/color.test.mjs`); CI runs it | 1 on any finding |
| `check_dashes.py` | No em dash or spaced en dash | 0 clean, 1 finding, 2 usage, 3 could not check |
| `franchise_gate.py` | No franchise name in `data/`, `dist/`, `guide/`, `templates/`, `logo/`; `--dir site` scans the built site. Joins the vendored rule and `data/words.yaml` `never`, and self-tests every sample there (decisions 30 and 49) | same |
| `check_ink.py` | The navy floor (decision 79): no color darker than navy `#001970`, no deep color without chroma, no pure grey; black by name or alpha, SVG black paint, Tailwind black and dark-grey classes, dark-scheme selectors. Scans `tokens/`, `dist/`, `guide/`, `templates/`, `data/`, `logo/`; `--dir DIR` for a built site or consumer repo. Warn mode by default; `--block` exits 1 on a finding, and `verify.sh` runs it on `tokens/` and `dist/` (decision 80). Exceptions: `check_ink_exempt.json`, kept honest by `--check-exempt`. Text only; U13 adds pixels | warn: 0; `--block`: 0 clean, 1 finding; 2 usage, 3 could not check |
| `render-audit/` | The rendered audit (U14). `audit.mjs` builds the site with `pages.yml`'s own "Assemble the site" commands, loads each page at 375 and 1280 px in Playwright (pinned in its `package.json`), and collects every visible element's computed colors with their selectors: text, background, border, outline, fill, stroke, shadows, gradients, pseudo-elements, with dark preferred too, on focus, after each click, dialog backdrops, form-control system colors, theme-color, manifest and WebGL clear colors. It saves full-page screenshots and video posters. `judge.py` judges each color with `check_ink.py`'s own functions, adds the ground, system-color and color-scheme page rules, and runs `check_ink.py --raster` on the screenshots once U13 adds it. Cloud only (decision 16): `gh workflow run cloud-test.yml --ref <branch> -f script=rendered-audit`; output in the run's artifact. `--site DIR --base PATH` audits another built site | warn: 0; `--block`: 0 clean, 1 finding; 2 usage, 3 could not check. `judge.py --self-test` runs in `verify.sh`; `audit.mjs --self-test` runs first in the cloud |
| `fibo_budget.py` | FIBO call guard: `reserve N` refuses past 1,950 a month (decision 35) | same |
| `build_guide_data.py` | Builds `dist/brand.json` (the guide's data, from `data/`, `tokens/type.yaml`, `research/color/state.yaml` and `TRADEMARKS.md`), `dist/tokens.css` and `dist/tokens.json` (from `tokens/`, decisions 51 and 80). `brand.json` lists every `dist/` file but itself with its sha256. Fails if a recorded OKLCH value, contrast ratio or color-vision distance is wrong; if a role pair is under its min; if any ink or mark in the contrast matrix is under 4.5 or 3 on a ground; or if the region map marks come closer than 0.110 in normal vision, protan, deutan, tritan or grayscale. Those floors are fixed in the tool (issue #100): each gate takes the stricter of its floor and the YAML value, and the matrix must measure white, every mist, `surface`, `surface-2` and `stone`. Also writes the exports from `build_exports.py`. Uses `check_ink.py`'s color math. Needs PyYAML, so `verify.sh` runs `--check` and reports a missing PyYAML as a note | `--check`: 0 fresh, 1 stale or a token rule failed, 3 no PyYAML |
| `build_exports.py` | The token exports (decision 95), called by `build_guide_data.py` on the checked token model, so they are written, `--check`ed and hashed with `dist/tokens.css`: `dist/tokens.tailwind.css` (Tailwind v4 `@theme`), `dist/tailwind.preset.js` (Tailwind v3, plain CommonJS), `dist/figma/` (one DTCG 2025.10 file per Figma mode) and `dist/quality-tokens.css` (every name Git Crafter's Quality page draws with, from a brand role or step). Gates each file; its self-test runs inside `build_guide_data.py --self-test` | as `build_guide_data.py` |
| `tailwind-check/` | Proves the Tailwind exports compile (U11). `check.mjs` builds a page with every brand color as `bg-`, `text-` and `border-` classes, compiles it with Tailwind v4 (the CSS file) and v3 (the preset), checks every class against its value, that Tailwind's black and dark greys do not compile, and the region blocks. Cloud only (decision 16): `gh workflow run cloud-test.yml --ref <branch> -f script=tailwind-exports`; output in the run's artifact. No lockfile: this Mac's npm sets `allow-remote = none`, and with it `npm install --package-lock-only` refused to fetch the optional `@tailwindcss/oxide-wasm32-wasi` tarball, so the cloud entry runs `npm install` on the exact pins in `package.json` and keeps the lockfile it resolved in `out/` | 0 pass, 1 finding, 3 packages missing |
| `build_skill.py` | Builds the brand skill for Claude sessions (decision 87): `dist/skill/colorado-startups-brand/SKILL.md`, its byte copy in `plugin/skills/`, `dist/skill/CLAUDE-block.md` for consumer `CLAUDE.md` files, and the plugin's `plugin/.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`. Reads `data/`, `dist/brand.json`, `dist/tokens.json` and `dist/tokens.css`; imports the navy floor, franchise and dash rules from the tools above, so a color under navy never reaches the skill. Fails on a path that does not exist, more than 400 lines, a dash, a franchise name or a flagged color. Rerun it in any PR that changes `data/` or `dist/tokens.*`. Needs PyYAML | `--check`: 0 fresh, 1 stale or a rule failed, 3 no PyYAML |
| `vendor/` | Byte copies from the website at `b8d3a92`: `export_scan.py` (leak scan) and the franchise rule | same |

```mermaid
flowchart LR
  V[verify.sh] --> D[check_dashes.py]
  V --> F[franchise_gate.py]
  V --> I["check_ink.py warn, block on tokens/ and dist/"]
  V --> J[render-audit/judge.py self-test]
  C[cloud-test rendered-audit] --> A[render-audit/audit.mjs] --> J2[judge.py] --> I
  V --> Q[node --test color collector]
  V --> B[fibo_budget.py check]
  V --> D2[build_guide_data.py --check] --> X[build_exports.py]
  T[cloud-test tailwind-exports] --> W[tailwind-check/check.mjs]
  V --> S[build_skill.py --check]
  V --> E[vendor/export_scan.py]
```

Owner: S10. Every check ships a self-test.
