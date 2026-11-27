# Gyeongju Tower · Public exterior at Gyeongju Expo Grand Park

[Source](GYEONGJU-TOWER.ko.md) · English · [日本語](GYEONGJU-TOWER.ja.md)

The silhouette of Hwangnyongsa’s nine-story wooden pagoda cuts through the shell. It is not a black image on teal glass. Both curtain-wall faces follow the outline of the nine eaves, with a through-cut that has real depth and shows sky and scenery through the center. The external model includes the glass grids on four sides, outside base and short paving. Interior floors, circulation, mechanisms, public access and construction design are not reconstructed.

## Evidence

- [Gyeongju Cultural Tourism](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4865), [Gyeongju Magazine: Expo Grand Park](https://www.gyeongju.go.kr/webzine/GJstory/vol151/html/sub1-2.html), and the [Gyeongsangbuk-do Culture and Tourism Corporation official leaflet](https://www.gtc.co.kr/resources/templates/front/assets/file/leaflet.pdf) document an 82 m tower with a negative silhouette of the nine-story pagoda. It is neither Draken at Gyeongju World nor Hwangnyongwon.
- [Gyeongbuk architectural guide SEA](https://spaceexperience.kr/project/gyeongju-tower/) describes the design by **Itami Jun (Yoo Dong-ryong)** around the central void. [Public frontal/aerial images](https://www.nocutnews.co.kr/news/5678314) and [oblique aerial imagery](https://www.kkday.com/ko/product/116340) guided the visible cut, shell proportions and glass color. No photos were used as textures; geometry and materials are original.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [building and base way 566064609](https://www.openstreetmap.org/way/566064609). Center 35.8314235°N, 129.289294°E; four main corners give about 47 m overall width. The glass body excludes the pedestal and is estimated at 38.4 m wide and 31.4 m deep, with approximately 2.30° orientation. Those values and the eaves’ elevations and profiles are model estimates from photos and maps, not official construction dimensions. Only 82 m is an official dimension.

## Use and terrain seam

- `gyeongju-tower.blend` is editable in meters and includes a separate park background for rendering. `gyeongju-tower-city.blend` and `gyeongju-tower-city.glb` include only release coordinates, shell, external podium, paving and terrain seam. One world unit = 1 km; x east, y up, −z north.
- The center of the rough regional DSM here is about 238 m in **project display elevation**, not official ground elevation. Because the DSM slopes several meters at the center, only the base contact area is flattened and fitted to the existing boundary mesh.
- Only when the release asset is render-ready does `gyeongju.glb` receive the `[7.0321307242, .0300675980, 7.1001307242, .0980675980]` clipping window on `경주시_전역_·_Copernicus_DSM`, ±34 m around the base. Roads, sea, other facilities or arbitrary proxies are not masked; no separate tower proxy was confirmed in the original. See `gyeongju-tower-placement.json` for focus and camera examples.
- Reproduce with the project’s Three.js: `node extract-tower-dsm.ts assets/gyeongju.glb packed-terrain.json`, then `blender -b --python-exit-code 1 --python build-gyeongju-tower.py -- packed-terrain.json out` and `gltfpack -i out/gyeongju-tower-city-raw.glb -o out/gyeongju-tower-city.glb -cc -kn -ke -noq`. `TOWER_REPO` can point to the project directory containing Three.js. The Cycles frames are renders of the actual model.
- Verification rays go through each opening height in both directions, pass outside each eave and hit below it. This verifies a continuous cut, not a suspended painted skin. Both deployed GLBs are reopened in Three.js to check the terrain seam. Seam differences are not field-survey errors.

[Editable Gyeongju Tower source scene](../../../models/gyeongju-night-facilities-06.blend)

![Actual Cycles view of the nine-eave through-cut](../../renders/gyeongju-tower-axis.jpg)
![Actual oblique Cycles view from the public grounds](../../renders/gyeongju-tower-oblique.jpg)
