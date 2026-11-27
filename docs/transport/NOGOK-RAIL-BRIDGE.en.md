# Nogok Railway Bridge: replacing terrain-following tracks with a raised bridge mesh

[Source](NOGOK-RAIL-BRIDGE.ko.md) · English · [日本語](NOGOK-RAIL-BRIDGE.ja.md)

## Location and evidence

- This is the Donghae Line railway bridge over National Route 35, Bangudae-ro, in Nogok-ri, Naenam-myeon, Gyeongju, not the namesake road bridge. [Korea National Railway’s contemporary record](https://www.kr.or.kr/boardCnts/view.do?boardID=52&boardSeq=1103440) specifies 178 m overall, a 55 m composite steel span over Route 35 and PSC spans on either side. Green steel and concrete in the [construction photo](https://www.kr.or.kr/boardCnts/fileDown.do?fileSeq=dcd2dbf842cd62f61c8c93f36a2ca27d) guided the model. The green is from the installation photo; current paint is unverified.
- [OSM 654466308](https://www.openstreetmap.org/way/654466308) and [692532464](https://www.openstreetmap.org/way/692532464) are the two separate tracks across Route 35. Each shares nodes with two existing ways at either end, so the bridge follows the correct tracks. The OSM structural tags span about 190 m, longer than the official structure. Only 178 m is elevated superstructure; the short remainder meets existing levels as approach bed. The [Korail operating routes](https://info.korail.com/info/contents.do?key=1612) also confirm the Donghae Line.
- The regional file contains one citywide strip, `rail`, with 15,450 faces. Here it followed the terrain and crossed the road as a flat band. The road is untouched; its owning southwest tile remains separate from the bridge.

## Model and ownership

1. The two OSM centerlines retain position and separation. Blender meshes include four solid rails, 1.435 m inner gauge per track, sleepers, ballast, railside guards, concrete deck, bearings, piers, abutments and approach bed. The 55 m central steel girder is separate, with PSC forms and materials on either side. Outer span subdivisions, pier sizes, absolute height and approach slopes are approximations from public location, photos and terrain, not operational or structural designs.
2. The actual southwest pavement elevation was checked to keep the lowest girder above the road. Bases of six piers avoid original road surface bounds. No road markings, ramps, coordinates, heights or face indices changed.
3. Before deployment, verify hashes for the regional source, southwest tile and bridge GLB. The viewer also matches original `rail` vertex/index counts and exact tuples of the 38 target faces. Any mismatch keeps the old strip and hides the bridge. Success reversibly excludes 38 of 15,450 faces and preserves all others in order. Other bridges, tunnels and railway segments are unchanged.
4. Blender editing follows the same ownership. A unified city assembly only uses matching source hashes and indices; it does not render the new bridge over the original strip.

## Verification

| Check | Result |
|---|---:|
| Original southwest pavement samples | 2,952 |
| Minimum modeled girder-to-road clearance | 5.55 virtual m |
| Independent compressed export check | 40 points, minimum 5.556 virtual m |
| Modeled height error where the old strip joins | Maximum 0.070 virtual m |
| Locally replaced rail faces | 38 / 15,450 |
| Separate editable terrain and structure | 22 mesh groups |
| Tests and actual browser | 4 Node checks, 3 Chromium views before/after, 0 errors |

Values use vertically exaggerated model coordinates, not actual Route 35 clearance. Captures compare only original terrain, railway, southwest road and the new bridge with a matched camera, not every production layer or forest.

| Original road view | Corrected road view |
|---|---|
| ![Strip at terrain height](../renders/nogok-rail-bridge-web-980-road-before.jpg) | ![Bridge physically separate from the roadway](../renders/nogok-rail-bridge-web-980-road-after.jpg) |
| [Original overhead](../renders/nogok-rail-bridge-web-980-track-before.jpg) | [Corrected overhead](../renders/nogok-rail-bridge-web-980-track-after.jpg) |
| [Original mobile](../renders/nogok-rail-bridge-web-390-road-before.jpg) | [Corrected mobile](../renders/nogok-rail-bridge-web-390-road-after.jpg) |
| [Original Blender](../renders/nogok-rail-bridge-blender-before.jpg) | [Corrected Blender](../renders/nogok-rail-bridge-blender-after.jpg) |

## Reproduction

```sh
# data/nogok-rail-bridge.odbl.json = OSM input ways and node positions (including source response hash)
node scripts/extract-nogok-rendered-faces.ts assets/gyeongju.glb assets/road-network-southwest.glb data/nogok-rail-bridge.odbl.json /tmp/nogok-rendered.json
blender -b --python-exit-code 1 --python scripts/build-nogok-rail-bridge.py -- data/nogok-rail-bridge.odbl.json /tmp/nogok-rendered.json /tmp/nogok-model
# Project Meshopt build tool
npx gltfpack -i /tmp/nogok-model/nogok-rail-bridge.glb -o assets/nogok-rail-bridge.glb -cc -kn -km -ke
node scripts/finalize-nogok-proof.mts /tmp/nogok-model/nogok-rail-bridge-metrics.json assets/gyeongju.glb assets/nogok-rail-bridge.glb data/nogok-rail-bridge-metrics.json
NOGOK_FIXTURE_ASSETS=assets node --test tests/nogok-rail-bridge.test.mjs
```

Blender Python requires Shapely 2.1 or later. Run `npm run dev` at repository root then `CHROMIUM_BIN=chromium node scripts/nogok-web-proof/run-browser.ts` for browser comparison. For Blender comparison pass `before|after /tmp/nogok-rendered.json data/nogok-rail-bridge-metrics.json out.jpg` to `scripts/render-nogok-rail-proof.py` in that order, opening the revised .blend first for the after view.

Input maps © OpenStreetMap contributors, ODbL 1.0. [Source data](../../data/nogok-rail-bridge.odbl.json) · [Bridge/source checks](../../data/nogok-rail-bridge-metrics.json) · [Blender source](../../models/nogok-rail-bridge.blend)
