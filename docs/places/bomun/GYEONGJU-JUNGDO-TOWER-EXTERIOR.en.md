# Present-day public exterior of Jungdo Tower at Hwangnyongwon

[Source](GYEONGJU-JUNGDO-TOWER-EXTERIOR.ko.md) · English · [日本語](GYEONGJU-JUNGDO-TOWER-EXTERIOR.ja.md)

We modeled only the existing Jungdo Tower at **40 Expo-ro, Sinpyeong-dong, Gyeongju**. This modern interpretation of Hwangnyongsa’s former nine-story wooden pagoda was unveiled in 2016. It is not the recessed silhouette of **Gyeongju Tower** at the Expo Grand Park, the separate training building, the archaeological remains or History and Culture Center of Hwangnyongsa, or the lost Silla original. Interiors, commercial operations, circulation and access, original logos, and the wider grounds are omitted. The glazed exterior is closed and opaque.

## What we checked

- [Korea Unique Venue, Korea Tourism Organization](https://k-mice.visitkorea.or.kr/uniquevenue/main/sub.kto?lang=ko&uvid=36) and [VisitKorea’s Hwangnyongwon entry](https://korean.visitkorea.or.kr/detail/ms_detail.do?cotid=8f73bbe8-db0f-4dfc-8abd-1a5ea0bb0c5b): address, identification, and official public exterior photos.
- [City photo gallery, Jungdo Tower, 2026-04-04](https://gyeongju.go.kr/open_content/ko/page.do?mnu_uid=1650&parm_bod_uid=317405&step=258): checked the bright gold bands between floors, gold finial, and curved eave tips. Source photos and aerial tiles were references only and are not distributed.
- [OpenStreetMap W566064600 v3](https://www.openstreetmap.org/way/566064600), [name node N12905895387](https://www.openstreetmap.org/node/12905895387), and [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9): confirmed the position and orientation of a four-point base roughly 26.55×26.28 m. We excluded the separately mapped [Hwangnyongwon training building W566064596](https://www.openstreetmap.org/way/566064596) and [Gyeongju Tower W566064609](https://www.openstreetmap.org/way/566064609). Aerial imagery checked base and roof direction without treating relief displacement of the tall tower as a true plan location.
- [2016 opening coverage](https://www.yna.co.kr/view/AKR20160706128600053) and [height breakdown](https://www.kookje.co.kr/news2011/asp/newsbody.asp?code=050&key=20160716.22011190746) give about 68 m for the main tower and 85 m including the finial; these guided the reconstruction. Intermediate heights and curvature of nine eaves, tile thickness, brackets, gold parts, and exterior windows are photo interpretations, not surveys or copied plans.
- We read ground at the four base corners from two real Copernicus DSM faces in the deployed `gyeongju.glb`. The vertical stone base starts just 0.25 m below ground to prevent gaps. Regional GLB Git blob `936fec0a7e2bb40502693912f4f647e30812f7dd`; center display height 222.25377 m. Surrounding slopes are scene elevations, not field measurements. Terrain and collision rules were unchanged.
- Lower-bound separations using generous bounds: Gyeongju Tower 461 m, HICO 212 m, Bomunjeong 481 m, Solgeo Art Museum 675 m, Gyeongju World boundary 448 m, and Hwangnyongsa Site at least 5.1 km. No city proxy edits or masks. Backdrop and lights for two views are Blender-only.

## Modeling and verification

Meshes include the granite base and low external stone rail, tangent-curved tile surfaces and ridges on nine levels, wood columns, layered brackets, individually shaped rafter ends, gold bands on levels 2–9, and finial. The Blender source separates nine floor collections, base, finial, and render context. Mobile/web keeps geometry and materials, reducing cache cost and draw count through Meshopt and material batching: 197 → 24 draws, still 265,842 triangles. Web size 3,032,352 bytes; zero photos, raster textures, or scene lights. It uses the app’s existing selection and close-range streaming.

```sh
python scripts/derive-jungdo-tower.py jungdo.osm data/gyeongju-jungdo-tower-exterior.json
node scripts/inspect-jungdo-tower-context.ts assets data/gyeongju-jungdo-tower-context.json
python scripts/prepare-jungdo-tower-place.py src/gyeongju-jungdo-tower-exterior-place.json
blender -b -t 8 --python-exit-code 1 --python scripts/build-jungdo-tower.py -- build-jungdo --render
gltfpack -i build-jungdo/gyeongju-jungdo-tower-exterior.glb -o assets/gyeongju-jungdo-tower-exterior.glb -cc -vp 16 -vn 10 -km
node --test tests/gyeongju-jungdo-tower-exterior.test.mts
npm run build
CHROMIUM=chromium SHOT_DIR=build-jungdo node tests/browser-gyeongju-jungdo-tower-exterior.ts
```

Checked actual Chromium at `?place=jungdo-tower` and two standalone Cycles views: overall and an upward public-photo angle. Reopening Blender showed 50 editable meshes including one preview terrain mesh. Both coordinate/terrain/GLB tests passed.

[Jungdo Tower in editable Blender batch 13](../../../models/gyeongju-night-facilities-13.blend)

| Overall exterior · Blender Cycles | Public oblique angle · Blender Cycles |
| --- | --- |
| ![All nine eaves](../../renders/gyeongju-jungdo-tower-exterior-overview.jpg) | ![Looking up at nine eaves and finial](../../renders/gyeongju-jungdo-tower-exterior-public-angle.jpg) |

[Actual Chromium view](../../renders/gyeongju-jungdo-tower-exterior-browser.jpg)
