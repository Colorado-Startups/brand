#!/usr/bin/env python3
"""Photos of real Colorado: grade one, credit it, record it (unit U29, decision 104).

  photo_grade.py ingest ID FILE [--out DIR] [--date YYYY-MM-DD]
      FILE is a photo the owner has approved and downloaded for candidate ID in art/photos/starter-set.json; the
      candidate's "approved" field holds the date of that yes. Writes DIR/ID.jpg (default dist/photos/), with its
      credit in the IPTC fields and the XMP provenance packet, and one row in DIR/credits.json.
        no people:  the candidate's "crop" box if it has one ([left, top, right, bottom] in the upright photo's
                    pixels, after its EXIF turn), the toe of tools/navy_point.py, settled, long edge at most 2400 px,
                    quality 92, EXIF dropped
        people:     NOT graded and NOT re-encoded (decision 98): the compressed scan data is copied byte for byte.
                    Only the metadata segments change. A people photo needs a release on file (art/direction/13)
  photo_grade.py --check       the candidate list and the credits file against each other, the files and the rules
  photo_grade.py --self-test   a synthetic photo through both paths, and every refusal

The credit goes where the public-tree scan allows it (tools/vendor/export_scan.py): XMP holds only the IPTC
DigitalSourceType (digitalCapture: a camera made it, no model did) and csart:Source; the creator, credit line and
copyright notice ride in IPTC-IIM (Photoshop APP13), the fields Lightroom and exiftool show as Creator, Credit Line
and Copyright Notice. No EXIF, no GPS.

Needs Pillow. Exit: 0 clean, 1 finding or self-test failure, 2 usage error or a refused photo, 3 could not run.
"""
import datetime
import hashlib
import io
import json
import os
import re
import struct
import sys
import tempfile
from xml.sax.saxutils import quoteattr

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)  # run with python3 -I like every check here
import check_ink  # noqa: E402
import navy_point  # noqa: E402

ROOT = check_ink.ROOT
SET_PATH = os.path.join(ROOT, "art", "photos", "starter-set.json")
OUT_DIR = os.path.join(ROOT, "dist", "photos")
RULES_PATH = os.path.join(ROOT, "art", "direction", "13-photography.md")
LONG_EDGE = 2400
REGIONS = ("photon-mountain", "plasma-prairie", "fluxon-ridge", "statewide")
# What the rules allow (art/direction/13-photography.md, "Sources and licences"): public domain, CC0, CC BY.
# Share-alike, non-commercial and no-derivatives are not here, and neither is anything unclear.
LICENCES = {
    "us-federal": "Public domain (US federal work)",
    "public-domain": "Public domain",
    "cc0": "CC0 1.0",
    "cc-by": "CC BY",
}
CANDIDATE_KEYS = ("id", "region", "shot", "place", "source_page", "file_url", "creator", "credit_line", "licence",
                  "licence_evidence", "width", "height", "bytes", "people", "sacred")
RECORD_KEYS = ("id", "file", "region", "shot", "place", "creator", "credit_line", "licence", "licence_url",
               "source_page", "people", "graded", "width", "height", "bytes", "sha256", "source_sha256", "added")
SHOT_ID = re.compile(r"\b(?:PM|FC|SP|SW)-\d\d\b")
DIGITAL_CAPTURE = "http://cv.iptc.org/newscodes/digitalsourcetype/digitalCapture"
NS_IPTC_EXT = "http://iptc.org/std/Iptc4xmpExt/2008-02-29/"
NS_ART = "https://coloradostartups.org/ns/art/1.0/"


class Refused(ValueError):
    """A photo or a record the rules do not allow."""


# JPEG segments.

def jpeg_scan(raw):
    """(kept APP segments, the rest from the first non-APP marker). Kept: JFIF (APP0) and the color profile (APP2).
    Dropped: EXIF and every XMP packet (APP1), the old IPTC (APP13), other APPn and comments."""
    heads, rest = navy_point.jpeg_head(raw)
    keep = [s for s in heads if s[:2] == b"\xff\xe0" or (s[:2] == b"\xff\xe2" and s[4:16] == b"ICC_PROFILE\x00")]
    return keep, raw[rest:], heads


def orientation(raw):
    """The EXIF orientation of a JPEG, 1 when there is none."""
    from PIL import Image
    with Image.open(io.BytesIO(raw)) as img:
        return img.getexif().get(0x0112, 1)


def xmp_packet(source):
    """The provenance packet export_scan accepts: the capture label and csart:Source, nothing else."""
    attrs = {"Iptc4xmpExt:DigitalSourceType": DIGITAL_CAPTURE, "csart:Source": source}
    return ('<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
            f'<rdf:Description rdf:about="" xmlns:Iptc4xmpExt="{NS_IPTC_EXT}" xmlns:csart="{NS_ART}" '
            + " ".join(f"{k}={quoteattr(v)}" for k, v in attrs.items()) + "/></rdf:RDF></x:xmpmeta>").encode("utf-8")


# IPTC-IIM datasets, record 2: 5 object name, 80 by-line (Creator), 110 credit (Credit Line), 115 source, 116
# copyright notice. Record 1 dataset 90 declares UTF-8.
IIM = {"name": 5, "creator": 80, "credit": 110, "source": 115, "copyright": 116}


def iim_block(fields):
    def ds(rec, num, data):
        data = data.encode("utf-8")
        if len(data) > 0x7FFF:
            raise Refused("an IPTC field is too long")
        return b"\x1c" + bytes((rec, num)) + struct.pack(">H", len(data)) + data
    body = ds(1, 90, "\x1b%G") + b"".join(ds(2, IIM[k], v) for k, v in fields.items())
    res = b"8BIM\x04\x04\x00\x00" + struct.pack(">I", len(body)) + body + (b"\x00" if len(body) % 2 else b"")
    return b"Photoshop 3.0\x00" + res


def read_iim(raw):
    """{field: text} from the APP13 segment of a JPEG, {} when there is none."""
    for seg in navy_point.jpeg_head(raw)[0]:
        if seg[:2] == b"\xff\xed" and seg[4:18] == b"Photoshop 3.0\x00":
            at, out = seg.find(b"8BIM\x04\x04"), {}
            if at < 0:
                return {}
            size = struct.unpack(">I", seg[at + 8:at + 12])[0]
            data, i, names = seg[at + 12:at + 12 + size], 0, {v: k for k, v in IIM.items()}
            while i + 5 <= len(data):
                rec, num, n = data[i + 1], data[i + 2], struct.unpack(">H", data[i + 3:i + 5])[0]
                if rec == 2 and num in names:
                    out[names[num]] = data[i + 5:i + 5 + n].decode("utf-8", "replace")
                i += 5 + n
            return out
    return {}


def read_xmp(raw):
    for seg in navy_point.jpeg_head(raw)[0]:
        if seg[:2] == b"\xff\xe1" and seg[4:33] == b"http://ns.adobe.com/xap/1.0/\x00":
            return seg[33:]
    return b""


def segment(marker, payload):
    return b"\xff" + bytes((marker,)) + struct.pack(">H", len(payload) + 2) + payload


def with_credit(raw, fields, source):
    """raw's scan data and kept segments, behind a new XMP packet and IPTC block. No pixel is touched."""
    keep, rest, _ = jpeg_scan(raw)
    xmp = segment(0xE1, b"http://ns.adobe.com/xap/1.0/\x00" + xmp_packet(source))
    jfif = [s for s in keep if s[:2] == b"\xff\xe0"]
    return b"\xff\xd8" + b"".join(jfif) + xmp + segment(0xED, iim_block(fields)) + \
        b"".join(s for s in keep if s not in jfif) + rest


# Credit text.

def credit_fields(c):
    label = LICENCES[c["licence"]]
    url = c.get("licence_url", "")
    return {"name": c["place"], "creator": c["creator"], "credit": c["credit_line"],
            "source": c["source_page"], "copyright": label + (f"; {url}" if url else "")}


def source_text(c):
    return f"{c['credit_line']}. {LICENCES[c['licence']]}. {c['source_page']}"


# Rules.

def refuse_unless_allowed(c):
    for key in CANDIDATE_KEYS:
        if key not in c or c[key] in ("", None):
            raise Refused(f"{c.get('id', '?')}: no {key}")
    if c["licence"] not in LICENCES:
        raise Refused(f"{c['id']}: licence {c['licence']!r} is not allowed ({', '.join(LICENCES)})")
    if c["region"] not in REGIONS:
        raise Refused(f"{c['id']}: region {c['region']!r}")
    if c["sacred"]:
        raise Refused(f"{c['id']}: a sacred place is never decoration (art/direction/13-photography.md)")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", c["id"]):
        raise Refused(f"{c['id']}: an id is lowercase words joined by hyphens")
    if not str(c["file_url"]).startswith("https://") or not str(c["source_page"]).startswith("https://"):
        raise Refused(f"{c['id']}: the source page and file URL are https links")
    if "crop" in c:
        box = c["crop"]
        if c["people"]:
            raise Refused(f"{c['id']}: a photo of people is kept exactly as taken, so it is never cropped")
        # An EXIF turn can swap width and height, so this bound is loose; grade_photo checks the upright size.
        edge = max(c["width"], c["height"])
        if not (isinstance(box, list) and len(box) == 4 and all(isinstance(v, int) for v in box)
                and 0 <= box[0] < box[2] <= edge and 0 <= box[1] < box[3] <= edge):
            raise Refused(f"{c['id']}: crop is [left, top, right, bottom] in the upright photo's pixels, inside it")


def load_set(path=None):
    with open(path or SET_PATH, encoding="utf-8") as fh:
        data = json.load(fh)
    seen = set()
    for c in data["candidates"]:
        refuse_unless_allowed(c)
        if c["id"] in seen:
            raise Refused(f"{c['id']}: listed twice")
        seen.add(c["id"])
    return data


# Ingest.

def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def grade_photo(raw, c, curve):
    """The graded JPEG bytes for a photo that has no people: upright, sRGB, at most LONG_EDGE, the toe, settled."""
    from PIL import Image, ImageCms, ImageOps
    with Image.open(io.BytesIO(raw)) as img:
        if img.mode == "CMYK":
            raise Refused(f"{c['id']}: a CMYK photo is not handled; convert it to sRGB first")
        img.load()
        icc = img.info.get("icc_profile")
        img = ImageOps.exif_transpose(img).convert("RGB") if img.mode != "RGB" else ImageOps.exif_transpose(img)
    if icc:
        try:
            src = ImageCms.ImageCmsProfile(io.BytesIO(icc))
            img = ImageCms.profileToProfile(img, src, ImageCms.createProfile("sRGB"), outputMode="RGB")
        except (ImageCms.PyCMSError, OSError) as exc:
            raise Refused(f"{c['id']}: color profile not readable ({exc})")
    if c.get("crop"):
        box = c["crop"]
        if box[2] > img.width or box[3] > img.height:
            # Pillow would pad the gap with black, and the toe would hide it as navy.
            raise Refused(f"{c['id']}: crop {box} is outside the upright photo, {img.width} x {img.height} px")
        img = img.crop(tuple(box))
    if max(img.size) > LONG_EDGE:
        scale = LONG_EDGE / max(img.size)
        img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    graded = curve.image(img)
    opts = {"quality": navy_point.JPEG_QUALITY, "optimize": True, "progressive": True, "subsampling": 2}
    jpg, _ = navy_point.settle_jpeg(graded, opts, curve.floor)
    return jpg


def ingest(c, raw, out_dir, today, curve=None):
    """Write out_dir/ID.jpg and its credits row from candidate c and the downloaded bytes. Returns the row."""
    from PIL import Image
    refuse_unless_allowed(c)
    if not c.get("approved"):
        raise Refused(f"{c['id']}: no approved date: the owner says yes to each download first")
    try:
        with Image.open(io.BytesIO(raw)) as img:
            fmt, size = img.format, img.size
    except (OSError, SyntaxError) as exc:
        raise Refused(f"{c['id']}: not an image ({exc})")
    if list(size) != [c["width"], c["height"]]:
        raise Refused(f"{c['id']}: the file is {size[0]} x {size[1]} px; the candidate says {c['width']} x {c['height']}. "
                      "This is not the file that was reviewed")
    people = bool(c["people"])
    if people:
        if fmt != "JPEG":
            raise Refused(f"{c['id']}: a photo of people is kept exactly as taken, so it must be a JPEG already")
        if not c.get("release_on_file"):
            raise Refused(f"{c['id']}: a photo of people needs release_on_file (a date) in its candidate row")
        if orientation(raw) != 1:
            raise Refused(f"{c['id']}: rotate it losslessly first; dropping EXIF would turn it")
        body = raw
    else:
        curve = curve or navy_point.NavyPoint(check_ink.read_navy(ROOT))
        body = grade_photo(raw, c, curve)
    out = with_credit(body, credit_fields(c), source_text(c))
    with Image.open(io.BytesIO(out)) as img:
        img.load()
        width, height = img.size
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, c["id"] + ".jpg")
    with open(path, "wb") as fh:
        fh.write(out)
    row = {"id": c["id"], "file": c["id"] + ".jpg", "region": c["region"], "shot": c["shot"], "place": c["place"],
           "creator": c["creator"], "credit_line": c["credit_line"], "licence": c["licence"],
           "licence_url": c.get("licence_url", ""), "source_page": c["source_page"], "people": people,
           "graded": not people, "width": width, "height": height, "bytes": len(out), "sha256": sha256(out),
           "source_sha256": sha256(raw), "added": today}
    if c.get("crop"):
        row["crop"] = c["crop"]
    if people:
        row["release_on_file"] = c.get("release_on_file", "")
    credits_path = os.path.join(out_dir, "credits.json")
    rows = []
    if os.path.exists(credits_path):
        with open(credits_path, encoding="utf-8") as fh:
            rows = [r for r in json.load(fh)["photos"] if r["id"] != c["id"]]
    rows.append(row)
    write_credits(credits_path, rows)
    return row


def write_credits(path, rows):
    rows = sorted(rows, key=lambda r: r["id"])
    lines = ['{', '  "version": 1,',
             '  "note": "One row per shipped photo, written by tools/photo_grade.py. A photo of people has people true, graded false and a release on file (decision 98).",',
             '  "photos": [']
    lines += [("    " + json.dumps(r, ensure_ascii=False) + ("," if i < len(rows) - 1 else "")) for i, r in enumerate(rows)]
    lines += ['  ]', '}']
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


# Check.

def check(root=ROOT, set_path=None, out_dir=None, rules_path=None):
    """(findings, notes): the candidate list, the credits file and dist/photos against the rules."""
    from PIL import Image
    set_path = set_path or os.path.join(root, "art", "photos", "starter-set.json")
    out_dir = out_dir or os.path.join(root, "dist", "photos")
    rules_path = rules_path or os.path.join(root, "art", "direction", "13-photography.md")
    found, notes = [], []
    try:
        data = load_set(set_path)
    except (OSError, ValueError, KeyError) as exc:
        return [f"{os.path.relpath(set_path, root)}: {exc}"], notes
    with open(rules_path, encoding="utf-8") as fh:
        shots = set(SHOT_ID.findall(fh.read()))
    if not data["candidates"]:
        found.append("art/photos/starter-set.json lists no candidates")
    for c in data["candidates"]:
        if c["shot"] not in shots:
            found.append(f"{c['id']}: shot {c['shot']} is not in art/direction/13-photography.md")
        if c["people"]:
            found.append(f"{c['id']}: the starter set has no identifiable people")
    credits_path = os.path.join(out_dir, "credits.json")
    rows = []
    if os.path.exists(credits_path):
        with open(credits_path, encoding="utf-8") as fh:
            rows = json.load(fh)["photos"]
    elif os.path.isdir(out_dir) and any(n.endswith(".jpg") for n in os.listdir(out_dir)):
        found.append("dist/photos has photos and no credits.json")
    ids = {c["id"] for c in data["candidates"]}
    floor = check_ink.Floor(check_ink.read_navy(root))
    for r in rows:
        where = r.get("id", "?")
        for key in RECORD_KEYS:
            if key not in r:
                found.append(f"credits.json {where}: no {key}")
        if r.get("licence") not in LICENCES:
            found.append(f"credits.json {where}: licence {r.get('licence')!r} is not allowed")
        if r.get("id") not in ids:
            found.append(f"credits.json {where}: not in art/photos/starter-set.json")
        path = os.path.join(out_dir, r.get("file", ""))
        if not os.path.exists(path):
            found.append(f"credits.json {where}: {r.get('file')} is not in dist/photos")
            continue
        with open(path, "rb") as fh:
            raw = fh.read()
        if sha256(raw) != r.get("sha256"):
            found.append(f"{r['file']}: sha256 differs from credits.json")
        iim, xmp = read_iim(raw), read_xmp(raw)
        for key in ("creator", "credit", "copyright", "source"):
            if not iim.get(key):
                found.append(f"{r['file']}: no IPTC {key}")
        if DIGITAL_CAPTURE.encode() not in xmp:
            found.append(f"{r['file']}: no XMP capture label")
        if r.get("people"):
            if r.get("graded"):
                found.append(f"{r['file']}: a photo of people is not graded (decision 98)")
            if not r.get("release_on_file"):
                found.append(f"{r['file']}: people, and no release on file")
        elif not r.get("graded"):
            found.append(f"{r['file']}: no people, and not graded")
        else:
            with Image.open(path) as img:
                m = check_ink.measure(img, floor)
            if m["under"] / m["px"] > check_ink.RASTER_SHARE or m["patch"] > check_ink.RASTER_PATCH:
                found.append(f"{r['file']}: under the navy floor ({m['under']} px, patch {m['patch']})")
    if os.path.isdir(out_dir):
        listed = {r.get("file") for r in rows}
        for name in sorted(os.listdir(out_dir)):
            if name.endswith(".jpg") and name not in listed:
                found.append(f"{name}: in dist/photos and not in credits.json")
    if not rows:
        notes.append(f"{len(data['candidates'])} candidates listed, none shipped yet")
    return found, notes


# Self-test.

def _synthetic(size=(640, 480), exif=False, orient=1):
    """A photo-like JPEG: sky, a dark ridge with pure black in it, and a skin-tone patch."""
    from PIL import Image
    img = Image.new("RGB", size)
    px = img.load()
    for y in range(size[1]):
        for x in range(size[0]):
            if y < size[1] // 2:
                px[x, y] = (90 + x // 8, 150 + y // 8, 230)
            elif (x // 40 + y // 40) % 7 == 0:
                px[x, y] = (0, 0, 0)
            else:
                px[x, y] = (12 + x // 20, 14 + y // 30, 20)
    for y in range(20, 60):
        for x in range(20, 60):
            px[x, y] = (0xA6, 0x6A, 0x4C)
    buf = io.BytesIO()
    kw = {"quality": 90}
    if exif:
        ex = Image.Exif()
        ex[0x010F] = "TestCam"
        ex[0x0112] = orient
        kw["exif"] = ex
    img.save(buf, "JPEG", **kw)
    return buf.getvalue(), size


def _candidate(**kw):
    c = {"id": "test-ridge", "region": "photon-mountain", "shot": "PM-01", "place": "A test ridge",
         "source_page": "https://commons.wikimedia.org/wiki/File:Test.jpg",
         "file_url": "https://upload.wikimedia.org/wikipedia/commons/0/00/Test.jpg",
         "creator": "A. Photographer", "credit_line": "Photo: A. Photographer, National Park Service",
         "licence": "us-federal", "licence_evidence": "Commons category PD US NPS", "width": 640, "height": 480,
         "bytes": 1, "people": False, "sacred": False, "approved": "2026-12-07"}
    c.update(kw)
    return c


def self_test():
    try:
        from PIL import Image
    except ImportError:
        print("photo_grade: Pillow is missing; could not run")
        return 3
    sys.path.insert(0, os.path.join(TOOLS, "vendor"))
    import export_scan
    curve = navy_point.NavyPoint(check_ink.read_navy(ROOT))
    floor, bad = curve.floor, []

    def expect(ok, what):
        if not ok:
            bad.append(what)

    def refused(fn, what):
        try:
            fn()
        except Refused:
            return
        bad.append("not refused: " + what)

    with tempfile.TemporaryDirectory() as tmp:
        raw, size = _synthetic(exif=True)
        expect(b"TestCam" in raw, "the sample carries EXIF")
        # No people: graded, credited, EXIF gone.
        c = _candidate()
        row = ingest(c, raw, tmp, "2026-12-07", curve)
        out = open(os.path.join(tmp, "test-ridge.jpg"), "rb").read()
        with Image.open(io.BytesIO(out)) as img:
            m = check_ink.measure(img, floor)
            fmt = img.format
        expect(fmt == "JPEG", "output is a JPEG")
        expect(m["under"] / m["px"] <= check_ink.RASTER_SHARE and m["patch"] <= check_ink.RASTER_PATCH,
               "graded photo passes the raster test")
        with Image.open(io.BytesIO(raw)) as before:
            before_m = check_ink.measure(before, floor)
        expect(before_m["under"] > 0, "the sample has pixels under the floor to grade")
        expect(b"TestCam" not in out and b"Exif" not in out, "EXIF is dropped")
        expect(export_scan.image_metadata(out) is None, "export_scan finds no metadata finding")
        iim = read_iim(out)
        expect(iim.get("creator") == "A. Photographer" and "National Park Service" in iim.get("credit", ""),
               "IPTC creator and credit line")
        expect("Public domain (US federal work)" in iim.get("copyright", ""), "IPTC copyright notice")
        expect(DIGITAL_CAPTURE.encode() in read_xmp(out) and b"AISystemUsed" not in read_xmp(out), "XMP capture label only")
        expect(row["graded"] and not row["people"] and row["sha256"] == sha256(out), "record, graded")
        expect(all(k in row for k in RECORD_KEYS), "record has every key")
        # Big photo: long edge.
        big, _ = _synthetic(size=(3000, 1200))
        row = ingest(_candidate(id="test-wide", width=3000, height=1200), big, tmp, "2026-12-07", curve)
        expect(row["width"] == LONG_EDGE and row["height"] == 960, "long edge is cut to 2400")
        # A crop box: cut first, then graded and sized.
        row = ingest(_candidate(id="test-crop", crop=[40, 0, 600, 280]), raw, tmp, "2026-12-07", curve)
        expect((row["width"], row["height"]) == (560, 280) and row["crop"] == [40, 0, 600, 280], "crop box applied")
        # People: bytes of the scan are untouched, nothing is graded.
        praw, _ = _synthetic(exif=True)
        c = _candidate(id="test-people", people=True, release_on_file="2026-12-01")
        row = ingest(c, praw, tmp, "2026-12-07", curve)
        pout = open(os.path.join(tmp, "test-people.jpg"), "rb").read()
        expect(jpeg_scan(praw)[1] == jpeg_scan(pout)[1], "people: compressed scan data identical")
        with Image.open(io.BytesIO(praw)) as a, Image.open(io.BytesIO(pout)) as b:
            same = list(check_ink.pixels(a.convert("RGB"))) == list(check_ink.pixels(b.convert("RGB")))
            expect(same, "people: every decoded pixel identical")
            expect((0, 0, 0) in {px for _, px in b.convert("RGB").getcolors(b.width * b.height)}, "people: black stays black")
        expect(b"TestCam" not in pout and export_scan.image_metadata(pout) is None, "people: EXIF dropped, scan clean")
        expect(not row["graded"] and row["people"] and row["release_on_file"], "record, people")
        # The credits file and the check.
        rows = json.load(open(os.path.join(tmp, "credits.json")))["photos"]
        expect([r["id"] for r in rows] == ["test-crop", "test-people", "test-ridge", "test-wide"], "credits rows sorted")
        # Refusals.
        refused(lambda: ingest(_candidate(licence="cc-by-sa"), raw, tmp, "d", curve), "CC BY-SA")
        refused(lambda: ingest(_candidate(licence="cc-by-nc"), raw, tmp, "d", curve), "CC BY-NC")
        refused(lambda: ingest(_candidate(sacred=True), raw, tmp, "d", curve), "a sacred place")
        refused(lambda: ingest(_candidate(creator=""), raw, tmp, "d", curve), "no creator")
        refused(lambda: ingest(_candidate(region="front-range"), raw, tmp, "d", curve), "an unknown region")
        refused(lambda: ingest(_candidate(width=641), raw, tmp, "d", curve), "a different file than reviewed")
        refused(lambda: ingest(_candidate(source_page="http://x"), raw, tmp, "d", curve), "a plain http source")
        rot, _ = _synthetic(exif=True, orient=6)
        refused(lambda: ingest(_candidate(people=True, release_on_file="2026-12-01"), rot, tmp, "d", curve),
                "a turned people photo")
        # A turned photo (stored 640 x 480, upright 480 x 640): the crop box is in its upright pixels.
        row = ingest(_candidate(id="test-turned", crop=[0, 0, 400, 600]), rot, tmp, "2026-12-07", curve)
        expect((row["width"], row["height"]) == (400, 600), "crop box on a turned photo uses its upright pixels")
        refused(lambda: ingest(_candidate(crop=[0, 0, 600, 280]), rot, tmp, "d", curve), "a crop outside the turned photo")
        refused(lambda: ingest(_candidate(people=True), raw, tmp, "d", curve), "a people photo with no release")
        cmyk = io.BytesIO()
        Image.new("CMYK", (640, 480)).save(cmyk, "JPEG")
        refused(lambda: ingest(_candidate(), cmyk.getvalue(), tmp, "d", curve), "a CMYK photo")
        buf = io.BytesIO()
        Image.new("RGB", (640, 480), (200, 200, 200)).save(buf, "PNG")
        refused(lambda: ingest(_candidate(people=True), buf.getvalue(), tmp, "d", curve), "a people PNG")
        refused(lambda: ingest(_candidate(), b"not an image", tmp, "d", curve), "bytes that are not an image")
        refused(lambda: ingest(_candidate(approved=""), raw, tmp, "d", curve), "a candidate the owner has not approved")
        refused(lambda: ingest(_candidate(crop=[0, 0, 641, 480]), raw, tmp, "d", curve), "a crop outside the file")
        refused(lambda: ingest(_candidate(people=True, release_on_file="2026-12-01", crop=[0, 0, 320, 240]), raw, tmp,
                               "d", curve), "a cropped people photo")
        # --check on a tree: a clean one, then three broken copies.
        root = os.path.join(tmp, "tree")
        os.makedirs(os.path.join(root, "art", "photos"))
        os.makedirs(os.path.join(root, "art", "direction"))
        os.makedirs(os.path.join(root, "research", "color"))
        with open(os.path.join(root, "research", "color", "state.yaml"), "w") as fh:
            fh.write("- {name: Blue, hex: \"#001970\"}\n")
        with open(os.path.join(root, "art", "direction", "13-photography.md"), "w") as fh:
            fh.write("| PM-01 | x |\n")
        out_dir = os.path.join(root, "dist", "photos")
        good = _candidate()
        with open(os.path.join(root, "art", "photos", "starter-set.json"), "w") as fh:
            json.dump({"candidates": [good]}, fh)
        ingest(good, raw, out_dir, "2026-12-07", curve)
        found, _ = check(root)
        expect(not found, "check: clean tree has no findings: " + "; ".join(found))
        with open(os.path.join(out_dir, "test-ridge.jpg"), "ab") as fh:
            fh.write(b"\x00")
        found, _ = check(root)
        expect(any("sha256" in f for f in found), "check: a changed file is found")
        os.replace(os.path.join(out_dir, "credits.json"), os.path.join(tmp, "credits.keep"))
        found, _ = check(root)
        expect(any("no credits.json" in f for f in found), "check: photos with no credits file are found")
        with open(os.path.join(root, "art", "direction", "13-photography.md"), "w") as fh:
            fh.write("| PM-09 | x |\n")
        os.remove(os.path.join(out_dir, "test-ridge.jpg"))
        found, _ = check(root)
        expect(any("is not in art/direction" in f for f in found), "check: a shot that is not in the rules is found")
        with open(os.path.join(root, "art", "photos", "starter-set.json"), "w") as fh:
            json.dump({"candidates": []}, fh)
        found, _ = check(root)
        expect(any("no candidates" in f for f in found), "check: an empty candidate list is found")
    if bad:
        print("photo_grade: self-test FAILED:")
        for b in bad:
            print("  -", b)
        return 1
    print("photo_grade: self-test passed (graded, crop, turned and people paths, 16 refusals, 5 check cases)")
    return 0


def main(argv):
    args = argv[1:]
    try:
        import PIL  # noqa: F401
    except ImportError:
        print("photo_grade: Pillow is missing; could not run")
        return 3
    if args == ["--self-test"]:
        return self_test()
    if args == ["--check"]:
        try:
            found, notes = check()
        except (OSError, ValueError, KeyError) as exc:
            print(f"photo_grade: could not check: {exc}")
            return 3
        for n in notes:
            print("photo_grade: " + n)
        for f in found:
            print("photo_grade: FINDING " + f)
        if not found:
            print("photo_grade: clean")
        return 1 if found else 0
    if args[:1] == ["ingest"] and len(args) >= 3:
        rest, out, today = args[3:], OUT_DIR, datetime.date.today().isoformat()
        while rest:
            if rest[0] == "--out" and len(rest) > 1:
                out, rest = rest[1], rest[2:]
            elif rest[0] == "--date" and len(rest) > 1:
                today, rest = rest[1], rest[2:]
            else:
                break
        if rest:
            print("usage: photo_grade.py ingest ID FILE [--out DIR] [--date YYYY-MM-DD]", file=sys.stderr)
            return 2
        try:
            cands = {c["id"]: c for c in load_set()["candidates"]}
            if args[1] not in cands:
                raise Refused(f"{args[1]} is not in art/photos/starter-set.json")
            with open(args[2], "rb") as fh:
                raw = fh.read()
            row = ingest(cands[args[1]], raw, out, today)
        except (OSError, ValueError, KeyError) as exc:
            print(f"photo_grade: {exc}")
            return 2
        print(f"photo_grade: {row['file']}: {row['width']} x {row['height']}, {row['bytes']} bytes, "
              + ("kept exactly (people)" if row["people"] else "graded"))
        if row["people"]:
            print("photo_grade: add its raster exception to tools/check_ink_exempt.json (decision 98) before the PR")
        return 0
    print(__doc__.split("\n\n")[0], file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
