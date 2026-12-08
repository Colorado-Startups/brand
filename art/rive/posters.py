#!/usr/bin/env python3
"""Poster frames for the Rive scenes (decision 121): dist/rive/<name>-poster.jpg, each scene's first frame over white.

    uv run --no-project --with pillow==13.0.0 --with numpy==2.5.5 python3 art/rive/posters.py [name ...]

The guide shows the poster until the Rive web runtime has drawn the .riv, and wherever the runtime cannot run. As
frame_check.py does, it copies art/rive/<name> (the project the .riv is compiled from) to a scratch folder, adds the
white ground, and drives the Rive CLI headless: one frame (1/60 s) into idle, then a capture. A second capture at 6 s,
after idle has stopped, must match it within MATCH of 255 on every channel, so the poster is also the pose the scene
holds. The JPEG is settled as tools/navy_point.py settles a still, at 4:4:4, and must pass tools/check_ink.py's raster
rule as written. Its XMP carries only the provenance fields tools/vendor/export_scan.py lets ship, from the sidecar.
A local preview: no Rive account, agent credit or render call is spent. Exit 1 when a scene fails.
"""
import io
import json
import os
import shutil
import sys
import tempfile
from xml.sax.saxutils import quoteattr

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, HERE)
import check_ink  # noqa: E402  (the floor and the raster rule)
import navy_point  # noqa: E402  (the JPEG settle)
from frame_check import run, size_of, with_ground  # noqa: E402  (the white ground and the CLI driver)

DIST = os.path.join(ROOT, "dist", "rive")
MATCH = 2  # frames 1 and 360 differed by at most 2 of 255 in all 11 scenes on 2026-12-07


def xmp(side, name):
    attrs = {"Iptc4xmpExt:DigitalSourceType": side["digital_source_type"], "Iptc4xmpExt:AISystemUsed": side["source_system"],
             "csart:Source": f"first frame of dist/rive/{name}.riv, rendered over white by the Rive CLI from "
                             f"art/rive/{name}; art from {side['source']}",
             "csart:ModelLicense": side["source_licence"]}
    packet = ('<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
              '<rdf:Description rdf:about="" xmlns:Iptc4xmpExt="http://iptc.org/std/Iptc4xmpExt/2008-02-29/" '
              'xmlns:csart="https://coloradostartups.org/ns/art/1.0/" '
              + " ".join(f"{k}={quoteattr(v)}" for k, v in attrs.items()) + "/></rdf:RDF></x:xmpmeta>").encode()
    seg = b"http://ns.adobe.com/xap/1.0/\x00" + packet
    return b"\xff\xe1" + (len(seg) + 2).to_bytes(2, "big") + seg


def poster(name, floor):
    project = os.path.join(HERE, name)
    with open(os.path.join(DIST, f"{name}.json"), encoding="utf-8") as fh:
        side = json.load(fh)
    w, h = size_of(project)
    tmp = tempfile.mkdtemp(prefix=f"poster-{name}-")
    try:
        scene, shots = os.path.join(tmp, "scene"), os.path.join(tmp, "shots")
        with_ground(project, scene, w, h)
        os.makedirs(shots)
        first, rest = run(scene, ["reload", "advance 1", "shot", "advance 359", "shot"], shots)
        a, b = (np.asarray(Image.open(f).convert("RGB")) for f in (first, rest))
        step = int(np.abs(a.astype(np.int16) - b.astype(np.int16)).max())
        opts = {"quality": navy_point.JPEG_QUALITY, "optimize": True, "subsampling": 0}
        jpg, rounds = navy_point.settle_jpeg(Image.fromarray(a), opts, floor)
        jpg = navy_point.jpeg_with_meta(jpg, navy_point.jpeg_head(jpg)[0][:1] + [xmp(side, name)])
        with Image.open(io.BytesIO(jpg)) as img:
            m = check_ink.measure(img, floor)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    ok = step <= MATCH and m["under"] / m["px"] <= check_ink.RASTER_SHARE and m["patch"] <= check_ink.RASTER_PATCH
    if ok:
        with open(os.path.join(DIST, f"{name}-poster.jpg"), "wb") as fh:
            fh.write(jpg)
    print(f"{'PASS' if ok else 'FAIL'}  dist/rive/{name}-poster.jpg  {w}x{h}, {len(jpg)} bytes, {rounds} encode(s), "
          f"{m['under']} px under the floor, largest patch {m['patch']} px, rest pose within {step} of {MATCH}"
          + ("" if ok else ", not written"))
    return ok


def safe(name, floor):
    """One scene's poster; a missing sidecar or a CLI error fails that scene and the rest still run."""
    try:
        return poster(name, floor)
    except (OSError, ValueError, KeyError, RuntimeError) as exc:  # RuntimeError: frame_check.run, a CLI failure
        print(f"FAIL  dist/rive/{name}-poster.jpg  not written: {type(exc).__name__}: {exc}")
        return False


def main(argv):
    names = argv or sorted(f[:-4] for f in os.listdir(DIST) if f.endswith(".riv"))
    if not names:
        print("posters: no .riv in dist/rive/")
        return 2
    floor = check_ink.Floor(check_ink.read_navy(ROOT))
    bad = sum(not safe(n, floor) for n in names)
    print(f"posters: {len(names) - bad} of {len(names)} scenes written")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
