# Songdaemal Lighthouse exterior · Two lighthouses and rocks north of Gampo Port

[Source](SONGDAEMAL-LIGHTHOUSE-EXTERIOR.ko.md) · English · [日本語](SONGDAEMAL-LIGHTHOUSE-EXTERIOR.ja.md)

The [city guide](https://search.gyeongju.go.kr/tour/page.do?mnu_uid=4862) says the white cylindrical old lighthouse was retained and the new tower, inspired by Gameunsa’s three-story stone pagoda, was built in 2001. The [Gampo area guide](https://www.gyeongju.go.kr/tour/page.do?area_uid=165&cmd=2&code_uid=1016&mnu_uid=4718&pageNo=2) distinguishes **Gampo Port South Breakwater Lighthouse** from Songdaemal. Both modeled towers occupy the same headland; neither is duplicated at the earlier south breakwater or Jeonchon caves.

![Blender view of the headland and nearby rocks](../../renders/songdaemal-lighthouse-shore.jpg)

## Translating the photographs into geometry

- **Old light.** Only the tapered white cylinder, lower molding band, round upper balcony and black rails, dark glazing and light cap, small circular opening and stair-side exterior entrance visible in [recent public photos](https://www.gjnews.com/news/view.php?idx=83586) and [city materials](https://search.gyeongju.go.kr/tour/page.do?mnu_uid=4862) were made.
- **New light.** The [Ocean Education Portal](https://www.ilovesea.or.kr/culture/culturemap/detail.do?ca01code=160417200049) distinguishes the hanok base from the pagoda-inspired top. The base’s dark tiles and corridor, three light square tiers with flared eaves and glazed-looking top are separate meshes. Lamp characteristics and operation are not implemented.
- **Georeference.** [OSM node 13729267611](https://www.openstreetmap.org/node/13729267611) anchors the asset. It is a navigation and map point, not a measured summit center, so [public aerial imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) was used to compare roof outlines and relative positions. Display heights of about 15.13 m and 16.56 m are photo-based, not focal elevations, heights above sea level or official tower dimensions.
- **Natural rock immediately below.** [OSM coastline way 576409430](https://www.openstreetmap.org/way/576409430), exposed rock in aerial imagery, and low strata and stones in photos informed four distinct meshes limited to the verified headland. No spray, depth, tidal extent or distant reefs were inferred.

![Blender comparison of the cylindrical old tower and pagoda-shaped new tower](../../renders/songdaemal-lighthouse-towers.jpg)

## Fitting Gampo terrain

We raycast against the detailed Gampo GLB terrain for each base height. Bases bury into part of the slope, and the new tower has a narrow visual slope between the steep DSM approximation and base. This is not a separate mapped feature or access route. Anchor `[129.5114167, 35.8072778]`, project east/north `[27112.980, -2747.427]` m, ground Y `15.9016` m, node `songdaemal-lighthouse-focus`.

Only approximate structures starting with `송대말등대` and `RockShelf_Songdaemal` in Gampo’s base GLB are hidden upon successful loading. Other terrain, shore, Jeonchon caves, south breakwater and pines remain. Original photos and aerial tiles are not included as textures or in this document.

Cycles rendered the towers and coast. Three.js decoded both GLBs to test coordinates, structurally distinct towers and base contact with terrain. This public exterior approximation is not a survey, hydrographic drawing, interior model or aid to navigation.

OSM coordinates and coastline © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright). Bounds and hashes are in `data/songdaemal-lighthouse-exterior.json`.

```sh
node scripts/unpack-world-glbs.mjs out/world-editable
blender -b --python-exit-code 1 -P scripts/build-songdaemal-lighthouse-exterior.py -- \
  --repo . --source data/songdaemal-lighthouse-exterior.json --terrain out/world-editable/gampo.glb --out out
npx --no-install gltfpack -i out/songdaemal-lighthouse-exterior.glb -o assets/songdaemal-lighthouse-exterior.glb -c -kn -km -ke -vpf -vp 20
cp out/songdaemal-lighthouse-exterior-metrics.json data/
node --test tests/songdaemal-lighthouse-exterior.test.mts
blender -b out/songdaemal-lighthouse-exterior.blend -P scripts/render-songdaemal-lighthouse-exterior.py -- \
  --metrics data/songdaemal-lighthouse-exterior-metrics.json --terrain out/world-editable/gampo.glb --out docs/renders
```
