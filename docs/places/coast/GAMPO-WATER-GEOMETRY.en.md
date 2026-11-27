# Gampo sea: moving water geometry instead of flat gloss

[Source](GAMPO-WATER-GEOMETRY.ko.md) · English · [日本語](GAMPO-WATER-GEOMETRY.ja.md)

At sunset in Gampo Port, the broad expanse of water looked like a flat slab with regularly striped ripples. The old implementation moved only normals on the GPU. The Gampo Port sea-surface GLB from Blender also had only 174 vertices and 172 triangles. Displacing those long triangles directly would break deformation along the coast or yield almost no real surface relief.

## Changes

- Only the existing Gampo Port water is subdivided at first load into triangles with edges no longer than 23 m. The result is **15,888 vertices / 31,277 triangles**, preserving source vertices, colors, and projected area. No new covering rectangle or additional draw call is used. No unfinished geometry is displayed if the vertex limit is exceeded.
- Three large swells from different directions now alter actual vertex heights. Slow wave groups and curved phase vary crest spacing. Normals from the existing six small ripples are filtered by camera distance and derivatives. Surface color and diffuse light remain, with strong specular reflection limited. The harbor interior uses less white spray than open sea.
- Distant offshore areas retain the low-cost sea surface. All 497 boundary vertices along Gampo Port’s shore stay on the original boundary, with displacement increasing gradually inland from that boundary into the water. On the natural coast near Najeong and Oryu Goara, optically shallow water represented by existing Blender coastal vertex colors adds briefly rising breakers and residual foam. Coastal terrain, breakwaters, roads, mesh ownership, and existing pause/frustum conditions did not change.

## Verification

- Node: 10/10. Tests verify exactly one water surface in the source GLB, preservation of Blender source colors, vertices, and area, maximum edge length, fixed boundaries, program keys, and distance, tab, and reduced-motion conditions.
- Vite and TypeScript build passed. Local Chromium SwiftShader opened Gampo Port and Oryu Goara Beach in the same canvas at **1280 px / 390 px**. Before/after used a fixed 16:40 KST, clear forecast, and identical camera input. Turning on sea motion changed the image; reduced motion produced identical consecutive frames. Only Gampo-related GLBs were served in the local comparison. No production or physical-device FPS was measured.
- Inputs are the project’s existing Blender GLBs, public coastal mapping, and Copernicus DSM. No new external textures, footage, or terrain data were added. This is a visual reconstruction, not a new survey of wave heights, water depths, tides, or port structures.

| Same time | Before | After |
|---|---|---|
| Gampo Port, low angle | ![Original Gampo Port water](../../renders/gampo-water-harbor-before.jpg) | ![Same angle with swells, foam, and softer reflections](../../renders/gampo-water-harbor-after.jpg) |
| Oryu Goara Beach | ![Original Oryu Goara Beach](../../renders/gampo-water-coast-before.jpg) | ![Water from the same spot at Oryu Goara Beach](../../renders/gampo-water-coast-after.jpg) |
