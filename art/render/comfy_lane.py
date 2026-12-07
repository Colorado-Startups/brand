"""art/render/comfy_lane.py: render lane 2, open-weight FIBO 2.0 and LTX-2.5 on Comfy Cloud plan credits (decision 120).

Lane order (art/LICENSES.md): our ZeroGPU Spaces, then this lane, then Modal's credit, then Bria's hosted API. Clients:
  R art/render/fibo_cards.py <entry> ... --lane comfy      FIBO stills: text to image and edits without a mask
  R art/render/ltx_clips.py render <clip> --seed N --lane comfy
Each run: the account's guard must answer go (~/.local/bin/usage-guard check comfy-cloud, exit 1 only; it pauses at
210 credits, 5% of the Standard plan's 4,200 a cycle), then a balance read, the run, and a balance read after, both
printed and logged. Only the core nodes in NODES and the bf16 weights in MODELS run, checked before the guard, so a
partner-API node (Bria Image Edit, the LTX partner model) never runs here; comfy-cli also refuses one without
--allow-spend, which this never passes. Never a top-up, an upgrade or a yes to a spend prompt.
FIBO outputs are attributed on our own Space's CPU (/attribute), which holds the Bria key, so the key never sits on
this Mac. comfy/ltx2_5_i2v.json is Comfy's open template video_ltx2_5_i2v in API form (comfy-cli 1.29.0, `comfy run
--print-prompt`, 2026-12-07) with its prompt enhancer and resolution selector removed and bf16 loaders.
  python3 -I art/render/comfy_lane.py --self-test      the allowlist against the graphs; no network
"""
import json, os, pathlib, pwd, subprocess, sys, tempfile, time

HERE = pathlib.Path(__file__).parent
COMFY = "/opt/uv/bin/comfy"
GUARD = os.path.join(pwd.getpwuid(os.getuid()).pw_dir, ".local", "bin", "usage-guard")  # never one on PATH
LTX = HERE / "comfy" / "ltx2_5_i2v.json"
NODES = {"UNETLoader", "CLIPLoader", "VAELoader", "TextEncodeFibo2", "KSampler", "VAEDecode", "SaveImage", "LoadImage",
         "CLIPTextEncode", "LTXVConditioning", "LTXVPreprocess", "LTXVImgToVideoInplace", "EmptyLTXVLatentVideo",
         "LTXVEmptyLatentAudio", "LTXVConcatAVLatent", "LTXVSeparateAVLatent", "LTXVLatentUpsampler", "LTXVDualCFGGuider",
         "LTXVAudioVAEDecode", "LatentUpscaleModelLoader", "RandomNoise", "KSamplerSelect", "ManualSigmas",
         "SamplerCustomAdvanced", "VAEDecodeTiled", "CreateVideo", "SaveVideo", "ResizeImageMaskNode",
         "ComfyMathExpression", "PrimitiveInt", "PrimitiveBoolean", "PrimitiveStringMultiline"}
MODELS = {"fibo2_dev_bf16.safetensors", "fibo2_edit_turbo_bf16.safetensors", "qwen3vl_4b_bf16.safetensors",
          "flux2-vae.safetensors", "ltx-2.5-22b-distilled-transformer-bf16.safetensors",
          "gemma4-12b-with-proj-ltx-2.5-bf16.safetensors", "ltx-2.5-video-vae-bf16.safetensors",
          "ltx-2.5-audio-vae-bf16.safetensors", "ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors"}


def check(graph):
    """SystemExit unless every node is a core open-weight node and every weight file is a bf16 one we chose."""
    bad = sorted({n.get("class_type", "?") for n in graph.values()} - NODES)
    files = {v for n in graph.values() for v in n.get("inputs", {}).values() if isinstance(v, str) and v.endswith(".safetensors")}
    if bad or files - MODELS:
        raise SystemExit("comfy lane: refused before any spend: " + ", ".join(bad + sorted(files - MODELS)))


def _comfy(*args, timeout=120):
    """The data of `comfy --json <args>`'s final envelope; SystemExit with comfy's own message when it is not ok."""
    try:
        p = subprocess.run([COMFY, "--json", *args], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise SystemExit(f"comfy lane: comfy {args[0]} gave no answer in {timeout} s")
    env = {}
    for ln in reversed(p.stdout.splitlines()):  # NDJSON events, then one envelope
        try:
            env = json.loads(ln)
        except ValueError:
            continue
        if isinstance(env, dict) and env.get("type") == "envelope":
            break
        env = {}
    if not env.get("ok"):
        raise SystemExit(f"comfy lane: comfy {' '.join(args[:2])}: {(env.get('error') or {}).get('message', 'exit %d' % p.returncode)}")
    return env["data"]


def go():
    """SystemExit unless the guard answers go (exit 1). Paused (0), unknown (2) and no answer all stop the lane."""
    try:
        p = subprocess.run([GUARD, "check", "comfy-cloud"], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=75)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise SystemExit(f"comfy lane: no answer from {GUARD} ({type(e).__name__}); the lane stays shut")
    if p.returncode != 1:
        raise SystemExit(f"comfy lane: stopped by the guard, exit {p.returncode}: {(p.stdout + p.stderr).strip()[-300:]}")


def balance():
    credits = _comfy("cloud", "status", timeout=60).get("credit_balance_credits")
    if type(credits) is not int:
        raise SystemExit("comfy lane: comfy cloud status gave no balance")
    return credits


def run(graph, uploads=None):
    """Run graph on Comfy Cloud. uploads maps a LoadImage node id to a local file. Returns ([(name, bytes)], info)."""
    check(graph)
    go()
    before = balance()
    graph = json.loads(json.dumps(graph))
    for node, path in (uploads or {}).items():
        graph[node]["inputs"]["image"] = _comfy("upload", "--where", "cloud", str(path), timeout=300)["uploads"][0]["cloud_name"]
    with tempfile.TemporaryDirectory() as tmp:
        wf = pathlib.Path(tmp) / "graph.json"
        wf.write_text(json.dumps(graph))
        t0 = time.monotonic()
        try:
            data = _comfy("run", "--where", "cloud", "--workflow", str(wf), "--wait", "--no-notify", "--timeout", "900", timeout=1800)
        finally:
            secs = round(time.monotonic() - t0, 1)
            after = balance()  # read even when the run fails
            print(f"comfy lane: credits {before} -> {after} ({before - after} used), {secs} s")
        if data.get("status") != "completed":
            raise SystemExit(f"comfy lane: run ended {data.get('status')}")
        got = _comfy("download", data["prompt_id"], "--where", "cloud", "-o", tmp + "/out", timeout=600)["files"]
        files = [(pathlib.Path(f["path"]).name, pathlib.Path(f["path"]).read_bytes()) for f in got]
    return files, {"lane": "comfy", "prompt_id": data["prompt_id"], "credits_before": before, "credits_after": after,
                   "credits_used": before - after, "seconds": secs}


def fibo_graph(prompt, negative, seed, size, steps, cfg, images=()):
    """FIBO 2.0 as Comfy's core nodes: dev for text to image, edit-turbo with images (the source, then a reference)."""
    node = lambda t, **i: {"class_type": t, "inputs": i}
    g = {"1": node("UNETLoader", unet_name="fibo2_edit_turbo_bf16.safetensors" if images else "fibo2_dev_bf16.safetensors",
                   weight_dtype="default"),
         "2": node("CLIPLoader", clip_name="qwen3vl_4b_bf16.safetensors", type="fibo2", device="default"),
         "3": node("VAELoader", vae_name="flux2-vae.safetensors"),
         "4": node("TextEncodeFibo2", clip=["2", 0], prompt=prompt, negative_prompt=negative, width=size[0], height=size[1], batch_size=1),
         "5": node("KSampler", model=["1", 0], positive=["4", 0], negative=["4", 1], latent_image=["4", 2], seed=seed,
                   steps=steps, cfg=cfg, sampler_name="euler", scheduler="simple", denoise=1.0),
         "6": node("VAEDecode", samples=["5", 0], vae=["3", 0]),
         "7": node("SaveImage", images=["6", 0], filename_prefix="brand-fibo")}
    for i, _ in enumerate(images, 1):
        g[f"1{i}"] = node("LoadImage", image="")
        g["4"]["inputs"][f"images.image_{i}"] = [f"1{i}", 0]
        g["4"]["inputs"]["vae"] = ["3", 0]  # the images become reference latents
    return g


def fibo(space, prompt, negative, seed, size, steps, cfg, images=()):
    """One FIBO 2.0 image on Comfy, attributed on our Space. Returns (png bytes, attribution status, attribution, info)."""
    from gradio_client import handle_file
    files, info = run(fibo_graph(prompt, negative, seed, size, steps, cfg, images), {f"1{i}": p for i, p in enumerate(images, 1)})
    pngs = [b for n, b in files if n.endswith(".png")]
    if not pngs:
        raise SystemExit(f"comfy lane: no PNG among {[n for n, _ in files]}")
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
        f.write(pngs[0])
    png, status, attribution = space.predict(handle_file(f.name), api_name="/attribute")  # CPU on our Space: no quota
    return pathlib.Path(png).read_bytes(), int(status), attribution, info


def ltx_graph(prompt, seed, width, height, seconds, fps):
    """LTX-2.5 distilled image to video, two stages, from the pinned graph. Node 395 loads the still."""
    g = json.loads(LTX.read_text())
    for node, key, value in (("398:376", "value", prompt), ("398:339", "noise_seed", seed), ("398:372", "value", width),
                             ("398:360", "value", height), ("398:362", "value", int(seconds)), ("398:361", "value", fps)):
        g[node]["inputs"][key] = value
    return g


def self_test():
    cases = [("fibo text to image", fibo_graph("p", "n", 1, (1440, 720), 50, 5.0), True),
             ("fibo edit with a reference", fibo_graph("p", "", 1, (1024, 1024), 4, 1.0, ["a", "b"]), True),
             ("ltx pinned graph", ltx_graph("p", 1, 1280, 640, 5, 24), True),
             ("partner node", {"1": {"class_type": "BriaImageEditNode", "inputs": {}}}, False),
             ("int8 weights", {"1": {"class_type": "UNETLoader", "inputs": {"unet_name": "fibo2_dev_int8_convrot.safetensors"}}}, False)]
    failed = 0
    for name, graph, want in cases:
        try:
            check(graph); ok = want
        except SystemExit:
            ok = not want
        failed += not ok
        print("ok  " if ok else "FAIL", name)
    edit = cases[1][1]["4"]["inputs"]
    failed += not (edit["images.image_2"] == ["12", 0] and edit["vae"] == ["3", 0])
    print("comfy_lane self-test:", "all passed" if not failed else f"{failed} failed")
    return 1 if failed else 0


if __name__ == "__main__" and sys.argv[1:] == ["--self-test"]:
    sys.exit(self_test())
