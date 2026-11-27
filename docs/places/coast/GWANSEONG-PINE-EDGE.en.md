# Gwanseong Pine Grove Beach: seaward pines and sand edge

[Source](GWANSEONG-PINE-EDGE.ko.md) · English · [日本語](GWANSEONG-PINE-EDGE.ja.md)

At the northern end of Gwanseong Pine Grove Beach, Yangnam-myeon, we built Blender meshes for part of the visible black-pine canopy and a thin landward strip of the existing beach. This is not a rebuild of the East Sea. No new paths, facilities, campground operations, or access permissions were modeled. This is neither the whole pine grove nor a tree inventory.

## Official sources, maps and aerial evidence

- The [official Gyeongju tourism listing](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=264&mnu_uid=4715), its side and coastal photos and location data, and the [city’s themed pine-path notice](https://search.gyeongju.go.kr/news/page.do?mnu_uid=1340&parm_bod_uid=133130&step=258) establish the pine, sand and pebble landscape. The historical opening notice does not imply this model adds a path or states present access. Nearby camping and private facility use are separate.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. We compared [Gwanseong beach 568437409](https://www.openstreetmap.org/way/568437409), [mainland coast 1322778692](https://www.openstreetmap.org/way/1322778692), [road 1515184239](https://www.openstreetmap.org/way/1515184239), and [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 (x225335–225337/y103242–103244). Tall tree clusters behind the dunes guided the work; visible roads, access lines and roofs were extracted as exclusion masks. Original photos and tiles are not distributed.
- Work extents: x 21,749.66–21,843.10 m and northing y −18,832.48 to −18,725.43 m relative to project origin. Aerial canopy outline 1,964.98 m², existing inland sand 1,605.59 m². Minimum distance from mapped coastline to sand mesh 11.72 m and to candidate canopy polygons 34.40 m. Actual beach width, dune shape and height, and winds were not surveyed.

## Modeling and preservation

- Triangles were intersected on the original regional GLB’s Copernicus DSM to form a thin layer of dry sand and gravel. Edge colors blend with the DSM. The untouched water, waves and shoreline were not deleted or regenerated. 86 pebbles are separate closed shells; subtle sand height variations are visual. The original DSM and local East Sea sample in Blender are QA-only and excluded from the web GLB.
- 35 world positions for coastal pines based on observed distribution use 16 near/far pairs. Low asymmetric canopies, crooked trunks, separate branches, and bent near-view needles are meshes. The far silhouette is cheaper but uses the same roots and main branch positions. The underlying ground is not deleted. Leaf counts and per-tree coordinates, bearings and heights are not surveyed.
- Edge canopies were reduced or omitted so their projected size and rotation do not cross road, roof, parking and other exclusions. Existing `oryu-pine-strips-city.glb`, Gampo Nature, Yangnam columnar-joint overlook and Daewangam are unaffected. The regional ESA mask activates only in this narrow outline after both local GLB and regional canopy layer are ready.

## Reproduction and checks

`extract-gwanseong.py` → `extract-gwanseong-terrain.ts` → `build-gwanseong.py` → `pack-gwanseong.mts`. Official location metadata and minimal geometry are in `data/gwanseong-canopy.odbl.json`; place data and LOD in `src/gwanseong-*`. Walkways, share permissions and other deployment configuration are unchanged.

`GWANSEONG_REGIONAL_ASSETS=assets node --test tests/gwanseong-pine-edge.test.mjs` verifies 993 paired rays across two actual regional GLBs (terrain and East Sea) and new sand, each root's matrix, and clearance from road, shops and guards. Maximum sand rise +0.05284 m; minimum height above original water 7.2183 m; minimum sampled horizontal clearance from coast 11.904 m; minimum exclusion-boundary clearance with maximum canopy radius 0.3487 m. These measure scene fit, not real safety distance, water level or dunes. Two actual Cycles views and desktop/390 px Chromium checks at near/far views and forced failure were retained.

In Chromium, desktop and 390 px pine/sand views gave 4/12 (near/far), detailed grove 15/1, far view 0/16 without moving roots, regional return 0/0. The working 390 px load prepared the ESA mask; blocking the new GLB left the regional layer in place. Area-wide far sample count was 38,293 in both cases, so we do not claim existing trees were actually removed.

[Round 15 editable Blender](../../../models/gyeongju-night-facilities-15.blend)

![Verified portion of the public beach and grove edge in Blender Cycles](../../renders/gwanseong-cycles-overview.jpg)

[Actual web close-up of foliage and branches](../../renders/gwanseong-pines-browser.jpg) · [Same canopy at a distance](../../renders/gwanseong-browser-far.jpg). Surrounding terrain and waves remain as before.
