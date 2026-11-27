# Gyeongju procedural forest: GPU buffer reuse and terrain/building clearance

[Source](FOREST-GPU-CLEARANCE.ko.md) · English · [日本語](FOREST-GPU-CLEARANCE.ja.md)

The forest already used GPU instancing by distance tier, species, mesh, and material instead of drawing trees one by one. But every update after the camera moved at least 64 m discarded and recreated all nearby GPU buffers. Placement could diverge from the visible ground, and procedural trees could grow through new buildings unless each building had its own exclusion area.

- The same mesh and material now keep their InstancedMesh. Only the active count and written matrix/color ranges change. Reallocation happens only if capacity is exceeded or the source changes. Different materials have not been combined into one draw call.
- Trunks follow the visible DSM and detailed site surfaces. Ground is sampled at the trunk center and four surrounding points; steep breaks are avoided. Height correction is bounded to prevent floating trees on slopes. Far canopies and near source meshes use identical placement values.
- Walls and roofs are checked against actual static mesh triangles and building height. If a circle enclosing the canopy overlaps the building, the procedural tree is omitted. Using more than broad bounding boxes preserves empty concave corners. Hidden buildings are excluded, and static GPU copies are evaluated with their actual instance matrices. Only areas near changed scene objects are invalidated; candidates elsewhere remain cached. The current visibility mask is checked even after material replacement.
- Existing road and park planting exclusions are retained. This affects the regional procedural forest, not every hand-planted tree in individual Blender landscapes. Areas without a sampled surface fall back to the original ESA pack height. Some roots may be partially buried for natural contact. Canopy clearance is conservative and does not simulate collision for individual leaves.

## Actual WebGL verification

Chromium SwiftShader, 4× MSAA, 1,000×620. The real ESA cover, displayed DSM, and species-specific Blender GLBs were loaded. The yellow box is a test mesh representing a new building at the same location, not a real building there. The camera and lighting are identical.

![Before: trees pass through the test building roof](../renders/forest-clearance-before.jpg)
![After: overlapping canopies are removed and the surrounding forest remains](../renders/forest-clearance-after.jpg)

- Procedural tree instances at the building center: **2 → 0**, counting each distance-tier representation of the same tree.
- An adjacent far canopy anchor was **0.120 m below** the DSM before the change. Afterward, the sampled anchor was above the terrain.
- This scene used **20 draws** both before and after. After warming 22 GPU batches and traversing the same camera positions eight times, **new allocations fell from 138 to 0**. This measured buffer allocations, not FPS on devices.
- The first actual terrain and building checks add cost. Camera movement timings and [raw measurements](measurements/forest-clearance-measurements.json) are recorded separately. Eight isolated updates took about 243.5→245.6 ms; a reproduction with the full integrated changes took 258.0→309.9 ms. Both runs reduced allocation churn, but neither establishes a CPU time or FPS improvement.

Unit verification: node --test tests/forest-clearance.test.mts

To reproduce in WebGL, extract the old module to a temporary file and supply the Chromium path. Do not commit the comparison module.

    git show f6c76692:src/gyeongju-forest.ts > src/gyeongju-forest-baseline.ts
    CHROMIUM=/path/to/chromium node tests/measure-forest-clearance-web.ts
    rm src/gyeongju-forest-baseline.ts
