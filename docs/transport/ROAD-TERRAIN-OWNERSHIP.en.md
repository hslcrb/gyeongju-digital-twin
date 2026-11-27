# Gyeongju road terrain and asset ownership review

[Source](ROAD-TERRAIN-OWNERSHIP.ko.md) · English · [日本語](ROAD-TERRAIN-OWNERSHIP.ja.md)

## Issues confirmed on actual assets

- We reviewed global, city, and Gampo fallbacks; the National Route 4 connector; five road tiles; lanes and streetlights; tunnels; expressways; four tollgates; Poseok-ro and intercity terminal markings; and street paving separately. **15 local assets** were tested after actual Meshopt decoding. The northwest, northeast, and southeast road tiles and `road-detail.glb` are missing from this snapshot and are not marked complete.
- Surface roads in `road-detail.py` sample DSM elevation on the left, center, and right and lift the full set of points slightly. This reduces burial but does not reproduce graded cross-sections, cuts, fills, or retaining walls on slopes. The background uses 2× vertical exaggeration, so model percentages are not field measurements.
- The white quill with an orange-red base and the two teal glazed buildings suggest [Donggungwon and Bird Park](https://gyeongju.go.kr/epg/portal/page.do?menuId=410), but the screenshot camera was unavailable, so the location is not definitive. The candidate window contains the pavement for [OSM 1200047854, Gyeonggam-ro / National Route 4](https://www.openstreetmap.org/way/1200047854).
- Lateral offsets of −3/0/+3 m on 82 OSM centerline points provided 246 orthographic upper-face samples across two GLBs. **239 points** hit both global `primary` and auxiliary Route 4 pavement. Height differences were 2.625–7.670 m (median 4.580 m). This confirms **a local fallback conflict** between those files, not the same result for detailed northeast pavement.
- Across 82 sections sampled from the actual simulation DSM (250 m), the maximum absolute cross slope was **43.739%**. At E4750.27/N1603.29 m, a 4% section needs about 1.366 m of cut and 1.972 m of fill across opposite sides. The low side does not reach a gentle tie-in within 10 m. Flattening only the road without rebuilding the terrain and tie-in creates a new floating slab. The section script is for design review, not live use.

## Conditional responses

1. The vegetation mask marks only 1.5 m cells that fit entirely within fixed OSM road widths. It is emitted only with all five regional road tiles and the source and mesh road lists, leaving tree species, seed, and meshes intact. It does not apply to non-surface links or those tagged bridge, tunnel, underground, or building passage. No broad buffer clears roadside trees.
2. The candidate duplicate-geometry gate checks matching OSM IDs and centerlines, the real pavement and height in the current northeast tile, and the 2D triangle union of original and new ground. **It does not draw a broad rectangular mask.** Only original physical road triangles entirely covered by replacement pavement with a proven vertical separation, and their corresponding side and bottom triangles, are filtered through a separate index. If either installed file’s SHA-256, original primitive, or count differs, or if any detailed roads are unavailable, the existing roads remain. Unverified locations and ground contact are not arbitrarily cut, and bridge and tunnel meshes are kept separate.
3. The Blender review asset decodes GLBs with the **same index**, and only when every road is present. The original editable `.blend` remains intact. With the northeast tile missing, the conditional local change **did not activate**. Unit tests for union, fallback, and GLB index handoff are not proof of approval for the actual northeast road or a live rollout.

## Recheck

```bash
node scripts/audit-road-catalogue.mts assets --require-complete
node scripts/audit-birdpark-road-ownership.mts .
python scripts/review-birdpark-road-crossfall.py data
node scripts/birdpark-road-ownership.ts .
node --test tests/birdpark-road-transition.test.mjs tests/road-planting-mask.test.mjs
```

[Local catalog audit](measurements/road-catalogue-local.json) · [246 raw candidate overlap samples](measurements/birdpark-road-ownership-local.json) · [Candidate cross-sections](measurements/birdpark-road-crossfall-local.json)

Local SHA-256 reads: global `b2e79981c04bf62e4ec4c8206dc733eb985987b83d953fd7ea3ad4bec4c8b880`, Gampo connector `bdbe57eaeae1900c96415166ce3097cd197b91556e6aaaef8e03fa97e6a74131`, central `7f6e98440fdeb6695ec8efd99f39da890936935a577ddef39116c8ea410aec4c`, southwest `47c35cc9b3b24dcf89bb84571958c2d53b73c96aa1bac095f204713a86b685c3`. Source mapping © OpenStreetMap contributors, ODbL. Model figures are for reviewing terrain representation, not measurements or road design information.
