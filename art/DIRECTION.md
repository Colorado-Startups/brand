# Art direction v6: the land of light

*S7. Rewritten 2026-11-28 for decisions 67 to 86 (unit U16 of `docs/brand-update/plan-r4.md`). v5 was "Colorado, transformed with magic" (2026-11-14, decisions 37 to 49); v4 was "the Hall, carved in Colorado" (2026-11-02), built on v3 (`baseline/v2/art-DIRECTION.md`).*

**Precedence.** `decisions.md` wins over this file, and the house rules in `~/.claude/rules/` win on spend and on writing. `art/LICENSES.md` wins on which model route is allowed. `art/render/fibo_cards.py` holds every shipped prompt and wins on what a render was told; `art/prompts/region-*.txt` hold the region prompts until the render entry points take them. `baseline/v2/dwarves.yaml` wins on who each keeper is. `tokens/brand_tokens.yaml` wins on every color value once unit U10 lands the Prism; until then the plan's section 6 does. `data/world.yaml` wins on towns, places, peoples, creatures and crests. If any of them disagree with this file, fix this file in the same session.

## v6 on one screen

| Rule | What it means for an image | Source |
|---|---|---|
| ☀️ The land of light | Light makes color: no light, no color. Every image is Colorado in light, and black never appears | Decision 77; [Part 12](direction/12-light-and-color.md) |
| ⬜ Light grounds | Crests, seals, icons and statues sit on white or a mist. No navy ground, no dark mode, no reversed variant | Decisions 69 and 84 |
| 🔷 The navy floor | Navy `#001970` is the darkest value in any image. The navy point (unit U13) is the last export step, so no shipped pixel goes under it | Decisions 68 and 79; [Part 12](direction/12-light-and-color.md#the-navy-point) |
| 🎨 Approved still lanes | Maintainers: FLUX 3 Image Klein (stills going forward, decision 159; FIBO 2.0 retained for historical shipped stills), LTX-V 2.5 (video), Meshy (3D), Rive (animation only); contributors: Apache-2.0 `Qwen/Qwen-Image-Edit` and Gemini Image Generation | Decisions 73, 100, 101, and 159; `art/LICENSES.md` |
| 🏔️ Colorado first, tech & strategy on top | Every scene starts from a real photo of a recognizable Colorado landmark in daylight, adds sunlit Solarpunk Frontier sandstone/timber/glass innovation architecture, and layers real-world strategy mechanics (Warcraft III, StarCraft II, Civilization VI) on top while scaling back pure medieval fantasy | Decisions 43 and 100; plan section 7 |
| 🐉 The crest is the logo | Each region's creature crest is its site's logo: the white dragon, the phoenix, the griffin | Decision 72; [Part 2](direction/02-the-five-places.md#the-six-regions) |
| 🤝 Partner logos as sent | A partner's own logo is shown as sent, even when black, on a white plate. It is the one exception to the navy floor | Decision 75 |
| 📷 Real people, real photos | Real people appear only in real photos, with consent. No model ever generates a real person | [Part 13](direction/13-photography.md) |
| 🙏 Sacred places | Tava (Pikes Peak) and the other sacred places are never decoration: no peak in the griffin crest | Decision 84; [Part 13](direction/13-photography.md#sacred-places-are-never-decoration) |
| 🔖 Name the references | Every art prompt names its game, film or show; trademarked words never reach a shipped file | Decisions 70 and 86 |

## Parts

| Part | Sections | Words (`wc -w`, 2026-11-28) |
|---|---|---|
| 1 | [The idea; What changed from v5; What changed from v4 to v5](direction/01-the-idea.md) | 693 |
| 2 | [The seven regions; The five places; Places v2; Borrow and blend; What binds](direction/02-the-five-places.md) | 1,149 |
| 3 | [The look; Each place's colors; How a place is made](direction/03-the-look.md) | 646 |
| 4 | [Characters and cards; Status; Layout](direction/04-characters-and-cards.md) | 462 |
| 5 | [Palette by token role](direction/05-palette-by-token-role.md) | 494 |
| 6 | [Inside the Hall (retired, decision 58)](direction/06-inside-the-doors-the-hall.md) | 259 |
| 7 | [The towns](direction/07-the-towns.md) | 385 |
| 8 | [Real places; Image inputs](direction/08-real-places.md) | 131 |
| 9 | [The keepers](direction/09-the-keepers.md) | 292 |
| 10 | [Prompts: FIBO 2.0 in VGL; Region prompts; Motion](direction/10-prompts-fibo-2-0-in-vgl.md) | 845 |
| 11 | [Renders and runs; 3D and animation; Texture tiles; Files; Sources](direction/11-renders-and-runs.md) | 841 |
| 12 | [Light and color: the idea, the Prism palette, steps as values, light and shadow, grounds, the navy point, the slices per region, prompt words](direction/12-light-and-color.md) | 1,474 |
| 13 | [Photography: rules, the navy point and duotones, people, sacred places, shot list per region, sources and licences](direction/13-photography.md) | 1,768 |
