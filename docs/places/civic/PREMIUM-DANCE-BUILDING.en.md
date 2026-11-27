# Premium Dance Academy · East façade of 4 Jungang-ro 29beon-gil

[Source](PREMIUM-DANCE-BUILDING.ko.md) · English · [日本語](PREMIUM-DANCE-BUILDING.ja.md)

The existing OSM footprint and the academy's confirmed second-floor location at **4 Jungang-ro 29beon-gil, 104-2 Nodong-dong, Gyeongju** remain. The older model put unverified signs and windows on the southern alley wall and a roof above two floors. Blender meshes now represent the eastern Jungang-ro frontage visible in road imagery and all three above-ground stories.

## Evidence for location and frontage

| Topic | Evidence and scope |
| --- | --- |
| Academy address and level | The [official academy channel](https://www.youtube.com/channel/UCBatunD4YgAwzy8Xrd1ucOw) and [official recital notice](https://www.youtube.com/watch?v=Oo0stoH4yKY) give the second floor at 4 Jungang-ro 29beon-gil. [Street and parcel address cross-check](https://findby.co.kr/details/38154-471304716089-st-652b12fc8c641f9e388efc9e). |
| Footprint and floors | Existing [OpenStreetMap outline 1479834501](https://www.openstreetmap.org/way/1479834501). The [public building register summary for the address](https://juso.zzxxccvv.com/a/%EA%B2%BD%EB%B6%81/%EA%B2%BD%EC%A3%BC%EC%8B%9C/%EC%A4%91%EC%95%99%EB%A1%9C29%EB%B2%88%EA%B8%B8/4) lists three stories above ground, one basement, reinforced concrete and approval in 1994. No measured drawing or story height was obtained. |
| Academy's east façade | [Kakao Map road view from the south](https://map.kakao.com/link/roadview/35.84263,129.211656) 1187221224, **2024-10-31**. Looking west shows the long white second-floor Hangul sign, angular emblem, wide windows, small white south-corner sign and three lines of “PREMIUM DANCE STUDIO” on the separate street-level glass door. |
| Eastern storefront and upper level | [Kakao Map road view from the north](https://map.kakao.com/link/roadview/35.842681,129.21161) 1187221220, **2024-10-31**. Cross-checks dark cladding, raised WELLMADE letters and separate display windows, pale-gray upper panels, teal window bands and russet roof edge. The [September 2026 public business listing](https://www.114.co.kr/life/localBillStore/detail/522831) names Wellmade Gyeongju at the same address. |

## What was built

- The academy's glass door at the south end of the east façade, three lines of lettering, small Hangul entrance plaque, large second-floor sign and visible emblem are separately editable. The strip window's depth, mullions and lower rail profile were separated.
- The ground-floor clothing store's door and windows, black horizontal canopy, distinct raised WELLMADE letters, third-floor pale-gray jointed panels, teal framing and russet parapet were modeled. Number of floors is confirmed; heights, divisions, window widths and colors are photo-based approximations.
- The OSM footprint was not moved. Direct samples from the Jungang-ro road GLB guided a raised threshold, correcting its previous position below the neighboring roadway. The foundation extends to the existing DSM, with a sloped threshold toward the lower northern street. This is **digital terrain fitting**, not a surveyed elevation.
- South, west, north and roof surfaces lacking evidence remain neutral volumes. No interiors, stair routes, basement, advertisements, contacts, people, imagery or copyrighted source textures. The reference state is **October 2024**; later sign changes and current business status are not guaranteed.

## Same-camera Blender comparison

| Before: blank eastern elevation | After: east façade checked against dated imagery |
| --- | --- |
| ![Blank Jungang-ro elevation and two-story height](../../renders/premium-dance-front-before.jpg) | ![Three stories, east academy sign and Wellmade display window in Blender](../../renders/premium-dance-front-after.jpg) |

![Blender view from southeast of the separate glass academy door, raised lettering and small plaque](../../renders/premium-dance-entry-after.jpg)

## Validation and reproduction

- [Standalone Blender source](../../../models/premium-dance-building.blend) reopens without external libraries: 78 meshes including two render ground meshes. Only the academy was replaced in the [five-scene combination](../../../models/gyeongju-schools-gampo.blend); the other four stayed intact.
- [Meshopt GLB](../../../assets/premium-dance-building.glb): 208,944 bytes, 76 modeled meshes; no QA ground, cameras or external references.
- Three Node Three.js tests checked three stories, the closed OSM footprint and foundation, world positions of the Hangul sign and separate entrance, Meshopt and no imagery. The threshold is 0.079 m above road samples; 108 vertical checks around it found no public roadway projection. There is some mismatch near the southeast OSM corner and existing Jungang-ro road mesh. Neither address nor road mesh was moved; the new upper projection is more than 6 m from the road there.
- OSM source © OpenStreetMap contributors (ODbL). Lettering meshes use installed Noto Sans CJK and Liberation Serif; no font files or photos are redistributed.

```sh
blender -b --python-exit-code 1 --python scripts/build-premium-dance-building.py -- /tmp/premium-dance --render
npx --no-install gltfpack -i /tmp/premium-dance/premium-dance-building.raw.glb -o /tmp/premium-dance/premium-dance-building.glb -cc -kn -ke -vpf -vn 12
node --test tests/premium-dance-building.test.mjs
```

To render the previous east façade too, add `--before /path/to/prior/premium-dance-building.blend`. To replace just the academy in the five-scene file, open the old file first and give it the new academy file and a separate output path.

```sh
blender -b models/gyeongju-schools-gampo.blend --python-exit-code 1 --python scripts/refresh-focused-dance-scene.blender.py -- models/premium-dance-building.blend /tmp/gyeongju-schools-gampo-refreshed.blend
```
