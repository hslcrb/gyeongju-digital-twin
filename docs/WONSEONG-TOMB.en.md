# Oedong’s Tomb of King Wonseong (Gwaereung): surviving mound and exterior stonework

[Source](WONSEONG-TOMB.ko.md) · English · [日本語](WONSEONG-TOMB.ja.md)

This 3D mesh covers the present exterior of the mound at the Historic Site **Tomb of King Wonseong, Gyeongju (Gwaereung)**. The tombs of Kim Yusin and King Taejong Muyeol are different sites. It includes only the mound, adjacent ring of retaining and capstones, narrow fan-shaped slab band, circular railing, and rectangular stone sculpture just southeast of the mound. There is no interior, underground space, excavation, legendary pond, new approach, or walking path. Separate lions, human figures, and stone pillars roughly 80 m from the center are excluded.

## Sources and location checks

- We compared the [Korea Heritage Service listing](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1333700260000&pageNo=1_1_1_1), [city interpretation](https://www.gyeongju.go.kr/tour/page.do?chaNo=3244&cmd=2&mnu_uid=4798), and official [aerial](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1333700260000&type=O&sn=1), [front](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1333700260000&type=O&sn=2), [near rectangular stone sculpture](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1333700260000&type=O&sn=3), [railing](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1333700260000&type=O&sn=4), and [retaining-stone relief detail](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1333700260000&type=O&sn=5) photos. No source photos, aerial imagery, or pattern images are included.
- The [Encyclopedia of Korean Culture](https://encykorea.aks.ac.kr/Article/E0002826) supplied a 23 m diameter, 6 m height, about 95 cm retaining stones, relief uprights depicting the twelve zodiac figures between facing blocks, a slab band about 1.1 m wide, and 25 surviving posts with two tiers of restored rails. Official photos show low reliefs in martial dress. The public horse figure is a separate shallow carving on the south face; the other eleven bodies and hats only mark the presence and location of reliefs. Animal heads, poses, and wear are not exact replicas.
- The [OSM Gwaereung node](https://www.openstreetmap.org/node/5923867886) and [Wonseong pin](https://www.openstreetmap.org/node/5923867786) were used for names only; they are about 54.82 m and 27.68 m south of the mound center. We matched visible arcs in [north-up Esri z18 imagery](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103156/225240) and the [adjacent northern tile](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103155/225240) to official aerials. Tile (39.5, 22.1) yielded center 35.75978985°N, 129.32028025°E. The small rectangular sculpture at tile (46.2, 52.5) is about 3.24 m east and 14.71 m south. This is not surveying, and woodland partly obscures the north.
- We decoded Copernicus DSM from the same deployment assets/gyeongju.glb Git blob 936fec0a7e2bb40502693912f4f647e30812f7dd. Center 237.755, railing contacts 235.804–239.794, and front sculpture center 235.402 are display heights, not real elevations. We fitted the stone base, rails, and slabs to local triangles across about 4 m of DSM height variation. The real horizon or individual stone heights are not asserted. The summit is center DSM +6 m; only its gently curving edge tapers to the stone base. No DSM cut or large outer plane was added.
- No projected triangle overlap with existing models: conservative distances including a 4 m buffer are about 15.04 km to Kim Yusin’s tomb, 13.90 km to King Muyeol’s, 12.14 km to Oreung, and 3.39 km to Bulguksa. No city-building mask candidate. The city model was the local file at the time; deployment parity was checked for regional DSM only. Original ground, paths, and forest sources remain untouched. When the reconstruction loads, it corrects trees growing on the mound by excluding only nine existing ESA-based virtual understory crowns inside its 13 m radius. The 43 outer roots within 37 m and all farther forest remain. The exception is not applied if the mesh fails to load.

## Editing and verification

- models/wonseong-tomb.blend: 11 editable meshes and Cycles comparison cameras. The source DSM preview is in a separate collection absent from the mound GLB. Rounded mound geometry uses vertex grass tones rather than a flat color. Stone joints, reliefs, two rails, and front sculpture are real meshes.
- assets/wonseong-tomb.glb: 156,680B world-space Meshopt, 26,292 triangles, 8 materials, draw calls 24 → 8. No images, cameras, external URIs, or standalone terrain. Meshes stay within 17 m of the mound center.
- docs/renders/wonseong-tomb-{mound,stonework,browser}.jpg: actual Cycles overview and retaining-stone close-up, plus Chromium loading, one request, and layer status with ?place=wonseong-tomb. Node checked OSM offsets, aerial inverse projection, both rail heights and 25 actual end stones, mound height and vertex colors, and sculpture ground contact.

```sh
python scripts/derive-wonseong-tomb.py /path/to/osm-bbox.xml data/wonseong-tomb.json
node scripts/inspect-wonseong-context.ts assets data/wonseong-context.json
blender -b -t 8 --python-exit-code 1 --python scripts/build-wonseong-tomb.py -- out/wonseong --render
python scripts/prepare-wonseong-place.py out/wonseong/grade.json src/wonseong-tomb-place.json
node_modules/.bin/gltfpack -i out/wonseong/wonseong-tomb.glb -o assets/wonseong-tomb.glb -cc -vp 16 -vn 10 -km
node --test tests/wonseong-{tomb,forest}.test.mjs
npm run build
CHROMIUM=/path/to/chromium GYEONGJU_NIGHT_WONSEONG_AND_CHEOKSA_ONLY=1 node tests/browser-smoke.ts
```
