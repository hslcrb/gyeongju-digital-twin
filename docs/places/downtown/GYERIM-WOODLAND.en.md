# Gyerim: public woodland paths and canopy

[Source](GYERIM-WOODLAND.ko.md) · English · [日本語](GYERIM-WOODLAND.ja.md)

We used the historic-site descriptions from [Gyeongju Cultural Tourism](https://gyeongju.go.kr/tour_bak/page.do?mnu_uid=2490) and the [Academy of Korean Studies](https://encykorea.aks.ac.kr/Article/E0002821). Six intersecting paths totaling about 692 m were selected within [public OSM historic boundary 382133881](https://www.openstreetmap.org/way/382133881). Its approximate 32,454 m² area was calculated from the projected map. © OpenStreetMap contributors / [ODbL](https://www.openstreetmap.org/copyright).

![Gyerim woodland path and tree shadows in Blender Cycles](../../renders/gyerim-woodland.jpg)

- Paths were placed by sampling the existing downtown elevation mesh at intervals of no more than 1.15 m. Gravel with subtle color variation, edges and undersides were modeled separately. The 1.28 m and 1.65 m widths and surface materials are estimates, not measurements. The paths do not guarantee opening hours or accessibility.
- The trees use trunks and branches from the CC0 [3DAssets oak](https://3dassets.dev/assets/dense-temperate-forest-flora-oak-mature-7bc940c3) and a project-made [leaf silhouette atlas and mesh](../../engineering/GYEONGJU-FORESTS.ko.md). Tree positions, species and heights are not surveyed. We placed 91 trees of different sizes and orientations clear of open ground and paths. Gaps between translucent leaves remain visible instead of being filled by overlapping green spheres.
- The same Blender tree models remain in use at near and far distances in the viewer. Combined trunk and canopy geometry is drawn in five GPU-instanced batches. The citywide tree samples within the Gyerim boundary are excluded only after this layer loads successfully. The GLB does not duplicate the existing city ground or neighboring buildings. The memorial pavilion was not placed because its coordinates could not be verified.

## Reproduction

```sh
curl -fL 'https://api.openstreetmap.org/api/0.6/map?bbox=129.2155,35.8297,129.222,35.8355' -o out/gyerim.osm
python scripts/extract-gyerim-woodland.py out/gyerim.osm data/gyerim-woodland.odbl.json
node scripts/unpack-world-glbs.mjs out/world-editable
node scripts/prepare-forest-blender-stock.mts out/blender-stock
blender -b --python-exit-code 1 -P scripts/build-gyerim-woodland.py -- \
  --data data/gyerim-woodland.odbl.json --city out/world-editable/city-detail.glb \
  --oak out/blender-stock/oak.gltf --leaf-atlas assets/forest-leaf-lod.glb \
  --blend out/gyerim-woodland.blend --glb out/gyerim-woodland.raw.glb --render docs/renders/gyerim-woodland.jpg
npx --no-install gltfpack -i out/gyerim-woodland.raw.glb -o out/gyerim-woodland.packed.glb -c -km -ke -vp 20 -vpf -mi
node scripts/pack-gyerim-woodland.mts out/gyerim-woodland.packed.glb assets/gyerim-woodland.glb
node --test tests/gyerim-woodland.test.mts
```
