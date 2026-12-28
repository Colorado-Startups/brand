# tokens

The design tokens: one source, two built files, plus the code and chart themes built from them. Decisions 51, 68, 69, 80 and 94.

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EBF5FE","primaryTextColor":"#001970","primaryBorderColor":"#001970","lineColor":"#001970","textColor":"#001970"}}}%%
flowchart LR
  S[research/color/state.yaml<br/>State primaries] --> B[brand_tokens.yaml<br/>spectrum, roles, region mode, gates]
  T[type.yaml<br/>families, v2 scale] --> K
  B --> K[tools/build_guide_data.py<br/>contrast matrix, color-vision check]
  K --> C[dist/tokens.css]
  K --> J[dist/tokens.json]
  K --> X[tools/build_exports.py]
  X --> E[Tailwind v4 and v3, dist/figma/, dist/quality-tokens.css]
  C --> W[website, guide]
  J --> W
  CT[code_theme.yaml<br/>chart_theme.yaml] --> TH[tools/build_themes.py<br/>run by the builder]
  B --> TH
  TH --> CO[dist/code-theme/<br/>Shiki and VS Code]
  TH --> CH[dist/chart-theme.json]
```

| File | Holds |
|---|---|
| `brand_tokens.yaml` | The Prism: 7 hues in 4 steps (mist, glow, mark, ink), plus light and navy, each with its OKLCH. 42 color roles, each a `value` and a one-line `why`; the 7 night-band names carry `deprecated`. The 12 old-name aliases. Region mode. The contrast matrix's grounds and minimums, and the map-mark separation check. Space, radius, line, size and shadow. The recorded role contrast ratios (`contrast`) |
| `role-map.md` | Every role's and alias's old value and its new one, what is gone, and what consumers must change (decision 80) |
| `type.yaml` | The families with their licences and sources: Aileron, Atkinson Hyperlegible, the Trebuchet MS fallback, and Atkinson Hyperlegible Mono for code (SIL OFL 1.1, read at its source 2026-11-28). The v2 type scale carried over unchanged. No new scale (decision 49) |
| `code_theme.yaml` | Colorado Light, the code theme (decision 94): each syntax scope group's ink, the semantic token colors, every VS Code chrome key grouped by its value, and the grounds, pairs and areas the build gates |
| `chart_theme.yaml` | The chart theme (decision 94): seven series in fixed order, mark and ink alternating, each with a pattern, dash and marker; the recorded neighbor distances; chrome, status, the sequential ramp, mark specs and type |

| Rule | Detail |
|---|---|
| Names | Every role, alias, space, radius, line and size name is v2's (`baseline/v2/brand_tokens.yaml`), so the website's code keeps working. The 7 night-band names stay for one major with light values; `v6.0.0` removes them |
| Values | A value is a spectrum step (`bluebird.ink`, `light`, `navy`), a State primary (`"@Red"`, from `research/color/state.yaml`) or `#RRGGBB`. State Red, State Yellow and State Blue stay exact. Neutral UI keeps its navy and teal tints (`surface`, `surface-2`, `rule`, `border`, `text-dim`, `stone`, `stone-edge`); `accent-deep` is the one shade |
| Light only | No night value, no dark theme (decision 69). The builder refuses a role key other than `value`, `why` and `deprecated` |
| The navy floor | Nothing is darker than navy `#001970` (decision 79). `bash tools/verify.sh` runs `tools/check_ink.py --block` on `tokens/` and `dist/`. Never write the CSS keyword navy: it is #000080, darker than State Blue. Write `var(--cs-navy)` |
| Role contrast | WCAG 2.2: the builder recomputes every recorded ratio and fails if one is wrong or under its `min` (4.5 for text, 3 for large text and UI parts) |
| Contrast matrix | Every ink, navy included, and every mark on white, each of the 7 mists, `surface`, `surface-2` and `stone`, plus navy on every glow: 172 pairs, written to `dist/tokens.json`. The build fails on an ink under 4.5, a mark under 3, navy under 4.5 on a glow or 13.6 on a mist, or a mist under OKLCH lightness 0.95 (plan section 6). Lowest today: Meadow ink on stone 4.56, Alpenglow mark on stone 3.04 |
| Floors | The builder holds these minimums itself, and the 0.110 map-mark distance and the role floors (4.5 text, 3 for `border`, `focus`, `focus-on-night`, `fire`) too. A `min` here can only raise one: the stricter wins. Leaving white, a mist, `surface`, `surface-2` or `stone` out of `matrix.grounds` fails the build (issue #100) |
| Color vision | Neighbor regions' map marks stay 0.110 or more apart (OKLab) in normal vision, protan, deutan, tritan (Machado 2009, full severity) and grayscale. Neighbors are `data/world.yaml`'s: zones that touch on the map (decision 109). Six marks cannot all clear the bar, so regions that never touch differ by label, pattern and dash instead (`data/map-style.yaml`). Worst today: Graviton Upland beside Neuron Basin, and beside Fluxon Ridge, in grayscale, 0.122 |
| Code theme | Every syntax color at 4.5:1 or more on every ground it sits on (white, the line highlight, the selection, find and word highlights, diff and peek grounds), alpha drawn as VS Code draws it. Every chrome text pair at 4.5, every icon, border and bright ANSI color at 3. No area wider than a control darker than OKLCH lightness 0.70. Lowest today: Meadow ink on the find match, 4.55 |
| Chart theme | Neighboring series, and the ring pair (series 6 beside series 1), 0.110 or more apart in the five visions above, and 0.150 in normal vision (the dataviz validator's floor). Every series inside the validator's lightness band and over its chroma floor, at 3:1 on the surface and the panel. Worst today: 0.111, series 2 and 3 in grayscale |
| Change | Edit the yaml, run `python3 tools/build_guide_data.py`, commit `dist/` in the same PR. `verify.sh` runs `--check` and blocks a stale `dist/` |
| Left out | v2's `texture` limits: they bound art tiles the website draws itself, and art is not a token. The State web step `primary-darker`, darker than navy (`state_web_drop`) |

| Built file | Names |
|---|---|
| `dist/tokens.css` | `:root` with `color-scheme: only light`: `--co-<state color>` (7 primaries), `--co-web-<step>` (21 State web steps), `--cs-<hue>-<step>` (28), `--cs-light`, `--cs-navy`, `--c-<role>` (42), `--c-<old name>` (12), `--s-<n>`, `--r-<name>`, `--line-<name>`, `--size-<name>`, `--sh-<name>`, `--t-<name>`, and the statewide region mode. Then one `[data-region="<id>"]` block per region |
| `dist/tokens.json` | The same set in the Design Tokens format (DTCG 2025.10): `palette`, `spectrum` (OKLCH in `$extensions`), `color` (`$deprecated` on the night band, the step in `$extensions`), `alias`, `region` (each region's value under `$extensions` `modes`). The root `$extensions` hold the role contrast records, the matrix and the separation check |
| `dist/code-theme/colorado-light.vscode.json` | A VS Code color theme: `colors`, `tokenColors`, `semanticTokenColors` |
| `dist/code-theme/colorado-light.shiki.json` | The same theme in the shape Shiki's bundled themes use (`name`, `displayName`, `type`, `colors`, `tokenColors`) |
| `dist/chart-theme.json` | The series with hex, pattern, dash in px and marker; chrome, status and the ramp as hex; the checks |
| `dist/tokens.tailwind.css` | Tailwind v4: one `@theme` that resets the default palette (`--color-*: initial`), then `--color-<hue>-<step>`, `--color-light`, `--color-navy`, `--color-white`, `--color-<role>` (35 live roles) and the statewide region mode; then one `[data-region]` block per region (decision 95) |
| `dist/tailwind.preset.js` | Tailwind v3: the same colors as a preset in plain CommonJS; its plugin sets `--cs-region-*` on `:root` and per region |
| `dist/figma/` | DTCG 2025.10, one file per Figma mode: `base.tokens.json` (the Prism, the live roles as aliases, space, radius, line, size and type in px) for a collection named "Colorado Startups", then `statewide`, `photon-mountain`, `plasma-prairie`, `fluxon-ridge`, `therma-mesa`, `graviton-upland`, `neuron-basin` and `zeolite-plateau` for one "Region" collection with eight modes, each value aliased to the base by `com.figma.aliasData` |
| `dist/quality-tokens.css` | Git Crafter's Quality page colors: every name its `quality/render/tokens.css` defines at v7.2.0, from a brand role or step. `--c-night` is navy there, the page's strong fill, since the brand's night band is light |

Region mode in use:

```html
<section data-region="fluxon-ridge" style="background: var(--cs-region-ground)">
  <span class="chip" style="background: var(--cs-region-fill); color: var(--cs-on-region-fill)">Fluxon Ridge</span>
  <a style="color: var(--cs-region-ink)">Southern Colorado</a>
</section>
```

Owner: S12.
