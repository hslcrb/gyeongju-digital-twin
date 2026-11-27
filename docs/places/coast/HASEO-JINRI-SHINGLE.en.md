# Haseo Jinri Beach: building the dry shingle and sand strip

[Source](HASEO-JINRI-SHINGLE.ko.md) · English · [日本語](HASEO-JINRI-SHINGLE.ja.md)

We built Blender meshes for sand, rounded pebbles and low grass on one inland patch of public Jinri Beach between Haseo Port and Haseocheon Stream in Yangnam. It is separate from the fan-shaped columnar joints, Gwanseong Pine Grove, Bonggil, Oryu and Jeonchon. The port, breakwater, Mulbit Sarang Bridge, camping and shops, roads, new trails and water access, shoreline and waves are out of scope.

## Evidence and scope

- [Gyeongju’s Mulbit Sarang Trail and Jinri Beach guide](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4677) and [its actual beach photo](https://www.gyeongju.go.kr/design/tour2019/img/sub/tMonth_2023/20230629_6.jpg) show pebbles and a low green strip mixed into dry sand, between the port and stream. The [Korea Tourism Organization’s Haseo Port guide](https://korean.visitkorea.or.kr/detail/ms_detail.do?cotid=a2fcf3e3-39c7-44c8-ab24-d10ef0b5ea94) also notes nearby mixed shingle and sand. Tents, people and facilities seen in photos were not reproduced.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. The mapped [mainland coast 1322778692](https://www.openstreetmap.org/way/1322778692), [Haseocheon 40049034](https://www.openstreetmap.org/way/40049034), and access ways [1513549846](https://www.openstreetmap.org/way/1513549846) and [1513549849](https://www.openstreetmap.org/way/1513549849) bound the context from outside. The dry perimeter and low-grass locations were fitted against [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 x225346–225348/y103227–103229. The beach polygon is not in OSM and is not represented as OSM data. Color and object placement are approximate from photos and imagery.
- The narrow selection covers approximately 7,111.10 m², with three photo-based low-grass patches totaling about 937.14 m². Work box x 23,012.31–23,127.05 m, northing y −17,054.58 to −16,931.09 m. Minimum separation from the mapped shoreline to selected sand is 24.48 m; from Haseocheon’s mapped line, 148.76 m. Current tides, wet boundaries, grain distribution and facility use were not measured. Photos and tiles are not distributed.

## Implementation and preservation

- The original regional Copernicus DSM triangles were subdivided to receive the sand surface. Edges fade into the original vertex colors. Live ground cover blends into the same ground via vertex colors, with 166 low leaf tufts and no overlapping floor. Leaf heights and distribution are photo-inspired staging, not species samples.
- To represent a varied shingle band, we built 514 closed pebble shells differing in size and flatness rather than scattering identical beads. Small stones cluster more densely only where bands appear in aerial imagery. Elsewhere the placement is representative and does not claim individual locations.
- Original regional terrain, water plane, animated waves and shader, port, columnar joints and other coastal GLBs were not changed. The actual DSM and original water visible in Blender are for comparison and excluded from the web GLB. The site adds place metadata and a Meshopt ground model. If the model fails to load, the city and sea remain.

## Reproduction and real checks

`extract-haseo.py` (minimal OSM and aerial outline) → `extract-haseo-terrain.ts` (DSM and East Sea from the original GLB) → `build-haseo-jinri.py` (editable Blender and two Cycles views) → `pack-haseo-jinri.mts` (vertex Meshopt and quantization). Original photos and tiles are not distributed.

`HASEO_REGIONAL_ASSETS=assets node --test tests/haseo-jinri-shingle.test.mjs` cast 1,831 paired rays against original DSM/water and the new surface. Maximum visible change +0.03854 m, minimum gap above the original East Sea plane 4.575 m, minimum sampled distances to the coastline 25.249 m and Haseocheon 150.034 m. These are scene units, not surveyed ground or tide. Tests check that 514 pebble shells are preserved and do not overlap seven other coastal GLBs. Two real Cycles views and actual browser captures, including mobile, are retained.

[Round 16 editable source](../../../models/gyeongju-night-facilities-16.blend) · [Actual desktop and 390 px Chromium](../../renders/haseo-jinri-web-overview.jpg). Yangnam’s fan-shaped joints and Gwanseong Pine Grove remain separate views. If the new GLB request is rejected, original regional ground and the East Sea remain visible.
