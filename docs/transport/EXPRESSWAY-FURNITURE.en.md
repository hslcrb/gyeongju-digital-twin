# National Expressways 1, 20 and 65 through Gyeongju · Markings, shoulders and guardrails

[Source](EXPRESSWAY-FURNITURE.ko.md) · English · [日本語](EXPRESSWAY-FURNITURE.ja.md)

Only expressway mainlines and ramps within Gyeongju were worked on. Existing volumetric asphalt, physical shoulders and bridge paving remain. Markings collapsed in compression were restored as separate 3D meshes. No original expressway or East Gyeongju Tollgate binary is modified.

## Scope and sources

We compared the [Ministry of Land, Infrastructure and Transport route designations](https://www.codil.or.kr/filebank/files/202605/helpdesk/BBS_202605070859314910.pdf?atchFileId=FILE_000000000011066&fileSn=0), the project’s ODbL route snapshot and exact release originals. Route 20 is the Daegu–Pohang stretch in northern Gyeongju; no ramps occur inside the city in the reference snapshot, so none were invented. Counts are **directional OSM ways and boundary-clipped pieces**, not facility counts or legal route lengths.

| Expressway | Surface mainline | Bridge-tagged | Ramps | Tunnel: no surface overlay | Estimated guardrail total, both sides |
|---|---:|---:|---:|---:|---:|
| 1 Gyeongbu | 29 | 28 | 32 | 3 | 4.557 km |
| 20 Daegu–Pohang | 14 | 12 | 0 | 2 | 2.166 km |
| 65 Donghae | 49 | 46 | 25 | 17 | 15.790 km |
| Total | 92 | 86 | 57 | 22 | About 22.51 km |

### 1. Missing lane and edge markings
- Long-distance positional compression flattened 0.15–0.17 m marks into line segments in plan. We decoded the original surfaces of six mark groups on three routes; only 32,627 of 68,390 kept area in the deployed file.
- We recovered all six XY groups from the raw authoring GLB and **regrounded all 68,390** to the compressed road and shoulder triangle heights. The 12 mm thickness preserves rendering and precision, not actual paint depth; top, underside and outer edges are meshes. Marks with unverified height or type are not forced into place.
- After splitting into 380 m local-coordinate sections, 68,379 of 68,390 (99.984%) retained area in the compressed GLB; 11 remain nearly zero and were excluded.
- This is not a survey of line counts, dash lengths or entry signs. Original modeled positions and tags were preserved and lost geometry restored.

### 2. Guardrails and asphalt
- We checked 2,831 points on exact existing model shoulders and omitted candidates reaching into lanes. Galvanized W-section rails and posts are separate volumes mainly along bridge edges and mainlines or ramps with drops beyond their shoulders. The separately verified East Gyeongju toll road takes priority.
- No `barrier=guard_rail` ways appeared in four narrow OSM windows at Gyeongju, South and East Gyeongju, and Route 20 north. **Guardrails are inferred from model terrain and grounding conditions**, not field checks of all 235 surface ways or evidence of actual installation.
- Only existing asphalt, bridge asphalt and shoulder materials receive aggregate-scale color and roughness variation in world coordinates. Far detail is reduced to prevent sparkle. Blender uses two comparable Noise scales on the same material names. There are no photo textures.

## Review limitations

We compared the original regional terrain, exact existing expressway and new model with three matched camera positions. This uses deployed GLB positions and geometry, not the full live scene with all ordinary roads and forests. **The markings and rails alone do not fix original mainline–bridge cross-section breaks or regional terrain covering the road.** These differences remain in the Route 20 sample. To preserve East Gyeongju alignment this version does not cut original roads or regrade the entire terrain. Tunnel interiors and toll operation equipment are excluded.

| Route | Chromium before / after | Blender Cycles before / after |
|---|---|---|
| 1 | [Before](../renders/expressway-1-web-before.jpg) · [After](../renders/expressway-1-web-after.jpg) | [Before](../renders/expressway-1-blender-before.jpg) · [After](../renders/expressway-1-blender-after.jpg) |
| 20 | [Before](../renders/expressway-20-web-before.jpg) · [After](../renders/expressway-20-web-after.jpg) | [Before](../renders/expressway-20-blender-before.jpg) · [After](../renders/expressway-20-blender-after.jpg) |
| 65 | [Before](../renders/expressway-65-web-before.jpg) · [After](../renders/expressway-65-web-after.jpg) | [Before](../renders/expressway-65-blender-before.jpg) · [After](../renders/expressway-65-blender-after.jpg) |

## Integration and reproduction

Switch only if the original, terrain and added GLB SHA-256s and six models across three routes agree. Hide only the old markings; asphalt, shoulders and bridges remain. When East Gyeongju’s correction activates, apply its cut to the new Route 65 marks and rails too. Triangle combinations, condition mismatches or a missing load all revert to the original. In the assembled Blender scene, hide duplicate markings only after verifying the originals; use unit argument 1 in the material function when world units are meters.

```bash
# author.glb = 기존 Blender 원본의 고속도로 본선/램프/교량/차선 선택 내보내기
# 이 검증에서는 아래 문서에 기록한 SHA의 기존 제작 단계 원시 GLB 사용
node scripts/extract-expressway-surface-proof.mjs assets/gyeongju-expressways.glb assets/gyeongju.glb author.glb /tmp/expressways-surface.json
blender -b --python-exit-code 1 --python scripts/build-expressway-furniture.py -- /tmp/expressways-surface.json data/gyeongju-expressways.odbl.json.gz /tmp/expressways-furniture
npx gltfpack -i /tmp/expressways-furniture/gyeongju-expressway-furniture-raw.glb -o assets/gyeongju-expressway-furniture.glb -cc -vpf -vp 16 -vn 9 -kn -km -ke
node scripts/finalize-expressway-furniture-proof.mjs /tmp/expressways-furniture/gyeongju-expressway-furniture-proof.json assets/gyeongju-expressway-furniture.glb data/gyeongju-expressway-furniture-proof.json
EXPRESSWAY_FIXTURE_ASSETS=assets node --test tests/expressway-furniture.test.mjs
```

[Authoring hashes and lengths](../../data/gyeongju-expressway-furniture-proof.json) · [Comparison cameras](../../data/expressway-sample-views.json) · [Editable Blender](../../models/gyeongju-expressway-furniture.blend) · © OpenStreetMap contributors, ODbL 1.0.
