# RC1 media: crest loop posters, Rive in the guide, 3D loads

Decision 121. The rc.1 gate's media items: "Rasters pass; 3D loads; clips pass the frame check" ([`brand-update-plan.md`](../../brand-update-plan.md)). Closes #210 and #219.

## Proof

| Done when | Command | Result |
|---|---|---|
| Every crest loop has a poster | `grade_clips.py --posters`, then `--check` | 7 of 7, 768 px, mean step 0.65 to 0.79 of 255 from frame 0 (limit 3.0), 0 px under the floor |
| Every Rive scene has a poster | `art/rive/posters.py` | 11 of 11 PASS: rest pose within 2 of 255, at most 4 px under the floor, largest patch 2 px |
| The runtime is Rive's, pinned | `python3 -I guide/rive_runtime.py --check` | 3 of 3 files match; sha512 of `@rive-app/canvas-lite` 2.57.1 checked |
| Each `.riv` loads and plays in the runtime | Chrome 158, 60 fps, the guide on `127.0.0.1:3307` | 11 of 11 live; each action below changes the frame |
| Reduced motion holds the first frame | the same page, `prefers-reduced-motion: reduce` | 11 of 11 not playing; canvas within 0.8 to 2.5 of 255 of its poster; Golden starts `paused` |
| Each GLB loads in the guide's viewer | the same page | 7 of 7 live, 27.5% to 45.7% of the box drawn, turning |
| Every check | `bash tools/verify.sh` on a hosted runner | in the PR |

## Rive: rest, then the action, as the runtime drew them

Each sheet is the canvas at rest, then the same canvas after the guide's button. Change is the mean of 255 per pixel; [`RC1-media.json`](RC1-sheets/RC1-media.json) has every number.

| Scene | Action | Change | Other buttons | Sheet |
|---|---|---|---|---|
| crest-aerospace-ridge | Hover | 15.93 | Replay 7.69 | ![](RC1-sheets/rive-crest-aerospace-ridge.jpg) |
| crest-bioscience-basin | Hover | 15.26 | Replay 7.11 | ![](RC1-sheets/rive-crest-bioscience-basin.jpg) |
| crest-fusion-canyon | Hover | 16.12 | Replay 7.81 | ![](RC1-sheets/rive-crest-fusion-canyon.jpg) |
| crest-master | Hover | 14.89 | Replay 6.95 | ![](RC1-sheets/rive-crest-master.jpg) |
| crest-outdoor-mesa | Hover | 14.13 | Replay 6.93 | ![](RC1-sheets/rive-crest-outdoor-mesa.jpg) |
| crest-photon-mountain | Hover | 16.51 | Replay 7.94 | ![](RC1-sheets/rive-crest-photon-mountain.jpg) |
| crest-space-peak | Hover | 15.57 | Replay 7.66 | ![](RC1-sheets/rive-crest-space-peak.jpg) |
| hero-golden | Replay | 10.00 | Paused holds the frame | ![](RC1-sheets/rive-hero-golden.jpg) |
| keeper-communitas | Celebrate | 10.79 | Greet 4.11, Think 5.48, Replay 1.69 | ![](RC1-sheets/rive-keeper-communitas.jpg) |
| keeper-publicus | Celebrate | 18.05 | Greet 2.28, Think 4.33, Replay 2.23 | ![](RC1-sheets/rive-keeper-publicus.jpg) |
| keeper-resourcus | Celebrate | 12.82 | Greet 1.04, Think 8.23, Replay 4.49 | ![](RC1-sheets/rive-keeper-resourcus.jpg) |

## 3D: the poster, then two frames 1 s apart

| GLB | Drawn | Turned in 1 s | Sheet |
|---|---|---|---|
| aerospace-ridge | 29.1% | 18.54 | ![](RC1-sheets/glb-aerospace-ridge.jpg) |
| bioscience-basin | 30.3% | 12.35 | ![](RC1-sheets/glb-bioscience-basin.jpg) |
| colorado-startups | 45.7% | 17.64 | ![](RC1-sheets/glb-colorado-startups.jpg) |
| fusion-canyon | 31.3% | 20.58 | ![](RC1-sheets/glb-fusion-canyon.jpg) |
| outdoor-mesa | 28.7% | 15.40 | ![](RC1-sheets/glb-outdoor-mesa.jpg) |
| photon-mountain | 29.8% | 12.16 | ![](RC1-sheets/glb-photon-mountain.jpg) |
| space-peak | 27.5% | 18.73 | ![](RC1-sheets/glb-space-peak.jpg) |

## Found on the way

| Finding | Where | State |
|---|---|---|
| The files' `replay` trigger moves to the idle state already playing, which the web runtime skips; Golden's also needs `paused` first | `art/rive/build.py` `crest()`, `keeper()`, `hero()` | The guide's Replay calls the runtime's `reset`. A file fix is a REQUEST to S7 |
| The browser's video controls draw a bar darker than navy | Chromium's media controls | The guide's own Play button replaces them |

## Links

| What | Where |
|---|---|
| Issues | #210, #219 |
| Decision | `decisions.md` 121 |
| Runtime | `guide/public/rive/`, MIT, written by `guide/rive_runtime.py` |
