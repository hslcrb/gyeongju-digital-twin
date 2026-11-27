# Hwarang Hill south of Danseoksan: grassland crowns and low shrubs

[Source](DANSEOK-HILL-WOOD.ko.md) · English · [日本語](DANSEOK-HILL-WOOD.ja.md)

## What this scene covers

This is not new forest painted onto Danseoksan’s summit. The summit POI (35.7946190°N, 129.0889232°E) keeps its location and regional terrain. The work adds isolated crowns to the dry Hwarang Hill grassland about 2.69 km south, centered near WGS84 35.770481°N, 129.090310°E. “Grassland crowns south of Danseoksan” and “Pine needles and bark” show the same geography at different distances and angles. The meditation rock itself, cliff surveys, Sinseonsa, observation decks, facilities, people, Suuiji, and hiking-route geometry are not added.

| Evidence | Scope |
|---|---|
| [Gyeongju recommended scenery](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4870), [official Hwarang Hill meadow photo](https://www.gyeongju.go.kr/design/tour2019/img/sub/course/bestshot4.jpg) | Identifies the mix of old bent pines, tall broadleaf trees, and smaller crowns at varying heights only. No signs were modeled. |
| [City magazine material from Gyeongju National Park](https://www.gyeongju.go.kr/webzine/GJstory/vol169/html/post/6101.html) | Distinguishes the summit and Sinseonsa approach from Hwarang Hill to the south and confirms scattered old pines on the grassy southern ridge. |
| [KNPS Gyeongju park map](https://www.knps.or.kr/front/portal/visit/parkMap.do?parkId=121900) · [OSM national park boundary](https://www.openstreetmap.org/relation/13117408) | Confirms the main peak’s relation to the ridge toward OK Training Center. Not a hiking guide. |
| [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 x225071–225073/y103145–103147 | Clues to crown locations and green-space edges. The centers of 22 representative aerial crowns approximate ground roots. Images and aerial surface outputs are not embedded in the bundle or source. |
| [Local OSM map](https://www.openstreetmap.org/#map=17/35.7705/129.0904) | Ten mapped planar lines are only protective model bounds for interpreting grassland edges. No access rights, openings, paved widths, or hiking conditions were inferred or displayed. Abbreviated ODbL values and way IDs: `data/danseok-hill.odbl.json` © OpenStreetMap contributors. |
| Regional Copernicus DSM in `assets/gyeongju.glb` | Blender and WebGL use existing visual heights for grounding. The project's display scale applies; these are not measured elevations per tree. |

The original sloping landscape keeps its horizontal coordinates. Aerial imagery does not establish each tree’s species, height, trunk location, or today’s seasonal color. Visible crown types were reconstructed representatively; the 22 trees are not a census. The DSM’s coarse ridge profile is unchanged.

## Blender work

- Six pine shapes have continuous curved trunks, bark grooves, large and small branches at different heights, and individual thin needle meshes. Three tall trees are spreading multi-stem broadleaf crowns. Six young crowns and seven low shrubs are separate forms whose leaves and stems remain distinct in close-up. Five grass pockets contain 15,008 actual grass-blade ribbon faces grounded on terrain. No flat color cards, background photos, or solid green crown blobs were used.
- All 22 trees have identical world matrices between reduced-distance and detailed meshes. The far meshes reduce triangles but preserve branch tips and the same individual-leaf distribution to maintain trunk and silhouette. Switch distances vary by tree and use hysteresis. No unnecessary dynamic vegetation loop is added around the southern hill.
- Fifteen small ESA masks remove only overlaps close to tall and young crown radii. Low shrubs do not erase tall trees. Masks apply only after successfully loading the GLB. Distant city woodland, unrelated forest edges, DSM, water, paths, and other sites’ authentication and deployments are unaffected.
- At these two viewpoints only, existing sunlight casts shadows between trunks and terrain. Original terrain geometry, color, normals, and heights remain unchanged; leaving restores previous shadow settings. The model does not replace actual terrain, buildings, and trees with surveyed measurements.

## Files and verification

- Browser: `assets/danseok-hill-wood-edge.glb`, 2,510,580B. Encoding checks a 1 mm upper bound on Meshopt positional compression error. No standalone background, images, roads, or water.
- Source: `models/danseok-hill-wood-edge.blend`. Individual tree objects; tall trees, small crowns, grass, and review cameras separated. A small copied DSM section serves Blender context only and is not exported to GLB.
- Actual 1110×720 Cycles: `models/danseok-wood-hill.jpg`, `models/danseok-wood-pine.jpg`. Shows the new vegetation and part of the original local terrain, not field photos or browser captures.
- Actual Chromium SwiftShader WebGL: `models/danseok-browser-{desktop,mobile,detail}.jpg`. At 760px and 390px the distant view has all 22 simplified meshes; close-up replaces some of the very same 22 with detailed meshes. Node tests verify grounding, at least 0.600 m separation of mapped path planes from actual crown radii, identical 22 world matrices after real glTF decode, and branch/leaf LOD boundaries. For 22 root rays against the original DSM, the 67 mm design grounding offset has a maximum error of 0.454 mm; 974 grass root samples deviate up to 8.46 mm; projected crown width varies up to 0.576 m across 22 crowns. Six production-build Chromium scenarios passed, including far 0/22, near 9/13, regional reset, original summit, Samneung, and new GLB failure.
- Generation: `scripts/extract-hill.py` (OSM and aerial points) → `scripts/extract-hill-terrain.ts` (existing DSM) → Blender `scripts/build-hill.py` → `scripts/pack-hill.mts` (Meshopt) → `scripts/meta-hill.py` (views and masks). Blender Python needs Shapely; set `BLENDER_VENDOR` to its install path.
