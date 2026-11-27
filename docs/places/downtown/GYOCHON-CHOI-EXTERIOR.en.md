# Gyochon Village's Gyeongju Choi family house: current exterior seen from the sarangchae and yard

[Source](GYOCHON-CHOI-EXTERIOR.ko.md) · English · [日本語](GYOCHON-CHOI-EXTERIOR.ja.md)

This is the national folk cultural heritage **Gyeongju Choi family house**, identified by the Independence Hall of Korea as the birthplace of independence activist Choi Jun. Nearby Choi family houses are not treated as the same facility. The model covers the sarangchae (guest quarters), exterior extending west, roof near the raised gate and storehouse exterior at the east edge of the yard, as seen in current photos. It also includes the small wall, low planting beds and earthen yard visible there. It does not reproduce rooms, the inner house or shrine interior, neighboring private buildings, access or management routes, the original 99-bay house or Yoseokgung.

## Sources and accuracy

- The [Korea Heritage Service's designation](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1483700270000) and [National Heritage digital service aerial view](https://digital.khs.go.kr/heri/heriDetail.do?ctptUid=13898859685422301676) established the name, roof orientation and relationship of guest quarters, public courtyard and storehouse. [Independence Hall material](https://i815.or.kr/images/2023/2023%20%ED%98%84%EC%B6%A9%EC%8B%9C%EC%84%A4%20%EC%8B%A4%EB%AC%B4%EC%9E%90%20%EC%97%AD%EB%9F%89%EA%B0%95%ED%99%94%20%EC%84%B8%EB%AF%B8%EB%82%98.pdf) identifies this designated property as Choi Jun's birthplace.
- [Gyeongju public site photographs](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=697&mnu_uid=4715) and the [city's Gyochon visitor map](https://www.gyeongju.go.kr/design/tour2019/file/tourMap/tourMap2_250821.pdf) provide evidence of the guest quarters' front, raised gate and walls, exposed storehouse timbers and small planted yard. No site or people photos were bundled. Ambiguous sign lettering was not guessed.
- Roof outlines of unnamed OSM ways [1483493689](https://www.openstreetmap.org/way/1483493689), [1483493690](https://www.openstreetmap.org/way/1483493690), [1483493691](https://www.openstreetmap.org/way/1483493691) and [1483493692](https://www.openstreetmap.org/way/1483493692) were checked against [public map imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206184/450329) and heritage aerial photos. The city tourism pin indicates the facility, not the building layout origin. The original mapped wing outlines are retained; eave heights, ornaments, individual tiles and yard or planting sizes are photo approximations. OSM contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright).
- We read **12 actual `city-detail.glb` ground triangles** instead of regional ground, split the earthen yard along them and added a visual offset of 6.5cm. The plinth rests on the same terrain. Original terrain, river, roads and bridge are not replaced. The [OSM Woljeonggyo surface](https://www.openstreetmap.org/way/712570832) and regional GLB bridge nodes do not overlap the extent. Standalone Cycles renders include only this terrain and a staging background, without neighboring architecture.

## Remove only the exact overlapping low-poly building faces

Evidence for the four verified footprints and nearby wall/roof faces is in `data/gyochon-proxy-source.json`. During build, decode the checked-out `city-detail.glb` and generate both its SHA-256 and triangle list. Each location is a triangle ordinal in a mesh decoded by Three.js `GLTFLoader` (index-array offset ÷ 3). `data/gyochon-choi-proxy-triangles.json` from the old mirror remains only as a historical comparison. Ownership was established from material selection rules, original OSM vertices, DSM and floor-height formulas. Position tolerance 0.15m and height tolerance 0.02m are comparison margins for the packed GLB. Shared edges were distinguished using exact lower and upper elevations. No triangle had two candidate owners.

| OSM owner | Walls | Roof |
| --- | ---: | ---: |
| 1483493689 | 18 | 7 |
| 1483493690 | 26 | 11 |
| 1483493691 | 8 | 2 |
| 1483493692 | 8 | 2 |

Identify and hide **only 82 faces** across five nodes on the web. Do not remove entire adjacent buildings, material nodes or large rectangles. Record each node's triangle and vertex counts and UInt32 LE SHA256 of original and remaining indices. If the current binary cannot prove the same four outlines and individual wall/roof counts, do not reuse old ordinals or change only the SHA to make values match. Preserve original buildings if the detail layer fails. The viewer verifies original SHA-256 in the repository and browser, and removes the 82 faces in memory only after mounting the new model. If array validation fails or the new model is unavailable, draw the original city faces. The downloaded city GLB is unchanged. The WebGL comparison below is a separate local screen applying exact removals over the original terrain. For city Blender assembly, `scripts/unpack-world-glbs.mjs` hides the same 82 verified original GLB indices only if both models are prepared together. An unmarked city original hides the detailed exterior rather than showing both models overlaid.

## Verification and regeneration

- [Editable Blender](../../../models/night08-full/README.md), [actual Cycles overview](../../renders/gyochon-choi-exterior-compound.jpg), [actual Cycles courtyard](../../renders/gyochon-choi-exterior-yard.jpg), [actual Chromium WebGL comparison](../../renders/gyochon-choi-exterior-browser.jpg).
- The Blender original uses local meters and retains `coordinate_origin_world_metres` and rotation properties. The web GLB is assembled in Gyeongju coordinates without repositioning or rotating it. Tiles, timber and stone are real meshes, and gltfpack triangle reduction was not used.
- Vite's `gyochon-choi` selection is registered only for a binary proven in the current build. The attached comparison is a **local QA screen** using the new and existing city GLBs, not verification of the production domain.

```sh
node scripts/inspect-gyochon-choi-context.ts assets /tmp/gyochon-context.json
python scripts/derive-gyochon-proxy-candidates.py data/city-detail.json.gz data/gyeongju-scene.json.gz /tmp/gyochon-owners.json
node scripts/derive-gyochon-proxy-triangles.ts assets/city-detail.glb /tmp/gyochon-owners.json /tmp/gyochon-mask.json
blender -b --python-exit-code 1 --python scripts/build-gyochon-choi-exterior.py -- /tmp/gyochon --render
npx --no-install gltfpack -i /tmp/gyochon/gyochon-choi-exterior.glb -o assets/gyochon-choi-exterior.glb -cc -vp 16 -vn 10 -kn -km
node --test tests/gyochon-choi-exterior.test.mjs
CHROMIUM=chromium SHOT_DIR=/tmp/gyochon-web node tests/browser-gyochon-choi-exterior.ts
```
