# Development: Bomun Lake Floating Stage and adjacent circular plaza

[Source](BOMUN-STAGE-EXTERIOR.ko.md) · English · [日本語](BOMUN-STAGE-EXTERIOR.ja.md)

This is the lakeside venue exterior at 485-1 Sinpyeong-dong, Gyeongju. No interior, performance or audience is simulated. Two points of interest, the waterfront venue and the paved circular plaza directly behind it, share one GLB.

## Evidence and scope

- The [city lakeside trail guide](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=205&mnu_uid=4715), [Gyeongsangbuk-do Culture and Tourism Corporation guide](https://www.gtc.co.kr/page/10105/10024.tc) and [official lakeside map](https://www.gyeongju.go.kr/design/tour2019/file/dullegil/dullegil_leaflet.pdf) corroborate the name, address and geography. The similarly named **Bomun Lakeside Plaza is a separate place** and was not included.
- [OSM venue node 4166641691](https://www.openstreetmap.org/node/4166641691) is about 66 m east of the venue center in aerial imagery. We did not treat the visitor pin as the building center. We read the actual platform in [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) level 18 against the shoreline, [Bomun Lake water way 28419792](https://www.openstreetmap.org/way/28419792), [lakeside path 441854114](https://www.openstreetmap.org/way/441854114) and [approach path 1556789223](https://www.openstreetmap.org/way/1556789223). The visible footprints are about 3,838 m² for the platform and 2,096 m² for the paved plaza. © OpenStreetMap contributors, ODbL 1.0. Neither photos nor tiles are stored in the models or releases.
- The [oblique on-site photograph](https://www.imaeil.com/photos/2020/10/27/2020102713315822819_l.jpg) and [city guide to the colored seats](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4864) informed separate meshes for segmented white roof fabric, tension lines and ribs, light stage reaching toward the water, neighboring round overlook, low tiered viewing steps with colored seats and the west white spire. Only visible fixed exterior elements are represented. Plan shape comes from aerial imagery; height, rails, seat counts and color blocks are approximate. This is not surveyed access control, construction, lighting or safety circulation data.
- The [city’s 2026 permanent media wall report](https://gyeongju.go.kr/mayor/page.do?mnu_uid=1393&parm_bod_uid=339309&parm_mnu_uid=1334&step=258) confirms an installation nearby. The photograph could not locate it precisely in the orthophoto, and playback is out of scope. APEC temporary stages, sound and projection were also excluded.

## Joining lake and terrain

The world center is X 5,698.786 m and northing 2,062.262 m. The existing lake displays at Y 195.4956 m (not measured water level), with the platform below the stairs at about 197.18 m. **Neither existing DSM nor lake was cut or altered.** Blender verification used them as unreleased context; only structure and paving were exported.

The GLB contains 12 meshes (31 material primitives), 76,637 triangles, no external textures, and is 633,740 B. We checked three view-ray/water-retention tests, TypeScript and Vite builds and actual Chromium WebGL at 900 px desktop and 390 px mobile. The browser used the same regional models and omitted only unrelated QA layers. This was local verification, not device performance or deployment.

## Reproduction

```sh
node scripts/extract-bomun-stage-terrain.ts /path/to/gyeongju.glb raw/base.json
PYTHONPATH=/path/to/shapely python scripts/extract-bomun-stage.py /path/to/site.osm raw/base.json data/bomun-stage-exterior.odbl.json
BLENDER_VENDOR=/path/to/blender-compatible-shapely blender -b -t 14 --python-exit-code 1 --python scripts/build-bomun-stage-exterior.py -- data/bomun-stage-exterior.odbl.json raw/base.json models --render
node_modules/.bin/gltfpack -i models/bomun-stage-exterior.raw.glb -o assets/bomun-stage-exterior.glb -kn -ke -cc
node --test tests/bomun-stage-exterior.test.mjs
```

The original aerial imagery in scripts/reference-bomun-stage-ortho.py is a local outline reference.

[Editable original of the Bomun Floating Stage scene](../../../models/gyeongju-night-facilities-06.blend)

![Cycles overview retaining the Bomun Lake surface](../../renders/bomun-stage-lake.jpg)
![Actual Cycles render of the seats and canopy exterior](../../renders/bomun-stage-seats.jpg)
