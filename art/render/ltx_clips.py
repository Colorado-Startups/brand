"""art/render/ltx_clips.py: the website's theme clips, LTX-2.5 image-to-video of the place paintings (decisions 37, 61).

Lane: Lightricks' own public ZeroGPU Space Lightricks/LTX-2.5 (the distilled 22B, two stages), called with the hf CLI's
signed-in account, so its HF PRO daily quota, the way the FIBO edit step calls Bria's public Space (decision 41). Read
huggingface.co/settings/billing before and after every call; past the quota HF bills the included credit (decision 57).
R is uv run --no-project --with gradio_client==2.7.2 python3:
  R art/render/ltx_clips.py render photonics --seed 11       one GPU call: raw clip and runs row in art/render/out/clips/
  R art/render/ltx_clips.py render photonics --seed 11 --lane comfy   the same on Comfy Cloud plan credits, lane 2
                                                            (art/render/comfy_lane.py, decision 120); render only
  R art/render/ltx_clips.py cinemagraph fusion --seed 11     one GPU call on our own Space with the Cinemagraph LoRA (decision 62)
  R art/render/ltx_clips.py frames photonics --seed 11        contact sheet, picked frames, brightness and change
  R art/render/ltx_clips.py export photonics --seed 11        loop, WebM and MP4 with no audio -> dist/clips/
  python3 -I art/render/ltx_clips.py --self-test             frames, check and export act on the newest runs.json row
                                                            for a clip and seed (#214); no network, no Pillow
The seven crest loops (decision 93) take the cinemagraph step on a still made here, the crest on its white ground,
so R also needs --with Pillow==13.0.0 for them. Every clip's frames step ends with the frame check that decides a retry,
which needs Pillow and numpy; export refuses a clip without a passing one (decisions 93 and 119).
frames and export run ffmpeg on the clip Space paul-co-startups/brand-clips (art/render/clip-space/, free CPU tier),
because the deny rules keep ffmpeg off the Mac (rules/compute.md). export writes each file's bytes and sha256 only;
tools/grade_clips.py --records fills in the rest from the graded files, which are the ones that ship (decision 99).
The Space has no first-and-last-frame mode and stops at 5 s (121 frames), so export makes the loop: it dissolves the
clip's last second into its first. The loop opens 1 s after the painting, so the painting still works as the poster.
"""
import argparse, datetime, hashlib, json, pathlib, shutil, sys, tempfile, types

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent.parent
OUT = HERE / "out" / "clips"
DIST = ROOT / "dist" / "clips"
SPACE = "Lightricks/LTX-2.5"
CINE_SPACE = "paul-co-startups/brand-ltx"  # art/render/ltx-space/: the same distilled model plus Lightricks' Cinemagraph LoRA
CINE_NEGATIVE = ("camera movement, pan, tilt, zoom, push in, parallax, whole image moving, background sliding, creatures moving, "
                 "creatures merging, flash, strobe, flicker on entire image, text, letters, noisy texture, distorted, blurry, low quality")
ENCODER = "paul-co-startups/brand-clips"  # art/render/clip-space/, free CPU: ffmpeg never runs on the Mac
# The Space's grid: both sides divide by 64. 1280 x 640 keeps the paintings' 2:1 and the 720p class's 1280 width.
WIDTH, HEIGHT, SECONDS, FPS, DECODER = 1280, 640, 5.0, 24, "conv"
FRAMES = int(SECONDS * FPS) // 8 * 8 + 1  # 121, the Space's own snap to the 8k+1 grid
FADE = 24  # frames crossfaded at the seam: 1 s
CINE_STRENGTH = 1.1  # the LoRA card's sweet spot is 1.0 to 1.2
LABEL = "AI-made: LTX-2.5 image-to-video of a FIBO 2.0 painting (Colorado Startups brand)"
CREST_LABEL = "AI-made: LTX-2.5 image-to-video of a FIBO 2.0 crest (Colorado Startups brand)"

# One present-tense paragraph each (art/motion.md rule 8): what moves, how, and what the camera does. Places are named
# in the generic words of dist/README.md; the painting already carries the look.
CLIPS = {
    "photonics": {
        "still": "dist/places/boulder.jpg", "place": "Boulder (Photon Mountain)",
        "source_photo": "Photo by Jimbo Herndan, public domain (commons.wikimedia.org/wiki/File:Flatirons_2007.jpg)",
        "prompt": "A cinemagraph of a bright, hand-painted painting of Boulder's Flatirons above a sandstone, timber and "
                  "solar-glass campus. The picture stays frozen like a painting: the camera, the rocks, the buildings "
                  "and the people do not move at all. Only a few small things are alive. Thin arcs of blue and gold light "
                  "shimmer softly along their paths across the sky, the water in the pools and channels ripples gently, "
                  "and the grass and pines stir in a light breeze."},
    "fusion": {
        "still": "dist/places/fortcollins.jpg", "place": "Fort Collins (Plasma Prairie)",
        "source_photo": "Photo by Charles Willgren, CC BY 2.0 (commons.wikimedia.org/wiki/File:Poudre_Canyon,_Greyrock_trail.jpg), edited",
        "prompt": "A cinemagraph of a bright, hand-painted painting of Poudre Canyon above a riverside campus of sandstone, "
                  "timber and solar glass. The picture stays frozen like a painting: the camera, the canyon walls, the "
                  "buildings, the bridge and the people do not move at all. Only a few small things are alive. The river "
                  "flows and spills past the small water turbine, ribbons of blue and gold light shimmer softly across "
                  "the sky, and the yellow shrubs and pines stir in a light breeze."},
    "space": {
        "still": "dist/places/springs.jpg", "place": "Colorado Springs (Fluxon Ridge)",
        "source_photo": "Photo by Thomson200, CC0 1.0 (commons.wikimedia.org/wiki/File:Cheyenne_Mountain_viewed_from_Colorado_Springs,_July_2016.jpg), edited",
        "prompt": "A cinemagraph of a bright, hand-painted painting of Cheyenne Mountain above a sandstone and solar-glass "
                  "aerospace campus with an observatory dome and satellite dishes. The picture stays frozen like a "
                  "painting: the camera, the mountain, the buildings, the dishes, the glider and the people do not move at "
                  "all. Only a few small things are alive. The arcs of gold and blue light shimmer softly along their "
                  "paths across the sky, the white clouds drift slowly in place, and the pines stir in a light breeze."},
    # Seven Colorado region hero paintings (dist/regions/*.jpg, decision 146).
    "region-photon-mountain": {
        "still": "dist/regions/photon-mountain.jpg", "place": "Photon Mountain (Boulder Flatirons)",
        "source_photo": "Photo by Arjun Gopalakrishna, CC BY 3.0 (commons.wikimedia.org/wiki/File:Boulder_Flatirons_Wiknic.png), cropped and edited",
        "prompt": "A cinemagraph of a bright, hand-painted painting of Boulder's Flatirons with a white dragon, angels, "
                  "a crystal prism and tall gold mirrors. The camera, the rocks, the figures and the dragon stay frozen. "
                  "Only the rainbow ribbon of light shimmers, the mirror beams glow gently, the lantern softly glows and "
                  "the meadow grass and wildflowers sway lightly in a breeze."},
    "region-plasma-prairie": {
        "still": "dist/regions/plasma-prairie.jpg", "place": "Plasma Prairie (Front Range shortgrass prairie, Fort Collins)",
        "source_photo": "",
        "prompt": "A cinemagraph of a bright, hand-painted painting of the open Front Range shortgrass prairie with a winding "
                  "river, a brass laser-fusion plasma pavilion, a soaring plasma phoenix, gnomes tuning coils and "
                  "halflings tending a sunlit garden hearth. The camera, the prairie hills, the pavilion, the figures and "
                  "the phoenix stay frozen. Only the teal plasma containment arcs shimmer, the river gently ripples, the "
                  "hearth fire flickers softly and the prairie grass sways lightly in a morning breeze."},
    "region-fluxon-ridge": {
        "still": "dist/regions/fluxon-ridge.jpg", "place": "Fluxon Ridge (Mesa Ridge and Austin Bluffs)",
        "source_photo": "",
        "prompt": "A cinemagraph of a bright, hand-painted painting of sunlit Mesa Ridge and Austin Bluffs with brass "
                  "electromagnetic fluxon launch rings, three golden griffins, small dwarves in brass gyrocopters and a "
                  "tripod brass telescope on a sandstone bluff. The camera, the bluffs, the rings, the griffins, the "
                  "telescope and the figures stay frozen. Only the Bluebird and Columbine flux ribbons softly shimmer "
                  "along their arcs, the white-gold contrails glint and the foreground pine needles stir lightly."},
    "region-therma-mesa": {
        "still": "dist/regions/therma-mesa.jpg", "place": "Therma Mesa (Durango, Florida Mesa, and San Juan Calderas)",
        "source_photo": "",
        "prompt": "A cinemagraph of a bright, hand-painted painting of Florida Mesa, the San Juan Mountains, terraced "
                  "mineral hot-spring pools, a glass geothermal pavilion, solar panels, two green sky brachiosaurs and "
                  "three small gentle giants. The camera, the mountains, the buildings, the brachiosaurs and the giants "
                  "stay frozen. Only soft white steam plumes rise and drift slowly from the pools and the water ripples."},
    "region-zeolite-plateau": {
        "still": "dist/regions/zeolite-plateau.jpg", "place": "Zeolite Plateau (Colorado Plateau, Grand Mesa, and Grand Valley)",
        "source_photo": "",
        "prompt": "A cinemagraph of a bright, hand-painted painting of red sandstone plateau cliffs, snow-dusted Grand "
                  "Mesa, the Colorado River valley, crystalline hexagonal zeolite water-harvesting towers, solar arrays, "
                  "a golden solar falcon and three sunward builders. The camera, the cliffs, the mesa, the falcon, the "
                  "towers and the builders stay frozen. Only sunlight glints across the crystalline zeolite panels and "
                  "solar arrays, the water basins and river ripple gently and thin clouds drift."},
    "region-graviton-upland": {
        "still": "dist/regions/graviton-upland.jpg", "place": "Graviton Upland (USGS Cherry Creek Uplands)",
        "source_photo": "",
        "prompt": "A cinemagraph of a bright, hand-painted painting of the rolling Cherry Creek Uplands with white and "
                  "coral horizontal-launch hangars encircled by shimmering graviton lift rings, launching white pegasi, "
                  "red sandstone outcrops and four Valkyries. The camera, the hangars, the mountains, the pegasi and "
                  "the figures stay frozen. Only the graviton lift rings and white-gold contrails softly shimmer, "
                  "sunlight glints on the gold horn and roofs and the golden upland grass ripples."},
    "region-neuron-basin": {
        "still": "dist/regions/neuron-basin.jpg", "place": "Neuron Basin (Denver Basin prairie at dawn)",
        "source_photo": "",
        "prompt": "A cinemagraph of a bright, hand-painted painting of the Denver Basin prairie at dawn with the "
                  "snow-capped Front Range, grazing bison, a white dawn unicorn and glowing teal glass bio-neural "
                  "conservatory domes. The camera, the mountains, the bison, the unicorn, the domes and the healers stay "
                  "frozen. Only the synaptic light filaments inside the domes softly pulse, the teal horn spiral glints "
                  "and the golden prairie grass sways lightly."},
}

# The Cinemagraph LoRA's own prompt form (its model card): the trigger word, a locked-off camera, then what moves and that
# everything else is frozen. Each names only what moves (decision 62).
CINE = {
    "photonics": "CINEMAGRAPH_MOTION, tripod locked-off static camera, zero camera movement, no zoom, no push in, fixed "
                 "framing, the whole painting is a frozen still image, the Flatirons, the glass buildings, the people, the "
                 "trees and the sky remain completely still, only the thin arcs of blue and gold light softly shimmer and "
                 "the water in the channel gently ripples, everything else stays perfectly still, seamless natural loop",
    "fusion": "CINEMAGRAPH_MOTION, tripod locked-off static camera, zero camera movement, no zoom, no push in, fixed "
              "framing, the whole painting is a frozen still image, the canyon walls, the glass buildings, the bridge, the "
              "people, the trees and the sky remain completely still, only the river water gently flows and the ribbons of "
              "blue and gold light softly shimmer, everything else stays perfectly still, seamless natural loop",
    "space": "CINEMAGRAPH_MOTION, tripod locked-off static camera, zero camera movement, no zoom, no push in, fixed "
             "framing, the whole painting is a frozen still image, the mountain, the domed buildings, the satellite "
             "dishes, the glider, the people, the trees and the clouds remain completely still, only the thin arcs of "
             "gold and blue light softly shimmer, everything else stays perfectly still, seamless natural loop",
    "region-photon-mountain": "CINEMAGRAPH_MOTION, tripod locked-off static camera, zero camera movement, no zoom, no push in, "
                              "fixed framing, the whole painting is a frozen still image, the Flatirons sandstone slabs, the "
                              "forested slopes, the white dragon, the angels, the crystal prism, the tall gold mirrors and "
                              "the sky remain completely still, only the rainbow ribbon of light softly shimmers, the diagonal "
                              "beams of golden light from the mirrors gently glow, the hanging lantern glows softly, and the "
                              "meadow grass and pink wildflowers sway lightly in a breeze, everything else stays perfectly "
                              "still, seamless natural loop",
    "region-plasma-prairie": "CINEMAGRAPH_MOTION, tripod locked-off static camera, zero camera movement, no zoom, no push in, "
                            "fixed framing, the whole painting is a frozen still image, the open shortgrass prairie, the "
                            "distant Horsetooth Rock ridge, the brass laser-fusion pavilion, the soaring plasma phoenix, "
                            "the gnomes, the halflings and the sky remain completely still, only the glowing teal plasma "
                            "containment arcs above the pavilion softly shimmer, the winding river gently ripples, the "
                            "small hearth fire glows softly, and the golden prairie grass sways lightly in a breeze, "
                            "everything else stays perfectly still, seamless natural loop",
    "region-fluxon-ridge": "CINEMAGRAPH_MOTION, tripod locked-off static camera, zero camera movement, no zoom, no push in, "
                         "fixed framing, the whole painting is a frozen still image, the golden-tan sandstone bluffs, "
                         "the pine trees, the brass electromagnetic fluxon rings, the three golden griffins, the small "
                         "gyrocopters, the tripod brass telescope, the figures and the sky remain completely still, only "
                         "the shimmering blue and violet flux ribbons arcing between the rings softly glow and pulse, the "
                         "thin white-gold contrails shimmer gently, and the foreground pine needles stir lightly in a "
                         "breeze, everything else stays perfectly still, seamless natural loop",
    "region-therma-mesa": "CINEMAGRAPH_MOTION, tripod locked-off static camera, zero camera movement, no zoom, no push in, "
                             "fixed framing, the whole painting is a frozen still image, Florida Mesa, the jagged San Juan "
                             "Mountains, the two green sky brachiosaurs, the glass geothermal pavilion, the solar panels, the "
                             "stone terraces, the three small gentle giants, the trees and the sky remain completely still, "
                             "only soft sunlit white steam plumes rise and drift slowly from the terraced mineral hot-spring "
                             "pools and the surface of the pools and winding river ripples gently, everything else stays "
                             "perfectly still, seamless natural loop",
    "region-zeolite-plateau": "CINEMAGRAPH_MOTION, tripod locked-off static camera, zero camera movement, no zoom, no push in, "
                          "fixed framing, the whole painting is a frozen still image, the red sandstone plateau cliffs, "
                          "snow-dusted flat-topped Grand Mesa, the soaring golden solar falcon, the crystalline hexagonal "
                          "zeolite water-harvesting towers, the solar arrays, the three sunward builders and the stone "
                          "overlook remain completely still, only warm sunlight softly glints and shimmers across the "
                          "crystalline zeolite facets and valley solar arrays, the water basins and Colorado River ripple "
                          "gently, and thin high wisps of sunlit cloud drift slowly above Grand Mesa, everything else "
                          "stays perfectly still, seamless natural loop",
    "region-graviton-upland": "CINEMAGRAPH_MOTION, tripod locked-off static camera, zero camera movement, no zoom, no push in, "
                           "fixed framing, the whole painting is a frozen still image, the rolling Cherry Creek Uplands, "
                           "the white and coral horizontal-launch hangars, the distant snow-dusted Front Range, the four "
                           "launching white pegasi, the red sandstone outcrops and the four Valkyries remain completely "
                           "still, only the glowing white-gold graviton lift rings encircling the hangars and the thin "
                           "contrails behind the pegasi softly shimmer, warm sunlight glints off the raised gold horn and "
                           "roofs, and the golden upland grass ripples gently in a breeze, everything else stays "
                           "perfectly still, seamless natural loop",
    "region-neuron-basin": "CINEMAGRAPH_MOTION, tripod locked-off static camera, zero camera movement, no zoom, no push in, "
                           "fixed framing, the whole painting is a frozen still image, the snow-capped Front Range, the "
                           "grazing bison herd, the white dawn unicorn, the curved glass bio-neural conservatory domes, "
                           "the elf healers and the dawn sky remain completely still, only the branching teal synaptic "
                           "light filaments inside the glass domes softly pulse and shimmer, the unicorn's glowing teal "
                           "horn glints gently, and the golden prairie grass and foreground wildflowers sway lightly in a "
                           "dawn breeze, everything else stays perfectly still, seamless natural loop",
}

# The seven crest loops (decision 93): one Cinemagraph call each on our own Space, the camera locked and the crest frozen,
# with only light, a star, a cloud, flames or a mane alive. The still is the shipped crest on white, the ground it was
# rendered and keyed on (decisions 88, 89, 107), at 768 x 768: square like the crest, sides divisible by 64, and fewer
# pixels than the 1280 x 640 painting loops, so the call stays inside the Space's 150 s GPU slot. Seed 12 at strength 1.4
# is the setting that held the camera and the creatures in decision 62; 1.1 pushed the camera in. One render a crest,
# no second seed (Paul, 2026-12-07); a retry only when the frame check below fails.
CREST_SIDE, CREST_GROUND, CREST_SEED, CREST_STRENGTH = 768, (255, 255, 255), 12, 1.4
CREST_FRAME = ("CINEMAGRAPH_MOTION, tripod locked-off static camera, zero camera movement, no zoom, the whole picture is a "
               "frozen still image of {what}{ref}, centered on a plain white background. The shield, its thick gold rim and "
               "the two great gold wings stay completely still. {moves} Everything else stays perfectly still, seamless "
               "natural loop")
GLEAM = "a soft, slow gleam of light slides along the gold rim, never flashing"
# Each names its references (decision 70) in `ref`, which goes to the model only: dist/ carries no franchise name
# (tools/franchise_gate.py), so a record keeps the prompt without it and points here.
CRESTS = {
    "crest-master": {
        "still": "dist/logo/emblem-1024.png", "name": "Colorado Startups, the master crest (decision 88)",
        "what": "a winged gold crest: a deep blue shield with a round purple C and small snowy blue peaks",
        "ref": "World of Warcraft's faction crests, like the Crest of the Alliance",
        "moves": f"Only {GLEAM}, and the snow on the small peaks glints gently."},
    "crest-photon-mountain": {
        "still": "dist/crests/photon-mountain-1024.png", "name": "Photon Mountain's crest, the white dragon (decision 89)",
        "what": "a winged gold crest: the head of a white dragon with curled ram horns on a gold field with rays of light",
        "ref": "the Light Fury of How to Train Your Dragon: The Hidden World, painted like World of Warcraft's dragons",
        "moves": f"The dragon's head does not move. Only the rays of light behind it slowly brighten and soften, and {GLEAM}."},
    "crest-plasma-prairie": {
        "still": "dist/crests/plasma-prairie-1024.png", "name": "Plasma Prairie's crest, the phoenix (decision 153)",
        "what": "a winged gold crest: an orange and gold phoenix with spread wings, subtle teal plasma sparks and a white-gold chest star on a pale peach field",
        "ref": "Al'ar, the phoenix of World of Warcraft's Tempest Keep",
        "moves": "The phoenix keeps its pose and its wings stay spread. Only the teal plasma sparks shimmer softly, "
                 "the white-gold star in its chest glows gently, and a slow gleam of light slides along the gold rim."},
    "crest-fluxon-ridge": {
        "still": "dist/crests/fluxon-ridge-1024.png", "name": "Fluxon Ridge's crest, the griffin (decision 153)",
        "what": "a winged gold crest: a golden griffin rampant inside a thin violet-and-white orbital fluxon ring under one white star on a sky-blue field",
        "ref": "the Wildhammer gryphons of World of Warcraft's Aerie Peak",
        "moves": f"The griffin does not move. Only the thin orbital ring and white star above it shimmer softly, and {GLEAM}."},
    "crest-therma-mesa": {
        "still": "dist/crests/therma-mesa-1024.png", "name": "Therma Mesa's crest, the sky brachiosaur (decision 107)",
        "what": "a winged gold crest: a long-necked brachiosaur on a green field, a small white cloud beside its head",
        "ref": "the Brachiosaurus of Jurassic Park, painted like the dinosaurs of World of Warcraft's Un'Goro Crater",
        "moves": f"The dinosaur does not move. Only the small white cloud billows gently in place, and {GLEAM}."},
    "crest-graviton-upland": {
        "still": "dist/crests/graviton-upland-1024.png", "name": "Graviton Upland's crest, the pegasus (decision 153)",
        "what": "a winged gold crest: a white winged horse leaping inside a thin curving gold graviton lift arc on a coral field",
        "ref": "Pegasus of Disney's Hercules, painted like World of Warcraft's winged mounts",
        "moves": "The horse holds its leap and its wings stay still. Only the thin gold arc shimmers softly, its golden "
                 f"mane and tail stir gently in a light breeze, and {GLEAM}."},
    "crest-neuron-basin": {
        "still": "dist/crests/neuron-basin-1024.png", "name": "Neuron Basin's crest, the dawn unicorn (decision 153)",
        "what": "a winged gold crest: a rearing white unicorn with a rose-gold mane amid delicate pale-teal synaptic light filigree on a bright aqua-teal field",
        "ref": "the Last Unicorn of the 1982 film, painted like World of Warcraft's creatures",
        "moves": "The unicorn keeps its pose. Only the delicate teal synaptic light filigree softly pulses and glints, "
                 f"its golden horn glints softly, and {GLEAM}."},
    "crest-zeolite-plateau": {
        "still": "dist/crests/zeolite-plateau-1024.png", "name": "Zeolite Plateau's crest, the solar falcon (decision 153)",
        "what": "a winged gold crest: a golden solar falcon with raised wings on a crystalline zeolite-faceted sky-blue field with soft gold rays",
        "ref": "World of Warcraft's Alliance race crests and golden sunhawks",
        "moves": f"The falcon holds its flight pose and does not move. Only the pale gold rays and crystal facets behind it "
                 f"slowly brighten and soften, and {GLEAM}."},
}
# The frame check (decision 93), read from the clip Space's sheet of every 8th frame. The camera holds when the scale and
# shift that best lay each frame's shield on frame 0's move its edge no more than CAMERA_PX (in the 768 px frame), and
# the match is trusted (correlation at least TRUST). The shield is the tile's middle columns, SHIELD_COLS, clear of the
# wings: the wings and the glow move on their own, and a box around the whole crest read that as a camera move (25.2 px
# on Photon Mountain, whose shield held at scale 1.000). Nothing flashes when no step in mean luma between neighbouring
# frames passes FLASH_STEP. The painting loops shipped with steps of 0.32 to 0.74 (decisions 61, 62).
CAMERA_PX, FLASH_STEP, TRUST = 4, 2.0, 0.9
SHIELD_COLS = (0.34, 0.66)
SCALES = tuple(round(0.9 + i * 0.0025, 4) for i in range(81))  # 0.90 to 1.10; a best fit at either end fails


def crest_prompt(c, sent):
    return CREST_FRAME.format(what=c["what"], ref=f", painted like {c['ref']}" if sent else "", moves=c["moves"])


def crest_still(clip):
    """The crest on its white ground at CREST_SIDE: composited at full size first, so no keyed edge picks up a halo."""
    from PIL import Image
    with Image.open(ROOT / CRESTS[clip]["still"]) as im:
        ground = Image.new("RGBA", im.size, CREST_GROUND + (255,))
        ground.alpha_composite(im.convert("RGBA"))
    path = OUT / f"{clip}-still.png"
    ground.convert("RGB").resize((CREST_SIDE, CREST_SIDE), Image.LANCZOS).save(path)
    return path


def job(clip):
    """(still sent, prompt sent, prompt for the record, width, height) for a Cinemagraph call."""
    if clip in CRESTS:
        c = CRESTS[clip]
        return crest_still(clip), crest_prompt(c, True), crest_prompt(c, False), CREST_SIDE, CREST_SIDE
    return ROOT / CLIPS[clip]["still"], CINE[clip], CINE[clip], WIDTH, HEIGHT


def sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def raw(clip, seed):
    return OUT / f"{clip}-{seed}.mp4"


def save(rows):
    (OUT / "runs.json").write_text("[\n" + ",\n".join(json.dumps(r) for r in rows) + "\n]\n")


def log(row):
    runs = OUT / "runs.json"
    save((json.loads(runs.read_text()) if runs.exists() else []) + [row])


def newest(rows, clip, seed):
    """The last runs.json row for a clip and seed, or None. A seed rendered twice, say without pins and then with them,
    leaves two rows; frames, check and export all act on the last one, the newest render (#214)."""
    found = [r for r in rows if r["clip"] == clip and r["seed"] == seed]
    return found[-1] if found else None


def render(clip, seed, lane="space"):
    from gradio_client import Client, handle_file
    OUT.mkdir(parents=True, exist_ok=True)
    c = CLIPS[clip]
    started = datetime.datetime.now(datetime.timezone.utc)
    if lane == "comfy":  # lane 2: the open LTX-2.5 template's two distilled stages, the enhancer off, as the Space runs
        import comfy_lane
        files, info = comfy_lane.run(comfy_lane.ltx_graph(c["prompt"], seed, WIDTH, HEIGHT, SECONDS, FPS), {"395": ROOT / c["still"]})
        video = [b for n, b in files if n.endswith(".mp4")]
        if not video:
            raise SystemExit(f"comfy lane: no MP4 among {[n for n, _ in files]}")
        raw(clip, seed).write_bytes(video[0])
        secs = (datetime.datetime.now(datetime.timezone.utc) - started).total_seconds()
        log({"clip": clip, "seed": seed, "prompt": c["prompt"], "still": c["still"], "still_sha256": sha(ROOT / c["still"]),
             "width": WIDTH, "height": HEIGHT, "frames": FRAMES, **info, "wall_seconds": round(secs, 1),
             "at": started.isoformat(timespec="seconds"), "sha256": sha(raw(clip, seed))})
        print(clip, seed, f"{secs:.0f} s wall", raw(clip, seed))
        return
    client = Client(SPACE)  # the hf CLI's signed-in account, so its PRO quota
    video, used, _, length = client.predict(
        c["prompt"], handle_file(str(ROOT / c["still"])), HEIGHT, WIDTH, SECONDS, seed, DECODER,
        False, False, False, api_name="/run")  # auto length, random seed and the prompt enhancer all off
    path = video["video"] if isinstance(video, dict) else video
    shutil.copyfile(path, raw(clip, seed))
    secs = (datetime.datetime.now(datetime.timezone.utc) - started).total_seconds()
    log({"clip": clip, "seed": seed, "prompt": c["prompt"], "still": c["still"], "still_sha256": sha(ROOT / c["still"]), "space": SPACE,
         "width": WIDTH, "height": HEIGHT, "frames": FRAMES, "decoder": DECODER, "length": length,
         "prompt_sent_matches": used.strip() == c["prompt"].strip(), "wall_seconds": round(secs, 1),
         "at": started.isoformat(timespec="seconds"), "sha256": sha(raw(clip, seed))})
    print(clip, seed, length, f"{secs:.0f} s wall", raw(clip, seed))


def cinemagraph(clip, seed, strength=CINE_STRENGTH, pins=""):
    """One GPU call on our own Space: the distilled model with the Cinemagraph LoRA, camera still, only the named parts move.
    pins: latent frames after the first where the Space pins the still again, such as "8,-1" (decision 119)."""
    from gradio_client import Client, handle_file
    OUT.mkdir(parents=True, exist_ok=True)
    c, started = {**CLIPS, **CRESTS}[clip], datetime.datetime.now(datetime.timezone.utc)
    still, prompt, public, width, height = job(clip)
    video = Client(CINE_SPACE).predict(handle_file(str(still)), prompt, CINE_NEGATIVE, seed, height, width, FRAMES,
                                       strength, pins, api_name="/cinemagraph")
    path = video["video"] if isinstance(video, dict) else video
    shutil.copyfile(path, raw(clip, seed))
    secs = (datetime.datetime.now(datetime.timezone.utc) - started).total_seconds()
    log({"clip": clip, "seed": seed, "prompt": public, "prompt_sent": prompt, "negative": CINE_NEGATIVE, "still": c["still"],
         "still_sha256": sha(ROOT / c["still"]), "sent_sha256": sha(still), "space": CINE_SPACE,
         "lora": "Lightricks/LTX-2.5-22b-LoRA-Cinemagraph", "lora_strength": strength, **({"pins": pins} if pins else {}),
         "width": width, "height": height,
         "frames": FRAMES, "wall_seconds": round(secs, 1), "at": started.isoformat(timespec="seconds"),
         "sha256": sha(raw(clip, seed))})
    print(clip, seed, f"{secs:.0f} s wall", raw(clip, seed))


def crest_box(tile, threshold=235, min_px=3):
    """The crest's box in one sheet tile, wings and glow included: rows and columns holding more than min_px pixels
    darker than the white ground. Reported beside the camera; it does not decide."""
    import numpy as np
    dark = (np.asarray(tile.convert("RGB")).min(axis=-1) < threshold)
    rows, cols = np.nonzero(dark.sum(axis=1) > min_px)[0], np.nonzero(dark.sum(axis=0) > min_px)[0]
    return (int(cols[0]), int(rows[0]), int(cols[-1]), int(rows[-1])) if len(rows) and len(cols) else None


def _shift(a, b):
    """Phase correlation: the whole-pixel shift that lays b on a, and the normalized correlation at that shift."""
    import numpy as np
    a0, b0 = a - a.mean(), b - b.mean()
    f = np.fft.fft2(a0) * np.conj(np.fft.fft2(b0))
    r = np.fft.ifft2(f / (np.abs(f) + 1e-9)).real
    dy, dx = (int(v) for v in np.unravel_index(np.argmax(r), r.shape))
    dy, dx = dy - r.shape[0] if dy > r.shape[0] // 2 else dy, dx - r.shape[1] if dx > r.shape[1] // 2 else dx
    bs = np.roll(b0, (dy, dx), (0, 1))
    return dy, dx, float((a0 * bs).sum() / np.sqrt((a0 ** 2).sum() * (bs ** 2).sum()))


def _zoom(tile, s):
    """A grey tile scaled by s about its center, cropped, or padded with white, to its own size."""
    from PIL import Image
    w, h = tile.size
    big = tile.resize((round(w * s), round(h * s)), Image.BICUBIC)
    ox, oy = (big.width - w) // 2, (big.height - h) // 2
    if ox >= 0:
        return big.crop((ox, oy, ox + w, oy + h))
    out = Image.new("L", (w, h), 255)
    out.paste(big, (-ox, -oy))
    return out


def camera(ref, tile):
    """How far the camera moved from ref to tile (grey sheet tiles), read from the shield alone: the scale in SCALES and
    the shift that best lay tile on ref over SHIELD_COLS. edge_px is how far that moves the tile's edge, in its pixels."""
    import numpy as np
    w = ref.width
    c0, c1 = (int(w * f) for f in SHIELD_COLS)
    a = np.asarray(ref, np.float64)[:, c0:c1]
    s, dy, dx, ncc = max(((s,) + _shift(a, np.asarray(_zoom(tile, 1 / s), np.float64)[:, c0:c1]) for s in SCALES),
                         key=lambda x: x[3])
    return {"scale": s, "shift": [dy, dx], "ncc": round(ncc, 3), "edge_px": abs(s - 1) * w / 2 + max(abs(dy), abs(dx))}


def frame_check(sheet_path, stats, side=CREST_SIDE, crest=True):
    """The retry test for a crest loop (decision 93): the camera holds and nothing flashes. The sheet tiles every 8th
    frame (0, 8 ... 120) at 640 px wide, 4 x 4; each tile's shield is laid on frame 0's, in the frame's pixels."""
    from PIL import Image
    with Image.open(sheet_path) as sheet:
        w, h = sheet.width // 4, sheet.height // 4  # a crest's tiles are square, a painting's 2:1
        tiles = [sheet.crop((i % 4 * w, i // 4 * h, i % 4 * w + w, i // 4 * h + h)) for i in range(16)]
    scale = side / w
    grey = [t.convert("L") for t in tiles]
    cams = [camera(grey[0], t) for t in grey]
    boxes = [crest_box(t) for t in tiles] if crest else [None] * 16  # a painting has no white ground to box against
    moved = [max(abs(a - b) for a, b in zip(box, boxes[0])) * scale if box and boxes[0] else float("inf") for box in boxes]
    camera_px, trust = max(c["edge_px"] for c in cams) * scale, min(c["ncc"] for c in cams)
    in_range = all(SCALES[0] < c["scale"] < SCALES[-1] for c in cams)
    step = stats["largest_luma_step"]
    result = {"camera_px": round(camera_px, 1), "camera_limit_px": CAMERA_PX, "scales": [c["scale"] for c in cams],
              "shifts_at_640": [c["shift"] for c in cams], "lowest_correlation": trust, "trust": TRUST,
              "crest_box_moved_px": round(max(moved), 1) if crest else None, "boxes_at_640": boxes if crest else None,
              "largest_luma_step": step, "flash_limit": FLASH_STEP,
              "camera_holds": camera_px <= CAMERA_PX and trust >= TRUST and in_range, "no_flash": step <= FLASH_STEP}
    result["pass"] = result["camera_holds"] and result["no_flash"]
    return result


def check(clip, seed):
    """The frame check again, from the sheet and stats the frames step saved; logged on the newest row in runs.json."""
    rows = json.loads((OUT / "runs.json").read_text())
    r = newest(rows, clip, seed)
    if not r or "stats" not in r:
        raise SystemExit(f"{clip} seed {seed}: no frames step on its newest row in runs.json")
    r["frame_check"] = frame_check(OUT / f"{clip}-{seed}-sheet.jpg", r["stats"], r.get("width", CREST_SIDE), clip in CRESTS)
    save(rows)
    fc = r["frame_check"]
    print(clip, seed, "frame check:", "pass" if fc["pass"] else "FAIL", f"camera {fc['camera_px']} px, "
          f"scales {min(fc['scales'])} to {max(fc['scales'])}, correlation {fc['lowest_correlation']}, "
          f"crest box {fc['crest_box_moved_px']} px, luma step {fc['largest_luma_step']}")
    return fc


def frames(clip, seed, picks="0,60,96,120"):
    """A contact sheet of every 8th frame, picked frames at 960 px, and per-frame brightness and change (for flashes),
    made on the clip Space. Every clip then gets the frame check, logged in runs.json beside its render (decision 119)."""
    from gradio_client import Client, handle_file
    grid, four, stats = Client(ENCODER).predict(handle_file(str(raw(clip, seed))), picks, api_name="/sheet")
    for got, name in ((grid, "sheet"), (four, "picks")):
        shutil.copyfile(got, OUT / f"{clip}-{seed}-{name}.jpg")
    print(stats, OUT / f"{clip}-{seed}-sheet.jpg", OUT / f"{clip}-{seed}-picks.jpg")
    rows = json.loads((OUT / "runs.json").read_text())
    r = newest(rows, clip, seed)
    if not r:
        raise SystemExit(f"{clip} seed {seed}: no render in runs.json")
    r["stats"] = json.loads(stats)
    save(rows)
    check(clip, seed)


def export(clip, seed, webm_crf, mp4_crf, approved, spend):
    """Loop and encode on the clip Space, then write dist/clips/<clip>.webm, .mp4 and the provenance record. Each file's
    bytes and sha256 only: no ffprobe on the Mac, and grade_clips.py --records writes the graded files' details."""
    from gradio_client import Client, handle_file
    crest = clip in CRESTS
    c, src = {**CLIPS, **CRESTS}[clip], raw(clip, seed)
    run = newest(json.loads((OUT / "runs.json").read_text()), clip, seed)
    if not (run or {}).get("frame_check", {}).get("pass"):
        raise SystemExit(f"{clip} seed {seed}: no passing frame check in runs.json; run the frames step first")
    if "space" not in run:  # a lane 2 render (decision 120): the record below names a Space lane, so refuse before encoding
        raise SystemExit(f"{clip} seed {seed}: the newest row is a {run.get('lane', 'non-Space')} render; export writes "
                         "a Space-lane record only")
    DIST.mkdir(parents=True, exist_ok=True)
    if crest:
        description = (f"{c['name']}, animated from {c['still']} on a white ground. Image-to-video of a FIBO 2.0 crest; "
                       "no source photo.")
    elif c["still"].startswith("dist/regions/"):
        if c.get("source_photo"):
            description = f"{c['place']}, animated from {c['still']}. Source photo: {c['source_photo']}."
        else:
            description = (f"{c['place']}, animated from {c['still']}. Image-to-video of a FIBO 2.0 text-to-image "
                           "painting; no source photo.")
    else:
        description = f"{c['place']}, animated from the painting in dist/places. Source photo: {c['source_photo']}."
    got_webm, got_mp4, got_seam, seam = Client(ENCODER).predict(
        handle_file(str(src)), FRAMES, FADE, FPS, webm_crf, mp4_crf, f"Colorado Startups: {clip}",
        CREST_LABEL if crest else LABEL, description, api_name="/export")
    webm, mp4 = DIST / f"{clip}.webm", DIST / f"{clip}.mp4"
    shutil.copyfile(got_webm, webm); shutil.copyfile(got_mp4, mp4); shutil.copyfile(got_seam, OUT / f"{clip}-{seed}-seam.jpg")
    files = {f.name: {"bytes": f.stat().st_size, "sha256": sha(f)} for f in (webm, mp4)}
    width, height = run.get("width", WIDTH), run.get("height", HEIGHT)
    head = ({"clip": clip, "crest": c["name"], "still": c["still"], "still_sha256": sha(ROOT / c["still"]),
             "ground": "#%02X%02X%02X" % CREST_GROUND, "poster": f"dist/clips/{clip}-poster.jpg",
             "references": "named in the prompt sent to the model and kept in art/render/ltx_clips.py CRESTS (decision 70); "
                           "the prompt here leaves them out, as dist/ carries no franchise name"} if crest else
            {"clip": clip, "still": c["still"], "still_sha256": sha(ROOT / c["still"]), "place": c["place"],
             **({"source_photo": c["source_photo"]} if c.get("source_photo") else {})})
    record = {**head, "model": "LTX-2.5 distilled 22B (Lightricks/LTX-2.5-Diffusers)",
              "lane": f"huggingface.co/spaces/{run['space']}, ZeroGPU on the HF PRO quota; encoded on {ENCODER} (free CPU)",
              "mode": "image-to-video" + (" with the Cinemagraph LoRA" if "lora" in run else ""), "prompt": run["prompt"],
              **({"negative": run["negative"], "lora": f"{run['lora']} at strength {run['lora_strength']}"} if "lora" in run else {}),
              **({"pins": f"the still pinned again at latent frames {run['pins']} (LTX2ConditionPipeline keyframes)"}
                 if run.get("pins") else {}),
              "prompt_enhancer": False, "seed": seed,
              "render": f"{width}x{height}, {FRAMES} frames, {FPS} fps", "guidance": "1.0 (distilled, unguided)",
              **({} if "lora" in run else {"decoder": DECODER}),
              "loop": f"last {FADE} frames dissolved frame by frame into the first {FADE}; {FRAMES - FADE} frames",
              "seam": json.loads(seam), "frame_check": run["frame_check"], "audio": "dropped",
              "label": CREST_LABEL if crest else LABEL, "raw_sha256": sha(src), "approved": approved, "spend": spend,
              "files": files}
    (DIST / f"{clip}.json").write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps({"seam": json.loads(seam), "files": files}, indent=1))


def self_test():
    """#214: a clip and seed run twice leave two rows. check() marks the newest, the row export() reads, so export()
    accepts it; a pass on the oldest row alone is refused, and so is a lane 2 row, before the encoder. A stand-in
    frame_check and encoder: no Pillow, no network."""
    global OUT, DIST, frame_check
    saved, client = (OUT, DIST, frame_check), sys.modules.get("gradio_client")
    failed = 0

    class Encoding(Exception):
        """export() got past its frame check and called the clip Space."""

    def encoder(*_):
        raise Encoding

    def case(name, ok):
        nonlocal failed
        failed += not ok
        print("ok  " if ok else "FAIL", name)

    def exported():
        try:
            export("photonics", 11, 40, 28, "", "")
        except Encoding:
            return True
        except SystemExit:
            return False
        return False

    fake = types.ModuleType("gradio_client")
    fake.Client, fake.handle_file = encoder, str
    old = {"clip": "photonics", "seed": 11, "space": SPACE, "stats": {"largest_luma_step": 0.3}}
    new = {**old, "pins": "8,-1"}
    with tempfile.TemporaryDirectory() as tmp:
        try:
            OUT, DIST = pathlib.Path(tmp), pathlib.Path(tmp) / "dist"
            frame_check = lambda *_: {"pass": True, "camera_px": 0.0, "scales": [1.0], "lowest_correlation": 1.0,
                                      "crest_box_moved_px": None, "largest_luma_step": 0.3}
            sys.modules["gradio_client"] = fake
            save([old, new])
            check("photonics", 11)
            rows = json.loads((OUT / "runs.json").read_text())
            case("check() marks the newest of two rows", "frame_check" not in rows[0] and "frame_check" in rows[1])
            case("export() accepts the newest row's pass", exported())
            save([{**old, "frame_check": {"pass": True}}, new])
            case("export() refuses a pass on the oldest row alone", not exported())
            save([old, {"clip": "photonics", "seed": 11, "lane": "comfy", "frame_check": {"pass": True}}])
            case("export() refuses a lane 2 row before encoding", not exported())
            for n, data in (("a.webm", b"w"), ("a.mp4", b"m"), ("seam.jpg", b"s")):
                (pathlib.Path(tmp) / n).write_bytes(data)
            class Encoded:
                def __init__(self, *_):
                    pass

                def predict(self, *_, **__):
                    return (str(pathlib.Path(tmp) / "a.webm"), str(pathlib.Path(tmp) / "a.mp4"),
                            str(pathlib.Path(tmp) / "seam.jpg"), "{}")
            fake.Client = Encoded
            (OUT / f"crest-master-{CREST_SEED}.mp4").write_bytes(b"raw")
            save([{"clip": "crest-master", "seed": CREST_SEED, "space": SPACE, "prompt": "p",
                   "frame_check": {"pass": True}}])
            export("crest-master", CREST_SEED, 40, 28, "", "")
            rec = json.loads((DIST / "crest-master.json").read_text())
            case("a crest export's poster is its frame-0 poster (decision 121)",
                 rec["poster"] == "dist/clips/crest-master-poster.jpg")
            (OUT / "region-zeolite-plateau-12.mp4").write_bytes(b"raw")
            save([{"clip": "region-zeolite-plateau", "seed": 12, "space": CINE_SPACE, "prompt": "p",
                   "lora": "Lightricks/LTX-2.5-22b-LoRA-Cinemagraph", "lora_strength": 1.4, "pins": "8,-1",
                   "negative": CINE_NEGATIVE, "frame_check": {"pass": True}}])
            export("region-zeolite-plateau", 12, 40, 28, "", "")
            rrec = json.loads((DIST / "region-zeolite-plateau.json").read_text())
            case("a T2I region export uses dist/regions/ and omits empty source_photo",
                 rrec["still"] == "dist/regions/zeolite-plateau.jpg" and "source_photo" not in rrec)
        finally:
            OUT, DIST, frame_check = saved
            if client is None:
                sys.modules.pop("gradio_client", None)
            else:
                sys.modules["gradio_client"] = client
    print("ltx_clips self-test:", "all passed" if not failed else f"{failed} failed")
    return 1 if failed else 0


if __name__ == "__main__" and sys.argv[1:] == ["--self-test"]:
    sys.exit(self_test())

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("step", choices=["render", "cinemagraph", "frames", "check", "export"])
    p.add_argument("clip", choices=sorted(CLIPS) + sorted(CRESTS))
    p.add_argument("--seed", type=int, default=None, help=f"required for the painting clips; a crest's is {CREST_SEED}")
    p.add_argument("--webm-crf", type=int, default=40)
    p.add_argument("--mp4-crf", type=int, default=28)
    p.add_argument("--strength", type=float, default=None, help=f"{CINE_STRENGTH}, or {CREST_STRENGTH} for a crest")
    p.add_argument("--pins", default="", help='latent frames to pin the still at again, such as "8,-1" (decision 119)')
    p.add_argument("--approved", default="")
    p.add_argument("--spend", default="")
    p.add_argument("--lane", choices=["space", "comfy"], default="space", help="comfy: lane 2, render only")
    a = p.parse_args()
    crest = a.clip in CRESTS
    if a.seed is None and not crest:
        p.error("--seed is required for a painting clip")
    a.seed = CREST_SEED if a.seed is None else a.seed
    a.strength = (CREST_STRENGTH if crest else CINE_STRENGTH) if a.strength is None else a.strength
    if crest and a.step == "render":
        p.error("a crest loop takes the cinemagraph step (decision 93)")
    if a.lane == "comfy" and a.step != "render":
        p.error("--lane comfy runs the render step only; the Cinemagraph LoRA is on Comfy for LTX-2.3 alone")
    if a.step == "render":
        render(a.clip, a.seed, a.lane)
    elif a.step == "cinemagraph":
        cinemagraph(a.clip, a.seed, a.strength, a.pins)
    elif a.step == "frames":
        frames(a.clip, a.seed)
    elif a.step == "check":
        check(a.clip, a.seed)
    else:
        export(a.clip, a.seed, a.webm_crf, a.mp4_crf, a.approved, a.spend)
