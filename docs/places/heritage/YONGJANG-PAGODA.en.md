# Three-story Stone Pagoda in Yongjangsagok, Namsan, Gyeongju: public exterior and bedrock contact

[Source](YONGJANG-PAGODA.ko.md) · English · [日本語](YONGJANG-PAGODA.ja.md)

Only the surviving Treasure **Three-story Stone Pagoda in Yongjangsagok, Namsan, Gyeongju**, and its immediately underlying rock outcrop at San 1-1 Yongjang-ri, Naenam-myeon, were modeled. It is distinct from the East and West pagodas in Namsan-dong, the third Yongjanggye temple-site pagoda, and the seated stone Buddha and rock-carved Buddha of Yongjangsagok. The former temple, stairs, hiking and access guidance, excavated pieces, planting placement, the pagoda interior, and relic chamber are out of scope.

## Public references and limits of the approximation

- The [National Heritage Portal](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?VdkVgwKey=12%2C01860000%2C37&pageNo=1_1_1_0) and [Korea Heritage Service commentary](https://my.heritage.go.kr/public/commentary/culSelectDetail.do?ccbaAsno=0001860000000&ccbaCpno=1123701860000&ccbaCtcd=37&ccbaKdcd=12) confirm that the surviving three stories rest on bedrock without a separate lower tier. Six public images, including the [overview](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1123701860000&type=O&sn=1), [front](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1123701860000&type=O&sn=2), [rock and elevation](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1123701860000&type=O&sn=3), and [opposite view](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1123701860000&type=O&sn=5), informed the outline and rock contact only. No photos, aerial tiles, or third-party textures are bundled.
- The [Encyclopedia of Korean Culture](https://encykorea.aks.ac.kr/Article/E0002849) informs the 442 cm height, 6 cm support on rock, one upper base tier with seven face stones, double body support above the capstone, three body stones, and four stepped corbels per roof stone. The first story is taller than the next two, with slightly lifted eave tips. Neither finial nor interior was modeled. The commentary notes a central-post trace, but there was insufficient visible or dimensional evidence to model a deep socket. Base width, detailed proportions, direction, and rock texture/outline are photo approximations, not a survey or scan.
- The public [OSM N6478262287](https://www.openstreetmap.org/node/6478262287) pin is v4, 35.7811597°N, 129.2228455°E. [North-up Esri at z18](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103136/225169) corroborates the ridge with bright exposed rock and shadow. The pin falls at tile (52.345,232.314). Only nearby bright outcrops can be resolved; the pagoda outline and precise roof center are unclear, so the pin was not moved. The model’s approximately 8° orientation is estimated from public photos.
- We decoded the production-matching Copernicus DSM inside assets/gyeongju.glb (Git blob 936fec0a7e2bb40502693912f4f647e30812f7dd) and interpolated triangles. The pin’s display height is 626.982 m, four base corners 625.651–628.313 m, and pagoda datum about 628.853 m. These are scaled app heights, not ground survey elevations. A small flat rock contact 0.54 m above the highest base corner avoids amplifying the coarse DSM slope into the base. The irregular 13-vertex perimeter sinks 60 mm below the DSM and blends inward. The intervention is only about 8×7 m within a 4.8 m radius, with surrounding DSM, collision ground, roads, and forest intact. No broad ground cover or artificial vertical walls.
- Actual loaded models had no projected triangle contact. From the padded model boundary, distances are at least 2,130 m to Samneung, 2,335 m to Tongiljeon, and 9,756 m to Bulguksa. No city OSM building candidate or mask is needed. The city decode used a local copy; the regional DSM matches the production bytes. The trees visible behind in the web view are existing forest. Since procedural trees may cross the front from other angles, the initial camera favors a clear view of rock and pagoda.

## Deliverables and checks

Editable source: models/yongjang-pagoda.blend. Only the documentation Cycles scene includes regional DSM preview and lighting. The web assets/yongjang-pagoda.glb contains only the pagoda and nearby exposed rock, no lights, cameras, photos, or terrain. Blender procedural surface texture was not converted to glTF; stone colors use an embedded base palette. Meshopt batching reduced draw calls from 41 to 11, keeping 61,912 B and 5,330 triangles. Two real Cycles shots and a 1152×800 WebGL capture are docs/renders/yongjang-pagoda-{outcrop,stonework,browser}.jpg. On Vite, ?place=yongjang-pagoda requests the same world-positioned asset once and displays the loaded layer.

```sh
python scripts/derive-yongjang-pagoda.py /path/to/osm-bbox.xml data/yongjang-pagoda.json
node scripts/inspect-yongjang-context.ts assets data/yongjang-context.json
blender -b -t 10 --python-exit-code 1 --python scripts/build-yongjang-pagoda.py -- out/yongjang --render
python scripts/prepare-yongjang-place.py out/yongjang/grade.json src/yongjang-pagoda-place.json
node_modules/.bin/gltfpack -i out/yongjang/yongjang-pagoda.glb -o assets/yongjang-pagoda.glb -cc -vp 16 -vn 10 -km
node --test tests/yongjang-pagoda.test.mts
npm run build
CHROMIUM=/path/to/chromium SHOT_DIR=docs/renders node tests/browser-yongjang-pagoda.ts
```

[Pagoda and rock in the 18th Blender source](../../../models/gyeongju-night-facilities-18.blend) · [Chromium view with the existing Namsan forest](../../renders/yongjang-pagoda-browser.jpg).
