# Gyeongju Jungang Market · North frontage on Hwarang-ro and public night-market arcade

[Source](CENTRAL-MARKET-PUBLIC-ARCADE.ko.md) · English · [日本語](CENTRAL-MARKET-PUBLIC-ARCADE.ja.md)

At 295 Geumseong-ro, the fan-shaped green roof and blue-gray louvers visible on **the north side of Hwarang-ro** stay unchanged. The public space below the roof, previously suggested by three decorative outdoor stalls, was expanded. One world and GLB support the wide north view and a low **night-market arcade** viewpoint beneath the canopy. This does not implement the eastern Geumseong-ro rain-cover project, individual business status or the whole interior.

| Before and after in actual Chromium | 390 px | 1,280 px |
| --- | --- | --- |
| North frontage before | [Day](../../renders/central-market-day-base-390.jpg) | [Day](../../renders/central-market-day-base-1280.jpg) |
| North frontage after | [Day](../../renders/central-market-day-candidate-390.jpg) | [Day](../../renders/central-market-day-candidate-1280.jpg) |
| New arcade view, same asset | [Night](../../renders/central-market-arcade-night-candidate-390.jpg) | [Night](../../renders/central-market-arcade-night-candidate-1280.jpg) |

A [standalone Blender render](../../renders/central-market-arcade-blender.jpg) is also included. Browser frontage comparisons use each place’s default framing. The actual local Vite app was served three relevant GLBs only, terrain, city detail and market, and checked for place selection, one world/canvas and geometry. This is not an external production or device GPU measurement.

## Sources and scope

- The [city tourism guide](https://www.gyeongju.go.kr/tour/page.do?area_uid=61&cmd=2&code_uid=1012&mnu_uid=4716) describes the northern arcade, roughly 20 hanok-style stands and low dais-style seating. The visible model includes eight representative stands and four low platforms. The quantities and X/Y layout follow the visible space, not an official plan.
- We used [city photographs](https://www.gyeongju.go.kr/upload/content/thumb/20200629/FE34D730E5024104B59B30C670B7032E.jpg), the [city magazine’s Jungang Night Market coverage](https://www.gyeongju.go.kr/webzine/GJstory/vol149/html/sub3-2.html) and [Korea Tourism Organization accessibility materials](https://access.visitkorea.or.kr/ms/detail.do?cotId=cc6715a7-13dc-4ea2-9ec7-f8be5600993b). Signs and finishes vary by date; the green frontage follows the period in the city photos. ‘중앙야시장’, ‘Welcome to’ and ‘Gyeongju Jungang Night Market’ are 3D lettering, not photo transfers. The small night marker is original. Individual vendors, people, ads and live opening hours are omitted.
- The [OSM north footprint](https://www.openstreetmap.org/way/1414187048) and existing city DSM remain. Stands and platforms are under the existing canopy; roads, crosswalks and exterior terrain are not removed or expanded, and no wider proxy cut was made. © OpenStreetMap contributors, ODbL.

## Implementation and verification

1. Thin canopy ceiling with folded lighting runs, its channels, roof tiles and rails, metal cooking shelves and platform legs of different lengths are original meshes. Rays tested that new stands and platforms did not obstruct the central street approach (X −13 to +1.8 m, Y 2 to 5.75 m).
2. Both locations share the building GLB. The sun and atmospheric lighting remain in the day. At night two range-limited non-shadow point lights are enabled there only, never before model loading or at other places. This does not represent opening hours.
3. The first attempt used large-letter bevel subdivisions on small English text and motifs, yielding 52,417 triangles and failing the 38,000 limit. Removing unnecessary detail left 28,169 triangles (previously 34,139, −17.5%) and **568,912 → 333,128 B (−41.4%)**, despite additional detail. Position and normal precision were set separately. Rather than baking large world values into local vertices as in Gampo, the local meter-scale Blender vertices and existing world transform stay separate. This is not a frame-rate figure.
4. Reopening Blender confirmed 74 original meshes and 414 terrain points. Paving is 33.64–34.35 mm above the center ground, retaining the +34 mm goal. Actual Meshopt decoding verified bounds, eight stands, no entrance conflict, night materials, 27 camera rays unobstructed by existing city geometry, and light distance/time/place conditions. There are no original photos or external images in the model.

## Reproduction

```sh
blender -b --python-exit-code 1 --python scripts/build-central-market.py -- out/city/city-detail.blend out/central-market --mesh-only
npx gltfpack -i out/central-market/gyeongju-central-market-city-raw.glb -o assets/gyeongju-central-market-city.glb -cc -kn -ke -vpf -vp 16 -vn 12
blender -b --python-exit-code 1 --python scripts/verify-central-market.py -- out/city/city-detail.blend out/central-market/gyeongju-central-market-city.blend
node --test tests/gyeongju-central-market.test.mts tests/central-market-arcade.test.mts tests/central-market-lighting.test.mts
```
