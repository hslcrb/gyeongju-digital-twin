# Development log: Nodong-ri Bonghwangdae and its public plaza

[Source](BONGHWANGDAE-EXTERIOR.ko.md) · English · [日本語](BONGHWANGDAE-EXTERIOR.ja.md)

We built **Bonghwangdae (Nodong-ri Tombs)** in central Gyeongju as a replacement layer over the base urban terrain. Bonghwang-ro runs between two tomb groups, but Bonghwangdae is part of the Nodong-ri group east of the road. It is identified using the [city description and site photos](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4751) and [national heritage commentary](https://my.heritage.go.kr/public/commentary/culSelectDetail.do?ccbaAsno=0000380000000&ccbaCpno=1333700380000&ccbaCtcd=37&ccbaKdcd=13). It is not part of the 16-mound Hwangnam-ri Daereungwon GLB and lies roughly 140.6 m from that enclosure.

## From field references to model

- Coordinates come from [OpenStreetMap mound 382249600](https://www.openstreetmap.org/way/382249600) (v5, 2026-11-08), [Nodong-ri Tombs 42435533](https://www.openstreetmap.org/way/42435533), [east pedestrian plaza 76822319](https://www.openstreetmap.org/way/76822319), and public connecting paths 76822321, 76822322, and 76824329. The more distant 76822320, private housing outside the site, and visitors are not included. One northeastern compacted-earth path segment is traced separately from [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18. © OpenStreetMap contributors, ODbL 1.0. Photos and aerial tiles were used for comparison only and were not copied into the output.
- The Korea Heritage Service records a height of 22 m and diameter of 82 m; the [National Research Institute of Cultural Heritage archive](https://portal.nrich.go.kr/kor/archeologyUsrView.do?idx=3695&menuIdx=567) gives 21.1 m and an east–west span of 83.9 m. The viewer preserves the current OSM outline to fit urban terrain (78.71 m projected east–west width; 4,835.26 m² area). The urban terrain retains its 2× displayed height, but the 21.1 m mound height is not exaggerated further. Maximum exterior height is 21.25 m above the median toe samples. The outline and mound are not a precision survey reconstruction.
- We kept all irregular outline vertices and built the slope and rounded shoulder in 52 tiers. The summit depression noted by the research archive is a shallow closed surface using a parameter of about 0.66 m. That depth is not measured, and no path up the mound, stone chamber, or entrance was created.
- The city’s [night photos and guide](https://gyeongju.go.kr/tour/page.do?mnu_uid=4859) show several sizable old trees. Comparing aerial crowns and city photos, we modeled four representative forms visible around the slopes at approximate root locations. These are not evidence of exact tree count, species, age, or trunk center; colors are a seasonal treatment for visual review. The crowns are not simple spheres: branching trunks, roots, twigs, and folded leaf faces are editable.

## Terrain integration and verification

Rays were cast onto coordinates decoded by Three from the compressed urban mesh. Public lawn, compacted-earth paths, and plaza follow the same terrain/land triangulation, preserving the city. When the asset activates, only the city-detail.glb `mapped-tomb-reliefearth` window [-.07215,-1.07058,.00708,-.99149] is clipped. Tests confirmed it trims just 142 existing Bonghwangdae faces, with no other mound faces crossing the boundary.

The optimized GLB has 13 meshes, 95,346 triangles, and a size of 1,629,296 B, with no external textures. Verification included three integrated city and GLB checks, npm run build, and map selection and frame inspection in real Chromium software WebGL on desktop and 390px mobile. Browser checks loaded the regional gyeongju, downtown city-detail, and this asset, omitting only unrelated detail layers in the test environment. This was not production or a mobile FPS measurement. The Blender Cycles views came directly from the editable meshes and terrain.

## Reproduction

```sh
node scripts/extract-bonghwangdae-city-terrain.ts /path/to/city-detail.glb raw/city-terrain-part.json
PYTHONPATH=/path/to/shapely python scripts/extract-bonghwangdae.py /path/to/osm.xml /path/to/daereungwon-exterior.json data/bonghwangdae-exterior.odbl.json
BLENDER_VENDOR=/path/to/blender-compatible-shapely blender -b -t 14 --python-exit-code 1 --python scripts/build-bonghwangdae-exterior.py -- /path/to/repo data/bonghwangdae-exterior.odbl.json models --render
node_modules/.bin/gltfpack -i models/bonghwangdae-exterior.raw.glb -o assets/bonghwangdae-exterior.glb -kn -ke -cc
node --test tests/bonghwangdae-exterior.test.mts
```

To revisit the original aerial imagery, use scripts/reference-bonghwangdae-ortho.py to fetch tiles locally only. Extraction and render scratch files and reference photos are not shipped as web assets.

[Bonghwangdae scene in the editable Blender collection](../../../models/gyeongju-night-facilities-05.blend)

![Blender render of the east open plaza and old trees](../../renders/bonghwangdae-plaza.jpg)
![Blender render of the closed summit depression and old trees](../../renders/bonghwangdae-crest.jpg)
