#!/usr/bin/env python3
"""The sidecar beside each Rive file (decision 117): dist/rive/<name>.json, read from what was built and measured.

    python3 -I art/rive/sidecars.py art/rive/frame-check.json

For each art/rive/<name> project with a dist/rive/<name>.riv, it reads the scene (artboard, state machine, view model,
provenance), the source still and its XMP label, the textures, the .riv's bytes and sha256, and that scene's results
from art/rive/frame_check.py --json. A scene with no .riv yet is skipped and named, so nothing describes a missing file.
It stops on a scene that failed its frame check, or whose project files changed since (project_sha256).
"""
import hashlib
import json
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
HERE = os.path.join(ROOT, "art", "rive")
OUT = os.path.join(ROOT, "dist", "rive")
try:
    CLI = "Rive CLI " + subprocess.check_output(["rive", "--version"], text=True).strip().removeprefix("rive").strip()
except (OSError, subprocess.CalledProcessError):
    CLI = "Rive CLI 1.14.0"

USE = {
    "crest": "Idle plays once on load (4 s) and holds. Hover follows the pointer, or set `hover`; `replay` plays idle again.",
    "keeper": "Idle plays once on load (4 s) and holds. A pointer that enters greets and the eyes follow it; fire `greet` "
              "or `celebrate`, set `think` while waiting, and `replay` plays idle again.",
    "hero": "The layers drift once on load (4 s) and hold. The pointer moves the four depth layers; set `paused` for "
            "reduced motion, and `replay` drifts again.",
}


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def project_sha256(project):
    """One hash over a project's files (name and bytes, sorted), so a frame check result is tied to what it rendered."""
    h = hashlib.sha256()
    for fn in sorted(os.listdir(project)):
        p = os.path.join(project, fn)
        if os.path.isfile(p):
            h.update(fn.encode() + b"\0")
            h.update(sha(p).encode())
    return h.hexdigest()


def xmp_fields(path):
    blob = open(path, "rb").read()
    i = blob.find(b"<x:xmpmeta")
    if i < 0:
        return {}
    text = blob[i:blob.find(b"</x:xmpmeta>", i)].decode("utf-8", "replace")
    pick = {"system": r'Iptc4xmpExt:AISystemUsed="([^"]*)"', "licence": r'csart:ModelLicense="([^"]*)"',
            "source_type": r'Iptc4xmpExt:DigitalSourceType="([^"]*)"'}
    return {k: m.group(1) for k, p in pick.items() if (m := re.search(p, text))}


def need(pattern, s, name, what):
    m = re.search(pattern, s)
    if not m:
        raise SystemExit(f"sidecars: {name}: no {what} in scene.rml")
    return m


def scene_facts(name):
    s = open(os.path.join(HERE, name, "scene.rml"), encoding="utf-8").read()
    ab = need(r'<Artboard [^>]*width="([\d.]+)" height="([\d.]+)" name="([^"]*)"', s, name, "artboard")
    prov = dict((k, v) for v, k in re.findall(r'<CustomPropertyString propertyValue="([^"]*)" name="([^"]*)"/>', s))
    anims = dict((i, n) for n, i in re.findall(r'<LinearAnimation [^>]*name="([^"]*)" id="([^"]*)"', s))
    sm = need(r'<StateMachine name="([^"]*)"', s, name, "state machine").group(1)
    layers = {}
    for lname, body in re.findall(r'<StateMachineLayer name="([^"]*)"[^>]*>(.*?)</StateMachineLayer>', s, re.S):
        layers[lname] = [anims[a] for a in re.findall(r'<AnimationState [^>]*animationId="([^"]*)"', body)]
    vm = need(r'<ViewModel [^>]*name="([^"]*)"', s, name, "view model").group(1)
    props = [{"name": n, "type": t.lower()} for t, n in re.findall(r'<ViewModelProperty(\w+) name="([^"]*)"', s)]
    return {"artboard": {"name": ab.group(3), "width": int(float(ab.group(1))), "height": int(float(ab.group(2)))},
            "state_machine": {"name": sm, "layers": layers},
            "view_model": {"name": vm, "properties": props},
            "label": prov.get("label"), "source": prov.get("source")}


def main(argv):
    if len(argv) != 1:
        print(__doc__)
        return 2
    results = json.load(open(argv[0]))
    names = sorted(d for d in os.listdir(HERE) if os.path.isfile(os.path.join(HERE, d, "scene.rml")))
    wrote, skipped = [], []
    for name in names:
        riv = os.path.join(OUT, f"{name}.riv")
        if not os.path.exists(riv):
            skipped.append(name)
            continue
        if name not in results:
            raise SystemExit(f"sidecars: {name} has no frame check result in {argv[0]}")
        if results[name].get("pass") is not True:
            raise SystemExit(f"sidecars: {name} failed its frame check; no sidecar is written")
        if results[name].get("project_sha256") != project_sha256(os.path.join(HERE, name)):
            raise SystemExit(f"sidecars: {name} changed since its frame check; run art/rive/frame_check.py again")
        f = scene_facts(name)
        src = os.path.join(ROOT, f["source"])
        kind = name.split("-")[0]
        textures = {t: os.path.getsize(os.path.join(HERE, name, t))
                    for t in sorted(os.listdir(os.path.join(HERE, name))) if t.endswith(".webp")}
        car = {
            "scene": name,
            "file": f"{name}.riv",
            "bytes": os.path.getsize(riv),
            "sha256": sha(riv),
            **{k: f[k] for k in ("artboard", "state_machine", "view_model")},
            "use": USE[kind],
            "source": f["source"],
            "source_sha256": sha(src),
            **{f"source_{k}" if k != "source_type" else "digital_source_type": v for k, v in xmp_fields(src).items()},
            "label": f["label"],
            "textures": textures,
            "built_by": f"art/rive/build.py writes the RML project art/rive/{name}/; {CLI} compiles it with "
                        f"`rive art/rive/{name} --publish=local --output-dir=../../../dist/rive`",
            "frame_check": {
                "how": "art/rive/frame_check.py: every frame of every state at 60 fps, rendered headless by the Rive "
                       "CLI over white, from the project this file is compiled from (the CLI previews projects, not "
                       ".riv files)",
                "results": "art/rive/frame-check.json",
                **results[name],
            },
            "plan": "Rive Cadet, one seat at $17 a month flat (decision 64); local publishing spends no agent credits",
            "decision": 117,
        }
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, f"{name}.json"), "w", encoding="utf-8") as fh:
            json.dump(car, fh, indent=1, ensure_ascii=False)
            fh.write("\n")
        wrote.append(name)
    print(f"sidecars: wrote {len(wrote)}" + (f"; no .riv yet for {', '.join(skipped)}" if skipped else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
