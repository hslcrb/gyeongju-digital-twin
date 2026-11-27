# Gyeongju Digital Twin · GPU instancing for repeated meshes

[Source](STATIC-WORLD-GPU-BATCHES.ko.md) · English · [日本語](STATIC-WORLD-GPU-BATCHES.ja.md)

The original authored GLBs are unchanged. GPU instancing was applied to repeated parts of Cheomseongdae and the window lettering at Hwangnam Sand. Rather than submitting the same mesh repeatedly, rendering sends a list of instance transforms together when they share geometry and material. Individual stone shapes, original positions, materials, colors, textures, and polygon counts were not changed.

## Eligibility

- Select only opaque static parts whose source GLB paths and names were reviewed. Similar names are not enough if mesh or material references differ. Group by spatial cell so a nearby viewpoint does not draw instances across the entire city.
- Preserve original node names, parents, transforms, geometry and raycast targets. Replace only the actual draw with instancing. Instances do not add raycast targets. Do not group elements with differing shadow or layer state, mirrored or sheared transforms, transparency or alpha cutouts, custom shaders, child elements or custom rendering hooks.
- Original assets and Blender files were not overwritten. The original rendering can be restored for regression response or individual node editing. This function does not reinstance moving Draken vehicles, dynamic meshes with ownership and layer policies, unique geometry, or existing vegetation instances.

## Actual WebGL comparison

Rendered the same static assets and cameras in Chromium with ANGLE/SwiftShader. For each size and asset, both modes warmed up and then rendered in 15 alternating pairs at identical camera offsets. Timing is browser-reported milliseconds from `renderer.render` through `gl.finish`, not FPS on physical mobile or desktop devices. Small timing differences have overlapping distributions and do not prove a speed gain. GPU draw calls come from the Three renderer. The table counts only pixels where the maximum RGB-channel difference exceeded 3.

| Asset | Size | Draw calls | Triangles (unchanged) | RGB difference >3 | Median time (ms) |
|---|---:|---:|---:|---:|---:|
| Cheomseongdae | 390×300 | 42 → 26 | 16,364 | 2 / 117,000 | 0.2 → 0.3 |
| Cheomseongdae | 900×520 | 42 → 26 | 16,364 | 14 / 468,000 | 0.2 → 0.2 |
| Hwangnam Sand | 390×300 | 32 → 30 | 23,460 | 0 / 117,000 | 0.2 → 0.3 |
| Hwangnam Sand | 900×520 | 32 → 30 | 23,460 | 0 / 468,000 | 0.2 → 0.3 |
| Road street furniture (experiment) | 390×300 | 186 → 176 | 227,944 | 0 / 117,000 | 0.4 → 0.6 |
| Road street furniture (experiment) | 900×520 | 186 → 176 | 227,944 | 0 / 468,000 | 0.3 → 0.5 |

Road street furniture reduced draw calls but repeatedly took longer at both sizes, so the experiment was not enabled by default. This compares individual assets, not whole-city performance. Unit tests also independently checked baseline triangles, bounds and original node transforms for Cheomseongdae and Hwangnam Sand.

To reproduce the full raw verification on a machine with Chromium:

```sh
node --test tests/static-world-batches.test.mjs
CHROMIUM=/path/to/chromium node tests/measure-static-world-batches.ts > static-world-batches-results.json
```
