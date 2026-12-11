# Art direction v6: the land of light: Palette by token role

Part 5 of 13 of [`DIRECTION.md`](../DIRECTION.md).

## Palette by token role

The art lands in the same colors as the UI, so a picture and the page around it read as one surface. This file names roles only. [Part 12](12-light-and-color.md) names the Prism hues and steps. `tokens/brand_tokens.yaml` sets every value: from unit U10 on, the Prism on State anchors (decision 68), with a role map from each old role to its new step. The fantasy twist stays in the art (decision 29). Each place also has its own colors (Part 3). The prompts' `color_scheme` field carries the palette in plain color words with hex beside them, as the characters' prompts already do (`CHARACTERS` in `art/render/fibo_cards.py`).

**Color words follow the roles.** No hue is fixed here. When `tokens/brand_tokens.yaml` changes a role's value, the words that name it in the prompts change to match, by role, in the same change. The keepers' sheets keep their older words until their restyle (decision 48).

**Navy is the floor.** No role and no word in a prompt sets a value darker than navy `#001970` (decisions 68 and 79). The navy point catches any pixel that slips under it (unit U13).

| Role | Where it shows in the art |
|---|---|
| `ground` | Sky near the sun, the brightest lit walls, the white ground behind crests and statues |
| `surface` | Lit stone, paper, pools of lamplight, and the flat ground behind keeper portraits |
| `surface-2` | Carved sandstone in light, warm haze |
| `stone`, `stone-edge` | Granite faces and their carved edges |
| `accent`, `molten` | Lantern flames, molten gold, gilded trim, the dragon's light |
| `fire` | Hearths, sparks, underglow, Publicus, the phoenix's plasma |
| `link` | No longer an art color: it moves from State Red to Bluebird ink (plan section 6). Copper and red sandstone in shade take the Alpenglow and Red Rocks steps instead |
| `bronze`, `bronze-deep` | Hammered bronze doors, pillars and rails |
| `brass` | Gnome gears, gauges and instruments, Resourcus |
| `text` | Navy, the darkest value in any image: the core of the deepest shadow and line art. Never a warm black |
| `community` | The one cool note: high sky, Guildalf (`id: communitas`) |
| `pine` | Evergreens and Resourcus, used sparingly |
| `night`, `night-ceiling` | Deprecated: they stay one major as a light band (decision 69). No art uses them, and the night-stone tile retires (Part 11) |
| `region-<region>` | The region's fill, ink and ground from its slice ([Part 12](12-light-and-color.md#the-slices-per-region)), once U10 moves them from the stone-era values of decision 64 |

Aspen gold and alpenglow were art-only colors with no role. From the brand's `v5.0.0` tokens on, they are Prism hues (decision 68). The old note asks the tokens file that makes them UI colors to state that it reverses website decision 90.
