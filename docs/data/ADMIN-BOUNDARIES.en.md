# Gyeongju’s eup, myeon, and administrative dong boundaries | Data notes

[Source](ADMIN-BOUNDARIES.ko.md) · English · [日本語](ADMIN-BOUNDARIES.ja.md)

[Gyeongju’s official profile](https://gyeongju.go.kr/open_content/ko/page.do?mnu_uid=286) lists 4 eup, 8 myeon, and 10 dong. According to the [Ministry of the Interior and Safety notice on administrative dong changes](https://www.mois.go.kr/frt/bbs/type001/commonSelectBoardArticle.do?bbsId=BBSMSTR_000000000052&nttId=120222) and the [city announcement](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1336&pageNo=261&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=301637&parm_mnu_uid=0&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchSDate=1960-01-01&srchVoteType=-1&step=258), Jungbu-dong was abolished on September 1, 2025 and incorporated into Hwango-dong. This current layer does not use the older 23-unit boundary set. Legal and administrative dong differ; this layer shows administrative dong.

- Source: National Data Agency [Statistical Geographic Information Service (SGIS)](https://sgis.mods.go.kr/view/pss/openDataIntrcn), Korea Open Government License Type 1.
- Processed distribution: [vuski/admdongkor 2026-07-01 edition](https://github.com/vuski/admdongkor/blob/7360288277dfd12d74e54b959c59bdd66f852e3a/ver20260701/HangJeongDong_ver20260701.geojson), [CC BY 4.0 license](https://github.com/vuski/admdongkor#license), SHA-256 `c01ef44a0eb00978662ba7a6240ccb1da287fb52abd85104a1758969d391132f`.
- Processing: filtered by `sgg=47130`, retaining coordinates without simplification. We derived the city outline and nonduplicated internal lines and added interior points for map labels. The city outline is a union of administrative units, not an independently surveyed legal boundary.

## Verification and differences between datasets

- The 22 eup, myeon, and dong have 23 polygon parts: Seondo-dong retains a small detached part of roughly 170 m². Tools checked unit validity, shared boundary topology, non-overlap, and total area versus the union. Seondo-dong’s small part cannot be termed an exclave of the whole city.
- In this SGIS-derived dataset the outline is one hole-free Polygon with a projected area of about 1323.47 km². This is a display approximation, not an official area, and may differ in concept and spatial resolution from official statistics.
- The existing 2023 NGII-derived city/county/district terrain snapshot includes one very small separate polygon offshore in the southeast. The latest merged administrative-dong data does not have it. We keep these lineages separate rather than replacing the older terrain snapshot outline. We neither connect inferred maritime jurisdiction lines nor give the small part an unverified name.
- Example map attribution: **National Data Agency Statistical Geographic Information Service (SGIS) · processed by vuski/admdongkor**. Changes in Gyeongju Digital Twin are filtering to Gyeongju, merging the city outline, and generating shared boundaries and labels.

## Viewer and Blender

**Show Administrative Boundaries** in the left panel is off by default. When enabled, the white dashed line is the city outline and the light-blue solid lines divide the 22 eup, myeon, and administrative dong. It shows both the latest SGIS mainland outline and the small coastal part found only in the legacy NGII data, distinguishing the two. At low viewpoints the lines follow terrain elevation; no maritime jurisdiction lines are drawn. The display applies 8 m simplification and height interpolation at 120 m intervals for readability. Compressed GeoJSON preserves the Gyeongju extract at source accuracy. Append `?boundary=1` to open it directly.

The [Blender boundary meshes](../../models/gyeongju-admin-boundary-guides.blend) separately provide geometry for editing and color sampling. The web toggle uses the same coordinates, but its lines are cartographic symbols sized to remain thin at different zoom levels. They are not road-surface meshes or legal-dong or parcel boundaries.

![Chromium with boundaries enabled: white dashed city outline and light-blue eup, myeon, and dong boundaries](../renders/gyeongju-administrative-boundaries.jpg)
