#!/usr/bin/env python3
"""The navy point for the theme clips (decision 99): every frame graded, encoded as the export did, tested as shipped.

The clips in dist/clips/ were made from the place paintings before U13 graded them (decisions 61, 62, 82). This does for a
clip what tools/navy_point.py does for a still, with navy_point's own curve and settle and check_ink.py's own floor:

  grade_clips.py --out DIR [NAME...]   grade dist/clips/NAME.mp4 and .webm (default: every clip that needs it) into
                                       DIR, with DIR/report.json: before and after figures for every frame, the settle
                                       rounds, ffprobe of each file, the seam and the luma steps. A clip its record
                                       marks as graded in BT.601 is converted instead (decision 93): its frames are
                                       already graded, so they are encoded and settled again with no second curve. A
                                       clip graded in BT.709 is skipped
  grade_clips.py --check [FILE...]     the raster test on every frame of each clip as shipped (default: dist/clips/),
                                       decoded as BT.709 and as BT.601; a file not tagged BT.709 fails. With no FILE,
                                       each crest loop's poster must also be its MP4's frame 0, within POSTER_DIFF
  grade_clips.py --posters [NAME...]   dist/clips/NAME-poster.jpg (default: every crest loop): frame 0 of the graded
                                       MP4 through its BT.709 tag, JPEG settled as navy_point settles a still, with
                                       provenance XMP (decision 121). One frame a clip: ffmpeg may run on any machine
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
Every encode is converted and tagged BT.709, limited range (decision 93, issue #107): the matrix, primaries and transfer
an HD player assumes when a file carries no tag. Every frame is tested twice, decoded as BT.709 (the tag) and as BT.601
(what ffmpeg assumes for an untagged file), so a player that ignores the tag either way shows what was tested. A frame
that fails under either is settled, each pixel lifted from the darker of its two decodes.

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
# What every encode writes (decision 93): BT.709 matrix, primaries and transfer, limited range. ffprobe reads it back as
# these four values. TESTED is the two matrices each frame must pass: the tag, and BT.601 for a player that ignores it.
SHIP_COLOR = {"color_space": "bt709", "color_range": "tv", "color_primaries": "bt709", "color_transfer": "bt709"}
TESTED = ("bt709", "bt601")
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
# navy_point's 6, and the settle stops at the first round in which every frame passes the raster test. Testing under
# BT.601 too (decision 93) takes more: with 16, crest-master.webm ended with 3 frames failing under BT.601 (49, 43, 47
# ... 4, 1, 3 by round) and photonics.webm with 1 under each (actions/runs/47925116538). The settle only lifts, so the
# count falls over the rounds; ROUNDS is 32, and a clip that passes sooner stops sooner.
SPREAD = 2
ROUNDS = 32
# Headroom (decision 93). A BT.709 file decoded as BT.601 shows navy 0.009 darker in OKLab L, more than the floor's
# 0.007 slack, so a pixel graded to the floor fails the second matrix before the codec moves it at all. With only the
# settle, photonics.webm still had 11 failing frames after 16 rounds and space.webm 3 (actions/runs/47922939467). So
# before the first encode every pixel darker than the floor's L + HEADROOM is raised to it, its a and b kept: the
# darkest shades of the toe (L under navy_point.TOE, 0.30) go flat at 0.2972, and the codec and the matrix get room.
HEADROOM = 0.02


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


def encode(frames, info, dest, color=None):
    """The export's encode (art/render/clip-space/app.py) from RGB frames, converted and tagged BT.709, limited range
    (SHIP_COLOR), with the original's title, comment and description; no audio. The self-test passes another `color`
    to make a BT.601 file like those decision 99 shipped."""
    n, h, w, _ = frames.shape
    color = color or SHIP_COLOR
    m, rng = matrix({"color": color})
    # setparams stamps all four on every frame. The encoder writes the frame's own values, and scale sets only the
    # matrix and range, so the -color_* flags alone left primaries and transfer "unknown" (actions/runs/47922023808).
    stamp = ":".join(f"{p}={color[key]}" for key, p in (("color_space", "colorspace"), ("color_primaries",
                     "color_primaries"), ("color_transfer", "color_trc"), ("color_range", "range")))
    flags = [x for key, flag in COLOR if color.get(key, "unknown") not in ("unknown", "reserved")
             for x in (flag, color[key])]
    tags = ["-map_metadata", "-1"] + [x for k, v in info["tags"].items() for x in ("-metadata", f"{k}={v}")]
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-framerate",
           info["fps"], "-i", "-", "-vf", f"scale=out_color_matrix={m}:out_range={rng},format=yuv420p,setparams={stamp}",
           "-an", "-r", info["fps"], "-pix_fmt", "yuv420p", *ENCODERS[info["codec"]], *flags, *tags, dest]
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


def failing_mask(stats, px):
    import numpy as np
    return np.array([u / px > check_ink.RASTER_SHARE or p > check_ink.RASTER_PATCH for u, p in stats])


def darker(decs, bads, lin):
    """One decode and one mask from several: a pixel under the floor in any decode is bad, and takes the decode in
    which it is darkest (OKLab L), so the lift covers the worst a player shows."""
    import numpy as np
    dec, bad = decs[0].copy(), bads[0].copy()
    for d, b in zip(decs[1:], bads[1:]):
        idx = np.nonzero(b | bad)
        take = oklab(pack(d[idx]), lin)[0] < oklab(pack(dec[idx]), lin)[0]
        sel = tuple(i[take] for i in idx)
        dec[sel] = d[sel]
        bad |= b
    return dec, bad


def headroom(frames, tables):
    """Every pixel darker than the floor's L + HEADROOM raised to it, its OKLab a and b kept, in place. Returns the
    pixels raised and the darkest L left (the round back to 8 bits can land a hair under the target)."""
    import numpy as np
    target, raised, darkest = tables.floor_fn.L + HEADROOM, 0, 1.0
    for f in frames:
        L, a, b, _ = oklab(pack(f), tables.lin)
        need = L < target
        if need.any():
            f[need] = oklab_to_rgb(np.full(int(need.sum()), target), a[need], b[need])
            raised += int(need.sum())
            darkest = min(darkest, float(oklab(pack(f[need]), tables.lin)[0].min()))
    return raised, round(darkest, 4)


def settle(graded, info, path, tables):
    """Encode (BT.709); decode as BT.709 and as BT.601; in each frame that fails the raster test under either, lift
    every pixel an encode put under the floor and the darker pixels around it, and encode again (navy_point.settle_jpeg,
    frame by frame, with the spread); stop when every frame passes under both or after ROUNDS encodes. A frame that
    passes under both is left as it is."""
    work, rounds = graded.copy(), []
    px = work.shape[1] * work.shape[2]
    shipped = dict(info, color=SHIP_COLOR)
    for r in range(1, ROUNDS + 1):
        encode(work, info, path)
        decs = [decode(path, shipped, m) for m in TESTED]
        if decs[0].shape != work.shape:
            raise ValueError(f"encoded {work.shape[0]} frames, decoded {decs[0].shape[0]}")
        each = [frame_stats(d, tables) for d in decs]
        stats, bad = each[0]
        fails = [failing_mask(st, px) for st, _ in each]
        rounds.append({"round": r, "bytes": os.path.getsize(path), "under_px": int(bad.sum()),
                       "frames_with_under": int(bad.any(axis=(1, 2)).sum()), "frames_failing": int(fails[0].sum()),
                       "under_px_bt601": int(each[1][1].sum()), "frames_failing_bt601": int(fails[1].sum())})
        if all(passes(st, px) for st, _ in each) or r == ROUNDS:
            break
        failing = fails[0] | fails[1]
        dec, bad = darker(decs, [m for _, m in each], tables.lin)
        rounds[-1]["lifted_px"], rounds[-1]["neighbours_lifted_px"] = lift_pixels(
            work, dec, bad & failing[:, None, None], tables.lin)
    return rounds


def grade_file(src, dest, tables, tmp, curve=True):
    """Grade one clip file into dest; return its report entry and the problems that fail it. With curve False the
    frames are graded already (decision 99's BT.601 files): they are converted to BT.709 and settled, never curved twice."""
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
    graded = grade(frames, tables) if curve else frames.copy()
    moved = [int((f != g).any(axis=-1).sum()) for f, g in zip(frames, graded)]
    raised, darkest = headroom(graded, tables)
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
    if out["color"] != SHIP_COLOR:
        problems.append(f"tagged {out['color']}, not BT.709 limited range")
    for key in ("codec", "profile", "width", "height", "pix_fmt", "fps", "frames", "seconds", "tags", "streams"):
        if out[key] != info[key]:
            problems.append(f"{key}: {info[key]} became {out[key]}")
    if len(shipped) != len(frames):
        problems.append(f"{len(frames)} frames in, {len(shipped)} out")
    if out["bytes"] >= MAX_BYTES:
        problems.append(f"{out['bytes']} bytes, over the 1 MB goal")
    if after["failing_frames"]:
        problems.append(f"{after['failing_frames']} frame(s) fail the raster test, first {after['first_failing']}")
    alt_summary = summary(alt_stats, px)
    if alt_summary["failing_frames"]:
        problems.append(f"{alt_summary['failing_frames']} frame(s) fail the raster test decoded as {alt}, first "
                        f"{alt_summary['first_failing']}")
    if not all(c["agrees"] for c in [before["check_ink"]] + after["check_ink"]):
        problems.append("check_ink.measure disagrees with the fast path")
    del alt_summary["per_frame"]
    entry = {"mode": "grade" if curve else "convert", "source": info, "before": before, "toe_moved": {"mean_px": round(statistics.mean(moved)), "max_px": max(moved),
                                                             "share": f"{sum(moved) / (px * len(moved)):.2%}"},
             "headroom": {"target_L": round(tables.floor_fn.L + HEADROOM, 4), "raised_px": raised,
                          "share": f"{raised / (px * len(moved)):.2%}", "darkest_L": darkest},
             "rounds": rounds, "after": after, "alt_matrix": dict(alt_summary, matrix=alt), "output": out,
             "luma": {"before": luma(src), "after": luma(dest)}, "problems": problems}
    if info["codec"] == "h264":
        entry["seam"] = {"before": seam(src, tmp), "after": seam(dest, tmp)}
    return entry


def grade_all(out_dir, names, tables):
    os.makedirs(out_dir, exist_ok=True)
    report = {"tool": "tools/grade_clips.py", "decisions": [99, 93], "commit": os.environ.get("GITHUB_SHA"),
              "run": (f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}/actions/runs/"
                      f"{os.environ['GITHUB_RUN_ID']}") if os.environ.get("GITHUB_RUN_ID") else None,
              "versions": versions(), "clips": {}}
    failed = False
    for name in names:
        with open(os.path.join(CLIPS, f"{name}.json"), encoding="utf-8") as fh:
            record = json.load(fh)
        mode = "convert" if "grade" in record else "grade"
        if record.get("grade", {}).get("matrix") == SHIP_COLOR["color_space"]:
            print(f"grade_clips: {name}: graded in BT.709 already; skipped. A new grade starts from the export")
            continue
        still = os.path.join(ROOT, record["still"])
        from PIL import Image
        with Image.open(still) as img:
            img = img.convert("RGBA")
            if record.get("ground"):  # a crest loop's still is the crest on its ground (decision 93)
                ground = Image.new("RGBA", img.size, check_ink.hex_rgb(record["ground"].lstrip("#")) + (255,))
                ground.alpha_composite(img)
                img = ground
            m = check_ink.measure(img.convert("RGB"), tables.floor_fn)
        clip = {"mode": mode, "still": {"path": record["still"], "sha256": sha(still), "under_px": m["under"],
                                        "patch_px": m["patch"], "ground": record.get("ground")}, "files": {}}
        for ext in ("mp4", "webm"):
            fname = f"{name}.{ext}"
            src = os.path.join(CLIPS, fname)
            if sha(src) != record["files"][fname]["sha256"]:
                print(f"grade_clips: {fname} is not the file its record lists; grade from the export instead")
                return 2
            with tempfile.TemporaryDirectory() as tmp:
                entry = grade_file(src, os.path.join(out_dir, fname), tables, tmp, curve=mode == "grade")
            clip["files"][fname] = entry
            b, a = entry["before"], entry["after"]
            print(f"grade_clips: {fname} ({mode}): {a['frames']} frames; worst frame {b['worst_under']} under the floor "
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
    """Every frame of each file, decoded as BT.709 and as BT.601 (TESTED); a file not tagged SHIP_COLOR fails."""
    bad = 0
    for path in paths:
        info = probe(path)
        rel, failed = os.path.relpath(path, ROOT), info["color"] != SHIP_COLOR
        if failed:
            print(f"grade_clips --check: {rel}: tagged {info['color']}, not BT.709 limited range: FAIL")
        for mat in TESTED:
            stats, _ = frame_stats(decode(path, info, mat), tables)
            s = summary(stats, info["width"] * info["height"])
            failed |= bool(s["failing_frames"])
            print(f"grade_clips --check: {rel} as {mat}: {s['frames']} frames, worst {s['worst_under']} under the floor "
                  f"(frame {s['worst_under_frame']}), largest patch {s['worst_patch_px']} px: "
                  + ("pass" if not s["failing_frames"] else f"FAIL in {s['failing_frames']} frame(s)"))
        bad += failed
    print(f"grade_clips --check: {len(paths)} clip file(s), {bad} failing")
    return 1 if bad else 0


# Posters (decision 121): the still a page shows before a crest loop plays is that loop's own frame 0, so nothing but
# the clip's first picture shows until it plays, and no box is drawn empty.

POSTER = "-poster.jpg"
POSTER_LICENCE = "LTX-2.x Community License (art/LICENSES.md)"
POSTER_DIFF = 3.0  # the mean step, 0 to 255, a poster may keep from its clip's frame 0: JPEG at quality 92 and the settle
XMP_HEAD = b"http://ns.adobe.com/xap/1.0/\x00"


def have_decoder():
    """A poster decodes one frame per clip, a short script that rules/compute.md lets run on any machine. Grading
    and --check decode every frame, and stay where CI is set (have_ffmpeg)."""
    return bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))


def crest_names():
    return sorted(f[:-5] for f in os.listdir(CLIPS) if f.startswith("crest-") and f.endswith(".json"))


def first_frame(path, info):
    """Frame 0 as RGB, h x w x 3, through the file's own matrix and range: BT.709, limited, as shipped."""
    import numpy as np
    m, rng = matrix(info)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", path, "-map", "0:v:0", "-frames:v", "1", "-vf",
                          f"scale=in_color_matrix={m}:in_range={rng},format=rgb24", "-f", "rawvideo", "-pix_fmt",
                          "rgb24", "-"], check=True, capture_output=True).stdout
    w, h = info["width"], info["height"]
    if len(raw) != w * h * 3:
        raise ValueError(f"{path}: frame 0 decoded to {len(raw)} bytes, not {w}x{h} RGB")
    return np.frombuffer(raw, np.uint8).reshape(h, w, 3)


def poster_xmp(rec, name):
    """The poster's XMP: only the provenance fields tools/vendor/export_scan.py lets ship (IPTC AI disclosure and the
    art namespace), with the clip's own model and seed."""
    from xml.sax.saxutils import quoteattr
    attrs = {"Iptc4xmpExt:DigitalSourceType": "http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia",
             "Iptc4xmpExt:AISystemUsed": rec["model"], "csart:Seed": str(rec["seed"]),
             "csart:Source": f"frame 0 of dist/clips/{name}.mp4, image to video of {rec['still']}",
             "csart:ModelLicense": POSTER_LICENCE}
    return ('<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
            '<rdf:Description rdf:about="" xmlns:Iptc4xmpExt="http://iptc.org/std/Iptc4xmpExt/2008-02-29/" '
            'xmlns:csart="https://coloradostartups.org/ns/art/1.0/" '
            + " ".join(f"{k}={quoteattr(v)}" for k, v in attrs.items()) + "/></rdf:RDF></x:xmpmeta>").encode()


def poster_bytes(frame, rec, name, floor):
    """(JPEG bytes, encodes, check_ink.measure of the file as written). The frame is encoded at navy_point's quality
    and settled as navy_point settles a still, so the encoder pushes no pixel under the floor; the XMP goes in after."""
    import io
    from PIL import Image
    # 4:4:4: at 4:2:0 the chroma error on fine gold beside navy left a test frame 28 px under the floor after the settle
    opts = {"quality": navy_point.JPEG_QUALITY, "optimize": True, "subsampling": 0}
    jpg, rounds = navy_point.settle_jpeg(Image.fromarray(frame), opts, floor)
    seg = XMP_HEAD + poster_xmp(rec, name)
    app1 = b"\xff\xe1" + (len(seg) + 2).to_bytes(2, "big") + seg
    jpg = navy_point.jpeg_with_meta(jpg, navy_point.jpeg_head(jpg)[0][:1] + [app1])  # JFIF, then the XMP
    with Image.open(io.BytesIO(jpg)) as img:
        return jpg, rounds, check_ink.measure(img, floor)


def passes_raster(m):
    return m["under"] / m["px"] <= check_ink.RASTER_SHARE and m["patch"] <= check_ink.RASTER_PATCH


def poster_step(frame, path):
    """The mean step between frame 0 and the poster as shipped, 0 to 255."""
    import numpy as np
    from PIL import Image
    with Image.open(path) as img:
        got = np.asarray(img.convert("RGB"), np.int16)
    return float(np.abs(got - frame.astype(np.int16)).mean()) if got.shape == frame.shape else float("inf")


def posters(names, floor):
    """dist/clips/NAME-poster.jpg for each crest loop: its MP4's frame 0, graded already, as the page's poster."""
    bad = 0
    for name in names:
        mp4, dest = os.path.join(CLIPS, f"{name}.mp4"), os.path.join(CLIPS, name + POSTER)
        with open(os.path.join(CLIPS, f"{name}.json"), encoding="utf-8") as fh:
            rec = json.load(fh)
        info = probe(mp4)
        if info["color"] != SHIP_COLOR:
            print(f"grade_clips --posters: {name}.mp4 is tagged {info['color']}, not BT.709: grade it first")
            bad += 1
            continue
        frame = first_frame(mp4, info)
        jpg, rounds, m = poster_bytes(frame, rec, name, floor)
        if not passes_raster(m):
            print(f"grade_clips --posters: {name}: {m['under']} px under the floor, patch {m['patch']} px: FAIL, not written")
            bad += 1
            continue
        with open(dest, "wb") as fh:
            fh.write(jpg)
        print(f"grade_clips --posters: {os.path.relpath(dest, ROOT)}: frame 0 of {name}.mp4, {info['width']}x"
              f"{info['height']}, {len(jpg)} bytes, {rounds} encode(s), {m['under']} px under the floor, largest patch "
              f"{m['patch']} px, mean step {poster_step(frame, dest):.2f} of {POSTER_DIFF}")
    return 1 if bad else 0


def check_posters():
    """Each crest loop has its poster, and each poster is still its clip's frame 0 (a regraded clip leaves it stale)."""
    bad = 0
    for name in crest_names():
        mp4, path = os.path.join(CLIPS, f"{name}.mp4"), os.path.join(CLIPS, name + POSTER)
        if not os.path.exists(path):
            print(f"grade_clips --check: {name} has no poster; run grade_clips.py --posters {name}: FAIL")
            bad += 1
            continue
        try:
            step = poster_step(first_frame(mp4, probe(mp4)), path)
        except (OSError, ValueError, subprocess.CalledProcessError) as exc:
            print(f"grade_clips --check: {name + POSTER}: could not compare with frame 0 of {name}.mp4 ({exc}): FAIL")
            bad += 1
            continue
        ok = step <= POSTER_DIFF
        bad += not ok
        print(f"grade_clips --check: {name + POSTER}: mean step {step:.2f} from frame 0 of {name}.mp4 (limit "
              f"{POSTER_DIFF}): " + ("pass" if ok else "FAIL, stale; run grade_clips.py --posters"))
    return bad


def write_records(report_path):
    with open(report_path, encoding="utf-8") as fh:
        report = json.load(fh)
    if not report.get("pass"):
        print("grade_clips --records: the report did not pass; no record written")
        return 2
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
                                        "streams": o["streams"], "comment": o["tags"].get("comment"), "color": o["color"],
                                        "sha256": o["sha256"]})
            if "seam" in r:
                rec["seam"] = r["seam"]["after"]
        rec["still_sha256"] = sha(os.path.join(ROOT, rec["still"]))
        how = ("the navy point (decision 82) on every frame, the headroom, settled in BT.709, then every frame tested "
               "as shipped under BT.709 and BT.601 (decisions 99 and 93); the seam is measured again on the graded MP4")
        if clip.get("mode") == "convert":
            how = (f"graded in BT.601 by {rec['grade']['run']} (decision 99), then converted to BT.709 with no second "
                   "curve, given the headroom and settled again, every frame tested under BT.709 and BT.601 (decision "
                   "93); the seam is measured again on the converted MP4")
        grade_note = {"how": how, "tool": "tools/grade_clips.py", "matrix": SHIP_COLOR["color_space"],
                      "tested_as": list(TESTED),
                      "run": report["run"], "from_sha256": {f: r["source"]["sha256"] for f, r in clip["files"].items()},
                      "headroom": {f: r["headroom"] for f, r in clip["files"].items()},
                      "settle_rounds": {f: len(r["rounds"]) for f, r in clip["files"].items()},
                      "worst_frame": {f: {"under": r["after"]["worst_under"], "patch_px": r["after"]["worst_patch_px"],
                                          "under_bt601": r["alt_matrix"]["worst_under"],
                                          "patch_px_bt601": r["alt_matrix"]["worst_patch_px"]}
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
    errors += _darker_tests(tables)
    errors += _headroom_tests(tables)
    errors += _poster_tests(floor)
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


def _darker_tests(tables):
    """Two decodes of a 2 x 2 frame: a pixel bad in either takes the darker decode; a pixel bad in neither keeps the first."""
    import numpy as np
    errors = []
    dark, light = np.zeros((1, 2, 2, 3), np.uint8), np.full((1, 2, 2, 3), 40, np.uint8)
    dark[...] = (0, 10, 60)
    bad_a, bad_b = np.zeros((1, 2, 2), bool), np.zeros((1, 2, 2), bool)
    bad_a[0, 0, 0], bad_b[0, 1, 1] = True, True
    dec, bad = darker([light, dark], [bad_a, bad_b], tables.lin)
    if not (bad_a | bad_b).tolist() == bad.tolist() or tuple(dec[0, 0, 0]) != (0, 10, 60) or tuple(dec[0, 0, 1]) != (40, 40, 40):
        errors.append("darker: the union of bad pixels should take the darker decode, others stay the first")
    return errors


def _headroom_tests(tables):
    """A navy pixel at the floor is raised to within 0.003 of the floor's L + HEADROOM; a lighter pixel is left."""
    import numpy as np
    f = np.array([[[[0, 25, 112], [120, 140, 200]]]], np.uint8)
    raised, darkest = headroom(f, tables)
    L = oklab(pack(f[0, 0]), tables.lin)[0]
    if raised != 1 or tuple(f[0, 0, 1]) != (120, 140, 200) or abs(L[0] - (tables.floor_fn.L + HEADROOM)) > 0.003:
        return [f"headroom: raised {raised}, L {L.tolist()}, should be 1 pixel at {tables.floor_fn.L + HEADROOM:.4f}"]
    return []


def _poster_tests(floor):
    """The poster with no ffmpeg: a navy and white frame with fine yellow stripes comes back over the floor within
    POSTER_DIFF, and its XMP holds only fields export_scan lets ship."""
    import numpy as np
    sys.path.insert(0, os.path.join(TOOLS, "vendor"))
    import export_scan
    errors, frame = [], np.full((96, 128, 3), 255, np.uint8)
    frame[20:76, 16:112] = (0, 25, 112)
    frame[40:56, 24:104:3] = (255, 209, 0)
    rec = {"model": "self-test model", "seed": 7, "still": "dist/logo/emblem-1024.png"}
    jpg, _, m = poster_bytes(frame, rec, "crest-self-test", floor)
    if not passes_raster(m):
        errors.append(f"poster: {m['under']} px under the floor, patch {m['patch']} px, after the settle")
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "p.jpg")
        with open(path, "wb") as fh:
            fh.write(jpg)
        if poster_step(frame, path) > POSTER_DIFF:
            errors.append(f"poster: mean step {poster_step(frame, path):.2f} from its frame, over {POSTER_DIFF}")
    if jpg.find(b"<x:xmpmeta") < 0 or export_scan.image_metadata(jpg) is not None:
        errors.append(f"poster: XMP missing, or export_scan reads it as a leak ({export_scan.image_metadata(jpg)})")
    return errors


def _clip_tests(tables):
    """A 12-frame synthetic clip in each codec, harsher than a painting: a black block moving across a bright gradient
    beside fine yellow stripes. It must keep its frames, size and tags through the encode, and come out tagged BT.709
    (decision 93); every frame fails before; the settle must leave fewer pixels under the floor than its first encode;
    and check_ink.measure must agree. Then the conversion: a BT.601 file like decision 99's, already graded, must come
    out tagged BT.709 with no pixel curved a second time."""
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
            if got["color"] != SHIP_COLOR:
                errors.append(f"{codec}: the encode is tagged {got['color']}, not {SHIP_COLOR}")
            if not (first_frame(src, got) == first[0]).all():
                errors.append(f"{codec}: first_frame differs from frame 0 of the full decode")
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
            if entry["output"]["color"] != SHIP_COLOR or "bt601" not in str(entry["alt_matrix"].get("matrix")):
                errors.append(f"{codec}: graded file tagged {entry['output']['color']}, alternate {entry['alt_matrix']}")
            old = os.path.join(tmp, "bt601" + ext)
            encode(grade(frames, tables), info, old, color={"color_space": "bt470bg", "color_range": "tv",
                                                              "color_primaries": "bt470bg", "color_transfer": "smpte170m"})
            if probe(old)["color"]["color_space"] != "bt470bg":
                errors.append(f"{codec}: the BT.601 sample is tagged {probe(old)['color']}")
            conv = grade_file(old, os.path.join(tmp, "conv" + ext), tables, tmp, curve=False)
            if conv["mode"] != "convert" or conv["toe_moved"]["max_px"] or conv["output"]["color"] != SHIP_COLOR:
                errors.append(f"{codec}: conversion gave mode {conv['mode']}, {conv['toe_moved']} moved by a curve, "
                              f"tagged {conv['output']['color']}")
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
    if not args or args[0] not in ("--out", "--check", "--posters") or (args[0] == "--out" and len(args) < 2):
        print("usage: grade_clips.py --out DIR [NAME...] | --check [FILE...] | --posters [NAME...] | --records REPORT"
              " | --self-test", file=sys.stderr)
        return 2
    try:
        navy = check_ink.read_navy(ROOT)
    except (OSError, ValueError) as exc:
        print(f"grade_clips: could not read navy: {exc}")
        return 3
    if args[0] == "--posters":
        names = args[1:] or crest_names()
        missing = [n for n in names if not os.path.exists(os.path.join(CLIPS, f"{n}.mp4"))]
        if missing or not names:
            print(f"grade_clips --posters: no clip named {', '.join(missing) or 'crest-*'} in dist/clips/")
            return 2
        if not have_decoder():
            print("grade_clips --posters: no ffmpeg or ffprobe here; could not run")
            return 3
        return posters(names, check_ink.Floor(navy))
    tables = Tables(navy_point.NavyPoint(navy), check_ink.Floor(navy))
    if args[0] == "--check":
        paths = args[1:] or sorted(os.path.join(CLIPS, f) for f in os.listdir(CLIPS)
                                   if os.path.splitext(f)[1] in check_ink.VIDEO_EXTS)
        if not paths:
            print("grade_clips --check: no clip files to check")
            return 1
        if not have_ffmpeg():
            print(f"grade_clips --check: no ffmpeg here (it runs where CI is set); could not check {len(paths)} clip file(s)")
            return 3
        rc = check(paths, tables)
        return 1 if (check_posters() if not args[1:] else 0) else rc
    names = args[2:] or sorted(os.path.splitext(f)[0] for f in os.listdir(CLIPS) if f.endswith(".json"))
    if not have_ffmpeg():
        print("grade_clips: no ffmpeg here (it runs where CI is set); could not run")
        return 3
    return grade_all(args[1], names, tables)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
