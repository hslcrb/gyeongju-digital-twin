# Wonhwa-ro: crossings mapped as ways and a footpath bollard

[Source](WONHWA-TAGGED-ROAD-FEATURES.ko.md) · English · [日本語](WONHWA-TAGGED-ROAD-FEATURES.ja.md)

## The missing features

The regional road bake reads painted `highway=crossing` **nodes**. OSM can also map a connecting **way** as a crossing; a clearly tagged zebra way was omitted if the corresponding node lacked the tag. Rather than add lines from road class, width or `lanes=4`, we read this missing feature type and checked it against the actual Blender pavement.

The [downtown OSM map API extract](https://api.openstreetmap.org/api/0.6/map?bbox=129.1980000,35.8270000,129.2260000,35.8450000) of November 27★, 2026 includes 13 candidate ways, 20 crossing nodes and nine bollard nodes. The six `crossing:markings=yes` ways lack verified patterns and were not made into zebras. Of seven with both `footway=crossing` and `crossing:markings=zebra`, three also passed road-fit checks.

| Public evidence | Connected road | Stripes or objects |
| --- | --- | ---: |
| [way 539994236](https://www.openstreetmap.org/way/539994236) | Wonhwa-ro connections on both sides | 11 |
| [way 539994237](https://www.openstreetmap.org/way/539994237) | One section of Wonhwa-ro | 7 |
| [way 539994240](https://www.openstreetmap.org/way/539994240) | Wonhwa-ro segment tagged four lanes | 14 |
| [node 903876985](https://www.openstreetmap.org/node/903876985) | [Pedestrian-only gravel way 42437238](https://www.openstreetmap.org/way/42437238) | 1 fixed bollard |

Public maps support crossing **location/type** and bollard **location/fixed status**. Stripe count, width and spacing and bollard color, material and size were not verified by plans or surveys. The editing model uses 0.40 m stripes, 0.86 m pitch, about 3.05 m across, and an estimated 0.77 m bollard body. Do not use these signs or marks for traffic safety or driving decisions.

## Comparing source and actual pavement

1. **Extract.** Convert with the same geographic origin. Original XML SHA-256 `265d6e5d4dd4e99d42014e8948a59e7e0148a1d9d8b134288b8a10111f33f370`. Relevant IDs, URLs and tags are in the [public evidence JSON](../../data/tagged-road-features.osm.odbl.json); the app and Blender make no live API calls.
2. **Fit to current roads.** GLTFLoader decodes the current [central road GLB](../../assets/road-network-central.glb), `7f6e98440fdeb6695ec8efd99f39da890936935a577ddef39116c8ea410aec4c`. Shared original nodes connect carriageway and crossing way; each stripe follows the road tangent and crossing bends. Rays against the road and output avoid floating stripes, islands, or protruding ground and sidewalks. This is a model fit across two sources, not live traffic data.
3. **Reject duplicates and ambiguities.** [539994242](https://www.openstreetmap.org/way/539994242) and [539994243](https://www.openstreetmap.org/way/539994243) are excluded because nearby nodes already explicitly mark them. [539994238](https://www.openstreetmap.org/way/539994238) bends across a multi-direction refuge and does not meet simple strip logic. For [539994241](https://www.openstreetmap.org/way/539994241), only 14 of 21 stripes had full asphalt contact, so the entire set was held back. The other eight bollards lack evidence of fixed status, a matching public pathway, or support outside the roadway.
4. **Build geometry.** The stripes are thin closed solids, not tall plates. An initial 0.02 m lift cast shadows, so the rebake sinks bases 0.004 m into pavement and raises tops only 0.010 m. No original pavement, markings, material, tiles, ground or fixtures are overwritten. The footpath bollard's base, body and band are separate; the low base sinks into the path.
5. **Gate deployment.** Display requires all five road tiles and old `road-detail.glb`, plus central-tile SHA matching Blender metadata. Existing crossing triangles are checked against new footprints buffered by 0.75 m. An overlap hides only that new crossing, preserving original paint and pavement. Missing or changed hashes hide the whole overlay. No unrelated tile surfaces, lanes or mass lighting are added.

## Verification

- Seven tagged zebras → three and 32 stripes; one fixed bollard supported by location data. All 768 fit samples were checked against matching pavement, and the current triangle indices are retained.
- 3,216 actual Meshopt output vertices were raycast against pavement. Asset size 23,088 B; no photographs or external font or texture requests. Reopened Blender contains six closed meshes and 3,220 triangles.
- Tests cover geometry generation, missing source, replacement and overlap fallback. The environment lacks the full markings and three regional tiles, so **a production-wide overlap check is not locally complete**. Tests below apply the conditions to actual GLBs wherever all files exist. Local Vite passed with the overlay hidden when files are absent.
- Both images are **Blender Cycles comparisons** using actual pavement and footpath geometry, matched lighting and neutral colors, toggling only new geometry. Without all original markings they are not production scenes, street photos or design drawings.

| Before | After |
| --- | --- |
| ![Original Wonhwa-ro surface and crossing path](../renders/wonhwa-tagged-road-before.jpg) | ![Zebra-tagged model stripes on the same surface](../renders/wonhwa-tagged-road-after.jpg) |

## Files and reproduction

[Editable Blender](../../models/tagged-road-features.blend) · [Web GLB](../../assets/tagged-road-features.glb) · [Pavement fit and exclusions](../../data/tagged-road-features.fit.json)

    # A new OSM XML snapshot requires source review and an updated source hash.
    python scripts/extract-wonhwa-tagged-road-features.py source.osm data/tagged-road-features.osm.odbl.json
    node scripts/fit-wonhwa-tagged-road-features.mjs data/tagged-road-features.osm.odbl.json assets/road-network-central.glb data/tagged-road-features.fit.json
    blender -b --python-exit-code 1 --python scripts/build-wonhwa-tagged-road-features.py -- data/tagged-road-features.fit.json out/tagged-roads
    node_modules/.bin/gltfpack -i out/tagged-roads/tagged-road-features-raw.glb -o assets/tagged-road-features.glb -c -kn -km -ke -vpf -vp 20
    blender -b --python-exit-code 1 --python scripts/verify-wonhwa-tagged-road-features.blender.py -- out/tagged-roads/tagged-road-features.blend
    node --test tests/tagged-road-features.test.mjs
    # all five road-network tiles + road-detail present only:
    TAGGED_ROAD_REQUIRE_FULL=1 node --test tests/tagged-road-features.test.mjs

Map data: [© OpenStreetMap contributors / ODbL](https://www.openstreetmap.org/copyright).
