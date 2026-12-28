#!/usr/bin/env python3
"""templates/build.py: the application templates, composited from shipped files (decisions 49, 51, 96, 100, 101, 102).

  python3 templates/build.py              write dist/templates/: every template in every region
  python3 templates/build.py --check      rebuild in memory and diff with dist/templates/: 0 same, 1 differs,
                                          3 could not check (no Pillow or PyYAML)
  python3 templates/build.py --self-test  the floor clamp, the crest cutout, text fitting, the XMP merge
  python3 templates/build.py fill ID [--region R] [--set SLOT=TEXT ...] --out FILE.png
                                          one template with its text slots filled, for a person or an agent
  python3 templates/build.py cutout R --out FILE.png
                                          a crest cut from its ground as a transparent PNG, for a print vendor

Inputs are committed files only: dist/tokens.json (the Prism and region mode, decision 80), the crest slot
(templates/kit.yaml `crest_slot`: dist/logo/emblem-1024.png and dist/crests/), the paintings in dist/regions/ and
dist/places/, art/render/solarpunk-cover-master.png and art/render/linkedin-cover-master.png (decision 101), the CC0
Aileron and the OFL Atkinson Hyperlegible in guide/public/fonts/, data/ and research/color/state.yaml for copy and
print inks. No network and no model call. Needs Pillow and PyYAML (pinned in tools/requirements.txt, decision 99).

The channel kit is Paul's: the square avatar (decision 96, the alpha.5 and alpha.6 avatar rules), the LinkedIn cover
and the statewide title and closing slides (decisions 100 and 101). square(), linkedin_cover() and slides() run here
exactly as main has them, graded with tools/navy_point.py by save_png (decision 82). The rest is decision 102.

The land of light (plan section 6): grounds are white or a region mist; bands and cards use a glow under navy text;
shadows are navy at 16%; nothing is darker than navy. The art in dist/ arrives graded with the navy point (decision
82); after it is resized here, any pixel failing tools/check_ink.py's test 1, such as resampling's ringing, becomes
navy. AI-made art keeps its IPTC label and credit in each output's XMP (decisions 8 and 46).
"""
import io
import json
import math
import os
import pathlib
import re
import sys
import tempfile

sys.dont_write_bytecode = True

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
except ImportError:  # need() reports it and exits 3
    Image = ImageDraw = ImageFilter = ImageFont = None

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
OUT = DIST / "templates"
FONTS = os.path.join(ROOT, "guide", "public", "fonts")
COVER_ART = ROOT / "art" / "render" / "solarpunk-cover-master.png"
LINKEDIN_ART = ROOT / "art" / "render" / "linkedin-cover-master.png"
FONT = ROOT / "guide" / "public" / "fonts" / "Aileron-Regular.otf"
BLUE, RED, YELLOW, WHITE = (0, 25, 112), (195, 0, 47), (255, 209, 0), (255, 255, 255)
MIST, LINK = (235, 245, 254), (5, 104, 164)
GUIDE = "https://colorado-startups.github.io/brand/"
sys.path.insert(0, str(ROOT / "tools"))  # check_ink and navy_point: the navy floor, its color math and its curve
sys.path.insert(0, HERE)  # qr: the QR encoder; python3 -I leaves both folders off sys.path
import check_ink  # noqa: E402
import navy_point  # noqa: E402
import qr  # noqa: E402

NAVY_CURVE = navy_point.NavyPoint(check_ink.read_navy(str(ROOT)))

REGIONS = ("statewide", "photon-mountain", "plasma-prairie", "fluxon-ridge", "therma-mesa", "graviton-upland",
           "neuron-basin", "zeolite-plateau")  # decisions 105, 125, 140 and 152: statewide and the seven locked regions
SPECTRUM = ("red-rocks", "alpenglow", "aspen-gold", "meadow", "hanging-lake", "bluebird", "columbine")
DRIFT_LEVELS, DRIFT_SHARE = 8, 0.001  # --check: a cross-platform rasterizer may move a few pixels a few levels


def need():
    """Pillow and PyYAML, or exit 3: could not build or check (fail open, rules/gates.md)."""
    try:
        import PIL  # noqa: F401
        import yaml  # noqa: F401
    except ImportError as exc:
        print(f"templates/build.py: {exc.name} is missing; could not build or check")
        sys.exit(3)


def load_yaml(rel):
    import yaml
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def rgb(hx):
    return tuple(int(hx[i:i + 2], 16) for i in (1, 3, 5))


def hexof(c):
    return "#%02X%02X%02X" % tuple(c[:3])


# ---- Tokens and data ----

class Brand:
    """Colors from dist/tokens.json, region mode included, and the words the templates use from data/."""

    def __init__(self):
        with open(os.path.join(DIST, "tokens.json"), encoding="utf-8") as fh:
            tok = json.load(fh)
        self.tok = tok
        self.navy = self.ref("{spectrum.navy}")
        self.white = self.ref("{spectrum.light}")
        self.red = self.ref("{spectrum.red-rocks.ink}")  # State Red, the wordmark's rule
        self.text_dim = self.ref("{color.text-dim}")
        self.rule = self.ref("{color.rule}")
        self.surface = self.ref("{color.surface}")
        self.link = self.ref("{color.link}")
        self.glows = [self.ref("{spectrum.%s.glow}" % h) for h in SPECTRUM]
        sh = tok["shadow"]["glow"]["$value"]
        self.shadow = (round(sh["color"]["alpha"] * 255), sh["offsetY"]["value"], sh["blur"]["value"])
        self.kit = load_yaml("templates/kit.yaml")
        self.arch = load_yaml("data/architecture.yaml")
        self.voice = load_yaml("data/voice.yaml")
        self.state = load_yaml("research/color/state.yaml")
        self.floor = check_ink.Floor(check_ink.read_navy(str(ROOT)))
        nodes = {n["id"]: n for n in self.arch["nodes"]}
        self.regions = {}
        for rid in REGIONS:
            self.regions[rid] = Region(self, rid, nodes.get(f"region-{rid}"))
        self.sites = [rid for rid in REGIONS if self.regions[rid].own_site]  # one QR code each

    def ref(self, r):
        """A token reference such as {spectrum.navy} or {color.text-dim}, resolved to RGB."""
        node = self.tok
        for part in r.strip("{}").split("."):
            node = node[part]
        v = node["$value"]
        if isinstance(v, str):
            return self.ref(v) if v.startswith("{") else rgb(v)
        return rgb(v["hex"])

    def mode(self, role, rid):
        node = self.tok["region"][role]
        if rid == "statewide":
            return self.ref(node["$value"])
        return self.ref(node["$extensions"]["org.coloradostartups.brand"]["modes"][rid])


class Region:
    """One region's variant: the region mode roles, its name, site, joint line, crest slot and painting."""

    def __init__(self, brand, rid, node):
        kit = brand.kit
        self.id = rid
        self.statewide = rid == "statewide"
        self.fill = brand.mode("region-fill", rid)  # statewide: navy, which fills controls only
        self.ink = brand.mode("region-ink", rid)
        self.ground = brand.mode("region-ground", rid)
        self.on_fill = brand.mode("on-region-fill", rid)
        self.name = "Colorado Startups" if self.statewide else node["name"]
        # A region with no site of its own yet (decision 109) points to the statewide site and has no QR code. The
        # joint line belongs to region sites (decision 76), so it has none either.
        url = None if self.statewide else node.get("site")
        self.own_site = self.statewide or bool(url)
        self.site = url.split("//", 1)[1] if url else "coloradostartups.org"
        self.joint = node.get("joint_line") if url else None
        self.crest = os.path.join(DIST, kit["crest_slot"][rid])
        art = kit["art"][rid]["file"]
        self.art = os.path.join(DIST, art) if art else None
        self.focus = kit["art"][rid].get("focus", 0.5)
        # The colored light behind a crest: the region's glow; statewide, Hanging Lake (templates/kit.yaml).
        self.halo = brand.ref(kit["statewide_halo"]) if self.statewide else self.fill


# ---- Fonts and text ----

_FONTS = {}
FAMILY = {"aileron": "Aileron-Regular.otf", "atkinson": "AtkinsonHyperlegible-Regular.ttf",
          "atkinson-bold": "AtkinsonHyperlegible-Bold.ttf"}


def font(family, px):
    from PIL import ImageFont
    key = (family, px)
    if key not in _FONTS:
        # Basic layout on every platform, so a Mac and a hosted runner shape the same glyphs (--check).
        _FONTS[key] = ImageFont.truetype(os.path.join(FONTS, FAMILY[family]), px, layout_engine=ImageFont.Layout.BASIC)
    return _FONTS[key]


def wrap(text, f, width):
    lines = []
    for para in str(text).split("\n"):
        line = ""
        for word in para.split():
            trial = f"{line} {word}".strip()
            if line and f.getlength(trial) > width:
                lines.append(line)
                line = word
            else:
                line = trial
        lines.append(line)
    return lines


def fit(text, slot):
    """(font, lines, line height) for text in a slot: wrapped to the box, shrunk until it fits its lines and height."""
    x0, y0, x1, y1 = slot["box"]
    size = slot["size"]
    while True:
        f = font(slot["family"], size)
        lines = wrap(text, f, x1 - x0)
        lh = round(size * slot.get("leading", 1.18))
        if (len(lines) <= slot["lines"] and lh * len(lines) <= y1 - y0) or size <= 10:
            return f, lines[:slot["lines"]], lh
        size = max(10, int(size * 0.92))


# ---- The navy floor on art, the crest cutout and the XMP ----

_UNDER = {}


def under(brand, c):
    """Test 1 of tools/check_ink.py, the one test that applies to pixels (plan section 6), cached by color."""
    hit = _UNDER.get(c)
    if hit is None:
        hit = _UNDER[c] = brand.floor.under(c)
    return hit


def finish(brand, img, min_alpha=128):
    """Every pixel of a piece of art under the navy floor becomes navy; nothing else moves. Runs after a resize, so it
    also catches resampling's ringing. Rec. 601 luma under 48 bounds every under-floor color (self-test), so art
    with no dark pixel returns at once. In a crest composited onto a ground only pixels at half alpha or more count:
    anything fainter over the darkest ground in use, a glow at OKLCH lightness 0.72, stays well above navy. A crest
    shipped on its own (min_alpha 1) clears every visible pixel, as the raster test reads it."""
    from PIL import Image
    base = img.convert("RGB")
    dark = base.convert("L").point(lambda v: 255 if v < 48 else 0)
    if img.mode == "RGBA":
        seen = img.getchannel("A").point(lambda v: 255 if v >= min_alpha else 0)
        dark = Image.composite(dark, Image.new("L", img.size, 0), seen)
    if dark.getbbox() is None:
        return img
    colors = base.getcolors(base.width * base.height)
    bad = {c for _, c in colors if under(brand, c)}
    if not bad:
        return img
    navy = brand.navy
    px = pixels(base)
    if img.mode == "RGBA":
        al = pixels(img.getchannel("A"))
        data = [navy if p in bad and a >= min_alpha else p for p, a in zip(px, al)]
    else:
        data = [navy if p in bad else p for p in px]
    out = Image.new("RGB", base.size)
    out.putdata(data)
    if img.mode == "RGBA":
        out.putalpha(img.getchannel("A"))
    return out


def pixels(img):
    get = getattr(img, "get_flattened_data", None)  # Pillow 12.1 renamed getdata
    return list(get() if get else img.getdata())


_CUT = {}


def cutout(path):
    """A crest with its ground taken out, as RGBA. A file with transparency keeps its own alpha. Otherwise the ground
    is the median border color: pixels near it and connected to the edge become clear, and a band around them is
    unmixed from the ground (color to alpha), so a crest's glow reads as colored light on a light page. Works for the
    current crests on their deep ground and for crests rendered on white (U22)."""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    if path in _CUT:
        return _CUT[path]
    src = Image.open(path)
    if src.mode in ("RGBA", "LA", "PA") and src.getchannel("A").getextrema()[0] < 255:
        _CUT[path] = src.convert("RGBA")
        return _CUT[path]
    img = src.convert("RGB")
    w, h = img.size
    border = [img.getpixel((x, y)) for x in range(0, w, 8) for y in (0, h - 1)]
    border += [img.getpixel((x, y)) for y in range(0, h, 8) for x in (0, w - 1)]
    bg = sorted(border, key=sum)[len(border) // 2]
    diff = ImageChops.difference(img, Image.new("RGB", img.size, bg))
    dist = ImageChops.lighter(ImageChops.lighter(*diff.split()[:2]), diff.split()[2])
    cand = dist.point(lambda v: 255 if v <= 48 else 0)
    for xy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        if cand.getpixel(xy) == 255:
            ImageDraw.floodfill(cand, xy, 128)
    outside = cand.point(lambda v: 255 if v == 128 else 0)
    r = max(3, w // 64)
    band = outside.filter(ImageFilter.MaxFilter(2 * (r // 2) + 1))
    spans = [max(255 - c, c) for c in bg]
    parts = [ImageChops.difference(ch, Image.new("L", img.size, c)).point(lambda v, s=s: min(255, round(255 * v / s)))
             for ch, c, s in zip(img.split(), bg, spans)]
    c2a = ImageChops.lighter(ImageChops.lighter(parts[0], parts[1]), parts[2]).point(lambda v: 0 if v < 10 else v)
    alpha = Image.composite(c2a, Image.new("L", img.size, 255), band)
    px, al = pixels(img), pixels(alpha)
    memo, out = {}, []
    for p, a in zip(px, al):
        if a == 255:
            out.append(p + (255,))
        elif a == 0:
            out.append((255, 255, 255, 0))
        else:
            key = (p, a)
            if key not in memo:
                k = a / 255
                memo[key] = tuple(max(0, min(255, round(bg[i] + (p[i] - bg[i]) / k))) for i in range(3)) + (a,)
            out.append(memo[key])
    res = Image.new("RGBA", img.size)
    res.putdata(out)
    _CUT[path] = res
    return res


XMP_ATTR = re.compile(r'([A-Za-z0-9]+:[A-Za-z0-9]+)="([^"]*)"')


def xmp_text(path):
    raw = open(path, "rb").read()
    m = re.search(rb"<x:xmpmeta.*?</x:xmpmeta>", raw, re.S)
    return m.group(0).decode("utf-8") if m else None


def xmp_merge(paths):
    """The XMP for a composite. One source keeps its packet as is; two or more get one packet that keeps the AI-made
    label (DigitalSourceType) and names every input with its own credit in csart:Source."""
    packets = [(p, xmp_text(p)) for p in paths]
    packets = [(p, x) for p, x in packets if x]
    if not packets:
        return None
    if len(packets) == 1:
        return packets[0][1]
    attrs = [dict(XMP_ATTR.findall(x.split("rdf:Description", 1)[1])) for _, x in packets]
    keep = {}
    for key in ("Iptc4xmpExt:DigitalSourceType", "Iptc4xmpExt:AISystemUsed", "csart:ModelLicense"):
        vals = [a[key] for a in attrs if key in a]
        if vals:
            keep[key] = "; ".join(dict.fromkeys(vals))
    keep["csart:Source"] = "templates/build.py layout over " + "; ".join(
        f"dist/{os.path.relpath(p, DIST)}: {a.get('csart:Source', 'no source recorded')}" for (p, _), a in zip(packets, attrs))
    esc = lambda s: s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")  # noqa: E731
    body = " ".join(f'{k}="{esc(v)}"' for k, v in keep.items())
    return ('<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
            '<rdf:Description rdf:about="" xmlns:Iptc4xmpExt="http://iptc.org/std/Iptc4xmpExt/2008-02-29/" '
            f'xmlns:csart="https://coloradostartups.org/ns/art/1.0/" {body}/></rdf:RDF></x:xmpmeta>')


# ---- The canvas: drawing primitives, and the record of slots, crest and art for dist/templates/slots.json ----

class Canvas:
    def __init__(self, brand, region, tid, size, ppi=None, ground=None, mode="RGBA"):
        from PIL import Image
        self.b, self.r, self.tid, self.ppi = brand, region, tid, ppi
        self.w, self.h = size
        self.s = min(size) / 1080  # the token shadow is set for a 1080 px canvas
        self.img = Image.new(mode, size, (ground or region.ground) + (255,))
        self.slots, self.crests, self.arts, self.sources = {}, [], [], []

    # shapes, supersampled for smooth edges
    def mask(self, box, radius=0, ellipse=False, ss=4):
        from PIL import Image, ImageDraw
        x0, y0, x1, y1 = [round(v) for v in box]
        w, h = x1 - x0, y1 - y0
        m = Image.new("L", (w * ss, h * ss), 0)
        d = ImageDraw.Draw(m)
        if ellipse:
            d.ellipse((0, 0, w * ss - 1, h * ss - 1), fill=255)
        else:
            d.rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), radius=radius * ss, fill=255)
        return m.resize((w, h), Image.LANCZOS), (x0, y0)

    def fill(self, box, color, radius=0, ellipse=False, alpha=255):
        from PIL import Image
        m, at = self.mask(box, radius, ellipse)
        if alpha < 255:
            m = m.point(lambda v: v * alpha // 255)
        layer = Image.new("RGBA", m.size, color + (255,))
        layer.putalpha(m)
        self.img.alpha_composite(layer, at)

    def shadow(self, box, radius):
        """Navy at the token's 16%, offset and blurred as the token's shadow.glow, scaled to the canvas."""
        from PIL import Image, ImageFilter
        a, dy, blur = self.b.shadow
        dy, blur = round(dy * self.s), max(2, round(blur * self.s))
        x0, y0, x1, y1 = box
        pad = blur * 2
        m, _ = self.mask((0, 0, x1 - x0, y1 - y0), radius)
        big = Image.new("L", (m.width + 2 * pad, m.height + 2 * pad), 0)
        big.paste(m, (pad, pad))
        big = big.filter(ImageFilter.GaussianBlur(blur / 2)).point(lambda v: v * a // 255)
        layer = Image.new("RGBA", big.size, self.b.navy + (255,))
        layer.putalpha(big)
        self.img.alpha_composite(layer, (round(x0) - pad, round(y0) - pad + dy))

    def card(self, box, radius=None, color=None):
        radius = round(28 * self.s) if radius is None else radius
        self.shadow(box, radius)
        self.fill(box, color or self.b.white, radius)

    def gradient(self, box, colors, vertical=False):
        """Colors in order across a box, blended in sRGB: the seven glows, or one hue's mist to glow."""
        from PIL import Image
        x0, y0, x1, y1 = [round(v) for v in box]
        w, h = x1 - x0, y1 - y0
        strip = Image.new("RGB", (len(colors), 1))
        strip.putdata([tuple(c) for c in colors])
        n = h if vertical else w
        line = strip.resize((n * 4, 1), Image.BILINEAR).resize((n, 1), Image.BOX)
        if vertical:
            line = line.transpose(Image.Transpose.ROTATE_270).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        self.img.paste(line.resize((w, h), Image.NEAREST), (x0, y0))

    def band(self, box):
        """The color band: the region's glow fill, or statewide the seven glows in spectral order."""
        if self.r.statewide:
            self.gradient(box, self.b.glows)
        else:
            self.img.paste(self.r.fill + (255,), [round(v) for v in box])

    def halo(self, cx, cy, radius, strength=0.6):
        """Colored light behind a crest: the halo color at the center, fading to nothing at the radius."""
        from PIL import Image
        # radial_gradient's value is the distance from the center in a 256 px square: 128 at the inscribed circle.
        g = Image.radial_gradient("L").resize((2 * radius, 2 * radius), Image.BILINEAR)
        m = g.point(lambda v: round(255 * strength * max(0.0, 1 - v / 128) ** 1.8))
        layer = Image.new("RGBA", m.size, self.r.halo + (255,))
        layer.putalpha(m)
        self.img.alpha_composite(layer, (round(cx - radius), round(cy - radius)))

    def crest(self, box, region=None):
        """The crest slot: the region's crest cut from its ground, fitted to box. U22's crests drop in by file."""
        from PIL import Image
        region = region or self.r
        x0, y0, x1, y1 = [round(v) for v in box]
        src = cutout(region.crest)
        k = min((x1 - x0) / src.width, (y1 - y0) / src.height)
        size = (round(src.width * k), round(src.height * k))
        img = src.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")
        img = finish(self.b, img)
        at = (x0 + (x1 - x0 - size[0]) // 2, y0 + (y1 - y0 - size[1]) // 2)
        self.img.alpha_composite(img, at)
        self.crests.append({"box": [x0, y0, x1, y1], "slot": f"crest_slot.{region.id}",
                            "source": "dist/" + os.path.relpath(region.crest, DIST).replace(os.sep, "/")})
        self.sources.append(region.crest)

    def art(self, box):
        """The region's painting, cropped to fill box and finished at the navy floor. A picture is never a ground:
        text sits beside it, never on it."""
        from PIL import Image
        x0, y0, x1, y1 = [round(v) for v in box]
        w, h = x1 - x0, y1 - y0
        src = Image.open(self.r.art).convert("RGB")
        k = max(w / src.width, h / src.height)
        rs = src.resize((math.ceil(src.width * k), math.ceil(src.height * k)), Image.LANCZOS)
        left = round((rs.width - w) * self.r.focus)
        top = (rs.height - h) // 2
        tile = finish(self.b, rs.crop((left, top, left + w, top + h)))
        self.img.paste(tile, (x0, y0))
        self.arts.append({"box": [x0, y0, x1, y1], "source": "dist/" + os.path.relpath(self.r.art, DIST).replace(os.sep, "/")})
        self.sources.append(self.r.art)

    def text(self, xy, s, family, size, color=None, anchor="la"):
        from PIL import ImageDraw
        ImageDraw.Draw(self.img).text(xy, s, font=font(family, size), fill=(color or self.b.navy) + (255,), anchor=anchor)

    def lockup(self, x, y, size, align="left", stacked=True, region=None):
        """The region lockup (data/architecture.yaml lockups.region): the red rule, "Colorado Startups", then the place
        on its own line, in Aileron and navy. Statewide, the wordmark alone. Returns the bottom edge."""
        from PIL import ImageDraw
        region = region or self.r
        f = font("aileron", size)
        if region.statewide:
            lines = ["Colorado Startups"]
        elif stacked:
            lines = ["Colorado Startups", region.name]
        else:
            lines = [f"Colorado Startups · {region.name}"]
        rule_h, gap, rule_w = max(2, round(size * 0.08)), round(size * 0.27), round(size * 1.58)
        width = max(f.getlength(s) for s in lines)
        left = x if align == "left" else x - width / 2
        rx = x if align == "left" else x - rule_w / 2
        d = ImageDraw.Draw(self.img)
        d.rectangle((round(rx), round(y), round(rx) + rule_w - 1, round(y) + rule_h - 1), fill=self.b.red + (255,))
        cap = f.getbbox("C")[1]
        ty = y + rule_h + gap - cap
        lh = round(size * 1.12)
        for s in lines:
            lx = left if align == "left" else x - f.getlength(s) / 2
            d.text((lx, ty), s, font=f, fill=self.b.navy + (255,))
            ty += lh
        return y + rule_h + gap + lh * (len(lines) - 1) + (f.getbbox("C")[3] - cap)

    def footer_line(self, box, size):
        """The band's words: the joint line on a region piece (decision 76, word for word), else the site."""
        x0, y0, x1, y1 = box
        words = self.r.joint or self.r.site
        family = "atkinson" if self.r.joint else "atkinson-bold"
        f = font(family, size)
        while f.getlength(words) > (x1 - x0) * 0.94 and size > 10:
            size -= 1
            f = font(family, size)
        self.text(((x0 + x1) / 2, (y0 + y1) / 2), words, family, size, anchor="mm")
        if self.r.joint:
            self.slots.setdefault("_joint_line", {"text": words, "fixed": True})

    def slot(self, name, box, family, size, lines, color=None, align="left", valign="top", sample=None):
        ink = hexof(color or self.b.navy)
        self.slots[name] = {"box": [round(v) for v in box], "family": family, "size": size, "lines": lines,
                            "color": ink, "align": align, "valign": valign, **({"sample": sample} if sample else {})}

    def draw_slot(self, name, text):
        slot = self.slots[name]
        f, lines, lh = fit(text, slot)
        x0, y0, x1, y1 = slot["box"]
        top = y0 if slot["valign"] == "top" else y0 + ((y1 - y0) - lh * len(lines)) / 2
        for i, line in enumerate(lines):
            if slot["align"] == "center":
                xy, anchor = ((x0 + x1) / 2, top + i * lh), "ma"
            else:
                xy, anchor = (x0, top + i * lh), "la"
            self.text(xy, line, slot["family"], f.size, rgb(slot["color"]), anchor)


# ---- The templates. Each takes a Canvas and lays it out; sizes are pixels at the canvas size. ----

def social_square(c):
    r, w = c.r, c.w
    c.halo(540, 290, 430)
    c.crest((330, 60, 750, 480))
    c.lockup(540, 505, 50, align="center")
    c.card((90, 680, 990, 955))
    c.slot("title", (130, 705, 950, 850), "atkinson-bold", 60, 2, align="center", valign="middle", sample="Demo night")
    c.slot("detail", (130, 860, 950, 935), "atkinson", 34, 2, r.ink, "center", sample="{date} · {venue}")
    c.band((0, 990, w, 1080))
    c.footer_line((0, 990, w, 1080), 28)


def social_landscape(c):
    r, w, h = c.r, c.w, c.h
    if r.art:
        c.art((640, 0, w, 560))
        c.crest((50, 40, 190, 180))
        c.lockup(210, 64, 36)
    else:
        c.img.paste(r.fill + (255,), (640, 0, w, 560))
        c.halo(920, 280, 300, 0.45)
        c.crest((700, 70, 1140, 510))
        c.lockup(60, 64, 40)
    c.slot("title", (60, 230, 600, 440), "atkinson-bold", 52, 3, sample="Demo night")
    c.slot("detail", (60, 450, 600, 530), "atkinson", 28, 2, r.ink, sample="{date} · {venue}")
    c.band((0, 560, w, h))
    c.footer_line((0, 560, w, h), 26)


def social_story(c):
    r, w = c.r, c.w
    c.halo(540, 560, 560)
    c.crest((280, 300, 800, 820))
    c.lockup(540, 870, 64, align="center")
    c.card((80, 1080, 1000, 1580))
    c.slot("title", (130, 1110, 950, 1400), "atkinson-bold", 80, 3, align="center", valign="middle", sample="Demo night")
    c.slot("detail", (130, 1420, 950, 1550), "atkinson", 44, 2, r.ink, "center", sample="{date} · {venue}")
    # Stories cover their top and bottom with the app's own controls, so the words sit above the band.
    c.footer_line((60, 1620, w - 60, 1700), 32)
    c.band((0, 1840, w, 1920))


def event_cover(c):
    r, w, h = c.r, c.w, c.h
    if r.art:
        c.art((940, 0, w, 720))
        c.crest((60, 50, 230, 220))
        c.lockup(250, 78, 44)
    else:
        c.img.paste(r.fill + (255,), (940, 0, w, 720))
        c.halo(1270, 360, 340, 0.45)
        c.crest((1030, 120, 1510, 600))
        c.lockup(70, 78, 48)
    c.slot("title", (70, 280, 800, 530), "atkinson-bold", 70, 3, sample="Demo night")
    c.slot("detail", (70, 550, 800, 680), "atkinson", 36, 2, r.ink, sample="{date} · {venue}")
    c.band((0, 720, w, h))
    c.footer_line((0, 720, w, h), 30)


def event_poster(c):
    r, w, h = c.r, c.w, c.h
    c.halo(900, 540, 660)
    c.crest((600, 220, 1200, 820))
    c.lockup(900, 930, 84, align="center")
    c.card((120, 1250, 1680, 1960))
    c.slot("title", (180, 1290, 1620, 1650), "atkinson-bold", 120, 3, align="center", valign="middle", sample="Demo night")
    c.slot("detail", (180, 1670, 1620, 1920), "atkinson", 60, 3, r.ink, "center", sample="{date} · {venue}")
    c.slot("url", (120, 2030, 1300, 2260), "atkinson-bold", 56, 2, valign="middle", sample="Register at {link}")
    c.card((1380, 1990, 1680, 2290), radius=round(16 * c.s))  # the QR slot: white, for navy modules (qr style)
    c.slots["qr"] = {"box": [1410, 2020, 1650, 2260], "kind": "image", "use": "a QR code in the QR style (qr-style sheet)"}
    c.band((0, 2320, w, h))
    c.footer_line((0, 2320, w, h), 40)


def event_signage(c):
    r, w, h = c.r, c.w, c.h
    c.halo(620, 680, 600)
    c.crest((260, 320, 980, 1040))
    c.lockup(620, 1150, 80, align="center")
    c.card((1240, 160, 2560, 1500))
    c.slot("title", (1310, 220, 2490, 1140), "atkinson-bold", 170, 4, valign="middle", sample="Demo night this way")
    c.slot("detail", (1310, 1160, 2490, 1440), "atkinson", 80, 2, r.ink, sample="{room} · {time}")
    c.band((0, 1640, w, h))
    c.footer_line((0, 1640, w, h), 56)


def event_table_card(c):
    r, w, h = c.r, c.w, c.h
    c.halo(420, 470, 380)
    c.crest((170, 220, 670, 720))
    c.lockup(420, 800, 56, align="center")
    c.card((800, 150, 1720, 1010))
    c.slot("title", (860, 200, 1660, 700), "atkinson-bold", 110, 3, valign="middle", sample="Founders table")
    c.slot("detail", (860, 720, 1660, 970), "atkinson", 60, 3, r.ink, sample="{host} · {topic}")
    c.band((0, 1090, w, h))
    c.footer_line((0, 1090, w, h), 40)


def slide_title(c):
    r, w, h = c.r, c.w, c.h
    c.halo(480, 480, 470)
    c.crest((220, 220, 740, 740))
    c.lockup(830, 200, 52)
    c.slot("title", (830, 380, 1800, 770), "atkinson-bold", 96, 3, valign="middle", sample="Deck title")
    c.slot("detail", (830, 790, 1800, 920), "atkinson", 44, 2, r.ink, sample="{presenter} · {date}")
    c.band((0, 990, w, h))
    c.footer_line((0, 990, w, h), 34)


def slide_section(c):
    r, h = c.r, c.h
    if r.statewide:
        # Statewide fill is navy, which fills controls only: the panel is the halo hue's mist, edged by the spectrum.
        c.img.paste(c.b.ref("{spectrum.hanging-lake.mist}") + (255,), (0, 0, 744, h))
        c.gradient((744, 0, 768, h), c.b.glows, vertical=True)
    else:
        c.img.paste(r.fill + (255,), (0, 0, 768, h))
    c.crest((184, 340, 584, 740))
    c.slot("number", (860, 300, 1800, 380), "atkinson-bold", 44, 1, r.ink, sample="Part {n}")
    c.slot("title", (860, 390, 1800, 780), "atkinson-bold", 88, 3, sample="Section title")


def slide_content(c):
    r, w, h = c.r, c.w, c.h
    c.band((0, 0, w, 14))
    c.slot("title", (120, 80, 1800, 220), "atkinson-bold", 64, 2, sample="Slide title")
    c.slot("body", (120, 260, 1800, 930), "atkinson", 40, 12, sample="Body text, navy on white.")
    c.crest((96, 984, 168, 1056))
    line = "Colorado Startups" if r.statewide else f"Colorado Startups · {r.name}"
    c.text((184, 1020), line, "atkinson", 26, c.b.text_dim, anchor="lm")
    c.slot("page", (1640, 995, 1824, 1045), "atkinson", 26, 1, c.b.text_dim, "left", "middle", sample="{n}")


def slide_closing(c):
    r, w, h = c.r, c.w, c.h
    c.halo(960, 400, 460)
    c.crest((710, 140, 1210, 640))
    c.lockup(960, 690, 60, align="center")
    c.text((960, 900), r.site, "atkinson-bold", 48, r.ink, anchor="mm")
    c.band((0, 990, w, h))
    if r.joint:
        c.footer_line((0, 990, w, h), 34)


def name_badge(c):
    r, w, h = c.r, c.w, c.h
    c.band((0, 0, w, 300))
    c.crest((50, 50, 270, 270))
    c.lockup(300, 92, 50)
    c.slot("name", (60, 360, 1140, 600), "atkinson-bold", 110, 2, valign="middle", sample="{Name}")
    c.slot("detail", (60, 620, 1140, 760), "atkinson", 54, 2, r.ink, sample="{Company} · {Role}")
    c.footer_line((40, 800, w - 40, 880), 32)


def member_badge(c):
    """A round badge: a ring of light (the seven glows around statewide, the region's glow in a region), a white
    disc, the crest and "Startuper", the name the community calls itself (data/architecture.yaml startupers)."""
    from PIL import Image
    r, b = c.r, c.b
    size = c.w
    ring = Image.new("RGB", (size, size), r.fill if not r.statewide else b.white)
    if r.statewide:
        cols = b.glows + [b.glows[0]]
        data, half = [], size / 2
        for y in range(size):
            for x in range(size):
                t = ((math.atan2(y - half, x - half) + math.pi / 2) / (2 * math.pi)) % 1.0 * (len(cols) - 1)
                i = int(t)
                k = t - i
                a, z = cols[i], cols[min(i + 1, len(cols) - 1)]
                data.append(tuple(round(a[j] + (z[j] - a[j]) * k) for j in range(3)))
        ring.putdata(data)
    m, _ = c.mask((0, 0, size, size), ellipse=True)
    layer = ring.convert("RGBA")
    layer.putalpha(m)
    c.img.alpha_composite(layer)
    inset = round(size * 0.078)
    c.fill((inset, inset, size - inset, size - inset), b.white, ellipse=True)
    c.crest((250, 120, 650, 520))
    c.text((450, 590), "Startuper", "aileron", 92, anchor="mm")
    c.text((450, 690), r.name, "atkinson-bold", 40, r.ink, anchor="mm")
    c.slot("since", (300, 730, 600, 790), "atkinson", 32, 1, b.text_dim, "center", "middle", sample="Since {year}")


def swag_sheet(c):
    """Print specs for merch (plan section 6, "Merch and print"): the chest print on the three garment colors, crest
    stickers with a white die-cut edge, and the inks, read from research/color/state.yaml."""
    from PIL import Image, ImageFilter
    b, kit = c.b, c.b.kit["print"]
    c.text((100, 70), "Swag print sheet", "aileron", 64)
    c.text((100, 160), kit["lead"], "atkinson", 30, b.text_dim)
    x = 100
    for g in kit["garments"]:
        color = b.ref(g["color"])
        box = (x, 240, x + 560, 860)
        c.shadow(box, 36)
        c.fill(box, color, 36)
        if color == b.white:
            c.fill((box[0], box[1], box[2], box[3]), b.rule, 36, alpha=255)
            c.fill((box[0] + 3, box[1] + 3, box[2] - 3, box[3] - 3), b.white, 33)
        c.crest((x + 170, 330, x + 390, 550), b.regions["statewide"])
        c.lockup(x + 280, 600, 44, align="center", region=b.regions["statewide"])
        c.text((x, 890), g["name"], "atkinson-bold", 34)
        c.text((x, 935), g["note"], "atkinson", 26, b.text_dim)
        x += 620
    # Stickers: each crest with a white die-cut edge and a navy shadow, on a mist panel so the edge shows.
    c.fill((1960, 240, 2300, 1000), b.ref("{spectrum.bluebird.mist}"), 36)
    c.text((1990, 270), "Stickers", "atkinson-bold", 30)
    # Two columns of 120 px stickers; an odd last one sits centered. Each crest sits in an 8 px clear margin, so the
    # die-cut edge rounds the wing tips instead of stopping at the image's border.
    pad = 8
    for i, rid in enumerate(REGIONS):
        reg = b.regions[rid]
        src = cutout(reg.crest)
        k = 120 / src.width
        crest = src.convert("RGBa").resize((120, round(src.height * k)), Image.LANCZOS).convert("RGBA")
        small = Image.new("RGBA", (crest.width + 2 * pad, crest.height + 2 * pad), (255, 255, 255, 0))
        small.paste(crest, (pad, pad))
        edge = small.getchannel("A").point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(13))
        edge = edge.filter(ImageFilter.GaussianBlur(1))
        white = Image.new("RGBA", small.size, b.white + (255,))
        white.putalpha(edge)
        sh = Image.new("RGBA", small.size, b.navy + (255,))
        sh.putalpha(edge.filter(ImageFilter.GaussianBlur(5)).point(lambda v: v * 32 // 255))
        last_alone = i == len(REGIONS) - 1 and i % 2 == 0
        at = (2062 if last_alone else 1987 + (i % 2) * 150, 312 + (i // 2) * 165)
        c.img.alpha_composite(sh, (at[0], at[1] + 5))
        c.img.alpha_composite(white, at)
        c.img.alpha_composite(finish(b, small), at)
        c.crests.append({"box": [at[0] + pad, at[1] + pad, at[0] + pad + crest.width, at[1] + pad + crest.height],
                         "slot": f"crest_slot.{rid}",
                         "source": "dist/" + os.path.relpath(reg.crest, DIST).replace(os.sep, "/")})
        c.sources.append(reg.crest)
    # The inks, from the State's published values.
    state = {p["name"]: p for p in b.state["primary"]}
    rows = [("Ink", "Pantone", "CMYK", "Hex", "Use")]
    for ink in kit["inks"]:
        p = state[ink["state"]]
        rows.append((ink["name"], p["pms"].replace("C", " C"), " ".join(map(str, p["cmyk"])), p["hex"], ink["use"]))
    cols = (100, 560, 820, 1120, 1330)
    y = 1060
    for i, row in enumerate(rows):
        for xx, cell in zip(cols, row):
            c.text((xx, y), cell, "atkinson-bold" if i == 0 else "atkinson", 30 if i else 28, b.navy if i else b.text_dim)
        y += 56
        if i == 0:
            c.fill((100, y - 12, 2300, y - 10), b.rule)
    y += 20
    for rule in kit["rules"]:
        c.fill((100, y + 10, 112, y + 22), b.navy, ellipse=True)
        c.text((130, y), rule, "atkinson", 30)
        y += 50


def qr_image(b, text, module=20, fit_px=None):
    """A QR code in the brand style: navy modules on white with the standard's four-module quiet zone. fit_px picks
    the largest whole module that fits, so every module stays square and sharp."""
    from PIL import Image, ImageDraw
    m = qr.matrix(text)
    n = len(m)
    if fit_px:
        module = fit_px // (n + 8)
    img = Image.new("RGB", ((n + 8) * module,) * 2, b.white)
    d = ImageDraw.Draw(img)
    for y, row in enumerate(m):
        for x, dark in enumerate(row):
            if dark:
                d.rectangle(((x + 4) * module, (y + 4) * module, (x + 5) * module - 1, (y + 5) * module - 1), fill=b.navy)
    return img


def qr_style(c):
    """The QR style sheet: all 8 sites on a white tile with each region's keyline, in two centered rows."""
    b, kit = c.b, c.b.kit["qr"]
    c.text((100, 48), "QR codes", "aileron", 54)
    y = 118
    for rule in kit["rules"]:
        c.text((100, y), rule, "atkinson", 26)
        y += 36
    rows = (b.sites[:4], b.sites[4:])
    for row_i, row in enumerate(rows):
        for i, rid in enumerate(row):
            x = 220 + i * 350
            ty = 290 if row_i == 0 else 620
            reg = b.regions[rid]
            code = qr_image(b, "https://" + reg.site, fit_px=186)
            tile = (x, ty, x + 210, ty + 210)
            c.shadow(tile, 20)
            if reg.statewide:
                c.fill(tile, b.navy, 20)  # a navy keyline: navy fills controls and keylines only
            else:
                c.fill(tile, reg.fill, 20)
            c.fill((tile[0] + 8, tile[1] + 8, tile[2] - 8, tile[3] - 8), b.white, 14)
            c.img.paste(code, (x + 105 - code.width // 2, ty + 105 - code.height // 2))
            c.text((x + 105, ty + 224), reg.site, "atkinson-bold", 24, anchor="ma")
            c.text((x + 105, ty + 254), reg.name if not reg.statewide else "Statewide", "atkinson", 20, b.text_dim, anchor="ma")


# Template id: (size, print ppi or None, layout, the regions it comes in). The statewide title and closing slides are
# the channel kit's (slides() above), so this kit makes those two for the regions only.
EVERY, STATE, PLACES = REGIONS, REGIONS[:1], REGIONS[1:]
TEMPLATES = {
    "social-square": ((1080, 1080), None, social_square, EVERY),
    "social-landscape": ((1200, 630), None, social_landscape, EVERY),
    "social-story": ((1080, 1920), None, social_story, EVERY),
    "event-cover": ((1600, 800), None, event_cover, EVERY),
    "event-poster": ((1800, 2400), 100, event_poster, EVERY),
    "event-signage": ((2700, 1800), 75, event_signage, EVERY),
    "event-table-card": ((1800, 1200), 300, event_table_card, EVERY),
    "slide-title": ((1920, 1080), None, slide_title, PLACES),
    "slide-section": ((1920, 1080), None, slide_section, EVERY),
    "slide-content": ((1920, 1080), None, slide_content, EVERY),
    "slide-closing": ((1920, 1080), None, slide_closing, PLACES),
    "name-badge": ((1200, 900), 300, name_badge, EVERY),
    "member-badge": ((900, 900), 300, member_badge, EVERY),
    "swag-sheet": ((2400, 1600), None, swag_sheet, STATE),
    "qr-style": ((1700, 1000), None, qr_style, STATE),
}


def file_name(tid, rid, size):
    return f"{tid}{'' if rid == 'statewide' else '-' + rid}-{size[0]}x{size[1]}.png"


def render(brand, tid, rid):
    size, ppi, layout, _ = TEMPLATES[tid]
    reg = brand.regions[rid]
    ground = brand.white if tid in ("slide-content", "swag-sheet", "qr-style", "member-badge") else None
    c = Canvas(brand, reg, tid, size, ppi, ground)
    if tid == "member-badge":
        c.img.putalpha(0)
    layout(c)
    return c


# ---- The channel kit: Paul's calls, run exactly as main has them (decisions 96, 100 and 101) ----
# From xmp_of() to slides(), this is main's code line for line. Change it only by Paul's call; decision 102 builds the
# rest of the kit around it.

def xmp_of(path):
    """The XMP packet already in a shipped image, so a composite keeps its AI-made label and credit."""
    raw = path.read_bytes()
    m = re.search(rb"<x:xmpmeta.*?</x:xmpmeta>", raw, re.S)
    return m.group(0) if m else None


def save_png(img, name, xmp=None):
    from PIL.PngImagePlugin import PngInfo
    graded = NAVY_CURVE.image(img.convert("RGB"))
    info = PngInfo()
    if xmp:
        info.add_itxt("XML:com.adobe.xmp", xmp.decode())
    graded.save(OUT / name, "PNG", optimize=True, pnginfo=info)
    print(name, graded.size, (OUT / name).stat().st_size // 1024, "KB")


def resize_rgba(img, size):
    """Resize an RGBA layer with premultiplied alpha so transparent edges never fringe dark or white."""
    return img.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")


def name(img, x, y, size, ink=BLUE, shadow=False):
    """The wordmark in the cards' proportions: a red rule 1.58 x the font size wide, then the name."""
    font = ImageFont.truetype(str(FONT), size)
    rule_h, gap = max(2, round(size * 0.08)), round(size * 0.27)
    if shadow:
        s = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(s).text((x, y + rule_h + gap + 3), "Colorado Startups", font=font, fill=BLUE + (200,))
        img.alpha_composite(s.filter(ImageFilter.GaussianBlur(max(2, size // 12))))
    d = ImageDraw.Draw(img)
    d.rectangle((x, y, x + round(size * 1.58), y + rule_h), fill=RED + (255,))
    d.text((x, y + rule_h + gap - font.getbbox("C")[1]), "Colorado Startups", font=font, fill=ink + (255,))


def square():
    """512 square: 124% wing-bleed crest optically raised on white (Option B, safe for Slack, LinkedIn, GitHub)."""
    src = DIST / "logo" / "emblem-1024.png"
    raw = Image.open(src).convert("RGBA")
    bbox = raw.getchannel("A").point(lambda p: 255 if p > 24 else 0).getbbox()
    trim = raw.crop(bbox) if bbox else raw
    w = round(512 * 1.24)
    h = round(w * trim.height / trim.width)
    em = resize_rgba(trim, (w, h))
    layer = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    layer.paste(em, ((512 - w) // 2, (512 - h) // 2 - round(512 * 0.015)))
    ground = Image.new("RGBA", (512, 512), WHITE + (255,))
    ground.alpha_composite(layer)
    save_png(ground, "square-512.png", xmp_of(src))


def fade_art_right(art_rgb, canvas_size, x_start, solid_start, fade_end, y_offset=0):
    """Composite a right-side art strip onto white, keeping 0..solid_start pure white and fading smoothly to fade_end."""
    canvas = Image.new("RGBA", canvas_size, WHITE + (255,))
    art_rgba = art_rgb.convert("RGBA")
    strip_w, strip_h = art_rgba.size
    mask = Image.new("L", (strip_w, 1), 255)
    hold = max(0, solid_start - x_start)
    span = max(1, fade_end - max(x_start, solid_start))
    px = mask.load()
    for i in range(strip_w):
        t = max(0.0, min(1.0, (i - hold) / span))
        px[i, 0] = round((t * t * (3 - 2 * t)) * 255)
    art_rgba.putalpha(mask.resize((strip_w, strip_h), Image.NEAREST))
    canvas.alpha_composite(art_rgba, (x_start, y_offset))
    return canvas


def linkedin_cover():
    """1128 x 191: full-bleed Solarpunk Frontier Flatirons banner with full-color crest and Aileron wordmark (LinkedIn Page)."""
    src = LINKEDIN_ART
    art = Image.open(src).convert("RGBA")
    strip_h = round(art.width * 191 / 1128)
    top = 198
    img = art.crop((0, top, art.width, top + strip_h)).resize((1128, 191), Image.LANCZOS)
    crest_src = Image.open(DIST / "logo" / "emblem-1024.png").convert("RGBA")
    bbox = crest_src.getchannel("A").point(lambda p: 255 if p > 12 else 0).getbbox()
    crest_trim = crest_src.crop(bbox) if bbox else crest_src
    crest_h = 98
    crest_w = round(crest_trim.width * crest_h / crest_trim.height)
    crest = resize_rgba(crest_trim, (crest_w, crest_h))
    crest_x = 164
    img.alpha_composite(crest, (crest_x, (191 - crest_h) // 2))
    name(img, crest_x + crest_w + 16, 58, 40, ink=BLUE, shadow=False)
    save_png(img, "linkedin-cover-1128x191.png", xmp_of(src))


def slides():
    """1920 x 1080 light-only backgrounds for a deck: white ground, Solarpunk Frontier right fade, mark and wordmark."""
    src = COVER_ART
    raw = Image.open(src).convert("RGB")
    left = (raw.width - 1365) // 2
    art = raw.crop((left, 0, left + 1365, raw.height)).resize((1920, 1080), Image.LANCZOS)
    font = ImageFont.truetype(str(FONT), 40)
    icon_src = Image.open(DIST / "logo" / "icon-512.png").convert("RGBA")
    for kind in ("title", "closing"):
        img = fade_art_right(art, (1920, 1080), x_start=0, solid_start=760, fade_end=1080)
        d = ImageDraw.Draw(img)
        # Top Prism accent bar (Red Rocks ink, Aspen Gold glow, State Blue).
        d.rectangle((0, 0, 220, 10), fill=RED + (255,))
        d.rectangle((220, 0, 380, 10), fill=YELLOW + (255,))
        d.rectangle((380, 0, 1920, 10), fill=BLUE + (255,))
        if kind == "title":
            img.alpha_composite(resize_rgba(icon_src, (88, 88)), (112, 884))
            name(img, 220, 890, 52, ink=BLUE, shadow=False)
        else:
            img.alpha_composite(resize_rgba(icon_src, (108, 108)), (112, 420))
            name(img, 240, 416, 86, ink=BLUE, shadow=False)
            ImageDraw.Draw(img).text((240, 578), "coloradostartups.org", font=font, fill=LINK + (255,))
        save_png(img, f"slide-{kind}-1920x1080.png", xmp_of(src))


CHANNEL_KIT = ("square-512.png", "linkedin-cover-1128x191.png", "slide-title-1920x1080.png",
               "slide-closing-1920x1080.png")
_KIT = {}


def channel_kit(file):
    """One channel-kit file as (image, XMP text). square(), linkedin_cover() and slides() run unchanged, once, into a
    scratch folder, so --check writes nothing; run() then diffs and writes these files like every other.

    Their text is shaped with the BASIC layout, as font() shapes ours. A hosted runner's Pillow has raqm and the Mac's
    has not; raqm moved 0.2% to 0.8% of the cover's and slides' pixels (cloud run 47866166265). BASIC is what the Mac
    uses anyway, so the files stay main's, pixel for pixel."""
    global OUT
    if not _KIT:
        import contextlib
        keep, truetype = OUT, ImageFont.truetype
        with tempfile.TemporaryDirectory() as tmp:
            OUT = pathlib.Path(tmp)
            ImageFont.truetype = lambda *a, **k: truetype(*a, **{"layout_engine": ImageFont.Layout.BASIC, **k})
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    square(); linkedin_cover(); slides()  # noqa: E702
                for n in CHANNEL_KIT:
                    with Image.open(OUT / n) as im:
                        im.load()
                        _KIT[n] = (im.copy(), im.info.get("XML:com.adobe.xmp"))
            finally:
                OUT, ImageFont.truetype = keep, truetype
    return _KIT[file]


# ---- The email signature: light only, every text and link with its own color ----

def email_signature(brand):
    """A page that previews the signature and holds the table to paste. The table carries inline colors, since a mail
    client drops the page's head; the head makes the preview light only (decision 102, the rendered audit's rules)."""
    ink, white, link = (hexof(x) for x in (brand.navy, brand.white, brand.link))
    font_stack = "'Atkinson Hyperlegible','Trebuchet MS',Arial,sans-serif"
    tap = "rgba(0, 25, 112, 0.14)"  # navy at 14%: the tap highlight, never the browser's black
    a_style = f"color:{link};text-decoration:underline;-webkit-tap-highlight-color:{tap};outline-color:{ink}"
    return f"""<!doctype html>
<html lang="en" style="color-scheme:only light;background:{white};color:{ink}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="only light">
<meta name="supported-color-schemes" content="only light">
<title>Colorado Startups email signature</title>
<!-- Colorado Startups email signature (templates/build.py, decision 102). Replace NAME and ROLE, then copy the table
     into the mail client's signature box. Light only: every text and link carries its own color. -->
<style>
  :root {{ color-scheme: only light; supported-color-schemes: only light; color: {ink}; background: {white}; }}
  * {{ -webkit-tap-highlight-color: {tap}; }}
  body {{ margin: 0; padding: 16px; background: {white}; color: {ink}; }}
  a {{ color: {link}; text-decoration: underline; }}
  a:focus, a:focus-visible {{ outline: 2px solid {ink}; outline-offset: 2px; }}
</style>
</head>
<body style="margin:0;padding:16px;background:{white};color:{ink}">
<table role="presentation" cellpadding="0" cellspacing="0" style="font-family:{font_stack};font-size:14px;line-height:1.4;color:{ink};background:{white};max-width:600px">
  <tr><td style="padding:0 0 6px;color:{ink}"><strong style="color:{ink}">NAME</strong><br><span style="color:{ink}">ROLE, Colorado Startups</span></td></tr>
  <tr><td style="padding:6px 0;color:{ink}"><img src="{GUIDE}dist/logo/wordmark-blue.png" alt="Colorado Startups" width="200" style="display:block;border:0;color:{ink}"></td></tr>
  <tr><td style="padding:4px 0 0;color:{ink}"><a href="https://coloradostartups.org" style="{a_style}">coloradostartups.org</a></td></tr>
</table>
</body>
</html>
"""


# ---- The newsletter: one HTML email, light only, inline styles, navy on white ----

def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def newsletter(brand):
    """The Startupers newsletter (data/voice.yaml tone.channels newsletter): the greeting, the opener, a Colorado win,
    a builder lesson and the month's events by region. Copy comes from data/voice.yaml's example posts; their
    {placeholders} stay as written. Light only: the color-scheme metas, CSS color-scheme and an explicit white."""
    b, kit = brand, brand.kit["newsletter"]
    posts = {p["id"]: p["text"] for p in b.voice["social"]["posts"]}
    ink, dim, white, rule, surface, link = (hexof(x) for x in (b.navy, b.text_dim, b.white, b.rule, b.surface, b.link))
    font_stack = "'Atkinson Hyperlegible','Trebuchet MS',Arial,sans-serif"
    stripe = "".join(f'<td style="height:6px;line-height:6px;font-size:0;background:{hexof(g)}" width="14%">&nbsp;</td>'
                     for g in b.glows)
    p_style = f"margin:0 0 16px;font-family:{font_stack};font-size:17px;line-height:1.5;color:{ink}"
    h_style = f"margin:28px 0 8px;font-family:{font_stack};font-size:21px;line-height:1.3;font-weight:bold;color:{ink}"
    a_style = f"color:{link};text-decoration:underline"

    def para(style, text, pad="          "):
        # The words on their own line: a lint reading a style attribute stops at the line's end (tools/check_ink.py).
        return f'<p style="{style}">\n{pad}  {text}\n{pad}</p>'
    def lead_off(text, prefix):
        # An example post that opens with the greeting or its section's name says it once, in the heading.
        if text.lower().startswith(prefix.lower()):
            text = text[len(prefix):].lstrip(" ,:")
            text = text[:1].upper() + text[1:]
        return text
    sections = []
    for sec in kit["sections"]:
        body, heading, post = esc(lead_off(posts[sec["post"]], sec["heading"])), esc(sec["heading"]), sec["post"]
        sections.append(f'<h2 style="{h_style}">{heading}</h2>\n'
                        f"          <!-- Replace with this issue's {heading.lower()}. Example from data/voice.yaml social.posts {post}. -->\n"
                        f"          {para(p_style, body)}")
    rows = []
    for rid in REGIONS[1:]:
        reg = b.regions[rid]
        rows.append(
            f'<tr><td style="padding:10px 0;border-top:1px solid {rule}">'
            f'<span style="display:inline-block;padding:4px 10px;border-radius:12px;background:{hexof(reg.fill)};'
            f'color:{ink};font-family:{font_stack};font-size:14px;font-weight:bold">{esc(reg.name)}</span>'
            + para(f"margin:8px 0 0;font-family:{font_stack};font-size:16px;line-height:1.5;color:{ink}",
                   f'{{event title}}, {{date}} at {{venue}}. <a href="{{event link}}" style="{a_style}">Save a seat</a>',
                   "              ") + "</td></tr>")
    events = "\n              ".join(rows)
    body_sections = "\n          ".join(sections)
    short = esc(next(x["text"] for x in b.voice["boilerplates"]["items"] if x["id"] == "short"))
    greeting = esc(b.voice["greeting"]["text"])
    closing = esc(b.voice["closing"]["text"])
    descriptor = esc(b.arch["lockups"]["startupers"]["descriptor"])
    opener_id, opener = kit["opener"], esc(lead_off(posts[kit["opener"]], b.voice["greeting"]["text"].rstrip(",")))
    events_lead = esc(posts[kit["events"]])
    sender = para(p_style + ";margin-top:28px", "{sender name}")
    crest = f"{GUIDE}dist/templates/newsletter-crest-192.png"
    return f"""<!doctype html>
<html lang="en" style="color-scheme:only light;background:{white};color:{ink}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="only light">
<meta name="supported-color-schemes" content="only light">
<title>Startupers: {{month}} {{year}}</title>
<!-- The Startupers newsletter template (templates/build.py, decision 102). Light only: no dark-mode styles. Replace
     every {{placeholder}}; images load from the brand guide's site. -->
<style>
  :root {{ color-scheme: only light; supported-color-schemes: only light; color: {ink}; background: {white}; }}
  * {{ -webkit-tap-highlight-color: rgba(0, 25, 112, 0.14); }}
  body {{ margin: 0; padding: 0; background: {white}; color: {ink}; }}
  a {{ color: {link}; text-decoration: underline; }}
  a:focus, a:focus-visible {{ outline: 2px solid {ink}; outline-offset: 2px; }}
</style>
</head>
<body style="margin:0;padding:0;background:{white};color:{ink}">
<div style="display:none;max-height:0;overflow:hidden;color:{white};font-size:1px;line-height:1px">{{preheader: the line an inbox shows after the subject}}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{white}">
  <tr>
    <td align="center" style="padding:0 12px">
      <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;background:{white}">
        <tr><td><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>{stripe}</tr></table></td></tr>
        <tr>
          <td style="padding:24px 0 8px">
            <table role="presentation" cellpadding="0" cellspacing="0"><tr>
              <td style="padding:0 16px 0 0"><img src="{crest}" width="96" height="96" alt="The Colorado Startups crest" style="display:block;border:0"></td>
              <td>
                <p style="margin:0;font-family:Aileron,{font_stack};font-size:34px;line-height:1.1;color:{ink}">Startupers</p>
                <p style="margin:4px 0 0;font-family:{font_stack};font-size:16px;line-height:1.3;color:{dim}">{descriptor}</p>
              </td>
            </tr></table>
          </td>
        </tr>
        <tr>
          <td style="padding:16px 0 0">
          {para(p_style, greeting)}
          <!-- Replace with this issue's opener. Example from data/voice.yaml social.posts {opener_id}. -->
          {para(p_style, opener)}
          {body_sections}
          <h2 style="{h_style}">Events this month</h2>
          {para(p_style, events_lead)}
          <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{surface};border-radius:12px">
            <tr><td style="padding:6px 18px 12px">
            <table role="presentation" width="100%" cellpadding="0" cellspacing="0">
              {events}
            </table>
            </td></tr>
          </table>
          <!-- Big moments only (data/voice.yaml closing): <p style="{p_style}">{closing}</p> -->
          {sender}
          </td>
        </tr>
        <tr><td style="padding:24px 0 0"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>{stripe}</tr></table></td></tr>
        <tr>
          <td style="padding:16px 0 32px;font-family:{font_stack};font-size:14px;line-height:1.5;color:{dim}">
            <p style="margin:0 0 8px">{short}</p>
            <p style="margin:0 0 8px">You get this email because you joined Colorado Startups. <a href="{{unsubscribe link}}" style="{a_style}">Unsubscribe</a> · <a href="{{web version link}}" style="{a_style}">Read it on the web</a></p>
            <p style="margin:0">{{mailing address}}</p>
          </td>
        </tr>
      </table>
    </td>
  </tr>
</table>
</body>
</html>
"""


# ---- Every output, written or checked ----

def outputs(brand):
    """(file name, kind, payload builder). PNG builders return (image, xmp, ppi, record); text builders return str."""
    from PIL import Image
    items = [(n, "png", lambda n=n: channel_kit(n) + (None, None)) for n in CHANNEL_KIT]
    for tid, (size, ppi, _, regions) in TEMPLATES.items():
        for rid in regions:
            def build(tid=tid, rid=rid, ppi=ppi):
                c = render(brand, tid, rid)
                img = c.img if tid == "member-badge" else c.img.convert("RGB")
                rec = {"template": tid, "region": rid, "size": [c.w, c.h], **({"ppi": c.ppi} if c.ppi else {}),
                       "crest": c.crests, "art": c.arts, "slots": c.slots}
                return img, xmp_merge(list(dict.fromkeys(c.sources))), ppi, rec
            items.append((file_name(tid, rid, size), "png", build))
    for rid in brand.sites:
        site = brand.regions[rid].site
        items.append((f"qr-{site}.png", "png", lambda site=site: (qr_image(brand, "https://" + site), None, None,
                                                                   {"template": "qr", "text": "https://" + site})))

    def crest_192():
        src = brand.regions["statewide"].crest
        img = cutout(src).convert("RGBa").resize((192, 192), Image.LANCZOS).convert("RGBA")
        return finish(brand, img, min_alpha=1), xmp_text(src), None, {"template": "newsletter", "crest": [{"box": [0, 0, 192, 192],
                       "slot": "crest_slot.statewide", "source": "dist/" + os.path.relpath(src, DIST).replace(os.sep, "/")}]}
    items.append(("newsletter-crest-192.png", "png", crest_192))
    items.append(("newsletter.html", "text", lambda: newsletter(brand)))
    items.append(("email-signature.html", "text", lambda: email_signature(brand)))
    return items


def png_bytes(img, xmp, ppi):
    from PIL.PngImagePlugin import PngInfo
    info = PngInfo()
    if xmp:
        info.add_itxt("XML:com.adobe.xmp", xmp)
    buf = io.BytesIO()
    kw = {"dpi": (ppi, ppi)} if ppi else {}
    img.save(buf, "PNG", optimize=True, pnginfo=info, **kw)
    return buf.getvalue()


def same_png(path, img, xmp, ppi):
    """(same, detail): the file on disk decodes to these pixels, with this XMP and density. Bytes may differ: zlib
    builds do, and the pixels are what ships."""
    from PIL import Image, ImageChops
    if not os.path.exists(path):
        return False, "missing"
    with Image.open(path) as old:
        old.load()
        oxmp = old.info.get("XML:com.adobe.xmp")
        odpi = old.info.get("dpi")
        # Every test runs and reports, so a changed XMP or density never hides the pixels (issue #185).
        notes = []
        if (oxmp or None) != (xmp or None):
            notes.append("XMP differs")
        if ppi and (not odpi or round(odpi[0]) != ppi):
            notes.append(f"density {odpi} -> {ppi}")
        if old.mode != img.mode or old.size != img.size:
            return False, "; ".join(notes + [f"mode or size {old.mode} {old.size} -> {img.mode} {img.size}"])
        if old.tobytes() == img.tobytes():
            return not notes, "; ".join(notes + ["pixels same"]) if notes else "same"
        diff = ImageChops.difference(old.convert("RGBA"), img.convert("RGBA"))
        hist = diff.convert("L").histogram()
        moved = sum(hist[1:])
        far = sum(hist[DRIFT_LEVELS + 1:])
        worst = max(e[1] for e in diff.getextrema())
        drift_ok = far <= DRIFT_SHARE * img.width * img.height
        detail = "; ".join(notes + [f"{moved} px moved, {far} by more than {DRIFT_LEVELS} levels, worst {worst}"])
        return not notes and drift_ok, detail


def check_kit(brand, names):
    """templates/kit.yaml lists exactly the files this script makes, so the guide links every file and no ghost."""
    listed = [f.split("/", 1)[1] for row in brand.kit["templates"] for f in row["files"]]
    errors = [f"kit.yaml lists {n} twice" for n in sorted({n for n in listed if listed.count(n) > 1})]
    errors += [f"kit.yaml lists {n}, which build.py does not make" for n in sorted(set(listed) - set(names))]
    errors += [f"build.py makes {n}, which kit.yaml does not list" for n in sorted(set(names) - set(listed))]
    return errors


def run(check):
    brand = Brand()
    items = outputs(brand)
    names = [n for n, _, _ in items] + ["slots.json"]
    errors = check_kit(brand, names)
    records, changed = {}, []
    os.makedirs(OUT, exist_ok=True)
    for name, kind, build in items:
        path = os.path.join(OUT, name)
        if kind == "text":
            text = build()
            old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
            if old == text:
                print(f"{name}: same")
            elif check:
                changed.append(f"{name}: differs" if old is not None else f"{name}: missing")
            else:
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(text)
                print(f"{name}: written, {len(text)} bytes")
            continue
        img, xmp, ppi, rec = build()
        if rec:
            records[name] = rec
        same, detail = same_png(path, img, xmp, ppi)
        if same and (check or detail == "same"):  # the drift margin is for --check only; a build writes any change
            print(f"{name}: {detail}")
        elif check:
            changed.append(f"{name}: {detail}")
        else:
            data = png_bytes(img, xmp, ppi)
            with open(path, "wb") as fh:
                fh.write(data)
            print(f"{name}: written, {img.size[0]} x {img.size[1]}, {len(data) // 1024} KB ({detail})")
    slots = json.dumps({"$comment": "Generated by templates/build.py. Each file's text slots, crest slot and art, in "
                        "pixels at the file's size; fill a slot with build.py fill or in any layout tool. A crest slot "
                        "names its source; U22's crests drop in by that file and a rebuild.",
                        "files": records}, indent=1, sort_keys=True, ensure_ascii=False) + "\n"
    spath = os.path.join(OUT, "slots.json")
    old = open(spath, encoding="utf-8").read() if os.path.exists(spath) else None
    if old != slots:
        if check:
            changed.append("slots.json: differs" if old else "slots.json: missing")
        else:
            with open(spath, "w", encoding="utf-8") as fh:
                fh.write(slots)
            print("slots.json: written")
    on_disk = {n for n in os.listdir(OUT) if not n.startswith(".")}
    extra = sorted(on_disk - set(names))
    errors += [f"{n}: in dist/templates/ but not made by build.py" for n in extra]
    for e in errors + changed:
        print("FAIL" if check else "NOTE", e)
    if check:
        print(f"templates/build.py --check: {len(names)} files built, {len(changed) + len(errors)} differ")
        return 1 if changed or errors else 0
    return 1 if errors else 0


# ---- The command line ----

def fill_cmd(args):
    tid, rid, sets, out = args[0], "statewide", {}, None
    rest = args[1:]
    while rest:
        a = rest.pop(0)
        if a == "--region" and rest:
            rid = rest.pop(0)
        elif a == "--set" and rest and "=" in rest[0]:
            k, v = rest.pop(0).split("=", 1)
            sets[k] = v
        elif a == "--out" and rest:
            out = rest.pop(0)
        else:
            return usage()
    if tid not in TEMPLATES or rid not in TEMPLATES[tid][3] or not out:
        return usage()
    brand = Brand()
    c = render(brand, tid, rid)
    for name, slot in c.slots.items():
        if "family" not in slot:  # the joint line and image slots take no text
            continue
        text = sets.get(name, slot.get("sample", ""))
        if text:
            c.draw_slot(name, text)
    img = c.img if tid == "member-badge" else c.img.convert("RGB")
    with open(out, "wb") as fh:
        fh.write(png_bytes(img, xmp_merge(list(dict.fromkeys(c.sources))), c.ppi))
    print(f"{out}: {tid} in {rid}, text slots {', '.join(n for n, v in c.slots.items() if 'family' in v)}")
    return 0


def cutout_cmd(args):
    if len(args) != 3 or args[0] not in REGIONS or args[1] != "--out":
        return usage()
    brand = Brand()
    src = brand.regions[args[0]].crest
    img = finish(brand, cutout(src), min_alpha=1)
    with open(args[2], "wb") as fh:
        fh.write(png_bytes(img, xmp_text(src), 300))
    print(f"{args[2]}: {os.path.relpath(src, ROOT)} cut from its ground, {img.size[0]} x {img.size[1]}")
    return 0


def self_test():
    """Known-bad and known-clean samples for the parts --check cannot see: the clamp, the cutout, fitting, XMP."""
    from PIL import Image
    brand = Brand()
    errors = []
    navy = brand.navy
    # The clamp: black and a near-navy violet move to navy; navy, white and a glow stay.
    img = Image.new("RGB", (5, 1))
    img.putdata([(0, 0, 0), (6, 0, 126), navy, (255, 255, 255), (255, 209, 0)])
    got = pixels(finish(brand, img))
    if got != [navy, navy, navy, (255, 255, 255), (255, 209, 0)]:
        errors.append(f"clamp: {got}")
    # The luma bound behind the clamp's fast path: no under-floor color has Rec. 601 luma of 48 or more.
    worst = 0
    for r in range(0, 256, 3):
        for g in range(0, 120, 3):
            for b in range(0, 256, 3):
                if under(brand, (r, g, b)):
                    worst = max(worst, (r * 299 + g * 587 + b * 114) // 1000)
    if worst >= 48:
        errors.append(f"luma bound: an under-floor color has luma {worst}")
    # The cutout: a gold disc on a deep ground keeps the disc and clears the corners; on white too.
    for ground in ((1, 4, 35), (255, 255, 255)):
        src = Image.new("RGB", (128, 128), ground)
        from PIL import ImageDraw
        ImageDraw.Draw(src).ellipse((32, 32, 96, 96), fill=(230, 180, 40))
        path = os.path.join(tempfile.mkdtemp(), "c.png")
        src.save(path)
        cut = cutout(path)
        if cut.getpixel((2, 2))[3] != 0 or cut.getpixel((64, 64)) != (230, 180, 40, 255):
            errors.append(f"cutout on {ground}: corner {cut.getpixel((2, 2))}, center {cut.getpixel((64, 64))}")
    # Fitting: a long title shrinks to its lines; a short one keeps its size.
    slot = {"box": [0, 0, 400, 100], "family": "atkinson-bold", "size": 60, "lines": 2}
    f, lines, _ = fit("A title much too long to sit on two lines at sixty pixels wide", slot)
    if len(lines) > 2 or f.size >= 60:
        errors.append(f"fit long: {f.size} px, {len(lines)} lines")
    f, lines, _ = fit("Short", slot)
    if f.size != 60 or lines != ["Short"]:
        errors.append(f"fit short: {f.size} px, {lines}")
    # XMP: two AI sources keep the label and both credits.
    paths = [brand.regions["photon-mountain"].crest, brand.regions["photon-mountain"].art]
    x = xmp_merge(paths) or ""
    if "TrainedAlgorithmicMedia" not in x or x.count("dist/") < 2:
        errors.append("xmp merge lost the label or a source")
    # The joint line is the data's, word for word, on a region with a site (decision 76); one with no site has none.
    for rid in REGIONS[1:]:
        reg = brand.regions[rid]
        want = "Built jointly by Colorado Startups and Colorado Compute." if reg.own_site else None
        if reg.joint != want:
            errors.append(f"joint line for {rid}: {reg.joint!r}")
    # The diff compares pixels even when the XMP differs, and reports both (issue #185).
    path = os.path.join(tempfile.mkdtemp(), "d.png")
    with open(path, "wb") as fh:
        fh.write(png_bytes(Image.new("RGB", (40, 40), (255, 255, 255)), "<x:xmpmeta>old</x:xmpmeta>", None))
    for img, want_same, want_text in ((Image.new("RGB", (40, 40), navy), False, "1600 px moved"),
                                      (Image.new("RGB", (40, 40), (255, 255, 255)), False, "pixels same")):
        same, detail = same_png(path, img, "<x:xmpmeta>new</x:xmpmeta>", None)
        if same != want_same or "XMP differs" not in detail or want_text not in detail:
            errors.append(f"diff with a new XMP: {same}, {detail!r}")
    # The HTML is light only, and every link sets its own color and underline (the rendered audit's rules).
    for label, html in (("email-signature.html", email_signature(brand)), ("newsletter.html", newsletter(brand))):
        for want in ('<meta name="color-scheme" content="only light">', "color-scheme: only light;",
                     "-webkit-tap-highlight-color: rgba(0, 25, 112, 0.14)", "outline: 2px solid #001970"):
            if want not in html:
                errors.append(f"{label}: no {want!r}")
        for a in re.findall(r"<a [^>]*>", html):
            if "color:#" not in a or "text-decoration:underline" not in a:
                errors.append(f"{label}: a link without its own color and underline: {a[:60]}")
    for e in errors:
        print("templates self-test FAIL:", e)
    print("templates self-test:", "FAIL" if errors else "PASS")
    return 1 if errors else 0


def usage():
    print(__doc__.split("\n\n")[0].split("\n", 1)[1], file=sys.stderr)
    return 2


def main(argv):
    args = argv[1:]
    if args and args[0] in ("fill", "cutout", "--check", "--self-test") or not args:
        need()
    if not args:
        return run(check=False)
    if args == ["--check"]:
        return run(check=True)
    if args == ["--self-test"]:
        return self_test()
    if args[0] == "fill" and len(args) > 1:
        return fill_cmd(args[1:])
    if args[0] == "cutout":
        return cutout_cmd(args[1:])
    return usage()


if __name__ == "__main__":
    sys.exit(main(sys.argv))
