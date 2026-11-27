# Gyeongju Station exterior: the KTX station in Geoncheon-eup

[Source](GYEONGJU-STATION-EXTERIOR.ko.md) · English · [日本語](GYEONGJU-STATION-EXTERIOR.ja.md)

This replaces the rectangular station proxy in the citywide model. The subject is the high-speed station in Geoncheon-eup, not the old downtown station in Seongdong-dong. According to [Korail’s notice carried by the Korea Railway Industry Information Center](https://www.kric.go.kr/jsp/board/portal/sub01/railNewsDetail.jsp?p_id1=M01060101&p_id2=544597&p_id3=2023.12.28), Singyeongju Station was renamed Gyeongju Station on December 28, 2023. The exterior uses the current name, ‘경주역 / Gyeongju Station’.

![Blender review of the station exterior from the plaza](../renders/gyeongju-station-exterior.jpg)

## What the photographs and map establish

- [Korail’s public 2025 photos](https://korailstory.com/page/vol10/15.html) show the nameplate, glass grid, broad stairs and shallow tiled entrance canopy. Temporary event sculptures were not treated as permanent exterior fixtures.
- The [POSCO A&C design brochure](https://www.poscoanc.com/common/pdf/POSCO_BROCHURE_COMPLEX.pdf) and [exterior photo from the 2023 renaming](https://www.fnnews.com/news/202312270740166808) distinguish repeated roof waves and ridges, exposed lower triangular steel, silver-gray framing and teal glass. Roof surfaces, trusses, vertical and diagonal supports and window frames are separate meshes, not photo textures.
- [OpenStreetMap station outline way 175745978](https://www.openstreetmap.org/way/175745978) covers the entire approximately 347 × 83 m station, not merely the glass entrance. [Public World Imagery aerial views](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) corroborate the northeast plaza frontage and the relative positions of the central wavy roof and its two outside wing covers. OSM coordinates © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright). Source photographs and imagery are not redistributed.

Photos establish shape, not design drawings or current surveyed measurements. Geometric heights, panel spacing, number of roof repeats, side and rear materials and wing details are approximate. Floor interiors, operations areas and platform interiors are out of scope.

## Integration and verification

The station center matches the existing ‘station’ location, and the detail asset has a separate anchor node, `gyeongju-station-exterior-focus`. The old building and roof proxies are hidden only after the detail loads, so the station stays visible on failure. We compared placement in the editable Blender scene with GLB coordinates and meshes opened in Three.js.

```sh
node scripts/unpack-world-glbs.mjs out/world-editable
blender -b --python-exit-code 1 -P scripts/build-gyeongju-station-exterior.py -- \
  --repo . --source data/gyeongju-station-exterior.json \
  --terrain out/world-editable/gyeongju.glb --out out \
  --font /usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc
npx --no-install gltfpack -i out/gyeongju-station-exterior.glb -o assets/gyeongju-station-exterior.glb -c -kn -km -ke -vpf -vp 20
cp out/gyeongju-station-exterior-metrics.json data/
node --test tests/gyeongju-station-exterior.test.mts
blender -b out/gyeongju-station-exterior.blend -P scripts/render-gyeongju-station-exterior.py -- \
  --metrics data/gyeongju-station-exterior-metrics.json --terrain out/world-editable/gyeongju.glb \
  --out docs/renders/gyeongju-station-exterior.jpg
```
