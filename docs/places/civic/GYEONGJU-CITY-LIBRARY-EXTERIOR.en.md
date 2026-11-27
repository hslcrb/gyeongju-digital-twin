# Exterior of the existing Gyeongju City Library main building

[Source](GYEONGJU-CITY-LIBRARY-EXTERIOR.ko.md) · English · [日本語](GYEONGJU-CITY-LIBRARY-EXTERIOR.ja.md)

This is the current main building at **431-12 Wonhwa-ro**, Hwangseong-dong. Branches such as Songhwa and Jungang, the separately planned cultural library, and the distinct west building mapped nearby are not included. We added only the shell and immediate south paving visible in public close-ups. No interior, users or operations, lockers or security, routes, nearby parking, or access roads were made. Windows are closed faces that do not reveal anything behind the shell.

## Sources and distinctions

- [Official Gyeongju City Library website](https://library.gyeongju.go.kr/) and [city public library guide](https://gyeongju.go.kr/area/page.do?mnu_uid=4403): address 431-12 Wonhwa-ro and separation from branches.
- [City public exterior with a January 7, 2026 photo](https://search.gyeongju.go.kr/news/page.do?mnu_uid=1335&parm_bod_uid=311730&step=258): traditional curved double eaves, dark gray tiles, cream columns and brackets, light second-floor balustrade, window frames, granite, and the main front paving materials. No original photo, logo, or texture was bundled. The Korean building name is a separately authored editable mesh from a standard Hangul font.
- [OSM main building W535902973](https://www.openstreetmap.org/way/535902973), [omitted separate W535902974](https://www.openstreetmap.org/way/535902974): preserved the four footprint points and orientation of the mapped main building. North-up [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) cross-checked the three roof masses and front paving. No aerial tiles are distributed. Eave curvature, tile spacing, bracket tiers, entrance step count, height, and color are interpretations and model choices, not measurements. The rear has no added unverified detail.
- We read **four actual render triangles** in the deployed `assets/gyeongju.glb` (main Git blob `936fec0a7e2bb40502693912f4f647e30812f7dd`, 1,551,732 bytes). Display height at center is 79.91984 m, with paving fitted 6 cm above the triangles. The level stone base that prevents penetration through the floor is not based on actual site elevations. At this DSM resolution, parts of the virtual base are higher than in photos. Terrain cuts and collision rules are unchanged.
- Conservative lower bounds from local GLB bounding boxes are 102 m to the separate Hwangseong Park woodland, 505 m to the civic stadium, 264 m to Hwangseong Elementary, and 653 m to the city proxy. The city address-map source ends at 35.854°N, while the library is at 35.8597°N, so no proxy masking or changes to other assets were needed. Nearby forest and roads remain those of the existing world; no new site details are claimed.

## Modeling and execution

The Blender source separates the base, walls, three independent roofs and local meshes, wood rafters and brackets, rails, window frames, and render studio. The web GLB merges the same shapes by material and applies Meshopt encoding. Web delivery includes no photos, raster textures, render studio, or dedicated realtime lights. New geometry stays the same at all distances; no separate box-shaped roof LOD is used. Existing app registration loads close-up assets only when selected, retaining the initial distant-view payload.

```sh
# 승인된 공개 OSM bbox XML을 먼저 준비한다.
python scripts/derive-gyeongju-city-library.py library.osm data/gyeongju-city-library-exterior.json
node scripts/inspect-city-library-context.ts assets data/gyeongju-city-library-ground.json
python scripts/derive-gyeongju-city-library.py library.osm data/gyeongju-city-library-exterior.json --ground data/gyeongju-city-library-ground.json
blender -b -t 8 --python-exit-code 1 --python scripts/build-gyeongju-city-library.py -- build-library --render
gltfpack -i build-library/gyeongju-city-library-exterior.glb -o assets/gyeongju-city-library-exterior.glb -cc -vp 16 -vn 10 -kn -km
node --test tests/gyeongju-city-library-exterior.test.mts
npm run build
CHROMIUM=chromium SHOT_DIR=build-library node tests/browser-gyeongju-city-library-exterior.ts
```

For reproduction, install Noto Sans CJK in Blender’s environment or provide its path with `--font`. Deployed loader query: `?place=gyeongju-city-library`. Chromium checks one dedicated GLB load and drawing in the actual existing app. Cycles renders use two views: full exterior and oblique front.
