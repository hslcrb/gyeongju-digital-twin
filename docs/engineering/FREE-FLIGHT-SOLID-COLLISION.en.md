# Free flight · preventing passage through mountains, walls and roofs

[Source](FREE-FLIGHT-SOLID-COLLISION.ko.md) · English · [日本語](FREE-FLIGHT-SOLID-COLLISION.ja.md)

The previous free-flight ground check sampled DSM height every 4m of horizontal travel. It blocked descent on broad hills but could miss narrow landforms between samples. Front walls, roofs and bridge decks were not checked at all because they are not terrain.

## Implementation

- Find the horizontal trajectory parameters where the actual flight path enters and exits terrain triangles. Evaluate boundaries with the existing local DSM priority height function, maintaining 3.2m of ground clearance even on narrow ridges. Above the citywide terrain maximum, skip repeated ground searches but retain building collision checks.
- Among concurrently loaded regional and local GLBs, test confirmed walls, shells, roofs and decks as actual world-space faces. Instead of casting only from the camera center, find the first contact while sweeping a 0.60m-radius sphere along the frame's travel segment. Include triangle fronts, edge cylinders and vertex spheres.
- Do not block entire buildings with invisible height boxes. Climb high enough to fly over roofs, or pass under bridges with clearance. After collision, users can move backward or climb.
- Check both the visual rectangular clips that replace regional meshes and verified envelope swaps that actually change original indices. Hidden models, duplicated rendering instances, trees and ordinary pavement are not building collision targets. No new changes were made to the sky, filming cameras or ride scenes.

## Verification and failed attempts

- TypeScript/Vite build and **22/22** Node flight regression tests. Checked a 20cm wall at a high-speed 100m step, above/below roofs, under bridges, rotated edges at negative coordinates, hidden models, dynamically swapped surfaces and ridges narrower than 4m. Also verified against actual GLB vertices in Gampo, downtown, Bulguksa and Bird Park.
- In Chromium SwiftShader at 390px, opened the detail scene at 1083 Poseok-ro and exercised existing free-flight keyboard handlers. The first automated 1280px keyboard run did not observe wall contact before timeout. Switching to position logging, holding W at 390px stopped at **−119.85m, 82.29m, −651.11m**. After backing up, ascending and pressing W again, the camera reached **−123.35m, 104.61m, −650.81m**. A later reproduction identified the stopping face as the closed Ten-Won Bread GLB shell. On the same canvas, descent toward Tohamsan's DSM at 1,319.24m (display units) stopped at 1,322.44m and held **3.20m clearance** even with continued input. Esc exit was verified. Screen position uses model-based display units.
- In a Node solver microbenchmark with six actual GLBs registered and 1,399 warm-ups along the same segment, p50/p95 near a wall were **0.055/0.114ms** (last query: 16 meshes, 60 triangles). At 2km altitude they were **0.012/0.016ms** (zero actual triangle queries). Spatial buckets at 64m limit checks to nearby cells, and a triangle index is built when approaching the structure. This does not measure first-approach time or rendering cost or imply higher device FPS.
- Data is limited to shells currently visible in the project and its display DSM. It does not fabricate buildings absent from source GLBs or add virtual solids for individual dynamic devices introduced during flight. Indoor analysis that automatically rechecks every navigator start point against future envelopes, or survey-grade collision, is outside scope.

| On contact with the envelope | Above the roof after ascending |
|---|---|
| ![Free flight stopped in front of 1083 Poseok-ro's envelope](../renders/free-flight-front-block-390.jpg) | ![Free flight continues above 1083 Poseok-ro](../renders/free-flight-over-roof-390.jpg) |

![Free flight confirming the Tohamsan DSM and 3.20m clearance](../renders/free-flight-tohamsan-floor-390.jpg)

Re-run: `node --test tests/flight-{solids,terrain,controls,authored-coast-and-mound}.test.mjs`.
For the browser, after `npm run build`, use `WIDTH=390 MOUNTAIN=1 CHROMIUM=/path/to/chromium PLAYWRIGHT_REQUIRE=/path/to/playwright-core SHOT_DIR=/path/to/output node tests/browser-flight-solid.ts`.
