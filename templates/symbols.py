#!/usr/bin/env python3
"""templates/symbols.py: the symbol kit, cut and composited from the shipped crests (unit U22, decision 90).

  python3 templates/symbols.py            write the kit into dist/
  python3 templates/symbols.py --check    rebuild in memory and diff with dist/: 0 same, 1 differs, 3 could not check

What it writes, and from what:

  dist/favicons/<region>/       favicon.ico (16, 32, 48) from the region's flat navy seal, as the master's is its flat
                                icon (decision 88; data/world.yaml crests.sizes: below 32 px, the flat seal);
                                icon-192.png and icon-512.png, the whole crest, transparent; apple-touch-icon.png (180) on
                                a white tile, as dist/logo/ has for the master. From dist/crests/
  dist/crests/towns/<town>-1024.png, -512.png
                                the region's crest with its town band: a ledge under the field in the region ink, the
                                town's real name in white Aileron (data/world.yaml crests.parts band; the five cities)
  dist/emoji/<id>.png           128 px crest emoji for Slack, cut to the shield, transparent, under 128 KB: the master
                                and seven regions
  dist/emoji/emoji.json         data/emoji.yaml with the pillar emoji of data/strategy.yaml; a finding when a listed
                                emoji is on its `never` list (black glyphs), is listed twice, or has no crest PNG
  dist/channels/<region>-avatar-512.png
                                the square avatar of templates/build.py square() (Paul's alpha.5 and alpha.6 rule) on
                                each region crest. The master's is dist/templates/square-512.png
  dist/channels/luma-cover-1400x400.png
                                the Luma calendar cover at Luma's 3.5:1, laid out like Paul's LinkedIn cover
  dist/channels/luma-sharing-1200x630.png
                                the Luma social sharing preview at 1.91:1: the statewide social-landscape template
                                (templates/build.py) with its title and detail slots filled, never the blank template
  dist/channels/channels.json   which file goes on which channel, with each channel's own size rule

Inputs are committed files only: dist/crests/, dist/logo/emblem-1024.png, art/render/linkedin-cover-master.png
(decision 101), dist/crests/<region>-seal-1024.png (the seals, art/render/fibo_cards.py symbols_export),
dist/tokens.json (the region ink), data/world.yaml (towns and the band rule), data/emoji.yaml,
data/strategy.yaml (the pillar emoji), Aileron (CC0). No model
call and no network: every picture is a FIBO 2.0 render or a decision 101 still, resized, cut or set with type
(decision 73's finishing steps). The navy point runs on every picture before it is written (decision 82); each PNG
keeps its source's XMP, so the AI-made label rides along (decisions 8 and 46). Needs Pillow, numpy and PyYAML, pinned
in tools/requirements.txt.
"""
import io
import json
import pathlib
import re
import sys

sys.dont_write_bytecode = True

try:
    from PIL import Image, ImageDraw, ImageFont
    from PIL.PngImagePlugin import PngInfo
    import numpy as np
    import yaml
except ImportError:  # main() reports it and exits 3
    Image = None

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT / "tools"))  # check_ink and navy_point; python3 -I leaves the folder off sys.path
import check_ink  # noqa: E402
import navy_point  # noqa: E402

FONT = ROOT / "guide" / "public" / "fonts" / "Aileron-Regular.otf"
EMBLEM = DIST / "logo" / "emblem-1024.png"
LUMA_ART = ROOT / "art" / "render" / "linkedin-cover-master.png"
WHITE, NAVY = (255, 255, 255), (0, 25, 112)
TILE_SHARE = 140 / 180  # the mark's width on a white tile: the apple-touch padding of 20 px in 180 (decision 50)
ICON_MARGIN = 0.04      # each side of a transparent icon, as dist/logo/ (decision 88)
EMOJI_PX, EMOJI_MARGIN, EMOJI_MAX = 128, 0.02, 128 * 1024  # Slack: square, under 128 KB, transparent (help 206870177)
LUMA_SIZE = (1400, 400)  # Luma draws a calendar cover at 3.5:1 (luma.com/coloradostartups: 1250 x 357, read 2026-12-07)
DRIFT_LEVELS, DRIFT_SHARE = 8, 0.001  # --check, as templates/build.py: a rasterizer may move a few pixels a few levels

CHANNELS = [  # each channel's own rule, read 2026-12-07; the files are filled in by channels()
    {"channel": "LinkedIn", "avatar": "templates/square-512.png", "banner": "templates/linkedin-cover-1128x191.png",
     "rule": "Logo 400 x 400 recommended, 268 x 268 minimum; cover 4200 x 700 recommended; PNG or JPEG, 3 MB at most",
     "source": "https://www.linkedin.com/help/linkedin/answer/a563309"},
    {"channel": "Slack", "avatar": "templates/square-512.png", "banner": None,
     "rule": "Workspace icon: cropped square on upload; no banner. Custom emoji: square, under 128 KB, transparent",
     "source": "https://slack.com/help/articles/204379773-Upload-a-Slack-icon"},
    {"channel": "Luma", "avatar": "templates/square-512.png", "banner": "channels/luma-cover-1400x400.png",
     "sharing": "channels/luma-sharing-1200x630.png",
     "rule": "Calendar cover drawn at 3.5:1 (1250 x 357 on the live calendar page); event covers are square, 800 x 800 or more",
     "source": "https://help.luma.com/p/event-cover-images"},
    {"channel": "GitHub", "avatar": "templates/square-512.png", "banner": None,
     "rule": "Organization picture about 500 x 500, under 1 MB and 3000 x 3000; no banner",
     "source": "https://docs.github.com/en/account-and-profile/reference/profile-reference"},
]

NAVY_CURVE = navy_point.NavyPoint(check_ink.read_navy(str(ROOT)))
FLAT_CURVE = navy_point.NavyPoint(check_ink.read_navy(str(ROOT)), flat=True)  # the clamp, for the flat seal


def load_yaml(rel):
    with open(ROOT / rel, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def xmp_of(path):
    """The XMP packet already in a shipped image, so a composite keeps its AI-made label and credit."""
    m = re.search(rb"<x:xmpmeta.*?</x:xmpmeta>", path.read_bytes(), re.S)
    return m.group(0).decode() if m else None


def rgba(path):
    with Image.open(path) as im:
        return im.convert("RGBA")


def resize(img, size):
    """Premultiplied resize, so a transparent edge never fringes white or dark."""
    return img.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")


def trim(img, threshold=12):
    box = img.getchannel("A").point(lambda v: 255 if v > threshold else 0).getbbox()
    return img.crop(box) if box else img


def square(mark, side, margin):
    """The mark, trimmed, centred in a transparent square with `margin` of the side on each side."""
    mark = trim(mark)
    k = side * (1 - 2 * margin) / max(mark.size)
    mark = resize(mark, (max(1, round(mark.width * k)), max(1, round(mark.height * k))))
    sq = Image.new("RGBA", (side, side), WHITE + (0,))
    sq.alpha_composite(mark, ((side - mark.width) // 2, (side - mark.height) // 2))
    return sq


def shield(crest):
    """A square cut around the crest's shield, the wings cut at the frame: at 16 to 48 px the field and the creature
    read, where the whole crest is a gold smudge. The shield is the columns the crest fills for more than 55% of its
    height; its rows are those it fills for more than 30% of the shield's width."""
    m = np.asarray(crest.getchannel("A")) > 24
    rows, cols = np.where(m.any(axis=1))[0], np.where(m.any(axis=0))[0]
    height = rows.max() - rows.min() + 1
    xs = np.where(m.sum(axis=0) > 0.55 * height)[0]
    sl, sr = xs.min(), xs.max() + 1
    ys = np.where(m[:, sl:sr].sum(axis=1) > 0.3 * (sr - sl))[0]
    st, sb = ys.min(), ys.max() + 1
    side = max(1.18 * (sr - sl), 1.04 * (sb - st))
    cx, cy = (sl + sr) / 2, (st + sb) / 2
    return crest.crop((round(cx - side / 2), round(cy - side / 2), round(cx + side / 2), round(cy + side / 2)))


def tile(mark, side):
    """The mark on a plain white square, TILE_SHARE of the side wide: iOS fills a transparent touch icon with black."""
    mark = trim(mark)
    k = TILE_SHARE * side / max(mark.size)
    mark = resize(mark, (round(mark.width * k), round(mark.height * k)))
    t = Image.new("RGBA", (side, side), WHITE + (255,))
    t.alpha_composite(mark, ((side - mark.width) // 2, (side - mark.height) // 2))
    return t.convert("RGB")


def avatar(crest):
    """templates/build.py square(), on a region crest: 124% wing-bleed, optically raised 1.5%, on white, 512."""
    em = trim(crest, 24)
    w = round(512 * 1.24)
    h = round(w * em.height / em.width)
    layer = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    layer.paste(resize(em, (w, h)), ((512 - w) // 2, (512 - h) // 2 - round(512 * 0.015)))
    ground = Image.new("RGBA", (512, 512), WHITE + (255,))
    ground.alpha_composite(layer)
    return ground.convert("RGB")


def band(crest, name, ink):
    """The town band on a 1024 crest: a ledge under the field, in the region ink, the town's name in white Aileron.
    Its width follows the name, never narrower than the shield and never past the wing tips."""
    img = crest.copy()
    box = img.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
    left, top, right, bottom = box
    cx, h = (left + right) / 2, round(0.13 * img.height)
    font = ImageFont.truetype(str(FONT), round(h * 0.6), layout_engine=ImageFont.Layout.BASIC)
    tl, tt, tr, tb = font.getbbox(name)
    w = min(right - left, max(0.46 * img.width, (tr - tl) + 1.2 * h))
    y0 = round(bottom - 0.62 * h)
    if y0 + h > img.height - 8:
        y0 = img.height - 8 - h
    x0 = round(cx - w / 2)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    edge = max(2, round(h * 0.06))  # a white keyline, so the ledge stands off the gold rim and the field
    d.rounded_rectangle((x0 - edge, y0 - edge, x0 + w + edge, y0 + h + edge), radius=round(h * 0.3) + edge, fill=WHITE + (255,))
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=round(h * 0.3), fill=ink + (255,))
    d.text((cx, y0 + h / 2), name, font=font, fill=WHITE + (255,), anchor="mm")
    img.alpha_composite(layer)
    return img


def luma_cover():
    """Paul's LinkedIn cover recipe (templates/build.py linkedin_cover()) at Luma's 3.5:1: the Flatirons master,
    full bleed, the crest and the wordmark on the sky. The lower left stays clear: Luma sets the avatar there."""
    art = Image.open(LUMA_ART).convert("RGBA")
    w, h = LUMA_SIZE
    strip = round(art.width * h / w)
    top = 120
    img = art.crop((0, top, art.width, top + strip)).resize(LUMA_SIZE, Image.LANCZOS)
    crest = trim(rgba(EMBLEM))
    ch = 168
    cw = round(crest.width * ch / crest.height)
    x, y = 96, 64
    img.alpha_composite(resize(crest, (cw, ch)), (x, y))
    size = 60
    font = ImageFont.truetype(str(FONT), size, layout_engine=ImageFont.Layout.BASIC)
    rule_h, gap = max(2, round(size * 0.08)), round(size * 0.27)
    nx, ny = x + cw + 24, y + 44
    d = ImageDraw.Draw(img)
    d.rectangle((nx, ny, nx + round(size * 1.58), ny + rule_h), fill=(195, 0, 47, 255))
    d.text((nx, ny + rule_h + gap - font.getbbox("C")[1]), "Colorado Startups", font=font, fill=NAVY + (255,))
    return img.convert("RGB")


def luma_sharing():
    """The Luma social sharing preview at 1200 x 630 (1.91:1): never the blank template, but the statewide
    social-landscape of templates/build.py with its slots filled, exactly as `build.py fill` draws them."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("templates_build", pathlib.Path(__file__).with_name("build.py"))
    tb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tb)
    brand = tb.Brand()
    c = tb.render(brand, "social-landscape", "statewide")
    c.draw_slot("title", "Colorado Startups events")
    c.draw_slot("detail", "Founders gathering across Colorado.")
    return c.img.convert("RGB"), tb.xmp_merge(list(dict.fromkeys(c.sources)))


def bare(e):
    """An emoji without its variation selector, so the text and emoji forms of one glyph compare equal."""
    return e.replace("\ufe0f", "")


def emoji_list(regions):
    """dist/emoji/emoji.json from data/emoji.yaml and the pillars, and what is wrong with the list: a crest with no
    PNG built here or a region with no crest emoji, an emoji listed twice, or one on `never` (decision 68) in use."""
    lst = load_yaml("data/emoji.yaml")
    pillars = [{"id": p["id"], "emoji": p["emoji"]} for p in load_yaml("data/strategy.yaml")["state_of"]["pillars"]]
    built = {"colorado-startups", *regions}
    listed = {c["id"] for c in lst["crests"]}
    problems = [f"data/emoji.yaml: crest {i} has no crest emoji built" for i in sorted(listed - built)]
    problems += [f"data/emoji.yaml: {i} has no entry in crests" for i in sorted(built - listed)]
    problems += [f"data/emoji.yaml: crest {c['id']} names {c['file']}, not emoji/{c['id']}.png" for c in lst["crests"]
                 if c["file"] != f"emoji/{c['id']}.png"]
    used = [c["stand_in"] for c in lst["crests"]] + [u["emoji"] for u in lst["use"]] + [p["emoji"] for p in pillars]
    never = {bare(n["emoji"]) for n in lst["never"]}
    problems += [f"data/emoji.yaml: {e} is in use and on the never list" for e in used if bare(e) in never]
    seen = [bare(e) for e in used]
    problems += [f"data/emoji.yaml: {e} is listed twice" for e in sorted({e for e in seen if seen.count(e) > 1})]
    doc = {"note": "The brand's emoji, one meaning each (decision 90). Built from data/emoji.yaml and the pillar emoji "
                   "of data/strategy.yaml by templates/symbols.py; edit those, not this file. Crest files are under dist/.",
           "rule": lst["meta"]["rule"], "crests": lst["crests"], "use": lst["use"], "pillars": pillars,
           "never": lst["never"]}
    return json.dumps(doc, indent=1, ensure_ascii=False) + "\n", problems, {c["id"]: c["file"] for c in lst["crests"]}


def build():
    """({path under dist/: (image or ICO frames or JSON text, XMP text or None)}, [problems with the emoji list])."""
    world = load_yaml("data/world.yaml")
    tok = json.loads((DIST / "tokens.json").read_text(encoding="utf-8"))
    def token(ref):
        node = tok
        for part in ref.strip("{}").split("."):
            node = node[part]
        v = node["$value"]
        v = v if isinstance(v, str) else v["hex"]
        return token(v) if v.startswith("{") else tuple(int(v[i:i + 2], 16) for i in (1, 3, 5))
    inks = tok["region"]["region-ink"]["$extensions"]["org.coloradostartups.brand"]["modes"]
    regions = [r["id"] for r in world["regions"]["list"]]
    out = {}
    crests = {r: DIST / "crests" / f"{r}-1024.png" for r in regions}
    for r in regions:
        crest, xmp = rgba(crests[r]), xmp_of(crests[r])
        sq, cut = square(crest, 1024, ICON_MARGIN), shield(crest)
        seal = square(rgba(DIST / "crests" / f"{r}-seal-1024.png"), 1024, ICON_MARGIN)
        out[f"favicons/{r}/favicon.ico"] = ({s: resize(seal, (s, s)) for s in (16, 32, 48)}, None)
        for s in (192, 512):
            out[f"favicons/{r}/icon-{s}.png"] = (resize(sq, (s, s)), xmp)
        out[f"favicons/{r}/apple-touch-icon.png"] = (tile(crest, 180), xmp)
        out[f"channels/{r}-avatar-512.png"] = (avatar(crest), xmp)
        out[f"emoji/{r}.png"] = (resize(cut, (EMOJI_PX, EMOJI_PX)), xmp)
    out["emoji/colorado-startups.png"] = (resize(shield(rgba(EMBLEM)), (EMOJI_PX, EMOJI_PX)), xmp_of(EMBLEM))
    towns = {t["id"]: t for t in world["towns"]["list"]}
    band_rule = next(p for p in world["crests"]["parts"] if p["id"] == "band")
    for tid in band_rule["towns"]:
        t = towns[tid]
        town = band(rgba(crests[t["region"]]), t["name"], token(inks[t["region"]]))
        for s in (1024, 512):
            out[f"crests/towns/{tid}-{s}.png"] = (town if s == 1024 else resize(town, (s, s)), xmp_of(crests[t["region"]]))
    out["channels/luma-cover-1400x400.png"] = (luma_cover(), xmp_of(LUMA_ART))
    sharing, sharing_xmp = luma_sharing()
    out["channels/luma-sharing-1200x630.png"] = (sharing, sharing_xmp)
    emoji_json, problems, crest_emoji = emoji_list(regions)
    out["emoji/emoji.json"] = (emoji_json, None)
    out["channels/channels.json"] = (json.dumps({
        "note": "Which file goes on which channel (decision 90). Paths are under dist/. The master's avatar and LinkedIn "
                "cover are Paul's channel kit in dist/templates/ (decisions 96 and 102); the region avatars are its "
                "square recipe on each region crest; no region has a channel of its own yet.",
        "read": "2026-12-07",
        "channels": CHANNELS,
        "regions": {r: {"avatar": f"channels/{r}-avatar-512.png", "favicons": f"favicons/{r}/",
                        "emoji": f"emoji/{r}.png", "seal": f"crests/{r}-seal-512.png"} for r in regions},
        "master": {"seal": "logo/icon-512.png", "favicons": "logo/", "icons": "icons/icons.json"},
        "emoji": crest_emoji,
    }, indent=1, ensure_ascii=False) + "\n", None)
    return out, problems


def graded(img):
    """The navy point, last (decision 82): the toe for pictures. A fully transparent pixel is not seen."""
    return NAVY_CURVE.image(img)


def encode(rel, item):
    """The file's bytes as written."""
    data, xmp = item
    if rel.endswith(".json"):
        return data.encode("utf-8")
    buf = io.BytesIO()
    if rel.endswith(".ico"):
        frames = {s: FLAT_CURVE.image(f) for s, f in data.items()}  # every ICO here is a flat seal
        sizes = sorted(frames)
        frames[sizes[-1]].save(buf, "ICO", sizes=[(s, s) for s in sizes], append_images=[frames[s] for s in sizes[:-1]])
        return buf.getvalue()
    info = PngInfo()
    if xmp:
        info.add_itxt("XML:com.adobe.xmp", xmp)
    graded(data).save(buf, "PNG", optimize=True, pnginfo=info)
    return buf.getvalue()


def frames_of(raw):
    with Image.open(io.BytesIO(raw)) as im:
        if im.format == "ICO":
            return [im.ico.getimage(s).convert("RGBA") for s in sorted(im.ico.sizes())]
        im.load()
        return [im.convert("RGBA")]


def differs(a, b):
    """True when more than DRIFT_SHARE of pixels move more than DRIFT_LEVELS in any channel, or the XMP differs."""
    if a == b:
        return False
    fa, fb = frames_of(a), frames_of(b)
    if len(fa) != len(fb) or any(x.size != y.size for x, y in zip(fa, fb)):
        return True
    xa, xb = (re.search(rb"<x:xmpmeta.*?</x:xmpmeta>", r, re.S) for r in (a, b))
    if (xa and xa.group(0)) != (xb and xb.group(0)):
        return True
    for x, y in zip(fa, fb):
        moved = sum(1 for p, q in zip(check_ink.pixels(x), check_ink.pixels(y)) if max(abs(i - j) for i, j in zip(p, q)) > DRIFT_LEVELS)
        if moved > DRIFT_SHARE * x.size[0] * x.size[1]:
            return True
    return False


def main(argv):
    if Image is None:
        print("symbols.py: needs Pillow, numpy and PyYAML (tools/requirements.txt); not checked", file=sys.stderr)
        return 3
    check = "--check" in argv[1:]
    built, bad = build()
    files = {rel: encode(rel, item) for rel, item in built.items()}
    for rel, raw in sorted(files.items()):
        path = DIST / rel
        if rel.endswith(".png") and not built[rel][1]:
            bad.append(f"{rel}: its source has no XMP, so it would ship without the AI-made label")
        if rel.startswith("emoji/") and len(raw) > EMOJI_MAX:
            bad.append(f"{rel}: {len(raw)} bytes, over Slack's 128 KB")
        if check:
            if not path.exists() or (rel.endswith(".json") and path.read_bytes() != raw) or \
                    (not rel.endswith(".json") and differs(path.read_bytes(), raw)):
                bad.append(f"{rel}: differs from a rebuild")
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        print(rel, len(raw) // 1024, "KB")
    for b in bad:
        print("symbols.py:", b)
    print(f"symbols.py: {len(files)} files, {len(bad)} finding(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
