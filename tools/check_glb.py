#!/usr/bin/env python3
"""The 3D crests' check (unit U24, decision 92): every GLB in dist/3d/ loads, stays small, and shows no tone under navy.

  check_glb.py [FILE...]      check each GLB, or every dist/3d/*.glb
  check_glb.py --self-test    built GLBs: a good one, then one broken in each way the check looks for

What it checks, per file:
  1. It loads: a glTF 2.0 binary whose header length is the file's, whose chunks are aligned, whose JSON parses, and
     whose buffer views, accessors, indices and images all lie inside the binary chunk (glTF 2.0, sections 3.6 and 4.4).
     Each mesh has triangles, and its POSITION accessor carries min and max.
  2. It is small enough for a web page: under MAX_BYTES (a goal of the unit, not a vendor figure).
  3. No texel a reader can see is under the navy floor (decision 79's test 1, check_ink.Floor). A texel is visible
     when a triangle's UVs cover it; the padding a texture atlas leaves between islands is never drawn. Every color
     texture is read: baseColorTexture and emissiveTexture. Needs Pillow; without it this part exits 3, a note.

Exit: 0 clean (or self-test pass), 1 a finding, 2 usage error, 3 could not check (no Pillow, or navy unreadable).
"""
import io
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import check_ink  # noqa: E402

MAX_BYTES = 8 * 1024 * 1024  # a goal: a model a phone can fetch on a page in a few seconds
COMP = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT2": 4, "MAT3": 9, "MAT4": 16}
SIZE = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}
FMT = {5120: "b", 5121: "B", 5122: "h", 5123: "H", 5125: "I", 5126: "f"}
NORM = {5121: 255, 5123: 65535, 5120: 127, 5122: 32767}
IMAGE_TYPES = ("image/png", "image/jpeg", "image/webp")


class Bad(Exception):
    pass


def split(blob):
    """(json, bin) from a GLB, or Bad with the reason."""
    if len(blob) < 20 or blob[:4] != b"glTF":
        raise Bad("not a glTF binary (no glTF magic)")
    version, length = struct.unpack_from("<II", blob, 4)
    if version != 2:
        raise Bad(f"glTF version {version}, not 2")
    if length != len(blob):
        raise Bad(f"header length {length} is not the file's {len(blob)} bytes")
    at, doc, binary = 12, None, b""
    while at < length:
        if at + 8 > length:
            raise Bad("a chunk header runs past the end")
        clen, ctype = struct.unpack_from("<II", blob, at)
        if clen % 4:
            raise Bad("a chunk is not aligned to 4 bytes")
        body = blob[at + 8: at + 8 + clen]
        if len(body) != clen:
            raise Bad("a chunk runs past the end")
        if ctype == 0x4E4F534A:
            try:
                doc = json.loads(body.decode("utf-8"))
            except (UnicodeDecodeError, ValueError) as e:
                raise Bad(f"the JSON chunk does not parse: {e}")
        elif ctype == 0x004E4942:
            binary = body
        at += 8 + clen
    if doc is None:
        raise Bad("no JSON chunk")
    if str(doc.get("asset", {}).get("version")) != "2.0":
        raise Bad("asset.version is not 2.0")
    return doc, binary


def view_bytes(doc, binary, i):
    views = doc.get("bufferViews", [])
    if not isinstance(i, int) or not 0 <= i < len(views):
        raise Bad(f"buffer view {i} does not exist")
    v = views[i]
    off, n = v.get("byteOffset", 0), v["byteLength"]
    if v.get("buffer", 0) != 0 or off + n > len(binary):
        raise Bad(f"buffer view {i} lies outside the binary chunk")
    return binary[off: off + n], v.get("byteStride", 0)


def read(doc, binary, i):
    """An accessor's values as a flat list (normalized integers scaled to 0..1)."""
    accs = doc.get("accessors", [])
    if not isinstance(i, int) or not 0 <= i < len(accs):
        raise Bad(f"accessor {i} does not exist")
    a = accs[i]
    k, ct, count = COMP[a["type"]], a["componentType"], a["count"]
    data, stride = view_bytes(doc, binary, a["bufferView"])
    size, off = SIZE[ct], a.get("byteOffset", 0)
    stride = stride or k * size
    if count and off + (count - 1) * stride + k * size > len(data):
        raise Bad(f"accessor {i} runs past its buffer view")
    if stride == k * size:
        vals = list(struct.unpack_from(f"<{count * k}{FMT[ct]}", data, off))
    else:
        vals = [x for e in range(count) for x in struct.unpack_from(f"<{k}{FMT[ct]}", data, off + e * stride)]
    if a.get("normalized") and ct in NORM:
        vals = [max(x / NORM[ct], -1.0) for x in vals]
    return vals


def structure(doc, binary):
    """Every mesh's triangles: [(positions, uvs or None, indices, material index)]. Bad if anything is out of range."""
    prims = []
    for mi, mesh in enumerate(doc.get("meshes", [])):
        for p in mesh.get("primitives", []):
            if p.get("mode", 4) != 4:
                continue
            attrs = p.get("attributes", {})
            if "POSITION" not in attrs:
                raise Bad(f"mesh {mi} has a primitive with no POSITION")
            acc = doc["accessors"][attrs["POSITION"]]
            if "min" not in acc or "max" not in acc:
                raise Bad(f"mesh {mi}'s POSITION accessor has no min and max")
            pos = read(doc, binary, attrs["POSITION"])
            count = len(pos) // 3
            idx = read(doc, binary, p["indices"]) if "indices" in p else list(range(count))
            if len(idx) % 3:
                raise Bad(f"mesh {mi} has {len(idx)} indices, not whole triangles")
            if idx and max(idx) >= count:
                raise Bad(f"mesh {mi} has an index past its {count} vertices")
            uv = read(doc, binary, attrs["TEXCOORD_0"]) if "TEXCOORD_0" in attrs else None
            prims.append((pos, uv, idx, p.get("material")))
    if not prims:
        raise Bad("no triangle mesh")
    for i, img in enumerate(doc.get("images", [])):
        if "bufferView" not in img:
            raise Bad(f"image {i} is not embedded (a GLB on the guide must carry its textures)")
        view_bytes(doc, binary, img["bufferView"])
        if img.get("mimeType") not in IMAGE_TYPES:
            raise Bad(f"image {i} has mime type {img.get('mimeType')!r}")
    return prims


def color_textures(doc):
    """{texture index: [primitive material indices that use it]} for baseColor and emissive textures."""
    out = {}
    for mi, m in enumerate(doc.get("materials", [])):
        for t in (m.get("pbrMetallicRoughness", {}).get("baseColorTexture"), m.get("emissiveTexture")):
            if t and "index" in t:
                out.setdefault(t["index"], set()).add(mi)
    return out


def visible_floor(doc, binary, prims, floor):
    """[(texture index, texels under the floor that a triangle covers, texels covered)]. Needs Pillow."""
    from PIL import Image, ImageDraw
    out = []
    for ti, mats in sorted(color_textures(doc).items()):
        src = doc["textures"][ti]["source"]
        data, _ = view_bytes(doc, binary, doc["images"][src]["bufferView"])
        img = Image.open(io.BytesIO(data)).convert("RGB")
        w, h = img.size
        mask = Image.new("L", (w, h), 0)
        draw = ImageDraw.Draw(mask)
        for _, uv, idx, mat in prims:
            if uv is None or mat not in mats:
                continue
            for t in range(0, len(idx), 3):  # glTF UV (0, 0) is the image's top left corner
                draw.polygon([(uv[2 * v] * w, uv[2 * v + 1] * h) for v in idx[t: t + 3]], fill=255)
        under = covered = 0
        bad = {}
        for px, m in zip(check_ink.pixels(img), check_ink.pixels(mask)):
            if not m:
                continue
            covered += 1
            hit = bad.get(px)
            if hit is None:
                hit = bad[px] = floor.under(px)
            under += hit
        out.append((ti, under, covered))
    return out


def check(path, floor, rel=None):
    """[(rel, message)] for one file; an empty list is clean. floor None skips the texel test."""
    rel = rel or os.path.relpath(path, ROOT)
    blob = open(path, "rb").read()
    found = []
    try:
        doc, binary = split(blob)
        prims = structure(doc, binary)
    except (Bad, KeyError, TypeError, struct.error) as e:
        return [(rel, f"does not load: {e}")]
    if len(blob) > MAX_BYTES:
        found.append((rel, f"{len(blob):,} bytes, over the {MAX_BYTES:,} goal for a web page"))
    if floor is not None:
        for ti, under, covered in visible_floor(doc, binary, prims, floor):
            if under:
                found.append((rel, f"texture {ti}: {under:,} of {covered:,} visible texels under the navy floor"))
    tris = sum(len(p[2]) for p in prims) // 3
    print(f"{rel}: {len(blob):,} bytes, {tris:,} triangles, {len(doc.get('images', []))} images", flush=True)
    return found


def build(texel=(255, 255, 255), pad=(0, 0, 0), extra=None):
    """A tiny GLB for the self-test: one triangle whose UVs cover the top left of a 4x4 texture, inside its left half; pad fills the rest."""
    from PIL import Image
    img = Image.new("RGB", (4, 4), pad)
    for x in range(2):
        for y in range(4):
            img.putpixel((x, y), texel)
    png = io.BytesIO(); img.save(png, "PNG"); png = png.getvalue()
    pos = struct.pack("<9f", 0, 0, 0, 1, 0, 0, 0, 1, 0)
    uv = struct.pack("<6f", 0, 0, 0.25, 0, 0, 1)
    idx = struct.pack("<3H", 0, 1, 2) + b"\0\0"
    blobs = [pos, uv, idx, png + b"\0" * (-len(png) % 4)]
    views, at = [], 0
    for b in blobs:
        views.append({"buffer": 0, "byteOffset": at, "byteLength": len(b)}); at += len(b)
    views[3]["byteLength"] = len(png)
    doc = {"asset": {"version": "2.0", "generator": "check_glb self-test"}, "scene": 0, "scenes": [{"nodes": [0]}],
           "nodes": [{"mesh": 0}], "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "TEXCOORD_0": 1}, "indices": 2, "material": 0}]}],
           "materials": [{"pbrMetallicRoughness": {"baseColorTexture": {"index": 0}}}], "textures": [{"source": 0}],
           "images": [{"bufferView": 3, "mimeType": "image/png"}], "bufferViews": views, "buffers": [{"byteLength": at}],
           "accessors": [{"bufferView": 0, "componentType": 5126, "count": 3, "type": "VEC3", "min": [0, 0, 0], "max": [1, 1, 0]},
                         {"bufferView": 1, "componentType": 5126, "count": 3, "type": "VEC2"},
                         {"bufferView": 2, "componentType": 5123, "count": 3, "type": "SCALAR"}]}
    if extra:
        extra(doc)
    js = json.dumps(doc).encode(); js += b" " * (-len(js) % 4)
    body = b"".join(blobs)
    out = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(body))
    return out + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(body), 0x004E4942) + body


def self_test():
    import tempfile
    try:
        import PIL  # noqa: F401
    except ImportError:
        print("check_glb self-test: could not run (no Pillow)")
        return 3
    floor = check_ink.Floor(check_ink.read_navy(ROOT))
    def drop_minmax(d): del d["accessors"][0]["min"]
    def far_index(d): d["accessors"][2]["count"] = 3; d["bufferViews"][2]["byteOffset"] = 10 ** 6
    cases = [  # (name, blob, expect a finding)
        ("clean, black only in the padding", build(), False),
        ("a visible black texel", build(texel=(0, 0, 0)), True),
        ("a visible navy texel", build(texel=check_ink.read_navy(ROOT)), False),
        ("a visible near-black navy", build(texel=(0, 10, 60)), True),
        ("no min and max on POSITION", build(extra=drop_minmax), True),
        ("a buffer view outside the binary", build(extra=far_index), True),
        ("not a GLB", b"<html>not a model</html>", True),
    ]
    errors = []
    with tempfile.TemporaryDirectory() as d:
        for name, blob, want in cases:
            p = os.path.join(d, "case.glb")
            open(p, "wb").write(blob)
            got = bool(check(p, floor, rel=name))
            if got != want:
                errors.append(f"{name}: expected {'a finding' if want else 'clean'}")
        p = os.path.join(d, "big.glb")
        open(p, "wb").write(build())
        global MAX_BYTES
        keep, MAX_BYTES = MAX_BYTES, 64
        if not check(p, floor, rel="over the size goal"):
            errors.append("over the size goal: expected a finding")
        MAX_BYTES = keep
    for e in errors:
        print("check_glb self-test:", e)
    print("check_glb self-test:", "pass" if not errors else f"FAIL ({len(errors)})", f"({len(cases) + 1} cases)")
    return 1 if errors else 0


def main(argv):
    if argv[:1] == ["--self-test"]:
        return self_test()
    if any(a.startswith("-") for a in argv):
        print(__doc__)
        return 2
    folder = os.path.join(ROOT, "dist", "3d")
    missing = [a for a in argv if not os.path.isfile(a)]
    if missing:
        print(f"check_glb: no such file: {', '.join(missing)}", file=sys.stderr)
        return 2
    paths = argv or (sorted(os.path.join(folder, f) for f in os.listdir(folder) if f.endswith(".glb"))
                     if os.path.isdir(folder) else [])
    if not paths:
        print("check_glb: no GLB in dist/3d, nothing to check")
        return 0
    try:
        import PIL  # noqa: F401
        floor = check_ink.Floor(check_ink.read_navy(ROOT))
    except ImportError:
        floor = None
    except (OSError, ValueError) as exc:  # navy unreadable: could not check, never a finding (fail open)
        print(f"check_glb: could not read navy: {exc}")
        return 3
    found = []
    for p in paths:
        found += check(p, floor)
    for rel, msg in found:
        print(f"{rel}: {msg}")
    if found:
        return 1
    if floor is None and paths:
        print("check_glb: structure and size checked; the texel test needs Pillow (could not check)")
        return 3
    print(f"check_glb: {len(paths)} GLB file(s) clean")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
