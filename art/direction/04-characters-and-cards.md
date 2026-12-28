# Art direction v6: the land of light: Characters and cards

Part 4 of 13 of [`DIRECTION.md`](../DIRECTION.md).

## Characters and cards

Each project card is a character (decision 39). The master-brand cards and the four region and project repo cards use place art. Every card shows only its name, set in Aileron after the render (decisions 37 and 46).

| Card | Image | Blends |
|---|---|---|
| `coloradostartups.org` | Boulder place art | Part 2 |
| `brand` | Golden place art | Part 2 |
| `claudius` | Claudius, a gnome engineer and loyal companion | Samwise (the loyal companion) and Mimiron (the titan-forged master engineer) (decision 40) |
| `link` | Linken, a cobalt-tunic elf hero | A cobalt-tunic elf scout hero; the name also reads as short for LinkedIn (decisions 39 and 141) |
| `legallas` | Legallas, an elf ranger | The Lord of the Rings' Legolas and Silvermoon's Ranger-General, Halduron Brightwing (decision 39) |
| `photon-mountain`, `fluxon-ridge`, `plasma-prairie`, `startup-credits` | The Denver painting, Fluxon Ridge and Plasma Prairie region paintings (decision 153), and the Golden painting | Part 2 (decisions 50 and 153) |

The characters borrow costume cues and carry their own gear (decision 39):

| Character | Gear and cues |
|---|---|
| Linken | A beaded cobalt-blue cap, stitched cobalt tunic with cream trim, laced cream shirt, leather crossbody straps, crimson carved belt, and brown leather gauntlets (decision 141) |
| Legallas | Platinum hair, a longbow and twin knives |
| Claudius | Brass goggles and gauntlet, a tool belt of gadgets, and a thin slate of glowing light for the agent's work |

## Status

| Item | State |
|---|---|
| The three character cards in `v3.0.0-alpha.4` | A first pass in a cinematic, realistic style, replaced in the next release |
| Characters reconciled (decision 141) | Done (2026-12-22): Linken upgraded to hand-painted cobalt-tunic elf, Guildalf wizard replaces Communitas keeper still (Rive `.riv` awaits `rive login`), Resourzeus uses armored lightning-staff look, and Leaderbeard promoted to `dist/social/leaderbeard.jpg` + `data/world.yaml` |
| Region crests | Shipped: all seven regions in `dist/crests/` (decisions 89, 107, 144, and 153) |
| Region paintings | Shipped: all seven regions in `dist/regions/` (decisions 91, 144, 145, and 153) |
| Keeper Rive rigs | Shipped: all three keepers in `dist/rive/` (decision 117) |
| Place heroes | Deferred (decision 44) |
| The character cards' navy skies | Regraded by the navy point (unit U13) and shown in a frame on a light page (plan section 6). A new render takes the light of [Part 12](12-light-and-color.md) |

## Layout

| Element | Value | Source |
|---|---|---|
| Card | 1280 × 640 JPEG | `dist/README.md` |
| Render size | 1440 × 720, 2:1 | `SIZE` in `art/render/fibo_cards.py` |
| Character | In the right half; the left 45 percent stays calm | `CHARACTERS` in `art/render/fibo_cards.py` |
| Name | Composited after, in Aileron (CC0) | Decisions 37 and 46 |
| AI-made label and photo credit | In the image's IPTC metadata, not on the picture | Decision 46 |
