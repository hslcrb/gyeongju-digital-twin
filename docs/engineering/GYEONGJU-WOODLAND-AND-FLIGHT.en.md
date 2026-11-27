# Gyeongju: continuous woodland, lane markings, Gampo waves, and free flight

[Source](GYEONGJU-WOODLAND-AND-FLIGHT.ko.md) · English · [日本語](GYEONGJU-WOODLAND-AND-FLIGHT.ja.md)

## The same forest as you approach the mountains

The project keeps the existing Gyeongju DSM ridges and ESA canopy coverage. Within that coverage, neighboring cell continuity, surrounding height and slope, and stand variation at several scales distinguish broad continuous canopies, thinning forest edges, and sharp ridges. We do not divide grid cells into quarters and plant equal numbers of trees. The precise locations and species of individual trees on screen are not surveyed.

Near and far views no longer use separate tree lists. A tree selected in the distance retains its key, root coordinates, species, height, width, and orientation among the middle- and near-distance candidates. As the camera approaches, small crowns fill in around it, and some crowns switch to actual GLBs at the same locations. Duplicate models are hidden. At distances where individual crowns are too small to read, an irregular wooded texture remains within satellite-detected coverage. No separate oversized trees are planted just for the distance.

![Actual Blender Cycles verification render of continuous crowns on Tohamsan’s slope](../renders/gyeongju-woodland-v2-cycles.jpg)

![Chromium capture showing the same crown layout and real 3D trees at close range](../renders/gyeongju-woodland-v2-web.jpg)

[Editable Tohamsan Blender sample](../../models/gyeongju-forest-sample.blend) · [ESA, OSM, and CC0 sources and earlier renders](GYEONGJU-FORESTS.ko.md)

## Roads and the sea off Gampo

The [Poseok-ro–Cheomseong-ro intersection](../transport/POSEOK-LANE-MARKINGS.ko.md) adds eight edge lines, three yellow centerlines, and four stop lines as solid meshes fitted to the pavement on its four approaches. No centerline was forced onto the one-way approach, and no undocumented crosswalks or arrows were added. **Real-world marking positions and styles are approximated.** The existing Gyeongju road network, pavement details, and signals are unchanged.

![Blender render checking road contact for the markings on the four Poseok-ro and Cheomseong-ro approaches](../renders/poseok-lane-markings.jpg)

The sea off Gampo combines six wave groups with different directions, wavelengths, and periods within the existing coastline mesh. Foam follows the crests, and reflected light moves with the surface angle. This is a surface-material simulation, not a replay of actual observed wave heights. It updates continuously only when the sea is close and in view and honors reduced motion. The conceptual circle that obscured the harbor is hidden when the detailed model is present.

![Actual WebGL view of animated irregular waves at Gampo Harbor](../renders/gyeongju-gampo-waves.jpg)

## Free flight

Start with **Free Flight** or `F`. Move with `WASD`, climb with `E`, descend with `Q`, boost with `Shift`, drag to look, and exit with `Esc`. Existing place and Draken viewpoints do not take control of the camera while it is flying. [Free-flight design and browser verification](../guide/FREE-FLIGHT.ko.md).

## Verification scope

- Forest: We reopened the Tohamsan sample in Blender with about 44,500 editable linked instances and a fixed seed. We compared representative distant and nearby tree keys and checked that new trees did not appear outside satellite coverage. The distant ridge keeps the existing DSM resolution.
- Markings: Raycasts against the actual compressed asphalt GLB verified contact at the calculated paint heights.
- Waves: Comparing frames at different times in a browser with the actual Gampo model showed changes in water pixels. Consecutive reduced-motion frames matched. The development-log figure shows one frame.
- Flight: Holding boosted descent on Tohamsan maintained at least 3.2 m above ground. WASD movement, climbing again, and exiting were checked in a real browser. This does not cover building or tree collisions.
