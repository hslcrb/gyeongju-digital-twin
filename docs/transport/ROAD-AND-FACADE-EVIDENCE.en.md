# Roads and front-only facilities: evidence baseline

The 19 GLBs and catalogue script were checked against the Git blob IDs of commit `75938120d0971bf2f8abb30f76019b58d6e84f1e`. Running `node scripts/audit-road-catalogue.mts --require-complete` found all listed files. The [raw result](../engineering/measurements/road-catalogue-pre-mesh-20261127.json) covers the regional and local fallbacks, five detailed road tiles, highways and four toll plazas, tunnels, street furniture, and painted features. It counts overlapping layers and streamed representations, not the number of real roads or a citywide completion rate.

| Detailed tile | Upward triangles checked |
| --- | ---: |
| Central | 104,196 |
| Northwest · Northeast | 168,040 · 190,898 |
| Southwest · Southeast | 130,546 · 336,515 |

The 30% flag describes the steepest direction of a triangle's plane, not a road's longitudinal slope. Edges and some fixtures enter the catalogue and can be steep on purpose. To diagnose a ribbon stuck on a hillside, compare the running surface, edges, and terrain tie-out separately. Do not simply lift the road or apply one grading rule to bridges, tunnels, and at-grade streets.

| Area | Primary references | Interpretation |
| --- | --- | --- |
| Poseok-ro and Hwangnidan-gil | [Gyeongju tourist map](https://www.gyeongju.go.kr/design/tour2019/file/HroadMap.pdf), [side-street pedestrian and one-way work](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&parm_bod_uid=239731&step=258) | Keep the main street separate from its walking lanes and side streets. The map does not give pavement sections. |
| Gampo | [City opening photos and release](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&parm_bod_uid=310160&step=258), [historic plan and site photograph](https://www.gyeongju.go.kr/mayor_new/open_content/download/6th/6_01.pdf) | Do not copy the older narrow street as the current one. Verify width, lanes and sidewalks per part of the reported 3.97 km. |
| Alcheonbuk-ro and Bomun | [Completed four-lane segment](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&parm_bod_uid=211427&step=258), [Bomun–Songok work announcement](https://gyeongju.go.kr/mayor/page.do?mnu_uid=1393&parm_bod_uid=337380&step=258) | Separate the finished 2.4 km from the later planned alignment. |
| Dongcheon-dong | [Underpass removal and surface-road reopening](https://search.gyeongju.go.kr/mayor/page.do?mnu_uid=1393&parm_bod_uid=336230&step=258) | Separate pre-demolition references from current lane evidence. The matching GLB feature has not been established, so do not delete it speculatively. |
| Survey evidence | [NGII High-Definition Road Map](https://www.data.go.kr/data/15059912/fileData.do) | A relevant reference for lanes, edges, bridges and tunnels. We have not obtained or used every Gyeongju survey file. |

[Misil Café](../places/downtown/MISIL-CAFE-FRONTAGE.en.md) has a custom frontage on its west wing; the city mesh still supplies the other wing and rear. The [city feature photographs](https://www.gyeongju.go.kr/hwangridan/article/view.nm?article_id=598&bbsId=6) do not establish rear openings. [Seongdong Market](../places/downtown/SEONGDONG-MARKET-ENTRANCE.en.md) models the entrance and arcade edge; [city council minutes](https://gyeongju.go.kr/council/viewer/minutes.do?uid=3790) confirm covered circulation but not its full section or shop positions. [Hwangseong Elementary](../places/civic/HWANGSEONG-ELEMENTARY-EXTERIOR.en.md) and [City Hall](../places/civic/GYEONGJU-CITYHALL-EXTERIOR.en.md) already have building envelopes; lack of interiors is a separate question.

For each mesh pass, match evidence across views first, check section and overlap in Blender, verify exported GLB geometry, and render the same scene from oblique and overhead as well as front views. Link external references without reproducing them, and publish original stills for visual QA.
