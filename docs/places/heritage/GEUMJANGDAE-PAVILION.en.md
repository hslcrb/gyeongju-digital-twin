# Gyeongju Geumjangdae: exterior of the pavilion restored in 2012

[Source](GEUMJANGDAE-PAVILION.ko.md) · English · [日本語](GEUMJANGDAE-PAVILION.ja.md)

The existing pavilion at San 38-9, Seokjang-dong, Gyeongju is a separate asset based on its public exterior. We modeled the **five front bays, red columns supporting the open bays, dark gray hipped-and-gabled tiles with upturned corners, blue-green lattice railings, the 金藏臺 sign and the retaining wall immediately below** as separate geometry. We made only the visible exterior and a fixed view facing the Hyeongsan River, without adding a walking route or waterfront facility.

![Restored Geumjangdae exterior asset rendered in Blender Cycles](../../renders/geumjangdae-pavilion-exterior.jpg)

## Evidence and approximations

- The [city's 2012 restoration completion notice](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1336&parm_bod_uid=89968&step=258), [Gyeongju Cultural Tourism's Geumjangdae entry](https://search.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=187&mnu_uid=4715) and [city viewpoints guide](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4865) describe today's restored pavilion. We used the 18 × 10 m approximate podium reference, not the old site or every conjectural building in the report.
- The [Korea Tourism Organization front view](https://tong.visitkorea.or.kr/cms/resource/28/2757028_image2_1.jpg), [public 2024 oblique exterior](https://ojsfile.ohmynews.com/STD_IMG_FILE/2024/0422/IE003291555_STD.jpg) and [city viewpoint photo](https://www.gyeongju.go.kr/design/tour2019/img/sub/course/view29.jpg) were compared for the 金藏臺 sign, railings, columns and eaves. Reference photos, map tiles and font binaries were not embedded. Present-day tile dimensions, dancheong and side proportions are visual estimates.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. The [archaeological area 1196816764](https://www.openstreetmap.org/way/1196816764) and [historic marker 11104980876](https://www.openstreetmap.org/node/11104980876) are not the modern roof outline and were not used for placement. The city's tourism pin is a reference only. The roof center was estimated at [35.86074385,129.20101047] with an approximately 53.41° long axis from [Esri World Imagery level 19](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer). The 21.25 × 14.8 m roof outline is a design estimate for the viewer.
- The fixed viewpoint uses only the direction of the [Hyeongsan River OSM water feature 353253952](https://www.openstreetmap.org/way/353253952). The existing Seocheon left-bank detail is south of Heungmu Park and does not model water immediately below Geumjangdae. Water near the confluence, levels, Namcheon, public transport, passenger facilities, routes and lighting operation were not added. The reference render shows terrain in the river’s direction but no separate near water.

## Implementation and verification

- A world unit equals 1 km; x east, y vertical, −z north. Anchor [−.9015678825,.0732588426,−3.1943615813]. The podium base was placed by a raycast into the actual regional DSM in gyeongju.glb. We did not survey the step; the podium exposed by the project's DSM slope in the render need not match field height.
- The world-editable Blender source and GLB contain only the pavilion exterior. They neither change nor cut regional DSM, the Hyeongsan River, Seocheon, roads, paths or water. The fixed river and exterior views are in the place JSON; there is no separate courtyard or waterfront path.
- To reproduce, `scripts/derive-geumjangdae-pavilion.py` places the anchor using public aerial and OSM evidence, `scripts/sample-geumjangdae-pavilion.ts` extracts actual existing terrain contact, and Blender's `scripts/build-geumjangdae-pavilion.py` produces the editable scene and two Cycles frames. The web GLB uses gltfpack -cc -kn -ke -vpf -vn 12. `scripts/verify-geumjangdae-pavilion.blender.py` and `tests/geumjangdae-pavilion.test.mts` check the open columns, roof, anchor and podium fit on reopening Blender and reloading Meshopt.

![Fixed river-facing view between the pavilion columns in Cycles](../../renders/geumjangdae-pavilion-vista.jpg)

[Round 13 editable Blender source with the pavilion and fixed camera](../../../models/gyeongju-night-facilities-13.blend). The viewer's place metadata doubles displayed regional heights; the Blender camera separately stores the already-displayed height. We verified the visible columns and railing in the real browser and tested initial eye height and target for both cameras.

![Fixed viewpoint checked in 1280px Chromium WebGL](../../renders/geumjangdae-vista-browser.jpg)
