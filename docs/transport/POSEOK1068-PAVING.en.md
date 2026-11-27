# Hwangnidan-gil paving on Poseok-ro 1068beon-gil

[한국어](POSEOK1068-PAVING.ko.md) · [日本語](POSEOK1068-PAVING.ja.md) · [Documentation](../README.md)

This is an **18.0 × 3.99 model-metre bay of 890 actual Blender paving meshes**, not a replacement for the asphalt on the main Poseok-ro.

![Main road, side street and raised mesh cross-section](../renders/poseok1068-paving-layout.svg)

The [city notice and original image](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&parm_bod_uid=239731&step=258) were published on July 4, 2022. The image EXIF dates it July 1 at 129.2101555°E, 35.8363651°N, near [OSM way 912631944](https://www.openstreetmap.org/way/912631944). Dark irregular units, pale joints, and yellow edge paint are visible. The image cannot establish the physical construction method, surveyed dimensions, complete extent, or present condition. The [city project plan](https://gyeongju.go.kr/news/page.do?mnu_uid=1334&parm_bod_uid=173817&step=258) distinguishes the 700 m main road from surrounding side streets. A [November 22, 2026 field photograph](https://m.ekn.kr/view.php?key=20261124028043812) shows a different treatment on the main road: asphalt, curbs, and rectangular sidewalk blocks. No reference images are embedded or redistributed.

Sixteen staggered rows with beveled edges and per-unit tint share a single stone batch; joint bed and paint bring the total to four draw groups. The packed GLB is about 504 KiB without any textures. 7,421 points checked the four original asphalt faces under the bay; a test decodes the production GLB and checks every rendered position is inside the fitted bay and about 8–34 model millimetres above the host. The visible terrain, road and buildings are not replaced. The inlay stays hidden until all five road tiles are visible and the required SHA-256 revisions match. Walking and flight still use the underlying surfaces.

| Before | After |
| --- | --- |
| ![Original road](../renders/poseok1068-paving-before.jpg) | ![Paving geometry](../renders/poseok1068-paving-after.jpg) |

[Low-angle render](../renders/poseok1068-paving-close.jpg) · [Editable Blender](../../models/poseok1068-paving.blend) · [Runtime GLB](../../assets/poseok1068-paving.glb) · [Development notes](../devlog/milestones/POSEOK1068-PAVING.en.md)

[Actual locally built scene in Chromium](../renders/poseok1068-paving-browser.jpg)
