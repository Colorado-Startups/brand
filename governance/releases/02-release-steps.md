# Releases: Release steps

Part 2 of 3 of [`releases.md`](../releases.md).

## Release steps

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EBF5FE","primaryTextColor":"#001970","primaryBorderColor":"#001970","lineColor":"#001970","textColor":"#001970"}}}%%
flowchart LR
  A[main green] --> B[Confirm dist/ is current]
  B --> C[Run the checks]
  C --> D[Changelog entry]
  D --> E[Push the signed tag]
  E --> K[release.yml: draft, kits, publish]
  K --> F[Publish the guide]
  F --> G[Message consumers]
  G --> H[Pull PRs in consumers]
```

1. **Freeze.** Every pull request for the release is merged and CI is green on `main`.
2. **Confirm `dist/` is current.** Every pull request that changes a source rebuilds `dist/` itself, and S10's drift check blocks a stale one (decision 21). On a release branch, run S10's build (its command will be in `tools/README.md`); it must leave no diff. If it does, commit the rebuilt `dist/` there.
3. **Run the checks.** `bash tools/verify.sh` must pass. Once S10 ships them, `python3 -I tools/brand_pull.py --self-test` must pass too, and a dry-run pin into a scratch folder must match the `dist/` checksums. The guide has no word or control limit to check (decision 21).
4. **Write the changelog entry** (format below). It points to the decisions each session appended to `decisions.md`; it does not restate them. Then merge the release branch under the usual review rule.
5. **Tag.** `git tag -s vX.Y.Z -m "vX.Y.Z"` on the merge commit, then `git push origin vX.Y.Z`. Push the tag and nothing more: `.github/workflows/release.yml` creates the release, attaches the kits and publishes it (decisions 116 and 122). Never run `gh release create` by hand. A release made before the workflow runs is published at once, and immutable releases then refuse its kits (#216).
   Earlier lightweight tags stay: every `v3` and `v4` tag (`v4.5.0` included), `v5.0.0-alpha.5` and `v5.0.0-alpha.6`. Moving a published tag breaks the pins on it. From `v5.0.0-alpha.7` on, every tag is signed (#129).

   ```mermaid
   %%{init: {"theme":"base","themeVariables":{"primaryColor":"#EBF5FE","primaryTextColor":"#001970","primaryBorderColor":"#001970","lineColor":"#001970","textColor":"#001970"}}}%%
   flowchart LR
     T[Tag push] --> S{Signed?}
     S -- no --> X[Stops: no release]
     S -- yes --> B[Build and check the kits]
     B --> N{CHANGELOG entry?}
     N -- no --> X
     N -- yes --> D[Draft release, notes from the entry]
     D --> U[Attach 4 assets]
     U --> P[Publish]
   ```

   | Workflow step | What it checks or does |
   |---|---|
   | Signature | GitHub must verify the tag's signature. A lightweight or unverified tag stops the run |
   | Kits | `tools/build_kits.py` builds three kits from `dist/` at the tag and checks every file against its sha256 in `dist/brand.json`. `sha256sum -c` then checks the zips |
   | Notes | The tag's entry in `CHANGELOG.md`, heading included (step 4). No entry stops the run |
   | Draft | `gh release create` as a draft, marked prerelease when the tag has a `-` |
   | Publish | Attach the four assets below, then `gh release edit --draft=false` |

   Immutable releases stay on: a published release's tag and assets never change under a pin. So the kits go in while the release is a draft. A failed run leaves no release, or a draft only; re-run it from its page, and it attaches to that draft. A file that disagrees with its row in `dist/brand.json` fails every run, and needs a new tag. Step 2 is what keeps `dist/` current with its sources.

   Check the assets: `gh release download vX.Y.Z -p '*' -D <a scratch folder>`, then `shasum -a 256 -c SHA256SUMS` there. `v5.0.0-beta.1` has none and cannot gain them; `v5.0.0-rc.1` is the first release the workflow publishes.

   | Asset | For | Holds |
   |---|---|---|
   | `brand-kit.zip` | The asset library | Every file `dist/brand.json` lists, and `brand.json` |
   | `organizer-kit.zip` | Region organizers | Logos and crests, every template, photos, place and region art |
   | `press-kit.zip` | Press and partners | Logos and crests, the slide templates, photos |
   | `SHA256SUMS` | Anyone checking a download | The sha256 of each zip |

   Each zip also holds `boilerplate.md`, `fact-sheet.md` and a `SHA256SUMS` for its own files. The names never change, so `https://github.com/Colorado-Startups/brand/releases/latest/download/brand-kit.zip` always serves the newest full release.
6. **Publish the guide.** `pages.yml` deploys on merge to `main` (decision 28). Load `colorado-startups.github.io/brand/` and confirm the version it shows.
7. **Message consumers.** Send each consumer's session the tag and the sha256 of every file it pulls.
8. **Open pull PRs in consumers.** In each consumer below, bump `brand.lock.json` to the new tag, pull the files with `brand_pull.py` (it fetches through `gh`, so no key is handled), commit the copies, and open a pull request that quotes the changelog entry. The consumer's CI runs `brand_pull.py --check` (decision 10). A major release lists every "Consumers must" line. Each consumer's own orchestrator merges.

## Consumers

| Consumer | How it takes a release | Session that wires it |
|---|---|---|
| `website` | `brand.lock.json` and `scripts/brand_pull.py` | W1 |
| `.github`, `.github-private` (org profiles) | Copies its images and links from a tag | S16 |
| `photon-mountain`, `space-peak` | Whatever relationship the orchestrator sets for each; the brand has no fixed sub-brand rule (decision 21) | S17 |
| LinkedIn kit, `Volunteers/Roles`, `AI Initiatives/Pages` (local folders) | A Claude session copies from the tag | S15 |

## Changelog format

The orchestrator keeps `CHANGELOG.md` at the repo root in the [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/) shape: newest first, an `Unreleased` section on top, ISO dates. Each line names its pull request and any decision it carries out. Majors add a "Consumers must" section.

```markdown
## [Unreleased]
