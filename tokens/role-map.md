# Role map: v4.5.0 to v5, the Prism

Every `--c-*` name keeps working; this table gives each one's new value (decision 80). The source is `brand_tokens.yaml`, which wins; `tools/build_guide_data.py` gates every value. Old values are from `main` at `6ddc05a`, the same as tag `v4.5.0` for color.

| Count | Roles |
|---|---|
| 42 roles | 25 take a new value, 17 keep theirs |
| 6 new roles | The fill and its navy text for each region decision 105 added (decision 109) |
| 12 aliases | Each follows its role; 2 change (glacier, twilight) |
| 25 night values | All removed, with the dark theme (decision 69) |
| 7 night-band names | Kept for one major with light values, marked deprecated; removed in `v6.0.0` |

## Roles

The rule: each role takes the Prism step nearest its old hue that does its job (mist for grounds, glow for fills under navy text, mark for decoration and borders, ink for text). Neutral UI keeps its navy tints.

| Role | Old value | Old night value (removed) | New value | Step | Why |
|---|---|---|---|---|---|
| ground | #FFFFFF | #000A33 | #FFFFFF | light | Unchanged |
| surface | #F2F4F8 | #061450 | #F2F4F8 | navy tint | Unchanged: the panel the plan gates against |
| surface-2 | #E6E8F1 | #0D1F66 | #E6E8F1 | navy tint | Unchanged: the second panel |
| rule | #D6DAE8 | #26357A | #D6DAE8 | navy tint | Unchanged |
| border | #6675A9 | #7482C2 | #6675A9 | navy tint | Unchanged: 4.48 on white |
| text | #001970 State Blue | #F4F6FF | #001970 | navy | Unchanged |
| text-dim | #384C8F | #B8C2E8 | #384C8F | navy tint | Unchanged: 8.08 on white |
| accent | #FFD100 State Yellow | | #FFD100 | aspen-gold.glow | Unchanged: `--c-accent` stays State Yellow |
| accent-deep | #E0B800 | | #E0B800 | Aspen Gold shade | Unchanged: no step is a pressed fill |
| on-accent | #001970 State Blue | | #001970 | navy | Unchanged |
| **link** | **#C3002F State Red** | #FFD100 | **#0568A4** | **bluebird.ink** | Red now means Graviton Upland or danger, never a link. Visited: Columbine ink #6D47B8 |
| community | #35647E State Right Mountain Teal | #86A2B2 | #067272 | hanging-lake.ink | The Prism's teal; stays apart from the Bluebird link |
| fire | #C3002F State Red | #DE738D | #C3002F | red-rocks.ink | Unchanged: State Red is the Red Rocks ink |
| focus | #001970 State Blue | #FFD100 | #001970 | navy | Unchanged |
| danger | #C3002F State Red | #E48CA1 | #C3002F | red-rocks.ink | Unchanged: danger is Red Rocks |
| night | #000A33 | #00061F | #EBF5FE | bluebird.mist | Deprecated. A light band now |
| on-night | #FFFFFF | | #001970 | navy | Deprecated. Navy on the light band |
| on-night-dim | #B8C2E8 | | #384C8F | navy tint | Deprecated. The text-dim value |
| gold-on-night | #FFD100 State Yellow | | #786101 | aspen-gold.ink | Deprecated. The gold that reads as text on a light band |
| focus-on-night | #FFD100 State Yellow | | #001970 | navy | Deprecated. The navy focus ring |
| danger-on-night | #E48CA1 | | #C3002F | red-rocks.ink | Deprecated. The danger value |
| night-ceiling | #001970 State Blue | | #001970 | navy | Deprecated. Value unchanged; navy is now the floor, not a ceiling |
| brand-teal | #35647E State Right Mountain Teal | | #067272 | hanging-lake.ink | The Prism's teal |
| brand-purple | #6D3A5D State Purple | | #6D47B8 | columbine.ink | The Prism's violet |
| stone | #E3E9ED | #0A1A5C | #E3E9ED | teal tint | Unchanged: the darkest ground in use |
| stone-edge | #AEC1CB | #3A4A8F | #AEC1CB | teal tint | Unchanged |
| bronze | #6D3A5D State Purple | | #6D47B8 | columbine.ink | Same hue family; white on it 6.47 |
| bronze-deep | #4E2A43 | | #001970 | navy | A ledge and pressed state; nothing goes darker than navy |
| on-bronze | #FFFFFF | | #FFFFFF | light | Unchanged |
| accent-ledge | #B29200 | | #9E8107 | aspen-gold.mark | Decoration takes the mark step |
| molten | #FFE673 | | #FAF3DD | aspen-gold.mist | Gradients run glow to mist inside one hue |
| brass | #7A853B State Left Mountain Green | | #9E8107 | aspen-gold.mark | The olive gold that reads as brass |
| sky-wash | #EBF0F2 | #101E26 | #DDFAFA | hanging-lake.mist | The ground for community ink, which moved to Hanging Lake |
| copper-wash | #FAEBEE | #37000D | #EBF5FE | bluebird.mist | The ground for link ink, which moved to Bluebird; the name is v2's |
| pine | #245D38 State Tree Green | #87A692 | #03791F | meadow.ink | The Prism's green |
| pine-wash | #E9EFEB | #0B1C11 | #E8F9E7 | meadow.mist | The ground for pine ink |
| **region-photon-mountain** | **#4A2C84** | #A58FE6 | **#FFD100** | aspen-gold.glow | The region's slice, white and Aspen Gold; a fill under navy text |
| on-region-photon-mountain | #FFFFFF | #000A33 | #001970 | navy | Navy on the glow, 10.47 |
| **region-fluxon-ridge** | **#C67273** | #E8A3B4 | **#B296FF** | columbine.glow | The region's dedicated slice, Columbine (decisions 140 and 152) |
| on-region-fluxon-ridge | #000A33 | #000A33 | #001970 | navy | Was below the floor; navy on the glow, 6.34 |
| **region-plasma-prairie** | **#7A2A1E** | #D9703F | **#FF9B5A** | alpenglow.glow | The region's slice, Alpenglow alone since decision 109 (renamed decision 152) |
| on-region-plasma-prairie | #FFFFFF | #000A33 | #001970 | navy | Navy on the glow, 7.35 |
| region-therma-mesa | none, new | none | **#75E07C** | meadow.glow | Locked as Therma Mesa (decision 152); its slice, Meadow |
| on-region-therma-mesa | none, new | none | #001970 | navy | Navy on the glow, 9.26 |
| region-zeolite-plateau | none, new | none | **#71BFFF** | bluebird.glow | 7th region in Grand Junction (decisions 140 and 152); its slice, Bluebird |
| on-region-zeolite-plateau | none, new | none | #001970 | navy | Navy on the glow, 7.72 |
| region-graviton-upland | none, new | none | **#FD7276** | red-rocks.glow | New with the region (decisions 109 and 152); its slice, Red Rocks |
| on-region-graviton-upland | none, new | none | #001970 | navy | Navy on the glow, 5.71 |
| region-neuron-basin | none, new | none | **#14DFE0** | hanging-lake.glow | New with the region (decisions 109 and 152); its slice, Hanging Lake |
| on-region-neuron-basin | none, new | none | #001970 | navy | Navy on the glow, 9.22 |

## Aliases

| Alias | Role | New value |
|---|---|---|
| deepstone | ground | #FFFFFF |
| granite | surface | #F2F4F8 |
| granite-2 | surface-2 | #E6E8F1 |
| strata | rule | #D6DAE8 |
| border-strong | border | #6675A9 |
| quartz | text | #001970 |
| quartz-dim | text-dim | #384C8F |
| gold | accent | #FFD100 |
| gold-deep | accent-deep | #E0B800 |
| ember | fire | #C3002F |
| **glacier** | community | **#067272** |
| **twilight** | brand-purple | **#6D47B8** |

## New names

| Names | What |
|---|---|
| `--cs-<hue>-mist`, `-glow`, `-mark`, `-ink` (28), `--cs-light`, `--cs-navy` | The Prism. The hues: `red-rocks`, `alpenglow`, `aspen-gold`, `meadow`, `hanging-lake`, `bluebird`, `columbine` |
| `--cs-region-fill`, `--cs-region-ink`, `--cs-region-ground`, `--cs-on-region-fill` | Region mode: statewide on `:root`, each region under `[data-region="photon-mountain"]`, `plasma-prairie`, `fluxon-ridge`, `therma-mesa`, `graviton-upland`, `neuron-basin`, `zeolite-plateau` |

| Region | Fill | Ink | Ground | Map mark |
|---|---|---|---|---|
| Statewide | navy, white text | navy | white | the master mark |
| Photon Mountain | Aspen Gold glow | Aspen Gold ink | Aspen Gold mist | the gold glow inside a navy keyline |
| Plasma Prairie | Alpenglow glow | Alpenglow ink | Alpenglow mist | Alpenglow mark #D26600 |
| Fluxon Ridge | Columbine glow | Columbine ink | Columbine mist | Columbine mark #926FE3 |
| Therma Mesa | Meadow glow | Meadow ink | Meadow mist | Meadow mark #269836 |
| Zeolite Plateau | Bluebird glow | Bluebird ink | Bluebird mist | Bluebird mark #0689D7 |
| Graviton Upland | Red Rocks glow | Red Rocks ink | Red Rocks mist | Red Rocks ink #C3002F |
| Neuron Basin | Hanging Lake glow | Hanging Lake ink | Hanging Lake mist | Hanging Lake mark #059394 |

## Gone

| Gone | Why |
|---|---|
| The dark-theme media block, the `[data-theme]` dark block and every night `$extensions` entry | Light only (decision 69) |
| `contrast-night` and its 53 pairs | No night theme to measure |
| `--co-web-primary-darker`, #001049 | Darker than navy (plan section 6); `--co-web-primary-dark`, State Blue, stays the darkest web step |
| The role pairs on-night on night-ceiling and on-night-dim on night-ceiling | night-ceiling is navy, never a ground |
| The role pairs region-* on ground and on surface (3:1, as map dots) | A region role is now a glow, which is a fill and never a lone mark (glow on white is under 3:1). Map marks are gated in the contrast matrix and the color-vision check instead |

## Consumers must

| Change | Do |
|---|---|
| Links turn Bluebird | Keep the underline; set `a:visited` to `var(--cs-columbine-ink)` |
| Region roles are glows | Put navy text on them (`--c-on-region-*`). Draw map dots with the region's map mark, or the fill inside a navy keyline |
| No dark theme | Drop any dark-theme toggle and its `data-theme` attribute; `dist/tokens.css` sets `color-scheme: only light` |
| The night band is light | It now takes navy text; nothing else changes until `v6.0.0` removes the names |
| CSS `navy` | Never write the CSS keyword: it is #000080, darker than our navy. Write `var(--cs-navy)` or `var(--c-text)` |

## Open State: Light Side vs. Dark Side (decision 157)

Reuses existing Prism roles with zero new keys in `brand_tokens.yaml`. Classify strictly by model and training-data openness, never geography. Exclude `/privacy/`, `/terms/`, and `/code-of-conduct/` from playful Light Side / Dark Side branding.

| Side | Wording (short / full) | Roles & Hex | Contrast & 5-Vision Check |
|---|---|---|---|
| **Light Side** | `Light Side · Open Models & Open Data` / `Light Side (Open Weight Models & Open Training Data)` | `ground` (`#FFFFFF`), `molten` (`#FAF3DD`, `aspen-gold.mist`), `accent` (`#FFD100`, `aspen-gold.glow`), `text` (`#001970`, `navy`), `link` (`#0568A4`, `bluebird.ink`) | Navy on white `15.29:1`; Navy on Gold `10.47:1`; Bluebird ink on white `5.96:1`; `aspen-gold.glow` vs. `red-rocks.ink` min `0.338` |
| **Dark Side** | `Dark Side · Closed Models & Closed Data` / `Dark Side (Closed Weight Models & Closed Training Data)` | `fire` (`#C3002F`, `red-rocks.ink`) for headings, badges, and active pills; `red-rocks.mark` (`#DE565D`) for borders; `red-rocks.mist` (`#FEEFEF`) for soft washes; `text` (`#001970`, `navy`) for body prose on mist | Red Rocks ink on white `6.25:1`; Navy vs. `red-rocks.ink` min `0.192` across normal, protan, deutan, tritan, and grayscale |
