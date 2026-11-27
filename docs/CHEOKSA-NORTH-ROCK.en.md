# North of Cheoksa Village, Gampo · Exposed landward rock (B20)

[Source](CHEOKSA-NORTH-ROCK.ko.md) · English · [日本語](CHEOKSA-NORTH-ROCK.ja.md)

## Evidence and location

This is **one stretch of terrestrial outcrop** north of Cheoksa Port’s breakwater and south of Oryu Goara Beach (near 129.513273°, 35.815977°; exact coordinates in place JSON). No official beach designation, separate site name or access route is assumed. The footing uses `감포_일대_·_해안선_따라_절단한_DSM` in the actual displayed `gampo.glb`; the regional `gyeongju.glb` Copernicus DSM is superseded here by Gampo detail and was not used.

- The [city guide to Cheoksa fishing village](https://gyeongju.go.kr/tour/page.do?mnu_uid=4661) and [public photograph](https://gyeongju.go.kr/design/tour2019/img/sub/tMonth_2022/220303_3.jpg) show pale rock and the distant breakwater in one frame. A [public frame in the same direction](https://gyeongju.go.kr/design/tour2019/img/sub/tMonth_2025/202507-03.jpg) from the [city lighthouse route](https://gyeongju.go.kr/tour/page.do?mnu_uid=4701) corroborates direction. These are not mineral composition data or two separate field surveys.
- © OpenStreetMap contributors [ODbL](https://www.openstreetmap.org/copyright), [coastline 576409437](https://www.openstreetmap.org/way/576409437), [breakwater 1499209907](https://www.openstreetmap.org/way/1499209907), [breakwater 1499209916](https://www.openstreetmap.org/way/1499209916), [Cheoksa-gil 1080695327](https://www.openstreetmap.org/way/1080695327). Aerial imagery distinguishes the light-gray substrate from artificial decking and terminal. Mapped breakwaters, roads and facilities were excluded from the terrain selection.
- [Esri World Imagery reference tile](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103105/225380), z18 x225379–225381 / y103105–103107. Only contrast and the water/land boundary were used. Limited photos do not measure dike thickness, rock type, height or angle. Shape, fissures and contours are representative approximations; no photos were baked.

## Authoring

- Within a 237.91 m² mineral transition, three outcrops (56.99, 37.26, 24.09 m²) are separate meshes closed to the bottom. Color and geometry reproduce varied layering directions, narrow splits, projections and side faces. Section heights are display approximations, not detailed survey of the natural area.
- The thin face is first split along the original Gampo terrain triangle edges, then raised about 8–27 mm for display. Original Gampo colors and normals are interpolated at boundary vertices, changing gently toward the exposed area. The rock bottom folds into the original ground rather than floating.
- Existing Gampo elevation and cut terrain are unchanged. No sea, coast, waves/foam, road, entrance, breakwater or management was added or altered. Rocks display only when the original Gampo detail loads. Failure does not float the rocks at the wrong height above regional terrain; if only the rock fails, Gampo remains.
- Blender’s Gampo DSM, water, breakwater and road are in a **review-only** collection used for two Cycles renders, not the web Meshopt GLB.

## Verification

- 562 ray pairs against the original Gampo GLB: ground at least 3.647 m above existing display sea level, max projection 0.673 m, minimum distance to OSM shore 6.490 m, zero road or breakwater intersections. At least about 7.013 m from the artificial-feature exclusion mask and 122.241 m from the Oryu end of Gampo’s natural-coast cut. Only areas without structures were used.
- 339 base rays show maximum lift of 0.02672 m. At 70 boundary samples, max linear RGB difference from Gampo was 0.002783, max normal angle 0.004071 rad. Actual files verified three closed rocks and separation from Jeonchon, Songdaemal and Oryu GLBs.
- Two actual Cycles views, local Chromium WebGL and the full production Vite build checked desktop, mobile at 390 px, close view and overview return, prior Oryu Goara/Songdaemal/Jeonchon scenes, hiding when Gampo terrain is absent and retaining it when only new rocks are missing. Unnecessary large scene requests were omitted. This is an environment check, not live deployment.

## Reproduction

```sh
python scripts/extract-cheoksa.py path/to/cheoksa.osm data/cheoksa-north-rock.odbl.json
node scripts/extract-cheoksa-terrain.ts assets/gampo.glb data/gampo-terrain.json
blender -b -t 4 --python scripts/build-cheoksa-rock.py -- data/cheoksa-north-rock.odbl.json data/gampo-terrain.json raw-build --render
node scripts/pack-cheoksa-rock.mts raw-build/cheoksa-north-rock.glb assets/cheoksa-north-rock.glb
CHEOKSA_REGIONAL_ASSETS="$PWD/assets" node --test tests/cheoksa-north-rock.test.mjs
npm run build
```

Set `BLENDER_VENDOR` to the Blender Python Shapely 2.1+ path. Esri and photography originals are not included in editable or distributed files.
