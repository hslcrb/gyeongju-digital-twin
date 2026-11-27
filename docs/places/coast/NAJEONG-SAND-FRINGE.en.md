# Najeong Gounmorae Beach: the dry sand and grass behind the beach

[Source](NAJEONG-SAND-FRINGE.ko.md) · English · [日本語](NAJEONG-SAND-FRINGE.ja.md)

The update covers **one low strip of sand and grass where the old pine grove meets the beach, to the west of the middle section**. We did not change the shoreline at the water, the rest of the dry beach, waves or foam, the beach shader, the existing pine grove and scenic path, or nearby facilities.

![Low boundary toward the existing pine grove, viewed from the beach in Cycles](../../renders/najeong-sand-fringe-sand.jpg)

## Evidence

- The location, soft sand and publicly accessible pine grove behind the beach were confirmed against [Gyeongju Cultural Tourism](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=262&mnu_uid=4715) and the [Korea Tourism Organization's accessible tourism guide](https://access.visitkorea.or.kr/ms/detail.do?cotId=6f1b1345-7a1f-4d98-8f5f-b6b5c6681bef). The [Gyeongsangbuk-do beach guide](https://www.gb.go.kr/Main/open_contents/section/gboti/page.do?LARGE_CODE=1090&MEDIUM_CODE=10&SMALL_CODE=50&mnu_order=2&mnu_uid=15703) helped distinguish it from Jeonchon to the north.
- Two beach and pine-grove views in a [Najeong-ri article with 2026 site photos](https://www.yeongnam.com/web/view.php?key=20260501026381323) show irregular patches of grass in the low dry sand and a man-made revetment at a separate harbor south of the beach. We traced the narrow western edge at level 18 of [Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) and compared the beach and path against [OSM 564995118](https://www.openstreetmap.org/way/564995118). © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. No photos or map tiles are included in textures or distribution.
- The straight pale-gray bank, stones and concrete at the southern end were not modeled as there was insufficient evidence to classify them as natural rock. The work does not overlap Jeonchon or Oryu Goara, and the coast GLB's existing RockShelf node occurs only at Songdaemal. We do not claim that the edge behind Najeong is a wind-formed dune. Facilities, paths, hazards, bathymetry, tides and live wave height are outside scope.

## Implementation and checks

- The modeled strip is about 7.8 m wide and 80 m long, not measured in the field. We sampled dry sand and land height from the active terrain and added a low visual cap of about 4–15 cm near the middle. Seven points outside existing mesh triangles used interpolation from nearby elevations. The edges were sunk about 2.4 cm to blend. Only the new surface and small grasses are included; the baseline shoreline, water and terrain are not cut or replaced.
- The needle-like grass is made of triangles, not transparent images. It lies only on the sea side of the mapped scenic path. In the local projection, the nearest distances are 2.67 m from the OSM path centerline, 57.57 m from the shoreline and about 244 m from the boundary of Jeonchon beach. It is not a pedestrian facility. A comparison coast surface can be seen in the render, but only the new surface and grass meshes ship in the asset. Background water is static and separate from the viewer’s live surface.
- World x points east, y gives elevation, −z points north, and one unit is 1 km. The anchor [25.275, 0, 5.469] is a technical reference based on public data, not a site or access coordinate for visitors. Camera presets and QA samples are stored in the place JSON.
- Reproduce from the [planting layout](../../../data/najeong-sand-fringe-layout.json) with `node scripts/sample-najeong-sand-fringe.ts out/najeong-base-sampling.json`. Generate with Blender using `scripts/build-najeong-sand-fringe.py` and compress with gltfpack `-cc -kn -km -ke -vpf -vn 12`. Run `node --test tests/najeong-sand-fringe.test.mts` to verify grounding and clearance in the real GLB.

![Grass fringe beside the existing beach in Cycles](../../renders/najeong-sand-fringe-fringe.jpg)
