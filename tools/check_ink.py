#!/usr/bin/env python3
"""The navy floor lint: no black, no near-black, no pure grey (decision 79).

Navy #001970 (State Blue) is the darkest color anywhere (decision 68); there is
no dark mode (decision 69). This reads text files and flags, for every color
it can parse (hex, rgb(), rgba(), hsl(), hsla(), oklch(), and CSS named colors
inside a color property or an SVG paint attribute):

  floor  OKLCH lightness under navy's minus 0.007, or WCAG relative luminance
         under navy's. Navy is read from research/color/state.yaml (Blue).
  deep   lightness under 0.32 needs OKLCH chroma 0.08 or more; 0.32 to 0.40
         needs 0.05 or more.
  grey   every color but white needs chroma 0.004 or more; under lightness
         0.60 it needs 0.03 or more.

It also flags black by name or alpha (`black`, rgb 0 0 0 at any alpha), SVG
fill or stroke black, Tailwind black and dark-grey classes, and dark-scheme
selectors. Alpha is ignored: a color is judged by its opaque value, so a black
shadow at 10% is still black. In Markdown only code spans and fences are read,
so prose about colors does not fire.

Exceptions live in tools/check_ink_exempt.json: path, pattern, reason. A
finding is exempt when its file matches `path` and its line contains `pattern`.
--check-exempt is the contract test: it fails if an exception's file is gone
or no longer contains its pattern.

Two more kinds keep what decisions 75 and 98 keep as it is: "kind": "real-person-photo" and "kind":
"third-party-logo". A third raster kind, "kind": "frozen-character-avatar" (decision 150), preserves approved
character avatar PNGs transferred byte-for-byte into dist/avatars/ without altering pixels. Each row names one
raster file by its literal path (no wildcard) and carries a reason and the decision number (98 for a photo;
75 or 98 for a logo; 150 for a frozen avatar); it takes no pattern or scope. It exempts raster findings in
that file and nothing else, and the contract test fails when the file is gone.

Modes:
  check_ink.py                  scan the shipped folders, warn (exit 0)
  check_ink.py --dir DIR        scan every text file under DIR instead
  check_ink.py --block          exit 1 on any finding (for a later unit)
  check_ink.py --self-test      known-bad and known-clean samples
  check_ink.py --check-exempt   the exception list's contract test

Raster mode (decision 82) reads pixels instead of text, only test 1 (the
floor), on the file as shipped, after its encoding. Needs Pillow:
  check_ink.py --raster [--block] [--ground] [--dir DIR | PATH...]
    under   under-floor pixels are 0.1% of an image or less
    patch   no 8-connected patch of under-floor pixels is larger than 16 px
    ground  with --ground, for images used behind text: the mean OKLab
            lightness, over white where the image is transparent, is 0.70
            or more
  check_ink.py --raster --self-test
A fully transparent pixel is not seen, so it is not judged; any other pixel
is judged by its color, whatever its alpha. Every frame of an ICO or an
animation is read. Video is listed as a note here: tools/grade_clips.py
--check reads its every frame, with ffmpeg (decision 99). A raster finding
has no line text, so only the two image kinds above match it: outside logos and
photos of real people, kept as they are (decisions 75 and 98).

Exit contract: 0 clean (or warn mode), 1 finding (block mode) or broken
exception, 2 usage error, 3 could not check (navy unreadable, file list
failed, raster mode without Pillow). An unreadable file is a note, never a
finding.
"""
import fnmatch
import json
import math
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join("research", "color", "state.yaml")
EXEMPT = os.path.join("tools", "check_ink_exempt.json")
KINDS = ("text", "real-person-photo", "third-party-logo", "frozen-character-avatar")
IMAGE_KINDS = KINDS[1:]
IMAGE_DECISIONS = {"real-person-photo": ("98",), "third-party-logo": ("75", "98"), "frozen-character-avatar": ("150",)}
RASTER_EXT = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico", ".avif")
SHIPPED = ("tokens/", "dist/", "guide/", "templates/", "data/", "logo/")

FLOOR_SLACK = 0.007          # lightness allowed for rounding
DEEP = ((0.32, 0.08), (0.40, 0.05))  # (lightness under, chroma needed)
GREY_MIN = 0.004             # every color but white
GREY_DARK = (0.60, 0.03)     # under this lightness, this chroma

TEXT_EXTS = {".css", ".scss", ".html", ".htm", ".js", ".mjs", ".cjs", ".ts", ".jsx", ".tsx",
             ".vue", ".svelte", ".astro", ".svg", ".json", ".jsonc", ".webmanifest", ".yaml",
             ".yml", ".toml", ".xml", ".md", ".mdx", ".txt", ".py"}
MARKDOWN = {".md", ".mdx"}

# CSS Color Module Level 4 named colors (all 148, lowercase).
NAMED = {k: v for k, v in (item.split(":", 1) for item in (
    "aliceblue:f0f8ff antiquewhite:faebd7 aqua:00ffff aquamarine:7fffd4 azure:f0ffff "
    "beige:f5f5dc bisque:ffe4c4 black:000000 blanchedalmond:ffebcd blue:0000ff "
    "blueviolet:8a2be2 brown:a52a2a burlywood:deb887 cadetblue:5f9ea0 chartreuse:7fff00 "
    "chocolate:d2691e coral:ff7f50 cornflowerblue:6495ed cornsilk:fff8dc crimson:dc143c "
    "cyan:00ffff darkblue:00008b darkcyan:008b8b darkgoldenrod:b8860b darkgray:a9a9a9 "
    "darkgreen:006400 darkgrey:a9a9a9 darkkhaki:bdb76b darkmagenta:8b008b "
    "darkolivegreen:556b2f darkorange:ff8c00 darkorchid:9932cc darkred:8b0000 "
    "darksalmon:e9967a darkseagreen:8fbc8f darkslateblue:483d8b darkslategray:2f4f4f "
    "darkslategrey:2f4f4f darkturquoise:00ced1 darkviolet:9400d3 deeppink:ff1493 "
    "deepskyblue:00bfff dimgray:696969 dimgrey:696969 dodgerblue:1e90ff firebrick:b22222 "
    "floralwhite:fffaf0 forestgreen:228b22 fuchsia:ff00ff gainsboro:dcdcdc "
    "ghostwhite:f8f8ff gold:ffd700 goldenrod:daa520 gray:808080 green:008000 "
    "greenyellow:adff2f grey:808080 honeydew:f0fff0 hotpink:ff69b4 indianred:cd5c5c "
    "indigo:4b0082 ivory:fffff0 khaki:f0e68c lavender:e6e6fa lavenderblush:fff0f5 "
    "lawngreen:7cfc00 lemonchiffon:fffacd lightblue:add8e6 lightcoral:f08080 "
    "lightcyan:e0ffff lightgoldenrodyellow:fafad2 lightgray:d3d3d3 lightgreen:90ee90 "
    "lightgrey:d3d3d3 lightpink:ffb6c1 lightsalmon:ffa07a lightseagreen:20b2aa "
    "lightskyblue:87cefa lightslategray:778899 lightslategrey:778899 lightsteelblue:b0c4de "
    "lightyellow:ffffe0 lime:00ff00 limegreen:32cd32 linen:faf0e6 magenta:ff00ff "
    "maroon:800000 mediumaquamarine:66cdaa mediumblue:0000cd mediumorchid:ba55d3 "
    "mediumpurple:9370db mediumseagreen:3cb371 mediumslateblue:7b68ee "
    "mediumspringgreen:00fa9a mediumturquoise:48d1cc mediumvioletred:c71585 "
    "midnightblue:191970 mintcream:f5fffa mistyrose:ffe4e1 moccasin:ffe4b5 "
    "navajowhite:ffdead navy:000080 oldlace:fdf5e6 olive:808000 olivedrab:6b8e23 "
    "orange:ffa500 orangered:ff4500 orchid:da70d6 palegoldenrod:eee8aa palegreen:98fb98 "
    "paleturquoise:afeeee palevioletred:db7093 papayawhip:ffefd5 peachpuff:ffdab9 "
    "peru:cd853f pink:ffc0cb plum:dda0dd powderblue:b0e0e6 purple:800080 "
    "rebeccapurple:663399 red:ff0000 rosybrown:bc8f8f royalblue:4169e1 "
    "saddlebrown:8b4513 salmon:fa8072 sandybrown:f4a460 seagreen:2e8b57 seashell:fff5ee "
    "sienna:a0522d silver:c0c0c0 skyblue:87ceeb slateblue:6a5acd slategray:708090 "
    "slategrey:708090 snow:fffafa springgreen:00ff7f steelblue:4682b4 tan:d2b48c "
    "teal:008080 thistle:d8bfd8 tomato:ff6347 turquoise:40e0d0 violet:ee82ee "
    "wheat:f5deb3 white:ffffff whitesmoke:f5f5f5 yellow:ffff00 yellowgreen:9acd32"
).split())}

NUM = r"[+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?"
HEX_RE = re.compile(r"(?<![\w&/#-])#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})(?![\w-])")
FUNC_RE = re.compile(
    r"\b(rgba?|hsla?|oklch)\(\s*(" + NUM + r")(%|deg)?\s*,?\s*(" + NUM + r")(%)?\s*,?\s*("
    + NUM + r")(%|deg)?\s*(?:[,/]\s*(" + NUM + r")(%)?\s*)?\)", re.I)
NAMES_RE = re.compile(r"(?<![\w-])(" + "|".join(sorted(NAMED, key=len, reverse=True)) + r")(?![\w-])", re.I)
CSS_PROP_RE = re.compile(
    r"(?<![\w-])(color|background(?:-color|-image)?|border(?:-(?:top|right|bottom|left|block|inline))?"
    r"(?:-color)?|outline(?:-color)?|fill|stroke|stop-color|flood-color|lighting-color|caret-color|"
    r"accent-color|text-decoration(?:-color)?|text-emphasis(?:-color)?|column-rule(?:-color)?|"
    r"box-shadow|text-shadow|filter|scrollbar-color|--[\w-]+|theme-color|background_color|theme_color)"
    r"[\"']?\s*:\s*([^;}\n]*)", re.I)
URL_RE = re.compile(r"url\([^)]*\)", re.I)  # url(img/black.png) is a file name, not a color
SVG_ATTR_RE = re.compile(r"(?<![\w-])(fill|stroke|stop-color|flood-color|lighting-color|color)\s*=\s*([\"'])(.*?)\2", re.I)
TAILWIND_RE = re.compile(
    r"(?<![\w-])(?:[\w-]+:)*(?:text|bg|border(?:-[trblxy])?|fill|stroke|ring|ring-offset|shadow|from|via|to|"
    r"divide|outline|decoration|placeholder|caret|accent)-(black|(?:gray|slate|zinc|neutral|stone)-(?:800|900|950))"
    r"(?:/\d+)?(?![\w-])")
DARK_RES = (
    ("prefers-color-scheme: dark", re.compile(r"prefers-color-scheme\s*:\s*dark", re.I)),
    ('[data-theme="dark"]', re.compile(r"\[\s*data-(?:theme|mode|color-scheme)\s*=\s*[\"']?dark[\"']?\s*\]", re.I)),
    ("color-scheme: dark", re.compile(r"(?<![\w-])color-scheme\s*:\s*(?![^;}\n]*\bonly\s+light)[^;}\n]*\bdark\b", re.I)),
    ("meta color-scheme dark", re.compile(r"name=[\"']color-scheme[\"'][^>]*content=[\"'][^\"']*\bdark", re.I)),
)
# A `.dark` class in a selector: html.dark, .dark .card, body.dark, ...; a `{` must follow with no `;` or `=`.
DOT_DARK_RE = re.compile(r"(?:^|[\s,{}>~+(]|\b[a-z][\w-]*)\.dark(?=[\s,{:.\[>~+)])[^;=]*\{")
CSS_LIKE = {".css", ".scss", ".html", ".htm", ".svg", ".vue", ".svelte", ".astro"}
RASTER_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico", ".bmp", ".tif", ".tiff", ".avif"}
VIDEO_EXTS = {".mp4", ".webm", ".mov", ".m4v", ".mkv", ".avi"}
RASTER_SHARE = 0.001         # under-floor pixels, as a share of the image
RASTER_PATCH = 16            # the largest 8-connected under-floor patch, in pixels
GROUND_L = 0.70              # mean OKLab lightness of an image used behind text
# Where `#123` is an issue reference by habit, an all-digit 3- or 4-character hex counts only when quoted.
ISSUE_REF_EXTS = {".yaml", ".yml", ".toml", ".py", ".txt"}
SELF = {"tools/check_ink.py", "tools/check_ink_exempt.json"}  # their samples and patterns are bad on purpose


# Color math: sRGB to OKLab (Bjorn Ottosson, 2020) and WCAG 2.2 relative luminance.

def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(rgb):
    r, g, b = (_lin(v / 255) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def oklch(rgb):
    r, g, b = (_lin(v / 255) for v in rgb)
    lm = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    mm = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    sm = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l_, m_, s_ = (math.copysign(abs(v) ** (1 / 3), v) for v in (lm, mm, sm))
    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    b2 = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    return L, math.hypot(a, b2), math.degrees(math.atan2(b2, a)) % 360


def oklch_to_rgb(L, C, H):
    a, b = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    lin = (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
           -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
           -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)

    def enc(v):
        v = min(max(v, 0.0), 1.0)
        return 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055
    return tuple(round(enc(v) * 255) for v in lin)


def hsl_to_rgb(h, s, l):
    h, s, l = (h % 360) / 360, min(max(s, 0), 1), min(max(l, 0), 1)
    if s == 0:
        return (round(l * 255),) * 3
    q = l * (1 + s) if l < 0.5 else l + s - l * s
    p = 2 * l - q

    def hue(t):
        t %= 1
        if t < 1 / 6:
            return p + (q - p) * 6 * t
        if t < 1 / 2:
            return q
        if t < 2 / 3:
            return p + (q - p) * (2 / 3 - t) * 6
        return p
    return tuple(round(hue(h + d) * 255) for d in (1 / 3, 0, -1 / 3))


def hex_rgb(digits):
    if len(digits) in (3, 4):
        digits = "".join(c * 2 for c in digits[:3])
    return tuple(int(digits[i:i + 2], 16) for i in (0, 2, 4))


def func_rgb(m):
    kind = m.group(1).lower()
    v1, u1, v2, u2, v3, u3 = (m.group(i) for i in range(2, 8))
    x, y, z = float(v1), float(v2), float(v3)
    if not all(map(math.isfinite, (x, y, z))):
        return None
    if kind.startswith("rgb"):
        vals = [v * 2.55 if u == "%" else v for v, u in ((x, u1), (y, u2), (z, u3))]
        return tuple(round(min(max(v, 0), 255)) for v in vals)
    if kind.startswith("hsl"):
        return hsl_to_rgb(x, y / 100, z / 100)
    return oklch_to_rgb(x / 100 if u1 == "%" else x, y / 100 * 0.4 if u2 == "%" else y, z)


# The three tests.

class Floor:
    def __init__(self, navy_rgb):
        self.navy_rgb = navy_rgb
        self.L, self.C, _ = oklch(navy_rgb)
        self.Y = luminance(navy_rgb)

    def under(self, rgb):
        """Test 1 alone, the one that applies to pixels."""
        return oklch(rgb)[0] < self.L - FLOOR_SLACK or luminance(rgb) < self.Y

    def failures(self, rgb):
        """Return the names of the tests this opaque color fails."""
        L, C, _ = oklch(rgb)
        out = []
        if L < self.L - FLOOR_SLACK or luminance(rgb) < self.Y:
            out.append("floor")
        for under, need in DEEP:
            if L < under:
                if C < need:
                    out.append("deep")
                break
        if tuple(rgb) != (255, 255, 255):
            if C < GREY_MIN or (L < GREY_DARK[0] and C < GREY_DARK[1]):
                out.append("grey")
        return out


def read_navy(root):
    """State Blue from research/color/state.yaml, read without PyYAML."""
    with open(os.path.join(root, STATE), encoding="utf-8") as fh:
        for line in fh:
            if re.search(r"name:\s*Blue\s*,", line):
                m = re.search(r"hex:\s*\"?#([0-9a-fA-F]{6})", line)
                if m:
                    return hex_rgb(m.group(1))
    raise ValueError("no Blue hex in " + STATE)


# Scanning.

def code_only(lines):
    """Markdown: keep fenced blocks and inline code spans; blank the prose."""
    fence, out = None, []
    for line in lines:
        s = line.lstrip()
        if fence:
            if s.startswith(fence):
                fence = None
                out.append("")
            else:
                out.append(line)
            continue
        if s.startswith("```") or s.startswith("~~~"):
            fence = s[:3]
            out.append("")
            continue
        out.append(" ".join(re.findall(r"`([^`]+)`", line)))
    return out


def scan_line(text, floor, ext):
    """Yield (rule, token, detail) for one line of text."""
    def judge(token, rgb, label=None):
        fails = floor.failures(rgb)
        if label == "svg-black" or rgb == (0, 0, 0):
            fails = [label or "black"] + fails
        if fails:
            L, C, _ = oklch(rgb)
            yield ",".join(fails), token, f"L {L:.3f} C {C:.3f} Y {luminance(rgb):.4f}"

    for m in HEX_RE.finditer(text):
        digits = m.group(1)
        if (ext in ISSUE_REF_EXTS and len(digits) <= 4 and digits.isdigit()
                and text[m.start() - 1:m.start()] not in ("'", '"')):
            continue  # (#330, 2026-11-02) is an issue, "#333" is a color
        yield from judge(m.group(0), hex_rgb(digits))
    for m in FUNC_RE.finditer(text):
        rgb = func_rgb(m)
        if rgb is not None:
            yield from judge(m.group(0), rgb)
    svg_spans = []
    for m in SVG_ATTR_RE.finditer(text):
        svg_spans.append(m.span(3))
        for n in NAMES_RE.finditer(m.group(3)):
            rgb = hex_rgb(NAMED[n.group(1).lower()])
            label = "svg-black" if rgb == (0, 0, 0) and m.group(1).lower() in ("fill", "stroke") else None
            yield from judge(f'{m.group(1)}="{n.group(1)}"', rgb, label)
        hx = HEX_RE.search(m.group(3))
        if hx and hex_rgb(hx.group(1)) == (0, 0, 0) and m.group(1).lower() in ("fill", "stroke"):
            yield "svg-black", f'{m.group(1)}="{hx.group(0)}"', "black paint"
    for m in CSS_PROP_RE.finditer(text):
        if any(a <= m.start(2) < b for a, b in svg_spans):
            continue
        for n in NAMES_RE.finditer(URL_RE.sub("", m.group(2))):
            yield from judge(f"{m.group(1)}: {n.group(1)}", hex_rgb(NAMED[n.group(1).lower()]))
    for m in TAILWIND_RE.finditer(text):
        yield "tailwind", m.group(0), "black or dark grey class"
    for label, rx in DARK_RES:
        if rx.search(text):
            yield "dark-scheme", label, "no dark mode (decision 69)"
    if ext in CSS_LIKE and DOT_DARK_RE.search(text):
        yield "dark-scheme", ".dark", "no dark mode (decision 69)"


def scan_text(path, rel, floor):
    ext = os.path.splitext(rel)[1].lower()
    try:
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().split("\n")
    except UnicodeDecodeError:
        return [], [f"NOTE: {rel}: not UTF-8, not checked"]
    except FileNotFoundError:
        return [], []
    except OSError as exc:
        return [], [f"NOTE: {rel}: could not read ({exc.strerror}), not checked"]
    if ext in MARKDOWN:
        view = code_only(lines)
    else:
        view = lines
    found = []
    for n, (text, raw) in enumerate(zip(view, lines), 1):
        for rule, token, detail in scan_line(text, floor, ext):
            found.append({"path": rel, "line": n, "rule": rule, "token": token,
                          "detail": detail, "text": raw})
    return found, []


SCANNERS = {ext: scan_text for ext in TEXT_EXTS}


# Pixels (decision 82): raster mode.

def pixels(img):
    """An image's pixels as one flat sequence (Pillow 12.1 renamed getdata to get_flattened_data)."""
    get = getattr(img, "get_flattened_data", None)
    return get() if get else img.getdata()


def raster_frames(img):
    """(label, frame) for every frame: each size of an ICO, each frame of an animation, else the image."""
    ico = getattr(img, "ico", None)
    if ico is not None:
        for size in sorted(ico.sizes()):
            yield "%dx%d" % size, ico.getimage(size)
        return
    count = getattr(img, "n_frames", 1)
    for i in range(count):
        img.seek(i)
        yield (f"frame {i + 1}" if count > 1 else ""), img.copy()


def largest_patch(rgba, bad):
    """The size of the largest 8-connected group of pixels whose RGBA value is in bad."""
    w, h = rgba.size
    mask = bytearray(1 if px in bad else 0 for px in pixels(rgba))
    best, start = 0, mask.find(1)
    while start >= 0:
        mask[start], stack, size = 0, [start], 0
        while stack:
            i = stack.pop()
            size += 1
            y, x = divmod(i, w)
            for yy in (y - 1, y, y + 1):
                if 0 <= yy < h:
                    for xx in (x - 1, x, x + 1):
                        j = yy * w + xx
                        if 0 <= xx < w and mask[j]:
                            mask[j] = 0
                            stack.append(j)
        best = max(best, size)
        start = mask.find(1, start)
    return best


def measure(frame, floor):
    """Pixels, under-floor pixels, the largest under-floor patch and the mean lightness over white, for one frame."""
    rgba = frame.convert("RGBA")
    w, h = rgba.size
    bad, under, total, seen = set(), 0, 0.0, {}
    for count, px in rgba.getcolors(w * h):
        r, g, b, a = px
        if a and floor.under((r, g, b)):
            bad.add(px)
            under += count
        k = a / 255
        over_white = (r, g, b) if a == 255 else tuple(round(v * k + 255 * (1 - k)) for v in (r, g, b))
        if over_white not in seen:
            seen[over_white] = oklch(over_white)[0]
        total += seen[over_white] * count
    return {"px": w * h, "under": under, "patch": largest_patch(rgba, bad) if bad else 0, "mean_l": total / (w * h)}


def scan_raster(path, rel, floor, ground=False):
    """Findings for one image file as shipped: under-floor share and patch, and the ground test when asked."""
    from PIL import Image
    try:
        with Image.open(path) as img:
            results = [(label, measure(frame, floor)) for label, frame in raster_frames(img)]
    except FileNotFoundError:
        return [], []
    except (OSError, ValueError, SyntaxError, EOFError, Image.DecompressionBombError) as exc:
        return [], [f"NOTE: {rel}: could not read as an image ({type(exc).__name__}), not checked"]
    found = []
    for label, m in results:
        where = f" ({label})" if label else ""
        tests = (("raster-under", m["under"] / m["px"] > RASTER_SHARE, f"{m['under'] / m['px']:.3%}{where}",
                  f"{m['under']} of {m['px']} px under the floor; pass at 0.1%"),
                 ("raster-patch", m["patch"] > RASTER_PATCH, f"{m['patch']} px{where}",
                  "largest connected under-floor patch; pass at 16 px"),
                 ("raster-ground", ground and m["mean_l"] < GROUND_L, f"mean L {m['mean_l']:.3f}{where}",
                  "an image behind text; pass at 0.70"))
        found += [{"path": rel, "line": 0, "rule": rule, "token": token, "detail": detail, "text": ""}
                  for rule, failed, token, detail in tests if failed]
    return found, []


def scan_video(path, rel, floor):
    if not os.path.exists(path):
        return [], []
    return [], [f"NOTE: {rel}: video, frames not checked here (tools/grade_clips.py --check, with ffmpeg)"]


def raster_scanners(ground):
    table = {ext: (lambda p, r, f: scan_raster(p, r, f, ground)) for ext in RASTER_EXTS}
    table.update({ext: scan_video for ext in VIDEO_EXTS})
    return table


def scanner_for(rel, table=None):
    base = os.path.basename(rel).lower()
    ext = os.path.splitext(base)[1]
    if rel.replace(os.sep, "/") in SELF or base.endswith(".min.js") or base.endswith(".min.css"):
        return None
    return (SCANNERS if table is None else table).get(ext)


def load_exempt(root):
    path = os.path.join(root, EXEMPT)
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    rows = data["exceptions"]
    for row in rows:
        kind = row.get("kind", "text")
        if kind not in KINDS:
            raise ValueError(f"kind is one of {', '.join(KINDS)}: {row}")
        if kind in IMAGE_KINDS:
            # An outside logo or a photo of a real person, kept as it is (decisions 75 and 98): a raster file, named
            # by its literal path, one file per row, with the reason and the decision that keep it. No glob, so no
            # row can reach the art we design (logo/, dist/crests/ and the like); no pattern: a raster finding has no line.
            if not all(isinstance(row.get(k), str) and row[k] for k in ("path", "reason", "decision")):
                raise ValueError(f"{kind} exception needs path, reason and decision: {row}")
            if "pattern" in row or "scope" in row:
                raise ValueError(f"{kind} exception takes no pattern or scope: {row}")
            if any(c in row["path"] for c in "*?[]"):
                raise ValueError(f"{kind} exception path must be one literal file, with no wildcard: {row}")
            if not row["path"].lower().endswith(RASTER_EXT):
                raise ValueError(f"{kind} exception path must name a raster file: {row}")
            if row["decision"] not in IMAGE_DECISIONS[kind]:
                raise ValueError(f"{kind} exception decision must be {' or '.join(IMAGE_DECISIONS[kind])}: {row}")
            continue
        if not all(isinstance(row.get(k), str) and row[k] for k in ("path", "pattern", "reason")):
            raise ValueError(f"exception needs path, pattern and reason: {row}")
        if row.get("scope", "line") not in ("line", "file"):
            raise ValueError(f"scope is line or file: {row}")
    return rows


def exempted(finding, rows, file_text):
    """Line scope: the finding's line holds the pattern. File scope: the file holds it. An image kind: any raster finding in a file its path names."""
    for r in rows:
        if not fnmatch.fnmatchcase(finding["path"], r["path"]):
            continue
        if r.get("kind", "text") in IMAGE_KINDS:
            if finding["line"] == 0:
                return True
            continue
        hay = file_text if r.get("scope") == "file" else finding["text"]
        if r["pattern"] in hay:
            return True
    return False


def scan(root, paths, floor, rows, table=None):
    """Return (findings, exempt_count, notes)."""
    findings, notes, skipped = [], [], 0
    for rel in paths:
        fn = scanner_for(rel, table)
        if fn is None:
            continue
        got, nn = fn(os.path.join(root, rel), rel, floor)
        notes += nn
        whole = (_read(os.path.join(root, rel)) or "") if got and rows and table is None else ""
        for f in got:
            if exempted(f, rows, whole):
                skipped += 1
            else:
                findings.append(f)
    return findings, skipped, notes


def git_paths(root):
    out = subprocess.run(["git", "-C", root, "ls-files", "-z", "-co", "--exclude-standard", "--", *SHIPPED],
                         capture_output=True, check=True)
    return sorted(p for p in out.stdout.decode("utf-8", "surrogateescape").split("\0") if p)


def walk_paths(root):
    out = []
    for d, dirs, files in os.walk(root):
        dirs[:] = sorted(x for x in dirs if x not in (".git", "node_modules"))
        out += [os.path.relpath(os.path.join(d, f), root) for f in sorted(files)]
    return out


def report(findings, skipped, notes, label):
    per = {}
    for f in findings:
        where = f"{f['path']}:{f['line']}" if f["line"] else f["path"]
        print(f"{where}: {f['rule']}: {f['token']} ({f['detail']})")
        per[f["path"]] = per.get(f["path"], 0) + 1
    for line in notes:
        print(line)
    if per:
        print("check_ink: findings per file")
        for p in sorted(per):
            print(f"  {per[p]:5d}  {p}")
    print(f"check_ink: {len(findings)} finding(s) in {len(per)} file(s), {skipped} exempt, "
          f"{len(notes)} file(s) not checked ({label})")


def check_exempt(root):
    """Contract test: every exception's file exists and still contains its pattern."""
    try:
        rows = load_exempt(root)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print(f"check_ink --check-exempt: could not read {EXEMPT}: {exc}")
        return 3
    broken, unread, listed = [], [], git_or_walk(root)
    for r in rows:
        matches = [p for p in listed if fnmatch.fnmatchcase(p, r["path"])]
        if not matches:
            broken.append(f"{r['path']}: no such file")
            continue
        if r.get("kind", "text") in IMAGE_KINDS:
            continue  # a raster file has no pattern to find; its literal path still naming a file is the contract
        texts = [_read(os.path.join(root, p)) for p in matches]
        if any(t is not None and r["pattern"] in t for t in texts):
            continue
        if None in texts:
            unread.append(r["path"])
        else:
            broken.append(f"{r['path']}: pattern {r['pattern']!r} not found")
    for b in broken:
        print(f"check_ink --check-exempt: stale exception: {b}")
    for u in unread:
        print(f"check_ink --check-exempt: NOTE: {u}: could not read, not checked")
    print(f"check_ink --check-exempt: {len(rows)} exception(s), {len(broken)} stale, {len(unread)} not checked")
    return 1 if broken else (3 if unread else 0)


def git_or_walk(root):
    try:
        out = subprocess.run(["git", "-C", root, "ls-files", "-z", "-co", "--exclude-standard"],
                             capture_output=True, check=True)
        return [p for p in out.stdout.decode("utf-8", "surrogateescape").split("\0") if p]
    except (OSError, subprocess.CalledProcessError):
        return walk_paths(root)


def _read(path):
    """File text, or None when it cannot be read."""
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return None


# Self-test.

BAD = {  # the plan's section 6 lists, by the test that catches each
    "floor": ["#000", "#000A33", "#131A33", "#0d1117", "#1a1a2e", "#37000D", "#2B1D12", "#001049", "#06007E"],
    "deep": ["#3B1F0B", "#2C2F36", "#333", "#444"],
    "grey": ["#555", "#595959", "#545B6B", "#666", "#888", "#CCC", "#EEE"],
}
CLEAN = [  # the Prism palette, navy, white, panels, text-dim and border
    "#FEEFEF", "#FD7276", "#DE565D", "#C3002F", "#FEF0E9", "#FF9B5A", "#D26600", "#9A4901",
    "#FAF3DD", "#FFD100", "#9E8107", "#786101", "#E8F9E7", "#75E07C", "#269836", "#03791F",
    "#DDFAFA", "#14DFE0", "#059394", "#067272", "#EBF5FE", "#71BFFF", "#0689D7", "#0568A4",
    "#F4F1FF", "#B296FF", "#926FE3", "#6D47B8", "#FFFFFF", "#001970", "#F2F4F8", "#E3E9ED",
    "#E6E8F1", "#384C8F", "#6675A9",
]
BAD_LINES = {  # one line each, the rule it must raise
    ".box { color: black; }": "black",
    "a { box-shadow: 0 1px 2px rgba(0,0,0,.2) }": "black",
    "a { box-shadow: 0 1px 2px rgb(0 0 0 / 12%) }": "black",
    "p { color: hsl(0, 0%, 20%) }": "deep",
    "p { color: oklch(0.2 0.01 250) }": "floor",
    '<path fill="black" d="M0"/>': "svg-black",
    '<path stroke="#000" d="M0"/>': "svg-black",
    '<div class="text-black p-4">': "tailwind",
    '<div class="hover:bg-gray-900/50">': "tailwind",
    '<div class="bg-slate-800">': "tailwind",
    "@media (prefers-color-scheme: dark) { }": "dark-scheme",
    '[data-theme="dark"] .x { }': "dark-scheme",
    ":root { color-scheme: light dark; }": "dark-scheme",
    "html.dark body { }": "dark-scheme",
    "  night: '#000A33'": "floor",
    '"ink": "#0d111780"': "floor",
    "  ground: '#333'": "deep",
}
CLEAN_LINES = [
    "a { color: #001970; box-shadow: 0 2px 4px rgba(0, 25, 112, 0.12) }",
    ":root { color-scheme: only light; }",
    '<path fill="#C3002F" stroke="white"/>',
    "Paul wrote that black is where the light isn't.",  # prose: no color property
    "See Colorado-Startups/space-peak#156 and https://x.org/#abc",
    "&#333; is an entity, not a color",
    "--c-on-black-name: var(--c-navy);",
    '<div class="text-navy bg-gray-100">',
    "const darkMode = false; theme.dark = 0;",
    "# Lengths (#330, 2026-11-02): see #203 too",
    "a { color: rgb(1e999, 0, 0) }",
    ".hero { background: url(img/black.png) center; }",
]
MD_SAMPLE = "Prose says #333 and color: black here.\n`#06007E` is quoted in code.\n```css\na { color: #444 }\n```\n"


def _image_kind_cases(d):
    """The two image kinds (decisions 75 and 98): the rows load only with a reason and a decision, they exempt raster
    findings alone, and the contract test goes stale when their file is gone. Works in the temp dir d."""
    errors = []
    ok = {"path": "p/a.png", "kind": "real-person-photo", "decision": "98", "reason": "test"}
    logo = {**ok, "kind": "third-party-logo", "decision": "75"}
    avatar = {**ok, "kind": "frozen-character-avatar", "decision": "150"}
    bad = {
        "no reason": {**ok, "reason": ""},
        "no decision": {k: v for k, v in ok.items() if k != "decision"},
        "decision x": {**ok, "decision": "x"},
        "photo under 75": {**ok, "decision": "75"},
        "logo under 12": {**logo, "decision": "12"},
        "avatar under 98": {**avatar, "decision": "98"},
        "avatar wildcard": {**avatar, "path": "dist/avatars/*.png"},
        "bare wildcard": {**ok, "path": "*"},
        "every png": {**ok, "path": "*.png"},
        "every png deep": {**ok, "path": "**/*.png"},
        "a folder of pngs": {**ok, "path": "logo/*.png"},
        "a character class": {**ok, "path": "p/[a].png"},
        "not a raster": {**ok, "path": "p/a.css"},
        "a pattern": {**ok, "pattern": "x"},
        "unknown kind": {**ok, "kind": "poster"},
    }
    for label, row in [("good photo", ok), ("good logo", logo), ("good avatar", avatar), *bad.items()]:
        with open(os.path.join(d, EXEMPT), "w", encoding="utf-8") as fh:
            json.dump({"exceptions": [row]}, fh)
        try:
            load_exempt(d)
            loaded = True
        except ValueError:
            loaded = False
        if loaded != label.startswith("good"):
            errors.append(f"image kind row ({label}) loaded: {loaded}")
    raster = {"path": "p/a.png", "line": 0, "text": ""}
    text = {"path": "p/a.png", "line": 3, "text": "#000"}
    for row in (ok, logo, avatar):
        if not exempted(raster, [row], ""):
            errors.append(f"{row['kind']} should exempt a raster finding")
        if exempted(text, [row], ""):
            errors.append(f"{row['kind']} must not exempt a text finding")
        if exempted({**raster, "path": "q/a.png"}, [row], ""):
            errors.append(f"{row['kind']} must not exempt a file its path does not name")
    os.makedirs(os.path.join(d, "p"), exist_ok=True)
    with open(os.path.join(d, EXEMPT), "w", encoding="utf-8") as fh:
        json.dump({"exceptions": [ok]}, fh)
    with open(os.path.join(d, "p", "a.png"), "wb") as fh:
        fh.write(b"\x89PNG")
    sink = open(os.devnull, "w")
    old, sys.stdout = sys.stdout, sink
    try:
        present = check_exempt(d)
        os.remove(os.path.join(d, "p", "a.png"))
        gone = check_exempt(d)
    finally:
        sys.stdout = old
        sink.close()
    if (present, gone) != (0, 1):
        errors.append(f"image kind contract test codes {(present, gone)}, want (0, 1)")
    return errors


def self_test():
    floor = Floor(hex_rgb("001970"))
    errors = []
    for test, colors in BAD.items():
        for c in colors:
            if test not in floor.failures(hex_rgb(c[1:])):
                errors.append(f"{c} should fail {test}, got {floor.failures(hex_rgb(c[1:]))}")
    for c in CLEAN:
        if floor.failures(hex_rgb(c[1:])):
            errors.append(f"{c} should pass, got {floor.failures(hex_rgb(c[1:]))}")
    for line, rule in BAD_LINES.items():
        rules = [r for got in scan_line(line, floor, ".yaml" if line.startswith("  ") else ".css")
                 for r in got[0].split(",")]
        if rule not in rules:
            errors.append(f"line {line!r} should raise {rule}, got {rules}")
    for line in CLEAN_LINES:
        got = list(scan_line(line, floor, ".yaml" if line.startswith("#") else ".css"))
        if got:
            errors.append(f"clean line {line!r} raised {got}")
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, "research", "color"))
        os.makedirs(os.path.join(d, "tools"))
        with open(os.path.join(d, STATE), "w", encoding="utf-8") as fh:
            fh.write('primary:\n  - {name: Blue, pms: 2748C, hex: "#001970"}\n')
        files = {"a.md": MD_SAMPLE, "b.css": "a { color: #111 }\nb { color: #222 }\n",
                 "h.yaml": "# History\nold: '#000'\n",
                 "c.png": "#000", "d.min.js": "a{color:#000}"}
        for name, text in files.items():
            with open(os.path.join(d, name), "w", encoding="utf-8") as fh:
                fh.write(text)
        with open(os.path.join(d, "e.css"), "wb") as fh:
            fh.write(b"a { color: #000 } /* caf\xe9 */\n")
        rows = [{"path": "b.css", "pattern": "#222", "reason": "test"},
                {"path": "h*.yaml", "pattern": "# History", "scope": "file", "reason": "test"}]
        with open(os.path.join(d, EXEMPT), "w", encoding="utf-8") as fh:
            json.dump({"exceptions": rows}, fh)
        if read_navy(d) != (0, 25, 112):
            errors.append("read_navy did not find #001970")
        found, skipped, notes = scan(d, sorted(files) + ["e.css", "gone.css"], floor, load_exempt(d))
        where = sorted((f["path"], f["line"]) for f in found)
        if where != [("a.md", 2), ("a.md", 4), ("b.css", 1)] or skipped != 2 or len(notes) != 1:
            errors.append(f"file scan wrong: {where}, exempt {skipped}, notes {notes}")
        with open(os.path.join(d, "dummy.txt"), "w"):
            pass
        sink = open(os.devnull, "w")
        old, sys.stdout = sys.stdout, sink
        try:
            good = check_exempt(d)
            with open(os.path.join(d, "b.css"), "w", encoding="utf-8") as fh:
                fh.write("b { color: #001970 }\n")
            stale = check_exempt(d)
            os.remove(os.path.join(d, "b.css"))
            gone = check_exempt(d)
        finally:
            sys.stdout = old
            sink.close()
        if (good, stale, gone) != (0, 1, 1):
            errors.append(f"contract test codes {(good, stale, gone)}, want (0, 1, 1)")
        errors += _image_kind_cases(d)
    for e in errors:
        print("check_ink self-test:", e)
    total = sum(map(len, BAD.values())) + len(CLEAN) + len(BAD_LINES) + len(CLEAN_LINES)
    print("check_ink self-test:", "pass" if not errors else f"FAIL ({len(errors)})", f"({total} samples)")
    return 0 if not errors else 1


def raster_self_test():
    """Synthetic images, written to disk and read back as shipped, each with the raster rules it must raise."""
    from PIL import Image
    floor, errors = Floor(hex_rgb("001970")), []
    for rgb, under in (((0, 25, 112), False), ((0, 29, 125), False), ((6, 0, 126), True), ((0, 0, 0), True)):
        if floor.under(rgb) != under:
            errors.append(f"{rgb} under the floor should be {under}")

    def canvas(size=(200, 200), color=(255, 255, 255), mode="RGB"):
        return Image.new(mode, size, color)
    cases = {}  # name: (image, ground test, rules it must raise)
    img = canvas()
    img.paste((0, 0, 0), (10, 10, 14, 14))
    cases["patch16.png"] = (img, False, set())                       # 16 px, 0.04%: passes both
    img = canvas()
    img.paste((0, 0, 0), (10, 10, 15, 14))
    cases["patch20.png"] = (img, False, {"raster-patch"})            # 20 px, 0.05%
    img = canvas()
    for i in range(50):
        img.putpixel((4 * (i % 25) + 2, 4 * (i // 25) + 2), (0, 0, 0))
    cases["scatter.png"] = (img, False, {"raster-under"})            # 50 lone pixels, 0.125%
    img = canvas()
    for i in range(17):
        img.putpixel((20 + i, 20 + i), (0, 0, 0))
    cases["diagonal.png"] = (img, False, {"raster-patch"})           # 17 px touching only at corners
    cases["navy.png"] = (canvas((50, 50), (0, 25, 112)), False, set())
    cases["violet.png"] = (canvas((50, 50), (6, 0, 126)), False, {"raster-under", "raster-patch"})
    cases["clear.png"] = (canvas((50, 50), (0, 0, 0, 0), "RGBA"), False, set())
    cases["shadow.png"] = (canvas((50, 50), (0, 0, 0, 128), "RGBA"), False, {"raster-under", "raster-patch"})
    cases["white.png"] = (canvas((50, 50)), True, set())
    cases["grey.png"] = (canvas((50, 50), (119, 119, 119)), True, {"raster-ground"})
    img = canvas()
    img.paste((0, 0, 0), (40, 40, 70, 70))
    cases["block.jpg"] = (img, False, {"raster-under", "raster-patch"})
    errors += _raster_cases(cases, floor)
    for e in errors:
        print("check_ink --raster self-test:", e)
    print("check_ink --raster self-test:", "pass" if not errors else f"FAIL ({len(errors)})",
          f"({len(cases) + 6} samples)")
    return 0 if not errors else 1


def _raster_cases(cases, floor):
    from PIL import Image
    errors = []
    with tempfile.TemporaryDirectory() as d:
        for name, (img, _, _) in cases.items():
            img.save(os.path.join(d, name), quality=92) if name.endswith(".jpg") else img.save(os.path.join(d, name))
        big = Image.new("RGB", (32, 32), (255, 255, 255))
        big.paste((0, 0, 0), (4, 4, 12, 12))
        big.save(os.path.join(d, "icon.ico"), sizes=[(16, 16), (32, 32)],
                 append_images=[Image.new("RGB", (16, 16), (255, 255, 255))])
        with open(os.path.join(d, "clip.mp4"), "wb") as fh:
            fh.write(b"\0\0\0\x18ftypmp42")
        with open(os.path.join(d, "broken.png"), "wb") as fh:
            fh.write(b"not an image")
        for ground in (False, True):
            names = [n for n, (_, g, _) in cases.items() if g == ground]
            if not ground:
                names += ["icon.ico", "clip.mp4", "broken.png"]
            found, _, notes = scan(d, names, floor, [], raster_scanners(ground))
            for name in names:
                got = {f["rule"] for f in found if f["path"] == name}
                want = cases[name][2] if name in cases else (
                    {"raster-under", "raster-patch"} if name == "icon.ico" else set())
                if got != want:
                    errors.append(f"{name} raised {sorted(got)}, want {sorted(want)}")
            if not ground:
                icon = [f["token"] for f in found if f["path"] == "icon.ico"]
                if not icon or not all("32x32" in t for t in icon):
                    errors.append(f"icon.ico findings should name the 32x32 frame alone: {icon}")
                if len(notes) != 2 or not any("clip.mp4" in n for n in notes):
                    errors.append(f"the video and the broken file should each be a note: {notes}")
        # A real person's photo kept as it is (decision 98): its rows exempt its raster findings, and no other file's.
        Image.new("RGB", (50, 50), (0, 0, 0)).save(os.path.join(d, "person.png"))
        row = {"path": "person.png", "kind": "real-person-photo", "decision": "98", "reason": "test"}
        found, skipped, _ = scan(d, ["person.png", "icon.ico"], floor, [row], raster_scanners(False))
        if skipped < 1 or any(f["path"] == "person.png" for f in found) or not any(f["path"] == "icon.ico" for f in found):
            errors.append(f"photo exception should clear person.png and only it: {len(found)} found, {skipped} exempt")
    return errors


def main(argv):
    args = argv[1:]
    if args == ["--self-test"]:
        return self_test()
    if args == ["--check-exempt"]:
        return check_exempt(ROOT)
    raster = "--raster" in args
    args = [a for a in args if a != "--raster"]
    usage = ("usage: check_ink.py [--dir DIR] [--block] | --self-test | --check-exempt\n"
             "       check_ink.py --raster [--block] [--ground] [--dir DIR | PATH...] | --raster --self-test")
    if raster:
        try:
            import PIL  # noqa: F401
        except ImportError:
            print("check_ink --raster: Pillow is missing; could not check")
            return 3
        if args == ["--self-test"]:
            return raster_self_test()
    block, ground, target, given = False, False, None, []
    while args:
        a = args.pop(0)
        if a == "--block":
            block = True
        elif a == "--ground" and raster:
            ground = True
        elif a == "--dir" and args:
            target = args.pop(0)
        elif raster and not a.startswith("--"):
            given.append(a)
        else:
            print(usage, file=sys.stderr)
            return 2
    if target and given:
        print(usage, file=sys.stderr)
        return 2
    try:
        floor = Floor(read_navy(ROOT))
    except (OSError, ValueError) as exc:
        print(f"check_ink: could not read navy: {exc}")
        return 3
    try:
        if given:
            missing = [p for p in given if not os.path.exists(p)]
            if missing:
                print(f"check_ink: no such file or directory: {', '.join(missing)}", file=sys.stderr)
                return 2
            root, rows = ".", []
            paths = [q for p in given for q in ([os.path.join(p, r) for r in walk_paths(p)] if os.path.isdir(p) else [p])]
        elif target:
            if not os.path.isdir(target):
                print(f"check_ink: no such directory: {target}", file=sys.stderr)
                return 2
            root, paths, rows = target, walk_paths(target), load_exempt(target)
        else:
            root, paths, rows = ROOT, git_paths(ROOT), load_exempt(ROOT)
    except (OSError, subprocess.CalledProcessError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print(f"check_ink: could not list files or exceptions: {exc}")
        return 3
    try:
        findings, skipped, notes = scan(root, paths, floor, rows, raster_scanners(ground) if raster else None)
    except Exception as exc:  # a crash is "could not check", never a finding (fail open)
        print(f"check_ink: could not check: {type(exc).__name__}: {exc}")
        return 3
    report(findings, skipped, notes, ("raster, " if raster else "") + ("block" if block else "warn mode, exit 0"))
    return 1 if block and findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
