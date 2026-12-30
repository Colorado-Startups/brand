#!/usr/bin/env python3
"""Build dist/brand.json, dist/tokens.css, dist/tokens.json and the exports (decision 9: data is the source of truth).

  python3 tools/build_guide_data.py           write the three files
  python3 tools/build_guide_data.py --check   exit 0 if all fresh, 1 if any is stale or a token rule fails,
                                              3 if PyYAML is missing (could not check)
  python3 tools/build_guide_data.py --self-test   the token gates on today's sources and on altered copies

brand.json is the one file the guide in guide/public/ renders. It reads data/, templates/kit.yaml, tokens/type.yaml,
research/color/state.yaml, TRADEMARKS.md and the files in dist/. It never reads data/words.yaml's franchise lists,
because the franchise gate scans dist/ and the built site. Its downloads list every file in dist/ but itself, one per line.

The tokens come from tokens/brand_tokens.yaml, tokens/type.yaml and the State primaries in research/color/state.yaml.
tokens.css is :root custom properties (color-scheme: only light) and one [data-region] block per region; there is no
dark theme (decision 69). tokens.json is the same set in the Design Tokens format (DTCG 2025.10). The build fails if a
recorded OKLCH value, contrast ratio or color-vision distance is not the computed one; if a role pair is under its min;
if any ink or mark in the contrast matrix is under 4.5 or 3 on a ground (plan section 6); or if two neighbor regions'
map marks come closer than the separation minimum in normal vision, protan, deutan, tritan or grayscale. Neighbors are
data/world.yaml's (decision 109). Its color math is tools/check_ink.py's, so the lint and the builder measure alike.

The floors are fixed here (FLOORS, SEPARATION_FLOOR, ROLE_FLOOR; issue #100): each gate takes the stricter of its
floor and the YAML value, and the matrix must measure white, every mist, surface, surface-2 and stone. So a lowered
minimum or a dropped ground in the YAML cannot weaken a gate.

It also builds the code theme, chart theme and map style (decision 94) through tools/build_themes.py, from
tokens/code_theme.yaml, tokens/chart_theme.yaml and data/map-style.yaml, with that file's gates.

tools/build_exports.py turns the checked model into the exports (decision 95): dist/tokens.tailwind.css (Tailwind v4),
dist/tailwind.preset.js (Tailwind v3), dist/figma/ (one DTCG file per Figma mode) and dist/quality-tokens.css (Git
Crafter's Quality page). They are written, checked and hashed here with the rest.

Needs PyYAML; the other tools are stdlib only, so whoever changes a source reruns this in the same PR, as with the
art (decision 21).
"""
import hashlib
import json
import math
import os
import re
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DIST = os.path.join(ROOT, "dist")
REPO = "https://github.com/Colorado-Startups/brand"
DOWNLOAD_TYPES = (".jpg", ".png", ".ico", ".svg", ".css", ".js", ".json", ".html", ".webm", ".mp4", ".glb", ".riv", ".zip")
EXT = "org.coloradostartups.brand"  # reverse-domain key for $extensions in tokens.json
HEX = re.compile(r"#[0-9A-F]{6}")


def load(rel):
    import yaml
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return yaml.safe_load(f)


def url_of(source):
    """The first URL in a source entry, a list of them, or None."""
    for s in source if isinstance(source, list) else [source]:
        if isinstance(s, dict) and s.get("url"):
            return s["url"]
    return None


def bullets(rel, heading):
    """The plain-text bullets under one '## heading' of a Markdown file, links reduced to their text."""
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        text = f.read()
    m = re.search(r"^## " + re.escape(heading) + r"\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m:
        raise SystemExit(f"build_guide_data: no '## {heading}' in {rel}")
    return [re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", line[2:].strip()) for line in m.group(1).splitlines() if line.startswith("- ")]


def downloads(blobs):
    """Every file in dist/ of a download type except brand.json, with its size and sha256. blobs maps a dist/ path to the
    bytes about to be written, so the hashes are those of the new files, not the old ones on disk."""
    found = dict(blobs)
    for folder, _, names in os.walk(DIST):
        for name in names:
            rel = os.path.relpath(os.path.join(folder, name), DIST).replace(os.sep, "/")
            if rel != "brand.json" and rel not in found and name.endswith(DOWNLOAD_TYPES):
                with open(os.path.join(folder, name), "rb") as f:
                    found[rel] = f.read()
    return [{"file": rel, "bytes": len(blob), "sha256": hashlib.sha256(blob).hexdigest()}
            for rel, blob in sorted(found.items()) if rel != "brand.json" and rel.endswith(DOWNLOAD_TYPES)]


def check_ascent_badges(v, w):
    """Ensure L0-L5 ascent SVG crest badges match voice.yaml tiers and mirror logo/ascent/ byte-for-byte."""
    tiers = [(t["id"], t["name"]) for t in v["site_words"]["founder_levels"]["tiers"]]
    items = w["ascent_badges"]["items"]
    got = [(item["id"], item["name"]) for item in items]
    if got != tiers:
        raise SystemExit(f"build_guide_data: ascent_badges tiers {got} do not match data/voice.yaml {tiers}")
    expected_src = {os.path.basename(item["source_file"]) for item in items}
    expected_dst = {os.path.basename(item["file"]) for item in items}
    actual_src = {f for f in os.listdir(os.path.join(ROOT, "logo", "ascent")) if f.endswith(".svg")}
    actual_dst = {f for f in os.listdir(os.path.join(DIST, "crests", "ascent")) if f.endswith(".svg")}
    if actual_src != expected_src or actual_dst != expected_dst:
        raise SystemExit(
            f"build_guide_data: ascent badge files drift from data/world.yaml "
            f"(src={sorted(actual_src ^ expected_src)}, dst={sorted(actual_dst ^ expected_dst)})"
        )
    for item in items:
        src_path = os.path.join(ROOT, item["source_file"])
        dst_path = os.path.join(DIST, item["file"])
        if not os.path.isfile(src_path):
            raise SystemExit(f"build_guide_data: missing ascent badge source {item['source_file']}")
        if not os.path.isfile(dst_path):
            raise SystemExit(f"build_guide_data: missing ascent badge dist/{item['file']}")
        with open(src_path, "rb") as sf, open(dst_path, "rb") as df:
            if sf.read() != df.read():
                raise SystemExit(f"build_guide_data: dist/{item['file']} differs from {item['source_file']}")


def build(blobs):
    s, v, a, w = (load(f"data/{n}.yaml") for n in ("strategy", "voice", "architecture", "world"))
    check_ascent_badges(v, w)
    state, typ = load("research/color/state.yaml"), load("tokens/type.yaml")
    layers = []
    for key in s["pyramid"]["order"]:
        node = s[key]
        if key == "values":
            layers.append({"id": key, "label": "Values", "statement": ", ".join(x["name"] for x in node),
                           "items": [{"name": x["name"], "means": x["means"], "proof": x["proof_behavior"]} for x in node]})
        else:
            layers.append({"id": key, "label": key.capitalize(), "statement": node["statement"],
                           "proof": [p["text"] for p in node.get("proof", [])][:2]})
    land = s["landscape"]
    return {
        "name": "Colorado Startups",
        "repo": REPO,
        "pyramid": layers,
        "audiences": {
            "rings": [{"ring": r["ring"], "label": r["label"], "segments": [x["label"] for x in r["segments"]]} for r in s["audiences"]["rings"]],
            "personas": [{"label": p["label"], "ring": p["ring"], "need": p["need"], "door": p["door"],
                          "channel": p["best_channel"]["name"], "proof": p["proof_point"]["text"]} for p in s["personas"]],
        },
        "positioning": {
            "statement": s["positioning"]["statement"],
            "descriptor": s["positioning"]["descriptor"],
            "axes": {k: {"label": x["label"], "low": x["low"], "high": x["high"]} for k, x in land["axes"].items()},
            "organizations": [{"name": o["name"], "self": bool(o.get("self")), "kind": o["kind"], "x": o["x"], "y": o["y"],
                               "why": f'{o["x_why"]} {o["y_why"]}', "url": url_of(o.get("source"))} for o in land["organizations"]],
        },
        "voice": {
            "traits": [{"id": t["id"], "name": t["name"], "means": t["means"]} for t in v["traits"]],
            "channels": [{k: c[k] for k in ("label", "register", "warm", "direct", "specific", "bright", "note")} for c in v["tone"]["channels"]],
            "pairs": [{"do": p["do"], "dont": p["dont"], "trait": p["trait"]} for p in v["do_dont"]["pairs"]],
            "greeting": v["greeting"]["text"],
            "closing": v["closing"]["text"],
        },
        "words": {
            "boilerplates": [{"id": b["id"], "text": b["text"]} for b in v["boilerplates"]["items"]],
            "style": [x["rule"] for x in load("data/words.yaml")["style"]],
            "glossary": [{"term": g["term"], "means": g["means"]} for g in v["glossary"]["terms"]],
        },
        "color": {"source": {k: (state["source"][0] if isinstance(state["source"], list) else state["source"])[k] for k in ("title", "url", "read")},
                  "primary": [{k: c[k] for k in ("name", "hex", "pms", "rgb", "cmyk")} for c in state["primary"]],
                  "never": state["never"]},
        "open_state": s["open_state"],
        "type": [{"role": role, **{k: typ[role][k] for k in ("family", "use", "licence")}} for role in ("display", "body", "text", "mono") if role in typ],
        "places": w["place_art"],
        "regions_art": w["region_art"],
        "ascent_badges": w["ascent_badges"],
        "characters": w["characters"],
        "team_scenes": load("data/team-scenes.yaml")["scenes"],
        "karma_tiers": load("data/karma-tiers.yaml")["tiers"],
        "keepers": [{k: x[k] for k in ("id", "name", "kind", "title", "role", "disclosure")} for x in w["keepers"]["list"]],
        "architecture": {
            "nodes": [{"id": n["id"], "name": n["name"], "plain": n["plain_label"], "parent": n["parent"]} for n in a["nodes"]],
            "registers": {k: {x: a["registers"][k][x] for x in ("plain_label", "holds", "serves")} for k in ("core", "community")},
            "region": a["lockups"]["region"]["example"],
            "endorsement": a["lockups"]["endorsement"]["line"],
        },
        "use": {"fine": bullets("TRADEMARKS.md", "Fine without asking"), "ask": bullets("TRADEMARKS.md", "One ask, never enforced"),
                "contact": "https://coloradostartups.org/contact/"},
        "templates": load("templates/kit.yaml")["templates"],
        "editable_templates": load("templates/kit.yaml").get("editable", []),
        "downloads": downloads(blobs),
    }


# ---- Tokens: tokens/brand_tokens.yaml, tokens/type.yaml and the State primaries -> dist/tokens.css and tokens.json ----

GROUPS = (("space", "s"), ("radius", "r"), ("line", "line"), ("size", "size"), ("shadow", "sh"))  # after color, before type
STEPS = ("mist", "glow", "mark", "ink")
ROLE_KEYS = {"value", "why", "deprecated"}  # a night value is refused: light only (decision 69)
REGION_VARS = ("region-fill", "region-ink", "region-ground", "on-region-fill")  # each is --cs-<name> in CSS
# Color-vision simulation: Machado, Oliveira and Fernandes 2009, full severity, rows applied to linear sRGB.
MACHADO = {
    "protan": ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216), (-0.003882, -0.048116, 1.051998)),
    "deutan": ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413), (-0.011820, 0.042940, 0.968881)),
    "tritan": ((1.255528, -0.076749, -0.178779), (-0.078411, 0.930809, 0.147602), (0.004733, 0.691367, 0.303900)),
}
VISIONS = ("normal", "protan", "deutan", "tritan", "grayscale")
# The floors (issue #100). They live here, not in the file they govern, so a lowered minimum or a dropped ground in
# tokens/brand_tokens.yaml cannot weaken a gate. Each gate takes the stricter of its floor and the YAML value.
FLOORS = {"ink": 4.5, "mark": 3, "navy-on-glow": 4.5, "navy-on-mist": 13.6, "mist-lightness": 0.95}  # plan section 6
SEPARATION_FLOOR = 0.110  # the map marks' distance, the repo's own bar (data/world.yaml until decision 84)
ROLE_FLOOR = {"text": 4.5, "ui": 3}  # WCAG 2.2: 1.4.3 text; 1.4.11 UI parts and 1.4.3 large text
UI_ROLES = {"border", "focus", "focus-on-night", "fire"}  # never body text: UI boundaries, focus rings, large text
PANELS = ("light", "surface", "surface-2", "stone")  # the matrix grounds besides the mists; each mist is required too
_TOOLS = {}


def tool(name):
    """A sibling file in tools/, loaded by path once, because python3 -I leaves this folder off sys.path."""
    if name not in _TOOLS:
        import importlib.util
        spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "tools", f"{name}.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _TOOLS[name] = mod
    return _TOOLS[name]


def ink_tool():
    """tools/check_ink.py, the one home of the navy floor's color math (OKLCH, linear sRGB)."""
    return tool("check_ink")


def export_helpers(doc):
    """What tools/build_exports.py borrows from here, so the exports measure as the token gates do."""
    import types
    return types.SimpleNamespace(dtcg_color=dtcg_color, contrast_ratio=contrast_ratio, rgb_of=rgb_of, ink=ink_tool(),
                                 floors=minimums(doc), separation=separation_min(doc), visions=VISIONS,
                                 distance=lambda a, b, vision: math.dist(seen_as(a, vision), seen_as(b, vision)))


def theme_tool():
    """tools/build_themes.py: the code theme, chart theme and map style (decision 94)."""
    return tool("build_themes")


def theme_api():
    """What tools/build_themes.py uses from this file: the loader and the color math, so both measure alike."""
    import types
    return types.SimpleNamespace(ROOT=ROOT, load=load, ink_tool=ink_tool, rgb_of=rgb_of, contrast_ratio=contrast_ratio,
                                 seen_as=seen_as, VISIONS=VISIONS, SEPARATION_FLOOR=SEPARATION_FLOOR)


def luminance(hx):
    """WCAG 2.2 relative luminance of #RRGGBB."""
    out = 0.0
    for weight, i in ((0.2126, 1), (0.7152, 3), (0.0722, 5)):
        v = int(hx[i:i + 2], 16) / 255
        out += weight * (v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4)
    return out


def contrast_ratio(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def rgb_of(hx):
    return tuple(int(hx[i:i + 2], 16) for i in (1, 3, 5))


def seen_as(hx, vision):
    """OKLab (L, a, b) of #RRGGBB as a reader with this vision sees it, clipped to the sRGB gamut."""
    ink = ink_tool()
    lin = [ink._lin(v / 255) for v in rgb_of(hx)]
    if vision == "grayscale":
        lin = [0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]] * 3
    elif vision != "normal":
        lin = [sum(k * v for k, v in zip(row, lin)) for row in MACHADO[vision]]
    enc = [12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055 for v in (min(max(x, 0.0), 1.0) for x in lin)]
    L, C, H = ink.oklch(tuple(255 * v for v in enc))
    return L, C * math.cos(math.radians(H)), C * math.sin(math.radians(H))


def color_value(value, primaries, where, steps=None):
    """A spectrum step ('bluebird.ink', 'navy'), '@Blue' for the State primary of that name, or #RRGGBB."""
    if steps and value in steps:
        return steps[value]
    if value.startswith("@"):
        if value[1:] not in primaries:
            raise SystemExit(f"build_guide_data: {where}: no State primary named '{value[1:]}' in research/color/state.yaml")
        return primaries[value[1:]]
    if not HEX.fullmatch(value):
        raise SystemExit(f"build_guide_data: {where}: '{value}' is not a spectrum step, @Name or #RRGGBB in capitals")
    return value


def spectrum(doc, primaries):
    """Every step as {name: #RRGGBB}, each recorded OKLCH value checked against its color."""
    sp, steps = doc["spectrum"], {}
    entries = [(f"{hue}.{s}", h[s]) for hue, h in sp["hues"].items() for s in STEPS] + [(k, sp[k]) for k in ("light", "navy")]
    for name, e in entries:
        hx = color_value(e["hex"], primaries, f"spectrum.{name}")
        L, C, H = ink_tool().oklch(rgb_of(hx))
        got = [f"{L:.3f}", f"{C:.3f}", None if f"{C:.3f}" == "0.000" else f"{H:.1f}"]
        rec = e["oklch"]
        want = [f"{rec[0]:.3f}", f"{rec[1]:.3f}", None if rec[2] is None else f"{rec[2]:.1f}"]
        if got != want:
            raise SystemExit(f"build_guide_data: spectrum.{name} {hx}: recorded oklch {rec}, computed {got}")
        steps[name] = hx
    return steps


def role_min(row):
    """A role pair's minimum: the stricter of its YAML min and its floor (4.5 for text, 3 for UI_ROLES)."""
    return max(row.get("min", 0), ROLE_FLOOR["ui" if row["fg"] in UI_ROLES else "text"])


def minimums(doc):
    """The matrix minimums in force: each the stricter of FLOORS and tokens/brand_tokens.yaml matrix.min."""
    yaml_min = doc["matrix"].get("min") or {}
    return {k: max(floor, yaml_min.get(k, 0)) for k, floor in FLOORS.items()}


def separation_min(doc):
    return max(SEPARATION_FLOOR, doc["separation_check"].get("minimum", 0))


def check_contrast(rows, colors):
    """Every recorded role ratio must be the computed ratio to two places, and must meet role_min."""
    for r in rows:
        for end in ("fg", "bg"):
            if r[end] not in colors:
                raise SystemExit(f"build_guide_data: contrast: '{r[end]}' is not a color role")
        got = contrast_ratio(colors[r["fg"]], colors[r["bg"]])
        if f"{got:.2f}" != f"{r['ratio']:.2f}":
            raise SystemExit(f"build_guide_data: contrast {r['fg']} on {r['bg']}: recorded {r['ratio']}, computed {got:.2f}")
        if got < role_min(r):
            raise SystemExit(f"build_guide_data: contrast {r['fg']} on {r['bg']}: {got:.2f} is under {role_min(r)}")


def contrast_matrix(doc, steps, roles):
    """Every ink (navy included) and every mark on every ground, navy on every glow, and each mist's lightness.
    Returns {fg: {bg: ratio}}; fails on any pair under its min (plan section 6, "Four steps per hue"), and when the
    grounds leave out white, a mist, surface, surface-2 or stone."""
    mx, hues = doc["matrix"], doc["spectrum"]["hues"]
    lo, grounds, out, under = minimums(doc), {}, {}, []
    lacking = [g for g in PANELS[:1] + tuple(f"{h}.mist" for h in hues) + PANELS[1:] if g not in mx["grounds"]]
    if lacking:
        raise SystemExit(f"build_guide_data: matrix.grounds lacks {', '.join(lacking)}: every ground is measured")
    for g in mx["grounds"]:
        if g not in steps and g not in roles:
            raise SystemExit(f"build_guide_data: matrix ground '{g}' is not a spectrum step or a color role")
        grounds[g] = steps.get(g) or roles[g]
    pairs = [("navy", "ink", g) for g in grounds] + [(f"{h}.{s}", s, g) for h in hues for s in ("ink", "mark") for g in grounds]
    pairs += [("navy", "navy-on-glow", f"{h}.glow") for h in hues]
    for fg, kind, bg in pairs:
        need = lo["navy-on-mist"] if fg == "navy" and bg.endswith(".mist") else lo[kind]
        got = contrast_ratio(steps[fg], grounds.get(bg) or steps[bg])
        out.setdefault(fg, {})[bg] = round(got, 2)
        if got < need:
            under.append(f"{fg} on {bg} {got:.2f} < {need}")
    for h in hues:
        L = ink_tool().oklch(rgb_of(steps[f"{h}.mist"]))[0]
        if L < lo["mist-lightness"]:
            under.append(f"{h}.mist lightness {L:.3f} < {lo['mist-lightness']}")
    if under:
        raise SystemExit("build_guide_data: contrast matrix: " + "; ".join(under))
    return out


def check_regions(doc, steps):
    """Region mode: every value a spectrum step; text on the fill, and the ink on its ground and on white, at 4.5; the
    map mark (or its keyline) at 3 on white."""
    modes, lo = doc["region_mode"], minimums(doc)
    if "statewide" not in modes:
        raise SystemExit("build_guide_data: region_mode needs statewide, the :root values")
    for region, mode in modes.items():
        for key, val in mode.items():
            if val not in steps:
                raise SystemExit(f"build_guide_data: region_mode.{region}.{key}: '{val}' is not a spectrum step")
        missing = [k for k in REGION_VARS if k not in mode]
        if missing:
            raise SystemExit(f"build_guide_data: region_mode.{region} lacks {', '.join(missing)}")
        checks = [(mode["on-region-fill"], mode["region-fill"], lo["ink"]), (mode["region-ink"], mode["region-ground"], lo["ink"]),
                  (mode["region-ink"], "light", lo["ink"])]
        if "map-mark" in mode:
            checks += ([(mode["keyline"], "light", lo["mark"]), (mode["map-mark"], mode["keyline"], lo["mark"])]
                       if "keyline" in mode else [(mode["map-mark"], "light", lo["mark"])])
        for fg, bg, need in checks:
            got = contrast_ratio(steps[fg], steps[bg])
            if got < need:
                raise SystemExit(f"build_guide_data: region_mode.{region}: {fg} on {bg} {got:.2f} is under {need}")


def neighbor_pairs(world, marks):
    """data/world.yaml's neighbor pairs, each once. Every neighbor is a region with a map mark, and the list is
    symmetric: if A names B, B names A (decision 109)."""
    named = {r["id"]: set(r.get("neighbors") or []) for r in world["regions"]["list"]}
    if set(named) != set(marks):
        raise SystemExit(f"build_guide_data: the regions with a map mark {sorted(marks)} are not data/world.yaml's {sorted(named)}")
    for region, near in named.items():
        for other in sorted(near):
            if other not in named or other == region:
                raise SystemExit(f"build_guide_data: data/world.yaml {region} names '{other}' as a neighbor, not another region")
            if region not in named[other]:
                raise SystemExit(f"build_guide_data: data/world.yaml neighbors are not symmetric: {region} names {other}, "
                                 f"but {other} does not name {region}")
    return {frozenset((a, b)) for a, near in named.items() for b in near}


def separation(doc, steps, world):
    """Neighbors' map marks stay apart in every vision: each recorded distance true to three places and at the minimum.
    The recorded pairs are exactly data/world.yaml's neighbor pairs."""
    sc, floor = doc["separation_check"], separation_min(doc)
    marks = {r: steps[m["map-mark"]] for r, m in doc["region_mode"].items() if "map-mark" in m}
    want = neighbor_pairs(world, marks)
    have = {frozenset(p.split("/")): p for p in sc["pairs"]}
    if set(have) != want or len(have) != len(sc["pairs"]):
        raise SystemExit("build_guide_data: separation_check.pairs must list each neighbor pair once: "
                         + ", ".join(sorted("/".join(sorted(p)) for p in want)))
    worst = (9.0, "", "")
    for pair, rec in sc["pairs"].items():
        a, b = pair.split("/")
        for vision in VISIONS:
            got = math.dist(seen_as(marks[a], vision), seen_as(marks[b], vision))
            if f"{got:.3f}" != f"{rec[vision]:.3f}":
                raise SystemExit(f"build_guide_data: separation {pair} {vision}: recorded {rec[vision]}, computed {got:.3f}")
            if got < floor:
                raise SystemExit(f"build_guide_data: separation {pair} {vision}: {got:.3f} is under {floor}")
            worst = min(worst, (got, pair, vision))
    return {"minimum": floor, "visions": list(VISIONS), "marks": marks, "pairs": sc["pairs"],
            "worst": {"distance": round(worst[0], 3), "pair": worst[1], "vision": worst[2]}}


def token_model(doc=None, typ=None, state=None, world=None):
    """The checked token set. The sources are read from disk unless given (the self-test passes altered copies)."""
    doc = doc if doc is not None else load("tokens/brand_tokens.yaml")
    typ = typ if typ is not None else load("tokens/type.yaml")
    state = state if state is not None else load("research/color/state.yaml")
    world = world if world is not None else load("data/world.yaml")
    primaries = {c["name"]: c["hex"].upper() for c in state["primary"]}
    if "contrast-night" in doc:
        raise SystemExit("build_guide_data: contrast-night is gone: light only (decision 69)")
    steps = spectrum(doc, primaries)
    roles = {}
    for name, c in doc["color"].items():
        if set(c) - ROLE_KEYS or "value" not in c:
            raise SystemExit(f"build_guide_data: color.{name}: keys are value, why and deprecated (no night value: decision 69)")
        roles[name] = color_value(c["value"], primaries, f"color.{name}", steps)
    for old, new in doc["alias"].items():
        if new not in roles:
            raise SystemExit(f"build_guide_data: alias {old} points at unknown color {new}")
    check_contrast(doc["contrast"], roles)
    matrix = contrast_matrix(doc, steps, roles)
    check_regions(doc, steps)
    sep = separation(doc, steps, world)
    drop = doc.get("state_web_drop", {})
    web = state.get("web", {})
    if set(drop) - set(web):
        raise SystemExit(f"build_guide_data: state_web_drop names a step research/color/state.yaml lacks: {sorted(set(drop) - set(web))}")
    return {"doc": doc, "type": typ["scale"], "state": state, "primaries": primaries, "steps": steps, "roles": roles,
            "web": {n: h.upper() for n, h in web.items() if n not in drop}, "matrix": matrix, "separation": sep}


def summary(m):
    """One line for the build log: the lowest pair of each kind and the closest map marks."""
    lows = {}
    for fg, row in m["matrix"].items():
        kind = "mark" if fg.endswith(".mark") else "ink"
        for bg, r in row.items():
            if not bg.endswith(".glow"):
                lows[kind] = min(lows.get(kind, (99, "")), (r, f"{fg} on {bg}"))
    w = m["separation"]["worst"]
    n = sum(len(row) for row in m["matrix"].values())
    return (f"build_guide_data: contrast matrix {n} pairs at their min; lowest ink {lows['ink'][0]:.2f} ({lows['ink'][1]}), "
            f"lowest mark {lows['mark'][0]:.2f} ({lows['mark'][1]}); map marks {w['distance']:.3f} apart at worst "
            f"({w['pair']}, {w['vision']})")


def css_name(s):
    return str(s).lower().replace(" ", "-")


def css_step(name):
    """'bluebird.ink' -> 'cs-bluebird-ink'; 'navy' -> 'cs-navy'."""
    return "cs-" + name.replace(".", "-")


def tokens_css(m):
    doc, modes = m["doc"], m["doc"]["region_mode"]
    lines = ["/* Generated by tools/build_guide_data.py from tokens/brand_tokens.yaml, tokens/type.yaml and research/color/state.yaml. Do not edit. */",
             "/* Light only (decision 69): no dark theme. Navy #001970 is the darkest color (decision 68). */",
             ":root {", "  color-scheme: only light;"]
    lines += [f"  --co-{css_name(n)}: {h};" for n, h in m["primaries"].items()]
    lines += [f"  --co-web-{n}: {h};" for n, h in m["web"].items()]  # the State's web steps (decision 56), minus state_web_drop
    lines += [f"  --{css_step(n)}: {h};" for n, h in m["steps"].items()]  # the Prism (decision 68)
    live = [n for n, c in doc["color"].items() if "deprecated" not in c]
    old = [n for n, c in doc["color"].items() if "deprecated" in c]
    lines += [f"  --c-{n}: {m['roles'][n]};" for n in live]
    if old:
        lines.append(f"  /* Deprecated: the night band's names, light now (decision 69); removed in {doc['color'][old[0]]['deprecated']}. */")
        lines += [f"  --c-{n}: {m['roles'][n]};" for n in old]
    for group, prefix in GROUPS:
        lines += [f"  --{prefix}-{n}: {v};" for n, v in doc[group].items()]
    lines += [f"  --t-{n}: {v};" for n, v in m["type"].items()]
    lines += [f"  --c-{old_name}: var(--c-{new});" for old_name, new in doc["alias"].items()]
    lines.append("  /* Region mode: statewide here; each region below. */")
    lines += [f"  --cs-{key}: var(--{css_step(modes['statewide'][key])});" for key in REGION_VARS]
    lines.append("}")
    for region, mode in modes.items():
        if region != "statewide":
            lines += [f'[data-region="{region}"] {{'] + [f"  --cs-{key}: var(--{css_step(mode[key])});" for key in REGION_VARS] + ["}"]
    return "\n".join(lines) + "\n"


def dtcg_color(hx, alpha=1.0):
    out = {"colorSpace": "srgb", "components": [round(int(hx[i:i + 2], 16) / 255, 5) for i in (1, 3, 5)]}
    if alpha != 1:
        out["alpha"] = alpha
    return {**out, "hex": hx}


def number(text):
    n = float(text)
    return int(n) if n == int(n) else n


def dtcg_length(text):
    m = re.fullmatch(r"(-?[\d.]+)(px|rem)?", text)
    if not m:
        raise SystemExit(f"build_guide_data: '{text}' is not a px or rem length")
    return {"value": number(m.group(1)), "unit": m.group(2) or "px"}


def dtcg_shadow(css):
    """'[inset] x y blur [spread] color' with var(--size-*) lengths and a var(--c-*) or rgb(r g b / a) color."""
    inset = css.startswith("inset ")
    parts = re.findall(r"var\(--[a-z0-9-]+\)|rgb\([^)]*\)|[^\s]+", css[6:] if inset else css)
    *lengths, color = parts
    if len(lengths) not in (3, 4):
        raise SystemExit(f"build_guide_data: shadow '{css}' is not 'x y blur [spread] color'")

    def length(t):
        ref = re.fullmatch(r"var\(--size-([a-z0-9-]+)\)", t)
        return "{size." + ref.group(1) + "}" if ref else dtcg_length(t)

    ref = re.fullmatch(r"var\(--c-([a-z0-9-]+)\)", color)
    rgb = re.fullmatch(r"rgb\((\d+) (\d+) (\d+) / ([\d.]+)\)", color)
    if ref:
        col = "{color." + ref.group(1) + "}"
    elif rgb:
        col = dtcg_color("#%02X%02X%02X" % tuple(int(rgb.group(i)) for i in (1, 2, 3)), float(rgb.group(4)))
    else:
        raise SystemExit(f"build_guide_data: shadow color '{color}' is not var(--c-*) or rgb(r g b / a)")
    x, y, blur, spread = (length(t) for t in (lengths if len(lengths) == 4 else lengths + ["0"]))
    out = {"color": col, "offsetX": x, "offsetY": y, "blur": blur, "spread": spread}
    return {**out, "inset": True} if inset else out


def tokens_json(m):
    doc, sp, modes = m["doc"], m["doc"]["spectrum"], m["doc"]["region_mode"]
    palette = {"$type": "color", "$description": "The State of Colorado primaries (research/color/state.yaml, decision 29)."}
    for c in m["state"]["primary"]:
        palette[css_name(c["name"])] = {"$value": dtcg_color(c["hex"].upper()), "$description": f"{c['name']}, PMS {c['pms']}"}
    if m["web"]:
        palette["web"] = {"$description": "The State's web steps (Digital Guidelines 1.8), decision 56, minus any darker than navy "
                                          "(state_web_drop in tokens/brand_tokens.yaml).",
                          **{n: {"$value": dtcg_color(h)} for n, h in m["web"].items()}}

    def step(name, rec):
        return {"$value": dtcg_color(m["steps"][name]), "$extensions": {EXT: {"oklch": rec["oklch"]}}}
    spectrum_group = {"$type": "color", "$description": "The Prism (decision 68): seven hues in four steps (mist, glow, mark, ink), "
                                                        "light and navy. Each step's OKLCH [lightness, chroma, hue] is under $extensions."}
    for hue, h in sp["hues"].items():
        spectrum_group[hue] = {"$description": h["name"], **{s: step(f"{hue}.{s}", h[s]) for s in STEPS}}
    for k in ("light", "navy"):
        spectrum_group[k] = {**step(k, sp[k]), "$description": sp[k]["name"]}
    color = {"$type": "color"}
    for name, c in doc["color"].items():
        tok = {"$value": dtcg_color(m["roles"][name]), "$description": c["why"]}
        if "deprecated" in c:
            tok["$deprecated"] = f"Removed in {c['deprecated']} (decision 69)."
        if c["value"] in m["steps"]:
            tok["$extensions"] = {EXT: {"step": c["value"]}}
        color[name] = tok
    alias = {"$type": "color", "$description": "Old names from the v1 palette; each points at a color role."}
    alias.update({old: {"$value": "{color." + new + "}"} for old, new in doc["alias"].items()})
    region = {"$type": "color", "$description": "Region mode: the statewide value, with each region's under $extensions modes. "
                                                "In CSS, [data-region=\"<id>\"] sets them."}
    for key in REGION_VARS:
        region[key] = {"$value": "{spectrum." + modes["statewide"][key] + "}",
                       "$extensions": {EXT: {"css": "--cs-" + key, "modes": {r: "{spectrum." + v[key] + "}" for r, v in modes.items() if r != "statewide"}}}}
    out = {"$description": "Colorado Startups design tokens, v5 (the Prism), in the Design Tokens format (DTCG 2025.10). "
                           "Light only (decision 69). Built by tools/build_guide_data.py.",
           "palette": palette, "spectrum": spectrum_group, "color": color, "alias": alias, "region": region}
    for group in ("space", "radius", "line", "size"):
        out[group] = {"$type": "dimension", **{str(n): {"$value": dtcg_length(v)} for n, v in doc[group].items()}}
    out["shadow"] = {"$type": "shadow", **{n: {"$value": dtcg_shadow(v)} for n, v in doc["shadow"].items()}}
    typ = {"$type": "dimension"}
    for n, v in m["type"].items():
        ch = re.fullmatch(r"(\d+)ch", v)
        typ[n] = ({"$type": "number", "$value": int(ch.group(1)), "$description": f"Characters per line (CSS {v})"} if ch
                  else {"$value": dtcg_length(v)})
    out["type"] = typ
    out["$extensions"] = {EXT: {
        "contrast": [{"fg": r["fg"], "bg": r["bg"], "ratio": r["ratio"], "min": role_min(r)} for r in doc["contrast"]],
        "matrix": {"min": minimums(doc), "grounds": doc["matrix"]["grounds"], "ratios": m["matrix"]},
        "separation": m["separation"],
    }}
    return json.dumps(out, indent=2, ensure_ascii=False) + "\n"


def dump(data):
    """One top-level key per line, and one downloads row per line, so two PRs that add files touch different lines."""
    def line(val):
        return json.dumps(val, ensure_ascii=False, separators=(",", ":"))
    items = [json.dumps(k) + ":" + ("[\n" + ",\n".join(line(row) for row in val) + "\n]" if k == "downloads" else line(val))
             for k, val in data.items()]
    return "{\n" + ",\n".join(items) + "\n}\n"


def outputs():
    """Every file this tool owns, as {path under dist/: text}. The tokens are built first: brand.json hashes them."""
    m = token_model()
    files = {"tokens.css": tokens_css(m), "tokens.json": tokens_json(m)}
    themes, lines = theme_tool().build(m, theme_api())
    files.update(themes)
    files.update(tool("build_exports").files(m, export_helpers(m["doc"])))  # Tailwind, Figma, the Quality page (U11)
    files["brand.json"] = dump(build({k: v.encode("utf-8") for k, v in files.items()}))
    for line in [summary(m)] + lines:
        print(line)
    return files


def self_test():
    """Known-clean: today's token sources pass every gate. Known-bad: each altered copy below must fail, with a
    message naming the gate it broke. Nothing is written."""
    import copy
    base = (load("tokens/brand_tokens.yaml"), load("tokens/type.yaml"), load("research/color/state.yaml"),
            load("data/world.yaml"))

    def step(hx):  # a spectrum entry with its true OKLCH, so only the gate under test can fire
        L, C, H = ink_tool().oklch(rgb_of(hx))
        return {"hex": hx, "oklch": [round(L, 3), round(C, 3), round(H, 1)]}

    def hue(d, name):
        return d["spectrum"]["hues"][name]

    def region(d, name):
        return d["region_mode"][name]

    def sep(d):
        return d["separation_check"]

    def lowered(d, key, value, then):  # lower one YAML minimum, then break a pair that only the floor still catches
        d["matrix"]["min"][key] = value
        then(d)

    def role_row(d, fg, bg, value):  # give a role a new value, its row a true ratio and a min of 1
        d["color"][fg]["value"] = value
        row = next(r for r in d["contrast"] if r["fg"] == fg and r["bg"] == bg)
        row.update(min=1, ratio=round(contrast_ratio(value, "#FFFFFF"), 2))

    def close_marks(d):  # Fluxon Ridge's map mark beside its neighbor Graviton Upland's, the records true, the minimum lowered
        region(d, "fluxon-ridge")["map-mark"] = "red-rocks.mark"
        sep(d)["minimum"] = 0.01
        steps = spectrum(d, {c["name"]: c["hex"].upper() for c in base[2]["primary"]})
        marks = {r: steps[m["map-mark"]] for r, m in d["region_mode"].items() if "map-mark" in m}
        for pair, rec in sep(d)["pairs"].items():
            a, b = pair.split("/")
            rec.update({v: round(math.dist(seen_as(marks[a], v), seen_as(marks[b], v)), 3) for v in VISIONS})

    bad = [  # (what, how to break it, words the failure must contain)
        ("a night value", lambda d: d["color"]["ground"].update(night="#FFFFFF"), "no night value"),
        ("a contrast-night block", lambda d: d.update({"contrast-night": []}), "contrast-night"),
        ("an OKLCH record that drifted", lambda d: hue(d, "meadow")["ink"]["oklch"].__setitem__(0, 0.6), "recorded oklch"),
        ("a role ratio that drifted", lambda d: d["contrast"][0].update(ratio=15.0), "recorded"),
        ("a role pair under its min", lambda d: d["contrast"][0].update(min=20), "is under 20"),
        ("an ink under 4.5 on white", lambda d: hue(d, "alpenglow").update(ink=step("#D26600")), "contrast matrix"),
        ("a mark under 3 on white", lambda d: hue(d, "columbine").update(mark=step("#B296FF")), "contrast matrix"),
        ("navy under 4.5 on a glow", lambda d: (hue(d, "columbine").update(glow=step("#8F70E6")), d["contrast"].remove(next(r for r in d["contrast"] if r["bg"] == "region-fluxon-ridge"))), "navy on columbine.glow"),
        ("a mist too dark", lambda d: hue(d, "red-rocks").update(mist=step("#FAD2D2")), "red-rocks.mist"),
        ("white text on a region glow", lambda d: region(d, "fluxon-ridge").update({"on-region-fill": "light"}), "region_mode.fluxon-ridge"),
        ("a region value that is not a step", lambda d: region(d, "plasma-prairie").update({"region-ink": "#C3002F"}), "not a spectrum step"),
        ("map marks under the minimum", lambda d: sep(d).update(minimum=0.2), "is under 0.2"),
        ("a separation record that drifted", lambda d: sep(d)["pairs"]["graviton-upland/fluxon-ridge"].update(grayscale=0.2), "recorded"),
        ("a missing neighbor pair", lambda d: sep(d)["pairs"].pop("photon-mountain/graviton-upland"), "each neighbor pair"),
        ("a pair that is not neighbors", lambda d: sep(d)["pairs"].update({"plasma-prairie/fluxon-ridge": dict(
            sep(d)["pairs"]["graviton-upland/fluxon-ridge"])}), "each neighbor pair"),
        ("a State web drop with no such step", lambda d: d["state_web_drop"].update({"primary-darkest": "test"}), "state_web_drop"),
        # Issue #100: a minimum lowered in the YAML, or a ground dropped from it, must not weaken a gate.
        ("ink minimum lowered to 1", lambda d: lowered(d, "ink", 1, lambda e: hue(e, "alpenglow").update(ink=step("#D26600"))),
         "alpenglow.ink on light 3.72 < 4.5"),
        ("mark minimum lowered to 1", lambda d: lowered(d, "mark", 1, lambda e: hue(e, "columbine").update(mark=step("#B296FF"))),
         "columbine.mark on light 2.41 < 3"),
        ("navy-on-glow minimum lowered to 1",
         lambda d: lowered(d, "navy-on-glow", 1, lambda e: (hue(e, "columbine").update(glow=step("#8F70E6")), e["contrast"].remove(next(r for r in e["contrast"] if r["bg"] == "region-fluxon-ridge")))), "columbine.glow 4.10 < 4.5"),
        ("navy-on-mist minimum lowered to 1",
         lambda d: lowered(d, "navy-on-mist", 1, lambda e: hue(e, "red-rocks").update(mist=step("#F8EDED"))), "red-rocks.mist 13."),
        ("mist lightness minimum lowered to 0.5",
         lambda d: lowered(d, "mist-lightness", 0.5, lambda e: hue(e, "red-rocks").update(mist=step("#FAD2D2"))), "< 0.95"),
        ("a matrix minimum removed", lambda d: (d["matrix"]["min"].pop("ink"), hue(d, "alpenglow").update(ink=step("#D26600"))), "< 4.5"),
        ("a text role's min lowered to 1", lambda d: role_row(d, "text-dim", "ground", "#8A96C0"), "text-dim on ground: 2.91 is under 4.5"),
        ("a UI role's min lowered to 1", lambda d: role_row(d, "border", "ground", "#AEB7D6"), "border on ground: 1.99 is under 3"),
        ("the separation minimum lowered", close_marks, "is under 0.11"),
        ("stone dropped from the grounds", lambda d: d["matrix"]["grounds"].remove("stone"), "matrix.grounds lacks stone"),
        ("a mist dropped from the grounds", lambda d: d["matrix"]["grounds"].remove("bluebird.mist"), "lacks bluebird.mist"),
        ("white dropped from the grounds", lambda d: d["matrix"]["grounds"].remove("light"), "lacks light"),
    ]
    errors = []
    try:
        token_model(*copy.deepcopy(base))
    except SystemExit as exc:
        errors.append(f"clean sources failed: {exc}")
    def world_region(w, name):
        return next(r for r in w["regions"]["list"] if r["id"] == name)

    bad_world = [  # (what, how to break data/world.yaml's neighbors, words the failure must contain)
        ("neighbors that are not symmetric", lambda w: world_region(w, "fluxon-ridge")["neighbors"].clear(), "not symmetric"),
        ("a neighbor that is not a region", lambda w: world_region(w, "therma-mesa")["neighbors"].append("durango"),
         "not another region"),
        ("a new neighbor pair with no record", lambda w: (world_region(w, "therma-mesa")["neighbors"].append("plasma-prairie"),
                                                          world_region(w, "plasma-prairie")["neighbors"].append("therma-mesa")),
         "each neighbor pair"),
    ]
    cases = [(0, *c) for c in bad] + [(3, *c) for c in bad_world]  # 0 breaks the tokens, 3 breaks data/world.yaml
    for source, what, breaks, words in cases:
        sources = copy.deepcopy(base)
        breaks(sources[source])
        try:
            token_model(*sources)
            errors.append(f"{what}: passed, should fail")
        except SystemExit as exc:
            if words not in str(exc):
                errors.append(f"{what}: failed for another reason: {exc}")
    theme_errors, theme_bad = theme_tool().self_test(token_model(*copy.deepcopy(base)), theme_api())
    errors += [f"themes: {e}" for e in theme_errors]
    try:  # the exports (U11): today's files pass their gates, and each altered copy fails
        m = token_model(*copy.deepcopy(base))
        export_errors, export_bad = tool("build_exports").self_test(m, export_helpers(m["doc"]))
    except SystemExit as exc:
        export_errors, export_bad = [f"clean exports failed: {exc}"], 0
    errors += [f"exports: {e}" for e in export_errors]
    for e in errors:
        print("build_guide_data self-test:", e)
    print("build_guide_data self-test:", "pass" if not errors else f"FAIL ({len(errors)})",
          f"(1 clean, {len(cases)} bad; themes 1 clean, {theme_bad} bad; exports 1 clean, {export_bad} bad)")
    return 1 if errors else 0


def main(argv):
    try:
        import yaml  # noqa: F401
    except ImportError:
        print("build_guide_data: PyYAML is missing; could not build or check", file=sys.stderr)
        return 3
    if argv == ["--self-test"]:
        return self_test()
    files = outputs()
    stale = 0
    for name, text in files.items():
        path = os.path.join(DIST, name)
        if "--check" in argv:
            fresh = os.path.exists(path) and open(path, encoding="utf-8").read() == text
            print(f"build_guide_data: dist/{name} is " + ("fresh" if fresh else "stale; rerun the tool"))
            stale += not fresh
        else:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            print(f"build_guide_data: wrote dist/{name} ({len(text) // 1024 + 1} KB)")
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
