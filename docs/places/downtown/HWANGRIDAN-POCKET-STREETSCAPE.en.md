# Poseok-ro 1050beon-gil pocket park: streetscape development notes

[Source](HWANGRIDAN-POCKET-STREETSCAPE.ko.md) · English · [日本語](HWANGRIDAN-POCKET-STREETSCAPE.ja.md)

Rather than repave all of Hwangridan-gil, we started with a small rest area photographed by Gyeongju City in 2024. Gray stone pavers, low roadside edging, timber circular seating, wire cages filled with stone, separate benches, a tiled wall and dark light fixtures are Blender meshes with physical thickness. The existing carriageway and storefronts, the 1083 Poseok-ro ten-won bread shop, existing Hwangridan shop files and stone wall west of Daereungwon stay unchanged.

## Identifying the location

| Evidence | Used for | Not used for |
| --- | --- | --- |
| [2024-03-25 Gyeongju City announcement](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1335&parm_bod_uid=273854&step=258) and [original city photo](https://www.gyeongju.go.kr/upload/board/board_1335/bod_273854/1CD78B616A1E48B889C73C3AFBB2CBDF.jpeg) | Poseok-ro 1050beon-gil, the wall and rest area's forms, leafless tree silhouettes, wood and metal against pale stone | The photo was not a texture. Later condition and tree species are not confirmed. |
| [1050beon-gil OSM 42433932](https://www.openstreetmap.org/way/42433932), [left approach 42433933](https://www.openstreetmap.org/way/42433933), [right alley 1576330987](https://www.openstreetmap.org/way/1576330987), [Hwangnam Galbi No. 33 in the photo background OSM 14305745501](https://www.openstreetmap.org/node/14305745501) | Road and building identity and orientation; No. 33 photo as a landmark only | The shop address pin is not the park center. © OpenStreetMap contributors, ODbL. |
| [Esri World Imagery level 19 tile](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206177/450323) and three surrounding tiles | Visible park corners and four circular fixtures, local conversion resolution roughly 0.247 m/pixel | No imagery pixels or map data redistributed in GLB or development notes. Imagery alone does not give elevation or absolute surveyed dimensions. |

We connected the city photo's sign to shop No. 33 on the public map, then overlaid roads and OSM outlines on imagery. This is not the nearby eastern alley intersection. The rest area is just southwest of Hwangnam Galbi and north of Poseok-ro 1050beon-gil: world X 161.02–173.94 m, north 270.19–279.04 m. Edges were conservatively clipped between the aerial photo and current road GLB. Sizes and tree shapes are modeling estimates, not surveys or structural or accessibility checks.

## Modeling method

- **Pavers and road seam:** the gray floor is not one plane or a tiled photograph. 258 staggered slabs have 8 mm joints, roughly 23 mm thickness and a separate base. Edge slabs are cut to the site. Bands are segmented meshes only on the front and west edges. No unconfirmed drains or curb extensions were added. Original terrain before the road mesh begins stays separate.
- **Stone wall:** pale foundation stones, earth/ochre band, rounded gray stones and black tiled cap are distinct meshes and materials. Tile channels are not flattened into one dark surface. This only borders the park, not the long Daereungwon wall.
- **Circular seats and trees:** four circles follow the visible arrangements. Wire is real vertical/horizontal geometry rather than a dark stone pattern. Staggered stone joints, short individual timber seat slats, pale mineral ground and standalone benches are distinct. Three identifiable trees have tapered trunks, fine branches, supports and knots. No unverified tree or support was put in the fourth circle.
- **Lighting:** two low rectangular fixtures approximate the photo. The eight gobo projectors mentioned by the city for the opposite sidewalk have unverified positions, output and patterns, so this model does not claim to reproduce those projections or real nighttime lighting.
- **Surfaces:** the paving grain crops joint-free areas from Amal Kumar’s [Granite Tile 04](https://polyhaven.com/a/granite_tile_04), desaturated to match the gray photo. Stone and wood use CC0 [Rock Boulder Dry](https://polyhaven.com/a/rock_boulder_dry) and [Dark Wooden Planks](https://polyhaven.com/a/dark_wooden_planks). Some albedo was adapted for dark tiles, soil and stakes, reusing normal maps. No local stone scans are claimed. Photos and tiles were checked for placement only.

## Verification

- The Blender source uses the world transform and packs materials internally. Editable .blend and final Meshopt GLB are separate. Build needs no original photographs or external texture server.
- The final GLB was decoded directly in Three.js GLTFLoader and Meshopt to check names, bounds, heights, UVs, textures and triangles. 537 projected local candidate triangles across seven old-town roads/buildings/facility GLBs were compared. Of 22 close checks, none had positive-area overlap. A positive control using actual asphalt triangles prevents vacuous success. Sidewalk base heights are from `terrainland`. Readiness checks rerun overlap when the host changes.
- Matched-lens Cycles renders extract existing scenery geometry and base material colors from the real host GLB. Chromium is an offline WebGL test loading the final packed GLB with the baseline scenes, not a test of production deployment or post-processing. Cameras, lighting and background are matched for repeatability.

| Blender/Cycles before | Blender/Cycles after |
| --- | --- |
| ![Old town at the same camera without park meshes](../../renders/hwangridan-pocket-before.jpg) | ![Added tiled wall, granite and four circular features](../../renders/hwangridan-pocket-after.jpg) |

![Pavers from afar; wire, stones and timber seating intersections close up](../../renders/hwangridan-pocket-material-detail.jpg)

| Chromium before | Chromium after |
| --- | --- |
| ![Before in exact-composition WebGL](../../renders/hwangridan-pocket-chromium-before.jpg) | ![After loading packed meshes and textures](../../renders/hwangridan-pocket-chromium-after.jpg) |

## Regeneration

```sh
node scripts/extract-hwangridan-pocket-host.ts assets /tmp/hwangridan-pocket-host.json
blender -b -t 6 --python-exit-code 1 --python scripts/build-hwangridan-pocket.py -- \
  --plan data/hwangridan-pocket-plan.json --host /tmp/hwangridan-pocket-host.json \
  --materials assets/materials/hwangridan-pocket --out /tmp/hwangridan-pocket
npx --no-install gltfpack -i /tmp/hwangridan-pocket/hwangridan-pocket-raw.glb \
  -o assets/hwangridan-pocket-streetscape.glb -cc -vp 13 -vt 12 -vn 9 -kn -km
node --test tests/hwangridan-pocket.test.mjs
blender -b -t 6 models/hwangridan-pocket-streetscape.blend --python-exit-code 1 \
  --python scripts/render-hwangridan-pocket.py -- /tmp/hwangridan-pocket-host.json docs/renders
```

When rebuilding, verify the recorded hash and bake against the same terrain. If the local host changes, verify intersections and new ground heights before updating the plan’s input hash.
