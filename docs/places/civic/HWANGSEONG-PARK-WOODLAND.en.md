# Development log: Hwangseong Park’s existing pines and public trails

[Source](HWANGSEONG-PARK-WOODLAND.ko.md) · English · [日本語](HWANGSEONG-PARK-WOODLAND.ja.md)

![Existing pine woodland and public trail in Cycles](../../renders/hwangseong-park-overview.jpg)

[Trail fork](../../renders/hwangseong-park-walk.jpg) · [Needles](../../renders/hwangseong-park-needles.jpg) · [Actual browser](../../renders/hwangseong-park-browser-desktop.jpg) · [390 px](../../renders/hwangseong-park-browser-mobile.jpg) · [Distant view](../../renders/hwangseong-park-browser-far.jpg) · [Trail eye level](../../renders/hwangseong-park-browser-trail.jpg)

We added **part of the public area where mature pine and mixed canopy meet, a walking trail, and a real fork** in central Gyeongju’s Hwangseong Park. The stadium, arts center, library, statue, operational or ancillary facilities, and the full newly planted urban ventilation forest are outside scope.

## Fitting public sources to Blender terrain

- We compared [city summer photos and text](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4690), [Hwangseong Park tourism information](https://search.gyeongju.go.kr/tour/page.do?area_uid=105&cmd=2&code_uid=1010&listType=&mnu_uid=2296&sortKwd=&srchKwd=), [the city park plan’s layout and aerial references](https://www.g2b.go.kr/pn/pnp/pnpe/UntyAtchFile/downloadFile.do?bidPbancNo=R26BK01352612&bidPbancOrd=000&fileSeq=3&fileType=&prcmBsneSeCd=05), and [Korea Tourism Organization information](https://access.visitkorea.or.kr/ms/detail.do?cotId=cc2b4c6a-389f-4247-afba-e6f41268cf4b). Dense mature pines, mixed deciduous trees, and low liriope along the path are visual references. This is not the entire park or the [2026 urban ventilation forest project](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&parm_bod_uid=318683&parm_mnu_uid=1334&step=258).
- [OSM Hwangseong Park 545261145](https://www.openstreetmap.org/way/545261145) and [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 identified six canopy patches, about 3.02 ha. Roads, building pads, sports grounds, the statue surroundings, and off-park land were clipped out. Five public trail centerlines total about 422.5 m. Mapped asphalt on [535902975](https://www.openstreetmap.org/way/535902975) was retained. Other surfaces are untagged and use neutral visual approximations of dirt or compacted paths. Only the real public junction with [535888361](https://www.openstreetmap.org/way/535888361) is shown. Widths and colors are not field survey results. © OpenStreetMap contributors, ODbL 1.0. No original photos or aerial tiles are bundled.
- Placement uses actual game-world elevations decoded from the existing regional DSM GLB. Nearest modeled coverage is around 119.9 m from the civic stadium perimeter and 683.4 m from the arts center building. Existing regional terrain, roads, stadium, and arts center are neither changed nor cut.

## Trees and understory

We placed 335 pine-type and 24 broadleaf representative trees in mixed woods. Known trails are clear; individual actual trunks, species, or ages are not claimed. Across 74 batches, near and far retain root and pose, with distant open branches and foliage resolved into joined trunks, bark shading, real needles and broadleaf meshes at close range. Neither spheres nor camera-facing tree cards are used. 507 low plants along narrow paths are labeled as an **August seasonal example** using the city summer-photo palette. This does not claim current bloom or actual planting boundaries.

Only successful asset mount excludes overlapping regional ESA vegetation samples inside the six patches. Failure preserves the global layer. Low-poly canopy is used to about 780 m, small flowers and foliage to about 170 m; beyond them, the same soil color and boundary remain. Varied thresholds and a 6 m band prevent simultaneous transitions. Near/far instance matrices are identical.

GLB: 1,360,544 B, no image textures. Only color and normal use normalized 8-bit quantization; positions and near/far matrices are preserved in Meshopt. Three tests verify site bounds, existing road tags, no overlaps with other sites, all 866 root points and paired matrices, and the mask boundary. Local Chromium with the same regional GLB and new asset was opened at desktop and 390 px width, with unrelated detail layers omitted. The 820 px fork review is at 1.92 m above the actual trail, 22 m before the OSM junction. Detail/simplified batches: fork 9/65; desktop and 390 px grove 0/74; distance 0/60; citywide 0/0. With actual ESA data, blocking only this model left 38,293 representative global trees; successful mount left 38,292. These are not field tree counts. This is not a live release, accessibility assessment, or FPS measurement.

## Reproduction

```sh
node scripts/extract-hwangseong-park-terrain.ts /path/to/gyeongju.glb raw/regional.json
PYTHONPATH=/path/to/shapely python scripts/extract-hwangseong-park.py /path/to/site.osm data/gyeongju-civic-stadium-exterior.json data/gyeongju-arts-center-exterior.json data/hwangseong-park-woodland.odbl.json
BLENDER_VENDOR=/path/to/blender-compatible-shapely blender -b -t 14 --python-exit-code 1 --python scripts/build-hwangseong-park.py -- data/hwangseong-park-woodland.odbl.json raw/regional.json models --render
node scripts/pack-hwangseong-park.mts models/hwangseong-park-woodland.raw.glb assets/hwangseong-park-woodland.glb
node --test tests/hwangseong-park-woodland.test.mjs
```
