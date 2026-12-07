# guide

| Item | Value |
|---|---|
| What | The interactive brand guide (owner S8): 19 sections, each a visual with a control (decision 47). U30 added Crests, Regions, Cities, Photos and Templates (decision 115) |
| Live | [colorado-startups.github.io/brand](https://colorado-startups.github.io/brand/), public (decision 28) |
| Data | `dist/brand.json`, built by `tools/build_guide_data.py` from `data/` and the other sources it names. Region hues come from `dist/tokens.css` (`[data-region]`), photo credits from `dist/photos/credits.json` |
| Images | Every image is found by its path in `brand.json`'s `downloads`, so a file that lands in `dist/` shows with no guide edit: `crests/<region>-512.png`, `regions/<region>.jpg`, `places/`, `photos/`, `templates/`. A region's template is the statewide name with the region id before the size |
| Slots | A file still in work shows as a dashed slot naming its unit, and fills itself once `downloads` lists it. U22: seals (`*seal*` in `logo/`, `crests/` or `seals/`), icons (`icons/`) and town bands (`crests/towns/`, `crests/`, `bands/` or `towns/` named for a city), each shown once, preferring the 512 px file. U25: crest loops (`clips/*crest*`). U24: 3D crests (`3d/*.glb`). U23: region paintings. U26b: new-region templates |
| Optional `regions` key | When the builder adds one, it wins over the brand tree's `region-*` nodes: rows with `id`, `name`, `plain_label`, and optional `symbol` and `craft` |
| Files | `public/index.html`, `guide.css`, `guide.js` (no libraries), `tokens.css`, `fonts/` (Aileron, CC0) |
| Built by | `.github/workflows/pages.yml`: `public/` at `/`, `dist/brand.json`, `dist/social/` and `dist/places/` at `/dist/`, the Quality and Process pages under `/quality/` |
| Goals | At most 900 visible words, a visual and a control in every section, readable at 375 px (decision 15) |
| Light only | No dark mode and no toggle (decisions 69 and 81). `color-scheme: only light`; body text and inherited SVG fill are navy `#001970`, so nothing falls back to browser black. Shadows are navy at 8 to 16%; type on art sits on a white plate at 86% |
| Words on load | 1,197 on 2026-12-07 at 375 px and 1,024 px (`document.body.innerText`), down from 1,401 on `main` the same day; over the 900 goal. The Files section's text list of templates gave way to the Templates section. Detail sits behind controls, so a closed panel adds no words |
| Logo tiers | Name lists emblem, wordmark and icon from decision 50's files in `dist/logo/` (`emblem-512.png`, `wordmark-blue.png` and `-white.png`, `icon-512.png`), each when `downloads` lists it. None is picked on load, so a file loads only when asked for; one the site does not serve falls back to the type specimen. An optional `logo` key wins when present: `{"emblem": {...}, "wordmark": {...}, "icon": {...}}`, or a list of rows with `id`. Each row has `files` (paths from `dist/`, such as `logo/emblem-512.png`, where decision 50 put them; a bare name means `logo/`), and optional `use` and `size`. A wordmark file named with `white` shows on dark grounds, one with `blue` on light. Without the key, the type specimen shows |
| `templates` key | The Templates section's rows: a list (or `{"items": [...]}`) with `name`, `file` or `files` (paths from `dist/`, such as `templates/slide.png`), `size` (text or `{width, height}`) and `use`. Rows with no image in `downloads` are left out |
| Never | On a coloradostartups.org address (decision 18) |
