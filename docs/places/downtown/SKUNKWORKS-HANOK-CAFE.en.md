# Hwangnidan-gil Skunkworks · Exterior and hanok courtyard at 1058-3 Poseok-ro

[Source](SKUNKWORKS-HANOK-CAFE.ko.md) · English · [日本語](SKUNKWORKS-HANOK-CAFE.ja.md)

Three buildings and the courtyard between them at the Skunkworks Hwangnidan-gil branch are modeled from Poseok-ro. Rather than a green roof or a distant hanok placeholder, the courtyard eaves, wooden frames, flagstones and outdoor seating visible on approach are actual Blender meshes. Neighboring Ryomi to the west (1058-1 Poseok-ro), existing roads and the area around Hwangnam Market are unchanged.

## What the site photos confirm

- The [city tourism listing](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=27&mnu_uid=4812) and [city exterior photo](https://www.gyeongju.go.kr/upload/ckuploads/2020/20200204/5444BAAFDB6E4B26AAB82023F77A2023.jpg) establish the address, three buildings, open forecourt, stones around the tree, light-colored chairs with backs, and the contrast of pale foundation walls, charcoal tiles and timber frames. 2020 is the publication-path year, not a confirmed capture date.
- The [Skunkworks business profile](https://www.daangn.com/kr/local-profile/%EC%8A%A4%EC%BB%B9%ED%81%AC%EC%9B%8D%EC%8A%A4-9thbhgt2udvz/) and [official shop channel](https://www.instagram.com/skunkworks_official/) identified the branch. Outdoor photos in a [2025-05-04 visit report](https://gosary.tistory.com/260) confirm the roadside low white wall, stepping stones, right-hand timber lattice and long eaves. Lit photographs were used only to read window and wall geometry, not to verify current opening or lighting specifications.
- Exact identification uses the [OSM shop node 11539409273](https://www.openstreetmap.org/node/11539409273), [right building 1481128744](https://www.openstreetmap.org/way/1481128744), [left building 1481128745](https://www.openstreetmap.org/way/1481128745) and [rear building 1481128746](https://www.openstreetmap.org/way/1481128746). [Ryomi 1481128754](https://www.openstreetmap.org/way/1481128754) is a separate outline. OSM supports plan location and extent; roof height and curvature, chairs, surfaces, species and interiors were not surveyed and are approximate or omitted. © OpenStreetMap contributors, ODbL.

## What was made in Blender

1. **Three exteriors and ground:** Elevation came from existing `terrainland` triangles. Roofs were fitted separately in length, direction, height and extent rather than combined into one box. Courtyard faces have separate reflective glass, lower timber panels, columns and deep lattice. Unverified rear faces are simple outer walls. No ordering or seating interiors.
2. **Eaves and roofs:** Outer corners rise gradually; concave pan tiles and semicircular cover tiles are separate. Exposed surfaces, drip ends, ridges and round rafter profiles visible up close are physical meshes. Repeated hidden undersides were omitted to save web triangles.
3. **Courtyard:** Cut flagstone edges and thickness are modeled, with separate substrate below joints fitted to terrain. The central tree has a stake and small individual leaf meshes at branch tips. Wood and stone textures, stone edging, slightly rotated round tables and backed chairs are distinct. The trunk and crown are photo-based; species is not identified. No people, menus, advertising or photo textures.
4. **Surfaces:** Poly Haven CC0 [Granite Tile 04](https://polyhaven.com/a/granite_tile_04), [Rock Boulder Dry](https://polyhaven.com/a/rock_boulder_dry) and [Dark Wooden Planks](https://polyhaven.com/a/dark_wooden_planks) were processed into small albedo and normal maps. The dark roof-tile albedo is adjusted separately. Textures are packed in .blend and GLB; neither the store's actual wood nor tiles were scanned.

## Compositing against the existing street

- Original OSM outlines were used to calculate city façade/roof triangle coordinates and material ownership. When the model is ready, only 36 walls and 16 roof triangles belonging to the shop, 52 total, can be masked. The original `city-detail.glb` is unchanged. Triangles are resolved by address and position even when rear and front roofs share one name. The 22 adjacent outlines examined, including Ryomi, remain unchanged. Overlapping ownership claims reject layer readiness rather than concealing a conflict.
- The final packed model was decoded in Three.js and Meshopt and projected against downtown roads, kept neighbor faces and Ryomi's detailed GLB. Positive-area overlaps: zero among 1,339 original candidates. A positive control compares real asphalt triangles with themselves to verify detection. This does not prove field agreement between map and road coordinates to the centimeter.
- The two Cycles frames use the same space extracted from actual original city, road and Ryomi assets and the same lens. Only replacement of the 52 old faces and new exterior differs. The standalone material-bearing GLB was decoded as well. These are not production web screens or nighttime site photos.

| Original plain outlines | New exterior and courtyard |
| --- | --- |
| ![Original outlines from Poseok-ro](../../renders/skunkworks-before.jpg) | ![Same lens: three hanok buildings and courtyard](../../renders/skunkworks-after.jpg) |

![Individual flagstones, assembled roof and wooden frames from the courtyard](../../renders/skunkworks-courtyard.jpg)

## Next café candidates

| Candidate | Evidence | Remaining checks before adding |
| --- | --- | --- |
| **Café Neung**, 3 Poseok-ro 1068beon-gil | [Municipal listing](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=26&listType=list&mnu_uid=2501&pageNo=29&sortKwd=name&srchKwd=), [address-matched photo report](https://k-sein.tistory.com/158) | The old Hwangnam Bath sign and rooftop rail are key. Match façade across dates, then verify shop and neighbor outlines. |
| **Gabaehyangju**, 1063 Poseok-ro | [Municipal roastery profile and exterior](https://search.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=6866&mnu_uid=2287) | Keep the present front. Check gray brick, deep glass-frame dimensions and sidewalk doorway alignment; do not give it uniform Skunkworks-style tiles. |
| **Olive**, 7-6 Sajeong-ro 57beon-gil | [City garden photo](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=7295&listType=list&mnu_uid=2287&pageNo=1&sortKwd=&srchKwd=), [visit report showing garden and entry](https://jamb0ng.tistory.com/entry/%EA%B2%BD%EC%A3%BC%ED%99%A9%EB%A6%AC%EB%8B%A8%EA%B8%B8-%EC%B9%B4%ED%8E%98-%EC%98%AC%EB%A6%AC) | Existing model unchanged. Next verify garden boundary and large tree positions for main and side wings from the entry wall. |
| **Bihwa Coffee**, 6 Sajeong-ro 50beon-gil | [City shop list](https://www.gyeongju.go.kr/hwangridan/user/storeList.nm?tpbizNm=%EC%B9%B4%ED%8E%98), [business photos and notes](https://www.daangn.com/kr/local-profile/%EB%B9%84%ED%99%94-wnp41jdtqn2m/) | Prioritize boundary and sign over mother-of-pearl interiors. Obtain opposite alley photos; omit any uncertain rear courtyard or elevation. |

## Rebuild

```sh
node scripts/extract-skunkworks-host.ts assets /tmp/skunkworks-host.json
blender -b -t 6 --python-exit-code 1 --python scripts/build-skunkworks-exterior.py -- \
  --plan data/skunkworks-facade-source.json --host /tmp/skunkworks-host.json \
  --materials assets/materials/skunkworks --out /tmp/skunkworks
npx --no-install gltfpack -i /tmp/skunkworks/skunkworks-raw.glb \
  -o assets/skunkworks-hanok-exterior.glb -cc -vp 13 -vt 12 -vn 9 -kn -km
node --test tests/skunkworks-hanok-exterior.test.mts
```
