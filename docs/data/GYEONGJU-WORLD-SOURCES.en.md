# Gyeongju World: comparing site exteriors, plan geometry and the official list

[Source](GYEONGJU-WORLD-SOURCES.ko.md) · English · [日本語](GYEONGJU-WORLD-SOURCES.ja.md)

## What each source tells us

| Source | Evidence used in the model | What it cannot establish |
| --- | --- | --- |
| [Korean Gyeongju World guide map, GJW 2611](https://www.gjw.co.kr/images/contents/guidemap.pdf) | Numbered attractions, areas, food, shopping and parking facilities, and representative ride photos in the November 2026 edition. Establishes that main entrance, ticketing, guest services and the plaza are distinct. | Illustrated coordinates, built dimensions, current decorations, interiors or exact meter-scale positions of individual facilities. |
| [Official Draken attraction](https://www.gjw.co.kr/Contents/eng_contents.php?cmsNo=ENGN100%2Fview%2F14), [official location illustration](https://www.gjw.co.kr/Libs/imageCombine.php?images=100&key=14&mode=view&w=1), [official page video 1](https://www.youtube.com/watch?v=gveozTFutew), [2](https://www.youtube.com/watch?v=qKy9opVCC-c) | Reference for Draken Valley, two drops and the orange-gold track outline. | Built alignment and elevations, rolling stock compatibility, operating system or capabilities. |
| [2018 entrance and Draken overview](https://commons.wikimedia.org/wiki/File:Entrance_of_Gyeongju_World_and_Draken.jpg), [entrance from the opposite direction](https://commons.wikimedia.org/wiki/File:Gyeongju_World_entrance.jpg), [2024 visitor photo of main gate](https://blog.naver.com/endrnal89/223686058583) | Actual exteriors shared by photographers. Compared ticketing roof and canopies, round emblems, “GYEONGJU WORLD AMUSEMENTS” sign and entry alignment. | All gate faces and precise dimensions. The “SINCE 1985” plaza sculpture on the 2026 map is separate from the ticketing architecture. Seasonal decorations are not treated as permanent structures. |
| [Elevated Draken photo](https://commons.wikimedia.org/wiki/File:Draken_(Gyeongju_World).jpg), [exterior from another direction](https://commons.wikimedia.org/wiki/File:Draken_at_Gyeongju_World.jpg), [visitor photo of entrance](https://an-sz.tistory.com/225), [Gyeongju World group visit manual](https://www.gjw.co.kr/Board/boardFile.php?key=5101&mode=download) | Track form and visible support colors; exterior details such as brick walls and bars at the Draken entrance. | Rear of station, operation of internal paths or structural specifications. |
| [Geofabrik South Korea extract](https://download.geofabrik.de/asia/south-korea.html), [OpenStreetMap copyright / ODbL](https://www.openstreetmap.org/copyright) | Replication sequence 4503 on 2026-11-24; public map outlines for the boundary, paths, buildings and rides and the Draken plan. Converted to project coordinates offline; browser does not call OSM. | Facilities absent from the map, untagged building or support heights, current operation or actual ride availability. |

External photos are only used to compare exteriors. Original photos or video are not copied into or redistributed by this repository. Seasonal decorations in photos are not assumed to be permanent structures.

The horizontal axis looks symmetrical, but the front-photo silhouette is not. On the left is an ivory rectangular tower with round blue emblems on two sides; on the right is a round tower with dark tall windows, a teal dome and a spire. Beneath a low central semicircular pediment are entrance gates and continuous decorative panels; the plaza has prominent pale turquoise circular paving. Draken photographs distinguish nearly golden rails, brown supports, combined angled and vertical supports, a dark walking frame at the top and themed rocks. These are visible details from multiple real photos, not measurements supplied for missing dimensions.

## November 2026 official guide: 25 numbered attractions plus one viewing feature

This table describes **what the sources establish**. Numbers are guide order; OSM IDs correspond to [local park source data](../../data/gyeongju-world-park-source.json). Approximate points are not precise footprints and absent geometry does not prove a facility is absent. Names found only on some maps may be historical and do not establish current operation.

| No. | Area | Facility | Plan evidence and precision |
| --- | --- | --- | --- |
| 1 | Draken Valley | Draken | Closed alignment from OSM ways 1238736225–1238736244 and [station platform 1238736245](https://www.openstreetmap.org/way/1238736245), subject to separate refinement. Height is a photo approximation. |
| 2 | Draken Valley | Valkyrie | [Official listing and type](https://cam.gjw.co.kr/Contents/eng_contents.php?cmsNo=ENGN100%2Fview%2F50) and [approximate external point](https://coasterpedia.net/wiki/Valkyrie); no confirmed outline. |
| 3 | Draken Valley | Krake | OSM way 1523983906. |
| 4 | Draken Valley | Dragon Race | OSM way 1523983905. |
| 5 | Draken Valley | Sköll & Hati | Official list and [approximate external point](https://coasterpedia.net/wiki/Sk%C3%B6ll_%26_Hati); no confirmed outline. |
| 6 | X-Zone | Phaethon | OSM way 693915521. Guide details also use the Korean variant '파이톤'. |
| 7 | X-Zone | Tornado | OSM way 693915541. |
| 8 | X-Zone | Grand Canyon Adventure | OSM way 693915536, secondary route 1006699715. Separate from guide No. 17 Rapids Ride. |
| 9 | Family | Submarine Splash | Approximate center [6400, 432]m from the guide illustration. No separate OSM name or exact outline. Distinct from Splash Adventure in the water park. |
| 10 | Family | Family Viking | 'Viking' on OSM way 693915498 is a likely match. Distinct from No. 12 King Viking. |
| 11 | Family | Time Rider | Ferris-wheel extent of OSM way 1523983904. Does not establish exact surveyed height. |
| 12 | Family | King Viking | OSM way 693915539. |
| 13 | Family | Air Balloon | OSM way 693915538. |
| 14 | Family | Bounce Spin | OSM way 1523983907. |
| 15 | Family | Dancing Cup | OSM way 693915540. |
| 16 | Family | Magic Bike | [Official description](https://www.gjw.co.kr/Contents/contents.php?cmsNo=DB0200%2Fview%2F51) and approximate center [6306, 450]m from guide illustration. Exact OSM outline unverified. |
| 17 | Family | Rapids Ride | Approximate center [6338, 401]m from guide illustration, inside No. 18 Family Train loop. Exact OSM outline unverified. |
| 18 | Family | Family Train | The loop around No. 17 in the guide matches the position and shape of unnamed OSM rail way 1006699706. Likely match because OSM does not give a name; separate from the fictional Mugunghwa train. |
| 19 | Family | Bumper Cars | OSM way 693915515. |
| 20 | Wizard Garden | Ball House | OSM way 693915527. |
| 21 | Wizard Garden | Wizard Race | OSM way 693915499. |
| 22 | Wizard Garden | Moonlight Sail | OSM way 693915525. |
| 23 | Wizard Garden | Cloud Ride | OSM way 693915526 and alignment way 1006701739. |
| 24 | Wizard Garden | Carousel | OSM way 693915523. |
| 25 | Wizard Garden | Magic Car | OSM way 693915528. |
| 26 | Wizard Garden | Magic Tree | OSM node 13891018006; only the viewing feature's location point was confirmed. |

Do not confuse Gyeongju World's overall way 132713406 with the narrower amusement boundary way 1001914965. California Beach (way 693915512) is within the overall boundary and has separate water/ride data. Snow Park has two main OSM sledding areas (693915492/693915494), but these do not map one-to-one to the three slopes and snow-village playground detailed in the official guide. Parking Lot 2 (1523983909) has a mapped name and outline; that does not verify the remaining official lots' geometries or operating sections.

## Estimating unconfirmed locations from the official guide illustration

We downloaded and zoomed page 2 of the guide. The nearby illustrated locations of 14 name-matched attractions and one candidate Family Train loop were compared with OSM footprint centers. An affine 2D transform weighted to nearby reference points estimated locations for Nos. 9, 16 and 17. The mean residual of nearby references was about 14–16m per target. This measures the mismatch between illustration centers and actual OSM footprint centers, not survey error. Public geometry matching the position or shape takes precedence over silhouettes inferred from the drawing. The Family Train candidate was checked not only with the transform but also with the closed OSM alignment and its relative position around No. 17.

## Checking coordinates and connectivity

- The main entrance reference is the midpoint of the [ticket checkpoint](https://www.openstreetmap.org/node/9295696748) and [ticket office](https://www.openstreetmap.org/node/9295696749). [Roof way 1001914964](https://www.openstreetmap.org/way/1001914964) is a possible overlap candidate for the detailed main entrance and is distinct from nearby building ways 693915532/693915533.
- After inspecting the entire Draken numbered way range on the public map, we joined endpoints into a loop traversing each once. The starting datum is a digital reference point interpolated between two public points on the straight platform section. Twenty source ways connect to 92 coordinates, including the interpolated start and matching closing point, for 798.102m in plan. This is horizontally projected length, not total track length including elevation.
- Do not equate platform outline and height in the [alignment source](../../data/gyeongju-world-draken-trace.json). Station height, rail thickness, supports and banking are visual estimates. The Mugunghwa train combination is also a fictional browser mode, unrelated to actual operation.

```sh
# Python: osmium + shapely. 이미 고정한 Geofabrik PBF에서 두 산출물을 다시 만든다.
python scripts/prepare-gyeongju-world.py south-korea.osm.pbf data/gyeongju-world-park-source.json \
  --trace data/gyeongju-world-draken-trace.json
```
