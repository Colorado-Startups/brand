#!/usr/bin/env python3
"""Build the three release kits from dist/ (unit U31, decision 116).

  python3 -I tools/build_kits.py --out DIR [--tag vX.Y.Z]   write the three zips and SHA256SUMS into DIR
  python3 -I tools/build_kits.py --self-test                 the rules on a made-up dist/, then the kits from today's dist/

Every kit fills from the downloads rows in dist/brand.json, so a file that lands in dist/ later joins with no change
here: loops and 3D join the brand kit, and seals join all three through logo/. Each file is checked against its row's
size and sha256 before it goes in, the check brand_pull.py makes on a pin (decision 10), so a file that disagrees with brand.json never ships.

  brand-kit.zip      The asset library (plan deliverable 27): every downloads row, and brand.json itself
  organizer-kit.zip  Region organizers (deliverable 23): logos, every template, the photos, the painted place and region art
  press-kit.zip      Press and partners (deliverable 23): logos, the slide templates, the photos. The core register, which
                     the glossary gives to press and decks, so no lore art

Logos are logo/, crests/ and lockups/; lockups/ and regions/ are the plan's homes for files still to land. Each kit also
holds boilerplate.md and fact-sheet.md, written from brand.json, and SHA256SUMS for its own files. DIR also gets a
SHA256SUMS for the three zips, which the release workflow (.github/workflows/release.yml) attaches beside them. A zip is
stored, not deflated, with fixed dates: its images and clips are compressed already, and one dist/ makes the same bytes
on any machine.

Exit: 0 built or self-test passed, 1 a file disagrees with its row or the self-test failed, 2 usage.
"""

import argparse
import hashlib
import io
import json
import os
import re
import sys
import tempfile
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
GUIDE = "https://colorado-startups.github.io/brand/"
LOGOS = ("logo/", "crests/", "lockups/")
KITS = (  # name, and the dist/ path prefixes it takes; None takes every row
    ("brand-kit", None),
    ("organizer-kit", LOGOS + ("templates/", "photos/", "places/", "regions/")),
    ("press-kit", LOGOS + ("templates/slide-", "photos/")),
)
PLAN = {"logos": LOGOS, "templates": ("templates/",), "photos": ("photos/", "places/", "regions/")}  # deliverable 23
DOCS = ("boilerplate.md", "fact-sheet.md", "SHA256SUMS")
TAG = re.compile(r"v\d+\.\d+\.\d+(-[0-9A-Za-z.]+)?")


class Finding(Exception):
    pass


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def read_rows(dist, brand):
    """Every downloads row's bytes, each checked against the row's size and sha256."""
    out = {}
    for row in brand["downloads"]:
        rel = row["file"]
        if rel.startswith("/") or "\\" in rel or ".." in rel.split("/"):
            raise Finding(f"{rel}: not a path inside dist/")
        try:
            with open(os.path.join(dist, rel), "rb") as f:
                blob = f.read()
        except OSError:
            raise Finding(f"dist/{rel}: brand.json lists it, but it is missing. Rebuild with tools/build_guide_data.py")
        if len(blob) != row["bytes"] or sha(blob) != row["sha256"]:
            raise Finding(f"dist/{rel}: not the bytes brand.json records. Rebuild with tools/build_guide_data.py")
        out[rel] = blob
    return out


def boilerplate(brand):
    lines = [f"# {brand['name']} boilerplate", "", "Copy each one word for word.", ""]
    for b in brand["words"]["boilerplates"]:
        lines += [f"## {b['id'].capitalize()}", "", b["text"], ""]
    return "\n".join(lines)


def fact_sheet(brand, names, blobs, tag):
    """One page of facts, every one read from brand.json. Credits list only the pictures in this kit."""
    use = brand["use"]
    lines = [f"# {brand['name']} fact sheet", "", brand["positioning"]["descriptor"], "", "## What it stands for", ""]
    lines += [f"- **{x['label']}.** {x['statement'].rstrip('.')}." for x in brand["pyramid"]]
    lines += ["", "## Regions", "", "| Region | What it is |", "|---|---|"]
    lines += [f"| {n['name']} | {n['plain'][:1].upper()}{n['plain'][1:]} |" for n in brand["architecture"]["nodes"] if n["parent"] == "regions"]
    lines += ["", "## Colors", "", "| Color | Hex | Pantone | CMYK |", "|---|---|---|---|"]
    lines += [f"| {c['name']} | {c['hex']} | {c['pms']} | {' '.join(map(str, c['cmyk']))} |" for c in brand["color"]["primary"]]
    lines += [""] + [f"- Never {t}." for t in brand["color"]["never"]]
    lines += ["", "## Type", "", "| Family | Use |", "|---|---|"]
    lines += [f"| {t['family']} | {t['use']} |" for t in brand["type"]]
    lines += ["", "## Using the name and marks", "", "Fine without asking:", ""] + [f"- {t}" for t in use["fine"]]
    lines += ["", "One ask:", ""] + [f"- {t}" for t in use["ask"]] + ["", f"Contact: {use['contact']}", ""]
    credits = []
    if "photos/credits.json" in names:
        rows = json.loads(blobs["photos/credits.json"])["photos"]
        credits += [f"- `photos/{r['file']}`: {r['credit_line']}" for r in rows if f"photos/{r['file']}" in names]
    def credit_entry(x):
        parts = [x["credit"]]
        if x.get("licence_url"):
            parts.append(f"<{x['licence_url']}>")
        if x.get("source_url"):
            parts.append(f"<{x['source_url']}>")
        return f"- `{x['file']}`: {' · '.join(parts)}"
    credits += [credit_entry(x) for x in brand.get("places", []) if x["file"] in names and x.get("credit")]
    credits += [credit_entry(x) for x in brand.get("regions_art", []) if x["file"] in names and x.get("credit")]
    if credits:
        lines += ["## Credits", "", "Each credit runs with its picture.", ""] + credits + [""]
    source = f"release {tag} of {brand['repo']}" if tag else brand["repo"]
    lines += ["## This kit", "", f"From {source}. The brand guide: {GUIDE}", "",
              "Check every file: `sha256sum -c SHA256SUMS`, or `shasum -a 256 -c SHA256SUMS` on a Mac.", ""]
    return "\n".join(lines)


def sums(entries):
    return "".join(f"{sha(blob)}  {name}\n" for name, blob in sorted(entries.items())).encode()


def zip_bytes(kit, entries):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as z:
        for name in sorted(entries):
            info = zipfile.ZipInfo(f"{kit}/{name}", (1980, 1, 1, 0, 0, 0))
            info.create_system, info.external_attr = 3, 0o644 << 16
            z.writestr(info, entries[name])
    return buf.getvalue()


def build(dist, tag=None):
    """{zip name: (zip bytes, the names inside it under the kit folder)}."""
    with open(os.path.join(dist, "brand.json"), "rb") as f:
        raw = f.read()
    brand = json.loads(raw)
    blobs = read_rows(dist, brand)
    out = {}
    for kit, prefixes in KITS:
        entries = {n: b for n, b in blobs.items() if prefixes is None or n.startswith(prefixes)}
        if prefixes is None:
            entries["brand.json"] = raw
        if any(d in entries for d in DOCS):
            raise Finding(f"{kit}: a dist/ file takes the name of a kit file, one of {', '.join(DOCS)}")
        entries["boilerplate.md"] = boilerplate(brand).encode()
        entries["fact-sheet.md"] = fact_sheet(brand, entries, blobs, tag).encode()
        entries["SHA256SUMS"] = sums(entries)
        out[f"{kit}.zip"] = (zip_bytes(kit, entries), sorted(entries))
    return out


def write(built, out):
    os.makedirs(out, exist_ok=True)
    for name, (blob, _) in built.items():
        with open(os.path.join(out, name), "wb") as f:
            f.write(blob)
    with open(os.path.join(out, "SHA256SUMS"), "wb") as f:
        f.write(sums({name: blob for name, (blob, _) in built.items()}))


def report(built):
    for name, (blob, names) in built.items():
        print(f"{name:18} {len(names):4} files {len(blob) / 1e6:7.1f} MB  sha256 {sha(blob)}")


# ---- Self-test: a made-up dist/, then today's dist/ ----

def self_test():
    fails = []

    def check(ok, what):
        if not ok:
            fails.append(what)

    def unzip(blob, kit):
        with zipfile.ZipFile(io.BytesIO(blob)) as z:
            return {n[len(kit) + 1:]: z.read(n) for n in z.namelist()}

    fixture = {
        "logo/emblem-512.png": b"emblem", "logo/seal-512.png": b"a seal that lands later", "crests/fluxon-ridge-512.png": b"crest",
        "templates/slide-title-1920x1080.png": b"slide", "templates/event-poster-1800x2400.png": b"poster",
        "photos/aspens.jpg": b"aspens", "places/denver.jpg": b"denver", "regions/photon-mountain.jpg": b"region",
        "clips/space.mp4": b"a loop", "3d/dragon.glb": b"a model", "tokens.css": b":root{}", "figma/base.tokens.json": b"{}",
        "social/brand.jpg": b"card", "website/stone.png": b"stone",
        "photos/credits.json": json.dumps({"photos": [{"file": "aspens.jpg", "credit_line": "Photo: A. Maker, CC0"}]}).encode(),
    }
    brand = {
        "name": "Colorado Startups", "repo": "https://github.com/Colorado-Startups/brand",
        "pyramid": [{"label": "Purpose", "statement": "Founders help founders."}],
        "positioning": {"descriptor": "A community of founders."},
        "words": {"boilerplates": [{"id": "short", "text": "Colorado Startups is a community of founders."}]},
        "architecture": {"nodes": [{"name": "Fluxon Ridge", "plain": "the chapter for Southern Colorado", "parent": "regions"},
                                   {"name": "the keepers", "plain": "AI helpers", "parent": "colorado-startups"}]},
        "color": {"primary": [{"name": "Blue", "hex": "#001970", "pms": "2748C", "cmyk": [100, 94, 24, 23]}],
                  "never": ["the State Seal"]},
        "type": [{"family": "Aileron", "use": "The name on art"}],
        "use": {"fine": ["Use the name."], "ask": ["Say so."], "contact": "https://coloradostartups.org/contact/"},
        "places": [{"file": "places/denver.jpg", "credit": "Public-domain photo, edited"}],
        "regions_art": [{"file": "regions/photon-mountain.jpg", "credit": "Photo by Arjun Gopalakrishna, CC BY 3.0, cropped and edited",
                         "licence_url": "https://creativecommons.org/licenses/by/3.0/",
                         "source_url": "https://commons.wikimedia.org/wiki/File:Boulder_Flatirons_Wiknic.png"}],
        "downloads": [{"file": f, "bytes": len(b), "sha256": sha(b)} for f, b in sorted(fixture.items())],
    }
    logos = {"logo/emblem-512.png", "logo/seal-512.png", "crests/fluxon-ridge-512.png"}
    expect = {
        "brand-kit.zip": set(fixture) | {"brand.json"},
        "organizer-kit.zip": logos | {"templates/slide-title-1920x1080.png", "templates/event-poster-1800x2400.png",
                                      "photos/aspens.jpg", "photos/credits.json", "places/denver.jpg", "regions/photon-mountain.jpg"},
        "press-kit.zip": logos | {"templates/slide-title-1920x1080.png", "photos/aspens.jpg", "photos/credits.json"},
    }

    def make(tmp, files, rows):
        dist = os.path.join(tmp, "dist")
        for rel, blob in files.items():
            os.makedirs(os.path.dirname(os.path.join(dist, rel)), exist_ok=True)
            with open(os.path.join(dist, rel), "wb") as f:
                f.write(blob)
        with open(os.path.join(dist, "brand.json"), "w", encoding="utf-8") as f:
            json.dump(dict(brand, downloads=rows), f)
        return dist

    def refused(files, rows, what):
        with tempfile.TemporaryDirectory() as tmp:
            try:
                build(make(tmp, files, rows))
                fails.append(f"not refused: {what}")
            except Finding:
                pass

    with tempfile.TemporaryDirectory() as tmp:
        dist = make(tmp, fixture, brand["downloads"])
        built = build(dist, "v9.9.9-test.1")
        check(list(built) == [f"{k}.zip" for k, _ in KITS], "the three kits, in order")
        for name, (blob, names) in built.items():
            kit = name[:-4]
            files = unzip(blob, kit)
            check(set(files) == expect[name] | set(DOCS), f"{name}: holds {sorted(set(files) ^ (expect[name] | set(DOCS)))} wrongly")
            check(set(names) == set(files), f"{name}: the names it reports are not the names inside")
            lines = files.get("SHA256SUMS", b"").decode().splitlines()
            check(len(lines) == len(files) - 1, f"{name}: SHA256SUMS does not list every other file")
            for line in lines:
                digest, _, rel = line.partition("  ")
                check(rel in files and sha(files[rel]) == digest, f"{name}: SHA256SUMS line for {rel} is wrong")
                check(rel not in fixture or digest == sha(fixture[rel]), f"{name}: {rel} is not the bytes of its row")
            sheet = files.get("fact-sheet.md", b"").decode()
            for doc in ("fact-sheet.md", "boilerplate.md"):
                text = files.get(doc, b"").decode()
                check("\u2014" not in text and " \u2013 " not in text, f"{name}: {doc} has a dash the dash rule bans")
            check("release v9.9.9-test.1 of" in sheet, f"{name}: the fact sheet does not name the release")
            check("| Fluxon Ridge | The chapter for Southern Colorado |" in sheet and "AI helpers" not in sheet,
                  f"{name}: the region table is wrong")
            check("Photo: A. Maker, CC0" in sheet, f"{name}: the photo credit is missing")
            check(("Public-domain photo, edited" in sheet) == ("places/denver.jpg" in files), f"{name}: place credit wrong")
            check(("Arjun Gopalakrishna, CC BY 3.0" in sheet) == ("regions/photon-mountain.jpg" in files), f"{name}: region credit wrong")
            check(("https://creativecommons.org/licenses/by/3.0/" in sheet) == ("regions/photon-mountain.jpg" in files), f"{name}: region licence URL wrong")
            check(("<https://creativecommons.org/licenses/by/3.0/>" in sheet) == ("regions/photon-mountain.jpg" in files), f"{name}: region licence URL is not bracketed")
            check("Colorado Startups is a community of founders." in files.get("boilerplate.md", b"").decode(),
                  f"{name}: the boilerplate is missing")
        again = build(dist, "v9.9.9-test.1")
        check(all(again[n][0] == built[n][0] for n in built), "the same dist/ does not make the same bytes")
        out = os.path.join(tmp, "out")
        write(built, out)
        check(sorted(os.listdir(out)) == sorted(list(built) + ["SHA256SUMS"]), "--out does not hold the zips and SHA256SUMS")
        with open(os.path.join(out, "SHA256SUMS"), encoding="utf-8") as f:
            for line in f.read().splitlines():
                digest, _, name = line.partition("  ")
                with open(os.path.join(out, name), "rb") as z:
                    check(sha(z.read()) == digest, f"SHA256SUMS line for {name} is wrong")

    rows = brand["downloads"]
    refused(dict(fixture, **{"logo/emblem-512.png": b"changed"}), rows, "a file that is not its row's bytes")
    refused({k: v for k, v in fixture.items() if k != "tokens.css"}, rows, "a missing file")
    refused(fixture, rows + [{"file": "../secret", "bytes": 1, "sha256": sha(b"x")}], "a path outside dist/")
    refused(dict(fixture, **{"boilerplate.md": b"x"}), rows + [{"file": "boilerplate.md", "bytes": 1, "sha256": sha(b"x")}],
            "a dist/ file named like a kit file")

    # Today's dist/: every row in the brand kit, and the plan's list in the other two.
    try:
        built = build(DIST)
    except Finding as e:
        fails.append(f"today's dist/: {e}")
        built = {}
    with open(os.path.join(DIST, "brand.json"), encoding="utf-8") as f:
        every = {r["file"] for r in json.load(f)["downloads"]}
    for name, (blob, names) in built.items():
        inside = set(names)
        sheet = unzip(blob, name[:-4]).get("fact-sheet.md", b"").decode()
        credited = name in ("brand-kit.zip", "organizer-kit.zip")
        for text in ("Arjun Gopalakrishna, CC BY 3.0", "https://creativecommons.org/licenses/by/3.0/",
                     "<https://creativecommons.org/licenses/by/3.0/>", "James St. John, CC BY 2.0",
                     "https://creativecommons.org/licenses/by/2.0/", "<https://creativecommons.org/licenses/by/2.0/>"):
            check((text in sheet) == credited, f"today's {name}: {text} credit wrong")
        if name == "brand-kit.zip":
            check(every | {"brand.json"} <= inside, "today's brand kit misses a downloads row")
            continue
        for part, prefixes in PLAN.items():
            check(any(n.startswith(prefixes) for n in inside), f"today's {name} has no {part}")
        check(set(DOCS) <= inside, f"today's {name} has no boilerplate, fact sheet or SHA256SUMS")
    report(built)
    for f in fails:
        print(f"FAIL: {f}")
    print(f"build_kits self-test: {'FAIL' if fails else 'pass'}, 4 refusals, 3 kits from a made-up dist/ and 3 from today's")
    return 1 if fails else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build the three release kits from dist/.")
    ap.add_argument("--out", help="write the three zips and SHA256SUMS here")
    ap.add_argument("--tag", help="the release tag the fact sheet names, such as v5.0.0-beta.1")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    if not args.out or (args.tag and not TAG.fullmatch(args.tag)):
        ap.print_usage(sys.stderr)
        print("build_kits: give --out DIR, and a --tag like v5.0.0-beta.1", file=sys.stderr)
        return 2
    try:
        built = build(DIST, args.tag)
    except Finding as e:
        print(f"build_kits: {e}", file=sys.stderr)
        return 1
    write(built, args.out)
    report(built)
    return 0


if __name__ == "__main__":
    sys.exit(main())
