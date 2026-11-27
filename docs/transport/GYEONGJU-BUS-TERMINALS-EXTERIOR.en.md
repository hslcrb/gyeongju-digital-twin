# Gyeongju’s two bus terminals: public exteriors of separate facilities

[Source](GYEONGJU-BUS-TERMINALS-EXTERIOR.ko.md) · English · [日本語](GYEONGJU-BUS-TERMINALS-EXTERIOR.ja.md)

Gyeongju Express Bus Terminal and Gyeongju Intercity Bus Terminal are not one stop across the street or a combined building. The [city transport addresses](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4836&wifiType=c) distinguish **Express: 2 Taejong-ro 685beon-gil** and **Intercity: 184 Gangbyeon-ro**. The [city’s 2026 report](https://search.gyeongju.go.kr/news/page.do?mnu_uid=1334&pageNo=26&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=312129&parm_mnu_uid=0&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&srchVoteType=-1&step=258) likewise distinguishes active facilities from delayed consolidation plans. The planned combined terminal is not modeled.

| Facility | Public sources and scope | Web place ID |
| --- | --- | --- |
| Express bus terminal | [OSM 1334007334](https://www.openstreetmap.org/way/1334007334), [official tourism guide](https://www.gyeongju.go.kr/tour_bak/page.do?mnu_uid=2382), [city site location map](https://www.gyeongju.go.kr/design/mayor2022/file/20240805_07.pdf#page=15), and [map imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206170/450310) confirm the southern main building and low northern roof return. No recent official front close-up was verified, so wall bands and openings are restrained approximations. The facility name uses original mesh text without copying the sign form or shop branding. | `busterminal` (existing links kept) |
| Intercity bus terminal | [OSM 1334007333](https://www.openstreetmap.org/way/1334007333), [city photo and 2022 public design project](https://www.gyeongju.go.kr/webzine/GJstory/vol154/html/sub1-4.html), and [west public plaza imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206168/450308) support the long white wall, blue front band, green flat roof, and plaza with circular paving motifs. Only the name is modeled in Hangul; government and corporate logos in the photos are excluded. | `intercity-bus-terminal` |

The two OSM locations are about 160 m apart. Original map outlines were preserved. Heights, openings, and paving detail dimensions are photo/map approximations, not surveys. No interior walls, offices or operational space, security fixtures, timetables, rear vehicle routes, boarding details, shops, or photos of people are modeled. Plaza depiction does not establish opening conditions or actual walking routes. Source photos and tiles are not included. OSM contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright).

## Ground contact and existing proxies

The urban ground triangles in `data/gyeongju-bus-terminal-context.json` set base and pavement heights. Original urban model, roads, and colliders were not modified. Separate mask data records matching original building ownership, length, and checksum. The 22 intercity faces (16 wall + 6 roof) and 25 express faces (18 wall + 7 roof), 47 total, are valid **only for the checked local baseline GLB**. Its SHA256 is `d845fc685b6bf06a3ec2df9a5eab2fa169f8995ec5c7f8da2d2ee12883a16486`. Applying the mask to different live bytes is not verified. If full SHA256 and per-node index order/hashes differ, do not guess a mask for the changed file. For other replacements using the same original, union target sets from original indices and filter once. This directory does not replace the production mask or original model.

## Combining both models’ face masks against the same original city asset

Deployment and Blender preparation read the current checkout’s `city-detail.glb` directly to check both terminals’ materials, wall and roof vertices, and actual face count. Prior test indices are not reused blindly. Gyochon and the terminals share some material nodes, so the union always comes from the unmodified original. With both overlays active, only 82 Gyochon plus 47 terminal faces, 129 total, are removed. If readiness fails or the browser’s actual city hash differs, the original buildings return. The center heights of 60 terrain triangles are cross-checked.

## Results and verification

- One [editable Blender file](../../models/gyeongju-night-facilities-09.blend) and one placed web GLB hold the two fronts in separate collections. The editing origin is in meters and records the world origin in `coordinate_origin_world_metres`. No preview ground, cameras, or lights in the web GLB.
- [Express Cycles](../renders/gyeongju-bus-terminals-exterior-express.jpg) · [Intercity Cycles](../renders/gyeongju-bus-terminals-exterior-intercity.jpg) · [Express Chromium](../renders/gyeongju-bus-terminals-exterior-express-browser.jpg) · [Intercity Chromium](../renders/gyeongju-bus-terminals-exterior-intercity-browser.jpg).
- Chromium checks rendered the new asset with the frozen local urban baseline. Images and masks do not verify a live deployment. Integration uses each place’s camera, not a new fit against the entire asset bounds.

```sh
node scripts/inspect-terminal-context.ts assets data/gyeongju-bus-terminal-context.json
python scripts/derive-terminal-proxy-candidates.py data/city-detail.json.gz data/gyeongju-scene.json.gz /tmp/terminal-owner.json
node scripts/derive-terminal-proxy-triangles.mjs assets/city-detail.glb /tmp/terminal-owner.json data/gyeongju-bus-terminal-proxy-triangles.json
blender -b --python-exit-code 1 --python scripts/build-gyeongju-bus-terminals.py -- /tmp/terminal --render
npx --no-install gltfpack -i /tmp/terminal/gyeongju-bus-terminals-exterior.glb -o assets/gyeongju-bus-terminals-exterior.glb -cc -noq -kn -km
node --test tests/gyeongju-bus-terminals-exterior.test.mjs
CHROMIUM=chromium SHOT_DIR=/tmp/terminal-web node tests/browser-gyeongju-bus-terminals-exterior.ts
```
