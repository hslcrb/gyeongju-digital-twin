# Gyeongju Cheongun-dong east and west three-story stone pagodas: public exterior meshes

[Source](CHEONGUN-PAGODAS.ko.md) · English · [日本語](CHEONGUN-PAGODAS.ja.md)

The two surviving **Cheongun-dong Three-story Stone Pagodas** (550-2 and 550-3 Cheongun-dong) are a designated Treasure, separate from the east and west pagodas at Gameunsa Temple Site. The broader temple site, vanished buildings, footpaths, neighboring facilities, underground spaces and pagoda interiors were not reconstructed. Fences, noticeboards and surrounding farmland seen in photos are not in the GLB.

## Evidence and georeferencing

- The [Korea Heritage Service portal](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1123701680000&pageNo=1_1_1_1) gives the official name, lots, public views and three stories above a double base. The [Korea Heritage Digital Service](https://digital.khs.go.kr/heri/heriDetail.do?ctptUid=13898859668190200209) provides an [overview](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1123701680000&type=O&sn=1), [east elevation](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1123701680000&type=O&sn=2) and [comparison of the pair and surviving west finial](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1123701680000&type=O&sn=6). The five steps under the roof stones and carved corner posts also follow the [provincial heritage entry](https://www.gb.go.kr/Main/open_contents/section/chis/page.do?cmd=2&id=000095&mnu_uid=15594).
- Heights of 7.7 m west and 6.7 m east use a [site visit record](https://dapsa.kr/blog/?p=33929) quoting the public noticeboard. The 6.15 m and 6.18 m bases, detailed dimensions, curvature and surface are approximated from aerial imagery and photos. No official 3D model or photograph is redistributed.
- [OSM node 5450638273](https://www.openstreetmap.org/node/5450638273) supplies only the single overall site name and location. Two separate light rectangular bases were read in north-up [Esri World Imagery z18](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103091/225211), excluding dark roof shadows and bright neighboring paths. The inverse-projected centers are west (151.8,155.5; 35.83161205, 129.28105724) and east (204.0,164.3; 35.83157377, 129.28133726), 25.628 m apart. Heading is about −11° from imagery; displayed precision is not survey accuracy.
- The regional DSM deployed in Git was actually Meshopt-decoded from the identical assets/gyeongju.glb blob 936fec0a7e2bb40502693912f4f647e30812f7dd. DSM triangles were interpolated at all four tower corners; visible stone starts 22 mm above the highest corner. Terrain differences are 0.310 m west and 0.311 m east. Display elevations at the bases are 210.037 m and 210.221 m, not site elevations. Stone-colored vertical edges bridge the grade only inside the footprint and embed 60 mm in the DSM. No separate ground, plane or exterior foundation layer.
- Conservative minimum bounds between boxes are 676.48 m to Gyeongju Tower, 687.77 m to Solgeo, 879.04 m to HICO and 947.99 m to Jungdo Tower. No projected triangle overlap or city OSM building candidate. The mirror lacked the whole Gyeongju World GLB, so that binary was not decoded. Instead, its source bounds and Draken's actual runtime 3D curve were compared unchanged, giving minimum distances of 238.51 m and 591.08 m including buffers. The regional DSM matches deployment; city GLB decoding was limited to the local mirror. No ground, road, forest, park or feature changes or masks.

## Model and build

- Each tower has physical meshes for the low lower base, large upper base, four shallow carved posts, three body-stone corners and upturned eaves. Roof stones have five modeled supporting steps. Only the west tower has the small surviving finial piece seen in photos; the east ends at its third roof stone. Neither gains unconfirmed ornaments or a complete finial.
- models/cheongun-pagodas.blend: 22 editable east/west meshes, materials, Cycles camera and natural lighting. Surrounding render DSM is separate; its ground material is not an aerial texture or on-site survey.
- assets/cheongun-pagodas.glb: city-scale world-space Meshopt, 112,144 B, 10,038 triangles and seven materials. Same triangles, 93 → 7 draw calls. No ground, lights, camera, photos or external URIs. glTF receives only the custom palette, not the Cycles procedural stone.
- Two actual Cycles views and Chromium WebGL capture: docs/renders/cheongun-pagodas-{pair,west-detail,browser}.jpg. The ?place=cheongun-pagodas deep link showed both pagodas and verified one GLB request, active selection and layer registration, with no runtime errors.

Reproduction and verification:

```sh
python scripts/derive-cheongun-pagodas.py /path/to/osm-bbox.xml data/cheongun-pagodas.json
node scripts/inspect-cheongun-context.ts assets data/cheongun-context.json
blender -b -t 10 --python-exit-code 1 --python scripts/build-cheongun-pagodas.py -- out/cheongun --render
python scripts/prepare-cheongun-places.py out/cheongun/grade.json src/cheongun-pagodas-place.json
node_modules/.bin/gltfpack -i out/cheongun/cheongun-pagodas.glb -o assets/cheongun-pagodas.glb -cc -vp 16 -vn 10 -km
node --test tests/cheongun-pagodas.test.mjs
npm run build
CHROMIUM=/path/to/chromium SHOT_DIR=docs/renders node tests/browser-cheongun-pagodas.ts
```

[Batch 17 editable Blender source](../../../models/gyeongju-night-facilities-17.blend) · [Actual Chromium view in the same city](../../renders/cheongun-pagodas-browser.jpg).
