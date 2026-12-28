#!/usr/bin/env python3
"""The code theme, chart theme and map style (decision 94), built and gated from the tokens.

tools/build_guide_data.py loads this file by path and calls build() inside its own build, so its --check covers
these files and dist/brand.json lists them as downloads; its --self-test runs self_test() below. This file has no
command line of its own: run python3 tools/build_guide_data.py.

  tokens/code_theme.yaml   ->  dist/code-theme/colorado-light.shiki.json, dist/code-theme/colorado-light.vscode.json
  tokens/chart_theme.yaml  ->  dist/chart-theme.json
  data/map-style.yaml      ->  dist/map-style.json

Every value in the three sources is a spectrum step or a color role of tokens/brand_tokens.yaml, so a hex lives in
one place. The build fails on any color under the navy floor (tools/check_ink.py), a syntax color under 4.5:1 on a
ground it sits on, a chrome pair under its min, an area fill darker than OKLCH lightness 0.70, chart neighbors closer
than the separation minimum in any of five visions, a map region line without its navy casing, or a map value that
disagrees with region mode or data/world.yaml. The color math is the builder's and check_ink.py's.
"""
import copy
import json
import math
import re

PATHS = {"code": "tokens/code_theme.yaml", "chart": "tokens/chart_theme.yaml", "map": "data/map-style.yaml",
         "world": "data/world.yaml"}
OUT = {"shiki": "code-theme/colorado-light.shiki.json", "vscode": "code-theme/colorado-light.vscode.json",
       "chart": "chart-theme.json", "map": "map-style.json"}
VALUE = re.compile(r"([a-z0-9.-]+)(?: / (0(?:\.\d+)?|1(?:\.0+)?))?")
STYLES = {"italic", "bold", "underline"}
AREA_MIN = 0.70        # plan section 6, "Grounds": nothing darker fills an area wider than a control
BASEMAP_MIN = 0.90     # a light basemap: every map area fill at least this light
VALIDATOR = {"band": (0.43, 0.77), "chroma": 0.10}  # the dataviz skill's validate_palette.py, light mode


class Ctx:
    """The color math, from tools/build_guide_data.py (B) and tools/check_ink.py, and the token model (m)."""

    def __init__(self, m, B):
        self.m, self.B, self.ink = m, B, B.ink_tool()
        self.floor = self.ink.Floor(self.ink.read_navy(B.ROOT))

    def resolve(self, value, where):
        """'bluebird.glow / 0.30' -> ('#71BFFF', 77): a spectrum step or a color role, and its alpha byte."""
        hit = VALUE.fullmatch(str(value))
        if not hit:
            raise SystemExit(f"build_themes: {where}: '{value}' is not 'step' or 'step / alpha'")
        name, alpha = hit.group(1), hit.group(2)
        hx = self.m["steps"].get(name) or self.m["roles"].get(name)
        if hx is None:
            raise SystemExit(f"build_themes: {where}: '{name}' is not a spectrum step or a color role")
        fails = self.floor.failures(self.B.rgb_of(hx))
        if fails:
            raise SystemExit(f"build_themes: {where}: {name} {hx} fails the navy floor ({', '.join(fails)})")
        return hx, 255 if alpha is None else round(float(alpha) * 255)

    def ratio(self, a, b):
        return self.B.contrast_ratio(a, b)

    def lightness(self, hx):
        return self.ink.oklch(self.B.rgb_of(hx))[0]

    def chroma(self, hx):
        return self.ink.oklch(self.B.rgb_of(hx))[1]

    def distances(self, a, b):
        return {v: math.dist(self.B.seen_as(a, v), self.B.seen_as(b, v)) for v in self.B.VISIONS}


def css(hx, byte):
    return hx if byte == 255 else f"{hx}{byte:02X}"


def over(hx, byte, under):
    """hx at alpha byte/255 drawn over the opaque color under."""
    a = byte / 255
    return "#%02X%02X%02X" % tuple(round(a * int(hx[i:i + 2], 16) + (1 - a) * int(under[i:i + 2], 16)) for i in (1, 3, 5))


def dumps(data):
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


# ---- Code theme ----

def code_theme(cx, doc):
    colors = {}
    for value, keys in doc["chrome"].items():
        hx, byte = cx.resolve(value, f"code_theme chrome '{value}'")
        for key in keys:
            if key in colors:
                raise SystemExit(f"build_themes: code_theme: {key} is listed twice")
            colors[key] = (hx, byte)
    base = colors.get("editor.background")
    if not base or base[1] != 255:
        raise SystemExit("build_themes: code_theme: editor.background must be set and opaque")

    def known(key, where):
        if key not in colors:
            raise SystemExit(f"build_themes: code_theme {where}: {key} is not set in chrome")
        return colors[key]

    def ground(keys, where):
        out = base[0]
        for key in keys:
            hx, byte = known(key, where)
            out = over(hx, byte, out)
        return out

    rules, inks = [], {}
    for r in doc["syntax"]:
        hx, byte = cx.resolve(r["step"], f"code_theme syntax '{r['name']}'")
        if byte != 255:
            raise SystemExit(f"build_themes: code_theme syntax '{r['name']}': text is never see-through")
        if r.get("style") and r["style"] not in STYLES:
            raise SystemExit(f"build_themes: code_theme syntax '{r['name']}': style is one of {sorted(STYLES)}")
        settings = {"foreground": hx, **({"fontStyle": r["style"]} if r.get("style") else {})}
        rules.append({"name": r["name"], "scope": r["scope"], "settings": settings})
        inks[r["step"]] = hx
    semantic = {}
    for sel, step in doc["semantic"].items():
        hx, byte = cx.resolve(step, f"code_theme semantic {sel}")
        semantic[sel] = hx
        inks[step] = hx
    worst = (99.0, "", "")
    for keys in doc["text_grounds"]:
        bg = ground(keys, "text_grounds")
        for step, hx in inks.items():
            got = cx.ratio(hx, bg)
            if got < 4.5:
                raise SystemExit(f"build_themes: code_theme: syntax {step} on {' + '.join(keys)} {got:.2f} is under 4.5")
            worst = min(worst, (got, step, " + ".join(keys)))
    low = (99.0, "")
    for fg, bg, need in doc["text_pairs"]:
        fhx, fbyte = known(fg, "text_pairs")
        bhx = ground([bg], "text_pairs")
        got = cx.ratio(over(fhx, fbyte, bhx), bhx)
        if got < need:
            raise SystemExit(f"build_themes: code_theme: {fg} on {bg} {got:.2f} is under {need}")
        low = min(low, (got, f"{fg} on {bg}"))
    for key in doc["areas"]:
        L = cx.lightness(ground([key], "areas"))
        if L < AREA_MIN:
            raise SystemExit(f"build_themes: code_theme: {key} fills an area at lightness {L:.3f}, under {AREA_MIN}")
    body = {"colors": {k: css(*colors[k]) for k in sorted(colors)}, "tokenColors": rules,
            "semanticHighlighting": True, "semanticTokenColors": semantic}
    vscode = {"$schema": "vscode://schemas/color-theme", "name": doc["name"], "type": "light", **body}
    shiki = {"name": doc["id"], "displayName": doc["name"], "type": "light", **body}
    line = (f"build_themes: code theme {len(colors)} chrome keys, {len(rules)} syntax rules; lowest syntax "
            f"{worst[0]:.2f} ({worst[1]} on {worst[2]}); lowest chrome pair {low[0]:.2f} ({low[1]})")
    return {OUT["shiki"]: dumps(shiki), OUT["vscode"]: dumps(vscode)}, line


# ---- Chart theme ----

def chart_theme(cx, doc):
    hues = cx.m["doc"]["spectrum"]["hues"]
    chrome = {k: cx.resolve(v, f"chart_theme chrome.{k}") for k, v in doc["chrome"].items()}
    for k, (hx, byte) in chrome.items():
        if byte != 255:
            raise SystemExit(f"build_themes: chart_theme chrome.{k}: no see-through chrome")
    grounds = {k: chrome[k][0] for k in ("surface", "panel")}
    pattern_ink = cx.resolve(doc["pattern_ink"], "chart_theme pattern_ink")[0]
    series, seen = [], {"hue": set(), "pattern": set(), "dash": set(), "marker": set()}
    for i, s in enumerate(doc["series"], 1):
        hue, _, kind = s["step"].partition(".")
        if hue not in hues or kind not in ("mark", "ink"):
            raise SystemExit(f"build_themes: chart_theme series {i}: '{s['step']}' is not a hue's mark or ink step")
        want = "mark" if i % 2 else "ink"
        if kind != want:
            raise SystemExit(f"build_themes: chart_theme series {i}: steps alternate mark, ink, mark; this one should be {want}")
        if s["dash"] not in doc["dashes"]:
            raise SystemExit(f"build_themes: chart_theme series {i}: dash '{s['dash']}' is not in dashes")
        for field, val in (("hue", hue), ("pattern", s["pattern"]), ("dash", s["dash"]), ("marker", s["marker"])):
            if val in seen[field]:
                raise SystemExit(f"build_themes: chart_theme series {i}: {field} '{val}' repeats")
            seen[field].add(val)
        hx = cx.resolve(s["step"], f"chart_theme series {i}")[0]
        for g, ghx in grounds.items():
            if cx.ratio(hx, ghx) < 3:
                raise SystemExit(f"build_themes: chart_theme series {i} on the {g} {cx.ratio(hx, ghx):.2f} is under 3")
        if s["pattern"] != "solid" and cx.ratio(pattern_ink, hx) < 3:
            raise SystemExit(f"build_themes: chart_theme series {i}: pattern lines {cx.ratio(pattern_ink, hx):.2f} on it, under 3")
        L, C = cx.lightness(hx), cx.chroma(hx)
        lo, hi = VALIDATOR["band"]
        if not lo <= L <= hi or C < VALIDATOR["chroma"]:
            raise SystemExit(f"build_themes: chart_theme series {i}: lightness {L:.3f} or chroma {C:.3f} is outside "
                             f"the validator's band {lo} to {hi} or floor {VALIDATOR['chroma']}")
        series.append({"slot": i, "step": s["step"], "hex": hx, "pattern": s["pattern"], "dash": s["dash"],
                       "dash_px": doc["dashes"][s["dash"]], "marker": s["marker"],
                       "oklch": [round(L, 3), round(C, 3)], "on_surface": round(cx.ratio(hx, grounds["surface"]), 2)})
    n, ring = len(series), doc["ring_max"]
    if not 2 <= ring <= n:
        raise SystemExit(f"build_themes: chart_theme ring_max {ring} must be 2 to {n}")
    sep_floor = max(cx.B.SEPARATION_FLOOR, cx.m["doc"]["separation_check"]["minimum"])
    if doc["minimum"] < sep_floor:
        raise SystemExit(f"build_themes: chart_theme minimum {doc['minimum']} is under the brand floor {sep_floor:.3f}")
    want = {f"{i}/{i + 1}" for i in range(1, n)} | {f"{ring}/1"}
    if set(doc["neighbors"]) != want:
        raise SystemExit(f"build_themes: chart_theme neighbors must record each pair once: {sorted(want)}")
    worst, normal = (9.0, "", ""), (9.0, "")
    for pair, rec in doc["neighbors"].items():
        a, b = (series[int(x) - 1]["hex"] for x in pair.split("/"))
        got = cx.distances(a, b)
        for vision, d in got.items():
            if f"{d:.3f}" != f"{rec[vision]:.3f}":
                raise SystemExit(f"build_themes: chart_theme neighbors {pair} {vision}: recorded {rec[vision]}, computed {d:.3f}")
            if d < doc["minimum"]:
                raise SystemExit(f"build_themes: chart_theme neighbors {pair} {vision}: {d:.3f} is under {doc['minimum']}")
            worst = min(worst, (d, pair, vision))
        if got["normal"] < doc["normal_minimum"]:
            raise SystemExit(f"build_themes: chart_theme neighbors {pair} normal: {got['normal']:.3f} is under {doc['normal_minimum']}")
        normal = min(normal, (got["normal"], pair))
    for k in ("label", "title", "tick-label", "tooltip-text"):
        for g in ("surface", "panel", "tooltip-ground"):
            got = cx.ratio(chrome[k][0], chrome[g][0])
            if got < 4.5:
                raise SystemExit(f"build_themes: chart_theme {k} on {g} {got:.2f} is under 4.5")
    for g in ("surface", "panel"):
        for k in ("axis", "focus"):
            if cx.ratio(chrome[k][0], chrome[g][0]) < 3:
                raise SystemExit(f"build_themes: chart_theme {k} on {g} is under 3")
    status = {}
    for k, s in doc["status"].items():
        hx = cx.resolve(s["step"], f"chart_theme status.{k}")[0]
        if not s.get("icon") or not s.get("word"):
            raise SystemExit(f"build_themes: chart_theme status.{k}: status always shows an icon and a word")
        if cx.ratio(hx, grounds["surface"]) < 4.5:
            raise SystemExit(f"build_themes: chart_theme status.{k} on the surface is under 4.5")
        status[k] = {"step": s["step"], "hex": hx, "icon": s["icon"], "word": s["word"]}
    seq = [cx.resolve(v, "chart_theme sequential")[0] for v in doc["sequential"]]
    Ls = [cx.lightness(h) for h in seq]
    if any(b >= a for a, b in zip(Ls, Ls[1:])):
        raise SystemExit("build_themes: chart_theme sequential: lightness must fall at every step")
    out = {
        "$description": "Colorado Startups chart theme (decision 94), built by tools/build_themes.py from "
                        "tokens/chart_theme.yaml. Series in fixed order, never cycled; neighbors alternate mark and ink "
                        "and each has a pattern, dash and marker. Light only.",
        "name": doc["name"],
        "series": series,
        "ring_max": ring,
        "pattern": {"ink": pattern_ink, "line_px": doc["pattern_line_px"], "gap_px": doc["pattern_gap_px"]},
        "chrome": {k: {"value": doc["chrome"][k], "hex": hx} for k, (hx, _) in chrome.items()},
        "status": status,
        "sequential": [{"step": v, "hex": h} for v, h in zip(doc["sequential"], seq)],
        "marks": doc["marks"],
        "type": doc["type"],
        "checks": {"minimum": doc["minimum"], "normal_minimum": doc["normal_minimum"], "visions": list(cx.B.VISIONS),
                   "neighbors": doc["neighbors"],
                   "worst": {"distance": round(worst[0], 3), "pair": worst[1], "vision": worst[2]},
                   "worst_normal": {"distance": round(normal[0], 3), "pair": normal[1]},
                   "validator": {"band": list(VALIDATOR["band"]), "chroma": VALIDATOR["chroma"]}},
    }
    line = (f"build_themes: chart theme {n} series; neighbors {worst[0]:.3f} apart at worst ({worst[1]}, {worst[2]}), "
            f"{normal[0]:.3f} in normal vision ({normal[1]}); ring of {ring}")
    return {OUT["chart"]: dumps(out)}, line


# ---- Map style ----

def map_style(cx, doc, world):
    modes = cx.m["doc"]["region_mode"]
    names = {r["id"]: r["name"] for r in world["regions"]["list"]}
    if set(doc["regions"]) != set(names) or set(names) != set(modes) - {"statewide"}:
        raise SystemExit(f"build_themes: map_style regions must be data/world.yaml's and region mode's: {sorted(names)}")

    def res(value, where):
        hx, byte = cx.resolve(value, f"map_style {where}")
        if byte != 255:
            raise SystemExit(f"build_themes: map_style {where}: no see-through map colors")
        return hx

    bm = doc["basemap"]
    areas = {k: res(bm[k], f"basemap.{k}") for k in ("land", "water", "park", "building")}
    for r, z in doc["regions"].items():
        areas[f"{r}.fill"] = res(z["fill"], f"{r}.fill")
    for k, hx in areas.items():
        if cx.lightness(hx) < BASEMAP_MIN:
            raise SystemExit(f"build_themes: map_style {k} lightness {cx.lightness(hx):.3f} is under {BASEMAP_MIN}: a light basemap")
    rl = doc["region_line"]
    if rl["casing"] != "navy":
        raise SystemExit("build_themes: map_style region_line.casing must be navy, in place of any dark casing")
    casing = res(rl["casing"], "region_line.casing")
    casing_low = min((cx.ratio(casing, hx), k) for k, hx in areas.items())
    if casing_low[0] < 3:
        raise SystemExit(f"build_themes: map_style casing on {casing_low[1]} {casing_low[0]:.2f} is under 3")
    basemap = {"land": areas["land"], "water": areas["water"], "park": areas["park"], "building": areas["building"],
               "roads": {k: {"line": res(v["line"], f"roads.{k}.line"), "edge": res(v["edge"], f"roads.{k}.edge"),
                             "width": v["width"], "edge_width": v["edge_width"]} for k, v in bm["roads"].items()},
               "rail": {"line": res(bm["rail"]["line"], "rail"), "width": bm["rail"]["width"], "dash": bm["rail"]["dash"]},
               "county_line": {"line": res(bm["county_line"]["line"], "county_line"), "width": bm["county_line"]["width"],
                               "dash": bm["county_line"]["dash"]},
               "state_line": {"line": res(bm["state_line"]["line"], "state_line"), "width": bm["state_line"]["width"]},
               "labels": {}}
    for k, lab in bm["labels"].items():
        text, halo = res(lab["text"], f"labels.{k}.text"), res(lab["halo"], f"labels.{k}.halo")
        for g, ghx in (("its halo", halo), ("the land", areas["land"])):
            if cx.ratio(text, ghx) < 4.5:
                raise SystemExit(f"build_themes: map_style labels.{k} on {g} {cx.ratio(text, ghx):.2f} is under 4.5")
        basemap["labels"][k] = {"text": text, "halo": halo, "halo_width": lab["halo_width"]}
    regions, seen, marks = {}, {"pattern": set(), "dash": set()}, {}
    lo, hi = VALIDATOR["band"]
    for r, z in doc["regions"].items():
        mode = modes[r]
        if z["fill"] != mode["region-ground"]:
            raise SystemExit(f"build_themes: map_style {r}.fill is {z['fill']}; region mode's region-ground is {mode['region-ground']}")
        if z["line"] != mode.get("map-mark"):
            raise SystemExit(f"build_themes: map_style {r}.line is {z['line']}; region mode's map-mark is {mode.get('map-mark')}")
        for field, val in (("pattern", z["pattern"]["name"]), ("dash", tuple(z["dash"]))):
            if val in seen[field]:
                raise SystemExit(f"build_themes: map_style {r}: {field} {val} repeats; each region has its own")
            seen[field].add(val)
        fill, line = areas[f"{r}.fill"], res(z["line"], f"{r}.line")
        pink, text, halo = (res(z["pattern"]["ink"], f"{r}.pattern.ink"), res(z["label"]["text"], f"{r}.label.text"),
                            res(z["label"]["halo"], f"{r}.label.halo"))
        if cx.ratio(pink, fill) < 3:
            raise SystemExit(f"build_themes: map_style {r}: pattern lines on its fill {cx.ratio(pink, fill):.2f}, under 3")
        for g, ghx in (("its halo", halo), ("its fill", fill)):
            if cx.ratio(text, ghx) < 4.5:
                raise SystemExit(f"build_themes: map_style {r}: label on {g} {cx.ratio(text, ghx):.2f} is under 4.5")
        L, C = cx.lightness(line), cx.chroma(line)
        inside = lo <= L <= hi and C >= VALIDATOR["chroma"]
        if not inside and not str(doc.get("band_exempt", {}).get(r, "")).strip():
            raise SystemExit(f"build_themes: map_style {r}: line lightness {L:.3f}, chroma {C:.3f} is outside the validator's "
                             f"band or floor, and band_exempt gives no reason")
        if inside and r in doc.get("band_exempt", {}):
            raise SystemExit(f"build_themes: map_style band_exempt names {r}, whose line is inside the band: drop it")
        marks[r] = {"oklch": [round(L, 3), round(C, 3)], "in_band": lo <= L <= hi, "over_chroma_floor": C >= VALIDATOR["chroma"],
                    "on_land": round(cx.ratio(line, areas["land"]), 2), "casing_on_land": round(cx.ratio(casing, areas["land"]), 2)}
        regions[r] = {"name": names[r], "fill": fill, "line": line, "line_step": z["line"], "casing": casing,
                      "width": rl["width"], "casing_width": rl["casing_width"], "dash": z["dash"],
                      "pattern": {"name": z["pattern"]["name"], "ink": pink, "line_width": z["pattern"]["line_width"],
                                  "gap": z["pattern"]["gap"]},
                      "label": {"text": names[r], "ink": text, "halo": halo, "halo_width": z["label"]["halo_width"]}}
    inside = [r for r, k in marks.items() if k["in_band"] and k["over_chroma_floor"]]
    out = {
        "$description": "Colorado Startups map style (decision 94), built by tools/build_themes.py from data/map-style.yaml. "
                        "A light basemap; each region a mist fill, a navy-cased line in its map mark, its own pattern, "
                        "dash and label. Light only.",
        "version": doc["meta"]["version"],
        "basemap": basemap,
        "regions": regions,
        "band_exempt": doc.get("band_exempt", {}),
        "checks": {"casing_lowest": {"ratio": round(casing_low[0], 2), "on": casing_low[1]},
                   "lightness_floor": BASEMAP_MIN, "marks": marks,
                   "validator": {"band": [lo, hi], "chroma": VALIDATOR["chroma"], "inside": sorted(inside)},
                   "separation": cx.m["separation"]["worst"]},
        "issue_41": doc["issue_41"],
    }
    line = (f"build_themes: map style {len(regions)} regions; navy casing {casing_low[0]:.2f}:1 or more on every fill "
            f"(lowest on {casing_low[1]}); lines in the validator's band {len(inside)} of {len(marks)}")
    return {OUT["map"]: dumps(out)}, line


def build(m, B, docs=None):
    """{dist path: text} for the four files, and one summary line each. docs maps PATHS keys to altered sources."""
    docs = docs or {}
    src = {k: docs[k] if k in docs else B.load(p) for k, p in PATHS.items()}
    cx = Ctx(m, B)
    files, lines = {}, []
    for made, line in (code_theme(cx, src["code"]), chart_theme(cx, src["chart"]), map_style(cx, src["map"], src["world"])):
        files.update(made)
        lines.append(line)
    return files, lines


def self_test(m, B):
    """Known-clean: today's sources pass. Known-bad: each altered copy must fail with words naming its gate.
    Returns the list of errors."""
    base = {k: B.load(p) for k, p in PATHS.items()}

    def code(d):
        return d["code"]

    def chart(d):
        return d["chart"]

    def mp(d):
        return d["map"]

    def recolor(d, key, value):  # move one chrome key to another value
        for keys in code(d)["chrome"].values():
            if key in keys:
                keys.remove(key)
        code(d)["chrome"].setdefault(value, []).append(key)

    bad = [  # (what, how to break it, words the failure must contain)
        ("a syntax color under 4.5", lambda d: code(d)["syntax"][1].update(step="aspen-gold.mark"), "is under 4.5"),
        ("see-through syntax text", lambda d: code(d)["syntax"][1].update(step="navy / 0.5"), "never see-through"),
        ("a selection too dark for the inks", lambda d: recolor(d, "editor.selectionBackground", "bluebird.glow / 0.60"), "syntax"),
        ("a chrome key listed twice", lambda d: code(d)["chrome"]["light"].append("editor.foreground"), "listed twice"),
        ("a value that is no step or role", lambda d: code(d)["chrome"].update({"#000A33": ["editorRuler.foreground"]}), "not 'step'"),
        ("a chrome pair under its min", lambda d: recolor(d, "statusBar.foreground", "aspen-gold.glow"), "statusBar.foreground on"),
        ("a dark area", lambda d: recolor(d, "editorPane.background", "bluebird.ink"), "fills an area"),
        ("a pair naming an unset key", lambda d: code(d)["text_pairs"].append(["editor.nothing", "editor.background", 3]), "not set"),
        ("chart steps that do not alternate", lambda d: chart(d)["series"][1].update(step="bluebird.mark"), "alternate"),
        ("a chart hue twice", lambda d: chart(d)["series"][2].update(step="aspen-gold.mark"), "repeats"),
        ("a chart pattern twice", lambda d: chart(d)["series"][2].update(pattern="solid"), "repeats"),
        ("chart neighbors too close", lambda d: chart(d).update(minimum=0.2), "is under 0.2"),
        ("chart minimum lowered under floor", lambda d: chart(d).update(minimum=0.05), "under the brand floor"),
        ("a chart record that drifted", lambda d: chart(d)["neighbors"]["1/2"].update(grayscale=0.5), "recorded"),
        ("a missing ring pair", lambda d: chart(d)["neighbors"].pop(f"{chart(d)['ring_max']}/1"), "each pair once"),
        ("a chart series out of the band", lambda d: (chart(d)["series"][1].update(step="hanging-lake.ink"),
                                                      chart(d)["series"][4].update(step="bluebird.mark")), "band"),
        ("status with no word", lambda d: chart(d)["status"]["danger"].pop("word"), "icon and a word"),
        ("a sequential ramp that turns back", lambda d: chart(d)["sequential"].reverse(), "lightness must fall"),
        ("a casing that is not navy", lambda d: mp(d)["region_line"].update(casing="text-dim"), "must be navy"),
        ("a region fill off region mode", lambda d: mp(d)["regions"]["fluxon-ridge"].update(fill="bluebird.mist"), "region-ground"),
        ("a region line off region mode", lambda d: mp(d)["regions"]["plasma-prairie"].update(line="red-rocks.ink"), "map-mark"),
        ("a dark basemap", lambda d: mp(d)["basemap"].update(water="bluebird.glow"), "light basemap"),
        ("a region pattern twice", lambda d: mp(d)["regions"]["fluxon-ridge"]["pattern"].update(name="dots"), "repeats"),
        ("a band exception with no reason", lambda d: mp(d)["band_exempt"].update({"photon-mountain": ""}), "gives no reason"),
        ("a stale band exception", lambda d: mp(d)["band_exempt"].update({"fluxon-ridge": "test"}), "drop it"),
        ("a region the world lacks", lambda d: mp(d)["regions"].update({"atlantis": mp(d)["regions"]["fluxon-ridge"]}), "data/world.yaml"),
    ]
    errors = []
    try:
        build(m, B, copy.deepcopy(base))
    except SystemExit as exc:
        errors.append(f"clean sources failed: {exc}")
    for what, breaks, words in bad:
        docs = copy.deepcopy(base)
        breaks(docs)
        try:
            build(m, B, docs)
            errors.append(f"{what}: passed, should fail")
        except SystemExit as exc:
            if words not in str(exc):
                errors.append(f"{what}: failed for another reason: {exc}")
    under = copy.deepcopy(m)  # a role under the floor: the floor gate, not a contrast gate, must fire
    under["roles"]["text-dim"] = "#131A33"
    try:
        build(under, B, copy.deepcopy(base))
        errors.append("a role under the navy floor: passed, should fail")
    except SystemExit as exc:
        if "navy floor" not in str(exc):
            errors.append(f"a role under the navy floor: failed for another reason: {exc}")
    return errors, len(bad) + 1
