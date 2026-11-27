# Hwarang Exhibition Hall terrain and Seokhyeon-ro connection correction

[Source](HWARANG-ROAD-GRADE.ko.md) · English · [日本語](HWARANG-ROAD-GRADE.ja.md)

We reproduced the problem in Hwarang Village where the hall sat in a rectangular pit and its approach looked like a detached black strip. Instead of masking its two edges, we aligned the grounds and approach to the same height reference. The road itself and original surrounding mountains were not changed.

## Cause
- Baseline commit `7ffe39132eff3176be2b6512c3a65c0fce721d4b`; reproduced with actual regional `gyeongju.glb`, central `road-network-central.glb` and existing hall detail. SHA-256s of road and terrain are in the [reproduction metadata](../../data/hwarang-grade-summary.json).
- The prior detail replaced roughly 118 × 105 m of terrain, matching boundary height over about 16 m. Eighty border probes were off by −0.029 to +0.138 m, but the inside was locally 22–34 virtual meters below surroundings. Geometry was not missing; the terrain folded steeply over a short distance.
- At E −2,880 m / N 3,175 m, site paving was 162.75 m and the separately loaded central paving 188.27 m. Samples differed by up to 27.36 m. These are **vertically exaggerated project coordinates**, not surveyed elevations.
- The [city layout](https://www.gyeongju.go.kr/hwarang/page.do?mnu_uid=2010) identifies the facility. The approach [OSM way 971088526](https://www.openstreetmap.org/way/971088526) is a service road without width or centerline tags. Fallback paving uses only the generator’s 3.3 m default; no unverified markings, stop lines or signs.

## Joining the grounds and road
- The replacement extends to E −3,110 to −2,715 m / N 3,000 to 3,405 m. Actual release boundary heights are fixed; the road section and arrival yard anchors blend with the [Copernicus GLO-30](https://spacedata.copernicus.eu/collections/copernicus-digital-elevation-model) gradient inside.
- The median of three entrance samples from real central-road triangles plus 0.18 m clearance sets the hall datum, moving it from 162.246 m to 183.864739 m. Building, canopy and sign design and horizontal placement stay.
- Blender replacement: 12,624 terrain faces, 364 yard faces and 221 fallback paving faces. When the original central road is loaded, only fallback paving is hidden. The fallback is not a newly surveyed road and appears only when the original central road is not selected; it does not apply to bridges, tunnels or other roads.
- Failure to validate inputs or outputs holds the replacement. Road objects and flight collision ground use the same selection as visible geometry.

## Numerical and visual checks
| Check | Result |
| --- | --- |
| 80 new terrain seam points, max deviation | Below 0.030 m |
| Exact existing paving vs new subgrade, 31 points | Original paving 0.324–0.390 m above |
| Fallback points touching original road | Within 0.045 m of original paving |
| Original central road | Input file and meshes unchanged |
| Chromium WebGL 980 × 660 / 390 × 844 | Loaded before and after; zero page errors. Original road retention and fallback checked. |

The shots use identical review cameras. Chromium isolated the exact terrain, roads and hall layers; it is not a production device performance test.

| WebGL before | WebGL after |
| --- | --- |
| ![Desktop before](../renders/hwarang-grade-web-980-before.jpg) | ![Desktop after](../renders/hwarang-grade-web-980-after.jpg) |
| [Mobile before](../renders/hwarang-grade-web-390-before.jpg) | [Mobile after](../renders/hwarang-grade-web-390-after.jpg) |

[Blender before](../renders/hwarang-grade-blender-before.jpg) · [Blender after](../renders/hwarang-grade-blender-after.jpg)

## Reproduction
1. Preserve the three baseline GLBs and extract regional/road triangles: `node scripts/extract-hwarang-published-terrain.ts assets/gyeongju.glb assets/road-network-central.glb /tmp/hwarang-renderer.json`.
2. Use [road and DSM input samples](../../data/hwarang-grade-context.odbl.json). To extract again, pass original OSM XML, GLO-30 GeoTIFF, existing layout JSON and output path to `scripts/prepare-hwarang-grade-context.py`. OSM © OpenStreetMap contributors, ODbL 1.0.
3. From the original hall Blender run `blender -b <기존-전시관.blend> --python scripts/regrade-hwarang-village.py -- data/hwarang-village-layout.odbl.json data/hwarang-grade-context.odbl.json /tmp/hwarang-renderer.json /tmp/hwarang-grade-build`. Shapely 2.1+ in Blender Python. Final GLB uses the project Meshopt pipeline.
4. `HWARANG_FIXTURE_ASSETS=/path/to/baseline-assets node --test tests/hwarang-road-grade.test.mjs`. Blender comparison: `blender -b <해당-전시관.blend> --python scripts/render-hwarang-grade-proof.py -- before /tmp/hwarang-renderer.json before.jpg`; use `after` for the changed model.
5. Place the Vite proof scene in `scripts/hwarang-web-proof`, the three baseline GLBs and new GLB on matching paths and run `CHROMIUM_BIN=/path/to/chromium PROOF_URL=http://localhost:5191/ node scripts/hwarang-web-proof/run-browser.ts`. Set `PLAYWRIGHT_REQUIRE` to playwright-core if needed.

## Citywide roads: next verification steps
Keep regional fallback terrain, five original road tiles, detailed road marking and furniture, and site-authored roads separate. Compare paving heights, shared triangles and marking sources at the same coordinates to avoid hiding bridges or tunnels as duplicates. Missing overview tiles or detailed roads in a development checkout do not constitute a complete citywide check. Tags on outputs are distinct from actual paint, signs and guardrail installation. This correction is limited to the evidence-backed hall and Seokhyeon-ro connection.

### Separately reported Geunhwa Girls’ Middle School rear boundary
- Identification: the second report image matches the rear of `geunhwa-middle-exterior.glb` in its cream skin, red-brick ends, two white roof layers and pier top pattern. The small brown projection is a pilaster top, not evidence for a rooftop vent.
- The asset has no replacement terrain elevation mesh, only a small 100 × 28 m flat front yard. Current placement registers a regional cut E 1,333–1,517 m / N 4,295–4,424 m. The actual regional DSM at the ends E 1,384 m and 1,470 m (N 4,393 m) is 76.67 m and 103.51 m, versus 91.61 m for the plate. There is no detail ground inside the cut at N 4,400 m, 4,410 m, 4,423 m and 4,296 m.
- Reproduce with `node scripts/audit-geunhwa-ground.mts /path/to/baseline-repo`. This identifies the cause, not a completed repair; join the exact road surface and campus boundary elevations before filling arbitrary planes, while retaining the main building.
