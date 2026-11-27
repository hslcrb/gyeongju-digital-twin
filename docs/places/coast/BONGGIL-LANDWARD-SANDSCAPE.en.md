# Landward sand and short grass at Bonggil Daewangam Beach · development log

[Source](BONGGIL-LANDWARD-SANDSCAPE.ko.md) · English · [日本語](BONGGIL-LANDWARD-SANDSCAPE.ja.md)

Rather than rebuild all of Bonggil Daewangam Beach, we enhanced one inland patch of the northern sand between the Daejongcheon estuary and Daewangam with new Blender meshes. It includes dry sand colors, small pebbles and part of the narrow landward grass visible from above. Existing coastline, sea waves, the reef of King Munmu's tomb and the Igyeondae view were not modified.

## Sources and scope

- Gyeongju City's [Beaches of Gyeongju](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4713), [public beach guide and photograph](https://www.gyeongju.go.kr/tour/page.do?area_uid=157&cmd=2&code_uid=1016&mnu_uid=4718&pageNo=2&sortKwd=), and [city field description of coastal pebbles](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1342&parm_bod_uid=169042&step=258). Dimensions for the whole beach in these documents do not define the new model's actual footprint.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Only the actual beach interior was clipped from public beach [564995117](https://www.openstreetmap.org/way/564995117) and mainland coastline [22493499](https://www.openstreetmap.org/way/22493499). [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 x225358–225359/y103172–103173 confirmed sand color and small patches of green. We excluded overlaps with mapped roads, buildings, parking and farmland. No photos or aerial tiles are in the distributed file.
- Sand and pebble landscape 2,308.78m² and grass 16.04m². Working extent x 24,548.99–24,634.20m / northing y -10,076.71 to -9,985.25m. The waterside edge is conservatively at least 9.50m inland of the OpenStreetMap coast. We did not infer existing species, individual stems, precise ground, water level or wave height.

## Render meshes and existing files

- A thin physical surface follows the existing regional `gyeongju.glb` Copernicus DSM triangles. Each polygon fades to existing DSM vertex colors at its edge, without reclipping the coastline. A few centimeters of maximum rise in display coordinates avoids Z-fighting and adds close-range relief; it is not a measurement of real sand height.
- Four groups: dry sand base, 155 solid small stones, a narrow soil surface for grass, and 47 low plants. There is no path to the shore and no new stairs, bridge, barrier, water, waves or buildings. It does not describe entry into water or access to Daewangam.
- The model's bounding box does not overlap existing `munmu-daewangam.glb`, `igyeondae-pavilion-exterior-city.glb`, `gampo-nature-coast.glb`, or the detailed Najeong and Oryu models. The web runtime adds only Vite place metadata and the model; East Sea waves, regional shaders and composition, and other sites are unchanged. Local copies of the original DSM and East Sea in Blender remain for edit review only and are excluded from the GLB.

## Reproduction and verification

`extract-bonggil.py` (OSM and independent aerial material), `extract-bonggil-terrain.ts` (actual existing GLB), `build-bonggil-landward.py` (editable Blender and two Cycles images), and `pack-bonggil-landward.mts` (Meshopt GLB). Location and source scope: `data/bonggil-landward.odbl.json`. Reference DSM and sea level are not exported.

`BONGGIL_REGIONAL_ASSETS=assets node --test tests/bonggil-landward.test.mjs` opens the actual WebGL GLB, then compares DSM and water in the original coast using paired rays. It checks actual 3D bounds for contact with five nearby facility GLBs and verifies that the beach has neither duplicate new water models nor invented access paths. Actual Chromium review covers the beach and grass site and the Daewangam and Igyeondae views. These details are a virtual scene, not real-time beach conditions.

Final 1,115 sample pairs (89 grass): maximum +0.04102m above the original terrain, minimum vertical separation 4.758m from the original East Sea display plane, and minimum horizontal separation 9.563m from original shoreline reference points (sample-based). These are scene measurements for checking collisions with the existing model, not hydrology, depth or observed water level. The coast's coarse regional DSM colors and shape are unchanged; the web brown sand patch only displays inside this land area and does not make the entire shoreline realistic.

Actual Chromium review: desktop and 390px sand and grass view, regional return, original GLBs in existing Daewangam and Igyeondae views, and preservation of the original city and East Sea when the new GLB download was deliberately failed. Two Cycles images and actual WebGL captures were saved separately.

[Editable Blender file for iteration 14](../../../models/gyeongju-night-facilities-14.blend)

![Two actual Blender Cycles images of landward sand and the small grass patch](../../renders/bonggil-cycles-overview.jpg)

[Actual Chromium at two widths](../../renders/bonggil-web-overview.jpg) · [Existing Daewangam](../../renders/bonggil-browser-reef.jpg) · [Existing Igyeondae view](../../renders/bonggil-browser-pavilion.jpg). Beach and regional terrain outside the patch retain their earlier treatment, so color and texture may differ. The overlay is at most 0.04102m above ground; no island or new waterway was added.
