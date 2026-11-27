# Gampo Port Yongoreum Plaza · land-side paving and rails (B21)

[Source](GAMPO-YONGOREUM-PLAZA.ko.md) · English · [日本語](GAMPO-YONGOREUM-PLAZA.ja.md)

## Confirming the existing facility

This is part of the **present Yongoreum Plaza** on land at the entrance to Gampo Port's south breakwater. We did not mix in generic pre-typhoon photos of Gampo Marine Park with pinwheels and former landmarks. The Yongoreum Plaza entry in [Gyeongju City's official guide 4701](https://gyeongju.go.kr/tour/page.do?mnu_uid=4701) explains that the park was renovated after typhoon damage. The [city's 2025 event announcement](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=416&parm_bod_uid=292491&step=258) confirms the same public facility at Gampo-ri 505-66.

- [Recent city plaza photo 18](https://www.gyeongju.go.kr/design/tour2019/img/sub/tMonth_2025/202507-18.jpg), [19](https://www.gyeongju.go.kr/design/tour2019/img/sub/tMonth_2025/202507-19.jpg), [20](https://www.gyeongju.go.kr/design/tour2019/img/sub/tMonth_2025/202507-20.jpg): compared shoreline and land-side rail forms. We did not recreate the whole Time Tunnel, bridges, stepping stones, café, memorial sculptures, buildings or coastal facilities. The original photo textures are not distributed.
- [Sample Esri World Imagery tile](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103117/225374), z18 x225373–225375 / y103115–103117: identified the plaza's pale gray and aqua bands and ocher paving line near the sea. Only the identifiable railing length was selected from the narrow trace near the channel. These colors depict **dry plaza paving**, not water.
- © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright): [coastline 576373406](https://www.openstreetmap.org/way/576373406), [nearby cycleway 1499891732](https://www.openstreetmap.org/way/1499891732), [Gampo-ro 2-gil 182033519](https://www.openstreetmap.org/way/182033519), [south breakwater 1500640502](https://www.openstreetmap.org/way/1500640502). Plaza name and extent come from official references and aerial imagery, not a separate OSM plaza polygon.

## Scope and limitations

- Authored real meshes for about **3,726.25m²** of wave-pattern paving in five colors and approximately **60.87m** of fixed land-side rails only. No road creation, access route, water levels, waves or facility operation were modeled. Color, rail spacing and vertical dimensions approximate visible shapes, not construction drawings or surveys. The narrow rail is on dry ground inside the channel boundary seen from above.
- Intersected the paving with the coastal-cut DSM triangles from existing `gampo.glb` and subdivided at 1.05m. Edge vertex colors blend toward the underlying ground color and normals interpolate actual existing terrain normals. Vertex-color relief in profile is visual only. The original ground elevation was not replaced. Canal details, retaining stonework and actual heights not resolved by the source were not reconstructed.
- Display the plaza only when the original Gampo GLB terrain is loaded correctly. If either is missing, do not show it at an incorrect elevation or obscure coastline and roads. No separate water surface, waves, clipping window, depths or facility operation script.
- Investigation found the regional DEM covering parts of existing water at other harbors such as Najeong. Rather than raise breakwaters by 7–14m or invent surrounding water, we left them out. This is separate from Najeong Fine Sand Beach and the existing Cheoksa, Songdaemal and Jeonchon assets.

## Actual verification

- Compared original Gampo terrain to 3,257 dry-surface sample pairs. Maximum offset **0.02562 display m**, minimum original ground above existing East Sea plane 0.27353 display m, at least 15.928m from the OSM coastline, and worst normal deviation 0.000498rad. Intersections with existing Gampo breakwater, asphalt and natural coast GLB were zero. The maximum nearby linear RGB difference at 160 edges was 0.03135.
- Checked 300 near-ground railing vertices: maximum 1.166m from original ground and at least 41.109m from the OSM shoreline. The visible plaza and rail and the actual channel were reviewed in the original Gampo daytime render below. There is no bounding-box overlap with the existing south-breakwater lighthouse, Gampo Market, Cheoksa or Najeong assets.
- Reviewed two Blender Cycles images and an actual Vite production build in Chromium. Existing Gampo terrain, sea, roads and breakwater in the Cycles views are QA references and were excluded from the delivery GLB. The model is not advice on footing, marine activity safety or operation.

## Regeneration

```sh
python scripts/extract-plaza.py path/to/park.osm data/gampo-yongoreum-plaza.odbl.json
node scripts/extract-plaza-terrain.ts assets/gampo.glb data/plaza-gampo-terrain.json
blender -b -t 4 --python scripts/build-plaza.py -- data/gampo-yongoreum-plaza.odbl.json data/plaza-gampo-terrain.json build --render
node scripts/pack-plaza.mts build/gampo-yongoreum-plaza.raw.glb assets/gampo-yongoreum-plaza.glb
GAMPO_ASSETS="$PWD/assets" node --test tests/gampo-yongoreum-plaza.test.mjs
npm run build
```

`BLENDER_VENDOR` points to a Shapely 2.1+ directory compatible with Blender's bundled Python. No location advertising, event creation or publication of a searchable place was performed using the reference coordinates.
