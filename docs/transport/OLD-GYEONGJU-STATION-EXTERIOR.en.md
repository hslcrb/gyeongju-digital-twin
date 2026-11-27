# Gyeongju Cultural Center 1918 | The former station on Wonhwa-ro

[Source](OLD-GYEONGJU-STATION-EXTERIOR.ko.md) · English · [日本語](OLD-GYEONGJU-STATION-EXTERIOR.ja.md)

The former downtown Gyeongju Station at 266 Wonhwa-ro is shown as the present public cultural venue. The current KTX station in Geoncheon-eup is a separate asset and place. The [city record](https://www.gyeongju.go.kr/webzine/GJstory/vol150/html/sub1-1.html) says the station began service in 1918 and the building was preserved after closure in December 2021. The [city’s adaptive reuse record](https://www.gyeongju.go.kr/webzine/GJstory/vol158/html/post/2813.html) says it reopened as Gyeongju Cultural Center 1918 in December 2022. The number commemorates the start of railway service, not the year the surviving walls and roof were completed.

![Blender view of the station building to the east from the public square to its west](../renders/old-gyeongju-station-exterior.jpg)

## Distinguishing the preserved station from its new cultural use

- The [February 2026 city introduction and exterior photo](https://gyeongju.go.kr/tour/page.do?mnu_uid=4237) still show the red brick beyond the broad lawn, curved central tile roof, pale stone porch, glazing, and the sign ‘(구) 경주역’ (former Gyeongju Station). The sign appears as mesh lettering. Lower side roofs and the higher roadside roof have separate tiers. The historic station sign and the cultural venue’s current name coexist.
- The base footprint is from [OSM way 560878472](https://www.openstreetmap.org/way/560878472). Its snapshot tags record both the disused railway station and cultural use. The model footprint’s bounding box along its axes is 96.64 × 23.96 m. Roof pitches, division of annexes and windows, materials, and brick sizes are photographic approximations, not a measured restoration design.
- The [city’s lawn square record](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&pageNo=79&pageOrder=0&pagePrvNxt=1&parm_bod_uid=255856) and [Korea Tourism Organization listing, updated 2026-11-13](https://access.visitkorea.or.kr/ms/detail.do?cotId=3a76aca4-7645-4ed0-8977-9545c1cd01b7) verify the front square’s cultural use. We roughly traced only the green outline from public aerial imagery ([Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)). Former asphalt and past rail operations are not shown as current. Current exhibitions and interior facilities are not reproduced. Source photos and images were not embedded in GLB materials.

![Blender aerial view checking the relationship between OSM roof and front lawn](../renders/old-gyeongju-station-aerial.jpg)

## Ground contact and verification

Coordinates: `[129.21793182, 35.84440158]`; easting and northing in the existing model: `[625.605, 1378.212]` m. The front square and building base sample the downtown terrain mesh. Rendered ground height is not a survey value. `old-gyeongju-station-focus` anchors the outdoor place. Cycles rendered front and aerial views; Three.js decoded the actual compressed GLB to verify the geographic anchor, exterior features, volumetric bounds, and absence of image dependencies. Unintegrated downtown proxies and the live site were outside this check.

Public map coordinates and tags: © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright). Snapshot hashes and references are in `data/old-gyeongju-station-exterior.json`.

```sh
node scripts/unpack-world-glbs.mts out/world-editable
blender -b --python-exit-code 1 -P scripts/build-old-gyeongju-station-exterior.py -- \
  --repo . --source data/old-gyeongju-station-exterior.json --terrain out/world-editable/city-detail.glb \
  --out out --font /usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc
npx --no-install gltfpack -i out/old-gyeongju-station-exterior.glb -o assets/old-gyeongju-station-exterior.glb -c -kn -km -ke -vpf -vp 20
cp out/old-gyeongju-station-exterior-metrics.json data/
node --test tests/old-gyeongju-station-exterior.test.mts
blender -b out/old-gyeongju-station-exterior.blend -P scripts/render-old-gyeongju-station-exterior.py -- \
 --terrain out/world-editable/city-detail.glb --metrics data/old-gyeongju-station-exterior-metrics.json --out docs/renders
```

The downtown GLB contained a simplified building on the same station footprint from an older OSM snapshot. When the new exterior arrives, only old walls and roofs within that exact plot are excluded. Intersecting the snapshot’s building outlines with the world-space window confirmed that neighboring buildings do not overlap it. Downtown roads and ground remain, and the current KTX Gyeongju Station model is elsewhere.
