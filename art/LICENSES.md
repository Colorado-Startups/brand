# Model licences for the brand's art

**Precedence.** `decisions.md` wins (decision 31 sets the lanes; decision 8 sets how model-made media are labelled; decision 73 names the original four image tools; decision 100 adds `Qwen/Qwen-Image-Edit`; decision 101 approves Gemini Image Generation for contributor Solarpunk Frontier artwork; decision 159 supersedes decision 73 for maintainer stills going forward with FLUX 3 Image Klein). The licence text at each source wins over these summaries. A model with no row here is not used. This is a record, not legal advice.

Every new maintainer image comes from **FLUX 3 Image Klein** (stills, decision 159; FIBO 2.0 retained for historical shipped stills and fallback), LTX-V 2.5 (video), Meshy (3D) or Rive (animation only) (decision 73); external contributors and contractors without org Bria keys may render stills on `Qwen/Qwen-Image-Edit` (Apache-2.0, decision 100) or Gemini Image Generation (Google) under contributor tooling (decision 101).

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EBF5FE","primaryTextColor":"#001970","primaryBorderColor":"#001970","lineColor":"#001970","textColor":"#001970"}}}%%
flowchart LR
  S("New still") --> FL{"FLUX 3 Image Klein"}
  FL -->|"HF PRO ZeroGPU Space or Comfy Cloud plan credits"| WF("✓ FLUX Kommunity License (<$5M rev), $0 billed")
  FL -->|"BFL pay-per-use API"| NX("✗ never")
  S -->|"Historical / fallback still lane"| F{"FIBO 2.0"}
  F -->|"FIBO 2 Free plan: own ZeroGPU Space, Comfy Cloud, then Modal"| W("✓ ≤ 1,950 calls/mo, guarded by tools/fibo_budget.py")
  F -->|"Open weights alone"| N1("✗ CC BY-NC 4.0")
  S -->|"External contributor / contractor lane"| Q{"Qwen-Image-Edit"}
  Q -->|"Apache-2.0 on HF ZeroGPU (Soul-Craft PRO)"| W2("✓ $0, commercial ok, IPTC XMP kept")
  S -->|"Contributor Solarpunk Frontier stills & master"| G{"Gemini Image Generation"}
  G -->|"Google Terms of Service ($0 included quota)"| W3("✓ Commercial ok, IPTC XMP + navy_point kept")
  V("New clip") --> L{"LTX-2.5"}
  L -->|"Own ZeroGPU Spaces, Comfy Cloud, then Modal"| Y2("✓ with duties")
  L -->|"This Mac"| N3("✗ never")
  D("New 3D model") --> M{"Meshy"}
  M -->|"Pro, one month, included credits"| Y4("✓ private licence, with duties")
  M -->|"Free plan"| N4("✗ CC BY 4.0 with credit, Lite downloads, no API")
  A("New animation") --> R{"Rive"}
  R -->|"Cadet seat"| Y5("✓ animation only")
  U("2x upscale") --> Y3("SeedVR2 3B: ✓")
```

## Register

| Model | Licence | Verdict | Duties |
|---|---|---|---|
| **FLUX 3 Image Klein** (Black Forest Labs), `black-forest-labs/flux-3-image-klein`, `black-forest-labs/flux-3-image-klein-comfy` (decision 159) | **FLUX Kommunity License v.1.0** (`black-forest-labs/flux-3-image-klein/LICENSE.md`, read 2026-12-30): royalty-free commercial use for Qualifying Users whose gross annualized revenue together with affiliates is less than US$5,000,000 (§1.e, §2.a, §2.e). BFL claims no ownership rights in Outputs (§2.d) | **✓ primary maintainer still lane going forward** (decision 159; company under the $5M line, confirmed yearly). Never BFL pay-per-use API | Always run with the mandatory prompt upsampler (`qwen3.5_9b_flux3_prompt_upsampler_bf16.safetensors` on Comfy Cloud / `prompt_upsampling=True` on the HF Space). Never use Outputs or weights to train or improve any competing AI model (§4.b). Keep copyright and proprietary notices (§4.c). Mark every output AI-made in IPTC `DigitalSourceType` (`trainedAlgorithmicMedia` / `compositeWithTrainedAlgorithmicMedia`) with `AISystemUsed="FLUX 3 Image Klein (Black Forest Labs)"` and `csart:ModelLicense="FLUX Kommunity License"`, grade through `tools/navy_point.py`, and strip EXIF. Feed in only images we hold rights to or lawyer-cleared sheets (decision 160) |
| **FIBO 2.0** (Bria), `briaai/Fibo-2.0-dev`, `-edit-turbo`; on Comfy Cloud the same weights as `fibo2_dev_bf16` and `fibo2_edit_turbo_bf16` (decision 120) | Bria FIBO 2 Free plan: self-hosted, buyers under $2M revenue, 2,000 calls a month free, IP warranty on outputs. Card required; $0.04 per call above 2,000, never blocked (platform.bria.ai pricing, read 2026-11-13) | **✓ historical shipped stills & fallback, up to 1,950 calls a month** (decisions 35 and 159; spend exception in the account overlay). Run `python3 tools/fibo_budget.py reserve N` before each batch. The open weights without the plan are CC BY-NC 4.0: ✗ | Keep Bria's attribution, watermark and metadata. Every lane sends every output to Bria's attribution API, the licence's condition and its count: the Space and Modal in their own code, Comfy Cloud through the Space's CPU `/attribute` (decision 120). Never train on outputs. Mark every picture AI-made by an industry standard (Bria's terms); we use IPTC `DigitalSourceType`. Feed in only images we hold the rights to: our own art and public-domain, CC0 or CC BY photos, never franchise art (decisions 38 and 44) |
| **Qwen-Image-Edit** (`Qwen/Qwen-Image-Edit`), contributor still lane (decision 100) | Apache License 2.0 (`Qwen/Qwen-Image-Edit` model card, read 2026-12-01): full commercial use permitted with zero attribution fee or revenue cap | **✓ external contributor / contractor still lane** ($0 on HF ZeroGPU PRO; no org Bria key required) | Mark every output AI-made in IPTC `DigitalSourceType` with `AISystemUsed` and `csart:ModelLicense="Apache-2.0"`, grade through `tools/navy_point.py`, strip EXIF, and credit source photos (`art/render/src/SOURCES.md`) |
| **Gemini Image Generation (Google)** (`decision 101`) | Google Terms of Service (included quota, read 2026-12-01): commercial use permitted, $0 per-token/overage spend | **✓ contributor Solarpunk Frontier lane** ($0 included plan under `Soul-Craft`; no org Bria key required) | Mark every output AI-made in IPTC `DigitalSourceType` with `AISystemUsed="Gemini Image Generation (Google)"` and `csart:ModelLicense="Google Terms of Service"`, grade through `tools/navy_point.py`, strip EXIF, and credit source photos |
| **LTX-2.5** (Lightricks), image-to-video and first-last-frame | LTX-2.x Community License (2026-08-11): commercial use free under $10M revenue, counted across companies under common control (§1.3, §1.6, §2.1) | **✓** The company is under the line (owner, 2026-11-02; confirmed yearly) | Label clips machine-generated (Att. A item 5). Keep watermarks and provenance (§6, item 19). Never train on outputs (item 18). No commercial fine-tune without a paid licence (§2.2(c)). Follow `art/motion.md` |
| **SeedVR2 3B** (ByteDance Seed), 2x upscale | Apache-2.0 (`ByteDance-Seed/SeedVR2-3B`, read 2026-11-02) | **✓** | An upscaled AI-made still stays AI-made |
| **Rive** (editor, CLI and runtimes), image motion for keepers and the hero (decision 37). **Animation only** (decision 73): Rive moves maintainer-generated art and never draws a new image | Rive Terms of Service, last updated 2026-05-20 (rive.app/docs/legal/terms-of-service, read 2026-11-15). Runtimes MIT: `rive-app/rive-wasm` and `rive-app/rive-runtime` (GitHub, read 2026-11-15); no runtime fees (rive.app/pricing, read 2026-11-15) | **✓ on Cadet**, one seat: $17 a seat a month, or $108 a seat a year paid upfront (rive.app/docs/account-admin/pricing.md, read 2026-11-16). Paul chose monthly on 2026-11-16: one seat at $17 a month. Cadet is active since 2026-12-07 (decision 117) and stays on after the rigs ship (decision 118). Free exports play a Rive splash screen; Cadet's do not, and allow 500 publishes and pushes a month (rive.app/pricing). Enterprise is required only past $10M revenue (ToS C-6) | We own our files (ToS D-4); Rive holds a licence to host and show them for the service only (D-5). Keep every file Private: Community files go out under CC BY 4.0 and cannot be taken back (D-6). Upload only what we hold the rights to (D-2): our own released art, never franchise art. Rive's AI features: no output passed off as wholly human-made, none used to train another model (§8). Keepers are restyled before any rigging (decision 64). Follow `art/motion.md` |
| **Meshy** (Meshy LLC), image to 3D with texture, for the creature statues (decisions 73 and 74) | Meshy Terms of Service, read 2026-11-28; the page reads "Last Updated: December 4, 2026", a date after the read, recorded as shown. Acceptable Use Policy, last modified 2024-11-11. Help and docs pages read the same day ([Meshy: terms read](#meshy-terms-read-and-duties)) | **✓ on Pro** (decision 74), kept on while it is a good deal (decision 118): $20 billed monthly, 1,000 credits a month, API access, a private licence (meshy.ai/pricing). A paid plan owns its output "to the extent the law allows" and may keep it private (ToS 3.2); no credit to Meshy is needed (help, commercial use). Free plan: Meshy owns the output and licenses it under CC BY 4.0 with credit (ToS 3.2): ✗ | [The duties below](#meshy-terms-read-and-duties). In short: opt out of training before the first upload, keep every model private, send only our own FIBO stills with plain-word text, keep Meshy's AI identifiers, download each model at once, stop at the included credits |
| **Anima** (CircleStone Labs) | Model use non-commercial; §2(e) lets the site use its images | Shipped website art stays; nothing new renders | Keep the AI-made label |

## Meshy: terms read and duties

Read in full with the fetch tool on 2026-11-28, section by section, for decision 86.

| Page | Version |
|---|---|
| [Terms of Service](https://www.meshy.ai/terms-of-use), 11 sections, plus a 3D printing addendum | "Last Updated: December 4, 2026" as the page reads; the addendum, 2026-09-19 |
| [Acceptable Use Policy](https://www.meshy.ai/acceptable-use-policy), 5 rules | Last modified 2024-11-11 |
| [Pricing](https://www.meshy.ai/pricing) | Read 2026-11-28; a Black Friday banner ran Nov 23 to Dec 2, 2026 on yearly plans |
| Help: [commercial use](https://help.meshy.ai/en/articles/16102098-can-i-use-meshy-assets-commercially), [commercial projects](https://help.meshy.ai/en/articles/9992001-can-i-use-my-generated-assets-for-commercial-projects), [data and training](https://help.meshy.ai/en/articles/15724182-is-meshy-safe-and-private-data-and-training-faq), [asset safety](https://help.meshy.ai/en/articles/9991999-is-my-asset-safe) | "Updated over 2 weeks ago"; no dates shown |
| Docs: [web app pricing](https://docs.meshy.ai/en/webapp/pricing), [API pricing](https://docs.meshy.ai/en/api/pricing), [asset retention](https://docs.meshy.ai/en/api/asset-retention), [quick start](https://docs.meshy.ai/en/api/quick-start) | No dates shown |

| What Pro grants | Source |
|---|---|
| A private licence: "You own the output", full commercial use | Docs, web app pricing; meshy.ai/pricing |
| Ownership of output "to the extent the law allows", kept private if we choose | ToS 3.2 |
| No credit to Meshy on a paid plan | Help, commercial use |
| Rights stay with models made while paid, after a downgrade; models made after it are CC BY 4.0 | Help, commercial use |
| API access, 1,000 credits a month that reset and do not roll over | meshy.ai/pricing; ToS 2.10 |

| Duty | Why | Source |
|---|---|---|
| Opt out of training before the first upload: an email to Meshy's support address (ToS 2.9 names it) from the Meshy account's address, subject "Request to opt out of Meshy data training", stating the account's email. Sent 2026-12-07 at Paul's "Yes, send it", before the first upload; Meshy's confirmation is pending (decisions 92 and 118) | Meshy may train on a non-Enterprise customer's inputs and outputs unless they opt out. Our inputs are FIBO 2.0 stills, and Bria's terms bar training on FIBO outputs | ToS 2.9; help, data and training |
| Never post to Meshy's Community, and never share a model by link | Community posts go out under CC0 (models) and CC BY-NC 4.0 (uploads) with a perpetual licence to Meshy; a shared link is open to anyone who has it | ToS 3.3 and 3.7 |
| Send only our own FIBO stills. Any text Meshy takes is in plain words, with no franchise name | We must hold every right to an input and include no personal information. The AUP bars prompts designed to generate trademarked or copyrighted content and reference images with third-party art. We indemnify Meshy for our breach | ToS 2.2, 3.4 and 8; AUP rule 3 |
| No real person's likeness | Consent is required for an identifiable person; we never generate real people anyway (`art/direction/13-photography.md`) | ToS 3.4 |
| Keep Meshy's AI identifiers and metadata; our AI-made label rides beside them | Removing or altering them is barred | ToS 2.4 |
| Download each GLB the moment it succeeds and commit it to `dist/3d/` | API output is deleted 3 days after generation; web app output can be deleted for storage limits or inactivity | ToS 2.5; docs, asset retention |
| Make every model inside the paid month | Models made after a downgrade are CC BY 4.0 with credit | Help, commercial use |
| Stop at the included credits; never buy API or extra credits | Image to 3D with texture is 30 credits at 2K or 4K, 35 at 8K. The API docs say the API runs on prepaid API credits bought in subscription settings, and no page read says whether Pro's included credits pay for API calls. If they do not, unit U24 runs in the web app | Docs, API pricing; house money rule |
| Brand art only | The terms bar export-controlled, weapons and military-intelligence end uses, a shared account, and training a competing model on outputs | ToS 2.6 |
| Pro stays on after the 3D ships; no cancel reminder. Work stops at the included credits each cycle | Paul: "If it has membership and we get a good deal out of it, we keep it." Meshy calls payments "generally non-refundable" | Decision 118; meshy.ai/pricing; ToS 4 |

Outputs come "as-is" and "may not qualify for intellectual property protection" (ToS 7.2). That matches decision 5 (AI-made material has no copyright) and changes nothing: everything ours is CC0 (decision 65).

## Lanes ($0 only)

Each still or clip takes the first lane that can run it (decision 120).

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EBF5FE","primaryTextColor":"#001970","primaryBorderColor":"#001970","lineColor":"#001970","textColor":"#001970"}}}%%
flowchart LR
  A("1. Own ZeroGPU Spaces<br/>PRO's daily minutes") -->|"quota spent or Space down"| B("2. Comfy Cloud<br/>plan credits, open weights only")
  B -->|"guard says paused: under 210 credits"| C("3. Modal<br/>included credit")
  C -->|"credit spent"| D("4. Bria's hosted API<br/>stop at $6.00")
  B -.->|"partner-API node"| X("✗ never on this lane")
```

| Lane | Status | Guard |
|---|---|---|
| HF PRO ZeroGPU Space `black-forest-labs/flux-3-image-klein` | ✓ primary maintainer FLUX 3 Image Klein still lane (decision 159): `/generate` on `zero-a10g`, distilled 16 steps with mandatory `prompt_upsampling=True`. Client `python3 art/render/flux3_klein.py <entry> --lane hf` | PRO's 40 daily ZeroGPU minutes, then stop before any paid credit; recharge stays off (`$0.00`). Read minutes and credit before and after a batch |
| Comfy Cloud, Standard plan, FLUX 3 open-weight bf16 workflows | ✓ lane 2 for FLUX 3 Image Klein stills (decision 159): `python3 art/render/flux3_klein.py <entry> --lane comfy` via `art/render/comfy_lane.py` (`flux3-image-klein-bf16.safetensors`, `qwen3.5_9b_flux3_prompt_upsampler_bf16.safetensors`, `qwen3vl_4b_bf16.safetensors`, `flux2-vae.safetensors`). Never BFL pay-per-use API or partner-API nodes | `~/.local/bin/usage-guard check comfy-cloud` must answer go (exit 1) before each run (pauses at 210 credits, 5% of 4,200). Log credits before and after; never a top-up or upgrade |
| Own ZeroGPU Space `paul-co-startups/brand-fibo` (HF PRO) | ✓ historical / fallback maintainer FIBO lane (decisions 41 and 159): text to image on Fibo-2.0-dev, edits by Bria's method (its VGL step, then Fibo-2.0-edit-turbo). Source `art/render/space/`; client `python3 art/render/fibo_cards.py <entry>` | PRO's 40 daily minutes (`xlarge` spends them at 2x), then the included $2.00 credit until it reads $0, then stop; recharge stays off (huggingface.co/settings/billing, read 2026-11-13). The VGL step uses Bria's third-party demo Space and receives each source photo. Read minutes and credit before and after a batch |
| Comfy Cloud, Standard plan, open-weight workflows only | ✓ lane 2 (decision 120): `R art/render/fibo_cards.py <entry> ... --lane comfy` for text to image and edits without a mask, and `R art/render/ltx_clips.py render <clip> --seed N --lane comfy`, through `art/render/comfy_lane.py`. FIBO 2.0 dev and edit-turbo and LTX-2.5 distilled, all bf16, on Comfy's core nodes. Partner-API nodes, such as Bria Image Edit and the LTX partner model, never run here: they resell paid APIs. Each FIBO image is attributed on our Space and counted in `art/fibo-calls.yaml` | `~/.local/bin/usage-guard check comfy-cloud` must answer go (exit 1) before each run; it pauses at 210 credits, 5% of the 4,200 a cycle. Plan credits reset each cycle and do not roll over (comfy.org/cloud/pricing, read 2026-12-07). The lane reads the balance before and after each run and logs both. Never a top-up or upgrade |
| Public Space `Qwen/Qwen-Image-Edit` (HF PRO `Soul-Craft`, Apache-2.0) | ✓ contributor / contractor still lane (decision 100): photo edits without org Bria key; `art/render/fibo_cards.py solarpunk` | HF PRO ZeroGPU quota ($0, no per-token spend); record seed, source photo credit, and `Apache-2.0` XMP metadata |
| Gemini Image Generation (Google, `Soul-Craft` included quota) | ✓ contributor Solarpunk Frontier lane (decision 101): architectural master (`art/render/solarpunk-cover-master.png`, `art/render/linkedin-cover-master.png`), Boulder & Golden stills | $0 included quota; grade with `tools/navy_point.py`, strip EXIF, record `Gemini Image Generation (Google)` XMP + source photo credit |
| Public Space `Lightricks/LTX-2.5` (LTX-2.5 distilled, image to video) | ✓ the clip lane (decision 61): `R art/render/ltx_clips.py render <clip> --seed N`. Encodes and frame checks run on the own CPU Space `paul-co-startups/brand-clips` (`art/render/clip-space/`, free tier) | PRO's daily ZeroGPU quota, about 0.8 minutes a call; read minutes and credit before and after each call |
| Own ZeroGPU Space `paul-co-startups/brand-ltx` (`art/render/ltx-space/`, private; LTX-2.5 distilled plus `Lightricks/LTX-2.5-22b-LoRA-Cinemagraph`) | ✓ the still-camera clip lane (decision 62): `R art/render/ltx_clips.py cinemagraph <clip> --seed N`; `--pins 8,-1` pins the still at those latent frames (decision 119). Both repos are gated; Paul accepted both licences on 2026-11-15. `xlarge`, so 2x quota | PRO's ZeroGPU quota, about 0.7 minutes a call; read minutes and credit before and after each call; stop past 35 of 40 minutes |
| LTX Studio and the LTX Developer Console | ✗ Studio's Free and Lite plans carry a personal-use licence and Free is watermarked; the Console has only paid credits (read 2026-11-15) | none |
| Modal, included monthly credit | ✓ lane 3: `modal run art/render/fibo_cards.py::<entry>` | spend limit = credit |
| Public demo Spaces | ✓ HF PRO is active on `paul-co-startups` (`hf_whoami`, read 2026-11-13). The org `colorado-startups` is on HF's free plan, which hosts no ZeroGPU Space | PRO's daily ZeroGPU quota |
| HF Jobs | included credit only | balance read before and after |
| Bria's hosted API and website | Lane 4. Up to $6.00 of the $7.00 free credit (decision 42): $0.032 per FIBO generation or edit (bria.ai/pricing); Bria bills the card automatically at $0 (platform.bria.ai, read 2026-11-14), so `tools/fibo_budget.py reserve-bria N` refuses past $6.00. Not wired yet | `art/bria-credit.yaml`; read Bria's Credits page before and after |
| Meshy Pro, Paul's account, web app or API (decision 74) | ✓ Pro active since 2026-12-07; training opt-out sent 2026-12-07, confirmation pending (above) | The 1,000 included credits; the plan needs about 420 (decision 74). Read the credit balance before and after each batch; never buy credits. Pro stays on (decision 118) |
| Rive Cadet, one seat (decision 64) | ✓ for animation only; Cadet active since 2026-12-07 | $17 a month, flat; stays on after the rigs ship (decision 118) |
| This Mac | ✗ no video, no GPU | `rules/compute.md` |

Each render batch runs after one yes in chat with its estimate, or under the finish plan's standing yes of at most 60 FIBO calls (decision 48). Lane 2's standing yes (decision 120) covers Comfy credits only, so a FIBO batch there still needs that yes.

## Not used

No SVG or hand-drawn artwork ships (decision 37), except the six `L0`-`L5` vector SVG founder ascent crest badges (`logo/ascent/` and `dist/crests/ascent/`, decisions 131 and 143), and no image comes from any tool outside this register (decisions 73 and 100). Data charts, diagrams, maps drawn from data, the 3D viewer and real photographs are not artwork.

| Model | Why |
|---|---|
| MiniMax H3 | Its licence excludes the United States |
| Qwen-Image (`T2I`) | Maintainer T2I stills use FLUX 3 Image Klein (decision 159; historical stills used FIBO 2.0); only Apache-2.0 `Qwen/Qwen-Image-Edit` is approved for contributor photo edits (decision 100) |
| Z-Image, Krea 2 | Not used (Paul, 2026-10-18) |
| TRELLIS.2, Hunyuan3D, Rodin and any other 3D model | Meshy is the one 3D tool (decision 73) |

## Duties before anything ships

| Duty | Status |
|---|---|
| AI-made label in every model-made image's, clip's and 3D model's metadata (decision 46) | Rule |
| Meshy's training opt-out sent before the first upload | ✓ Sent 2026-12-07, before the first upload; Meshy's confirmation pending (decisions 86, 92 and 118) |
| Provenance and watermarks kept | Rule |
| No training on outputs | Rule |
| Revenue under both lines, confirmed yearly | Due 2027-11-02 |
| Paul accepts the Free plan and adds the card on platform.bria.ai; accepts the `briaai/Fibo-2.0-dev` gate | Done (Paul, 2026-11-13) |
