# Woljeonggyo Bridge exterior

[Source](WOLJEONGGYO.ko.md) · English · [日本語](WOLJEONGGYO.ja.md)

The subject is **Woljeonggyo as restored in 2008–2018**, now visible over Namcheon in Gyo-dong, Gyeongju. It is not presented as a surveyed original of Unified Silla architecture.

| Evidence | Application |
|---|---|
| [Gyeongju City report on the final stage of the gatehouse restoration](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1340&pageNo=446&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=127370&parm_mnu_uid=0&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&srchVoteType=-1&step=258) | The basis was the 66.15m bridge section and, for both gatehouses, a five-bay front, three-bay side, 17.7m×9.6m structural envelope and maximum height of 15.67m. |
| [Gyeongju City beam-raising record](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1336&parm_bod_uid=88632&step=258) · [Encyclopedia of Korean Culture](https://encykorea.aks.ac.kr/Article/E0067041) | The ceremony record's 9m width guided the wooden bridge deck. The encyclopedia's 13m may refer to a different basis, so we did not use them interchangeably as surveyed dimensions of one part. The eaves are wider than the deck. |
| [Gyeongju tourism's Woljeonggyo page](https://www.gyeongju.go.kr/tour/page.do?area_uid=49&cmd=2&code_uid=1012&mnu_uid=4716) · [Public side-view photograph](https://img.trippose.com/thum/1094021/800/533) | Cross-checked the four stone piers visible above water, the long covered timber bridge, red columns, green dancheong, roof tile lines, the gatehouses and riverbank stairs. Original photos were not used as textures. |
| [National Heritage digital service](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1333704570000&ctptUid=13898859678292301065) · [OSM location outline](https://www.openstreetmap.org/way/712570832) | Verified the extent of the current restoration and the existing map center and north–south axis. OSM © OpenStreetMap contributors. |

The four stone piers have separate masonry joints, shading and pointed cutwater directions. The pedestrian bridge has repeating open-sided columns, railings and bracket sets, deck boards, individual roof-tile channels and eave ends. Both gatehouses have openings through which the space between the columns is visible, not sealed boxes. Dancheong is simplified from color bands and spacing in photos. We did not reproduce motifs, plaque lettering, detailed stone placement or surveyed forms of both banks. Exhibition interiors and indoor visitor circulation were excluded.

The editable Blender source uses meters; the web GLB uses kilometers in the existing Gyeongju system. Water and banks are approximations for immediate context only. The model aligns to the existing projected place point, but a photograph-based exterior does not establish precise inland water geometry, elevations or widths.

```sh
blender -b -t 8 --factory-startup --python-exit-code 1 --python scripts/woljeonggyo.py -- out-woljeonggyo --render
npx --no-install gltfpack -i out-woljeonggyo/woljeonggyo-raw.glb -o assets/woljeonggyo.glb -cc -vpf -vn 12 -kn -km
node --test tests/woljeonggyo-exterior.test.mjs
```

![Blender view of the restored Woljeonggyo exterior from across Namcheon](../../renders/woljeonggyo-exterior.jpg)
