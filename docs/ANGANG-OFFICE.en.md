# Angang-eup North Gyeongju Administrative Welfare Center: public exterior of the main building at 47 Bihwawon-ro

[Source](ANGANG-OFFICE.ko.md) · English · [日本語](ANGANG-OFFICE.ja.md)

Only the **main building of the North Gyeongju Administrative Welfare Center** at 47 Bihwawon-ro, Angang-eup, Gyeongju was modeled. It is distinct from the Angang Youth Culture House and Angang Culture Hall listings at 1476 Anhyeon-ro, and the North Gyeongju Sports and Culture Center on Guburangdurim-gil. Administrative interiors, basements, operations, auxiliary buildings, private property, lanes, parking, access routes, stairs, ramps, security devices and the city logo are excluded. Central glazing and windows form a closed, opaque shell.

## Sources and georeferencing

- Verified 47 Bihwawon-ro and the current main building from [Gyeongju City's official Angang-eup address and location](https://www.gyeongju.go.kr/village/angang/page.do?mnu_uid=372). The location page marker (35.9902260, 129.2270880) is used only to confirm the campus.
- Checked the [actual 2023 front view](https://www.gyeongju.go.kr/upload/board/board_1341/bod_261743/69A8D7E85BED472887BC4A00066F5834.jpg) in [Gyeongju City's public main-building photo post](https://gyeongju.go.kr/village/angang/page.do?mnu_uid=379&pageNo=26&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=261743&parm_mnu_uid=1341&srchBgpUid=1014&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&step=258). We separated the visibly recessed front, irregular vertical blue windows with slim white frames, deeply recessed subdivided glass in the middle, broad dark eaves following the stonework, and two canopy columns. Display-board messages, the Gyeongju slogan and printed material were not copied; the black exterior canopy bears only generic mesh lettering for the facility name.
- [OSM way 1354179559(v2)](https://www.openstreetmap.org/way/1354179559) has the same road address and main-building name and provides the ten closed footprint vertices. The [north z18 aerial tile](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/102948/225172) and [south z18 aerial tile](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/102949/225172) helped verify the roof and curved plaza-facing elevation. The roof outline uses the exact ten OSM coordinates. The curved wall transition is approximated within that outline as a smooth recess matching the photograph. Window widths, shell details beyond the photographed view, approximately 14.2m height and the 1.13m glazing setback are model proportions, not survey measurements.
- Decoded the Copernicus DSM from the matching deployed assets/gyeongju.glb Git blob 936fec0a7e2bb40502693912f4f647e30812f7dd with actual Three/Meshopt and interpolated its triangles. Building center 24.728, perimeter ground 24.268–24.991 and structural top reference 25.200 are viewer-display meters. Only the plinth under the exterior walls was adjusted to meet the ground. There is no separate greenery, plaza, major ground replacement or clipping.
- Against actual comparison meshes, the model is at least 2,387.90m from Gwangajeong, 6,203.45m from Oksanseowon and 14,338.22m from Hwangseong Park. Triangle overlap and potential city-source masks were both zero. This is a local urban-layer review; unlike with the regional DSM, it makes no claim that the whole deployed urban GLB matches byte for byte. Surrounding buildings, roads, land and forest remain unchanged.

## Editing and verification

- models/angang-office.blend: edit the genuinely curved exterior wall, stone panels, opaque windows, recessed central glazing, simple sign and 18 main-building envelope meshes. Cameras, preview DSM and daylight are in separate collections and excluded from the GLB.
- assets/angang-office.glb: world-space Meshopt, 203,060B, 28,532 triangles, 14 materials and draw calls 35 → 14. No photos, cameras, external URIs or standalone terrain. Two actual Cycles stills and a Chromium capture are at docs/renders/angang-office-{facade,glazing,browser}.jpg. Node checks buffer data for the ten original roof vertices, plinth grounding, the central window's 1.13m setback and opaque surface, and actual window height.

```sh
python scripts/derive-angang-office.py /path/osm.xml /path/official-site.html data/angang-office.json
node scripts/inspect-angang-context.ts assets data/angang-context.json
blender -b -t 8 --python-exit-code 1 --python scripts/build-angang-office.py -- out/angang --render
python scripts/prepare-angang-place.py out/angang/grade.json src/angang-office-place.json
node_modules/.bin/gltfpack -i out/angang/angang-office.glb -o assets/angang-office.glb -cc -vp 16 -vn 10 -km
node --test tests/angang-office.test.mts
npm run build
CHROMIUM=/path/to/chromium SHOT_DIR=docs/renders node tests/browser-angang-office.ts
```
