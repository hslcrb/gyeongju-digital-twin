# Gyeongju Oksan Seowon: public exteriors of Yeongnakmun and Mubyeonru

[Source](GYEONGJU-OKSAN-SEOWON-EXTERIOR.ko.md) · English · [日本語](GYEONGJU-OKSAN-SEOWON-EXTERIOR.ja.md)

**Yeongnakmun (亦樂門)** and **Mubyeonru (無邊樓)** at 216-27 Oksanseowon-gil, Angang-eup, were added in a single world GLB. This is not a reconstruction of all of Oksan Seowon, Dongnakdang, Gwan-gajeong in Yangdong Village or Bulguksa. Walls, other residences and study buildings, Guindang, the shrine, interiors and access, ceremonies and visitors, and nearby bridges, roads, courtyards and valley are outside scope. The open area does not become an interior route: only visible exterior doors and rails on both sides were modeled.

## Sources and accuracy

- The [Korea Heritage Portal's Mubyeonru Treasure listing](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaAsno=21720000&ccbaCpno=1123721720000&ccbaCtcd=37&ccbaKdcd=12&pageNo=1_1_1_0) and front, right and exterior rear views from the [Korea Heritage Digital Service photo record](https://digital.khs.go.kr/buis/buisDetail.do?bizUid=13983502643880499112&ctptNo=1123721720000&ctptUid=13921654500105000017&nation=&stakeholdersSes=) show aged reddish-brown columns, blue-gray plank doors and the difference in height between the main gable and two lower lean-to roofs.
- [Gyeongju's official Oksan Seowon photos](https://www.gyeongju.go.kr/tour/page.do?chaNo=3273&cmd=2&mnu_uid=2517) name both frontages in 2017. Tiles, reddish columns and stone were compared in the [Korea Heritage Digital Service's gate exterior photo](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1333701540000&type=O&sn=3) and [Lafent's public front photo](https://www.lafent.com/mbweb/magazine/view.html?gbn=02&news_id=5913&wrter=%EA%B9%80%EC%98%81%EB%AF%BC). Moving gate leaves and separate steps up the front of the stone base were not reproduced. Shapes are new geometry, not copies of paint motifs; public sign names were outlined in a general-purpose font. Source photos and fonts are not bundled.
- Page 70 (printed 068), items 10 and 11, of the [public UNESCO nomination annex](https://whc.unesco.org/document/168614) distinguishes their exterior locations. The public elevation on PDF p. 72 (printed 070) and section on p. 73 (071) informed roof height proportions, both lean-tos and approximate stonework. Room and ceremonial interiors were not transferred. Visual envelope estimates are not treated as surveyed dimensions.
- Foundations follow all six points of [Yeongnakmun W791068676 v1](https://www.openstreetmap.org/way/791068676) and all four of [Mubyeonru W791068675 v1](https://www.openstreetmap.org/way/791068675). Their north–south body widths are roughly 8.08 m and 13.80 m; Mubyeonru is about 18.4 m including both visible small side roofs. Centers are about 11.4 m apart. No branches, trees or walls added. © OpenStreetMap contributors / ODbL 1.0.
- Actual Copernicus DSM triangles were interpolated from the same regional GLB as deployment, Git blob `936fec0a7e2bb40502693912f4f647e30812f7dd`. Display elevations are 194.406494 m and 196.927510 m (difference 2.521016 m). Foundations embed roughly 18 cm in the 250 m-base regional terrain, and individual end-column feet meet that surface. Coarse display terrain can make exposed masonry differ from photographs. No new ground or road cut.
- Zero candidate city-envelope owners and zero intersections between conservative exterior bounds and local regional, road, city, Gwan-gajeong or Gyeongju Tower GLBs. All existing GLBs, roads and trees are unchanged; no proxy is hidden. Background terrain and light are for Blender review only.

## Model, cost and validation

Roof tiles and stones use model geometry: repeating tile ridges, round end caps, visible stone bases, columns, planks and shallow-relief exterior rails. Editable Blender has two building collections, preview terrain and a camera. The single world-space Meshopt web GLB is 540,724 B, with 77→32 material draws and 46,688 triangles; no images, preview ground or lighting. Only two degenerate duplicate faces were removed in packing.

```sh
python scripts/derive-oksan-seowon.py oksan-public.osm data/gyeongju-oksan-seowon-exterior.json
node scripts/inspect-oksan-seowon-context.ts assets data/gyeongju-oksan-seowon-context.json
python scripts/prepare-oksan-seowon-places.py src/gyeongju-oksan-seowon-exterior-places.json
blender -b -t 8 --python-exit-code 1 --python scripts/build-oksan-seowon.py -- build-oksan --render
gltfpack -i build-oksan/gyeongju-oksan-seowon-exterior.glb -o assets/gyeongju-oksan-seowon-exterior.glb -cc -vp 16 -vn 10 -km
node --test tests/gyeongju-oksan-seowon-exterior.test.mjs
npm run build
CHROMIUM=chromium SHOT_DIR=build-oksan node tests/browser-gyeongju-oksan-seowon-exterior.ts
```

If needed, pass Noto Serif CJK to the Blender generator with `--font`. Verification covered two standalone Cycles renders, Node checks for position, both bases and side roofs and three markers, reopening 33 editable meshes in Blender, and two separate real Chromium map views at `?place=oksan-gate` and `?place=oksan-mubyeonru`.

[Two exteriors in the Batch 15 Blender original](../../../models/gyeongju-night-facilities-15.blend) · [Gate in real Chromium](../../renders/gyeongju-oksan-seowon-exterior-oksan-gate-browser.jpg) · [Pavilion in real Chromium](../../renders/gyeongju-oksan-seowon-exterior-oksan-mubyeonru-browser.jpg).
