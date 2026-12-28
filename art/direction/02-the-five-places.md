# Art direction v6: the land of light: The seven regions and the five places

Part 2 of 13 of [`DIRECTION.md`](../DIRECTION.md).

## The seven regions

Each region is real Colorado first, with its theme on top (plan section 7). Its creature crest is its site's logo (decision 72). The prompts for each crest, region painting and 3D statue live in `art/prompts/`, and they name their references outright (decisions 70 and 86).

| | 🐉 Photon Mountain | 🐦‍🔥 Plasma Prairie | 🦅 Fluxon Ridge |
|---|---|---|---|
| Where | The Boulder, Golden and Denver corridor | Fort Collins | Southern Colorado |
| Meaning | The mountain of light | The shortgrass prairie of plasma and fusion energy | The ridge of orbital launch, space systems and flight (decisions 67 and 152) |
| Symbol and logo | White dragon | Phoenix | Griffin, modeled on golden eagles |
| Theme | The dragon and angels | Gnomes that build things; gnomes and halflings in nature | Dwarves, dwarven flying machines, griffins |
| Slice ([Part 12](12-light-and-color.md#the-slices-per-region)) | White and Aspen Gold | Alpenglow | Bluebird and Columbine |
| Real Colorado in the art | The Flatirons at first light; a bighorn ram's horns on the dragon; Fountain Formation sandstone under the statue | Front Range shortgrass prairie, Horsetooth Rock, and ATLAS-inspired laser fusion pavilion (decision 153) | The golden eagle and the mountain lion in the griffin; Mesa Ridge and Austin Bluffs (no Pikes Peak / Tava, decision 153) |
| References (art/ only) | The Light Fury of How to Train Your Dragon: The Hidden World with World of Warcraft: Dragonflight's dragons; the Kyrian of World of Warcraft: Shadowlands with Diablo's archangels | World of Warcraft's New Tinkertown with The Lord of the Rings' Shire (decision 44); Al'ar, World of Warcraft's phoenix | World of Warcraft's Aerie Peak with The Lord of the Rings' Eagles' Eyrie (decision 44); the Wildhammer gryphons with the Great Eagles' heads |
| Prompts | [`region-photon-mountain.txt`](../prompts/region-photon-mountain.txt) | [`region-plasma-prairie.txt`](../prompts/region-plasma-prairie.txt) | [`region-fluxon-ridge.txt`](../prompts/region-fluxon-ridge.txt) |
| Held | Arvada is a corridor town, never a headline city | Loveland, Windsor and Greeley: no art, crest or lore while on hold (decision 84) | No peak in the crest: Pikes Peak is Tava, sacred to the Ute |

Decision 105 added three regions, decision 140 added the seventh, and decision 152 locked all seven USGS-verified names: Therma Mesa, Graviton Upland, Neuron Basin, and Zeolite Plateau. Their sourced industries and places are in `data/world.yaml` `regions`.

| | 🦕 Therma Mesa | 🪽 Graviton Upland | 🦄 Neuron Basin | 🦅 Zeolite Plateau |
|---|---|---|---|---|
| Where | Durango, Bayfield, Ignacio (Pagosa Springs nearby) | Centennial, Lone Tree, Greenwood Village (Watkins, Littleton nearby) | Aurora, Glendale, Cherry Hills Village | Grand Junction, Fruita, Palisade |
| Meaning | The mesa of geothermal heat, solar and clean tech in Southwest Colorado | The Cherry Creek Uplands corridor where Colorado builds aerospace, propulsion, rockets and spacecraft | The basin where Colorado builds neural interfaces, biotech, genomics, cell and gene therapy, and life sciences | The plateau of solar energy, desert zeolite water harvesting, thermal networks, and Western Slope founders |
| Symbol and logo | Sky brachiosaur | Pegasus | Dawn unicorn | Solar falcon |
| Theme | Gentle giants | Valkyries | Elf healers | Sunward builders |
| Slice | Meadow | Red Rocks | Hanging Lake | Bluebird |
| Crest | Shipped, decisions 107 and 125 | Refreshed, decision 153 | Refreshed, decision 153 | Refreshed, decision 153 |
| Held | None | None | None | None |

| Crest rule | Detail | Source |
|---|---|---|
| Light ground | Plain white or the region's mist; never navy, never reversed | Decisions 69 and 84 |
| One frame | The master crest's gold rim, gold wings and 2014 shield outline on every crest | `data/world.yaml` `crests.parts.rim` |
| One bold silhouette | One creature, outlined in navy, readable at 32 px on a contact sheet at 128, 48 and 32 px | `data/world.yaml` `crests.sizes`; plan section 7 |
| Never a sun | Rays of light are allowed; a disc is not | `data/world.yaml` `crests.parts.charge` |
| No peak in the griffin crest | Tava is never decoration | Decision 84; [Part 13](13-photography.md#sacred-places-are-never-decoration) |
| No letters | Only the master crest carries the C | `data/world.yaml` `crests.parts.charge` |
| Small sizes | Below 32 px, the flat one-color navy seal, made in FIBO 2.0 | `data/world.yaml` `crests.variants` |

## The five places

Each place keeps its real landmark and blends two named worlds into one city (decision 44). Files in `art/` may name the influences. Nothing that ships does (decision 44); `tools/franchise_gate.py` checks `data/`, `dist/`, `guide/`, `templates/` and `logo/`.

| Place (region) | Landmark kept | World of Warcraft + The Lord of the Rings | People, one blended people | Wild creature | Mount |
|---|---|---|---|---|---|
| Boulder (Photon Mountain) | Flatirons | Mount Hyjal and its World Tree + Rivendell | Night elves + Noldor | Green dragons | Hippogryphs, golden-eagle style |
| Golden (Photon Mountain) | North and South Table Mountain | Ironforge + Erebor | Ironforge dwarves and gnomes + Durin's folk | Stone wyrms of boulders veined with gold | Dwarven steam tank drills |
| Denver (Photon Mountain) | Downtown skyline, Front Range | Stromgarde + Edoras | Humans + Rohirrim, with dwarves | White griffins with bald-eagle heads | White horses glowing with the Light |
| Colorado Springs (Fluxon Ridge) | Cheyenne Mountain | Aerie Peak + the Eagles' Eyrie | Wildhammer dwarves | Griffins, golden-eagle style | Dwarven gyrocopters |
| Fort Collins (Plasma Prairie) | Poudre Canyon | New Tinkertown + the Shire | Gnomes + hobbits | Mechanical dragonlings | Mechanostriders |

Source: decisions 39, 44 and 110. Colorado Springs' landmark is Cheyenne Mountain, never Pikes Peak (decision 110). The prompts are in `PAINTED` in `art/render/fibo_cards.py`. The city designs stay as they are (decision 71); griffin is the spelling for our creature (decision 84).

## Places v2: replaced by Solarpunk Frontier (decision 110)

Decision 110 retires this queued creature-and-people pass. Solarpunk Frontier architecture replaces it. The historical decision 64 note follows only as context: decision 64 queued a second edit of each painting. Each place's own people are shown at work on their region's craft (`data/world.yaml` `regions[].craft`). The landmark, the hero structure and the creatures stay. Nothing renders until Paul says yes to the batch; the rows are in `art/render-queue.yaml` `places-v2`.

| Region | Craft | Places |
|---|---|---|
| Photon Mountain | Light | Boulder, Golden, Denver |
| Fluxon Ridge | Flight and stars | Colorado Springs |
| Plasma Prairie | Fire and energy | Fort Collins |

## Borrow and blend

| Idea | Source |
|---|---|
| A viewer sees both at once: the real landmark and the city it is paired with | Decision 39 |
| Borrow and blend; do not copy outright. "Similar enough that people get it" | Paul, decision 39 |
| The place first, epic; its community second, everywhere; the two creatures as small accents | Decision 44 |
| No place is a dark one. Photon Mountain is about light, so the Dark Iron dwarves and their forge city, and Moria, are left out | Decisions 39 and 40 |
| Kept for later: each place's hero creature. Photon Mountain's region art (the white dragon and angels) is now in scope, in `art/prompts/region-photon-mountain.txt` | Decisions 44, 48 and 86 |

### The heroes kept for later

Each place also has one giant hero creature. Paul, 2026-11-14: "let's just keep it to the two mythical creatures / constructs and take the hero out for right now. We'll just keep a note about what the hero is going forward." The hero crowded the place art and pulled focus from the city and its two creatures. Leave heroes out of every place render until Paul brings them back.

| Place | Hero | Influence (art/ only, never shipped) |
|---|---|---|
| Boulder | A giant green serpent dragon | The Jade Serpent |
| Golden | A wyrm built of linked gold blocks | Onix's linked-block body, never its face or horn; Smaug the Golden was Paul's second choice. Paul found the seed-45 render too much like a Chinese dragon (2026-11-14), so that reference was removed |
| Denver | The silver-white lord of the horses | Shadowfax, with a nod to the Denver Broncos |
| Colorado Springs (Fluxon Ridge) | The Windlord, a colossal golden eagle | Gwaihir |
| Fort Collins (Plasma Prairie) | The Fusion Phoenix: crimson and gold, a long golden tail, a fusion star in its chest | None named |

Each hero was rendered once at seed 45 on the branch `claude/place-bestiary`, as `art/render/out/<place>-game-45.png`. Source: Paul, 2026-11-14.

## What binds

| Law or term | What it means for a render |
|---|---|
| Trademark | No franchise names or logos in shipped text or images |
| Copyright | Nothing copies a franchise's actual art |
| Bria's terms | We hold the rights to every image we upload, so no franchise art as input. One attribution call per image. No training on outputs. An AI-made label |
| Photo credits | CC BY credits ride in each image's metadata (decision 46) |
| LTX-2.5 licence | The duties for video are in `art/LICENSES.md` |
| Meshy's terms | Only our own FIBO stills go in, with plain-word text; models stay private; the training opt-out comes first (`art/LICENSES.md`) |
| People and sacred places | No real person is generated; no sacred place is decoration ([Part 13](13-photography.md)) |

Source: decision 44, "What binds now", with decisions 74 and 86.
