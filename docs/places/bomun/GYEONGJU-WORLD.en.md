# Gyeongju World and Draken × Mugunghwa-ho

[Source](GYEONGJU-WORLD.ko.md) · English · [日本語](GYEONGJU-WORLD.ja.md)

In the [Gyeongju Digital Twin](https://twin.gyeongju.rhee.life/), **Gyeongju World** shows the park in the same coordinate system as Bomun, and **Gyeongju World Main Gate** shows the entrance exterior. **Draken · Mugunghwa-ho** offers a fictional Mugunghwa-ho ride. It is not an imitation of official Gyeongju World or Korail services and does not claim that a real train can run on the coaster.

## What we built and the sources we used

- Ticket booths and entrance placement are tied to publicly mapped facilities within the [OSM park boundary](https://www.openstreetmap.org/way/132713406). We used [Christophe95’s photo from the east](https://commons.wikimedia.org/wiki/File:Entrance_of_Gyeongju_World_and_Draken.jpg) and [the opposite-side entrance photo](https://commons.wikimedia.org/wiki/File:Gyeongju_World_entrance.jpg). We modeled entrance volumes, columns, roof, and openings as 3D meshes, without using the photos as textures. The photos and maps date from different times, so recent facility changes, sign replacement, and surveyed interior or exterior dimensions cannot be confirmed.
- The [official Gyeongju World guide](https://www.gjw.co.kr/images/contents/guidemap.pdf) establishes facility types and relative placement, not precise ground positions or metric heights. Footprints and walking paths came from attributed maps; any unmapped exterior was marked as estimated.
- We compared the 63 m height and two vertical drops in the [official Draken description](https://www.gjw.co.kr/Contents/eng_contents.php?cmsNo=ENGN100%2Fview%2F14) with [the track from a Ferris wheel](https://commons.wikimedia.org/wiki/File:Draken_(Gyeongju_World).jpg). XY comes from 20 connected mapped segments; Z and slope follow a separately authored visual model. We did not draw an arbitrary replacement where tags resemble ordinary railway tags. Unsurveyed height, banking, structural loads, and fastener dimensions are not treated as engineering design values.
- The train uses the original `.blend` from [Korail Twin `5d17fcc`](https://github.com/hslcrb/Korail-digital-twin_Mugunghwaho/tree/5d17fcc750de13e9c26a41fc16bc542ae1992541). Locomotive and passenger cars were exported as independently moving GLB objects and scaled for placement. We removed the Korail SVG gradient, set one dark navy (#102849), and converted the four side logos to actual faces. See the [rail source, SVG, and conversion record](DRAKEN-KORAIL.ko.md).

## From departure to return to the same platform

We reused the departure wait, boarded or empty departures, front/rear bogie interpolation, and closed-loop stopping from the [Everland T Express example](https://github.com/hslcrb/everland-resort-digital-twin/blob/main/docs/MUGUNGHWA-T-EXPRESS.ko.md), integrating them separately with the Gyeongju World coordinates. No wooden coaster assets or fictional Everland return track were brought over.

```mermaid
flowchart LR
  P["경주월드 · 같은 도시 장면"] --> D["드라켄 승강장 선택"]
  D --> L["원본 열차 GLB를 같은 출처에서 1회 로드"]
  L --> W["정차"]
  W --> C["탑승 또는 빈 열차 출발 · 4초"]
  C --> R["폐곡선 1바퀴"]
  R --> A["같은 승강장 복귀"]
  A --> W
  R -.-> V["운전석 · 3인칭 · 지도 시점 전환"]
  classDef park fill:#16485c,color:#fff,stroke:#71c5dd
  classDef motion fill:#633822,color:#fff,stroke:#ffaa6a
  class P,D,L park
  class W,C,R,A,V motion
```

The diagram follows the city scene to the Draken platform and a single same-origin train GLB load. The train waits, then departs with or without a rider after four seconds, runs one closed loop and stops back at the same platform. Cab, chase, and map views can be selected en route.

The web animation uses the same Blender-exported points and rail cross-section up vectors as the track. We sample front and rear bogies at different distances and combine the direction between them with the cross-section to orient the train. The endpoint is not stored again as a duplicate of the start. Distance wraps, so the final position stays consistent even with browser frame drops. The scaled-down train is fictional. Axle loads, real wheel/coaster gauge compatibility, and all possible interferences were not engineered or verified.

The park GLB loads after the initial city draw. Train GLB and path JSON are fetched only when first entering the platform, so visitors to the city alone do not download them. Bundling the path into entry JS increased initial gzip transfer, so the build now outputs the same JSON as a separate file. The train continues when switching to map view; on stopping, continuous rendering ends and returns to input-driven rendering. Existing private Access settings were unchanged.

## One Blender file and web deployment

The unified source allows editing the park, nearby roads, and buildings in place. It uses existing DSM terrain without a cover plate under the park boundary. The locomotive and cars are separate in the **City · Draken × Mugunghwaho** collection. The Blender timeline’s Docked, Departure, and Same station markers keyframe the same run duration and acceleration/deceleration as the browser.

GitHub’s `models/world-source` holds contiguous byte chunks of the same file to fit upload limits. The command below verifies the size and SHA-256 of every part and the final SHA-256 before opening the single file.

```sh
python scripts/reassemble-world-blend.py out/gyeongju-world.blend
blender out/gyeongju-world.blend
npm test
npm run build
```

## Scope and measured results

| Item | Result |
| --- | --- |
| Public map data extracted for the park | 165 lines/polygons and 11 public points |
| Park geometry authored in Blender | Outlines of 24 buildings plus one at the entrance, 43 facility footprints, two water bodies, 68 internal paths, and three sketches based solely on guide positions |
| Draken track | 20 public mapped segments, about 798.1 m in the original plan; 874 Blender path points over about 954.3 m with visual elevation and banking |
| Transferred files | Park GLB 1,087,792 B; train GLB 668,880 B; path JSON 56,390 B |
| Unified source | 47,775,293 B, 1,334 objects, and 21 top-level collections. Reassembled 21 parts and reopened in Blender 4.3.2. |
| Departure and return | Blender frame 1 resting, frame 270 moving, and both vehicles back in exactly the same place at final frame 1075 (within 0.1 mm). |
| Initial JS | Prototype with inline route 197.38 kB gzip → 174.79 kB gzip with route requested at boarding. Compressed size, not measured LCP. |

See the [source and facility comparison](../../data/GYEONGJU-WORLD-SOURCES.ko.md) for 26 official guide entries, evidence from 2018 and 2024 photos, and facilities without exact outlines. One OSM building outline covered the entrance and blocked walking space; we retained just its map outline and authored a separate gate with the ticket windows and circulation visible in photos. We separated the teal plaza, asymmetric teal dome and square tower, red stars above gray columns, doors, and awnings and compared photos with renders again. To match track photos better, we adjusted orange rails and brown supports separately. Vertical sections and missing current facility details remain estimates.

![Blender main gate: flat teal plaza, ticket approach, and round dome on the right](../../renders/gyeongju-world-gate.jpg)

![Draken in Blender, with orange rails and brown supports](../../renders/gyeongju-world-draken.jpg)

![Dark navy Korail logo geometry on both sides of the original train in Blender](../../renders/draken-korail-train.jpg)

### Verified web views

| Draken chase view | Camera inside the actual cab mesh | 390 px touch view |
| --- | --- | --- |
| ![Fictional train following the same rail through a vertical section](../../renders/draken-ride-chase.jpg) | ![Orange rails through the windscreen](../../renders/draken-ride-cab.jpg) | ![Fictional train with touch controls](../../renders/draken-ride-mobile.jpg) |

All 38 Node tests and TypeScript/Vite production build passed. Chromium at 1280 px verified the gate, platform boarding, four-second wait, first-person/third-person/map switching, one-loop stop and reboarding on the same WebGL canvas. At 390 px with touch emulation, we checked empty departure and return to chase and map views, not a physical phone. At both widths, there were zero ride requests before viewing the entrance and one request each for train GLB and route JSON after reaching the platform. We reassembled the larger city scene and confirmed underground-road collections and four actual Korail meshes.

For closer views of later rails, stone portals, and dragon sculptures, see [Draken exterior mesh refinement](DRAKEN-EXTERIOR.ko.md). The table above records the first park implementation.
