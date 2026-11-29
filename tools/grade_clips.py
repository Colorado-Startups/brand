#!/usr/bin/env python3
"""The navy point for the theme clips (decision 99): every frame graded, encoded as the export did, tested as shipped.

The clips in dist/clips/ were made from the place paintings before U13 graded them (decisions 61, 62, 82). This does for a
clip what tools/navy_point.py does for a still, with navy_point's own curve and settle and check_ink.py's own floor:

  grade_clips.py --out DIR [NAME...]   grade dist/clips/NAME.mp4 and .webm (default: every clip) into DIR, with
                                       DIR/report.json: before and after figures for every frame, the settle rounds,
                                       ffprobe of each file, the seam and the luma steps
  grade_clips.py --check [FILE...]     the raster test on every frame of each clip as shipped (default: dist/clips/)
  grade_clips.py --records REPORT      write a report's hashes, sizes and seam into dist/clips/*.json, once the graded
                                       files are copied there; no ffmpeg needed
  grade_clips.py --self-test           the curve, floor and patch tables against navy_point and check_ink; with ffmpeg,
                                       an encode round trip and a settled synthetic clip

Grade, per file: decode every frame to RGB with ffmpeg; map it through navy_point.NavyPoint; encode with the original's
codec and the export's settings; then settle as navy_point.settle_jpeg does: decode what was encoded, lift each pixel the
encoder pushed under the floor (navy_point.lift) and the darker pixels within SPREAD px of it to the same lightness, in
each frame that fails, and encode again, until every frame passes or after ROUNDS encodes. Last, decode the file as written and test every frame:
0.1% of its pixels under the floor or less, no 8-connected patch over 16 px. The curve
and floor are held in 2^24 tables whose every entry near the line comes from navy_point's and check_ink's own Python.
A file the record says is already graded is refused: grade from the export (art/render/ltx_clips.py export).

Needs numpy and Pillow (tools/requirements.txt) and ffmpeg with ffprobe: a hosted runner (cloud-test grade-clips and
clip-check), never the Mac (rules/compute.md).
Exit: 0 pass, 1 a frame or file fails (or the self-test does), 2 usage or a refused file, 3 could not run (no numpy,
Pillow or ffmpeg; navy unreadable).
"""
import hashlib
import json
import os
import shutil
import statistics
import subprocess
import sys
import tempfile

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)  # check_ink and navy_point; run with python3 -I like every check here
import check_ink  # noqa: E402
import navy_point  # noqa: E402

ROOT = check_ink.ROOT
CLIPS = os.path.join(ROOT, "dist", "clips")
MAX_BYTES = 1_000_000  # decision 14's goal: about 1 MB a clip
# The export's settings: art/render/clip-space/app.py export(), with art/render/ltx_clips.py's defaults (webm_crf 40,
# mp4_crf 28). Those files win. Each MP4's own x264 header reads crf=28.0 with the slow preset's ref=5 and bframes=3.
ENCODERS = {
    "vp9": ["-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "40", "-row-mt", "1", "-deadline", "good", "-cpu-used", "2"],
    "h264": ["-c:v", "libx264", "-profile:v", "high", "-crf", "28", "-preset", "slow", "-movflags", "+faststart"],
}
COLOR = (("color_space", "-colorspace"), ("color_range", "-color_range"), ("color_primaries", "-color_primaries"),
         ("color_transfer", "-color_trc"))
MATRIX = {"bt709": "bt709", "smpte170m": "smpte170m", "bt470bg": "bt470", "fcc": "fcc", "smpte240m": "smpte240m",
          "bt2020nc": "bt2020", "bt2020c": "bt2020"}  # ffprobe's color_space to swscale's matrix; untagged is bt601
NEAR = 1e-6  # the numpy lightness is within 1e-15 of check_ink's; anything this close to a line gets the exact answer
# The settle for video. A codec smooths a lone lifted pixel away (actions/runs/46188706693: 6 rounds of navy_point's
# per-pixel lift left 0.05% to 0.25% of the worst frames under the floor), so a lifted pixel also lifts the darker
# pixels within SPREAD px to its own lightness. With that, the MP4s passed in 2 to 4 rounds and the WebMs (VP9) still
# had 1 to 14 frames with a patch of 17 to 24 px after 6 (actions/runs/46189704214). Lifting every frame each round
# kept moving frames that already passed (photonics.webm: 6 failing at round 5, 9 at round 10, actions/runs/46190480691),
# so only the frames that fail are settled, as the unit's brief says. That left photonics.webm with 1 failing frame at
# round 10 (actions/runs/46191398103; failing frames by round 8, 4, 7, 3, 3, 1), so a clip gets ROUNDS encodes, not
# navy_point's 6, and the settle stops at the first round in which every frame passes the raster test.
SPREAD = 2
ROUNDS = 16


def need_numpy():
    import numpy  # noqa: F401  (ImportError is the caller's "could not run")
    return numpy


# Tables over packed sRGB.

def pack(a):
    import numpy as np
    return (a[..., 0].astype(np.int32) << 16) | (a[..., 1].astype(np.int32) << 8) | a[..., 2].astype(np.int32)


def unpack(p):
    import numpy as np
    return np.stack(((p >> 16) & 255, (p >> 8) & 255, p & 255), axis=-1).astype(np.uint8)


def rgb_of(c):
    return (c >> 16) & 255, (c >> 8) & 255, c & 255


class Tables:
    """The curve and the floor as 2^24 tables, filled as colors are met. numpy picks the colors near either line; their
    entries come from navy_point.NavyPoint.rgb and check_ink.Floor.under, so every entry is theirs."""

    def __init__(self, curve, floor):
        import numpy as np
        lin = np.array([check_ink._lin(v / 255) for v in range(256)])
        self.lin, self.curve_fn, self.floor_fn = lin, curve, floor
        self.curve = _Table(np.arange(1 << 24, dtype=np.int32), lambda c: _pack1(curve.rgb(rgb_of(c))),
                            lambda new: self._L(new)[0] < navy_point.TOE + NEAR)
        self.floor = _Table(np.zeros(1 << 24, bool), lambda c: floor.under(rgb_of(c)), self._near_floor)

    def _L(self, packed):
        L, _, _, Y = oklab(packed, self.lin)
        return L, Y

    def _near_floor(self, new):
        L, Y = self._L(new)
        return (L < self.floor_fn.L - check_ink.FLOOR_SLACK + NEAR) | (Y < self.floor_fn.Y + NEAR * 1e-3)


def _pack1(rgb):
    return (rgb[0] << 16) | (rgb[1] << 8) | rgb[2]


def oklab(packed, lin):
    """check_ink.oklch's OKLab, and WCAG luminance, for packed sRGB in numpy: (L, a, b, Y)."""
    import numpy as np
    r, g, b = (lin[(packed >> s) & 255] for s in (16, 8, 0))
    lms = [k[0] * r + k[1] * g + k[2] * b for k in ((0.4122214708, 0.5363325363, 0.0514459929),
                                                    (0.2119034982, 0.6806995451, 0.1073969566),
                                                    (0.0883024619, 0.2817188376, 0.6299787005))]
    l_, m_, s_ = (np.cbrt(v) for v in lms)
    return (0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
            1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
            0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_, 0.2126 * r + 0.7152 * g + 0.0722 * b)


def oklab_to_rgb(L, a, b):
    """check_ink.oklch_to_rgb in numpy, from OKLab: sRGB as uint8, out-of-gamut channels clamped as it clamps them."""
    import numpy as np
    l, m, s = ((L + ka * a + kb * b) ** 3 for ka, kb in ((0.3963377774, 0.2158037573), (-0.1055613458, -0.0638541728),
                                                         (-0.0894841775, -1.2914855480)))
    lin = np.clip(np.stack((4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
                            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
                            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s), axis=-1), 0.0, 1.0)
    enc = np.where(lin <= 0.0031308, 12.92 * lin, 1.055 * lin ** (1 / 2.4) - 0.055)
    return np.round(enc * 255).astype(np.uint8)


class _Table:
    def __init__(self, value, exact, near):
        import numpy as np
        self.value, self.exact, self.near = value, exact, near
        self.known, self.exact_calls = np.zeros(1 << 24, bool), 0

    def __getitem__(self, packed):
        import numpy as np
        flat = packed.ravel()
        unknown = ~self.known[flat]
        if unknown.any():
            new = np.unique(flat[unknown])
            for c in new[self.near(new)].tolist():
                self.value[c] = self.exact(c)
                self.exact_calls += 1
            self.known[new] = True
        return self.value[packed]


# The raster test, per frame.

def largest_patch(mask):
    """The largest 8-connected group of True in a 2-D mask, as check_ink.largest_patch counts it (corners touch), by
    runs: each row's runs, joined in a union-find to the next row's runs they touch."""
    import numpy as np
    h, w = mask.shape
    edges = np.diff(np.pad(mask.astype(np.int8), ((0, 0), (1, 1))), axis=1)
    rows, starts = np.nonzero(edges == 1)
    _, ends = np.nonzero(edges == -1)  # exclusive; row-major order pairs each start with its end
    if not len(rows):
        return 0
    stride = w + 2
    start_key, end_key = rows * stride + starts, rows * stride + ends
    nxt = (rows + 1) * stride
    lo = np.searchsorted(end_key, nxt + starts, side="left")    # next row's runs that end at or after this start
    hi = np.searchsorted(start_key, nxt + ends, side="right")   # ... and start at or before this run's end
    counts = np.maximum(hi - lo, 0)
    a = np.repeat(np.arange(len(rows)), counts)
    b = np.arange(int(counts.sum())) - np.repeat(np.cumsum(counts) - counts, counts) + np.repeat(lo, counts)
    parent = list(range(len(rows)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for i, j in zip(a.tolist(), b.tolist()):
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[rj] = ri
    roots = [find(x) for x in range(len(rows))]
    return int(np.bincount(roots, weights=ends - starts).max())


def frame_stats(frames, tables):
    """[(under-floor pixels, largest patch)] for every frame, and the masks."""
    import numpy as np
    masks = np.stack([tables.floor[pack(f)] for f in frames])
    return [(int(m.sum()), largest_patch(m) if m.any() else 0) for m in masks], masks


def summary(stats, px):
    worst = max(range(len(stats)), key=lambda i: stats[i])
    patch = max(range(len(stats)), key=lambda i: stats[i][1])
    failing = [i for i, (u, p) in enumerate(stats) if u / px > check_ink.RASTER_SHARE or p > check_ink.RASTER_PATCH]
    return {"frames": len(stats), "px": px, "worst_under_frame": worst, "worst_under_px": stats[worst][0],
            "worst_under": f"{stats[worst][0] / px:.4%}", "worst_patch_frame": patch, "worst_patch_px": stats[patch][1],
            "mean_under": f"{sum(u for u, _ in stats) / (px * len(stats)):.4%}", "failing_frames": len(failing),
            "first_failing": failing[:5], "per_frame": [list(s) for s in stats]}


def cross_check(frame, floor, fast):
    """check_ink.measure itself on one frame, which must agree with the fast path."""
    from PIL import Image
    m = check_ink.measure(Image.fromarray(frame, "RGB"), floor)
    return {"under_px": m["under"], "patch_px": m["patch"], "agrees": (m["under"], m["patch"]) == tuple(fast)}


# ffmpeg.

def have_ffmpeg():
    """ffmpeg runs on hosted runners, never on the brand's Mac (decision 61), so it is looked for only where CI is set,
    as GitHub Actions sets it. A contributor elsewhere may set CI=1."""
    return bool(os.environ.get("CI") and shutil.which("ffmpeg") and shutil.which("ffprobe"))


def _json(cmd):
    return json.loads(subprocess.run(cmd, check=True, capture_output=True, text=True).stdout)


def probe(path):
    """What ffprobe reads: the video stream (frames counted), the container, its tags, every stream's type."""
    v = _json(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
               "stream=codec_name,profile,width,height,pix_fmt,r_frame_rate,nb_read_frames,color_space,color_range,"
               "color_primaries,color_transfer:format=duration,size,bit_rate:format_tags", "-of", "json", path])
    kinds = _json(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "json", path])
    s, f = v["streams"][0], v["format"]
    tags = {k.lower(): val for k, val in f.get("tags", {}).items()}
    return {"codec": s["codec_name"], "profile": s.get("profile"), "width": int(s["width"]), "height": int(s["height"]),
            "pix_fmt": s.get("pix_fmt"), "fps": s["r_frame_rate"], "frames": int(s["nb_read_frames"]),
            "seconds": round(float(f["duration"]), 2), "bytes": int(f["size"]), "bit_rate": int(f.get("bit_rate") or 0),
            "color": {k: s.get(k, "unknown") for k, _ in COLOR}, "encoder": tags.get("encoder"),
            "tags": {k: tags[k] for k in ("title", "comment", "description") if k in tags},
            "streams": [x["codec_type"] for x in kinds["streams"]], "sha256": sha(path)}


def matrix(info):
    return MATRIX.get(info["color"]["color_space"], "bt601"), "pc" if info["color"]["color_range"] == "pc" else "tv"


def decode(path, info, mat=None):
    """Every frame as RGB, n x h x w x 3, through the file's own matrix and range (bt601 and tv when untagged)."""
    import numpy as np
    m, rng = matrix(info)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", path, "-map", "0:v:0", "-vf",
                          f"scale=in_color_matrix={mat or m}:in_range={rng},format=rgb24", "-fps_mode", "passthrough",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], check=True, capture_output=True).stdout
    w, h = info["width"], info["height"]
    if not raw or len(raw) % (w * h * 3):
        raise ValueError(f"{path}: decoded {len(raw)} bytes, not whole {w}x{h} frames")
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)


def encode(frames, info, dest):
    """The export's encode (art/render/clip-space/app.py) from RGB frames, through the original's matrix and range,
    with its color tags and its title, comment and description; no audio."""
    n, h, w, _ = frames.shape
    m, rng = matrix(info)
    color = [x for key, flag in COLOR if info["color"].get(key, "unknown") not in ("unknown", "reserved")
             for x in (flag, info["color"][key])]
    tags = ["-map_metadata", "-1"] + [x for k, v in info["tags"].items() for x in ("-metadata", f"{k}={v}")]
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-framerate",
           info["fps"], "-i", "-", "-vf", f"scale=out_color_matrix={m}:out_range={rng},format=yuv420p", "-an",
           "-r", info["fps"], "-pix_fmt", "yuv420p", *ENCODERS[info["codec"]], *color, *tags, dest]
    r = subprocess.run(cmd, input=frames.tobytes(), capture_output=True)
    if r.returncode:
        raise RuntimeError(f"ffmpeg exited {r.returncode}: {r.stderr.decode(errors='replace')[:1500]}")


def series(path, vf):
    """Mean luma per output frame of a filter chain ending in signalstats (art/render/clip-space/app.py series)."""
    out = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", path, "-vf",
                          f"{vf},metadata=print:key=lavfi.signalstats.YAVG:file=-", "-f", "null", "-"],
                         check=True, capture_output=True, text=True).stdout
    return [float(line.split("=")[1]) for line in out.splitlines() if "YAVG=" in line]


def luma(path):
    """The flash figures of the clip Space's sheet: mean luma range, largest step, change between frames."""
    y, dy = series(path, "signalstats"), series(path, "tblend=all_mode=difference,signalstats")
    return {"luma_min": round(min(y), 1), "luma_max": round(max(y), 1),
            "largest_luma_step": round(max(abs(b - a) for a, b in zip(y, y[1:])), 2),
            "change_median": round(statistics.median(dy), 2), "change_max": round(max(dy), 2)}


def seam(mp4, tmp):
    """The export's seam check: the loop decoded twice, the change across the wrap against ordinary neighbours."""
    twice = os.path.join(tmp, "twice.mkv")
    subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", mp4, "-i", mp4, "-filter_complex",
                    "[0:v][1:v]concat=n=2:v=1:a=0[v]", "-map", "[v]", "-c:v", "ffv1", twice], check=True, capture_output=True)
    dy = series(twice, "tblend=all_mode=difference,signalstats")
    n = len(dy) // 2 + 1
    return {"loop_frames": n, "seam_change": round(dy[n - 1], 2), "ordinary_median": round(statistics.median(dy[:n - 1]), 2),
            "ordinary_max": round(max(dy[:n - 1]), 2)}


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


# Grade.

def grade(frames, tables):
    import numpy as np
    out = np.empty_like(frames)
    for i, f in enumerate(frames):
        out[i] = unpack(tables.curve[pack(f)])
    return out


def lift_pixels(work, dec, bad, lin, spread=SPREAD):
    """navy_point.lift on every pixel the encoder pushed under the floor, once per (sent, decoded) pair. Then each
    lifted pixel's lightness becomes a local floor: any pixel within `spread` px of it (a square) that is darker is
    lifted to it, its OKLab a and b kept. Returns (pixels lifted, neighbours lifted)."""
    import numpy as np
    idx = np.nonzero(bad)
    key = (pack(work[idx]).astype(np.int64) << 24) | pack(dec[idx])
    pairs, inv = np.unique(key, return_inverse=True)
    lifted = np.array([navy_point.lift(rgb_of(k >> 24), rgb_of(k & 0xFFFFFF)) for k in pairs.tolist()], np.uint8)
    work[idx] = lifted[inv.ravel()]
    if not spread:
        return int(len(inv)), 0
    target = np.zeros(bad.shape, np.float64)
    target[idx] = oklab(pack(work[idx]), lin)[0]
    near = 0
    for i in np.nonzero(bad.any(axis=(1, 2)))[0]:
        t = target[i]
        for axis in (0, 1):  # a square max filter, as two passes of shifted maxima
            out = t.copy()
            for d in range(1, spread + 1):
                for sl_dst, sl_src in ((slice(d, None), slice(None, -d)), (slice(None, -d), slice(d, None))):
                    dst, src = [slice(None)] * 2, [slice(None)] * 2
                    dst[axis], src[axis] = sl_dst, sl_src
                    np.maximum(out[tuple(dst)], t[tuple(src)], out=out[tuple(dst)])
            t = out
        L, a, b, _ = oklab(pack(work[i]), lin)
        need = t > L + 1e-4
        if need.any():
            work[i][need] = oklab_to_rgb(t[need], a[need], b[need])
            near += int(need.sum())
    return int(len(inv)), near


def passes(stats, px):
    return all(u / px <= check_ink.RASTER_SHARE and p <= check_ink.RASTER_PATCH for u, p in stats)


def settle(graded, info, path, tables):
    """Encode; in each frame that fails the raster test, lift every pixel the encode put under the floor and the
    darker pixels around it, and encode again (navy_point.settle_jpeg, frame by frame, with the spread); stop when
    every frame passes or after ROUNDS encodes. A frame that passes is left as it is."""
    import numpy as np
    work, rounds = graded.copy(), []
    px = work.shape[1] * work.shape[2]
    for r in range(1, ROUNDS + 1):
        encode(work, info, path)
        dec = decode(path, info)
        if dec.shape != work.shape:
            raise ValueError(f"encoded {work.shape[0]} frames, decoded {dec.shape[0]}")
        stats, bad = frame_stats(dec, tables)
        under = int(bad.sum())
        rounds.append({"round": r, "bytes": os.path.getsize(path), "under_px": under,
                       "frames_with_under": int(bad.any(axis=(1, 2)).sum()),
                       "frames_failing": sum(1 for u, p in stats if u / px > check_ink.RASTER_SHARE
                                             or p > check_ink.RASTER_PATCH)})
        if passes(stats, px) or r == ROUNDS:
            break
        failing = np.array([u / px > check_ink.RASTER_SHARE or p > check_ink.RASTER_PATCH for u, p in stats])
        rounds[-1]["lifted_px"], rounds[-1]["neighbours_lifted_px"] = lift_pixels(
            work, dec, bad & failing[:, None, None], tables.lin)
    return rounds


def grade_file(src, dest, tables, tmp):
    """Grade one clip file into dest; return its report entry and the problems that fail it."""
    floor = tables.floor_fn
    info = probe(src)
    problems = []
    if info["codec"] not in ENCODERS or info["pix_fmt"] != "yuv420p":
        raise ValueError(f"{src}: {info['codec']} {info['pix_fmt']} is not the export's (VP9 or H.264, yuv420p)")
    frames = decode(src, info)
    if len(frames) != info["frames"]:
        problems.append(f"decoded {len(frames)} frames, ffprobe counts {info['frames']}")
    px = info["width"] * info["height"]
    stats, _ = frame_stats(frames, tables)
    before = summary(stats, px)
    before["check_ink"] = cross_check(frames[before["worst_under_frame"]], floor, stats[before["worst_under_frame"]])
    graded = grade(frames, tables)
    moved = [int((f != g).any(axis=-1).sum()) for f, g in zip(frames, graded)]
    work = os.path.join(tmp, "settle" + os.path.splitext(src)[1])
    rounds = settle(graded, info, work, tables)
    shutil.copyfile(work, dest)
    out = probe(dest)
    shipped = decode(dest, out)
    stats, _ = frame_stats(shipped, tables)
    after = summary(stats, px)
    after["check_ink"] = [cross_check(shipped[i], floor, stats[i])
                          for i in sorted({after["worst_under_frame"], after["worst_patch_frame"]})]
    m, _ = matrix(out)
    alt = "bt709" if m != "bt709" else "bt601"
    alt_stats, _ = frame_stats(decode(dest, out, alt), tables)
    for key in ("codec", "profile", "width", "height", "pix_fmt", "fps", "frames", "seconds", "tags", "streams"):
        if out[key] != info[key]:
            problems.append(f"{key}: {info[key]} became {out[key]}")
    if len(shipped) != len(frames):
        problems.append(f"{len(frames)} frames in, {len(shipped)} out")
    if out["bytes"] >= MAX_BYTES:
        problems.append(f"{out['bytes']} bytes, over the 1 MB goal")
    if after["failing_frames"]:
        problems.append(f"{after['failing_frames']} frame(s) fail the raster test, first {after['first_failing']}")
    if not all(c["agrees"] for c in [before["check_ink"]] + after["check_ink"]):
        problems.append("check_ink.measure disagrees with the fast path")
    alt_summary = summary(alt_stats, px)
    del alt_summary["per_frame"]
    entry = {"source": info, "before": before, "toe_moved": {"mean_px": round(statistics.mean(moved)), "max_px": max(moved),
                                                             "share": f"{sum(moved) / (px * len(moved)):.2%}"},
             "rounds": rounds, "after": after, "alt_matrix": dict(alt_summary, matrix=alt), "output": out,
             "luma": {"before": luma(src), "after": luma(dest)}, "problems": problems}
    if info["codec"] == "h264":
        entry["seam"] = {"before": seam(src, tmp), "after": seam(dest, tmp)}
    return entry


def grade_all(out_dir, names, tables):
    os.makedirs(out_dir, exist_ok=True)
    report = {"tool": "tools/grade_clips.py", "decision": 99, "commit": os.environ.get("GITHUB_SHA"),
              "run": (f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}/actions/runs/"
                      f"{os.environ['GITHUB_RUN_ID']}") if os.environ.get("GITHUB_RUN_ID") else None,
              "versions": versions(), "clips": {}}
    failed = False
    for name in names:
        with open(os.path.join(CLIPS, f"{name}.json"), encoding="utf-8") as fh:
            record = json.load(fh)
        if "grade" in record:
            print(f"grade_clips: {name}: the record says it is graded already; grade from the export instead")
            return 2
        still = os.path.join(ROOT, record["still"])
        from PIL import Image
        with Image.open(still) as img:
            m = check_ink.measure(img.convert("RGB"), tables.floor_fn)
        clip = {"still": {"path": record["still"], "sha256": sha(still), "under_px": m["under"], "patch_px": m["patch"]},
                "files": {}}
        for ext in ("mp4", "webm"):
            fname = f"{name}.{ext}"
            src = os.path.join(CLIPS, fname)
            if sha(src) != record["files"][fname]["sha256"]:
                print(f"grade_clips: {fname} is not the file its record lists; grade from the export instead")
                return 2
            with tempfile.TemporaryDirectory() as tmp:
                entry = grade_file(src, os.path.join(out_dir, fname), tables, tmp)
            clip["files"][fname] = entry
            b, a = entry["before"], entry["after"]
            print(f"grade_clips: {fname}: {a['frames']} frames; worst frame {b['worst_under']} under the floor "
                  f"(patch {b['worst_patch_px']} px) before, {a['worst_under']} (patch {a['worst_patch_px']} px) after; "
                  f"{len(entry['rounds'])} round(s); {entry['source']['bytes']} to {entry['output']['bytes']} bytes"
                  + ("; " + "; ".join(entry["problems"]) if entry["problems"] else ""), flush=True)
            failed |= bool(entry["problems"])
        report["clips"][name] = clip
    report["pass"] = not failed
    with open(os.path.join(out_dir, "report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    print(f"grade_clips: {'pass' if not failed else 'FAIL'}; report in {os.path.join(out_dir, 'report.json')}")
    return 1 if failed else 0


def versions():
    import numpy
    import PIL
    ff = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True).stdout.splitlines()
    return {"python": sys.version.split()[0], "numpy": numpy.__version__, "Pillow": PIL.__version__,
            "ffmpeg": ff[0] if ff else None}


# Check, records, self-test.

def check(paths, tables):
    bad = 0
    for path in paths:
        info = probe(path)
        stats, _ = frame_stats(decode(path, info), tables)
        s = summary(stats, info["width"] * info["height"])
        bad += bool(s["failing_frames"])
        print(f"grade_clips --check: {os.path.relpath(path, ROOT)}: {s['frames']} frames, worst {s['worst_under']} under "
              f"the floor (frame {s['worst_under_frame']}), largest patch {s['worst_patch_px']} px: "
              + ("pass" if not s["failing_frames"] else f"FAIL in {s['failing_frames']} frame(s)"))
    print(f"grade_clips --check: {len(paths)} clip file(s), {bad} failing")
    return 1 if bad else 0


def write_records(report_path):
    with open(report_path, encoding="utf-8") as fh:
        report = json.load(fh)
    for name, clip in report["clips"].items():
        path = os.path.join(CLIPS, f"{name}.json")
        with open(path, encoding="utf-8") as fh:
            rec = json.load(fh)
        for fname, r in clip["files"].items():
            o = r["output"]
            if sha(os.path.join(CLIPS, fname)) != o["sha256"]:
                print(f"grade_clips --records: dist/clips/{fname} is not the report's file; copy the artifact first")
                return 2
            rec["files"][fname].update({"bytes": o["bytes"], "seconds": o["seconds"], "size": f"{o['width']}x{o['height']}",
                                        "streams": o["streams"], "comment": o["tags"].get("comment"), "sha256": o["sha256"]})
            if "seam" in r:
                rec["seam"] = r["seam"]["after"]
        rec["still_sha256"] = sha(os.path.join(ROOT, rec["still"]))
        grade_note = {"how": "the navy point (decision 82) on every frame, settled, then every frame tested as shipped "
                             "(decision 99); the seam is measured again on the graded MP4", "tool": "tools/grade_clips.py",
                      "run": report["run"], "from_sha256": {f: r["source"]["sha256"] for f, r in clip["files"].items()},
                      "settle_rounds": {f: len(r["rounds"]) for f, r in clip["files"].items()},
                      "worst_frame": {f: {"under": r["after"]["worst_under"], "patch_px": r["after"]["worst_patch_px"]}
                                      for f, r in clip["files"].items()}}
        rec = {**{k: v for k, v in rec.items() if k not in ("grade", "files")}, "grade": grade_note, "files": rec["files"]}
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
        print(f"grade_clips --records: {os.path.relpath(path, ROOT)} written")
    return 0


def self_test():
    import random
    import numpy as np
    from PIL import Image
    navy = check_ink.hex_rgb("001970")
    curve, floor = navy_point.NavyPoint(navy), check_ink.Floor(navy)
    tables, errors, rng = Tables(curve, floor), [], random.Random(7)
    levels = [round(i * 255 / 17) for i in range(18)]
    colors = [(r, g, b) for r in levels for g in levels for b in levels]
    colors += [tuple(rng.randrange(256) for _ in range(3)) for _ in range(20000)]
    colors += [(r, g, b) for r in range(4) for g in range(20, 30) for b in range(104, 120)]  # around navy
    arr = np.array(colors, np.uint8).reshape(1, -1, 3)
    for c, got, under in zip(colors, unpack(tables.curve[pack(arr)])[0].tolist(), tables.floor[pack(arr)][0].tolist()):
        if tuple(got) != curve.rgb(c):
            errors.append(f"curve table: {c} gives {tuple(got)}, navy_point gives {curve.rgb(c)}")
        if under != floor.under(c):
            errors.append(f"floor table: {c} gives {under}, check_ink gives {floor.under(c)}")
    if tuple(unpack(tables.curve[pack(np.array([[[0, 0, 0]]], np.uint8))])[0, 0]) != (0, 29, 125):
        errors.append("black should grade to #001D7D")
    masks = [np.zeros((9, 9), bool), np.ones((7, 5), bool), np.eye(17, dtype=bool), np.eye(17, dtype=bool)[::-1]]
    masks += [np.array([[rng.random() < d for _ in range(61)] for _ in range(47)]) for d in (0.05, 0.2, 0.45, 0.6, 0.9)
              for _ in range(3)]
    for m in masks:
        img = Image.new("RGBA", (m.shape[1], m.shape[0]), (255, 255, 255, 255))
        img.putdata([(0, 0, 0, 255) if v else (255, 255, 255, 255) for v in m.ravel().tolist()])
        want = check_ink.largest_patch(img, {(0, 0, 0, 255)}) if m.any() else 0
        if largest_patch(m) != want:
            errors.append(f"patch of a {m.shape} mask at {m.mean():.2f}: {largest_patch(m)}, check_ink says {want}")
    frame = np.array([[(rng.randrange(40), rng.randrange(40), rng.randrange(140)) for _ in range(80)] for _ in range(40)],
                     np.uint8)
    stats, _ = frame_stats(frame[None], tables)
    if not cross_check(frame, floor, stats[0])["agrees"]:
        errors.append(f"frame stats {stats[0]} disagree with check_ink.measure {cross_check(frame, floor, stats[0])}")
    work, dec = grade(frame[None], tables), frame[None].copy()
    bad = np.zeros(dec.shape[:3], bool)
    bad[0, 3:9, 4:20] = True
    want = [navy_point.lift(tuple(w), tuple(d)) for w, d in zip(work[bad].tolist(), dec[bad].tolist())]
    before = work.copy()
    lift_pixels(work, dec, bad, tables.lin, spread=0)
    if [tuple(p) for p in work[bad].tolist()] != want or (work[~bad] != before[~bad]).any():
        errors.append("lift_pixels without the spread differs from navy_point.lift")
    errors += _spread_tests(tables)
    for rgb in colors[:3000]:
        L, a, b, _ = (float(v[0]) for v in oklab(np.array([_pack1(rgb)]), tables.lin))
        back = tuple(oklab_to_rgb(np.array([L]), np.array([a]), np.array([b]))[0].tolist())
        L2, C2, H2 = check_ink.oklch(rgb)
        if back != check_ink.oklch_to_rgb(L2, C2, H2):
            errors.append(f"oklab_to_rgb({rgb}) gives {back}, check_ink gives {check_ink.oklch_to_rgb(L2, C2, H2)}")
    note = "no ffmpeg here (CI unset or no ffmpeg): the encode round trip and the settled clip were not run, a note"
    if have_ffmpeg():
        errors += _clip_tests(tables)
        note = "encode round trip and settled clip run"
    for e in errors[:20]:
        print("grade_clips self-test:", e)
    print("grade_clips self-test:", "pass" if not errors else f"FAIL ({len(errors)})",
          f"({len(colors)} colors, {len(masks)} masks, {tables.curve.exact_calls + tables.floor.exact_calls} exact "
          f"entries; {note})")
    return 0 if not errors else 1


def _spread_tests(tables):
    """One failing pixel in a navy field with a bright stripe: its 5 x 5 square of darker pixels rises to its lifted
    lightness, keeping a and b; the bright stripe and everything outside the square stay as they were."""
    import numpy as np
    errors = []
    work = np.zeros((1, 20, 20, 3), np.uint8)
    work[...] = (0, 29, 125)
    work[0, :, 11] = (250, 240, 200)
    dec, bad = work.copy(), np.zeros((1, 20, 20), bool)
    dec[0, 9, 9], bad[0, 9, 9] = (0, 20, 100), True
    before = work.copy()
    lift_pixels(work, dec, bad, tables.lin, spread=2)
    target = check_ink.oklch(tuple(work[0, 9, 9].tolist()))[0]
    if tuple(work[0, 9, 9].tolist()) != navy_point.lift((0, 29, 125), (0, 20, 100)):
        errors.append("spread: the failing pixel is not navy_point.lift's")
    for y in range(20):
        for x in range(20):
            got, was = tuple(work[0, y, x].tolist()), tuple(before[0, y, x].tolist())
            inside = abs(y - 9) <= 2 and abs(x - 9) <= 2 and x != 11
            if not inside and got != was:
                errors.append(f"spread: ({y}, {x}) moved, outside the square or bright")
            if inside and (y, x) != (9, 9):
                L, C, H = check_ink.oklch(got)
                if abs(L - target) > 0.005 or abs(H - check_ink.oklch(was)[2]) > 3:
                    errors.append(f"spread: ({y}, {x}) at L {L:.3f} H {H:.0f}, want L {target:.3f} and its own hue")
    return errors[:5]


def _clip_tests(tables):
    """A 12-frame synthetic clip in each codec, harsher than a painting: a black block moving across a bright gradient
    beside fine yellow stripes. It must keep its frames, size and tags through the encode; every frame fails before;
    the settle must leave fewer pixels under the floor than its first encode; and check_ink.measure must agree."""
    import numpy as np
    errors = []
    h, w, n = 128, 256, 12
    y, x = np.mgrid[0:h, 0:w]
    with tempfile.TemporaryDirectory() as tmp:
        frames = np.empty((n, h, w, 3), np.uint8)
        for i in range(n):
            frames[i, ..., 0] = (x * 255 // w + 8 * i) % 256
            frames[i, ..., 1] = y * 255 // h
            frames[i, ..., 2] = 255 - x * 255 // w
            frames[i, 20:90, 30 + 6 * i:110 + 6 * i] = (0, 0, 0)
            frames[i, 40:70, 140:250:3] = (255, 230, 0)
        for codec, ext in (("h264", ".mp4"), ("vp9", ".webm")):
            info = {"codec": codec, "fps": "24/1", "color": {k: "unknown" for k, _ in COLOR},
                    "tags": {"title": "self-test", "comment": "AI-made: self-test"}}
            src = os.path.join(tmp, "src" + ext)
            encode(frames, info, src)
            got = probe(src)
            first = decode(src, got)
            if (len(first), got["width"], got["height"], got["tags"].get("comment")) != (n, w, h, "AI-made: self-test"):
                errors.append(f"{codec}: round trip gave {len(first)} frames, {got['width']}x{got['height']}, {got['tags']}")
            entry = grade_file(src, os.path.join(tmp, "out" + ext), tables, tmp)
            rounds, after = entry["rounds"], entry["after"]
            total = sum(u for u, _ in after["per_frame"])
            if entry["before"]["failing_frames"] != n:
                errors.append(f"{codec}: {entry['before']['failing_frames']} of {n} frames fail before; want all")
            if len(rounds) > 1 and not total < rounds[0]["under_px"]:
                errors.append(f"{codec}: the settle did not help: {rounds[0]['under_px']} px under, then {total}")
            if total != rounds[-1]["under_px"]:
                errors.append(f"{codec}: the file as written has {total} px under, its last round {rounds[-1]['under_px']}")
            if not all(c["agrees"] for c in [entry["before"]["check_ink"]] + after["check_ink"]):
                errors.append(f"{codec}: check_ink.measure disagrees with the fast path")
            if [p for p in entry["problems"] if "raster test" not in p]:
                errors.append(f"{codec}: {entry['problems']}")
    return errors


def main(argv):
    args = argv[1:]
    try:
        need_numpy()
        import PIL  # noqa: F401
    except ImportError as exc:
        print(f"grade_clips: {'Pillow' if exc.name == 'PIL' else exc.name} is missing; could not run")
        return 3
    if args == ["--self-test"]:
        return self_test()
    if len(args) == 2 and args[0] == "--records":
        return write_records(args[1])
    if not args or args[0] not in ("--out", "--check") or (args[0] == "--out" and len(args) < 2):
        print("usage: grade_clips.py --out DIR [NAME...] | --check [FILE...] | --records REPORT | --self-test",
              file=sys.stderr)
        return 2
    try:
        navy = check_ink.read_navy(ROOT)
    except (OSError, ValueError) as exc:
        print(f"grade_clips: could not read navy: {exc}")
        return 3
    tables = Tables(navy_point.NavyPoint(navy), check_ink.Floor(navy))
    if args[0] == "--check":
        paths = args[1:] or sorted(os.path.join(CLIPS, f) for f in os.listdir(CLIPS)
                                   if os.path.splitext(f)[1] in check_ink.VIDEO_EXTS)
        if not have_ffmpeg():
            print(f"grade_clips --check: no ffmpeg here (it runs where CI is set); could not check {len(paths)} clip file(s)")
            return 3
        return check(paths, tables)
    names = args[2:] or sorted(os.path.splitext(f)[0] for f in os.listdir(CLIPS) if f.endswith(".json"))
    if not have_ffmpeg():
        print("grade_clips: no ffmpeg here (it runs where CI is set); could not run")
        return 3
    return grade_all(args[1], names, tables)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
