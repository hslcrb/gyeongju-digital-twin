# Northern Bomun Lake shore: locally reconciling existing water and DSM (B19)

[Source](BOMUN-NORTH-SHORE.ko.md) · English · [日本語](BOMUN-NORTH-SHORE.ja.md)

## Observation and scope

On the northern shore at Sinpyeong-dong, original 250 m-class regional terrain lies above Bomun Lake's flat mesh, concealing water even in areas that imagery shows are wet. This is **a display conflict between two input models**, not flooding or a change in water level. B18 added landward grass and canopy only and did not address it.

- The [city lakeside trail guide](https://gyeongju.go.kr/tour/page.do?mnu_uid=4740) and [public map](https://www.gyeongju.go.kr/design/tour2019/file/dullegil/dullegil_leaflet.pdf) identify the same north shore and public route. The [city's example photo](https://gyeongju.go.kr/design/tour2019/img/sub/bomun2Course11.jpg) helps distinguish water and land, but is not elevation data for the corrected sections.
- © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright). We compared [lake 28419792](https://www.openstreetmap.org/way/28419792) and [path 441854114](https://www.openstreetmap.org/way/441854114). The original water mesh and OSM shoreline do not share a water-level datum, so their boundaries were not treated as equivalent.
- [Esri World Imagery example tile](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103076/225210), z18 x225209–225211 / y103075–103077. Light wet sediment was excluded. We traced only clear blue-green water another roughly 3–5 px inward, away from gates and docks. Imported orthophoto and official photo pixels are not distributed as models or textures.
- The water reference stays at exactly **195.49560546875 displayed m from original GLB `수역_28419792`**. This is neither a measured November 2026 level, depth or storage volume, nor an official datum. Water mesh, height, material, waves and detail ordering are unchanged.

## Modeling

- A small DSM section at displayed x 5850–6082 and north y 1760–1905 m is replaced using the same original triangles and colors. Corrected areas lie at least 2 m inside the OSM lake, 1.5 m inside the original water mesh, and in definite aerial water. Minimum distance to the trail is 16.95 m; B18 vegetation stays at least 16.84 m from the replacement rectangle. B13, Floating Stage, Mulneoul Bridge and other terrain, bridges and paths remain uncovered.
- The original vertex planes were cut at triangle–allowed polygon intersections and subdivided about every 1.05 m. No corrected triangle projects into protected surfaces. Blended weights lower only what is needed and transition gently to already-visible water; terrain already low enough is not raised. The lower bound, 0.28 displayed m below water, is a **visual clearance offset**, not surveyed bathymetry.
- Outside the replacement rectangle original texture, colors and orientation remain; original vertex colors are interpolated inside. Corrected normals blend smooth-slope and original normals to soften seams. Water hides terrain adjusted below it. This local pass does not solve coarse shorelines in adjacent untouched DEM.
- The world GLB has only `Terrain_BomunNorthShore_Reconciled`. Only a successful world load adds the narrow clip rectangle to the original `Copernicus_DSM` via existing compositing. A preserved 0.25 m original DSM overlap prevents float cracks, while surface depth priority reduces flicker. Lake and path meshes are not cut. Failed loads add neither new terrain nor clip. Existing flight recognition uses the `Terrain_` priority to prefer the replacement floor here.

## Checks

- The 2 m survey grid contained about 8,012 points; original terrain hid existing water at 7,219. All 3,225 in the initial narrow validation window sat +2.58 to +8.19 displayed m above it.
- Actual final/original GLB pairing at 1 m density: 33,640 pairs. Existing water becomes visible at 17,325 of 29,817 formerly hidden samples. They connect to the 2,831 already open samples, with zero isolated pools on the grid. Heights of 2,035 out-of-scope protected samples stayed unchanged. Decimals indicate model verification, not survey precision.
- 1,508 pairs across four active clip edges: maximum height deviation 0.000556 displayed m, vertex color 1.78e-8 linear RGB, normal 0.000118 rad. Actual Meshopt GLTFLoader in Node verified the existing water remains in place at its original height without drawing a new water surface.
- Two Cycles views and same-camera before/after comparisons were saved. Original DSM/water collections in Blender are for rendering checks only, not in final GLB. Same-camera comparison shows formerly isolated patches connecting to original water.
- Local Vite production build with actual Chromium/WebGL. Relevant assets only, testing desktop and 390 px, regional return, preservation of B18, B13, Floating Stage and Mulneoul Bridge, and original terrain when the new GLB is deliberately blocked. Simple water-color pixel comparisons between equal desktop cameras corroborate the improvement but do not measure actual surface area. This is not live deployment or current physical conditions.

## Regeneration

```sh
node scripts/extract-bomun-shore-terrain.ts assets/gyeongju.glb data/bomun-north-shore-terrain.json
python scripts/analyze-bomun-shore.py path/to/osm.xml path/to/bomun-north.odbl.json
blender -b -t 4 --python scripts/build-bomun-shore.py -- --render
node scripts/pack-bomun-shore.mts models/bomun-north-shore.raw.glb assets/bomun-north-shore.glb
BOMUN_REGIONAL_GLB="$PWD/assets/gyeongju.glb" node --test tests/bomun-north-shore.test.mjs
python scripts/prepare.py path/to/repo > integration.patch
```

Set `BLENDER_VENDOR` to the Shapely path compatible with Blender Python. Analysis needs B18's comparison file `bomun-north.odbl.json`. Node CLI and browser tests verify only this correction.

[Lake ground scene in the Round 19 editable Blender source](../../../models/gyeongju-night-facilities-19.blend). The web alters the same ground extent only after success; free flight uses the new surface. Original water is unchanged. Existing minimum flight clearance of 3.2 displayed m is applied above the new ground, which is lowered at most 0.28 displayed m below original water by this correction.

![Same-camera Chromium comparison of the concealed lake before and after correction](../../renders/bomun-north-shore-browser-comparison.jpg)
