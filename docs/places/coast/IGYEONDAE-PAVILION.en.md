# Igyeondae, Gyeongju: restored Igyeonjeong exterior and public vista

[Source](IGYEONDAE-PAVILION.ko.md) · English · [日本語](IGYEONDAE-PAVILION.ja.md)

We modeled the **exterior of the pavilion restored in the 1970s** at 661 Daebon-ri, Gampo-eup, not a claim to have recovered the original Silla building. It includes the gray tiled hip-and-gable roof, outwardly curved corner rafters, base, red posts and rails, and public signboard. A fixed viewpoint looks toward Daewangam, the Tomb of King Munmu, between the open columns in front of the pavilion. The separate tomb, Gameunsa Temple Site, sea, and transportation facilities were unchanged.

![Public pavilion exterior, Blender Cycles](../../renders/igyeondae-pavilion-exterior.jpg)

## Evidence and approximations

- [National Heritage Portal listing for Igyeondae](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1333701590000&pageNo=1_1_1_1), [Digital Heritage front and 1978–79 work history](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1333701590000&ctptUid=13898859674979300780), and [Gyeongju tourism exterior/aerial photos](https://www.gyeongju.go.kr/tour/page.do?chaNo=3275&cmd=2&mnu_uid=2517). The roof, open wood pillars, and exterior base were checked in Korea Tourism Organization [front](https://tong.visitkorea.or.kr/cms/resource/73/2493173_image2_1.jpg) and [side](https://tong.visitkorea.or.kr/cms/resource/76/2493176_image2_1.jpg) photos. The visible sign reads 利見亭 from right to left and was traced as letter outlines. Reference images are not textures or distributed assets.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. The [building polygon 1509828599](https://www.openstreetmap.org/way/1509828599) and [viewpoint 1503595844](https://www.openstreetmap.org/node/1503595844) are distinct. We checked the extant hip-and-gable roof’s position at level 18 in [Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer). The OSM outline of 13.76×9.39 m is the approximate model extent, not a survey drawing. Eave layers, stone material, and painted motifs are simplified from photos.
- Only the deck and rails visible from outside the open pavilion are included. No new walking path, terrain access point, transportation facility, or safety guidance is provided. No additional nearby heritage site was modeled. Daewangam is an existing app asset; its apparent distance and angle are scene values. For Cycles comparison only, OSM coastline 22493499 masks water covered by sections of the overview DSM. This is confined to the source render background and not exported to the app. Shoreline, waves, foam, and depth are unchanged, with existing sea used only as a static comparison backdrop.

## Fit and verification

- One world unit is 1 km, x=east, y=up, −z=north. Anchor [24.6091693584, .0243985733, 9.7529137587]. Long axis is about 24.06°, roughly 0.83° from the 24.89° estimate from the OSM outline. The base follows the actual deployed `gyeongju.glb` Copernicus DSM, with exposure varied along the slope. The exterior was fitted to imagery, not surveyed elevation.
- 92 samples show the base embedded by about 0.178–0.219 m. No terrain masking/cutting was applied around the base. Also checked: nine clear rays between columns, high center and lower eaves at 12 roof locations, line of sight toward existing Daewangam, and no positional overlap with Gameunsa or Daewangam.
- The world-space editable igyeondae-pavilion-exterior-city.blend and optimized igyeondae-pavilion-exterior-city.glb contain only the pavilion. Actual render terrain and sea comparison, lighting, and views are in the local edit source, not the deployed asset. Placement is in igyeondae-pavilion-placement.json.
- To reproduce: run derive.py with public OSM data, extract the deployed ground mesh via sample.mjs, create the render and source with Blender build.py, and compress with gltfpack -cc -kn -ke -vpf -vn 12. Reload logs from Blender verify.py and Three.js verify.mjs are provided.

![Existing East Sea beyond the columns, Blender Cycles](../../renders/igyeondae-pavilion-vista.jpg)

[12th-release Blender source](../../../models/gyeongju-night-facilities-12.blend). The city viewer offers separate exterior and Daewangam views. Only the vista camera has a 0.22 m near clip plane to keep close columns visible while looking at the islet about 735 m away. The existing close view and other city cameras retain their ranges. Ground samples for the source are made with `node scripts/sample-igyeondae-ground.ts`.
