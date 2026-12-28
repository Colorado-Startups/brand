#!/usr/bin/env python3
"""Rive scenes for the brand (decision 117): shipped art, cut into meshed layers, rigged and moved in Rive.

Rive moves art and never draws it (decision 73). Every picture here is a shipped still from dist/: the FIBO 2.0 crests
and keepers, and the Golden painting from the contributor lane (decision 101). This script only cuts it (a matte, depth
bands), scales it, and writes the mesh, bones, timelines and state machine that move it.

    uv run --no-project --with pillow==13.0.0 --with numpy==2.5.5 --with scipy==1.18.1 python art/rive/build.py [name ...]
    rive art/rive/<name> --verify        # compile, no file written
    rive art/rive/<name> --publish=local --output-dir=../../../dist/rive   # the .riv; needs `rive login`
    python3 -I art/rive/sidecars.py art/rive/frame-check.json            # dist/rive/<name>.json beside each .riv

Each project folder holds rive.yaml, scene.rml and its texture layers. The RML is written by this script on purpose:
its mesh, weights and keys are computed from the art, and nothing in this repo pushes to a Rive file, so no editor id
needs to survive a rebuild (the Rive CLI's advice to hand-edit RML protects ids that `rive push` writes back).

Names: crest-<id> (7), keeper-<id> (3), hero-golden (1). `--check` rebuilds in memory and diffs with the folder.
"""
import base64
import io
import math
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
HERE = os.path.join(ROOT, "art", "rive")
FPS = 60
LABEL = "AI-made: FIBO 2.0 art (Bria), cut into layers and animated in Rive (Colorado Startups brand, decision 117)"

CRESTS = {
    "master": ("dist/logo/emblem-1024.png", "Colorado Startups"),
    "photon-mountain": ("dist/crests/photon-mountain-1024.png", "Photon Mountain"),
    "plasma-prairie": ("dist/crests/plasma-prairie-1024.png", "Plasma Prairie"),
    "fluxon-ridge": ("dist/crests/fluxon-ridge-1024.png", "Fluxon Ridge"),
    "therma-mesa": ("dist/crests/therma-mesa-1024.png", "Therma Mesa"),
    "graviton-upland": ("dist/crests/graviton-upland-1024.png", "Graviton Upland"),
    "neuron-basin": ("dist/crests/neuron-basin-1024.png", "Neuron Basin"),
    "zeolite-plateau": ("dist/crests/zeolite-plateau-1024.png", "Zeolite Plateau"),
}


# ---------------------------------------------------------------- RML writing

class Ids:
    """One id namespace per document (Rive's rule): 0:1, 0:2, ..."""

    def __init__(self):
        self.n = 1

    def __call__(self):
        self.n += 1
        return f"0:{self.n}"


def esc(s):
    return str(s).replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")


def num(v):
    """Short, exact enough decimals: 4 places, no trailing zeros."""
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def attrs(**kw):
    out = []
    for k, v in kw.items():
        if v is None:
            continue
        if isinstance(v, bool):
            v = "true" if v else "false"
        elif isinstance(v, float):
            v = num(v)
        out.append(f'{k}="{esc(v)}"')
    return " ".join(out)


def varuint(n):
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def tri_bytes(tris):
    return base64.b64encode(b"".join(varuint(int(i)) for t in tris for i in t)).decode()


def pack_weights(ws):
    """ws: list of (tendon_index, weight 0..1). Returns (values, indices), top 4, summing to 255 (Rive's packing)."""
    ws = sorted([w for w in ws if w[1] > 0.01], key=lambda w: -w[1])[:4]
    total = sum(w for _, w in ws)
    q = [int(round(255 * w / total)) for _, w in ws]
    q[0] += 255 - sum(q)
    values = sum(v << (8 * i) for i, v in enumerate(q))
    indices = sum((t + 1) << (8 * i) for i, (t, _) in enumerate(ws))
    return values, indices


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def key_track(prop, keys, interp="cubic"):
    """keys: [(frame, value)]. Cubic keys ease in and out (Rive's default cubic, 0.42 0 0.58 1)."""
    lines = [f'            <KeyedProperty property="{prop}">']
    for f, v in keys:
        a = attrs(frame=int(f), value=float(v), interpolationType=interp)
        if interp == "cubic":
            lines.append(f"                <KeyFrameDouble {a}>")
            lines.append('                    <CubicEaseInterpolator x1="0.42" y1="0" x2="0.58" y2="1"/>')
            lines.append("                </KeyFrameDouble>")
        else:
            lines.append(f"                <KeyFrameDouble {a}/>")
    lines.append("            </KeyedProperty>")
    return lines


def animation(aid, name, duration, tracks, loop="oneShot", interp="cubic"):
    """tracks: {object_id: [(prop, keys), ...]}. An empty tracks dict is a state that poses nothing."""
    lines = [f'        <LinearAnimation {attrs(loopValue=loop, fps=FPS, duration=int(duration), name=name, id=aid)}>']
    for oid, props in tracks.items():
        if not props:
            continue
        lines.append(f'            <KeyedObject objectId="{oid}">')
        for prop, keys in props:
            lines += ["    " + s for s in key_track(prop, keys, interp)]
        lines.append("            </KeyedObject>")
    lines.append("        </LinearAnimation>")
    return lines


def vm_bool_cond(vm, prop, value):
    return [
        '<TransitionViewModelCondition opValue="equal">',
        "    <TransitionPropertyViewModelComparator>",
        "        <BindablePropertyBoolean>",
        f'            <DataBindContext sourcePathIds="{vm}-{prop}" propertyKey="634"/>',
        "        </BindablePropertyBoolean>",
        "    </TransitionPropertyViewModelComparator>",
        f'    <TransitionValueBooleanComparator value="{"true" if value else "false"}"/>',
        "</TransitionViewModelCondition>",
    ]


def vm_trigger_cond(vm, prop):
    return [
        "<TransitionViewModelCondition>",
        "    <TransitionPropertyViewModelComparator>",
        "        <BindablePropertyTrigger>",
        f'            <DataBindContext sourcePathIds="{vm}-{prop}" propertyKey="686"/>',
        "        </BindablePropertyTrigger>",
        "    </TransitionPropertyViewModelComparator>",
        '    <TransitionValueTriggerComparator value="0"/>',
        "</TransitionViewModelCondition>",
    ]


def listener_bool(lid, target, kind, vm, prop, value, name):
    return [
        f'        <StateMachineListenerSingle {attrs(targetId=target, listenerTypeValue=kind, name=name, id=lid)}>',
        "            <ListenerViewModelChange>",
        f'                <BindablePropertyBoolean propertyValue="{"true" if value else "false"}">',
        f'                    <DataBindContext sourcePathIds="{vm}-{prop}" propertyKey="634" direction="true"/>',
        "                </BindablePropertyBoolean>",
        "            </ListenerViewModelChange>",
        "        </StateMachineListenerSingle>",
    ]


def listener_trigger(lid, target, kind, vm, prop, name):
    return [
        f'        <StateMachineListenerSingle {attrs(targetId=target, listenerTypeValue=kind, name=name, id=lid)}>',
        "            <ListenerViewModelChange>",
        '                <BindablePropertyTrigger propertyValue="1">',
        f'                    <DataBindContext sourcePathIds="{vm}-{prop}" propertyKey="686" direction="true"/>',
        "                </BindablePropertyTrigger>",
        "            </ListenerViewModelChange>",
        "        </StateMachineListenerSingle>",
    ]


def indent(lines, n):
    return [" " * n + s for s in lines]


# ---------------------------------------------------------------- textures

FIBO = ("FIBO 2.0 (Bria), briaai/Fibo-2.0-dev", "Bria FIBO 2 Free plan")


def xmp(source, system=None, licence=None, kind="compositeWithTrainedAlgorithmicMedia"):
    """The AI-made label (IPTC digital source type and system, plus csart provenance), as the source still names it.
    Only fields in export_scan's PROVENANCE_XMP: the label sentence rides in the scene's Provenance group instead."""
    return (
        '<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
        '<rdf:Description rdf:about="" xmlns:Iptc4xmpExt="http://iptc.org/std/Iptc4xmpExt/2008-02-29/" '
        'xmlns:csart="https://coloradostartups.org/ns/art/1.0/" '
        f'Iptc4xmpExt:DigitalSourceType="http://cv.iptc.org/newscodes/digitalsourcetype/{kind}" '
        f'Iptc4xmpExt:AISystemUsed="{esc(system or FIBO[0])}" '
        f'csart:Source="{esc(source)}" csart:ModelLicense="{esc(licence or FIBO[1])}"/></rdf:RDF></x:xmpmeta>'
    ).encode()


def webp_bytes(img, source, quality=88, system=None, licence=None, kind="compositeWithTrainedAlgorithmicMedia"):
    buf = io.BytesIO()
    img.save(buf, "WEBP", quality=quality, method=6, exact=False, xmp=xmp(source, system, licence, kind))
    return buf.getvalue()


# ---------------------------------------------------------------- crests

# The seven crests share one silhouette: the region crests are FIBO edits of the master on the same keyed alpha
# (measured 2026-12-07: every row's opaque extent matches within 1 px). So one shield outline serves all seven.
# Source pixels on the 1024 grid: the navy outline's top corners, its sides, and where the wings end.
SHIELD_TOP_CORNER = (270.0, 247.0)
SHIELD_SIDE_LOW = (288.0, 650.0)
WING_FADE = (660.0, 720.0)        # below the wings' lowest feathers, every vertex belongs to the shield
WING_PIVOT = (290.0, 420.0)       # the left wing's root, behind the shield's upper side; the right mirrors it
CREST_TEX = 768                   # texture side, px (1.5x the 512 artboard)
CREST_AB = 512                    # artboard side
CREST_CELL = 32                   # mesh cell, texture px


def shield_left_x(y):
    (x0, y0), (x1, y1) = SHIELD_TOP_CORNER, SHIELD_SIDE_LOW
    return x0 + (y - y0) * (x1 - x0) / (y1 - y0)


def crest_mesh(alpha):
    """A grid mesh over every cell that holds a pixel, in texture px centred on the image. Weights: the core bone,
    blended into a wing bone across 36 source px outside the shield's side line, so the seam bends and never tears."""
    n = CREST_TEX // CREST_CELL
    used = np.zeros((n, n), bool)
    for j in range(n):
        for i in range(n):
            used[j, i] = alpha[j * CREST_CELL:(j + 1) * CREST_CELL, i * CREST_CELL:(i + 1) * CREST_CELL].max() > 0
    index = {}
    verts = []
    tris = []

    def vid(i, j):
        if (i, j) not in index:
            index[(i, j)] = len(verts)
            verts.append((i * CREST_CELL, j * CREST_CELL))
        return index[(i, j)]

    for j in range(n):
        for i in range(n):
            if not used[j, i]:
                continue
            a, b, c, d = vid(i, j), vid(i + 1, j), vid(i + 1, j + 1), vid(i, j + 1)
            if (i + j) % 2:
                tris += [(a, b, c), (a, c, d)]
            else:
                tris += [(a, b, d), (b, c, d)]
    s = 1024.0 / CREST_TEX
    weights = []
    for (tx, ty) in verts:
        sx, sy = tx * s, ty * s
        fade = 1.0 - float(smoothstep(WING_FADE[0], WING_FADE[1], sy))
        wl = float(smoothstep(-6.0, 30.0, shield_left_x(sy) - sx)) * fade
        wr = float(smoothstep(-6.0, 30.0, sx - (1024.0 - shield_left_x(sy)))) * fade
        weights.append([(0, 1.0 - wl - wr), (1, wl), (2, wr)])
    return verts, tris, weights


def crest(cid):
    src, place = CRESTS[cid]
    full = Image.open(os.path.join(ROOT, src)).convert("RGBA")
    tex = full.resize((CREST_TEX, CREST_TEX), Image.BOX)   # a box filter makes no ringing, so no new pixel is darker than navy
    alpha = np.array(tex)[..., 3]
    verts, tris, weights = crest_mesh(alpha)
    files = {"crest.webp": webp_bytes(tex, f"{src} ({place} crest, as shipped), scaled to {CREST_TEX} px", quality=92)}

    I = Ids()
    ab, style, vm, vm_hover, vm_replay, vm_inst = I(), I(), I(), I(), I(), I()
    sm, layer_idle, layer_hover = I(), I(), I()
    lift, core, wl_h, wl, wr_h, wr = I(), I(), I(), I(), I(), I()
    img, mesh, asset, hit = I(), I(), I(), I()
    a_idle, a_rest, a_off, a_on = I(), I(), I(), I()
    s_idle, s_rest, s_off, s_on = I(), I(), I(), I()

    k = CREST_AB / 1024.0                      # source px to artboard px
    scale = CREST_AB / CREST_TEX               # texture px to artboard px
    c = CREST_AB / 2
    core_xy = (512 * k, 520 * k)
    piv_l = (WING_PIVOT[0] * k, WING_PIVOT[1] * k)
    piv_r = ((1024 - WING_PIVOT[0]) * k, WING_PIVOT[1] * k)

    L = ['<Rive version="1" kind="fragment">']
    L.append(f'    <Artboard {attrs(defaultStateMachineId=sm, viewModelId=vm, viewModelInstanceId=vm_inst, styleId=style, width=CREST_AB, height=CREST_AB, name=f"Crest {place}", id=ab)}>')
    L.append(f'        <LayoutComponentStyle name="Artboard Style" id="{style}"/>')
    L.append(f'        <CustomPropertyGroup name="Provenance">')
    L.append(f'            <CustomPropertyString {attrs(propertyValue=LABEL, name="label")}/>')
    L.append(f'            <CustomPropertyString {attrs(propertyValue=src, name="source")}/>')
    L.append("        </CustomPropertyGroup>")
    # Bones: Lift (keyed by hover) carries Core (keyed by idle), which holds the shield; each wing hangs from its root
    # on two bones, the outer keyed by hover, the inner by idle, so the two layers never key the same property.
    L.append(f'        <RootBone {attrs(x=core_xy[0], y=core_xy[1], length=0.0, name="Lift", id=lift)}>')
    L.append(f'        <RootBone {attrs(x=0.0, y=0.0, length=0.0, name="Core", id=core)}>')
    L.append(f'            <RootBone {attrs(x=piv_l[0] - core_xy[0], y=piv_l[1] - core_xy[1], rotation=math.pi, length=0.0, name="Wing L hover", id=wl_h)}>')
    L.append(f'                <Bone {attrs(length=0.0, name="Wing L", id=wl)}/>')
    L.append("            </RootBone>")
    L.append(f'            <RootBone {attrs(x=piv_r[0] - core_xy[0], y=piv_r[1] - core_xy[1], length=0.0, name="Wing R hover", id=wr_h)}>')
    L.append(f'                <Bone {attrs(length=0.0, name="Wing R", id=wr)}/>')
    L.append("            </RootBone>")
    L.append("        </RootBone>")
    L.append("        </RootBone>")
    # The picture, meshed and skinned.
    L.append(f'        <Image {attrs(x=c, y=c, scaleX=scale, scaleY=scale, assetId=asset, name="Crest", id=img)}>')
    L.append(f'            <Mesh {attrs(triangleIndexBytes=tri_bytes(tris), name="Mesh", id=mesh)}>')
    h = CREST_TEX / 2
    for (tx, ty), w in zip(verts, weights):
        v, ind = pack_weights(w)
        L.append(f'                <MeshVertex {attrs(x=float(tx - h), y=float(ty - h), u=tx / CREST_TEX, v=ty / CREST_TEX)}>')
        L.append(f'                    <Weight values="{v}" indices="{ind}"/>')
        L.append("                </MeshVertex>")
    L.append(f'                <Skin {attrs(xx=scale, yy=scale, tx=c, ty=c, name="Skin")}>')
    L.append(f'                    <Tendon {attrs(boneId=core, tx=core_xy[0], ty=core_xy[1], name="Core")}/>')
    L.append(f'                    <Tendon {attrs(boneId=wl, xx=-1.0, yy=-1.0, tx=piv_l[0], ty=piv_l[1], name="Wing L")}/>')
    L.append(f'                    <Tendon {attrs(boneId=wr, tx=piv_r[0], ty=piv_r[1], name="Wing R")}/>')
    L.append("                </Skin>")
    L.append("            </Mesh>")
    L.append("        </Image>")
    # The pointer's hit area: the crest's box, drawn clear.
    L.append(f'        <Shape {attrs(x=c, y=248 * 2 * k, name="Hit area", id=hit)}>')
    L.append(f'            <Rectangle {attrs(width=980 * k, height=740 * k, originX=0.5, originY=0.5, name="Path")}/>')
    L.append('            <Fill name="Fill"><SolidColor colorValue="00FFFFFF" name="Clear"/></Fill>')
    L.append("        </Shape>")

    # State machine: idle plays once for 4 s on load (motion stops within 5 s, art/motion/04-sources.md); `replay`
    # plays it again. Hover rises and spreads the wings while the pointer is over the crest, or the host sets `hover`.
    L.append(f'        <StateMachine name="Crest" id="{sm}">')
    L.append(f'            <StateMachineLayer name="Idle" id="{layer_idle}">')
    L.append('                <AnyState x="160" y="-120"/>')
    L.append('                <ExitState x="480" y="-120"/>')
    L.append(f'                <EntryState x="0" y="0"><StateTransition stateToId="{s_idle}"/></EntryState>')
    L.append(f'                <AnimationState {attrs(x=160.0, y=0.0, animationId=a_idle, reset=True, id=s_idle)}>')
    L.append(f'                    <StateTransition stateToId="{s_rest}" enableExitTime="true" exitTimeIsPercetange="true" exitTime="100"/>')
    L.append("                </AnimationState>")
    L.append(f'                <AnimationState {attrs(x=320.0, y=0.0, animationId=a_rest, id=s_rest)}>')
    L.append(f'                    <StateTransition stateToId="{s_idle}">')
    L += indent(vm_trigger_cond(vm, vm_replay), 24)
    L.append("                    </StateTransition>")
    L.append("                </AnimationState>")
    L.append("            </StateMachineLayer>")
    L.append(f'            <StateMachineLayer name="Hover" id="{layer_hover}">')
    L.append('                <AnyState x="160" y="-120"/>')
    L.append('                <ExitState x="480" y="-120"/>')
    L.append(f'                <EntryState x="0" y="0"><StateTransition stateToId="{s_off}"/></EntryState>')
    L.append(f'                <AnimationState {attrs(x=160.0, y=0.0, animationId=a_off, id=s_off)}>')
    L.append(f'                    <StateTransition stateToId="{s_on}" duration="260" interpolationType="cubic" enableEarlyExit="true">')
    L.append('                        <CubicEaseInterpolator x1="0.42" y1="0" x2="0.58" y2="1"/>')
    L += indent(vm_bool_cond(vm, vm_hover, True), 24)
    L.append("                    </StateTransition>")
    L.append("                </AnimationState>")
    L.append(f'                <AnimationState {attrs(x=320.0, y=0.0, animationId=a_on, id=s_on)}>')
    L.append(f'                    <StateTransition stateToId="{s_off}" duration="320" interpolationType="cubic" enableEarlyExit="true">')
    L.append('                        <CubicEaseInterpolator x1="0.42" y1="0" x2="0.58" y2="1"/>')
    L += indent(vm_bool_cond(vm, vm_hover, False), 24)
    L.append("                    </StateTransition>")
    L.append("                </AnimationState>")
    L.append("            </StateMachineLayer>")
    L += indent(listener_bool(I(), hit, "enter", vm, vm_hover, True, "Pointer in"), 4)
    L += indent(listener_bool(I(), hit, "exit", vm, vm_hover, False, "Pointer out"), 4)
    L.append("        </StateMachine>")

    # Idle: two slow breaths of the wings, 4 s, and the crest floats 2 px.
    breath = [(0, 0.0), (60, 1.0), (120, 0.0), (180, 1.0), (240, 0.0)]
    L += animation(a_idle, "Idle", 240, {
        core: [("y", [(f, -2.0 * b) for f, b in breath])],
        wl: [("scaleX", [(f, 1 + 0.035 * b) for f, b in breath]), ("rotation", [(f, 0.022 * b) for f, b in breath])],
        wr: [("scaleX", [(f, 1 + 0.035 * b) for f, b in breath]), ("rotation", [(f, -0.022 * b) for f, b in breath])],
    })
    L += animation(a_rest, "Rest", 1, {
        core: [("y", [(0, 0.0)])],
        wl: [("scaleX", [(0, 1.0)]), ("rotation", [(0, 0.0)])],
        wr: [("scaleX", [(0, 1.0)]), ("rotation", [(0, 0.0)])],
    })
    rest = {lift: [("scaleX", [(0, 1.0)]), ("scaleY", [(0, 1.0)]), ("y", [(0, core_xy[1])])],
            wl_h: [("scaleX", [(0, 1.0)]), ("rotation", [(0, math.pi)])],
            wr_h: [("scaleX", [(0, 1.0)]), ("rotation", [(0, 0.0)])]}
    # Hover lifts: the crest rises and the wings sweep up. Nothing grows outward, because the gold glow runs to
    # within 18 source px of the sides and would be cut off.
    on = {lift: [("scaleX", [(0, 1.015)]), ("scaleY", [(0, 1.015)]), ("y", [(0, core_xy[1] - 3.0)])],
          wl_h: [("scaleX", [(0, 1.0)]), ("rotation", [(0, math.pi + 0.07)])],
          wr_h: [("scaleX", [(0, 1.0)]), ("rotation", [(0, -0.07)])]}
    L += animation(a_off, "Hover off", 1, rest)
    L += animation(a_on, "Hover on", 1, on)
    L.append("    </Artboard>")
    L.append(f'    <ImageAsset {attrs(file="crest.webp", name="crest", id=asset)}/>')
    L.append(f'    <ViewModel {attrs(defaultInstanceId=vm_inst, name="Crest", id=vm)}>')
    L.append(f'        <ViewModelPropertyBoolean name="hover" id="{vm_hover}"/>')
    L.append(f'        <ViewModelPropertyTrigger name="replay" id="{vm_replay}"/>')
    L.append(f'        <ViewModelInstance exports="true" name="Default" id="{vm_inst}">')
    L.append(f'            <ViewModelInstanceBoolean propertyValue="false" viewModelPropertyId="{vm_hover}"/>')
    L.append(f'            <ViewModelInstanceTrigger viewModelPropertyId="{vm_replay}"/>')
    L.append("        </ViewModelInstance>")
    L.append("    </ViewModel>")
    L.append("</Rive>")
    files["scene.rml"] = ("\n".join(L) + "\n").encode()
    files["rive.yaml"] = f"name: crest-{cid}\n".encode()
    return f"crest-{cid}", files


# ---------------------------------------------------------------- shared cutting

def luminance(rgb):
    """WCAG 2.2 relative luminance of an (..., 3) array of 0..255 values."""
    c = np.asarray(rgb, float) / 255.0
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return lin @ np.array([0.2126, 0.7152, 0.0722])


NAVY_Y = float(luminance([0, 25, 112]))  # #001970, the darkest color (decision 67)


def key_ground(rgb, glow=None):
    """Cut a painting from its flat ground: RGBA. The ground is what joins the border, plus enclosed pockets of flat
    ground color (mean distance under 7.5); paint that only matches the ground's color, such as parchment, stays. Edge
    pixels keep a soft alpha and lose the ground's tint. `glow` (cx, cy, rx, ry) lets a light's glow fade out softly."""
    from scipy import ndimage as ndi
    a = rgb.astype(float)
    h, w, _ = a.shape
    border = np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)])
    g = np.median(border, 0)
    d = np.abs(a - g).max(2)
    low = d < 16
    lab, n = ndi.label(low)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]).tolist())) - {0}
    idx = np.arange(1, n + 1)
    sizes = ndi.sum(low, lab, idx)
    means = ndi.mean(d, lab, idx)
    ground = [int(i) for i, sz, m in zip(idx, sizes, means) if int(i) in edge or (sz >= 60 and m < 7.5)]
    bg = np.isin(lab, ground)
    soft = smoothstep(4.0, 40.0, d)
    dist = ndi.distance_transform_edt(~bg)
    alpha = np.where(bg, np.where(soft > 0.04, soft, 0.0), np.where(dist > 2, 1.0, soft))
    if glow:
        cx, cy, rx, ry = glow
        yy, xx = np.mgrid[0:h, 0:w]
        ell = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0
        lab2, _ = ndi.label(bg | ((d < 80) & ell))
        ext = (np.isin(lab2, np.unique(lab2[bg])) & ell) & (d >= 4)
        # A glow is the ground mixed with one warm light: its alpha is how far blue falls toward the light's blue.
        light = np.array([255.0, 222.0, 128.0])
        ga = np.clip((g[2] - a[..., 2]) / (g[2] - light[2]), 0, 1)
        alpha = np.where(ext, np.maximum(ga, np.where(bg, 0.0, smoothstep(40.0, 120.0, d))), alpha)
    k = np.clip(alpha, 1e-3, 1.0)[..., None]
    fg = np.clip((a - (1 - k) * g) / k, 0, 255)
    if glow:
        fg = np.where(ext[..., None], light + (fg - light) * smoothstep(0.35, 0.85, alpha)[..., None], fg)
    part = alpha < 0.999
    dark = part & (luminance(fg) < NAVY_Y * 1.25)
    fg = np.where((~part | dark)[..., None], a, fg)
    out = np.dstack([fg, alpha * 255.0]).round().clip(0, 255).astype(np.uint8)
    out[alpha <= 0.0] = 0
    return out


def soft_mask(px, py, shapes):
    """1 inside any shape, easing to 0 over each shape's falloff. Shapes: ("ell", cx, cy, rx, ry, fall),
    ("cap", x0, y0, x1, y1, r, fall) and ("rect", x0, y0, x1, y1, fall), in source px."""
    best = np.zeros_like(px, dtype=float)
    for s in shapes:
        if s[0] == "ell":
            _, cx, cy, rx, ry, fall = s
            q = np.sqrt(((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2)
            out = (q - 1.0) * min(rx, ry)
        elif s[0] == "cap":
            _, x0, y0, x1, y1, r, fall = s
            vx, vy = x1 - x0, y1 - y0
            t = np.clip(((px - x0) * vx + (py - y0) * vy) / (vx * vx + vy * vy), 0, 1)
            out = np.hypot(px - (x0 + t * vx), py - (y0 + t * vy)) - r
        else:
            _, x0, y0, x1, y1, fall = s
            dx = np.maximum(np.maximum(x0 - px, px - x1), 0)
            dy = np.maximum(np.maximum(y0 - py, py - y1), 0)
            out = np.hypot(dx, dy)
        best = np.maximum(best, 1.0 - smoothstep(0.0, fall, out))
    return best


def eye_weight(px, py, eye):
    """1 on the iris, easing to 0 at the edge of the eye's opening (an ellipse), so the iris slides and the lids stay."""
    (ix, iy, r), (ox, oy, orx, ory) = eye["iris"], eye["open"]
    core = r + 0.5
    dx, dy = px - ix, py - iy
    dist = np.hypot(dx, dy)
    ux, uy = np.where(dist > 1e-6, dx / np.maximum(dist, 1e-6), 1.0), np.where(dist > 1e-6, dy / np.maximum(dist, 1e-6), 0.0)
    # distance from the iris centre to the opening's edge along the same ray (solve the ellipse quadratic)
    ax, ay = (ix - ox) / orx, (iy - oy) / ory
    bx, by = ux / orx, uy / ory
    A, B, C = bx * bx + by * by, 2 * (ax * bx + ay * by), ax * ax + ay * ay - 1.0
    edge = (-B + np.sqrt(np.maximum(B * B - 4 * A * C, 0))) / (2 * A)
    edge = np.maximum(edge, core + 1.5)
    return 1.0 - smoothstep(core, edge, dist)


def figure_mesh(alpha, spacing, eyes):
    """Points on a grid over the figure and a fine grid in each eye, joined by Delaunay; triangles over nothing go."""
    from scipy import ndimage as ndi
    from scipy.spatial import Delaunay
    h, w = alpha.shape
    solid = alpha > 5
    near = ndi.distance_transform_edt(~solid) <= spacing * 1.2
    pts = set()
    for y in range(0, h + 1, spacing):
        for x in range(0, w + 1, spacing):
            if near[min(y, h - 1), min(x, w - 1)]:
                pts.add((float(x), float(y)))
    for e in eyes:
        ox, oy, orx, ory = e["open"]
        step = e.get("step", 3.0)
        for y in np.arange(oy - ory - 4, oy + ory + 4.01, step):
            for x in np.arange(ox - orx - 4, ox + orx + 4.01, step):
                pts.add((round(float(x) * 2) / 2, round(float(y) * 2) / 2))
        ix, iy, r = e["iris"]
        for i in range(16):
            t = 2 * math.pi * i / 16
            pts.add((round((ix + (r + 0.5) * math.cos(t)) * 2) / 2, round((iy + (r + 0.5) * math.sin(t)) * 2) / 2))
            pts.add((round((ox + orx * math.cos(t)) * 2) / 2, round((oy + ory * math.sin(t)) * 2) / 2))
    pts = np.array(sorted(pts))
    tri = Delaunay(pts).simplices
    cover = ndi.distance_transform_edt(~solid) <= 4

    def on(x, y):
        return cover[np.clip(np.round(y).astype(int), 0, h - 1), np.clip(np.round(x).astype(int), 0, w - 1)]

    keep = []
    for t in tri:
        p = pts[t]
        c = p.mean(0)
        if on(p[:, 0], p[:, 1]).any() or on(c[:1], c[1:]).any():
            keep.append(t)
    keep = np.array(keep)
    used = np.unique(keep)
    remap = {int(o): i for i, o in enumerate(used)}
    tris = [[remap[int(v)] for v in t] for t in keep]
    return pts[used], tris


# ---------------------------------------------------------------- keepers (B1, B2)

# Landmarks in source px of the shipped stills (dist/website/<id>.png, 960 x 1200, decision 53), read from 6x crops
# on 2026-12-07. Pivots: the bone chain runs root (pinned at the bottom), spine (hips), chest, head (neck). Regions
# say which bone carries which paint; everything else blends down the chain by height. Motion is in artboard px
# (half the source) and radians.
KEEPERS = {
    "communitas": {
        "name": "Guildalf", "glow": (110, 270, 120, 175), "cut_bottom": True,
        "system": "Gemini Image Generation (Google)", "licence": "Google Gemini", "kind": "trainedAlgorithmicMedia",
        "decision": "decision 141",
        "label": "AI-made: Gemini Image Generation (Google), cut into layers and rigged in Rive (Colorado Startups brand, decisions 117 and 141)",
        "root": (530, 1192), "spine": (530, 900), "chest": (520, 620), "head": (495, 445),
        "chain": [("chest", 620), ("spine", 900), ("root", 1100)],
        "head_shapes": [("ell", 525, 290, 225, 210, 40)],
        "eyes": [{"iris": (432, 362, 7.5), "open": (432, 362, 16, 10)},
                 {"iris": (506, 353, 7.5), "open": (506, 353, 18, 10)}],
        "look": {"ax": 1.5, "ay": 1.0, "hx": 2.0, "hy": 1.5, "hr": 0.025},
        # The lantern pole stands on the bottom edge, so it turns about its foot and the cut edge never moves.
        "prop": {"name": "Lantern", "parent": "root", "pivot": (218, 1195),
                 "shapes": [("rect", 45, 90, 265, 510, 20), ("rect", 130, 490, 250, 1200, 14), ("ell", 185, 765, 65, 60, 20)],
                 "greet": [(0, 0.0), (30, -0.02), (80, 0.0)], "think": 0.006,
                 "celebrate": [(0, 0.0), (15, -0.025), (45, 0.015), (75, -0.015), (100, 0.0)], "move": "rotation"},
    },
    "resourcus": {
        "name": "Resourcus", "glow": None, "cut_bottom": True,
        "root": (470, 1192), "spine": (470, 980), "chest": (470, 720), "head": (450, 470),
        "chain": [("chest", 700), ("spine", 980), ("root", 1120)],
        "head_shapes": [("ell", 480, 250, 300, 175, 35), ("ell", 640, 100, 150, 70, 30), ("ell", 435, 450, 125, 150, 35)],
        "eyes": [{"iris": (388.5, 323.5, 7.5), "open": (388.5, 323.5, 12.5, 8.5)},
                 {"iris": (466.5, 324, 7.5), "open": (467.5, 324, 16.5, 8)}],
        "look": {"ax": 1.5, "ay": 0.6, "hx": 2.0, "hy": 1.2, "hr": 0.02},
        # The map and compass are held in front of the coat, so both hands and the map move as one piece.
        "prop": {"name": "Map", "parent": "chest", "pivot": (400, 880),
                 "shapes": [("ell", 390, 965, 275, 175, 25), ("ell", 310, 790, 70, 60, 20), ("ell", 585, 860, 60, 55, 20)],
                 "greet": [(0, 0.0), (30, -4.0), (80, 0.0)], "think": 3.0,
                 "celebrate": [(0, 0.0), (15, -8.0), (30, 0.0), (45, -8.0), (60, 0.0), (90, 0.0)], "move": "y"},
    },
    "publicus": {
        "name": "Publicus", "glow": None, "cut_bottom": False,
        "root": (470, 1140), "spine": (470, 800), "chest": (470, 600), "head": (470, 445),
        "chain": [("chest", 600), ("spine", 800), ("root", 1000)],
        "head_shapes": [("ell", 480, 300, 165, 130, 30), ("ell", 700, 250, 140, 70, 25)],
        "eyes": [{"iris": (448.7, 306.7, 4), "open": (450.5, 306.5, 8.5, 6.5), "step": 2.0},
                 {"iris": (497, 308.3, 4), "open": (503, 307.5, 12, 6.5), "step": 2.0}],
        "look": {"ax": 1.0, "ay": 0.6, "hx": 2.0, "hy": 1.2, "hr": 0.02},
        # The raised scroll, hand and forearm turn about the shoulder: a wave.
        "prop": {"name": "Scroll", "parent": "chest", "pivot": (370, 460),
                 "shapes": [("rect", 35, 35, 365, 485, 18), ("cap", 113, 373, 300, 480, 55, 25)],
                 "greet": [(0, 0.0), (16, -0.06), (32, 0.03), (48, -0.06), (64, 0.03), (84, 0.0)], "think": -0.03,
                 "celebrate": [(0, 0.0), (15, -0.08), (35, 0.04), (55, -0.08), (75, 0.04), (100, 0.0)], "move": "rotation"},
        "hop": [(0, 0.0), (15, -10.0), (30, 0.0), (45, -10.0), (60, 0.0)],
    },
}
KEEPER_SCALE = 0.5   # source px to artboard px


def keeper(kid):
    K = KEEPERS[kid]
    src = f"dist/website/{kid}.png"
    rgb = np.array(Image.open(os.path.join(ROOT, src)).convert("RGB"))
    rgba = key_ground(rgb, K["glow"])
    H, W = rgba.shape[:2]
    files = {"figure.webp": webp_bytes(
        Image.fromarray(rgba, "RGBA"),
        f"{src} ({K['name']}, {K.get('decision', 'decision 53')}), cut from its ground",
        system=K.get("system"),
        licence=K.get("licence"),
        kind=K.get("kind", "compositeWithTrainedAlgorithmicMedia"),
    )}
    verts, tris = figure_mesh(rgba[..., 3], 24, K["eyes"])
    px, py = verts[:, 0], verts[:, 1]

    # Weights: eyes first, then head, then the prop, then the body chain by height.
    eyes = [eye_weight(px, py, e) for e in K["eyes"]]
    rem = 1.0 - np.clip(eyes[0] + eyes[1], 0, 1)
    head = soft_mask(px, py, K["head_shapes"]) * rem
    rem = rem - head
    prop = soft_mask(px, py, K["prop"]["shapes"]) * rem
    rem = rem - prop
    chain = K["chain"]
    cw = {b: np.zeros_like(px) for b, _ in chain}
    for i, (b, y) in enumerate(chain):
        if i == 0:
            cw[b] += np.where(py <= y, 1.0, 0.0)
        if i + 1 < len(chain):
            b2, y2 = chain[i + 1]
            t = np.clip((py - y) / (y2 - y), 0, 1)
            band = (py > y) & (py <= y2)
            cw[b] += np.where(band, 1 - t, 0.0)
            cw[b2] += np.where(band, t, 0.0)
        else:
            cw[b] += np.where(py > y, 1.0, 0.0)
    tendons = ["root", "spine", "chest", "look", "eye_l", "eye_r", "prop"]
    weights = []
    for i in range(len(px)):
        ws = [(tendons.index(b), float(cw[b][i] * rem[i])) for b, _ in chain]
        ws += [(3, float(head[i])), (4, float(eyes[0][i] * 1.0)), (5, float(eyes[1][i] * (1 - eyes[0][i]))), (6, float(prop[i]))]
        if sum(w for _, w in ws) <= 0.01:
            ws = [(0, 1.0)]
        weights.append(ws)

    S = KEEPER_SCALE
    AW, AH = int(W * S), int(H * S)

    def art(p):
        return (p[0] * S, p[1] * S)

    face = ((K["eyes"][0]["iris"][0] + K["eyes"][1]["iris"][0]) / 2 * S, (K["eyes"][0]["iris"][1] + K["eyes"][1]["iris"][1]) / 2 * S)
    world = {"root": art(K["root"]), "spine": art(K["spine"]), "chest": art(K["chest"]), "head": art(K["head"]),
             "eye_l": art(K["eyes"][0]["iris"][:2]), "eye_r": art(K["eyes"][1]["iris"][:2]), "prop": art(K["prop"]["pivot"])}
    world.update({"head_bob": world["head"], "look": world["head"], "eye_l_t": world["eye_l"], "eye_r_t": world["eye_r"]})
    parent = {"root": None, "spine": "root", "chest": "spine", "head": "chest", "head_bob": "head", "look": "head_bob",
              "eye_l_t": "look", "eye_l": "eye_l_t", "eye_r_t": "look", "eye_r": "eye_r_t", "prop": K["prop"]["parent"]}
    names = {"root": "Root", "spine": "Spine", "chest": "Chest", "head": "Head", "head_bob": "Head breath",
             "look": "Head look", "eye_l_t": "Eye L think", "eye_l": "Eye L", "eye_r_t": "Eye R think", "eye_r": "Eye R",
             "prop": K["prop"]["name"]}

    def local(b):
        p = parent[b]
        return (world[b][0] - (world[p][0] if p else 0), world[b][1] - (world[p][1] if p else 0))

    I = Ids()
    ab, style, vm, vm_inst = I(), I(), I(), I()
    vp = {k: I() for k in ("greet", "think", "celebrate", "replay", "pointer")}
    sm, lay_idle, lay_act, lay_look = I(), I(), I(), I()
    bone = {b: I() for b in parent}
    img, mesh, asset, hit, handle, joy = I(), I(), I(), I(), I(), I()
    anim = {k: I() for k in ("idle", "idle_rest", "rest", "greet", "think", "celebrate", "home", "free", "look_x", "look_y")}
    st = {k: I() for k in ("idle", "idle_rest", "rest", "greet", "think", "celebrate", "home", "free")}

    L = ['<Rive version="1" kind="fragment">']
    L.append(f'    <Artboard {attrs(defaultStateMachineId=sm, viewModelId=vm, viewModelInstanceId=vm_inst, styleId=style, width=AW, height=AH, name=K["name"], id=ab)}>')
    L.append(f'        <LayoutComponentStyle name="Artboard Style" id="{style}"/>')
    L.append('        <CustomPropertyGroup name="Provenance">')
    L.append(f'            <CustomPropertyString {attrs(propertyValue=K.get("label", LABEL), name="label")}/>')
    L.append(f'            <CustomPropertyString {attrs(propertyValue=src, name="source")}/>')
    L.append("        </CustomPropertyGroup>")

    def bone_tree(b, depth):
        kids = [c for c, p in parent.items() if p == b]
        x, y = local(b)
        pad = "    " * depth
        open_ = f'{pad}<RootBone {attrs(x=float(x), y=float(y), length=0.0, name=names[b], id=bone[b])}'
        if not kids:
            return [open_ + "/>"]
        out = [open_ + ">"]
        for c in kids:
            out += bone_tree(c, depth + 1)
        out.append(f"{pad}</RootBone>")
        return out

    L += bone_tree("root", 2)
    L.append(f'        <Node {attrs(x=face[0], y=face[1], name="Look handle", id=handle)}/>')
    half_w = max(face[0], AW - face[0])
    half_h = max(face[1], AH - face[1])
    L.append(f'        <Joystick {attrs(posX=face[0], posY=face[1], width=2 * half_w, height=2 * half_h, originX=0.5, originY=0.5, xId=anim["look_x"], yId=anim["look_y"], handleSourceId=handle, name="Look", id=joy)}/>')
    L.append(f'        <Image {attrs(x=AW / 2, y=AH / 2, scaleX=S, scaleY=S, assetId=asset, name=K["name"], id=img)}>')
    L.append(f'            <Mesh {attrs(triangleIndexBytes=tri_bytes(tris), name="Mesh", id=mesh)}>')
    for (vx, vy), w in zip(verts, weights):
        v, ind = pack_weights(w)
        L.append(f'                <MeshVertex {attrs(x=float(vx - W / 2), y=float(vy - H / 2), u=float(vx / W), v=float(vy / H))}>')
        L.append(f'                    <Weight values="{v}" indices="{ind}"/>')
        L.append("                </MeshVertex>")
    L.append(f'                <Skin {attrs(xx=S, yy=S, tx=AW / 2, ty=AH / 2, name="Skin")}>')
    for b in tendons:
        L.append(f'                    <Tendon {attrs(boneId=bone[b], tx=float(world[b][0]), ty=float(world[b][1]), name=names[b])}/>')
    L.append("                </Skin>")
    L.append("            </Mesh>")
    L.append("        </Image>")
    L.append(f'        <Shape {attrs(x=AW / 2, y=AH / 2, name="Hit area", id=hit)}>')
    L.append(f'            <Rectangle {attrs(width=AW, height=AH, originX=0.5, originY=0.5, name="Path")}/>')
    L.append('            <Fill name="Fill"><SolidColor colorValue="00FFFFFF" name="Clear"/></Fill>')
    L.append("        </Shape>")

    # State machine. Idle: a 4 s breath on load, then still. Action: rest, greet, think (held while `think` is true),
    # celebrate. Look: the eyes and head follow the pointer, and ease home when it leaves.
    def state(key, x, y, transitions):
        out = [f'                <AnimationState {attrs(x=float(x), y=float(y), animationId=anim[key] if key in anim else None, reset=True if key == "idle" else None, id=st[key])}>']
        for t in transitions:
            out += ["                    " + s for s in t]
        out.append("                </AnimationState>")
        return out

    def trans(to, cond=None, dur=None, exit_end=False):
        a = attrs(stateToId=st[to], duration=dur, interpolationType="cubic" if dur else None, enableEarlyExit=True if (dur and not exit_end) else None)
        if exit_end:
            a += ' enableExitTime="true" exitTimeIsPercetange="true" exitTime="100"'
        out = [f"<StateTransition {a}>" if (cond or dur) else f"<StateTransition {a}/>"]
        if cond or dur:
            if dur:
                out.append('    <CubicEaseInterpolator x1="0.42" y1="0" x2="0.58" y2="1"/>')
            out += ["    " + s for s in (cond or [])]
            out.append("</StateTransition>")
        return out

    L.append(f'        <StateMachine name="Keeper" id="{sm}">')
    L.append(f'            <StateMachineLayer name="Idle" id="{lay_idle}">')
    L.append('                <AnyState x="160" y="-120"/>')
    L.append('                <ExitState x="480" y="-120"/>')
    L.append(f'                <EntryState x="0" y="0"><StateTransition stateToId="{st["idle"]}"/></EntryState>')
    L += state("idle", 160, 0, [trans("idle_rest", exit_end=True)])
    L += state("idle_rest", 320, 0, [trans("idle", vm_trigger_cond(vm, vp["replay"]))])
    L.append("            </StateMachineLayer>")
    L.append(f'            <StateMachineLayer name="Action" id="{lay_act}">')
    L.append('                <AnyState x="160" y="-120"/>')
    L.append('                <ExitState x="640" y="-120"/>')
    L.append(f'                <EntryState x="0" y="0"><StateTransition stateToId="{st["rest"]}"/></EntryState>')
    L += state("rest", 160, 0, [trans("greet", vm_trigger_cond(vm, vp["greet"]), 150),
                                trans("celebrate", vm_trigger_cond(vm, vp["celebrate"]), 150),
                                trans("think", vm_bool_cond(vm, vp["think"], True), 400)])
    L += state("greet", 320, -60, [trans("rest", None, 250, exit_end=True)])
    L += state("celebrate", 320, 60, [trans("rest", None, 250, exit_end=True)])
    L += state("think", 320, 180, [trans("rest", vm_bool_cond(vm, vp["think"], False), 400),
                                   trans("celebrate", vm_trigger_cond(vm, vp["celebrate"]), 200)])
    L.append("            </StateMachineLayer>")
    L.append(f'            <StateMachineLayer name="Look" id="{lay_look}">')
    L.append('                <AnyState x="160" y="-120"/>')
    L.append('                <ExitState x="480" y="-120"/>')
    L.append(f'                <EntryState x="0" y="0"><StateTransition stateToId="{st["home"]}"/></EntryState>')
    L += state("home", 160, 0, [trans("free", vm_bool_cond(vm, vp["pointer"], True), 300)])
    L += state("free", 320, 0, [trans("home", vm_bool_cond(vm, vp["pointer"], False), 500)])
    L.append("            </StateMachineLayer>")
    L += indent(listener_bool(I(), hit, "enter", vm, vp["pointer"], True, "Pointer in"), 4)
    L += indent(listener_trigger(I(), hit, "enter", vm, vp["greet"], "Greet on arrival"), 4)
    L += indent(listener_bool(I(), hit, "exit", vm, vp["pointer"], False, "Pointer out"), 4)
    L.append(f'            <StateMachineListenerSingle {attrs(targetId=hit, listenerTypeValue="move", name="Look at pointer", id=I())}>')
    L.append(f'                <ListenerAlignTarget {attrs(targetId=handle, preserveOffset=False)}/>')
    L.append("            </StateMachineListenerSingle>")
    L.append("        </StateMachine>")

    # Timelines. Keys on x/y are the bone's local position, so each adds its motion to the rest offset.
    def lx(b, d=0.0):
        return local(b)[0] + d

    def ly(b, d=0.0):
        return local(b)[1] + d

    breath = [(0, 0.0), (60, 1.0), (120, 0.0), (180, 1.0), (240, 0.0)]
    L += animation(anim["idle"], "Idle", 240, {
        bone["chest"]: [("scaleY", [(f, 1 + 0.012 * b) for f, b in breath])],
        bone["head_bob"]: [("y", [(f, ly("head_bob", -1.0 * b)) for f, b in breath])],
    })
    L += animation(anim["idle_rest"], "Idle rest", 1, {
        bone["chest"]: [("scaleY", [(0, 1.0)])],
        bone["head_bob"]: [("y", [(0, ly("head_bob"))])],
    })
    P = K["prop"]
    pmove = P["move"]
    prest = 0.0 if pmove == "rotation" else ly("prop")

    def pkeys(keys):
        return [(f, prest + v) for f, v in keys]

    rest = {
        bone["root"]: [("y", [(0, ly("root"))])],
        bone["spine"]: [("rotation", [(0, 0.0)]), ("y", [(0, ly("spine"))])],
        bone["head"]: [("rotation", [(0, 0.0)]), ("x", [(0, lx("head"))]), ("y", [(0, ly("head"))])],
        bone["eye_l_t"]: [("x", [(0, lx("eye_l_t"))]), ("y", [(0, ly("eye_l_t"))])],
        bone["eye_r_t"]: [("x", [(0, lx("eye_r_t"))]), ("y", [(0, ly("eye_r_t"))])],
        bone["prop"]: [(pmove, [(0, prest)])],
    }
    L += animation(anim["rest"], "Rest", 1, rest)
    greet = {
        bone["head"]: [("rotation", [(0, 0.0), (22, 0.06), (50, 0.06), (80, 0.0)]),
                       ("y", [(0, ly("head")), (22, ly("head", 2.5)), (50, ly("head")), (96, ly("head"))])],
        bone["spine"]: [("rotation", [(0, 0.0), (30, -0.012), (80, 0.0)])],
        bone["prop"]: [(pmove, pkeys(P["greet"]))],
    }
    L += animation(anim["greet"], "Greet", 96, greet)
    def look_up(b):
        return [("x", [(0, lx(b, -1.0)), (120, lx(b, -1.0))]), ("y", [(0, ly(b, -1.0)), (120, ly(b, -1.0))])]

    think = {
        bone["head"]: [("rotation", [(0, -0.05), (60, -0.065), (120, -0.05)]), ("x", [(0, lx("head", -1.5)), (120, lx("head", -1.5))])],
        bone["eye_l_t"]: look_up("eye_l_t"), bone["eye_r_t"]: look_up("eye_r_t"),
        bone["spine"]: [("rotation", [(0, 0.008), (60, 0.012), (120, 0.008)])],
        bone["prop"]: [(pmove, [(0, prest + P["think"]), (120, prest + P["think"])])],
    }
    L += animation(anim["think"], "Think", 120, think, loop="loop")
    celebrate = {
        bone["spine"]: [("y", [(f, ly("spine", v)) for f, v in [(0, 0), (15, -3), (30, 0), (45, -3), (60, 0), (75, -2), (90, 0)]])],
        bone["head"]: [("rotation", [(0, 0.0), (15, -0.05), (45, 0.05), (90, 0.0)])],
        bone["prop"]: [(pmove, pkeys(P["celebrate"]))],
    }
    if K.get("hop"):
        celebrate[bone["root"]] = [("y", [(f, ly("root", v)) for f, v in K["hop"]])]
    L += animation(anim["celebrate"], "Celebrate", 120, celebrate)
    L += animation(anim["home"], "Look home", 1, {handle: [("x", [(0, face[0])]), ("y", [(0, face[1])])]})
    L += animation(anim["free"], "Look free", 1, {})
    lk = K["look"]
    L += animation(anim["look_x"], "Look X", 60, {
        bone["eye_l"]: [("x", [(0, -lk["ax"]), (30, 0.0), (60, lk["ax"])])],
        bone["eye_r"]: [("x", [(0, -lk["ax"]), (30, 0.0), (60, lk["ax"])])],
        bone["look"]: [("x", [(0, -lk["hx"]), (30, 0.0), (60, lk["hx"])]), ("rotation", [(0, -lk["hr"]), (30, 0.0), (60, lk["hr"])])],
    }, interp="linear")
    L += animation(anim["look_y"], "Look Y", 60, {
        bone["eye_l"]: [("y", [(0, -lk["ay"]), (30, 0.0), (60, lk["ay"])])],
        bone["eye_r"]: [("y", [(0, -lk["ay"]), (30, 0.0), (60, lk["ay"])])],
        bone["look"]: [("y", [(0, -lk["hy"]), (30, 0.0), (60, lk["hy"])])],
    }, interp="linear")
    L.append("    </Artboard>")
    L.append(f'    <ImageAsset {attrs(file="figure.webp", name="figure", id=asset)}/>')
    L.append(f'    <ViewModel {attrs(defaultInstanceId=vm_inst, name="Keeper", id=vm)}>')
    for k in ("greet", "celebrate", "replay"):
        L.append(f'        <ViewModelPropertyTrigger name="{k}" id="{vp[k]}"/>')
    for k in ("think", "pointer"):
        L.append(f'        <ViewModelPropertyBoolean name="{k}" id="{vp[k]}"/>')
    L.append(f'        <ViewModelInstance exports="true" name="Default" id="{vm_inst}">')
    for k in ("greet", "celebrate", "replay"):
        L.append(f'            <ViewModelInstanceTrigger viewModelPropertyId="{vp[k]}"/>')
    for k in ("think", "pointer"):
        L.append(f'            <ViewModelInstanceBoolean propertyValue="false" viewModelPropertyId="{vp[k]}"/>')
    L.append("        </ViewModelInstance>")
    L.append("    </ViewModel>")
    L.append("</Rive>")
    files["scene.rml"] = ("\n".join(L) + "\n").encode()
    files["rive.yaml"] = f"name: keeper-{kid}\n".encode()
    return f"keeper-{kid}", files


# ---------------------------------------------------------------- the Golden hero (B3)

# Depth layers of dist/places/golden.jpg (1440 x 720, decision 101), traced in source px on 2026-12-07. The sky is
# keyed by color; the town is everything under `town_top`; `near` is the rock, the front building and the walkway.
# Far is what is left. Shifts are artboard px at the joystick's edge: the nearer the layer, the more it moves.
HERO = {
    "src": "dist/places/golden.jpg",
    "town_top": [(0, 372), (110, 372), (125, 400), (150, 368), (190, 333), (240, 316), (300, 316), (345, 336),
                 (372, 352), (410, 352), (445, 368), (462, 395), (470, 410), (530, 412), (535, 445), (560, 456),
                 (600, 474), (680, 458), (722, 440), (760, 430), (818, 398), (850, 366), (905, 370), (930, 388),
                 (960, 386), (1000, 344), (1040, 300), (1100, 288), (1150, 298), (1180, 318), (1200, 300),
                 (1260, 298), (1440, 312)],
    "near": [[(492, 720), (531, 650), (580, 590), (630, 530), (645, 521), (662, 529), (690, 534), (722, 540),
              (738, 562), (732, 620), (716, 680), (722, 720)],
             [(1093, 720), (1093, 560), (1110, 528), (1150, 515), (1200, 506), (1440, 504), (1440, 720)],
             [(900, 720), (905, 640), (960, 610), (1030, 600), (1093, 600), (1093, 720)]],
    "shift": {"sky": (2.0, 1.0), "far": (4.0, 2.0), "town": (9.0, 4.0), "near": (16.0, 7.0)},
    "drift": {"sky": 0.5, "far": 1.5, "town": 3.0, "near": 5.5},
    "pad": 24,
}


def source_provenance(path):
    """The AI system and licence a shipped still names in its own XMP, so a cut of it carries the same label."""
    import re
    with Image.open(path) as im:
        x = im.info.get("xmp") or b""
    x = x.decode("utf-8", "replace") if isinstance(x, bytes) else x

    def get(key):
        m = re.search(key + r'="([^"]*)"', x) or re.search(key + r">([^<]*)<", x)
        return m.group(1) if m else None

    return get("Iptc4xmpExt:AISystemUsed"), get("csart:ModelLicense")


def fill_under(rgb, keep):
    """Paint the pixels outside `keep` from their nearest kept pixel, then soften, so a layer has plain filler
    behind what covers it. Only a band as wide as the parallax ever shows."""
    from scipy import ndimage as ndi
    idx = ndi.distance_transform_edt(~keep, return_distances=False, return_indices=True)
    out = rgb[idx[0], idx[1]].astype(float)
    soft = np.stack([ndi.gaussian_filter(out[..., c], 4.0) for c in range(3)], -1)
    return np.where(keep[..., None], rgb.astype(float), soft)


def polygon_mask(shape, pts):
    from PIL import ImageDraw
    m = Image.new("L", (shape[1], shape[0]), 0)
    ImageDraw.Draw(m).polygon([tuple(p) for p in pts], fill=255)
    return np.array(m) > 127


def hero():
    from scipy import ndimage as ndi
    H_ = HERO
    src = H_["src"]
    path = os.path.join(ROOT, src)
    system, licence = source_provenance(path)
    rgb = np.array(Image.open(path).convert("RGB"))
    h, w, _ = rgb.shape
    a = rgb.astype(float)
    # Sky: bright, low-chroma pixels joined to the top edge, holes filled, edge eased.
    skyish = (a.min(2) > 165) & (a.max(2) - a.min(2) < 95)
    lab, _ = ndi.label(skyish)
    top = np.unique(lab[0])
    sky = np.isin(lab, top[top > 0])
    sky = ndi.binary_fill_holes(ndi.binary_closing(sky, iterations=3))
    sky = ndi.binary_opening(sky, iterations=2)
    town_poly = H_["town_top"] + [(w, h), (0, h)]
    near = np.zeros((h, w), bool)
    for poly in H_["near"]:
        near |= polygon_mask((h, w), poly)
    town = polygon_mask((h, w), town_poly) & ~near & ~sky
    far = ~sky & ~town & ~near

    def feather(m):
        return np.clip(ndi.gaussian_filter(m.astype(float), 1.5), 0, 1)

    a_near, a_town_up, a_far_up = feather(near), feather(town | near), feather(far | town | near)
    layers = {
        # Each layer is opaque under the layers in front of it, with filler where they fully cover it, and the
        # true pixels where they are soft, so the rest frame composites back to the shipped still exactly.
        "sky": (fill_under(rgb, a_far_up < 0.999), np.ones((h, w))),
        "far": (fill_under(rgb, a_town_up < 0.999), a_far_up),
        "town": (fill_under(rgb, a_near < 0.999), a_town_up),
        "near": (a, a_near),
    }
    pad = H_["pad"]
    label = (f"AI-made: {system or 'AI'} art, cut into depth layers and animated in Rive "
             "(Colorado Startups brand, decision 117)")
    files = {}
    for name, (col, al) in layers.items():
        rgba = np.dstack([col, al * 255.0]).round().clip(0, 255).astype(np.uint8)
        rgba = np.pad(rgba, ((pad, pad), (pad, pad), (0, 0)), mode="reflect")
        rgba[rgba[..., 3] == 0] = 0
        files[f"{name}.webp"] = webp_bytes(Image.fromarray(rgba, "RGBA"), f"{src} (Golden, decision 101), {name} layer",
                                           quality=86, system=system, licence=licence)

    I = Ids()
    ab, style, vm, vm_inst = I(), I(), I(), I()
    vp = {k: I() for k in ("paused", "replay", "pointer")}
    sm, lay_drift, lay_look = I(), I(), I()
    order = ["near", "town", "far", "sky"]          # first draws on top
    node = {k: I() for k in order}
    look = {k: I() for k in order}
    img = {k: I() for k in order}
    asset = {k: I() for k in order}
    hit, handle, joy = I(), I(), I()
    anim = {k: I() for k in ("drift", "still", "home", "free", "look_x", "look_y")}
    st = {k: I() for k in ("drift", "still", "home", "free")}
    cx, cy = w / 2, h / 2

    L = ['<Rive version="1" kind="fragment">']
    L.append(f'    <Artboard {attrs(defaultStateMachineId=sm, viewModelId=vm, viewModelInstanceId=vm_inst, styleId=style, width=w, height=h, name="Golden", id=ab)}>')
    L.append(f'        <LayoutComponentStyle name="Artboard Style" id="{style}"/>')
    L.append('        <CustomPropertyGroup name="Provenance">')
    L.append(f'            <CustomPropertyString {attrs(propertyValue=label, name="label")}/>')
    L.append(f'            <CustomPropertyString {attrs(propertyValue=src, name="source")}/>')
    L.append("        </CustomPropertyGroup>")
    L.append(f'        <Node {attrs(x=cx, y=cy, name="Look handle", id=handle)}/>')
    L.append(f'        <Joystick {attrs(posX=cx, posY=cy, width=w, height=h, originX=0.5, originY=0.5, xId=anim["look_x"], yId=anim["look_y"], handleSourceId=handle, name="Parallax", id=joy)}/>')
    for k in order:
        L.append(f'        <Node {attrs(x=cx, y=cy, name=k.capitalize(), id=node[k])}>')
        L.append(f'            <Node {attrs(name=k.capitalize() + " look", id=look[k])}>')
        L.append(f'                <Image {attrs(assetId=asset[k], name=k.capitalize() + " layer", id=img[k])}/>')
        L.append("            </Node>")
        L.append("        </Node>")
    L.append(f'        <Shape {attrs(x=cx, y=cy, name="Hit area", id=hit)}>')
    L.append(f'            <Rectangle {attrs(width=w, height=h, originX=0.5, originY=0.5, name="Path")}/>')
    L.append('            <Fill name="Fill"><SolidColor colorValue="00FFFFFF" name="Clear"/></Fill>')
    L.append("        </Shape>")

    def tr(to, conds=(), dur=None, name=None, exit_end=False):
        a = attrs(stateToId=st[to], duration=dur, interpolationType="cubic" if dur else None, enableEarlyExit=True if dur else None)
        if exit_end:
            a += ' enableExitTime="true" exitTimeIsPercetange="true" exitTime="100"'
        out = [f"<StateTransition {a}>"]
        if dur:
            out.append('    <CubicEaseInterpolator x1="0.42" y1="0" x2="0.58" y2="1"/>')
        for c in conds:
            out += ["    " + s for s in c]
        out.append("</StateTransition>")
        return out

    def state(key, x, y, transitions):
        out = [f'                <AnimationState {attrs(x=float(x), y=float(y), animationId=anim[key], reset=True if key == "drift" else None, id=st[key])}>']
        for t in transitions:
            out += ["                    " + s for s in t]
        out.append("                </AnimationState>")
        return out

    # Drift: a 4 s breath of depth on load, then the frame holds. `paused` stops everything; `replay` plays it again.
    L.append(f'        <StateMachine name="Hero" id="{sm}">')
    L.append(f'            <StateMachineLayer name="Drift" id="{lay_drift}">')
    L.append('                <AnyState x="160" y="-120"/>')
    L.append('                <ExitState x="480" y="-120"/>')
    L.append(f'                <EntryState x="0" y="0"><StateTransition stateToId="{st["drift"]}"/></EntryState>')
    L += state("drift", 160, 0, [tr("still", [vm_bool_cond(vm, vp["paused"], True)], 300), tr("still", exit_end=True)])
    L += state("still", 320, 0, [tr("drift", [vm_trigger_cond(vm, vp["replay"]), vm_bool_cond(vm, vp["paused"], False)])])
    L.append("            </StateMachineLayer>")
    L.append(f'            <StateMachineLayer name="Parallax" id="{lay_look}">')
    L.append('                <AnyState x="160" y="-120"/>')
    L.append('                <ExitState x="480" y="-120"/>')
    L.append(f'                <EntryState x="0" y="0"><StateTransition stateToId="{st["home"]}"/></EntryState>')
    # A long blend in: while it runs, each pointer write is mixed toward the centre, so the layers ease in, not pop.
    L += state("home", 160, 0, [tr("free", [vm_bool_cond(vm, vp["pointer"], True), vm_bool_cond(vm, vp["paused"], False)], 600)])
    L += state("free", 320, 0, [tr("home", [vm_bool_cond(vm, vp["pointer"], False)], 700),
                                tr("home", [vm_bool_cond(vm, vp["paused"], True)], 300)])
    L.append("            </StateMachineLayer>")
    L += indent(listener_bool(I(), hit, "enter", vm, vp["pointer"], True, "Pointer in"), 4)
    L += indent(listener_bool(I(), hit, "exit", vm, vp["pointer"], False, "Pointer out"), 4)
    L.append(f'            <StateMachineListenerSingle {attrs(targetId=hit, listenerTypeValue="move", name="Follow pointer", id=I())}>')
    L.append(f'                <ListenerAlignTarget {attrs(targetId=handle, preserveOffset=False)}/>')
    L.append("            </StateMachineListenerSingle>")
    L.append("        </StateMachine>")

    sway = [(0, 0.0), (120, -1.0), (240, 0.0)]
    L += animation(anim["drift"], "Drift", 240, {node[k]: [("x", [(f, cx + H_["drift"][k] * s) for f, s in sway])] for k in order})
    L += animation(anim["still"], "Still", 1, {node[k]: [("x", [(0, cx)])] for k in order})
    L += animation(anim["home"], "Pointer home", 1, {handle: [("x", [(0, cx)]), ("y", [(0, cy)])]})
    L += animation(anim["free"], "Pointer free", 1, {})
    # The camera leans toward the pointer: every layer slides the other way, the near ones furthest.
    L += animation(anim["look_x"], "Look X", 60, {look[k]: [("x", [(0, H_["shift"][k][0]), (30, 0.0), (60, -H_["shift"][k][0])])] for k in order}, interp="linear")
    L += animation(anim["look_y"], "Look Y", 60, {look[k]: [("y", [(0, H_["shift"][k][1]), (30, 0.0), (60, -H_["shift"][k][1])])] for k in order}, interp="linear")
    L.append("    </Artboard>")
    for k in order:
        L.append(f'    <ImageAsset {attrs(file=f"{k}.webp", name=k, id=asset[k])}/>')
    L.append(f'    <ViewModel {attrs(defaultInstanceId=vm_inst, name="Hero", id=vm)}>')
    L.append(f'        <ViewModelPropertyBoolean name="paused" id="{vp["paused"]}"/>')
    L.append(f'        <ViewModelPropertyTrigger name="replay" id="{vp["replay"]}"/>')
    L.append(f'        <ViewModelPropertyBoolean name="pointer" id="{vp["pointer"]}"/>')
    L.append(f'        <ViewModelInstance exports="true" name="Default" id="{vm_inst}">')
    L.append(f'            <ViewModelInstanceBoolean propertyValue="false" viewModelPropertyId="{vp["paused"]}"/>')
    L.append(f'            <ViewModelInstanceTrigger viewModelPropertyId="{vp["replay"]}"/>')
    L.append(f'            <ViewModelInstanceBoolean propertyValue="false" viewModelPropertyId="{vp["pointer"]}"/>')
    L.append("        </ViewModelInstance>")
    L.append("    </ViewModel>")
    L.append("</Rive>")
    files["scene.rml"] = ("\n".join(L) + "\n").encode()
    files["rive.yaml"] = b"name: hero-golden\n"
    return "hero-golden", files


# ---------------------------------------------------------------- main

BUILDERS = {f"crest-{c}": (lambda c=c: crest(c)) for c in CRESTS}
BUILDERS.update({f"keeper-{k}": (lambda k=k: keeper(k)) for k in KEEPERS})
BUILDERS["hero-golden"] = hero


def write(name, files, check):
    d = os.path.join(HERE, name)
    stale = []
    for fn, data in files.items():
        p = os.path.join(d, fn)
        old = open(p, "rb").read() if os.path.exists(p) else None
        if old != data:
            stale.append(fn)
            if not check:
                os.makedirs(d, exist_ok=True)
                with open(p, "wb") as fh:
                    fh.write(data)
    return stale


def main(argv):
    check = "--check" in argv
    names = [a for a in argv if not a.startswith("--")] or list(BUILDERS)
    bad = 0
    for n in names:
        if n not in BUILDERS:
            print(f"unknown scene {n}; known: {', '.join(BUILDERS)}")
            return 2
        name, files = BUILDERS[n]()
        stale = write(name, files, check)
        if stale:
            bad = 1
        print(f"{name}: {'stale ' + ', '.join(stale) if (check and stale) else 'written ' + ', '.join(stale) if stale else 'up to date'}")
    return bad if check else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
