# Public exterior of Sungdeokjeon’s main hall at Gyeongju Oreung

[Source](GYEONGJU-SUNGDEOKJEON-EXTERIOR.ko.md) · English · [日本語](GYEONGJU-SUNGDEOKJEON-EXTERIOR.ja.md)

We modeled only **Sungdeokjeon’s main hall (崇德殿)** at 77 Tap-dong, Gyeongju. The Joseon-period shrine honors Silla founder Bak Hyeokgeose. It is not the five existing Oreung mounds or Sunghyejeon in Inwang-dong. The extant exterior has three front bays, two side bays, a gable roof, red columns, green doors, and a small granite base. Ancillary buildings, Hongsalmun, Yeongsungmun, Sukgyeongmun, rites, daily life, circulation, interiors, and stored objects are omitted. The shell has no accessible interior.

## Distinguishing the main hall from gates

- [Korea Heritage Service designation](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=3413702540000&pageNo=1_1_1_1) and [North Gyeongsang Province heritage entry](https://www.gb.go.kr/Main/open_contents/section/art/page.do?cmd=2&id=001321&mnu_uid=15676) establish the location, three-by-two-bay gable building, and distinction from ancillary gates. The province records establishment in 1429 and repair in 1735. This does not date the present timbers or establish the original form.
- City [photo 1](https://www.gyeongju.go.kr/gyeongjuimage/page.do?cmd=2&con_uid=5339&mnu_uid=2421&pageNo=1) and [photo 2](https://www.gyeongju.go.kr/gyeongjuimage/page.do?cmd=2&con_uid=5340&mnu_uid=2421&pageNo=1) depict a red-spiked gate and decorated triple gate, not the main hall. We checked the hall’s three green wood doors, red pillars, local painted decoration and plaque against the [Gyeongju News hall photo](https://www.gjnews.com/news/view.php?idx=32356) and [photo distinguishing the inner triple gate](https://dapsa.kr/blog/?p=60743). Broad administrative names or photo titles alone did not determine the building. Painted patterns, colors, tiles, and heights are approximations; no photos or rubbings are bundled.
- [OSM name node N4393043890](https://www.openstreetmap.org/node/4393043890) falls on the east triple gate outline [W1430297524](https://www.openstreetmap.org/way/1430297524). By comparing north-up [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) and public photos of the yard/building relation, we identified [W1430297522 v1](https://www.openstreetmap.org/way/1430297522), about 20.26 m west, as the hall. This is imagery, OSM, and photo-based interpretation, not plans or survey. We used the east-facing frontage and four-point outline, about 12.44×7.62 m. No original aerial tiles or photos are distributed.
- Two Copernicus DSM faces from deployed `gyeongju.glb`, Git blob `936fec0a7e2bb40502693912f4f647e30812f7dd`, provided the center displayed elevation 81.240824 m and corner grades. The base starts 0.19 m below each ground point. The shallow front step spans only what photos show, not surveyed elevation or step count.
- Original triangles from local Oreung, road, and city GLBs show zero projected intersections against a conservative `14×9.1m` outline. Existing Oreung trees are at least 37.8 m away when compared with a 4 m buffered rectangle. Detailed city OSM data have no matching owner candidate. Oreung GLB bytes, forest, flower beds, terrain, roads, and collision rules were unchanged.

## Source and verification

Twenty editable objects make up the hanok exterior. Green doors have planks, joints and metal rings, without inner faces. Tile courses, end caps, and exposed rafters are real meshes without separate textures. Plaque lettering visible in photos was traced anew using a modern public typeface. Preview terrain and lights are Blender-only. Material batching with Meshopt reduces 44→23 draws and retains 32,430 triangles.

```sh
python scripts/derive-sungdeokjeon.py historic-public.osm data/gyeongju-sungdeokjeon-exterior.json
node scripts/inspect-sungdeokjeon-context.ts assets data/gyeongju-sungdeokjeon-context.json
python scripts/prepare-sungdeokjeon-place.py src/gyeongju-sungdeokjeon-exterior-place.json
blender -b -t 8 --python-exit-code 1 --python scripts/build-sungdeokjeon.py -- build-sungdeokjeon --render
gltfpack -i build-sungdeokjeon/gyeongju-sungdeokjeon-exterior.glb -o assets/gyeongju-sungdeokjeon-exterior.glb -cc -vp 16 -vn 10 -km
node --test tests/gyeongju-sungdeokjeon-exterior.test.mts
npm run build
CHROMIUM=chromium SHOT_DIR=build-sungdeokjeon node tests/browser-gyeongju-sungdeokjeon-exterior.ts
```

If required, pass the public Noto Serif CJK font with `--font`. We checked actual app links `?place=sungdeokjeon` and existing `?place=oreung-mounds`, plus two Cycles angles showing the full exterior and frontal painted detail with three doors. Scope and colors follow public photos, not current access guidance.

[Sungdeokjeon in editable Blender batch 14](../../../models/gyeongju-night-facilities-14.blend)

| Public overview · Blender Cycles | Main-hall front · Blender Cycles |
| --- | --- |
| ![Sungdeokjeon façade and existing terrain](../../renders/gyeongju-sungdeokjeon-exterior-overview.jpg) | ![Three bays of red columns and roof](../../renders/gyeongju-sungdeokjeon-exterior-facade.jpg) |

[Actual Chromium with a viewpoint separate from Oreung](../../renders/gyeongju-sungdeokjeon-exterior-browser.jpg).
