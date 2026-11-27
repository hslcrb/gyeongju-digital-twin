# Central Gyeongju to Gampo Harbor: the connecting corridor

[Source](GAMPO-CORRIDOR.ko.md) · English · [日本語](GAMPO-CORRIDOR.ja.md)

The [Blender overview](../../renders/previews/gampo-corridor-preview.jpg) is a single **map visualization** from near Hwangridan-gil through downtown roads, mountains and intervening villages, to the east coast near Gampo Harbor. It is added over existing regional terrain and does not replace the harbor close-up. This branch does not change the viewer or domain.

## What was verified

- A chain of 115 OSM segments directly joins the selected endpoints. Its map-coordinate length is 38,245 m, of which 34,280 m were verified as way members of [OSM National Route 4 relation 10727386](https://www.openstreetmap.org/relation/10727386), version 225. Membership was not inferred from artery or route-like tags.
- The parent citywide input ended 741 m from the harbor reference. A [targeted eastern road extract](https://api.openstreetmap.org/api/0.6/map?bbox=129.475,35.777,129.516,35.807) completed the input, with tags and nodes verified from the same source. The connecting stretch has a separate color. Ways outside the relation were not used as evidence of Route 4 even if similarly numbered.
- Candidate connections were identified from the parent alignment and new coordinates; selected way node arrays came from the current OSM API. Each seam must have both identical coordinates and the same OSM node ID. Lines that merely cross are not joined and endpoints are not connected by invented straight segments. Existing location pins are 32.8 m and 38.2 m from the two actual endpoints; the table distinguishes them.
- *City/harbor links (teal), relation-verified national-road pavement (orange), and bridge-tagged ways (yellow)* are separate. The bridge count of 20 is the number of *mapped way segments*, not physical structures. Width and height are illustrative, not surveyed.
- Tohamsan Tunnel is mapped one way along OSM way 794806129. Instead of drawing a surface road, violet rings mark both ends. The gap in the aerial view is deliberate; the map node chain continues through it. No tunnel cross-section, interior, underground elevations, or entrance operation is modeled.
- Eight rings mark the place-name points Singye-ri, Beomgok-ri, Janghang-ri, Eoil-ri, Munmudaewang-myeon, Paljo-ri, Jeonchon-ri, and Gampo-eup, not administrative boundaries or buildings.

| Map endpoint | OSM way and node | Longitude and latitude (OSM node) | Gyeongju scene X / north m |
| --- | --- | --- | --- |
| Downtown, near Hwangridan-gil | [1481128761](https://www.openstreetmap.org/way/1481128761) / [13584911878](https://www.openstreetmap.org/node/13584911878) | 129.210011°E, 35.8361113°N | −89.3 / 456.9 |
| Near Gampo Harbor | [1160838188](https://www.openstreetmap.org/way/1160838188) / [10796841922](https://www.openstreetmap.org/node/10796841922) | 129.5027833°E, 35.8058594°N | 26333.8 / −2905.1 |

**This is not navigation, travel-direction or time guidance, current accessibility, construction or disaster detours, road dimensions or signs, speed limits, or safety advice.** The graph selects mapped links and does not solve one-way or turning constraints. Use up-to-date official guidance on site. It does not reproduce every intervening building, village, or parcel.

## Sources and licenses

- [OpenStreetMap / ODbL 1.0](https://www.openstreetmap.org/copyright): parent Geofabrik snapshot 2026-11-23, Route 4 relation and eastern map/way replies obtained 2026-11-26 KST, and [Overpass](https://overpass.kumi.systems/api/interpreter) place-name points. The Overpass timestamp **2026-06-01 08:52:28 UTC** applies to place names only, not November conditions. data/gampo-corridor-osm.odbl.json.gz contains the processed map, ODbL 1.0, and source checksums. Provide OSM attribution and access to the processed ODbL data when sharing.
- [Copernicus DEM GLO-30](https://registry.opendata.aws/copernicus-dem/) reuses the regional 250 m samples to fit terrain elevations. No separate elevation, bathymetry, or deck survey. Do not distribute the DEM and ODbL snapshots as a combined dataset.
- The [city notice on opening National Route 4 between Gyeongju and Gampo](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=423&pageNo=832&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=74167&parm_mnu_uid=0&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchSDate=1960-01-01&srchKeyword=&srchOrder=&srchVoteType=1&step=258) and [Munmudaewang-myeon city page](https://gyeongju.go.kr/village/yangbuk/page.do?mnu_uid=447) cross-check regional relationships. No city maps, photos, or third-party sources were republished.

produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

## Reproduction and verification

```sh
# 이미 저장된 두 입력 스냅샷을 사용. Blender 4.3.2와 저장소 lockfile 기준.
npm ci
mkdir -p out/corridor
blender -b --factory-startup --python-exit-code 1 --python scripts/build-gampo-corridor.py -- data out/corridor --render
cp out/corridor/gampo-corridor.blend models/
npx --no-install gltfpack -i out/corridor/gampo-corridor.glb -o assets/gampo-corridor.glb -cc -vpf -vn 12 -kn -km
npm test
```

To reacquire source data, use OSM relation/10727386.json, the eastern map XML above, the result of scripts/gampo-corridor-places.overpass, and base data/gyeongju-scene.json.gz. Pass only the base scene, relation JSON, and eastern XML to prepare-gampo-corridor.py to get a CSV of way IDs still needing metadata. Retrieve them with [OSM ways.json](https://wiki.openstreetmap.org/wiki/API_v0.6#Multi_fetch:_GET_/api/0.6/[nodes%7Cways%7Crelations]?#multi_fetch); add the output directory, Overpass JSON, and ways JSON after those same three paths to create the snapshot. Relation or node mismatches stop the process rather than adding invented joins.

- Blender 1600×900 overview visual check: actual surface roads to the east, original mountainous DSM, and tunnel gap with two violet endpoints.
- Actual file: gltfpack 0.25.0 / 48,848 B / 15 meshes and 4,138 triangles / SHA-256 e573c07aacd256617551eb223649ddbbb1c2bb4a8d8e00aee23f5d9dccef29ee.
- Three.js 0.180.0 GLTFLoader + MeshoptDecoder decoded the file; all input nodes and coordinates were checked for continuity. Initial loading and place choice are checked during viewer integration.

## Viewer integration contract

Blender/GLB coordinates, horizontal scale, and 2× heights match the regional model. In Three.js east is +X, north −Z, up +Y, and one unit is 1 km. Elevations use the regional interpolation formula. The GLB **adds to the regional model** without replacing existing ground and contains no render terrain. It loads only while active through the same origin and Access-protected address; changing place hides it. The cutaway terrain in the image is only for the Blender overview.
