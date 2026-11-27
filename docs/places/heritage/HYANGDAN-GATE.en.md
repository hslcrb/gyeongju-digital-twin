# Hyangdan, Yangdong, Gyeongju: the raised bay of the outer gate

[Source](HYANGDAN-GATE.ko.md) · English · [日本語](HYANGDAN-GATE.ja.md)

At **Hyangdan**, a designated Treasure in Yangdong Village, we modeled **one bay of the current outer gate building as seen from the east**. This is not the older inner gate attached to the main house or Yangdong’s Gwangajeong. Interiors, yards, other buildings and annexes, use and occupancy, separate walls and stairs, access routes or devices, and inward-facing detail are excluded. The timber front is a closed opaque mesh.

## Public evidence, scope and placement

- The [Korea Heritage Portal listing](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?VdkVgwKey=12%2C04120000%2C37&pageNo=1_1_1_1) confirms the official name and designation. The [Digital Heritage front photograph](https://digital.khs.go.kr/record/imageViewObjectStorageFile.do?ichDataUid=13921658968036306359&type=T) and [east-side photo from the 1999 precision survey](https://digital.khs.go.kr/record/imageViewObjectStorageFile.do?ichDataUid=13984451452613786500&type=T) establish the visible wood color, raised bay height, external rafters and base. The [west-side record](https://digital.khs.go.kr/record/imageViewObjectStorageFile.do?ichDataUid=13984451453908786854&type=T) was used only to check which side has the raised tiles. Original photographs, aerial tiles, and interior plans are not in the package.
- The [Encyclopedia of Korean Culture](https://encykorea.aks.ac.kr/Article/E0062889) says the outer gate was built in 1995 with three east-facing bays. [Korea Journal 57(3), 2017, Table 6](https://www.accesson.kr/kj/assets/pdf/8431/journal-57-3-112.pdf) distinguishes the current outer gates of the two sites from their old gates. Only the **raised southern bay**, which matches heritage records and imagery, is included; both neighboring bays are omitted.
- The [OSM Hyangdan relation](https://www.openstreetmap.org/relation/10954658) identified the site. The south end of [way 787561507](https://www.openstreetmap.org/way/787561507) aligns with the roof trace at the south end in [north-up Esri z18 imagery](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/102940/225191). Tile input (40.3, 73.7) converts to 35.99990971°N, 129.25299329°E. Precision of notation is not survey accuracy. Scope is one bay; unclear eave pixels mean width, height and direction (88.2°) are approximated using photo proportions as well. The distributed file does not store the entire OSM polygon or existing roof outline.
- Decoded triangles from the deployed Copernicus DSM (assets/gyeongju.glb, Git blob 936fec0a7e2bb40502693912f4f647e30812f7dd) gave 54.140–55.334 visual m around the four pier corners. The stone underside follows those heights only within the approximately 2.76×2.54 m plinth. Its four starts sink 55 mm into the DSM, and the top reference is 55.459 visual m. These are not surveyed elevations or drainage/terrain alterations.
- At least 44.62 m separation from existing **Gwangajeong** mesh including scope and 4 m buffer. Zero projected triangle intersections with Yangdong, Oksanseowon, loaded regional roads and local city files; zero city source candidates. Existing village, roads and woods are neither masked nor deleted. Apart from the deployed regional source terrain, city comparison is limited to the local mirror.

## Geometry and checks

Pale granite column pads, the stone plinth seam, aged timber posts, rails and plank gate, exposed rafter ends, curved tiled surfaces and individual rounded tile tips, and shallow timber gables are actual Blender meshes. The GLB check found ridge tile ends about 4.257 m above the top reference, a photo-proportion estimate. There is no gap showing space behind the gate or suggesting passage. Temporary paper and uncertain patterns from the public photos were omitted.

- models/hyangdan-gate.blend: 13 editable exterior meshes and a separate Cycles studio. Preview terrain, lighting and camera are excluded from GLB.
- assets/hyangdan-gate.glb: 151,932 B, world-space Meshopt, 11,598 triangles, 16 materials, 35 → 16 draw calls. No photos, cameras, terrain or external references.
- docs/renders/hyangdan-gate-{front,tiles,browser}.jpg: two outward-facing real Cycles renders and a desktop WebGL view from the public front.
- ?place=yangdong-hyangdan-gate: one model request, correct layer and actual Chromium runtime confirmed. Node checks back-projection, four-corner contact with the original DSM, samples on both tile sides and opaque hits along three front rays.

```sh
python scripts/derive-hyangdan-gate.py /path/to/osm-bbox.xml data/hyangdan-gate.json
node scripts/inspect-hyangdan-context.ts assets data/hyangdan-context.json
blender -b -t 10 --python-exit-code 1 --python scripts/build-hyangdan-gate.py -- out/hyangdan --render
python scripts/prepare-hyangdan-place.py out/hyangdan/grade.json src/hyangdan-gate-place.json
node_modules/.bin/gltfpack -i out/hyangdan/hyangdan-gate.glb -o assets/hyangdan-gate.glb -cc -vp 16 -vn 10 -km
node --test tests/hyangdan-gate.test.mjs
npm run build
CHROMIUM=/path/to/chromium SHOT_DIR=docs/renders node tests/browser-hyangdan-gate.ts
```

[Hyangdan in the Round 19 editable Blender source](../../../models/gyeongju-night-facilities-19.blend) · [Actual Chromium](../../renders/hyangdan-gate-browser.jpg).
