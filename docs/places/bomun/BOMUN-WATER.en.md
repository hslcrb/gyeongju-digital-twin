# Bomun Lake: replacing the freshwater surface with one physical mesh

[Source](BOMUN-WATER.ko.md) · English · [日本語](BOMUN-WATER.ja.md)

## Original data kept intact

Bomun Lake is the large artificial lake identified in Gyeongju's tourism guide. This work improves the visible water, not water-level observation or submerged terrain reconstruction. See [Gyeongju tourism's Bomun Resort](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=239&mnu_uid=4715), [Bomun Lakeside Trail](https://www.gyeongju.go.kr/tour_bak/page.do?mnu_uid=2557) and [OpenStreetMap water way 28419792](https://www.openstreetmap.org/way/28419792). Shore data © OpenStreetMap contributors, ODbL. The city's reported lake area describes the real site; the values below are projected areas of the boundary actually loaded from this repository and are not the same measurement.

After Meshopt decoding the existing `gyeongju.glb`, we extracted only the connected boundary of the water named exactly `수역_28419792`. Land, mountains, bridges, performance venues, other ponds and the East Sea were untouched. North Shore terrain fit and Mulneoul Bridge remain in their existing assets. Regional GLB bytes are unchanged, so hash pins for roads, school and pavement ownership checks do not change.

- Projected source area: 1,440,233.588m². Original 279 vertices and 277 triangles → new Blender mesh 13,115 vertices and 25,017 triangles.
- Distance from new boundary vertices to original boundary segments is under 1mm, and actual GLB area difference is under 0.03m². Subdivision does not fill outside the shore.
- Static mesh height is `195.49560546875` visualization m. This repository doubles regional elevations; the value is not an observed water level.
- The compressed GLB contains one mesh and a UV encoding distance to shore. It contains no other terrain, new lakebed, sky or external texture. The separately delivered Blender original includes the UV, editable water material and ripple bump.
- Do not hide existing water on load failure or when name, vertex, UV or placement verification fails. The separate GLB gets scene ownership only after verifying the exact single lake with the original name.

## How the freshwater appearance works

We did not reuse the East Sea's long swells, coastal breakers or white foam code. Blender retriangulates the lake inside the shore on an 11m grid; the browser vertex shader moves points with shallow crossing wave sets by at most about 0.48m. Displacement approaches zero closer to shore. The fragment shader layers shorter, more irregular wind ripples without pushing them all in one direction. It removes very fine frequencies according to pixel footprint so wave lines do not clump at a distance.

The draft waved above and below a plane. At a distance it alternated in the depth test with **a surface that sampled the water itself** in the regional DSM, producing a mosaic across the lake. The final version holds the original shoreline height and uses a tiny positive displacement only where waves develop, so overlapping water samples no longer keep cutting the waves. We did not disable depth testing to force the surface to the front or delete DSM arbitrarily. We also did not expand the water to hide remaining visible shoreline approximations.

- Oblique views from above show more sheen according to local weather and sun angle. Looking straight down near shore reveals more actual existing ground, with more blue-green-gray retained deeper into the lake. This apparent-depth transition approximates optics based on distance to shore. It assumes neither measured depth nor drawing through terrain.
- From beneath the surface, the shader separates a viewing window upward from dark teal reflections according to angle. Camera ground clearance remains 3.2m and building collisions are unchanged. Most areas with DSM meeting the lake are not diveable; views under the surface exist only in genuinely empty model space. We do not provide underwater terrain reconstruction, volumetric scattering, screen displacement from refraction or scene reflection captures.
- One mesh, one transparent draw. Both sides are allowed in one draw, with existing opaque terrain depth taking precedence. No separate reflection pass, fixed-resolution texture or full terrain retransmission. The water does not request its own rerender if the camera is over 3km away, the surface is outside the frustum, or the document is backgrounded. System reduced-motion mode uses a fixed frame.

## Reproduction

```bash
node scripts/extract-bomun-water-outline.ts assets/gyeongju.glb /tmp/bomun-outline.json
BLENDER_VENDOR=/path/to/blender-compatible-shapely blender -b --python-exit-code 1 \
  --python scripts/build-bomun-water.blender.py -- /tmp/bomun-outline.json /tmp/bomun-build
npx gltfpack -i /tmp/bomun-build/bomun-water.glb -o assets/bomun-water.glb -cc -noq -kn -ke -kv
node --test tests/bomun-water.test.mjs
npm run build
CHROMIUM=/path/to/chromium PLAYWRIGHT_REQUIRE=/path/to/playwright-core \
  node tests/browser-bomun-water.ts
# 개발 확인 전용 카메라 주입. 공개 번들에 이 파일을 적용하지 않는다.
npx vite build -c tests/bomun-water-viewer-proof.config.ts --outDir dist-pose
WORK_DIST=dist-pose BOMUN_POSE_PROOF=1 CHROMIUM=/path/to/chromium \
  PLAYWRIGHT_REQUIRE=/path/to/playwright-core node tests/browser-bomun-water.ts
```

Only the first BOMUN_POSE_PROOF position is injected by test tooling. Descent and ground stopping use the same free-flight button and keys as production. This is not an FPS test for the entire city and its facilities. It is a Chromium software-render test reproducing the Bomun area separately with existing terrain and relevant assets enabled.

## Verification results and renders

- Reopened the Blender original and verified that its only water object is a `MESH`, with 13,115 vertices, 25,017 faces, `ShoreOptics01` UV and zero external libraries. The deployed GLB of the same mesh is 108,308 bytes.
- TypeScript and Vite production build passed. Node 4/4: original hash, mesh area and boundary distances, original-water fallback for wrong model or load failure, camera in/out and playback pause, and actual DSM values used by existing free-flight ground limits.
- Chromium at 900px and 390px confirmed north-shore movement and reduced motion. Two captures at the same fixed time matched byte for byte. With a stationary camera in normal mode, 7,782 and 4,876 pixels differed by more than 3/255 in at least one RGB channel respectively. Zero program or shader errors. These measure movement, not FPS.
- Actual ground at west-shore visualization (X, Z) ≈ (5,037.55, −1,771.20)m is 187.45m. Holding Q in free flight reached 192.32m and revealed the underside. Continued input stopped at 190.65m, maintaining 3.20m above actual ground. Do not read these values as surveyed depth.
- Initial recapture hit one screenshot protocol error due to concurrent Chromium runs. The test was changed to target exact canvas bounds with limited recapture, and the final production and free-flight review scenes passed separately.

| View | Original water (replacement GLB blocked) | New water |
|---|---|---|
| Bomun Lake overview | [Original](../../renders/bomun-overview-before.jpg) | [Day](../../renders/bomun-overview-after.jpg) |
| Same camera, north shore | [Original](../../renders/bomun-north-before.jpg) | [Day](../../renders/bomun-north-after.jpg) · [Night](../../renders/bomun-north-night.jpg) · [390px](../../renders/bomun-north-mobile.jpg) |
| West-side free-flight verification | | [Above water](../../renders/bomun-west-above.jpg) · [Below water after actual flight descent](../../renders/bomun-west-below.jpg) |

![Wind ripples from a low viewpoint at Bomun Lake's west shore](../../renders/bomun-west-above.jpg)
