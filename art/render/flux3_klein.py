#!/usr/bin/env python3
"""art/render/flux3_klein.py: maintainer still runner for FLUX 3 Image Klein (Decisions 159 and 160).

Open weights under the FLUX Kommunity License v.1.0 (<$5M gross annualized revenue).
Never calls the BFL pay-per-use API.

Lanes ($0.00 extra billed only):
  --lane hf      HF PRO ZeroGPU Space `black-forest-labs/flux-3-image-klein` (/generate, zero-a10g,
                 Distilled 16 steps, mandatory prompt_upsampling=True).
  --lane comfy   Comfy Cloud Standard plan credits via `art/render/comfy_lane.py`
                 (open-weight bf16 files only, mandatory prompt upsampler).

Usage:
  uv run --no-project --with gradio_client --with huggingface_hub --with pillow \\
    python3 art/render/flux3_klein.py [open-light|open-dark|all] [--lane hf|comfy] [--seed N] [--package]
  python3 -I art/render/flux3_klein.py --self-test
"""
import argparse
import datetime
import io
import json
import pathlib
import struct
import sys
import zlib
from xml.sax.saxutils import quoteattr

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = HERE / "out"
RUNS_PATH = OUT / "runs.json"

MODEL_NAME = "FLUX 3 Image Klein (Black Forest Labs)"
MODEL_LICENSE = "FLUX Kommunity License"
HF_SPACE = "black-forest-labs/flux-3-image-klein"
DIGITAL_SOURCE_TYPE = "http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia"

ENTRIES = {
    "open-light": {
        "ref": "art/render/src/open-state/ray-sunwalker-sheet.jpg",
        "dist_out": "dist/open-state/light-side-512.png",
        "seed": 101,
        "width": 1024,
        "height": 1024,
        "steps": 16,
        "guidance_scale": 1.0,
        "prompt": (
            "Single portrait of the woman from the first image holding a glowing golden-yellow energy blade in "
            "Colorado sunlight, no text."
        ),
    },
    "open-dark": {
        "ref": "art/render/src/open-state/emperor-pimpletine-sheet.jpg",
        "dist_out": "dist/open-state/dark-side-512.png",
        "seed": 202,
        "width": 1024,
        "height": 1024,
        "steps": 16,
        "guidance_scale": 1.0,
        "prompt": (
            "Single square waist-up portrait of the hooded robed man from the first image holding his glowing "
            "crimson-red energy blade upright beside him, preserving his exact dark hooded cloak, bell sleeves, "
            "pale wrinkled face, and glowing orange-yellow eyes, dramatic crimson rim light and deep navy blue "
            "ambient shadow tones in a dimly lit stone chamber, no pure black, no text, no labels."
        ),
    },
}


def xmp_packet(seed: int, source: str, model: str = MODEL_NAME, license_name: str = MODEL_LICENSE) -> bytes:
    """Build an IPTC trainedAlgorithmicMedia XMP packet accepted by tools/vendor/export_scan.py."""
    attrs = {
        "Iptc4xmpExt:DigitalSourceType": DIGITAL_SOURCE_TYPE,
        "Iptc4xmpExt:AISystemUsed": model,
        "csart:Seed": str(seed),
        "csart:Source": source,
        "csart:ModelLicense": license_name,
    }
    desc = " ".join(f"{k}={quoteattr(v)}" for k, v in attrs.items())
    return (
        '<x:xmpmeta xmlns:x="adobe:ns:meta/">'
        '<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
        '<rdf:Description rdf:about="" '
        'xmlns:Iptc4xmpExt="http://iptc.org/std/Iptc4xmpExt/2008-02-29/" '
        'xmlns:csart="https://coloradostartups.org/ns/art/1.0/" '
        f"{desc}/>"
        "</rdf:RDF></x:xmpmeta>"
    ).encode("utf-8")


def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + chunk_type + data + struct.pack(">I", crc)


def inject_png_xmp(png_bytes: bytes, packet: bytes) -> bytes:
    """Strip any existing eXIf/iTXt XMP chunks and insert a clean IPTC iTXt XMP chunk right after IHDR."""
    if not png_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("not a PNG")
    out = bytearray(b"\x89PNG\r\n\x1a\n")
    pos = 8
    inserted = False
    itxt_payload = b"XML:com.adobe.xmp\x00\x00\x00\x00\x00" + packet
    while pos < len(png_bytes):
        length = struct.unpack(">I", png_bytes[pos : pos + 4])[0]
        ctype = png_bytes[pos + 4 : pos + 8]
        cdata = png_bytes[pos + 8 : pos + 8 + length]
        pos += 12 + length
        if ctype == b"eXIf":
            continue
        if ctype == b"iTXt" and cdata.startswith(b"XML:com.adobe.xmp\x00"):
            continue
        out.extend(_png_chunk(ctype, cdata))
        if ctype == b"IHDR" and not inserted:
            out.extend(_png_chunk(b"iTXt", itxt_payload))
            inserted = True
    return bytes(out)


def render_hf(entry_id: str, cfg: dict, seed: int) -> tuple[bytes, int, str]:
    """Render one image on the $0 HF PRO ZeroGPU Space with mandatory prompt_upsampling=True."""
    from gradio_client import Client, handle_file
    from huggingface_hub import get_token

    ref_path = ROOT / cfg["ref"]
    if not ref_path.exists():
        raise SystemExit(f"flux3_klein: missing reference sheet {ref_path}")

    token = get_token()
    print(f"flux3_klein: connecting to {HF_SPACE} for {entry_id} (seed={seed}, upsampling=True, auth={'yes' if token else 'no'})...")
    client = Client(HF_SPACE, token=token)
    result = client.predict(
        prompt=cfg["prompt"],
        input_images=[{"image": handle_file(str(ref_path)), "caption": None}],
        mode_choice="Distilled (16 steps)",
        seed=int(seed),
        randomize_seed=False,
        width=int(cfg["width"]),
        height=int(cfg["height"]),
        num_inference_steps=int(cfg["steps"]),
        guidance_scale=float(cfg["guidance_scale"]),
        prompt_upsampling=True,
        api_name="/generate",
    )
    img_out, used_seed, upsampled_prompt = result
    img_path = pathlib.Path(img_out["path"] if isinstance(img_out, dict) else img_out)
    return img_path.read_bytes(), int(round(float(used_seed))), str(upsampled_prompt or "")


def render_comfy(entry_id: str, cfg: dict, seed: int) -> tuple[bytes, int, str]:
    """Render one image on Comfy Cloud plan credits using open-weight bf16 nodes and prompt upsampler."""
    sys.path.insert(0, str(HERE))
    import comfy_lane

    ref_path = ROOT / cfg["ref"]
    if not ref_path.exists():
        raise SystemExit(f"flux3_klein: missing reference sheet {ref_path}")
    graph = comfy_lane.flux3_graph(
        prompt=cfg["prompt"],
        seed=seed,
        size=(cfg["width"], cfg["height"]),
        steps=cfg["steps"],
        images=[str(ref_path)],
    )
    files, _info = comfy_lane.run(graph, uploads={"21": str(ref_path)})
    pngs = [b for n, b in files if n.endswith(".png")]
    if not pngs:
        raise SystemExit(f"flux3_klein: comfy run for {entry_id} returned no PNG")
    return pngs[0], seed, ""


def append_run(entry_id: str, cfg: dict, lane: str, seed: int, upsampled_prompt: str, out_file: pathlib.Path) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rows = json.loads(RUNS_PATH.read_text("utf-8")) if RUNS_PATH.exists() else []
    rows.append({
        "card": entry_id,
        "seed": seed,
        "mode": "flux3-klein-i2i",
        "model": MODEL_NAME,
        "license": MODEL_LICENSE,
        "lane": lane,
        "ref": cfg["ref"],
        "prompt_upsampling": True,
        "upsampled_prompt_chars": len(upsampled_prompt),
        "raw_file": out_file.name,
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "cost_usd": 0.0,
    })
    lines = ["["] + [json.dumps(r) + ("," if i < len(rows) - 1 else "") for i, r in enumerate(rows)] + ["]"]
    RUNS_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def package_png(raw_bytes: bytes, dist_path: pathlib.Path, seed: int, source: str, size: int = 512) -> None:
    """Center-crop to square, resize to 512x512, grade via tools/navy_point.py, strip EXIF, embed IPTC XMP."""
    from PIL import Image

    tools_dir = str(ROOT / "tools")
    if tools_dir not in sys.path:
        sys.path.insert(0, tools_dir)
    import check_ink
    import navy_point

    im = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
    w, h = im.size
    side = min(w, h)
    left = (w - side) // 2
    top = (h - side) // 2
    cropped = im.crop((left, top, left + side, top + side)).resize((size, size), Image.LANCZOS)
    graded = navy_point.NavyPoint(check_ink.read_navy(str(ROOT))).image(cropped)
    buf = io.BytesIO()
    graded.save(buf, "PNG", optimize=True)
    packet = xmp_packet(seed=seed, source=source)
    final = inject_png_xmp(buf.getvalue(), packet)
    dist_path.parent.mkdir(parents=True, exist_ok=True)
    dist_path.write_bytes(final)
    print(f"flux3_klein: wrote {dist_path.relative_to(ROOT) if dist_path.is_relative_to(ROOT) else dist_path} ({len(final)} B, navy-graded, XMP embedded)")


def self_test() -> int:
    import tempfile

    sys.path.insert(0, str(ROOT / "tools" / "vendor"))
    import export_scan
    sys.path.insert(0, str(ROOT / "tools"))
    import check_ink

    pkt = xmp_packet(seed=101, source="art/render/src/open-state/ray-sunwalker-sheet.jpg")
    assert export_scan.provenance_only(pkt, raw=pkt), "XMP packet rejected by export_scan.provenance_only"
    assert b'AISystemUsed="FLUX 3 Image Klein (Black Forest Labs)"' in pkt
    assert b'csart:ModelLicense="FLUX Kommunity License"' in pkt
    assert b"trainedAlgorithmicMedia" in pkt

    minimal_png = (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
        + _png_chunk(b"IDAT", zlib.compress(b"\x00\x00\x00\x00"))
        + _png_chunk(b"IEND", b"")
    )
    stamped = inject_png_xmp(minimal_png, pkt)
    assert stamped.startswith(b"\x89PNG\r\n\x1a\n")
    assert b"XML:com.adobe.xmp\x00\x00\x00\x00\x00<x:xmpmeta" in stamped
    assert export_scan.image_metadata(stamped) is None, f"export_scan flagged stamped PNG: {export_scan.image_metadata(stamped)}"

    # Verify runs.json parses cleanly
    runs = json.loads(RUNS_PATH.read_text("utf-8"))
    assert isinstance(runs, list) and len(runs) > 0, "runs.json must be a non-empty JSON list"

    # Verify package_png() applies the navy floor to a dark input and preserves XMP
    from PIL import Image
    dark = Image.new("RGB", (64, 64), (10, 12, 25))
    dark_buf = io.BytesIO()
    dark.save(dark_buf, "PNG")
    with tempfile.TemporaryDirectory() as tmp:
        out_p = pathlib.Path(tmp) / "dark.png"
        package_png(dark_buf.getvalue(), out_p, seed=1, source="test-sheet.jpg", size=32)
        out_bytes = out_p.read_bytes()
        assert export_scan.image_metadata(out_bytes) is None, "packaged PNG failed export_scan"
        assert b"FLUX 3 Image Klein (Black Forest Labs)" in out_bytes
        floor = check_ink.Floor(check_ink.read_navy(str(ROOT)))
        findings, skipped = check_ink.scan_raster(str(out_p), "dark.png", floor)
        assert findings == [] and skipped == [], f"packaged PNG raster check failed: {(findings, skipped)}"

    for eid, cfg in ENTRIES.items():
        assert (ROOT / cfg["ref"]).exists(), f"missing ref for {eid}: {cfg['ref']}"
        assert cfg["steps"] == 16 and cfg["guidance_scale"] == 1.0
    print("flux3_klein self-test: PASS (XMP clean, navy floor enforced, runs.json valid, refs present)")
    return 0


def main(argv: list[str]) -> int:
    if argv == ["--self-test"]:
        return self_test()
    p = argparse.ArgumentParser(description="FLUX 3 Image Klein runner ($0 HF ZeroGPU or Comfy Cloud).")
    p.add_argument("target", choices=["open-light", "open-dark", "all"], default="all", nargs="?")
    p.add_argument("--lane", choices=["hf", "comfy"], default="hf")
    p.add_argument("--seed", type=int, default=None, help="Override seed for a single target.")
    p.add_argument("--package", action="store_true", help="Center-crop to 512x512 and write dist/open-state PNG with XMP.")
    p.add_argument("--raw-name", default=None, help="Optional filename prefix under art/render/out/.")
    args = p.parse_args(argv)

    targets = list(ENTRIES.keys()) if args.target == "all" else [args.target]
    if args.seed is not None and len(targets) != 1:
        raise SystemExit("--seed requires a single target (open-light or open-dark)")

    OUT.mkdir(parents=True, exist_ok=True)
    for eid in targets:
        cfg = ENTRIES[eid]
        seed = args.seed if args.seed is not None else cfg["seed"]
        if args.lane == "hf":
            raw_bytes, used_seed, upsampled = render_hf(eid, cfg, seed)
        else:
            raw_bytes, used_seed, upsampled = render_comfy(eid, cfg, seed)

        out_name = f"{args.raw_name or eid}-flux3-{used_seed}.png"
        out_path = OUT / out_name
        # Convert whatever format the Space returned (e.g. WebP/JPEG/PNG) into lossless PNG for inspection
        from PIL import Image
        im = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
        png_buf = io.BytesIO()
        im.save(png_buf, "PNG")
        png_bytes = png_buf.getvalue()
        out_path.write_bytes(png_bytes)
        append_run(eid, cfg, args.lane, used_seed, upsampled, out_path)
        print(f"flux3_klein: saved raw {out_path} ({im.size}, seed={used_seed}, upsampled_chars={len(upsampled)})")
        if upsampled:
            print(f"  upsampled preview: {upsampled[:240]}...")
        if args.package:
            package_png(png_bytes, ROOT / cfg["dist_out"], seed=used_seed, source=cfg["ref"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
