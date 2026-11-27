# How sources, meshes, rendering, and review fit together in the Gyeongju world

## 1. What is documented and what is approximate?

The [Ministry of Land, Infrastructure and Transport's GIS integrated building information](https://www.data.go.kr/data/15083092/fileData.do) is an SHP dataset combining building outlines with attributes from the building register. We checked the [VWorld product page](https://www.vworld.kr/dtmk/dtmk_ntads_s002.do?svcCde=NA&dsId=18) and the Gyeongsangbuk-do supply entry. On November 27★, 2026, the byte-range read for the supply entry returned HTTP 503, so we did not obtain the official SHP. [BuildingHUB](https://www.hub.go.kr/portal/psg/idx-arch-data-sub.do) is another source for checking registered attributes, but different building keys or multiple buildings on the same parcel must not be merged by address alone.

The current comparison uses building geometry from the three existing base layers and 7,814 OSM outlines. The [district review table](../data/building-review-by-district.json) breaks down 4,020 exact ID matches, 38 outlines for review, and 3,756 candidates with no counterpart in the three base layers across 22 eup, myeon, and dong districts. Points that fall into both boundaries or into neither are counted separately. There are 71 residential-tagged candidates in the eup and myeon areas. Of all candidates on hold, 541 have a height or floor-count hint. These counts neither prove absence from the existing detailed facility GLBs nor give the real number of buildings.

Candidates are grouped into 500m cells, then compared against site photographs and the actual ground, road, and separate-building meshes. We do not extrude all buildings on the strength of a count, or invent a facade that is not photographed. Each change records one overlap decision and the date of its evidence, distinguishes features that photographs confirm from those they do not, and leaves reproducible wall, roof, and base meshes. OSM-derived inputs follow the sources and licenses listed in the [building comparison guide](../data/GYEONGJU-BUILDINGS-COVERAGE.ko.md). Any new building-register collection is limited to information needed for the exterior.

## 2. Systems and algorithms

```mermaid
flowchart TD
  A[Public maps, official sources, and public exterior photographs] --> B[Coordinates, dates, original identifiers, and licenses]
  B --> C[Check by district against existing buildings and roads]
  C --> D[Editable Blender mesh and source coordinates]
  D --> E[GLB export and Meshopt compression]
  E --> F[Check ground contact, collisions, overlap, and file identity]
  F --> G{Does the source match?}
  G -->|Verified| H[Replace only the target or add a new asset]
  G -->|Mismatch or missing| I[Keep existing assets and report the hold]
  H --> J[Camera, nighttime lighting, MSAA or optional edge pass]
  J --> K[Before and after renders, review comments, and small PRs]
```

- Coordinates are converted from external WGS84 to the reference point and world easting and northing only once. The source world coordinates are checked before combining GLBs that may use different projections or vertical datums. The regional DSM is not treated as a detailed survey.
- Building-outline comparison uses the intersection-over-union ratio for existing matching IDs. Openings and facade materials cannot be confirmed from these display data alone. Point-in-polygon classification in eup, myeon, and dong districts excludes holes; points disputed by boundaries are not assigned arbitrarily to another district.
- New terrain, paving, and railroad geometry are checked separately for cut and fill and their construction relationships to existing structures. If the layer is not ready, the existing ground is not removed. Bridges, spaces above and below buildings, and existing pedestrian routes are not flattened into the ground.
- An existing asset hidden during composition must not leave a ghost wall for camera collision. Frame performance is evaluated with actual submitted triangles, draw calls, and same-camera renders, not mesh count alone. The optional current-frame AA without a TAA history is not a substitute for fixing mesh defects. See [AA design and review](SPATIAL-AA.ko.md).
- Water surfaces, terrain, and estimated depths are handled separately. Where there are no official depth data, water color and density can suggest depth, but the project does not claim to have surveyed the lakebed or its depth.

## 3. TypeScript scope and lessons from this round

The browser app and weather function are written in TypeScript. We added the actual deployed weather function to type checking and migrated the facility gallery and Hwarang Exhibition Hall browser review scripts to explicitly typed TS. Camera composition and scene lighting were not changed. The first isolated review omitted a link to a data JSON file, so type checking stopped on the missing source. We linked the identical JSON path used by the project and reran strict checks and renders. The facility gallery's standalone HTTP review server uses Node to strip types only from the gallery rendering module before serving it. For Hwarang Exhibition Hall review, Vite transforms the TS as usual.

Other Node scripts and MJS/CJS tests remain. We do not rename every extension at once without checking the existing test bootstrap and external-host and browser dependencies. Python scripts used to generate Blender assets are also needed and stay in place. New web-rendering and world-decision modules must pass type checking.

## 4. Reproduction and review

```sh
node scripts/report-building-review.mts > /tmp/building-review.json
cmp docs/data/building-review-by-district.json /tmp/building-review.json
node --test tests/building-review-queue.test.mts
npm run build
```

The offline gallery tool and the comparison CLI above were verified with Node 24. We regenerated two daytime and nighttime renders of Cheomseongdae in local Chromium and checked their bytes against the existing gallery images at the same angle and resolution and with the same input assets. No requests go to external websites.
