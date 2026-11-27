# Sannae-myeon Administrative Welfare Center: public façade at 1822 Munbok-ro

[Source](SANNAE-OFFICE.ko.md) · English · [日本語](SANNAE-OFFICE.ja.md)

We modeled only the **two-story administration building** of the current center at 182-5 Uigok-ri, Sannae-myeon, Gyeongju (1822 Munbok-ro). The former Uigok 2-gil office, the three-story welfare building in the same complex, and Aha Center across the road are separate. Service counters, interiors, rear facilities, private property, operations, access routes, parking, security hardware, and exterior equipment are omitted. People in city photos, opening-ceremony text on a temporary display, and the original city logo are not distributed.

## Evidence and georeferencing

- The city’s [Sannae profile](https://www.gyeongju.go.kr/village/sannae/page.do?mnu_uid=525) and [official location page](https://www.gyeongju.go.kr/village/sannae/page.do?mnu_uid=527) show 1822 Munbok-ro and 182-5 Uigok-ri. The public map point (35.7557870, 129.044070) denotes the complex, not this building’s center.
- Sources: [official completion record](https://gyeongju.go.kr/mayor/page.do?mnu_uid=1393&pageNo=262&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=174344&parm_mnu_uid=1334&srchBgpUid=-1&srchColumn=&srchEDate=&srchEnable=1&srchKeyword=&srchSDate=&srchVoteType=-1&step=258), [city’s public opening-day façade photo](https://www.gyeongju.go.kr/upload/board/board_1334/bod_174344/7F7E2334956341C08D5CAC6FF7359127.jpg), [public ceremony reference photo](https://www.newsis.com/view/NISX20191024_0000809160), and [2019 relocation notice](https://gyeongju.go.kr/village/angang/page.do?mnu_uid=378&pageNo=5&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=167961&parm_mnu_uid=0&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&srchVoteType=-1&step=258). We modeled the stone grid, center canopy and windows above it, wide left window group, narrow right vertical windows, and dark four-sided roof separately. Window dimensions, spacing, color, and roof height are approximate, not professionally surveyed. Side and back outlines are closed without undocumented windows or entries.
- [OSM way 175377159](https://www.openstreetmap.org/way/175377159) at 5 Uigok 2-gil is not the current office. We found no separate OSM polygon matching the current building. In [north-up Esri z18 imagery](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103159/225039), the long dark roof east of the official map point was interpreted separately from the connected eastern welfare wing. The four pixels are (20.7,152.7), (104.2,162.1), (98.9,198.9), (15.1,189.4), placing its center at 35.75577761°N, 129.04435726°E. Eaves are approximately 41.38×17.98 m; inset walls are about 38.95×15.82 m. The parcel and building separation were verified, but the values are not survey or as-built drawings.
- Regional DSM triangles were decoded from bytes identical to deployed assets/gyeongju.glb, Git blob 936fec0a7e2bb40502693912f4f647e30812f7dd. Center 385.360, four wall corners 384.800–385.921, and base top datum 385.991 are viewer heights, not actual elevations. Only directly below exterior walls were the corners fitted to meet naturally. DSM, nearby roads, woods, and plaza were not edited, overlaid, or removed. Building-projection triangle overlaps and candidate city ownership hits were both zero. Unlike the local city comparison, the regional DSM bytes match production.

## Editing and verification

- models/sannae-office.blend: editable frontal stone cladding, dark opaque panes, frames, canopy, roof, and public plaque letters. The wording was redrawn without logo or photo. Noto Serif CJK was used to generate letter meshes independent of original photos. Closed surfaces are nonoperable. The GLB contains no lighting, people, external URIs, or standalone ground.
- assets/sannae-office.glb: world-space Meshopt, 175976 B, 24,478 triangles and 18 materials; draw calls 51 → 18. Two actual Cycles shots and one WebGL capture are in docs/renders/sannae-office-{front,portico,browser}.jpg. Chromium with ?place=sannae-office verifies one dedicated model request, selection, and loaded layer. Node uses actual buffers and rays to verify exclusion of the former OSM building, aerial coordinates, DSM contact, a non-destructive extent, two window levels, central glazing, and opaque left/right façades.

```sh
python scripts/derive-sannae-office.py /path/osm.xml /path/official-map.html data/sannae-office.json
node scripts/inspect-sannae-context.ts assets data/sannae-context.json
blender -b -t 8 --python-exit-code 1 --python scripts/build-sannae-office.py -- out/sannae --render
python scripts/prepare-sannae-place.py out/sannae/grade.json src/sannae-office-place.json
node_modules/.bin/gltfpack -i out/sannae/sannae-office.glb -o assets/sannae-office.glb -cc -vp 16 -vn 10 -km
node --test tests/sannae-office.test.mjs
npm run build
CHROMIUM=/path/to/chromium SHOT_DIR=docs/renders node tests/browser-sannae-office.ts
```
