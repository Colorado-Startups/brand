#!/usr/bin/env bash
# Every check in this repo. CI runs it; run it before every PR.
# Exit contract per check: 0 clean, 1 finding, 2 usage error, 3 could not check.
# A 2 or 3 is an infrastructure problem, reported but never counted as a content finding.
set -u
cd "$(dirname "$0")/.."
fail=0
run() {
  "$@"; rc=$?
  case $rc in
    0) ;;
    1) fail=1 ;;
    *) echo "NOTE: '$*' exited $rc (could not check); not a content finding" ;;
  esac
}
run python3 -I tools/check_dashes.py --self-test
run python3 -I tools/check_dashes.py
run python3 -I tools/franchise_gate.py --self-test
run python3 -I tools/franchise_gate.py
# The navy floor (decision 79): warn mode over the shipped folders, so it prints findings and exits 0. tokens/ and the
# dist/ text files block (decision 80): any finding there fails the check.
run python3 -I tools/check_ink.py --self-test
run python3 -I tools/check_ink.py --check-exempt
run python3 -I tools/check_ink.py
run python3 -I tools/check_ink.py --dir tokens --block
run python3 -I tools/check_ink.py --dir dist --block
# Pixels (decision 82): the navy point and the raster test on every shipped image, as shipped. Both need Pillow;
# without it each exits 3 and is reported as a note, not a finding. CI installs Pillow from tools/requirements.txt
# (decision 99), so there they always run. One scan of every shipped folder blocks: every shipped raster is in dist/
# (180 of 180 on 2026-12-07), and a warn scan of all of them before a block scan of dist/ read each file twice (#206).
run python3 -I tools/navy_point.py --self-test
run python3 -I tools/check_ink.py --raster --self-test
run python3 -I tools/check_ink.py --raster --block
# Photos of real Colorado (decision 104): the credit tool's self-test, then the candidate list, dist/photos and its
# credits file against the rules. Needs Pillow; without it each exits 3, a note.
run python3 -I tools/photo_grade.py --self-test
run python3 -I tools/photo_grade.py --check
# The 3D crests (decision 92): each dist/3d/*.glb parses as glTF 2.0, stays under the web size goal, and no texel its
# mesh shows is darker than navy. Needs Pillow; without it each exits 3, a note.
run python3 -I tools/check_glb.py --self-test
run python3 -I tools/check_glb.py
# The clips (decision 99): the clip grade's tables against navy_point and check_ink, then the raster test on every
# frame of dist/clips/, decoded as BT.709 and as BT.601 (decision 93). Needs numpy and Pillow; the frames also need
# ffmpeg, used only where CI is set, so on the Mac and on runners without ffmpeg the check exits 3, a note. With ffmpeg
# it runs in .github/workflows/clip-check.yml on every pull request that changes a clip, and on a cloud-test dispatch.
run python3 -I tools/grade_clips.py --self-test
run python3 -I tools/grade_clips.py --check
# The clip script's runs.json rows (#214): a clip and seed rendered twice leave two rows, and frames, check and export
# all act on the newest. Stand-ins for the frame check and the clip Space, so it needs nothing.
run python3 -I art/render/ltx_clips.py --self-test
# The rendered audit's judge (U14), which reuses check_ink's rules. The browser half runs in the cloud only:
# gh workflow run cloud-test.yml --ref <branch> -f script=rendered-audit
run python3 -I tools/render-audit/judge.py --self-test
# Every Quality collector's test (quality/collectors/*.test.mjs). The color collector (unit U03): stand-in runs, plus
# one real run of the lint above. Bash expands the glob; a new collector's test is picked up with no edit here.
run node --test quality/collectors/*.test.mjs
run python3 -I tools/vendor/export_scan.py --self-test
run python3 -I tools/fibo_budget.py --self-test
run python3 -I tools/fibo_budget.py check
# dist/brand.json, tokens.css and tokens.json match their sources, and every token gate holds: recorded OKLCH,
# contrast and color-vision figures true, the contrast matrix and the map marks at their minimums (decision 80).
# Needs PyYAML; without it each exits 3 and is reported as a note, not a finding.
run python3 -I tools/build_guide_data.py --self-test
run python3 -I tools/build_guide_data.py --check
# The brand skill, its CLAUDE.md block and its plugin (decision 87) match data/ and dist/. Also needs PyYAML: exit 3 is a note.
run python3 -I tools/build_skill.py --self-test
run python3 -I tools/build_skill.py --check
# The release kits (decision 116): the rules on a made-up dist/, then the three kits from today's dist/ in a scratch
# folder, each file checked against its row in dist/brand.json. The release workflow (.github/workflows/release.yml)
# builds them again at each tag and attaches them.
run python3 -I tools/build_kits.py --self-test
# The templates (decision 102). The QR encoder's self-test needs nothing; build.py's needs Pillow and PyYAML, and
# without them exits 3, a note. The rebuild-and-diff of dist/templates/ runs in the cloud:
# gh workflow run cloud-test.yml --ref <branch> -f script=templates
run python3 -I templates/qr.py --self-test
run python3 -I templates/build.py --self-test
# The symbol kit (decision 90): dist/favicons, dist/emoji, dist/channels and dist/crests/towns match a rebuild, and
# data/emoji.yaml holds no black glyph in use. Needs Pillow, numpy and PyYAML: exit 3 is a note.
run python3 -I templates/symbols.py --check
# The partner and sponsor lockups (decision 97): the self-test, then dist/lockups/ rebuilt in memory and diffed. Both
# need Pillow and PyYAML; without them each exits 3, a note. The cloud builds: cloud-test's lockups entry.
run python3 -I templates/lockups.py --self-test
run python3 -I templates/lockups.py --check
# The public tree, as git would publish it: names, keys, private links, image metadata.
tree=$(mktemp -d)
git ls-files -z | tar --null -T - -cf - | tar -xf - -C "$tree"
rm -rf "$tree/tools/vendor"  # byte copies, scanned upstream; their fixtures are fake personal data
run python3 -I tools/vendor/export_scan.py "$tree" --public-checks-only --quiet
rm -rf "$tree"
exit $fail
