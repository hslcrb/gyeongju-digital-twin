# Gampo Central Road after opening: removing 12 orphan bridge side faces

[Gyeongju’s completion report](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1334&parm_bod_uid=310160&step=258) confirms the December 11, 2025 opening, the 3.97 km and 15 m project corridor from Jeonchon Junction to Oryu Beach, and repaving, slope work, and Songtaegyo construction on the final 730 m between the town office and the middle/high school junction. Ceremony photos document the opening, not the geometry of stripes or guardrails.

## Public evidence and limitations

- [City council session 287](https://gyeongju.go.kr/council/viewer/minutes.do?uid=10987) records 350 m already open, 180 m of retaining-wall work, and Songtaegyo replacement; [session 284](https://gyeongju.go.kr/council/viewer/minutes.do?uid=10850) also identifies the earlier 350 m, 385 m then remaining, and one bridge. These are project phases, not measurements to add together.
- The [seventh mayoral term plan, printed pages 162–163](https://www.gyeongju.go.kr/design/mayor/img/sub/7th_plan_down.pdf) uses 3.14 km then 0.83 km and different endpoint wording. The [2023 annotated aerial plan](https://cdn.kyongbuk.co.kr/news/photo/202301/2122227_561578_2349.jpg) distinguishes sections 2-1 (730 m) and 2-2 (135 m), the town office, and school. None of those red lines depicts surveyed as-built pavement edges or paint.
- The pinned November 24, 2026 OSM snapshot shows [south approach 1499253493](https://www.openstreetmap.org/way/1499253493) → [bridge 1499253494](https://www.openstreetmap.org/way/1499253494) → [north approach 182033522](https://www.openstreetmap.org/way/182033522), plus parallel bicycle bridge ways [1499891733](https://www.openstreetmap.org/way/1499891733) and [1499891735](https://www.openstreetmap.org/way/1499891735). The center is model E26,503.866 / N−2,526.364 m, roughly 129.50467°E, 35.80927°N. The bridge way is unnamed; Songtaegyo is a candidate identification, not a mapped name. Institutional addresses were search anchors, not new access points. © [OpenStreetMap contributors, ODbL](https://www.openstreetmap.org/copyright).
- This is separate from the National Route 4 Gampo approach. The 15 m is project width, not asphalt or sidewalk width. New paving color, markings, curbs, abutments, openings, and relative bicycle-span widths or heights require dated field evidence.

## Actual meshes and scope

The actual regional, Gampo, Gampo corridor, southeast roads, and marking GLBs were compared. At the modeled midpoint, Gampo’s closed asphalt is **8.891 model m**, and the old regional surface is **10.958 model m**. The current composition clips the old top when Gampo is active but does not clip bridge side meshes; six strips were left floating.

- Remove exactly faces **524–535** out of **586** in the [verified deployment index](../../data/gampo-central-edge-proof.json). Vite and browser check both real source byte hashes; the browser also checks all visible road tiles and all 36 original indices. If anything is missing or mismatched, preserve the original.
- Gampo pavement was continuous at 147 longitudinal and cross-road samples. The actual model gap to the detached sides is **1.723–2.183 m** in comparable sections, not the real bridge height or clearance.
- Gampo pavement, terrain, buildings, paint and bike spans were not remade. The rest of the regional mesh’s 574 side triangles, positions, colors, normals, and UVs are untouched. Runtime changes the index only and ships no supplemental GLB.
- The [editable review Blender](../../models/gampo-central-edge-review.blend) contains a local copy of actual Gampo surfaces and the separately switchable exact 12 faces. Lighting and neutral colors are only for comparison. Reproduce with the [face extractor](../../scripts/prove-gampo-central-edge.mts), [380-ray audit across five layers](../../scripts/audit-gampo-central.py), and [render script](../../scripts/render-gampo-central-edge.py); the render requires the Meshopt-expanded Gampo GLB. Three tests on the actual decoded assets verified the exact change, fallback, and rejection of mismatched hashes/indices.

| Matched Blender Cycles view | Before | After |
|---|---|---|
| Candidate bridge and original asphalt | ![Floating old side strips](../renders/gampo-central-edge-before.jpg) | ![Original pavement with orphan strips removed](../renders/gampo-central-edge-after.jpg) |

This verifies the opening record, candidate location, and digital composition issue. It does not reconstruct the full 730 m as opened or provide road engineering details.

![Schematic of orphaned edges from overlapping roads](../renders/gampo-bridge-layer-proof.svg)

[Dated sources and scope](GAMPO-CENTRAL-ROAD-EVIDENCE.en.md)
