"""art/render/karma_tiers.py: 5 sunlit, hand-painted Colympus Karma Tier mascot portraits.

Each portrait is a FIBO 2.0 text-to-image render (briaai/Fibo-2.0-dev) on Lane 1
(paul-co-startups/brand-fibo ZeroGPU Space, $0 billed), graded through tools/navy_point.py
and shipped to dist/karma-tiers/karma-tier-<slug>.jpg (512 x 512, JPEG quality 92 settled)
with IPTC XMP AI-made provenance (decision 46, decision 149).

Prompt hygiene (decision 29): plain descriptive language only, zero copyrighted TV show,
franchise, actor, or outside character names. Daytime / sunrise lighting only; navy #001970
is the darkest value (art/direction/12-light-and-color.md).

Reserve calls first: python3 tools/fibo_budget.py reserve N
R is: uv run --no-project --with modal==1.6.3 --with gradio_client==2.7.2 --with pillow python3
  R art/render/karma_tiers.py render --seed 7
  R art/render/karma_tiers.py render --tiers titan,goblin --seed 13
  R art/render/karma_tiers.py ship
"""
import io, json, pathlib, re, sys

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import fibo_cards as fc  # noqa: E402

RENDER_SIZE = (1024, 1024)  # 1:1 square portrait
SHIP_SIZE = (512, 512)      # 1:1 medallion-ready portrait
SHADOWS = (
    "soft colored shadows in Columbine violet (#B296FF) and Bluebird sky blue (#71BFFF), "
    "the deepest tones in navy (#001970), never black"
)
STYLE_MEDIUM = "digital illustration"
ARTISTIC_STYLE = (
    "bright sunlit hand-painted Colorado fantasy digital painting, warm painterly brushwork, "
    "expressive character portrait, clean readable silhouette, centered medallion framing, "
    "rich textures, luminous daylight color harmony"
)

MASCOTS = {
    "titan": {
        "short_description": (
            "Square 1:1 sunlit hand-painted fantasy portrait of a towering, noble Colympus Titan guardian "
            "framed head-and-shoulders in the center. Carved from warm pale Colorado sandstone with gleaming "
            "Aspen Gold (#FFD100) shoulder armor and luminous white-gold prism sunbeams radiating gently behind "
            "their serene, confident face against a sunlit Aspen Gold mist (#FAF3DD) and high alpine sky."
        ),
        "objects": [
            {
                "description": (
                    "a noble, towering sunlit Colympus Titan guardian with warm sculpted Colorado sandstone features "
                    "glowing softly with golden veining, serene heroic face with a neat golden-ivory beard, a regal "
                    "golden circlet, wearing full ornate Aspen Gold (#FFD100) and polished white-stone chest armor "
                    "and shoulder pauldrons over a crisp cream-and-gold tunic engraved with geometric mountain rays, "
                    "luminous white-gold prism sunbeams fanning softly behind the shoulders"
                ),
                "location": "centered head-and-shoulders portrait filling the middle of the frame with generous headroom",
                "relationship": "radiating calm, benevolent strength and sunlit stewardship",
                "relative_size": "large within frame",
            },
        ],
        "background_setting": (
            "Sunlit Aspen Gold mist (#FAF3DD) opening to pale golden-white high alpine clouds and faint sunlit "
            "Colorado mountain peaks far in the distance, soft prismatic golden light rays behind the Titan"
        ),
        "lighting": {
            "conditions": "bright luminous golden-hour Colorado sunlight and radiant white-gold backlight",
            "direction": "warm sunbeams from upper center-left with soft golden rim light across the shoulders",
            "shadows": SHADOWS,
        },
        "aesthetics": {
            "composition": "centered 1:1 square bust portrait designed to crop cleanly into a circular medallion, uncluttered silhouette",
            "color_scheme": (
                "Aspen Gold glow (#FFD100), Aspen Gold mist (#FAF3DD), Aspen Gold mark (#9E8107), Aspen Gold ink (#786101), "
                "warm sandstone ivory, white-gold highlights, soft Columbine violet (#B296FF) and Bluebird (#71BFFF) shadows, "
                "navy (#001970) as the deepest tone"
            ),
            "mood_atmosphere": "luminous, noble, inspiring, serene, sunlit, welcoming",
        },
        "photographic_characteristics": {
            "depth_of_field": "medium",
            "focus": "sharp on face, circlet, and ornate golden armor",
            "camera_angle": "slightly low heroic portrait angle",
            "lens_focal_length": "85mm portrait",
        },
        "style_medium": STYLE_MEDIUM,
        "text_render": [],
        "context": (
            "Original sunlit Colorado startup mascot portrait for the top Titan Karma Tier. "
            "Zero text, letters, numbers, runes, logos, badges, or watermarks anywhere."
        ),
        "artistic_style": ARTISTIC_STYLE,
    },
    "dwarf": {
        "short_description": (
            "Square 1:1 sunlit hand-painted fantasy portrait of a heroic, warm-smiling Colorado Mountain Dwarf "
            "craftsperson framed head-and-shoulders in the center. Braided auburn-and-silver beard with brass "
            "clasps, weathered laugh lines, wearing Bluebird (#0689D7 and #71BFFF) enamel and polished brass forge "
            "gear against bright mountain daylight and pale Bluebird mist (#EBF5FE)."
        ),
        "objects": [
            {
                "description": (
                    "a heroic, warm-smiling Colorado Mountain Dwarf craftsperson with twinkling kind eyes, weathered "
                    "laugh lines, a sturdy nose, and a neatly braided auburn-brown beard streaked with silver and bound "
                    "with gleaming brass rings, wearing sculpted Bluebird sky-blue (#71BFFF and #0689D7) enameled "
                    "shoulder armor with polished brass forge trim, rivets, and a crisp white collar, holding a brass "
                    "smithing hammer head resting casually against one shoulder"
                ),
                "location": "centered head-and-shoulders portrait filling the middle of the frame with generous headroom",
                "relationship": "welcoming peers with trustworthy craft and mountain warmth",
                "relative_size": "large within frame",
            },
        ],
        "background_setting": (
            "Sunlit open-air Colorado mountain workshop terrace with soft pale Bluebird sky mist (#EBF5FE), "
            "hinted sunlit sandstone arches, and faint distant snow-dusted blue alpine peaks"
        ),
        "lighting": {
            "conditions": "crisp bright Colorado bluebird morning sunlight pouring from above and the side",
            "direction": "clean daylight from upper left bouncing softly off polished brass and blue enamel",
            "shadows": SHADOWS,
        },
        "aesthetics": {
            "composition": "centered 1:1 square bust portrait designed to crop cleanly into a circular medallion, sturdy balanced silhouette",
            "color_scheme": (
                "Bluebird glow (#71BFFF), Bluebird mark (#0689D7), Bluebird ink (#0568A4), Bluebird mist (#EBF5FE), "
                "warm polished brass and Aspen Gold (#FFD100) trim, auburn beard, soft Columbine violet (#B296FF) shadows, "
                "navy (#001970) as the deepest tone"
            ),
            "mood_atmosphere": "warm, trustworthy, heroic, cheerful, crisp daylight",
        },
        "photographic_characteristics": {
            "depth_of_field": "medium",
            "focus": "sharp on smiling face, braided beard, and Bluebird enamel shoulder armor",
            "camera_angle": "eye-level portrait",
            "lens_focal_length": "85mm portrait",
        },
        "style_medium": STYLE_MEDIUM,
        "text_render": [],
        "context": (
            "Original sunlit Colorado startup mascot portrait for the Dwarf Karma Tier. "
            "Zero text, letters, numbers, runes, logos, badges, or watermarks anywhere."
        ),
        "artistic_style": ARTISTIC_STYLE,
    },
    "gnome": {
        "short_description": (
            "Square 1:1 sunlit hand-painted fantasy portrait of a cheerful brass-goggled Gnome tinkerer framed "
            "head-and-shoulders in the center. Bright joyful grin, neat pointed ears, wearing a Meadow green "
            "(#269836 and #75E07C) stitched field coat with brass pockets, holding a gleaming brass surveyor's "
            "compass and a rolled blank geometric blueprint against sunlit pine-meadow mist (#E8F9E7)."
        ),
        "objects": [
            {
                "description": (
                    "a cheerful, bright-eyed Gnome tinkerer with rosy cheeks, expressive eyebrows, pointed ears, "
                    "messy golden-brown hair, and gleaming round brass goggles pushed up onto their forehead, wearing "
                    "a tailored Meadow green (#269836 and #75E07C) stitched leather-and-canvas field coat with brass "
                    "buttons and pocket pouches, smiling warmly while holding a polished brass surveyor's compass "
                    "in one hand and a tucked rolled cream geometric blueprint scroll under the other arm"
                ),
                "location": "centered head-and-shoulders portrait filling the middle of the frame with generous headroom",
                "relationship": "eagerly calibrating plans and sharing clever practical craft",
                "relative_size": "large within frame",
            },
        ],
        "background_setting": (
            "Sunlit Colorado mountain meadow and airy pine-branch glow fading into pale Meadow mist (#E8F9E7) "
            "with bright morning sky light filtering softly behind the portrait"
        ),
        "lighting": {
            "conditions": "bright cheerful Colorado late-morning meadow sunlight",
            "direction": "warm dappled sunlight from upper right highlighting brass goggles and green fabric weave",
            "shadows": SHADOWS,
        },
        "aesthetics": {
            "composition": "centered 1:1 square bust portrait designed to crop cleanly into a circular medallion, lively approachable silhouette",
            "color_scheme": (
                "Meadow glow (#75E07C), Meadow mark (#269836), Meadow ink (#03791F), Meadow mist (#E8F9E7), "
                "warm polished brass and cream parchment accents, soft Bluebird (#71BFFF) and Columbine violet (#B296FF) shadows, "
                "navy (#001970) as the deepest tone"
            ),
            "mood_atmosphere": "cheerful, curious, clever, fresh, sunlit, friendly",
        },
        "photographic_characteristics": {
            "depth_of_field": "medium",
            "focus": "sharp on joyful face, brass goggles, compass, and stitched green coat",
            "camera_angle": "eye-level portrait",
            "lens_focal_length": "85mm portrait",
        },
        "style_medium": STYLE_MEDIUM,
        "text_render": [],
        "context": (
            "Original sunlit Colorado startup mascot portrait for the Gnome Karma Tier. "
            "Zero text, letters, numbers, labels, logos, or watermarks anywhere on the blueprint or compass."
        ),
        "artistic_style": ARTISTIC_STYLE,
    },
    "gremlin": {
        "short_description": (
            "Square 1:1 sunlit hand-painted fantasy portrait of a goofy, wide-eyed, frazzled aviation-style "
            "Gremlin framed head-and-shoulders in the center. Oversized expressive pointed ears, crooked brass "
            "aviator goggles askew on their forehead, wearing an Alpenglow orange (#FF9B5A and #D26600) flight vest, "
            "comically tangled in loose brass gears, coiled springs, and a tilting ceramic mug of splashing coffee "
            "against warm Alpenglow sunrise mist (#FEF0E9)."
        ),
        "objects": [
            {
                "description": (
                    "a goofy, lovable-chaotic, wide-eyed aviation-style Gremlin with oversized floppy pointed ears, "
                    "soft warm peach-amber fur, tousled tufts of hair, crooked brass aviator goggles slipping askew "
                    "over their forehead, a nervous lopsided grin, wearing an Alpenglow orange (#FF9B5A and #D26600) "
                    "padded flight vest with unzipped collar and flying scarf, comically tangled in a few loose brass "
                    "gears and bouncing coiled springs while clutching a tilting cream ceramic mug splashing bright "
                    "amber coffee droplets in midair"
                ),
                "location": "centered head-and-shoulders portrait filling the middle of the frame with generous headroom",
                "relationship": "scrambling hilariously to catch loose parts and spilled coffee at once",
                "relative_size": "large within frame",
            },
        ],
        "background_setting": (
            "Bright sunlit Colorado sunrise haze in soft Alpenglow mist (#FEF0E9) with airy peach-gold morning "
            "sky light and a few drifting playful wisps of warm steam"
        ),
        "lighting": {
            "conditions": "bright cheerful Alpenglow sunrise sunlight warming the whole portrait",
            "direction": "warm peach-orange light from upper left with crisp rim light on ears and flying coffee drops",
            "shadows": SHADOWS,
        },
        "aesthetics": {
            "composition": "centered 1:1 square bust portrait designed to crop cleanly into a circular medallion, dynamic comedic silhouette",
            "color_scheme": (
                "Alpenglow glow (#FF9B5A), Alpenglow mark (#D26600), Alpenglow ink (#9A4901), Alpenglow mist (#FEF0E9), "
                "polished brass gears, cream ceramic mug, soft Bluebird (#71BFFF) and Columbine violet (#B296FF) shadows, "
                "navy (#001970) as the deepest tone"
            ),
            "mood_atmosphere": "goofy, frazzled, funny, lighthearted, bright sunrise",
        },
        "photographic_characteristics": {
            "depth_of_field": "medium",
            "focus": "sharp on expressive face, crooked goggles, brass springs, and splashing coffee droplets",
            "camera_angle": "slightly playful eye-level portrait",
            "lens_focal_length": "75mm portrait",
        },
        "style_medium": STYLE_MEDIUM,
        "text_render": [],
        "context": (
            "Original sunlit Colorado startup mascot portrait for the Gremlin Karma Tier. Lighthearted comedy only, "
            "never menacing. Zero text, letters, numbers, signs, logos, or watermarks anywhere."
        ),
        "artistic_style": ARTISTIC_STYLE,
    },
    "goblin": {
        "short_description": (
            "Square 1:1 sunlit hand-painted fantasy portrait of a comedic smug-then-tripping loser Goblin "
            "mid-stumble framed head-and-shoulders-to-waist in the center. Exaggerated startled wide-eyed face "
            "losing balance over a small red sandstone pebble, wearing a Red Rocks crimson (#DE565D and #FD7276) "
            "rumpled vest, fumbling and spilling oversized obviously fake shiny gold coins, tangled blank red "
            "ribbon tape, and fluttering blank paper flyers against sunlit Red Rocks mist (#FEEFEF)."
        ),
        "objects": [
            {
                "description": (
                    "a comedic, harmless, cartoon-painterly Goblin with sage-olive tinted skin, oversized floppy ears, "
                    "a smug grin suddenly turning into a wide-eyed startled flailing expression as they trip forward "
                    "mid-stumble, wearing a rumpled oversized Red Rocks crimson (#DE565D and #FD7276) buttoned vest "
                    "and crooked brass monocle, awkwardly fumbling and spilling oversized shiny faux gold coins, loose "
                    "coils of glossy red ribbon tape, and blank fluttering white paper flyers swirling around them"
                ),
                "location": "centered upper-body comedic action portrait filling the middle of the frame with generous headroom",
                "relationship": "getting caught red-handed tripping over their own shortcuts and spilling fake treasure",
                "relative_size": "large within frame",
            },
            {
                "description": "a tiny smooth red sandstone pebble near the lower corner edge triggering the stumble",
                "location": "lower edge beneath the tilted posture",
                "relationship": "comic tiny cause of the dramatic slip",
                "relative_size": "small within frame",
            },
        ],
        "background_setting": (
            "Bright sunlit Colorado canyon morning haze in pale Red Rocks mist (#FEEFEF) with soft distant sunlit "
            "rose-sandstone silhouettes and airy bright daylight behind the tumbling coins and blank flyers"
        ),
        "lighting": {
            "conditions": "bright cheerful morning Colorado canyon sunlight",
            "direction": "warm clear daylight from upper right catching the flying fake coins and fluttering blank paper",
            "shadows": SHADOWS,
        },
        "aesthetics": {
            "composition": "centered 1:1 square comedic portrait designed to crop cleanly into a circular medallion, funny unmistakable silhouette",
            "color_scheme": (
                "Red Rocks glow (#FD7276), Red Rocks mark (#DE565D), Red Rocks ink (#C3002F), Red Rocks mist (#FEEFEF), "
                "warm faux gold foil coins, olive-sage skin, soft Columbine violet (#B296FF) and Bluebird (#71BFFF) shadows, "
                "navy (#001970) as the deepest tone"
            ),
            "mood_atmosphere": "comedic, goofy, harmless, sunlit, bright slapstick",
        },
        "photographic_characteristics": {
            "depth_of_field": "medium",
            "focus": "sharp on startled comedic face, crooked monocle, tumbling fake coins, and red ribbon tape",
            "camera_angle": "slightly tilted playful portrait angle",
            "lens_focal_length": "70mm portrait",
        },
        "style_medium": STYLE_MEDIUM,
        "text_render": [],
        "context": (
            "Original sunlit Colorado startup mascot portrait for the Goblin Karma Tier. Harmless slapstick comedy only, "
            "never scary or sinister. Zero text, letters, numbers, currency marks, logos, or watermarks anywhere on the coins or flyers."
        ),
        "artistic_style": ARTISTIC_STYLE,
    },
}

DEFAULT_PICKS = {
    "titan": ("karma-tier-titan-13.png", "karma-tier-t2i", 13),
    "dwarf": ("karma-tier-dwarf-7.png", "karma-tier-t2i", 7),
    "gnome": ("karma-tier-gnome-7.png", "karma-tier-t2i", 7),
    "gremlin": ("karma-tier-gremlin-7.png", "karma-tier-t2i", 7),
    "goblin": ("karma-tier-goblin-7.png", "karma-tier-t2i", 7),
}


def render(tiers: str = ",".join(MASCOTS), seed: int = 7):
    """Render selected Karma Tier portraits via FIBO-2.0-dev on Lane 1 (ZeroGPU Space)."""
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    names = [s.strip() for s in tiers.split(",") if s.strip()]
    for slug in names:
        if slug not in MASCOTS:
            raise SystemExit(f"render: unknown tier slug {slug!r}")
        prompt = json.dumps(MASCOTS[slug], ensure_ascii=False)
        res = next(iter(fc.fibo_map("render", [(prompt, int(seed), RENDER_SIZE)])))
        fc.log_runs(out, [{
            "card": f"karma-tier-{slug}",
            "seed": int(seed),
            "mode": "karma-tier-t2i",
            "photo": None,
            "attribution_status": res["attribution_status"],
            "attribution": res["attribution"],
            "seconds": res["seconds"],
        }])
        print(slug, seed, "attribution", res["attribution_status"], res["seconds"], flush=True)
        if res["attribution_status"] != 200:
            raise SystemExit(f"render: attribution {res['attribution_status']} for {slug} seed {seed}; stopping")
        (out / f"karma-tier-{slug}-{seed}.png").write_bytes(res["png"])


def _manifest() -> dict[str, dict]:
    """Read canonical slug -> attribution_id pairs from data/karma-tiers.yaml if present."""
    manifest_path = ROOT / "data" / "karma-tiers.yaml"
    if not manifest_path.exists():
        return {}
    entries: dict[str, dict] = {}
    current: str | None = None
    for line in manifest_path.read_text().splitlines():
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


def _attribution_for(slug: str, seed: int, mode: str = "karma-tier-t2i") -> str:
    runs = HERE / "out" / "runs.json"
    if not runs.exists():
        raise SystemExit(f"ship: missing {runs}")
    for row in reversed(json.loads(runs.read_text())):
        if (
            row.get("card") == f"karma-tier-{slug}"
            and row.get("seed") == seed
            and row.get("mode") == mode
            and row.get("attribution_status") == 200
        ):
            return row["attribution"]
    raise SystemExit(f"ship: no attribution 200 row for karma-tier-{slug} seed {seed} mode {mode}")


def ship(dest: str = "dist/karma-tiers"):
    """Export picked PNGs to dist/karma-tiers/karma-tier-<slug>.jpg (512x512, navy_point settled, IPTC XMP)."""
    from PIL import Image
    sys.path.insert(0, str(ROOT / "tools"))
    import check_ink, navy_point

    manifest = _manifest()
    planned = []
    for slug, (filename, mode, seed) in DEFAULT_PICKS.items():
        attr_id = _attribution_for(slug, seed, mode)
        expected_attr = manifest.get(slug, {}).get("attribution_id")
        if expected_attr and attr_id != expected_attr:
            raise SystemExit(
                f"ship: attribution mismatch for {slug} (runs.json={attr_id}, data/karma-tiers.yaml={expected_attr}); "
                "update data/karma-tiers.yaml explicitly before shipping"
            )
        src = HERE / "out" / filename
        if not src.exists():
            raise SystemExit(f"ship: missing {src}")
        planned.append((slug, filename, mode, seed, attr_id, src))

    point = navy_point.NavyPoint(check_ink.read_navy(str(ROOT)), flat=False)
    out = ROOT / dest
    out.mkdir(parents=True, exist_ok=True)
    for slug, _filename, mode, seed, attr_id, src in planned:
        img = Image.open(src).convert("RGB").resize(SHIP_SIZE, Image.LANCZOS)
        buf = io.BytesIO()
        point.image(img).save(buf, "JPEG", quality=92, optimize=True, progressive=True)
        prov = {
            "type": "trainedAlgorithmicMedia",
            "seed": seed,
            "model": "FIBO 2.0 (Bria), briaai/Fibo-2.0-dev",
            "license": "Bria FIBO 2 Free plan",
            "source": f"FIBO 2.0 text-to-image Colympus Karma Tier mascot portrait ({slug}, attribution {attr_id})",
        }
        data = navy_point.grade_bytes(fc.with_provenance(buf.getvalue(), prov), point)[0]
        target = out / f"karma-tier-{slug}.jpg"
        target.write_bytes(data)
        print(f"{target.name} seed={seed} mode={mode} attribution={attr_id} {len(data) // 1024} KB")


ENTRIES = {"render": render, "ship": ship}

if __name__ == "__main__" and sys.argv[1:2] and sys.argv[1] in ENTRIES:
    fc.LANE = "space"
    kw = {k.lstrip("-").replace("-", "_"): v for k, v in zip(sys.argv[2::2], sys.argv[3::2])}
    if "seed" in kw:
        kw["seed"] = int(kw["seed"])
    ENTRIES[sys.argv[1]](**kw)
