"""art/render/statues.py: unit U24's FIBO 2.0 statues, the 3D source for Meshy (decisions 73, 74, 86, 92).

One three-quarter statue of each symbol, text to image on the ZeroGPU Space through fibo_cards.fibo_map, so every call
is attributed by Bria like the rest of the art. The plan rejects a 3D model made from the flat crest, which only gives a
relief (docs/brand-update/plan-r4.md, section 1); a statue in three-quarter view gives Meshy a whole form to model.

These prompts name their references, as decision 70 asks of every FIBO prompt. Meshy never sees these words: it gets
the graded still alone (decision 86, art/LICENSES.md "Send only our own FIBO stills").

Reserve first: python3 tools/fibo_budget.py reserve 8 (one call per statue). R is uv run --no-project --with modal==1.6.3 --with
gradio_client==2.7.2 --with pillow python3:
  R art/render/statues.py render --symbols all --seed 9     one call a symbol -> art/render/out/statue-<symbol>-<seed>.png
  R art/render/statues.py grade                             navy point on each still -> art/render/out/statue-<symbol>-meshy.png
  R art/render/statues.py posters                           the graded stills, 512 px -> dist/3d/<symbol>-poster.jpg
Then, by hand in Meshy's web app, each graded still: High Detail, Meshy 7.5 Flagship, Standard, texture on, Image
Enhancement off, License Private (30 credits); Remesh, Fixed 30K, Triangle (free); download as glb into its own new folder.
  uv run --no-project --with pillow python3 -I art/render/statues.py ship --symbol S --glb PATH
                                                            maps to 1024 px, navy point -> dist/3d/<symbol>.glb, checked
"""
import json, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent.parent
OUT = HERE / "out"
sys.path.insert(0, str(HERE))

SIZE = (1024, 1024)  # square: the whole statue and its plinth with a white margin all round, as Meshy asks of an input
# Part 12's light words (art/direction/12-light-and-color.md), set the same way as fibo_cards.LIGHT_LOOK, plus what an
# image-to-3D input needs: one object, nothing cropped, a plain ground, soft even light and no cast shadow on the ground.
LOOK = {
    "background_setting": "a plain seamless pure white (#FFFFFF) studio backdrop with nothing else in it, no floor line",
    "lighting": {"conditions": "bright, soft, even studio daylight", "direction": "soft key light from the upper left, "
                 "gentle fill from the right", "shadows": "soft colored shading in amber, violet and sky blue, the deepest "
                 "in navy (#001970), never black; no cast shadow on the backdrop"},
    "photographic_characteristics": {"depth_of_field": "deep, the whole statue sharp", "focus": "sharp on the whole statue",
                                     "camera_angle": "three-quarter view from the front left, slightly above eye level",
                                     "lens_focal_length": "standard lens, little perspective distortion"},
    "style_medium": "3D render of a hand-painted collectible statue",
    "artistic_style": "World of Warcraft, stylized, hand-painted textures, bold readable shapes",
    "context": "a game studio's collectible statue of one creature from World of Warcraft's art style, photographed as a "
               "reference for 3D modelling; one object only; no text, no letters, no logo",
    "text_render": [],
}
PLINTH = ("standing on a low round plinth of glossy {field} enamel with a thin polished gold rim, the plinth wholly in "
          "frame")
COMPOSITION = ("square; the whole statue and its plinth centered, filling about 80 percent of the frame's height, with a "
               "plain white margin all round; nothing cropped; one object only")
STATUES = {  # symbol: (the statue, the plinth's field color, aesthetics.color_scheme). Colors are the shipped crests'
    "colorado-startups": (
        "a sculpted statue of a winged heraldic crest, like the Crest of the Alliance in World of Warcraft, standing "
        "upright: a tall shield with a thick polished gold rim, its glossy royal-blue enamel field holding two "
        "snow-capped white mountain peaks at the top and a bold violet ring open to the right like a crescent, around a "
        "sky-blue disc with one small snowy peak inside it; two great golden feathered wings sweep out and back from "
        "the shield's sides, each feather sculpted in deep relief; the crest has real depth and thickness, seen from "
        "the side as well as the front",
        "royal blue", "polished gold, royal blue, violet, sky blue and snow white, navy (#001970) as the darkest value"),
    "photon-mountain": (
        "a sleek white dragon of light sitting upright on its haunches, its long neck raised and its head turned toward "
        "the viewer, its wings half raised and folded close; shaped like the Light Fury of How to Train Your Dragon: The "
        "Hidden World and painted like the dragons of World of Warcraft: Dragonflight; smooth white scales with pearly "
        "highlights, curled gold horns like a Rocky Mountain bighorn ram's, a short gold mane, one bright eye, shaded in "
        "soft gold and pale violet",
        "Aspen Gold (#FFD100)", "pearl white, Aspen Gold (#FFD100) and pale violet, navy (#001970) as the darkest value"),
    "plasma-prairie": (
        "a phoenix rising, perched upright with its great wings raised and half spread and its broad fanned tail "
        "sweeping down to the plinth; like Al'ar, the phoenix of World of Warcraft's Tempest Keep, with a red-tailed "
        "hawk's build; its feathers sculpted as solid flame shapes of living star plasma in Alpenglow orange (#FF9B5A) "
        "and Aspen Gold (#FFD100) with Red Rocks (#C3002F) and subtle Hanging Lake teal (#14DFE0) plasma tips, one "
        "white-gold four-pointed star set in its chest, shaded in warm rose; no loose fire, no smoke",
        "smooth glossy Alpenglow peach (#FDD8B2)", "Alpenglow orange (#FF9B5A), Aspen Gold (#FFD100), Red Rocks (#C3002F), "
        "Hanging Lake teal (#14DFE0) tips and warm rose, navy (#001970) as the darkest value"),
    "fluxon-ridge": (
        "a griffin rampant, rearing on its hind legs with its wings raised and its forelegs and talons lifted; like the "
        "Wildhammer gryphons of World of Warcraft's Aerie Peak, with the head of the Great Eagles of The Lord of the "
        "Rings; a golden eagle's head, wings and talons in Aspen Gold (#FFD100) and warm brown-gold, and a mountain "
        "lion's tawny body and long tail, shaded in Columbine violet; perched on a flat smooth enamel drum with no peak "
        "and no rock",
        "flat smooth glossy Bluebird sky blue (#71BFFF)", "Aspen Gold (#FFD100), tawny gold, Bluebird (#71BFFF) and "
        "Columbine violet (#6D47B8), navy (#001970) as the darkest value"),
    "therma-mesa": (
        "a gentle sky brachiosaur standing on all four legs, its very long neck rising steeply so its small head is "
        "high above its body; like the Brachiosaurus of Jurassic Park's first reveal, painted like the dinosaurs of "
        "World of Warcraft's Un'Goro Crater; a warm sandstone gold and terracotta hide like the red rock of the Colorado "
        "National Monument, a cream belly and soft sky-blue (#71BFFF) stripes along its back and neck, shaded in rose "
        "and violet; only one animal with one head",
        "Meadow green (#67A96B)", "sandstone gold and terracotta, cream, sky blue (#71BFFF) and Meadow green (#67A96B), "
        "navy (#001970) as the darkest value"),
    "graviton-upland": (
        "a pegasus rearing to launch, on its hind legs with its forelegs raised and its great feathered wings spread "
        "and raised; like Pegasus of Disney's Hercules, painted like World of Warcraft's winged mounts; a pearl-white "
        "coat, white wings with Aspen Gold (#FFD100) tips, a flowing Aspen Gold mane and tail, shaded in rose and sky "
        "blue; standing on a smooth polished Red Rocks coral enamel plinth, no rough rock, no contrail, no smoke",
        "smooth glossy Red Rocks coral (#FD7276)", "pearl white, Aspen Gold (#FFD100), Red Rocks coral (#FD7276) and "
        "sky blue, navy (#001970) as the darkest value"),
    "neuron-basin": (
        "a dawn unicorn rampant, rearing on its hind legs with its forelegs raised; like the Last Unicorn of the 1982 "
        "film, painted like World of Warcraft's creatures; a pearl-white coat blushed with dawn rose, one luminous "
        "spiral horn of Aspen Gold (#FFD100) with a subtle pale Hanging Lake teal (#14DFE0) sheen, and a flowing mane "
        "and tail in dawn colors, rose pink, peach and gold, shaded in soft rose and violet; no wings",
        "smooth glossy Hanging Lake teal (#067272)", "pearl white, dawn rose and peach, Aspen Gold (#FFD100) and "
        "Hanging Lake teal (#14DFE0), navy (#001970) as the darkest value"),
    "zeolite-plateau": (
        "a sculpted solar falcon, modeled on a Colorado prairie falcon, banking upward in flight with both wings raised "
        "high and tail feathers fanned cleanly; painted in the hand-painted game style; warm Aspen Gold (#FFD100) and "
        "pearl-white plumage with amber-gold wingtips, a sharp gold beak, and bold sculpted feathers, shaded in soft "
        "sky blue and navy (#001970); standing on a solid faceted crystalline zeolite-inspired Bluebird enamel drum "
        "plinth with a gold rim; no sun disc, no rays, no separate floating pieces",
        "faceted crystalline glossy Bluebird sky blue (#71BFFF)", "Aspen Gold (#FFD100), pearl white, amber gold, "
        "Bluebird (#71BFFF) and Bluebird ink (#0568A4), navy (#001970) as the darkest value"),
}
NAMES = {"colorado-startups": "the master crest", "photon-mountain": "a white dragon of light",
         "plasma-prairie": "a phoenix", "fluxon-ridge": "a griffin", "therma-mesa": "a sky brachiosaur",
         "graviton-upland": "a pegasus", "neuron-basin": "a dawn unicorn", "zeolite-plateau": "a solar falcon"}


def prompt(symbol: str) -> str:
    body, field, scheme = STATUES[symbol]
    return json.dumps({
        "short_description": f"a hand-painted collectible statue of {NAMES[symbol]}, three-quarter view, on a plain "
                             "white backdrop",
        "objects": [{"description": f"{body}; {PLINTH.format(field=field)}", "location": "center, whole statue in frame",
                     "relationship": "the only object in the frame", "relative_size": "large within frame"}],
        **LOOK,
        "aesthetics": {"composition": COMPOSITION, "color_scheme": scheme, "mood_atmosphere": "bright, luminous, heroic"},
    }, ensure_ascii=False)


def render(symbols: str = "all", seed: str = "9"):
    """One FIBO call a symbol (decision 111: one render per asset) -> out/statue-<symbol>-<seed>.png, logged in runs.json."""
    import fibo_cards
    fibo_cards.LANE = "space"
    OUT.mkdir(exist_ok=True)
    picked = list(STATUES) if symbols == "all" else symbols.split(",")
    s = int(seed)
    for sym, res in zip(picked, fibo_cards.fibo_map("render", [(prompt(sym), s, SIZE) for sym in picked])):
        (OUT / f"statue-{sym}-{s}.png").write_bytes(res["png"])
        fibo_cards.log_runs(OUT, [{"card": f"statue-{sym}", "seed": s, "mode": "statue", "seconds": res["seconds"],
                                   "attribution_status": res["attribution_status"], "attribution": res["attribution"]}])
        print(sym, s, "attribution", res["attribution_status"], res["seconds"], flush=True)


RAW_SLUG = {
    "plasma-prairie": "fusion-canyon",
    "fluxon-ridge": "space-peak",
    "therma-mesa": "outdoor-mesa",
    "graviton-upland": "aerospace-ridge",
    "neuron-basin": "bioscience-basin",
    "zeolite-plateau": "helios-mesa",
}


def grade(picks: str = ""):
    """The navy point (decision 82) on each pick, written as out/statue-<symbol>-meshy.png, the file Meshy gets.
    picks is <symbol>=<seed>,...; empty means seed 9 for every symbol."""
    import shutil
    chosen = dict(p.split("=") for p in picks.split(",")) if picks else {s: "9" for s in STATUES}
    files = []
    for sym, seed in chosen.items():
        src = OUT / f"statue-{sym}-{seed}.png"
        if not src.exists():
            src = OUT / f"statue-{RAW_SLUG.get(sym, sym)}-{seed}.png"
        dst = OUT / f"statue-{sym}-meshy.png"
        shutil.copyfile(src, dst)
        files.append(str(dst))
    subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "navy_point.py"), *files], check=True)


def posters(picks: str = ""):
    """dist/3d/<symbol>-poster.jpg, 512 px: the graded statue each model was made from. The guide shows it while the
    GLB loads and where WebGL is missing. The AI-made label rides in the XMP; the navy point runs last, then the raster
    test blocks (decision 82)."""
    import fibo_cards
    from PIL import Image
    chosen = dict(p.split("=") for p in picks.split(",")) if picks else {s: "9" for s in STATUES}
    dest = ROOT / "dist" / "3d"; dest.mkdir(parents=True, exist_ok=True)
    files = []
    for sym, seed in chosen.items():
        src = OUT / f"statue-{sym}-meshy.png"
        if not src.exists():
            src = OUT / f"statue-{RAW_SLUG.get(sym, sym)}-meshy.png"
        img = Image.open(src).convert("RGB").resize((512, 512), Image.LANCZOS)
        buf = __import__("io").BytesIO(); img.save(buf, "JPEG", quality=90, optimize=True, progressive=True)
        prov = {"type": "trainedAlgorithmicMedia", "seed": int(seed),
                "source": f"text to image, art/render/statues.py STATUES[{sym!r}]; the still Meshy modelled dist/3d/{sym}.glb from"}
        (dest / f"{sym}-poster.jpg").write_bytes(fibo_cards.with_provenance(buf.getvalue(), prov))
        files.append(str(dest / f"{sym}-poster.jpg"))
    subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "navy_point.py"), *files], check=True)
    subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "check_ink.py"), "--raster", "--block", *files], check=True)


TEX_MAX = 1024  # a goal: 1024 px maps keep a model a few MB for a web page; Meshy's 2K and 4K maps are for close-ups
MESHY = ("Meshy image to 3D (web app, Pro plan): Meshy 7.5 Flagship, High Detail, Standard resolution; Meshy 7 texture, "
         "2K; Remesh to 30,000 triangles")


def ship(symbol: str, glb: str, tex: str = str(TEX_MAX)):
    """dist/3d/<symbol>.glb from Meshy's download (a path in its own folder; it is read as data, never run). Every
    texture is cut to at most tex px; the baseColor and emissive textures go through the navy point (decision 82),
    a JPEG settling until no texel is under the floor; the binary chunk is repacked. Meshy's own asset fields and
    extras are kept (ToS 2.4) and our AI-made label is added beside them (decision 46). Then tools/check_glb.py."""
    import io, os, struct
    sys.path.insert(0, str(ROOT / "tools"))
    import check_glb, check_ink, navy_point
    from PIL import Image
    if symbol not in STATUES:
        raise SystemExit(f"ship: unknown symbol {symbol!r}")
    doc, binary = check_glb.split(pathlib.Path(glb).read_bytes())
    check_glb.structure(doc, binary)
    curve, side = navy_point.NavyPoint(check_ink.read_navy(ROOT)), int(tex)
    color = {doc["textures"][t]["source"] for t in check_glb.color_textures(doc)}
    views = [check_glb.view_bytes(doc, binary, i)[0] for i in range(len(doc.get("bufferViews", [])))]
    for i, im in enumerate(doc.get("images", [])):
        if "bufferView" not in im:
            raise SystemExit(f"ship: image {i} is not in the binary chunk")
        img = Image.open(io.BytesIO(views[im["bufferView"]]))
        img.load()
        if max(img.size) > side:
            img = img.resize((min(side, img.size[0]), min(side, img.size[1])), Image.LANCZOS)
        alpha = img.mode in ("RGBA", "LA") and img.getextrema()[-1][0] < 255
        img = img.convert("RGBA" if alpha else "RGB")
        if i in color:
            img = curve.image(img)
        buf = io.BytesIO()
        if alpha:
            img.save(buf, "PNG", optimize=True)
            data, mime = buf.getvalue(), "image/png"
        elif i in color:  # a JPEG the settle cannot bring over the floor ships as PNG, lossless and already graded
            data, mime = navy_point.settle_jpeg(img, {"quality": 88, "optimize": True}, curve.floor)[0], "image/jpeg"
            if any(curve.floor.under(px) for _, px in Image.open(io.BytesIO(data)).convert("RGB").getcolors(1 << 24)):
                img.save(buf, "PNG", optimize=True)
                data, mime = buf.getvalue(), "image/png"
                print(f"{symbol}: image {i} ships as PNG; a JPEG left texels under the navy floor", flush=True)
        else:
            img.save(buf, "JPEG", quality=88, optimize=True)
            data, mime = buf.getvalue(), "image/jpeg"
        views[im["bufferView"]], im["mimeType"] = data, mime
    packed = bytearray()
    for v, data in zip(doc.get("bufferViews", []), views):
        packed += b"\0" * (-len(packed) % 4)
        v.update(buffer=0, byteOffset=len(packed), byteLength=len(data))
        packed += data
    packed += b"\0" * (-len(packed) % 4)
    doc["buffers"] = [{"byteLength": len(packed)}]
    extras = doc.setdefault("asset", {}).setdefault("extras", {})
    extras["coloradoStartups"] = {
        "digitalSourceType": "http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia",
        "aiSystemsUsed": [MESHY, "FIBO 2.0 (Bria), briaai/Fibo-2.0-dev"],
        "source": f"image to 3D from dist/3d/{symbol}-poster.jpg's full-size still; that still is text to image, "
                  f"art/render/statues.py STATUES[{symbol!r}], seed 9",
        "textures": f"at most {side} px; color textures through the navy point (decision 82)"}
    body = json.dumps(doc, separators=(",", ":"), ensure_ascii=False).encode()
    body += b" " * (-len(body) % 4)
    total = 12 + 8 + len(body) + 8 + len(packed)
    out = (b"glTF" + struct.pack("<II", 2, total) + struct.pack("<II", len(body), 0x4E4F534A) + body
           + struct.pack("<II", len(packed), 0x004E4942) + bytes(packed))
    dest = ROOT / "dist" / "3d" / f"{symbol}.glb"
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.parent / f".{symbol}.glb.tmp"  # checked before it replaces the shipped file, so a failed check ships nothing
    tmp.write_bytes(out)
    print(symbol, f"{len(out):,} bytes", flush=True)
    if subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "check_glb.py"), str(tmp)]).returncode != 0:
        tmp.unlink()
        raise SystemExit(f"{symbol}: check_glb failed; {dest} left as it was")
    os.replace(tmp, dest)


ENTRIES = {"render": render, "grade": grade, "posters": posters, "ship": ship}
if __name__ == "__main__" and sys.argv[1:2] and sys.argv[1] in ENTRIES:
    kw = {k.lstrip("-").replace("-", "_"): v for k, v in zip(sys.argv[2::2], sys.argv[3::2])}
    ENTRIES[sys.argv[1]](**kw)
