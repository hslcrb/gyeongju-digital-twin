# Gyeongju Sipwonppang at 1083 Poseok-ro: yellow awning and timber sign

[Source](GYEONGJU-SIPWONPPANG-FRONTAGE.ko.md) · English · [日本語](GYEONGJU-SIPWONPPANG-FRONTAGE.ja.md)

The [earlier facade comparison](GYEONGJU-SIPWONPPANG-FRONTAGE-AUDIT.ko.md) modeled lettering from photographs as separate Blender props without placing it. This edition models the **small east-facing roadside shop at 1083 Poseok-ro**, with editable geometry for the roof, walls, serving window, yellow awning and wooden sign. It does not move the previous storefront north or use photos of the similarly named shops at 1076-1 Poseok-ro or 12-3 Poseok-ro 1050beon-gil.

## Address, orientation and scope of verification

- The [KBS programme listing](https://iaudience.kbs.co.kr/broadcast/10652) and [public hiring post under the business name](https://jobs.daangn.com/job-posts/%EC%8B%AD%EC%9B%90%EB%B9%B5-%EC%A0%95%EC%A7%81%EC%9B%90-%EC%95%8C%EB%B0%94-%EB%AA%A8%EC%A7%91-%ED%95%A9%EB%8B%88%EB%8B%A4-xa5zvnkykq7t) give 1083 Poseok-ro.
- A [site photo from July 22, 2026](https://m.blog.naver.com/lovim_/224351088737) shows this shop, a different dark storefront on the left, the narrow lane on the right and the wall across the road in one view. An [account of a 2023 visit to the same address](https://tikntok.tistory.com/1817) shows the former bright-yellow sign and layout. The model’s current colors and lettering follow the 2026 photograph.
- We consulted the [OSM lane and Poseok-ro geometry](https://www.openstreetmap.org/way/1480372812) and [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9). The latitude is similar to the map pin, but the pin is not used as a wall coordinate. We cross-checked a narrow bright candidate awning south of the lane and adjusted the facade about 1–2 m west so the wall and awning do not project onto the wider web road. The earlier GLB’s Sipwonppang storefront origin is around 14.8 m south of the new origin.
- The actual front dimensions and cadastral placement are unverified. The model **is an approximation, not a survey**; it reproduces the visible orientation, left-right relationships and shape without altering the simulated road. The rear wall, panels and flat-roof depth are simplified because evidence is limited.

## Model

The small “경주” and larger “십원빵” are separate white raised meshes over a black channel and seven horizontal planks, with round ornaments at both ends and a projecting sign mount. The angled yellow awning has thin warm lighting underneath. No photographs, original coin designs, trademark images, people, ads, payment information, or shop interior are included. Round discs show blank surfaces or an ordinary “10.” Ads and notices above the storefront are represented by blank areas or lines.

- Editable: [Blender original](../../../models/gyeongju-sipwonppang-frontage.blend)
- Web: [Meshopt GLB](../../../assets/gyeongju-sipwonppang-frontage.glb)
- Placement: E -120.55 m, N 651.05 m, H 78.9 m in the project’s ground coordinate system; rotation +85°; building 4.82 m wide and 3.03 m deep. Height including the sign mount is about 5.4 m, a model dimension rather than a measurement.
- The planar envelope of all GLB vertices was expanded by 0.45 m and checked against actual fallback and central road tile triangles with SAT. Zero intersections: 31,752 fallback triangles (12 nearby), 105,814 central triangles (9 nearby). Nine rays into the existing city ground met the footprint within the base; no floating or terrain alteration was required. The test reads only repository GLB data, without remote access or personal information.
- The neutral-background Blender Cycles views document the editable exterior. They are not street photographs or evidence of deployment or visibility tests.

![Front: yellow awning and raised Gyeongju Sipwonppang letters](../../renders/gyeongju-sipwonppang-frontage-front.jpg)

![Oblique view: thick awning, wood sign, upper projecting sign and side wall](../../renders/gyeongju-sipwonppang-frontage-oblique.jpg)

### Regeneration

    blender -b --python scripts/build-gyeongju-sipwonppang-frontage.py -- --font /usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc --out out/sipwon
    node_modules/.bin/gltfpack -i out/sipwon/gyeongju-sipwonppang-frontage-raw.glb -o assets/gyeongju-sipwonppang-frontage.glb -c -kn -km -ke -vpf -vp 20
    blender -b out/sipwon/gyeongju-sipwonppang-frontage.blend --python scripts/render-gyeongju-sipwonppang-frontage.py -- --out docs/renders
    node --test tests/gyeongju-sipwonppang-frontage.test.mjs

Placement reference: © OpenStreetMap contributors, ODbL. Original photos and aerial imagery are not included.

The [390px](../../renders/gyeongju-sipwonppang-web-390.jpg) and [1280px](../../renders/gyeongju-sipwonppang-web-1280.jpg) Chromium runs in the actual local viewer confirmed that only the new storefront is active with the existing city and shop layers loaded. The old shop remains if the same ground and both shop layers cannot be verified.
