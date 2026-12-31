"""art/render/comfy_lane.py: render lane 2, open-weight FLUX 3 Image Klein (decision 159), FIBO 2.0, and LTX-2.5 on Comfy Cloud plan credits (decision 120).

Lane order (art/LICENSES.md): our ZeroGPU Spaces, then this lane, then Modal's credit, then Bria's hosted API. Clients:
  R art/render/fibo_cards.py <entry> ... --lane comfy      FIBO stills: text to image and edits without a mask
  R art/render/ltx_clips.py render <clip> --seed N --lane comfy
Each run: the account's guard must answer go (~/.local/bin/usage-guard check comfy-cloud: exit 1 and its go line; it
pauses at 210 credits, 5% of the Standard plan's 4,200 a cycle), then a balance read, the submit, the wait, and a
balance read after, both printed and logged. A wait that times out, fails or is interrupted cancels the job by id. Only the core nodes in NODES and the bf16 weights in MODELS run, checked before the guard, so a
partner-API node (Bria Image Edit, the LTX partner model) never runs here; comfy-cli also refuses one without
--allow-spend, which this never passes. Never a top-up, an upgrade or a yes to a spend prompt.
FIBO outputs are attributed on our own Space's CPU (/attribute), which holds the Bria key, so the key never sits on
this Mac. comfy/ltx2_5_i2v.json is Comfy's open template video_ltx2_5_i2v in API form (comfy-cli 1.29.0, `comfy run
--print-prompt`, 2026-12-07) with its prompt enhancer and resolution selector removed and bf16 loaders.
  python3 -I art/render/comfy_lane.py --self-test      the allowlist, the guard's go test and the cancel on a lost wait,
                                                       against fake comfy and guard scripts; no network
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
         "ComfyMathExpression", "PrimitiveInt", "PrimitiveBoolean", "PrimitiveStringMultiline",
         "EmptyFlux2LatentImage", "ModelSamplingFlux", "ReferenceMultiLatent", "TextGenerate",
         "StringTrim", "BatchImagesNode"}
MODELS = {"fibo2_dev_bf16.safetensors", "fibo2_edit_turbo_bf16.safetensors", "qwen3vl_4b_bf16.safetensors",
          "flux2-vae.safetensors", "ltx-2.5-22b-distilled-transformer-bf16.safetensors",
          "gemma4-12b-with-proj-ltx-2.5-bf16.safetensors", "ltx-2.5-video-vae-bf16.safetensors",
          "ltx-2.5-audio-vae-bf16.safetensors", "ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors",
          "flux3-image-klein-bf16.safetensors", "flux3-image-klein-base-bf16.safetensors",
          "qwen3.5_9b_flux3_prompt_upsampler_bf16.safetensors"}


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
    """SystemExit unless the guard answers go: exit 1 and its go line. Paused (0), unknown (2), no answer, and an
    exit 1 without the go line (Python's own crash code, from a broken copy) all stop the lane."""
    try:
        p = subprocess.run([GUARD, "check", "comfy-cloud"], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=75)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise SystemExit(f"comfy lane: no answer from {GUARD} ({type(e).__name__}); the lane stays shut")
    if p.returncode != 1 or not p.stdout.startswith("usage-guard: comfy-cloud go:"):
        raise SystemExit(f"comfy lane: stopped by the guard, exit {p.returncode}: {(p.stdout + p.stderr).strip()[-300:]}")


def balance():
    credits = _comfy("cloud", "status", timeout=60).get("credit_balance_credits")
    if type(credits) is not int:
        raise SystemExit("comfy lane: comfy cloud status gave no balance")
    return credits


def _cancel(pid):
    """Stop a cloud job this lane no longer waits for, so it spends nothing more. Says what happened."""
    try:
        _comfy("jobs", "cancel", pid, "--where", "cloud", timeout=60)
        return "cancelled"
    except SystemExit as e:
        return f"cancel failed, run `comfy jobs cancel {pid} --where cloud` ({e})"


def run(graph, uploads=None):
    """Run graph on Comfy Cloud. uploads maps a LoadImage node id to a local file. Returns ([(name, bytes)], info).
    It submits, keeps the prompt_id, then waits; a wait that times out, fails or is interrupted cancels the job."""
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
        pid, status = None, "not submitted"
        try:
            pid = _comfy("run", "--where", "cloud", "--workflow", str(wf), "--no-notify", "--no-watch", timeout=300).get("prompt_id")
            if not isinstance(pid, str) or not pid:
                raise SystemExit("comfy lane: comfy run gave no prompt_id; check `comfy jobs ls --where cloud`")
            status = "not confirmed done"
            print(f"comfy lane: queued {pid}")
            rows = _comfy("jobs", "wait", pid, "--where", "cloud", "--poll-interval", "10", "--timeout", "1500", timeout=1600).get("jobs")
            status = (rows or [{}])[0].get("status", "unknown")
        finally:  # runs on success, failure, timeout and Ctrl-C alike
            secs = round(time.monotonic() - t0, 1)
            if pid and status != "completed":
                print(f"comfy lane: {pid} ended {status}: {_cancel(pid)}")
            elif not pid:  # a submit that timed out may still have reached the server
                print("comfy lane: no prompt_id; if the submit reached the server, find it with `comfy jobs ls --where cloud`")
            try:
                after = balance()
            except SystemExit as e:
                after = None
                print(f"comfy lane: no balance after the run ({e}); read `comfy cloud status` by hand")
            used = before - after if after is not None else None
            print(f"comfy lane: credits {before} -> {after} ({used} used), {secs} s, prompt {pid}")
        if status != "completed":
            raise SystemExit(f"comfy lane: run {pid} ended {status}")
        got = _comfy("download", pid, "--where", "cloud", "-o", tmp + "/out", timeout=600)["files"]
        files = [(pathlib.Path(f["path"]).name, pathlib.Path(f["path"]).read_bytes()) for f in got]
    return files, {"lane": "comfy", "prompt_id": pid, "credits_before": before, "credits_after": after,
                   "credits_used": used, "seconds": secs}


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
    """One FIBO 2.0 image on Comfy, attributed on our Space. Returns (png bytes, attribution status, attribution, info).
    The Space must offer /attribute before any spend, and the paid PNG is saved to out/ before attribution runs."""
    from gradio_client import handle_file
    if "/attribute" not in space.view_api(print_info=False, return_format="dict").get("named_endpoints", {}):
        raise SystemExit("comfy lane: refused before any spend: the Space has no /attribute; redeploy it from main")
    files, info = run(fibo_graph(prompt, negative, seed, size, steps, cfg, images), {f"1{i}": p for i, p in enumerate(images, 1)})
    pngs = [b for n, b in files if n.endswith(".png")]
    if not pngs:
        raise SystemExit(f"comfy lane: run {info['prompt_id']} gave no PNG among {[n for n, _ in files]}")
    kept = HERE / "out" / f"comfy-{info['prompt_id']}.png"  # out/ is gitignored
    kept.parent.mkdir(exist_ok=True)
    kept.write_bytes(pngs[0])
    try:
        png, status, attribution = space.predict(handle_file(str(kept)), api_name="/attribute")  # CPU on our Space
    except Exception as e:
        raise SystemExit(f"comfy lane: attribution failed ({type(e).__name__}: {e}); the paid image is kept at {kept}")
    return pathlib.Path(png).read_bytes(), int(status), attribution, info


def flux3_graph(prompt, seed, size, steps=16, images=(), alpha=16.0):
    """FLUX 3 Image Klein open-weight bf16 graph with mandatory prompt upsampler (decision 159).
    Uses flux3-image-klein-bf16, qwen3.5_9b_flux3_prompt_upsampler_bf16, qwen3vl_4b_bf16, and flux2-vae.
    Bypasses Flux3LayoutPrompt for plain prompts, wires TextGenerate with sampling_mode and singular
    `image` socket, and routes ReferenceMultiLatent conditioning outputs into KSampler while keeping
    EmptyFlux2LatentImage as the sampler's latent_image at the requested (width, height).
    """
    import math
    node = lambda t, **i: {"class_type": t, "inputs": i}
    shift = round(math.log(float(alpha)), 5)
    g = {
        "1": node("UNETLoader", unet_name="flux3-image-klein-bf16.safetensors", weight_dtype="default"),
        "2": node("CLIPLoader", clip_name="qwen3vl_4b_bf16.safetensors", type="flux3", device="default"),
        "3": node("CLIPLoader", clip_name="qwen3.5_9b_flux3_prompt_upsampler_bf16.safetensors", type="flux3", device="default"),
        "4": node("VAELoader", vae_name="flux2-vae.safetensors"),
        "5": node("PrimitiveStringMultiline", value=prompt),
        "7": node("TextGenerate", clip=["3", 0], prompt=["5", 0], max_length=3584, sampling_mode="off",
                  unload=False, enable_thinking=True, think_budget="off"),
        "8": node("StringTrim", string=["7", 0], mode="Both"),
        "9": node("CLIPTextEncode", clip=["2", 0], text=["8", 0]),
        "10": node("CLIPTextEncode", clip=["2", 0], text=""),
        "11": node("EmptyFlux2LatentImage", width=size[0], height=size[1], batch_size=1),
        "12": node("ModelSamplingFlux", model=["1", 0], max_shift=shift, base_shift=shift,
                   width=size[0], height=size[1]),
        "13": node("KSampler", model=["12", 0], positive=["9", 0], negative=["10", 0],
                   latent_image=["11", 0], seed=seed, steps=steps, cfg=1.0,
                   sampler_name="euler", scheduler="simple", denoise=1.0),
        "14": node("VAEDecode", samples=["13", 0], vae=["4", 0]),
        "15": node("SaveImage", images=["14", 0], filename_prefix="brand-flux3"),
    }
    if images:
        ref_ids = []
        for i, _ in enumerate(images, 1):
            nid = f"2{i}"
            g[nid] = node("LoadImage", image="")
            ref_ids.append([nid, 0])
        if len(ref_ids) == 1:
            g["7"]["inputs"]["image"] = ref_ids[0]
        else:
            g["17"] = node("BatchImagesNode", **{f"images.image{i}": r for i, r in enumerate(ref_ids)})
            g["7"]["inputs"]["image"] = ["17", 0]
        ref_inputs = {
            "positive": ["9", 0],
            "negative": ["10", 0],
            "vae": ["4", 0],
            "resolution": "resize",
            "scale": 1.0,
        }
        for i, r in enumerate(ref_ids):
            ref_inputs[f"images.image{i}"] = r
        g["16"] = node("ReferenceMultiLatent", **ref_inputs)
        g["13"]["inputs"]["positive"] = ["16", 0]
        g["13"]["inputs"]["negative"] = ["16", 1]
    return g


def ltx_graph(prompt, seed, width, height, seconds, fps):
    """LTX-2.5 distilled image to video, two stages, from the pinned graph. Node 395 loads the still."""
    g = json.loads(LTX.read_text())
    for node, key, value in (("398:376", "value", prompt), ("398:339", "noise_seed", seed), ("398:372", "value", width),
                             ("398:360", "value", height), ("398:362", "value", int(seconds)), ("398:361", "value", fps)):
        g[node]["inputs"][key] = value
    return g


FAKE_COMFY = """case "$2 $3" in
  "cloud status") echo '{"type":"envelope","ok":true,"data":{"credit_balance_credits":4188}}';;
  "run --where") echo '{"type":"envelope","ok":true,"data":{"status":"queued","prompt_id":"p1"}}';;
  "jobs wait") echo '{"type":"envelope","ok":false,"error":{"message":"0/1 completed, 1 timed out"}}'; exit 1;;
  "jobs cancel") touch 'MARK'; echo '{"type":"envelope","ok":true,"data":{}}';;
esac
"""


def self_test():
    """The allowlist, the guard's go test and the cancel on a lost wait, against fake comfy and guard scripts."""
    global COMFY, GUARD
    failed = 0

    def case(name, fn, want):
        nonlocal failed
        try:
            fn(); ok = want
        except SystemExit:
            ok = not want
        failed += not ok
        print("ok  " if ok else "FAIL", name)

    graphs = [("fibo text to image", fibo_graph("p", "n", 1, (1440, 720), 50, 5.0), True),
              ("fibo edit with a reference", fibo_graph("p", "", 1, (1024, 1024), 4, 1.0, ["a", "b"]), True),
              ("flux3 text to image", flux3_graph("p", 1, (1024, 1024)), True),
              ("flux3 edit with reference", flux3_graph("p", 1, (1024, 1024), images=["ref.jpg"]), True),
              ("ltx pinned graph", ltx_graph("p", 1, 1280, 640, 5, 24), True),
              ("partner node", {"1": {"class_type": "BriaImageEditNode", "inputs": {}}}, False),
              ("int8 weights", {"1": {"class_type": "UNETLoader", "inputs": {"unet_name": "fibo2_dev_int8_convrot.safetensors"}}}, False),
              ("flux3 int8 rejected", {"1": {"class_type": "UNETLoader", "inputs": {"unet_name": "flux3-image-klein-int8-convrot.safetensors"}}}, False)]
    for name, graph, want in graphs:
        case(name, lambda: check(graph), want)
    edit = graphs[1][1]["4"]["inputs"]
    failed += not (edit["images.image_2"] == ["12", 0] and edit["vae"] == ["3", 0])
    # Verify FLUX 3 T2I & I2I socket wiring matches ComfyUI core node schemas
    f3_t2i = graphs[2][1]
    f3_i2i = graphs[3][1]
    f3_ok = (
        f3_t2i["7"]["inputs"]["sampling_mode"] == "off"
        and f3_t2i["7"]["inputs"]["prompt"] == ["5", 0]
        and "image" not in f3_t2i["7"]["inputs"]
        and f3_t2i["13"]["inputs"]["positive"] == ["9", 0]
        and f3_t2i["13"]["inputs"]["negative"] == ["10", 0]
        and f3_t2i["13"]["inputs"]["latent_image"] == ["11", 0]
        and f3_i2i["7"]["inputs"]["image"] == ["21", 0]
        and f3_i2i["16"]["inputs"]["positive"] == ["9", 0]
        and f3_i2i["16"]["inputs"]["negative"] == ["10", 0]
        and f3_i2i["16"]["inputs"]["vae"] == ["4", 0]
        and f3_i2i["16"]["inputs"]["resolution"] == "resize"
        and f3_i2i["16"]["inputs"]["images.image0"] == ["21", 0]
        and f3_i2i["13"]["inputs"]["positive"] == ["16", 0]
        and f3_i2i["13"]["inputs"]["negative"] == ["16", 1]
        and f3_i2i["13"]["inputs"]["latent_image"] == ["11", 0]
    )
    failed += not f3_ok
    print("ok  " if f3_ok else "FAIL", "flux3 socket wiring (T2I + I2I)")
    saved = COMFY, GUARD
    with tempfile.TemporaryDirectory() as tmp:
        def sh(name, body):
            p = pathlib.Path(tmp) / name
            p.write_text("#!/bin/sh\n" + body + "\n")
            p.chmod(0o755)
            return str(p)
        mark = pathlib.Path(tmp) / "cancelled"
        go_line = "echo 'usage-guard: comfy-cloud go: 4188 credits, stop 210'; exit 1"
        try:
            COMFY = sh("comfy", FAKE_COMFY.replace("MARK", str(mark)))
            for name, body, want in (("guard go", go_line, True), ("guard crash, exit 1", "echo Traceback >&2; exit 1", False),
                                     ("guard paused", "echo 'usage-guard: comfy-cloud paused'; exit 0", False)):
                GUARD = sh(name.replace(" ", "-").replace(",", ""), body)
                case(name, go, want)
            GUARD = sh("guard-go", go_line)
            case("lost wait stops the run", lambda: run(fibo_graph("p", "", 1, (64, 64), 1, 1.0)), False)
            failed += not mark.exists()
            print("ok  " if mark.exists() else "FAIL", "lost wait cancels the job")
        finally:
            COMFY, GUARD = saved
    print("comfy_lane self-test:", "all passed" if not failed else f"{failed} failed")
    return 1 if failed else 0


if __name__ == "__main__" and sys.argv[1:] == ["--self-test"]:
    sys.exit(self_test())
