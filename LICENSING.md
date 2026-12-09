# Licensing

**Precedence.** Decision 65 sets these terms. Each third party's own licence text wins over its row here.

Use anything here for anything, except the exceptions below. You need not ask, credit us or keep a notice. Paul, 2026-11-12: "as lenient as possible for everything... we're not gonna try and enforce it."

| What | Licence |
|---|---|
| Everything Colorado Startups made here: writing, data, tokens, research, the guide, the templates, the name, the 2014 shield, logos, crests, seals, favicons, emoji, channel avatars, the wordmark, the lockups, the keepers and the characters | [CC0 1.0](LICENSE), in the public domain (decisions 65 and 124) |
| Code, as you choose: `tools/`, `guide/`, `templates/`, `quality/`, `.github/`, and the generated code in `dist/` | `CC0-1.0 OR 0BSD`. [0BSD](LICENSES/0BSD.txt), the second choice, is OSI-approved and asks for no notice |

CC0 waives no trademark or patent rights (its section 4(a)). We will not enforce ours against you ([`TRADEMARKS.md`](TRADEMARKS.md)).

## Exceptions

Not ours to give away; each keeps its own licence.

| Thing | Where | Licence | What it asks of you |
|---|---|---|---|
| Files copied from [Bastion](https://github.com/SoulCraft-Org/bastion) | Each file whose header names Bastion as its source, in `.github/`, `quality/` and `SUPPORT.md`; the `ai_tells` and `hedges` lists in `data/words.yaml` | Apache-2.0 ([`LICENSES/Apache-2.0.txt`](LICENSES/Apache-2.0.txt)) | Keep the licence and [`NOTICE`](NOTICE) with them, and mark the files you change |
| AI-made images and clips | The logo, crests, places, cards, keepers and clips in `dist/`, and the renders in `art/render/` | No copyright claimed (decision 5); CC0 for any part that is ours | The model makers' terms still apply: keep the AI-made label and the provenance metadata, and never train a model on them ([`art/LICENSES.md`](art/LICENSES.md)) |
| Rive web runtime | `guide/public/rive/` (`@rive-app/canvas-lite` 2.57.1) | MIT ([`guide/public/rive/LICENSE.txt`](guide/public/rive/LICENSE.txt)) | Keep `LICENSE.txt` with the vendored runtime |
| Meshy 3D crests | `dist/3d/` | No copyright claimed (AI-made); private commercial rights under Meshy Pro (decisions 74 and 92) | Keep Meshy AI identifiers and `asset.extras.coloradoStartups`; never train on outputs ([`art/LICENSES.md`](art/LICENSES.md)) |
| Rive animations of shipped art | `dist/rive/` | Animation files owned by Colorado Startups (Rive ToS D-4), dedicated CC0 1.0; art layers carry their source AI-made labels | Keep Rive project files Private on Rive (D-6) and keep provenance sidecars ([`art/LICENSES.md`](art/LICENSES.md)) |
| Source photos, and the paintings, cards and clips edited from them | The photos in `art/render/src/`; shipped derivatives in `dist/places/`, `dist/regions/`, `dist/social/` and `dist/clips/` | CC BY 3.0: `flatirons-boulder-ccby.jpg` (Arjun Gopalakrishna). CC BY 2.0: `table-mountains-golden-ccby.jpg` (James St. John), `denver-skyline-usfws-pd.jpg` (Rich Keen / DPRA), `poudre-canyon-greyrock-ccby.jpg` (Charles Willgren) and `roxborough-fins-ccby.jpg` (Thomas Shahan). CC0 1.0 or public domain: the other sources in [`SOURCES.md`](art/render/src/SOURCES.md) | Credit the photographer and licence of a CC BY photo as `SOURCES.md` and each file's provenance metadata list |
| Photos of real Colorado (decision 108) | `dist/photos/` ([`credits.json`](dist/photos/credits.json) lists each) and `docs/brand-update/units/U29-sheets/` | `chautauqua-flatirons.jpg`: CC BY 2.0, Akos Kokai. The rest: CC0 1.0 or public domain (a US federal work, or Carol M. Highsmith's Library of Congress photo, tagged PD-Highsmith on Commons) | Credit the Chautauqua photo as `credits.json` gives it: its title, Akos Kokai, the licence link and "edited". The rest ask for nothing; show each credit line anyway (`art/direction/13-photography.md`). A federal agency's photo implies no endorsement by it |
| Fonts | `guide/public/fonts/` | Aileron: CC0 1.0. Atkinson Hyperlegible: SIL Open Font License 1.1 | Keep `Atkinson-OFL.txt` with Atkinson Hyperlegible |
| Atkinson Hyperlegible Mono, the `mono` type family (unit U28, decision 94) | Named in `tokens/type.yaml`; no font file ships yet | SIL Open Font License 1.1, The Atkinson Hyperlegible Mono Project Authors (Braille Institute of America), from its [`OFL.txt`](https://github.com/googlefonts/atkinson-hyperlegible-next-mono/blob/main/OFL.txt), read 2026-11-28 | When the font file ships, keep its `OFL.txt` with it |
| Cinzel and Alegreya Sans, embedded in the Hall history pages | `concepts/hall/pages/` | SIL Open Font License 1.1: The Cinzel Project Authors (2020) and The Alegreya Sans Project Authors (2013), from each font's `OFL.txt` in `google/fonts`, read 2026-12-08 | Keep [`concepts/hall/OFL.txt`](concepts/hall/OFL.txt) with the pages |
| The Code of Conduct's Covenant text | [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) | CC BY-SA 4.0, from the Contributor Covenant | Credit the Contributor Covenant, and share an adaptation alike |
| Other organizations' names and marks | The State of Colorado, Colorado Compute, sponsors and partners, named in `data/` | Theirs | Follow each owner's own rules (`data/architecture.yaml` `lockups`) |

Full texts: [`LICENSE`](LICENSE) and [`LICENSES/CC0-1.0.txt`](LICENSES/CC0-1.0.txt) (CC0 1.0), [`LICENSES/0BSD.txt`](LICENSES/0BSD.txt), [`LICENSES/Apache-2.0.txt`](LICENSES/Apache-2.0.txt), and each font's own text beside it.

Releases up to `v4.5.0` shipped under the earlier terms (decision 32: code Apache-2.0, writing and data CC BY 4.0, marks reserved). Those grants stand. Every release after them carries these terms.
