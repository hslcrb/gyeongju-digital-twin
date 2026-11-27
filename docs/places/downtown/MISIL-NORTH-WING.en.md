# Café Misil: the hanok wing to the right of the courtyard

The existing detail asset covered the east-facing wall of the west wing at 19 Sajeong-ro 57beon-gil. Looking at that wall from the courtyard, the wing to the right is the north wing. This pass adds its **south-facing timber framing, glazing, eaves and roof slope**. The Misil sign and earlier front are not duplicated; the original detail and general city proxy remain. The rear, obscured openings, real paths, furniture, interiors and rooftop are excluded.

## Evidence

- The [city's Sangsang Hwangridan-gil feature](https://www.gyeongju.go.kr/hwangridan/article/view.nm?article_id=598&bbsId=6) and [courtyard photo published in April 2025](https://gyeongju.go.kr/hwangridan/images/monthly/20250430031231115.jpg) show the right-hand wing's brass-colored window framing, dark timber and rafters, and low threshold. The [roof photo in the same article](https://gyeongju.go.kr/hwangridan/images/monthly/20250430031231149.jpg) informs the tile appearance only; it is not independent evidence for the hidden north-facing slope. Publication date is not assumed to be the capture date.
- The L-shaped [OSM W1480372764](https://www.openstreetmap.org/way/1480372764) was checked against [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9). The courtyard-facing edge follows OSM nodes 13577620164 → 13577620163. Visible dimensions, timber/window spacing and glazing colors are visual estimates. © OpenStreetMap contributors, ODbL. No photographs or imagery tiles are distributed.

## Model and tests

Five meshes were added to the editable .blend without moving the place anchor or changing its ID. Tile relief and framing are Blender meshes; glazing is opaque. Original city, pavement and roads were not modified or masked. Decoding real packed GLBs verified exactly 0 m height change at 60 matching samples on the original east-facing roof, separation from the city proxy at 35 vertical rays, and overlap in viewing order but not position at five horizontal wall rays. No positive-area intersection with candidate road triangles was found. The comparison uses the same Cycles camera and 71 actual city triangles. It is not a survey or a deployment claim.

| Before | North wing added |
|---|---|
| ![Original city and Misil from the same viewpoint](../../renders/misil-north-wing-before.jpg) | ![South-facing glazing, eaves and roof slope added](../../renders/misil-north-wing-after.jpg) |

## Reproduction

```sh
blender -b /path/to/baseline/misil-cafe-frontage.blend -t 3 --python-exit-code 1 --python scripts/build-misil-north-wing.py -- out/misil-north
gltfpack -i out/misil-north/misil.raw.glb -o assets/misil-cafe-frontage.glb -c -kn -km -ke -vpf -vp 20
node scripts/extract-misil-context.mjs assets/city-detail.glb out/misil-north/context.json
blender -b out/misil-north/misil-cafe-frontage.blend -t 4 --python-exit-code 1 --python scripts/render-misil-north-wing.py -- out/misil-north/context.json
MISIL_OLD_GLB=/path/to/baseline/misil-cafe-frontage.glb node --test tests/misil-cafe-frontage.test.mjs
```
