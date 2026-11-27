# Northern Bomun Lake shore: a narrow landward vegetation addition (B18)

[Source](BOMUN-NORTH-VERGE.ko.md) · English · [日本語](BOMUN-NORTH-VERGE.ja.md)

## Scope and evidence

Only **vegetation northeast of the existing paved path, on the landward side**, was modeled on the Sinpyeong-dong northern shore. Anchor approximately 35.848569°, 129.278832° (exact values in `src/bomun-north-places.json`). This does not landscape the lake or both sides of the path. It does not overlap B13 western lakeside woods, Mulneoul Bridge, the Floating Stage, Bomun Pavilion or Donggungwon.

- The [city's lakeside path guide](https://gyeongju.go.kr/tour/page.do?mnu_uid=4740) and [public loop map](https://www.gyeongju.go.kr/design/tour2019/file/dullegil/dullegil_leaflet.pdf) confirm a public section linking the Floating Stage to Bomun Lakeside Plaza. [City route photo 11](https://gyeongju.go.kr/design/tour2019/img/sub/bomun2Course11.jpg) provides context for the wider route; it does not certify that individual grasses or trees are shown.
- © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright): [lake 28419792](https://www.openstreetmap.org/way/28419792), [existing path 441854114](https://www.openstreetmap.org/way/441854114), [landward canopy 1501239476](https://www.openstreetmap.org/way/1501239476); use the [extract API](https://api.openstreetmap.org/api/0.6/map?bbox=129.2765,35.841,129.293,35.85). Roads, buildings and barrier points in public maps are exclusion masks only, not operational findings. Even where canopy lies on both sides, this pass covers only the landward side.
- [Esri World Imagery check tile](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103076/225210), z18 x225209–225211 / y103075–103077. We compared mapped paving, shade and three small sunny openings, excluding mismatched borders, formal beds and open pavement. Original aerial and city photos are not embedded in web assets or Blender textures.
- No scanned individual locations or species inventory exists here. Widths, heights, root and leaf sizes are representative approximations of aerial canopy cover. No claim is made about season-specific blossoms, water depth, level, or measured embankment height.

## Implementation

- Aligned to actual `Copernicus_DSM` vertices and triangles in `assets/gyeongju.glb`. Grass ground conforms to the original triangle boundaries in three pockets (63.10 m² total); additional and original vertex colors blend at the pocket edge. Copies of terrain and lake remain for Cycles QA only and **are not exported to the web**. Live water and terrain elevation are unchanged.
- 13 representative trees in two aerial canopy pockets totaling 423.06 m². Trunks, main and fine branches and folded leaves are independent geometry, not spots or photo alpha. All 194 grass tufts have rooted folded geometry of varied widths and do not extend onto the path.
- Four placed groups in the Meshopt GLB share roots, rotations and sizes between detailed and light variants. Detailed leaves around 48–83 m from group centers, with ±6 m hysteresis; farther out the structure, leaf outline and color remain. Returning to overview does not switch them all off. `bomunNorthCanopy` reports visible GPU groups, not tree count.
- Only overlapping existing ESA trees in two pockets are excluded via `setLocalPlantingPolygons` after successful GLB load. Failed or stopped loads do not apply exclusions. No road, bridge, fence, access, fountain or lake geometry is deleted or modified.

## Verification

- Four Node tests extract original triangles in the narrow area and raycast **3,349 points** against terrain, lake and walkway meshes. Grass base maximum lift 0.05273 m, minimum displayed height above original lake 7.57167 m, minimum distance from feature exclusion mask 0.11992 m. These confirm dry modeled ground. Even the conservative enclosing canopy radius stays at least 0.35 m from exclusion masks.
- Minimum new-to-existing model AABB separations: western shoreline woods 755.9 m, Mulneoul Bridge 1,104.2 m, Floating Stage 381.8 m, Bomun Pavilion 1,167.5 m, Donggungwon 1,278.7 m. This uses actual GLBs.
- Two Blender Cycles checks. The original DSM bank step and approximately 250 m simplification hide part of the original water outline from some angles. No added water patch, fake reflection or invented viewpoint disguises this. The second low view checks grass and contact.
- Chromium opened a Vite production build from a repo copy. Only relevant scenes and data were allowed; unrelated large regional assets were blocked to isolate the pass. Four light groups appear at desktop and 390 px far views, four detailed groups at the close view, and far canopy remains after overview return. B13, Mulneoul Bridge and the Floating Stage still open; blocking the new GLB retains the original regional GLB and ESA forest. Not a live deployment result.

## Regeneration

```sh
python scripts/extract-bomun-north.py path/to/osm.xml data/bomun-north.odbl.json
node scripts/extract-bomun-north-terrain.ts assets/gyeongju.glb data/terrain.json
blender -b -t 4 --python scripts/build-bomun-north.py -- data/bomun-north.odbl.json data/terrain.json models --render
node scripts/pack-bomun-north.mts models/bomun-north-verge.raw.glb assets/bomun-north-verge.glb
BOMUN_REGIONAL_GLB="$PWD/assets/gyeongju.glb" BOMUN_ASSETS_DIR="$PWD/assets" node --test tests/bomun-north.test.mjs
```

Use Python Shapely 2.1+. Set `BLENDER_VENDOR` to the installation compatible with Blender's Python. `scripts/prepare-bomun-north-integration.py` creates a patch from the target source. The benchmark accepts the actual preview URL and local Chromium path.

[Round 18 editable Blender](../../../models/gyeongju-night-facilities-18.blend) · [390 px browser](../../renders/bomun-north-browser-mobile.jpg) · [Close-up foliage](../../renders/bomun-north-browser-near.jpg). No part of this vegetation change moved or expanded Bomun Lake's partially hidden water surface.
