# Render optimization without altering GLB appearance

[Source](STATIC-GLB-OPTIMIZATION.ko.md) · English · [日本語](STATIC-GLB-OPTIMIZATION.ja.md)

Static GLBs such as terrain, buildings, and roads do not change their internal transforms every frame even when the scene moves. If the model root and parent world matrix match the previous frame, recalculation of all descendant world matrices is skipped. A change to an ancestor transform or to the model’s position, orientation, or scale triggers immediate recalculation. Visibility, materials, lighting, and shadows are unaffected. The optimization excludes the camera, animated sea, moving Draken vehicles, and rigged or animated models. Geometry, materials, textures, and authentication policy are unchanged.

### Reproduction

Use `npm run build` for a normal development build and `node --test tests/static-glb-transforms.test.mts` for unit tests. The measurement builds below temporarily add a browser function for instrumentation only. Use a separate worktree and do not deploy them.

```sh
mkdir -p out
cp src/main.ts out/production-main.ts
trap 'cp out/production-main.ts src/main.ts' EXIT
python scripts/instrument-static-glb-test.py --baseline
npm run build
mv dist out/baseline
cp out/production-main.ts src/main.ts
python scripts/instrument-static-glb-test.py
npm run build
mv dist out/optimized
CHROMIUM=/path/to/chromium SHOT_DIR=out/evidence node tests/browser-static-transform.ts
python scripts/compare-static-glb-scenes.py
```

Real Chromium + SwiftShader at 1280×850 compares model bytes and scenes at fixed times and camera poses. After warm-up it runs three batches of 80 world-matrix updates. The matrix product counts are actual Three.js calls; CPU time covers just the world-matrix traversal. After measuring each view, a separate WebGL render and canvas capture check draw calls, triangle counts, and pixels. These are not FPS measurements: frame limits, waiting for GPU completion, and overall browser speed are not included.

### Results

| View | World matrix products over 80 updates | Reduction | Median matrix-stage CPU time | Draw calls / triangles (identical) | Different pixels |
| --- | ---: | ---: | ---: | ---: | ---: |
| Gyeongju overview | 110,880 → 1,520 | 98.63% | 10.6 → 0.5ms | 1,241 / 1,522,535 | 0 |
| Mount Tohamsan | 111,760 → 2,400 | 97.85% | 11.1 → 0.3ms | 28 / 1,173,917 | 0 |
| Cheomseongdae | 112,400 → 3,040 | 97.30% | 16.1 → 0.4ms | 207 / 1,016,861 | 0 |

All three PNG pairs from the 980×850 canvas were byte-identical. The 23 GLBs in both builds (15,525,480 bytes in total) were also byte-identical. The change removes redundant CPU work for the same scene; it does not lower visible triangle counts, draw calls, or download size.

[Actual optimized citywide view](../renders/static-glb-optimized-overview.png) · [Before/after PNG hashes](../renders/static-glb-pairs.sha256) · [Raw measurements](../renders/static-glb-measurements.json)
