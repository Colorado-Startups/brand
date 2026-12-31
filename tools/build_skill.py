#!/usr/bin/env python3
"""Build the brand skill for Claude sessions and its plugin (decision 87).

  python3 tools/build_skill.py              write the files below
  python3 tools/build_skill.py --check      exit 0 if every file is fresh, 1 if one is stale or a build rule fails
  python3 tools/build_skill.py --self-test  known-bad and known-clean samples, then the real build

Writes, from data/*.yaml, dist/brand.json, dist/tokens.json and dist/tokens.css:
  dist/skill/colorado-startups-brand/SKILL.md      the skill; consumers pull it at a release tag
  plugin/skills/colorado-startups-brand/SKILL.md   a byte copy, because a plugin may not load a file outside its folder
  dist/skill/CLAUDE-block.md                       the block consumer repos paste into their CLAUDE.md
  plugin/.claude-plugin/plugin.json                the plugin manifest
  .claude-plugin/marketplace.json                  the marketplace entry `colorado-startups-brand`

One definition: the navy floor's tests come from tools/check_ink.py and the franchise rule from tools/franchise_gate.py. A color that fails the floor never reaches the skill; it is named, without its
value, in a "left out" line. The build fails (exit 1) when the skill names a repo path that does not exist, runs past
MAX_LINES, holds a franchise name or a color check_ink flags, or when the region sites disagree on the joint line.

Exit: 0 written, fresh or self-test passed; 1 stale, a build rule failed or the self-test failed; 2 usage; 3 PyYAML is
missing (could not build or check), which tools/verify.sh reports as a note.
"""
import importlib.util
import json
import os
import re
import sys

sys.dont_write_bytecode = True  # importing the other tools must not leave __pycache__ in tools/

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
REPO = "Colorado-Startups/brand"
URL = "https://github.com/" + REPO
GUIDE = "https://colorado-startups.github.io/brand/"
NAME = "colorado-startups-brand"  # the skill, the plugin and the marketplace share it, as Tekton does
SKILL_DIST = f"dist/skill/{NAME}/SKILL.md"
SKILL_PLUGIN = f"plugin/skills/{NAME}/SKILL.md"
BLOCK = "dist/skill/CLAUDE-block.md"
PLUGIN_JSON = "plugin/.claude-plugin/plugin.json"
MARKET_JSON = ".claude-plugin/marketplace.json"
MAX_LINES = 400
MAX_DESCRIPTION = 1024  # the skill-creator's packaging limit for a description
HEX = re.compile(r"#[0-9A-Fa-f]{6}")

DESCRIPTION = (
    "Apply the Colorado Startups brand. Colorado is the land of light, and navy #001970 is the darkest color "
    "anywhere: no black, no near-black, no pure grey, no dark mode. It holds the palette and token roles with hex "
    "values, and the seven regions: Photon Mountain, Fluxon Ridge, Plasma Prairie, Neuron Basin, Graviton Upland, "
    "Therma Mesa and Zeolite Plateau. It also holds voice and humor rules, "
    "banned words, the four image tools, partner logos and the joint line with Colorado Compute. Load it before you "
    "write, design, build or review anything for Colorado Startups or a region. That covers a page, CSS, tokens, a "
    "post, newsletter, slide, template, card, image prompt, email or PR copy, even when the request never says brand."
)
PLUGIN_DESCRIPTION = (
    "The Colorado Startups brand as a Claude skill: the land of light, no black, the palette with its hex values, "
    "the regions, voice, banned words, the image tools and the co-brand rules, generated from the brand repo's data."
)
PRISM_TERMS = ("the Prism", "mist", "glow", "mark", "ink", "the navy point")
REGION_TERMS = ("halflings", "griffin")
CHANNEL_ORDER = ("linkedin", "slack", "luma", "newsletter")


def tool(name):
    """Import another tool in tools/ by its file path; `python3 -I` keeps tools/ off sys.path."""
    spec = importlib.util.spec_from_file_location("brand_" + name, os.path.join(HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


INK, GATE = tool("check_ink"), tool("franchise_gate")


class BuildError(Exception):
    """A source is missing a field the skill needs, or the output breaks a build rule."""


def load_yaml(rel):
    import yaml
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_json(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def cell(text):
    """One Markdown table cell: one line, pipes escaped."""
    return " ".join(str(text).split()).replace("|", "\\|")


def row(*cells):
    return "| " + " | ".join(cell(c) for c in cells) + " |"


def table(head, rows):
    return [row(*head), "|" + "---|" * len(head)] + [row(*r) for r in rows]


def short(description):
    """A token's use: the words before its first colon, else its first sentence."""
    text = " ".join(str(description or "").split())
    if ": " in text:
        return text.split(": ", 1)[0]
    return re.split(r"(?<=\.)\s", text, maxsplit=1)[0].rstrip(".")


def sentence(text):
    text = " ".join(str(text).split())
    return text if text.endswith((".", "?", "!", '"')) else text + "."


# ---- Tokens: every DTCG color in dist/tokens.json, judged by the navy floor ----

def rgb_of(value):
    """(r, g, b) of a DTCG color value: its hex, else its sRGB components."""
    if isinstance(value, dict):
        if isinstance(value.get("hex"), str) and HEX.fullmatch(value["hex"]):
            return INK.hex_rgb(value["hex"][1:])
        comps = value.get("components")
        if value.get("colorSpace", "srgb") == "srgb" and isinstance(comps, list) and len(comps) == 3:
            return tuple(round(float(c) * 255) for c in comps)
    if isinstance(value, str) and HEX.fullmatch(value):
        return INK.hex_rgb(value[1:])
    return None


def walk_colors(doc):
    """Yield (path, rgb or None, description, alias target or None) for every color token, inheriting $type."""
    def walk(node, path, typ):
        typ = node.get("$type", typ)
        if "$value" in node:
            if typ == "color":
                v = node["$value"]
                target = v[1:-1] if isinstance(v, str) and v.startswith("{") and v.endswith("}") else None
                yield path, (None if target else rgb_of(v)), node.get("$description", ""), target
            return
        for key, child in node.items():
            if not key.startswith("$") and isinstance(child, dict):
                yield from walk(child, path + (key,), typ)
    yield from walk(doc, (), None)


def css_vars(css):
    """{value in capitals: [custom property names]} from dist/tokens.css."""
    out = {}
    for name, value in re.findall(r"(--[\w-]+)\s*:\s*(#[0-9A-Fa-f]{6})\b", css):
        out.setdefault(value.upper(), []).append(name)
    return out


def css_name(path, hexv, by_value):
    """The custom property for a token: same value, and its name ends with the token's path after the group."""
    tail = "-" + "-".join(path[1:])
    found = sorted((n for n in by_value.get(hexv, []) if n.endswith(tail)), key=len)
    return found[0] if found else None


def to_hex(rgb):
    return "#%02X%02X%02X" % tuple(rgb)


def palette(doc, css, floor):
    """(groups, left_out, named_for, aliases). groups: [(group, description, rows)], a row (name, css var, hex,
    use). A token two levels inside its group is one row; a token deeper is folded into its subgroup's row, so a
    hue's four steps read as one line. left_out fail the floor; named_for are the roles named for one of them,
    such as on-night for night, which have nothing left to sit on."""
    by_value, groups, left_out, aliases = css_vars(css), {}, [], []
    for path, rgb, desc, target in walk_colors(doc):
        if target:
            aliases.append((".".join(path[1:]), target))
            continue
        if rgb is None or len(path) < 2:
            continue
        name = ".".join(path)
        if floor.failures(rgb) or rgb == (0, 0, 0):
            left_out.append(name)
            continue
        hexv = to_hex(rgb)
        groups.setdefault(path[0], []).append((path, hexv, desc, css_name(path, hexv, by_value)))
    bases = [re.compile(r"(?:^|-)" + re.escape(n.split(".")[-1]) + r"(?:-|$)") for n in left_out]
    named_for = []
    for group in groups:
        keep = []
        for tok in groups[group]:
            (named_for if any(b.search(tok[0][-1]) for b in bases) else keep).append(tok)
        groups[group] = keep
    named_for = [".".join(t[0]) for t in named_for]
    out = []
    for group, toks in groups.items():
        rows, folded = [], {}
        for path, hexv, desc, var in toks:
            if len(path) == 2:
                rows.append((path[1], var or "", hexv, short(desc)))
            else:
                folded.setdefault(path[1], []).append((".".join(path[2:]), hexv, var))
        for sub, items in folded.items():
            vars_ = [v for _, _, v in items]
            prefix = vars_[0] if all(vars_) else ""
            for v in vars_[1:]:
                while not v.startswith(prefix):
                    prefix = prefix[:-1]
            listing = ", ".join(f"{n} `{h}`" for n, h, _ in items)
            rows.append((sub, prefix + "*" if prefix.endswith("-") else "", "", listing))
        node = doc.get(group, {})
        out.append((group, short(node.get("$description", "")) if isinstance(node, dict) else "", rows))
    return out, left_out, named_for, aliases


def contrast_pairs(doc):
    """The recorded role contrast pairs in $extensions: a list since the light-only tokens (decision 80), or the
    older {"light": [...]} form."""
    for ext in (doc.get("$extensions") or {}).values():
        c = ext.get("contrast") if isinstance(ext, dict) else None
        if isinstance(c, list):
            return c
        if isinstance(c, dict):
            return c.get("light") or []
    return []


def matrix_pairs(doc):
    """How many spectrum pairs the token builder's contrast matrix checks (decision 80); 0 if none."""
    for ext in (doc.get("$extensions") or {}).values():
        ratios = ((ext.get("matrix") or {}).get("ratios") if isinstance(ext, dict) else None) or {}
        if ratios:
            return sum(len(row) for row in ratios.values())
    return 0


def region_modes(doc):
    """Region mode tokens (decision 80): [(name, css var, statewide target, {region: target})] for every alias token
    whose $extensions carry modes. Their targets are token paths such as spectrum.navy."""
    out = []
    for group, node in doc.items():
        if group.startswith("$") or not isinstance(node, dict):
            continue
        for name, tok in node.items():
            if name.startswith("$") or not isinstance(tok, dict) or not isinstance(tok.get("$value"), str):
                continue
            for ext in (tok.get("$extensions") or {}).values():
                if isinstance(ext, dict) and isinstance(ext.get("modes"), dict):
                    out.append((name, ext.get("css", ""), tok["$value"].strip("{}"),
                                {r: v.strip("{}") for r, v in ext["modes"].items()}))
    return out


def deprecated_tokens(doc):
    """{group.name: reason} for every token with $deprecated (DTCG 2025.10)."""
    out = {}
    for group, node in doc.items():
        if group.startswith("$") or not isinstance(node, dict):
            continue
        for name, tok in node.items():
            if isinstance(tok, dict) and tok.get("$deprecated"):
                out[f"{group}.{name}"] = tok["$deprecated"] if isinstance(tok["$deprecated"], str) else ""
    return out


def step_var(target):
    """'spectrum.aspen-gold.glow' -> '--cs-aspen-gold-glow', the custom property tokens.css gives a spectrum step."""
    parts = target.split(".")
    return "--cs-" + "-".join(parts[1:]) if parts[0] == "spectrum" else target


# ---- The skill ----

def glossary(brand, terms):
    found = {g["term"]: g["means"] for g in brand["words"]["glossary"]}
    missing = [t for t in terms if t not in found]
    if missing:
        raise BuildError(f"dist/brand.json words.glossary has no term {missing}")
    return [(t, found[t]) for t in terms]


def joint_line(arch):
    lines = {n["joint_line"] for n in arch["nodes"] if n.get("joint_line")}
    if len(lines) != 1:
        raise BuildError(f"data/architecture.yaml: the regions carry {len(lines)} joint lines, not one: {sorted(lines)}")
    return lines.pop()


def skill_text(src):
    s, v, w, a, words = src["strategy"], src["voice"], src["world"], src["architecture"], src["words"]
    brand, tokens, floor = src["brand"], src["tokens"], src["floor"]
    idea, navy = s["idea"], to_hex(floor.navy_rgb)
    regions = w["regions"]["list"]
    nodes = {n["id"]: n for n in a["nodes"]}
    lockups = a["lockups"]
    joint = joint_line(a)
    groups, left_out, named_for, aliases = palette(tokens, src["css"], floor)
    modes, gone = region_modes(tokens), deprecated_tokens(tokens)
    aliases = [(o, t) for o, t in aliases if o not in {m[0] for m in modes}]
    groups = [(g, d, [r for r in rows if f"{g}.{r[0]}" not in gone]) for g, d, rows in groups]
    towns = {x["id"]: x["name"] for x in w["towns"]["list"]}
    pairs, matrix = contrast_pairs(tokens), matrix_pairs(tokens)
    raster = sorted(e for e in INK.SCANNERS if e in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".webm", ".mp4"))
    L = []
    add = L.append

    add("---")
    add(f"name: {NAME}")
    add("description: " + json.dumps(DESCRIPTION, ensure_ascii=False))
    add("---")
    add("")
    add(f"<!-- Generated by tools/build_skill.py in {REPO} from data/, dist/brand.json and dist/tokens.json. "
        "Do not edit: change the source there and rerun the tool. -->")
    add("")
    add("# Colorado Startups brand")
    add("")
    add(f"The brand has one source, the public repo [{REPO}]({URL}), and this skill is generated from it. "
        "Where this skill, another repo or a memory disagrees with that repo, the repo wins. "
        "Fix the copy, never the source. Paths below are paths in the brand repo.")
    add("")
    add("Each rule says why, so you can apply it to cases it does not name. "
        "When a rule and a request conflict, say so and follow the rule.")
    add("")

    add("## The idea")
    add("")
    L += table(("Use", "Line"), [
        ("Core idea", idea["core"]),
        ("Line of copy", f'"{idea["copy_line"]["text"]}" {idea["copy_line"]["rule"]}'),
        ("Proof line", f'"{idea["proof_line"]}" {sentence(idea["proof_line_basis"]["text"])}'),
        ("On black", f'"{idea["on_black"]}" {idea["on_black_rule"]}'),
        ("Never", idea["never"]),
    ])
    add("")
    add("The six \"state of\" pillars, each with its Prism hue and real Colorado proof (`data/strategy.yaml` `state_of`):")
    add("")
    L += table(("Pillar", "Hue", "Proof"), [
        (f'{p["emoji"]} {p["name"]}', p["hue"], p["proof"][0]["text"] + (" (an aim)" if p.get("status") == "aim" else ""))
        for p in s["state_of"]["pillars"]])
    add("")

    add("## No black: the navy floor")
    add("")
    add(f"Navy `{navy}` (State Blue) is the darkest color anywhere: in code, tokens, images, video, print and merch "
        "(decision 68). Grounds are light, and there is no dark mode, no theme toggle and no dark-scheme media query "
        "(decision 69). Black is where the light isn't, so the brand leaves it out.")
    add("")
    add("`tools/check_ink.py` holds the rule; these numbers are read from it (decision 79):")
    add("")
    (deep1, deep1c), (deep2, deep2c) = INK.DEEP
    L += table(("Test", "Banned"), [
        ("1. The floor", f"OKLCH lightness under {floor.L - INK.FLOOR_SLACK:.3f} (navy's {floor.L:.3f}, less "
                         f"{INK.FLOOR_SLACK} for rounding), or WCAG luminance under navy's {floor.Y:.4f}"),
        ("2. Deep colors are colors", f"Lightness under {deep1:.2f} with chroma under {deep1c:.2f}; {deep1:.2f} to "
                                      f"{deep2:.2f} with chroma under {deep2c:.2f}. Navy's chroma is {floor.C:.3f}"),
        ("3. Nothing is a pure grey", f"Any color but white with chroma under {INK.GREY_MIN}; under lightness "
                                      f"{INK.GREY_DARK[0]:.2f}, chroma under {INK.GREY_DARK[1]:.2f}"),
        ("By name or alpha", "Black by name or at any alpha (a color is judged opaque, so a faint black shadow is "
                             "still black), SVG black paint, Tailwind black and dark-grey classes, dark-scheme selectors"),
    ])
    add("")
    L += table(("Where black used to go", "Now (plan section 6)"), [
        ("Text, icons, strokes", "Navy, or a hue's ink or mark step. Set base text and SVG fill to navy, so nothing "
                                 "falls back to the browser's default"),
        ("Backgrounds", "White or a mist. A glow fills a band or card under navy text. Navy and inks fill only "
                        "controls: buttons, chips, badges, keylines"),
        ("Shadows", "Navy at 8 to 16% alpha, or a colored glow. Light casts color"),
        ("Text on art", "A light plate: white at 80 to 90% under navy text. A picture behind text has a mean "
                        "lightness of 0.70 or more; darker art sits in a frame with its text beside it"),
        ("Gradients", "Mist to glow inside one hue, or the seven glows in spectral order"),
        ("Photos, paintings, clips", "The navy point: tones under lightness 0.30 lift to just above navy before "
                                     "encoding; lighter tones never change"),
        ("Pages", "`color-scheme: only light`, so no browser darkens a page; email carries the same meta tag"),
        ("Diagrams", "Mermaid blocks carry a brand init: navy lines and text, mist and glow fills"),
        ("QR codes, print, merch", "Navy modules on white. Navy prints as PMS 2748 C, never black ink alone"),
        ("Emoji", "No black glyphs in brand copy"),
        ("Social and site avatars", "Use opaque light-ground `dist/templates/square-512.png` for LinkedIn, GitHub and Slack; transparent `dist/logo/` PNGs keep white RGB behind zero alpha so no converter flattens to black"),
        ("The one exception", "A partner's own logo, shown as sent on a white plate (decision 75)"),
    ])
    add("")
    exts = ", ".join(sorted(e for e in INK.SCANNERS if e not in raster))
    L += table(("Test it", "How"), [
        ("In the brand repo", "`python3 -I tools/check_ink.py` warns; add `--block` to exit 1 on a finding"),
        ("Another repo or a built site", "From a brand checkout at your pinned tag: `python3 -I tools/check_ink.py "
                                         "--dir <folder> --block`"),
        ("One color", "Write it into a scratch `.css` file and run `--dir` on that file's folder"),
        ("File types read", exts + ". In Markdown only code spans and fences are read, so prose about color is safe"),
        ("Pixels", "Raster check (`--raster --block`) tests every shipped image; `grade_clips.py --check` tests video frames; `check_glb.py` tests 3D texels (decisions 82, 92, 93)"),
        ("Exceptions", "`tools/check_ink_exempt.json`, each with its reason; `--check-exempt` keeps the list honest"),
    ])
    add("")

    add("## Palette and roles")
    add("")
    add(f"Read from `dist/tokens.json` ({short(tokens.get('$description', ''))}). The token file wins on every hex. "
        "Use the custom property from `dist/tokens.css`, never a pasted hex, so one change reaches every page.")
    for group, desc, rows in groups:
        add("")
        add(f"**{group}**" + (f": {desc}." if desc else ""))
        add("")
        L += table(("Token", "CSS", "Hex", "Use"), [(n, f"`{c}`" if c else "", f"`{h}`" if h else "", u)
                                                   for n, c, h, u in rows])
    if aliases:
        add("")
        add("Old names that still resolve: " + ", ".join(f"`{o}` to `{t}`" for o, t in aliases) + ".")
    if gone:
        reasons = sorted({r for r in gone.values() if r})
        add("")
        add("Deprecated, kept with light values so old code still renders; never use them in new code: "
            + ", ".join(f"`{n}`" for n in gone) + "." + (" " + " ".join(reasons) if reasons else ""))
    if modes:
        regions_in = list(modes[0][3])
        add("")
        add('Region mode: inside an element with `data-region="<region>"` these take the region\'s values; '
            "elsewhere they hold the statewide ones. Text on the fill takes `--cs-on-region-fill`.")
        add("")
        L += table(("CSS", "Statewide", *regions_in),
                   [(f"`{css}`", f"`{step_var(base)}`", *(f"`{step_var(per[r])}`" for r in regions_in))
                    for _, css, base, per in modes])
    if left_out:
        add("")
        add("Left out because they fail the navy floor: " + ", ".join(f"`{n}`" for n in left_out) + "."
            + (" Left out with them, because each is named for one of them and has nothing left to sit on: "
               + ", ".join(f"`{n}`" for n in named_for) + "." if named_for else "")
            + " The tokens unit (plan unit U10) removes or flips them. Never use them.")
    add("")
    add(f"Contrast: {len(pairs)} role pairs are recorded in `dist/tokens.json`"
        + (f", with a matrix of {matrix} spectrum pairs (every ink and mark on every light ground)" if matrix else "")
        + ", and the token builder fails any pair under its minimum. Text needs 4.5:1; large text and UI parts "
        "need 3:1 (WCAG 2.2). "
        "Hue never carries meaning alone: pair it with a word, an icon or a pattern.")
    add("")
    L += table(("Word", "Means"), glossary(brand, PRISM_TERMS))
    add("")
    L += table(("Type role", "Family", "Use"), [(t["role"], t["family"], t["use"]) for t in brand["type"]])
    add("")

    add("## Regions")
    add("")
    add(sentence(w["regions"]["rule"].split(". ")[0]) + " The regions and their towns are equals: no hub, "
        "headquarters or hall (decision 58).")
    add("")
    L += table(("Region", "Site", "Where", "Meaning", "Symbol and logo", "Theme", "Slice"), [
        (r["name"], (r.get("site") or nodes.get(f"region-{r['id']}", {}).get("site") or "none yet").split("//")[-1], r["plain_label"], r["meaning"], nodes[f"region-{r['id']}"]["logo"], r["theme"],
         r["slice_label"] + " (" + ", ".join(f"`{x}`" for x in r["slice"]) + ")") for r in regions])
    add("")
    for r in regions:
        facts = ", ".join(i["name"] for i in r["industries"])
        places = ", ".join(p["name"] for p in r["places"])
        held = (f" On hold, so on the map with no art, crest or lore: {', '.join(towns[t] for t in r['on_hold'])}."
                if r.get("on_hold") else "")
        add(f"- {r['name']} leads with real Colorado. Industries: {facts}. Places: {places}.{held}")
    stems = sorted({x for r in regions for x in r["slice"]})
    found = {x for x in stems for g, _, rows in groups for n, *_ in rows if n == x or n.startswith(x + "-")}
    if set(stems) - found:
        add(f"- Slice hexes: no token named {', '.join(f'`{x}`' for x in stems if x not in found)} in "
            "`dist/tokens.json` yet. Until the tokens unit (U10) ships them, section 6 of "
            "`docs/brand-update/plan-r4.md` holds the approved values, and the `region-*` roles above still carry "
            "the older stone colors.")
    parts = {p["id"]: p["rule"] for p in w["crests"]["parts"]}
    add(f"- Crest frame: {cell(parts['rim'])}")
    add(f"- Crest charges: {cell(parts['charge'])}")
    for term, means in glossary(brand, REGION_TERMS):
        add(f"- {term}: {cell(means)}")
    add("")

    add("## Voice")
    add("")
    L += table(("Trait", "Means"), [(t["name"], t["means"]) for t in brand["voice"]["traits"]])
    add("")
    L += table(("Channel", "Register", "Note"), [(c["label"], c["register"], c["note"]) for c in brand["voice"]["channels"]])
    add("")
    add("Social copy and the humor rules (`data/voice.yaml` `social.rules`):")
    add("")
    for r in v["social"]["rules"]:
        add(f"- {cell(r['rule'])}")
    add("")
    add(f'Greeting: "{brand["voice"]["greeting"]}" Closing, for big moments only: "{brand["voice"]["closing"]}"')
    add("")
    items = {b["id"]: b["text"] for b in v["boilerplates"]["items"]}
    add(f"Boilerplate, short: {items['short']}")
    add("")
    add(f"Add the light line: {items['light']}")
    add("")
    add("One example post a channel; the 20 are in `data/voice.yaml` `social.posts`. Fill every {brace} with a real "
        "name and its source before posting.")
    add("")
    posts = {}
    for p in v["social"]["posts"]:
        posts.setdefault(p["channel"], p)
    for ch in CHANNEL_ORDER:
        if ch in posts:
            add(f"> **{ch}**: {cell(posts[ch]['text'])}")
            add("")
    keepers = w["keepers"]
    add(sentence(keepers["disclosure_rule"].split(". ")[0]))
    add("")
    L += table(("Keeper", "Title", "Disclosure, word for word"), [(k["name"], k["title"], k["disclosure"]) for k in keepers["list"]])
    add("")

    add("## Words to keep out")
    add("")
    for rule in brand["words"]["style"]:
        add(f"- {cell(rule)}")
    add(f"- Off-limits topics: {' '.join(sentence(t) for t in words['off_limits_topics']['topics'])}")
    seat = words["banned_seat_words"]
    add(f"- Seat words ({cell(seat['scope'].split('. ')[0])}): {', '.join(seat['words'])}.")
    add(f"- Franchise names: {len(words['never'])} are listed in `data/words.yaml` `never`, and none goes into a "
        "shipped file or site (decision 70). Art prompts may name their references. Say it in generic words: "
        + "; ".join(f["generic"] for f in words["franchises"]["items"]) + ". Check with `python3 -I "
        "tools/franchise_gate.py --dir <folder>`.")
    add("")

    add("## Images: four tools")
    add("")
    add("Every new maintainer still comes from FLUX 3 Image Klein (decision 159; historical stills used FIBO 2.0), "
        "video from LTX-V 2.5, 3D from Meshy and animation from Rive (decision 73); external contributors may edit "
        "stills with Apache-2.0 `Qwen/Qwen-Image-Edit` (decision 100) or Gemini Image Generation (decision 101).")
    add("")
    L += table(("Kind", "Tool", "In this repo"), [
        ("Stills, crests, icons, paintings", "FLUX 3 Image Klein (going forward), FIBO 2.0 (historical/fallback), `Qwen/Qwen-Image-Edit`, or Gemini Image Generation",
         "`art/render/flux3_klein.py`, `art/render/fibo_cards.py`, and `art/render/solarpunk-cover-master.png`"),
        ("Video loops", "LTX-V 2.5", "`art/render/ltx_clips.py`; `art/motion.md` for the motion rules"),
        ("3D models", "Meshy", "Image to 3D from a maintainer still (decision 74)"),
        ("Animation", "Rive", "Animation only; 11 `.riv` scenes (7 crests, 3 keepers, Golden hero) in `dist/rive/` (decisions 117, 121)"),
    ])
    add("")
    add("- Still code, not images: layout, type, swatches, data charts, diagrams, maps drawn from data, the 3D viewer, "
        "real photographs and the finishing steps on a model-made image. No SVG or code-drawn art.")
    add("- Every model-made image and clip carries its AI-made label in its metadata, keeps its provenance, and is "
        "never used to train a model (`art/LICENSES.md`).")
    add("- Feed a model only images the brand holds the rights to: its own art and public-domain, CC0 or CC BY "
        "photos, never franchise art. No model ever draws a real person; real people appear only in real photos, "
        "with consent.")
    add("- Every painting starts from a real photo of a real Colorado landmark, which stays recognisable "
        "(`art/DIRECTION.md`). Renders run on the free lanes in `art/LICENSES.md`, after Paul's yes.")
    add("")

    add("## Partners, the State and the joint line")
    add("")
    cc = lockups["colorado-compute"]
    add(f'- On every region site: "{joint}" In type only, Colorado Startups first, marks never merged '
        "(decision 76). " + cell(cc["fixed_order"][1]))
    add(f"- {cell(lockups['sponsor']['color'])}")
    for rule in lockups["sponsor"]["never"]:
        add(f"- Never {cell(sentence(rule[0].lower() + rule[1:]))}")
    add(f'- Region lockup: "{lockups["region"]["pattern"]}", as in "{lockups["region"]["example"]}". '
        "The master name always comes first.")
    add(f'- A project\'s endorsement line reads "{lockups["endorsement"]["line"]}", word for word.')
    add("- On State pages, never: " + "; ".join(brand["color"]["never"]) + ".")
    add("- Colorado Compute is its own organization; never call the two a coalition.")
    add("")

    add("## Where each file lives")
    add("")
    L += table(("Path", "Holds"), [
        ("`data/strategy.yaml`", "The idea, the six pillars, purpose to promise, audiences, messaging"),
        ("`data/voice.yaml`", "Traits, tone by channel, social rules, the 20 example posts, boilerplates, glossary"),
        ("`data/words.yaml`", "Banned franchise/seat words, off-limits topics, style rules"),
        ("`data/world.yaml`", "Regions, towns, real places, crests, keepers"),
        ("`data/architecture.yaml`", "The brand tree, every lockup, the joint line, naming rules"),
        ("`tokens/brand_tokens.yaml`", "The token source; `dist/tokens.css` and `dist/tokens.json` are built from it"),
        ("`dist/brand.json`", "The guide's data, with every `dist/` file and its sha256"),
        ("`dist/logo/`, `dist/crests/`", "The logo tiers, region crests, and `crests/ascent/` L0-L5 founder ascent SVG crest badges (decisions 131 and 143)"),
        ("`dist/regions/`, `dist/places/`", "Region hero paintings and the five Solarpunk Frontier place paintings"),
        ("`dist/photos/`", "Real Colorado photography with credits"),
        ("`dist/templates/`, `dist/lockups/`", "Event, slide, social, sponsor and partner artwork"),
        ("`dist/icons/`, `dist/favicons/`, `dist/emoji/`, `dist/channels/`", "Icons, favicons, Slack emoji and channel avatars"),
        ("`dist/clips/`, `dist/rive/`", "Ambient video loops, Rive scenes, posters and provenance sidecars"),
        ("`dist/3d/`", "Meshy 3D crest models and poster stills"),
        ("`art/DIRECTION.md`, `art/LICENSES.md`", "Art direction; models, lanes and their duties"),
        ("`decisions.md`", "Every call: who made it, when, why and how to reverse it"),
        ("`tools/check_ink.py`, `tools/franchise_gate.py`", "The checks; `tools/verify.sh` runs them all"),
        ("`tools/build_skill.py`", "Builds this skill and its plugin"),
        (GUIDE, "The interactive brand guide, public"),
    ])
    add("")

    add("## Before you ship")
    add("")
    os_strat = src["strategy"]["open_state"]
    os_voice = src["voice"]["site_words"]["open_state"]
    for step in (
        "Every color comes from a token, and the navy floor check passes with `--block`.",
        "No franchise name in a shipped file.",
        f"Write in plain, direct founder-to-founder English; {os_strat['anchor']} Use `{os_strat['light_side']['short_label']}` / `{os_strat['dark_side']['short_label']}` in short UI labels and `{os_strat['light_side']['full_label']}` / `{os_strat['dark_side']['full_label']}` on first mention and callouts (decision 157). Never say we support the Dark Side; use `{os_voice['dark_nudge']}` and exclude {', '.join(f'`{p}`' for p in os_strat['legal_exclusion'])} (`{'` / `'.join(os_voice['legal_pages_labels'])}` only).",
        "No one but you sees your data; keep detailed policy notes in `/privacy/` and engineering docs, not product banners.",
        "Every image came from one of the four tools and carries its AI-made label.",
        "Every keeper is named as a Hero Agent, with its disclosure.",
        "Partner logos are shown as sent; region sites carry the joint line.",
    ):
        add(f"- [ ] {step}")
    return "\n".join(L) + "\n"


def block_text(src):
    idea, joint = src["strategy"]["idea"], joint_line(src["architecture"])
    navy = to_hex(src["floor"].navy_rgb)
    settings = {
        "extraKnownMarketplaces": {NAME: {"source": {"source": "github", "repo": REPO}, "autoUpdate": True}},
        "enabledPlugins": {f"{NAME}@{NAME}": True},
    }
    L = [
        f"<!-- Generated by tools/build_skill.py in {REPO}. Paste it into AGENTS.md (or CLAUDE.md) as is, markers included. "
        "To change it, change the brand repo and rerun the tool there; never edit the pasted copy. -->",
        f"<!-- {NAME}:start -->",
        "## Brand",
        "",
        f"The brand has one source, [{REPO}]({URL}). Where this repo disagrees with it on anything brand, "
        "the brand repo wins: fix the copy here, never the source.",
        "",
    ]
    L += table(("Rule", "What it means here"), [
        ("The land of light", f"{idea['core']} Navy `{navy}` is the darkest color anywhere: no black, no near-black, "
                              "no pure grey, light grounds only, no dark mode"),
        ("Test colors", f"From this repo's root, with {REPO} checked out at the tag this repo pins: "
                        "`python3 -I <brand checkout>/tools/check_ink.py --dir . --block`"),
        ("Words", "Plain, founder-to-founder English (non-blocking). Humor lands the point and never mocks the brand or a member. "
                  "No franchise name in a shipped file: `python3 -I <brand checkout>/tools/franchise_gate.py --dir .`"),
        ("Images", "FLUX 3 Image Klein (new maintainer stills), FIBO 2.0 (historical), Apache-2.0 Qwen-Image-Edit, or Gemini Image Generation stills, LTX-V 2.5 video, Meshy 3D, Rive"),
        ("Partners", f'A partner\'s logo as sent, the one place black may appear. Region sites carry "{joint}"'),
        ("The skill", f"Every rule with its hex values is the `{NAME}` skill. Install it with `/plugin marketplace "
                      f"add {REPO}`, then `/plugin install {NAME}@{NAME}`; on Claude Code 2.1.275 or later, "
                      f"`/plugin install {NAME} --marketplace {REPO}` does both. Or commit the settings below"),
    ])
    L += ["", "Merge these two keys into `.claude/settings.json`:", "", "```json", json.dumps(settings, indent=2), "```", f"<!-- {NAME}:end -->"]
    return "\n".join(L) + "\n"


def plugin_json():
    return {
        "name": NAME,
        "displayName": "Colorado Startups brand",
        "description": PLUGIN_DESCRIPTION,
        "author": {"name": "Colorado Startups", "url": "https://github.com/Colorado-Startups"},
        "homepage": GUIDE,
        "repository": URL,
        "license": "CC0-1.0",
        "keywords": ["brand", "design-tokens", "voice", "accessibility"],
    }


def market_json():
    return {
        "name": NAME,
        "description": PLUGIN_DESCRIPTION,
        "owner": {"name": "Colorado Startups", "url": "https://github.com/Colorado-Startups"},
        "plugins": [{"name": NAME, "source": "./plugin", "description": PLUGIN_DESCRIPTION}],
    }


def dumps(obj):
    return json.dumps(obj, indent=2, ensure_ascii=False) + "\n"


# ---- Build rules: each returns a list of problems ----

def repo_paths(text, root=ROOT, planned=()):
    """Paths into the repo that a code span names and that do not exist. Only a token whose first segment is a
    top-level entry of the repo counts, so `Colorado-Startups/brand` and `<folder>` are not paths."""
    tops = set(os.listdir(root)) | {p.split("/")[0] for p in planned}
    bad = []
    for span in re.findall(r"`([^`\n]+)`", text):
        for token in span.split():
            token = token.strip("\"'(),;:")
            if "<" in token or "*" in token or "{" in token or token.startswith(("-", "http")):
                continue
            first = token.split("/")[0]
            if first in tops and ("/" in token or "." in token) and token not in planned:
                if not os.path.exists(os.path.join(root, token.rstrip("/"))):
                    bad.append(token)
    return sorted(set(bad))


def rule_problems(text, ext, root=ROOT, planned=(), max_lines=MAX_LINES):
    floor = INK.Floor(INK.read_navy(ROOT))
    out = []
    lines = text.split("\n")
    if len(lines) - 1 > max_lines:
        out.append(f"{len(lines) - 1} lines, over {max_lines}")
    view = INK.code_only(lines) if ext == ".md" else lines
    for n, line in enumerate(view, 1):
        for rule, token, _ in INK.scan_line(line, floor, ext):
            out.append(f"line {n}: check_ink {rule}: {token}")
    hit = GATE.rule().search(text)
    if hit:
        out.append(f"franchise name: {hit.group(0)}")
    out += [f"names a path that does not exist: {p}" for p in repo_paths(text, root, planned)]
    return out


def frontmatter_problems(text):
    m = re.match(r"---\nname: (.+)\ndescription: (.+)\n---\n", text)
    if not m:
        return ["no name and description frontmatter"]
    out = []
    if m.group(1) != NAME:
        out.append(f"name {m.group(1)} is not {NAME}")
    desc = json.loads(m.group(2))
    if len(desc) > MAX_DESCRIPTION or "<" in desc or ">" in desc:
        out.append("description is over 1024 characters or holds an angle bracket")
    return out


def sources():
    import yaml  # noqa: F401  (raises ImportError for main to report)
    src = {k: load_yaml(f"data/{k}.yaml") for k in ("strategy", "voice", "world", "architecture", "words")}
    src.update(brand=load_json("dist/brand.json"), tokens=load_json("dist/tokens.json"), css=read("dist/tokens.css"),
               floor=INK.Floor(INK.read_navy(ROOT)))
    return src


def outputs(src):
    """{repo path: text} for every file this tool owns, after the build rules pass."""
    try:
        skill, block = skill_text(src), block_text(src)
    except (KeyError, IndexError, TypeError) as exc:
        raise BuildError(f"a source is missing a field the skill reads: {exc!r}")
    files = {SKILL_DIST: skill, SKILL_PLUGIN: skill, BLOCK: block,
             PLUGIN_JSON: dumps(plugin_json()), MARKET_JSON: dumps(market_json())}
    planned = tuple(files)
    problems = [f"{SKILL_DIST}: {p}" for p in frontmatter_problems(skill) + rule_problems(skill, ".md", planned=planned)]
    problems += [f"{BLOCK}: {p}" for p in rule_problems(block, ".md", planned=planned, max_lines=40)]
    for rel in (PLUGIN_JSON, MARKET_JSON):
        problems += [f"{rel}: {p}" for p in rule_problems(files[rel], ".json", planned=planned)]
    if problems:
        raise BuildError("; ".join(problems))
    return files


# ---- Self-test ----

def self_test():
    failures = []

    def expect(name, ok):
        if not ok:
            failures.append(name)

    floor = INK.Floor(INK.read_navy(ROOT))
    under = "#00" + "0A33"  # a night value under the floor, built here so no gate reads it in this file
    doc = {
        "$description": "Sample tokens.",
        "color": {"$type": "color",
                  "text": {"$value": {"hex": "#001970"}, "$description": "Body text: navy."},
                  "night": {"$value": {"hex": under}, "$description": "Dark band: gone."},
                  "on-night": {"$value": {"hex": "#FFFFFF"}, "$description": "Text on the dark band."},
                  "old": {"$value": "{color.text}"}},
        "spectrum": {"$type": "color", "$description": "Seven hues: four steps each.",
                     "red-rocks": {"mist": {"$value": {"colorSpace": "srgb", "components": [0.99608, 0.93725, 0.93725]}},
                                   "ink": {"$value": {"hex": "#C3002F"}}}},
    }
    css = ":root { --c-text: #001970; --cs-red-rocks-mist: #FEEFEF; --cs-red-rocks-ink: #C3002F; }"
    groups, left_out, named_for, aliases = palette(doc, css, floor)
    rows = {g: r for g, _, r in groups}
    expect("palette keeps a clean role with its CSS name", rows.get("color") == [("text", "--c-text", "#001970", "Body text")])
    expect("palette leaves out a color under the floor, by name", left_out == ["color.night"])
    expect("palette leaves out a role named for it", named_for == ["color.on-night"] and "on-night" not in str(groups))
    expect("palette reads aliases", aliases == [("old", "color.text")])
    expect("palette folds a hue's steps into one row from hex or components",
           rows.get("spectrum") == [("red-rocks", "--cs-red-rocks-*", "", "mist `#FEEFEF`, ink `#C3002F`")])
    ext = "org.example"
    light_only = {  # the shape the light-only token builder writes (decision 80)
        "color": {"$type": "color", "night": {"$value": {"hex": "#EBF5FE"}, "$deprecated": "Removed in v6.0.0."}},
        "region": {"$type": "color", "region-fill": {"$value": "{spectrum.navy}", "$extensions": {ext: {
            "css": "--cs-region-fill", "modes": {"fluxon-ridge": "{spectrum.bluebird.glow}"}}}}},
        "$extensions": {ext: {"contrast": [{"fg": "text", "bg": "ground"}], "matrix": {"ratios": {"navy": {"light": 15.29, "stone": 12.49}}}}},
    }
    expect("contrast reads the list form and the older light form",
           len(contrast_pairs(light_only)) == 1 and contrast_pairs({"$extensions": {ext: {"contrast": {"light": [1, 2]}}}}) == [1, 2])
    expect("the matrix's pairs are counted", matrix_pairs(light_only) == 2 and matrix_pairs(doc) == 0)
    expect("region mode is read with its CSS name and each region's step",
           region_modes(light_only) == [("region-fill", "--cs-region-fill", "spectrum.navy", {"fluxon-ridge": "spectrum.bluebird.glow"})]
           and step_var("spectrum.bluebird.glow") == "--cs-bluebird-glow" and region_modes(doc) == [])
    expect("deprecated tokens are read with their reason", deprecated_tokens(light_only) == {"color.night": "Removed in v6.0.0."})

    planned = (SKILL_DIST,)
    expect("a missing repo path is caught", repo_paths("run `tools/no_such_tool.py --dir x`", planned=planned) == ["tools/no_such_tool.py"])
    expect("real paths, planned outputs, repo slugs and placeholders pass",
           repo_paths(f"`tools/check_ink.py` `{SKILL_DIST}` `{REPO}` `--dir <folder>` `data/`", planned=planned) == [])
    _, _, hits, _ = GATE.words_list()
    bad = {"a color under the floor": f"Use `{under}` here.", "a franchise name": hits[0],
           "too many lines": "x\n" * (MAX_LINES + 1)}
    for name, sample in bad.items():
        expect(f"rules catch {name}", rule_problems(sample + "\n", ".md") != [])
    expect("rules pass clean text", rule_problems("Navy `#001970` on white, 3–5 pages. See `tools/check_ink.py`.\n", ".md") == [])
    expect("prose about color is not code", rule_problems(f"Prose may say {under} without a code span.\n", ".md") == [])
    expect("frontmatter rule catches a wrong name", frontmatter_problems('---\nname: other\ndescription: "x"\n---\n') != [])

    try:
        src = sources()
    except ImportError:
        print("build_skill self-test: PyYAML is missing; the samples ran, the real build could not", file=sys.stderr)
        return 3 if not failures else 1
    try:
        files = outputs(src)
        skill = files[SKILL_DIST]
        expect("the real skill is under the line budget", skill.count("\n") <= MAX_LINES)
        expect("the plugin copy is byte for byte the skill", files[SKILL_PLUGIN] == skill)
        expect("the real skill names navy and every region",
               "`#001970`" in skill and all(r["name"] in skill for r in src["world"]["regions"]["list"]))
        expect("every region site in architecture.yaml has its bare domain in the skill",
               all(n["site"].split("//")[-1] in skill for n in src["architecture"]["nodes"]
                   if n["id"].startswith("region-") and n.get("site")))
        expect("the real skill holds no color the floor bans",
               all(not floor.failures(INK.hex_rgb(h[1:])) for h in HEX.findall(skill)))
        expect("the block names the source and the plugin", URL in files[BLOCK] and f"{NAME}@{NAME}" in files[BLOCK])
    except BuildError as exc:
        failures.append(f"the real build: {exc}")
    if failures:
        print("build_skill self-test: FAIL: " + "; ".join(failures))
        return 1
    print(f"build_skill self-test: pass ({skill.count(chr(10))} skill lines)")
    return 0


def main(argv):
    args = argv[1:]
    if args == ["--self-test"]:
        return self_test()
    if args not in ([], ["--check"]):
        print(__doc__, file=sys.stderr)
        return 2
    try:
        files = outputs(sources())
    except ImportError:
        print("build_skill: PyYAML is missing; could not build or check", file=sys.stderr)
        return 3
    except BuildError as exc:
        print(f"build_skill: {exc}")
        return 1
    stale = 0
    for rel, text in files.items():
        path = os.path.join(ROOT, rel)
        if args:
            fresh = os.path.exists(path) and read(rel) == text
            print(f"build_skill: {rel} is " + ("fresh" if fresh else "stale; rerun python3 tools/build_skill.py"))
            stale += not fresh
        else:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            print(f"build_skill: wrote {rel} ({text.count(chr(10))} lines)")
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
