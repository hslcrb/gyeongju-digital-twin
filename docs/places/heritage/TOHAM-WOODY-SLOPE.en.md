# Tohamsan Woody Landscape Forest: shrubs and young crowns on the Johangsan ridge

[Source](TOHAM-WOODY-SLOPE.ko.md) · English · [日本語](TOHAM-WOODY-SLOPE.ja.md)

This is neither Tohamsan's main summit nor Bulguksa grounds. The model adds detail only to 849.64 m² of the real **Woody Landscape Forest** in Janghang-ri, on the Johangsan side of the connected ridge and inside an upper bend of the existing path. Center: 35.7524724°N, 129.3639976°E. The two existing summits, Bulguksa and Seokguram, lookouts or generating facilities, surrounding roads, footpaths and terrain are unchanged.

## Evidence

| Source | What it supports |
|---|---|
| [City tourism forest guide](https://www.gyeongju.go.kr/tour_bak/page.do?mnu_uid=3755) / [Gyeongju's establishment record](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&pageNo=217&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=172148&parm_mnu_uid=1334&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&srchVoteType=-1&step=258) | The Janghang-ri–Johangsan connection and planting context for the whole forest, low shrubs and young trees. Original counts and planned species are not treated as a survey of this patch. |
| [Kang Hyeon's June 2023 photos on Gyeongju's official blog](https://blog.naver.com/gyeongju_e/223123265999) ([archived copy](https://www.welfarehello.com/community/hometownNews/%EA%B2%BD%EC%A3%BC-%EC%88%98%EB%AA%A9%EA%B2%BD%EA%B4%80%EC%88%B2-%EB%B6%88%EB%A6%AC%EB%8B%A8%EA%B8%B8-SNS-%EC%95%8C%EB%A6%AC%EB%AF%B8-%EA%B0%95-%ED%98%84--e412daaa-b6c9-4011-9654-a7640cc1b872)) | Early-summer grass, orderly but irregular shrub pockets and relative size of young crowns. Facilities, people, signs and the photographs themselves are not included. |
| [Esri aerial imagery date and accuracy](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/10/query?f=pjson&geometry=129.3639976,35.7524724&geometryType=esriGeometryPoint&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=OBJECTID,SRC_DATE,SRC_RES,SRC_ACC,SRC_DESC,NICE_DESC&returnGeometry=false) | z18, x225271–225273 and y103162–103164; metadata 5008155, 2025-05-13, LG01, source resolution 0.34 m and positional accuracy 5 m. Approximate crown centers and path edge. Source imagery is not packed. |
| [OSM footway 1381067547](https://www.openstreetmap.org/way/1381067547), [nearby boundary 1381067534](https://www.openstreetmap.org/way/1381067534), [nearby boundary 1381067535](https://www.openstreetmap.org/way/1381067535) | Three real alignments are used only for overlap clearance; no assumptions about access, opening or hiking. © OpenStreetMap contributors, ODbL extract in `data/toham-woody-slope.odbl.json`. |

The visual reference is early summer 2023, limited to areas where the aerial image confirms the planting layout. Species, ages, exact trunks and current foliage were not surveyed. No unsupported exposed rocks, mature tree positions or summit trail were added.

## Meshes and source preservation

- Of 41 identifiable candidate crown centers, **40** avoiding the path were represented: 13 low plants, 22 medium shrubs and five young-height crowns, not a complete field count. Below are 2,326 thin grass clusters. Branch and stem cross-section rings, individual leaves and small midrib folds are geometry.
- There are 49 near/far pairs sharing roots and world transforms. Simplified branches and leaves stay in place at distance. Only their counts fall, with staggered switches and narrow hysteresis. No opaque sheets, blanket vegetation polygons or photographic foliage textures.
- Roots follow Copernicus DSM triangles from original `gyeongju.glb`. The 219 independent rays show maximum deviation of 0.502 mm from designed 22 mm embedding. The nearest real crown edge is at least 0.591 m beyond the 2.15 m path check band; ESA duplicate mask clearance is at least 0.526 m. The band is a generous test buffer, not measured path width.
- Existing ESA forest remains. Only a successful new GLB load avoids overlapping old roots within the 40 small crown outlines. No blanket meadow mask or original terrain replacement. Failure leaves regional terrain and forest unchanged.

## Files and validation

- `assets/toham-woody-slope.glb`: 905,604 bytes, Meshopt and GPU instancing. `models/toham-woody-slope.blend`: crowns and grass editable individually; distant variants, original DSM and two QA cameras. QA DSM borrows only color and shape and is excluded from GLB.
- Actual Blender Cycles 1120×720: `docs/renders/toham-woody-{slope,leaves}.jpg`. Actual local production Chromium WebGL: `docs/renders/toham-woody-web-{desktop,mobile,close}.jpg`. These are not source photographs or mock previews.
- Build: `scripts/extract-toham-ridge.py` (OSM exclusion bounds and imagery interpretation), `scripts/extract-toham-terrain.ts` (source GLB), Blender `scripts/build-toham-wood.py` (Shapely via `BLENDER_VENDOR`), `scripts/pack-toham-wood.mts`, `scripts/meta-toham-wood.py`, and optional integration patch `scripts/prepare-toham-wood.py`. Tests: `tests/toham-woody-slope.test.mts`, shared `tests/browser-smoke.ts`.
- Production TypeScript and Vite builds passed; Node 3/3. Chromium 7/7: distant 16/33 at 770px and 390px, close leaf view 44/5, then 0/49 for the same pairs after wheel zoom out; global return; two summits and Bulguksa unchanged; original region and forest preserved on GLB failure.
