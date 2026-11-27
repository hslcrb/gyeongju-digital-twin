# Hwangnamgwan frontage on Poseok-ro · 2026-11-26

[Source](HWANGNAMGWAN.ko.md) · English · [日本語](HWANGNAMGWAN.ja.md)

Zooming into the city map outlines did not reveal materials or street elevations. This step uses photographs to verify the visible frontage of Hwangnamgwan at 1038 Poseok-ro and recreates it in a separate Blender scene. The single-story lobby at left, central gate and two-story timber front at right remain distinct volumes.

| Source | What was verified and modeled |
|---|---|
| [Gyeongju's Hwangnidan-gil guide](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4722) · [City Hwangnamgwan listing](https://gyeongju.go.kr/tour/page.do?cmd=2&con_uid=478&listType=list&mnu_uid=4133&pageNo=21) | The Poseok-ro section of Hwangnidan-gil and the visitor facility's address. |
| [On-site photographs, October 4, 2026](https://perfume700.tistory.com/6679) | Left-to-right arrangement and relative height, the lobby's dark glazing, second-story timber rail, parking forecourt and road line. Interior-facing gate photos also informed the two timber leaves, fittings, flagstones, view into the courtyard and low planting bed. |
| [Main gate photo from HotelsCombined](https://brunch.co.kr/@hotelscombined/61) | Cross-check for the dark-green-bordered 皇南館 board, exposed rafters with bright ends, timber framing and lamp positions. The lettering was typeset afresh. |
| [OSM road way 638246395](https://www.openstreetmap.org/way/638246395), [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) | Aligns the approach axis with existing regional coordinates. The mapped line end is not a surveyed threshold. |

## Implementation and revisions

- The mapped polygon was not simply extruded. Continuous tile channels lie on roof faces with gently curved sides and lifted corners; tile ends, ridges and rafters are separate. Glazing on the one-story lobby uses a different material from the two-story building's paper screens. No stairwell or business interior was modeled.
- The gate has an open passage. Its timber leaves stand open against the walls; iron studs, frames, sign and lamps are separate geometry. Initial renders showed overlapping lobby and gate roofs and undersized lettering. Reducing the overhang at their junction and repositioning the panels and lettering fixed this. Beyond the gate, only the visible paving, low planting bed and far exterior were approximated.
- Neighboring businesses, interiors, vehicles and the whole street are outside scope. Dimensions, column spacing, lettering, colors and courtyard perspective are photo-based estimates. Original photos were not used as textures or copied into the repository. This is a 3D reconstruction based on parts of the exterior, not a survey or scan.
- Blender uses meter coordinates. The web GLB is rotated and placed around east −126.0 m and north +200.7 m in the existing reference system, using twice the interpolated terrain elevation. Selecting the near view opens the frontage; the wide view's initial entry stays unchanged. Only the close selection is magnified separately so incompatible regional outlines do not cover the modeled frontage.

## Rebuild

Blender and Noto Serif CJK Bold are required. The font file is not included; only converted glyph meshes are saved in Blender. CPU Cycles rendered without the built-in denoiser.

```sh
blender -b -t 10 --factory-startup --python-exit-code 1 --python scripts/hwangnamgwan.py -- out-hwangnam --render
npx --no-install gltfpack -i out-hwangnam/hwangnamgwan-raw.glb -o assets/hwangnamgwan.glb -cc -vpf -vn 12 -kn -km
npm test
npm run build
node tests/browser-smoke.ts
```

![Blender render of the Poseok-ro frontage: low lobby, central gate and two-story pavilion](../../renders/hwangnamgwan-street.jpg)

![Blender render of the gate sign, eaves, iron-fitted doors and inner flagstone passage](../../renders/hwangnamgwan-gate.jpg)

## Verification results

- Final web asset: 1,193,680 bytes, 67 meshes and 115,032 triangles. Instead of preloading alongside the regional model, it is requested on first selecting the place.
- All 18 Node tests passed. The actual Three.js GLB decoder verified its bounds; raycasts at 1.65 m above grade checked the open passage from 5 m in front of the gate and found doors or walls to the sides.
- TypeScript and Vite production builds passed. Chromium at 1280×850 and 390×844 verified region → photo-based frontage → global return, with no duplicate request. The regional GLB was the existing regenerated test asset. Production domains and Access settings were not modified. Vite's existing 500kB bundle warning remains.
