# Ryomi on Hwangridan-gil: the public south-facing hanok frontage

[Source](RYOMI-HANOK-FRONT.ko.md) · English · [日本語](RYOMI-HANOK-FRONT.ja.md)

This model depicts one south-facing hanok at 1058-1 Poseok-ro shown by Gyeongju City as the **Ryomi exterior**. It follows the dark timber columns, four paired lattice bays and left glazing bay, pale rafter ends and gray roof tiles in the photograph. Outer gate photos under the same name show another structure, so they were not combined.

## References and scope

- The address on the [official Gyeongju tourism listing](https://search.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=7278&listType=list&mnu_uid=4829&pageNo=13&sortKwd=&srchKwd=), [city exterior photo](https://www.gyeongju.go.kr/upload/content/thumb/20240102/E3EEF5D4AD4048C8B17C30F04CB20F5E.jpg), and [Sangsang Hwangridan-gil introduction](https://www.gyeongju.go.kr/hwangridan/article/view.nm?article_id=584&bbsId=6) identify the subject. A separate tourism-board gate photo was used only to distinguish the scope.
- We compared the [OSM Ryomi point](https://www.openstreetmap.org/node/6788063585), [mapped hanok outline](https://www.openstreetmap.org/way/1481128754), and [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9). The place and city guide points differ slightly within the same lot; the city point lies within the long hanok outline. The photo's long roof ridge corresponds to the southern outline. [OSM attribution](https://www.openstreetmap.org/copyright).
- Columns, beams, wood framing around glass, overlapping tile ends and rounded upper runs, ridge folds and gently upturned ends are meshes. Beige is limited to the granite plinth and exposed timber end grain. Only the front roof slope was added; the existing host rear roof remains.
- No slab path, full yard, outer gate, neighboring stores, people, menus or hours, furniture, or interiors. The official façade photo shows no large fixed shop name; no gate lettering was transferred to the façade and no sign was invented. Glass is an opaque dark surface.
- OSM outline yields about 14.75 m frontage width. Eaves about 3.11 m, main ridge about 5.24 m. Tile slopes, timber color and lattice density are modeled estimates from photo proportions. No photograph or business graphic was reused.

## Coordinates, ground and preservation

- Relative to the model root: east `-113.9m`, north `402.515m`. Display point WGS84 `129.20973599501372, 35.83561724390144`, world point east `-113.9498475119m`, north `402.2191702761m`. Three.js uses km and north is `-Z`.
- Actual city DSM visual Y `79.2548828125m`, existing map altitude `39.62744140625`. Focus `ryomi-hanok-front`, root `ryomi-hanok-front-focus`, Three direction `[-.16615837,.16,.98609908]`. The shallow granite plinth meets the same ground samples.
- No masks on original city hanok walls or roofs. Front timbers stand in front of the original wall, and new front tiles sit thinly above the similarly oriented estimated city roof. Rear roof, sides, nearby buildings, roads, sidewalks and canopy remain unmasked. Tiles and plinth are not registered as a separate flight surface.
- Compared overlap with the existing nine-site Hwangridan set, Hwangnam Bread flagship and Hwangnam Sand GLBs. The parcel and attractions are separate scene assets and do not replace existing selections.

## Verification and reproduction

On the actual packed city GLB, we checked 30 paired roof sample rays, rear preservation, original-wall/new-front order, plinth contact on the DSM, and disjointness from current roads and other existing frontages. Lattice and gray tiles are actual Meshopt-decoded geometry, not photo planes. Two Cycles images use ground sampled from the city. Preview backgrounds and cameras are for review, not actual viewing points or route guidance.

![Front of the Ryomi hanok](../../renders/ryomi-hanok-public-front.jpg)

![Oblique view of front tiles and timber lattice](../../renders/ryomi-hanok-roof-oblique.jpg)

```sh
blender -b -t 3 --python-exit-code 1 --python scripts/build-ryomi-hanok-front.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --out out/native
gltfpack -i out/native/ryomi-hanok-front.glb -o assets/ryomi-hanok-front.glb -c -kn -km -ke -vpf -vp 20
cp out/native/ryomi-hanok-front-metrics.json data/ 
RYOMI_PROJECT_ASSETS=assets node --test tests/ryomi-hanok-front.test.mjs
blender -b out/native/ryomi-hanok-front.blend -t 5 --python-exit-code 1 --python scripts/render-ryomi-hanok-front.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --metrics data/ryomi-hanok-front-metrics.json --out docs/renders
```
