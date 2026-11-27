# Bomun Gyeongju Donggungwon exterior | Silla rooflines translated into glass

[Source](BOMUN-DONGGUNGWON-EXTERIOR.ko.md) · English · [日本語](BOMUN-DONGGUNGWON-EXTERIOR.ja.md)

This models the public exteriors of two greenhouses at the **modern Gyeongju Donggungwon attraction**, 74-14 Bomun-ro, Bukgun-dong, at the entrance to the Bomun Tourist Complex. The [city introduction](https://www.gyeongju.go.kr/epg/portal/page.do?menuId=520) explains that the site draws on the historic **Donggung Palace and Wolji Pond**, but is a different place. The ruins, separate Rawon attraction, Bird Park and animal facilities are not included.

![Two-tier glass roof and entrance arches from the main building frontage](../../renders/bomun-donggungwon-main.jpg)

## Different orientations and structures for the two halls

- **Main hall.** [Gyeongju's December 2025 photo](https://www.gyeongju.go.kr/open_content/english/page.do?mnu_uid=1371&parm_bod_uid=310361&step=258) confirms the WNW-facing two-tier roof, low stone podium, main glazing grid, canopy and several arches in front. Warm-colored ornaments at both roof ends, two stone lanterns and outer stepping stones are original meshes based on the photo. Unclear small details and sculpture positions were not all inferred.
- **Hall 2.** The [city's 2016 opening notice](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&pageNo=338&pageOrder=0&parm_bod_uid=101257) identifies the separate building. A [public frontage photo](https://commons.wikimedia.org/wiki/File:Gyeongju_Donggungwon_20191111_05.jpg) supports its lower, wider single-story exterior, lower entry canopy, glazed mullions and stone paving. The photo is from 2019, not a current survey. Sign names distinguish spaces now, not past cafés or events.
- **Siting.** Plinths follow [main hall OSM way 1005942369](https://www.openstreetmap.org/way/1005942369) and [Hall 2 OSM way 1005942367](https://www.openstreetmap.org/way/1005942367). Map-aligned model boxes measure 72.19 × 41.58 m and 37.96 × 32.00 m respectively. Front orientation was checked against [World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) and the forecourt in photos. Measurements are not glass fabrication dimensions or official floor area. Detail height, roof curvature, grid spacing and exterior plaza widths are estimates.

![Hall 2's low exterior toward the plaza](../../renders/bomun-donggungwon-second.jpg)

![Blender aerial comparison of the two exterior models and positions](../../renders/bomun-donggungwon-overview.jpg)

## 3D integration and limits

The main hall reference point is `[129.26426612, 35.85054925]`, project east and north `[4807.333, 2061.415]` m. Both buildings keep separate map IDs under `bomun-donggungwon-focus`. Ground contact comes from the citywide terrain mesh; the main frontage also follows approach grade so the plinth does not hover where the terrain rises. These are terrain-visualization coordinates, not surveyed elevations.

Glazing uses opaque material so the grid reads clearly. No original photo textures, interior plants or animals, circulation or operational information were added. Cycles renders cover both fronts and an aerial view. Decoding the GLB in Three.js verified coordinates, distinct IDs, building sizes and lack of texture dependencies. Production deployment and pages require separate review.

© OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright). See `data/bomun-donggungwon-exterior.json` for mapping extent, hashes and reference photos.

```sh
node scripts/unpack-world-glbs.mts out/world-editable
blender -b --python-exit-code 1 -P scripts/build-bomun-donggungwon-exterior.py -- \
  --repo . --source data/bomun-donggungwon-exterior.json --terrain out/world-editable/gyeongju.glb \
  --out out --font /usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc
npx --no-install gltfpack -i out/bomun-donggungwon-exterior.glb -o assets/bomun-donggungwon-exterior.glb -c -kn -km -ke -vpf -vp 20
cp out/bomun-donggungwon-exterior-metrics.json data/
node --test tests/bomun-donggungwon-exterior.test.mts
blender -b out/bomun-donggungwon-exterior.blend -P scripts/render-bomun-donggungwon-exterior.py -- \
  --metrics data/bomun-donggungwon-exterior-metrics.json --terrain out/world-editable/gyeongju.glb --out docs/renders
```
