# Public exterior of the west five-story stone pagoda at Gyeongju Janghang-ri Temple Site

[Source](JANGHANG-WEST-PAGODA.ko.md) · English · [日本語](JANGHANG-WEST-PAGODA.ja.md)

One surviving west pagoda, a National Treasure at **1083 Janghang-ri**, Munmudaewang-myeon, is modeled. It is not the Nawon-ri pagoda, Gameunsa Twin Pagodas, Bulguksa or Seokguram. The east pagoda remains, main hall, pedestal, temple reconstruction or underground spaces, collections, stairs and footpaths, facilities and forests were neither depicted nor inferred.

## Evidence and limits

- Official designations from the [Korea Heritage Service portal](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?VdkVgwKey=11%2C02360000%2C37&pageNo=1_1_1_1) and [Korea Heritage Digital Service](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1113702360000&ctptUid=13898859666601200077) were checked alongside [public government record photos](https://digital.khs.go.kr/buis/buisDetail.do?bizUid=13898748261807900015&ctptNo=1113702360000&ctptUid=13898859666601200077&nation=&stakeholdersSes=) from south, southeast, west and north. No source photos, original 3D scans or unauthorized image textures are included.
- The [Academy of Korean Studies description](https://encykorea.aks.ac.kr/Article/E0041017) informs the double base, tall first story and four decreasing upper stories, five stepped undersides of roof stones, upturned corners and surviving upper finial base. The four first-story door reliefs and eight flanking exterior reliefs are photo approximations showing placement and low relief only. Individual carvings are not asserted; the lost upper finial was not reconstructed. No underground or interior structure is modeled.
- The [published present height of 9.1 m](https://journal.kci.go.kr/munmul/archive/articlePdf?artiId=ART001864051) sets the aboveground scale. The Digital Service size field gives length `5500` and height `10000`; the visible fields alone do not establish measurement extent or units. The roughly 5.50 m base width, component dimensions and weather-related color are interpreted from those references and photos, not site measurements.
- [OSM N10689844429](https://www.openstreetmap.org/node/10689844429) only identifies the site. It is about **27.65 m southeast** of the west pagoda base in public [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18. The bright southwestern base in the grassy opening was read in north-up imagery; a separate northeastern remain was excluded. The map point was not used verbatim. Public imagery gives an approximate base center of 35.7749093° N, 129.3730039° E; bright stone edges and shadow overlap leave room for several meters of error and uncertain orientation. These are not validated cadastral or excavation coordinates.
- The Copernicus DSM render triangles come from the same regional deployment `gyeongju.glb`, Git blob `936fec0a7e2bb40502693912f4f647e30812f7dd`. Center scene elevation is about 397.24317 m. Even under the 5.5 m base, the 250 m-scale world terrain varies by about 1.95 m, so only a contact surface right below the base covers the gap on the low side. Its exposed height follows virtual terrain; it is not an archaeological retaining wall from the photos. Other terrain, water, roads, woods and collisions did not change. Footprint projection intersections against local comparison GLBs and OSM proxy candidates: zero.

## Build and validation

Meter-based editable Blender source separates each story's roof and body, double base, first-story low reliefs on four faces and surviving finial base. The Meshopt web GLB groups meshes by material while retaining the silhouette and ships no images. Granite base colors are defined on the web; Cycles procedural materials, preview terrain and lighting are excluded. Selection and proximity loading use the existing world streamer.

```sh
python scripts/derive-janghang-west-pagoda.py janghang.osm data/janghang-west-pagoda.json
node scripts/inspect-janghang-west-context.ts assets data/janghang-west-context.json
python scripts/prepare-janghang-west-place.py src/janghang-west-pagoda-place.json
blender -b -t 8 --python-exit-code 1 --python scripts/build-janghang-west-pagoda.py -- build-janghang --render
gltfpack -i build-janghang/janghang-west-pagoda.glb -o assets/janghang-west-pagoda.glb -cc -vp 16 -vn 10 -km
node --test tests/janghang-west-pagoda.test.mjs
npm run build
CHROMIUM=chromium SHOT_DIR=build-janghang node tests/browser-janghang-west-pagoda.ts
```

Checks covered georeferencing, base contact, height, five-story silhouette, four exterior relief faces, a final Blender re-run with Cycles overview and first-story images, and a real Chromium visit to `?place=janghang-west-pagoda`. This is not a separate production deployment record.

Final web asset: 401,392 bytes, 35,896 triangles and 79→9 material-based draws. Reopening Blender confirmed 25 editable meshes including one local preview terrain and five story collections.

[Batch 16 editable Blender source](../../../models/gyeongju-night-facilities-16.blend) · [Chromium capture with the west pagoda selected](../../renders/janghang-west-pagoda-browser.jpg).
