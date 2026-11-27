# Development: Eastern Historic Sites flower gardens and public paths

[Source](EAST-HISTORIC-GARDEN.ko.md) · English · [日本語](EAST-HISTORIC-GARDEN.ja.md)

The curved wildflower garden east of Cheomseongdae and spring flowers along the path toward Wolseong’s moat have separate views without leaving the flower district. **This seasonal example is based on public photos from May to early summer, not current flowering or a planting record.** Wolseong waterways and excavations, Cheomseongdae, Gyerim and Daereungwon were not changed.

![North garden Cycles render](../../renders/east-historic-garden-north.jpg)

[Moat-side Cycles](../../renders/east-historic-garden-south.jpg) · [Close-up of modeled petals](../../renders/east-historic-garden-petals.jpg) · [Batch 7 editable Blender](../../../models/gyeongju-night-facilities-07.blend)

## Geographic and seasonal sources

- The [city’s Eastern Historic Sites map](https://gyeongju.go.kr/design/tour2019/file/tourMap/01/tourMap3_front.pdf) and [city travel article](https://www.gyeongju.go.kr/hwangridan/article/view.nm?article_id=601&bbsId=6) distinguish the wildflower garden east of Cheomseongdae from the Wolseong moat trail. Public photos show earth paths beside beds and low stone edges. Only the publicly described flowers and landscape were made.
- The [city spring flower guide](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4711) confirms May 2023–24 poppies and California poppies. Actual replanting, cultivar and density may differ; red and orange bands toward Wolseong illustrate spring. Small pink and white northern flowers reproduce visible texture, not a confirmed species. The western Surfinia tunnel, hydrangea and rose beds, separate events and Donggung and Wolji lotus beds are excluded.
- [OSM garden 42437451](https://www.openstreetmap.org/way/42437451), south sections [382133887](https://www.openstreetmap.org/way/382133887) and [382133888](https://www.openstreetmap.org/way/382133888), garden [footway 372158939](https://www.openstreetmap.org/way/372158939), [Wolseong direction 372398306](https://www.openstreetmap.org/way/372398306) and others yield 31 way pieces with about 1.44 km of centerline. Old crop tags were not treated as current planting. We approximated beds visible in [Esri imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) level 18 and subtracted paths and clearances, leaving 30 irregular polygon pieces with about 7,118 m². © OpenStreetMap contributors, ODbL 1.0. No photo or orthophoto pixels are distributed.

## Blender and web implementation

We raycast against the same city GLB terrain triangles for bed surfaces and paths. The planting is about 54.7 m from Cheomseongdae’s outline, 75.0 m from the Gyerim boundary, and 309.6 m from the Daereungwon park model. No existing structures, meshes, water or DSM were removed or clipped. Low natural edging approximates the public photos.

Eight source models use triangle geometry for stems, folded leaves, base foliage, bent petals and centers. All 10,557 plants vary by type, shape, orientation and nonperiodic scale, not camera-facing texture cards or spherical crowns. Eight simpler distant variants were separately authored in Blender. Native Blender supports editing instances and shared meshes. The web GLB uses GPU instancing for 10,554 plants in 81 spatial groups of 45 m, plus three separate objects. The roughly 1.436 million triangles if all plants were visible are not the per-frame count. Three.js frustum culling and per-batch 56–89 m thresholds with approximately 5 m of transition margin are applied. Distant groups switch to 6–14-triangle silhouettes using exactly the same matrices. Beyond 650 m the terrain and paths retain the same boundary and color instead. Approaching does not relocate plants or replace all groups at once. Meshopt retains groups; source and decoded buffer bytes were compared. Size 1,052,204 B without textures.

Automatic checks covered all instance coordinates within beds, 81 group widths, materials and every vertex, heritage clearances and the season disclaimer. All three passed. Local Chromium software WebGL checked normal and 390 px mobile plus the moat shortcut. North activated ten detail and 71 silhouette groups; south seven and 74. Zooming out from north yielded zero and 81; citywide return gave zero of both. We loaded actual regional terrain, city GLB, Cheomseongdae and garden and excluded unrelated remote details for testing. This is not deployment, device FPS or phenology evidence.

[Real WebGL, north close](../../renders/east-historic-garden-browser-desktop.jpg) · [Same garden from far](../../renders/east-historic-garden-browser-far.jpg) · [390 px](../../renders/east-historic-garden-browser-mobile.jpg) · [Toward the moat](../../renders/east-historic-garden-browser-moat.jpg)

## Reproduction

```sh
node scripts/extract-east-historic-terrain.ts /path/to/city-detail.glb raw/city-terrain-part.json
PYTHONPATH=/path/to/shapely python scripts/extract-east-historic-garden.py /path/to/site.osm data/gyerim-woodland.odbl.json data/daereungwon-exterior.json data/east-historic-garden.odbl.json
BLENDER_VENDOR=/path/to/blender-compatible-shapely blender -b -t 14 --python-exit-code 1 --python scripts/build-east-historic-garden.py -- data/east-historic-garden.odbl.json raw/city-terrain-part.json models --render
node scripts/pack-east-historic-keep-instances.mts models/east-historic-garden.raw.glb assets/east-historic-garden.glb
node --test tests/east-historic-garden.test.mjs
```

Tiles used by scripts/reference-ortho.py are only temporary comparison files.
