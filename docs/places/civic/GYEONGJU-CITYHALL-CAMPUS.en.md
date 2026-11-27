# Gyeongju City Hall: new wing, extension, and annex exteriors alongside the main building

[Source](GYEONGJU-CITYHALL-CAMPUS.ko.md) · English · [日本語](GYEONGJU-CITYHALL-CAMPUS.ja.md)

The original City Hall showed the **main front** with stone columns and a solar roof, plus its low west wing. The building turning right from the front, a low building behind the main hall, and a taller rear building were missing. We kept the main hall and added the three distinct shells visible in public photos to the **same civic campus GLB**, showing their relative height and arrangement.

## What photos and maps establish

- Official city aerial exteriors: [main building](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=1582), [new wing](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=1583), and [annex](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=1584). Photos show the **new east wing** continuing to the right, the low **annex** behind the main hall, and the taller **extension** behind to its right with a solar array. The source follows Korea Open Government License Type 1; original photos were not embedded in models, renders, or repository.
- [October 2025 public front photo](https://v.daum.net/v/20251015175513831) and [July 2025 front photo](https://www.seoul.co.kr/news/society/health-welfare/2025/07/09/20250709500166) helped compare the old front and east joint heights. With differing capture/publication years, temporary promotions, vehicles, people, and signs were not copied. Aerial capture dates and later paint changes were not asserted.
- We built a metric map from [connected OSM outline 1138401440](https://www.openstreetmap.org/way/1138401440) and [annex outline 1333352590](https://www.openstreetmap.org/way/1333352590). Original main-front reference coordinates and 53.58 m length were kept. Fourteen map points separated the new wing and extension from the connected outline, and the low annex uses its independent four-point outline. Roof division and heights estimated from visible roof lines are approximate. [© OpenStreetMap contributors, ODbL 1.0](https://www.openstreetmap.org/copyright).
- Public exterior only. Department directories, measured floor plans, protected facilities, operations, access routes, interior props, and parking layout are not implemented.

## Editing and technical choices

| Exterior | Model additions |
|---|---|
| South projection of new wing | Light stone shell, front window band, sky-blue roof top and shallow edge |
| Middle of new wing | Dark curved roof vertex deformation and seams, closed eave edge, approximated open roof deck and greenery visible from above |
| Rear extension | Taller light shell, dark teal visible grid, solar rows clearly separated from the ground datum |
| Low rear annex | Independent long white exterior and rhythmic low level and teal glass band |

The initial curved roof matched from above but left its underside open. Instead of inventing an interior, we added a finishing strip extending only to the visible shell width. The extension solar rows have sloping roof supports and side cladding so they do not float above a flat surface. Small details and frames were attached to the shell; reflective appearance stays opaque.

The previous rear view cropped the near end of the new wing. The campus default is raised and moved back for lateral coverage on narrow screens. The old low angle remains the **Gyeongju City Hall: main frontage** viewpoint using the same GLB. Surrounding terrain and regional roads, and the main building’s front and canopy, were unchanged.

## Verification and limits

- World-transformed triangle fingerprints of **45 original deployed meshes** all matched. **42 additions** bring the GLB to **87 meshes**. Meshopt size **1,382,640 B**, with no photo textures, see-through interiors, or preview ground. Tests check bounds and every original face fingerprint.
- Reopened the actual new [Blender file](../../../models/gyeongju-cityhall-campus.blend): **88 meshes** including preview ground and **0 external links**. Cycles before/after use one camera, lens, and lighting.
- Checked 12 nearby public OSM road segments. New outlines cross no road **centerline**; the closest verified centerline is **4.538 m** away. This is not sidewalk clearance, surveyed width, or verification of every production road tile.
- Actual local Chromium **1280 px / 390 px** confirmed the detailed link requests the civic GLB once and mounts it in the same scene. Only nearby layers responded in the comparison. This does not prove production deployment or full coverage of hidden elevations.

| Same Cycles camera | Main building and west wing only | Campus shells added |
|---|---|---|
| Aerial view from Yangjeong-ro | ![Before: main building and low west wing](../../renders/gyeongju-cityhall-campus-before.jpg) | ![After: main, new wing, extension, and annex](../../renders/gyeongju-cityhall-campus-after.jpg) |

- [Actual web 1280 px](../../renders/gyeongju-cityhall-campus-1280-browser.jpg) · [Actual web 390 px](../../renders/gyeongju-cityhall-campus-390-browser.jpg).

## Reproduction

    python scripts/extract-cityhall-exterior.py --osm /path/to/public-osm-area.xml
    blender -b --python-exit-code 19 --python scripts/gyeongju-cityhall-exterior.blender.py -- /tmp/cityhall-before --scope main --proof --render
    blender -b --python-exit-code 19 --python scripts/gyeongju-cityhall-exterior.blender.py -- /tmp/cityhall-after --scope campus --proof --render
    node_modules/.bin/gltfpack -i /tmp/cityhall-after/gyeongju-cityhall-exterior.glb -o assets/gyeongju-cityhall-exterior.glb -cc -noq -kn -km
    node --test tests/gyeongju-cityhall-exterior.test.mts
    npm run build
    CITYHALL_ONLY=1 WIDTH=1280 CHROMIUM=/path/to/chromium SHOT_DIR=/tmp/cityhall-web node tests/browser-gyeongju-cityhall-exterior.ts
    CITYHALL_ONLY=1 WIDTH=390 CHROMIUM=/path/to/chromium SHOT_DIR=/tmp/cityhall-web node tests/browser-gyeongju-cityhall-exterior.ts
