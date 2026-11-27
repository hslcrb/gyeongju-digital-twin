# Songdaemal, Gampo · Where shore rocks meet the swell

## Location verified in Gampo

We compared the [water-level view](https://gyeongju.go.kr/design/tour2019/img/sub/tMonth_2025/202507-13.jpg) and [overhead view](https://gyeongju.go.kr/design/tour2019/img/sub/tMonth_2025/202507-14.jpg) from [Gyeongju’s July 2025 Gampo Port field visit](https://gyeongju.go.kr/tour/page.do?mnu_uid=4701). On the same Songdaemal headland we observed reddish-brown and gray-brown rock, dense vertical grain, low but steep plate-like surfaces, and contrasts in turquoise water at the shore. The individual photos do not establish tide, wind or depth, or the precise direction of the close-up taken from water level. We did not copy backgrounds, people, or colors from public photos into textures.

[Gyeongju’s Haeparang Trail guide](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4742) also describes Songdaemal as a Gampo headland with a lighthouse and many shore rocks. The existing north Cheoksa model contains three dry rock clusters away from the sea; it is separate from the sandy Oryu Goara, Jeonchon Pine Grove and Najeong beaches. Yangnam’s Eupcheon and Gwanseong were not used in place of Gampo. We did not change the former aquarium’s artificial walls visible in photos, access routes or the lighthouse buildings.

We retained the four public-aerial-image outlines in `data/songdaemal-lighthouse-exterior.json` and [OpenStreetMap coastline way 576409430](https://www.openstreetmap.org/way/576409430) (© [OpenStreetMap contributors / ODbL](https://www.openstreetmap.org/copyright)). Ground height and the water footprint come from the DSM and sea mesh of the actual mounted `assets/gampo.glb`, not a regional overview. The work covers part of the headland near 129.511…°E, 35.806…°N. Individual rocks were not surveyed, and no reefs were added outside the existing traces.

## Rock and water meshes

We replaced broad surfaces painted in a few colors and 19 rectangular pieces with four closed rock meshes in Blender. A 0.47 m grid subdivides the interiors without changing the traced outlines. Grain lines turn obliquely, side grooves vary in depth, and low ridges and seawater-facing sides are irregular. Rock color is stored per vertex and shared across the Blender and web versions. We replaced a draft that duplicated top resolution underneath with **only a low boundary connection on the bottom**, retaining the visible exterior detail.

The contact layer is not another sea. It is a thin mesh drawn only inside the existing Gampo sea polygon. Its color and opacity fade with position within 17 m of the three rock zones’ edges. The release asset contains just four rock meshes and one contact layer, no forest, lighthouse, roads, other water or external images. Vertex swell, wave direction, foam and date-based lighting are connected to the existing clock in `east-sea.ts`. Foam that lags or recedes appears briefly along the rocks, and high rock surfaces retain a lighter dry color. The draft contact surface at a display elevation of 0.30 m covered too many low rocks, so we lowered it to 0.18 m and limited the maximum drop to prevent flicker where the two sea surfaces nearly overlap. This is not measured tide, fluid analysis of breaking waves, a depth chart or a map of submerged rock.

The `rock()` and `wash()` functions in `scripts/intertidal-rock-kit.py` take projected outlines, terrain samples, and a sea footprint without embedding Gampo names. `src/rock-coast.ts` reuses the date-based environment without fixed site coordinates. Other coasts can use the same method where new photos and terrain evidence exist, without copying the exact same rock shapes.

The replacement runs only when the Gampo terrain, old Songdaemal asset and new rock asset (four colored rock meshes and one contact-water mesh) are all loaded. On failure, the previous rocks remain visible; even after successful replacement the lighthouse and distant coast remain unchanged. Foam is not incorrectly treated as the ground during free flight, and rock surfaces are composed with the existing ground clearance. No extra sun, camera, trees, or clock is shipped in the new layer.

## Reproduction

```bash
node scripts/unpack-world-glbs.mjs out/songdaemal-reference gampo.glb songdaemal-lighthouse-exterior.glb
BLENDER_VENDOR=/path/to/Blender-Python-compatible-Shapely blender -b -t 4 --python-exit-code 1 \
  --python scripts/build-songdaemal-rock-shore.blender.py -- \
  data/songdaemal-lighthouse-exterior.json out/songdaemal-reference/gampo.glb out/songdaemal
npx --no-install gltfpack -i out/songdaemal/songdaemal-rock-shore.raw.glb \
  -o assets/songdaemal-rock-shore.glb -cc -noq -kn -km -ke -kv
node --test tests/songdaemal-rock-shore.test.mjs
npm run build
CHROMIUM=/path/to/chromium PLAYWRIGHT_REQUIRE=/path/to/playwright-core \
  node tests/browser-songdaemal-rock.ts
```

Aggressive GLB position quantization sometimes collapsed two vertices along the edge of a thin fragment. The final asset disables position quantization and uses Meshopt compression alone to keep the rims closed. SHA-256 of the source `gampo.glb`: `b629580951fd27e6f53b6b5b71df00e354e7f5f2272655dc3fc74e1e55f75226`. SHA-256 of the unchanged old/new lighthouse GLB: `1d4f030a9c503d46b89dafbc180687b7e76a09ff3cafeb55d35276f6ffeef46f`.

## Verification renders and measurements

| Comparison | Before | After |
|---|---|---|
| Same camera · Chromium desktop | [Before](../../renders/songdaemal-rock-web-before.jpg) | [After](../../renders/songdaemal-rock-web-after.jpg) |
| Same camera · Blender Cycles | [Before](../../renders/songdaemal-rock-cycles-before.jpg) | [After](../../renders/songdaemal-rock-cycles-after.jpg) |
| Mobile 390 px viewport |  | [After](../../renders/songdaemal-rock-web-mobile.jpg) |

![Verification of the Songdaemal rocks and shared swell surface](../../renders/songdaemal-rock-web-after.jpg)

- The new file is 933,316 bytes. Blender reopened it as five meshes with no external libraries. The four closed rock meshes contain 7,862, 2,583, 5,815 and 2,275 source faces, respectively. Rays from the center of every one of 2,569 water triangles intersected the actual Gampo GLB sea surface. There are zero new texture requests for the contact surface.
- TypeScript, the Vite production bundle, and three unit/real-GLB tests passed. Because of local disk limits, the local proof served the original public files instead of copying the whole public directory with Vite; the build configuration and code bundle were otherwise the same.
- Chromium WebGL held the new layer back when Gampo terrain was absent, and kept the old rocks when the new GLB was missing. The normal model rendered without JavaScript or shader errors at 850 px and 390 px. With reduced motion the two captures were byte-identical. With motion enabled, 44,520 and 11,969 pixels respectively differed by more than 3/255 in at least one RGB channel between frames in the rock and water areas. Because this shares the existing East Sea clock, those counts are not a standalone performance test of the rock material.
- Blender Cycles verifies the material with still water, without the shared wave simulator. The first run tried unavailable OIDN post-processing and failed, so the before-and-after images were rendered again using the standard 16-sample setup.

Further verification: the vertex-color R channel now stores shoreline distance on the same scale as the parent Gampo water, allowing the contact surface to reuse shoreline-distance displacement. The G channel’s 17 m contact weight still affects only foam and opacity. This reduced the appearance of the surfaces breaking through each other in different directions, without extending the contact layer beyond the existing sea.
