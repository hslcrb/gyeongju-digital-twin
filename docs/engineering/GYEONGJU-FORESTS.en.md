# Mountains and forests of Gyeongju: satellite tree cover and elevation terrain

[Source](GYEONGJU-FORESTS.ko.md) · English · [日本語](GYEONGJU-FORESTS.ja.md)

Forest is rendered only where satellite data observed tree cover within Gyeongju’s administrative boundary (district code 47130). The mountains follow the existing Gyeongju Copernicus WorldDEM DSM. **Forest and peak locations come from source data; individual tree species, age, and position are representative, not surveyed.**

## Sources and coverage

- Four tiles from [ESA WorldCover 2021 v200](https://esa-worldcover.org/en/data-access) ([data DOI](https://doi.org/10.5281/zenodo.7254221), CC BY 4.0): `N33E126`, `N33E129`, `N36E126`, `N36E129`. © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data 2021. The 10 m raster class `10 Tree Cover` was sampled at 24 m scene-cell centers and clipped to the boundary. This yields 1,625,380 forest cells, about 936.22 km², a sampled cell area sum rather than official statistics. The Korea Forest Service [public forest stand map listing](https://www.data.go.kr/data/15093362/fileData.do) was reviewed, but city/county source data require individual application and were not included. Changes since 2021 and actual species are not reflected.
- Elevation reuses the [Copernicus DEM](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM) DSM. The terrain grid is about 250 m and keeps existing 2× displayed height. ESA’s 10 m tree classification does not imply 10 m 3D mountain accuracy. Tree roots are sampled against the same triangular DSM surface. Road and coast scene elevations were not changed.
- The 2026-11-24T21:21:23Z [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) / [Geofabrik South Korea PBF](https://download.geofabrik.de/asia/south-korea.html) snapshot yielded 204 named `natural=peak` nodes within Gyeongju (ODbL 1.0). Shortcuts cover Tohamsan, Geumobong, Gowibong, Danseoksan, Gumisan, Mujangsan, Samtaebong, Sogeumgangsan, and Nangsan; the rest are in the dropdown. OSM summit elevations and displayed DSM heights are separate. Peaks missing from OSM are not necessarily represented.
- Exact hashes, versions, and feature provenance: [cover manifest](../../data/gyeongju-forest-coverage.json), [tree stock manifest](../../data/gyeongju-tree-stock.json), [peak extract](../../src/gyeongju-mountains.json).

## Trees seen up close

All four original authors published the models under CC0. Distant views use the terrain’s satellite canopy texture and simple instances, middle distance uses multilayered crown silhouettes, and nearby views use these 3D meshes and materials. No CSS illusion or single green plane substitutes for them.

| Kind | Original | Use |
| --- | --- | --- |
| Pine | [Tevy Scots Pine](https://tevy.dev/models/scots-pine) | Genus-level visual proxy, not an exact Korean red pine (*Pinus densiflora*) |
| Oak | [3DAssets Oak Tree Mature](https://3dassets.dev/assets/dense-temperate-forest-flora-oak-mature-7bc940c3) | General oak form; publisher disclosed AI assistance |
| Cherry | [Tevy Cherry Blossom Tree](https://tevy.dev/models/cherry-blossom-tree) | Flowering ornamental model, not current bloom status or exact species |
| Ginkgo | [Tevy Ginkgo Tree](https://tevy.dev/models/ginkgo-tree) | Autumn foliage; tree guard and soil model excluded from forest placement |

A fixed seed accounts for altitude and continuous patches. Pine and oak dominate, with occasional cherry and ginkgo at low elevations. No duplicate planting over the existing Gyeongju World and Gampo detail scenes; the data itself has no artificial boundary holes. Four originals total about 813KB; the Basis decoder and 3D models load only as the viewer approaches. Sample maxima: 38,293 far, 2,600 middle, and 510 near instances. Mobile does not download source tree meshes on first opening the regional view.

## Local verification and evidence

- [Regional mountain and forest browser capture](../renders/gyeongju-forest-regional.jpg), [Tohamsan](../renders/gyeongju-forest-tohamsan.jpg), [Nangsan](../renders/gyeongju-forest-lowland.jpg), [390px mobile](../renders/gyeongju-forest-mobile.jpg).
- `node --test tests/gyeongju-forest.test.mts`: three checks for source mask hash and bounds, reproducibility of species and placement, and CC0 model hashes. `npm run build` and `node tests/browser-forest.ts`: in actual Chromium software WebGL at 1280px and 390px, verified no initial regional 3D downloads, four GLBs and Basis after visiting Tohamsan, no shader errors, and one canvas. Not actual-device FPS or production deployment.
- The [editable Tohamsan Blender sample](../../models/gyeongju-forest-sample.blend) contains about 2.0×1.7 km of west-slope DSM and cover, original meshes and materials for four species, and editable collection instances. [Actual west-slope Cycles render](../renders/gyeongju-forest-cycles-toham.jpg), [four-tree comparison](../renders/gyeongju-forest-cycles-species.jpg): pine, oak, cherry, ginkgo from left to right. This verification sample does not replace Gyeongju’s consolidated Blender source.

### Reproduction

```sh
python scripts/derive-gyeongju-forest.py --region data/gyeongju-scene.json.gz --tiles /path/to/worldcover-tiles --output assets/gyeongju-forest.bin --manifest data/gyeongju-forest-coverage.json
python scripts/extract-gyeongju-mountains.py --pbf /path/to/south-korea-latest.osm.pbf --region data/gyeongju-scene.json.gz --output src/gyeongju-mountains.json
node scripts/prepare-forest-blender-stock.mts /tmp/gyeongju-forest-stock
blender -b --python-exit-code 1 --python scripts/gyeongju-forest.blender.py -- --stock /tmp/gyeongju-forest-stock --output /tmp/gyeongju-forest-cycles
```

Cover generation needs `numpy`, `shapely`, `pyproj`, and `rasterio`; peak extraction needs `osmium`, `shapely`, and `pyproj`. Obtain the input tiles and PBF from their original distributors rather than duplicating them in the repository. Browser textures are converted to PNG before Blender import, preserving original alpha and normal textures and meshes.

See the [woodland, roads, and free-flight follow-up](GYEONGJU-WOODLAND-AND-FLIGHT.ko.md) for current integration and denser Tohamsan renders. The report images below show the initial regional cover rollout.

## Render gallery

| Tohamsan west slope · Blender Cycles | Pine, oak, cherry, and ginkgo · Blender Cycles |
| --- | --- |
| ![Actual Cycles render of four tree types on Tohamsan using terrain and satellite cover](../renders/gyeongju-forest-cycles-toham.jpg) | ![Four original tree forms and materials compared in Blender](../renders/gyeongju-forest-cycles-species.jpg) |

| Gyeongju citywide · WebGL | Tohamsan · WebGL |
| --- | --- |
| ![Citywide satellite forest distribution and terrain-fitted canopy](../renders/gyeongju-forest-regional.jpg) | ![Actual web view of trees near Tohamsan](../renders/gyeongju-forest-tohamsan.jpg) |

| Lowland · WebGL | 390px screen · WebGL |
| --- | --- |
| ![Lowland canopy placement at Nangsan](../renders/gyeongju-forest-lowland.jpg) | ![Gyeongju forest checks on a 390-pixel mobile viewport](../renders/gyeongju-forest-mobile.jpg) |

### Separating the canopy and understory

To avoid mountains covered only by repeated low shrubs, each 24 m cell with observed cover retains one tall representative crown and mixes in a second mature tree where suitable. Mature scene heights are 17–29 m for pine and 16–27 m for oak; young understory trees are 4.8–12.5 m, and shrubs 0.9–3.7 m. Mature cherry and ginkgo reach 12–19 m and 15–24 m respectively, but still appear sparsely in lowlands. The [National Institute of Biological Resources pine flora](https://www.nibr.go.kr/aiibook/access/ecatalogt.jsp?Dir=316&callmode=admin&catimage=&eclang=ko&start=186&um=s) and [Gyeongsangbuk-do Arboretum Mongolian oak guide](https://www.gb.go.kr/Main/open_contents/section/art/page.do?BD_CODE=arbore_directory&B_LEVEL=0&B_NUM=34956500&B_STEP=34956499&Start=36&V_NUM=56&bdName=&cmd=2&dept_code=&dept_name=&key=4&mnu_uid=16277&p1=0&p2=0&word=) informed height ranges, not measured Gyeongju tree heights or ages. The pine remains a same-genus proxy.

Representative mature trees from distant mountains retain their coordinates, species, and heights close up. Middle-distance trees have trunks from ground to canopy; near views prioritize mature trees for 3D meshes. Shrubs use distinct low wide forms; the near mesh cap remains 510. The Tohamsan Blender sample uses the same height ranges but does not match each tree position in the web scene.

[Tohamsan upper canopy Cycles](../renders/gyeongju-forest-tall-toham.jpg) · [Scale comparison Cycles](../renders/gyeongju-forest-tall-species.jpg) · [Near-ground web flight at Tohamsan](../renders/gyeongju-forest-tall-flight.jpg)

### Distance-specific Blender meshes with visible gaps between leaves

Opaque polygonal crowns in the web far, middle, and understory views were removed. Different patterns represent pine needles and layered branches, broad oak leaf clusters, flowering cherry silhouettes, and narrow tall ginkgo crowns. The [editable Blender source](../../models/gyeongju-forest-leaf-lod.blend) embeds 16 editable meshes (four species × four distances), an extra near oak crown, and a 512×384 transparent PNG. Gaps between leaves and branches are transparent. Distant crossed meshes use four triangles, middle meshes 22, near supplementary trees 30, and shrubs eight. Major mature trees viewed next to the camera use the original CC0 leaf-and-trunk 3D meshes. The original opaque oak crown is the exception: the same trunk remains, with an 88-triangle near canopy with gaps. The first leaf LOD GLB downloads about 90 KiB separately; the four original mature tree models load only as the viewer approaches.

Each tree switches at its own threshold within a 220 m far-to-middle band and an 82 m middle-to-near band. Detailed range narrows on a curve as altitude rises. Each tree keeps its coordinates, height, and species. Both sides of a transition use the same ID and threshold to reduce overlap and whole rings switching together. Leaves and branches are visual assets, not observations of individual leaves.

Rebuild: `blender -b --python-exit-code 1 --python scripts/build-forest-leaf-lod.blender.py -- --output /tmp/leaf-lod`. [Blender Cycles review sheet](../renders/gyeongju-forest-leaf-sheet.jpg), [browser Tohamsan](../renders/gyeongju-forest-leaf-toham.jpg), [browser mobile](../renders/gyeongju-forest-leaf-mobile.jpg). Seven unit tests cover each mesh’s UVs, triangles, and embedded PNG. Actual Chromium at 1280px and 390px confirmed one distant GLB and deferred near loading.
