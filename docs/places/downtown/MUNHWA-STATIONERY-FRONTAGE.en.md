# Munhwa Stationery, the frontage visible from the alley by Daereungwon’s main gate

[Source](MUNHWA-STATIONERY-FRONTAGE.ko.md) · English · [日本語](MUNHWA-STATIONERY-FRONTAGE.ja.md)

## Exterior and scope

Instead of duplicating another main Poseok-ro storefront, we added the hanok exterior of Munhwa Stationery at **62-4 Poseok-ro 1092beon-gil**, Hwangnam-dong. It is separate from Hwangnam Bread, Hwangnam Sand, Ryomi and Misil Café. Nearby Café Sol, Biot and entrance facilities were not copied.

From the east alley are a white wall, vertical-board wooden door, and upper and lower black-framed signs. The upper roof symbol and ‘문화문구 / 소품샵’ and the lower ‘慶州 / Boutique de cadeaux / Tourist shop / 문화문구 / 文化文具’ are separate. Without a straight-on photograph the font and spacing are approximate; letters are thin meshes, not photo cutouts or textures. Light south-side plaster, yellow-brown lattice and paper, low veranda boards and stone supports are separate meshes. The 403 gray concave tiles (31 columns × 13 rows), overlapping convex covers, eaves and rafter ends cover only the slope visible in photographs without replacing the building. People, products, movable props, interiors, shop or access operations and guessed garden planting are excluded.

## Evidence and limitations

- [City’s Monthly Hwangridan introduction](https://www.gyeongju.go.kr/hwangridan/article/view.nm?article_id=657&bbsId=6) confirms the name and address. We compared [alley sign](https://gyeongju.go.kr/hwangridan/images/monthly/202510/img_44.jpg), [veranda and lattice](https://gyeongju.go.kr/hwangridan/images/monthly/202510/img_46.jpg) and [under-eaves](https://gyeongju.go.kr/hwangridan/images/monthly/202510/img_42.jpg) photographs.
- The [recent exterior at the same address](https://im-bell.tistory.com/4?category=1358750) and [Kakao’s public listing](https://place.map.kakao.com/1941791433) were compared. The 129.21487968 E, 35.83527922 N listing point marks the southern yard, not a surveyed sign position.
- [OSM host way 1481128577](https://www.openstreetmap.org/way/1481128577), [east alley 1573419804](https://www.openstreetmap.org/way/1573419804), © OpenStreetMap contributors, ODbL. [Esri imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) only checked the relationship of alley, yard and exterior. No reference pixels are distributed.
- Photos show signs, materials and lattice arrangement; exact sign position and dimensions are approximations fitted to the aerial and alley section. Draft wall and signs were shifted 0.67 m toward the property to clear the retained road mesh. Adjacent buildings and the rear were not reconstructed.

## Placement and implementation

| Item | Value |
| --- | --- |
| Place / GLB focus | munhwa-stationery-frontage / munhwa-stationery-frontage-focus |
| New alley focus, WGS84 | 129.2149326289 E, 35.8352396674 N |
| World anchor | E 351.12 m, N 364.77 m / display Y 86.72802734375 m |
| Ground before scaling / place view height | 43.364013671875 / 44.039013671875 |
| Alley direction (Three) | [+0.99234216, +0.17, +0.12351938] |
| Gyeongju origin and axes | 129.211 E, 35.832 N; x east, y up, −z north; m × 0.001 |

We read the same OSM host’s two south corners in city-detail.json.gz and fitted thin frontage outside that edge. Only the old roof’s south front is obscured by the new roof; rear and neighboring masses remain. No masks or cuts to buildings, roads, trees or DSM. The client Meshopt asset was tested with front/rear roof rays, 12 veranda footing points, sign lettering, and separation from earlier store and heritage layers. We confirmed original alley and detailed road asphalt nearby, then used triangle-level 2D separating-axis checks. Neither adjacent roads nor shops were erased or left with terrain holes. The initial camera passed through an opposite wall, so rather than remove the neighbor, the camera moved to a short focus-relative offset x 4 m, y 1.15 m, z −0.25 m. Loaded city and road geometry was checked in WebGL desktop 1280 × 768 and mobile 390 × 844 to ensure both signs and the door remain visible. Seven camera-to-mesh sightlines were added to Node verification.

### Build and reproduction

1. Run scripts/build-munhwa-stationery-frontage.py in headless Blender 4.3.2 or later, with decoded **actual city-detail.glb** as --terrain, scripts/road-ground.py as --ground-script, Korean NotoSansCJK-Regular.ttc as --font and --out out/native.
2. Export GLB into assets/ using node_modules/.bin/gltfpack with -c -kn -km -ke -vpf -vp 20, and copy metrics JSON into data/.
3. The packed surrounding assets must be in assets/. Run MUNHWA_PROJECT_ASSETS=assets node --test tests/munhwa-stationery-frontage.test.mjs.
4. Open the source .blend in headless Blender and run scripts/render-munhwa-stationery-frontage.py with --terrain, --ground-script, --metrics data/munhwa-stationery-frontage-metrics.json and --out docs/renders. Cycles CPU / 48 samples / 1300 × 780. Ground and sky are for review, and preview cameras and lights are not included in GLB.

![South view showing plaster, timber lattice and veranda](../../renders/munhwa-stationery-south-hanok.jpg)

![Alley view of black-framed signs, white wall and wood door](../../renders/munhwa-stationery-alley-sign.jpg)
