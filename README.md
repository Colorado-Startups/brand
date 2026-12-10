<p align="center"><img src="dist/logo/emblem-512.png" alt="The Colorado Startups winged clan crest" width="200"></p>

# Colorado Startups brand

| | |
|---|---|
| 💡 What this is | The open source of the Colorado Startups brand: strategy, voice, world, tokens, logos, art direction and templates. Colorado is the land of light: white grounds, navy `#001970` the darkest color, no black (decisions 68, 69). Real Colorado first, the theme second |
| 🎨 The art | Real Front Range places transformed with magic, painted bright in a video-game style (decision 43), with Solarpunk Frontier architecture on top (decision 100). Colors: the Prism on the State of Colorado's palette anchors (decision 68). Maintainer artwork is FIBO 2.0, video is LTX-V 2.5, 3D is Meshy and image motion is Rive (decisions 37, 73); contributors may also render stills on `Qwen/Qwen-Image-Edit` (decision 100) or Gemini Image Generation (decision 101). Lanes and licences: [`art/LICENSES.md`](art/LICENSES.md) |
| 🧭 The guide | [colorado-startups.github.io/brand](https://colorado-startups.github.io/brand/), built from `dist/` on GitHub Pages |
| 📌 Pin a release | Put a [release](https://github.com/Colorado-Startups/brand/releases) tag in your repo's `brand.lock.json`, pull with its lock script such as `scripts/brand/pull.mjs`, commit copies of the `dist/` files you use, and check each against its sha256 in `dist/brand.json` (decision 10) |

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EBF5FE","primaryTextColor":"#001970","primaryBorderColor":"#001970","lineColor":"#001970","textColor":"#001970"}}}%%
flowchart LR
  D[data/*.yaml<br/>strategy · voice · world] --> B[tools/ build]
  T[tokens/*.yaml] --> B
  B --> X[dist/<br/>tokens CSS and JSON · brand.json · logo · place and card images]
  A[art/render/<br/>FIBO 2.0 · LTX-2.5 · Meshy · Rive] --> X
  X --> G[Guide on GitHub Pages]
  X --> P[Templates]
  X --> C[Every other repo<br/>pins a release]
```

| More | Go to |
|---|---|
| Docs & planning | [Brand Wiki](https://github.com/Colorado-Startups/brand/wiki) · [Project board #5](https://github.com/orgs/Colorado-Startups/projects/5) (org members) |
| Repo health | [Quality, Speed, Consumption](https://colorado-startups.github.io/brand/quality/) · [Process](https://colorado-startups.github.io/brand/quality/process.html) |
| Why something is the way it is | [`decisions.md`](decisions.md) |
| Contribute | [`CONTRIBUTING.md`](CONTRIBUTING.md) |
| Reuse it | Everything ours: [CC0 1.0](LICENSE); code: CC0 1.0 or [0BSD](LICENSES/0BSD.txt). Nothing is reserved ([`TRADEMARKS.md`](TRADEMARKS.md)). Third-party exceptions: [`LICENSING.md`](LICENSING.md) |
