"""art/render/team_scenes.py: 6 original sunlit startup-comedy tableaux starring the 10 Hero Agents.

Each tableau is a FIBO 2.0 text-to-image render (briaai/Fibo-2.0-dev) on Lane 1
(paul-co-startups/brand-fibo ZeroGPU Space, $0 billed), graded through tools/navy_point.py
and shipped to dist/scenes/scene-<slug>.jpg (1200 x 800, JPEG quality 92 settled) with
IPTC XMP AI-made provenance (decision 46, decision 148).

Prompt hygiene (decision 29): plain descriptive language only, zero copyrighted TV show,
franchise, actor, or outside character names. Daytime / sunrise lighting only; navy #001970
is the darkest value (art/direction/12-light-and-color.md).

Reserve calls first: python3 tools/fibo_budget.py reserve N
R is: uv run --no-project --with modal==1.6.3 --with gradio_client==2.7.2 --with pillow python3
  R art/render/team_scenes.py render --scenes incubator-standup,demo-day-pitch,whiteboard-algorithm,pearl-street-vc-room,garage-server-crunch --seed 7
  R art/render/team_scenes.py render --scenes incubator-couch-group --seed 13
  R art/render/team_scenes.py clean_couch
  R art/render/team_scenes.py ship
"""
import io, json, pathlib, sys

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import fibo_cards as fc  # noqa: E402

RENDER_SIZE = (1440, 960)  # 3:2
SHIP_SIZE = (1200, 800)    # 3:2
SHADOWS = "soft colored shadows in Columbine violet and Bluebird sky blue, the deepest tones in navy (#001970), never black"
STYLE_MEDIUM = "digital illustration"
ARTISTIC_STYLE = (
    "bright sunlit stylized fantasy digital painting, warm painterly brushwork, expressive comedic poses, "
    "clean readable silhouettes, rich textures, daylight color harmony"
)

# Canonical plain-language visual descriptions of all 10 Hero Agents matching their avatars.
CAST = {
    "assistwen": (
        "Assistwen, a composed steward woman with neat swept-back chestnut hair, wearing a crisp white-and-gold "
        "collared tunic beneath a royal-blue embroidered cape, holding a golden armillary sphere and a neatly tied "
        "parchment scroll with a red wax seal"
    ),
    "calendriel": (
        "Calendriel, a starlight elf woman with pointed ears and long wavy dark-brown hair adorned with tiny gold "
        "stars and a slender gold circlet, wearing a royal-blue gold-trimmed tunic with a red gemstone clasp, "
        "holding a gleaming golden astrolabe"
    ),
    "gameia": (
        "Gameia, a warm-smiling world-builder woman with twin dark-brown braids tucked under a fresh green laurel "
        "crown, wearing a royal-blue gold-trimmed tunic with an emerald brooch, floating a glowing golden geometric "
        "polyhedron prism in her palm"
    ),
    "guildalf": (
        "Guildalf, a kindly mountain wizard with a trimmed silver-grey beard, wearing a pointed slate-grey felt "
        "wizard hat with a braided leather band and a weathered cloak over royal-blue robes, holding a carved wooden "
        "staff topped with a glowing brass lantern"
    ),
    "leaderbeard": (
        "Leaderbeard, a jovial broad-shouldered dwarf blacksmith with a thick braided auburn-red beard streaked with "
        "silver and secured with gold rings, wearing royal-blue and polished gold shoulder armor, holding a golden "
        "laurel trophy shield"
    ),
    "legallas": (
        "Legallas, a tall keen-eyed elf ranger with long straight platinum-blond hair and pointed ears, wearing "
        "crimson-and-gold ranger armor under a sage-green cloak fastened with a silver leaf clasp, carrying a pale "
        "wood recurved longbow and arrow quiver"
    ),
    "linken": (
        "Linken, a nimble young blond elf scout with pointed ears, wearing a cobalt-blue pointed adventure cap, "
        "stitched cobalt-blue tunic with cream trim, dark-brown leather crossbody straps, ornate crimson belt, and "
        "brown-and-red leather gauntlets, holding a small cobalt-blue ocarina"
    ),
    "perkules": (
        "Perkules, a grinning bearded champion with tousled dark-brown hair, wearing a brown cloak with a golden "
        "sunburst clasp over a white-and-navy tunic and steel-blue shoulder plate, holding a large ornate golden "
        "vault key and a gleaming stack of gold coins"
    ),
    "resourzeus": (
        "Resourzeus, a commanding silver-haired sage with a full white beard, wearing ornate royal-blue and gold "
        "shoulder armor with a golden compass medallion, holding a tall golden staff crowned by a glowing lightning-bolt "
        "sun ring"
    ),
    "webseidon": (
        "Webseidon, a sea-weathered silver-haired harbor warden with a neat beard, wearing gleaming gold-and-white "
        "armor with compass-rose shoulder plates and royal-blue trim, wielding an ornate golden trident with glowing "
        "sky-blue crystal prongs"
    ),
}

SCENES = {
    "incubator-standup": {
        "cast": ["guildalf", "gameia", "webseidon", "resourzeus"],
        "short_description": (
            "Wide 3:2 sunlit comedy illustration inside a cozy Colorado foothills craftsman house living room used as a "
            "startup incubator, with bright morning light and the red sandstone Flatirons visible through tall sunlit "
            "windows. Four distinct fantasy teammates gather around a chaotic wall of colorful sticky notes and yarn "
            "connecting blank geometric diagrams during a morning standup meeting."
        ),
        "objects": [
            {
                "description": CAST["guildalf"] + ", patiently checking a round brass pocket watch while gently tapping his glowing lantern staff to keep the standup meeting brief",
                "location": "left center standing beside a sunlit wooden table",
                "relationship": "trying calmly to steer an energetic team meeting",
                "relative_size": "medium-large within frame",
            },
            {
                "description": CAST["gameia"] + ", leaning forward excitedly over a low coffee table covered in mugs and sketchbooks while floating her glowing golden geometric prism higher",
                "location": "center kneeling slightly beside the coffee table",
                "relationship": "enthusiastically pitching a playable 3D demo idea",
                "relative_size": "medium-large within frame",
            },
            {
                "description": CAST["webseidon"] + ", comically lifting a tangled rainbow nest of ethernet and power cables off the floor with the crystal prongs of his trident",
                "location": "right center near a cluttered desk with laptops",
                "relationship": "exasperatedly untangling office cables",
                "relative_size": "medium-large within frame",
            },
            {
                "description": CAST["resourzeus"] + ", gesturing dramatically with his glowing lightning staff toward a teetering tall stack of colorful binder notebooks and rolled paper maps",
                "location": "far left beside a corkboard packed with blank colorful sticky notes and red yarn lines",
                "relationship": "energetically defending the team playbook tower",
                "relative_size": "medium-large within frame",
            },
        ],
        "background_setting": (
            "Sunlit Colorado foothills craftsman house interior with warm honey-pine beams, hardwood floor, bright "
            "windows looking out at the red sandstone Flatirons and green ponderosa pines under a crisp Bluebird "
            "(#71BFFF) morning sky, colorful sticky notes on a corkboard with zero legible text"
        ),
        "lighting": {
            "conditions": "bright cheerful Colorado morning sunlight pouring through tall windows",
            "direction": "warm sunbeams entering from the left windows",
            "shadows": SHADOWS,
        },
        "aesthetics": {
            "composition": "wide 3:2 ensemble tableau, clear spacing so all four teammates and their props read cleanly",
            "color_scheme": "warm honey wood, Aspen Gold (#FFD100), royal blue, Bluebird sky blue (#71BFFF), Red Rocks sandstone (#FD7276), soft Columbine violet (#B296FF) and navy (#001970) shadows",
            "mood_atmosphere": "funny, energetic, warm, collaborative, bright daylight",
        },
        "photographic_characteristics": {
            "depth_of_field": "deep",
            "focus": "sharp throughout",
            "camera_angle": "eye-level wide shot",
            "lens_focal_length": "35mm wide",
        },
        "style_medium": STYLE_MEDIUM,
        "text_render": [],
        "context": "Original sunlit startup-comedy team illustration set in Colorado. Zero text, letters, numbers, logos, signs, or watermarks anywhere.",
        "artistic_style": ARTISTIC_STYLE,
    },
    "demo-day-pitch": {
        "cast": ["linken", "perkules"],
        "short_description": (
            "Wide 3:2 sunlit comedy illustration inside a bright modern Colorado timber-and-sandstone conference "
            "auditorium during demo day. Onstage on the left, a nimble blond elf scout holds up a cobalt ocarina like a "
            "slide clicker and looks comically startled as the huge bright presentation screen behind him shows a "
            "whimsical tilted paper-rocket sketch and a spinning circle loading graphic with no text. In the sunlit "
            "side wing on the right, a grinning bearded champion peeks around a blue curtain holding a golden vault key, "
            "coins, and glancing nervously at a large golden sand hourglass."
        ),
        "objects": [
            {
                "description": CAST["linken"] + ", mid-stride on a sunlit wooden stage holding his cobalt ocarina forward like a remote clicker, eyebrows raised in wide-eyed comedic surprise",
                "location": "center-left foreground of the bright wooden stage",
                "relationship": "reacting to an unexpected live demo glitch on the screen behind him",
                "relative_size": "large within frame",
            },
            {
                "description": "a giant crisp pale-blue-and-white projection screen showing only a funny hand-drawn cartoon rocket tilted sideways, a small puff of cloud, and a blue spinning loading ring with zero text or numbers",
                "location": "upper center-left behind the stage",
                "relationship": "source of the comedic demo day moment",
                "relative_size": "very large within frame",
            },
            {
                "description": CAST["perkules"] + ", leaning playfully from behind a royal-blue velvet stage curtain, clutching his golden vault key and coin stack while pointing worriedly at a tall brass-and-glass sand hourglass running low",
                "location": "right side backstage wing",
                "relationship": "keeping an anxious eye on startup runway timing",
                "relative_size": "medium-large within frame",
            },
        ],
        "background_setting": (
            "Bright sunlit modern Colorado auditorium with massive angled timber rafters, pale sandstone walls, tall "
            "skylights showing blue morning sky, soft silhouettes of smiling audience members seated in warm daylight "
            "in the lower foreground"
        ),
        "lighting": {
            "conditions": "bright daylight streaming through soaring auditorium skylights plus warm golden stage lights",
            "direction": "overhead sunlit skylights and warm side bounce from the right",
            "shadows": SHADOWS,
        },
        "aesthetics": {
            "composition": "wide 3:2 split comedy staging with the startled presenter on stage and the nervous champion peeking from the wing",
            "color_scheme": "cobalt blue, cream, Aspen Gold (#FFD100), warm sandstone and honey timber, Bluebird sky (#71BFFF), crimson belt accents, navy (#001970) deepest tones",
            "mood_atmosphere": "playful, funny, charming, bright, hopeful",
        },
        "photographic_characteristics": {
            "depth_of_field": "medium-deep",
            "focus": "sharp on both characters and the tilted rocket graphic",
            "camera_angle": "slightly low wide theater angle",
            "lens_focal_length": "35mm",
        },
        "style_medium": STYLE_MEDIUM,
        "text_render": [],
        "context": "Original sunlit startup-comedy demo day illustration. Zero text, letters, numbers, logos, signage, or watermarks anywhere.",
        "artistic_style": ARTISTIC_STYLE,
    },
    "whiteboard-algorithm": {
        "cast": ["resourzeus", "leaderbeard", "legallas"],
        "short_description": (
            "Wide 3:2 sunlit comedy illustration inside a bright glass-walled Colorado co-working studio overlooking "
            "golden autumn aspen trees and blue mountain peaks. Three teammates stand before a massive floor-to-ceiling "
            "clear glass whiteboard covered in wildly elaborate looping geometric flowcharts, spiral arrows, pie wedges, "
            "and constellation diagrams drawn in blue, gold, and red markers with zero readable words or letters."
        ),
        "objects": [
            {
                "description": CAST["resourzeus"] + ", leaning enthusiastically into the glass whiteboard and tapping the center of a wildly tangled spiral arrow loop with his glowing lightning staff",
                "location": "left center gesturing at the giant diagram",
                "relationship": "passionately defending an absurdly over-engineered flowchart",
                "relative_size": "medium-large within frame",
            },
            {
                "description": CAST["leaderbeard"] + ", laughing warmly and hoisting his gleaming golden laurel trophy shield in one hand and a thick blue marker in the other, pointing toward a simple straight upward arrow drawn at the corner",
                "location": "center standing squarely in front of the whiteboard",
                "relationship": "cheerfully arguing for keeping the metric simple",
                "relative_size": "medium-large within frame",
            },
            {
                "description": CAST["legallas"] + ", arms crossed and one eyebrow skeptically raised while holding a crimson dry-erase marker beside a tiny neatly drawn checklist box with red circles",
                "location": "right side leaning slightly beside the frame of the glass wall",
                "relationship": "politely questioning the math and fine print",
                "relative_size": "medium-large within frame",
            },
        ],
        "background_setting": (
            "Sunlit modern Boulder co-working studio with white walls, light oak tables, potted green plants, and huge "
            "exterior glass windows revealing bright golden aspen trees, green pines, and distant snow-dusted Colorado "
            "peaks under a vivid Bluebird (#71BFFF) daytime sky"
        ),
        "lighting": {
            "conditions": "crisp bright afternoon Colorado sunlight reflecting softly off the glass whiteboard",
            "direction": "bright sunlit glow coming from the panoramic windows behind and left",
            "shadows": SHADOWS,
        },
        "aesthetics": {
            "composition": "wide 3:2 three-character comedy debate across the sweeping glass whiteboard",
            "color_scheme": "crisp white, Aspen Gold (#FFD100) aspens, Bluebird sky (#71BFFF), royal blue armor, crimson and sage accents, Columbine violet (#B296FF) and navy (#001970) shadows",
            "mood_atmosphere": "witty, lively, clever, sunlit, joyful",
        },
        "photographic_characteristics": {
            "depth_of_field": "deep",
            "focus": "sharp on all three characters and abstract flowchart shapes",
            "camera_angle": "eye-level medium-wide shot",
            "lens_focal_length": "35mm",
        },
        "style_medium": STYLE_MEDIUM,
        "text_render": [],
        "context": "Original sunlit startup-comedy whiteboard debate illustration. Diagrams are purely abstract shapes and arrows with zero text, letters, numbers, or formulas.",
        "artistic_style": ARTISTIC_STYLE,
    },
    "pearl-street-vc-room": {
        "cast": ["assistwen", "legallas", "perkules"],
        "short_description": (
            "Wide 3:2 sunlit comedy illustration inside a bright sandstone-and-glass Colorado boardroom overlooking a "
            "sunny brick pedestrian promenade and the Flatirons under a blue sky. A comically endless rolled-out "
            "parchment term-sheet scroll stretches across the entire length of a polished oak conference table and spills "
            "off the far end onto the sunlit floor, covered in vivid red-ink squiggle markup lines and round red wax "
            "seals with zero readable text."
        ),
        "objects": [
            {
                "description": CAST["assistwen"] + ", sitting calmly at the left side of the table placing neat color-coded sticky tabs along the giant scroll while cradling her golden armillary sphere",
                "location": "left center seated at the polished oak table",
                "relationship": "calmly imposing order on an absurdly long contract",
                "relative_size": "medium-large within frame",
            },
            {
                "description": CAST["legallas"] + ", leaning intently over the middle of the scroll holding a bright red feather quill and inspecting a tiny margin with sharp skeptical focus",
                "location": "center standing behind the conference table",
                "relationship": "meticulously redlining every footnote",
                "relative_size": "medium-large within frame",
            },
            {
                "description": CAST["perkules"] + ", smiling broadly at the right end of the table while playfully balancing a gleaming stack of gold coins beside a massive golden vault key on top of the curling paper scroll to keep it from rolling up",
                "location": "right center seated beside the scroll spill",
                "relationship": "using his gold coins as a paperweight and guarding the budget",
                "relative_size": "medium-large within frame",
            },
        ],
        "background_setting": (
            "Bright sunlit red-sandstone and timber boardroom along a sunny Colorado downtown street with sunlit glass "
            "walls framing red brick rooftops, leafy green trees, and the sunlit Flatirons beneath a luminous Bluebird "
            "(#71BFFF) daytime sky"
        ),
        "lighting": {
            "conditions": "bright clear Colorado midday sun streaming through floor-to-ceiling windows",
            "direction": "warm daylight entering from the back-left windows",
            "shadows": SHADOWS,
        },
        "aesthetics": {
            "composition": "wide 3:2 diagonal table shot emphasizing the absurdly long parchment scroll connecting all three teammates",
            "color_scheme": "warm parchment cream, vivid Red Rocks crimson (#C3002F) redlines and wax seals, honey oak, royal blue, Aspen Gold (#FFD100), Bluebird sky (#71BFFF), navy (#001970) shadows",
            "mood_atmosphere": "smart, wry, funny, polished, sunlit",
        },
        "photographic_characteristics": {
            "depth_of_field": "deep",
            "focus": "sharp across characters, scroll, redlines, and wax seals",
            "camera_angle": "slightly elevated wide three-quarter angle down the table",
            "lens_focal_length": "35mm",
        },
        "style_medium": STYLE_MEDIUM,
        "text_render": [],
        "context": "Original sunlit startup-comedy boardroom illustration. The scroll shows only abstract horizontal ink lines, red markup squiggles, and wax seals with zero legible words, letters, or numbers.",
        "artistic_style": ARTISTIC_STYLE,
    },
    "garage-server-crunch": {
        "cast": ["webseidon", "gameia", "calendriel"],
        "short_description": (
            "Wide 3:2 sunlit comedy illustration inside a cozy Colorado mountain timber garage workshop right at bright "
            "sunrise after an all-night launch sprint. The wide wooden garage door is rolled open to glowing golden-pink "
            "morning light and sunlit pine trees outside. Sleek open-frame edge server racks glow soft Hanging Lake teal "
            "and Bluebird sky blue beside neatly coiled blue cables and a funny row of empty ceramic coffee mugs."
        ),
        "objects": [
            {
                "description": CAST["webseidon"] + ", crouched confidently beside an open-frame edge server rack gently nudging a glowing sky-blue crystal module into place with the tip of his ornate trident",
                "location": "left center next to the glowing teal-and-blue server rack",
                "relationship": "heroically stabilizing edge uptime at sunrise",
                "relative_size": "medium-large within frame",
            },
            {
                "description": CAST["gameia"] + ", sitting happily on a wooden workbench stool next to a row of cheerful coffee mugs, holding an open silver laptop projecting a tiny floating glowing golden mountain terrain hologram",
                "location": "center behind a sunlit workbench",
                "relationship": "excitedly playtesting the freshly deployed interactive demo",
                "relative_size": "medium-large within frame",
            },
            {
                "description": CAST["calendriel"] + ", smiling wryly near the open sunlit garage doorway while raising her golden astrolabe toward the bright rising morning sun as if gently announcing that sunrise has arrived",
                "location": "right center framed by the bright open garage door",
                "relationship": "playfully reminding her teammates that the all-nighter turned into morning",
                "relative_size": "medium-large within frame",
            },
        ],
        "background_setting": (
            "Bright Colorado mountain timber garage workshop with sunlit workbenches, tidy pegboards, neatly coiled teal "
            "and blue ethernet cables, potted alpine herbs on a sill, and a wide rolled-up garage door opening directly "
            "to luminous Alpenglow (#FF9B5A) and Aspen Gold (#FFD100) sunrise light over pine ridges and a bright "
            "Bluebird (#71BFFF) morning sky"
        ),
        "lighting": {
            "conditions": "bright luminous golden-pink Colorado sunrise flooding the entire garage interior, clearly morning daylight with no dark corners",
            "direction": "strong warm sunrise light pouring inward from the open doorway on the right",
            "shadows": SHADOWS,
        },
        "aesthetics": {
            "composition": "wide 3:2 bright workshop vista balancing glowing sky-blue server racks on the left with the golden sunrise doorway on the right",
            "color_scheme": "Hanging Lake teal (#14DFE0), Bluebird sky blue (#71BFFF), Alpenglow peach-orange (#FF9B5A), Aspen Gold (#FFD100), warm pine timber, navy (#001970) deepest tones",
            "mood_atmosphere": "triumphant, cozy, funny, crisp sunrise optimism",
        },
        "photographic_characteristics": {
            "depth_of_field": "deep",
            "focus": "sharp throughout",
            "camera_angle": "eye-level wide interior shot",
            "lens_focal_length": "35mm",
        },
        "style_medium": STYLE_MEDIUM,
        "text_render": [],
        "context": "Original bright sunrise startup-comedy garage illustration. Zero night darkness, zero black shadows, zero text, letters, numbers, logos, or watermarks.",
        "artistic_style": ARTISTIC_STYLE,
    },
    "incubator-couch-group": {
        "cast": [
            "assistwen",
            "calendriel",
            "gameia",
            "guildalf",
            "leaderbeard",
            "legallas",
            "linken",
            "perkules",
            "resourzeus",
            "webseidon",
        ],
        "short_description": (
            "Wide 3:2 vibrant hand-painted fantasy cartoon illustration (NOT a photograph, crisp stylized comic-book "
            "linework and painterly shading matching a sunlit animated movie) inside a bright Colorado startup-house "
            "living room overlooking snow-capped Rocky Mountain peaks beneath a clear Bluebird sky. EXACTLY ten "
            "distinct fantasy teammates squeeze happily onto and behind one cozy blue fabric sofa: five standing "
            "side by side in the back row and five seated shoulder-to-shoulder on the sofa cushions in the front row, "
            "with every seated character showing full seated legs and boots resting on a woven rug."
        ),
        "objects": [
            {
                "description": CAST["resourzeus"] + ", waving his glowing lightning staff, smiling brightly (1 of 5 in back row)",
                "location": "back row far left, standing behind the sofa",
                "relationship": "part of the 5-person back row",
                "relative_size": "medium within frame",
            },
            {
                "description": CAST["guildalf"] + ", tipping his pointed slate wizard hat slightly while raising his glowing lantern staff (2 of 5 in back row)",
                "location": "back row left-center, standing behind the sofa",
                "relationship": "part of the 5-person back row",
                "relative_size": "medium within frame",
            },
            {
                "description": CAST["webseidon"] + ", holding his sky-blue crystal trident upright and raising a ceramic coffee mug (3 of 5 in back row)",
                "location": "back row center, standing behind the sofa",
                "relationship": "part of the 5-person back row",
                "relative_size": "medium within frame",
            },
            {
                "description": CAST["legallas"] + ", calmly smiling with his recurved pale longbow strapped across his back and holding a coffee mug (4 of 5 in back row)",
                "location": "back row right-center, standing behind the sofa",
                "relationship": "part of the 5-person back row",
                "relative_size": "medium within frame",
            },
            {
                "description": CAST["perkules"] + ", flashing a big grin while holding up his ornate golden vault key and gold coins (5 of 5 in back row)",
                "location": "back row far right, standing behind the sofa",
                "relationship": "part of the 5-person back row",
                "relative_size": "medium within frame",
            },
            {
                "description": CAST["linken"] + ", seated energetically on the far left end of the sofa with his legs in brown boots crossed happily, holding his cobalt ocarina (1 of 5 seated in front row)",
                "location": "front row far left, seated on the blue sofa cushion",
                "relationship": "part of the 5-person front row",
                "relative_size": "medium within frame",
            },
            {
                "description": CAST["calendriel"] + ", seated with an open silver laptop on her knees and holding her golden astrolabe, feet in blue boots on the rug (2 of 5 seated in front row)",
                "location": "front row left-center, seated on the blue sofa",
                "relationship": "part of the 5-person front row",
                "relative_size": "medium within frame",
            },
            {
                "description": CAST["leaderbeard"] + ", laughing heartily in the center with his braided red beard, golden laurel trophy shield resting beside his knee, stout boots on the rug (3 of 5 seated in front row)",
                "location": "front row center, seated on the blue sofa",
                "relationship": "part of the 5-person front row",
                "relative_size": "medium within frame",
            },
            {
                "description": CAST["gameia"] + ", grinning warmly with her twin braids, laurel crown, silver laptop on her lap, and glowing golden geometric prism floating above her palm (4 of 5 seated in front row)",
                "location": "front row right-center, seated on the blue sofa",
                "relationship": "part of the 5-person front row",
                "relative_size": "medium within frame",
            },
            {
                "description": CAST["assistwen"] + ", seated neatly on the far right end of the sofa holding a red wax-sealed parchment scroll and her golden armillary sphere, blue cape draped over the armrest (5 of 5 seated in front row)",
                "location": "front row far right, seated on the blue sofa",
                "relationship": "part of the 5-person front row",
                "relative_size": "medium within frame",
            },
        ],
        "background_setting": (
            "Bright airy sunlit Colorado startup-house living room with light oak floor, woven rug, potted green plants, "
            "and panoramic windows framing snow-capped Colorado peaks, golden autumn aspens, and a clear luminous "
            "Bluebird (#71BFFF) morning sky"
        ),
        "lighting": {
            "conditions": "bright even golden Colorado morning daylight filling the living room",
            "direction": "soft warm sunlight from the panoramic windows behind and front-left bounce",
            "shadows": SHADOWS,
        },
        "aesthetics": {
            "composition": "wide 3:2 symmetrical hand-painted group portrait: EXACTLY 5 characters standing behind the sofa and EXACTLY 5 characters seated on the sofa, 10 characters total, zero extra people, full legs and boots visible in front of the sofa",
            "color_scheme": "royal blue sofa and tunics, Aspen Gold (#FFD100), warm honey wood, Bluebird sky (#71BFFF), crisp cream, crimson and emerald accents, navy (#001970) deepest shadows",
            "mood_atmosphere": "joyful, hilarious, cozy, heroic, welcoming, bright daylight",
        },
        "photographic_characteristics": {
            "depth_of_field": "deep",
            "focus": "sharp stylized illustration lines across all ten characters and props",
            "camera_angle": "eye-level straight-on wide illustration shot showing floor and woven rug",
            "lens_focal_length": "28mm wide",
        },
        "style_medium": "hand-painted digital fantasy illustration, ink outlines, cel-and-painterly shading",
        "text_render": [],
        "context": "Original sunlit stylized 2D digital painting of EXACTLY ten fantasy teammates (five behind, five seated in front) on one cozy sofa. Not a photograph. Zero extra people, zero text, letters, numbers, logos, signs, or watermarks.",
        "artistic_style": "stylized 2D hand-painted fantasy illustration with crisp clean ink outlines, expressive cartoon faces, warm painterly brushwork, matching an animated adventure film",
    },
}

DEFAULT_PICKS = {
    "incubator-standup": ("scene-incubator-standup-7.png", "team-scene-t2i", 7),
    "demo-day-pitch": ("scene-demo-day-pitch-7.png", "team-scene-t2i", 7),
    "whiteboard-algorithm": ("scene-whiteboard-algorithm-7.png", "team-scene-t2i", 7),
    "pearl-street-vc-room": ("scene-pearl-street-vc-room-7.png", "team-scene-t2i", 7),
    "garage-server-crunch": ("scene-garage-server-crunch-7.png", "team-scene-t2i", 7),
    "incubator-couch-group": ("scene-incubator-couch-group-13-clean.png", "team-scene-t2i", 13),
}

# Tight mask around the extra 11th figure standing between Guildalf (x<=540) and Webseidon's
# trident (x>=696), contouring cleanly over Leaderbeard's head and shoulders (y<=412 center).
# Exact zoom-grid contour around the extra 11th figure, preserving Guildalf's cape (left),
# Webseidon's trident (right), and Leaderbeard's full hair/head/brow (bottom-right).
COUCH_CLEAN_MASK_POLY = [
    (565, 198),
    (684, 198),
    (696, 275),
    (706, 290),
    (711, 355),
    (702, 385),
    (686, 396),
    (660, 396),
    (645, 420),
    (636, 442),
    (632, 476),
    (548, 476),
    (536, 415),
    (526, 355),
    (522, 315),
    (540, 275),
]


def clean_couch():
    """Deterministic same-painting Pillow window patch removing the extra 11th figure in seed 13."""
    import math
    from PIL import Image, ImageDraw, ImageFilter

    out = HERE / "out"
    src_path = out / "scene-incubator-couch-group-13.png"
    if not src_path.exists():
        raise SystemExit(f"clean_couch: missing {src_path}")

    img = Image.open(src_path).convert("RGB")
    w, h = img.size

    def crossfade_h(left: Image.Image, right: Image.Image, overlap: int) -> Image.Image:
        out_w = left.width + right.width - overlap
        canvas = Image.new("RGB", (out_w, left.height))
        canvas.paste(left, (0, 0))
        mask = Image.new("L", right.size, 255)
        md = ImageDraw.Draw(mask)
        for x in range(overlap):
            t = 0.5 * (1 - math.cos(math.pi * x / max(1, overlap - 1)))
            md.line([(x, 0), (x, right.height)], fill=round(255 * t))
        canvas.paste(right, (left.width - overlap, 0), mask)
        return canvas

    # Pure scenery-only strip from far-right window interior (x=1362..1406, strictly inside frame edge).
    r_strip = img.crop((1362, 175, 1406, 410))  # 44 x 235
    r_flip = r_strip.transpose(Image.FLIP_LEFT_RIGHT)
    pano = crossfade_h(r_strip, r_flip, 16)
    for k in range(5):
        pano = crossfade_h(pano, r_strip if k % 2 == 0 else r_flip, 16)
    pano = pano.crop((0, 0, 212, 235))

    # Seamless 216px-wide sunlit golden aspen + pine forest for lower half (y=295..480)
    t_strip = img.crop((1362, 300, 1406, 425)).resize((72, 195), Image.LANCZOS)
    t_flip = t_strip.transpose(Image.FLIP_LEFT_RIGHT)
    forest = crossfade_h(t_strip, t_flip, 20)
    for k in range(3):
        forest = crossfade_h(forest, t_strip if k % 2 == 0 else t_flip, 20)
    forest = forest.crop((0, 0, 216, 195))

    patch = img.copy()
    # Blend panorama over y=185..420 with soft vertical top edge
    pano_m = Image.new("L", pano.size, 255)
    for y in range(28):
        ImageDraw.Draw(pano_m).line([(0, y), (pano.width, y)], fill=round(255 * y / 28))
    patch.paste(pano, (515, 185), pano_m)

    # Blend golden aspen/pine treeline across y=292..487 with soft vertical top edge
    forest_m = Image.new("L", forest.size, 255)
    for y in range(36):
        ImageDraw.Draw(forest_m).line([(0, y), (forest.width, y)], fill=round(255 * y / 36))
    patch.paste(forest, (512, 292), forest_m)

    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).polygon(COUCH_CLEAN_MASK_POLY, fill=255)
    soft_mask = mask.filter(ImageFilter.GaussianBlur(3))
    result = Image.composite(patch, img, soft_mask)

    dest_path = out / "scene-incubator-couch-group-13-clean.png"
    result.save(dest_path, "PNG")
    print("wrote", dest_path, result.size, flush=True)


def render(scenes: str = ",".join(SCENES), seed: int = 7):
    """Render selected tableaux via FIBO-2.0-dev on Lane 1 (ZeroGPU Space)."""
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    names = [s.strip() for s in scenes.split(",") if s.strip()]
    for slug in names:
        if slug not in SCENES:
            raise SystemExit(f"render: unknown scene slug {slug!r}")
        prompt = json.dumps(SCENES[slug], ensure_ascii=False)
        res = next(iter(fc.fibo_map("render", [(prompt, int(seed), RENDER_SIZE)])))
        fc.log_runs(out, [{
            "card": f"scene-{slug}",
            "seed": int(seed),
            "mode": "team-scene-t2i",
            "photo": None,
            "attribution_status": res["attribution_status"],
            "attribution": res["attribution"],
            "seconds": res["seconds"],
        }])
        print(slug, seed, "attribution", res["attribution_status"], res["seconds"], flush=True)
        if res["attribution_status"] != 200:
            raise SystemExit(f"render: attribution {res['attribution_status']} for {slug} seed {seed}; stopping")
        (out / f"scene-{slug}-{seed}.png").write_bytes(res["png"])


def _scene_manifest() -> dict[str, dict]:
    """Read canonical slug -> attribution_id pairs from data/team-scenes.yaml without extra deps."""
    import re
    text = (ROOT / "data" / "team-scenes.yaml").read_text()
    entries: dict[str, dict] = {}
    current: str | None = None
    for line in text.splitlines():
        m_slug = re.match(r"^\s*-\s+slug:\s*([a-z0-9-]+)\s*$", line)
        if m_slug:
            current = m_slug.group(1)
            entries[current] = {}
            continue
        if current:
            m_attr = re.match(r'^\s+attribution_id:\s*"?([a-f0-9]+)"?\s*$', line)
            if m_attr:
                entries[current]["attribution_id"] = m_attr.group(1)
    return entries


def _attribution_for(slug: str, seed: int, mode: str = "team-scene-t2i") -> str:
    runs = HERE / "out" / "runs.json"
    if not runs.exists():
        raise SystemExit(f"ship: missing {runs}")
    for row in reversed(json.loads(runs.read_text())):
        if (
            row.get("card") == f"scene-{slug}"
            and row.get("seed") == seed
            and row.get("mode") == mode
            and row.get("attribution_status") == 200
        ):
            return row["attribution"]
    raise SystemExit(f"ship: no attribution 200 row for scene-{slug} seed {seed} mode {mode}")


def ship(dest: str = "dist/scenes"):
    """Export picked PNGs to dist/scenes/scene-<slug>.jpg (1200x800, navy_point settled, IPTC XMP)."""
    from PIL import Image
    sys.path.insert(0, str(ROOT / "tools"))
    import check_ink, navy_point

    manifest = _scene_manifest()
    # Preflight every selected source, cleanup freshness, and manifest attribution before writing any JPEG.
    planned = []
    for slug, (filename, mode, seed) in DEFAULT_PICKS.items():
        attr_id = _attribution_for(slug, seed, mode)
        expected_attr = manifest.get(slug, {}).get("attribution_id")
        if expected_attr and attr_id != expected_attr:
            raise SystemExit(
                f"ship: attribution mismatch for {slug} (runs.json={attr_id}, data/team-scenes.yaml={expected_attr}); "
                "update data/team-scenes.yaml explicitly before shipping"
            )
        src = HERE / "out" / filename
        if not src.exists():
            raise SystemExit(f"ship: missing {src}")
        if filename.endswith("-clean.png"):
            raw = HERE / "out" / filename.replace("-clean.png", ".png")
            if raw.exists() and raw.stat().st_mtime > src.stat().st_mtime:
                raise SystemExit(f"ship: {src.name} is older than {raw.name}; rerun clean_couch before shipping")
        planned.append((slug, filename, mode, seed, attr_id, src))

    point = navy_point.NavyPoint(check_ink.read_navy(str(ROOT)), flat=False)
    out = ROOT / dest
    out.mkdir(parents=True, exist_ok=True)
    for slug, filename, mode, seed, attr_id, src in planned:
        if filename.endswith("-clean.png"):
            source_desc = (
                f"FIBO 2.0 text-to-image startup-comedy tableau ({slug}, "
                f"attribution {attr_id}; same-image window composite removing 11th background figure)"
            )
        else:
            source_desc = f"FIBO 2.0 text-to-image startup-comedy tableau ({slug}, attribution {attr_id})"
        img = Image.open(src).convert("RGB").resize(SHIP_SIZE, Image.LANCZOS)
        buf = io.BytesIO()
        point.image(img).save(buf, "JPEG", quality=92, optimize=True, progressive=True)
        prov = {
            "type": "trainedAlgorithmicMedia",
            "seed": seed,
            "model": "FIBO 2.0 (Bria), briaai/Fibo-2.0-dev",
            "license": "Bria FIBO 2 Free plan",
            "source": source_desc,
        }
        data = navy_point.grade_bytes(fc.with_provenance(buf.getvalue(), prov), point)[0]
        target = out / f"scene-{slug}.jpg"
        target.write_bytes(data)
        print(f"{target.name} seed={seed} mode={mode} attribution={attr_id} {len(data) // 1024} KB")


ENTRIES = {"render": render, "clean_couch": clean_couch, "ship": ship}

if __name__ == "__main__" and sys.argv[1:2] and sys.argv[1] in ENTRIES:
    fc.LANE = "space"
    kw = {k.lstrip("-").replace("-", "_"): v for k, v in zip(sys.argv[2::2], sys.argv[3::2])}
    if "seed" in kw:
        kw["seed"] = int(kw["seed"])
    ENTRIES[sys.argv[1]](**kw)
