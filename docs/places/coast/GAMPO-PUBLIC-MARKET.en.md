# Gampo Public Market · public seaward exterior

[Source](GAMPO-PUBLIC-MARKET.ko.md) · English · [日本語](GAMPO-PUBLIC-MARKET.ja.md)

We distinguished **Gampo Public Market** at 115 Gampo-ro, Gampo-eup, Gyeongju from the Gampo Port live fish market, breakwater and lighthouse. The model includes the communal blue arched sign, white folded roof wings and red apex, turquoise canopies and low side elevations. Only the small forecourt in front of the seaward sign was fitted to existing Gampo asphalt. Market interiors, individual shop or vendor information, business status, indoor paths and access guidance are not included.

![Blender Cycles render of the public façade](../../renders/gampo-public-market-facade.jpg)

## Evidence and approximations

- [Gyeongju Cultural Tourism: traditional markets](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4826), [Gyeongju public front photograph](https://www.gyeongju.go.kr/design/tour2019/img/sub/tradiMarket5.jpg), [Korea Tourism Organization's VisitKorea](https://korean.visitkorea.or.kr/detail/ms_detail.do?cotid=bf7b91bc-7048-4db7-8e74-3c95acb324b2) and [public photograph](https://tong.visitkorea.or.kr/cms/resource/28/2757128_image2_1.jpg). Verified the communal sign's Korean, English and Chinese characters, its arch, and the outward upturned roof wings and canopies. Anonymous opaque window assemblies and newly drawn wave motifs replace individual shop advertisements. No photographs are included as textures.
- [Gyeongju City News on the 2024 market window repairs](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1335&parm_bod_uid=284110&step=258) was used only as evidence of maintenance history. Market interior photos were not reproduced.
- Compared [the public market outline in OSM 1500640493](https://www.openstreetmap.org/way/1500640493) with the roof and front setback in [Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) at zoom level 18. An OSM site outline is not an architectural drawing. Orientation, roof divisions, color, height and paving extent are visual approximations. Official photographs and aerial imagery may have different dates; this is not a statement of current site conditions or actual access guidance. © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL.
- Approximate width of 38m, depth of 62m and height of 8.5m are model dimensions. Only a short screen and entirely opaque envelope sit behind the canopy. Sign lettering is converted from Noto Sans CJK to mesh and needs no font loading.

## Fit and reproduction

- One world unit is 1km, x east, y elevation, −z north. Anchor: [26.2817432533, .0135390103, 3.0888610849]; height uses the local DSM in the deployed Gampo `gampo.glb`. The overview DSM is higher at this location; **mount the existing Gampo detail terrain first**. No additional terrain clipping, road replacement or building removal is needed. Keep the original replacement rules of the detail terrain.
- The market's lower band is sunk into the original ground. Outdoor paving follows the local ground beside the road. Existing Gampo ground, roads and lighting used for comparison are in the local Blender render scene only; the deployed GLB contains just the added meshes.
- Reproduction: use node sample.mjs to extract the deployed Gampo terrain, run build.py in Blender, and pack with gltfpack -cc -kn -ke -vpf -vn 12. verify.py reopens Blender to check envelope, canopy and lettering meshes; verify.mjs checks Three.js Meshopt loading, joins with existing terrain and roads, and opaque screening.

![Envelope and roof, second Cycles render](../../renders/gampo-public-market-roof.jpg)

The current viewer joins the market at the same location once the deployed Gampo detail DSM is loaded. To reproduce, inspect actual ground with `node scripts/sample-gampo-public-market.ts out/gampo-market-terrain.json` and use that output as input to `scripts/build-gampo-public-market.py`. Run `node --test tests/gampo-public-market.test.mts` to recheck against the actual GLB ground rather than surveyed elevations, including noncontact with the pavement surfaces.
