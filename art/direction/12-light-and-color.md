# Art direction v6: the land of light: Light and color

Part 12 of 13 of [`DIRECTION.md`](../DIRECTION.md).

## The idea

Colorado is the land of light. Light makes color: no light, no color (decision 77). So every image is painted as light falling on Colorado, and black never appears, because black is where the light isn't.

| Physics | What the art takes | Source |
|---|---|---|
| "The rays to speak properly are not coloured" | Light is the source; color is what light does to a surface | Newton, *Opticks*, Book I Part II ([the Newton Project](https://www.newtonproject.ox.ac.uk/view/texts/normalized/NATP00034)) |
| An object's color is the light it reflects; with no light to reflect, it looks black | A shadow is still lit, by the sky and by light bounced off its neighbors, so it keeps a color | [College Physics 26.3](https://courses.lumenlearning.com/suny-physics/chapter/26-3-color-and-color-vision/) |
| A prism spreads white light into its spectrum; violet bends most, red least | The seven hues run in spectral order; white is the source, never one color among the others | [College Physics 25.5](https://courses.lumenlearning.com/suny-physics/chapter/25-5-dispersion-the-rainbow-and-prisms/) |

Sources read 2026-11-28 for the plan (`docs/brand-update/plan-r4.md` section 4).

## The Prism palette by hue and step

Seven hues named for Colorado, each in four steps, plus light and navy (decision 68). The values are the plan's section 6, which unit U10 moves into `tokens/brand_tokens.yaml`. Once that lands, the token file wins on every hex.

| Hue | Mist | Glow | Mark | Ink | In a Colorado painting |
|---|---|---|---|---|---|
| 🔴 Red Rocks | `#FEEFEF` | `#FD7276` | `#DE565D` | `#C3002F` State Red | Fountain Formation sandstone: the Flatirons, Red Rocks |
| 🟠 Alpenglow | `#FEF0E9` | `#FF9B5A` | `#D26600` | `#9A4901` | Rose and orange light on high snow at sunrise and sunset; ember and plasma |
| 🟡 Aspen Gold | `#FAF3DD` | `#FFD100` State Yellow | `#9E8107` | `#786101` | Autumn aspens, low sun, gold trim, the dragon's light |
| 🟢 Meadow | `#E8F9E7` | `#75E07C` | `#269836` | `#03791F` | Summer meadows, pine, river grass |
| 🩵 Hanging Lake | `#DDFAFA` | `#14DFE0` | `#059394` | `#067272` | Travertine lakes, glacial water, gnome energy cores |
| 🔵 Bluebird | `#EBF5FE` | `#71BFFF` | `#0689D7` | `#0568A4` | The bluebird sky, snow in shade, distant ranges |
| 🟣 Columbine | `#F4F1FF` | `#B296FF` | `#926FE3` | `#6D47B8` | The columbine flower, the high sky at dusk, shadow on red rock |
| ⚪ Light | `#FFFFFF` | | | | The source: sun, highlight, glint |
| 🔷 Navy | | | | `#001970` State Blue | The darkest value in any image, and nothing goes under it |

## Steps as values in a painting

The four steps are a value ladder. A painting climbs it from navy at the bottom to white at the top.

| Value | Step | Paints |
|---|---|---|
| Brightest | Light, white | The sun's glint, specular highlights, the hottest core of a glow |
| Lit air | Mist | Sky near the horizon, haze, far ranges, snow in sun, the ground behind any crest or statue |
| Full light | Glow | Sunlit faces of rock, banners, emissive light (the dragon, plasma, a star) |
| Form shadow | Mark | The turning plane of a form, the shade side of a slab |
| Cast shadow | Ink | Cast shadows, crevices, line art inside a form |
| Deepest | Navy `#001970` | The core of the deepest shadow and the outline of a crest. Nothing is darker |

## How light, color and shadow look

| Rule | Do | Never |
|---|---|---|
| Light casts color | The key light tints what it touches: white at noon, Aspen Gold at golden hour, Alpenglow rose at first and last light | A neutral, colorless light |
| Shadows are colored | A shadow takes the sky's Bluebird and the bounce of its neighbors: Columbine violet on red rock, Bluebird in snow, Meadow ink under pines | Grey, brown-black or black shadows |
| Navy is the floor | The deepest tone in a frame is navy, used in small cores and outlines | Black, charcoal or a near-black that only looks navy |
| Air is light | Distance fades toward mist, so far ranges grow paler and bluer | Dark haze, smoke or fog banks |
| Glows are light | A glowing thing is painted in its hue's glow with a white core, lighting what is near it | A glow against a dark sky to make it pop |
| Daytime only | Sunrise, day, golden hour or dusk with the sky still lit in Bluebird and Columbine | Night, moonlight on a dark sky, starfields, dungeons, storms that darken the frame |
| Stars and space | A star is a white-gold spark in a lit sky. Fluxon Ridge's "gateway to space" is a high, pale zenith of Columbine over Bluebird | Black space, a starfield on black |
| Outlines | Bold outlines on crests and icons are navy `#001970` | Black line art |

## Grounds

| Image | Ground | Rule |
|---|---|---|
| Crest, seal, icon | Plain white `#FFFFFF`, or the region's mist | Decisions 69 and 84; no navy ground, no reversed variant |
| 3D statue source still | Plain white, soft even light, a faint navy-tinted contact shadow at most | Plan section 6, "3D viewer" |
| Picture behind text | Mean lightness 0.70 or more, measured by the raster tool; else the text sits beside it or on a light plate (white at 80 to 90%, navy text) | Plan section 6, "Pictures" |
| Painting in a frame | May go darker in its shadows, never under navy | Plan section 6, "Pictures" |

## The navy point

The last step before a file is encoded is the navy point, unit U13: a toe curve that leaves every tone at OKLCH lightness 0.30 or above untouched and lifts anything darker to 0.30, toward navy's hue. It is a safety net. The prompt keeps the render above navy in the first place, so the grade changes little. Part 13 holds the detail for photos.

## The slices per region

Each region paints in its slice of the spectrum (decision 68; plan section 6, region mode; locked names in decision 152). The light story runs across all seven regions: light is made at Photon Mountain, stars burn across Plasma Prairie, fluxon arcs cross space over Fluxon Ridge, geothermal warmth rises on Therma Mesa, crystalline water harvests sunlight on Zeolite Plateau, wings lift off Graviton Upland, and synaptic dawn grows life in Neuron Basin.

| Region | Slice | Fill (navy text on it) | Ink | Ground | Accent | The light it paints |
|---|---|---|---|---|---|---|
| 🐉 Photon Mountain | White and Aspen Gold | Aspen Gold glow `#FFD100` | Aspen Gold ink `#786101` | Gold mist `#FAF3DD` | Alpenglow and Columbine | White light breaking into color: sunrise on the Flatirons, the dragon's glow, a prism's spectrum |
| 🐦‍🔥 Plasma Prairie | Alpenglow | Alpenglow glow `#FF9B5A` | Alpenglow ink `#9A4901` | Alpenglow mist `#FEF0E9` | Hanging Lake, for plasma | Star fire over open prairie: the phoenix's plasma, a white-gold star, laser-fusion arcs |
| 🦅 Fluxon Ridge | Bluebird and Columbine | Bluebird glow `#71BFFF` | Columbine ink `#6D47B8` | Columbine mist `#F4F1FF` | Aspen Gold, for the griffin | Light crossing the sky: a high bluebird zenith, fluxon orbital ribbons, Mesa Ridge bluffs |
| 🦕 Therma Mesa | Meadow | Meadow glow `#75E07C` | Meadow ink `#03791F` | Meadow mist `#E8F9E7` | Amber sandstone | Sunlit geothermal steam pools and solar arrays across Florida Mesa |
| 🦅 Zeolite Plateau | Bluebird | Bluebird glow `#71BFFF` | Bluebird ink `#0568A4` | Bluebird mist `#EBF5FE` | Aspen Gold, for the falcon | Sunlight refracting through crystalline zeolite water-harvesting towers above the Grand Valley |
| 🪽 Graviton Upland | Red Rocks | Red Rocks glow `#FD7276` | State Red ink `#C3002F` | Red Rocks mist `#FEEFEF` | Aspen Gold, for lift rings | Sunrise over Cherry Creek Uplands hangars, graviton lift arcs, white-gold contrails |
| 🦄 Neuron Basin | Hanging Lake | Hanging Lake glow `#14DFE0` | Hanging Lake ink `#067272` | Hanging Lake mist `#DDFAFA` | Dawn rose and Aspen Gold | Soft sunrise over the Denver Basin prairie with glowing teal bio-neural domes |
| Statewide | All seven | Navy, white text | Navy | White | Meadow and Hanging Lake lead | The whole spectrum, in order |

## Prompt words

FIBO 2.0 reads color in words and hex in the VGL `aesthetics.color_scheme` and `lighting` fields (Part 10). The region prompts in `art/prompts/region-*.txt` use these words.

| Field | Write | Leave out |
|---|---|---|
| `lighting.conditions` | "bright morning light", "warm golden-hour light", "luminous white light breaking into color" | night, moonlit, gloomy, dim, low-key |
| `lighting.shadows` | "soft colored shadows in violet and sky blue, the deepest in navy (#001970), never black" | dark, deep black, crushed, heavy |
| `aesthetics.color_scheme` | The slice's hue names with hex, then "navy (#001970) as the darkest value" | black, jet, ebony, charcoal, noir, obsidian |
| `aesthetics.mood_atmosphere` | bright, luminous, joyful, heroic | grim, dark, ominous, gothic, brooding |
| `background_setting` | "a plain white background" for crests and statues | "a dark background", "a plain deep navy background" |

Some shipped prompts in `art/render/fibo_cards.py` still ask for navy skies and a navy ground. Unit U20 moved the master crest, banner and flat icon to these words (`LIGHT_LOOK`, `CREST_LIGHT_*`, `BANNER_LIGHT*`, `ICON_LIGHT*`; decision 88); unit U21 moved the region crests (`REGION_CREST_LIGHT*`; decision 89), and unit U23 rendered the region art with them (`art/render/region_art.py`; decision 91).
