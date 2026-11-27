# Solgeo Art Museum exterior | Split levels by Apyeongji Pond

[Source](SOLGEO-MUSEUM-EXTERIOR.ko.md) · English · [日本語](SOLGEO-MUSEUM-EXTERIOR.ja.md)

Solgeo Art Museum, inside Gyeongju Expo Park at 614 Gyeonggam-ro, was built as an independent exterior asset. The [museum history and official photographs](https://www.gjsam.or.kr/programs/page/page.aspx?mnu_uid=83) confirm the building opened by Apyeongji in 2015. The operator's more recent [visitor information](https://www.gjsam.or.kr/programs/page/page.aspx?mnu_uid=76) also calls the park Gyeongju APEC Memorial Park. These names do not refer to two different museums.

![Cycles view from Apyeongji of the low museum exterior and terrain](../../renders/solgeo-museum-lakeside.jpg)

## Architecture and mapping evidence

- Architect Seung Hyo-sang's firm, IROJE, describes the relationship between the west approach and Apyeongji to the east in its [competition record](https://iroje.com/newsletter/vol-112/) and explains the sloped site and staggered levels in its [design record](https://iroje.com/newsletter/vol-114/). The light exposed concrete, low dark roofs, broad glazing strips and partial timber screens visible in official photos use separate meshes. The design site's roughly 12 m grade change was not copied as an as-built roof height or construction dimension.
- No explicit OSM footprint for the entire building was found. Roofs in [public aerial imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) were cross-checked against official aerial photos and **nine visible roof segments were traced by hand**. These are not nine independent buildings or legal footprints. Roof and story heights, glazing and louver depths, and joints are estimated. Coordinates follow the building identified west of the pond, not the generic photo-map pin in front.
- The site uses adjoining sections from the [museum public trail guide](https://www.gjsam.or.kr/programs/page/page.aspx?mnu_uid=164) and OSM pedestrian ways [1009211879](https://www.openstreetmap.org/way/1009211879), [1009742243](https://www.openstreetmap.org/way/1009742243) and [1009633328](https://www.openstreetmap.org/way/1009633328). Some visible paving was added, but disconnected segments were not joined arbitrarily; the model does not advise on current access or recommend routes. The water outline is [Apyeongji way 1009742242](https://www.openstreetmap.org/way/1009742242); exposed stone on the west bank is approximated from photos. Depth, water level and views from inside the galleries are not modeled.

![Cycles view of paving and building volumes from the public west approach](../../renders/solgeo-museum-approach.jpg)

## Integration and validation

The exterior anchor node is `solgeo-museum-focus`, longitude/latitude `[129.28918004,35.828848112]`, project east/north `[7055.846,-350.276]` m. The asset was fitted to global render terrain and reviewed in Cycles views from the west approach and east shore. Loading the actual GLB in Three.js confirmed its world position, nine roof segments, three nearby walk sections and the pond OSM ID.

There are no artworks, interiors, outdoor sculpture replicas, non-public spaces or operational details. Source photos and map tiles are not republished as textures. OSM coordinates and tags © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright). Source hashes and trace extents are in `data/solgeo-museum-exterior.json`.

```sh
node scripts/unpack-world-glbs.mts out/world-editable
blender -b --python-exit-code 1 -P scripts/build-solgeo-museum-exterior.py -- \
  --repo . --source data/solgeo-museum-exterior.json --terrain out/world-editable/gyeongju.glb --out out
npx --no-install gltfpack -i out/solgeo-museum-exterior.glb -o assets/solgeo-museum-exterior.glb -c -kn -km -ke -vpf -vp 20
cp out/solgeo-museum-exterior-metrics.json data/
node --test tests/solgeo-museum-exterior.test.mts
blender -b out/solgeo-museum-exterior.blend -P scripts/render-solgeo-museum-exterior.py -- \
  --metrics data/solgeo-museum-exterior-metrics.json --terrain out/world-editable/gyeongju.glb --out docs/renders
```
