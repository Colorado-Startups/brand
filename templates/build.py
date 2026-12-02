#!/usr/bin/env python3
"""templates/build.py: the four application templates, composited from shipped files in seconds (decisions 49, 51, 96, 100).

  python3 templates/build.py    writes dist/templates/ (needs Pillow; no network, no model call)

Inputs are committed files only: art/render/solarpunk-cover-master.png (decision 101), art/render/linkedin-cover-master.png, dist/logo/ (decision 50, 88), dist/places/ (decisions 43 to 45, 100) and the CC0
Aileron in guide/public/fonts/. AI-made art keeps its IPTC label in the output's metadata (decisions 8 and 46), and
every output PNG is graded with tools/navy_point.py before writing (decision 82).
"""
import pathlib
import re
import sys

sys.dont_write_bytecode = True

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
OUT = DIST / "templates"
COVER_ART = ROOT / "art" / "render" / "solarpunk-cover-master.png"
LINKEDIN_ART = ROOT / "art" / "render" / "linkedin-cover-master.png"
FONT = ROOT / "guide" / "public" / "fonts" / "Aileron-Regular.otf"
BLUE, RED, YELLOW, WHITE = (0, 25, 112), (195, 0, 47), (255, 209, 0), (255, 255, 255)
MIST, LINK = (235, 245, 254), (5, 104, 164)
GUIDE = "https://colorado-startups.github.io/brand/"

sys.path.insert(0, str(ROOT / "tools"))
import check_ink  # noqa: E402
import navy_point  # noqa: E402

NAVY_CURVE = navy_point.NavyPoint(check_ink.read_navy(str(ROOT)))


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


def email_signature():
    """An HTML email signature in the plain register; the wordmark loads from the guide's site."""
    html = f"""<!-- Colorado Startups email signature. Replace NAME and ROLE; paste into the mail client's signature box. -->
<table cellpadding="0" cellspacing="0" style="font-family:'Atkinson Hyperlegible','Trebuchet MS',Arial,sans-serif;font-size:14px;line-height:1.4;color:#001970;max-width:600px">
  <tr><td style="padding:0 0 6px"><strong>NAME</strong><br>ROLE, Colorado Startups</td></tr>
  <tr><td style="padding:6px 0"><img src="{GUIDE}dist/logo/wordmark-blue.png" alt="Colorado Startups" width="200" style="display:block;border:0"></td></tr>
  <tr><td style="padding:4px 0 0"><a href="https://coloradostartups.org" style="color:#0568a4">coloradostartups.org</a></td></tr>
</table>
"""
    (OUT / "email-signature.html").write_text(html, encoding="utf-8")
    print("email-signature.html", len(html), "bytes")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    square(); linkedin_cover(); slides(); email_signature()
