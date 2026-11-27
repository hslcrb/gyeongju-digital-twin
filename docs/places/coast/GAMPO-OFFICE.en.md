# Gampo-eup Administrative Welfare Center main building: public exterior

[Source](GAMPO-OFFICE.ko.md) · English · [日本語](GAMPO-OFFICE.ja.md)

## Scope and evidence

- The name and current address, **14-8 Gampo-ro 8-gil, Gampo-eup, Gyeongju**, are confirmed on [the city’s official directions page](https://www.gyeongju.go.kr/village/gampo/page.do?mnu_uid=352). This is the main office building inland northwest of Gampo Port, not another institution or school with Gampo in its name.
- The [March 2021 Gyeongju Focus frontal photo](https://www.gjfocus.co.kr/news/photo/202103/15489_26243_5421.jpg) was used only for the shell: radial divisions of the blue central arched window, twin window bands, stone panels and vertical columns on both wings, rounded glazed corner, dark rectangular canopy, and two round columns. The official address and public mapping/imagery identify the building, but do not verify recent material or entrance changes. No photo, people, banners, or institutional logo are bundled. The name is a separately authored Hangul mesh.
- [OSM way 1499891752](https://www.openstreetmap.org/way/1499891752), © OpenStreetMap contributors [ODbL 1.0](https://www.openstreetmap.org/copyright). The four corners come from the project OSM snapshot. [Public Esri World Imagery tile z18/103113/225372](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103113/225372) verifies the long axis, front canopy, and separate southeast building, which was omitted. No aerial imagery is redistributed.
- OSM level 1 matches its default and does not explain the two bands of front windows. Roof and window dimensions, roughly 1.48 m corner radius, 11.65 m maximum height, glass color, and construction subdivisions are photo-based estimates, not a survey or permit drawings. Side and back walls close with a simple stone shell.
- Surrounding parcel, parking, stairs, access and operational routes, equipment, indoors, security, and individuals were not modeled. Gampo Elementary was excluded because recent public front photos were hard to verify and there is a 2026 exterior-work record.

## Ground contact, separated renders, and verification

- Only detailed Gampo assets/gampo.glb supplied the contact reference: Git blob 1caaa25126985f1cd417d6427d67c86032983f56, 583,040 B, SHA256 b629580951fd27e6f53b6b5b71df00e354e7f5f2272655dc3fc74e1e55f75226. The DSM center 39.341123 m, four footpoints 39.515–41.860 m, and shell datum 40.94 m are display heights, not physical elevations. A low support reaches into terrain only; no broad platform or road changes.
- OSM extent 43.83×13.24 m, center [26228.6425,-2728.825], rotation -0.41648677225 rad. glTF uses existing (easting,height,-northing) / 1000, with editable Blender local units in meters. Separate Blender ground and road triangles sampled from existing assets are for preview only and excluded from the main-building GLB.
- Only the matching faces in the Gampo OSM proxy are hidden. Matching four corners and common roof height identified eight wall faces 768..775 (860 faces / 1666 vertices) and two roof faces 280..281 (304 faces / 430 vertices). The original packed mesh differs from local OSM points by up to 0.85 m, so four disjoint corner search radii of 0.89 m are used. Old roof height, source SHA, mesh index and vertex counts are checked. If source differs or is not loaded, retain the proxy and hide the detailed shell. Terrain, roads, water, market, Yonggul, Yongoreum, and breakwater GLBs stay as is. Bounding boxes do not overlap four existing Gampo details.
- Editable models/gampo-office.blend is 257,447 B / 17 named shell meshes. Meshopt assets/gampo-office.glb is 92,360 B, with 9,088 triangles, 50→13 primitives and 13 materials. Radial window bars, stone joints, and rounded corners are geometric; reflection colors are on opaque surfaces. [Front](../../renders/gampo-office-facade.jpg) and [arch](../../renders/gampo-office-arch.jpg) are real Blender Cycles renders; [browser](../../renders/gampo-office-browser.jpg) is from the actual app in Chromium.

### Run

    node scripts/inspect-gampo-office.ts
    blender -b --python-exit-code 1 --python scripts/build-gampo-office.py -- out/gampo-office --render
    node_modules/.bin/gltfpack -i out/gampo-office/gampo-office.glb -o assets/gampo-office.glb -cc -vp 16 -vn 10 -km
    node --test tests/gampo-office.test.mjs
    npm run build
    CHROMIUM=/path/to/chromium node tests/browser-gampo-office.ts
    CHECK_PROXY_FALLBACK=1 CHROMIUM=/path/to/chromium node tests/browser-gampo-office.ts

Browser tests verify one model request for the detailed link, activation of the Gampo source, replacement of ten matched proxy faces, and deactivation of detail when the source hash changes.

The original Gampo file stays intact in both web and Blender. Original exterior triangle indices are compared and only the ten faces are conditionally excluded. Index collisions between the two shells are prevented before composition. Chromium with a valid but different-hash original retained old Gampo and its building proxy and hid the new shell. Blender reopened both original terrain and input with the verified ten faces removed, confirming the two display states. The site evidence is a public photo and is not claimed as an official photo taken by the institution.
