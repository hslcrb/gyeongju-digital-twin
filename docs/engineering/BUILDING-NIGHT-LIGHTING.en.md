# Diffuse night lighting for Gyeongju buildings

[Source](BUILDING-NIGHT-LIGHTING.ko.md) · English · [日本語](BUILDING-NIGHT-LIGHTING.ja.md)

Previously, regional daylight and ambient light changed, but building envelopes had little orientation-dependent reflection from the night sky. Applying one site's camera lighting to all models would make street lights, signs, and lighthouses too bright and wash out every surface regardless of its normal.

## Implementation

- Use the same solar elevation for Gyeongju. **Added light is zero at −3.5° or higher**; it increases smoothly to −13°. The existing cloud estimate attenuates intensity. The fixed lighting direction is an artistic choice, not the actual moon position or a measured value.
- Instead of flat shapes or glowing every window, add diffuse blue skylight according to the surface orientation of the visible **building envelopes, eaves, roofs and columns** in the relevant GLB. Separate sky-facing surfaces and retain a weak bounce on lower surfaces. The renderer adds no light objects, shadow passes or draw calls.
- Preserve authored bulb and sign color, intensity and alpha at Central Market, Ten-Won Bread, Hwangnam Jjonddeugi and hanok sites. Materials with emissive textures or colors, black glass, decorative stone lanterns and lighthouses recorded as inactive are not made to look like bright interiors or other light sources.
- One system handles both regional downtown and Gampo proxies and buildings loaded later. It switches original and night materials only when crossing the night threshold. Daytime uses original materials unchanged. It coexists with existing overlap masks, pavement, forests, sea, sky and emissive effects. When overlap masks change, rendering and collision agree by sharing the same clipping data reference.

## Verification

- Node **4/4**, TypeScript/Vite build. Compared exterior and existing emissive attributes of **9 actual Blender GLBs**, including all Gyeongju, downtown, Gampo, Bulguksa, the museum, Bird Park, Central Market, Ten-Won Bread and Hwangridan-gil.
- Rendered the old and new builds separately by site in **Chromium SwiftShader at 900×700px** with matching 14:30/22:00 KST and a clear forecast. The first shader variant changed one edge pixel at Ten-Won Bread in daylight despite zero weight. After restoring original materials during daytime, the comparison found **zero changed daytime pixels** at all three sites. At night, pixels whose maximum RGB-channel difference exceeded 3 numbered **129,109** at Ten-Won Bread, **33,146** at the museum and **6,575** at Bulguksa. This does not measure device FPS or verify completeness of all unnamed exterior meshes. Local comparisons cover only the major GLBs needed for the frames.
- Re-run: `node --test tests/night-exteriors.test.mjs`; compare both builds with `BASELINE_DIST=/path/to/before/dist CANDIDATE_DIST=dist CHROMIUM=/path/to/chromium PLAYWRIGHT_REQUIRE=/path/to/playwright-core node tests/browser-night-exteriors.ts`.


| Actual scene | Previous night view | Improved night view |
|---|---|---|
| Ten-Won Bread, 1083 Poseok-ro | ![Previous nighttime exterior](../renders/night-exterior-sipwon-before-900.jpg) | ![Ten-Won Bread with night reflections and the original sign](../renders/night-exterior-sipwon-after-900.jpg) |
| Gyeongju National Museum | ![Previous museum view](../renders/night-exterior-museum-before-900.jpg) | ![Museum view with distinct walls and roofs](../renders/night-exterior-museum-after-900.jpg) |
| Bulguksa | ![Previous Bulguksa](../renders/night-exterior-bulguksa-before-900.jpg) | ![Bulguksa roofs and walls under blue reflected light](../renders/night-exterior-bulguksa-after-900.jpg) |
