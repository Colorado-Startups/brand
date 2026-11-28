#!/usr/bin/env python3
"""The navy point: a toe curve, the last step before a picture is encoded (decision 82).

Navy #001970 (State Blue) is the darkest color anywhere (decision 68). For photos, paintings and clips, a tone at
OKLab lightness 0.30 or above never changes. A darker tone is lifted to 0.30, a hair above navy's 0.277, and its
a and b blend toward navy's by depth: t = 1 - L / 0.30, toward navy's a and b scaled by 0.30 / navy's lightness.
Black lands on navy's hue at 0.30 (#001D7D). Skin tones such as #A66A4C, #5C3A2A and #4A2E22 sit above 0.30 and
do not move; black hair #1C1410 becomes the deep slate navy #252C45.

  navy_point.py FILE...            grade in place: PNG and ICO stay lossless; JPEG is re-encoded at quality 92 with
                                   its own progressive and chroma settings; every metadata chunk or segment (the
                                   XMP that carries the AI-made label and photo credit) is copied byte for byte.
                                   A PNG or ICO with no pixel to move is left as it is
  navy_point.py --flat FILE...     for flat files drawn in token colors (an icon in State Blue and white): a pixel
                                   under the floor, such as a resize's ringing, becomes navy itself and nothing else
                                   moves. The toe would lift State Blue #001970 to #022078 (decision 82)
  navy_point.py --out DIR ...      write the graded files under DIR, at the same relative paths
  navy_point.py --self-test        the plan's sample colors, an 18-level RGB grid, the flat clamp, a JPEG round
                                   trip and metadata

Navy is read from research/color/state.yaml (Blue), as tools/check_ink.py reads it. Needs Pillow.
Exit: 0 done (or self-test pass), 1 self-test failure, 2 usage error or a file it cannot grade, 3 could not run
(no Pillow, navy unreadable).
"""
import io
import math
import os
import struct
import sys
import tempfile

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)  # this folder, for check_ink's color math; run with python3 -I like every check here
import check_ink  # noqa: E402

ROOT = check_ink.ROOT
TOE = 0.30          # OKLab lightness at or above which nothing changes
JPEG_QUALITY = 92
SETTLE_ROUNDS = 6   # JPEG: encode again at most this many times, lifting what the encoder pushed under the floor
SETTLE_MARGIN = 0.01


class NavyPoint:
    """The curve for one navy, with a cache: a picture has far fewer colors than pixels. flat: the clamp instead."""

    def __init__(self, navy_rgb, flat=False):
        L, C, H = check_ink.oklch(navy_rgb)
        scale = TOE / L
        self.target = (C * math.cos(math.radians(H)) * scale, C * math.sin(math.radians(H)) * scale)
        self.navy, self.flat, self.floor, self.cache = tuple(navy_rgb), flat, check_ink.Floor(navy_rgb), {}

    def rgb(self, rgb):
        """The graded sRGB triple for one sRGB triple."""
        out = self.cache.get(rgb)
        if out is None:
            L, C, H = check_ink.oklch(rgb)
            if self.flat:
                out = self.navy if self.floor.under(rgb) else rgb
            elif L >= TOE:
                out = rgb
            else:
                t = 1 - L / TOE
                a = C * math.cos(math.radians(H)) * (1 - t) + self.target[0] * t
                b = C * math.sin(math.radians(H)) * (1 - t) + self.target[1] * t
                out = check_ink.oklch_to_rgb(TOE, math.hypot(a, b), math.degrees(math.atan2(b, a)))
            self.cache[rgb] = out
        return out

    def image(self, img):
        """A graded copy of a Pillow image, RGB or RGBA (alpha kept; a fully transparent pixel is not seen, so it
        stays as it is). Grey and palette images come back in color."""
        from PIL import Image
        has_alpha = img.mode in ("RGBA", "LA", "PA") or (img.mode == "P" and "transparency" in img.info)
        src = img.convert("RGBA" if has_alpha else "RGB")
        colors = src.getcolors(src.size[0] * src.size[1])
        moved = {}
        for _, px in colors:
            if has_alpha and px[3] == 0:
                continue
            rgb = px[:3]
            out = self.rgb(rgb)
            if out != rgb:
                moved[px] = out + px[3:]
        if not moved:
            return src
        data = [moved.get(px, px) for px in check_ink.pixels(src)]
        dst = Image.new(src.mode, src.size)
        dst.putdata(data)
        return dst


# Metadata carried over byte for byte.

PNG_SIG = b"\x89PNG\r\n\x1a\n"
PNG_PIXEL_CHUNKS = {b"IHDR", b"PLTE", b"tRNS", b"IDAT", b"IEND"}


def png_chunks(raw):
    """[(type, whole chunk bytes)] of a PNG."""
    if raw[:8] != PNG_SIG:
        raise ValueError("not a PNG")
    out, i = [], 8
    while i + 8 <= len(raw):
        n = struct.unpack(">I", raw[i:i + 4])[0]
        out.append((raw[i + 4:i + 8], raw[i:i + 12 + n]))
        i += 12 + n
    return out


def png_meta(raw):
    """Every chunk that is not pixels: text (the XMP iTXt), color profile, density."""
    return [c for t, c in png_chunks(raw) if t not in PNG_PIXEL_CHUNKS]


def png_with_meta(new, meta):
    """The new PNG's pixel chunks, with the old file's metadata chunks right after IHDR."""
    chunks = [c for t, c in png_chunks(new) if t in PNG_PIXEL_CHUNKS]
    return PNG_SIG + chunks[0] + b"".join(meta) + b"".join(chunks[1:])


def jpeg_head(raw):
    """(APPn and COM segments as bytes, offset where the rest begins) of a JPEG."""
    if raw[:2] != b"\xff\xd8":
        raise ValueError("not a JPEG")
    segs, i = [], 2
    while i + 4 <= len(raw) and raw[i] == 0xFF and (0xE0 <= raw[i + 1] <= 0xEF or raw[i + 1] == 0xFE):
        n = struct.unpack(">H", raw[i + 2:i + 4])[0]
        segs.append(raw[i:i + 2 + n])
        i += 2 + n
    return segs, i


def jpeg_with_meta(new, meta):
    """The new JPEG's tables and scans, behind the old file's APPn and COM segments (JFIF, XMP, ICC)."""
    _, rest = jpeg_head(new)
    return b"\xff\xd8" + b"".join(meta) + new[rest:]


def _moved(before, after):
    return sum(1 for a, b in zip(check_ink.pixels(before.convert(after.mode)), check_ink.pixels(after)) if a != b)


def grade_bytes(raw, curve):
    """(graded file bytes, pixels moved) for a PNG, JPEG or ICO, metadata kept. Lossless and unmoved: raw as is."""
    from PIL import Image, JpegImagePlugin
    img = Image.open(io.BytesIO(raw))
    buf = io.BytesIO()
    if img.format == "ICO":
        frames = {size: img.ico.getimage(size) for size in img.ico.sizes()}
        graded = {size: curve.image(f) for size, f in frames.items()}
        moved = sum(_moved(frames[s], graded[s]) for s in frames)
        if not moved:
            return raw, 0
        sizes = sorted(graded)
        graded[sizes[-1]].save(buf, "ICO", sizes=sizes, append_images=[graded[s] for s in sizes[:-1]])
        return buf.getvalue(), moved
    if getattr(img, "n_frames", 1) > 1:
        raise ValueError("animated images are not handled; grade each frame where it is made")
    img.load()
    graded = curve.image(img)
    moved = _moved(img, graded)
    if img.format == "PNG":
        if not moved:
            return raw, 0
        graded.save(buf, "PNG", optimize=True)
        return png_with_meta(buf.getvalue(), png_meta(raw)), moved
    if img.format == "JPEG":
        opts = {"quality": JPEG_QUALITY, "optimize": True, "progressive": bool(img.info.get("progressive"))}
        sampling = JpegImagePlugin.get_sampling(img)
        if sampling in (0, 1, 2):
            opts["subsampling"] = sampling
        jpg, _ = settle_jpeg(graded.convert("RGB"), opts, curve.floor)
        return jpeg_with_meta(jpg, jpeg_head(raw)[0]), moved
    raise ValueError(f"{img.format} is not handled (PNG, JPEG and ICO are)")


def settle_jpeg(img, opts, floor):
    """(JPEG bytes, rounds). Encode; where the encoder pushed a pixel under the floor, lift that pixel by the
    lightness it lost plus SETTLE_MARGIN, and encode again, up to SETTLE_ROUNDS times. At quality 92 a dark,
    colorful tone can lose more than the toe's margin to the chroma error, at edges; this keeps the file as
    shipped over the floor without lifting the whole picture."""
    from PIL import Image
    work, cache = img.copy(), {}
    for rounds in range(1, SETTLE_ROUNDS + 1):
        buf = io.BytesIO()
        work.save(buf, "JPEG", **opts)
        dec = Image.open(io.BytesIO(buf.getvalue())).convert("RGB")
        bad = set()
        for _, px in dec.getcolors(dec.size[0] * dec.size[1]):
            if px not in cache:
                cache[px] = floor.under(px)
            if cache[px]:
                bad.add(px)
        if not bad:
            break
        data = list(check_ink.pixels(work))
        for i, d in enumerate(check_ink.pixels(dec)):
            if d in bad:
                data[i] = lift(data[i], d)
        work.putdata(data)
    return buf.getvalue(), rounds


def lift(sent, back):
    """The settle's one step, for one pixel: sent is what went to the encoder, back what came out under the floor.
    sent is lifted by the lightness it lost plus SETTLE_MARGIN, its chroma and hue kept. tools/grade_clips.py uses it
    for every frame of a clip."""
    L, C, H = check_ink.oklch(sent)
    lost = max(0.0, L - check_ink.oklch(back)[0])
    return check_ink.oklch_to_rgb(L + lost + SETTLE_MARGIN, C, H)


def grade_file(path, curve, dest=None):
    """Grade one file into dest (default: in place, through a temporary file). Returns pixels moved."""
    with open(path, "rb") as fh:
        raw = fh.read()
    out, moved = grade_bytes(raw, curve)
    dest = dest or path
    if out is raw and os.path.abspath(dest) == os.path.abspath(path):
        return 0
    os.makedirs(os.path.dirname(os.path.abspath(dest)), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(dest)), suffix=".tmp")
    with os.fdopen(fd, "wb") as fh:
        fh.write(out)
    os.replace(tmp, dest)
    return moved


# Self-test.

SAMPLES = {"000000": "001D7D", "A66A4C": "A66A4C", "5C3A2A": "5C3A2A", "4A2E22": "4A2E22"}
ABOUT = {"1C1410": "252C45"}  # within 2 levels a channel
FLAT = {"000C68": "001970", "000000": "001970", "011A71": "011A71", "001970": "001970", "FFFFFF": "FFFFFF"}
XMP = (b'<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
       b'<rdf:Description rdf:about="" xmlns:Iptc4xmpExt="http://iptc.org/std/Iptc4xmpExt/2008-02-29/" '
       b'Iptc4xmpExt:DigitalSourceType="http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia"/>'
       b"</rdf:RDF></x:xmpmeta>")


def self_test():
    navy = check_ink.hex_rgb("001970")
    floor, curve, flat, errors = check_ink.Floor(navy), NavyPoint(navy), NavyPoint(navy, flat=True), []
    for table, fn, near in ((SAMPLES, curve, 0), (ABOUT, curve, 2), (FLAT, flat, 0)):
        for src, want in table.items():
            got = fn.rgb(check_ink.hex_rgb(src))
            if max(abs(x - y) for x, y in zip(got, check_ink.hex_rgb(want))) > near:
                errors.append(f"#{src} should become {'about ' if near else ''}#{want}" + (
                    " (flat)" if fn is flat else "") + ", got #%02X%02X%02X" % got)
    levels = [round(i * 255 / 17) for i in range(18)]
    grid = [(r, g, b) for r in levels for g in levels for b in levels]
    moved = 0
    for rgb in grid:
        out = curve.rgb(rgb)
        if floor.under(out):
            errors.append(f"{rgb} graded to {out}, under the floor")
        if out != rgb:
            moved += 1
            if check_ink.oklch(rgb)[0] >= TOE:
                errors.append(f"{rgb} is at or above {TOE} and should not move")
        if floor.under(flat.rgb(rgb)):
            errors.append(f"{rgb} clamped to {flat.rgb(rgb)}, under the floor")
    if not 0 < moved < len(grid) * 0.05:
        errors.append(f"{moved} of {len(grid)} grid colors moved; the toe should touch only the darkest few")
    errors += _file_tests(curve, flat, floor)
    for e in errors:
        print("navy_point self-test:", e)
    print("navy_point self-test:", "pass" if not errors else f"FAIL ({len(errors)})",
          f"({len(SAMPLES) + len(ABOUT) + len(FLAT)} samples, {len(grid)} grid colors of which {moved} move, 4 files, stripes)")
    return 0 if not errors else 1


def _file_tests(curve, flat, floor):
    """As shipped: black graded and encoded at quality 92 clears the floor, metadata survives byte for byte, an
    ICO is graded frame by frame, and a lossless file with nothing to move is left as it was."""
    from PIL import Image
    from PIL.PngImagePlugin import PngInfo
    errors = []
    with tempfile.TemporaryDirectory() as d:
        art = Image.new("RGB", (64, 48), (250, 240, 220))
        art.paste((0, 0, 0), (8, 8, 40, 40))
        art.paste((28, 20, 16), (40, 8, 60, 40))
        info = PngInfo()
        info.add_itxt("XML:com.adobe.xmp", XMP.decode())
        png, jpg, ico, keep = (os.path.join(d, n) for n in ("a.png", "b.jpg", "c.ico", "d.png"))
        art.save(png, "PNG", pnginfo=info)
        raw = _jpeg(art, 86)
        seg = b"http://ns.adobe.com/xap/1.0/\x00" + XMP
        jfif_end = 4 + struct.unpack(">H", raw[4:6])[0]
        with open(jpg, "wb") as fh:
            fh.write(raw[:jfif_end] + b"\xff\xe1" + struct.pack(">H", len(seg) + 2) + seg + raw[jfif_end:])
        icon = Image.new("RGB", (32, 32), (0, 25, 112))
        icon.paste((255, 255, 255), (8, 8, 24, 24))
        icon.paste((0, 10, 100), (6, 6, 8, 26))  # a resize's ringing, darker than navy
        icon.save(ico, sizes=[(16, 16), (32, 32)], append_images=[Image.new("RGB", (16, 16), (0, 25, 112))])
        Image.new("RGB", (8, 8), (0, 25, 112)).save(keep, "PNG", pnginfo=info)
        before = {p: open(p, "rb").read() for p in (png, jpg, ico, keep)}
        out = os.path.join(d, "out")
        for p, fn in ((png, curve), (jpg, curve), (ico, flat), (keep, flat)):
            grade_file(p, fn, os.path.join(out, os.path.basename(p)))
        after = {p: open(os.path.join(out, os.path.basename(p)), "rb").read() for p in before}
        for p, meta in ((png, png_meta), (jpg, lambda r: jpeg_head(r)[0])):
            if meta(before[p]) != meta(after[p]) or XMP not in after[p]:
                errors.append(f"{os.path.basename(p)}: metadata changed")
        for p in (png, jpg, ico):
            with Image.open(io.BytesIO(after[p])) as img:
                frames = [img.ico.getimage(s) for s in img.ico.sizes()] if p == ico else [img]
                for f in frames:
                    if any(floor.under(px[:3]) for px in set(check_ink.pixels(f.convert("RGB")))):
                        errors.append(f"{os.path.basename(p)} {f.size}: under the floor after grading and encoding")
        with Image.open(io.BytesIO(after[ico])) as img:
            big = img.ico.getimage((32, 32)).convert("RGB")
            if big.getpixel((0, 0)) != (0, 25, 112) or big.getpixel((12, 12)) != (255, 255, 255):
                errors.append("c.ico: the flat clamp moved navy or white")
        with Image.open(io.BytesIO(after[jpg])) as img:
            if img.quantization != Image.open(io.BytesIO(_jpeg(art, JPEG_QUALITY))).quantization:
                errors.append("b.jpg: not re-encoded at quality 92")
        if after[keep] != before[keep]:
            errors.append("d.png: nothing to move, yet the file changed")
        # Fine black and yellow stripes: the chroma error at quality 92 pushes graded navy back under the floor
        # unless the encode settles.
        stripes = Image.new("RGB", (64, 64))
        stripes.putdata([((0, 0, 0), (255, 255, 0))[(x // 2 + y // 3) % 2] for y in range(64) for x in range(64)])
        stripes = curve.image(stripes)
        plain = Image.open(io.BytesIO(_jpeg(stripes, JPEG_QUALITY))).convert("RGB")
        settled = Image.open(io.BytesIO(settle_jpeg(stripes, {"quality": JPEG_QUALITY}, floor)[0])).convert("RGB")
        under = [sum(1 for px in check_ink.pixels(im) if floor.under(px)) for im in (plain, settled)]
        if not under[0] or under[1]:
            errors.append(f"stripes: {under[0]} pixel(s) under the floor plain, {under[1]} settled; want some, then 0")
        try:
            grade_bytes(b"GIF89a" + b"\0" * 20, curve)
            errors.append("a non-image should be refused")
        except Exception:
            pass
    return errors


def _jpeg(img, quality):
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=quality)
    return buf.getvalue()


def main(argv):
    args = argv[1:]
    try:
        import PIL  # noqa: F401
    except ImportError:
        print("navy_point: Pillow is missing; could not run")
        return 3
    if args == ["--self-test"]:
        return self_test()
    out, flat = None, False
    while args[:1] in (["--out"], ["--flat"]):
        if args[0] == "--flat":
            flat, args = True, args[1:]
        elif len(args) > 1:
            out, args = args[1], args[2:]
        else:
            args = []
    if not args or any(a.startswith("--") for a in args):
        print("usage: navy_point.py [--flat] [--out DIR] FILE... | --self-test", file=sys.stderr)
        return 2
    try:
        curve = NavyPoint(check_ink.read_navy(ROOT), flat=flat)
    except (OSError, ValueError) as exc:
        print(f"navy_point: could not read navy: {exc}")
        return 3
    bad = 0
    for path in args:
        try:
            moved = grade_file(path, curve, os.path.join(out, path) if out else None)
        except (OSError, ValueError, SyntaxError) as exc:
            print(f"navy_point: {path}: {exc}")
            bad += 1
            continue
        print(f"navy_point: {path}: {moved} pixel(s) moved" + (" (flat)" if flat else ""))
    return 2 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
