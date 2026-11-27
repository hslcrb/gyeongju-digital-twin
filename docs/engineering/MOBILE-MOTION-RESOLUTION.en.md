# Reducing mobile 3D pixel count only while the camera moves

Previously, mobile devices used the same GPU buffer resolution cap (1.65×) during camera rotation as when stationary. When touch is the primary pointer and the device resolution is high enough, the scene now renders at 1.20× while the actual camera position or orientation changes. It automatically returns to full resolution 250ms after the last movement. This does not apply when only scene animations such as waves or grass are playing, on desktop, or on devices already at 1×.

CSS layout, camera projection, materials, meshes and field of view are unchanged. The default WebGL MSAA and existing optional edge-outline mode (`?aa=edge`) remain enabled as before. The trade-off is a slightly softer picture only during movement in exchange for fewer pixels to process.

## Actual before and after

We built the same latest code with Vite, varying only this module. In Chromium's mobile viewport (390×844, requested DPR 3), we loaded the actual downtown GLB and rotated it in the same direction by touch.

| Actual render buffer | Before | After |
|---|---:|---:|
| Stationary | 643 × 862 | 643 × 862 |
| Rotating the map by touch | 643 × 862 (554,266 pixels) | 468 × 627 (293,436 pixels) |
| Stationary after touch ends | 643 × 862 | 643 × 862 |
| Actual native MSAA sample count | 4 | 4 |

Rotation reduced **buffer pixels per frame by 47.06%**. Both default and optional edge-outline modes had identical measurements and CSS dimensions, and automatically restored resolution after movement stopped. A separate WebGL scene compared the same sequence of camera positions with the actual downtown mesh of 125,500 triangles. Triangle count and antialiasing mode remained unchanged; pixels dropped from 710,515 to 376,272, a 47.04% reduction.

These are browser drawing-buffer measurements. We also checked frame completion times in SwiftShader on the test machine but found no consistent difference. Do not interpret these as improvements in physical-device GPU frame rate, power consumption or load times.

| Stationary at 1.65× | Moving at 1.20× |
|---|---|
| ![Original resolution](../renders/mobile-motion-city-fixed.png) | ![Moving on mobile](../renders/mobile-motion-city-motion.png) |

[Raw browser measurements](measurements/mobile-motion-measurement.json)

```sh
node --test tests/mobile-motion-resolution.test.mts
BEFORE_DIST=/path/to/base AFTER_DIST=/path/to/patched PLAYWRIGHT_REQUIRE=playwright-core CHROMIUM=chromium node tests/browser-mobile-motion-resolution.ts
```

To repeat the separate city render comparison, serve the same `city-detail.glb` from the root of the Vite verification server, set `PROOF_URL`, and run `tests/measure-mobile-motion-resolution.ts`.
