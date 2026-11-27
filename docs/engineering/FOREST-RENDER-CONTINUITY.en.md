# Gyeongju forests: distance-based detail with stable roots

[Source](FOREST-RENDER-CONTINUITY.ko.md) · English · [日本語](FOREST-RENDER-CONTINUITY.ja.md)

The old forest rebuilt near, middle, and distant buffers every time the camera turned, and clipped distant detail where near models appeared. Anchor trees could disappear with viewing direction and tree counts could change abruptly.

- ESA WorldCover tree cover, the same DSM, age-class sizes for pines, oaks, cherry trees and ginkgos, and the root, rotation, and height of irregular trees are unchanged. Persistent canopy anchors are never removed. Infill canopy and real nearby branches and leaves fade gradually using world position and individual distance rather than replacing each other.
- Movement only refreshes buffers after 64 m (or an equivalent change in world elevation). Turning in place neither creates new roots nor rebuilds CPU buffers. GPU instances do not choose new positions when the view changes.
- Existing same-root near/far pairs for Tohamsan, Danseoksan, Oreung, Samneung, Bomun, Hwangseong Park, and the Eastern Historic Site retain shadow/material properties and switch through complementary screen masks in a narrow band. Branches render nearby without placing two trees in one patch. Small details fade first at a distance; the forest does not become just a painted green floor.
- [Repeated static mesh instancing](STATIC-WORLD-GPU-BATCHES.ko.md) was verified only on Cheomseongdae and Hwangnam Sand instances with matching geometry, material, and behavior. Unique buildings or meshes with different collision, animation, or materials were not forced into a batch.

## Browser comparison

Same tree assets, camera, and lighting; Chromium/ANGLE SwiftShader; 390×700 and 1000×720; 12 frames after discarding the first four in each case. CPU figures are medians for the forest update function. Zero indicates no update in that frame within timer resolution, not a guarantee of zero cost.

| Camera | 390px update ms | 1000px update ms | Median submitted triangles |
|---|---:|---:|---:|
| Near, turning in place | 28.9 → 0 | 28.4 → 0 | 963,340 → 886,910 |
| Near, moving | 29.3 → 0 | 33.5 → 0 | 954,365 → 876,648 |
| Turning at 850 m altitude | 19.0 → 0 | 21.0 → 0 | 226,300 → 270,278 |

GPU geometry submissions dropped by about 8% in near views and increased at elevation as the canopy remained. Software submission time for turning nearby was 0.8→0.9 ms at both 390 px and 1000 px, so this is not evidence of faster GPU execution. The test does not measure live site FPS or phone GPUs. [Raw per-frame values](measurements/forest-continuity-measurements.json).

Reproduce: pull the previous forest module for the [harness](../../tests/forest-render-proof/view.html) with `git show 795cd3a:src/gyeongju-forest.ts` and save it as `tests/forest-render-proof/forest-baseline.ts`. In that file change `../data/` to `../../data/`, and `./gyeongju-forest-data` to `../../src/gyeongju-forest-data`. From the repository root run `npx vite --config tests/forest-render-proof/vite.config.ts --port 5194`, then in a separate process run `CHROMIUM=... PLAYWRIGHT_REQUIRE=... node tests/forest-render-proof/measure.ts`. The comparison copy is not included in production.
