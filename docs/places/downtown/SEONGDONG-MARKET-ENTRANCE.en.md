# Gyeongju Seongdong Market: northwest arcade entrance

[Source](SEONGDONG-MARKET-ENTRANCE.ko.md) · English · [日本語](SEONGDONG-MARKET-ENTRANCE.ja.md)

We built **one north-facing entrance to the western arcade of Seongdong Market**, seen from Wonhwa-ro 281beon-gil. It is separate from Gyeongju Central Market, the old downtown Gyeongju Station and Seongdong Market's eastern entrance. We did not replace the whole market or surrounding shop buildings; only the steel frontage and short covered entrance repeatedly visible in photographs were built as 3D meshes.

## Evidence and scope

- In the [official Gyeongju tourism guide](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=193&mnu_uid=4715)'s [frontal exterior photo](https://www.gyeongju.go.kr/upload/content/thumb/20200626/34D88B8A6D7A41B2B1CAD8C1FA076C55.jpg), we verified white **경주성동시장** lettering on the blue arch, orange end plates, ivory horizontal plate, metal canopy and open portal. Temporary banners in the photograph were excluded.
- The [city signage maintenance notice](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&pageNo=166&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=239376&parm_mnu_uid=1334&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&srchVoteType=-1&step=258), [public 2022 exterior photo](https://m.newsprime.co.kr/section_view.html?no=571623) and [photo in a public 2025 article](https://www.yeongnam.com/web/view.php?key=20250430028203790) cross-check later greetings **오이소! / 사이소!**, the gold lower panels and a round blue clock. Publication date is not necessarily capture date.
- Compared the large building on the right of the photo and the long arcade roof using the [OSM Seongdong Market area](https://www.openstreetmap.org/way/477075258), [OSM public parking](https://www.openstreetmap.org/way/1167341430) and [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9). The city's public map marker points inside the market and was not used for the entrance coordinate. [OSM contributors](https://www.openstreetmap.org/copyright).

Photographs were not used as textures. Korean letters were converted into individual 3D meshes from Noto Sans CJK Bold. The blue arch, gold lower plate, clock, flowers and crowns are original geometry. The two crowns approximate positions and colors and are not copies of original character art or logos. Clock hands are fixed and do not show the real time.

Without surveyed drawings, we estimated the roughly 4.56m frontage, 5.54m maximum height, structural section and precise mounting point from public imagery. Only the exterior arcade roof edge is modeled, to 0.82m deep. No virtual panel blocks the opening. The market's interior, vendors, visitors, individual stores, names or sales information, and adjacent paving were not made.

## Coordinates and grounding

- WGS84 `129.21595841646194, 35.84581293674523`. East `447.0004516289m`, north `1535.9284881320m` from the existing origin. Three.js uses km and north is `-Z`. The face is almost due north (bearing about 2.8°).
- Urban DSM visual Y `91.709716796875m`. Place elevation for the existing vertical scale is `45.8548583984375`. The left and right pillars touch DSM at `91.79345703m` and `91.62597656m` respectively while the upper frame stays level.
- GLB `seongdong-market-entrance.glb`, place `seongdong-market-entrance`, model focus `seongdong-market-entrance-focus`, Three direction `[.04884977,.14,-.99880614]`. The sign-reading shot looks toward a center about 2.5m high from roughly 10–12m in front of the portal.
- No terrain replacement, road mask, wholesale market hiding or downtown proxy clip. A nearby OSM building is a parking facility, not a proxy for this entrance. A grid beneath the model in the actual packed urban GLB showed no overlap with road and building layers. Walking and flight ground remain unchanged.

## Verification and regeneration

Three.js `GLTFLoader` and `MeshoptDecoder` verified the world anchor, order of six Korean character meshes, grounding at two supports, sight through the opening and canopy depth. In the existing packed city DSM, post-foot error was within 3cm and no road or proxy overlapped directly below the frontage. Two Cycles images are evidence from the editable Blender original placed on the same urban terrain. Background terrain color is only for preview; surrounding shops were not reproduced in the renders.

![Front exterior of the Seongdong Market arcade entrance](../../renders/seongdong-market-front.jpg)

![Oblique view of arch lettering, greeting panels and clock](../../renders/seongdong-market-sign-oblique.jpg)

```sh
blender -b -t 3 --python-exit-code 1 --python scripts/build-seongdong-market-entrance.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --font "$NOTO_CJK_BOLD" --out out/native
gltfpack -i out/native/seongdong-market-entrance.glb -o assets/seongdong-market-entrance.glb -c -kn -km -ke -vpf -vp 20
cp out/native/seongdong-market-entrance-metrics.json data/
SEONGDONG_PROJECT_TERRAIN=assets/city-detail.glb node --test tests/seongdong-market-entrance.test.mjs
blender -b out/native/seongdong-market-entrance.blend -t 5 --python-exit-code 1 --python scripts/render-seongdong-market-entrance.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --metrics data/seongdong-market-entrance-metrics.json --out docs/renders
```

[Editable Blender original, iteration 17](../../../models/gyeongju-night-facilities-17.blend). The arch is displayed only after existing urban ground loads, and stays in the same canvas with other local markets and old Gyeongju Station.

![Blender Cycles view of the north-facing western arch and lettering](../../renders/seongdong-market-front.jpg)
