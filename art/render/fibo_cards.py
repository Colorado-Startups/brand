"""art/render/fibo_cards.py: the brand's FIBO 2.0 art (decisions 31, 35, 37, 39, 41).

Lanes: the ZeroGPU Space paul-co-startups/brand-fibo (art/render/space/, on HF PRO's daily quota) first; Comfy Cloud's
plan credits second, with `--lane comfy` after the entry's flags (art/render/comfy_lane.py, decision 120: guarded, the
balance read before and after, no mask); Modal's included credit, an L40S, as the fallback. Weights: briaai/Fibo-2.0-dev, gated. Every image is sent to Bria's
attribution API, which keeps commercial use covered under the FIBO 2 Free plan and counts one call. Reserve the calls
first: python3 tools/fibo_budget.py reserve N. Space (R is uv run --no-project --with modal==1.6.3 --with
gradio_client==2.7.2 --with pillow python3; Modal is the same with `modal run art/render/fibo_cards.py::<entry>`):
  R art/render/fibo_cards.py edit_all --cards boulder,golden --seed 31        place art, edits of real photos
  R art/render/fibo_cards.py character --cards claudius --seed 7              project characters
  R art/render/fibo_cards.py compose_all --cards-only brand                   wordmark only -> dist/social
Place art since decision 43: R ... painted --cards golden --leans game --seed 43, then R ... places.
Region crests (decision 60): R ... region_crest --seeds 7,11, then R ... crest_export --picks <region>=<seed>,... (creatures; the symbol set used seeds 5 and 9).
Light grounds (decision 88): R ... crest --kinds white,mist --seeds 5,9,13; R ... banner --crest light --seeds 5,9;
R ... icon --kinds shield,winged --seeds 5,9; R ... sheet --symbol crest; the picks ship with R ... logo_export_light,
which runs tools/navy_point.py last (decision 82).
Region crests on light grounds (decision 89): R ... region_crest --seeds 5,9,13 (the light master crest, crest A, edited;
`--ground navy` is decision 60's record), then R ... sheet --symbol <region> --dest docs/brand-update/units/U21-sheets. Paul's finals ship with R ... crest_export.
The new regions (decision 107): R ... region_crest --regions therma-mesa,graviton-upland,neuron-basin --ground light
(retries light2, light3); Claude's picks (REGION_FINALS) ship with R ... crest_export --picks <region>=<render>,..., then
R ... sheet --symbol <region> --dest docs/brand-update/units/U21b-sheets.
Seals and icons (decision 90, U22): R ... seal --seed 9 (one flat navy seal a region, an edit of its shipped crest);
R ... icon_sheet --seed 9 (two text-to-image sheets of six icons); both ship with R ... symbols_export.
Raw renders and art/render/out/runs.json (every call's Bria attribution id and, since decision 88, its seconds) land in
art/render/out/.
"""
import base64, io, json, os, pathlib, sys, tempfile, time
import modal

app = modal.App("brand-fibo-cards")
SPACE, SIZE, STEPS, GUIDANCE = "paul-co-startups/brand-fibo", (1440, 720), 50, 5.0
VGL, EDIT_STEPS, EDIT_GUIDANCE = "briaai/Fibo-2.0-editing", 4, 1.0  # Bria's editing method (decision 41)
LANE = "modal"  # "space" when run with python3, below, or "comfy" with --lane comfy
weights = modal.Volume.from_name("fibo-weights", create_if_missing=True)
image = (modal.Image.debian_slim(python_version="3.12")
         .pip_install("diffusers>=0.42.0", "torch", "torchvision", "transformers", "accelerate", "requests", "pillow"))

# Bria's recommended text-to-image negative (Fibo-2.0-dev model card) with text, titles and watermarks added.
NEGATIVE = json.dumps({"short_description": "", "objects": [{"description": "the main subject", "texture": "smooth, featureless, plastic-like, airbrushed, no fine surface detail", "appearance_details": "soft blurred edges, simplified shapes, no fine detail"}], "background_setting": "a plain seamless studio backdrop, featureless", "lighting": {}, "aesthetics": {"artifacts": ["visible text", "caption", "title", "letters", "words", "watermark", "logo", "signage", "oversaturated colours", "neon colour cast", "overexposed highlights", "lens flare", "slight blur", "haze"]}, "photographic_characteristics": {"depth_of_field": "shallow, heavy bokeh", "focus": "soft, out of focus"}, "style_medium": "", "context": "", "artistic_style": ""})




@app.cls(image=image, gpu="L40S", timeout=1800, volumes={"/cache": weights},
         secrets=[modal.Secret.from_name("fibo-hf"), modal.Secret.from_name("fibo-bria")])
class Fibo:
    @modal.enter()
    def load(self):
        import os, torch
        from diffusers import BriaFibo2Pipeline
        from huggingface_hub import hf_hub_download
        os.environ["HF_HOME"] = "/cache"
        self.pipe = BriaFibo2Pipeline.from_pretrained("briaai/Fibo-2.0-dev", dtype=torch.bfloat16, cache_dir="/cache").to("cuda")
        self.fonts = [hf_hub_download("briaai/Fibo-2.0-dev", n, subfolder="fonts", cache_dir="/cache") for n in ("Aileron-Regular.otf", "DejaVuSans.ttf")]
        weights.commit()

    @modal.method()
    def edit(self, photo: bytes, crop: tuple, prompt: str, seed: int) -> dict:
        import os, requests, torch
        from PIL import Image
        src = Image.open(io.BytesIO(photo)).convert("RGB")
        w, h = src.size
        src = src.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h))).resize(SIZE, Image.LANCZOS)
        img = self.pipe(prompt=prompt, negative_prompt=NEGATIVE_EDIT, image=src, num_inference_steps=STEPS, guidance_scale=GUIDANCE,
                        fonts=self.fonts, generator=torch.Generator("cuda").manual_seed(seed)).images[0]
        return self._attribute(img)

    def _attribute(self, img) -> dict:
        import os, requests
        buf = io.BytesIO(); img.save(buf, "PNG"); png = buf.getvalue()
        r = requests.post("https://engine.prod.bria-api.com/v2/image/attribution/by_image",
                          headers={"api_token": os.environ["BRIA_API_KEY"], "Content-Type": "application/json"},
                          json={"image": base64.b64encode(png).decode(), "model": "image_fibo:2", "agent": "colorado-startups-brand", "sync": True},
                          timeout=120)
        return {"png": png, "attribution_status": r.status_code, "attribution": r.json().get("request_id") if r.ok else r.text[:200]}

    @modal.method()
    def render(self, prompt: str, seed: int) -> dict:
        import torch
        img = self.pipe(prompt=prompt, negative_prompt=NEGATIVE, width=SIZE[0], height=SIZE[1], num_inference_steps=STEPS, guidance_scale=GUIDANCE, fonts=self.fonts,
                        generator=torch.Generator("cuda").manual_seed(seed)).images[0]
        return self._attribute(img)


NEGATIVE_EDIT = json.dumps({"short_description": "", "objects": [], "background_setting": "", "lighting": {}, "aesthetics": {}, "photographic_characteristics": {}, "style_medium": "", "context": "", "artistic_style": ""})

# Place art (Paul, 2026-11-13): each real landmark blended with its paired city from the influences (decision 30),
# so a viewer sees both at once ("that's the Flatirons, and that's the dragon city"). Borrowed and blended, never a
# copy: the archetype's cues, with no crest, emblem, exact building or name from any franchise.
#   Boulder (Photon Mountain)       Flatirons      + Valdrakken + Rivendell          dragons and elves
#   Golden (Photon Mountain)        Table Mountain + Ironforge  + Erebor             dwarves and gnomes, the School of Mines
#   Denver (Photon Mountain)        skyline        + Stormwind  + Edoras             men
#   Fort Collins (Plasma Prairie)    Poudre Canyon  + Gnomeregan + the Shire          gnomes and hobbits
# (decisions 39 and 40)
DRAGONS = ("a single luminous city of elves and dragon-folk built onto the mountain in one shared style: pale stone and "
           "gold, flowing leaf-like arches, slender towers with gold domes and teal and crimson roofs, elven halls and slender "
           "bridges over small waterfalls, wide stone terraces and landing platforms; high elves with long fair hair in flowing "
           "robes and dragon-folk (upright, horned, scaled humanoids with small wings) walking the terraces and bridges; and "
           "only three massive dragons: a huge long serpentine green dragon without wings flying in a great S-curve through "
           "the sky above the slabs, its horned, bearded head and face clearly visible and its tail tapering to a fine tip, a "
           "great winged dragon with scales the red-brown and ochre of the Flatirons sandstone perched on a slab, and a "
           "white-and-gold winged dragon glowing softly with light; a refuge of learning, majestic, warm and welcoming")
DWARVES = ("a colossal dwarven mountain kingdom carved into the heart of the mountain: a gigantic gate of angular, square-cut "
           "dwarven stonework set deep into the rock, flanked by two colossal stone statues of bearded dwarf kings leaning "
           "on great war hammers, a clear stream flowing out from beneath the gate, a broad stone stairway and causeway "
           "climbing to it, massive iron-banded doors standing open with warm golden light and glints of gold pouring out, "
           "heavy square towers and terraced halls climbing the rock face with rows of warm golden windows, mine headframes "
           "and ore carts, gnome clockwork lifts and brass gears beside the gate, braziers and small torches, plain crimson "
           "and gold banners, light snow on the ledges, all carved from the mountain's own rock; warm and welcoming, no large fire")
HUMANS = ("one grand citadel of men that blends two styles into a single building: a white stone keep with square towers "
          "and deep blue slate roofs, whose great central hall is built of carved timber with a shining golden roof and "
          "horse-head gables, standing on a green hill on the plain in front of the city, with stone bridges, horses and "
          "riders on the open plain, plain blue, green and gold banners and warm lamplit windows; majestic, sturdy and welcoming")
GRYPHONS = ("a high dwarven aerie on the mountain: halls and towers of stone and timber carved into the upper cliffs, great "
            "stone roosts where gryphons nest and launch; dwarves with braided beards and gnomes in goggles walking the timber "
            "walkways, terraces and rope bridges, clearly visible; four gryphons in flight, each a four-legged beast with the "
            "head, wings and front talons of an eagle and the tawny body, hind legs and tufted tail of a lion, and two giant "
            "golden eagles with all-dark-brown plumage and golden napes; no other birds; small gnome flying machines and "
            "gyrocopters circling, rope lifts and wooden platforms, warm windows and braziers, plain green and gold banners; "
            "adventurous and welcoming")
GNOMES = ("a bright village of gnome science and hobbit homes along both canyon walls: brass and steel workshops with round "
          "porthole windows, great gears and water wheels turned by the river, pipes, catwalks and lifts spanning the canyon, "
          "glowing teal-blue energy cores, small gyrocopters, and lower down round green and yellow doors set into grassy "
          "banks, flower and vegetable gardens, a stone bridge over the river and a cosy inn with warm windows; clever, "
          "homely and welcoming")


def place(photo, crop, city, where, extra, landmark, background):
    return {"photo": photo, "crop": crop,
            "edit_instruction": f"Blend in {city}, built into {where}. {extra} Change the light to golden hour with a deep navy upper sky fading to gold at the horizon. Keep {landmark} exactly as it is and clearly recognisable. Add no text, letters or signs.",
            "scene": {
                "short_description": f"{background.split(':')[0]} at golden hour, blended with a fantasy city built into the landscape",
                "objects": [{"description": city, "location": where, "relationship": "built into the real place, which stays recognisable", "relative_size": "very large within frame"}],
                "background_setting": background,
                "lighting": {"conditions": "golden hour, warm golden window light from the city", "direction": "low sun from the left, warm light from the windows", "shadows": "long and warm"},
                "aesthetics": {"composition": "wide 2:1 landscape, the landmark and the city centred, calm sky across the top", "color_scheme": "deep navy upper sky (#001970) fading to warm gold (#ffd100), the place's own colours, dark pine green (#245d38), warm golden window light", "mood_atmosphere": "grand, warm, welcoming, inviting"},
                "photographic_characteristics": {"depth_of_field": "deep", "focus": "sharp throughout", "camera_angle": "eye-level", "lens_focal_length": "standard"},
                "style_medium": "photograph, photorealistic", "text_render": [],
                "context": "fantasy place art for a Colorado founders community; the image contains no text",
                "artistic_style": "photorealistic, cinematic"}}


# Colorado Springs retired its legacy fantasy entry under decision 110; it renders through SOLARPUNK_CITIES["springs"] instead.
EDITS = {
    "boulder": place("flatirons-2007-pd.jpg", (0.07, 0.22, 1.0, 0.84), DRAGONS,
                     "the mountain between and below the tilted Flatirons slabs, with dragons perched on top of the slabs",
                     "Remove the stadium floodlight tower at the left edge. Show only three dragons, none black; the green serpent dragon flies in the sky with its whole body, head and face visible, like the creature in the second reference image.",
                     "the Flatirons' tilted red-brown rock slabs and the mountain's outline",
                     "the Flatirons above Boulder, Colorado: tilted red-brown sandstone slabs on the forested east face of Green Mountain, with leafy trees in the foreground"),
    "golden": place("table-mountains-golden-ccby.jpg", (0.1, 0.05, 0.9, 0.79), DWARVES,
                    "the steep flank of South Table Mountain on the right, below its basalt cap",
                    "Replace the golf course in the foreground with natural grassland and sandstone.",
                    "both mesas' flat basalt-capped outlines",
                    "North and South Table Mountains above Golden, Colorado: two flat-topped mesas with dark basalt caps and grassy slopes, sandstone outcrops in the foreground"),
    "denver": place("denver-skyline-usfws-pd.jpg", (0.4, 0.25, 1.0, 0.701), HUMANS,
                    "the green plain in front of the downtown skyline, so the city's towers stay clearly visible behind it",
                    "Build one citadel only, never two separate castles, and keep the downtown towers clearly visible behind it. Keep the golden cottonwood trees and the grassland in the foreground.",
                    "the Front Range mountains behind the city",
                    "Downtown Denver, Colorado: the city's towers on the plain, with the Front Range mountains rising behind and golden cottonwoods in the foreground"),
    "fortcollins": place("poudre-canyon-greyrock-ccby.jpg", (0.0, 0.15, 1.0, 0.8167), GNOMES,
                         "both walls of the canyon, with a clear mountain river running along the canyon floor",
                         "Add the river along the canyon floor.",
                         "the canyon's rocky walls, its ridgelines and its pines",
                         "Poudre Canyon west of Fort Collins, Colorado: steep granite canyon walls with ponderosa pines and a far ridge"),
}
# From scratch (decision 42), following Bria's FIBO 2.0 prompting guidance (docs.bria.ai/vgl, Bria-AI/vgl best
# practices): each element named with its look and action, counts stated, "keep everything else unchanged". A mask
# freezes the real landmark: `keep` is the landmark's outline as fractions of the crop (black, kept exactly); the
# rest is white and may change. Creatures the model cannot draw from words get a second, unmasked pass from an
# original reference image (`creatures`), the way Bria's own editing Space takes references as <image_2>.
SCRATCH = {
    "boulder": "In the masked areas, add a luminous city of high elves and dragon-folk on the forested slopes and meadow below the Flatirons: terraces of pale stone with gold domes and slender towers with teal and crimson roofs, graceful elven halls with tall pointed arches and leaf-like carvings, arched stone bridges over small waterfalls, and wide landing platforms. On the bridges and terraces, add a few high elves with long fair hair in flowing ivory and green robes, walking, and a few dragon-folk, upright horned scaled humanoids with small folded wings, walking among them. Add one great winged dragon with red-brown and ochre scales like the sandstone, perched on a platform at the right, and one white-and-gold winged dragon glowing softly with light, gliding in the sky. Turn the sky to warm late-afternoon gold fading to deep navy at the top. Keep everything else unchanged, especially the Flatirons rock slabs and the mountain.",
    "golden": "In the masked areas, carve a colossal dwarven kingdom into the lower flank of South Table Mountain on the right: a gigantic gate of angular, square-cut stone with iron-banded doors standing open and warm golden light inside, flanked by two colossal stone statues of helmeted dwarf kings with braided beards, each leaning on a great war hammer, a broad stone stairway climbing to the gate, a clear stream flowing out from beneath it, terraced halls with rows of warm windows, mine headframes, ore carts on rails and brass gnome lifts beside the gate, and plain crimson and gold banners. Add a few dwarves with braided beards and a few gnomes in goggles working by the carts. Replace the golf course and houses in the foreground with natural grassland and sandstone. Turn the sky to warm late-afternoon gold fading to deep navy at the top. Keep everything else unchanged, especially both flat-topped mesas and their basalt caps.",
    "denver": "In the masked areas, on a green hill in the right foreground in front of the city, add one grand citadel that blends two styles into a single building: a white stone keep with square towers and deep blue slate roofs, whose great central hall is carved timber with a shining golden roof and horse-head gables. Add a stone road winding up to it, plain blue, green and gold banners, and a few riders on horses on the open grassland in the foreground. Keep the downtown towers, the mountains and the golden cottonwood at the left exactly as they are and clearly visible. Keep everything else unchanged.",
    "fortcollins": "In the masked areas, add a village of gnome science and hobbit homes along the canyon floor and lower slopes: brass and steel workshops with round porthole windows, great gears and a water wheel turned by a clear mountain river running down the canyon floor, pipes, catwalks and a small lift, softly glowing teal energy cores, and among them round green and yellow doors set into grassy banks, flower and vegetable gardens, a stone bridge over the river and a cosy inn with warm windows. Add a few gnomes in goggles and a few barefoot hobbits with curly hair walking the paths, and two small gnome gyrocopters in the sky. Turn the sky to warm late-afternoon gold fading to deep navy at the top. Keep everything else unchanged, especially the canyon walls and the far ridge.",
}
KEEP = {"boulder": [[0, 0.58], [0.1, 0.56], [0.2, 0.48], [0.3, 0.42], [0.42, 0.36], [0.5, 0.33], [0.62, 0.32], [0.7, 0.34], [0.78, 0.4], [0.8, 0.55], [0.8, 0.66], [0.6, 0.68], [0.4, 0.68], [0.2, 0.7], [0, 0.7]], "golden": [[0, 0.37], [0.15, 0.35], [0.4, 0.37], [0.58, 0.42], [0.65, 0.36], [0.7, 0.35], [1.0, 0.37], [1.0, 0.46], [0.62, 0.46], [0.58, 0.56], [0, 0.56]], "denver": [[0, 0.05], [1.0, 0.05], [1.0, 0.45], [0.72, 0.45], [0.72, 0.8], [0, 0.8]], "fortcollins": [[0, 0], [0.12, 0.02], [0.2, 0.2], [0.3, 0.35], [0.4, 0.48], [0.55, 0.48], [0.65, 0.55], [0.75, 0.42], [0.9, 0.38], [1, 0.38], [1, 0.6], [0, 0.6]]}
CREATURES = {
    "boulder": ("serpent", "Put the long green serpent dragon from <image_2> into the sky of <image_1>, flying in a great S-curve above the Flatirons with its horned head and face clearly visible and its tail tapering to a fine tip. Keep everything else in <image_1> unchanged."),
}
for c in EDITS:
    EDITS[c]["edit_instruction"], EDITS[c]["keep"] = SCRATCH[c], KEEP[c]
REFS = {
    "stonewyrm": ("A colossal legless stone serpent, no legs and no claws: its body is a single line of about ten huge rounded "
                  "grey boulders, each as big as a house, joined one after another like beads on a string and tapering to the "
                  "tail, with thin slivers of glowing gold ore running through every boulder; its head is one great blocky "
                  "boulder with a wide jaw and small glowing gold eyes. It arcs up out of rocky ground. Hand-painted "
                  "high-fantasy illustration, bold warm colours, plain golden-hour sky background.", 29),
    "serpent": ("A colossal long serpentine green dragon without wings flying in a sweeping S-curve across a golden-hour sky, its "
                "horned, bearded head and fierce face clearly visible in three-quarter view, mossy green scales with a pale gold "
                "belly, four small clawed legs, the long body tapering to a fine tail tip. Photorealistic epic fantasy, sharp "
                "detail, plain sky background.", 11),
    "gryphon": ("A majestic gryphon in flight against a clear golden-hour sky, full body side view: a four-legged creature with "
                "the head, feathered neck, broad wings and front talons of a golden eagle, and the tawny furred body, muscular "
                "hind legs with paws and long tufted tail of a lion. Photorealistic wildlife photograph, sharp detail, plain sky "
                "background.", 7),
}


def fibo_map(method, args):
    """Fibo.<method> over args: Modal under `modal run`, else the ZeroGPU Space, which returns the same dict."""
    if LANE == "modal":  # Modal's Fibo.edit takes no reference
        return getattr(Fibo(), method).starmap([a[:4] for a in args] if method == "edit" else args)
    if LANE == "comfy":  # lane 2: Comfy's FIBO 2.0 nodes take no mask, so a masked edit stays on the Space
        import comfy_lane
        args = list(args)
        if method == "edit" and any(a[5] for a in args):
            raise SystemExit("comfy lane: this entry keeps a masked landmark; run it on the Space lane")
    import httpx
    from gradio_client import Client, handle_file
    from PIL import Image
    client = Client(SPACE)  # the hf CLI's signed-in account, so its PRO quota
    def call(a):
        t0 = time.monotonic()  # wall seconds per step (decision 88): Bria's VGL Space, then ours, which spends the quota
        t1 = t0
        if method == "edit":  # Bria's method: its VGL step writes the edit JSON from the instruction, then edit-turbo
            photo, crop, prompt, seed, ref, keep, *rest = a
            size = rest[0] if rest else SIZE
            src = Image.open(io.BytesIO(photo))
            if src.mode in ("RGBA", "LA", "P"):  # a transparent logo: flatten onto white so the edit sees its shapes
                src = src.convert("RGBA"); ground = Image.new("RGB", src.size, (255, 255, 255))
                ground.paste(src, mask=src.split()[-1]); src = ground
            src = src.convert("RGB"); w, h = src.size
            src = src.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h))).resize(size, Image.LANCZOS)
            path = tempfile.NamedTemporaryFile(suffix=".png", delete=False).name; src.save(path)
            mask = None
            if keep:  # white may change, black (the landmark) is kept; feathered so the seam blends
                from PIL import ImageDraw, ImageFilter
                m = Image.new("L", size, 255); ImageDraw.Draw(m).polygon([(x * size[0], y * size[1]) for x, y in keep], fill=0)
                mask = tempfile.NamedTemporaryFile(suffix=".png", delete=False).name; m.filter(ImageFilter.GaussianBlur(12)).save(mask)
            vgl = Client(VGL)  # Bria's public Space; its /vgl runs on Bria's token and no GPU
            def upload(p):
                r = httpx.post(vgl.upload_url, files=[("files", (pathlib.Path(p).name, open(p, "rb"), "image/png"))], headers=vgl.headers, timeout=60)
                r.raise_for_status(); return r.json()[0]
            edit = vgl.predict(json.loads(prompt)["edit_instruction"], upload(path), upload(ref) if ref else None, None, None,
                               upload(mask) if mask else None, max(seed, 1), api_name="/vgl")["json_instruction"]
            style = json.loads(prompt).get("style")
            if style:  # set the style fields directly rather than leaving them to the VGL step's paraphrase
                edit = json.loads(edit) if isinstance(edit, str) else dict(edit)
                for k, v in style.items():
                    edit[k] = {**edit[k], **v} if isinstance(v, dict) and isinstance(edit.get(k), dict) else v
            edit = edit if isinstance(edit, str) else json.dumps(edit, ensure_ascii=False)
            t1 = time.monotonic()
            if LANE == "comfy":
                png, status, attribution, info = comfy_lane.fibo(client, edit, "", seed, size, EDIT_STEPS, EDIT_GUIDANCE,
                                                                 [path] + ([ref] if ref else []))
            else:
                png, status, attribution = client.predict(handle_file(path), "[0,0,1,1]", handle_file(ref) if ref else None,
                                                          handle_file(mask) if mask else None, edit, "", seed,
                                                          *size, EDIT_STEPS, EDIT_GUIDANCE, api_name="/edit")
        else:
            prompt, seed, *rest = a  # rest: the size, then a negative in place of NEGATIVE (the icon sheets)
            negative, size = rest[1] if len(rest) > 1 else NEGATIVE, rest[0] if rest else SIZE
            if LANE == "comfy":
                png, status, attribution, info = comfy_lane.fibo(client, prompt, negative, seed, size, STEPS, GUIDANCE)
            else:
                png, status, attribution = client.predict(prompt, negative, seed, *size, STEPS, GUIDANCE, api_name="/render")
        t2 = time.monotonic()
        if LANE == "comfy":  # the lane's own row: prompt id and the balance before and after
            log_runs(pathlib.Path(__file__).parent / "out", [{**info, "method": method, "seed": seed, "attribution": attribution}])
            return {"png": png, "attribution_status": status, "attribution": attribution,
                    "seconds": {"vgl": round(t1 - t0, 1), "comfy": info["seconds"]}}
        return {"png": pathlib.Path(png).read_bytes(), "attribution_status": int(status), "attribution": attribution,
                "seconds": {"vgl": round(t1 - t0, 1), "space": round(t2 - t1, 1)}}
    return map(call, args)


def log_runs(out, entries):
    runs = out / "runs.json"
    rows = (json.loads(runs.read_text()) if runs.exists() else []) + entries
    runs.write_text("[\n" + ",\n".join(json.dumps(r) for r in rows) + "\n]\n")


@app.local_entrypoint()
def edit_all(cards: str = "boulder,golden,denver,fortcollins", seed: int = 11):
    here = pathlib.Path(__file__).parent
    out = here / "out"; out.mkdir(exist_ok=True)
    names = cards.split(",")
    args = [((here / "src" / EDITS[c]["photo"]).read_bytes(), EDITS[c]["crop"],
             json.dumps({**EDITS[c]["scene"], "edit_instruction": EDITS[c]["edit_instruction"]}, ensure_ascii=False), seed,
             None, EDITS[c].get("keep")) for c in names]
    for c, res in zip(names, fibo_map("edit", args)):  # each row logged as it lands, so a failed later call loses none
        (out / f"{c}-edit-{seed}.png").write_bytes(res["png"])
        log_runs(out, [{"card": c, "seed": seed, "mode": "edit", "photo": EDITS[c]["photo"], "attribution_status": res["attribution_status"], "attribution": res["attribution"]}])
        print(c, seed, "edit attribution", res["attribution_status"])
        if c in CREATURES and LANE != "modal":  # pass 2: the referenced creatures, on pass 1's image
            (out / f"{c}-edit-{seed}-pass1.png").write_bytes(res["png"])  # kept, so a weak pass 2 reruns alone
            ref, instruction = CREATURES[c]
            res = next(iter(fibo_map("edit", [(res["png"], [0, 0, 1, 1], json.dumps({"edit_instruction": instruction}), seed,
                                                str(here / "refs" / f"{ref}.png"), None)])))
            (out / f"{c}-edit-{seed}.png").write_bytes(res["png"])
            log_runs(out, [{"card": c, "seed": seed, "mode": "edit-creatures", "ref": ref, "attribution_status": res["attribution_status"], "attribution": res["attribution"]}])
            print(c, seed, "creatures attribution", res["attribution_status"])


# Painted (decision 43, test): the whole photo repainted in one light, no mask, so the landmark and the fantasy share
# one style. One hero structure at huge scale carved into the landmark, a few tiny figures for scale, and the
# atmosphere spelled out. Two leans per place: "film" (grand, misty, naturalistic) and "game" (hand-painted,
# bold, stylized). Styles are described, never named.
LEANS = {
    "wow": "",

    "wowlike": ("Repaint this whole photo as hand-painted MMO game concept art in a stylized, heroic, slightly cartoony look: "
                "chunky exaggerated proportions, massive oversized architecture with thick stone walls, giant rivets, huge "
                "ornamental trims and bold geometric carvings, bold saturated jewel-tone colours, painterly hand-painted "
                "textures with soft highlights, stylized foliage in big leaf clumps, and warm glowing magical light, one "
                "consistent light across the whole scene."),
    "film": ("Repaint this whole photo as an epic fantasy matte painting in the grand, naturalistic style of classic fantasy "
             "film concept art: muted earthy colours, soft golden evening light with long shadows, mist in the low ground and "
             "depth haze toward the horizon, painterly brushwork, one consistent light across the whole scene."),
    "game": ("Repaint this whole photo as a hand-painted high-fantasy illustration in a stylized video-game look: bold "
             "saturated colours, chunky slightly exaggerated shapes, painterly hand-painted textures, warm magical evening "
             "light with glowing highlights, one consistent light across the whole scene."),
}
STYLE = {
    "wow": {"style_medium": "digital illustration", "artistic_style": "World of Warcraft, hand-painted, stylized"},
}
PLACE_STYLE = {  # context names the game and the transformation; aesthetics merges into the VGL step's own
    "boulder": {"context": "World of Warcraft game environment concept art: Boulder's Flatirons transformed into a night elf "
                           "and Rivendell elven city",
                "aesthetics": {"color_scheme": "night elf purples and teals with moonlit silver, golden leaves and red-brown "
                                               "sandstone", "mood_atmosphere": "epic, magical, serene"}},
    "golden": {"context": "World of Warcraft game environment concept art: Golden's Table Mountain transformed into an "
                          "Ironforge and Erebor dwarven kingdom",
               "aesthetics": {"color_scheme": "warm stone greys, bronze, gold and forge orange with crimson banners",
                              "mood_atmosphere": "epic, mighty, bustling"}},
    "denver": {"context": "World of Warcraft game environment concept art: Denver transformed into a Stromgarde and Edoras "
                          "kingdom of men",
               "aesthetics": {"color_scheme": "white stone, royal blue and gold with green fields and golden trees",
                              "mood_atmosphere": "epic, noble, lively"}},
    "fortcollins": {"context": "World of Warcraft game environment concept art: Poudre Canyon transformed into a New "
                               "Tinkertown and Shire village",
                    "aesthetics": {"color_scheme": "brass, copper and glowing teal with garden greens and bright flowers",
                                   "mood_atmosphere": "epic, whimsical, cheerful"}},
}
# Named models (decision 44): with the "wow" lean, each place's prompt also names what it blends, so the model lands
# on the games' look instead of generic fantasy. Names stay in art/ prompts; nothing shipped carries them.
NAMES = {}  # superseded: the names now live in the body of each PAINTED prompt
PAINTED = {  # place, then people, then two small accents (decisions 43 and 44); heroes are kept for later
    "boulder": ("Transform this into World of Warcraft game art: the Flatirons above Boulder become a night elf and Rivendell "
                "elven city. Keep the five huge flat red-brown sandstone slabs tilted steeply back against the forested "
                "mountain exactly in their shapes and places, and keep the mountain's outline. Build a grand World of "
                "Warcraft night elf city in the style of Darnassus and Mount Hyjal, blended with The Lord of the Rings' "
                "Rivendell: curved organic halls with sweeping purple and teal roofs, carved wood and pale stone arches, "
                "moonwells glowing silver-blue, lantern-lit bridges and waterfalls between the slabs, and one colossal World "
                "Tree with silver bark and golden leaves on the ridge behind. Fill it with dozens of elves, World of Warcraft "
                "night elves blended with The Lord of the Rings' Noldor: tall, long swept-back ears, lavender-tinted skin, "
                "silver or midnight-blue hair, night elf armour and flowing Rivendell robes, bare heads. Small in the sky: two "
                "dragons of World of Warcraft's green dragonflight and two hippogryphs with golden-eagle heads and antlers. "
                "Golden evening light with the first stars. Remove the stadium floodlight tower.", None),
    "golden": ("Transform this into World of Warcraft game art: Table Mountain above Golden becomes an Ironforge and Erebor "
               "dwarven kingdom. Keep both flat-topped mesas with their dark basalt caps exactly in their shapes and places. "
               "Carve into the right-hand mesa's cliff a colossal World of Warcraft Ironforge gate blended with The Lord of "
               "the Rings' Erebor: massive square-cut stone, two giant dwarf king statues with war hammers, bronze and gold "
               "trim, tiers of halls with forge-orange windows, a river flowing from the gate and a busy stone causeway. "
               "Fill it with dozens of World of Warcraft Ironforge dwarves blended with The Lord of the Rings' dwarves: "
               "stocky, huge braided beards, oversized armoured shoulders and hands, with a few gnomes, hauling ore carts "
               "and trading at market stalls. Small accents: far off on a slope one legless stone wyrm like the creature in "
               "<image_2>, made of rounded grey boulders with slivers of gold, and two dwarven steam tanks with spinning "
               "drill heads on the causeway. Replace the golf course and town with wild grassland, rocks and the river. "
               "Crimson and gold dwarven banners.", "stonewyrm"),
    "denver": ("Transform this into World of Warcraft game art: downtown Denver becomes a Stromgarde and Edoras kingdom of "
               "men. Keep downtown Denver's skyscrapers clearly visible behind, and the mountains and the golden cottonwood "
               "trees, exactly in their shapes and places. On a green hill in front of the city build a World of Warcraft "
               "human city in the style of Stromgarde and Stormwind, blended with The Lord of the Rings' Edoras: white stone "
               "walls and round towers with blue slate roofs and gold trim around one great golden-roofed timber hall with "
               "horse-head gables, timber-framed houses and a busy market. Fill it with dozens of World of Warcraft humans "
               "blended with The Lord of the Rings' Rohirrim: knights in heavy plate with big pauldrons and blue and gold "
               "tabards, townsfolk with braided hair and green cloaks, and a few dwarves. Small accents: knights riding "
               "white horses whose barding glows with golden Light up the road, and two white gryphons with bald-eagle heads "
               "in the sky. Blue and gold banners.", None),
    "fortcollins": ("Transform this into World of Warcraft game art: Poudre Canyon becomes a New Tinkertown and Shire village. "
                    "Keep the canyon's rocky walls, its pines and the far ridge exactly in their shapes and places. Along "
                    "the canyon floor build a World of Warcraft gnome town in the style of New Tinkertown and Gnomeregan, "
                    "blended with The Lord of the Rings' Shire: brass and copper workshops with cogs, pipes, rockets and "
                    "glowing teal energy cores, a big water wheel on a clear river, and round green and yellow hobbit doors "
                    "in grassy banks, gardens and stone bridges. Fill it with dozens of World of Warcraft gnomes blended "
                    "with The Lord of the Rings' hobbits: tiny, big pointed ears and noses, wild colourful hair, goggles, "
                    "bare furry feet and bright waistcoats. Small accents: a few World of Warcraft mechanical dragonlings in "
                    "the air and two gnome mechanostriders ridden along the path.", None),
}


# Card-only clause (v3.1.1, decision 57): compose() sets the name top left, where seed 51's dragons sat (after-audit). It describes
# the sky only. A first wording that called the picture "a banner with a title" made FIBO paint the game's logo text
# there, so sky mode also forces text_render empty in the edit JSON.
CARD_SKY = {
    "boulder": ("Keep the upper-left part of the sky, across the left 60 percent of the picture and its top third, calm and "
                "open: a smooth evening sky with a few soft clouds and nothing in it. The dragons and hippogryphs fly only "
                "in the right third of the sky, and the World Tree stands on the ridge at the far right."),
}


@app.local_entrypoint()
def painted(cards: str = "golden,boulder", leans: str = "film,game", seed: int = 43, sky: str = ""):
    """One unmasked edit per place and lean: LEANS[lean] + PAINTED[place]; writes out/<place>-<lean>-<seed>.png.
    --sky yes adds CARD_SKY[place] for a social card and writes out/<place>-<lean>sky-<seed>.png instead."""
    here = pathlib.Path(__file__).parent
    out = here / "out"; out.mkdir(exist_ok=True)
    jobs = [(c, l) for c in cards.split(",") for l in leans.split(",")]
    args = [((here / "src" / EDITS[c]["photo"]).read_bytes(), EDITS[c]["crop"],
             json.dumps({"edit_instruction": LEANS[l] + " " + PAINTED[c][0] + (" " + NAMES[c] if c in NAMES and l == "wow" else "")
                         + (" " + CARD_SKY[c] if sky else ""),
                         "style": {**STYLE[l], **PLACE_STYLE.get(c, {}), **({"text_render": []} if sky else {})} if l in STYLE else None},
                        ensure_ascii=False), seed,
             str(here / "refs" / f"{PAINTED[c][1]}.png") if PAINTED[c][1] else None, None) for c, l in jobs]
    for (c, l), res in zip(jobs, fibo_map("edit", args)):
        kind = l + ("sky" if sky else "")
        (out / f"{c}-{kind}-{seed}.png").write_bytes(res["png"])
        log_runs(out, [{"card": c, "seed": seed, "mode": f"painted-{kind}", "photo": EDITS[c]["photo"], "attribution_status": res["attribution_status"], "attribution": res["attribution"]}])
        print(c, kind, seed, "painted attribution", res["attribution_status"])


@app.local_entrypoint()
def reference(names: str = "serpent,gryphon"):
    """Render REFS (text to image, attributed) into art/render/refs/<name>.png; edit_all reads them from there."""
    here = pathlib.Path(__file__).parent
    out, refs = here / "out", here / "refs"; out.mkdir(exist_ok=True); refs.mkdir(exist_ok=True)
    picked = names.split(",")
    scenes = [json.dumps({"short_description": REFS[n][0], "objects": [], "background_setting": "a plain golden-hour sky",
                          **{k: CHAR_STYLE[k] for k in ("lighting", "photographic_characteristics", "text_render")},
                          "style_medium": "photograph, photorealistic", "context": "a reference image of one creature; no text",
                          "artistic_style": "photorealistic"}, ensure_ascii=False) for n in picked]
    for n, res in zip(picked, fibo_map("render", [(sc, REFS[n][1]) for n, sc in zip(picked, scenes)])):
        (refs / f"{n}.png").write_bytes(res["png"])
        log_runs(out, [{"card": f"ref-{n}", "seed": REFS[n][1], "mode": "reference", "attribution_status": res["attribution_status"], "attribution": res["attribution"]}])
        print(n, "reference attribution", res["attribution_status"])


# Each project repo's card is its own character (Paul, 2026-11-13). Borrow and blend: the look of the named
# influences (decision 30) mixed with Colorado, never a copy of one character, emblem or signature item.
CHAR_STYLE = {
    "lighting": {"conditions": "warm golden-hour light with a soft rim light on the character", "direction": "key light from the right, warm fill from below", "shadows": "soft and warm"},
    "photographic_characteristics": {"depth_of_field": "medium, background softly detailed", "focus": "sharp on the character", "camera_angle": "eye-level", "lens_focal_length": "portrait"},
    "style_medium": "cinematic fantasy character key art, highly detailed realistic digital painting", "text_render": [],
    "context": "a social media preview card for an open-source project; text is added later, so the image contains no text, letters, logos, emblems or signage",
    "artistic_style": "epic fantasy, painterly realism, rich detail, warm and heroic",
}
CHARACTERS = {
    "claudius": {
        "short_description": "Claudius, a gnome engineer and loyal companion, in a cosy gnome workshop in a green Colorado river canyon",
        "objects": [{"description": "a small, sturdy, kind-faced gnome engineer and loyal companion with large pointed ears, a big friendly nose, curly sandy-brown hair and a short trimmed beard, brass goggles pushed up on his forehead, a brass mechanical gauntlet on his right hand, rolled-up sleeves and a leather waistcoat, a tool belt of small brass gadgets, a travelling pack with a coil of grey rope and a small cooking pan hanging from it, holding up a thin slate of glowing blue light with lines of light flowing across it, a helpful agent at work, a warm, steady, loyal smile",
                     "location": "right half, waist up", "relationship": "the hero of the frame, in his workshop", "relative_size": "large within frame"}],
        "background_setting": "a cosy gnome workshop built into a green river canyon: a round wooden door and round windows, brass gears, pipes and softly glowing teal energy cores, a small vegetable garden, warm lamplight, the canyon wall and pines beyond",
        "aesthetics": {"composition": "wide 2:1; the gnome in the right half; the left 45 percent is the calm, softly lit depth of the workshop and canyon", "color_scheme": "deep navy shadows (#001970), warm gold lamplight (#ffd100), brass, garden green, the blue glow of the slate and teal cores", "mood_atmosphere": "warm, loyal, clever, homely"},
        **CHAR_STYLE},
    "link": {
        "short_description": "Linken, a cobalt-tunic elf scout hero, on a trail in the red-rock foothills of Colorado",
        "objects": [{"description": "a nimble young adult male elf scout hero with pointed ears, tousled golden-blond hair, bright cobalt-blue eyes and a friendly confident smile, a textured cobalt-blue adventure cap and beaded headband with trailing blue cloth tail, a stitched cobalt-blue tunic with cream geometric sleeve trim, a laced cream inner collared shirt, dark-brown leather crossbody straps with brass buckles, an ornate crimson carved belt with brass buckle, and carved brown leather gauntlets with red cuffs",
                     "location": "right half, three-quarter figure", "relationship": "the hero of the frame, on the trail", "relative_size": "large within frame"}],
        "background_setting": "Colorado's Front Range foothills: red-rock dirt trail, golden autumn aspens, dark pines, and snow-capped distant peaks beneath a wide open sky",
        "aesthetics": {"composition": "wide 2:1; the elf scout hero in the right half; the left 45 percent is open sky above soft distant foothills", "color_scheme": "deep royal-blue upper sky (#001970) fading to warm gold (#ffd100), cobalt blue, cream, crimson leather, red rock, aspen gold", "mood_atmosphere": "adventurous, welcoming, bright, heroic"},
        **CHAR_STYLE},
    "legallas": {
        "short_description": "Legallas, an elf ranger, in a golden aspen grove below snowy Colorado peaks",
        "objects": [{"description": "a tall, graceful elf ranger with long straight platinum-blond hair, long elegant swept-back pointed ears and a calm, keen face, fitted crimson-and-gold ranger armour with burnished gold leaf-shaped plates, a grey-green elven travelling cloak fastened with an aspen-leaf clasp, an ornate recurved longbow of pale wood with gold fittings, a quiver of white-fletched arrows, twin long white-handled knives crossed at his back, a slim leather scroll case at the hip",
                     "location": "right half, waist up", "relationship": "the hero of the frame, among the aspens", "relative_size": "large within frame"}],
        "background_setting": "a high Colorado aspen grove in autumn gold, white trunks, snow-capped Front Range peaks beyond",
        "aesthetics": {"composition": "wide 2:1; the ranger in the right half; the left 45 percent is soft gold aspens and sky", "color_scheme": "deep navy upper sky (#001970), aspen gold (#ffd100), crimson and gold armour, grey-green cloak, white aspen bark", "mood_atmosphere": "graceful, vigilant, noble"},
        **CHAR_STYLE},
    "open-light": {
        "short_description": "Rayla Sunstrider, a bright Solarpunk Frontier open-model scavenger-inventor mascot holding a glowing Aspen Gold solar photon blade in sunlit Colorado red-rock country",
        "objects": [{"description": "an athletic young woman scavenger-inventor with warm determined eyes and a welcoming confident smile, her dark brown hair pulled back in braided half-up knots, wearing sunlit white and warm sandstone desert-alpine layered cloth wraps, a belted tunic, leather arm wraps and a canvas satchel strap across her shoulder, holding a sleek brushed-steel hilt emitting a luminous glowing Aspen Gold (#FFD100) solar photon energy blade diagonally across her shoulder, bright warm sunlit highlights on her face and wraps",
                     "location": "center of frame, head and shoulders to waist bust portrait", "relationship": "the hero of the portrait, centered for clean square medallion cropping", "relative_size": "large within frame"}],
        "background_setting": "sunlit Colorado red-rock mesas and golden alpine grasses under a wide bright bluebird sky (#0568A4) with soft cream mist clouds (#FAF3DD) and warm golden sunlight flaring gently behind her",
        "aesthetics": {"composition": "centered bust portrait balanced horizontally so a center square crop frames her face, shoulders, and glowing gold blade cleanly", "color_scheme": "bright white (#FFFFFF), Aspen Gold mist (#FAF3DD), luminous Aspen Gold glow (#FFD100), bluebird sky (#0568A4), State Blue shadows (#001970), warm sandstone", "mood_atmosphere": "hopeful, open, sunlit, courageous, welcoming"},
        **CHAR_STYLE},
    "open-dark": {
        "short_description": "Lord Silos, a hooded closed-vault sovereign mascot in deep State Blue ceremonial robes holding a glowing Red Rocks Crimson plasma energy blade inside a locked fortress vault",
        "objects": [{"description": "a dramatic older hooded closed-vault sovereign with a weathered stern expression and sharp pale eyes half-shadowed beneath a heavy deep State Blue (#001970) ceremonial cowl and layered robes with subtle crimson trim and metallic clasp, raising one hand while holding a dark steel hilt emitting a luminous glowing Red Rocks Crimson (#C3002F) plasma energy blade diagonally beside his shoulder, dramatic crimson rim light across the hood folds and face; no pure black anywhere, darkest fabric is deep State Blue (#001970)",
                     "location": "center of frame, head and shoulders to waist bust portrait", "relationship": "the focal figure of the portrait, centered for clean square medallion cropping", "relative_size": "large within frame"}],
        "background_setting": "a towering closed-source steel-and-granite fortress vault interior washed in deep State Blue (#001970) ambient light with locked geometric vault doors and soft pale rose mist (#FEEFEF) illuminated by red-rocks crimson (#C3002F) light strips",
        "aesthetics": {"composition": "centered bust portrait balanced horizontally so a center square crop frames his hooded face, shoulders, and glowing crimson blade cleanly", "color_scheme": "deep State Blue (#001970) as the darkest tone, Red Rocks Crimson (#C3002F), muted coral-red (#DE565D), soft rose mist (#FEEFEF), steel slate", "mood_atmosphere": "dramatic, theatrical, guarded, playfully ominous, comic-book villain charm"},
        **CHAR_STYLE},
}


# Decision 48: the characters join the places' bright, hand-painted game look (decisions 43 to 45).
CHAR_GAME = {**STYLE["wow"], "context": "World of Warcraft game character key art for a social media preview card; text is added "
             "later, so the image contains no text, letters, logos, emblems or signage"}


@app.local_entrypoint()
def character(cards: str = "claudius", seed: int = 7, look: str = "game"):
    """python3 art/render/fibo_cards.py character --cards claudius,link,legallas --seed 7  (one FIBO call per card).
    look "game" (decision 48) or "char" (the first, realistic look); writes out/<card>-<look>-<seed>.png."""
    out = pathlib.Path(__file__).parent / "out"; out.mkdir(exist_ok=True)
    names = cards.split(",")
    body = lambda c: {**CHARACTERS[c], **(CHAR_GAME if look == "game" else {})}
    for c, res in zip(names, fibo_map("render", [(json.dumps(body(c), ensure_ascii=False), seed) for c in names])):
        (out / f"{c}-{look}-{seed}.png").write_bytes(res["png"])
        log_runs(out, [{"card": c, "seed": seed, "mode": f"character-{look}", "attribution_status": res["attribution_status"], "attribution": res["attribution"]}])
        print(c, look, seed, "character attribution", res["attribution_status"])


# Decision 48: the emblem tier evolves the 2014 shield, our own file, so no outside art is an input. Symbol only: the
# text band goes (the wordmark is its own tier). The C keeps its violet and silver, never the flag's red around a gold
# disc, which would read as the State "C" logo (research/color/state.yaml).
SHIELD = "baseline/v2/cs-logo-1500.png"
LOGO_SIZE = (1024, 1024)
MASTER_CREST = "dist/logo/emblem-1024.png"  # the master crest (decision 59); region crests and the light treatments edit it
EMBLEM_STYLE = {**STYLE["wow"], "context": "World of Warcraft game emblem for a community's avatar; no text, no letters"}
EMBLEM_KEEP = ("Keep the shield's outline, the two snow-capped mountains rising behind it and the round C with the small "
               "snowy peak inside its disc. Remove the white text band and every word and letter. The C is never red and its "
               "disc is never gold. Centre the whole emblem with even margins on the plain background.")
EMBLEM = {
    "a": "Transform this logo into a World of Warcraft game emblem: a forged shield of burnished gold and dark steel with "
         "riveted rims, the C in polished violet-silver metal, its disc a pale blue sky, warm forge light glowing behind the "
         "mountains, on a plain deep navy background.",
    "b": "Transform this logo into a World of Warcraft game emblem: the shield carved from grey granite like a dwarven gate, "
         "the mountains carved in relief with snow on the peaks, the C carved in deep violet stone with warm forge light "
         "glowing from its disc, on a plain deep navy background.",
    "c": "Transform this logo into a World of Warcraft game crest: the shield in deep blue enamel with a bright gold rim, the "
         "mountains in white and slate blue, the C in polished silver with the small snowy peak in its disc, on a plain white "
         "background.",
}
ICON_STYLE = {"style_medium": "flat vector illustration", "artistic_style": "flat, minimal, bold, two-tone",
              "context": "A favicon and app icon that must stay readable at 16 pixels; no text"}
ICON = {
    "i1": "Simplify this logo into a flat app icon: one bold shield silhouette in solid deep blue #001970 with a thick white "
          "rim, a single bold white C with one white mountain peak inside it, no gradients, no texture, no thin lines, no "
          "text, centred on plain white.",
    "i2": "Simplify this logo into a flat app icon: a bold white shield silhouette with a deep blue #001970 C and one deep "
          "blue mountain peak inside it, on a solid deep blue #001970 square, no gradients, no texture, no thin lines, no "
          "text, centred.",
}


@app.local_entrypoint()
def logo(kinds: str = "a,b,c", seed: int = 5):
    """Emblem (a, b, c) or icon (i1, i2) candidates, each a FIBO edit of the 2014 shield; writes out/logo-<kind>-<seed>.png."""
    here = pathlib.Path(__file__).parent
    out = here / "out"; out.mkdir(exist_ok=True)
    shield = (here.parent.parent / SHIELD).read_bytes()
    picked = kinds.split(",")
    def prompt(k):
        icon = k.startswith("i")
        return json.dumps({"edit_instruction": ICON[k] if icon else EMBLEM[k] + " " + EMBLEM_KEEP,
                           "style": ICON_STYLE if icon else EMBLEM_STYLE}, ensure_ascii=False)
    for k, res in zip(picked, fibo_map("edit", [(shield, (0, 0, 1, 1), prompt(k), seed, None, None, LOGO_SIZE) for k in picked])):
        (out / f"logo-{k}-{seed}.png").write_bytes(res["png"])
        log_runs(out, [{"card": f"logo-{k}", "seed": seed, "mode": "logo", "photo": SHIELD, "attribution_status": res["attribution_status"], "attribution": res["attribution"]}])
        print("logo", k, seed, "attribution", res["attribution_status"])



# The clan banner (Paul, 2026-11-15: "a loud version of the Colorado Startups clan banner"), as the game's faction
# banners fly their crests. Step 1 edits the 2014 shield into loud crests; step 2 hangs the picked crest on a banner.
CREST = {
    "w": "Transform this logo into a loud World of Warcraft faction crest: the shield in bright royal-blue enamel framed by a "
         "thick gleaming gold rim, two great golden wings sweeping out from its sides, the mountains in white and bright blue, "
         "the C in polished violet metal with a bright sky-blue disc, bold saturated colours, heroic warm light and a soft "
         "golden glow behind it, on a plain deep navy background.",
    "g": "Transform this logo into a loud World of Warcraft faction crest: the shield in bright royal-blue enamel framed by a "
         "thick gleaming gold rim, held by two rearing golden griffins, one on each side facing the shield, the mountains in "
         "white and bright blue, the C in polished violet metal with a bright sky-blue disc, bold saturated colours, heroic "
         "warm light and a soft golden glow behind it, on a plain deep navy background.",
}
BANNER_SIZE = (960, 1200)
BANNER_STYLE = {**STYLE["wow"], "context": "World of Warcraft faction war banner for a community; no text, no letters"}
BANNER = ("Turn this into a tall World of Warcraft faction war banner: the navy background becomes a hanging banner of royal-blue "
          "cloth with heavy gold embroidered borders, a bold crimson stripe down each side and a pointed bottom ending in a gold "
          "tassel, hung from a dark wooden crossbar with gold spearhead finials at the top. The crest stays exactly as it is, "
          "large and centred on the cloth. A plain dark background behind the banner. No text, no letters, no symbols but the crest.")


# Light grounds (decision 88, unit U20). Art direction v6 sets crests, banners and icons on white or a mist, with navy
# #001970 the darkest value, navy outlines and colored shadows (art/direction/12-light-and-color.md). The design Paul
# kept is the shipped crest itself (decision 59's crest-w-9, dist/logo/emblem-1024.png), so the light treatments edit
# that file and change the ground, the outlines and the shadows, never the design. CREST and BANNER above stay as the
# record of what made decision 59's files. Every prompt names its reference (decision 70); art/prompts/master-crest.txt
# holds the same words with the references' reasons, and this file wins on what a render was told.
LIGHT_LOOK = {  # Part 12's prompt words, set directly over the VGL step's paraphrase
    "lighting": {"conditions": "bright, even daylight", "direction": "soft key light from the upper left",
                 "shadows": "soft colored shadows in amber, violet and sky blue, the deepest in navy (#001970), never black"},
    "aesthetics": {"mood_atmosphere": "bright, luminous, heroic"},
}
CREST_LIGHT_STYLE = {**STYLE["wow"], **LIGHT_LOOK, "context": "World of Warcraft faction crest, like the Crest of the Alliance, "
                     "for a community's logo on a light page; no text, no letters"}
CREST_LIGHT_GROUND = {
    "white": ("plain pure white (#FFFFFF)", "Change the plain deep navy background to plain pure white (#FFFFFF), filling the "
              "whole square with nothing else in it."),
    "mist": ("a plain pale sky-blue mist (#EBF5FE) with a soft halo of white light behind the crest",
             "Change the plain deep navy background to a plain pale sky-blue mist (#EBF5FE), filling the whole square, with "
             "a soft halo of white light behind the crest and nothing else in it."),
}
CREST_LIGHT_KEEP = ("Keep this World of Warcraft faction crest, like the Crest of the Alliance, exactly as designed: the "
                    "shield's outline, the thick gleaming gold rim, the two great golden wings, the snowy mountains, the "
                    "polished violet C with its sky-blue disc and the small snowy peak inside it, all at the same size and "
                    "position. Make the shield's royal-blue enamel bright and glossy, lit by daylight. Repaint every outline "
                    "in navy (#001970) and every shadow in a colored shade, amber in the gold and violet in the blue, never "
                    "black or grey. Replace the dark glow around the crest with a faint warm gold haze that fades into the "
                    "ground. The C is never red and its disc is never gold. No text, no letters, no numbers.")
BANNER_LIGHT_STYLE = {**STYLE["wow"], **LIGHT_LOOK, "background_setting": "plain pure white (#FFFFFF), nothing else",
                      "context": "World of Warcraft faction war banner, like the Alliance banners of Stormwind, for a "
                      "community; no text, no letters"}
BANNER_LIGHT = ("Change the plain dark navy background behind the banner to plain pure white (#FFFFFF), with nothing else in "
                "it. Keep this World of Warcraft faction war banner, like the Alliance banners that hang in Stormwind, "
                "exactly as designed: the royal-blue cloth, the heavy gold embroidered borders, the crimson stripe down each "
                "side, the pointed foot and its gold tassel, the gold spearhead finials, and the winged crest centred on the "
                "cloth, all at the same size and position. Repaint the dark wooden crossbar in warm polished honey-colored "
                "wood with gold caps. Make the cloth a bright, sunlit royal blue with soft folds. Repaint every outline in "
                "navy (#001970) and every shadow in a colored shade, never black or grey. No cast shadow on the white. No "
                "text, no letters, no symbols but the crest.")
SHIPPED_BANNER = "dist/logo/banner-960x1200.png"
# The flat icon: a one-color navy mark on white for small sizes (plan section 7, step 4), replacing decision 50's white
# shield on a State Blue square. "shield" inverts the shipped icon's own shapes; "winged" flattens the crest's silhouette.
ICON_LIGHT_STYLE = {"style_medium": "flat vector illustration", "artistic_style": "flat, bold, one-color",
                    "background_setting": "plain pure white (#FFFFFF), nothing else",
                    "context": "A one-color navy app icon and favicon on white, like World of Warcraft's flat faction icons; "
                               "it must read at 16 pixels; no text"}
SHIPPED_ICON = "dist/logo/icon-512.png"
ICON_LIGHT = {
    "shield": (SHIPPED_ICON,
               "Turn this flat app icon into a one-color navy mark on white, like the flat Alliance faction icon in World of "
               "Warcraft's interface. Replace the deep blue square with plain pure white (#FFFFFF) across the whole frame. "
               "Fill the shield with one solid flat navy (#001970), keeping its shape, size and position. Cut the C and the "
               "one mountain peak inside it out of the shield in pure white, keeping their shapes. Use only two flat colors, "
               "navy and white: no gradients, no texture, no outline, no shadow, no thin lines, no text."),
    "winged": (MASTER_CREST,
               "Simplify this crest into a flat one-color icon, like the flat Alliance faction icon in World of Warcraft's "
               "interface: one solid navy (#001970) silhouette of the shield with its two spread wings, on plain pure white "
               "(#FFFFFF) across the whole frame. Draw each wing as four bold, simple feather shapes. Cut the C out of the "
               "shield in pure white, bold and thick, with one small white mountain peak inside its disc. Leave out the "
               "mountains above the C, the rim and all detail. Use only two flat colors, navy and white: no gradients, no "
               "texture, no gold, no shadow, no thin lines, no text."),
}


@app.local_entrypoint()
def crest(kinds: str = "white,mist", seeds: str = "5,9,13"):
    """Crest candidates; writes out/crest-<kind>-<seed>.png. white and mist (decision 88) edit the shipped crest onto a
    light ground; w and g (decision 59) edit the 2014 shield onto navy and are kept as the record."""
    here = pathlib.Path(__file__).parent
    out = here / "out"; out.mkdir(exist_ok=True)
    jobs = [(k, int(s)) for k in kinds.split(",") for s in seeds.split(",")]
    def source(k):
        return MASTER_CREST if k in CREST_LIGHT_GROUND else SHIELD
    def prompt(k):
        if k in CREST_LIGHT_GROUND:
            ground, change = CREST_LIGHT_GROUND[k]
            return json.dumps({"edit_instruction": change + " " + CREST_LIGHT_KEEP,
                               "style": {**CREST_LIGHT_STYLE, "background_setting": ground}}, ensure_ascii=False)
        return json.dumps({"edit_instruction": CREST[k] + " " + EMBLEM_KEEP, "style": EMBLEM_STYLE}, ensure_ascii=False)
    args = [((here.parent.parent / source(k)).read_bytes(), (0, 0, 1, 1), prompt(k), s, None, None, LOGO_SIZE) for k, s in jobs]
    for (k, s), res in zip(jobs, fibo_map("edit", args)):
        (out / f"crest-{k}-{s}.png").write_bytes(res["png"])
        log_runs(out, [{"card": f"crest-{k}", "seed": s, "mode": "crest", "photo": source(k), "attribution_status": res["attribution_status"],
                        "attribution": res["attribution"], "seconds": res.get("seconds")}])
        print("crest", k, s, "attribution", res["attribution_status"], "seconds", res.get("seconds"))


@app.local_entrypoint()
def banner(crest: str = "light", seeds: str = "5,9"):
    """crest "light" (decision 88): the shipped banner edited onto a white ground, so it does not wait on the crest pick.
    Any other value is decision 59's method: that crest in out/ centred on a navy portrait canvas (the edit stretches
    its source to the output size), then a FIBO edit. Writes out/banner-<crest>-<seed>.png for light, else
    out/banner-<seed>.png."""
    from PIL import Image
    here = pathlib.Path(__file__).parent
    out = here / "out"; out.mkdir(exist_ok=True)
    if crest == "light":
        src, photo, name = (here.parent.parent / SHIPPED_BANNER).read_bytes(), SHIPPED_BANNER, "banner-light-{}.png"
        prompt = json.dumps({"edit_instruction": BANNER_LIGHT, "style": BANNER_LIGHT_STYLE}, ensure_ascii=False)
    else:
        c = Image.open(out / f"{crest}.png").convert("RGB")
        canvas = Image.new("RGB", BANNER_SIZE, c.getpixel((8, 8)))
        side = int(BANNER_SIZE[0] * 0.62); c = c.resize((side, side), Image.LANCZOS)
        canvas.paste(c, ((BANNER_SIZE[0] - side) // 2, int(BANNER_SIZE[1] * 0.2)))
        buf = io.BytesIO(); canvas.save(buf, "PNG")
        src, photo, name = buf.getvalue(), f"out/{crest}.png", "banner-{}.png"
        prompt = json.dumps({"edit_instruction": BANNER, "style": BANNER_STYLE}, ensure_ascii=False)
    ss = [int(s) for s in seeds.split(",")]
    for s, res in zip(ss, fibo_map("edit", [(src, (0, 0, 1, 1), prompt, s, None, None, BANNER_SIZE) for s in ss])):
        (out / name.format(s)).write_bytes(res["png"])
        log_runs(out, [{"card": "banner", "seed": s, "mode": "banner" + ("-light" if crest == "light" else ""), "photo": photo,
                        "attribution_status": res["attribution_status"], "attribution": res["attribution"], "seconds": res.get("seconds")}])
        print("banner", s, "attribution", res["attribution_status"], "seconds", res.get("seconds"))


@app.local_entrypoint()
def icon(kinds: str = "shield,winged", seeds: str = "5,9"):
    """Flat one-color navy icon candidates on white (decision 88); writes out/icon-<kind>-<seed>.png."""
    here = pathlib.Path(__file__).parent
    out = here / "out"; out.mkdir(exist_ok=True)
    jobs = [(k, int(s)) for k in kinds.split(",") for s in seeds.split(",")]
    prompt = lambda k: json.dumps({"edit_instruction": ICON_LIGHT[k][1], "style": ICON_LIGHT_STYLE}, ensure_ascii=False)
    args = [((here.parent.parent / ICON_LIGHT[k][0]).read_bytes(), (0, 0, 1, 1), prompt(k), s, None, None, LOGO_SIZE) for k, s in jobs]
    for (k, s), res in zip(jobs, fibo_map("edit", args)):
        (out / f"icon-{k}-{s}.png").write_bytes(res["png"])
        log_runs(out, [{"card": f"icon-{k}", "seed": s, "mode": "icon-light", "photo": ICON_LIGHT[k][0], "attribution_status": res["attribution_status"],
                        "attribution": res["attribution"], "seconds": res.get("seconds")}])
        print("icon", k, s, "attribution", res["attribution_status"], "seconds", res.get("seconds"))


# Contact sheets (plan section 7, step 2): each candidate at full size, then at 128, 48 and 32 px on white and on a
# mist, with 48 and 32 also blown up 4x, nearest neighbour, as decision 60's sheet did. Every candidate is graded with
# tools/navy_point.py before it is placed (the toe, or the flat clamp for icons), and the sheet is graded again as its
# last step. White ground, navy type in Atkinson Hyperlegible (guide/public/fonts). Pillow only, seconds, no model call.
SHEET_MIST = ("Bluebird mist", (0xEB, 0xF5, 0xFE))
SHEET_MAX = 4 * 1024 * 1024  # tools/vendor/export_scan.py reads no file over 4 MB (MAX_BYTES), so a bigger sheet goes JPEG
LIGHT_REFS = ("References named in every prompt (decision 70): World of Warcraft's faction crests, like the Crest of the "
              "Alliance; its Alliance banners of Stormwind; its flat faction icons. Style: World of Warcraft, hand-painted.")
SHEETS = {
    "crest": {"title": "Master crest on light grounds (U20, decision 88)", "flat": False, "shipped": MASTER_CREST,
              "rows": {"crest-white": "entry crest, treatment white: plain white ground #FFFFFF, navy outlines, colored shadows",
                       "crest-mist": "entry crest, treatment mist: Bluebird mist ground #EBF5FE with a white halo"},
              "source": "edits of the shipped crest, dist/logo/emblem-1024.png (decision 59)"},
    "banner": {"title": "Clan banner on a light ground (U20, decision 88)", "flat": False, "shipped": SHIPPED_BANNER,
               "rows": {"banner-light": "entry banner --crest light: white ground #FFFFFF, honey-wood crossbar, navy outlines"},
               "source": "edits of the shipped banner, dist/logo/banner-960x1200.png (decision 59)"},
    "icon": {"title": "Flat one-color navy icon on white (U20, decision 88)", "flat": True, "shipped": SHIPPED_ICON,
             "rows": {"icon-shield": "entry icon, treatment shield: the shipped icon's shield, navy, the C and peak cut out in white",
                      "icon-winged": "entry icon, treatment winged: the crest's winged silhouette, navy, the C cut out in white"},
             "source": "edits of dist/logo/icon-512.png (shield) and dist/logo/emblem-1024.png (winged)"},
}


def sheet(symbol: str = "crest", dest: str = "docs/brand-update/units/U20-sheets"):
    """docs/.../U20-sheets/<symbol>.png from every out/<row>-<seed>.png that SHEETS[symbol] names, seeds ascending."""
    from PIL import Image, ImageDraw, ImageFont
    from PIL.PngImagePlugin import PngInfo
    here = pathlib.Path(__file__).parent
    root = here.parent.parent
    sys.path.insert(0, str(root / "tools"))
    import check_ink, navy_point
    navy = check_ink.read_navy(str(root))
    spec = SHEETS[symbol]
    grade = navy_point.NavyPoint(navy, flat=spec["flat"]).image
    ink, white = tuple(navy), (255, 255, 255)
    fonts = root / "guide" / "public" / "fonts"
    font = lambda w, s: ImageFont.truetype(str(fonts / f"AtkinsonHyperlegible-{w}.ttf"), s)
    h1, h2, body, small = font("Bold", 40), font("Bold", 28), font("Regular", 22), font("Regular", 18)
    rows = []
    picks = spec.get("finalists", {})  # file stem: "finalist A" (decision 89); a finalists sheet names exact files
    for stem, label in spec["rows"].items():
        stems = _crest_stems(stem)
        if spec.get("exact") and stems[0] != stem:
            stems.reverse()
        if spec.get("exact"):
            found = [p for s in stems if (p := here / "out" / f"{s}.png").is_file()][:1]
            if not found:
                raise SystemExit(f"sheet: missing required render out/{stem}.png for {symbol}")
        else:
            found = list(dict.fromkeys(p for s in stems for p in here.glob(f"out/{s}-*.png")))
        for p in sorted(found, key=lambda p: int(p.stem.rsplit("-", 1)[1])):
            seed = int(p.stem.rsplit("-", 1)[1])
            pick_label = next((picks[s] for s in _crest_stems(p.stem) if s in picks), "")
            pick = f" ({pick_label})" if pick_label else ""
            rows.append((f"{p.stem}{pick}: {label}, seed {seed}", grade(Image.open(p).convert("RGB"))))
    if not rows:
        raise SystemExit(f"sheet: no renders in art/render/out/ for {symbol}")
    M, gap = 40, 24
    full_w = max(im.size[0] for _, im in rows)
    def fit(im, n):  # the image inside an n x n box, long side n
        k = n / max(im.size)
        return im.resize((max(1, round(im.size[0] * k)), max(1, round(im.size[1] * k))), Image.LANCZOS)
    views = [(128, 1, "128 px"), (48, 1, "48 px"), (32, 1, "32 px"), (48, 4, "48 px x4"), (32, 4, "32 px x4")]
    panel_w = sum(n * z for n, z, _ in views) + gap * (len(views) + 1)
    block_h = 32 + 192 + 40  # the ground's label, the tallest view (48 px x4), its caption
    W = M + full_w + 40 + panel_w + M
    def wrap(text, f, width):
        lines = [""]
        for word in text.split():
            trial = (lines[-1] + " " + word).strip()
            if f.getlength(trial) <= width or not lines[-1]:
                lines[-1] = trial
            else:
                lines.append(word)
        return lines
    head = [l for t in ("Each candidate at full size, then 128, 48 and 32 px on white and on " + SHEET_MIST[0] + " #EBF5FE; "
                        "48 and 32 also 4x, nearest neighbour.",
                        "Graded with tools/navy_point.py (" + ("flat clamp" if spec["flat"] else "toe") + ") before "
                        "placing, and the sheet again last. AI-made: FIBO 2.0 (Bria), " + spec["source"] + ".",
                        spec.get("refs", LIGHT_REFS))
            for l in wrap(t, body, W - 2 * M)]
    shipped = Image.open(root / spec["shipped"]).convert("RGBA")  # a keyed file (decision 88) goes on white
    shipped = grade(Image.alpha_composite(Image.new("RGBA", shipped.size, white + (255,)), shipped).convert("RGB"))
    head_h = M + 52 + 34 * len(head) + 20 + 30 + 256 + 40
    labels = [wrap(label, h2, W - 2 * M) for label, _ in rows]
    row_h = [36 * len(ls) + 8 + max(im.size[1], 2 * block_h + 20) + 48 for ls, (_, im) in zip(labels, rows)]
    H = head_h + sum(row_h) + M
    sheet_im = Image.new("RGB", (W, H), white)
    d = ImageDraw.Draw(sheet_im)
    y = M
    d.text((M, y), spec["title"], font=h1, fill=ink); y += 52
    for line in head:
        d.text((M, y), line, font=body, fill=ink); y += 34
    y += 20
    d.text((M, y), "Shipped today, for comparison: " + spec["shipped"] + spec.get("shipped_note", " (dark ground, not a candidate)"),
           font=small, fill=ink); y += 30
    sheet_im.paste(fit(shipped, 256), (M, y)); y += 256 + 40
    for ls, (_, im), rh in zip(labels, rows, row_h):
        for i, l in enumerate(ls):
            d.text((M, y + 36 * i), l, font=h2, fill=ink)
        top = y + 36 * len(ls) + 8
        sheet_im.paste(im, (M, top))
        x0 = M + full_w + 40
        for bi, (name, ground) in enumerate((("On white #FFFFFF", white), ("On " + SHEET_MIST[0] + " #EBF5FE", SHEET_MIST[1]))):
            by = top + bi * (block_h + 20)
            d.rectangle((x0, by, x0 + panel_w, by + block_h), fill=ground, outline=(0xCC, 0xD1, 0xE3))
            d.text((x0 + gap, by + 6), name, font=small, fill=ink)
            x = x0 + gap
            for n, z, cap in views:
                v = fit(im, n)
                if z > 1:
                    v = v.resize((v.size[0] * z, v.size[1] * z), Image.NEAREST)
                box = n * z
                sheet_im.paste(v, (x + (box - v.size[0]) // 2, by + 32 + (192 - v.size[1]) // 2))
                d.text((x, by + 32 + 192 + 8), cap, font=small, fill=ink)
                x += box + gap
        y += rh
    sheet_im = grade(sheet_im)
    out = root / dest; out.mkdir(parents=True, exist_ok=True)
    prov = {"type": "compositeWithTrainedAlgorithmicMedia",
            "source": f"contact sheet of art/render/out/ candidates, {spec['source']} (decision {spec.get('decision', 88)})"}
    info = PngInfo(); info.add_itxt("XML:com.adobe.xmp", xmp_packet(prov).decode())
    buf = io.BytesIO(); sheet_im.save(buf, "PNG", optimize=True, pnginfo=info)
    name, data = f"{symbol}.png", buf.getvalue()
    if len(data) > SHEET_MAX:  # JPEG at quality 92, full chroma, settled over the floor by the navy point (decision 82)
        buf = io.BytesIO(); sheet_im.save(buf, "JPEG", quality=92, subsampling=0, optimize=True, progressive=True)
        name, data = f"{symbol}.jpg", navy_point.grade_bytes(with_provenance(buf.getvalue(), prov), navy_point.NavyPoint(navy, flat=spec["flat"]))[0]
    for old in (out / f"{symbol}.png", out / f"{symbol}.jpg"):
        old.unlink(missing_ok=True)
    (out / name).write_bytes(data)
    print(name, sheet_im.size, len(data) // 1024, "KB,", len(rows), "candidates")


# Region crests (decision 60): the game's factions fly one banner and each race has its own crest, so each region's
# crest is an edit of the master crest (dist/logo/emblem-1024.png, our own file). The frame stays, so the family reads
# as one: gold rim, gold wings, the shield's outline, the navy ground. Only the field takes the region's stone color
# (data/world.yaml regions) and the charge becomes the region's own symbol. No project mark (the Summit Sun is Photon
# Mountain's project mark, data/architecture.yaml lockups.endorsement.never), no sun, no letters.
REGION_CREST_STYLE = {**STYLE["wow"], "context": "World of Warcraft race crest for one region of a community; no text, no letters"}
REGION_KEEP = ("Keep the thick gleaming gold rim, the two great golden wings, the shield's outline, size and position, the soft "
               "golden glow and the plain deep navy background exactly as they are. Remove the C, its round disc and the mountains "
               "inside the shield; the new emblem is the only thing inside the rim. No sun, no text, no letters, no numbers.")
REGION_CREST = {  # creatures, Paul's call of 2026-11-15 (decision 60); the built set (symbols) is kept in git history
    "photon-mountain": "Inside the gold rim, the shield's enamel field becomes deep fluorite violet (#4A2C84), glossy like polished "
                       "purple fluorite crystal. The new emblem inside it: one bold white-and-gold light dragon, only its head and "
                       "long neck in profile rising from the bottom, with gleaming white scales and gold horns and a gold mane, "
                       "and bright golden rays of light radiating from behind it. One single clear silhouette with a bold dark "
                       "outline. Bold saturated colours, heroic warm light.",
    "fluxon-ridge": "Inside the gold rim, the shield's enamel field becomes the rose pink of Pikes Peak granite (#C0707A), a glossy "
                  "speckled pink stone enamel. The new emblem inside it: one bold golden eagle seen from the front with its head "
                  "turned in profile and both great wings spread wide, gold feathers with a bold dark outline, and one bright "
                  "white four-pointed star above its head. One single clear silhouette. Bold saturated colours, heroic warm light.",
    "plasma-prairie": "Inside the gold rim, the shield's enamel field becomes deep Stout sandstone red (#8C4A3F), a glossy brick-red "
                     "stone enamel. The new emblem inside it: one bold crimson-and-gold phoenix rising with its wings spread wide, "
                     "flame-tipped feathers, and a glowing white-gold star set in its chest. One single clear silhouette with a "
                     "bold dark outline. Bold saturated colours, heroic warm light.",
}


# Region crests on light grounds (decision 89, unit U21). Each edits the light master crest Paul picked (crest A,
# crest-white-13, shipped as dist/logo/emblem-1024.png, decision 88), so the family shares its frame: the gold rim, the
# gold wings, the shield's outline, the faint gold haze and the white ground. The field takes the region's slice
# (data/world.yaml crests.parts) and the charge becomes the region's creature (decision 72). Each prompt names its
# references (decision 70); art/prompts/region-*.txt hold the same words with their reasons, and this file wins on
# what a render was told. REGION_CREST and REGION_KEEP above stay as the record of decision 60's navy-ground crests.
REGION_LIGHT_STYLE = {**STYLE["wow"], **LIGHT_LOOK, "background_setting": "plain pure white (#FFFFFF)",
                      "context": "World of Warcraft race crest, like the race crests of the Alliance, for one region "
                                 "of a community; a logo on a light page; no text, no letters"}
REGION_LIGHT_KEEP = ("Keep the thick gleaming gold rim, the two great golden wings, the shield's outline, size and "
                     "position, the faint warm gold haze and the plain pure white (#FFFFFF) background exactly as they "
                     "are. Remove the violet C, its sky-blue disc and the snowy mountains from inside the shield; the "
                     "creature is the only thing inside the rim. Outline the creature in bold navy (#001970) and shade "
                     "it in colored shades, never black or grey. Make it one single clear silhouette that reads at 32 "
                     "pixels. No text, no letters, no numbers.")
REGION_CREST_LIGHT = {  # region: (the charge and its field, aesthetics.color_scheme)
    "photon-mountain": (
        "Turn this crest into a World of Warcraft race crest for Photon Mountain, on a plain white background. Inside "
        "the gold rim, make the shield's enamel field glossy Aspen Gold (#FFD100), with paler white-gold rays of light "
        "fanning up from behind the dragon and no sun disc anywhere. Place one bold white dragon of light inside the "
        "field: only its head and long neck in profile, rising from the bottom of the shield, shaped like the Light "
        "Fury of How to Train Your Dragon: The Hidden World and painted like the dragons of World of Warcraft: "
        "Dragonflight. Give it smooth white scales with pearly highlights, curled gold horns like a Rocky Mountain "
        "bighorn ram's, a short gold mane and one bright eye, shaded in soft gold and pale violet. No sun, no disc, no "
        "mountains, no peak.",
        "white, Aspen Gold (#FFD100) and white-gold light, navy (#001970) as the darkest value"),
    "plasma-prairie": (
        "Turn this crest into a World of Warcraft race crest for Plasma Prairie, on a plain white background. Inside the "
        "gold rim, add a thin Red Rocks (#C3002F) keyline, and make the shield's enamel field a glossy light Alpenglow "
        "mist (#FEF0E9). Place one bold phoenix rising with its wings spread wide, like Al'ar, the phoenix of World of "
        "Warcraft's Tempest Keep, with a red-tailed hawk's build and a broad fanned tail. Paint its feathers as living "
        "star plasma in Alpenglow orange (#FF9B5A) and Aspen Gold (#FFD100) with Red Rocks (#C3002F) tips and subtle "
        "Hanging Lake teal (#14DFE0) star-plasma edge sparks, and set one white-gold four-pointed star blazing in its "
        "chest. Shade it in warm rose and violet. Draw the whole phoenix inside the gold rim with a small margin of "
        "Alpenglow mist all around it so it reads clearly at 32 pixels. No ring of fire, no sun, no disc, no mountains, "
        "no canyon.",
        "Alpenglow (#FF9B5A), Aspen Gold (#FFD100), Red Rocks (#C3002F) and Hanging Lake teal (#14DFE0) sparks on "
        "Alpenglow mist (#FEF0E9), navy (#001970) as the darkest value"),
    "fluxon-ridge": (
        "Turn this crest into a World of Warcraft race crest for Fluxon Ridge, on a plain white background. Inside the "
        "gold rim, add a thin Columbine violet (#6D47B8) keyline, and make the shield's enamel field glossy Bluebird "
        "sky blue (#71BFFF), clear and empty like a high sky, with one subtle thin Columbine-and-white-gold magnetic "
        "fluxon orbital arc curving behind the creature. Place one bold griffin rampant, rearing on its hind legs with "
        "its wings raised, like the Wildhammer gryphons of World of Warcraft's Aerie Peak, with the head of the Great "
        "Eagles of The Lord of the Rings. Give it a golden eagle's head, wings and talons in Aspen Gold (#FFD100) and "
        "warm brown-gold, and a mountain lion's tawny body and long tail, shaded in Columbine violet. Set one "
        "white-gold four-pointed star above its head. Draw the whole griffin wholly inside the gold rim. No peak, no "
        "mountain, no horizon, no rock under its feet, no sun, no disc.",
        "Aspen Gold (#FFD100), tawny gold, Bluebird (#71BFFF) and Columbine violet (#6D47B8), navy (#001970) as the "
        "darkest value"),
}
# The retry round (decision 89): round 1's dragons sat on alternating white and gold rays, so at 32 px the white
# dragon merged with the white rays; round 1's phoenix fields came back as a cloudy blue sky, not Alpenglow mist.
# Fluxon Ridge's three held, so it has no retry.
REGION_CREST_LIGHT2 = {
    "photon-mountain": (
        "Turn this crest into a World of Warcraft race crest for Photon Mountain, on a plain white background. Inside "
        "the gold rim, make the shield's enamel field one rich, glossy Aspen Gold (#FFD100), with a few broad, soft "
        "rays of paler gold light fanning up from behind the dragon. The rays are gold, never white, and there is no "
        "sun disc anywhere. Place one bold white dragon of light inside the field, filling most of the shield: only "
        "its head and long neck in profile, rising from the bottom of the shield, shaped like the Light Fury of How "
        "to Train Your Dragon: The Hidden World and painted like the dragons of World of Warcraft: Dragonflight. The "
        "dragon is the only white thing in the shield. Give it smooth white scales with pearly highlights, curled "
        "gold horns like a Rocky Mountain bighorn ram's, a short gold mane and one bright eye, shaded in soft gold "
        "and pale violet, with a thick bold navy (#001970) outline. No sun, no disc, no mountains, no peak.",
        REGION_CREST_LIGHT["photon-mountain"][1]),
    "plasma-prairie": (
        "Turn this crest into a World of Warcraft race crest for Plasma Prairie, on a plain white background. Inside the "
        "gold rim, add a thin Red Rocks (#C3002F) keyline, and make the shield's enamel field one plain, even, glossy "
        "Alpenglow mist (#FEF0E9), a warm pale peach: no sky, no clouds, no blue. Place one bold phoenix rising with "
        "its wings spread wide, like Al'ar, the phoenix of World of Warcraft's Tempest Keep, with a red-tailed hawk's "
        "build and a broad fanned tail. Paint its feathers as living star plasma in Alpenglow orange (#FF9B5A) and "
        "Aspen Gold (#FFD100) with Red Rocks (#C3002F) tips, and set one white-gold four-pointed star blazing in its "
        "chest. Shade it in warm rose and Red Rocks; navy is for its outline only. No ring of fire, no sun, no disc, "
        "no mountains.",
        REGION_CREST_LIGHT["plasma-prairie"][1]),
}
# The three new regions (decision 105), unit U21b (decision 107): the same frame and keep text, the field the region's
# Prism glow (tokens/brand_tokens.yaml, decision 106), the charge Paul's creature. Each field is one plain enamel with
# no landscape, so the creature carries the region at 32 px.
NEW_REGIONS = ("therma-mesa", "graviton-upland", "neuron-basin")
REGION_CREST_LIGHT.update({
    "therma-mesa": (
        "Turn this crest into a World of Warcraft race crest for Therma Mesa, on a plain white background. Inside the "
        "gold rim, add a thin deep Meadow green (#03791F) keyline, and make the shield's enamel field one plain, glossy "
        "Meadow green (#75E07C), bright like a spring meadow: no landscape, no ground line, no mesa. Place one bold sky "
        "brachiosaur inside the field: its whole body in side profile, walking toward the left, its very long neck "
        "rising steeply so its small head reaches the top of the shield, high in the sky, like the Brachiosaurus of "
        "Jurassic Park's first reveal, painted like the dinosaurs of World of Warcraft's Un'Goro Crater. Give it a "
        "gentle face, a warm sandstone gold and terracotta hide like the red rock of the Colorado National Monument, a "
        "cream belly and soft sky blue (#71BFFF) stripes along its back and neck, shaded in rose and violet. Set one "
        "small white cloud drifting behind its head. No sun, no disc, no mountains, no trees, no ground.",
        "Meadow green (#75E07C), sandstone gold and terracotta, sky blue (#71BFFF), cream, navy (#001970) as the "
        "darkest value"),
    "graviton-upland": (
        "Turn this crest into a World of Warcraft race crest for Graviton Upland, on a plain white background. Inside "
        "the gold rim, add a thin State Red (#C3002F) keyline, and make the shield's enamel field one plain, smooth, "
        "even, glossy Red Rocks coral (#FD7276), warm like sandstone at sunrise, with one subtle thin curving white-gold "
        "graviton lift arc wholly inside the rim: no sky, no clouds, no landscape, no stone texture. Place one bold "
        "pegasus leaping upward in flight from the bottom left toward the top right, as if launching, its great "
        "feathered wings spread wide and raised, like Pegasus of Disney's Hercules, painted like World of Warcraft's "
        "winged mounts. Draw the whole pegasus, wings, hooves and tail, wholly inside the gold rim with a small margin "
        "of coral all around it. Give it a pearl-white coat, white wings with Aspen Gold (#FFD100) tips, and a flowing "
        "Aspen Gold mane and tail, shaded in rose and sky blue. Its wings are white, never gold like the crest's own "
        "wings. No sun, no disc, no mountains, no rocket, no stars.",
        "Red Rocks coral (#FD7276), pearl white, Aspen Gold (#FFD100), State Red (#C3002F), navy (#001970) as the "
        "darkest value"),
    "neuron-basin": (
        "Turn this crest into a World of Warcraft race crest for Neuron Basin, on a plain white background. Inside "
        "the gold rim, add a thin deep Hanging Lake teal (#067272) keyline, and make the shield's enamel field one "
        "plain, bright, luminous glossy Hanging Lake aqua-teal (#14DFE0), clear like sunlit glacial water, with subtle "
        "shimmering pale-teal synaptic light filigree softly behind the creature: no landscape, no waterfall. Place "
        "one bold dawn unicorn rampant, rearing on its hind legs with its forelegs raised, like the Last Unicorn "
        "of the 1982 film, painted like World of Warcraft's creatures. Draw the whole unicorn wholly inside the gold "
        "rim. Give it a pearl-white coat blushed with dawn rose, one glowing Aspen Gold (#FFD100) and pale-teal spiral "
        "horn, and a flowing mane and tail in dawn colors, rose pink, peach and gold, shaded in soft rose and violet. "
        "No wings, no sun, no disc, no rainbow, no mountains.",
        "Hanging Lake aqua-teal (#14DFE0), pearl white, dawn rose and peach, Aspen Gold (#FFD100), navy (#001970) as "
        "the darkest value"),
    "zeolite-plateau": (
        "Turn this crest into a World of Warcraft race crest for Zeolite Plateau, on a plain white background. Inside "
        "the gold rim, add a thin Bluebird ink (#0568A4) keyline, and make the shield's enamel field one plain, smooth, "
        "glossy Bluebird sky blue (#71BFFF) with subtle crystalline hexagonal zeolite prism facets and soft pale gold "
        "solar rays fanning upward from behind the bird: no landscape, no mesa, no clouds, no sun disc. Place one bold "
        "solar falcon, a Colorado prairie falcon, banking upward in flight with both wings raised high, like the golden "
        "sunhawks and Alliance race crests of World of Warcraft. Give it warm Aspen Gold (#FFD100) and pearl-white "
        "plumage with amber-gold wingtips, a sharp gold beak and one bright keen eye, shaded in warm gold and sky blue, "
        "with a thick bold navy (#001970) outline. Draw the whole falcon wholly inside the gold rim with a small margin "
        "of Bluebird all around it so it reads clearly at 32 pixels. No sun, no disc, no mountains, no mesa, no text.",
        "Bluebird sky blue (#71BFFF), Aspen Gold (#FFD100), pearl white, Bluebird ink (#0568A4), navy (#001970) as "
        "the darkest value"),
})
# U21b's retry (decision 107): round 1's brachiosaurs all put their heads over the rim, and one grew a second head; the
# pegasus fields came back cobbled or the contrail crossed the rim; the unicorns held, on a deep teal near the region's
# ink, so the retry asks for the bright glow as a B option.
REGION_CREST_LIGHT2.update({
    "therma-mesa": (
        "Turn this crest into a World of Warcraft race crest for Therma Mesa, on a plain white background. Inside the "
        "gold rim, add a thin deep Meadow green (#03791F) keyline, and make the shield's enamel field one plain, even, "
        "glossy Meadow green (#75E07C): no landscape, no grass, no ground, no trees. Place one single bold sky "
        "brachiosaur inside the field, filling most of the shield and drawn entirely inside the gold rim: its whole "
        "body in side profile, walking toward the left, its long neck curving up so its small head sits just below "
        "the top of the rim, never over it. Make it like the Brachiosaurus of Jurassic Park's first reveal, painted "
        "like the dinosaurs of World of Warcraft's Un'Goro Crater. Give it a gentle face, a warm sandstone gold and "
        "terracotta hide like the red rock of the Colorado National Monument, a cream belly and soft sky blue "
        "(#71BFFF) stripes along its back and neck, shaded in rose and violet, with a thick bold navy (#001970) "
        "outline. Set one small white cloud behind its head. Only one animal with one head. Nothing crosses the gold "
        "rim. No sun, no disc, no mountains.",
        REGION_CREST_LIGHT["therma-mesa"][1]),
    "graviton-upland": (
        "Turn this crest into a World of Warcraft race crest for Graviton Upland, on a plain white background. Inside "
        "the gold rim, add a thin State Red (#C3002F) keyline, and make the shield's enamel field one plain, smooth, "
        "even, glossy Red Rocks coral (#FD7276), like polished enamel: no stone texture, no rocks, no sky, no clouds. "
        "Place one single bold pegasus filling most of the shield, leaping upward in flight from the bottom left "
        "toward the top right, as if launching, its great feathered wings spread wide and raised, like Pegasus of "
        "Disney's Hercules, painted like World of Warcraft's winged mounts. Give it a pearl-white coat, white wings "
        "with Aspen Gold (#FFD100) tips, a flowing Aspen Gold mane and tail, and a short white-gold contrail behind "
        "its hooves that stays inside the gold rim, shaded in rose and sky blue, with a thick bold navy (#001970) "
        "outline. Its wings are white, never gold like the crest's own wings. Nothing crosses the gold rim. No sun, no "
        "disc, no mountains, no rocket, no stars.",
        REGION_CREST_LIGHT["graviton-upland"][1]),
    "neuron-basin": (
        "Turn this crest into a World of Warcraft race crest for Neuron Basin, on a plain white background. Inside "
        "the gold rim, add a thin deep Hanging Lake teal (#067272) keyline, and make the shield's enamel field one "
        "plain, even, glossy bright Hanging Lake aqua (#14DFE0), a light, luminous turquoise like the water of "
        "Hanging Lake in sunlight, never a dark teal: no landscape, no waterfall. Place one bold dawn unicorn "
        "rampant filling most of the shield, rearing on its hind legs with its forelegs raised, like the Last Unicorn "
        "of the 1982 film, painted like World of Warcraft's creatures. Give it a pearl-white coat blushed with dawn "
        "rose, one long spiral horn of Aspen Gold (#FFD100), and a flowing mane and tail in dawn colors, rose pink, "
        "peach and gold, shaded in soft rose and violet, with a thick bold navy (#001970) outline. No wings, no sun, "
        "no disc, no rainbow, no mountains.",
        REGION_CREST_LIGHT["neuron-basin"][1]),
})
# U21b's second retry, Graviton Upland only: light2's fields came back a deep State Red, not the coral glow, and two
# contrails still crossed the rim. light3 asks for the coral by name, keeps a margin and drops the contrail.
REGION_CREST_LIGHT3 = {
    "graviton-upland": (
        "Turn this crest into a World of Warcraft race crest for Graviton Upland, on a plain white background. Inside "
        "the gold rim, add a thin State Red (#C3002F) keyline, and make the shield's enamel field one plain, smooth, "
        "even, glossy light Red Rocks coral (#FD7276), a warm pinkish coral like red sandstone at sunrise, never a "
        "deep red: no stone texture, no sky, no clouds. Place one single bold pegasus leaping upward in flight from "
        "the bottom left toward the top right, as if launching, its great feathered wings spread and raised, like "
        "Pegasus of Disney's Hercules, painted like World of Warcraft's winged mounts. Draw the whole pegasus, wings, "
        "hooves and tail, inside the gold rim with a small margin of coral all around it. Give it a pearl-white coat, "
        "white wings with Aspen Gold (#FFD100) tips and a flowing Aspen Gold mane and tail, shaded in rose and sky "
        "blue, with a thick bold navy (#001970) outline. Its wings are white, never gold like the crest's own wings. "
        "No contrail, no smoke, no sun, no disc, no mountains, no rocket, no stars.",
        REGION_CREST_LIGHT["graviton-upland"][1]),
}
REGION_CREST_PROMPTS = {"light": REGION_CREST_LIGHT, "light2": REGION_CREST_LIGHT2, "light3": REGION_CREST_LIGHT3}
# U21's contact sheets (decision 89): one per region, then the six finalists, A and B per region, for Paul's pick.
REGION_REFS = {
    "photon-mountain": "the Light Fury of How to Train Your Dragon: The Hidden World (DreamWorks, 2019), painted like the "
                       "dragons of World of Warcraft: Dragonflight",
    "plasma-prairie": "Al'ar, the phoenix of Tempest Keep in World of Warcraft: The Burning Crusade, on a red-tailed hawk's build",
    "fluxon-ridge": "the Wildhammer gryphons of World of Warcraft's Aerie Peak, with the head of the Great Eagles of The Lord "
                  "of the Rings, on a mountain lion's body",
    "therma-mesa": "the Brachiosaurus of Jurassic Park (Universal, 1993), painted like the dinosaurs of World of Warcraft's "
                    "Un'Goro Crater; real Colorado: Brachiosaurus altithorax, found on Riggs Hill by Grand Junction in 1900",
    "graviton-upland": "Pegasus of Disney's Hercules (1997), painted like World of Warcraft's winged mounts",
    "neuron-basin": "the Last Unicorn of the 1982 film, painted like World of Warcraft's creatures",
    "zeolite-plateau": "World of Warcraft's golden sunhawks and Alliance race crests, modeled on a Colorado prairie falcon",
}
REGION_NAMES = {"photon-mountain": "Photon Mountain", "plasma-prairie": "Plasma Prairie", "fluxon-ridge": "Fluxon Ridge",
                "therma-mesa": "Therma Mesa", "graviton-upland": "Graviton Upland", "neuron-basin": "Neuron Basin",
                "zeolite-plateau": "Zeolite Plateau"}
REGION_UNIT = {r: ("U21c", 144) if r == "zeolite-plateau" else (("U21b", 107) if r in NEW_REGIONS else ("U21", 89)) for r in REGION_NAMES}
REGION_FINALISTS = {  # Claude's legibility-first picks (decision 89); Paul picked A, A, A (REGION_FINALS)
    "photon-mountain": ("crest-photon-mountain-light2-9", "crest-photon-mountain-light2-13"),
    "plasma-prairie": ("crest-fusion-canyon-light2-5", "crest-fusion-canyon-light-9"),
    "fluxon-ridge": ("crest-space-peak-light-13", "crest-space-peak-light-9"),
}
REGION_FINALS = {  # Paul's pick, "A, A, A (Recommended)", in the orchestrator chat on 2026-12-07 (decision 89)
    "photon-mountain": "crest-photon-mountain-light2-9",
    "plasma-prairie": "crest-plasma-prairie-light-9",
    "fluxon-ridge": "crest-fluxon-ridge-light-9",
    # Claude's pick under Paul's rule of 2026-12-07, "just pick the one and go"; the 32 px read decides (decision 107)
    "therma-mesa": "crest-outdoor-mesa-light-9",
    "graviton-upland": "crest-graviton-upland-light-9",
    "neuron-basin": "crest-neuron-basin-light-13",
    # Custom solar falcon crest (#295, decision 144; refreshed decision 153)
    "zeolite-plateau": "crest-zeolite-plateau-light-9",
}
# The U21/U21b/U21c renders on disk carry the pre-rename slugs (decisions 125 and 152): a renamed region's sheets
# and exports prefer a new-slug render when present and otherwise fall back to its recorded old stem.
RAW_SLUG = {
    "plasma-prairie": "fusion-canyon",
    "fluxon-ridge": "space-peak",
    "therma-mesa": "outdoor-mesa",
    "graviton-upland": "aerospace-ridge",
    "neuron-basin": "bioscience-basin",
    "zeolite-plateau": "helios-mesa",
}


def _crest_stems(stem: str) -> list[str]:
    for new_id, raw in RAW_SLUG.items():
        if stem.startswith(f"crest-{new_id}-"):
            return [stem, f"crest-{raw}-{stem[len(f'crest-{new_id}-'):]}"]
        if stem.startswith(f"crest-{raw}-"):
            return [f"crest-{new_id}-{stem[len(f'crest-{raw}-'):]}", stem]
    return [stem]


def _exact_png(out_dir, stem):
    stems = _crest_stems(stem)
    if stems[0] != stem:
        stems.reverse()
    for s in stems:
        p = out_dir / f"{s}.png"
        if p.is_file():
            return p
    return out_dir / f"{stem}.png"
REGION_ROWS = {
    "light": "round 1, prompt light",
    "light2": {"photon-mountain": "retry, prompt light2: a solid gold field, gold rays, never white",
               "plasma-prairie": "retry, prompt light2: a plain Alpenglow mist field, no sky",
               "therma-mesa": "retry, prompt light2: one animal drawn wholly inside the rim, larger",
               "graviton-upland": "retry, prompt light2: a smooth coral field, the contrail inside the rim, a larger pegasus",
               "neuron-basin": "retry, prompt light2: the bright aqua glow, not a deep teal"},
    "light3": {"graviton-upland": "second retry, prompt light3: the coral glow by name, a margin inside the rim, no contrail"},
}
_FRAME_REFS = "the frame is World of Warcraft's race crests, like the Alliance's. Style: World of Warcraft, hand-painted."
for _r, _name in REGION_NAMES.items():
    _unit, _dec = REGION_UNIT[_r]
    SHEETS[_r] = {
        "title": f"{_name} region crest on a light ground ({_unit}, decision {_dec})", "flat": False, "decision": _dec,
        "shipped": f"dist/crests/{_r}-1024.png",
        "shipped_note": " (Claude's pick, the 32 px read deciding, keyed)" if _r in (*NEW_REGIONS, "zeolite-plateau") else " (Paul's pick, finalist A, keyed)",
        "rows": {f"crest-{_r}-light": REGION_ROWS["light"],
                 **{f"crest-{_r}-{g}": REGION_ROWS[g][_r] for g in ("light2", "light3") if _r in REGION_ROWS[g]}},
        "finalists": {REGION_FINALS[_r]: "shipped"} if _r in (*NEW_REGIONS, "zeolite-plateau") else dict(zip(REGION_FINALISTS[_r], ("finalist A", "finalist B"))),
        "source": "edits of the light master crest, dist/logo/emblem-1024.png (crest A, decision 88)",
        "refs": f"References named in the prompt (decision 70): {REGION_REFS[_r]}; {_FRAME_REFS}"}
SHEETS["finalists"] = {
    "title": "Region crest finalists, A and B per region, for Paul's pick (U21, decision 89)", "flat": False, "decision": 89,
    "exact": True, "shipped": MASTER_CREST, "shipped_note": " (crest A, the master crest every candidate edits)",
    "rows": {stem: f"{REGION_NAMES[r]} {ab}" for r in REGION_FINALISTS for stem, ab in zip(REGION_FINALISTS[r], "AB")},
    "source": "edits of the light master crest, dist/logo/emblem-1024.png (crest A, decision 88)",
    "refs": "References named in the prompts (decision 70): " + "; ".join(f"{REGION_NAMES[r]}, {REGION_REFS[r]}" for r in REGION_FINALISTS)
            + "; " + _FRAME_REFS}


@app.local_entrypoint()
def region_crest(regions: str = "photon-mountain,fluxon-ridge,plasma-prairie", seeds: str = "5,9,13", ground: str = "light"):
    """Region crest candidates, each a FIBO edit of the master crest. ground "light" and its retry "light2" (decision
    89) edit the light master crest and write out/crest-<region>-<ground>-<seed>.png; "navy" is decision 60's method,
    out/crest-<region>-<seed>.png."""
    here = pathlib.Path(__file__).parent
    out = here / "out"; out.mkdir(exist_ok=True)
    master = (here.parent.parent / MASTER_CREST).read_bytes()
    jobs = [(r, int(s)) for r in regions.split(",") for s in seeds.split(",")]
    def prompt(r):
        if ground in REGION_CREST_PROMPTS:
            charge, scheme = REGION_CREST_PROMPTS[ground][r]
            style = {**REGION_LIGHT_STYLE, "aesthetics": {**LIGHT_LOOK["aesthetics"], "color_scheme": scheme}}
            return json.dumps({"edit_instruction": charge + " " + REGION_LIGHT_KEEP, "style": style}, ensure_ascii=False)
        return json.dumps({"edit_instruction": REGION_CREST[r] + " " + REGION_KEEP, "style": REGION_CREST_STYLE}, ensure_ascii=False)
    tag = f"-{ground}" if ground in REGION_CREST_PROMPTS else ""
    for (r, s), res in zip(jobs, fibo_map("edit", [(master, (0, 0, 1, 1), prompt(r), s, None, None, LOGO_SIZE) for r, s in jobs])):
        (out / f"crest-{r}{tag}-{s}.png").write_bytes(res["png"])
        log_runs(out, [{"card": f"crest-{r}{tag}", "seed": s, "mode": "region-crest" + tag, "photo": MASTER_CREST,
                        "attribution_status": res["attribution_status"], "attribution": res["attribution"], "seconds": res.get("seconds")}])
        print("region crest", r, ground, s, "attribution", res["attribution_status"], "seconds", res.get("seconds"))


BOARD_REFS = {  # the pick screen's one line of references (decision 70), per unit
    "U21": "References (decision 70): the Light Fury and Dragonflight's dragons; Al'ar of World of Warcraft; "
           "its Wildhammer gryphons with The Lord of the Rings' Great Eagles. Full sheets: finalists.jpg",
}


def finalists_board(dest: str = "docs/brand-update/units/U21-sheets", regions: str = "photon-mountain,plasma-prairie,fluxon-ridge"):
    """<dest>/pick.png: one screen for Paul's pick (decision 89). A row per region,
    finalists A and B, each at 360 px with 48 and 32 px on white and on Bluebird mist; graded with the navy point, the
    board graded last."""
    from PIL import Image, ImageDraw, ImageFont
    from PIL.PngImagePlugin import PngInfo
    here = pathlib.Path(__file__).parent
    root = here.parent.parent
    sys.path.insert(0, str(root / "tools"))
    import check_ink, navy_point
    navy = check_ink.read_navy(str(root))
    grade = navy_point.NavyPoint(navy).image
    ink, white = tuple(navy), (255, 255, 255)
    fonts = root / "guide" / "public" / "fonts"
    h1, h2, small = (ImageFont.truetype(str(fonts / f"AtkinsonHyperlegible-{w}.ttf"), s) for w, s in (("Bold", 36), ("Bold", 26), ("Regular", 18)))
    M, big, cell_w, row_h = 40, 360, 360 + 24 + 2 * (48 + 32 + 36), 420
    W, H = M + 220 + 2 * cell_w + 40 + M, M + 90 + 3 * row_h + M
    board = Image.new("RGB", (W, H), white)
    d = ImageDraw.Draw(board)
    rows = regions.split(",")
    unit, dec = REGION_UNIT[rows[0]]
    d.text((M, M), f"Region crests: pick A or B per region ({unit}, decision {dec})", font=h1, fill=ink)
    d.text((M, M + 50), BOARD_REFS[unit], font=small, fill=ink)
    y = M + 90
    for r in rows:
        picks = REGION_FINALISTS[r]
        d.text((M, y + big // 2 - 16), REGION_NAMES[r], font=h2, fill=ink)
        for i, (stem, ab) in enumerate(zip(picks, "AB")):
            im = grade(Image.open(_exact_png(here / "out", stem)).convert("RGB"))
            x = M + 220 + i * (cell_w + 40)
            d.text((x, y), f"{ab}: {stem}", font=small, fill=ink)
            board.paste(im.resize((big, big), Image.LANCZOS), (x, y + 28))
            for j, ground in enumerate((white, SHEET_MIST[1])):
                gx = x + big + 24 + j * (48 + 32 + 36)
                d.rectangle((gx - 6, y + 28, gx + 48 + 32 + 18, y + 28 + big), fill=ground, outline=(0xCC, 0xD1, 0xE3))
                board.paste(im.resize((48, 48), Image.LANCZOS), (gx, y + 60))
                board.paste(im.resize((32, 32), Image.LANCZOS), (gx + 56, y + 68))
                board.paste(im.resize((32, 32), Image.LANCZOS).resize((96, 96), Image.NEAREST), (gx - 2, y + 140))
                d.text((gx, y + 250), ("white" if j == 0 else "mist") + "\n48, 32\n32 x3", font=small, fill=ink)
        y += row_h
    board = grade(board)
    prov = {"type": "compositeWithTrainedAlgorithmicMedia", "source": f"pick board of the {unit} finalists in art/render/out/, "
            f"edits of the light master crest, dist/logo/emblem-1024.png (decision {dec})"}
    info = PngInfo(); info.add_itxt("XML:com.adobe.xmp", xmp_packet(prov).decode())
    out = root / dest; out.mkdir(parents=True, exist_ok=True)
    board.save(out / "pick.png", "PNG", optimize=True, pnginfo=info)
    print("pick.png", board.size, (out / "pick.png").stat().st_size // 1024, "KB")


def crest_export(picks: str = ""):
    """dist/crests/<region>-1024.png and -512.png. picks is <region>=<render>,..., e.g. photon-mountain=light2-9 for
    out/crest-photon-mountain-light2-9.png; empty means every final in REGION_FINALS (decisions 89, 107). Each is keyed
    transparent like decision 88's emblem (key_white), the AI-made label rides in an XMP iTXt chunk, then
    tools/navy_point.py (the toe) runs on every file last and the raster test blocks (decision 82)."""
    import subprocess
    from PIL import Image
    from PIL.PngImagePlugin import PngInfo
    here = pathlib.Path(__file__).parent
    root = here.parent.parent
    dest = root / "dist" / "crests"; dest.mkdir(parents=True, exist_ok=True)
    # REGION_FINALS values are full source stems; untouched therma-mesa keeps its pre-rename render
    # stem on disk (decision 125), i.e. out/crest-outdoor-mesa-light-9.png.
    chosen = dict(REGION_FINALS) if not picks else {}
    if picks:
        for pair in picks.split(","):
            r, v = pair.split("=")
            chosen[r] = v if v.startswith("crest-") else f"crest-{r}-{v}"
    sources = [(r, stem, here / "out" / f"{stem}.png") for r, stem in chosen.items()]
    missing = [str(p) for _, _, p in sources if not p.is_file()]
    if missing:
        raise SystemExit(
            "crest_export: missing exact render(s) "
            + ", ".join(missing)
            + "; refusing stale rename fallback"
        )
    written = []
    for r, stem, path in sources:
        img = key_white(Image.open(path))
        prov = {"type": "compositeWithTrainedAlgorithmicMedia", "seed": int(stem.rsplit("-", 1)[1]),
                "source": f"edit of {MASTER_CREST} (crest A, decision 88), itself an edit of {SHIELD}, the 2014 shield; "
                          "white ground keyed out"}
        info = PngInfo(); info.add_itxt("XML:com.adobe.xmp", xmp_packet(prov).decode())
        for s in (1024, 512):
            img.resize((s, s), Image.LANCZOS).save(dest / f"{r}-{s}.png", "PNG", optimize=True, pnginfo=info)
            written.append(dest / f"{r}-{s}.png")
    tools = root / "tools"
    subprocess.run([sys.executable, "-I", str(tools / "navy_point.py"), *map(str, written)], check=True)
    for f in written:
        print(f.name, f.stat().st_size // 1024, "KB", Image.open(f).size, Image.open(f).mode)
    subprocess.run([sys.executable, "-I", str(tools / "check_ink.py"), "--raster", "--block", "--dir", str(dest)], check=True)


# Claudius's square icon for the Claude Code plugin directory (Paul in the Claudius session, 2026-11-15: "You gotta make
# the image of the dude"): his chosen card art (decision 50) cropped to head and shoulders, then a FIBO edit at 1024.
CLAUDIUS_CROP = (870 / 1440, 30 / 720, 1330 / 1440, 490 / 720)
CLAUDIUS_ICON = ("Turn this into a head-and-shoulders portrait of this exact gnome that fills the square frame. Keep his face, "
                 "smile, brass goggles on his forehead, curly brown hair, short beard, big pointed ears and leather vest "
                 "exactly as they are. Remove the glowing slate and his hands. Replace the workshop with a plain deep navy "
                 "background and a soft warm gold rim light behind his head. No text, no letters.")


@app.local_entrypoint()
def claudius_icon(seeds: str = "7,13,21"):
    """Claudius's directory icon candidates at 1024 x 1024; writes out/claudius-icon-<seed>.png."""
    out = pathlib.Path(__file__).parent / "out"
    src = (out / "claudius-game-7.png").read_bytes()
    style = {**STYLE["wow"], "context": "World of Warcraft game character portrait for a square app icon; no text"}
    prompt = json.dumps({"edit_instruction": CLAUDIUS_ICON, "style": style}, ensure_ascii=False)
    ss = [int(s) for s in seeds.split(",")]
    for s, res in zip(ss, fibo_map("edit", [(src, CLAUDIUS_CROP, prompt, s, None, None, LOGO_SIZE) for s in ss])):
        (out / f"claudius-icon-{s}.png").write_bytes(res["png"])
        log_runs(out, [{"card": "claudius-icon", "seed": s, "mode": "claudius-icon", "photo": "out/claudius-game-7.png", "attribution_status": res["attribution_status"], "attribution": res["attribution"]}])
        print("claudius-icon", s, "attribution", res["attribution_status"])

# Solarpunk Frontier place art (decision 100): Colorado landmarks first, sunlit modern sandstone/timber/solar-glass
# innovation campuses second, real-world strategy-game clarity and photonic energy arcs on top.
# Runs on Apache-2.0 open weights (Qwen/Qwen-Image-Edit) so external contributors/contractors need no org Bria key.
SOLARPUNK_SPACE = "Qwen/Qwen-Image-Edit"
SOLARPUNK_PLACES = {
    "boulder": (
        "flatirons-2007-pd.jpg",
        (0.07, 0.22, 1.0, 0.84),
        "Transform this photograph into a bright, welcoming Solarpunk Frontier architectural concept illustration. "
        "Keep Boulder's tilted red-brown Flatirons sandstone slabs leaning against the forested ponderosa-pine Green Mountain ridge clearly recognizable across the center-right. "
        "Remove the small stadium light tower in the trees. "
        "In the sunlit foothills meadow below the Flatirons, build a welcoming modern Colorado innovation campus of warm red sandstone terraces, honey-timber and curved solar-panel glass arch pavilions, green lawns, and small founders and engineers walking sandstone garden paths, with thin delicate golden-amber light arcs connecting the rooftops. "
        "Keep a clear pale sky-blue Colorado morning sky with soft white morning mist drifting across the left third, never yellow-washed. "
        "Clean architectural digital painting, crisp natural pine greens, warm terracotta sandstone, bright blue-white daylight, deep navy shadows, no black, no castles, no elves, no dragons, no text, no letters.",
    ),
    "golden": (
        "table-mountains-golden-ccby.jpg",
        (0.10, 0.05, 0.90, 0.79),
        "Transform this photograph into a bright, welcoming Solarpunk Frontier architectural concept illustration. "
        "Keep North and South Table Mountains above Golden, Colorado clearly recognizable with their flat dark basalt-capped mesas across the skyline. "
        "Replace the golf course and houses with Colorado prairie grass, wildflowers, sandstone walkways, a clear mountain creek, and a welcoming modern Colorado clean-energy and robotics campus terraced cleanly into the lower slope of South Table Mountain: warm red sandstone walls, honey-timber and curved solar-panel glass dome pavilions, small founders and engineers on the paths, and thin delicate gold and sky-blue energy lines along the terraces. "
        "Keep a clear pale sky-blue Colorado morning sky with soft white morning mist across the left valley, never yellow-washed. "
        "Clean architectural digital painting, crisp greens and warm sandstone, bright natural morning light, deep navy shadows, no black, no dwarves, no statues, no monsters, no medieval ruins, no text, no letters.",
    ),
}


def solarpunk(cards: str = "boulder,golden", seeds: str = "11,23,37"):
    """Render Solarpunk Frontier candidates on Apache-2.0 Qwen/Qwen-Image-Edit; writes out/<card>-qwen-<seed>.png."""
    import httpx
    from gradio_client import Client, handle_file
    from PIL import Image
    here = pathlib.Path(__file__).parent
    out = here / "out"; out.mkdir(exist_ok=True)
    client = Client(SOLARPUNK_SPACE, verbose=False)
    for c in cards.split(","):
        photo, crop, prompt = SOLARPUNK_PLACES[c]
        src_img = Image.open(here / "src" / photo).convert("RGB")
        w, h = src_img.size
        cropped = src_img.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h))).resize((1440, 720), Image.LANCZOS)
        src_path = out / f"src-{c}.png"; cropped.save(src_path, "PNG")
        for s in [int(x) for x in seeds.split(",")]:
            result, _ = client.predict(handle_file(str(src_path)), prompt, s, False, 4.0, 28, False, api_name="/infer")
            item = result[0] if isinstance(result, list) else result
            img_ref = item.get("image") if isinstance(item, dict) and "image" in item else item
            ref = img_ref.get("path") or img_ref.get("url") if isinstance(img_ref, dict) else img_ref
            raw = httpx.get(ref, headers=client.headers, timeout=60).content if str(ref).startswith("http") else pathlib.Path(ref).read_bytes()
            Image.open(io.BytesIO(raw)).convert("RGB").save(out / f"{c}-qwen-{s}.png", "PNG")
            log_runs(out, [{"card": f"{c}-qwen", "seed": s, "mode": "solarpunk-qwen", "photo": photo,
                            "model": SOLARPUNK_SPACE, "license": "Apache-2.0", "space": SOLARPUNK_SPACE}])
            print("solarpunk", c, s, SOLARPUNK_SPACE)


def solarpunk_export(cards: str = "boulder,golden"):
    """Export picked Qwen/Qwen-Image-Edit winners to dist/places/ and dist/social/, then run navy_point and check_ink."""
    import subprocess
    from PIL import Image
    here = pathlib.Path(__file__).parent
    root = here.parent.parent
    out, dest = here / "out", root / "dist" / "places"
    dest.mkdir(parents=True, exist_ok=True)
    exported = []
    for c in cards.split(","):
        stem = PLACE_ART[c]
        seed = int(stem.rsplit("-", 1)[1])
        img = Image.open(out / f"{stem}.png").convert("RGB").resize((1440, 720), Image.LANCZOS)
        buf = io.BytesIO(); img.save(buf, "JPEG", quality=86, optimize=True, progressive=True)
        prov = {"type": "compositeWithTrainedAlgorithmicMedia", "seed": seed, "source": photo_source(c),
                "model": "Qwen-Image-Edit (Apache-2.0)", "license": "Apache-2.0"}
        (dest / f"{c}.jpg").write_bytes(with_provenance(buf.getvalue(), prov))
        exported.append(str(dest / f"{c}.jpg"))
    card_map = {"boulder": "coloradostartups.org", "golden": "brand"}
    picked_cards = [card_map[c] for c in cards.split(",") if c in card_map]
    if picked_cards:
        compose_all(",".join(picked_cards))
        exported.extend(str(root / "dist" / "social" / f"{k}.jpg") for k in picked_cards)
    subprocess.run([sys.executable, "-I", str(root / "tools" / "navy_point.py"), *exported], check=True)
    subprocess.run([sys.executable, "-I", str(root / "tools" / "check_ink.py"), "--raster", "--block", *exported], check=True)


# The city Solarpunk pass on FIBO 2.0 (decisions 105 and 110): Denver, Colorado Springs and Fort Collins repainted to
# match the shipped Boulder and Golden paintings (decision 101), with Bria's edit method (decision 41) on our ZeroGPU
# Space. `ref` passes a shipped painting, our own art, as <image_2> for its drawing style only. No creatures, castles or
# peoples: those live in the region paintings (decision 105). No sacred place (art/direction/13-photography.md), so
# Colorado Springs is Cheyenne Mountain, never Tava (Pikes Peak) or Garden of the Gods.
CITY_LOOK = ("Repaint this whole photo as a bright Solarpunk Frontier architectural concept illustration: clean fine ink "
             "linework with soft watercolor wash, a clear pale sky-blue morning sky warming to soft cream at the horizon, "
             "crisp natural greens, warm sandstone, clear glass with sky-blue reflections, and three thin delicate gold "
             "and sky-blue light arcs sweeping across the upper sky. ")
CITY_REF = ("Use the drawing style, linework and colors of <image_2> only; take none of its mountains, mesas or "
            "buildings. ")
CITY_TAIL = (" A few small founders and engineers walk the paths. Deep navy for the darkest lines and shadows, never "
             "black. No castles, no towers of stone, no creatures, no fantasy peoples, no text, no letters, no signs, "
             "no logos.")
CITY_STYLE = {"style_medium": "digital illustration",
              "artistic_style": "architectural concept illustration, clean fine ink linework with soft watercolor wash, bright and airy",
              "context": "Solarpunk Frontier architectural concept illustration of a real Colorado city for a founders "
                         "community; the image contains no text",
              "aesthetics": {"color_scheme": "pale sky blue and soft cream sky, warm red and honey sandstone, fresh pine "
                                             "and meadow greens, clear glass with sky-blue reflections, thin gold (#FFD100) "
                                             "and sky-blue light arcs, deep navy (#001970) for the darkest lines, never black",
                             "mood_atmosphere": "bright, optimistic, welcoming, sunlit morning"},
              "text_render": []}
SOLARPUNK_CITIES = {  # photo in art/render/src/, crop as fractions, then the place's own instruction
    "denver": ("denver-skyline-usfws-pd.jpg", (0.4, 0.25, 1.0, 0.701),
               "Keep downtown Denver's cluster of skyscrapers clearly recognizable in the middle distance, in their exact "
               "shapes and places, with the broad Front Range mountains rising behind them, and keep the golden "
               "cottonwood tree at the left edge. Replace the flat dry grassland in the foreground with a welcoming "
               "modern Colorado innovation campus: low glass-and-sandstone halls with curved solar-glass roofs and green "
               "rooftop gardens, honey-timber pergolas, a sleek electric light-rail train on a slender arched viaduct, "
               "prairie grass, wildflowers and a clear canal."),
    "springs": ("cheyenne-mountain-cc0.jpg", (0.0, 0.1, 1.0, 0.85),
                "Keep Cheyenne Mountain's broad forested summit ridge exactly in its shape and place across the "
                "background, with its top clear under a few soft white clouds, and add no other peak. Remove the street, "
                "traffic lights, power lines, poles, cars and every sign. In their place build a welcoming modern "
                "Colorado aerospace and space-science campus on the green foothills below the mountain: glass-and-"
                "sandstone halls in warm pink-red sandstone with curved solar-glass roofs and green rooftop gardens, a "
                "small white observatory dome, two satellite dishes, a sandstone plaza with garden paths and ponderosa "
                "pines, and one small electric glider high in the sky."),
    "fortcollins": ("poudre-canyon-greyrock-ccby.jpg", (0.0, 0.22, 1.0, 0.8867),
                    "Keep Poudre Canyon's steep rocky wall on the left, its ponderosa pines and the far granite ridges "
                    "exactly in their shapes and places. Along the canyon floor add the clear Cache la Poudre River, and "
                    "on its banks a welcoming modern Colorado clean-energy research campus: glass-and-sandstone halls "
                    "with curved solar-glass roofs and green rooftop gardens, honey-timber footbridges over the river, a "
                    "small water-powered turbine house of sandstone and glass, garden paths and golden rabbitbrush in "
                    "bloom."),
}


def solarpunk_fibo(cards: str = "denver", seeds: str = "7", ref: str = ""):
    """FIBO 2.0 edits of SOLARPUNK_CITIES; writes out/<city>-solar-<seed>.png, or out/<city>-solarref-<seed>.png with
    --ref <shipped place>, which sends dist/places/<ref>.jpg as <image_2>. One call per city and seed: reserve them first
    with tools/fibo_budget.py."""
    here = pathlib.Path(__file__).parent
    out = here / "out"; out.mkdir(exist_ok=True)
    ref_path = str(here.parent.parent / "dist" / "places" / f"{ref}.jpg") if ref else None
    jobs = [(c, int(s)) for c in cards.split(",") for s in seeds.split(",")]
    args = [((here / "src" / SOLARPUNK_CITIES[c][0]).read_bytes(), SOLARPUNK_CITIES[c][1],
             json.dumps({"edit_instruction": CITY_LOOK + (CITY_REF if ref else "") + SOLARPUNK_CITIES[c][2] + CITY_TAIL,
                         "style": CITY_STYLE}, ensure_ascii=False), s, ref_path, None) for c, s in jobs]
    kind = "solarref" if ref else "solar"
    for (c, s), res in zip(jobs, fibo_map("edit", args)):  # each row logged as it lands
        (out / f"{c}-{kind}-{s}.png").write_bytes(res["png"])
        log_runs(out, [{"card": c, "seed": s, "mode": f"city-{kind}", "photo": SOLARPUNK_CITIES[c][0],
                        **({"ref": f"dist/places/{ref}.jpg"} if ref else {}), "attribution_status": res["attribution_status"],
                        "attribution": res["attribution"], "seconds": res["seconds"]}])
        print(c, kind, s, "attribution", res["attribution_status"], res["seconds"])


def _city_jpeg(stem: str, c: str) -> bytes:
    """One city painting, 1440x720 JPEG with the AI-made label and the photo credit in the XMP (graded after)."""
    from PIL import Image
    img = Image.open(pathlib.Path(__file__).parent / "out" / f"{stem}.png").convert("RGB").resize((1440, 720), Image.LANCZOS)
    buf = io.BytesIO(); img.save(buf, "JPEG", quality=86, optimize=True, progressive=True)
    return with_provenance(buf.getvalue(), {"type": "compositeWithTrainedAlgorithmicMedia", "seed": int(stem.rsplit("-", 1)[1]),
                                            "source": photo_source(c)})


def solarpunk_fibo_export(picks: str = "denver=solar-13"):
    """picks: <city>=<render>, comma-separated, one painting a city (Paul, 2026-12-07: no A/B; decision 110). Each ships
    to dist/places/<city>.jpg, then the navy point and the blocking raster test."""
    import subprocess
    root = pathlib.Path(__file__).resolve().parents[2]
    written = []
    for c, pick in (p.split("=") for p in picks.split(",")):
        out = root / "dist" / "places" / f"{c}.jpg"
        out.write_bytes(_city_jpeg(f"{c}-{pick}", c))
        written.append(str(out))
    subprocess.run([sys.executable, "-I", str(root / "tools" / "navy_point.py"), *written], check=True)
    subprocess.run([sys.executable, "-I", str(root / "tools" / "check_ink.py"), "--raster", "--block", *written], check=True)


# The name alone, composited after (decision 37: no text inside the art; decision 46: no tagline, no on-image chip).
# Aileron ships with FIBO 2.0's own files. The AI-made label and the photo credit travel in the IPTC packet
# (with_provenance); full credits with links: dist/README.md.
CARD_TITLE = {"coloradostartups.org": "Colorado Startups", "brand": "Colorado Startups", "claudius": "Claudius",
              "link": "Linken", "legallas": "Legallas"}
CARD_ART = {"coloradostartups.org": "boulder-qwen-23", "brand": "golden-qwen-37", "claudius": "claudius-game-7",
            "link": "link-game-13", "legallas": "legallas-game-13"}  # <source>-<kind>-<seed> in art/render/out/; decisions 50, 57, 100
PLACE_ART = {"boulder": "boulder-qwen-23", "golden": "golden-qwen-37", "denver": "denver-solar-13",
             "springs": "springs-solar-7", "fortcollins": "fortcollins-solar-7"}  # <place>-<lean>-<seed> in art/render/out/
PHOTO_CREDIT = {  # rides in csart:Source; CC BY 2.0 and 2.5 4(b) allow credit "in any reasonable manner"
    "boulder": "public-domain photo by Jimbo Herndan",
    "golden": "photo by James St. John, CC BY 2.0",
    "denver": "photo by Rich Keen / DPRA for USFWS Mountain-Prairie, CC BY 2.0",
    "springs": "CC0 photo by Thomson200",  # Cheyenne Mountain (decision 110); the Pikes Peak photo by Huttarl, CC BY 2.5, is no longer used
    "fortcollins": "photo by Charles Willgren, CC BY 2.0",
}


def photo_source(place: str) -> str:
    photo = SOLARPUNK_CITIES[place][0] if place in SOLARPUNK_CITIES else EDITS[place]["photo"]  # decision 110
    return f"edit of a {PHOTO_CREDIT[place]} (art/render/src/{photo})"


@app.function(image=image, volumes={"/cache": weights}, secrets=[modal.Secret.from_name("fibo-hf")], timeout=600)
def compose(png: bytes, title: str, prov: dict, align: str = "left") -> bytes:
    from PIL import Image, ImageDraw, ImageFont
    font = aileron()
    img = Image.open(io.BytesIO(png)).convert("RGB").resize((1280, 640), Image.LANCZOS)
    big = ImageFont.truetype(font, 76)
    tw = ImageDraw.Draw(img).textbbox((0, 0), title, font=big)[2]
    pad = 26
    rect_w = max(120, tw) + pad * 2
    x0 = img.size[0] - 50 - rect_w if align == "right" else 50
    tx = x0 + pad
    img = Image.alpha_composite(img.convert("RGBA"), plate(img.size, x0 + rect_w - pad, x0=x0))
    d = ImageDraw.Draw(img)
    d.rectangle((tx, 56, tx + 120, 62), fill=(195, 0, 47, 255))
    d.text((tx, 72), title, font=big, fill=(0, 25, 112, 255))
    buf = io.BytesIO(); img.convert("RGB").save(buf, "JPEG", quality=92, optimize=True, progressive=True)
    return with_provenance(buf.getvalue(), prov)  # then tools/navy_point.py, the last step (decision 82)


def plate(size, text_right, x0: int = 50):
    """A light plate behind the name: white at 85% under navy type (plan section 6; decision 82). Replaces the navy
    scrim and the white name. One height for every card, deep enough for a descender."""
    from PIL import Image, ImageDraw
    layer = Image.new("RGBA", size, (255, 255, 255, 0))
    ImageDraw.Draw(layer).rounded_rectangle((x0, 30, max(x0 + 146, text_right) + 26, 178), radius=14, fill=(255, 255, 255, 217))
    return layer


def aileron() -> str:
    """Aileron Regular (CC0): the copy in guide/public/fonts, or FIBO 2.0's own file where the repo is absent (Modal)."""
    local = pathlib.Path(__file__).resolve().parents[2] / "guide" / "public" / "fonts" / "Aileron-Regular.otf"
    if local.exists():
        return str(local)
    from huggingface_hub import hf_hub_download
    return hf_hub_download("briaai/Fibo-2.0-dev", "Aileron-Regular.otf", subfolder="fonts", cache_dir="/cache" if os.path.isdir("/cache") else None)


# Decisions 8 and 46: model-made images carry their AI-made label (DigitalSourceType) and photo credit (csart:Source)
# in metadata. Only the IPTC AI fields and the art namespace, the provenance packet tools/vendor/export_scan.py
# accepts (#691); no EXIF, no camera or location data.
def xmp_packet(prov: dict) -> bytes:
    from xml.sax.saxutils import quoteattr
    iptc = "http://cv.iptc.org/newscodes/digitalsourcetype/"
    attrs = {"Iptc4xmpExt:DigitalSourceType": iptc + prov["type"],
             "Iptc4xmpExt:AISystemUsed": prov.get("model", "FIBO 2.0 (Bria), briaai/Fibo-2.0-dev"),
             **({"csart:Seed": str(prov["seed"])} if "seed" in prov else {}),  # a contact sheet has many seeds, so none
             "csart:Source": prov["source"], "csart:ModelLicense": prov.get("license", "Bria FIBO 2 Free plan")}
    packet = ('<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
              '<rdf:Description rdf:about="" xmlns:Iptc4xmpExt="http://iptc.org/std/Iptc4xmpExt/2008-02-29/" '
              'xmlns:csart="https://coloradostartups.org/ns/art/1.0/" '
              + " ".join(f"{k}={quoteattr(v)}" for k, v in attrs.items()) + "/></rdf:RDF></x:xmpmeta>").encode()
    return packet


def with_provenance(jpg: bytes, prov: dict) -> bytes:
    seg = b"http://ns.adobe.com/xap/1.0/\x00" + xmp_packet(prov)
    at = 4 + int.from_bytes(jpg[4:6], "big") if jpg[2:4] == b"\xff\xe0" else 2  # after the JFIF header
    return jpg[:at] + b"\xff\xe1" + (len(seg) + 2).to_bytes(2, "big") + seg + jpg[at:]


@app.local_entrypoint()
def compose_all(cards_only: str = ""):
    here = pathlib.Path(__file__).parent
    out = here / "out"; cards = here.parent.parent / "dist" / "social"; cards.mkdir(parents=True, exist_ok=True)
    names = cards_only.split(",") if cards_only else list(CARD_TITLE)
    src = {c: out / f"{CARD_ART[c]}.png" for c in names}
    missing = [str(p) for p in src.values() if not p.exists()]
    if missing:
        raise SystemExit("compose_all: missing source render(s): " + ", ".join(missing))
    def prov(c):
        source, kind, seed = CARD_ART[c].rsplit("-", 2)
        if kind == "qwen" and source in EDITS:  # contributor/contractor Apache-2.0 photo edit
            return {"type": "compositeWithTrainedAlgorithmicMedia", "seed": int(seed), "source": photo_source(source),
                    "model": "Qwen-Image-Edit (Apache-2.0)", "license": "Apache-2.0"}
        if kind in ("edit", "game", "film", "wow", "wowsky", "solarpunk") and source in EDITS:  # every place image starts from a real photo
            return {"type": "compositeWithTrainedAlgorithmicMedia", "seed": int(seed), "source": photo_source(source)}
        return {"type": "trainedAlgorithmicMedia", "seed": int(seed), "source": "text to image"}
    for c, jpg in zip(names, (compose.starmap if LANE == "modal" else lambda xs: [compose.local(*x) for x in xs])([(src[c].read_bytes(), CARD_TITLE[c], prov(c)) for c in names])):
        (cards / f"{c}.jpg").write_bytes(jpg)
        print(c, len(jpg) // 1024, "KB")


def places():
    """dist/places/<place>.jpg: each place's painting (decision 43), 1440x720 JPEG, no text on the image (decision 46).
    The AI-made label and photo credit ride in the IPTC packet; full credits in dist/README.md. Pillow only, seconds."""
    from PIL import Image
    here = pathlib.Path(__file__).parent
    dest = here.parent.parent / "dist" / "places"; dest.mkdir(parents=True, exist_ok=True)
    for c in PLACE_ART:
        img = Image.open(here / "out" / f"{PLACE_ART[c]}.png").convert("RGB").resize((1440, 720), Image.LANCZOS)
        buf = io.BytesIO(); img.save(buf, "JPEG", quality=86, optimize=True, progressive=True)
        jpg = with_provenance(buf.getvalue(), {"type": "compositeWithTrainedAlgorithmicMedia", "seed": int(PLACE_ART[c].rsplit("-", 1)[1]),
                                               "source": photo_source(c)})
        (dest / f"{c}.jpg").write_bytes(jpg)
        print(c, len(jpg) // 1024, "KB")


# The website's art (Paul, 2026-11-14: "Yes, render all 7"): its three keepers, the 404 passage, founders and
# guides scenes and the stone texture, in the game look. The keepers replace Anima art whose licence allows only
# non-commercial use; the scenes keep the website's picks' subjects (coloradostartups.org art/finals.json).
HALL_LOOK = {
    "lighting": {"conditions": "warm, bright, magical light", "direction": "key light from the upper left, warm fill", "shadows": "soft"},
    "photographic_characteristics": {"depth_of_field": "deep", "focus": "sharp throughout", "camera_angle": "eye-level", "lens_focal_length": "standard"},
    "text_render": [], **STYLE["wow"],
}
KEEPER = ("plain flat warm cream background with nothing else in it", "4:5 portrait, the keeper from the waist up, centred, "
          "head in the upper third, generous cream margin on every side")
HALL = {
    "communitas": ((960, 1200), {
        "short_description": "Communitas, Keeper of the Doors, a warm dwarf woman who welcomes newcomers",
        "objects": [{"description": "a sturdy, kind dwarf woman with long copper-red braids, rosy cheeks and a welcoming smile, a sky-blue "
                     "hooded cloak over a brown leather tunic, a ring of brass keys at her belt, holding up a glowing brass lantern on a "
                     "tall wooden pole", "location": "centre", "relationship": "the only subject", "relative_size": "large within frame"}],
        "background_setting": KEEPER[0],
        "aesthetics": {"composition": KEEPER[1], "color_scheme": "sky blue cloak, copper hair, warm brass and leather on cream", "mood_atmosphere": "welcoming, warm, kind"},
        "context": "World of Warcraft game character portrait of a community's AI guide for a website; no text, no letters, no logo",
        **HALL_LOOK}),
    "resourcus": ((960, 1200), {
        "short_description": "Resourcus, an elder gnome mapkeeper who knows every startup resource",
        "objects": [{"description": "a small, wise elder gnome with a long white beard and bright eyes, brass goggles on a tall pointed brass "
                     "hat, a pine-green coat with brass buttons, holding a brass compass over a blank hand-painted map with drawn "
                     "mountains and rivers and no writing", "location": "centre", "relationship": "the only subject", "relative_size": "large within frame"}],
        "background_setting": KEEPER[0],
        "aesthetics": {"composition": KEEPER[1], "color_scheme": "pine green coat, white beard, polished brass on cream", "mood_atmosphere": "wise, helpful, curious"},
        "context": "World of Warcraft game character portrait of a community's AI guide for a website; no text, no letters, no logo",
        **HALL_LOOK}),
    "publicus": ((960, 1200), {
        "short_description": "Publicus, Herald of the Hall, a cheerful dwarf herald",
        "objects": [{"description": "a stocky, cheerful dwarf herald with a long copper-red braided beard, a red cap with a white feather, an "
                     "ember-red tabard over chain mail, holding a large blank broadsheet high in one hand, with no writing on it, and a "
                     "leather satchel of rolled scrolls", "location": "centre", "relationship": "the only subject", "relative_size": "large within frame"}],
        "background_setting": KEEPER[0],
        "aesthetics": {"composition": KEEPER[1], "color_scheme": "ember red tabard and cap, copper beard, steel and leather on cream", "mood_atmosphere": "cheerful, bold, newsy"},
        "context": "World of Warcraft game character portrait of a community's AI guide for a website; no text, no letters, no logo",
        **HALL_LOOK}),
    "passage": ((1344, 768), {
        "short_description": "A lantern-lit passage carved through pink Pikes Peak granite, where a cog railway ends at a blank stone wall",
        "objects": [{"description": "a brass steam cog-railway engine on a small cart, on toothed rails that run down the passage", "location": "centre left", "relationship": "on the rails", "relative_size": "medium"},
                    {"description": "a smooth, blank, unfinished stone wall where the rails end, with scaffolding and tools beside it, no writing, no signs", "location": "centre right", "relationship": "the end of the passage", "relative_size": "medium"}],
        "background_setting": "a tunnel of pink and rose granite with hanging lanterns, opening at the far left onto a snowy Colorado peak under a gold sky",
        "aesthetics": {"composition": "wide 16:9, the rails leading the eye to the blank wall", "color_scheme": "pink granite, warm lantern gold, brass, a cool blue sky", "mood_atmosphere": "a build still in progress, curious, inviting"},
        "context": "World of Warcraft game environment concept art for a website's page-not-found scene; no text, no letters, no signs",
        **HALL_LOOK}),
    "founders": ((1344, 768), {
        "short_description": "Founders build a glowing fusion core in a red sandstone workshop below the Flatirons",
        "objects": [{"description": "a small team of founders, a dwarf, a gnome, an elf and a human, building a glowing teal fusion core held in a large brass ring on a workbench", "location": "centre", "relationship": "working together", "relative_size": "large"}],
        "background_setting": "a warm red sandstone workshop with brass tools and gears, a big arched window showing Boulder's tilted red Flatirons in sunlight",
        "aesthetics": {"composition": "wide 16:9, the team and the core in the centre, the window behind", "color_scheme": "red sandstone, glowing teal, brass gold, green pines", "mood_atmosphere": "focused, hopeful, inventive"},
        "context": "World of Warcraft game environment concept art for a website scene about founders; no text, no letters, no signs",
        **HALL_LOOK}),
    "guides": ((1344, 768), {
        "short_description": "Two founders plan a route on a hand-drawn map of the Front Range above Denver",
        "objects": [{"description": "two founders, a gnome and a human, leaning over a table and marking a picture map drawn only with little painted peaks, blue rivers and green forests: no writing anywhere on it, no labels, no letters, no script, no numbers", "location": "centre", "relationship": "planning together", "relative_size": "large"},
                    {"description": "a polished copper rocket model and a small brass satellite on the table", "location": "right", "relationship": "beside the map", "relative_size": "small"}],
        "background_setting": "a high study with tall windows showing snowy Front Range peaks above the Denver skyline at golden hour",
        "aesthetics": {"composition": "wide 16:9, the table in the foreground, the view behind", "color_scheme": "copper and brass, warm wood, snowy peaks, gold sky", "mood_atmosphere": "guiding, ambitious, friendly"},
        "context": "World of Warcraft game environment concept art for a website scene about guides; no text, no letters, no signs",
        **HALL_LOOK}),
    "stone": ((1024, 1024), {
        "short_description": "A seamless, tileable texture swatch of smooth carved warm sandstone",
        "objects": [], "background_setting": "the whole frame is the stone surface, seen straight on",
        "aesthetics": {"composition": "an even all-over pattern like a sample swatch, no focal point, no edges, no lighting gradient, no light falloff, no banding", "color_scheme": "warm sand and soft ochre", "mood_atmosphere": "calm"},
        "lighting": {"conditions": "flat, even light", "direction": "none", "shadows": "none"},
        "photographic_characteristics": {"depth_of_field": "deep", "focus": "sharp throughout", "camera_angle": "top-down", "lens_focal_length": "standard"},
        "text_render": [], "style_medium": "digital painting", "artistic_style": "hand-painted game texture, soft mottling, fine grain",
        "context": "A seamless tile for a website's background texture; no text"}),
}


@app.local_entrypoint()
def hall(names: str = "communitas,resourcus,publicus,passage,founders,guides,stone", seed: int = 3):
    """The website's art: text to image at each item's size; writes out/hall-<name>-<seed>.png."""
    out = pathlib.Path(__file__).parent / "out"; out.mkdir(exist_ok=True)
    picked = names.split(",")
    for n, res in zip(picked, fibo_map("render", [(json.dumps(HALL[n][1], ensure_ascii=False), seed, HALL[n][0]) for n in picked])):
        (out / f"hall-{n}-{seed}.png").write_bytes(res["png"])
        log_runs(out, [{"card": f"hall-{n}", "seed": seed, "mode": "hall", "attribution_status": res["attribution_status"], "attribution": res["attribution"]}])
        print("hall", n, seed, "attribution", res["attribution_status"])


def hall_export(picks: str = ""):
    """dist/website/: the chosen renders at the website's sizes (coloradostartups.org art/concepts/finals.md).
    picks: name=seed pairs, e.g. communitas=3,resourcus=8. Keepers 960 x 1200 and a 320 head crop; scenes 1344 x 756
    JPEG; the stone tile 1024 PNG. Every file keeps the AI-made label in its XMP."""
    from PIL import Image
    from PIL.PngImagePlugin import PngInfo
    here = pathlib.Path(__file__).parent
    dest = here.parent.parent / "dist" / "website"; dest.mkdir(parents=True, exist_ok=True)
    for pair in picks.split(","):
        n, seed = pair.split("=")
        img = Image.open(here / "out" / f"hall-{n}-{seed}.png").convert("RGB")
        prov = {"type": "trainedAlgorithmicMedia", "seed": int(seed), "source": "text to image"}
        info = PngInfo(); info.add_itxt("XML:com.adobe.xmp", xmp_packet(prov).decode())
        if HALL[n][0] == (960, 1200):  # a keeper
            img.save(dest / f"{n}.png", "PNG", optimize=True, pnginfo=info)
            side = 576; left = (960 - side) // 2
            img.crop((left, 90, left + side, 90 + side)).resize((320, 320), Image.LANCZOS).save(dest / f"{n}-small.png", "PNG", optimize=True, pnginfo=info)
            print(n, "960x1200 and 320x320")
        elif n == "stone":
            img.save(dest / "stone.png", "PNG", optimize=True, pnginfo=info)
            print(n, img.size)
        else:  # a scene: the website's 1344 x 756 crop
            buf = io.BytesIO(); img.crop((0, 6, 1344, 762)).save(buf, "JPEG", quality=86, optimize=True, progressive=True)
            (dest / f"{n}.jpg").write_bytes(with_provenance(buf.getvalue(), prov))
            print(n, "1344x756")


# Cards for the region and project repos (finish plan, package G), from the shipped place and region paintings committed
# in dist/places/ and dist/regions/: the raw renders in out/ are gitignored, so nothing here depends on them.
REPO_CARDS = {
    "photon-mountain": ("places", "denver", "Photon Mountain"),
    "fluxon-ridge": ("regions", "fluxon-ridge", "Fluxon Ridge"),
    "plasma-prairie": ("regions", "plasma-prairie", "Plasma Prairie"),
    "neuron-basin": ("regions", "neuron-basin", "Neuron Basin"),
    "graviton-upland": ("regions", "graviton-upland", "Graviton Upland"),
    "therma-mesa": ("regions", "therma-mesa", "Therma Mesa"),
    "zeolite-plateau": ("regions", "zeolite-plateau", "Zeolite Plateau"),
    "startup-credits": ("places", "golden", "Startup Credits"),
}


REPO_CARD_ALIGN = {
    "zeolite-plateau": "right",  # open sky above Grand Mesa; keeps solar falcon clear of the plate (decision 57)
    "fluxon-ridge": "right",  # open sky above right bluffs; keeps griffins clear of the plate
    "graviton-upland": "right",  # open blue sky above right horizon; keeps launching pegasi clear of the plate
}


def repo_cards(cards_only: str = ""):
    """The repo cards from the shipped place and region paintings, keeping each painting's own XMP provenance exactly."""
    import re
    import subprocess
    import xml.etree.ElementTree as ET
    root = pathlib.Path(__file__).resolve().parents[2]
    dist = root / "dist"
    rdf = "http://www.w3.org/1999/02/22-rdf-syntax-ns#"
    iptc = "http://iptc.org/std/Iptc4xmpExt/2008-02-29/"
    csart = "https://coloradostartups.org/ns/art/1.0/"
    def source_provenance(jpg: bytes, folder: str, key: str) -> dict:
        packet = re.search(rb"<x:xmpmeta.*?</x:xmpmeta>", jpg, re.S)
        if not packet:
            if folder == "places" and key in PLACE_ART:
                return {"type": "compositeWithTrainedAlgorithmicMedia", "seed": int(PLACE_ART[key].rsplit("-", 1)[1]), "source": photo_source(key)}
            return {"type": "compositeWithTrainedAlgorithmicMedia", "source": f"shipped art dist/{folder}/{key}.jpg"}
        desc = next(ET.fromstring(packet.group(0)).iter(f"{{{rdf}}}Description"))
        prov = {"type": desc.attrib[f"{{{iptc}}}DigitalSourceType"].rstrip("/").rsplit("/", 1)[-1],
                "model": desc.attrib[f"{{{iptc}}}AISystemUsed"],
                "license": desc.attrib[f"{{{csart}}}ModelLicense"],
                "source": desc.attrib[f"{{{csart}}}Source"]}
        if f"{{{csart}}}Seed" in desc.attrib:
            prov["seed"] = int(desc.attrib[f"{{{csart}}}Seed"])
        return prov
    names = [c.strip() for c in cards_only.split(",") if c.strip()] if cards_only else list(REPO_CARDS)
    unknown = [c for c in names if c not in REPO_CARDS]
    if unknown:
        raise SystemExit("repo_cards: unknown card(s): " + ", ".join(unknown))
    written = []
    for repo in names:
        folder, key, title = REPO_CARDS[repo]
        source = (dist / folder / f"{key}.jpg").read_bytes()
        jpg = compose.local(source, title, source_provenance(source, folder, key), align=REPO_CARD_ALIGN.get(repo, "left"))
        out = dist / "social" / f"{repo}.jpg"
        out.write_bytes(jpg)
        written.append(str(out))
        print(repo, len(jpg) // 1024, "KB")
    subprocess.run([sys.executable, "-I", str(root / "tools" / "navy_point.py"), *written], check=True)
    subprocess.run([sys.executable, "-I", str(root / "tools" / "check_ink.py"), "--raster", "--block", *written], check=True)


def state_blue(img):
    """Map the two-tone icon's rendered blue onto State Blue #001970, keeping its anti-aliased edges (decision 55)."""
    from PIL import Image
    grey = img.convert("L")
    hist, n = grey.histogram(), img.size[0] * img.size[1]
    cum = [sum(hist[:i + 1]) for i in range(256)]
    lo = next(i for i in range(256) if cum[i] >= n * 0.05)   # the blue, ignoring a few stray dark pixels
    hi = next(i for i in range(256) if cum[i] >= n * 0.95)   # the white
    t = grey.point(lambda v: max(0, min(255, round((v - lo) * 255 / max(1, hi - lo)))))
    return Image.composite(Image.new("RGB", img.size, (255, 255, 255)), Image.new("RGB", img.size, (0, 25, 112)), t)


def logo_export(emblem: str = "logo-a-9", icon: str = "logo-i2-5", banner: str = "", claudius: str = ""):  # the blind-judged winners
    """dist/logo/: decision 48's three tiers from the chosen candidates in out/, and the favicon set
    (32 px ICO with 16 and 48, 180 apple-touch with 20 px padding, 192 and 512; Evil Martians, 2026)."""
    from PIL import Image, ImageDraw, ImageFont
    from PIL.PngImagePlugin import PngInfo
    here = pathlib.Path(__file__).parent
    dest = here.parent.parent / "dist" / "logo"; dest.mkdir(parents=True, exist_ok=True)
    def save(img, name, prov=None):
        info = PngInfo()
        if prov:  # the AI-made label rides in an XMP iTXt chunk, the packet export_scan accepts
            info.add_itxt("XML:com.adobe.xmp", xmp_packet(prov).decode())
        img.save(dest / name, "PNG", optimize=True, pnginfo=info)
        print(name, (dest / name).stat().st_size // 1024, "KB")
    seed_of = lambda n: int(n.rsplit("-", 1)[1])
    em = Image.open(here / "out" / f"{emblem}.png").convert("RGB")
    prov = {"type": "compositeWithTrainedAlgorithmicMedia", "seed": seed_of(emblem), "source": f"edit of {SHIELD}, the 2014 shield"}
    for s in (1024, 512):
        save(em.resize((s, s), Image.LANCZOS), f"emblem-{s}.png", prov)
    if banner:  # the clan banner that flies the crest, an edit of the picked crest on a navy canvas
        bn = Image.open(here / "out" / f"{banner}.png").convert("RGB")
        bprov = {**prov, "seed": seed_of(banner), "source": f"edit of out/{emblem}.png, itself an edit of {SHIELD}"}
        for w, h in ((960, 1200), (480, 600)):
            save(bn.resize((w, h), Image.LANCZOS), f"banner-{w}x{h}.png", bprov)
    if claudius:  # Claudius's directory icon, an edit of his chosen card art
        cl = Image.open(here / "out" / f"{claudius}.png").convert("RGB")
        save(cl.resize((1024, 1024), Image.LANCZOS), "claudius-icon-1024.png",
             {"type": "compositeWithTrainedAlgorithmicMedia", "seed": seed_of(claudius), "source": "edit of out/claudius-game-7.png (decision 50)"})
    ic = state_blue(Image.open(here / "out" / f"{icon}.png").convert("RGB"))
    prov = {**prov, "seed": seed_of(icon)}
    for s in (512, 192):
        save(ic.resize((s, s), Image.LANCZOS), f"icon-{s}.png", prov)
    touch = Image.new("RGB", (180, 180), ic.getpixel((4, 4)))
    touch.paste(ic.resize((140, 140), Image.LANCZOS), (20, 20))
    save(touch, "apple-touch-icon.png", prov)
    ic.resize((256, 256), Image.LANCZOS).save(dest / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    print("favicon.ico", (dest / "favicon.ico").stat().st_size // 1024, "KB")
    # The wordmark tier is type, not a model's image: Aileron under the State red rule, in the cards' proportions.
    font, text = ImageFont.truetype(aileron(), 200), "Colorado Startups"
    x0, y0, x1, y1 = font.getbbox(text)
    for name, ink in (("wordmark-blue.png", (0, 25, 112, 255)), ("wordmark-white.png", (255, 255, 255, 255))):
        img = Image.new("RGBA", (x1 - x0 + 40, y1 - y0 + 110), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
        d.rectangle((20, 20, 336, 36), fill=(195, 0, 47, 255))  # the cards' rule: 1.58 x the font size wide, 0.08 tall
        d.text((20 - x0, 90 - y0), text, font=font, fill=ink)   # and a gap of 0.27 x the font size below it
        img.save(dest / name, "PNG", optimize=True)
        print(name, img.size)


# The light finals (decision 88): Paul picked crest A (crest-white-13) and icon B (icon-winged-9) from the finals sheet;
# three blind judges picked banner-light-9. logo_export above made decision 59's navy-ground files and stays as their
# record. Every file keeps today's name; the ground is keyed out of the plain white render, so a file sits on any light
# page; the icon is exactly navy and white; tools/navy_point.py runs on every file last, then the raster test.
LIGHT_FINALS = {"crest": "crest-white-13", "banner": "banner-light-9", "icon": "icon-winged-9"}
TILE_SHARE = 140 / 180  # the mark's width on a white tile: the apple-touch padding of 20 px in 180 (Evil Martians, decision 50)
ICON_MARGIN = 0.04      # each side of a transparent icon, so the mark is as big as a 16 px favicon allows


def _exterior(passable):
    """The pixels joined to the frame's edge through passable pixels, 4-connected (so a diagonal gap in a 1 px outline
    does not leak), as a bool array."""
    seen = passable.copy(); seen[1:-1, 1:-1] = False
    while True:
        grow = seen.copy()
        grow[1:] |= seen[:-1]; grow[:-1] |= seen[1:]; grow[:, 1:] |= seen[:, :-1]; grow[:, :-1] |= seen[:, 1:]
        grow &= passable
        if (grow == seen).all():
            return seen
        seen = grow


def _dilate(mask, r):
    for _ in range(r):
        g = mask.copy(); g[1:] |= mask[:-1]; g[:-1] |= mask[1:]; g[:, 1:] |= mask[:, :-1]; g[:, :-1] |= mask[:, 1:]; mask = g
    return mask


def key_white(img, limit=100, ring=2):
    """A transparent ground from a plain white render. The ground is what the frame's edge reaches through light pixels
    (each channel within `limit` of white), widened by `ring` px into the anti-aliased edge. There, color-to-alpha
    against white: alpha is the largest channel's distance from white, and the color is unmixed from white, so the
    gold haze stays a gold glow and the edge keeps its own color at partial alpha, with no white fringe on a mist.
    Whites the outline encloses (the snow, the disc) stay opaque."""
    import numpy as np
    from PIL import Image
    a = np.asarray(img.convert("RGB")).astype(np.float64)
    d = (255 - a).max(axis=2)
    ground = _dilate(_exterior(d < limit), ring)
    alpha = np.where(ground, d / 255, 1.0)
    alpha[alpha < 2 / 255] = 0
    rgb = np.where(ground[..., None], 255 - (255 - a) / np.maximum(alpha, 1e-6)[..., None], a)
    rgb = np.clip(np.round(rgb), 0, 255)
    rgb[alpha == 0] = 255
    return Image.fromarray(np.dstack([rgb, np.round(alpha * 255)]).astype(np.uint8), "RGBA")


def key_icon(img, ring=2):
    """The flat icon in exactly navy #001970 and white, with a transparent ground. Its luminance maps onto a blend of the
    two, as state_blue does (5th percentile to navy, 95th to white), so the anti-aliasing stays. On the ground the
    frame's edge reaches, widened by `ring` px, the pixel is navy at alpha 1 - t; the white cut-outs inside stay white."""
    import numpy as np
    from PIL import Image
    grey = np.asarray(img.convert("L")).astype(np.float64)
    lo, hi = np.percentile(grey, 5), np.percentile(grey, 95)
    t = np.clip((grey - lo) / max(1.0, hi - lo), 0, 1)
    navy, white = np.array([0, 25, 112], float), np.array([255, 255, 255], float)
    ground = _dilate(_exterior(t > 0.5), ring)
    rgb = np.where(ground[..., None], navy, navy * (1 - t[..., None]) + white * t[..., None])
    alpha = np.where(ground, 1 - t, 1.0)
    rgb[alpha == 0] = 255
    return Image.fromarray(np.dstack([np.round(rgb), np.round(alpha * 255)]).astype(np.uint8), "RGBA")


def _two_tone(img):
    """Every pixel's color put back on the line from navy #001970 to white, after a resize: Lanczos rings a little past
    both ends, and unmixing a near-transparent pixel loses precision. Alpha is kept."""
    import numpy as np
    from PIL import Image
    a = np.asarray(img.convert("RGBA")).astype(np.float64)
    navy, white = np.array([0, 25, 112], float), np.array([255, 255, 255], float)
    t = np.clip(((a[..., :3] - navy) @ (white - navy)) / ((white - navy) @ (white - navy)), 0, 1)
    a[..., :3] = navy + t[..., None] * (white - navy)
    out = Image.fromarray(np.round(a).astype(np.uint8), "RGBA")
    return out if img.mode == "RGBA" else out.convert("RGB")


def _square(mark, margin):
    """The mark cropped to what it covers and centred in a transparent square, `margin` of the side on each side."""
    from PIL import Image
    mark = mark.crop(mark.getchannel("A").getbbox())
    side = round(max(mark.size) / (1 - 2 * margin))
    sq = Image.new("RGBA", (side, side), (255, 255, 255, 0))
    sq.paste(mark, ((side - mark.size[0]) // 2, (side - mark.size[1]) // 2))
    return sq


def _tile(mark, side):
    """The mark on a plain white square tile, its width TILE_SHARE of the side: no transparency, for app icons."""
    from PIL import Image
    mark = mark.crop(mark.getchannel("A").getbbox())
    k = TILE_SHARE * side / max(mark.size)
    mark = mark.resize((round(mark.size[0] * k), round(mark.size[1] * k)), Image.LANCZOS)
    tile = Image.new("RGBA", (side, side), (255, 255, 255, 255))
    tile.alpha_composite(mark, ((side - mark.size[0]) // 2, (side - mark.size[1]) // 2))
    return _two_tone(tile.convert("RGB"))


def logo_export_light(crest: str = LIGHT_FINALS["crest"], banner: str = LIGHT_FINALS["banner"], icon: str = LIGHT_FINALS["icon"]):
    """dist/logo/ from the light finals, keeping today's names: emblem 1024 and 512 and banner 960x1200 and 480x600,
    transparent; icon 512 and 192 and favicon.ico (16, 32, 48), transparent; apple-touch-icon.png (180) and
    icon-512-tile.png, icon-192-tile.png, favicon-tile.ico on a white tile. Then tools/navy_point.py on every file (the
    toe for the crest and banner, the flat clamp for the icon set) and the raster test. The wordmarks and Claudius's
    icon are not touched."""
    import subprocess
    from PIL import Image
    from PIL.PngImagePlugin import PngInfo
    here = pathlib.Path(__file__).parent
    root = here.parent.parent
    dest = root / "dist" / "logo"
    seed_of = lambda n: int(n.rsplit("-", 1)[1])
    before = "as it stood before decision 88 (decision 59's crest)"
    def save(img, name, prov):
        info = PngInfo(); info.add_itxt("XML:com.adobe.xmp", xmp_packet(prov).decode())
        img.save(dest / name, "PNG", optimize=True, pnginfo=info)
        return name
    written, flat = [], []
    em = key_white(Image.open(here / "out" / f"{crest}.png"))
    prov = {"type": "compositeWithTrainedAlgorithmicMedia", "seed": seed_of(crest),
            "source": f"edit of {MASTER_CREST} {before}, itself an edit of {SHIELD}, the 2014 shield; white ground keyed out"}
    for s in (1024, 512):
        written.append(save(em.resize((s, s), Image.LANCZOS), f"emblem-{s}.png", prov))
    bn = key_white(Image.open(here / "out" / f"{banner}.png"))
    bprov = {**prov, "seed": seed_of(banner), "source": f"edit of {SHIPPED_BANNER} {before}; white ground keyed out"}
    for w, h in ((960, 1200), (480, 600)):
        written.append(save(bn.resize((w, h), Image.LANCZOS), f"banner-{w}x{h}.png", bprov))
    mark = key_icon(Image.open(here / "out" / f"{icon}.png"))
    iprov = {**prov, "seed": seed_of(icon), "source": f"edit of {MASTER_CREST} {before}, flattened to one color; "
             "recolored to navy #001970 and white"}
    sq = _square(mark, ICON_MARGIN)
    for s in (512, 192):
        flat.append(save(_two_tone(sq.resize((s, s), Image.LANCZOS)), f"icon-{s}.png", iprov))
        flat.append(save(_tile(mark, s), f"icon-{s}-tile.png", {**iprov, "source": iprov["source"] + "; on a white tile"}))
    flat.append(save(_tile(mark, 180), "apple-touch-icon.png", {**iprov, "source": iprov["source"] + "; on a white tile"}))
    for name, frames in (("favicon.ico", {s: _two_tone(sq.resize((s, s), Image.LANCZOS)) for s in (16, 32, 48)}),
                         ("favicon-tile.ico", {s: _tile(mark, s) for s in (16, 32, 48)})):
        frames[48].save(dest / name, "ICO", sizes=[(s, s) for s in (16, 32, 48)], append_images=[frames[16], frames[32]])
        flat.append(name)
    tools = root / "tools"
    for args, files in ((["--flat"], flat), ([], written)):  # the navy point, last (decision 82)
        subprocess.run([sys.executable, "-I", str(tools / "navy_point.py"), *args, *[str(dest / f) for f in files]], check=True)
    for f in written + flat:
        print(f, (dest / f).stat().st_size // 1024, "KB", Image.open(dest / f).size)
    subprocess.run([sys.executable, "-I", str(tools / "check_ink.py"), "--raster", "--dir", str(dest)], check=True)


# U22 (decision 90): the flat one-color navy seals and the icon set. Paul's standing yes for this plan (plan-r4 section
# 3, approved 2026-11-28) lists "Flat seals" 8 and "Icon set sheets" 6; the unit's cap is 12. One render each, no A/B
# (decision 111): seed 9, the seed of the shipped flat icon B (icon-winged-9, decision 88).
SEAL_CHARGE = {  # each region's charge (REGION_CREST_LIGHT), cut out of the navy shield in white
    "photon-mountain": "the dragon's head and long neck in profile, with its curled ram's horns",
    "plasma-prairie": "the phoenix rising with its wings spread wide and its tail fanned",
    "fluxon-ridge": "the griffin rampant, rearing on its hind legs with its wings raised",
    "therma-mesa": "the long-necked brachiosaur in side profile, its neck rising high toward the top of the shield",
    "graviton-upland": "the winged horse leaping upward with its wings raised",
    "neuron-basin": "the unicorn rampant, rearing on its hind legs, with its long horn",
    "zeolite-plateau": "the solar falcon banking upward with both wings spread wide",
}
SEAL = ("Simplify this crest into a flat one-color icon, like the flat Alliance faction icon in World of Warcraft's "
        "interface: one solid navy (#001970) silhouette of the shield with its two spread wings, on plain pure white "
        "(#FFFFFF) across the whole frame. Draw each wing as four bold, simple feather shapes. Cut {charge} out of the "
        "shield in pure white as one bold, simple silhouette that fills most of the shield. Leave out the rim, the "
        "keyline, the field's color and all detail. Use only two flat colors, navy and white: no gradients, no texture, "
        "no gold, no shadow, no thin lines, no text.")


def seal(regions: str = ",".join(SEAL_CHARGE), seed: int = 9):
    """One flat navy seal a region, an edit of dist/crests/<region>-1024.png (flattened onto white by fibo_map) with
    decision 88's icon style; writes out/seal-<region>-<seed>.png."""
    here = pathlib.Path(__file__).parent
    out = here / "out"; out.mkdir(exist_ok=True)
    rs = regions.split(",")
    prompt = lambda r: json.dumps({"edit_instruction": SEAL.format(charge=SEAL_CHARGE[r]), "style": ICON_LIGHT_STYLE}, ensure_ascii=False)
    src = lambda r: f"dist/crests/{r}-1024.png"
    args = [((here.parent.parent / src(r)).read_bytes(), (0, 0, 1, 1), prompt(r), int(seed), None, None, LOGO_SIZE) for r in rs]
    for r, res in zip(rs, fibo_map("edit", args)):
        (out / f"seal-{r}-{seed}.png").write_bytes(res["png"])
        log_runs(out, [{"card": f"seal-{r}", "seed": int(seed), "mode": "seal", "photo": src(r), "attribution_status": res["attribution_status"],
                        "attribution": res["attribution"], "seconds": res.get("seconds")}])
        print("seal", r, seed, "attribution", res["attribution_status"], "seconds", res.get("seconds"))


ICON_SHEET_SIZE, ICON_GRID = (1440, 960), (3, 2)  # six cells of 480 px, read left to right, top to bottom
ICON_SHEETS = {  # name: (what it means, what to draw); the meanings follow data/emoji.yaml's `use` list
    "events": [("calendar", "An event: a date to hold", "a wall calendar page with two rings at the top and a grid of square days, one day filled"),
               ("pin", "Where: a town or a venue", "a map pin: a teardrop pointing down with a round hole in its head"),
               ("ticket", "Registration is open", "an admission ticket, a rectangle with a round notch cut from each short side"),
               ("megaphone", "An announcement", "a megaphone pointing right, with three short sound lines in front of it"),
               ("people", "Members of the community", "two people side by side, each a round head over rounded shoulders"),
               ("chat", "A discussion or a thread", "a rounded speech bubble with a small tail at the lower left")],
    "startups": [("rocket", "A launch", "a rocket pointing up and to the right, with a round window and two fins"),
                 ("sprout", "Early stage", "a sprout: one short stem with two round leaves"),
                 ("briefcase", "A job opening", "a briefcase with a handle on top and a band across its middle"),
                 ("handshake", "A partner or a sponsor", "two hands clasped in a handshake"),
                 ("compass", "A guide or a resource", "a round compass with a four-pointed star needle"),
                 ("lightbulb", "An idea or a tip", "a light bulb with a rounded glass and a ribbed base")],
}
ICON_NEGATIVE = json.dumps({"short_description": "", "objects": [], "background_setting": "a colored, textured or gradient background, scenery",
                            "lighting": {}, "aesthetics": {"artifacts": ["visible text", "letters", "numbers", "words", "watermark",
                            "gradients", "shading", "drop shadow", "3D", "texture", "gold", "black", "thin lines", "outlines only"]},
                            "photographic_characteristics": {}, "style_medium": "photograph, 3D render, painting", "context": "",
                            "artistic_style": "realistic, detailed, painterly"})
CELLS = ["top left", "top center", "top right", "bottom left", "bottom center", "bottom right"]


def icon_sheet(sheets: str = "events,startups", seed: int = 9):
    """One text-to-image sheet of six flat navy icons a call, on white, in a 3 x 2 grid; writes
    out/icons-<sheet>-<seed>.png."""
    here = pathlib.Path(__file__).parent
    out = here / "out"; out.mkdir(exist_ok=True)
    names = sheets.split(",")
    def prompt(n):
        icons = ICON_SHEETS[n]
        return json.dumps({
            "short_description": "A sheet of six flat one-color navy icons on a plain white background, in a grid of three "
                                 "columns and two rows, evenly spaced, each icon alone and centred in its cell: "
                                 + "; ".join(d for _, _, d in icons) + ". Each icon is one bold, solid navy (#001970) "
                                 "silhouette with white cut-outs, simple enough to read at 24 pixels, like the flat faction "
                                 "icons of World of Warcraft's interface.",
            "objects": [{"description": d, "location": c, "relative_size": "about half of its cell",
                         "shape_and_color": "one bold solid navy (#001970) shape with white cut-outs, no outline"}
                        for (_, _, d), c in zip(icons, CELLS)],
            "background_setting": "plain pure white (#FFFFFF), nothing else",
            "lighting": {"conditions": "flat, even", "direction": "none", "shadows": "none"},
            "aesthetics": {"composition": "a grid of three columns and two rows with wide white space between icons",
                           "color_scheme": "navy (#001970) and white only", "mood_atmosphere": "clean, bold, friendly"},
            "style_medium": "flat vector illustration", "artistic_style": "flat, bold, one-color, minimal",
            "context": "an icon set for a community website and chat; no text, no letters, no numbers", "text_render": []},
            ensure_ascii=False)
    args = [(prompt(n), int(seed), ICON_SHEET_SIZE, ICON_NEGATIVE) for n in names]
    for n, res in zip(names, fibo_map("render", args)):
        (out / f"icons-{n}-{seed}.png").write_bytes(res["png"])
        log_runs(out, [{"card": f"icons-{n}", "seed": int(seed), "mode": "icon-sheet", "attribution_status": res["attribution_status"],
                        "attribution": res["attribution"], "seconds": res.get("seconds")}])
        print("icons", n, seed, "attribution", res["attribution_status"], "seconds", res.get("seconds"))


SYMBOL_PICKS = {"seal": 9, "icons": 9}  # one render each (decision 111)


def symbols_export(seal_seed: int = SYMBOL_PICKS["seal"], icon_seed: int = SYMBOL_PICKS["icons"]):
    """The seals to dist/crests/<region>-seal-1024.png and -512.png, and the icons to dist/icons/<name>-256.png and
    -64.png, each keyed to navy #001970 and white on a transparent ground (key_icon), squared with ICON_MARGIN, with the
    AI-made label in the XMP; then tools/navy_point.py --flat on every file and the raster test, blocking. Writes
    dist/icons/icons.json. An icon is cut from its sheet's cell, so a sheet that strays from the grid fails loudly."""
    import subprocess
    from PIL import Image
    from PIL.PngImagePlugin import PngInfo
    here = pathlib.Path(__file__).parent
    root = here.parent.parent
    def save(img, path, prov):
        info = PngInfo(); info.add_itxt("XML:com.adobe.xmp", xmp_packet(prov).decode())
        path.parent.mkdir(parents=True, exist_ok=True)
        _two_tone(img).save(path, "PNG", optimize=True, pnginfo=info)
        return path
    written = []
    for r in SEAL_CHARGE:
        seal_src = here / "out" / f"seal-{r}-{seal_seed}.png"
        if not seal_src.exists():
            seal_src = here / "out" / f"seal-{RAW_SLUG.get(r, r)}-{seal_seed}.png"
        mark = _square(key_icon(Image.open(seal_src)), ICON_MARGIN)
        prov = {"type": "compositeWithTrainedAlgorithmicMedia", "seed": seal_seed,
                "source": f"edit of dist/crests/{r}-1024.png (decisions 89 and 107), flattened to one color; recolored to "
                          "navy #001970 and white"}
        for s in (1024, 512):
            written.append(save(mark.resize((s, s), Image.LANCZOS), root / "dist" / "crests" / f"{r}-seal-{s}.png", prov))
    rows = []
    for n, icons in ICON_SHEETS.items():
        sheet_img = Image.open(here / "out" / f"icons-{n}-{icon_seed}.png").convert("RGB")
        cw, ch = sheet_img.width // ICON_GRID[0], sheet_img.height // ICON_GRID[1]
        for i, (name, meaning, _) in enumerate(icons):
            x, y = (i % ICON_GRID[0]) * cw, (i // ICON_GRID[0]) * ch
            keyed = key_icon(sheet_img.crop((x, y, x + cw, y + ch)))
            box = keyed.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
            if not box or box[0] == 0 or box[1] == 0 or box[2] == cw or box[3] == ch:
                raise SystemExit(f"symbols_export: {n} cell {i + 1} ({name}) is empty or runs past its cell: {box}")
            mark = _square(keyed, ICON_MARGIN)
            prov = {"type": "trainedAlgorithmicMedia", "seed": icon_seed,
                    "source": f"cell {i + 1} of the FIBO 2.0 icon sheet {n!r}; recolored to navy #001970 and white"}
            for s in (256, 64):
                written.append(save(mark.resize((s, s), Image.LANCZOS), root / "dist" / "icons" / f"{name}-{s}.png", prov))
            rows.append({"id": name, "meaning": meaning, "files": [f"icons/{name}-256.png", f"icons/{name}-64.png"]})
    (root / "dist" / "icons" / "icons.json").write_text(json.dumps({
        "note": "The flat navy icon set (decision 90): one meaning each, as data/emoji.yaml. Paths are under dist/. "
                "Navy #001970 and white on a transparent ground; legible at 24 px.", "icons": rows}, indent=1, ensure_ascii=False) + "\n")
    tools = root / "tools"
    subprocess.run([sys.executable, "-I", str(tools / "navy_point.py"), "--flat", *map(str, written)], check=True)
    for f in written:
        print(f.relative_to(root), f.stat().st_size // 1024, "KB")
    subprocess.run([sys.executable, "-I", str(tools / "check_ink.py"), "--raster", "--block", *map(str, written)], check=True)


def seal_export(regions: str = "zeolite-plateau", seal_seed: int = SYMBOL_PICKS["seal"], decision: int = 144):
    """Export only the named region flat navy seals to dist/crests/<region>-seal-{1024,512}.png, leaving existing
    seals and icons untouched when their gitignored raw renders are absent."""
    import subprocess
    from PIL import Image
    from PIL.PngImagePlugin import PngInfo
    here = pathlib.Path(__file__).parent
    root = here.parent.parent
    written = []
    for r in [x.strip() for x in regions.split(",") if x.strip()]:
        seal_src = here / "out" / f"seal-{r}-{seal_seed}.png"
        if not seal_src.exists():
            seal_src = here / "out" / f"seal-{RAW_SLUG.get(r, r)}-{seal_seed}.png"
        mark = _square(key_icon(Image.open(seal_src)), ICON_MARGIN)
        prov = {"type": "compositeWithTrainedAlgorithmicMedia", "seed": int(seal_seed),
                "source": f"edit of dist/crests/{r}-1024.png (decision {int(decision)}), flattened to one color; recolored to "
                          "navy #001970 and white"}
        info = PngInfo(); info.add_itxt("XML:com.adobe.xmp", xmp_packet(prov).decode())
        for s in (1024, 512):
            path = root / "dist" / "crests" / f"{r}-seal-{s}.png"
            _two_tone(mark.resize((s, s), Image.LANCZOS)).save(path, "PNG", optimize=True, pnginfo=info)
            written.append(path)
    tools = root / "tools"
    subprocess.run([sys.executable, "-I", str(tools / "navy_point.py"), "--flat", *map(str, written)], check=True)
    for f in written:
        print(f.relative_to(root), f.stat().st_size // 1024, "KB")
    subprocess.run([sys.executable, "-I", str(tools / "check_ink.py"), "--raster", "--block", *map(str, written)], check=True)


ENTRIES = {"edit_all": edit_all, "character": character, "compose_all": compose_all, "reference": reference, "painted": painted, "solarpunk": solarpunk, "solarpunk_export": solarpunk_export, "solarpunk_fibo": solarpunk_fibo, "solarpunk_fibo_export": solarpunk_fibo_export,
           "places": places, "logo": logo, "crest": crest, "banner": banner, "icon": icon, "sheet": sheet, "logo_export_light": logo_export_light, "region_crest": region_crest, "finalists_board": finalists_board, "crest_export": crest_export, "claudius_icon": claudius_icon, "repo_cards": repo_cards, "logo_export": logo_export, "hall": hall, "hall_export": hall_export,
           "seal": seal, "seal_export": seal_export, "icon_sheet": icon_sheet, "symbols_export": symbols_export}
if __name__ == "__main__" and sys.argv[1:2] and sys.argv[1] in ENTRIES:  # python3 ... <entry> --flag value: the Space lane
    kw = {k.lstrip("-").replace("-", "_"): v for k, v in zip(sys.argv[2::2], sys.argv[3::2])}
    LANE = kw.pop("lane", "space")
    if LANE not in ("space", "comfy"):
        raise SystemExit("--lane is space or comfy")
    ENTRIES[sys.argv[1]](**{k: int(v) if k == "seed" or k.endswith("_seed") else v for k, v in kw.items()})
