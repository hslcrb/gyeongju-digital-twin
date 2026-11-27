# A continuous Gyeongju 3D scene, not isolated building views

## Problem and design criteria

Previously, even if assets had world coordinates, the viewer hid the previous model the moment the user selected another site. Roads and terrain next to the building could not be seen together, and returning to the regional view after selecting a site effectively swapped models rather than zooming. Regional terrain, the old town, Gampo, connecting corridors and the existing exterior models now share the same scene parent and their existing world coordinates. The menu computes the camera center, orientation and distance. The regional-view button resets only the camera.

## Assembly rules

1. After drawing the regional GLB first, two background jobs attach existing assets sequentially. Files are split for loading only; no file's coordinates are redefined and no model is shown in an isolated view. If a request fails during navigation, terrain and buildings already attached remain in place. Selecting the site can retry only the failed file.
2. Regional data that duplicates high-resolution terrain or street models in the old town and Gampo was clipped only inside the relevant rectangles to reduce overlap. Municipal railways, terrain elsewhere and other facilities such as Gyeongju Station remain. For Geunhwa Girls’ Middle School, the previous education-location marker is hidden only once the detailed façade is loaded. Cheomseongdae and Woljeonggyo replace the regional conceptual models by name. At Hwangnamgwan and the Community Culture Center, only some approximate walls and roofs within each detailed building footprint were removed, leaving the surrounding roads and terrain.
3. In the first still, high terrain triangles obscured the front of Geunhwa Girls’ Middle School and the cut boundary looked open. A missing patch also appeared behind the water at Woljeonggyo. `prepare-world-ground.py` estimates boundary heights from the existing elevation grid and adds a small grid to soften the grounding steps at those two sites only. The default camera at Geunhwa Girls’ Middle School was also raised. This does not improve regional elevation accuracy, and seam color differences, steps on some roads and Gampo tile-edge errors can remain.
4. A logarithmic depth buffer handles distant terrain and building parts only a few meters across in the same perspective. Moving close does not decrease the far clipping distance and make the surroundings disappear.

## Editable Blender scene

```sh
npm ci
python scripts/prepare-world-ground.py
node scripts/unpack-world-glbs.mts /tmp/gyeongju-unpacked
blender -b --python scripts/assemble-world.blender.py -- \
  /tmp/gyeongju-unpacked /tmp/gyeongju-world.blend
```

Decode the repository's existing Blender-derived GLBs and import them into named collections in the same file, editable in the city's meter-based coordinates. Decompression does not normalize individual model positions. The original source files are unchanged. The editable Blender scene preserves both regional and close-range terrain and does not bake the region clipping performed by the web-only shader. When editing, hide overlapping base collections as appropriate. OSM is not fetched live in the browser. Sources and quality limits for new road and shop data are documented separately for each task.

## Scope of verification

- TypeScript/Vite build and continuous-scene regression tests. Chromium at 1280×850 and 390×844 verified background loading without clicks after initial display on one canvas, detail selection, retry of the affected Gampo file after a 403, preservation of the same detail list after restoring the regional camera, and no WebGL shader errors.
- In the two captures of the school frontage and Woljeonggyo, we visually verified that the initial large terrain gaps disappeared. The Hwangnamgwan capture preserved the buildings and city context around Poseok-ro.
- The baseline browser tests used the environment's regenerated regional scene. The deployed repository's existing regional GLB is not part of this change. Local Chromium and behavior behind an approved Cloudflare account are separate verifications.
- Combining the scene is not the same as taking measurements from photographs and reconstructing buildings throughout Gyeongju. Existing approximate OSM footprints, terrain sources and accuracy, and the scope of interiors, walking and surveying are unchanged.
