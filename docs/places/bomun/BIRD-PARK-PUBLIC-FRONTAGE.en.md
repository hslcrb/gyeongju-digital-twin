# Gyeongju Bird Park: from open side walls to doors and forecourt

[Source](BIRD-PARK-PUBLIC-FRONTAGE.ko.md) · English · [日本語](BIRD-PARK-PUBLIC-FRONTAGE.ja.md)

The Bird Park main building at 74-14 Bomun-ro was improved in place. The Donggung Botanical Garden main and second buildings, outdoor experience area, and models at Donggung Palace and Wolji Pond stay unchanged. The B17 [first public exterior record](BIRD-PARK-EXTERIOR.ko.md) remains as a record of its original work and limits. This update closes previously open sides and rear visible from free flight and adds the key public frontage elements on existing ground.

## Decisions based on public references

- The [city’s official Donggungwon map](https://www.gyeongju.go.kr/epg/?c=5%2F27) and [Gyeongju tourism page](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4728) distinguish Bird Park from the botanical garden. The main building and outdoor experience area on the [recommended route](https://gyeongju.go.kr/epg/portal/page.do?menuId=410) were treated separately.
- The [Korea Tourism Organization Bird Park guide](https://korean.visitkorea.or.kr/detail/ms_detail.do?cotid=c9304c33-6373-4a6a-b0de-3ac3416760ee) and [public exterior photo](https://cdn.visitkorea.or.kr/img/call?cmd=VIEW&id=f80e371e-7cc5-49b0-99e4-07a784773be4) distinguish left “출구 / WAY OUT,” right “입구 / ENTRY,” central light-gray column, silver canopy, angled red braces, white feathers, and forecourt flowers. Signs are redrawn from the photo’s visible forms and are not visitor routing or operating information.
- [OSM main building 1005942361](https://www.openstreetmap.org/way/1005942361) and [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) show a rounded teal band wrapping the elongated building, not just the front. Red paving narrows away from the front, with plantings and separate greenhouse traces on both sides. We extended only a narrow part here, not a broad rectangle, and prioritized the west public walkway already in the production northeast tile. OSM © OpenStreetMap contributors, ODbL. Original images were not bundled.

## Model and implementation

1. **Closing the glazed nest.** The first layer surrounded the roof but left the sides and lower rear open. Opaque exterior curtain walls and a base reaching to ground follow the same mapped outline as the roof. Reference views show distant vertical frames and the teal band, but not rear windows or doors. No rear doors or invented garden structures were added.
2. **Front glazing bands by height.** Alternating windows were replaced by dark lower, teal middle, and lighter blue upper bands. Subtle silver verticals and horizontals read in spring and autumn daylight. Glazing is opaque mesh, with no transmission, refraction, real interior, or reflection photos.
3. **Separate silver entry and exit frames.** The prior long single doorway is now two zones. The center column, handles, folded canopy tips, lower closure, and small signs above doors are individual models. Hangul and English were created as separate letter meshes so direction reads as in the photo. Logos, animals, and printed ads were not reproduced.
4. **Feathers and red frame.** The sparse rod-like white ornament was refined from 116 to 151 pieces across the two sides, with tapered widths and adjusted bend. Red braces are brighter, closer to the photo’s vermilion, with quieter joints. Dimensions and count are visual approximations, not field measurements.
5. **Paving and planting.** A new 14.8 m terrain-fitted extension joins the end of the existing 12.7 m section so the walk-in view reads as a continuous red apron. Terrain was not cut into steps. Overlaps at the two mesh edges share heights and coordinates. Only the entry-side extension remains to avoid the existing west walkway. Dark borders, differently colored flowers, and small door-side planters cover part of the close photo, not an invented plaza. Species, seasonal arrangement, planter count and placement are approximate. Nothing blocks the central approach.

## Changes after review

- The first replacement render showed a thin green gap above the canopy where the glazing band broke. Opaque material now closes the remaining band behind the canopy; a low base under the doorframe sinks into existing terrain. Lettering partly hidden behind the red support was shifted slightly left based on the frontal photo. Doorframes do not move and no interior operation or route is provided.
- The model initially failed a fixed 65,000-triangle check. Repeating the front’s detailed cuboid silver seams on the long sides was the cause; distant side elevations now use thin strips, while the front stays volumetric. Inverted duplicate faces for two-sided petals also failed Blender duplicate-face validation, so adjacent identical faces were kept once.
- Only the local façade layer changed. B17 address anchor, OSM exterior center and orientation, world placement, botanical garden and Wolji layers, existing Route 4 ownership check, and road data are unchanged.

## Tests and figures

| Item | B17 | Revision |
| --- | ---: | ---: |
| Editable meshes | 37 | 72 |
| Triangles | 40,937 | 57,597 |
| Optimized GLB | 469,972 B | 757,420 B |
| Source images in GLB | 0 | 0 |

- The world .blend was reopened in Blender 4.3.2 to inspect mesh and polygon counts. None of the 72 meshes needs external links. Comparison cameras, terrain, and lights were not exported.
- Actual GLB checks covered 185 old front foundation points, 33 side/rear foundation points, six roof spots, and eight directions against closed glass doors. No detected overlap with the botanical garden or Donggung and Wolji. The forecourt center’s 24 points are about +0.040 m above ground; four edge joins are within 0.002 m. Rays from three side/rear directions hit the opaque shell, and plantings leave the 24 central approach points clear.
- **Overlap found in the production northeast tile and corrected.** The first local review lacked the original northeast GLB, checking only base roads and the Gampo corridor. The next Cloudflare build checked the real tile and found intersection with public paving `Surface_Public_Pavers_1_0`, triangles 1746 and 1747. We obtained deployed source (Git blob `af62a8815646c45190eaf9b4d9ba340e48c6d905`, 1,184,032 B) and reproduced it. Their rightmost point is main building local x=7.699 m, matching [OSM walkway 1009209898](https://www.openstreetmap.org/way/1009209898). Only the extension’s left boundary was cut to x=8.40 m, preserving its 14.8 m length and right entry direction. A photo is not road ownership evidence. Existing walkway, roadway, B17 front pavement, shell, doors, and beds were unchanged.
- Re-run with the exact northeast tile **required**: out of 199,570 public road triangles, 554 nearby candidates and zero extension intersections. Comparison padding (0.35 m sides, 0.25 m front/back) and materials are unchanged. Base roads 55,368 and Gampo corridor 24,944 triangles also had zero intersections. Final GLB vertices and rays guard against new base or brick on the original walkway. Testing applies to the new extension, not a redesign or certification of existing pavement edges.
- Actual local production-build GLB SHA matched the editable output. New Chromium software-rendered windows at 1280 px and 390 px selected public exterior, white quill sculpture, and the separate botanical garden in order. Both Bird Park views shared one GLB request, the canvas persisted, and no shader errors occurred. This does not validate authentication in a deployed scene with all road files or physical-device performance.
- Three comparison pairs below use identical Blender cameras and lights at 1200×825 in Cycles. Render-only green slopes are existing terrain, not actual site photos or new planting data. No claim of live animals, accurate rear or interiors, actual access permission, or validated circulation.

## Before and after renders

| View | B17 | Revised |
| --- | --- | --- |
| Forecourt, feathers, and frontage | ![Old narrow paving and doorway](../../renders/birdpark-public-approach-before.jpg) | ![Extended red apron, entry and exit](../../renders/birdpark-public-approach-after.jpg) |
| Close doorframes and signs | ![Previous connected door](../../renders/birdpark-split-entry-before.jpg) | ![Separate silver frames and signs](../../renders/birdpark-split-entry-after.jpg) |
| Side | ![Previously open side](../../renders/birdpark-side-shell-before.jpg) | ![Closed shell and grounded base](../../renders/birdpark-side-shell-after.jpg) |

## Source and reproduction

- [World-positioned Blender source](../../../models/gyeongju-birdpark-exterior-city.blend) · [Web GLB](../../../assets/gyeongju-birdpark-exterior-city.glb) · [Placement and test points](../../../data/gyeongju-birdpark-placement.json)

    node scripts/sample-birdpark-context.ts data/birdpark-plan.json /tmp/birdpark-context.json
    blender -b --python scripts/build-birdpark.py -- /tmp/birdpark-context.json out/birdpark --mesh-only
    node_modules/.bin/gltfpack -i out/birdpark/gyeongju-birdpark-exterior-raw.glb -o assets/gyeongju-birdpark-exterior-city.glb -c -kn -km -ke -vpf -vp 20
    blender -b --python scripts/verify-birdpark.blender.py -- out/birdpark/gyeongju-birdpark-exterior-city.blend
    BIRDPARK_REQUIRE_PHYSICAL=1 node --test tests/birdpark-exterior.test.mjs tests/birdpark-public-frontage.test.mjs

For matched images, send the meter-scale authoring render file generated by baseline commit 7ffe391 and the new authoring file to render-birdpark-matched.py. The city-coordinate Blender source is separate from the review file with meter scale and cameras. Original reference photos are not included.
