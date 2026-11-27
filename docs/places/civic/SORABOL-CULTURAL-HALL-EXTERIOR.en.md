# Sorabol Cultural Hall, Gyeongju: frontage from Geumseong-ro

[Source](SORABOL-CULTURAL-HALL-EXTERIOR.ko.md) · English · [日本語](SORABOL-CULTURAL-HALL-EXTERIOR.ja.md)

The subject is **Sorabol Cultural Hall at 236 Geumseong-ro, Sajeong-dong**. Old Dongbu-dong guides show a former Gyeongju Cultural Center and local history museum, different from the Cultural Center premises used since 2022. Official sources give the current center as 29 Cheomseong-ro, Sajeong-dong, but photographs are hard to distinguish from the new offices and other buildings, so focus shifted to this separate civic cultural facility confirmed by the city guide. Sorabol Hall is not the Gyeongju Arts Center or Office of Education.

## Evidence

- The [city Lifelong Learning and Family Center facility guide](https://www.gyeongju.go.kr/gjlll/sorabol/html.do?menu_idx=1), [city photo news of 2025-11-20](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1331&pageNo=42&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=308819&parm_mnu_uid=0&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchSDate=1960-01-01&step=258), [news using a city-supplied photo](https://v.daum.net/v/20251120163324190), and [public frontal photo](https://www.jungto.org/pomnyun/view/85719) show the 1977 main building, the raised corners of its long shallow dark roof, elongated pale eaves, reddish upper panels, rows of sloping glass and the nameplate. Photos informed the nighttime impression, not installation positions, operation or event projections.
- The [city's relocation record](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1336&parm_bod_uid=276660&step=258) and [official Cultural Center address](https://www.gjucc.or.kr/web/user.php?xque=terms) distinguish the Dongbu-dong and Sajeong-dong locations.
- The [OSM main building 1167498411](https://www.openstreetmap.org/way/1167498411), [site point 368874490](https://www.openstreetmap.org/node/368874490), and [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 were used to compare the long axis, paving and annex. © OpenStreetMap contributors. Only visible main-building surfaces are included. Roof-inclusive height, materials and brick joints, eave and wall heights and proportions are photo-based working estimates. No GLB photo textures or original photographs were distributed.

## What was built and tested

Front structural pillars, bricks and joints, opaque glass and outer frames, inclined glass awning, short entrance canopy, and Hangul sign are meshes. No working doors, interiors, low neighboring annex, personal routes, old vehicle surfaces or parking were modeled. Short foreground slabs were placed on the actual city DSM; slabs overlapping road and grass were removed. The main building was not classified as tree cover in a small forest-grid sample, so existing woods are unchanged.

- WGS84 center 35.838806175 N, 129.20777595 E; world east −290.6476 m and north 756.8121 m; visual height 77.4160 m. The 2× Places scaling stores 38.7080 m. This is not field elevation.
- Place key `sorabol-cultural-hall`; literal focus `sorabol-cultural-hall-focus`; file `assets/sorabol-cultural-hall-exterior.glb`; [Round 14 editable source](../../../models/gyeongju-night-facilities-14.blend). The builder can subset the name glyphs in Noto Sans CJK and exports only converted meshes, not the font file.
- **Overlapping existing city proxy:** only 6 roof and 16 wall faces matching original OSM building 1167498411 are candidates. Nearby buildings are not removed by rectangle. `data/sorabol-proxy-source.json` records outline vertices, height and local ownership candidates; `deriveSorabolCurrentProxy` derives a new SHA, reference and indices at every build from actual `city-detail.glb`. It checks overlap with three other known owners. If the file changes or exact identification fails, the overlay stays off and existing city remains. `scripts/derive-sorabol-proxy-candidates.py` re-extracts nearby outlines from the original.
- Four Node checks cover Meshopt, paving contact, other-owner comparison, deriving from modified binary, and fail-closed behavior for wrong owner, duplication, damage or missing inputs. A separate actual Chromium WebGL HTML loaded matching city and overlay assets at 1280×768 and 390×844 using a runtime-validated mask rather than fixed indices. This independent verification is not production deployment. Set `SORABOL_PROJECT_CITY` to the desired city GLB.
- The Cycles views show fit against the city DSM, not a full downtown reconstruction. Yellow nighttime light evokes the source appearance, without reproducing actual facility settings or projections.

| Daytime front | Elevated side view with eaves and lighting |
|---|---|
| ![Sorabol hall front working render](../../renders/sorabol-cultural-hall-front.jpg) | ![Sorabol hall evening working render](../../renders/sorabol-cultural-hall-dusk.jpg) |

The initial main viewer zoomed into an empty placement node and showed only surrounding roads. We reversed the displayed 2× height conversion and fixed a camera facing the public forecourt observed in photographs. The main building then fit entirely in frame.

![Actual default Geumseong-ro exterior WebGL viewer, 1280 px](../../renders/sorabol-cultural-hall-browser.jpg)
