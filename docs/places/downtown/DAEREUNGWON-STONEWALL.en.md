# Daereungwon development notes · Stone and tile on the southwest wall

## Why mounds alone were not enough

The first exterior work placed the [mounds, walking paths and pond](DAEREUNGWON-EXTERIOR.ko.md) on one map. The area was recognizable from afar, but looking into Daereungwon from Hwangridan-gil, the distinctive wall between the path and mounds was missing. Instead of enlarging the mounds or rebuilding the paths, we added the experience of following the wall from outside the park and looking over it toward the mounds.

![The existing road and mounds from the same viewpoint before adding the wall](../../renders/daereungwon-stonewall-before.jpg)
![The same camera after the stone wall and tiles were added](../../renders/daereungwon-stonewall-after.jpg)

The [official Gyeongju guide to the Daereungwon wall walk](https://search.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=349&mnu_uid=4715) describes the roughly 550 m route from near the rear gate to the main entrance and the mounds visible above a stone wall topped with roof tiles. We compared gray-brown stone, pale mortar joints, bowed tile surfaces and raised rows in [Gyeongju’s Hwangridan-gil photographs](https://xn--wk0bx2gp2g1p7a.kr/article/view.nm?article_id=385&bbsId=6) and the [Korea Tourism Organization’s wall-walk festival page](https://korean.visitkorea.or.kr/kfes/detail/fstvlDetail.do?fstvlCntntsId=82795fb1-3ab3-47f8-81d3-09251001b3e1). [OSM way 42435919](https://www.openstreetmap.org/way/42435919) defines the park boundary and is tagged `barrier=wall`. We selected four points covering three southwest segments. Original photos and maps were not copied into textures.

## What was modeled

- We modeled 367.85 m, not the full guide route under the assumption that it is continuously walled. Where gates and openings could not be verified, we left 12 m at each end and used short validated joins at the two intermediate vertices.
- The wall is 1.35 m inside the mapped park boundary. The roughly 0.82 m width, 1.57–1.67 m height and setback are working values chosen to preserve photographic proportions without intersecting existing urban meshes. They are not surveyed heights or archaeological data on individual stones.
- The footing stones, pale-gray mortar, four courses of varying stone width and height, tile bedding, shallow curved roof surface and raised tiles are separate. There are 5,801 face stones and 984 repeated tile units in Blender meshes. Repeated materials were grouped by color family, while recessed joints and tile pitch remain geometric.
- We did not infer gates, the species or position of individual street trees, artifacts, visitor restrictions, or tomb interiors. The existing 16 mounds, 17 path segments, pond, roads and city terrain were not modified. The new GLB contains only the wall exterior; the comparison renders show existing geometry behind it.

![Close view of joints between stones and tiles with an existing mound behind them](../../renders/daereungwon-stonewall-context.jpg)

## Fitting the ground without changing roads

Lowering a whole wall built on a level plane would erase the walk’s gentle elevation changes or leave parts floating. Instead, we read terrain triangles from the existing deployed `city-detail.glb` and individually projected the left and right edges and corners of the footing and wall. The footing extends about 13 cm into existing ground and its top follows the existing slope. No new terrain mask, traffic lane or passage-blocking mesh was added.

We checked 221,369 projected triangles from the Daereungwon, city-center, central road network and street-furniture assets. A verification corridor widened by 31 cm beyond the wall’s maximum width did not overlap existing roads, mounds, paths or pond. The outermost points from the final compressed GLB also remain inside this corridor. These are map-mesh comparisons, not a guarantee of field safety clearance or current walking conditions. Git blobs for the four input assets and the OSM snapshot SHA are pinned in the [plan data](../../../data/daereungwon-stonewall-plan.json). Changed inputs do not pass without rechecking.

## Renders and optimization

We saved before-and-after renders using the same existing terrain, mounds, roads, lighting, lens and camera, with only the wall toggled. The first eye-height camera was blocked by city structures and rendered black. Rather than removing the original background, we used Blender ray checks to find an eye height and direction that could actually see the wall. The third render takes a lower viewpoint to verify that stone joints and repeated tiles occupy physical space.

16-bit position quantization did not reduce compressed file size for this model. Boundary-locked simplification removed 1,528 triangles but saved only about 5 KB, so we kept the smaller stone faces and joints. The final Meshopt GLB is 1,947,056 bytes. This is not a measurement of whole-viewer FPS. The wall asset is separate from the city background. The Blender source has no external library links or photo files.

Verification opens the compressed model to check that 11,704 vertices lie within the registered corridor and that 327 points on the tile tops are 1.564–1.666 m above existing ground. It checks that dimensions and geometry survive without altering the original positions or terrain.

## Reproduction

```sh
node scripts/unpack-world-glbs.mts /tmp/daereungwon-wall-input city-detail.glb daereungwon-exterior.glb road-network-central.glb
node scripts/derive-daereungwon-wall-spans.ts "$PWD/assets" data/daereungwon-stonewall-plan.json /tmp/daereungwon-wall-plan.json
blender -b --python-exit-code 1 -P scripts/build-daereungwon-stonewall.py -- --plan /tmp/daereungwon-wall-plan.json --terrain /tmp/daereungwon-wall-input/city-detail.glb --repo "$PWD" --out /tmp/daereungwon-wall-output
npx --no-install gltfpack -i /tmp/daereungwon-wall-output/daereungwon-stonewall-raw.glb -o /tmp/daereungwon-wall-output/daereungwon-stonewall-city.glb -cc -kn -ke -vpf -vn 12
blender -b /tmp/daereungwon-wall-output/daereungwon-stonewall.blend --python-exit-code 1 -P scripts/render-daereungwon-stonewall.py -- /tmp/daereungwon-wall-input /tmp/daereungwon-wall-output
node --test tests/daereungwon-stonewall.test.mts
```

Locations and outlines © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright). Photos are references for shapes and materials and were not reproduced in the assets.
