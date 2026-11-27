# Three-story east and west stone pagodas at Gameunsa Temple Site and their public paths

[Source](GAMEUNSA-PAGODAS.ko.md) · English · [日本語](GAMEUNSA-PAGODAS.ja.md)

The [Korea Heritage Service national treasure entry](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?VdkVgwKey=11%2C01120000%2C37&pageNo=1_1_1_0), [National Institute of Korean History site view](https://contents.history.go.kr/mobile/kc/view.do?code=kc_age_10&levelId=kc_r100040) and [Korea Tourism Organization exterior references](https://english.visitkorea.or.kr/svc/whereToGo/locIntrdn/rgnContentsView.do?vcontsId=109484) confirm the two pagodas, stone podiums and exterior protective rails. The west pagoda is modeled at 13.4 m per a [study of surface cracks in that pagoda](https://data.kigam.re.kr/ieg/cmmn/downloadFile.do?fileName=G170405.PDF). The same approximate height is used for the east pagoda for visual comparison, not as a claim of individual surveying. Photos are not redistributed.

![Blender Cycles render of the two pagodas at Gameunsa Temple Site and terrain-fitted paths](../../renders/gameunsa-pagodas.jpg)

- Siting follows the [east pagoda 6218931187](https://www.openstreetmap.org/node/6218931187), [west pagoda 7396521298](https://www.openstreetmap.org/node/7396521298) and [site boundary 137066472](https://www.openstreetmap.org/way/137066472). The two mapped points are roughly 37.9 m apart. The low double-tier base, body-stone joints, individual eaves and representative five-step supports, and silhouette of the metal finial rod are physical meshes. Joints, widths and rail designs are photo-based approximations rather than a full component survey.
- The regional DSM alone buried the bases, so only a 135 × 135 m patch around the two towers was rebuilt from the 30 m DEM. The 3 m cells are mesh spacing, not source resolution. The outer 30 m blend into the original elevations, with a small raised area within roughly 7 m of each base to avoid floating corners. These are rendering adjustments, not measured changes in grade. Edge blending also hides the color seam.
- Of the four surrounding OSM footway ways, only segments inside the patch are placed on the surface. Existing ordinary roads remain. No main hall, lecture hall, burial facilities or underground spaces absent from photos or mapping were reproduced. This is not an operating or visitor guide.

© OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright). The public N35E129 tile from [Copernicus DEM GLO-30](https://registry.opendata.aws/copernicus-dem/) was sampled, and SHA values for both inputs are stored in the data.

```sh
python scripts/prepare-gameunsa-pagodas.py out/gameunsa.osm out/dem-N35E129.tif data/gyeongju-scene.json.gz data/gameunsa-pagodas.odbl.json
blender -b --python-exit-code 1 -P scripts/build-gameunsa-pagodas.py -- data/gameunsa-pagodas.odbl.json out/gameunsa
npx --no-install gltfpack -i out/gameunsa/gameunsa-pagodas.raw.glb -o assets/gameunsa-pagodas.glb -cc -kn -km -ke -noq
node --test tests/gameunsa-pagodas.test.mts
```
