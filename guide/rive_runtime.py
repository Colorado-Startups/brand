#!/usr/bin/env python3
"""The Rive web runtime the guide plays dist/rive/*.riv with (decision 121): guide/public/rive/.

    python3 -I guide/rive_runtime.py           fetch the pinned package with npm pack, check it, write the files
    python3 -I guide/rive_runtime.py --check   the same in memory: exit 1 when a committed file differs

The package is @rive-app/canvas-lite, Rive's own runtime on the browser's 2D canvas, MIT. Lite plays raster images, meshes,
bones, state machines and view models, which is all the eleven scenes use; it leaves out Rive Text and audio, so its
WASM is 0.9 MB where the full canvas runtime's is 2.4 MB. The tarball must match the registry's sha512 pinned here.
Two edits make the bundle pass this repo's public checks, and change no code: the 54 em dashes in its comments become
hyphens (tools/check_dashes.py), and the contributors list of its embedded package.json, which carries five email
addresses, is dropped (tools/vendor/export_scan.py). Rive's MIT text goes beside it as LICENSE.txt.
Needs npm and the network, so it is not part of tools/verify.sh. Exit: 0 written or matching, 1 a mismatch, 2 usage,
3 could not fetch.
"""
import base64
import hashlib
import io
import os
import re
import subprocess
import sys
import tarfile
import tempfile

PACKAGE, VERSION = "@rive-app/canvas-lite", "2.57.1"  # 2.57.1 of 2026-12-02; 2.58.0 came out the day this was pinned
INTEGRITY = ("sha512-LrvAMM4WQ/wgDO/s/C+P2qc4Hrxi81m6DkjMX84SUw4uONyXc+wXshqI4FURjbk7oXqCQXnruF87NXasCD2Qyw=="
             )  # the registry's dist.integrity for 2.57.1, read 2026-12-07
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public", "rive")
DASHES, EM = 54, "\u2014"  # written as an escape, so this file passes tools/check_dashes.py
LICENSE = """MIT License

Copyright (c) 2020-2021 Rive

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

From github.com/rive-app/rive-wasm/blob/master/LICENSE (blob 92a1c4bf), the licence the npm package
@rive-app/canvas-lite names. rive.js here is that package's rive.js, version 2.57.1, with two edits that change no
code: the em dashes in its comments are hyphens, and its embedded package.json has no contributors list.
guide/rive_runtime.py makes both edits and checks the package's sha512 first.
"""


def fetch():
    """(rive.js, rive.wasm) from the registry tarball, after its sha512 matches INTEGRITY."""
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run(["npm", "pack", f"{PACKAGE}@{VERSION}", "--silent", "--pack-destination", tmp],
                           capture_output=True, text=True)
        if r.returncode:
            raise OSError(f"npm pack exited {r.returncode}: {r.stderr.strip()[:300]}")
        name = os.path.join(tmp, r.stdout.strip().splitlines()[-1])
        raw = open(name, "rb").read()
    got = "sha512-" + base64.b64encode(hashlib.sha512(raw).digest()).decode()
    if got != INTEGRITY:
        raise ValueError(f"{PACKAGE}@{VERSION}: sha512 {got}, pinned {INTEGRITY}")
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as tar:  # read two members by name; nothing is extracted
        out = []
        for f in ("rive.js", "rive.wasm"):
            member = tar.extractfile(f"package/{f}")
            if member is None:
                raise ValueError(f"{PACKAGE}@{VERSION}: package/{f} is not a file")
            out.append(member.read())
    return out[0], out[1]


def edit(js):
    text = js.decode("utf-8")
    if text.count(EM) != DASHES:
        raise ValueError(f"rive.js has {text.count(EM)} em dashes, {DASHES} expected: read the new bundle first")
    people = re.findall(r'"contributors":\[[^\]]*\],', text)
    if len(people) != 1:
        raise ValueError(f"rive.js has {len(people)} contributors lists, 1 expected: read the new bundle first")
    return text.replace(EM, "-").replace(people[0], "").encode("utf-8")


def main(argv):
    if argv not in ([], ["--check"]):
        print((__doc__ or "").split("\n\n")[1], file=sys.stderr)
        return 2
    try:
        js, wasm = fetch()
    except OSError as exc:
        print(f"rive_runtime: could not fetch {PACKAGE}@{VERSION}: {exc}")
        return 3
    except ValueError as exc:
        print(f"rive_runtime: {exc}")
        return 1
    files = {"rive.js": edit(js), "rive.wasm": wasm, "LICENSE.txt": LICENSE.encode("utf-8")}
    if argv == ["--check"]:
        bad = [f for f, b in files.items() if not os.path.exists(os.path.join(OUT, f)) or open(os.path.join(OUT, f), "rb").read() != b]
        for f in files:
            print(f"rive_runtime --check: guide/public/rive/{f}: {'differs' if f in bad else 'matches'}")
        return 1 if bad else 0
    os.makedirs(OUT, exist_ok=True)
    for f, b in files.items():
        with open(os.path.join(OUT, f), "wb") as fh:
            fh.write(b)
        print(f"rive_runtime: guide/public/rive/{f}: {len(b)} bytes, sha256 {hashlib.sha256(b).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
