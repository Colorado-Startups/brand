"""art/render/region_art.py: one hero painting per region (unit U23, decision 91).

Each painting is a FIBO 2.0 edit of a credited real photo by Bria's method (fibo_cards.fibo_map on the ZeroGPU Space),
one unmasked repaint (decision 43). The region's real geography comes first and largest, its creature second, its people
small and at work on the region's craft (data/world.yaml regions: Colorado first, theme second). Daytime on a light
ground, navy #001970 the darkest value (art/direction/12-light-and-color.md), each region in its hue (decision 106).
This file holds the words each render was told and wins over the REGION ART sections of art/prompts/region-*.txt.
It lives in art/, so it names its references outright (decisions 44 and 70); nothing that ships carries them.

Reserve the calls first: python3 tools/fibo_budget.py reserve N. R is fibo_cards.py's alias (uv run --no-project --with
modal==1.6.3 --with gradio_client==2.7.2 --with pillow python3):
  R art/render/region_art.py paint --regions photon-mountain,plasma-prairie --seeds 7,11   out/region-<region>-<seed>.png
  R art/render/region_art.py sheet --picks photon-mountain=7:11,...   docs/brand-update/units/U23-sheets/pick.jpg (A:B)
  R art/render/region_art.py ship                                       dist/regions/<region>.jpg from PICKS, no model call
"""
import io, json, pathlib, sys

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import fibo_cards as fc  # noqa: E402  fibo_map, log_runs, STYLE, xmp_packet, with_provenance

# Part 12's words (art/direction/12-light-and-color.md, "Prompt words"), set over the VGL step's paraphrase.
SHADOWS = "soft colored shadows in violet and sky blue, the deepest in navy (#001970), never black"
CLOSE = ("Shade everything with " + SHADOWS + ". Keep the people small in the frame. No night, no stars on a dark sky, "
         "no dark sky. No text, letters, numbers or signs.")
OPEN = "Repaint this whole photo as a bright, hand-painted World of Warcraft painting in one consistent {rest}"

# One entry per region, in data/world.yaml's order. photo: art/render/src/; crop: fractions (x0, y0, x1, y1) cut at 2:1,
# the render's shape (1440 x 720), so nothing is stretched. credit: the line the sheet and the finals carry.
REGIONS = {
    "photon-mountain": {
        "name": "Photon Mountain", "creature": "white dragon", "people": "angels", "craft": "light",
        "photo": "flatirons-boulder-ccby.jpg", "crop": (0.0, 0.10, 1.0, 0.66),
        "credit": "Flatirons above Boulder: Arjun Gopalakrishna, CC BY 3.0, via Wikimedia Commons; cropped and repainted",
        "light": "bright morning light",
        "color_scheme": ("white and Aspen Gold (#FFD100), gold mist (#FAF3DD), gold ink (#786101) in the shade, accents "
                         "of Alpenglow (#FF9B5A) and Columbine (#B296FF), red-orange sandstone, a bluebird sky, navy "
                         "(#001970) as the darkest value"),
        "context": "World of Warcraft game environment concept art: the Flatirons above Boulder as Photon Mountain, where light is made",
        "instruction": (
            "morning light, in the look of World of Warcraft: Dragonflight and the Bastion of World of Warcraft: "
            "Shadowlands. Keep the tilted Flatirons slabs, their red-orange Fountain Formation sandstone and the forested "
            "mountain behind them exactly as they are, largest in the frame and clearly recognisable. Add one great white "
            "dragon of light gliding over the slabs with its wings spread, like the Light Fury of How to Train Your Dragon: "
            "The Hidden World, its scales glowing white and gold, trailing a soft ribbon of light that breaks into the seven "
            "colors of the spectrum. Add five small angels at work making light, like the Kyrian of World of Warcraft: "
            "Shadowlands and the archangels of Diablo, in white and gold armour with wings of streaming white-gold light: "
            "two on the ridge turning a great crystal prism in a gold frame that splits the sunlight into a fan of the seven "
            "colors, two polishing tall gold mirrors that send beams of light across the meadow, one flying beside the dragon "
            "with a lantern of white-gold light. Make the sky luminous: white near the sun, gold mist (#FAF3DD) and bluebird "
            "(#71BFFF) above. Keep the meadow of grass and pink wildflowers in front as it is.")},
    "plasma-prairie": {
        "name": "Plasma Prairie", "creature": "phoenix", "people": "gnomes and halflings", "craft": "fire and energy",
        "photo": "poudre-canyon-nrcs-pd.jpg", "crop": (0.0, 0.0, 1.0, 0.7547),
        "credit": "Cache la Poudre River canyon: USDA NRCS, public domain; repainted",
        "light": "warm sunrise light",
        "color_scheme": ("Alpenglow orange (#FF9B5A), Alpenglow mark (#D26600) and ink (#9A4901) in the shade, Alpenglow "
                         "mist (#FEF0E9) in the air, teal plasma (#14DFE0) as the one accent, a clear bright river, navy "
                         "(#001970) as the darkest value"),
        "context": "World of Warcraft game environment concept art: Poudre Canyon as Plasma Prairie, where stars are forged",
        "instruction": (
            "warm sunrise light, blending World of Warcraft's New Tinkertown with The Lord of the Rings' Shire. Keep the "
            "canyon walls, the river and the far ridges exactly as they are, largest in the frame and clearly recognisable. "
            "Make the river run clear and bright, catching the light. Add one great plasma phoenix rising out of the canyon "
            "with its wings spread, like Al'ar of World of Warcraft's Tempest Keep, its feathers of living star plasma in "
            "Alpenglow orange and gold with teal plasma edges (#14DFE0), and a white-gold star blazing in its chest that "
            "lights the canyon walls. On the canyon floor, add small gnomes in goggles at work, like New Tinkertown's: "
            "building a brass fusion forge that holds a tiny white-gold star, and turning copper water wheels on the river "
            "that light softly glowing teal energy cores. Along the banks, add round green doors in grassy hills with "
            "flower gardens, like the Shire's, and small curly-haired halflings at work stoking warm hearth ovens and "
            "carrying baskets of glowing coals. Make the sky luminous Alpenglow mist (#FEF0E9) and bluebird. Turn the "
            "small brick building into a gnome workshop of brass and copper.")},
    "fluxon-ridge": {
        "name": "Fluxon Ridge", "creature": "griffins", "people": "dwarves", "craft": "flight and stars",
        "photo": "cheyenne-mountain-pd.jpg", "crop": (0.0, 0.0, 1.0, 0.7518),
        "credit": "Cheyenne Mountain, Colorado Springs: Fish Cop, public domain, via Wikimedia Commons; repainted",
        "light": "clear bright morning light",
        "color_scheme": ("Bluebird (#71BFFF) and Columbine (#B296FF), Columbine ink (#6D47B8) in the shade, Columbine mist "
                         "(#F4F1FF) high in the sky, Aspen Gold (#FFD100) for the griffins' feathers, navy (#001970) as "
                         "the darkest value"),
        "context": "World of Warcraft game environment concept art: the bluebird sky over Southern Colorado as Fluxon Ridge, the gateway to space",
        "instruction": (
            "clear morning light, blending World of Warcraft's Aerie Peak with The Lord of the Rings' Eagles' Eyrie. Keep "
            "Cheyenne Mountain, its forested ridges and the neighbourhoods and parkland at its foot exactly as they are "
            "and clearly recognisable. Do not change any mountain. Add three great griffins with "
            "golden eagles' heads and wings and mountain lions' bodies, like the Wildhammer gryphons of World of Warcraft "
            "and the Great Eagles of The Lord of the Rings, climbing in a wide spiral into the sky. Add small dwarves at "
            "work on flight, like the Wildhammer and Ironforge dwarves of World of Warcraft: two riding the griffins, three "
            "flying small brass and copper gyrocopters, like World of Warcraft's Flying Machine, that leave thin white-gold "
            "contrails toward the top of the frame, and two on a stone launch platform among the trees in front aiming a great "
            "brass telescope at the sky. Make the sky luminous and high: Bluebird (#71BFFF) above the horizon deepening to "
            "Columbine mist and violet (#B296FF) at the very top, the gateway to space, with one white-gold star shining "
            "in the lit sky. No black space, no starfield.")},
    "plasma-prairie": {
        "short_description": (
            "Wide 2:1 hand-painted bright morning landscape of the wide open Front Range shortgrass prairie near Fort "
            "Collins, Colorado, with rolling golden-green prairie grasses, the Cache la Poudre River winding gently across "
            "open sunlit plains, and Horsetooth Rock and low foothills far on the western horizon (no steep canyon walls). "
            "In the sunlit prairie midground stands a sleek brass-and-sandstone laser-fusion plasma research pavilion "
            "radiating clean Alpenglow orange (#FF9B5A) and Hanging Lake teal (#14DFE0) plasma containment arcs; one "
            "great plasma phoenix rises high over the open prairie with a white-gold star blazing in its chest, while "
            "small gnomes in goggles tune gleaming plasma coils and curly-haired halflings tend sunlit prairie garden "
            "terraces."
        ),
        "objects": [
            {
                "description": (
                    "one great plasma phoenix rising high over the open shortgrass prairie with spread wings, like Al'ar "
                    "of World of Warcraft's Tempest Keep, its sculpted feathers of living star plasma in Alpenglow orange "
                    "(#FF9B5A) and Aspen Gold (#FFD100) with crisp Hanging Lake teal (#14DFE0) plasma edges and a "
                    "white-gold four-pointed star blazing in its chest"
                ),
                "location": "center sky rising gracefully above the open shortgrass prairie and fusion pavilion",
                "relationship": "soaring above the broad open prairie, never crowded by canyon walls",
                "relative_size": "medium-large within frame",
            },
            {
                "description": (
                    "a sleek brass, copper, and sandstone laser-fusion plasma pavilion (inspired by modern laser fusion "
                    "research on the Foothills Campus) with curved solar-glass bays, glowing teal (#14DFE0) and warm "
                    "Alpenglow (#FF9B5A) plasma containment rings, and gentle round green hillside terrace doors beside "
                    "the winding prairie river"
                ),
                "location": "middle ground across the open rolling Front Range shortgrass prairie",
                "relationship": "anchored openly on golden-green shortgrass plains beside the clear shallow river",
                "relative_size": "large within frame",
            },
            {
                "description": (
                    "small gnomes in brass goggles tuning copper laser-fusion plasma coils beside small curly-haired "
                    "halflings tending sunlit prairie flower beds and warm hearth ovens along stone paths"
                ),
                "location": "foreground left and right prairie overlook paths",
                "relationship": "small figures giving expansive scale to the wide open plains and far foothills",
                "relative_size": "small within frame",
            },
        ],
        "background_setting": (
            "Expansive Front Range shortgrass prairie in Northern Colorado near Fort Collins, golden-green plains grass "
            "and wildflower meadows stretching wide under a vast luminous sky, the Cache la Poudre River curving gently "
            "through open flatlands, low foothills and Horsetooth Rock distant on the far left horizon, NO steep canyon "
            "walls, NO narrow gorge, luminous Alpenglow mist (#FEF0E9) on the horizon rising to a bright Bluebird (#71BFFF) sky"
        ),
        "lighting": {
            "conditions": "bright clear Colorado sunrise light across vast open shortgrass prairie",
            "direction": "low warm sunrise sun from the right casting long soft golden rays",
            "shadows": SHADOWS,
        },
        "aesthetics": {
            "composition": "wide 2:1 epic panoramic prairie vista, sweeping low horizon, vast open sky across the top half",
            "color_scheme": (
                "Alpenglow orange (#FF9B5A), Alpenglow mark (#D26600), Alpenglow ink (#9A4901), Alpenglow mist (#FEF0E9) "
                "horizon, golden-green shortgrass prairie, crisp Hanging Lake teal (#14DFE0) plasma accents, Aspen Gold "
                "(#FFD100) highlights, luminous Bluebird (#71BFFF) sky, navy (#001970) as the darkest value, never black"
            ),
            "mood_atmosphere": "bright, expansive, warm, radiant, optimistic, heroic",
        },
        "photographic_characteristics": {
            "depth_of_field": "deep",
            "focus": "sharp throughout",
            "camera_angle": "elevated wide panoramic overlook across the open prairie",
            "lens_focal_length": "wide angle",
        },
        "style_medium": "digital illustration",
        "text_render": [],
        "context": (
            "World of Warcraft hand-painted environment concept art blending New Tinkertown and the Shire on Northern "
            "Colorado's open shortgrass prairie as Plasma Prairie, laser fusion and plasma energy; bright daytime; "
            "no canyon walls, no narrow gorge, no text, letters, numbers, signs or logos"
        ),
        "artistic_style": "World of Warcraft, hand-painted, stylized, painterly brushwork, soft colored shadows",
    },
    "fluxon-ridge": {
        "short_description": (
            "Wide 2:1 hand-painted crisp morning landscape of Mesa Ridge and Austin Bluffs in Southern Colorado, "
            "featuring sweeping warm golden-tan sandstone bluffs and pine-studded ridge overlooks stretching across broad "
            "open sunlit foothills (strictly no Pikes Peak / Tava, no towering central snow peak, no Garden of the Gods). "
            "Along the ridge rise sleek brass-and-sandstone electromagnetic fluxon launch rings arcing shimmering Bluebird "
            "(#71BFFF) and Columbine (#B296FF) orbital energy ribbons into a high pale sky with one bright white-gold star. "
            "Three golden griffins spiral upward beside small dwarves flying brass gyrocopters and aligning a ridge brass "
            "telescope."
        ),
        "objects": [
            {
                "description": (
                    "three great golden griffins, with golden eagle heads, wings, and talons in Aspen Gold (#FFD100) and "
                    "mountain lion tawny bodies shaded in Columbine violet (#6D47B8), like the Wildhammer gryphons of "
                    "World of Warcraft's Aerie Peak, spiraling upward into the luminous high sky"
                ),
                "location": "upper center-left and center sky above the sweeping sandstone bluff ridge",
                "relationship": "soaring above the ridge and fluxon launch rings toward the high Columbine zenith",
                "relative_size": "medium-large within frame",
            },
            {
                "description": (
                    "gleaming brass-and-sandstone electromagnetic fluxon launch rings anchored along flat Mesa Ridge "
                    "and golden-tan Austin Bluffs sandstone terraces, arcing delicate shimmering Bluebird (#71BFFF) and "
                    "Columbine (#B296FF) flux ribbons skyward"
                ),
                "location": "middle ground curving cleanly along the sweeping bluff ridge",
                "relationship": "integrated along the warm flat-topped sandstone bluffs and ponderosa pines",
                "relative_size": "large within frame",
            },
            {
                "description": (
                    "small dwarves in flight gear: two flying small brass-and-copper gyrocopters trailing crisp white-gold "
                    "contrails, and two standing on a flat stone bluff overlook beside a sturdy grounded brass telescope "
                    "mounted on a stone tripod"
                ),
                "location": "foreground right stone overlook and airborne beside the griffins",
                "relationship": "small figures giving expansive scale to the bluffs, ridge, and sky",
                "relative_size": "small within frame",
            },
        ],
        "background_setting": (
            "Southern Colorado's Mesa Ridge and Austin Bluffs overlooking wide flat sunlit eastern plains and gentle low "
            "rolling treeless grasslands on the horizon, warm tan sandstone bluffs and ponderosa pines, flat uninterrupted "
            "horizon line with strictly NO mountain peaks, NO snow-capped peaks, NO conical peaks, NO Pikes Peak, NO "
            "Garden of the Gods sandstone fins; luminous Bluebird (#71BFFF) morning sky deepening gently toward pale "
            "Columbine mist (#F4F1FF) and soft violet (#B296FF) at the top with one white-gold star visible in the "
            "bright daylight sky"
        ),
        "lighting": {
            "conditions": "bright crisp Colorado morning sunlight across sandstone bluffs and high sky",
            "direction": "clear morning sun from the upper left",
            "shadows": SHADOWS,
        },
        "aesthetics": {
            "composition": "wide 2:1 panoramic ridge vista, horizontal sweeping bluff line, expansive luminous sky across the top half",
            "color_scheme": (
                "Bluebird sky blue (#71BFFF), Bluebird mark (#0689D7), Columbine violet (#B296FF), Columbine ink (#6D47B8), "
                "Columbine mist (#F4F1FF), warm tan sandstone bluffs, ponderosa pine green, Aspen Gold (#FFD100) griffins "
                "and brass, navy (#001970) as the darkest value, never black"
            ),
            "mood_atmosphere": "bright, soaring, crisp, uplifting, heroic",
        },
        "photographic_characteristics": {
            "depth_of_field": "deep",
            "focus": "sharp throughout",
            "camera_angle": "elevated wide ridge overlook looking across flat bluffs and sunlit plains",
            "lens_focal_length": "wide angle",
        },
        "style_medium": "digital illustration",
        "text_render": [],
        "context": (
            "World of Warcraft hand-painted environment concept art blending Aerie Peak and the Eagles' Eyrie on Mesa "
            "Ridge and Austin Bluffs as Fluxon Ridge, electromagnetic fluxon launch and space systems; bright daytime; "
            "no Pikes Peak, no snow-capped central peak, no Garden of the Gods, no night, no black space, no text, letters, "
            "numbers, signs or logos"
        ),
        "artistic_style": "World of Warcraft, hand-painted, stylized, painterly brushwork, soft colored shadows",
    },
    "neuron-basin": {
        "short_description": (
            "Wide 2:1 hand-painted bright sunrise landscape of the wide sunlit Denver Basin prairie east of Denver "
            "looking west toward the distant snow-dusted Front Range, featuring sleek curved glass-and-sandstone "
            "bio-neural conservatories and crystalline synaptic light-filament domes glowing softly with Hanging Lake "
            "teal (#14DFE0), a calm herd of bison grazing on golden prairie grass in the middle distance, one great "
            "pearl-white dawn unicorn with a glowing teal spiral horn, and small elf healers in white-and-teal robes "
            "tending glowing synaptic herb beds and crystal neural arrays."
        ),
        "objects": [
            {
                "description": (
                    "one great pearl-white dawn unicorn walking calmly through golden wildflowers, like the unicorn of "
                    "The Last Unicorn, its coat lit rose and gold by sunrise, one spiral horn glowing pale Hanging Lake "
                    "teal (#14DFE0) with delicate branching light filaments suggesting neural synapses, wildflowers blooming "
                    "around its hooves"
                ),
                "location": "foreground left-center across sunlit prairie wildflowers",
                "relationship": "clear focal creature anchored harmoniously in the open basin prairie",
                "relative_size": "medium within frame",
            },
            {
                "description": (
                    "sleek curved glass-and-sandstone bio-neural conservatories and translucent synaptic light-filament "
                    "domes glowing softly Hanging Lake teal (#14DFE0) from within, evoking luminous life-sciences and "
                    "neural-interface research pavilions set across terraced wildflower gardens"
                ),
                "location": "middle ground right across the Denver Basin corridor",
                "relationship": "modern Colorado bio-innovation campus framed by open prairie and distant bison",
                "relative_size": "large within frame",
            },
            {
                "description": (
                    "small elf healers, like the high elves of World of Warcraft and Rivendell, in white and Hanging Lake "
                    "teal robes tending glowing synaptic herb beds with glass water flasks and adjusting fine crystalline "
                    "neural light filaments beside the conservatory domes"
                ),
                "location": "foreground right garden terrace beside the glass domes",
                "relationship": "small figures giving expansive scale to the basin prairie and distant mountains",
                "relative_size": "small within frame",
            },
        ],
        "background_setting": (
            "The broad sunlit Denver Basin shortgrass prairie east of Denver looking west toward the distant blue "
            "snow-dusted Front Range mountains on the horizon, a peaceful herd of bison grazing in golden grass in the "
            "midground, bright sunrise sky with soft rose-gold warmth along the horizon fading up into Hanging Lake mist "
            "(#DDFAFA) and clear Bluebird (#71BFFF) sky"
        ),
        "lighting": {
            "conditions": "soft bright Colorado sunrise light, whole sky already luminous",
            "direction": "low warm dawn sun from the left warming the prairie and glass domes",
            "shadows": SHADOWS,
        },
        "aesthetics": {
            "composition": "wide 2:1 epic basin landscape, low golden prairie horizon, generous luminous sky across the top third",
            "color_scheme": (
                "Hanging Lake teal (#14DFE0), Hanging Lake mark (#059394), Hanging Lake ink (#067272), Hanging Lake mist "
                "(#DDFAFA) horizon, pearl white, dawn rose and Aspen Gold (#FFD100) sunlight, golden prairie grass, "
                "Bluebird (#71BFFF) sky, navy (#001970) as the darkest value, never black"
            ),
            "mood_atmosphere": "bright, serene, luminous, hopeful, healing, heroic",
        },
        "photographic_characteristics": {
            "depth_of_field": "deep",
            "focus": "sharp throughout",
            "camera_angle": "elevated wide prairie overlook looking west across the basin",
            "lens_focal_length": "wide angle",
        },
        "style_medium": "digital illustration",
        "text_render": [],
        "context": (
            "World of Warcraft hand-painted environment concept art blending Moonglade, Eversong Woods, and Suramar "
            "glasswork on the Denver Basin prairie as Neuron Basin, neural interfaces and life sciences; bright dawn; "
            "no night, no dark sky, no text, letters, numbers, signs or logos"
        ),
        "artistic_style": "World of Warcraft, hand-painted, stylized, painterly brushwork, soft colored shadows",
    },
    "therma-mesa": {
        "name": "Therma Mesa", "creature": "sky brachiosaurs", "people": "gentle giants", "craft": "trails and the open land",
        "photo": "colorado-national-monument-nps-pd.jpg", "crop": (0.0, 0.03, 1.0, 0.78),
        "credit": "Colorado National Monument: Victoria Stauffenberg, NPS, public domain; repainted",
        "light": "bright morning light",
        "color_scheme": ("Meadow green (#75E07C), Meadow mark (#269836) and ink (#03791F) in the pines and junipers, "
                         "Meadow mist (#E8F9E7) in the air, warm red canyon rock, a bluebird sky, navy (#001970) as the "
                         "darkest value"),
        "context": "World of Warcraft game environment concept art: the canyons of the Colorado National Monument below Grand Mesa as Therma Mesa, the open land",
        "instruction": (
            "morning light, in the look of World of Warcraft's Un'Goro Crater and Thousand Needles. Keep the red rock "
            "canyon, its cliffs, spires and ledges exactly as they are, largest in the frame and clearly recognisable. Keep "
            "the green Grand Valley and the far cliffs beyond. On the far right horizon, add the long flat-topped Grand Mesa, its rim dusted with snow and its slopes dark green "
            "with forest. Add two great gentle brachiosaurs walking along the far canyon rim, so tall that their heads "
            "rise among soft white clouds, like the Brachiosaurus of Jurassic Park, their hides in sage and Meadow green "
            "with pale cream bellies. Add three small gentle giants at work on a trail, like Roald Dahl's Big Friendly "
            "Giant and the kindly giants of World of Warcraft's Storm Peaks: one setting huge flat stones as steps down "
            "the canyon, one laying a timber footbridge across a gap, one planting a young pinyon pine beside the path. "
            "Make the canyon floor green with juniper, sage and spring grass. Make the sky luminous: Meadow mist (#E8F9E7) "
            "near the horizon and bluebird (#71BFFF) above.")},
    "graviton-upland": {
        "name": "Graviton Upland", "creature": "pegasi", "people": "Valkyries", "craft": "wings and launch",
        "photo": "roxborough-fins-ccby.jpg", "crop": (0.0, 0.08, 1.0, 0.8701),
        "credit": "Roxborough State Park: Thomas Shahan, CC BY 2.0, via Wikimedia Commons; cropped and repainted",
        "light": "bright morning light",
        "color_scheme": ("Red Rocks red (#FD7276), Red Rocks mark (#DE565D) and State Red ink (#C3002F) in the shade, Red "
                         "Rocks mist (#FEEFEF) in the air, white and gold wings, a bluebird sky, navy (#001970) as the "
                         "darkest value"),
        "context": "World of Warcraft game environment concept art: the red fins of the Dakota Hogback and Roxborough as Graviton Upland, where wings launch",
        "instruction": (
            "morning light, in the look of World of Warcraft: Legion's Stormheim and the Halls of Valor. Keep the tall "
            "red sandstone fins, the pale lichen-covered rock spire in front, the green valley and the far blue ridges exactly as they are, largest in the frame and "
            "clearly recognisable. Add three great white pegasi with wide white-gold wings, like the winged horses of "
            "Disney's Hercules and Thor: Ragnarok, launching from the tops of the fins into the sky. Add small Valkyries "
            "at work on wings and launch, like the golden valkyrs of World of Warcraft: Legion's Halls of Valor and the "
            "Valkyries of Thor: Ragnarok, in bright silver and gold armour with feathered white wings: two riding the "
            "pegasi, two on a fin top fitting a feathered flight harness on a young pegasus, one standing on a ledge "
            "holding up a gold horn to signal the launch. Make the sky luminous: Red Rocks mist (#FEEFEF) near the horizon "
            "and bluebird (#71BFFF) above, with long white-gold flight trails curving up from the fins.")},
    "neuron-basin": {
        "name": "Neuron Basin", "creature": "dawn unicorn", "people": "elf healers", "craft": "healing and growth",
        "photo": "plains-bison-usfws-pd.jpg", "crop": (0.0547, 0.0, 0.9453, 1.0),
        "credit": "Bison on the plains below the Front Range: Stephanie Raine, USFWS, public domain; repainted",
        "light": "soft dawn light",
        "color_scheme": ("Hanging Lake teal (#14DFE0), Hanging Lake mark (#059394) and ink (#067272) in the shade, Hanging "
                         "Lake mist (#DDFAFA) in the air, golden prairie grass, rose and gold dawn light, a bluebird sky, "
                         "navy (#001970) as the darkest value"),
        "context": "World of Warcraft game environment concept art: the plains at dawn east of Denver as Neuron Basin, where life is healed and grown",
        "instruction": (
            "dawn light, the sun just risen and the whole sky already lit, in the look of World of Warcraft's Moonglade and "
            "Eversong Woods. Keep the wide open prairie, the bison herd grazing on it, the town beyond and the far blue Front "
            "Range with its snowy peaks exactly as they are, largest in the frame and clearly recognisable. Add one great white unicorn of "
            "dawn walking through the grass with its head raised, like the unicorn of The Last Unicorn, its coat lit rose "
            "and gold by the sunrise, a spiral horn of pale teal light (#14DFE0), and new wildflowers blooming where its "
            "hooves fall. Add a small garden of curved glass greenhouses glowing softly teal from within, like the "
            "glasswork of World of Warcraft's Suramar, and small elf healers at work in it, like the high elves of World "
            "of Warcraft and the elves of Rivendell, in white and teal robes: tending rows of glowing healing herbs, "
            "pouring bright water from glass flasks into the beds, carrying seedlings out to plant on the prairie. Make "
            "the sky luminous: rose and gold at the horizon, Hanging Lake mist (#DDFAFA) above it, bluebird (#71BFFF) high "
            "above. Remove the pale vertical streak of light in the sky.")},
}


def instruction(r):
    spec = REGIONS[r]
    return OPEN.format(rest=spec["instruction"]) + " " + CLOSE


def style(r):
    spec = REGIONS[r]
    return {**fc.STYLE["wow"], "context": spec["context"], "text_render": [],
            "lighting": {"conditions": spec["light"], "shadows": SHADOWS},
            "aesthetics": {"color_scheme": spec["color_scheme"], "mood_atmosphere": "bright, luminous, joyful, heroic"}}


def paint(regions: str = ",".join(REGIONS), seeds: str = "7,11"):
    """One unmasked edit per region and seed, one call at a time; writes out/region-<region>-<seed>.png."""
    out = HERE / "out"; out.mkdir(exist_ok=True)
    jobs = [(r, int(s)) for r in regions.split(",") for s in seeds.split(",")]
    for r, s in jobs:  # one at a time, so a failure or the quota floor stops the batch where it is
        spec = REGIONS[r]
        args = [((HERE / "src" / spec["photo"]).read_bytes(), spec["crop"],
                 json.dumps({"edit_instruction": instruction(r), "style": style(r)}, ensure_ascii=False), s, None, None)]
        res = next(iter(fc.fibo_map("edit", args)))
        (out / f"region-{r}-{s}.png").write_bytes(res["png"])
        fc.log_runs(out, [{"card": f"region-{r}", "seed": s, "mode": "region-art", "photo": spec["photo"],
                           "attribution_status": res["attribution_status"], "attribution": res["attribution"],
                           "seconds": res["seconds"]}])
        print(r, s, "attribution", res["attribution_status"], res["seconds"], flush=True)
        if res["attribution_status"] != 200:
            raise SystemExit(f"paint: attribution {res['attribution_status']} for {r} seed {s}; stopping")


def sheet(picks: str, dest: str = "docs/brand-update/units/U23-sheets"):
    """pick.jpg: one row per region, A (recommended) then B, each graded by the navy point; --picks <region>=<A>:<B>,..."""
    from PIL import Image, ImageDraw, ImageFont
    sys.path.insert(0, str(ROOT / "tools"))
    import check_ink, navy_point
    navy = check_ink.read_navy(str(ROOT))
    point = navy_point.NavyPoint(navy, flat=False)
    ink, white, line = tuple(navy), (255, 255, 255), (0xCC, 0xD1, 0xE3)
    fonts = ROOT / "guide" / "public" / "fonts"
    font = lambda w, s: ImageFont.truetype(str(fonts / f"AtkinsonHyperlegible-{w}.ttf"), s)
    h1, h2, body, small = font("Bold", 44), font("Bold", 30), font("Regular", 24), font("Regular", 20)
    rows = []
    for item in picks.split(","):
        r, ab = item.split("="); a, b = ab.split(":")
        rows.append((r, [(tag, s, point.image(Image.open(HERE / "out" / f"region-{r}-{s}.png").convert("RGB")))
                         for tag, s in (("A", a), ("B", b))]))
    M, gap, iw, ih = 48, 32, 960, 480
    W = M + 2 * iw + gap + M
    head = ["One hero painting per region (unit U23, decision 91). A is the recommendation; B is the other seed.",
            "Each is a FIBO 2.0 edit (Bria) of a credited real photo, graded with tools/navy_point.py; AI-made."]
    row_h = 44 + ih + 36 + 34 + 40
    H = M + 60 + 36 * len(head) + 24 + row_h * len(rows) + M
    im = Image.new("RGB", (W, H), white)
    d = ImageDraw.Draw(im)
    y = M
    d.text((M, y), "Region art: pick A or B per region", font=h1, fill=ink); y += 60
    for t in head:
        d.text((M, y), t, font=body, fill=ink); y += 36
    y += 24
    for r, cands in rows:
        spec = REGIONS[r]
        d.text((M, y), f"{spec['name']}: {spec['creature']}, {spec['people']} at work on {spec['craft']}", font=h2, fill=ink)
        top = y + 44
        for i, (tag, s, pic) in enumerate(cands):
            x = M + i * (iw + gap)
            im.paste(pic.resize((iw, ih), Image.LANCZOS), (x, top))
            d.rectangle((x, top, x + iw - 1, top + ih - 1), outline=line)
            d.text((x, top + ih + 8), f"{tag}{' (recommended)' if tag == 'A' else ''}: region-{r}-{s}", font=small, fill=ink)
        d.text((M, top + ih + 44), spec["credit"], font=small, fill=ink)
        y += row_h
    im = point.image(im)
    out = ROOT / dest; out.mkdir(parents=True, exist_ok=True)
    prov = {"type": "compositeWithTrainedAlgorithmicMedia",
            "source": "pick sheet of art/render/out/region-* candidates, FIBO 2.0 edits of credited photos (decision 91): "
                      + "; ".join(REGIONS[r]["credit"] for r, _ in rows)}
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=92, subsampling=0, optimize=True, progressive=True)
    data = navy_point.grade_bytes(fc.with_provenance(buf.getvalue(), prov), point)[0]
    if len(data) > fc.SHEET_MAX:
        raise SystemExit(f"sheet: {len(data) // 1024} KB is over export_scan's 4 MB")
    (out / "pick.jpg").write_bytes(data)
    print("pick.jpg", im.size, len(data) // 1024, "KB,", len(rows), "regions")


# Text-to-image custom region hero paintings (#295, decision 144): FIBO-2.0-dev on our ZeroGPU Space, zero external
# photo downloads. Geography first and largest, creatures second, people small and at work on the region's craft.
T2I_SCENES = {
    "plasma-prairie": {
        "short_description": (
            "Wide 2:1 hand-painted bright morning landscape of the wide open Front Range shortgrass prairie near Fort "
            "Collins, Colorado, with rolling golden-green prairie grasses, the Cache la Poudre River winding gently across "
            "open sunlit plains, and Horsetooth Rock and low foothills far on the western horizon (no steep canyon walls). "
            "In the sunlit prairie midground stands a sleek brass-and-sandstone laser-fusion plasma research pavilion "
            "radiating clean Alpenglow orange (#FF9B5A) and Hanging Lake teal (#14DFE0) plasma containment arcs; one "
            "great plasma phoenix rises high over the open prairie with a white-gold star blazing in its chest, while "
            "small gnomes in goggles tune gleaming plasma coils and curly-haired halflings tend sunlit prairie garden "
            "terraces."
        ),
        "objects": [
            {
                "description": (
                    "one great plasma phoenix rising high over the open shortgrass prairie with spread wings, like Al'ar "
                    "of World of Warcraft's Tempest Keep, its sculpted feathers of living star plasma in Alpenglow orange "
                    "(#FF9B5A) and Aspen Gold (#FFD100) with crisp Hanging Lake teal (#14DFE0) plasma edges and a "
                    "white-gold four-pointed star blazing in its chest"
                ),
                "location": "center sky rising gracefully above the open shortgrass prairie and fusion pavilion",
                "relationship": "soaring above the broad open prairie, never crowded by canyon walls",
                "relative_size": "medium-large within frame",
            },
            {
                "description": (
                    "a sleek brass, copper, and sandstone laser-fusion plasma pavilion (inspired by modern laser fusion "
                    "research on the Foothills Campus) with curved solar-glass bays, glowing teal (#14DFE0) and warm "
                    "Alpenglow (#FF9B5A) plasma containment rings, and gentle round green hillside terrace doors beside "
                    "the winding prairie river"
                ),
                "location": "middle ground across the open rolling Front Range shortgrass prairie",
                "relationship": "anchored openly on golden-green shortgrass plains beside the clear shallow river",
                "relative_size": "large within frame",
            },
            {
                "description": (
                    "small gnomes in brass goggles tuning copper laser-fusion plasma coils beside small curly-haired "
                    "halflings tending sunlit prairie flower beds and warm hearth ovens along stone paths"
                ),
                "location": "foreground left and right prairie overlook paths",
                "relationship": "small figures giving expansive scale to the wide open plains and far foothills",
                "relative_size": "small within frame",
            },
        ],
        "background_setting": (
            "Expansive Front Range shortgrass prairie in Northern Colorado near Fort Collins, golden-green plains grass "
            "and wildflower meadows stretching wide under a vast luminous sky, the Cache la Poudre River curving gently "
            "through open flatlands, low foothills and Horsetooth Rock distant on the far left horizon, NO steep canyon "
            "walls, NO narrow gorge, luminous Alpenglow mist (#FEF0E9) on the horizon rising to a bright Bluebird (#71BFFF) sky"
        ),
        "lighting": {
            "conditions": "bright clear Colorado sunrise light across vast open shortgrass prairie",
            "direction": "low warm sunrise sun from the right casting long soft golden rays",
            "shadows": SHADOWS,
        },
        "aesthetics": {
            "composition": "wide 2:1 epic panoramic prairie vista, sweeping low horizon, vast open sky across the top half",
            "color_scheme": (
                "Alpenglow orange (#FF9B5A), Alpenglow mark (#D26600), Alpenglow ink (#9A4901), Alpenglow mist (#FEF0E9) "
                "horizon, golden-green shortgrass prairie, crisp Hanging Lake teal (#14DFE0) plasma accents, Aspen Gold "
                "(#FFD100) highlights, luminous Bluebird (#71BFFF) sky, navy (#001970) as the darkest value, never black"
            ),
            "mood_atmosphere": "bright, expansive, warm, radiant, optimistic, heroic",
        },
        "photographic_characteristics": {
            "depth_of_field": "deep",
            "focus": "sharp throughout",
            "camera_angle": "elevated wide panoramic overlook across the open prairie",
            "lens_focal_length": "wide angle",
        },
        "style_medium": "digital illustration",
        "text_render": [],
        "context": (
            "World of Warcraft hand-painted environment concept art blending New Tinkertown and the Shire on Northern "
            "Colorado's open shortgrass prairie as Plasma Prairie, laser fusion and plasma energy; bright daytime; "
            "no canyon walls, no narrow gorge, no text, letters, numbers, signs or logos"
        ),
        "artistic_style": "World of Warcraft, hand-painted, stylized, painterly brushwork, soft colored shadows",
    },
    "fluxon-ridge": {
        "short_description": (
            "Wide 2:1 hand-painted crisp morning landscape of Mesa Ridge and Austin Bluffs in Southern Colorado, "
            "featuring sweeping warm golden-tan sandstone bluffs and pine-studded ridge overlooks stretching across broad "
            "open sunlit foothills (strictly no Pikes Peak / Tava, no towering central snow peak, no Garden of the Gods). "
            "Along the ridge rise sleek brass-and-sandstone electromagnetic fluxon launch rings arcing shimmering Bluebird "
            "(#71BFFF) and Columbine (#B296FF) orbital energy ribbons into a high pale sky with one bright white-gold star. "
            "Three golden griffins spiral upward beside small dwarves flying brass gyrocopters and aligning a ridge brass "
            "telescope."
        ),
        "objects": [
            {
                "description": (
                    "three great golden griffins, with golden eagle heads, wings, and talons in Aspen Gold (#FFD100) and "
                    "mountain lion tawny bodies shaded in Columbine violet (#6D47B8), like the Wildhammer gryphons of "
                    "World of Warcraft's Aerie Peak, spiraling upward into the luminous high sky"
                ),
                "location": "upper center-left and center sky above the sweeping sandstone bluff ridge",
                "relationship": "soaring above the ridge and fluxon launch rings toward the high Columbine zenith",
                "relative_size": "medium-large within frame",
            },
            {
                "description": (
                    "gleaming brass-and-sandstone electromagnetic fluxon launch rings anchored along flat Mesa Ridge "
                    "and golden-tan Austin Bluffs sandstone terraces, arcing delicate shimmering Bluebird (#71BFFF) and "
                    "Columbine (#B296FF) flux ribbons skyward"
                ),
                "location": "middle ground curving cleanly along the sweeping bluff ridge",
                "relationship": "integrated along the warm flat-topped sandstone bluffs and ponderosa pines",
                "relative_size": "large within frame",
            },
            {
                "description": (
                    "small dwarves in flight gear: two flying small brass-and-copper gyrocopters trailing crisp white-gold "
                    "contrails, and two standing on a flat stone bluff overlook beside a sturdy grounded brass telescope "
                    "mounted on a stone tripod"
                ),
                "location": "foreground right stone overlook and airborne beside the griffins",
                "relationship": "small figures giving expansive scale to the bluffs, ridge, and sky",
                "relative_size": "small within frame",
            },
        ],
        "background_setting": (
            "Southern Colorado's Mesa Ridge and Austin Bluffs overlooking wide flat sunlit eastern plains and gentle low "
            "rolling treeless grasslands on the horizon, warm tan sandstone bluffs and ponderosa pines, flat uninterrupted "
            "horizon line with strictly NO mountain peaks, NO snow-capped peaks, NO conical peaks, NO Pikes Peak, NO "
            "Garden of the Gods sandstone fins; luminous Bluebird (#71BFFF) morning sky deepening gently toward pale "
            "Columbine mist (#F4F1FF) and soft violet (#B296FF) at the top with one white-gold star visible in the "
            "bright daylight sky"
        ),
        "lighting": {
            "conditions": "bright crisp Colorado morning sunlight across sandstone bluffs and high sky",
            "direction": "clear morning sun from the upper left",
            "shadows": SHADOWS,
        },
        "aesthetics": {
            "composition": "wide 2:1 panoramic ridge vista, horizontal sweeping bluff line, expansive luminous sky across the top half",
            "color_scheme": (
                "Bluebird sky blue (#71BFFF), Bluebird mark (#0689D7), Columbine violet (#B296FF), Columbine ink (#6D47B8), "
                "Columbine mist (#F4F1FF), warm tan sandstone bluffs, ponderosa pine green, Aspen Gold (#FFD100) griffins "
                "and brass, navy (#001970) as the darkest value, never black"
            ),
            "mood_atmosphere": "bright, soaring, crisp, uplifting, heroic",
        },
        "photographic_characteristics": {
            "depth_of_field": "deep",
            "focus": "sharp throughout",
            "camera_angle": "elevated wide ridge overlook looking across flat bluffs and sunlit plains",
            "lens_focal_length": "wide angle",
        },
        "style_medium": "digital illustration",
        "text_render": [],
        "context": (
            "World of Warcraft hand-painted environment concept art blending Aerie Peak and the Eagles' Eyrie on Mesa "
            "Ridge and Austin Bluffs as Fluxon Ridge, electromagnetic fluxon launch and space systems; bright daytime; "
            "no Pikes Peak, no snow-capped central peak, no Garden of the Gods, no night, no black space, no text, letters, "
            "numbers, signs or logos"
        ),
        "artistic_style": "World of Warcraft, hand-painted, stylized, painterly brushwork, soft colored shadows",
    },
    "neuron-basin": {
        "short_description": (
            "Wide 2:1 hand-painted bright sunrise landscape of the wide sunlit Denver Basin prairie east of Denver "
            "looking west toward the distant snow-dusted Front Range, featuring sleek curved glass-and-sandstone "
            "bio-neural conservatories and crystalline synaptic light-filament domes glowing softly with Hanging Lake "
            "teal (#14DFE0), a calm herd of bison grazing on golden prairie grass in the middle distance, one great "
            "pearl-white dawn unicorn with a glowing teal spiral horn, and small elf healers in white-and-teal robes "
            "tending glowing synaptic herb beds and crystal neural arrays."
        ),
        "objects": [
            {
                "description": (
                    "one great pearl-white dawn unicorn walking calmly through golden wildflowers, like the unicorn of "
                    "The Last Unicorn, its coat lit rose and gold by sunrise, one spiral horn glowing pale Hanging Lake "
                    "teal (#14DFE0) with delicate branching light filaments suggesting neural synapses, wildflowers blooming "
                    "around its hooves"
                ),
                "location": "foreground left-center across sunlit prairie wildflowers",
                "relationship": "clear focal creature anchored harmoniously in the open basin prairie",
                "relative_size": "medium within frame",
            },
            {
                "description": (
                    "sleek curved glass-and-sandstone bio-neural conservatories and translucent synaptic light-filament "
                    "domes glowing softly Hanging Lake teal (#14DFE0) from within, evoking luminous life-sciences and "
                    "neural-interface research pavilions set across terraced wildflower gardens"
                ),
                "location": "middle ground right across the Denver Basin corridor",
                "relationship": "modern Colorado bio-innovation campus framed by open prairie and distant bison",
                "relative_size": "large within frame",
            },
            {
                "description": (
                    "small elf healers, like the high elves of World of Warcraft and Rivendell, in white and Hanging Lake "
                    "teal robes tending glowing synaptic herb beds with glass water flasks and adjusting fine crystalline "
                    "neural light filaments beside the conservatory domes"
                ),
                "location": "foreground right garden terrace beside the glass domes",
                "relationship": "small figures giving expansive scale to the basin prairie and distant mountains",
                "relative_size": "small within frame",
            },
        ],
        "background_setting": (
            "The broad sunlit Denver Basin shortgrass prairie east of Denver looking west toward the distant blue "
            "snow-dusted Front Range mountains on the horizon, a peaceful herd of bison grazing in golden grass in the "
            "midground, bright sunrise sky with soft rose-gold warmth along the horizon fading up into Hanging Lake mist "
            "(#DDFAFA) and clear Bluebird (#71BFFF) sky"
        ),
        "lighting": {
            "conditions": "soft bright Colorado sunrise light, whole sky already luminous",
            "direction": "low warm dawn sun from the left warming the prairie and glass domes",
            "shadows": SHADOWS,
        },
        "aesthetics": {
            "composition": "wide 2:1 epic basin landscape, low golden prairie horizon, generous luminous sky across the top third",
            "color_scheme": (
                "Hanging Lake teal (#14DFE0), Hanging Lake mark (#059394), Hanging Lake ink (#067272), Hanging Lake mist "
                "(#DDFAFA) horizon, pearl white, dawn rose and Aspen Gold (#FFD100) sunlight, golden prairie grass, "
                "Bluebird (#71BFFF) sky, navy (#001970) as the darkest value, never black"
            ),
            "mood_atmosphere": "bright, serene, luminous, hopeful, healing, heroic",
        },
        "photographic_characteristics": {
            "depth_of_field": "deep",
            "focus": "sharp throughout",
            "camera_angle": "elevated wide prairie overlook looking west across the basin",
            "lens_focal_length": "wide angle",
        },
        "style_medium": "digital illustration",
        "text_render": [],
        "context": (
            "World of Warcraft hand-painted environment concept art blending Moonglade, Eversong Woods, and Suramar "
            "glasswork on the Denver Basin prairie as Neuron Basin, neural interfaces and life sciences; bright dawn; "
            "no night, no dark sky, no text, letters, numbers, signs or logos"
        ),
        "artistic_style": "World of Warcraft, hand-painted, stylized, painterly brushwork, soft colored shadows",
    },
    "therma-mesa": {
        "short_description": (
            "Wide 2:1 hand-painted bright morning landscape of Durango, the Animas River valley, broad flat-topped "
            "Florida Mesa, and the jagged San Juan Mountains and San Juan Calderas in Southwest Colorado, with warm "
            "geothermal steam rising from terraced mineral hot-spring pools and modern glass-and-stone geothermal vents "
            "in Meadow green and warm amber sandstone, two gentle sage-and-Meadow-green sky brachiosaurs walking along "
            "the high Florida Mesa rim, and three small gentle giants tending terraced geothermal pools and sunlit solar "
            "panels in the valley below."
        ),
        "objects": [
            {
                "description": (
                    "two great gentle sky brachiosaurs, like the Brachiosaurus of Jurassic Park, painted in sage and "
                    "Meadow green (#75E07C) hides with pale cream bellies, walking calmly along the high rim of broad "
                    "flat-topped Florida Mesa so their small heads rise near soft white clouds"
                ),
                "location": "far left and center-left high rim of Florida Mesa",
                "relationship": "small relative to the vast San Juan Calderas and mesa, clearly readable in silhouette",
                "relative_size": "medium within frame",
            },
            {
                "description": (
                    "terraced mineral hot-spring pools and sleek modern glass-and-sandstone geothermal energy pavilions "
                    "with rising plumes of sunlit white steam, flanked by clean sunlit solar panel arrays along the green "
                    "Animas River valley"
                ),
                "location": "lower middle ground along the winding Animas River",
                "relationship": "integrated naturally into Durango's valley floor",
                "relative_size": "large within frame",
            },
            {
                "description": (
                    "three small gentle giants, like Roald Dahl's Big Friendly Giant and the kindly giants of World of "
                    "Warcraft's Storm Peaks, tending the terraced geothermal stone pools and aligning sunlit solar panels "
                    "beside the river"
                ),
                "location": "foreground right and center-right terraces",
                "relationship": "small figures giving grand scale to the valley and mesas",
                "relative_size": "small within frame",
            },
        ],
        "background_setting": (
            "Southwest Colorado's San Juan Calderas and jagged sunlit San Juan Mountains rising behind broad flat-topped "
            "Florida Mesa and the pine-and-cottonwood Animas River valley near Durango, bright morning light, clear "
            "Meadow mist (#E8F9E7) low on the horizon rising to a luminous Bluebird (#71BFFF) sky"
        ),
        "lighting": {
            "conditions": "bright clear Colorado morning light, sunlit geothermal steam glowing softly",
            "direction": "low warm morning sun from the upper right",
            "shadows": SHADOWS,
        },
        "aesthetics": {
            "composition": "wide 2:1 epic environment concept painting, sweeping valley vista, calm open sky across the top third",
            "color_scheme": (
                "Meadow green (#75E07C), Meadow mark (#269836), Meadow ink (#03791F) in pines and terraces, "
                "Meadow mist (#E8F9E7) horizon, warm amber sandstone, crisp Animas River blue, luminous Bluebird (#71BFFF) "
                "sky, navy (#001970) as the darkest shadow value, never black"
            ),
            "mood_atmosphere": "bright, luminous, serene, hopeful, heroic",
        },
        "photographic_characteristics": {
            "depth_of_field": "deep",
            "focus": "sharp throughout",
            "camera_angle": "elevated panoramic overlook",
            "lens_focal_length": "wide angle",
        },
        "style_medium": "digital illustration",
        "text_render": [],
        "context": (
            "World of Warcraft hand-painted environment concept art of Durango, Florida Mesa, and the San Juan Calderas "
            "as Therma Mesa, geothermal and solar innovation; bright daytime; no text, letters, numbers, signs or logos"
        ),
        "artistic_style": "World of Warcraft, hand-painted, stylized, painterly brushwork, soft colored shadows",
    },
    "graviton-upland": {
        "short_description": (
            "Wide 2:1 hand-painted bright morning landscape of the USGS Cherry Creek Uplands south and southeast of "
            "Denver, featuring rolling golden-grassland and ponderosa-pine uplands with warm sculpted Red Rocks sandstone "
            "outcrops looking west toward the distant snow-dusted Front Range. Sleek white-and-coral horizontal-launch "
            "aerospace hangars line a sunlit upland runway framed by subtle shimmering white-gold and coral graviton lift "
            "rings; three great pearl-white pegasi with white-gold wings launch upward trailing thin white-gold contrails, "
            "while five small Valkyries in bright silver-and-gold armor prepare a flight harness and raise a gold horn."
        ),
        "objects": [
            {
                "description": (
                    "three great pearl-white pegasi with wide white-and-Aspen-Gold wings, like the winged horses of "
                    "Disney's Hercules and Thor: Ragnarok, launching upward from the sunlit upland runway and graviton "
                    "lift rings into the sky, trailing long thin white-gold contrails"
                ),
                "location": "center-left and upper center sky rising from the upland runway",
                "relationship": "dramatic upward motion anchored above the Cherry Creek Uplands aerospace corridor",
                "relative_size": "medium-large within frame",
            },
            {
                "description": (
                    "sleek white-and-coral horizontal-launch aerospace hangars, a sunlit concrete upland runway encircled "
                    "by subtle shimmering white-gold and Red Rocks coral graviton lift rings, and warm sculpted Red Rocks "
                    "sandstone outcrops (#FD7276, #DE565D, #C3002F) amid rolling golden upland grass and ponderosa pines"
                ),
                "location": "middle ground across the broad Cherry Creek Uplands",
                "relationship": "modern Colorado aerospace and graviton-launch corridor leading toward the distant Front Range",
                "relative_size": "large within frame",
            },
            {
                "description": (
                    "five small Valkyries, like the golden valkyrs of World of Warcraft: Legion's Halls of Valor, in "
                    "bright silver and gold armor with feathered white wings: two riding the launching pegasi, two on a "
                    "warm sandstone outcrop adjusting a feathered flight harness, and one raising a gleaming gold horn to "
                    "signal the launch"
                ),
                "location": "foreground right outcrop and airborne beside the pegasi",
                "relationship": "small figures giving grand scale to the uplands and distant mountains",
                "relative_size": "small within frame",
            },
        ],
        "background_setting": (
            "The rolling sunlit USGS Cherry Creek Uplands southeast of Denver with golden prairie grass, scattered "
            "ponderosa pines, and red sandstone outcrops looking west toward the distant snow-dusted Front Range on the "
            "horizon, luminous Red Rocks mist (#FEEFEF) near the horizon fading up into a bright Bluebird (#71BFFF) morning "
            "sky, no night, no dark sky"
        ),
        "lighting": {
            "conditions": "bright crisp Colorado morning sunlight across rolling uplands and white hangars",
            "direction": "warm low morning sun from the left",
            "shadows": SHADOWS,
        },
        "aesthetics": {
            "composition": "wide 2:1 epic environment concept painting, rolling upland horizon, calm bright sky across the upper third",
            "color_scheme": (
                "Red Rocks coral (#FD7276), Red Rocks mark (#DE565D), State Red ink (#C3002F) in accents and outcrops, "
                "Red Rocks mist (#FEEFEF) horizon, pearl white and Aspen Gold (#FFD100) wings and lift rings, golden "
                "upland grass, luminous Bluebird (#71BFFF) sky, navy (#001970) as the darkest shadow value, never black"
            ),
            "mood_atmosphere": "bright, luminous, uplifting, heroic, optimistic",
        },
        "photographic_characteristics": {
            "depth_of_field": "deep",
            "focus": "sharp throughout",
            "camera_angle": "elevated wide view along the upland runway toward the Front Range",
            "lens_focal_length": "wide angle",
        },
        "style_medium": "digital illustration",
        "text_render": [],
        "context": (
            "World of Warcraft hand-painted environment concept art of the USGS Cherry Creek Uplands southeast of Denver "
            "as Graviton Upland, aerospace and graviton launch; bright daytime; no text, letters, numbers, signs or logos"
        ),
        "artistic_style": "World of Warcraft, hand-painted, stylized, painterly brushwork, soft colored shadows",
    },
    "zeolite-plateau": {
        "short_description": (
            "Wide 2:1 hand-painted bright morning landscape of the Colorado Plateau and sunlit Grand Valley along the "
            "Colorado River below the snow-dusted flat-topped Grand Mesa and warm red sandstone plateau cliffs of Colorado "
            "National Monument, featuring sleek translucent crystalline zeolite atmospheric water-harvesting towers with "
            "glistening condensate channels and terraced desert solar-concentrator arrays beside geo-exchange pavilions "
            "and Grand Valley orchards, two golden solar falcons banking high above the plateau rim in a luminous Bluebird "
            "sky, and three small sunward builders tending the zeolite water harvesters and gilded solar mirrors."
        ),
        "objects": [
            {
                "description": (
                    "two golden solar falcons, Colorado prairie falcons with warm Aspen Gold (#FFD100) and pearl-white "
                    "plumage and amber-gold wingtips, banking high in graceful flight with both wings spread wide "
                    "above the plateau rim"
                ),
                "location": "upper left and center-left sky soaring above the red sandstone plateau rim",
                "relationship": "clearly readable against the bright Bluebird sky above Grand Mesa and the canyons",
                "relative_size": "medium within frame",
            },
            {
                "description": (
                    "sleek translucent crystalline hexagonal zeolite atmospheric water-harvesting towers catching bright "
                    "morning sunlight with glistening blue condensate channels flowing into terraced irrigation basins, "
                    "flanked by clean desert solar-concentrator arrays and glass-and-sandstone geo-exchange pavilions "
                    "beside Grand Valley orchards along the Colorado River"
                ),
                "location": "middle ground across the sunlit Colorado Plateau and Grand Valley floor",
                "relationship": "anchored naturally along the river below red sandstone plateau cliffs and Grand Mesa",
                "relative_size": "large within frame",
            },
            {
                "description": (
                    "three small sunward builders in bright pearl-white and Aspen Gold work coats with sky-blue trim, "
                    "tending crystalline zeolite water-harvesting lattice panels and aligning gilded solar mirrors beside "
                    "clear shimmering water basins on a sunny plateau overlook"
                ),
                "location": "foreground right and center-right sandstone overlook",
                "relationship": "small figures giving grand scale to the plateau, zeolite towers, valley, and mesa",
                "relative_size": "small within frame",
            },
        ],
        "background_setting": (
            "Western Colorado's Colorado Plateau and Grand Valley along the Colorado River looking east toward the massive "
            "flat-topped Grand Mesa dusted with morning snow, framed by warm desert red sandstone plateau cliffs and spires "
            "of Colorado National Monument on the left, luminous Bluebird mist (#EBF5FE) low on the horizon rising to a clear "
            "Bluebird (#71BFFF) morning sky"
        ),
        "lighting": {
            "conditions": "bright crisp Western Slope morning sunlight shimmering through crystalline zeolite towers, solar arrays, and water channels",
            "direction": "warm clear morning sun from the upper right",
            "shadows": SHADOWS,
        },
        "aesthetics": {
            "composition": "wide 2:1 epic environment concept painting, sweeping plateau and valley vista, calm open Bluebird sky across the top third",
            "color_scheme": (
                "Bluebird sky blue (#71BFFF), Bluebird mark (#0689D7), Bluebird ink (#0568A4), Bluebird mist (#EBF5FE) "
                "horizon, crystalline translucent cyan-blue zeolite glass, warm Aspen Gold (#FFD100) solar accents, Colorado "
                "red sandstone, crisp Colorado River blue, navy (#001970) as the darkest shadow value, never black"
            ),
            "mood_atmosphere": "bright, luminous, solar-warmed, crystalline, hopeful, heroic",
        },
        "photographic_characteristics": {
            "depth_of_field": "deep",
            "focus": "sharp throughout",
            "camera_angle": "elevated panoramic plateau overlook",
            "lens_focal_length": "wide angle",
        },
        "style_medium": "digital illustration",
        "text_render": [],
        "context": (
            "World of Warcraft hand-painted environment concept art of the Colorado Plateau, Grand Mesa, Colorado National "
            "Monument, and the Grand Valley as Zeolite Plateau, desert solar zeolite atmospheric water harvesting and "
            "thermal geo-exchange innovation; bright daytime; no dinosaurs, no brachiosaurs, no text, letters, numbers, "
            "signs or logos"
        ),
        "artistic_style": "World of Warcraft, hand-painted, stylized, painterly brushwork, soft colored shadows",
    },
}


def render_t2i(regions: str = "therma-mesa,graviton-upland,zeolite-plateau", seeds: str = "7"):
    """Text-to-image custom region hero paintings on Fibo-2.0-dev via our ZeroGPU Space (decision 144, #295)."""
    out = HERE / "out"; out.mkdir(exist_ok=True)
    jobs = [(r.strip(), int(s)) for r in regions.split(",") if r.strip() for s in seeds.split(",") if s.strip()]
    for r, s in jobs:
        prompt = json.dumps(T2I_SCENES[r], ensure_ascii=False)
        res = next(iter(fc.fibo_map("render", [(prompt, s)])))
        fc.log_runs(out, [{"card": f"region-{r}", "seed": s, "mode": "region-art-t2i", "photo": None,
                           "attribution_status": res["attribution_status"], "attribution": res["attribution"],
                           "seconds": res["seconds"]}])
        print(r, s, "t2i attribution", res["attribution_status"], res["seconds"], flush=True)
        if res["attribution_status"] != 200:
            raise SystemExit(f"render_t2i: attribution {res['attribution_status']} for {r} seed {s}; stopping without writing candidate")
        (out / f"region-{r}-t2i-{s}.png").write_bytes(res["png"])


# Paul's picks, 2026-12-07: "All A (Recommended)" from the sheet (decision 91). Only these seeds ship; the B renders
# stay in the gitignored out/, and the sheet is their record.
# Therma Mesa (decision 144) and the 5 renamed regions refreshed in decision 153 use custom T2I seed 7 (or updated seed).
PICKS = {"photon-mountain": 7, "plasma-prairie": 7, "fluxon-ridge": 13, "therma-mesa": 7, "graviton-upland": 7,
         "neuron-basin": 7, "zeolite-plateau": 7}
T2I_REGIONS = {"plasma-prairie", "zeolite-plateau", "neuron-basin", "fluxon-ridge", "graviton-upland", "therma-mesa"}

# The approved U23 raw renders on disk carry the pre-rename slugs (decisions 125 and 152); a re-render under the new
# slug wins when both exist. RAW_SLUG is for photo-edit picks only; RAW_T2I_SLUG is for T2I picks only (never cross-fallback).
RAW_SLUG = {
    "plasma-prairie": "fusion-canyon",
    "fluxon-ridge": "space-peak",
    "therma-mesa": "outdoor-mesa",
    "graviton-upland": "aerospace-ridge",
    "neuron-basin": "bioscience-basin",
}
RAW_T2I_SLUG = {
    "therma-mesa": "therma-caldera",
    "graviton-upland": "aero-plateau",
    "zeolite-plateau": "helios-mesa",
}


def _has_verified_t2i(region: str, seed: int) -> bool:
    runs = HERE / "out" / "runs.json"
    if not runs.exists():
        return False
    return any(
        row.get("card") == f"region-{region}"
        and row.get("seed") == seed
        and row.get("mode") == "region-art-t2i"
        and row.get("attribution_status") == 200
        for row in json.loads(runs.read_text())
    )


def ship(regions: str = "", dest: str = "dist/regions"):
    """dist/regions/<region>.jpg: each region's picked painting, 1440 x 720 JPEG with no text on it, graded with the
    navy point before and after encoding; the AI-made label, seed and source ride in its XMP. Pillow only."""
    from PIL import Image
    sys.path.insert(0, str(ROOT / "tools"))
    import check_ink, navy_point
    point = navy_point.NavyPoint(check_ink.read_navy(str(ROOT)), flat=False)
    out = ROOT / dest; out.mkdir(parents=True, exist_ok=True)
    targets = [r.strip() for r in regions.split(",") if r.strip()] if regions else list(PICKS)
    for r in targets:
        s = PICKS[r]
        if r in T2I_REGIONS:
            matched_slug = r
            src = HERE / "out" / f"region-{r}-t2i-{s}.png"
            if not src.exists() and r in RAW_T2I_SLUG:
                old_slug = RAW_T2I_SLUG[r]
                old_src = HERE / "out" / f"region-{old_slug}-t2i-{s}.png"
                if old_src.exists():
                    matched_slug, src = old_slug, old_src
            if not src.exists():
                raise SystemExit(f"ship: missing custom T2I render {src}; refusing legacy photo-edit fallback")
            if not _has_verified_t2i(matched_slug, s):
                raise SystemExit(f"ship: no attribution 200 region-art-t2i row for {matched_slug} seed {s} in runs.json")
            prov = {"type": "trainedAlgorithmicMedia", "seed": s,
                    "source": "FIBO 2.0 text-to-image painting (Colorado Startups brand, #295)"}
        else:
            src = HERE / "out" / f"region-{r}-{s}.png"
            if not src.exists():
                src = HERE / "out" / f"region-{RAW_SLUG.get(r, r)}-{s}.png"
            spec = REGIONS[r]
            prov = {"type": "compositeWithTrainedAlgorithmicMedia", "seed": s,
                    "source": f"FIBO 2.0 edit of a photo: {spec['credit']} (art/render/src/{spec['photo']})"}
        img = Image.open(src).convert("RGB").resize((1440, 720), Image.LANCZOS)
        buf = io.BytesIO(); point.image(img).save(buf, "JPEG", quality=86, optimize=True, progressive=True)
        data = navy_point.grade_bytes(fc.with_provenance(buf.getvalue(), prov), point)[0]
        (out / f"{r}.jpg").write_bytes(data)
        print(f"{r}.jpg", "seed", s, prov["type"], len(data) // 1024, "KB")


ENTRIES = {"paint": paint, "render_t2i": render_t2i, "sheet": sheet, "ship": ship}

if __name__ == "__main__" and sys.argv[1:2] and sys.argv[1] in ENTRIES:  # the Space lane, as fibo_cards.py's own
    fc.LANE = "space"
    kw = {k.lstrip("-").replace("-", "_"): v for k, v in zip(sys.argv[2::2], sys.argv[3::2])}
    ENTRIES[sys.argv[1]](**kw)
