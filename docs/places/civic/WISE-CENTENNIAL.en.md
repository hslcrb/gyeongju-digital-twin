# Dongguk University WISE Campus Centennial Hall exterior · B18

[Source](WISE-CENTENNIAL.ko.md) · English · [日本語](WISE-CENTENNIAL.ja.md)

This is the **Centennial Hall** at 123 Dongdae-ro, Seokjang-dong, Gyeongju, not the Seoul campus hall or Gyeongju hospital. From the plaza we modeled the central blue grid tower framed by stone columns and topped in brown, the end gables, pale stone, blue-gray roof and low glasslike canopy. The round external emblem is neutral; coats of arms, school symbols, banners, lettering and people are omitted. Windows are opaque. Interiors, students, operations, entrances and campus routes are not modeled.

## Identification and evidence

- The [official WISE campus map](https://web.dongguk.ac.kr/campus/map) lists Centennial Hall as 30[D], with the university address and pin [35.864310623585055, 129.19464736406715].
- The [university’s elevated frontal photo](https://web.dongguk.ac.kr/article/donggukgallery/detail/499334) and [two university close-ups with azaleas](https://web.dongguk.ac.kr/article/donggukgallery/detail/463642) show gables, stone, central glazing and shade canopy. These match the name and outline in [OSM 253126217](https://www.openstreetmap.org/way/253126217). Thin cloud in Esri World Imagery z18 limits corroboration to the outline and façade direction, not current details or dimensions.
- Vertical height, stone spacing and grid details are photo-based approximations, not survey data. No photos or aerial views are textures. OSM data © OpenStreetMap contributors.

## Why the terrain was handled separately

The coarse regional Copernicus DSM in gyeongju.glb shows a greater cross-slope here than photos suggest. Reference surface values were about 100.17–116.33 m in the visual Gyeongju scene, not survey elevations. Rather than flatten the entire width and produce a 16 m retaining wall, we **limit adjustments to ±3.3 m** directly by the building and front, with a gradual transition. This is a limited visual fit, not terrain reconstruction. The foundations in four building areas were fitted separately, and only the low stone step directly in front was added. No full plaza or new paths.

- Building key: world km [-1.473207120134, .106953744657, -3.580039587600]. Façade reference latitude/longitude [35.8642143, 129.1946766]. Direction about 12.409°.
- The existing terrain mask measures 126 × 110 m, but the actual terrain adjustment is smaller. Outside it, original heights, linear RGB and normals are used. We separately verified 46 boundary vertices and 46 real Three.js raycasts.
- All 673 centerline samples along the outer OSM campus lane (way 253125615) lie outside the actual correction. The nearest is about 0.700 m away, not a road or curb survey. No overlaps occurred with sampled runtime regional roads or other landmarks. The single detected root at x+54.23 m from the existing crown bundle falls outside and was not hidden or moved.
- The maximum slope measured in the buffer with the 3.3 m adjustment limit is approximately 61.3% (31.5°, local buffer only). No artificial vertical wall was added.

## Verification and integration

Includes editable Blender, regional GLB, actual Cycles frontal and stone-detail stills at 1450 × 960, Korean notes and foundation measurement JSON. Verification checked 708 base points embedded by about 0.154–0.156 m, 46 exact-border points with a maximum elevation error of about 0.00050 m, original linear color error about 0.000331 and maximum normal angle about 0.054°. Rays just inside the edge had a maximum height error of about 0.00250 m; eight opaque frontal points and four roofs were confirmed. No proxy mask is needed. The existing regional DSM rectangle is hidden only if the foundation patch and building in the same GLB load together and validate. Unsupported clipping or load failure retains the old scene.

[Batch 18 editable Blender source](../../../models/gyeongju-night-facilities-18.blend). The building and terrain load as one GLB and apply to the app’s flight floor. No facade, road or forest replacing the regional DSM is added. This is not real university elevation or walking guidance.

![Public front and existing mountain ridge in actual Chromium at 1280 px](../../renders/wise-centennial-browser.jpg)
