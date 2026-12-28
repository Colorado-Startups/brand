#!/usr/bin/env python3
"""Frame check for the Rive scenes (issue #83, decision 117): every frame of every state, rendered over white.

    uv run --no-project --with pillow==13.0.0 --with numpy==2.5.5 python art/rive/frame_check.py [name ...] [--json out]

It copies each art/rive/<name> project to a scratch folder, adds a white ground under everything, and drives the
Rive CLI headless (`rive <dir> --commands`), one capture per frame at 60 fps. Then, per state:

  flash   WCAG 2.3.1 counts a flash as an opposing swing of 0.1 in relative luminance over an area. The frame is
          cut into a 4 x 4 grid and each block's mean luminance is tracked; pass when no block swings by 0.1
          within any one second, so nothing can flash at all, a stricter bar than 3 a second. Moving edges are
          motion, not flash, and do not count. `motion_share_max` reports the share of pixels that change by 0.1
          between two frames, for reading only.
  camera  the frame never moves: each edge keeps the coverage it has at rest, within 2 points, and no ground
          shows through a full-bleed scene. Pass on every frame.
  stops   autoplay ends within 5 s: frames from 5 s to 6 s are identical (art/motion/04-sources.md).
  floor   nothing darker than navy #001970: tools/check_ink.py's raster rule (under-floor share 0.1%, largest
          patch 16 px) on every 10th frame.

Exit 1 on any failure. The CLI renders locally; CI has no Rive CLI, so the results are written into each scene's
dist/rive/<name>.json by the person who builds, and this file is how anyone repeats them.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import check_ink  # noqa: E402  (the floor rule lives there; this reuses it rather than restating it)

HERE = os.path.join(ROOT, "art", "rive")
sys.path.insert(0, HERE)
from sidecars import project_sha256  # noqa: E402  (the same hash the sidecars check)
FLASH_DELTA, GRID, EDGE_POINTS = 0.1, 4, 0.02


def luminance(rgb):
    c = rgb.astype(float) / 255.0
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return lin @ np.array([0.2126, 0.7152, 0.0722])


def scenarios(name, w, h):
    """(state, commands, stop_check) per scene kind. Pointer coordinates are artboard px."""
    every = lambda n: ["advance 1", "shot"] * n  # noqa: E731
    sweep = []
    for i in range(48):
        x = int(w * (0.05 + 0.9 * i / 47))
        sweep += [f"pointer move@{x},{int(h * 0.3)}", "advance 1", "shot"]
    idle = ("idle", every(360), True)
    if name.startswith("crest-"):
        return [idle,
                ("hover", [f"pointer move@{w // 2},{h // 2 - 8}"] + every(60) + [f"pointer exit@{w // 2},{h - 2}"] + every(60), False)]
    if name.startswith("keeper-"):
        return [idle,
                ("greet", ["data greet=1"] + every(120), False),
                ("think", ["data think=true"] + every(240) + ["data think=false"] + every(60), False),
                ("celebrate", ["data celebrate=1"] + every(150), False),
                ("eyes follow", sweep + [f"pointer exit@{w - 2},{h // 2}"] + every(60), False)]
    return [idle,
            ("pointer", sweep + [f"pointer exit@{w - 2},{h // 2}"] + every(60), False),
            ("paused", [f"pointer move@{w // 4},{h // 4}", "advance 5", "data paused=true"] + every(90), False)]


def with_ground(src, dst, w, h):
    shutil.copytree(src, dst)
    p = os.path.join(dst, "scene.rml")
    s = open(p).read()
    ground = (f'        <Shape x="{w / 2}" y="{h / 2}" name="Check ground" id="0:999999">\n'
              f'            <Rectangle width="{w}" height="{h}" originX="0.5" originY="0.5" name="Path"/>\n'
              '            <Fill name="Fill"><SolidColor colorValue="FFFFFFFF" name="White"/></Fill>\n'
              '        </Shape>\n')
    i = s.index("        <StateMachine ")
    open(p, "w").write(s[:i] + ground + s[i:])


def size_of(project):
    s = open(os.path.join(project, "scene.rml")).read()
    m = re.search(r'<Artboard [^>]*width="([\d.]+)" height="([\d.]+)"', s)
    if not m:
        raise ValueError(f"{project}: no artboard size in scene.rml")
    return int(float(m.group(1))), int(float(m.group(2)))


def run(project, cmds, out):
    lines, n = [], 0
    for c in cmds:
        if c == "shot":
            lines.append(f"screenshot {out}/f{n:05d}.png")
            n += 1
        else:
            lines.append(c)
    lines.append("quit")
    r = subprocess.run(["rive", project, "--commands"], input="\n".join(lines) + "\n", capture_output=True, text=True)
    errs = [ln for ln in r.stdout.splitlines() if ln.startswith("err")]
    if r.returncode or errs:
        raise RuntimeError(f"rive --commands failed: {errs[:3] or r.stderr[-400:]}")
    return [os.path.join(out, f"f{i:05d}.png") for i in range(n)]


def edges(rgb):
    content = (rgb < 250).any(2)
    return np.array([content[0].mean(), content[-1].mean(), content[:, 0].mean(), content[:, -1].mean()])


def check(name, floor):
    project = os.path.join(HERE, name)
    w, h = size_of(project)
    tmp = tempfile.mkdtemp(prefix=f"frame-check-{name}-")
    out = {"scene": name, "project_sha256": project_sha256(project), "states": {}, "pass": True}
    try:
        grounded = os.path.join(tmp, "scene")
        with_ground(project, grounded, w, h)
        full_bleed = name.startswith("hero-")
        rest_edges = None
        for state, cmds, stop in scenarios(name, w, h):
            shots = os.path.join(tmp, state.replace(" ", "-"))
            os.makedirs(shots)
            frames = run(grounded, ["reload"] + cmds, shots)
            prev, motion, cam, under, patch, white = None, 0.0, 0.0, 0.0, 0, 0
            blocks = []
            tail = []
            for i, f in enumerate(frames):
                rgb = np.array(Image.open(f).convert("RGB"))
                y = luminance(rgb)
                if prev is not None:
                    motion = max(motion, float((np.abs(y - prev) >= FLASH_DELTA).mean()))
                prev = y
                hh, ww = (y.shape[0] // GRID) * GRID, (y.shape[1] // GRID) * GRID
                blocks.append(y[:hh, :ww].reshape(GRID, hh // GRID, GRID, ww // GRID).mean((1, 3)).ravel())
                e = edges(rgb)
                if rest_edges is None:
                    rest_edges = e
                cam = max(cam, float(np.abs(e - rest_edges).max()))
                if full_bleed:
                    white = max(white, int((rgb >= 254).all(2).sum()))
                if i % 10 == 0:
                    m = check_ink.measure(Image.fromarray(rgb), floor)
                    under, patch = max(under, m["under"] / m["px"]), max(patch, m["patch"])
                if stop and 300 <= i < 360:
                    tail.append(rgb)
            b = np.array(blocks)
            swing = max(float((b[j:j + 60].max(0) - b[j:j + 60].min(0)).max()) for j in range(max(1, len(b) - 59)))
            res = {"frames": len(frames), "flash_swing_max": round(swing, 4), "motion_share_max": round(motion, 4),
                   "edge_drift_max": round(cam, 4), "under_floor_share_max": round(under, 5), "under_floor_patch_max": patch}
            ok = swing < FLASH_DELTA and cam <= EDGE_POINTS and under <= check_ink.RASTER_SHARE and patch <= check_ink.RASTER_PATCH
            if full_bleed:
                res["uncovered_px_max"] = white
                ok = ok and white <= max(50, int(0.0005 * w * h))
            if stop:
                still = max(int(np.abs(t.astype(int) - tail[0].astype(int)).max()) for t in tail)
                res["moves_after_5s_max_delta"] = still
                ok = ok and still <= 1
            res["pass"] = ok
            out["states"][state] = res
            out["pass"] = out["pass"] and ok
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return out


def main(argv):
    js = None
    if "--json" in argv:
        js = argv[argv.index("--json") + 1]
        argv = [a for a in argv if a not in ("--json", js)]
    names = argv or sorted(d for d in os.listdir(HERE) if os.path.isfile(os.path.join(HERE, d, "scene.rml")))
    floor = check_ink.Floor(check_ink.read_navy(ROOT))
    results, bad = {}, 0
    for n in names:
        r = check(n, floor)
        results[n] = r
        bad += not r["pass"]
        for s, v in r["states"].items():
            flags = " ".join(f"{k}={v[k]}" for k in v if k not in ("pass",))
            print(f"{'PASS' if v['pass'] else 'FAIL'}  {n:24s} {s:12s} {flags}")
    if js:
        with open(js, "w") as fh:
            json.dump(results, fh, indent=1, sort_keys=True)
            fh.write("\n")
    print(f"frame_check: {len(names) - bad} of {len(names)} scenes pass")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
