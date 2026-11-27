# Hwangnyongsa Temple Site, Gyeongju: traces visible in the grass

[Source](HWANGNYONG-RUINS-EXTERIOR.ko.md) · English · [日本語](HWANGNYONG-RUINS-EXTERIOR.ja.md)

Separate from the modern Hwangnyongsa History and Culture Center, the model adds the wooden pagoda and central golden hall foundations visible in Guhwang-dong to its southeast. The almost square pagoda foundation lies south on the central axis; the east–west hall foundation lies to its north. The low mounds and edges of worn grass and earth form a continuous terrain mesh. Visible gray-brown foundation stones and some edge stones are separate meshes. Only three nearby grass areas were modeled. The lost nine-story wooden pagoda and hall were not rebuilt. Buried or excavated structures, construction zones, and access routes are not shown.

- [National Research Institute of Cultural Heritage database](https://portal.nrich.go.kr/kor/archeologyUsrView.do?idx=11302&menuIdx=792): confirms the north–south sequence, square pagoda foundation, and east–west hall foundation.
- [Korea Heritage Portal](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1333700060000&pageNo=1_1_2_0), [heritage commentary](https://my.heritage.go.kr/public/commentary/culSelectDetail.do?ccbaAsno=0000060000000&ccbaCpno=1333700060000&ccbaCtcd=37&ccbaKdcd=13), and [Korea Tourism Organization site photos](https://english.visitkorea.or.kr/svc/whereToGo/locIntrdn/rgnContentsView.do?menuSn=351&vcontsId=92378) informed the visible low earth mounds, exposed stones, and grass.
- We traced the visual outlines by hand in [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) at z18, approximately 0.48 m/px. Comparing the [OSM archaeological site](https://www.openstreetmap.org/way/477218487) with the [culture center building](https://www.openstreetmap.org/way/1421035189) confirmed the different locations. The OSM site boundary was not used as a plan for the foundations. © OpenStreetMap contributors. The distributed assets do not include the original aerial imagery or photographs.
- Dimensions, height, stone counts and arrangement, and surface colors are approximate. The model is not a precise survey, reconstruction of the hall or pagoda, statutory heritage boundary, or access guide.

## Coordinates, editing and tests

Place key: `hwangnyong-ruins`. Focus node: `hwangnyong-ruins-focus`. WGS84 center: latitude 35.83732011, longitude 129.23310578. Project offsets: 1992.83 m east, 591.57 m north. Visual ground elevation: about 113.02 m. App Places uses `visualBaseM/2` to account for its 2× elevation scale. Project render elevation is not a surveyed value. The existing culture center and default DSM are unchanged.

Editable source: `out/native/hwangnyong-ruins-exterior.blend`. Optimized viewer mesh: `assets/hwangnyong-ruins-exterior.glb`. The surrounding ground in the renders is verification scenery resampled from the existing DSM, not duplicated in the GLB. `node --test tests/hwangnyong-ruins-exterior.test.mts` checks Meshopt loading, names and position, and contact at the center and edges of the deployed regional DSM.

| Layout of both remains | Exposed stones at the pagoda foundation |
|---|---|
| ![Working render of the southern pagoda and northern hall foundations](../../renders/hwangnyong-ruins-layout.jpg) | ![Working render of the pagoda mound and exposed stones](../../renders/hwangnyong-ruins-pagoda-stones.jpg) |
