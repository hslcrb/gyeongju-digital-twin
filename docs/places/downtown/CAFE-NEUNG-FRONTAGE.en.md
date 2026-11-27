# Café Neung: the old Hwangnam bathhouse sign and a white entrance in one alley

[Source](CAFE-NEUNG-FRONTAGE.ko.md) · English · [日本語](CAFE-NEUNG-FRONTAGE.ja.md)

Rather than inserting a new shop on the main Hwangridan-gil street, we refined the existing frontage at **3 Poseok-ro 1068beon-gil**. The white entrance on the left and the old Hwangnamtang sign and closed door on the right are two parts of one building, not two buildings or businesses. The café interior, rooftop, and visitor entry are not implemented.

## Sources and placement

- [Gyeongju City’s Café Neung guide](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=26&mnu_uid=4812) says the old Hwangnamtang bathhouse was renovated and the sign kept. Official map directions use latitude 35.83646027015 and longitude 129.20995074699. The [city close-up](https://www.gyeongju.go.kr/upload/ckuploads/2020/20200124/739AF0B1B77F42FFB5B03CA4D90E1F98.jpg) shows the older lettering, teal frame, and steam motif.
- The [Korea Tourism Organization’s public front photo](https://tong.visitkorea.or.kr/cms/resource/40/2903540_image2_1.jpg) shows the left white entrance and right sign in one view. The [2023 street reference](https://www.bizno.net/article/1041767771) and [2019 photo reference](https://alnnohibi.exblog.jp/239971983/) also show the white entrance, dark brick, light columns, and timber. We chose recurring permanent features and omitted changing banners, sidewalk signs, vehicles, pots, and people. No source photos are included.
- [OSM building 1480931707](https://www.openstreetmap.org/way/1480931707) and [Poseok-ro 1068beon-gil 912631944](https://www.openstreetmap.org/way/912631944) were checked against the current release building wall and central-road GLBs. Two points spanning 19.032 m in the actual frontage determined orientation; only 18.64 m inside the two corners was changed. The official pin identifies the place, not the surveyed positions of doors. OSM portion © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright).

## Modeling and revisions

1. A narrow photo initially left open the possibility that the Hwangnamtang plaque was on the side wall. A full photo established both door locations. Black raised Hangul and the steam curve in its bright teal frame are separate meshes; no photographed lettering was copied. The white entrance’s mound motif and English lettering were reconstructed; type and dimensions are approximate.
2. Reddish-brown brick is staggered in several shades against a mortar backing. Capitals, trim bands, wood rafters, and tile channels use real mesh rather than texture images. New tiles are only one front-eave row deep. Rear and side roofs, the mapped building, and neighboring shop remain.
3. The two recessed panes and handles at the white entrance are separate meshes. The glazing is opaque behind, with no connected interior. There is also a closed panel beneath the Hwangnamtang sign. No undocumented interior or rooftop was added.
4. The first comparison camera was set too far back for a wide shot and only saw the opposite wall. We moved it into the alley without changing its width. Both renders use the same orthographic camera inside the alley and the same light; the web place camera sits 7.55 m out from the frontage.

| Existing urban host | With detailed frontage |
| --- | --- |
| ![Alley facade in the original urban model](../../renders/cafe-neung-public-before.jpg) | ![Café Neung entrance and old Hwangnamtang sign on the right](../../renders/cafe-neung-public-after.jpg) |

## Checks and reproduction

- Final Meshopt GLB: **394,112 bytes**, 48 meshes, zero images. We reopened the [editable source](../../../models/cafe-neung-frontage.blend) in Blender 4.3.2 and verified it needs no external model, font, or photo links.
- Seven released city-wall points match the local reference plane within 5 mm. The actual GLBs supplied 42 nearby candidate base-road triangles and 22 central physical-road triangles, compared in XY with the padded frontage bounds of 18.96 × 1.59 m. Zero intersections. Independent rays checked opaque glazing and whether the two doors hit different surfaces. This does not verify the entire sidewalk, rear roof, or business status.
- This shell does not erase the host wall, so the original remains when detail is unavailable. The viewer registers only the verified exact city, central-road, and frontage GLB versions. The front stays hidden before the host loads; the Blender world assembly hides the reference collection if the same host combination is missing or changed.
- The Cycles comparison uses actual project urban triangles for ground and surrounding walls. It does not mean every photographed detail was measured.

1. For urban samples, pass the assets directory, data/cafe-neung-plan.json, and the output JSON to **scripts/sample-cafe-neung-context.ts**, in that order.
2. In Blender batch mode, **scripts/build-cafe-neung.py** takes the plan JSON, output directory, and NotoSansCJK-Regular.ttc. Web packing uses gltfpack **-c -kn -km -ke -vpf -vp 20**.
3. Pass Blender output, the city samples JSON, and render directory to **scripts/render-cafe-neung-matched.py**. Recheck the Blender file with **scripts/verify-cafe-neung-native.py** and the GLB and city with **node --test tests/cafe-neung-frontage.test.mjs**.
