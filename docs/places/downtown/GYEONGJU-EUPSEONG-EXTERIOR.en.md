# Gyeongju Eupseong: Hyangilmun and part of the east wall

[Source](GYEONGJU-EUPSEONG-EXTERIOR.ko.md) · English · [日本語](GYEONGJU-EUPSEONG-EXTERIOR.ja.md)

The model is not a hypothetical fortress with all four historic gates reconstructed. It depicts **Hyangilmun, the east gate restored in 2018**, as seen in downtown Gyeongju today, plus short adjoining east wall sections and the low outer barbican stone walls. The Korea Heritage Service and city say about 50m of the old east wall remained and that rehabilitation of Hyangilmun and 324m of east wall was completed in 2018. The model does not represent all of that length or distinguish new and old stone block by block. OSM's separately marked excavation and planned future restoration sites are not included.

Curved tiled roofs, red wooden columns and blue-green and ochre dancheong patterns are separate surface meshes. The plaque in the city's official photo reads **門日向** from left to right; original letter meshes replace photographic copying. The gray-brown granite arch and front black brick parapet are separately editable. A plain opaque exterior closure inside the arch avoids claims about actual open or closed conditions. There is no walking route, gate operation, interior tour, connection to facilities atop the walls or full historical reconstruction.

## Sources and scope

- [Gyeongju tourism: Gyeongju Eupseong](https://www.gyeongju.go.kr/tour/page.do?chaNo=3269&cmd=2&mnu_uid=4798), [English itinerary with the city's public front photo](https://www.gyeongju.go.kr/tour/eng/page.do?mnu_uid=2763) and [National Heritage digital service](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1333700960000&ctptUid=13898859674283300719) provide restoration dates, exterior and shape evidence. [Public Korea Heritage Agency material](https://www.kh.or.kr/brd/board/715/L/menu/373?bbIdx=117583&brdType=R) corroborates the 2018 completion.
- Checked orientation and extent using [OSM gatehouse 1136622202](https://www.openstreetmap.org/way/1136622202), [east wall 1136622197](https://www.openstreetmap.org/way/1136622197), [outer stone walls 1136622199](https://www.openstreetmap.org/way/1136622199) and [1136622200](https://www.openstreetmap.org/way/1136622200), and [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 aerial imagery. © OpenStreetMap contributors.
- Wall height, stone size and color, lettering, dancheong repetition and tile curvature are render approximations interpreted from photos. Junction widths and heights were not surveyed. Original photographs and aerial imagery were not redistributed or embedded as GLB textures. OSM [fortress excavation site 1167540449](https://www.openstreetmap.org/way/1167540449) is a different area.

## Actual urban terrain and proxy

- WGS84 center 35.847237, 129.213617; 235.9221m east and 1694.2771m north of the project origin. Urban DSM display height is 85.4351m. Given the viewer's existing 2× vertical scale, Place elevation is 42.7175m. It is not a published real-world elevation.
- Each wall obtains pointwise heights from the downtown detail DSM and extends slightly under the mound for ground contact. Existing terrain is unchanged. Walls end short to avoid covering the curved road to the south or road to the east. No new roads or paths were added. The minimum between representative source vertices and the side-road centerline was about 10.3m (OSM 42436119), not a surveyed road width.
- `city-detail.glb` contains the generic OSM building 1136622202 that overlaps the new asset. Comparing production binary vertices, heights and materials with nearby OSM ownership candidates established ownership of **16 wall + 6 roof triangles**. Adjacent wall and roof vertices were also checked. Extent `[.2298,-1.7026,.2426,-1.6835]` fully contains only those 22 faces and no partial triangles. This is verified only for the current GLB; do not reuse face indices for another SHA. See SHA, verified proxy face count, neighboring candidates and mask in `data/eupseong-proxy-triangles.json`.
- Re-derive from original city inputs with `scripts/derive-eupseong-proxy-candidates.py data/city-detail.json.gz data/gyeongju-scene.json.gz <candidate-output>` and `node scripts/derive-eupseong-proxy-triangles.mjs assets/city-detail.glb <candidate-output> <verification-output>`. Local building candidates are temporary only. Only the building proxy is masked; road, park and terrain GLBs are left intact.

## Production and verification

Place key `gyeongju-eupseong`, focus `gyeongju-eupseong-focus`. Distribution file: `assets/gyeongju-eupseong-exterior.glb`; editable source: `out/native/gyeongju-eupseong-exterior.blend`. From the [Noto Serif CJK Bold](https://github.com/notofonts/noto-cjk) system font, `pyftsubset ... --font-number=1 --text=門日向 --output-file=plaque.otf` isolates the characters passed through the builder's `--plaque-font`. No font file is distributed, only converted letter meshes.

`node --test tests/gyeongju-eupseong-exterior.test.mjs` checks actual Three.js Meshopt loading, building position, exterior arch closure, 24 ground contacts on the actual urban DSM across three short wall sections, proxy binary and vertex-index checksums, and that only the intended 22 faces are removed. Use `EUPSEONG_PROJECT_CITY` if the city-detail GLB is elsewhere. Cycles backgrounds are for QA and sample only city terrain heights, not the actual surroundings or buildings.

| Hyangilmun | Part of the east wall and barbican |
|---|---|
| ![Hyangilmun front oblique render](../../renders/gyeongju-eupseong-hyangilmun.jpg) | ![East wall and Hyangilmun from above and to the side](../../renders/gyeongju-eupseong-east-wall.jpg) |

[Editable Blender original, iteration 11](../../../models/night11-full/README.md). The deployed integration does not apply a broad rectangular mask. It re-identifies Hyangilmun's 22 owned faces in the actual checked-out city file and adds them to the exact face replacement at the existing two sites. Prior rectangle verification remains as independent evidence that no other buildings lie in that extent. If downtown GLB or Hyangilmun is missing, or baseline file verification fails, keep the original model.
