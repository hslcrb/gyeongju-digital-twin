# Adding facilities without rescanning unchanged terrain

[Source](WORLD-COMPOSITION-PERF.ko.md) · English · [日本語](WORLD-COMPOSITION-PERF.ja.md)

Previously, even a new GLB unrelated to the composition rules, such as an exhibition building, triggered a pass through the descendants of the regional, city, coastal and road meshes. Even if clipping windows and materials had not changed, the node traversal and rule checks had already run.

The new code records only the presence of assets each layer's rules actually consult. It remembers absent assets too, so previously visible geometry or the relevant terrain window updates as intended when the real facility arrives later. All-road-tile readiness, street-facade window coordinates and the replacement state of the Yonggul cliff have separate state. A new GLB group created during a version replacement always gets an initial pass. Its cache can be released as soon as the group disappears.

## Reproduction

```sh
git show 877377a9740887158c1ee664982cb9f33472cf8d:src/continuous-world.ts > src/before-composition.ts
node scripts/bench-world-composition.mjs src/before-composition.ts src/continuous-world.ts
rm src/before-composition.ts
node --test tests/continuous-world.test.mjs
```

The comparison used 53 asset arrivals, 180 mock meshes per base layer, three warmups and 14 measured runs for each version. This CPU test uses the real composition rules and dependency names; it does not measure web rendering, network performance or FPS.

| Measure | Before | After |
| --- | ---: | ---: |
| Nodes visited per run | 87,300 | 5,220 |
| Median elapsed time | 194.65 ms | 70.56 ms |
| Observed min–max | 116.68–570.99 ms | 58.02–199.92 ms |

Traversal fell by about 94.0% on the same input. CPU time includes differences in test group construction and scheduling; the screen does not necessarily accelerate in the same proportion. Regression checks cover independent facility loading, a replacement object, new clipping coordinates, and restoring the baseline view when a detailed model is removed.

## Sixth round: make the number of clipping windows dynamic

When new places overlapped a regional surface in 17 or more windows, the old fixed 16 slots quietly dropped the later entries. The shader formula is unchanged, but the window array now grows only in blocks of four to fit the actual count. A small layer has four slots; a busy layer with 17 windows has 20. If the active count falls, empty windows are disabled without repeatedly compiling the program. The external cache keys used by the water and forest shaders now incorporate the changing array size. Checks covered retaining the 17th coordinate, downtown compatibility and the water module's dynamic key. No claim is made about standard-resolution GPU FPS.

### Reduce passes that reattach forest and sea shaders when a GLB arrives

With sequential city-model loading, even an unrelated building used to trigger a search of the forest materials in every mounted GLB and the ocean materials in coastal GLBs. The composition result now returns only the places where a **material object actually changed**; processing is limited to the new GLB and those groups. If the clipping range changes but only values on the same material are updated, installation is not repeated. The existing city is still traversed once when the first forest layer becomes ready.

In a test mounting 60 mock layers one by one, group visits to search for forest materials fell from **1,890 to 62** and visits for ocean groups from **294 to 6**. Rendering rules, clipping and the water effect were preserved. These are code invocation counts, not measured FPS, transfer volume or a device's render time.
