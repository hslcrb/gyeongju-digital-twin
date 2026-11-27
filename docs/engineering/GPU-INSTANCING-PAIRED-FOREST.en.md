# Gyeongju Digital Twin development log: how far did GPU instancing expand?

November 27★, 2026 KST. The comparison uses [baseline commit `7ffe3913`](https://github.com/hslcrb/gyeongju-digital-twin/commit/7ffe39132eff3176be2b6512c3a65c0fce721d4b). Central Market, Bird Park, Daereungwon, and the Hwarang Exhibition Hall grounding and road changes are separate. This iteration did not change building placement, road coordinates, Blender originals, GLBs, species, or root positions. The goal was to find meshes submitted repeatedly and reduce draw calls while preserving the visible result as closely as possible.

## 1. Why we did not batch every mesh just to improve the count

Instancing helps when rendering multiple objects with the same vertex and index data and material, such as copies of one pine tree at different positions and rotations. Putting five unique buildings in separate single-instance groups still takes five draw calls and adds matrix and data management overhead. We do not force this method onto assets already merged into broad, unique meshes, such as different intersections in road tiles, curved terrain or a venue façade. Mesh merging and repeated rendering are different techniques.

Two GLB nodes can reference the same mesh index without the browser automatically drawing them once. We separately counted **mesh sharing inside a file**, **`EXT_mesh_gpu_instancing` already baked into a GLB**, and **the viewer's post-load `InstancedMesh`**. The [Khronos extension specification](https://github.com/KhronosGroup/glTF/tree/main/extensions/2.0/Vendor/EXT_mesh_gpu_instancing) and [Three.js InstancedMesh documentation](https://threejs.org/docs/#InstancedMesh) explain these distinctions and how instance bounds are handled. We did not refit existing extensions or Blender originals to a new file format.

### Complete baseline inventory and assets actually read

| Item | Result | Interpretation |
|---|---:|---|
| `assets/*.glb` in baseline Git tree | 139 | Complete inventory verified |
| GLBs with matching Git blob SHA whose headers were analyzed individually | 130 | Scope of mesh, material and instancing extension review |
| Mesh-referencing nodes in these 130 GLBs | 5,536 | Not the number of objects displayed in the world |
| Sum of source mesh primitives across nodes | 6,680 | Not measured GPU draw calls |
| GPU instancing nodes already stored in GLBs | 875 | File-level batches |
| Instance matrix rows in those nodes | 42,102 | Does not count trees placed at runtime by the regional forest algorithm |
| Opaque single-primitive candidates still stored as individual nodes | 76 groups · 319 nodes | Based on matching mesh indices, not similar names |
| Additional aliases with different mesh indices but matching index and attribute references under these conditions | 0 groups | Does not rule out identical bytes stored in different ranges |

Downtown `city-detail.glb` was excluded because the local blob differed from the baseline. The eight GLBs `gyeongju-world-park`, `hwangnamgwan`, `hwangridan-center`, `road-detail`, `road-network-northeast`, `road-network-northwest`, `road-network-southeast` and `woljeonggyo` lacked baseline bytes for this local check. We did not substitute other versions and count these nine as verified. The [full 139-file list](measurements/gpu-instancing-baseline-manifest.json) with baseline SHAs, [per-file results and reasons for omissions](measurements/gpu-instancing-baseline-audit.json) and [audit script](../../scripts/audit-gpu-instancing.mts) are separate. This iteration did not add a file download feature or modify CDN authentication.

## 2. Bottleneck: vegetation was already batched, but nearby standalone meshes remained

The existing regional forest uses GPU instancing to draw the same tree assets at multiple camera-distance levels. Blender GLBs at major sites already export dense tree tiles as extension instances. Individually authored trees outside the tiles, however, remained as `...Near_single_...` and `...Far_single_...`. Two poses share a root and each tree passes two distance-dependent material constants to smooth the boundary between its layers. Even when the model is identical, those constants differ, so these meshes could not simply join the existing static batches for Cheomseongdae and Hwangnam Sand.

Instead of changing individual tree positions and names, we moved just the two material floats to GPU per-instance attributes. The first defines the crossover mask split between near and far layers; the second defines retention of the authored placement over a longer distance. Near and far layers at the same root retain the original complementary masks. Neither value is copied from another tree in the group. Sway, species, shape and authored materials are unchanged. Temporarily using a regular mesh also runs through the same masking function.

Existing GLB extension instances are not rebatched. Original forest boundaries, road tree-exclusion polygons and authored static objects are unchanged. Batch values may change when the viewpoint moves or the camera rotates. When a frame only needs to redraw the sky or sea from a stationary viewpoint, the CPU does not upload instance matrices again.

## 3. Experiments and decisions

### Attempt A: open the existing static batching path to every asset name

An earlier road-facility experiment cut draw calls from 186 to 176 with the same triangle count and comparison pixels, but median software rendering time rose from 0.4 to 0.6ms at 390px and 0.3 to 0.5ms at 900px. Better call counts were not enough to enable a regression by default. This iteration leaves the default unchanged. Only the previously verified cases at Cheomseongdae (42→26) and Hwangnam Sand (32→30) remain. [Prior static batching camera details and raw data](STATIC-WORLD-GPU-BATCHES.ko.md).

### Attempt B: submit every tree instance in a cell together

The first implementation sent individual off-screen trees to the GPU whenever the whole batch's bounding sphere touched the view. At Danseoksan's far 390px view, draw calls held at 17 but submitted triangles rose from 89,477 to 95,567. At the 900px mixed distance, both worsened: 8→9 draw calls and 55,387→58,651 triangles. The first browser verification failed here. A visual match alone was not enough. This differed from the [prior regional forest validation](FOREST-RENDER-CONTINUITY.ko.md), which deliberately submitted more triangles to preserve additional canopy at 850m. Here it was unnecessary submission of invisible trees, not intentional retention of distant canopy.

### Attempt C: share camera-culled instances across every render pass

A tree invisible to the main camera can be visible to a light camera and cast a shadow on another object. Reusing a compacted slot array across those cameras can remove shadows that should be visible even when the tree itself is off-screen. To avoid that, shadow-**casting** meshes and custom depth/distance materials stay on the existing path. The group key preserves whether a visible tree **receives** shadows as before. As a result, Danseoksan has zero new batches here because its regular tree candidates were excluded by the shadow checks. Near and far views were retested without claiming an optimization that did not apply.

### Adopted: same cell and state, compact only visible objects for each camera

- Only authored standalone meshes with matching materials and vertex data are grouped within 80m cells. Near/far, shadow receiving, layers and render order are distinct. Transparent meshes, custom callbacks and shaders, mirrored or sheared transforms and pre-existing instances conservatively stay on the old path.
- Use the original individual bounding spheres to test view visibility. Replace draw calls only when two or more candidates in a group are visible; if only one is visible, use the original regular mesh.
- Relative matrix translations are anchored at the first object in the cell. This avoids losing centimeter-level precision in authored positions by writing large absolute coordinates at the east or south of Gyeongju directly into per-instance 32-bit arrays.
- GPU attributes contain the current slot matrix, near-transition ratio and retention ratio. Do not upload if the previous slots and values remain the same despite camera movement. Camera rotation in place cannot be skipped just because the position is unchanged, so the projection matrix is included in comparisons.
- Do not delete source files or objects. New instances are not raycast targets, preventing duplicate hits on the same geometry. When batching fails or eligibility is not met, the original node renders.

## 4. What we verified and how

Unit checks cover combining matching materials and geometry in one draw, preserving different transition values per tree, reconstructing world positions, separating negative scale, shadow states, custom hooks and cell edges, and applying an updated frustum when a camera rotates in place. Two new tests initially failed with zero batches; both passed after implementation. Seven focused tests, including static batching, passed.

The browser loaded 10 actual GLBs with Three.js and Meshopt. Both paths used the same models, cameras, lights and render sizes; only the optimization was toggled. Tests used 390×300 and 900×520 at three distances each, for 60 pairs. Snapshots count pixels with a difference greater than 3 in a color channel; draw calls and submitted triangles are read directly from the WebGL renderer. We alternated the paths 11 times per condition at identical camera offsets. This is software ANGLE/SwiftShader, whose GPU workload and display timing differ from physical devices. Values quantized to 0.1ms are not extrapolated into responsiveness improvements. Shadow pass optimization, 4K, VR, native mobile hardware and citywide fly-through FPS are outside the table's scope.
### Results

The new path reduced calls at **seven sites**. Of 60 total pairs, **39 decreased**, 21 were unchanged, and zero increased. Submitted triangle counts matched in every pair. At most 0.0043% (5/117000) of pixels differed by more than 3. The allowed maximum is 0.1%.

| Site | Draw calls at 390px, near/middle/far | Draw calls at 900px, near/middle/far | New batch candidates |
|---|---|---|---:|
| Danseoksan | 2→2 / 8→8 / 17→17 | 3→3 / 8→8 / 19→19 | 0 |
| Northern Bomun edge | 4→4 / 4→4 / 4→4 | 4→4 / 4→4 / 4→4 | 0 |
| West shore forest of Bomun Lake | 11→10 / 10→8 / 11→9 | 11→10 / 10→8 / 14→11 | 8 |
| Bukcheon flower path | 64→64 / 85→85 / 100→100 | 64→64 / 85→85 / 100→100 | 0 |
| Gwanseong pine grove | 14→13 / 22→20 / 18→16 | 18→16 / 22→20 / 18→16 | 4 |
| Oreung | 72→71 / 77→76 / 82→80 | 80→79 / 87→85 / 89→87 | 4 |
| Hwangseong Park | 27→26 / 32→31 / 42→41 | 30→29 / 34→33 / 50→49 | 4 |
| Samneung | 15→15 / 23→23 / 42→34 | 16→16 / 26→25 / 43→34 | 12 |
| Tohamsan | 12→11 / 44→34 / 49→35 | 13→12 / 45→35 / 49→35 | 6 |
| Left bank of Seocheon | 70→69 / 72→71 / 71→70 | 72→71 / 72→71 / 72→71 | 2 |

| Representative 900px far views | Draw calls | Submitted triangles | Median render+LOD over 11 runs, ms |
|---|---:|---:|---:|
| Tohamsan | 49→35 | 171,834 | 0.20 → 0.10 |
| Samneung | 43→34 | 420,971 | 0.20 → 0.10 |
| West shore forest of Bomun Lake | 14→11 | 51,260 | 0.10 → 0.10 |
| Hwangseong Park | 50→49 | 617,998 | 0.20 → 0.30 |

Even when draw calls decreased, software timings hit the 0.1ms resolution or rose a little. One park saved just one call while incurring a separate visibility check. We did not conclude that the approach always raises the frame rate. Physical-device checks should include travel between downtown and forest, rotation with only sky visible, nighttime shadows, 95th-percentile frame time and memory.

### Render records

The comparison below uses the same model, camera and lighting on the west side of Bomun Lake. This is an isolated asset test, so world terrain and sea are absent. The actual viewer captures show the asset in context.

| Baseline render at 900px | GPU-instanced render at 900px |
|---|---|
| ![Bomun Lake baseline](../renders/gpu-bomun-900-before.jpg) | ![Bomun Lake with instancing](../renders/gpu-bomun-900-after.jpg) |

[390px before](../renders/gpu-bomun-390-before.jpg) · [390px after](../renders/gpu-bomun-390-after.jpg) · [Bomun Lake in actual viewer at 1280px](../renders/gpu-bomun-viewer-1280.jpg) · [Samneung in actual viewer at 390px](../renders/gpu-samneung-viewer-390.jpg)

We opened the actual Vite build in Chromium and browsed West Bomun Lake and Samneung at 390px and 1280px. The target layers loaded and retained their existing detail levels. All four scenes rendered without WebGL shader or page errors. Some local roads were missing, so this does not establish that the whole deployed network was verified.

## 5. Commands and file index

```sh
npm ci
node scripts/audit-gpu-instancing.mts assets docs/engineering/measurements/gpu-instancing-baseline-manifest.json > gpu-inventory.json
node --test tests/paired-model-lod.test.mjs tests/static-world-batches.test.mjs
CHROMIUM=/path/to/chromium PROOF_IMAGE_DIR=./gpu-captures node tests/measure-paired-gpu.ts > gpu-webgl.json
npm run build
```

- [Renderer changes](../../src/paired-model-lod.ts), [distance, cell, shadow and rotation regression tests](../../tests/paired-model-lod.test.mjs), [browser measurement scene](../../tests/browser-fixtures/paired-gpu.html), [raw measurements for all 60 pairs](measurements/gpu-instancing-paired-webgl.json).
- Local type checking and Vite build passed. The existing 500kB chunk warning remains. The local suite passed 417/427; we did not count 10 failures in a snapshot lacking major canonical GLBs for Gyeongju World, Woljeonggyo and roads among others. The formal build is checked separately against the full GitHub file set.
- Danseoksan, northern Bomun and Bukcheon had no new batches and retain the earlier path. The Bukcheon GLB already contains 204 extension instance nodes. Unique buildings, roads, coastal and vehicle meshes are not reshaped just to instance them. Position, appearance, lighting, collisions and waves take priority.

## Follow-up: all 139 original baseline GLBs re-audited

The nine files we initially could not open were later retrieved from the authorized source repository. We re-audited **139/139** files whose SHA and bytes matched the baseline. There were **6,383** mesh-referencing nodes and **7,527** primitives counted through nodes. The additional nine files did not increase counts of 875 built-in GPU instance nodes, 42,102 placement rows or 76 groups/319 nodes eligible for repeated single-primitive batching. [Complete baseline results JSON](measurements/gpu-instancing-all-139-baseline.json). This is a complete count at the same baseline commit, not a claim that all unique meshes use the new runtime instancing.
