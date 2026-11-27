# Bomunjeong: the public pavilion and its adjacent pond

[Source](BOMUN-PAVILION-EXTERIOR.ko.md) · English · [日本語](BOMUN-PAVILION-EXTERIOR.ja.md)

This asset depicts the octagonal wooden pavilion in Sinpyeong-dong and the exterior of its adjoining main pond, not all of Bomun Lake. The base, columns, railings, bracket details, eight curved eaves and individual rows of tiles are separate editable Blender meshes. Spring blossoms have five petals and maple leaves have lobed silhouettes modeled as actual surfaces. Twelve trees have separate trunk, branch and twig meshes. Blender lets you show the spring and autumn foliage collections separately; the web GLB uses spring. It shows cherry blossoms with green maple leaves, not live flowering or foliage conditions for the day you visit.

## Evidence and limits

- The [city’s Bomunjeong introduction and four-season gallery](https://www.gyeongju.go.kr/tour/page.do?area_uid=27&cmd=2&code_uid=1011&listType=thumb&mnu_uid=4715&pageNo=1&sortKwd=&srchKwd=%EB%B3%B4%EB%AC%B8%EC%A0%95) shows the octagonal pavilion, two ponds, weeping cherry trees, maples and snowy, spring, autumn and summer scenes. The tourism pin in that page is WGS84 35.84096222°N, 129.28959634°E.
- We compared the city’s [Bomunjeong aerial photo](https://www.gyeongju.go.kr/gyeongjuimage/page.do?mnu_uid=2440&con_uid=5367&cmd=2&pageNo=1), [second aerial photo](https://www.gyeongju.go.kr/gyeongjuimage/page.do?mnu_uid=2440&con_uid=5368&cmd=2&pageNo=1) and [Esri World Imagery tile 18/103083/225217](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103083/225217). The estimated roof center is 35.84105567°N, 129.28941786°E, about 19 m from the tourism pin. We modeled only the main pond directly beside the pavilion as seen in maps and photographs. Its edge is less certain where plants or canopy hide it. Decimal coordinates record reproducible placement and do not imply survey precision. Original maps, aerial imagery and tourism photographs are not distributed or used on the model surface.
- The [local OSM view](https://www.openstreetmap.org/#map=19/35.84106/129.28942) did not show closed outlines for the pavilion or the main pond. The similarly named [bus stop node](https://www.openstreetmap.org/node/4166653389) is not a location source for the pavilion. Field surveys, actual tree positions, dimensions and ages, the latest aerial imagery date, and the planting or garden plan were unavailable. Other ponds, access information and obscured footpaths are omitted.
- The current world’s display surface is a DSM at 250 m spacing with vertical values doubled, which creates an unwanted visual slope at the main pond. Only after the selected asset mounts successfully does a visual patch connect to the precise grid boundary of an 88×54 m ground patch. This is not a survey of garden contours or pond depth. Neither water nor the visual mask receives a collider. Existing free-flight elevation rules, rails and roads are unchanged.
- Scenic tree clusters and the background mound are staging geometry for standalone Blender renders and not in the web GLB. No third-party trees or textures are bundled. The builder originally creates the trunks, branches, leaves and petal meshes for this asset.

## Outputs and checks

- [Editable spring Blender](../../../models/gyeongju-night-facilities-06.blend) · [complete editable archive including autumn](../../../models/night06-full/README.md), [spring Cycles](../../renders/bomun-pavilion-exterior-spring.jpg), [autumn Cycles](../../renders/bomun-pavilion-exterior-autumn.jpg), [actual WebGL](../../renders/bomun-pavilion-exterior-browser.jpg).
- The source uses meters at a local origin. Existing project offsets are stored numerically in `coordinate_origin_world_metres`. Integration does not apply the origin or scale to the world-positioned GLB again.
- The web asset uses Meshopt compression, 16-bit positions and 10-bit normals, with no triangle simplification. It uses the viewer’s existing Meshopt path.
- Vite registers the new place key `bomun-pavilion`. We inspected `?place=bomun-pavilion` requests and mounting in a real local production build in Chromium. This is not verification of deployment to the public site.

```sh
blender -b --python-exit-code 1 --python scripts/build-bomun-pavilion.py -- /tmp/bomun --render
npx --no-install gltfpack -i /tmp/bomun/bomun-pavilion-exterior.glb \
  -o assets/bomun-pavilion-exterior.glb -cc -vp 16 -vn 10 -kn -km
node --test tests/bomun-pavilion-exterior.test.mjs
npm run build
CHROMIUM=chromium SHOT_DIR=/tmp/bomun-web node tests/browser-bomun-pavilion-exterior.ts
```
