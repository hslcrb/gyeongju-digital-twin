# Hwangnidan-gil: main Poseok-ro sidewalk and curb

[한국어](POSEOK-MAIN-SIDEWALK.ko.md) · [日本語](POSEOK-MAIN-SIDEWALK.ja.md) · [Documentation](../README.md)

This **11.0 × 2.84 model-metre** bay on the west sidewalk near 1089 Poseok-ro includes **744 rectangular paving blocks**, 18 light stone curb units, and a separate gutter strip. Existing asphalt and lane markings are unchanged. It is not the [irregular 1068beon-gil paving](POSEOK1068-PAVING.en.md).

- The [November 22, 2026 field photographs](https://m.ekn.kr/view.php?key=20261124028043812) show dark blocks next to a light curb and distinct asphalt. A [street-level video with the 1089 address](https://www.youtube.com/watch?v=IWLwEGdhsm8) and [OSM way 1000945164](https://www.openstreetmap.org/way/1000945164) help anchor the bay. No original images were copied. Exact sidewalk dimensions and drainage construction remain approximate.
- The [city works plan](https://gyeongju.go.kr/news/page.do?mnu_uid=1334&parm_bod_uid=173817&step=258) distinguishes the main-road sidewalks from replacing pavement in side streets. The photographed curb was not extrapolated to both sides.
- Two original asphalt faces and 4,551 probes checked support and clearance. The 214,824-byte Meshopt GLB has four draw groups and no image textures.

## 11.27★ Development notes

A render alone could not prove that the curb's grade reached the walking system. The first packed GLB wrapped the support in a quantization parent, leaving the visible model correct but the walk test at the old asphalt height. We bound only the explicitly named low-poly support and tested that walking rises by 0.105 model metres on the sidewalk, stays unchanged in the asphalt lane and returns to baseline when the bay is disabled. The hundreds of pavers are never queried for collisions. An exact host and model hash gate keeps the inlay off stale versions.

| Before | After |
| --- | --- |
| ![Original Poseok-ro](../renders/poseok-main-sidewalk-before.jpg) | ![Rectangular blocks and curb](../renders/poseok-main-sidewalk-after.jpg) |

[Low-angle view](../renders/poseok-main-sidewalk-close.jpg) · [Local Chromium](../renders/poseok-main-sidewalk-browser.jpg) · [Editable Blender](../../models/poseok-main-sidewalk.blend) · [Runtime GLB](../../assets/poseok-main-sidewalk.glb)

```mermaid
flowchart LR
 A["Existing asphalt"] --- D["Lower gutter"] --- C["Stone curb"] --- P["Paving blocks"]
 P -. "Walk only on" .-> W["Low-poly support"]
```
