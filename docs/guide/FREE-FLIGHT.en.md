# Free-flight camera

[Source](FREE-FLIGHT.ko.md) · English · [日本語](FREE-FLIGHT.ja.md)

Enable **Free Flight** in the upper right of the map or press `F`. Use `WASD` or the arrow keys to fly horizontally relative to your facing direction; `Q` descends, `E` climbs, `Shift` boosts speed, dragging with the mouse changes the view, and `Esc` exits. `Space` also climbs and `C` descends. Flight slows at low altitude; height and boost make it possible to cross the whole area quickly. The hint displays clearance above local ground. There is no touch-only flight control UI.

## Preventing ground penetration

- The visible terrain GLB triangles are transformed to world coordinates and stored in a grid index. At the same horizontal position, visible downtown and Gampo detail terrain, school grounds, and connectors take priority; where there is no detail terrain, flight uses the regional Copernicus DSM. It does not descend below the East Sea.
- Fast moves are sampled at horizontal intervals of at most 4 m. Holding descend or approaching a slope quickly does not push the camera below ground: it maintains at least 3.2 scene meters of clearance. Altitude uses existing scene coordinates; the terrain’s vertical display scale was not changed.
- This is not full physical collision against all building walls, vegetation, and vehicles. Flight turns off when the Draken train view takes control of the camera. Selecting a station or another location, or resetting to the regional view, restores normal observation mode.

## Verification

`node --test tests/flight-terrain.test.mts`: world transforms, detailed terrain priority, crossing a ridge within one frame, and minimum descent height.
After `npm run build`, run `CHROMIUM=/path/to/chromium SHOT_DIR=./out/flight node tests/browser-flight.ts`: the actual page moves to Tohamsan and holds boosted descent to verify that the camera remains 3.2 m above the DSM. It also checks WASD forward motion, climbing again, and exiting with Esc. [Real Chromium free-flight view over Tohamsan](../renders/gyeongju-free-flight-tohamsan.jpg).

## Ground surfaces of real burial mounds and exposed rocks

The flight ground index adds only the exact grass primitive from the optimized King Wonseong Tomb GLB and the closed exposed rock surfaces at Cheoksa and Jeonchon to the original regional DSM. Stone railings at the tomb, other buildings’ green roofs, decorations on sand edges, and thin grass are not ground. Cheoksa rocks affect flight height only while both the Gampo detail terrain and actual model are visible. This does not briefly force the camera to another place; the existing ground-contact rule applies on the next input.

Decoding the actual GPU assets showed that the center of King Wonseong’s mound is 6 m higher than the previous DSM. Holding Q with the same terrain formula stops the camera at least 3.2 displayed meters above the new mound. Rays on the three actual Cheoksa rock meshes were compared with flight samples; the previous Gampo height is used while detail terrain is inactive. Jeonchon likewise uses the top surface hit by an actual rock ray. This is neither full collision against all walls and barriers nor a model of water depth.

A separate repeatable keyboard regression covers the three actual locations. F enters flight, E raises the actual camera, and Q descends to the set ground clearance. W crosses horizontally varying terrain; loss of focus clears inputs, and Esc restores orbit mode. This tests camera and key-event behavior, not device responsiveness when software GPU rendering slows a 3D frame.
