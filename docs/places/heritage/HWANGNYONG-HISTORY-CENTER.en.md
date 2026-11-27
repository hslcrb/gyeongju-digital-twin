# Hwangnyongsa History and Culture Center: public exterior of the modern museum

[Source](HWANGNYONG-HISTORY-CENTER.ko.md) · English · [日本語](HWANGNYONG-HISTORY-CENTER.ja.md)

This is the modern Hwangnyongsa History and Culture Center at **64-19 Imhae-ro**, Gyeongju. The web description calls it the present-day center to distinguish it from the archaeological Hwangnyongsa Temple Site. The complete temple, lost nine-story wooden pagoda, and indoor exhibition model were not reconstructed as real buildings.

## Exterior sources and scope

- [Gyeongju municipal ordinance, Article 2-2](https://www.law.go.kr/LSW/ordinInfoP.do?ordinSeq=1925499) gives the address, 64-19 Imhae-ro. [Gyeongju tourism](https://search.gyeongju.go.kr/tour/page.do?area_uid=55&cmd=2&code_uid=1012&listType=&mnu_uid=4716&pageNo=5&sortKwd=&srchKwd=) confirms this separate modern museum is two stories above ground and opened in November 2016.
- The [Korea Tourism Organization’s exterior photos](https://access.visitkorea.or.kr/ms/detail.do?cotId=dac403db-de69-48b2-a74a-39fff84cf543) show the low wooden entrance eaves, signboard, stone base, wooden upper story, side teal glazing, and relative heights of the tiled roofs. No interior photos were used for modeling. The glazing is an exterior shell that does not reveal an interior.
- We transformed six coordinates from [OpenStreetMap Way 1421035189 v1](https://www.openstreetmap.org/way/1421035189/history) to preserve the L-shaped outline. It spans 43.29 × 65.93 m in projected x/y axes with a map polygon of about 2,281.23 m². Neither is an official building footprint or floor area. [Public Esri imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206170/450350) cross-checks the large southwest roof, lower linking roof, northern roof profile, and front paving. Detailed heights, eave angles, and branches are estimated from photo proportions.
- For the ancient monument and its destruction, see [Korea Heritage Service’s Hwangnyongsa Site entry](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1333700060000) and [NRICH’s commentary](https://portal.nrich.go.kr/kor/page.do?menuIdx=1217). No virtual ancient temple or timber pagoda was added to this building.
- The courtyard depicts only about 17×19 m of paving in front of the public signboard and a short colored guidance strip visible in photos. Actual access routes, opening status, lookout operation, indoor or staff routes, and the rear yard are not provided. The exterior and front approach are visually placed on the current Copernicus DSM. The terrain grid, existing height handling, flight colliders, and other places are untouched.
- Maps and photos were used only to interpret the exterior; no source photos or map tiles are stored as textures or in the repository. OSM contributors, ODbL 1.0: [credits](https://www.openstreetmap.org/copyright).

## Model and verification

- The [editable Blender file](../../../models/gyeongju-night-facilities-07.blend) uses a local origin in meters and editable collections. The world offset is in `coordinate_origin_world_metres`; the world GLB already applies the offset and kilometer units. The plaque was converted from Noto Serif CJK to actual text meshes, so no font is downloaded at runtime. Background DSM and lighting for Blender renders are not included in the web version.
- [Actual Cycles overview](../../renders/hwangnyong-history-center-overview.jpg), [actual Cycles front](../../renders/hwangnyong-history-center-front.jpg), [actual Chromium WebGL capture](../../renders/hwangnyong-history-center-browser.jpg).
- Vite registers `hwangnyong-history-center` only when both the place JSON and GLB exist. It loads in the background after the initial city view, with settings at other places unchanged except for applying the exterior's shadow settings to this place. Unit tests compare the six OSM points with GLB coordinates and ensure the plaque, eaves, front paving, and external shell survive compression. Mounting was also checked over HTTP in actual Chromium. This did not verify a remote deployment.

```sh
blender -b --python-exit-code 1 --python scripts/build-hwangnyong-history-center.py -- /tmp/hwangnyong --render
npx --no-install gltfpack -i /tmp/hwangnyong/hwangnyong-history-center.glb \
  -o assets/hwangnyong-history-center.glb -cc -vp 16 -vn 10 -kn -km
node --test tests/hwangnyong-history-center.test.mts
npm run build
CHROMIUM=chromium SHOT_DIR=/tmp/hwangnyong-web node tests/browser-hwangnyong-history-center.ts
```
