#!/usr/bin/env python3
"""Judge the rendered audit's colors with tools/check_ink.py's own rules (unit U14).

audit.mjs collects every color a browser paints on the built site, with its selector, into colors.json. This
adapter adds no color test of its own: each color goes through check_ink.scan_line, the function that reads source
text, so the navy floor keeps one definition (decision 79). Alpha is ignored there, as in check_ink: a black shadow
at 10% is still black. It adds three page rules that text cannot show:

  ground  an area bigger than a control (320 by 80 px), filled darker than OKLCH lightness 0.70 as painted over
          white (plan section 6, Grounds). check_ink.GROUND_L wins once check_ink defines it
  system  a native checkbox, radio, range, progress or meter left at accent-color auto, so the browser paints it
          in its own colors
  scheme  a root color-scheme other than "light only", so a browser may darken the page (plan section 6)

Then, when tools/check_ink.py has raster mode (unit U13), it runs it on the screenshots; until then it says
"raster not checked".

  judge.py COLORS.json [--block]   write findings.json beside COLORS.json and print the report
  judge.py --self-test

Exit: 0 clean or warn mode, 1 a finding under --block, 2 usage, 3 could not check.
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
INK = os.path.join(ROOT, "tools", "check_ink.py")
sys.path.insert(0, os.path.join(ROOT, "tools"))
try:
    import check_ink
except Exception as exc:  # reported as "could not check" by main
    check_ink, IMPORT_ERROR = None, exc

CONTROL_W, CONTROL_H = 320, 80  # a control is at most this big; a bigger filled box is an area
GROUND_KINDS = {"background-color", "background-image", "backdrop", "webgl-clear"}
# A finding is filed under the first of its rules in this order, so each one counts once.
ORDER = ["black", "svg-black", "floor", "deep", "grey", "ground", "system", "scheme", "dark-scheme", "tailwind"]


def ground_l():
    return getattr(check_ink, "GROUND_L", 0.70)


def over_white(hx, alpha):
    """The color as painted over a white page."""
    a = 1.0 if alpha is None else max(0.0, min(1.0, float(alpha)))
    return tuple(round(c * a + 255 * (1 - a)) for c in check_ink.hex_rgb(hx[1:]))


def judge(entry, floor):
    """(rules, lightness) for one collected entry; lightness is None when it has no color."""
    kind, value, hx = entry.get("kind", ""), str(entry.get("value") or ""), entry.get("hex")
    rules = []
    if hx:
        for rule, _token, _detail in check_ink.scan_line(f"color: {hx}", floor, ".css"):
            rules += rule.split(",")
        L = check_ink.oklch(check_ink.hex_rgb(hx[1:]))[0]
        big = entry.get("w", 0) > CONTROL_W or entry.get("h", 0) > CONTROL_H
        if (kind in GROUND_KINDS and not entry.get("control") and big
                and check_ink.oklch(over_white(hx, entry.get("alpha")))[0] < ground_l()):
            rules.append("ground")
        return rules, L
    words = value.lower().split()
    if kind in ("color-scheme", "meta color-scheme"):
        for rule, _token, _detail in check_ink.scan_line(f"color-scheme: {value}", floor, ".css"):
            rules += rule.split(",")
        if kind == "color-scheme" and not ("only" in words and "light" in words):
            rules.append("scheme")
    elif kind == "accent-color" and value == "auto":
        rules.append("system")
    elif kind == "apple-status-bar" and value.lower().startswith("black"):
        rules.append("black")
    return rules, None


def primary(rules):
    return next((r for r in ORDER if r in rules), rules[0])


def assess(entries, floor):
    """The findings, worst first: darkest of the gravest rule, then the most elements."""
    found = []
    for e in entries:
        rules, L = judge(e, floor)
        if rules:
            found.append(dict(e, rules=rules, rule=primary(rules), L=None if L is None else round(L, 3)))
    rank = {r: i for i, r in enumerate(ORDER)}
    found.sort(key=lambda f: (rank.get(f["rule"], len(ORDER)), 1 if f["L"] is None else f["L"], -f.get("n", 1),
                              f.get("page", ""), f.get("group", "")))
    return found


def worst(found, n=5):
    """The worst n distinct problems: the first finding of each kind and color, so one cause shows once."""
    out, seen = [], set()
    for f in found:
        key = (f["kind"], f.get("hex") or f.get("value"))
        if key not in seen:
            seen.add(key)
            out.append(f)
    return out[:n]


def tally(found, key):
    out = {}
    for f in found:
        out[f[key]] = out.get(f[key], 0) + 1
    return dict(sorted(out.items(), key=lambda kv: (-kv[1], kv[0])))


def raster(shots):
    """Run check_ink's raster mode on the screenshots when it has one: (status line, exit code)."""
    if not os.path.isdir(shots) or not any(f.endswith(".png") for f in os.listdir(shots)):
        return "raster not checked: no screenshots", 0
    try:
        with open(INK, encoding="utf-8") as fh:
            has = "--raster" in fh.read()
    except OSError as exc:
        return f"raster not checked: could not read tools/check_ink.py ({exc.strerror})", 3
    if not has:
        return "raster not checked: tools/check_ink.py has no --raster yet (unit U13)", 0
    for args in (["--raster", shots], ["--raster", "--dir", shots]):
        p = subprocess.run([sys.executable, "-I", INK, *args], capture_output=True, text=True)
        if p.returncode != 2:
            sys.stdout.write(p.stdout)
            return f"raster: check_ink.py {args[0]} {'--dir ' if len(args) == 3 else ''}out/shots exited {p.returncode}", p.returncode
    return "raster not checked: check_ink.py --raster takes neither a folder nor --dir", 0


def show(f):
    where = ", ".join(f.get("where", []))
    what = f["hex"] if f.get("hex") else repr(f.get("value"))
    alpha = f" at {f['alpha']:g}" if f.get("alpha") not in (None, 1) else ""
    light = f" L {f['L']:.3f}" if f["L"] is not None else ""
    text = f' "{f["text"]}"' if f.get("text") else ""
    many = f", {f['n']} elements" if f.get("n", 1) > 1 else ""
    return (f"{','.join(f['rules'])}: {f['kind']} {what}{alpha}{light} on {f.get('page', '?')} "
            f"{f.get('sel', '')}{text} ({where}{many})")


def run(path, block):
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    floor = check_ink.Floor(check_ink.read_navy(check_ink.ROOT))
    entries = data.get("entries", [])
    found = assess(entries, floor)
    by_rule, by_kind = tally(found, "rule"), tally(found, "kind")
    pages = sorted({f.get("page", "?") for f in found})
    status, rc = raster(os.path.join(os.path.dirname(path), "shots"))
    top = worst(found)
    report = {"version": 1, "colors": len(entries), "total": len(found), "by_rule": by_rule, "by_kind": by_kind,
              "pages": {p: sum(1 for f in found if f.get("page") == p) for p in pages}, "raster": status,
              "notes": data.get("notes", []), "worst": top, "findings": found}
    with open(os.path.join(os.path.dirname(path), "findings.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=1)
        fh.write("\n")
    for f in found:
        print("render-audit:", show(f))
    for n in data.get("notes", []):
        print("render-audit: NOTE:", n)
    print(f"render-audit: {len(found)} finding(s) on {len(pages)} page(s), from {len(entries)} colors "
          f"({'block' if block else 'warn mode, exit 0'})")
    print("render-audit: by rule:", ", ".join(f"{k} {v}" for k, v in by_rule.items()) or "none")
    print("render-audit: by kind:", ", ".join(f"{k} {v}" for k, v in by_kind.items()) or "none")
    for i, f in enumerate(top, 1):
        print(f"render-audit: worst {i}: {show(f)}")
    print("render-audit:", status)
    if rc == 3:
        return 3
    return 1 if block and (found or rc == 1) else 0


def self_test():
    floor = check_ink.Floor(check_ink.hex_rgb("001970"))
    cases = [  # (entry, the rules it must raise exactly)
        ({"kind": "color", "hex": "#000000", "alpha": 1}, ["black", "floor", "deep", "grey"]),
        ({"kind": "box-shadow", "hex": "#000000", "alpha": 0.1}, ["black", "floor", "deep", "grey"]),
        ({"kind": "color", "hex": "#001970", "alpha": 1}, []),
        ({"kind": "fill", "hex": "#333333", "alpha": 1}, ["deep", "grey"]),
        ({"kind": "border-color", "hex": "#808080", "alpha": 1}, ["grey"]),
        ({"kind": "background-color", "hex": "#6675A9", "alpha": 1, "w": 600, "h": 200}, ["ground"]),
        ({"kind": "background-color", "hex": "#6675A9", "alpha": 1, "w": 600, "h": 200, "control": True}, []),
        ({"kind": "background-color", "hex": "#001970", "alpha": 1, "w": 120, "h": 40}, []),
        ({"kind": "background-color", "hex": "#F4F1FF", "alpha": 1, "w": 1280, "h": 900}, []),
        ({"kind": "backdrop", "hex": "#001970", "alpha": 0.12, "w": 1280, "h": 900}, []),
        ({"kind": "backdrop", "hex": "#001970", "alpha": 0.9, "w": 1280, "h": 900}, ["ground"]),
        ({"kind": "color-scheme", "value": "light only"}, []),
        ({"kind": "color-scheme", "value": "normal"}, ["scheme"]),
        ({"kind": "color-scheme", "value": "light dark"}, ["dark-scheme", "scheme"]),
        ({"kind": "meta color-scheme", "value": "only light"}, []),
        ({"kind": "accent-color", "value": "auto"}, ["system"]),
        ({"kind": "apple-status-bar", "value": "black-translucent"}, ["black"]),
    ]
    errors = []
    for entry, want in cases:
        got, _ = judge(entry, floor)
        if sorted(got) != sorted(want):
            errors.append(f"{entry} raised {got}, want {want}")
    order = [f["rule"] for f in assess([c[0] for c in cases], floor)]
    if order != sorted(order, key=ORDER.index) or order[:3] != ["black", "black", "black"]:
        errors.append(f"worst first is wrong: {order}")
    dup = assess([{"kind": "color", "hex": "#000000", "group": "a"}, {"kind": "color", "hex": "#000000", "group": "b"},
                  {"kind": "fill", "hex": "#333333"}], floor)
    if [f["kind"] for f in worst(dup)] != ["color", "fill"]:
        errors.append(f"worst five repeat a cause: {[f['kind'] for f in worst(dup)]}")
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "colors.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump({"entries": [dict(c[0], page="a.html", sel="p", group="p", where=["1280 light"])
                                   for c in cases]}, fh)
        sink = open(os.devnull, "w")
        old, sys.stdout = sys.stdout, sink
        try:
            warn, blocked = run(path, False), run(path, True)
        finally:
            sys.stdout = old
            sink.close()
        with open(os.path.join(d, "findings.json"), encoding="utf-8") as fh:
            report = json.load(fh)
        want_total = sum(1 for c in cases if c[1])
        if (warn, blocked) != (0, 1) or report["total"] != want_total or report["by_rule"].get("system") != 1:
            errors.append(f"run codes {(warn, blocked)}, total {report['total']} want {want_total}, "
                          f"by rule {report['by_rule']}")
        if not report["raster"].startswith("raster not checked: no screenshots"):
            errors.append(f"raster status without screenshots: {report['raster']}")
    for e in errors:
        print("render-audit judge self-test:", e)
    print("render-audit judge self-test:", "pass" if not errors else f"FAIL ({len(errors)})", f"({len(cases)} samples)")
    return 0 if not errors else 1


def main(argv):
    args = argv[1:]
    if check_ink is None:
        print(f"render-audit: could not check: cannot import tools/check_ink.py ({IMPORT_ERROR})")
        return 3
    try:
        if args == ["--self-test"]:
            return self_test()
        block = "--block" in args
        rest = [a for a in args if a != "--block"]
        if len(rest) != 1 or rest[0].startswith("-"):
            print("usage: judge.py COLORS.json [--block] | --self-test", file=sys.stderr)
            return 2
        return run(rest[0], block)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print(f"render-audit: could not check: {type(exc).__name__}: {exc}")
        return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv))
