# Hwangridan-gil Living Culture Center: front façade after the September 2026 renovation

[Source](HWANGRIDAN-CENTER.ko.md) · English · [日本語](HWANGRIDAN-CENTER.ja.md)

A traditional lodging façade like Hwangnamgwan would not match this public cultural facility. Beneath curved tile and white rafters are a thick gray cantilever, modern glass rails, round columns and black facing brick. It is on a different lot from Hwangnamgwan, at 1058-26 Poseok-ro.

| Source | What it confirmed |
|---|---|
| [City renovation notice, 2026-09-14](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1335&pageNo=1&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=332377&parm_mnu_uid=0&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&srchVoteType=-1&step=258) · [Gyeongbuk Newspaper with a city-supplied photograph](https://www.kbsm.net/news/view.php?idx=533999) | Bright rafters, overhead banner, wooden louvers under the main sign, and front automatic doors from the latest renovation coverage and a frontal photograph. |
| [Korea Tourism Organization accessible tourism, photos 1–4](https://access.visitkorea.or.kr/ms/detail.do?cotId=f8e4ee7a-a2b3-44a9-bc5f-d3bb5583e68e) | Oblique views show a projecting balcony over the left entrance, black brick on the right, rails, a ramp with handrails alongside stairs, automatic glazed doors and yellow tactile paving. Photo dates are not established. |
| [City facility guide](https://www.gyeongju.go.kr/hwangridan/index.nm?contentId=517) · [OSM building outline](https://www.openstreetmap.org/way/1481128675) | Address and two above-ground stories. The public map outline supplies the center and plan angle. © OpenStreetMap contributors, ODbL. |

## Scope and interpretation

- The projecting left frontage and recessed right side, vertical slab levels, individual louvers and tile channels, round columns and glass railing joints are meshes. Lower glazing is a reflective exterior material, not a scan of the interior. The second-floor rail is transparent so white railing ornaments and the wall behind it remain visible.
- The photographed access ramp uses real sloped geometry, level breaks and metal rails, not a block or symbol. No slope, width or doorway measurements were available; do not use this as an accessibility-code or visitor access guide. The automatic door is exterior geometry only, without animation or interior exploration.
- The upper banner follows photo proportions, placement and color balance but has generic lettering rather than copied illustrations or logos. The slow-mail box mentioned in reports was omitted because its precise placement and appearance were not corroborated. The unseen rear is a neutral closed wall. The frontage position is estimated from the OSM outline and approach direction. No original photos or map tiles are embedded as textures.
- The close-up GLB is sent only when this place is selected. Before that the viewer starts with one citywide asset. A separate close view does not imply the surrounding stores or full roads were reconstructed.

## Reproduction

```sh
blender -b -t 8 --factory-startup --python-exit-code 1 --python scripts/hwangridan-center.py -- out-center --render
npx --no-install gltfpack -i out-center/hwangridan-center-raw.glb -o assets/hwangridan-center.glb -cc -vpf -vn 12 -kn -km
npm test
npm run build
node tests/browser-smoke.ts
```

Blender uses meters. The web coordinates align to the center and rotation of the city’s OSM outline and reuse existing elevation samples. Noto Sans CJK Bold is used only for extruded letter meshes; the font file is not redistributed.

![Blender render of the center front, stairs and ramp](../../renders/hwangridan-center-exterior.jpg)
![Close Blender view of the ramp, automatic doors and glass balcony](../../renders/hwangridan-center-ramp.jpg)
