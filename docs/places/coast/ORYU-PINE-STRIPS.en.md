# Gampo Oryu Goara Beach: two pine strips behind the sand

[Source](ORYU-PINE-STRIPS.ko.md) · English · [日本語](ORYU-PINE-STRIPS.ja.md)

The existing gampo-nature-coast handles sand, wet sand, and the water boundary. This asset adds only **two narrow pine strips with an open gap inland of the central beach**. Previous pine samples were render-only in the editable source and never exported to the web. We checked existing 24 m forest cover cells to avoid duplicating the global forest. Other beaches, facilities, land access information, existing ground, shoreline, waves, and foam were unchanged.

![Cycles render of the pines from the beach](../../renders/oryu-pine-edge.jpg)

## Evidence and scope

- [Gyeongju tourism](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=260&mnu_uid=4715) and [Korea Tourism Organization Accessible Tourism](https://access.visitkorea.or.kr/ms/detail.do?cotId=8421f6a9-0d35-452b-8287-b7b28c0c7ec1) confirm the pine groves behind the sand. We compared two narrow, irregular canopy patches and their gap in [public city photos](https://www.gyeongju.go.kr/gyeongjuimage/page.do?cmd=2&con_uid=655&mnu_uid=2435&pageNo=4) and [Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) at level 18. Original photos and tiles are not embedded in assets or materials.
- We overlaid [OSM 569372453 beach](https://www.openstreetmap.org/way/569372453), [1499100794 public parking](https://www.openstreetmap.org/way/1499100794), and [1499100796 service road](https://www.openstreetmap.org/way/1499100796) to keep tree **centers** off those areas. © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Candidate centers within 5 m of an existing ESA WorldCover-derived forest cell were also excluded.
- Aerial outlines are about **1,462 m² and 1,229 m²**. These are approximate visible canopy extents, not official boundaries, areas, or a survey. No row of trees spans the gap. Tree counts, ages, heights, exact species and current winds are not verified. The model evokes the asymmetric growth of coastal pines.
- 43 distinct root centers (23 north, 20 south) support trunks with crooked branches. Roots and foliage use the same fixed coordinates. The asset uses colored **geometric needle ribbons**, not alpha cards, billboards, or trees that swap by distance. Individual needle width is exaggerated for visibility. The comparison render uses a static surrounding sea surface, not app waves or foam, and does not claim wave height, tide, or water depth. No exact wind-shaped dune terrain was added.

## Alignment and reproduction

- World units: 1 unit = 1 km; x east, y up, −z north. Anchor [26.918, 0, 1.215]. Downward rays hit the actual deployed app's Terrain_GampoNature_북부 for each tree. These heights are not measured field elevations.
- Zero masks added and zero changes to existing terrain, water or shaders. The web GLB contains 43 bark and 43 foliage groups. The editable Blender file also includes comparison ground, camera and lights. The distributed GLB does not duplicate the beach or water.
- Sample [representative locations of the two strips](../../../data/oryu-pine-stand.json) and the existing coast GLB with `node scripts/sample-oryu-pine-ground.ts out/oryu-pine-ground.json`, then build with `blender -b --python-exit-code 1 -P scripts/build-oryu-pines.py -- out/oryu-pine-ground.json out/oryu`. `scripts/export-oryu-pines-web.py` removes some close-up needle clusters while retaining the same trees, roots, branches and cluster centers. gltfpack options: `-cc -kn -km -ke -vpf -vn 8`. `node --test tests/oryu-pine-strips.test.mts` checks real Three.js/Meshopt loading, coordinates, ground contact, and lack of transparent planes.
- No replacement of global forest is needed. Focus uses lookWorld and cameraWorld in the location JSON.

![Cycles render of both pine strips and the gap between them](../../renders/oryu-pine-canopy.jpg)
