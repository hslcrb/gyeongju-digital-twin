# Gyeongju roads: Blender sources and visualization

[Source](ROADS.ko.md) · English · [日本語](ROADS.ja.md)

This uses the Geofabrik South Korea OSM extract at replication sequence **4503**, **2026-11-24 21:21:23 UTC**, SHA-256 `5f698b9eecb45ca2365d8112f57e48939447c1fa4fb8d543a90845ccded03de8`. The build does not request the national source from the browser. Road linework was intersected with the two polygons and holes of Gyeongju boundary code `47130`. The modeling snapshot `data/road-detail.osm.odbl.json.gz` retains road IDs, ordered linework and only allowed civilian road tags so the computation can be verified.

## Scope and evidence

| Count | What it measures |
| --- | --- |
| 21,152 | Unique IDs for extracted road/path ways intersecting the city boundary, excluding `access=private/no`. |
| 21,494 | Surface pieces generated in Blender, above and below ground. Every input ID and piece was checked. |
| 21,116 | Above-ground surface pieces directly displayed, including 8 building passages at grade. |
| 378 | Tunnel/underpass surface pieces in a separate Blender layer, not requested by the default viewer. |
| 1,371 | Ways classified as bridges or positive layers. Heights are terrain-relative approximations, not plans or surveys. |
| 885 | Ways with original `lanes`. Only the 781 pieces satisfying length and geometry requirements were marked. |
| 162 / 30 | Public crossing nodes / stable road-aligned painted crossings backed by markings tags. |
| 29 / 24 | Original `lit=yes` ways / pieces meeting above-ground and road-type conditions. |
| 0 / 546 | Individually mapped OSM street-lamp nodes / visually estimated lamps on `lit=yes` segments. |

- `lanes` supports the lane count but not exact paint position, width, color or dash length. Tagged `width` takes precedence; otherwise road class and lane width provide an estimate. Where travel direction is known, opposing directions are separated by yellow, same-direction lanes by white. Roads without lane counts are not marked.
- Only tags like `crossing:markings=zebra` yield stripes. General tags such as `yes` without shape detail use a distinct neutral rendering. Crossings without signs or paint are not invented as zebras.
- Individually mapped `highway=street_lamp` differs from lit-road tag `lit=yes`. This snapshot had **zero** mapped lamps. Pole locations about every 35 m along above-ground `lit=yes` roads, their shapes and placement, are approximations, not real pole positions. `lit=no` and untagged roads were not lit indiscriminately.
- Regional distant terrain uses the same two-triangle interpolation of a 250 m DSM grid, and city detail terrain is derived from that same grid function. The Gampo close-up uses the existing 25 m DSM grid. Height discrepancies may leave road seams across the boundary. No claims are made about bridge clearance, medians, signal timings, access limits, or precise traffic guidance.
- The work does not exhaustively recreate land use, power infrastructure, private interiors, or every OSM object and relation. It covers public roads and paths and related visual markings and lighting.

## Editing and web exports

One Blender source (restoration below) separates surface, lane/crossing markings, and lamp collections. Spatial batches are 4 km wide and share touching points within each batch. The origin and scale match the Gyeongju integrated world, so no additional scene transform is needed. Asphalt, sidewalk paving, concrete and unpaved surfaces have separate materials. Surfaces are exported to central, northwest, northeast, southwest and southeast `road-network-*.glb` tiles; markings and lighting go in `road-detail.glb`, without duplicating meshes across the two sets. Lamp poles use lightly emissive lens materials, not multiple real-time lights.

## Blender visual check

![Two-way road through central Gyeongju buildings with white dashes, yellow centerline and visual street lamps along the path](../renders/gyeongju-roads-check.jpg)

We loaded the new roads with terrain and buildings from the existing downtown Blender scene and rendered them. The lamps indicate a lit road, not measured OSM lamp locations. This close check of marking depth and pole placement at scale complements the initial distant regional view. The installed Blender lacked OpenImageDenoise, so we verified a Cycles CPU render with it disabled.

## Reproduction

```sh
# Python: requires osmium and shapely. Check the source PBF header sequence and SHA-256.
python scripts/prepare-road-detail.py south-korea.osm.pbf data/gyeongju-scene.json.gz data/road-detail.osm.odbl.json.gz
node scripts/unpack-world-glbs.mjs out/world-editable

blender -b --python-exit-code 1 --python scripts/road-detail.py -- \
  --input data/road-detail.osm.odbl.json.gz --region data/gyeongju-scene.json.gz \
  --gampo data/gampo-dsm.json.gz --terrain-assets out/world-editable --out out/roads

for f in out/roads/*-raw.glb; do
  n=$(basename "$f" -raw.glb)
  npx --no-install gltfpack -i "$f" -o "assets/$n.glb" -cc -vpf -vn 12 -kn -km
done
node --test tests/road-detail.test.mjs
blender -b --python-exit-code 1 --python scripts/render-road-check.py -- out/roads/check.jpg
```

Sources: [Geofabrik South Korea](https://download.geofabrik.de/asia/south-korea.html), [© OpenStreetMap contributors and ODbL](https://www.openstreetmap.org/copyright), [lanes](https://wiki.openstreetmap.org/wiki/Key:lanes), [lit](https://wiki.openstreetmap.org/wiki/Key:lit), [street_lamp](https://wiki.openstreetmap.org/wiki/Tag:highway%3Dstreet_lamp).

### Opening the repository Blender source

The editable source is split into six binary blocks to stay within transfer limits. The commands restore them in order and do not write a result unless the original SHA-256 matches.

```sh
python scripts/reassemble-road-blend.py out/road-detail.blend
blender out/road-detail.blend
```

The [continuous world](../engineering/CONTINUOUS-WORLD.ko.md) keeps old roads until all five surface tiles are ready. Then replacement is simultaneous, including outlying roads. Railway, toll plazas and breakwaters from the old scene remain. Markings and light placements follow the table’s categories.

## Follow-up: meshing all previously skipped roads

Initially we skipped 386 tunnel and negative-layer pieces to render surface roads safely. This prevented mapping all 21,152 IDs to geometry. We revisited every boundary-clipped part from the same snapshot. Unfillable cases such as too-short fragments or repeated points now fail the whole build with their OSM ID and part number rather than being silently skipped. The results preserve the **21 applicable road/path classes** and existing access-tag exclusions for the public 2026-11-24 Geofabrik extract. They do not cover unmapped roads, `access=private/no`, areas outside the boundary, or all planned construction.

Eight `tunnel=building_passage` pieces without negative layers remain at grade. The other 378 tunnel or negative-layer pieces are below grade. [OSM tunnel tags](https://wiki.openstreetmap.org/wiki/Key:tunnel) and [layer tags](https://wiki.openstreetmap.org/wiki/Key:layer) give relative height, not measured depth. Underground height is a simple review approximation: subtract 3.2 m per layer from the same terrain interpolation. This is not a tunnel cross-section, portal, grade, interior-wall survey, or a driving simulation. No unsupported underground markings or lamps were added.

`road-mesh-coverage.json` records the PBF hash and per-way `[classification, face count]` in original piece order. All 21,152 IDs map to 21,494 pieces; every piece generated at least one face. `road-below-grade.glb` contains the 378 underground pieces in the same coordinates as the source. In the combined Blender file they are hidden by default under `City · road-below-grade`. To inspect them, enable the collection in the Outliner and hide terrain. Old replacement surface meshes are retained, hidden by default when all new tiles exist. The web omits the underground GLB from the default network list; it does not fetch or expose it if terrain is absent or the camera goes underneath.

![Blender road coverage render: blue surface roads, orange underground surfaces deliberately raised for inspection](../renders/gyeongju-road-coverage.jpg)

Only the review render raises underground surfaces in plan view. The source and live viewer apply no such height adjustment. After compression, only the central and southeast surface tiles differed. The lane/light GLB and three other tiles were byte-identical. Six Blender source fragments restore to SHA-256 `9941874110fe104da33265067aa07cc06d7ecddffe02c050c8bd214fd0484e5c`.

```sh
node scripts/unpack-world-glbs.mjs out/world-editable
blender -b --python-exit-code 1 --python scripts/assemble-world.blender.py -- out/world-editable out/gyeongju-world.blend
blender -b --python-exit-code 1 --python scripts/render-road-coverage.py -- out/roads/road-detail.blend docs/renders/gyeongju-road-coverage.jpg
```

## Fixing surfaces buried by terrain

Old surfaces copied centerline height to both edges. The uphill edge could sink into slopes, and faces up to 36 m long crossed intervening terrain rises. The combined Blender file also had overlapping regional and Gampo detail terrain. Sampling every ninth face per road tile, 3,364 of 73,445 points were at least 4 cm below rendered terrain. Worst observed penetration in Gampo’s overlap was 72.29 m.

The new export queries actual web GLB terrain triangles and seams at Woljeonggyo and the school. It drapes both edges and the center of wide roads separately, subdividing only where the surface crosses terrain. Triangle centroids and edge midpoints are tested and section heights adjusted as needed. Paint takes its height from the new road triangles, and bridges get thin sides. Tunnels remain separate and are not shown above water. The Blender world also clips downtown, Gampo and the two seams out of the regional terrain, as the web does. These are visualization heights, not surveyed road elevations.

```sh
node scripts/unpack-world-glbs.mjs out/world-editable
blender -b --python-exit-code 1 --python scripts/road-detail.py -- \
  --input data/road-detail.osm.odbl.json.gz --region data/gyeongju-scene.json.gz \
  --gampo data/gampo-dsm.json.gz --terrain-assets out/world-editable --out out/roads
# Run gltfpack as shown above to build the new GLBs, then rebuild the combined file.
node scripts/unpack-world-glbs.mjs out/world-editable
blender -b --python-exit-code 1 --python scripts/assemble-world.blender.py -- out/world-editable out/gyeongju-world.blend
blender -b --python-exit-code 1 --python scripts/check-road-ground-fit.py -- out/gyeongju-world.blend
```

In the final sample, 154 of 106,565 points (0.15%) were at least 4 cm below terrain, versus 3,364 of 73,445 (4.58%) before. Subdivision changes the sample count, so rates and worst cases are compared. The worst depth decreased from 72.29 m to 0.63 m. Small intersections can remain along the Gampo boundary and where terrain changes abruptly.
