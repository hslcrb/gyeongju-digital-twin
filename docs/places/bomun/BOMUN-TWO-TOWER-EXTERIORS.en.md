# Two Bomun towers revisited · Gyeongju Tower's void and Jungdo Tower's solid form

[Source](BOMUN-TWO-TOWER-EXTERIORS.ko.md) · English · [日本語](BOMUN-TWO-TOWER-EXTERIORS.ja.md)

Two **modern buildings** in Bomun take different cues from Hwangnyongsa's nine-story wooden pagoda. **Gyeongju Tower** in Expo Park cuts a pagoda-shaped opening through a teal glass box. **Jungdo Tower** at Hwangnyongwon stacks nine roofs, gilt rails and a finial on a modern tower. This does not reconstruct Hwangnyongsa's lost wooden pagoda or add interiors, operations, actual access or the full grounds of either site.

## Gyeongju Tower: Making the depth of the cutout visible

The [city tourism overview photo](https://www.gyeongju.go.kr/design/tour2019/img/sub/course/view5.jpg) distinguishes dark purple and bronze on the inner cut, teal cladding and a few warm accents near the top from an oblique view. Pale-gray panels and bands previously made the folds inside read like the outer skin. The cut mesh now has per-vertex contrast for exterior reflections, central shade and the undersides of upturned eaves. Existing cut boundaries on both sides remain, with narrow seams on the side faces only. Some upper outer windows reflect the photo's color contrast; no rooms, furniture or interior lights were added. The **82 m** in the [city's building guide](https://www.gyeongju.go.kr/tour/page.do?area_uid=40&cmd=2&code_uid=1011&listType=&mnu_uid=4715&pageNo=4&sortKwd=&srchKwd=), location and terrain seam are unchanged. Colors are approximate, not specified finishes or paints.

Matched cameras: [day before](../../renders/bomun-gyeongju-tower-city-base-day.jpg) · [day revised](../../renders/bomun-gyeongju-tower-city-revised-day.jpg) · [night before](../../renders/bomun-gyeongju-tower-city-base-night.jpg) · [night revised](../../renders/bomun-gyeongju-tower-city-revised-night.jpg).

![Teal exterior and dark bronze opening, revised daytime render](../../renders/bomun-gyeongju-tower-city-revised-day.jpg)

## Hwangnyongwon's Jungdo Tower: Projecting roofs and gold bands

The [city's Jungdo photo gallery](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=1650&pageNo=1&pageOrder=0&pagePrvNxt=1&parm_bod_uid=317405&searchEdep=&searchWrd=&srchBgpUid=-1&srchColumn=&srchEDate=&srchSDate=&srchVoteType=&step=258), [Hwangnyongwon Stay](https://www.staykorea24.com/) and [Korea Tourism Organization](https://korean.visitkorea.or.kr/detail/ms_detail.do?cotid=8f73bbe8-db0f-4dfc-8abd-1a5ea0bb0c5b) confirm the modern tower's name and exterior. To match the city's contrast of gold bands and dark blue-gray tiles, we colored the background of each light band separately from the front rails and lines. The former clay-like gold is warmer yellow; roofs remain subdued blue-gray but darker. All nine roof sizes, curved eaves, granite podium and finial geometry remain. Cherry blossoms visible in the photo are not part of this cladding patch.

Matched cameras: [day before](../../renders/bomun-gyeongju-jungdo-tower-exterior-base-day.jpg) · [day revised](../../renders/bomun-gyeongju-jungdo-tower-exterior-revised-day.jpg) · [night before](../../renders/bomun-gyeongju-jungdo-tower-exterior-base-night.jpg) · [night revised](../../renders/bomun-gyeongju-jungdo-tower-exterior-revised-night.jpg).

![Jungdo Tower's projecting eaves and gold bands, revised daytime render](../../renders/bomun-gyeongju-jungdo-tower-exterior-revised-day.jpg)

## Position and presentation

![Blender comparison of the towers about 541 m apart by center](../../renders/bomun-two-towers-project-spacing.jpg)

This actual Cycles render puts both editable originals in one Blender scene at their project centers and elevations. Neither tower was moved artificially into foreground or background. Horizontal center spacing is roughly 541 m. Terrain and foreground were omitted for comparison; the sky and camera are virtual. This is not a real lakeside view, drone shot or production viewer capture.

## Blender and web checks

| Metric | Gyeongju Tower | Jungdo Tower |
| --- | --- | --- |
| Meshopt GLB | 930,784 → 967,336 bytes | 3,032,352 → 3,032,356 bytes |
| GLB model triangles | 53,684 → 55,060 | 265,842 unchanged |
| Meshes in isolated WebGL test | 44 → 49 | 24 unchanged |
| Deployment placement | Existing x, height, z and DSM cut retained | Existing x, height, z and ground contact retained |

- Prototype seams used rectangular beams. Material contrast already shows dark grooves, so hidden faces were unnecessary. Side-only shallow bands lowered the prototype's 61,464 triangles to 55,064 in Blender and 55,060 on the web. No fronts or backs were added.
- Reopening the Gyeongju Tower source checked 30 center through-rays, 36 rays at or under nine eaves and 272 terrain-edge checks. Three.js confirmed the actual web asset remains open in both directions at all nine eaves, the top is 82.000006 m, and 80 boundary pairs differ by at most 0.25 mm from the existing DSM. That is the seam between two project assets, not a survey error.
- Jungdo Tower retains the supplied OSM base, ground fit, nine eaves, finial top and Meshopt batching. Both existing tests passed. No heights or story structures changed with recoloring.
- Fixed cameras and time-of-day lights in Chromium WebGL produced eight renders from old and new GLBs. Studio background and lighting are comparison aids, not real photos or actual nighttime operations. [Asset hashes, frames and draw logs](../../../data/bomun-two-tower-render-report.json). Reference photos are not embedded.

### Regenerate

```sh
blender -b --python-exit-code 1 --python scripts/build-gyeongju-tower.py -- data/gyeongju-tower-reference-dsm.json build-tower --no-render
gltfpack -i build-tower/gyeongju-tower-city-raw.glb -o assets/gyeongju-tower-city.glb -cc -kn -ke -noq
blender -b --python-exit-code 1 --python scripts/build-jungdo-tower.py -- build-jungdo
gltfpack -i build-jungdo/gyeongju-jungdo-tower-exterior.glb -o assets/gyeongju-jungdo-tower-exterior.glb -cc -vp 16 -vn 10 -km
node tests/gyeongju-tower.test.mts
node --test tests/gyeongju-jungdo-tower-exterior.test.mts tests/bomun-two-tower-appearance.test.mts
blender -b --python-exit-code 1 --python scripts/render-bomun-two-towers.py -- build-tower/gyeongju-tower-city.blend build-jungdo/gyeongju-jungdo-tower-exterior.blend docs/renders/bomun-two-towers-project-spacing.jpg
```
