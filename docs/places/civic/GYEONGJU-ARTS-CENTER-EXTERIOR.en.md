# Gyeongju Arts Center exterior · Hanok eaves reinterpreted in a modern building

[Source](GYEONGJU-ARTS-CENTER-EXTERIOR.ko.md) · English · [日本語](GYEONGJU-ARTS-CENTER-EXTERIOR.ja.md)

The performance and exhibition complex west of Hwangseong Park at 1 Alcheonbuk-ro is a separate exterior asset, not an interior venue or the park’s stadium. The [Gyeongju Cultural Foundation facility guide](https://www.garts.kr/index.do?menuId=00000580) confirms the address and public layout, and the [city opening record](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1334&pageNo=480&pageOrder=0&pagePrvNxt=1&parm_bod_uid=87842) confirms the fountain plaza.

![Review render of the main south frontage where it meets the road](../../renders/gyeongju-arts-center-facade.jpg)

## Recognizable silhouette

- [AURUM’s architecture record and photographs](https://www.aurum.re.kr/Bits/BuildingDoc.aspx?mm=4&num=1898&ss=1) document Samoo’s design and mosaic tile, aluminum roof and double glazing. Its description of gentle curves drawn from hanok eaves and royal tomb grounds informed the roof’s raised outer tips, white curve behind the south glazing and upper teal band. Roof top, underside and edges, curved white cladding, glass band, frames and plaza stairs are independently editable meshes.
- The footprints of [OSM main building 535888372](https://www.openstreetmap.org/way/535888372) and [east annex 535888373](https://www.openstreetmap.org/way/535888373) were used. The main model-axis box is approximately 54.19 × 137.14 m, calculated from public mapping, not construction drawings. The low white curved east annex is distinct from the main hall and has a slanted glazed skin to the south. [Public aerial imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) and the layout corroborate the two buildings’ relationship and plaza direction.
- The fountain uses [OSM node 5192889488](https://www.openstreetmap.org/node/5192889488). Its circular band has depth and shading, but fountain counts, machinery, basin dimensions and operating schedule were unverified and omitted or represented only as a static approximation. Facility names on the plan did not justify inventing floors.

![Review render of the main roof and low eastern annex](../../renders/gyeongju-arts-center-exterior.jpg)

Roof height and curvature, curtain-wall divisions, white curve, rear form and pavement/water finishes are photo-based approximations. No individual crackle patterns, source images or satellite photos were copied into textures. Interiors, seats, stage and operating information are out of scope.

## Integration and review

- This model does not share coordinates, sources or textures with Gyeongju Station in Geoncheon-eup. Ground height comes from the city base terrain and `gyeongju-arts-center-focus` anchors the map view. The anchor is `[129.2061285, 35.8625373]`, project east/north `[-439.659, 3393.671]` m.
- Cycles review covered the south façade and southeast overhead angle. Three.js decoded the real GLB to verify the anchor, terrain units, source feature IDs for both buildings and the plaza, and absence of textures. Hiding duplicate regional buildings and final deployment are integration checks.
- OSM coordinates © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright). Source bounds and hashes are in `data/gyeongju-arts-center-exterior.json`.

```sh
node scripts/unpack-world-glbs.mjs out/world-editable
blender -b --python-exit-code 1 -P scripts/build-gyeongju-arts-center-exterior.py -- \
  --repo . --source data/gyeongju-arts-center-exterior.json --terrain out/world-editable/gyeongju.glb --out out
npx --no-install gltfpack -i out/gyeongju-arts-center-exterior.glb -o assets/gyeongju-arts-center-exterior.glb -c -kn -km -ke -vpf -vp 20
cp out/gyeongju-arts-center-exterior-metrics.json data/
node --test tests/gyeongju-arts-center-exterior.test.mts
blender -b out/gyeongju-arts-center-exterior.blend -P scripts/render-gyeongju-arts-center-exterior.py -- \
  --terrain out/world-editable/gyeongju.glb --metrics data/gyeongju-arts-center-exterior-metrics.json --out docs/renders
```
