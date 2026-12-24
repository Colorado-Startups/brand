# art

Art and motion direction for illustration, video, 3D and animation (owner S7). Every image comes from FIBO 2.0 (stills), LTX-V 2.5 (video), Meshy (3D) or Rive (animation only) (decision 73). The logo ships from `dist/logo/`, made the same way (`logo/README.md`).

| File | What it holds |
|---|---|
| [`DIRECTION.md`](DIRECTION.md) | Art direction v6, the land of light: the regions and places, the look, characters and cards, the palette, the keepers, prompts, renders, light and color, photography |
| [`render/`](render/) | The render client `fibo_cards.py`, the ZeroGPU Space's source, and the Comfy Cloud lane 2 client (decision 120) |
| [`rive/`](rive/) | The 11 Rive project sources and their build, frame-check, sidecar and poster scripts |
| [`photos/starter-set.json`](photos/starter-set.json) | The approved starter set behind `dist/photos/` |
| [`prompts/`](prompts/) | FIBO 2.0 VGL templates for the deferred hero, region, keeper and tile art, and each region's crest, region art and 3D statue prompts (`region-*.txt`) |
| [`keepers/`](keepers/) | One fixed sheet per keeper: the verbatim `objects` entry, the color anchor by token role, the Hero Agent disclosure and craft notes |
| [`motion.md`](motion.md) | LTX-2.5 rules: approved stills only, muted short loops, pause control, an AI-made label in metadata, provenance |
| [`LICENSES.md`](LICENSES.md) | The license register: model, route, verdict and duties, Meshy's terms, and the $2M and $10M revenue lines |
| [`render-queue.yaml`](render-queue.yaml) | Every render the brand needs, by status: done, in progress or deferred |
| [`fibo-calls.yaml`](fibo-calls.yaml), [`bria-credit.yaml`](bria-credit.yaml) | The FIBO call count by month and the spend on Bria's hosted credit, enforced by `tools/fibo_budget.py` |
