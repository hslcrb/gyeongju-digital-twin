# Silla History and Science Museum, Gyeongju: public stone façade

[Source](SILLA-SCIENCE-MUSEUM.ko.md) · English · [日本語](SILLA-SCIENCE-MUSEUM.ja.md)

At the museum at 33 Hadong Gongyechon-gil, Gyeongju, we modeled only what public photos show: **the stone arch, stacked stone walls on both sides and their slate-blue panels, the square grid above, the public Hanja plaque, shallow front steps, two stone figures and a lantern, and part of the curved stone paving**. This is separate from Bulguksa and Seokguram proper, other Folk Craft Village buildings, Hwarang Education Center, and Hwarang Village. The door is recessed only to its visible depth and has opaque backing. Exhibits, rear and underground areas, nonpublic facilities, and new routes are omitted.

![Stone façade from the front in Blender Cycles](../../renders/silla-science-museum-facade.jpg)

## Public sources and limitations

- Location and building comparison: [Gyeongju tourism, UNESCO and nearby museums](https://search.gyeongju.go.kr/tour/page.do?mnu_uid=4729), [Korea Tourism Organization, VisitKorea](https://english.visitkorea.or.kr/svc/contents/contentsView.do?vcontsId=78381). We compared only the parts visible in [the public front photo](https://img.trippose.com/thum/1048953/800/533), [the frontal stonework detail](https://travellingwheels.com/_images/asia/korea/gyeongju-12.jpg), and [the exterior materials and plaza photo](https://media.triple.guide/triple-cms/c_limit%2Cf_auto%2Ch_1024%2Cw_1024/b2683549-28ba-469f-8d16-d2b425f6b331.jpeg). No photos, font files, or map tiles were included in the model.
- [Current OSM pin 12265454207](https://www.openstreetmap.org/node/12265454207), [alternate pin 368632971](https://www.openstreetmap.org/node/368632971). Neither is a surveyed roof line, and their positions differ. In [public Esri aerial imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) at zoom 18, we matched the front stone paving to the stone façade behind it, yielding an orientation of about −36.83° near [35.80713341,129.31123585]. © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Layout, width, stone size, and elevation are visual approximations to multiple public views, not surveyed data.
- The permanent plaque 新羅歷史科學館 is based on public photos. Temporary banners, ads, phone numbers, and admission information were omitted, and no undocumented patterns, visitors, or operating status were made up. The stone figures and lantern reproduce only the visible silhouettes. There is no modeled rear, interior, or basement: the façade ends at a shallow opaque support at most about 1.6 m behind it. The public museum and World Heritage Seokguram Grotto are separate facilities.

## Fit and verification

- One world unit equals 1 km, x=east, y=up, −z=north. World anchor [9.0464094905,.3797198006,2.7634736043]. The backing was positioned by raycasting the app’s actual regional Copernicus DSM. The existing hillside retaining wall varies in height; modeled contacts are not field survey values. The front arc of stones slightly overlaps the terrain with outer edges buried. Neither a terrain cut nor road replacement was used.
- The world-space editable Blender and optimized GLB contain the public exterior and a little front paving only. The local rendering source separately keeps existing ground, camera, and lights. Reopening in Blender and the actual Three.js Meshopt runtime confirms the base and paving contacts, an open-looking arch with non-traversable backing, and no overlap with existing Bulguksa and Seokguram assets.
- Reproduction: `scripts/derive-silla-science-museum.py` (photos, aerial imagery, and coordinate comparison), `scripts/sample-silla-science-museum.ts` (deployed ground), Blender's `scripts/build-silla-science-museum.py`, gltfpack -cc -kn -ke -vpf -vn 12, `scripts/verify-silla-science-museum.blender.py`, and `tests/silla-science-museum.test.mts`.

![Oblique close-up of sculpture and front stone figures in Cycles](../../renders/silla-science-museum-stone.jpg)

[Stone façade scene in the 14th Blender bundle](../../../models/gyeongju-night-facilities-14.blend). The web viewer offers two viewpoints, the public front and the stone arch. Blender camera height was converted to the regional display convention.

![Public façade and existing terrain in the default viewer, actual Chromium at 1280 px](../../renders/silla-science-museum-browser.jpg)
