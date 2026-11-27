# Hwangseong Park: public exterior of Gyeongju Civic Stadium

[Source](GYEONGJU-CIVIC-STADIUM-EXTERIOR.ko.md) · English · [日本語](GYEONGJU-CIVIC-STADIUM-EXTERIOR.ja.md)

The model includes the oval **Gyeongju Civic Stadium** exterior walls, bright upper band and outer reinforcing ribs, dark panels and shallow greenish canopy on the west grandstand, and the external silhouettes of the lighting towers. Gyeongju Indoor Gymnasium, Hwangseong Football Park and the Arts Center are separate and not included.

## Public evidence and scope

- [2026 Gyeongju Newspaper report with a city-supplied aerial photograph](https://www.gjnews.com/news/view.php?idx=85139): used to distinguish the oval stadium from adjacent sporting facilities and compare its gray and white exterior, higher west side, canopy, and lighting-tower silhouettes. The model does not say whether the refurbishment has been completed or a move has been decided.
- [Gyeongju KHNP FC home-ground photographs](https://www.khnpfc.co.kr/cl/std_01.php) and [Haena96’s 2024 CC0 photo on Wikimedia](https://commons.wikimedia.org/wiki/File:Gyeongju_Civic_Stadium.jpg) were used only to compare the oval footprint and upper color band. No interior was modeled, and no exterior photographs are embedded as materials or in the output.
- The 18 perimeter points (map feature edited 2023-10-28) of [OpenStreetMap way 640767501](https://www.openstreetmap.org/way/640767501) were projected into the existing world coordinates. The mapped outline measures about 147.67×206.07 m. All original points were retained; interpolated curves deviate no more than 0.65 m from the original straight segments. Wall heights, rib spacing, color bands and lighting-tower shapes and positions are photo-based approximations, not survey figures. [© OpenStreetMap contributors, ODbL 1.0](https://www.openstreetmap.org/copyright).
- **Entrances were omitted for lack of sufficient exterior evidence.** Interiors, access and circulation routes, operations and security, scoreboard content, individual seats, interior equipment, the actual running track, and field markings were not modeled. The stand edge band visible from above represents its exterior silhouette, not seat layout. Regional terrain and vegetation were unchanged.

## Results and verification

- [Editable Blender file](../../../models/gyeongju-night-facilities-05.blend) · [Full perimeter Cycles render](../../renders/gyeongju-civic-stadium-exterior.jpg) · [West wall Cycles detail](../../renders/gyeongju-civic-stadium-exterior-detail.jpg) · [Actual Chromium map capture](../../renders/gyeongju-civic-stadium-exterior-browser.jpg). The Blender file’s solid-color ground is only a preview for perimeter inspection, not part of the GLB.
- The web GLB was reduced from 357,620 B raw to 167,756 B with Meshopt, without coordinate requantization or triangle simplification. Procedural concrete relief in Cycles is Blender-only. The web uses the same 3D masses and colors.
- Opening the `?place=civic-stadium` deep link in the actual local app downloaded the dedicated exterior GLB and showed it on the map. This does not confirm production deployment.

```sh
python scripts/extract-gyeongju-civic-stadium.py --osm /path/to/public-osm-area.xml
blender -b --python-exit-code 1 --python scripts/gyeongju-civic-stadium-exterior.blender.py -- /tmp/gyeongju-stadium --render
node_modules/.bin/gltfpack -i /tmp/gyeongju-stadium/gyeongju-civic-stadium-exterior.glb -o assets/gyeongju-civic-stadium-exterior.glb -cc -noq -kn -km
node --test tests/gyeongju-civic-stadium-exterior.test.mts
npm run build
CHROMIUM=/path/to/chromium SHOT_DIR=/tmp/gyeongju-stadium node tests/browser-gyeongju-civic-stadium-exterior.ts
```
