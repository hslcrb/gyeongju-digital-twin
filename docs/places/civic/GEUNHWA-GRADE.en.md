# The rectangular terrain seam behind Geunhwa Girls' Middle School

[Source](GEUNHWA-GRADE.ko.md) · English · [日本語](GEUNHWA-GRADE.ja.md)

## How the screenshot location was identified
Comparing the second report image with the actual deployed main-building mesh matched the long flat cream surface, red brick at both ends, white double roof, front pilasters visible above it and two roof protrusions. The scene shows **the rear of the main Geunhwa Girls' Middle School building**, not Hwangseong Elementary. This is a front-focused model from public photos and does not verify every rear feature, including windows. This work did not modify the building or roof protrusions.

Baseline `7ffe39132eff3176be2b6512c3a65c0fce721d4b`. The original terrain cut spans E 1,333–1,517m / N 4,295–4,424m. The school GLB contains only a small 100×28m flat slab and front terrace as ground. In the deployed regional DSM, elevations at E 1,384 and 1,470m (N 4,393m) were 76.67m and 103.51m. The original front slab is around 91.61m. At N 4,400m, 4,410m, 4,423m and 4,296m inside the cut, the school model has no ground at all. Other layers visible behind it do not necessarily join the regional ground correctly. These are virtual project elevations, not surveys.

## Ground repair model
- Preserve building meshes, placement and front slab. Add just one Blender mesh filling E 1,310–1,530m / N 4,265–4,450m where regional terrain is cut. These are world E/N coordinates. App X/Z terrain extent is `[1.310,-4.450,1.530,-4.265]`; inset the shader cut 0.25m on each side to prevent subpixel gaps.
- Match cut-boundary heights, vertex colors and regional vertex normals from actual deployed terrain triangles. Join ground touching the building just below the existing slab at 91.61m and gradually blend into regional terrain away from it and protected roads. Terrain mesh: 4,799 vertices/9,320 faces. No new paving, paint, fixtures or buildings are overlaid.
- Classify OSM [Geunhwa Girls' Middle and High School approach 1238003411](https://www.openstreetmap.org/way/1238003411), [Wonhwa-ro 1165014312](https://www.openstreetmap.org/way/1165014312) and [Geunhwa Girls' High School pedestrian overpass 958368684](https://www.openstreetmap.org/way/958368684) separately. Protected widths are 7m, 15m and 8m for the approach, arterial and elevated path respectively. These are terrain no-edit widths, not real carriageway widths.
- At 80 regional seam points and along the OSM approach centerline except the covered terminus, maximum deviation from prior regional terrain was 0.000036 virtual m. Previously empty points in the cut now contact terrain.
- Mounting the original northeast tile in the same scene showed that 68 samples at the approach terminus, formerly exposed by the cut, lay up to 1.881m below original regional terrain. We did not lower the right-hand arterial or entire main building. Near the approach terminus E 1,377.62–1,393.55m / N 4,305.66–4,314.82m, we lowered ground locally based on exactly two original asphalt triangles and blended it into adjacent areas. Actual pavement vertices, faces and paint files are unchanged.

## Verification with original roads and deployment conditions
We actually decoded northeast original Git blob `af62a8815646c45190eaf9b4d9ba340e48c6d905` (SHA-256: `9663e1fa14e3753f79ddcd7f87b9f9ad77d6d199f97d0bf2f627c9e0e8e5830a`). Comparing surface extents from exactly five original road tiles confirmed that pavement in the terrain window belongs to the northeast tile. Northwest, southwest, southeast and central tiles had no pavement surfaces there.

| Check | Result |
|---|---:|
| Actual northeast asphalt, gravel and paving-stone samples | 2,309 points |
| Burial, new coverage and verification failures after repair | 0 each |
| Minimum clearance over exact roads | 0.3451 virtual m |
| Maximum localized cut near approach end | 2.2258 virtual m |
| Maximum change beneath roads away from approach end | 0.000036 virtual m |

`scripts/geunhwa-grade-road-readiness.ts` approves repaired ground only after verifying original SHA and actual road samples. It requires at least 2,000 pavement samples, zero new coverage, burial or unverified samples, and at most 0.20 virtual m change outside the terminus and in overall upward movement. Missing tiles, changed files and pavement collisions fail automatically. The browser switches from the original cut only after the full road tile layer and school object actually load.

| Before | Verified repair candidate |
|---|---|
| ![Original rear of Geunhwa Girls' Middle School](../../renders/geunhwa-grade-web-980-before.jpg) | ![After terrain repair](../../renders/geunhwa-grade-web-980-after.jpg) |
| [Original mobile](../../renders/geunhwa-grade-web-390-before.jpg) | [Mobile repair](../../renders/geunhwa-grade-web-390-after.jpg) |
| [Original Blender](../../renders/geunhwa-grade-blender-before.jpg) | [Blender repair](../../renders/geunhwa-grade-blender-after.jpg) |

Same QA camera renders of the actual school, regional terrain and northeast road tile. The bright sky color in the baseline render is background beyond the cut; soil or other layers hide parts of it in the full site. Blender imports only triangles from the original road intersecting the review window. These images are not a citywide view displaying all forests and surrounding layers.

## Reproduction
1. Compare actual baseline terrain and school original with `node scripts/audit-geunhwa-ground.mts /path/to/baseline-repo`.
2. Use [OSM input](../../../data/geunhwa-grade-context.odbl.json). If original data is needed, download the map from the OSM API URL in the file and prepare it with `python scripts/collect-geunhwa-grade-context.py original.osm context.json`. © OpenStreetMap contributors, ODbL 1.0.
3. Run `node scripts/extract-geunhwa-published-terrain.ts <baseline-gyeongju.glb> /tmp/renderer.json <original-road-network-northeast.glb>`. Then build Blender and GLB with `blender -b --python scripts/regrade-geunhwa-ground.py -- data/geunhwa-grade-context.odbl.json /tmp/renderer.json /tmp/geunhwa-grade`. Requires Shapely 2.1 or newer in Blender Python.
4. `GEUNHWA_FIXTURE_ASSETS=/path/to/baseline-assets GEUNHWA_EXACT_NE=/path/to/road-network-northeast.glb node --test tests/geunhwa-road-grade.test.mjs`. For browser verification, run `npm run dev` at repo root, then `CHROMIUM_BIN=chromium node scripts/geunhwa-web-proof/run-browser.ts`. Original GLBs and modules are read from current repository paths.
5. `node scripts/unpack-proof-meshopt.mjs <existing-Geunhwa-GLB> /tmp/school.glb` creates only an uncompressed copy for Blender review. Render comparisons with `blender -b --python scripts/render-geunhwa-grade-proof.py -- after /tmp/school.glb assets/geunhwa-continuous-grade.glb /tmp/renderer.json after.jpg` or `before`.
