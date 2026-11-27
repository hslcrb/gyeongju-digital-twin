# Bomun Lake west shore path · development log

[Source](BOMUN-WEST-LAKESIDE.ko.md) · English · [日本語](BOMUN-WEST-LAKESIDE.ja.md)


![Actual Cycles render of the west shore and narrow woodland path](../../renders/bomun-woodland-cycles-overview.jpg)

[Close to the trees](../../renders/bomun-woodland-pines.jpg) · [390px browser](../../renders/bomun-woodland-browser-mobile.jpg) · [Far view](../../renders/bomun-woodland-browser-far.jpg) · [Editable original from iteration 13](../../../models/gyeongju-night-facilities-13.blend).

We created an editable Blender scene for a 203.227m section of public trail on Bomun Lake's west shore and some lakeside canopy visible in aerial imagery. No existing assets near Mulneoul Bridge, Bomunjeong, Donggungwon, the waterside performance venue or Mulhyangnae Rest Area were duplicated. The lake surface and elevation, embankment, roadway, bridge and existing operation are unchanged.

## Evidence and scope

- [Gyeongju tourism’s Bomun Lake trail page](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=205&mnu_uid=4715) and the “Bomun Lakeside Trail Lighting Upgrade” in the [Gyeongju City project map](https://www.gyeongju.go.kr/design/mayor2022/file/8th_promise_02-240122.pdf) establish the west and south shore loop and surrounding greenery. We did not add the proposed lighting, rest areas or pedestrian bridges to this stretch.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Checked extent with the existing [Bomun Lakeside Trail 441854115](https://www.openstreetmap.org/way/441854115), [Bomun Lake water area 28419792](https://www.openstreetmap.org/way/28419792), and adjacent road centerlines. Verified actual route orientation and canopy groups against [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 tiles 225202–225204/103078–103080. Photos and aerial tiles are not included.
- Project x 5217.062–5417.014m and northing y 1439.860–1531.677m. Minimum straight-line distances are about 20.38m from path center to roadway centerline and at least 3.83m from path center to OSM water. These are not surveyed widths, surface materials, grades or access directions. Imagery shows tree shapes and partial distribution, not individual species or precise tree positions.

## Mesh and compatibility

- Modeled the existing mapped trail narrowly at an approximate display width of 2.38m. It is a closed solid mesh with top, bottom and sides intersected against the existing DSM triangles. Surface overlay is limited to dry sections not touching the regional GLB water or existing footpath. No original terrain was removed and no water model rebuilt. Slopes follow the existing scene DSM and are unsuitable for real site grades or traffic directions.
- Placed 22 representative trees within four canopy groups spanning about 1,806m² in aerial imagery. The 16 spatial groups have editable individual needleleaf or broadleaf leaves nearby and lighter canopy silhouettes farther away, using the same roots and branch centers. This is not an inventory of actual pines or cherry trees. No planting was added to previously bare ground, roadway, water or footpath.
- To handle possible overlap with regional ESA vegetation, designate the four canopy polygons as local replacements only after a successful load; on failure retain the original layer. Existing lake GLB, water elevation, roads and pedestrian bridges were not modified. The existing view is separate from the new “Bomun Lake West · Lakeside Trail” and “Bomun Lake West · Lakeside Woodland” views.

## Reproduction and review

`extract-bomun-woodland.py` (map and narrow landscape GeoJSON) → `extract-bomun-woodland-terrain.ts` (original GLB DSM and non-distributable water extraction) → `build-bomun-woodland.py` (Blender and Cycles) → `pack-bomun-woodland.mts` (near/far GPU instance aliases and Meshopt web GLB). The original DSM and water visible in Blender are in a non-distributable QA collection.

`BOMUN_REGIONAL_GLB=assets/gyeongju.glb node --test tests/bomun-woodland.test.mjs` raycasts original and new GLBs to verify grounding, zero overlap with existing paths/water, narrow width, matching near/far roots and matrices, and scope. Actual Cycles and Chromium captures remain separate.

Final checks: 203 actual land rays found zero gaps or overlap with existing water/pedestrian meshes. Maximum elevation above regional DSM was +0.1052m; side samples preserved width and outer extent. These are regional-view engine values, not surveying accuracy. Verified desktop and 390px, with near/far counts of 1/15 for the lakeside trail, 6/10 for the near woodland, 0/16 for the far view, and 0/0 after returning to the regional view.
