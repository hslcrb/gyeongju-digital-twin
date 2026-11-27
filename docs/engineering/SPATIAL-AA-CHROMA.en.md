# Antialiasing: checking roof and forest edges with similar brightness

The default still uses the browser's native MSAA. Setting `?aa=edge` explicitly adds an edge-finishing pass to the same current frame. It does not reconstruct the scene or camera.

The old edge detector looked only at grayscale brightness. Diagonals between strongly different colors of similar brightness, such as a red roof against green surroundings, could still have pixel error against a 4× reference, yet the post-process changed zero pixels there. Now, when the brightness difference is small but an RGB channel changes by at least 0.19, the pass checks the strongest channel. It applies the same direction, diagonal consistency, and thin-marking safeguards, and blends color boundaries more gently than the original filter.

| Chromium WebGL check | Mean color-edge error against a 4× resolution reference: original finish → revised | Edge pixels changed |
|---|---:|---:|
| DPR 1 | 0.881 → 0.749 (−15.0%) | 107 |
| DPR 2 requested, app capped at 1.65 | 0.675 → 0.570 (−15.5%) | 182 |

These figures are averages of the largest RGB channel difference (0–255) in a small fixed test scene. They do not state the error or the resolution and FPS improvement at every real camera position.

- Alongside the existing regression tests, actual Chromium confirmed one edge pass at both DPRs, unchanged thin axis-aligned markings and flat pixels, unchanged DOM labels and camera matrices, no trails from prior frames, fallback to native rendering on a GL error, and context recovery.
- An actual 1,950,000-pixel buffer went over budget and used `native-budget`; shrinking it restored `edge`. A local build from the current production source also verified the default `native`, explicitly requested `edge`, `native-budget` in a wide viewport requesting 2×, and the return to `edge` after resizing down.
- The filter refines only the edges, and only to a degree that avoids blurring the colors. It changes none of the original scene's models, textures, or terrain, nor native MSAA or the GPU frame budget.

| Native default | Optional post-processing with color edges |
|---|---|
| ![Native output](../renders/spatial-aa-chroma-native.png) | ![Edge post-processing](../renders/spatial-aa-chroma-edge.png) |

```sh
node --test tests/spatial-aa.test.mjs
CHROMIUM=chromium SPATIAL_AA_CAPTURE_DIR=/tmp/aa-proof node tests/measure-spatial-aa.ts
DEPLOY_DIST=dist PLAYWRIGHT_REQUIRE=playwright-core CHROMIUM=chromium node tests/browser-spatial-aa-modes.ts
```
