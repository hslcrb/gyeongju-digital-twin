# Seongu Villa, Ipsil-ri, Oedong-eup · GIS envelope pilot

[Source](OEDONG-SEONGU-ENVELOPE.ko.md) · English · [日本語](OEDONG-SEONGU-ENVELOPE.ja.md)

This is one building at 1894-3 Oenam-ro, Oedong-eup, Gyeongju. The [road address index](https://juso.zzxxccvv.com/a/%EA%B2%BD%EB%B6%81/%EA%B2%BD%EC%A3%BC%EC%8B%9C/%EC%99%B8%EB%82%A8%EB%A1%9C/1894-3) and [separate address and floor-count index](https://cdn.zippoom.com/%EB%B6%80%EB%8F%99%EC%82%B0/%EA%B2%BD%EB%B6%81-%EA%B2%BD%EC%A3%BC%EC%8B%9C-%EC%99%B8%EB%8F%99%EC%9D%8D-%EC%84%B1%EC%9A%B0%EB%B9%8C%EB%9D%BC/aeid69) were used only to cross-check its identity and four above-ground floors. Neither index substitutes for a drawing, exterior survey or building register.

From the 2026-11-24T21:21:23Z cached snapshot of [OpenStreetMap w845876438](https://www.openstreetmap.org/way/845876438), we read the location, 22 distinct vertices and **tags** for 4 floors, 15m, cement block and a green roof. The 581.475m² area is the footprint projected into project coordinates, not a register area or surveyed height. © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright). No separate survey coordinates were used; raw latitude/longitude nodes and tags remain in the source JSON.

## Pilot scope

- One closed Blender mesh, extruded directly from the outline. Green visualizes the mapping tag and neutral gray does not estimate actual paint color. The flat top is a neutral envelope representation, not a claim about the actual roof shape.
- No windows, doors, signs, balconies, household information or interiors were created. Once a detailed exterior has been verified using public material, it can replace this separately from the original GIS data.
- The 4,068-byte Meshopt GLB contains 84 triangles and two materials. Local roads and terrain appear only in review images and are not duplicated in the GLB. This does not cut original terrain or roads or hide existing buildings. Place data allows this pilot to be wired only to a dedicated zoom entry, not automatic regional display or replacement.

## Fit with the existing world

We inspected actual triangles from the regional DSM and urban GLBs, five road render tiles and road detail, and models including Oedong Public Market. At this position, actual terrain and road surfaces that passed through the inspection window were checked at 143 interior points and 912 boundary points. The applicable heuristic scanned 137 GLBs; Gyerim Forest and a Hwangridan-gil pocket model could not be read due to Node image decoder limits. Both are local assets for other named sites and were not treated as Oedong replacements. Required assets and SHA-256 of the triangles inspected are recorded in the measurement JSON.

| Measurement | Result |
|---|---:|
| Existing rendered terrain model height range | 173.304–175.359 m |
| Roof reference | Terrain median 174.312 m + height tag 15 m |
| Minimum envelope inset below ground | 0.181 m |
| Planar distance to nearest existing road triangle | 4.831 m |
| Area overlapping road footprint | 0 m² |
| Area overlapping adjacent existing facility mesh | 0 m² (inspection window) |

Terrain heights are in the digital twin display coordinates, not real surveyed elevations. The Cycles frames share the same camera, lighting, terrain and roads, toggling only the new building. They are not a photoreal rendering of the entire surroundings.

![Existing regional model: no envelope at this position](../../renders/oedong-seongu-envelope-before.jpg)

![GIS pilot: separate envelope without encroaching on the existing road](../../renders/oedong-seongu-envelope-after.jpg)

## Reproduction

```bash
PYTHONPATH=/path/to/pyosmium python scripts/derive-oedong-envelope.py \
  /path/to/south-korea.osm.pbf data/gyeongju-buildings-20261124.odbl.json.gz data/oedong-seongu-envelope.odbl.json
node scripts/inspect-oedong-envelope.ts assets data/oedong-seongu-envelope.odbl.json out/context.json
BLENDER_VENDOR=/path/to/blender-python-shapely blender -b --python-exit-code 1 \
  -P scripts/build-oedong-envelope.py -- data/oedong-seongu-envelope.odbl.json out/context.json out
npx --no-install gltfpack -i out/oedong-seongu-envelope-raw.glb \
  -o assets/oedong-seongu-envelope.glb -cc -vpf -vn 12 -kn -km -ke
node --test tests/oedong-seongu-envelope.test.mts
```
