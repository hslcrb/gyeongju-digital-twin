# Route 20 bridge join, northern Gyeongju: terrain candidate under review, not deployed

[Source](ROUTE20-JOIN-REVIEW.ko.md) · English · [日本語](ROUTE20-JOIN-REVIEW.ja.md)

This records **one exact join** found while working on expressway markings and guardrails. The terrain repair candidate is a research render only and is not in the current production scene.

## What overlaps at the same spot

[1000658310 ↔ 1000658311](https://www.openstreetmap.org/node/9236627249), [1000658312 ↔ 1000658313](https://www.openstreetmap.org/node/9236627251): OSM bridge and mainline ways share the same end node in each travel direction. Road data and detailed expressway data contain the same IDs. Three different sources overlap at this point:

1. Actual mainline and bridge pavement in the expressway layer.
2. The regional Copernicus DSM. Approximate elevations obscure narrow bridge paving and produce green triangles.
3. `Surface_Public_Asphalt_1_6` in the northeast general-road tile. That material group contains adjacent physical roads as well as the expressway. Of the five detailed road tiles inspected directly, only the northeast tile contained real pavement geometry here.

At E 4,288.2/N 24,118.94 m, for example, the original expressway elevation is 164.451 m, the northeast tile 166.688 m, and the regional ground 164.267 m. Lowering terrain alone leaves the northeast tile above the road. These are project coordinates and heights, not survey values.

## Research terrain candidate results

We used the actual expressway pavement triangles within E 4,238–4,311 m/N 24,083–24,146 m to build a candidate that lowers only the covering ground. The road and terrain originals were unchanged. Edges of the new ground connect to existing triangle boundaries, vertex colors, and surface normals.

| Northern Gyeongju junction check | Result |
|---|---:|
| Actual expressway pavement samples checked | 682 |
| Points occluded by regional terrain | 293 → 0 with candidate |
| Maximum terrain seam difference across 80 samples | 0.000745 virtual m |
| Northeast tile overlaps / of those, points covering expressway | 682 / 567 |
| Height difference between northeast source and detailed expressway | −4.25 to +7.52 virtual m |

Both views below show only the original expressway, the supplementary markings, and regional terrain side by side. **This is not production with the actual northeast roads enabled.** That tile was not removed from the research candidate regardless of visibility. Real interchange and tunnel structures were not independently evaluated.

| Original regional terrain | Research terrain candidate |
|---|---|
| ![Original terrain covering the road](../renders/route20-fallback-before.jpg) | ![Isolated ground correction](../renders/route20-fallback-after.jpg) |

## Next approval criteria

At general-road authoring time, record the original IDs for the four ways above for each `Surface`, `DeckEdge`, and `Marking` face. Selectively exclude only exactly shared expressway faces, then recheck numerically that existing adjacent access roads, bridges, and both carriageways are preserved. In a real scene with both road tiles active, reevaluate continuity of bridge-to-mainline end nodes, width, and grades. **Hiding the entire shared asphalt group or clipping with a bounding box is not approved.**

```bash
node scripts/audit-route20-join.mjs assets /tmp/route20-context.json
blender -b --python-exit-code 1 --python scripts/build-route20-ground-candidate.py -- /tmp/route20-context.json /tmp/route20-research
node scripts/check-route20-ground-candidate.mjs /tmp/route20-context.json /tmp/route20-research/route20-ground-candidate.glb
```

Blender Python: Shapely 2.1 or later. [Shape ownership, hashes, and sample results](../../data/route20-fallback-audit.json). Location source © OpenStreetMap contributors / ODbL 1.0.

[Editable research Blender file](../../models/research/route20-ground-candidate.blend). The model is not in the assets directory used by the default viewer. Its corrected state is not a production road repair.
