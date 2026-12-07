#!/usr/bin/env python3
"""templates/lockups.py: the partner and sponsor lockups, composited from the shipped crest and wordmark (decision 97).

  python3 templates/lockups.py              write dist/lockups/: each lockup with an empty partner slot, slots.json
                                            and the guide's example of the rule
  python3 templates/lockups.py --check      rebuild in memory and diff with dist/lockups/: 0 same, 1 differs,
                                            3 could not check (no Pillow or PyYAML)
  python3 templates/lockups.py --self-test  fitting, order, size ratios, clear space, the floor, a logo kept as sent
  python3 templates/lockups.py fill KIND --logo FILE [--logo FILE ...] [--x PX] --out FILE.png
                                            one lockup with a partner's logo in its slot, as sent, on its white plate

The rule lives in data/architecture.yaml `lockups`: primary.sizes, sponsor, co-host and partner-logo. Every size here
is read from there in x, the crest's drawn height (its faint gold glow left out). The shipped files set x to X_PX.

Inputs are committed files only: dist/logo/emblem-1024.png (the master crest, decision 88), dist/logo/wordmark-blue.png,
dist/tokens.json, data/architecture.yaml and the fonts in guide/public/fonts/. No network and no model call. Our parts
are clamped at the navy floor (templates/build.py finish) before any partner's logo goes in, and that logo is only
scaled: it is shown as sent (decisions 75 and 98). No partner's logo ships from this repo; the slots are placeholders.
Needs Pillow and PyYAML (tools/requirements.txt). The Mac has none, so the cloud builds: gh workflow run cloud-test.yml
--ref <branch> -f script=lockups, then gh run download for the dist/lockups/ artifact.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # python3 -I leaves this folder off sys.path
import build  # noqa: E402  the brand's colors, the floor clamp, fonts, XMP and the drift diff

DIST = build.DIST
OUT = DIST / "lockups"
CREST = DIST / "logo" / "emblem-1024.png"
WORDMARK = DIST / "logo" / "wordmark-blue.png"
X_PX = 200  # x in the shipped files: a 400 px tall presenting lockup, sharp on a 2x screen at 200 px
EXAMPLE = "partner-lockup-rule-1920x1080.png"
COMMUNITY_SLOTS = 4  # the shipped group row's empty slots; fill takes as many as it is given, two or more

# Each lockup: (the data block its box comes from, the tier, stacked or not, the placeholder's word).
KINDS = {
    "sponsor-presenting": ("sponsor", "presenting", False, "Sponsor logo"),
    "sponsor-presenting-stacked": ("sponsor", "presenting", True, "Sponsor logo"),
    "sponsor-supporting": ("sponsor", "supporting", False, "Sponsor logo"),
    "sponsor-community": ("sponsor", "community", False, "Sponsor logo"),
    "co-host": ("co-host", None, False, "Partner logo"),
}


class Rule:
    """The lockup numbers from data/architecture.yaml, in x."""

    def __init__(self, arch):
        lk = arch["lockups"]
        p = lk["primary"]["sizes"]
        self.crest_h, self.word_h, self.gap, self.clear = p["crest_height"], p["wordmark_height"], p["gap"], p["clear_space"]
        s = lk["sponsor"]
        d = s["divider"]
        self.stroke, self.div_len, self.div_gap = d["stroke"], d["length"], d["gap_each_side"]
        self.label_size, self.label_gap = s["label_type"]["size"], s["label_type"]["gap"]
        self.row_gap = s["group_row_gap"]
        self.tiers = {t["id"]: t for t in s["tiers"]}
        c = lk["co-host"]["sizes"]
        self.cohost = {"label": None, "max_logo_height": c["max_logo_height"], "max_logo_width": c["max_logo_width"]}
        plate = lk["partner-logo"]["plate"]
        self.plate = build.rgb(plate["color"])
        self.pad, self.radius = plate["pad"], plate["radius"]

    def box(self, kind):
        """(label, height, width) in x of a kind's logo box."""
        block, tier, _, _ = KINDS[kind]
        t = self.tiers[tier] if block == "sponsor" else self.cohost
        return t["label"], t["max_logo_height"], t["max_logo_width"]


# ---- The marks ----

_MARKS = {}


def drawn_box(img, floor):
    """The box of pixels with alpha over floor: the crest without its faint glow, the wordmark as drawn."""
    return img.getchannel("A").point(lambda v: 255 if v > floor else 0).getbbox()


def marks():
    """The crest (whole, glow included) with its drawn box, and the wordmark trimmed to what it draws."""
    from PIL import Image
    if not _MARKS:
        crest = Image.open(CREST).convert("RGBA")
        word = Image.open(WORDMARK).convert("RGBA")
        _MARKS["crest"] = (crest, drawn_box(crest, 24))  # as templates/build.py square() trims the emblem
        _MARKS["word"] = word.crop(drawn_box(word, 0))
    return _MARKS["crest"], _MARKS["word"]


def resize(img, size):
    """Premultiplied, so a clear edge never fringes dark or white."""
    from PIL import Image
    return img.convert("RGBa").resize((max(1, round(size[0])), max(1, round(size[1]))), Image.LANCZOS).convert("RGBA")


def fit(size, box_w, box_h):
    """(w, h, k): size scaled to fit a box, proportions kept. A tall logo meets the height, a wide one the width."""
    k = min(box_w / size[0], box_h / size[1])
    return size[0] * k, size[1] * k, k


# ---- Layout: every part's box in pixels, clear space included ----

def layout(rule, kind, x, slots=None):
    """{"size", "parts": [{part, box, ...}], "slots": [{box, plate}], "content": box, "x"} for one lockup at x px."""
    (_, cbox), word = marks()
    _, _, stacked, _ = KINDS[kind]
    label, bh, bw = rule.box(kind)
    n = slots or (COMMUNITY_SLOTS if kind == "sponsor-community" else 1)
    cw = x * (cbox[2] - cbox[0]) / (cbox[3] - cbox[1])  # the crest's drawn width at height x
    wh = rule.word_h * x
    ww = wh * word.width / word.height
    cs_w = cw + rule.gap * x + ww  # the Colorado Startups lockup's width
    stroke = max(1, round(rule.stroke * x))
    bh, bw, pad = bh * x, bw * x, rule.pad * x
    ls, lg = rule.label_size * x, rule.label_gap * x
    lb = sum(build.font("atkinson", round(ls)).getmetrics()) if label else 0  # the label's line: ascent and descent
    above = lb + lg + pad if label else pad  # the stack's top to the logo box: the label, its gap, the plate's edge
    row_w = n * bw + (n - 1) * rule.row_gap * x
    stack_h = above + bh + pad  # what shows: the label over the white plate
    parts = []
    if not stacked:
        cy = x / 2
        parts.append({"part": "crest", "box": [0, 0, cw, x]})
        parts.append({"part": "wordmark", "box": [cw + rule.gap * x, cy - wh / 2, cs_w, cy + wh / 2]})
        dx = cs_w + rule.div_gap * x
        parts.append({"part": "divider", "box": [dx, cy - rule.div_len * x / 2, dx + stroke, cy + rule.div_len * x / 2]})
        sx = dx + stroke + rule.div_gap * x
        top = cy - stack_h / 2
        if label:
            parts.append({"part": "label", "text": label, "box": [sx, top, sx + row_w, top + lb], "size": ls, "align": "left"})
        y0 = top + above
        boxes = [[sx + i * (bw + rule.row_gap * x), y0, sx + i * (bw + rule.row_gap * x) + bw, y0 + bh] for i in range(n)]
    else:
        mid = max(cs_w, row_w + 2 * pad) / 2
        parts.append({"part": "crest", "box": [mid - cs_w / 2, 0, mid - cs_w / 2 + cw, x]})
        parts.append({"part": "wordmark", "box": [mid - cs_w / 2 + cw + rule.gap * x, x / 2 - wh / 2, mid + cs_w / 2, x / 2 + wh / 2]})
        dy = x + rule.div_gap * x
        parts.append({"part": "divider", "box": [mid - rule.div_len * x / 2, dy, mid + rule.div_len * x / 2, dy + stroke]})
        top = dy + stroke + rule.div_gap * x
        if label:
            parts.append({"part": "label", "text": label, "box": [mid - row_w / 2, top, mid + row_w / 2, top + lb], "size": ls, "align": "center"})
        y0 = top + above
        boxes = [[mid - row_w / 2 + i * (bw + rule.row_gap * x), y0, mid - row_w / 2 + i * (bw + rule.row_gap * x) + bw, y0 + bh]
                 for i in range(n)]
    slot_list = [{"box": b, "plate": [b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad]} for b in boxes]
    drawn = [p["box"] for p in parts if p["part"] != "label"] + [s["plate"] for s in slot_list]
    for p in parts:
        if p["part"] == "label":
            drawn.append(label_box(p))
    x0, y0 = min(b[0] for b in drawn), min(b[1] for b in drawn)
    x1, y1 = max(b[2] for b in drawn), max(b[3] for b in drawn)
    m = round(rule.clear * x)
    ox, oy = m - x0, m - y0
    shift = lambda b: [round(b[0] + ox), round(b[1] + oy), round(b[2] + ox), round(b[3] + oy)]  # noqa: E731
    for p in parts:
        p["box"] = shift(p["box"])
    for s in slot_list:
        s["box"], s["plate"] = shift(s["box"]), shift(s["plate"])
    content = shift([x0, y0, x1, y1])
    size = (content[2] + m, content[3] + m)
    return {"kind": kind, "x": x, "size": list(size), "clear_space": m, "content": content, "parts": parts,
            "slots": slot_list, "box_x": [bh / x, bw / x]}


def label_box(p):
    """What a label draws: its text's ink box, placed as the renderer places it."""
    f = build.font("atkinson", round(p["size"]))
    l, t, r, b = f.getbbox(p["text"], anchor="la")
    x = p["box"][0] if p["align"] == "left" else (p["box"][0] + p["box"][2]) / 2 - (r - l) / 2
    return [x + l, p["box"][1] + t, x + r, p["box"][1] + b]


# ---- Drawing ----

def rounded(img, box, radius, color, ss=4):
    """A supersampled rounded rectangle, composited."""
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = [round(v) for v in box]
    w, h = x1 - x0, y1 - y0
    m = Image.new("L", (w * ss, h * ss), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), radius=round(radius * ss), fill=255)
    layer = Image.new("RGBA", (w, h), tuple(color) + (255,))
    layer.putalpha(m.resize((w, h), Image.LANCZOS))
    img.alpha_composite(layer, (x0, y0))


def border(brand):
    """The border role (tokens/brand_tokens.yaml), dark enough for 3:1 on every ground: the empty slot's dashes."""
    return brand.ref("{color.border}") + (255,)


def dashed(draw, box, color, width, dash):
    """A dashed rectangle outline: the empty slot, and the clear space in the example."""
    x0, y0, x1, y1 = box
    for a, b, horiz, fixed in ((x0, x1, True, y0), (x0, x1, True, y1 - width), (y0, y1, False, x0), (y0, y1, False, x1 - width)):
        t = a
        while t < b:
            e = min(t + dash, b)
            if horiz:
                draw.rectangle((t, fixed, e - 1, fixed + width - 1), fill=color)
            else:
                draw.rectangle((fixed, t, fixed + width - 1, e - 1), fill=color)
            t += 2 * dash


def paste_mark(img, src, drawn, box):
    """src scaled so its drawn box fills box, pasted whole (the crest keeps its glow), clipped to the canvas."""
    k = (box[3] - box[1]) / (drawn[3] - drawn[1])
    big = resize(src, (src.width * k, src.height * k))
    at = (round(box[0] - drawn[0] * k), round(box[1] - drawn[1] * k))
    cx0, cy0 = max(0, -at[0]), max(0, -at[1])
    big = big.crop((cx0, cy0, min(big.width, img.width - at[0]), min(big.height, img.height - at[1])))
    img.alpha_composite(big, (at[0] + cx0, at[1] + cy0))


def clear_ground(img):
    """White behind every clear pixel, as the logo files ship (dist/README.md), so no tool fringes an edge dark."""
    clear = img.getchannel("A").point(lambda v: 0 if v else 255)
    img.paste((255, 255, 255, 0), mask=clear)
    return img


def draw(brand, rule, lay, logos=None):
    """The lockup as RGBA: our parts clamped at the navy floor first, then each partner logo as sent."""
    from PIL import Image, ImageDraw
    (crest, cbox), mark = marks()
    img = Image.new("RGBA", tuple(lay["size"]), (255, 255, 255, 0))
    d = ImageDraw.Draw(img)
    x = lay["x"]
    word = KINDS[lay["kind"]][3]
    for s in lay["slots"]:
        rounded(img, s["plate"], rule.radius * x, rule.plate)
        if logos is None:  # the empty slot: a surface tint, a dashed border, its word
            b = s["box"]
            rounded(img, b, rule.radius * x / 2, brand.surface)
            dashed(d, b, border(brand), max(1, round(x / 100)), max(4, round(x / 20)))
            size = round(0.14 * x)
            f = build.font("atkinson", size)
            while f.getlength(word) > (b[2] - b[0]) * 0.8 and size > 8:
                size -= 1
                f = build.font("atkinson", size)
            d.text(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), word, font=f, fill=brand.text_dim + (255,), anchor="mm")
    for p in lay["parts"]:
        b = p["box"]
        if p["part"] == "crest":
            paste_mark(img, crest, cbox, b)
        elif p["part"] == "wordmark":
            paste_mark(img, mark, (0, 0, mark.width, mark.height), b)
        elif p["part"] == "divider":
            d.rectangle((b[0], b[1], b[2] - 1, b[3] - 1), fill=brand.rule + (255,))
        elif p["part"] == "label":
            f = build.font("atkinson", round(p["size"]))
            if p["align"] == "left":
                d.text((b[0], b[1]), p["text"], font=f, fill=brand.text_dim + (255,), anchor="la")
            else:
                d.text(((b[0] + b[2]) / 2, b[1]), p["text"], font=f, fill=brand.text_dim + (255,), anchor="ma")
    img = build.finish(brand, img, min_alpha=1)
    notes = []
    for s, path in zip(lay["slots"], logos or []):
        notes.append(place_logo(img, s["box"], path))
    return clear_ground(img), notes


def place_logo(img, box, path):
    """A partner's file, as sent: clear margins trimmed, scaled to fit its box, centered. Nothing else changes."""
    from PIL import Image
    src = Image.open(path)
    src.load()
    src = src.convert("RGBA")
    trim = src.getchannel("A").getbbox()
    if trim:
        src = src.crop(trim)
    w, h, k = fit(src.size, box[2] - box[0], box[3] - box[1])
    logo = resize(src, (w, h))
    img.alpha_composite(logo, (round(box[0] + (box[2] - box[0] - logo.width) / 2), round(box[1] + (box[3] - box[1] - logo.height) / 2)))
    note = f"{os.path.basename(str(path))}: {logo.width} x {logo.height} px"
    return note + (f", scaled up {k:.2f} times: ask its owner for a larger file" if k > 1 else "")


# ---- The guide's example: the rule, measured ----

def example(brand, rule):
    """1920 x 1080 on white: the presenting lockup with its clear space and measures, the order, and the boxes."""
    from PIL import Image, ImageDraw
    W, H = 1920, 1080
    img = Image.new("RGBA", (W, H), brand.white + (255,))
    d = ImageDraw.Draw(img)
    navy, dim = brand.navy + (255,), brand.text_dim + (255,)
    mist = brand.ref("{spectrum.bluebird.mist}") + (255,)
    glow = brand.ref("{spectrum.hanging-lake.glow}")
    t = lambda xy, s, size, fill=navy, anchor="la", fam="atkinson": d.text(xy, s, font=build.font(fam, size), fill=fill, anchor=anchor)  # noqa: E731
    t((96, 64), "Partner and sponsor lockups", 60, anchor="la", fam="aileron")
    t((96, 140), "Colorado Startups first, then a divider, then the partner's logo as sent, on white and smaller.", 30, fill=dim)

    # The presenting lockup at x = 150 px, its clear space in Bluebird mist.
    x = 150
    lay = layout(rule, "sponsor-presenting", x)
    lw, lh = lay["size"]
    ox, oy = (W - lw) // 2, 230
    m, c = lay["clear_space"], lay["content"]
    d.rectangle((ox, oy, ox + lw - 1, oy + lh - 1), fill=mist)
    dashed(d, (ox, oy, ox + lw, oy + lh), border(brand), 2, 10)
    d.rectangle((ox + c[0], oy + c[1], ox + c[2] - 1, oy + c[3] - 1), fill=brand.white + (255,))
    art, _ = draw(brand, rule, lay)
    img.alpha_composite(art, (ox, oy))
    d = ImageDraw.Draw(img)
    part = {p["part"]: [p["box"][0] + ox, p["box"][1] + oy, p["box"][2] + ox, p["box"][3] + oy] for p in lay["parts"]}
    slot = [v + (ox if i % 2 == 0 else oy) for i, v in enumerate(lay["slots"][0]["box"])]

    def vbar(xp, y0, y1, label, side="left", size=30):  # a measure along y, its label beside it
        d.rectangle((xp - 1, y0, xp + 1, y1), fill=navy)
        d.rectangle((xp - 10, y0 - 1, xp + 10, y0 + 1), fill=navy)
        d.rectangle((xp - 10, y1 - 1, xp + 10, y1 + 1), fill=navy)
        t((xp - 18 if side == "left" else xp + 14, (y0 + y1) / 2), label, size, anchor="rm" if side == "left" else "lm")

    def hbar(x0, x1, yp, label):  # a measure along x, its label below, inside the clear-space band
        d.rectangle((x0, yp - 1, x1, yp + 1), fill=navy)
        d.rectangle((x0 - 1, yp - 10, x0 + 1, yp + 10), fill=navy)
        d.rectangle((x1 - 1, yp - 10, x1 + 1, yp + 10), fill=navy)
        t(((x0 + x1) / 2, yp + 12), label, 26, anchor="ma")

    vbar(ox + c[0] - 24, part["crest"][1], part["crest"][3], "x")
    vbar(ox + c[0] + 30, oy, oy + c[1], "½x clear space", side="right")
    gy = oy + c[3] + 18  # the gap measures sit in the clear space under the lockup, clear of the label
    hbar(part["wordmark"][2], part["divider"][0], gy, "½x")
    hbar(part["divider"][2], slot[0], gy, "½x")
    vbar(slot[2] + 18, slot[1], slot[3], "¾x", side="right", size=26)
    t(((part["divider"][0] + part["divider"][2]) / 2, oy + lh + 24), "divider: x ÷ 32, x long", 26, fill=dim, anchor="ma")

    # The order: 1, 2, 3 in numbered discs under the parts.
    ry = oy + lh + 110
    order = (((part["crest"][0] + part["wordmark"][2]) / 2, "Colorado Startups"),
             ((part["divider"][0] + part["divider"][2]) / 2, "Divider"),
             ((slot[0] + slot[2]) / 2, "Partner, as sent"))
    for i, (cx, words) in enumerate(order, 1):
        rounded(img, (cx - 26, ry - 26, cx + 26, ry + 26), 26, glow)
        d = ImageDraw.Draw(img)
        t((cx, ry), str(i), 30, anchor="mm", fam="atkinson-bold")
        t((cx, ry + 44), words, 28, anchor="ma")

    # The boxes, to scale beside the crest at x = 100 px, bottom-aligned.
    xs, base = 100, 975
    t((96, 800), "Logo boxes, beside the crest at x", 30, fill=dim)
    (crest, cbox), _ = marks()
    cw = xs * (cbox[2] - cbox[0]) / (cbox[3] - cbox[1])
    cx0 = 96
    paste_mark(img, crest, cbox, (cx0, base - xs, cx0 + cw, base))
    d = ImageDraw.Draw(img)
    t((cx0 + cw / 2, base + 14), "crest: x", 24, anchor="ma")
    bx = cx0 + cw + 70
    rows = [("presenting", rule.tiers["presenting"]), ("supporting", rule.tiers["supporting"]),
            ("community", rule.tiers["community"]), ("co-host", rule.cohost)]
    for name, tier in rows:
        bh, bw = tier["max_logo_height"] * xs, tier["max_logo_width"] * xs
        box = (bx, base - bh, bx + bw, base)
        rounded(img, box, xs / 32, brand.surface)
        d = ImageDraw.Draw(img)
        dashed(d, [round(v) for v in box], border(brand), 2, 8)
        t((bx + bw / 2, base + 14), name, 24, anchor="ma")
        t((bx + bw / 2, base + 44), f"{fmt(tier['max_logo_height'])} by {fmt(tier['max_logo_width'])}", 22, fill=dim, anchor="ma")
        bx += bw + 56
    out = build.finish(brand, img.convert("RGB"))
    return out, lay


def fmt(v):
    """A size in x as the guide writes it: x, ¾x, 0.6x, 2¼x."""
    whole, frac = int(v), round(v - int(v), 4)
    sym = {0.25: "¼", 0.5: "½", 0.75: "¾"}.get(frac)
    if frac == 0:
        return "x" if whole == 1 else f"{whole}x"
    if sym:
        return f"{whole or ''}{sym}x"
    return f"{v:g}x"


# ---- Outputs, check and write ----

def record(lay):
    """slots.json's entry for one file: the empty slots a person or a layout tool fills, in pixels."""
    return {"kind": lay["kind"], "x_px": lay["x"], "size": lay["size"], "clear_space_px": lay["clear_space"],
            "logo_box_in_x": lay["box_x"], "parts": {p["part"]: p["box"] for p in lay["parts"]},
            "slots": [{"logo_box": s["box"], "plate": s["plate"]} for s in lay["slots"]]}


def outputs(brand, rule):
    """(file name, builder): PNG builders return (image, xmp, record)."""
    xmp = build.xmp_merge([str(CREST), str(WORDMARK)])
    items = []
    for kind in KINDS:
        def make(kind=kind):
            lay = layout(rule, kind, X_PX)
            img, _ = draw(brand, rule, lay)
            return img, xmp, record(lay)
        items.append((f"{kind}.png", make))

    def make_example():
        img, _ = example(brand, rule)
        return img, xmp, {"kind": "example", "size": list(img.size)}
    items.append((EXAMPLE, make_example))
    return items


def run(check):
    brand = build.Brand()
    rule = Rule(brand.arch)
    items = outputs(brand, rule)
    names = [n for n, _ in items] + ["slots.json"]
    records, changed = {}, []
    os.makedirs(OUT, exist_ok=True)
    for name, make in items:
        img, xmp, rec = make()
        records[name] = rec
        path = os.path.join(OUT, name)
        same, detail = build.same_png(path, img, xmp, None)
        if same and (check or detail == "same"):
            print(f"{name}: {detail}")
        elif check:
            changed.append(f"{name}: {detail}")
        else:
            data = build.png_bytes(img, xmp, None)
            with open(path, "wb") as fh:
                fh.write(data)
            print(f"{name}: written, {img.size[0]} x {img.size[1]}, {len(data) // 1024} KB ({detail})")
    slots = json.dumps({"$comment": "Generated by templates/lockups.py (decision 97). Each lockup's parts and empty "
                        "partner slots in pixels at the file's size. A partner's logo fits its logo_box, centered, as "
                        "sent; the white plate is already drawn. Or run templates/lockups.py fill. The rule: "
                        "data/architecture.yaml lockups.partner-logo.", "files": records},
                       indent=1, sort_keys=True, ensure_ascii=False) + "\n"
    spath = os.path.join(OUT, "slots.json")
    old = open(spath, encoding="utf-8").read() if os.path.exists(spath) else None
    if old != slots:
        if check:
            changed.append("slots.json: differs" if old else "slots.json: missing")
        else:
            with open(spath, "w", encoding="utf-8") as fh:
                fh.write(slots)
            print("slots.json: written")
    extra = sorted({n for n in os.listdir(OUT) if not n.startswith(".")} - set(names))
    errors = [f"{n}: in dist/lockups/ but not made by templates/lockups.py" for n in extra]
    for e in errors + changed:
        print("FAIL" if check else "NOTE", e)
    if check:
        print(f"templates/lockups.py --check: {len(names)} files built, {len(changed) + len(errors)} differ")
        return 1 if changed or errors else 0
    return 1 if errors else 0


# ---- The command line ----

def fill_cmd(args):
    if not args or args[0] not in KINDS:
        return usage()
    kind, logos, out, x = args[0], [], None, X_PX
    rest = args[1:]
    while rest:
        a = rest.pop(0)
        if a == "--logo" and rest:
            logos.append(rest.pop(0))
        elif a == "--out" and rest:
            out = rest.pop(0)
        elif a == "--x" and rest and rest[0].isdigit() and int(rest[0]) >= 1:
            x = int(rest.pop(0))
        else:
            return usage()
    want_many = kind == "sponsor-community"
    if not out or not logos or (want_many and len(logos) < 2) or (not want_many and len(logos) != 1):
        print("fill: give one --logo, or two or more for sponsor-community (a group row, never one to one)", file=sys.stderr)
        return 2
    brand = build.Brand()
    rule = Rule(brand.arch)
    from PIL import Image
    for path in logos:  # the partner's files: missing, unreadable or not an image (UnidentifiedImageError) is a usage error
        try:
            with Image.open(path) as im:
                im.load()
        except OSError as e:
            print(f"fill: {e}", file=sys.stderr)
            return 2
    lay = layout(rule, kind, x, slots=len(logos))
    try:
        img, notes = draw(brand, rule, lay, logos=logos)
    except OSError as e:  # our own crest, wordmark or a font is missing: could not build
        print(f"fill: could not build: {e}", file=sys.stderr)
        return 3
    try:
        with open(out, "wb") as fh:
            fh.write(build.png_bytes(img, build.xmp_merge([str(CREST), str(WORDMARK)]), None))
    except OSError as e:  # no such folder for --out, or it cannot be written
        print(f"fill: {e}", file=sys.stderr)
        return 2
    print(f"{out}: {kind} at x = {x} px, {img.size[0]} x {img.size[1]}")
    for n in notes:
        print(" ", n)
    print("  Holds a partner's logo: ship it only with the owner's permission, and add a third-party-logo row for this "
          "file to tools/check_ink_exempt.json (data/architecture.yaml lockups.partner-logo.shipping).")
    return 0


def self_test():
    """Known cases for what --check cannot see: fitting, order, ratios, clear space, the floor, a logo as sent."""
    import tempfile
    from PIL import Image
    brand = build.Brand()
    rule = Rule(brand.arch)
    errors = []
    # Fitting: a wide logo meets the box's width, a square one its height.
    w, h, _ = fit((400, 100), 450, 150)
    if (round(w), round(h)) != (450, 112):
        errors.append(f"fit wide: {w} x {h}")
    w, h, _ = fit((100, 100), 450, 150)
    if (round(w), round(h)) != (150, 150):
        errors.append(f"fit square: {w} x {h}")
    # The data: tier labels word for word, every sponsor box smaller than the crest, the co-host box at its height.
    labels = [rule.tiers[t]["label"] for t in ("presenting", "supporting", "community")]
    if labels != ["Presented by", "Supported by", "With thanks to"]:
        errors.append(f"tier labels: {labels}")
    for tid, tier in rule.tiers.items():
        if not tier["max_logo_height"] < rule.crest_h:
            errors.append(f"{tid}: a sponsor's box is not smaller than the crest")
    if rule.cohost["max_logo_height"] != rule.crest_h:
        errors.append("co-host: the partner's box is not at the crest's height")
    if rule.plate != (255, 255, 255):
        errors.append(f"plate: {rule.plate}, not white")
    for kind in KINDS:
        lay = layout(rule, kind, X_PX)
        part = {p["part"]: p["box"] for p in lay["parts"]}
        first = lay["slots"][0]["plate"]
        # The order: Colorado Startups, then the divider, then the slots; stacked, top to bottom.
        axis = (1, 3) if KINDS[kind][2] else (0, 2)
        if not part["wordmark"][axis[1]] <= part["divider"][axis[0]] < part["divider"][axis[1]] <= first[axis[0]]:
            errors.append(f"{kind}: order broken")
        # The label sits clear of the white plate, which would hide it.
        if "label" in part and label_box({"text": [p for p in lay["parts"] if p["part"] == "label"][0]["text"],
                                          "box": part["label"], "size": rule.label_size * X_PX,
                                          "align": "center" if KINDS[kind][2] else "left"})[3] > first[1]:
            errors.append(f"{kind}: the label runs into the plate")
        # Smaller and second: each slot's area under the Colorado Startups lockup's.
        cs = (part["wordmark"][2] - part["crest"][0]) * (part["crest"][3] - part["crest"][1])
        for s in lay["slots"]:
            b = s["box"]
            if KINDS[kind][0] == "sponsor" and (b[2] - b[0]) * (b[3] - b[1]) >= cs:
                errors.append(f"{kind}: a slot as large as the Colorado Startups lockup")
        # The clear space: exactly half of x from the content to every edge, in the layout and as drawn. Drawn, the
        # pixels over alpha 24 (the crest's glow left out, as when x is measured) sit within 2 px of half of x.
        c, (W, H), m = lay["content"], lay["size"], lay["clear_space"]
        if m != round(rule.clear * X_PX) or (c[0], c[1], W - c[2], H - c[3]) != (m, m, m, m):
            errors.append(f"{kind}: clear space {c} in {W} x {H}, want {m}")
        seen = draw(brand, rule, lay)[0].getchannel("A").point(lambda a: 255 if a > 24 else 0).getbbox()
        sides = (seen[0], seen[1], W - seen[2], H - seen[3]) if seen else None
        if not sides or any(abs(v - m) > 2 for v in sides):
            errors.append(f"{kind}: drawn clear space {sides} px, want {m} on every side")
    # The divider never goes under 1 px, even with x at 16 px.
    tiny = layout(rule, "co-host", 16)
    div = [p["box"] for p in tiny["parts"] if p["part"] == "divider"][0]
    if div[2] - div[0] < 1:
        errors.append("divider under 1 px at x = 16")
    # The floor: our parts of a built lockup have no visible pixel under it.
    img, _ = draw(brand, rule, layout(rule, "sponsor-presenting", X_PX))
    rgb, alpha = build.pixels(img.convert("RGB")), build.pixels(img.getchannel("A"))
    if any(a and build.under(brand, p) for p, a in zip(rgb, alpha)):
        errors.append("a built lockup has a pixel under the navy floor")
    if img.getpixel((0, 0)) != (255, 255, 255, 0):
        errors.append(f"clear ground: corner {img.getpixel((0, 0))}, want white at zero alpha")
    # As sent: a black logo stays black in its slot, and nothing of ours moves to make room for it.
    tmp = os.path.join(tempfile.mkdtemp(), "black.png")
    logo = Image.new("RGBA", (300, 100), (0, 0, 0, 0))
    logo.paste((0, 0, 0, 255), (0, 0, 300, 100))
    logo.save(tmp)
    lay = layout(rule, "sponsor-presenting", X_PX)
    img, notes = draw(brand, rule, lay, logos=[tmp])
    b = lay["slots"][0]["box"]
    if img.getpixel(((b[0] + b[2]) // 2, (b[1] + b[3]) // 2)) != (0, 0, 0, 255):
        errors.append("as sent: the black logo did not stay black")
    if "scaled up" not in notes[0]:
        errors.append(f"as sent: a small logo was not flagged: {notes[0]}")
    # A group row takes two or more; one to one is refused.
    if fill_cmd(["sponsor-community", "--logo", tmp, "--out", os.path.join(os.path.dirname(tmp), "o.png")]) != 2:
        errors.append("community: one logo was not refused")
    # Usage errors exit 2: an unknown command or kind, x of 0, a missing logo, an image that is not one.
    import contextlib
    import io
    bad = os.path.join(os.path.dirname(tmp), "not-an-image.png")
    with open(bad, "w") as fh:
        fh.write("text")
    out = os.path.join(os.path.dirname(tmp), "o.png")
    cases = {"unknown command": ["lockups.py", "bogus"], "unknown kind": ["lockups.py", "fill", "nope"],
             "x of 0": ["lockups.py", "fill", "co-host", "--logo", tmp, "--x", "0", "--out", out],
             "missing logo": ["lockups.py", "fill", "co-host", "--logo", tmp + ".gone", "--out", out],
             "not an image": ["lockups.py", "fill", "co-host", "--logo", bad, "--out", out]}
    for name, argv in cases.items():
        with contextlib.redirect_stderr(io.StringIO()):
            rc = main(argv)
        if rc != 2:
            errors.append(f"usage: {name} exited {rc}, want 2")
    # The example builds at its size with no pixel under the floor.
    ex, _ = example(brand, rule)
    if ex.size != (1920, 1080) or any(build.under(brand, p) for _, p in ex.getcolors(1920 * 1080)):
        errors.append("example: wrong size or a pixel under the floor")
    if fmt(0.75) != "¾x" or fmt(2.25) != "2¼x" or fmt(0.6) != "0.6x" or fmt(1) != "x" or fmt(4.5) != "4½x":
        errors.append("fmt")
    for e in errors:
        print("lockups self-test FAIL:", e)
    print("lockups self-test:", "FAIL" if errors else "PASS")
    return 1 if errors else 0


def usage():
    print(__doc__.split("\n\n")[1], file=sys.stderr)
    return 2


def main(argv):
    args = argv[1:]
    if not args or args[0] in ("fill", "--check", "--self-test"):
        build.need()
    if not args:
        return run(check=False)
    if args == ["--check"]:
        return run(check=True)
    if args == ["--self-test"]:
        return self_test()
    if args[0] == "fill":
        return fill_cmd(args[1:])
    return usage()


if __name__ == "__main__":
    sys.exit(main(sys.argv))
