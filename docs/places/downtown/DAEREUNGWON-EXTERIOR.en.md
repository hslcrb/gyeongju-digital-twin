# Daereungwon exterior: mounds and walking paths on the same map

The earlier Daereungwon scene was a conceptual marker with five arbitrary mounds around a single point. The new scene places the mapped mounds and outdoor paths within [OSM boundary way 42435919](https://www.openstreetmap.org/way/42435919) in the same coordinates as the city. [Gyeongju’s historic-sites guide](https://gyeongju.go.kr/tour/page.do?mnu_uid=4729) describes 23 tombs in the complex. This layer includes only features whose geometry could be identified on a map; it is not a surveyed model of all 23.

![Blender render of burial mounds and walking paths within the mapped Daereungwon boundary](../../renders/daereungwon-exterior.jpg)

## Distinct profiles where records exist, not copies of a hemisphere

| Feature | Evidence and values used in the model |
| --- | --- |
| Cheonmachong | Position from [OSM way 382249601](https://www.openstreetmap.org/way/382249601) and a mound diameter of 47 m and height of 12.7 m from the [National Research Institute of Cultural Heritage account](https://portal.nrich.go.kr/kor/archeologyUsrView.do?idx=11258). The documented 47 m takes precedence over the OSM outline. The smooth slope rising from the foot of the mound is an estimate. The exhibition interior, passage and entrance section are not modeled in this layer. |
| Hwangnamdaechong | The ground outline of [OSM way 382249596](https://www.openstreetmap.org/way/382249596) was sampled at 1 m intervals. The two summits use the documented southern and northern mound heights of 22.24 m and 22.93 m in the [institute’s account of Hwangnamdaechong](https://portal.nrich.go.kr/kor/archeologyUsrView.do?idx=5506&menuIdx=567). The recorded overall 120 × 80 m and the model’s roughly 97 × 97 m OSM bounding box measure different boundaries. We use the OSM outline to align the mound with its surrounding paths, not to claim reproduction of the archaeological measurements. The connecting ridge and slope curves are approximate. |
| Tomb of King Michu, Geomchong, and other mounds | The remaining mounds among the 16 modeled features follow individual OSM ground outlines, including [the Tomb of King Michu, way 382249593](https://www.openstreetmap.org/way/382249593) and [Geomchong, way 382249575](https://www.openstreetmap.org/way/382249575). Unnamed mounds retain no invented place names. Where elevations were unavailable, mound heights were estimated within ranges based on footprint area. |

We cross-checked the outlines against [Gyeongju’s tourist map](https://gyeongju.go.kr/design/tour2019/file/tourMap/01/tourMap1_front.pdf) and [public aerial imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer). No original maps or photographs were copied into the textures.

![Blender render showing the exterior profile linking the twin summits of Hwangnamdaechong](../../renders/daereungwon-mounds.jpg)

## Walking paths and the pond

Instead of drawing approximate lines to match a tomb’s diameter or length, we clipped OSM walking ways to the park boundary and omitted sections that crossed mounds. The 17 outdoor segments have a combined centerline length of about 2.53 km. This is neither a deduplicated visitor route nor a measured walking distance. We did not fill gaps with invented links or infer interiors, stairs, or live access restrictions. Segments tagged `paving_stones` use stone colors, and unverified surfaces use neutral colors. Individual widths, materials, and passability are not field observations or operating information. [Pond way 1301227262](https://www.openstreetmap.org/way/1301227262) receives only a display surface fitted to the terrain mesh. Water depth and water-surface elevation are not modeled.

## Verification and reproduction

We rendered the layout against the city’s 3D terrain in Blender. We decoded the compressed GLB in Three.js and checked its geographic anchor, the 47 m width of Cheonmachong, counts of distinct mound and path meshes, and independence from textures. The web viewer hides only the conceptual Daereungwon mound node after a successful load. This detail asset can also be merged into the complete Blender source.

OSM coordinates and tags © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright). The snapshot bounding box, source hash, site way IDs and reference elevations are recorded in `data/daereungwon-exterior.json`.

```sh
node scripts/unpack-world-glbs.mts out/world-editable
blender -b --python-exit-code 1 -P scripts/build-daereungwon-exterior.py -- \
  --repo . --source data/daereungwon-exterior.json --terrain out/world-editable/city-detail.glb --out out
npx --no-install gltfpack -i out/daereungwon-exterior.glb -o assets/daereungwon-exterior.glb -c -kn -km -ke -vpf -vp 20
cp out/daereungwon-exterior-metrics.json data/
node --test tests/daereungwon-exterior.test.mts
blender -b out/daereungwon-exterior.blend -P scripts/render-daereungwon-exterior.py -- \
  --city out/world-editable/city-detail.glb --out docs/renders
```
