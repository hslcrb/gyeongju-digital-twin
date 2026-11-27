# Verifying the downtown edge and the Gyeongju–Gampo corridor

[Source](REGIONAL-CONTEXT.ko.md) · English · [日本語](REGIONAL-CONTEXT.ja.md)

## Keep zoomed-in areas within the wider model

The first detailed edition hid the entire world layer whenever the downtown tile opened. That helped inspect downtown on its own, but even a slight orbit exposed black space outside the tile, as if the model were separate from the rest of Gyeongju. Leaving the whole world visible behind it would draw thin pavement and buildings twice and let existing terrain or buildings cover the new model.

Only in downtown zoom, four vertical clipping planes apply to the world material. A point is removed only if it lies inside **all four** planes. The GLB window runs from x −0.85 to 1.12 km and z −2.39 to +0.33 km, with north in the negative direction. When close-up and world elevation interpolate the same source triangles, the masking reveals the world outside and removes duplicates inside. Automated checks verify that a point outside even one plane remains and that exiting restores the original material clipping. Gampo’s pier and coast were rebuilt from a newer DSM, so the same mask could leave a step. Gampo explicitly retains the independently framed zoom. Both places use the existing camera rather than stacking two canvases.

![Downtown zoom with the world still visible behind it, from a Chromium static build](../renders/gyeongju-city-context-web-1280.jpg)

## Downtown Gyeongju to Gampo

The route data and Blender output are maintained in a separate PR. The route follows OSM [relation 10727386](https://www.openstreetmap.org/relation/10727386), the standard National Route 4, and 115 ways with shared nodes verified across about 38.25 km. It distinguishes surface road, bridge symbols and the Tohamsan tunnel portals; it does not invent the tunnel interior as a bright line on the surface. Endpoints near Hwangnidan-gil and Gampo Harbor do not exactly coincide with existing attraction buttons, so no visible straight segment is used to bridge the jump. This is a route overview, not a guide for operations, navigation or driving.

The first framing used a fixed target and zoom. On an actual 1280px static build it showed the central mountain section well, but the Gampo connection at the right fell out of frame. The revised version fits the GLB bounding sphere to the narrower of the vertical and horizontal fields of view and then uses existing OrbitControls. At 1280×850 and 390×844, the GLB loaded once and selection, return and instructional text worked. Actual static-build captures log both views. The map is much narrower below the text on mobile, so it is not meant for reading both endpoint coordinates next to their colors. Existing zoom remains available.

| 1280×850 | 390×844 |
|---|---|
| ![Actual desktop world view showing the east–west corridor](../renders/gyeongju-corridor-web-1280.jpg) | ![Actual mobile view showing the east–west corridor](../renders/gyeongju-corridor-web-390.jpg) |

## Test scope

This PR followed the viewer baseline PR. The asset PR was included for testing; branches without the asset do not get the button. The new tests transpile only the small section under test with the project’s TypeScript tools, providing a path on Node versions that do not execute `.ts` directly. Local checks passed 11 unit and asset tests, a Vite 7.2.2 static build and desktop/mobile WebGL smoke tests. At that time the production site was behind Cloudflare Access. This branch neither altered production nor bypassed the gate.
