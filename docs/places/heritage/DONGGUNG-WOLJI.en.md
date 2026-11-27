# Donggung Palace and Wolji Pond: exterior and 3D waterfront layer

[Source](DONGGUNG-WOLJI.ko.md) · English · [日本語](DONGGUNG-WOLJI.ja.md)

We visualized the three present-day reconstructed pavilions documented in the [National Heritage Portal](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaAsno=00180000&ccbaCtcd=37&ccbaKdcd=13&pageNo=1_1_1_0), [Gyeongju tourism site photos](https://search.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=165&mnu_uid=4715), and [municipal restoration records](https://gyeongju.go.kr/news/page.do?mnu_uid=1334&pageNo=306&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=126230&srchBgpUid=-1&step=258). Black tiles, red posts, green and yellow painted wood, and waterfront stonework were modeled by hand from photos, not textured with the photos themselves.

© OpenStreetMap contributors / [ODbL 1.0](https://www.openstreetmap.org/copyright). We used [Wolji water relation 10997588](https://www.openstreetmap.org/relation/10997588), its outer ring 76732842, and two closed island rings 791968769 and 915306216. The three pavilions follow center, rotation, and width of ways 477417217, 477417218, and 477417219. Six mapped visitor approaches were separated. Polygon water area is 12,990.35 m², not official surveyed area. Island counts from historical restoration records were not imposed on current web water.

## What was built

- A three-dimensional water mesh with actual holes for the islands plus island terrain, not a rectangular water sheet. Water height is visually fitted to the region, not measured bathymetry or dredging data.
- Separate meshes for the three-tier revetment, stone bases, round posts, rails, brackets and painted exterior, upswept tiled roofs, and tile channels. Pavilion names North/Middle/South are relative map positions. No claim to reproduce precise dimensions, bracket decoration, or interiors without architectural drawings.
- Only the existing conceptual overview pavilions are removed. Other water and Woljeonggyo Bridge remain. Terrain replacement is limited to `[1.225, -0.455, 1.556, -0.162]` web-world units, with edges fitted to parent DSM heights.
- Editable Blender reuses CC0 branch and needle meshes from [Tevy Scots Pine](https://tevy.dev/models/scots-pine). They do not represent actual individual tree positions or species today. No duplicate trees were added to the web GLB.

## Reproduction and checks

```bash
curl -fL 'https://api.openstreetmap.org/api/0.6/map?bbox=129.224,35.831,129.230,35.838' -o raw/wolji.osm
python scripts/prepare-wolji.py raw/wolji.osm data/gyeongju-scene.json.gz data/donggung-wolji-layout.odbl.json
node scripts/prepare-forest-blender-stock.mts raw/blender-stock
blender -b --python-exit-code 1 -P scripts/build-donggung-wolji.py -- data/donggung-wolji-layout.odbl.json data/gyeongju-scene.json.gz out/wolji --pine-stock raw/blender-stock/pine.gltf --render
npx --no-install gltfpack -i out/wolji/donggung-wolji-raw.glb -o assets/donggung-wolji.glb -cc -vpf -vn 12 -kn -km -ke
node --test tests/donggung-wolji.test.mts
```

Shapely 2.1 is also required in Blender’s embedded Python. Online articles and maps may change; use the saved reduced map to reproduce original shape. We opened the actual GLB to verify land/water boundaries, water holes for both islands, and separate meshes on each of the three pavilions. Blender Cycles review used across-pond and aerial views.

![Three pavilions from across Wolji in Cycles](../../renders/donggung-wolji-across-pond.jpg)

![Cycles aerial view of Wolji water and islands](../../renders/donggung-wolji-overview.jpg)

## Fixing radial striping on close-up tile roofs

The report’s high gray-green roof, square ridge end, side water, and red wood matched the Wolji pavilion meshes. The reporting camera location is unknown, but a close view of the middle pavilion reproduced the same radial spread. The roof ends tapered tile widths, converging every row onto one ridge point. FXAA, TAA, or increased resolution cannot change this geometry.

- Shared corner coordinates now connect all four roof faces of each pavilion. End tiles descend in parallel and clip at each corner.
- A gently rising rounded ridge with closed ends and hip tiles replaces the convergence at a blocky ridge end; both are Blender meshes.
- Eave extent, pavilion placement, wood, terrain, paths, and water are unchanged. GLB grew about 2.7%, from 782,944 to 804,240 bytes. Separate segmenting preserves tile shape while reducing excessive roof-substrate subdivision.
- Roof origins moved per pavilion to avoid compressing tile positions as large numbers with a regional offset. Web placement and Meshopt settings stay unchanged.
- 144 vertical rays on both sides of all three pavilion corners confirmed no missing roof or two overlapping faces beside the joints. Post-compression tests checked consistent width direction in end-face triangles; the old GLB failed that same check. This is not a survey or a tile-by-tile reproduction.

Middle pavilion, same Cycles camera:

![Before: the tile courses converge at the ridge end](../../renders/wolji-middle-roof-before.jpg)

![After: parallel end tiles, orderly corners, and rounded ridge](../../renders/wolji-middle-roof-after.jpg)

Reproduce the close view with `blender -b out/wolji/donggung-wolji.blend --python-exit-code 1 -P scripts/render-wolji-roof-close.py -- data/donggung-wolji-layout.odbl.json docs/renders/wolji-middle-roof-after.jpg`.

Actual Chromium WebGL reopened the Meshopt GLB on the same camera, fixing lights and nearby layers at 4× default MSAA and 1,062×452. This view went from 30 to 31 draw calls and from 71,037 to 71,647 triangles. These are scene-specific checks, not device FPS improvements. Some distant tile moiré remains, but the large black fan is gone. Default MSAA and optional `?aa=edge` remain.

![Web GLB before](../../renders/wolji-web-roof-before.jpg)
![Web GLB after](../../renders/wolji-web-roof-after.jpg)

Put the prior GLB at `before/production.glb` and run `CHROMIUM=/path/to/chromium node tests/measure-wolji-roof-web.ts`. An alternative test server can be set with `WOLJI_BASELINE_URL`.
