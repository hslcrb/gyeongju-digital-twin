# Vegetation LOD: skip distance calculations when looking around in place

For some forests, even a rotation in place caused the viewer to recalculate the distance-based blend to check which objects fell outside the view. Distance transitions now update only when the camera position changes. When only its orientation changes, the viewer updates only visibility within the view. If just one object remains in view and an instance batch breaks up, the original individual mesh is used again.

When the camera moves, the viewer also avoids square roots in cases that can be decided from the squared distance. The same distance and interpolation formula are used where the near and far models blend or where vegetation gradually fades out. Tree counts and positions, distant silhouettes, materials, field of view, and shadow settings are unchanged.

## Verification with actual GLBs and Chromium WebGL

We rendered the Bomun woodland, Oreung, Hwangseong Park, and Bukcheon flower GLBs at 390×300 for mobile and 900×520 for desktop. Each asset was compared six times for rotation and six times for translation. **Every comparison showed zero changed pixels, with identical draw calls and triangle counts.**

| Asset | Tile distance queries during rotation in place (before → after) | Square-root calls during translation (before → after) |
|---|---:|---:|
| Bomun woodland | 96 → 0 | 186 → 96 |
| Oreung | 480 → 0 | 540 → 66 |
| Hwangseong Park | 444 → 0 | 504 → 84 |
| Bukcheon flowers | 0 → 0 | 642 → 60 |
| Total | **1,020 → 0** | **1,872 → 306** |

The selected Bukcheon scene has no instance batch that needs checking during rotation, so it already skipped those calculations when the camera position was unchanged. Square roots were counted during LOD updates, including some checks for objects outside the view. The roughly 84% reduction in calls is a test measurement, not a measure of FPS, CPU power use, or every path through the full scene.

[Measurements](measurements/paired-distance-measurement.json) · [Bomun, 390px before](../renders/paired-distance-bomun-390-before.jpg) · [After](../renders/paired-distance-bomun-390-after.jpg) · [900px before](../renders/paired-distance-bomun-900-before.jpg) · [After](../renders/paired-distance-bomun-900-after.jpg)

```sh
node --test tests/paired-distance-threshold.test.mts
# Copy the original src/paired-model-lod.ts to proof/baseline.ts.
# Its expected hash is baselineSrcSHA256 in the measurements JSON.
CHROMIUM=chromium PLAYWRIGHT_REQUIRE=playwright-core STATIC_BATCH_FS="$(realpath assets)" PROOF_IMAGE_DIR=/tmp/paired-proof node tests/measure-paired-distance.mts
```

For the comparison, copy the pre-change `src/paired-model-lod.ts` to `proof/baseline.ts`. The expected file hash is `baselineSrcSHA256` in the measurements JSON.
