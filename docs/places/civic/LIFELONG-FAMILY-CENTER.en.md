# Gyeongju Lifelong Learning and Family Center exterior · B16

[Source](LIFELONG-FAMILY-CENTER.ko.md) · English · [日本語](LIFELONG-FAMILY-CENTER.ja.md)

The addition is limited to the **main building at 87 Bukseong-ro, Bukbu-dong, Gyeongju**. It is not the former facility in Sajeong-dong or the separately operated Seorabeol Cultural Hall. Hwangseong Park, the stadium and Gyeongju Eupseong were unchanged.

## Exterior features from photographs

The model includes the U-shaped two-story building, recessed central entrance, light stone pillars and white railings, reddish-brown brick and glazing, the two circular ornaments in the photographs, raised interlocking roof tiles and ridge lines, the central eaves and the fixed sign “평생학습가족관”. Every window and door is an opaque closed surface. No roads were added apart from the small forecourt surface against the elevation. Facility operation, interiors or basements, residents and learners, access and parking, temporary banners and event installations were excluded.

## Sources

- The city's [center history](https://search.gyeongju.go.kr/gjlll/learning/html.do?menu_idx=2) and [official location](https://www.gyeongju.go.kr/gjlll/learning/html.do?menu_idx=4) identify the new building and its current address.
- The [city's municipal report](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1335&parm_bod_uid=127105&step=258) identifies the former Gyeongju Girls' Middle School site in Bukbu-dong, the two above-ground stories and the traditional interlocking roof tiles. Its gross floor area is not a model dimension.
- [Page 123 of Gyeongju’s IAEC presentation](https://www.edcities.org/wp-content/uploads/2022/11/Workshop-Presentation-file-Innovation.pdf#page=123) shows the two rooflines, eaves, pillars, railings and central sign from the forecourt. Photography was not copied or embedded as pixels or textures.
- We cross-checked the U-shaped perimeter and orientation of the public southern facade using the [OpenStreetMap geometry](https://www.openstreetmap.org/way/1167508592) and Esri World Imagery z18. OSM data © OpenStreetMap contributors. Height, tile spacing and exterior detailing are observational estimates, not field measurements.

## Grounding and proxy handling

Grounding uses actual Three.js raycasts on terrainland in the active downtown `city-detail.glb`. The world-kilometer origin and locally meter-scaled mesh are separate nodes.

The original downtown mesh has OSM owner 1167508592 for this main building. While the new exterior is active, **only the 22 triangles belonging to that owner** are separated. The build does not ship fixed face indices: it reidentifies them by position, elevation and material from its actual city-detail.glb. Success requires unique matches for all 16 wall faces across eight sides and six roof faces. If even one face belongs to another layer’s owner, or the city GLB hash, format or face count differs, both the new exterior and the proxy change stay inactive. Existing roads, terrain and the remaining index order are unchanged. Removing the active layer restores the original index object. There is no rectangular clipping.

## Checks

- Actual Meshopt GLB versus the active DSM: 592 podium and column samples at −0.160 to −0.080 m, 340 forecourt samples at +0.043 m. Zero collision samples against roads or other buildings. Only the exact owner faces of the existing proxy overlapped the new shell, with zero other owners. Four roof ridges and eight opaque facade points were checked.
- Exact substitution, collisions, incorrect hashes, invalid data and restoration on unload passed. The world GLB is separate from its editable Blender source; the review studio `.blend` uses real existing terrain and roads only as render backdrops. It includes a 1450×960 Cycles front view and front close-up.

- The final compressed GLB contains 2,020,656 bytes, 64 meshes and 195,090 triangles.

[Round 16 editable Blender source](../../../models/gyeongju-night-facilities-16.blend). The default viewer loads two views: the entire Bukseong-ro main building and the visible awning and sign. Replacement occurs only when the 22 exact shell faces are verified in the current checkout. A difference in SHA, owner or loading retains the existing city.

![Chromium view of the Bukbu-dong main building in the existing downtown scene](../../renders/gyeongju-lifelong-family-browser.jpg)
