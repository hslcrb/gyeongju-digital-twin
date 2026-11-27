# Development log: Oreung’s public burial mounds and pine trails

[Source](OREUNG-EXTERIOR.ko.md) · English · [日本語](OREUNG-EXTERIOR.ja.md)

At Oreung in Tap-dong, Gyeongju, we added **five visible exterior mounds, the two summits of the southeast gourd-shaped mound, public visitor path centerlines, and surrounding pines**. Colors and tree shapes are based on exterior photos. We did not build or make claims about interiors, identities of the buried, Sungdeokjeon, ritual facilities, events, or admission operations.

![Public Oreung mounds and pines in Cycles](../../renders/oreung-overview.jpg)

[Lawn Cycles](../../renders/oreung-lawn.jpg) · [Pines and path Cycles](../../renders/oreung-pines.jpg) · [Actual desktop](../../renders/oreung-browser-desktop.jpg) · [390 px](../../renders/oreung-browser-mobile.jpg) · [Distant view](../../renders/oreung-browser-far.jpg) · [Pine trail view](../../renders/oreung-browser-trail.jpg) · [Editable Blender source](../../../models/night08-full/README.md)

## From sources to mesh

- We compared [National Heritage Portal Oreung](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1333701720000&pageNo=1_1_1_1), [Digital Heritage documentation and photos](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1333701720000&ctptUid=13898859675106300791), [city public map](https://gyeongju.go.kr/design/tour2019/file/tourMap/01/tourMap4_front.pdf), and [city overhead photo](https://www.gyeongju.go.kr/design/tour2019/img/sub/tMonth_2021/210802_29.jpg). The largest mound follows the agency’s roughly 10 m figure (model 10.03 m from median foot level to top). The agency and [Academy of Korean Studies](https://encykorea.aks.ac.kr/Article/E0032846) assign different numbers to the gourd-shaped mound, so no number is definitive here. Other heights, proportions, foot outlines, and the low saddle between the two peaks are visual approximations.
- Inside [OSM park 477256796](https://www.openstreetmap.org/way/477256796), we cross-checked [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18, a [public near-orthographic reference](https://blog.naver.com/jw1405/222643339990), and official overview photos. The auxiliary image was registered using six visible public points such as trail intersections and roof corners, with about 2.55 m residual, not survey error. Five outlines interpret visible surfaces rather than measurements or excavation records. Existing Gyeongju DSM supplied footing and path height without cutting or re-creating terrain.
- About 912.6 m of public paths [372398307](https://www.openstreetmap.org/way/372398307), [372398317](https://www.openstreetmap.org/way/372398317), [941771649](https://www.openstreetmap.org/way/941771649), [941771654](https://www.openstreetmap.org/way/941771654) were clipped outside enclosed ceremonial grounds. Only a public-facing section of the low geometric railing seen in photos was included. Width and railing location are approximate and do not guarantee actual access. © OpenStreetMap contributors, ODbL 1.0. Source imagery is not distributed.
- An [Oreung vegetation study](https://db.koreascholar.com/Article/Detail/334256) records pine among other species. Across OSM woodland polygons [941771655](https://www.openstreetmap.org/way/941771655), [941771656](https://www.openstreetmap.org/way/941771656), and [941771657](https://www.openstreetmap.org/way/941771657), we placed 336 representative trees, leaving lawn, paths, and the separate Sungdeokjeon grounds clear. Two base forms share bent trunks, open branches and curved foliage fans; close range adds twigs and individual needle meshes. This is not an exhaustive inventory of species, heights, ages, or positions.

## Integration and verification

The regional GLB had no duplicate Oreung mounds and the site is outside the eastern city asset. No DSM, roads, water, or facilities were deleted or clipped. **Only after successful GLB mount** did polygons suppress duplicate global ESA trees in the same grove or lawn; failures preserve the original forest. 80 matched canopy batches use identical matrices, distributed thresholds of 61–96 m, a 6 m transition band, low-poly canopy to 810 m, and the same forest-ground color beyond. Ground and trails do not depend on foliage detail.

Raw GLB partitions and instance matrices were retained, colors/normals quantized to normalized 8 bits, then compressed losslessly with Meshopt. 1,509,900 B, no texture. Three tests examine five mounds, the twin peaks and saddle and closed base, original polygons and paired matrices of 336 trees, and regional exclusion. Actual Chromium software WebGL and 390 px check mound/distant views, pine trail, and zero near/far groups after reset. Existing regional GLB and Oreung loaded; unrelated city details were omitted. An actual ESA failure case reproduced 38,288 representative global trees after mount versus 38,293 when only Oreung was blocked. Only five original fallback trees were excluded; counts are not real trees. This is not public deployment, visitor guidance, or field FPS.

## Reproduction

```sh
node scripts/extract-oreung-terrain.ts /path/to/gyeongju.glb raw/regional.json
PYTHONPATH=/path/to/shapely python scripts/extract-oreung.py /path/to/site.osm data/oreung-exterior.odbl.json
BLENDER_VENDOR=/path/to/blender-compatible-shapely blender -b -t 14 --python-exit-code 1 --python scripts/build-oreung-exterior.py -- data/oreung-exterior.odbl.json raw/regional.json models --render
node scripts/pack-oreung-keep-instances.mts models/oreung-exterior.raw.glb assets/oreung-exterior.glb
node --test tests/oreung-exterior.test.mjs
```

Original DSM and review cameras are in the Blender source, not the web GLB. Image downloads and near-orthographic comparisons are local reproduction inputs.
