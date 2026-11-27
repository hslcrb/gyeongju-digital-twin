# Refining Draken's close-up exterior meshes

[Source](DRAKEN-EXTERIOR.ko.md) · English · [日本語](DRAKEN-EXTERIOR.ja.md)

The **Draken Entrance** in the [Gyeongju Digital Twin](https://twin.gyeongju.rhee.life/) place list shows the Draken Valley portal with its dragon sculpture; **Draken Overview** shows the full coaster. Both share the city scene with the **Draken · Mugunghwa** ride. The main gate, Draken Valley portal and Draken station are not modeled as the same building.

## Photo comparison

The following original photographs were opened and compared directly. All are public material by Christophe95 and mostly from the same 2018 visit, so they do not demonstrate the latest site conditions. No photos or video frames were copied into the project or used as surface textures.

| View | Features confirmed in the photo and modeled |
| --- | --- |
| [High view from the Ferris wheel](https://commons.wikimedia.org/wiki/File:Draken_(Gyeongju_World).jpg) | Orange rails, dark brown supports and contrast between the thick frame and slender cross members |
| [Dragon and Draken Valley portal close-up](https://commons.wikimedia.org/wiki/File:Draken_(roller_coaster).jpg) | Curved neck on the left, outstretched wings, open jaws, and the combination of brick, pale stone blocks and dark windows |
| [Low view from the parking side](https://commons.wikimedia.org/wiki/File:Draken_in_Gyeongju.jpg) | Dark walkway climbing alongside the rails, silver-gray stair tower, round columns and banded joints |
| [Tracks from behind the trees](https://commons.wikimedia.org/wiki/File:Draken_at_Gyeongju_World.jpg) | Continuous under-rail framing, eave-like upper work platforms and light railings |
| [Oblique view from Klake](https://commons.wikimedia.org/wiki/File:Draken_and_Klake.jpg) | Repeated cross members beneath the large curve and color changes between supports |
| [Opposite view from Klake](https://commons.wikimedia.org/wiki/File:Klake_and_Draken.jpg) | Silhouette of the lift-side walkway and triangular rail connections |

The two drops in the [operator's description](https://www.gjw.co.kr/Contents/eng_contents.php?cmsNo=ENGN100%2Fview%2F14) and existing mapping were used only to confirm the outline. The model reproduces visible structures without presenting inferred tower dimensions, entry structure or design specifications as operating details.

## From primitives to modeled surfaces

- Formerly tubes distinguished only by diameter, the rails now have 14-sided round cross-sections. Welded seam positions and smoothed normals keep bends continuous. Lower crossties, shoes, bolt shapes and braces are separate meshes.
- Rather than monochrome posts extending straight from the ground, supports now have round base plates, position-specific flange rings and bolt shapes. Platforms, railings and stair towers are separate beside the lift and in the high middle section. Counts, dimensions and locations of the actual hardware are visual approximations, not engineering data.
- The dragon now uses a swept surface through the neck to the front of the head instead of stacked rounded shapes. The jaw, teeth, back horns, wing membranes and overlapping scales all have actual faces. Portal arch stones are segmented around an open passage, with separate asymmetrical towers, brick joints and metal window bars. Unseen surfaces and exact sculpture details remain approximate.

## Verification and cost

| Added group | Vertices retained in the web GLB |
| --- | ---: |
| Rail ties, shoes and braces | 66,368 |
| Support flanges and joints | 29,460 |
| Platforms, rails and stairs | 18,214 |
| Arch, towers and brickwork | 16,335 |
| Dragon sculpture | 10,847 |

The park GLB grew from 1,087,792 B to 1,546,872 B. No extra detail textures or OSM requests were added. As before, park assets load after the main city is drawn. A byte-level comparison found `draken-track.json` unchanged. Original rolling stock, logos, operating code and coordinates were untouched. All 39 tests passed; the existing rail-vertex-to-ride-path validation remains.

![Blender detail of the dragon sculpture and brick arch](../../renders/draken-portal-detail.jpg)

![Blender detail of Draken's rail and support joints](../../renders/draken-structure-detail.jpg)

The integrated Blender file was reassembled from 21 binary parts, confirming byte identity and the latest dragon mesh. The single current file is 49,328,792 B with 1,361 objects and 21 top-level collections. The engine still returns to the original station at the end of the timeline. Restore with `python scripts/reassemble-world-blend.py out/gyeongju-world.blend`.
