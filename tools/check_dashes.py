#!/usr/bin/env python3
"""Block em dashes and spaced en dashes in this repo's text files (house rule).

  check_dashes.py              scan the files git lists in this repo
  check_dashes.py --dir DIR    scan every file under DIR (a built site or a consumer repo), .git skipped
  check_dashes.py --self-test  prove the checks below

Exit contract: 0 clean, 1 finding, 2 usage error, 3 could not check.
Third-party license texts (root LICENSE and LICENSES/) are not ours to edit,
so they are skipped. --self-test proves both skips, both dash forms, the
case-insensitive extension match and extensionless names such as Makefile.
It also proves unreadable files become notes, deleted files are skipped,
clean samples pass (an unspaced en dash range included), and verdict()
returns 1, 3 and 0, and that --dir walks nested folders and skips .git.
"""
import os
import subprocess
import sys
import tempfile

EM = "\u2014"
SPACED_EN = " \u2013 "
EXTS = {".md", ".yaml", ".yml", ".html", ".txt", ".mjs", ".js", ".ts", ".py", ".css",
        ".json", ".jsonc", ".svg", ".sh", ".toml", ".xml", ".csv"}
NAMES = {"makefile", ".nvmrc", ".gitignore", ".assetsignore", "dockerfile"}
SKIP_FILES = {"LICENSE"}
SKIP_DIRS = ("LICENSES/",)


def skipped(path):
    return path in SKIP_FILES or path.startswith(SKIP_DIRS)


def scan(root, paths):
    """Return (findings, notes). A note is a file that could not be read."""
    findings, notes = [], []
    for rel in paths:
        base = os.path.basename(rel).lower()
        if skipped(rel) or (os.path.splitext(rel)[1].lower() not in EXTS and base not in NAMES):
            continue
        try:
            with open(os.path.join(root, rel), encoding="utf-8") as fh:
                for n, line in enumerate(fh, 1):
                    if EM in line or SPACED_EN in line:
                        findings.append(f"{rel}:{n}: em dash or spaced en dash")
        except UnicodeDecodeError:
            notes.append(f"NOTE: {rel}: not UTF-8, not checked")
        except FileNotFoundError:
            continue  # deleted in the working tree; git still lists it
        except OSError as exc:
            notes.append(f"NOTE: {rel}: could not read ({exc.strerror}), not checked")
    return findings, notes


def verdict(findings, notes):
    """Exit code: 1 on any finding, else 3 if a file could not be checked, else 0."""
    if findings:
        return 1
    return 3 if notes else 0


def listed(root):
    out = subprocess.run(["git", "-C", root, "ls-files", "-z", "-co", "--exclude-standard"],
                         capture_output=True, check=True)
    return [p for p in out.stdout.decode("utf-8", "surrogateescape").split("\0") if p]


def walked(root):
    """Every file under root, as a path relative to it with / separators; .git folders are skipped."""
    out = []
    for folder, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d != ".git")
        out += [os.path.relpath(os.path.join(folder, n), root).replace(os.sep, "/") for n in sorted(names)]
    return out


def self_test():
    seeds = {
        "bad-em.md": "one" + EM + "two\n",
        "bad-en.MD": "one" + SPACED_EN + "two\n",
        "clean.md": "one, two; three (four)\n",
        "range.md": "pages 3\u20135\n",
        "LICENSE": "third" + EM + "party\n",
        "LICENSES/x.txt": "third" + EM + "party\n",
        "Makefile": "a" + EM + "b\n",
    }
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, "LICENSES"))
        os.makedirs(os.path.join(d, "dir.md"))
        for name, text in seeds.items():
            with open(os.path.join(d, name), "w", encoding="utf-8") as fh:
                fh.write(text)
        with open(os.path.join(d, "latin1.md"), "wb") as fh:
            fh.write(b"caf\xe9\n")
        got, notes = scan(d, list(seeds) + ["dir.md", "latin1.md", "deleted.md"])
    with tempfile.TemporaryDirectory() as d:
        for name, text in {"site/a/b/deep.html": "x" + EM + "y\n", "site/ok.css": "a{}\n",
                           ".git/HEAD.md": "x" + EM + "y\n"}.items():
            os.makedirs(os.path.dirname(os.path.join(d, name)), exist_ok=True)
            with open(os.path.join(d, name), "w", encoding="utf-8") as fh:
                fh.write(text)
        tree = walked(d)
        dir_got, dir_notes = scan(d, tree)
    flagged = sorted(f.split(":")[0] for f in got)
    noted = sorted(n.replace("NOTE: ", "", 1).split(":")[0] for n in notes)
    codes = (verdict(got, notes), verdict([], notes), verdict([], []))
    ok = (flagged == ["Makefile", "bad-em.md", "bad-en.MD"] and noted == ["dir.md", "latin1.md"]
          and codes == (1, 3, 0) and tree == ["site/ok.css", "site/a/b/deep.html"]
          and [f.split(":")[0] for f in dir_got] == ["site/a/b/deep.html"] and not dir_notes)
    print("check_dashes self-test:", "pass" if ok else f"FAIL findings={got} notes={notes}")
    return 0 if ok else 1


def main(argv):
    if argv[1:] == ["--self-test"]:
        return self_test()
    if len(argv) == 3 and argv[1] == "--dir":
        root = argv[2]
        if not os.path.isdir(root):
            print(f"check_dashes: --dir {root}: not a folder", file=sys.stderr)
            return 2
        lister = walked
    elif argv[1:]:
        print("usage: check_dashes.py [--self-test | --dir DIR]", file=sys.stderr)
        return 2
    else:
        root, lister = os.path.dirname(os.path.dirname(os.path.abspath(__file__))), listed
    try:
        paths = lister(root)
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"check_dashes: could not list files: {exc}", file=sys.stderr)
        return 3
    findings, notes = scan(root, paths)
    for line in findings + notes:
        print(line)
    print(f"check_dashes: {len(findings)} finding(s), {len(notes)} file(s) not checked")
    return verdict(findings, notes)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
