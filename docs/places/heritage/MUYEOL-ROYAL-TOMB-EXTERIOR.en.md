# Tomb of King Muyeol, Gyeongju: current mound and public stonework

[Source](MUYEOL-ROYAL-TOMB-EXTERIOR.ko.md) · English · [日本語](MUYEOL-ROYAL-TOMB-EXTERIOR.ja.md)

In Seoak-dong we modeled **one photo-verified burial mound**, scattered rounded rough stones, short nearby paving, and the exposed face of the stele and its pavilion farther northeast. The grass mound is central; the stones are not a continuous retaining ring. The surviving turtle pedestal and carved cap are separate, with no missing tablet, lettering, or rubbing. Hexagonal shell decoration and cap edges are simplified original geometry. Visitor routes, old buildings, interiors and burial structures, and adjacent Seoak-dong tombs were not modeled.

## Sources

- [Korea Heritage Service: Tomb of King Muyeol](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1333700200000&pageNo=1_1_2_0), [Gyeongju public photographs and notes](https://www.gyeongju.go.kr/tour/page.do?chaNo=3238&cmd=2&mnu_uid=4798), [Academy of Korean Studies photographs and literature](https://encykorea.aks.ac.kr/Article/E0032815): round mound, sparse natural stones, about 13 m tall and 112 m around. Grass contours and stone placement and size are visual approximations, not individual measurements.
- [Digital Heritage: Stele of King Taejong Muyeol](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1113700250000&ctptUid=13898859665971200026), [North Gyeongsang stele description](https://www.gb.go.kr/Main/page.do?cmd=2&id=000012&mnu_uid=15593), and [public on-site photograph](https://www.ohmynews.com/NWS_Web/View/at_pg.aspx?CNTN_CD=A0003134188): informed the current turtle-and-cap form and approximate pedestal dimensions 3.80 m × 2.49 m and height 1.03 m. Individual carvings and original inscriptions were not copied. Only the pavilion roof, red pillars and outward-visible faces are shown.
- The [OSM archaeological area 477256798](https://www.openstreetmap.org/way/477256798) checked site scope, not the mound perimeter. We compared the [Academy of Korean Studies mound coordinates](https://dh.aks.ac.kr/~heritage/wiki/index.php/%EA%B2%BD%EC%A3%BC_%EB%AC%B4%EC%97%B4%EC%99%95%EB%A6%89) and [public heritage API stele point](https://www.treasuremap.co.kr/treasures/NK-0025/n-25) with the circular mound and small roof in [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18. Roof and canopy overlap in older imagery, so axis and sizes are approximate. Thanks to OSM contributors; original imagery is not in the model or repository.

## Terrain and checks

- Place key `muyeol-royal-tomb`; focus `muyeol-royal-tomb-focus`; WGS84 mound center (35.824965, 129.187725). Project offsets −2098.2375 m east and −782.2563 m north. Visual height 103.5410 m; Places value at 2× visual elevation 51.7705 m. Stele: latitude 35.825134, longitude 129.188548 (−2024.0442 m east, −763.4644 m north). Project heights are not surveyed.
- The mound edge follows the original regional DSM and terminates slightly inside it. The level pavilion slabs connect to terrain via a deeper border plinth. Regional terrain and roads are not cut. The city flight mode indexes `Muyeol_Royal_Mound_GrassExterior` above the DSM so it does not fly through the grass. Other facilities, including the original city and Baedong Samneung, were not moved here.
- [Mound and pavilion in the Round 13 Blender source](../../../models/gyeongju-night-facilities-13.blend); optimized `assets/muyeol-royal-tomb-exterior.glb`. `node --test tests/muyeol-royal-tomb-exterior.test.mts` checks Three.js/Meshopt, position, width and height, turtle pedestal position, absence of inscription and tablet, and 10 mound and 4 pavilion contacts on the actual deployment DSM. If running from elsewhere, point `MUYEOL_PROJECT_TERRAIN` at the source GLB. The working renders do not add forest or buildings.

| Mound | Stele as seen outside |
|---|---|
| ![Mound working render](../../renders/muyeol-royal-mound.jpg) | ![Turtle pedestal and cap working render](../../renders/muyeol-stele-exterior.jpg) |

The viewer offers separate viewpoints for mound and pavilion. The mound is part of flight altitude calculations without cutting existing ground. A roughly 10.7 m square above the pavilion excludes generated canopies only while the detailed GLB is loaded, preventing overlap with its low roof. Surrounding forest is retained.
