# Four Gyeongju expressway gateways · Exterior meshes

[Source](GYEONGJU-TOLLS.ko.md) · English · [日本語](GYEONGJU-TOLLS.ja.md)

Gyeongju, West Gyeongju, East Gyeongju and South Gyeongju are four separate sites. West Gyeongju is the former Geoncheon IC still named in OSM; the name, not the location, changed. We use the distinctions in the [city’s West Gyeongju IC renaming announcement](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&pageNo=47&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=296372&parm_mnu_uid=1334&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&srchVoteType=-1&step=258) and refer to the [Korea Expressway Corporation office list](https://ex.co.kr/portal/biz/bbs/layout8/selectBoardList.do?bbsId=BBSMSTR_000000000691) for operating names. An interchange branch and toll canopy may be at different coordinates.

## Gyeongju: Exterior after the 2025 opening

The [Expressway Corporation opening materials](https://www.ex.co.kr/portal/biz/bbs/layout1/selectBoardArticle.do?authFlag=Y&bbsAttrbCode=BBSA06&bbsId=BBSMSTR_000000000183&bbsTyCode=BBST01&nttId=29050&pageIndex=1) and [after-opening photo on PDF page 3](https://itskorea.kr/downloadFile.do?fileId=FILE_000000000106189&fileSn=1) confirm two multilane Hi-pass lanes each for entry and exit. Old per-lane dividers were not copied into these four wide lanes.

High central and low side roofs, bright ridge, gables and eave tips are separate. Tile channels and rafters are modeled, not photographed. Korean lettering, lane-guidance marks, regular collection booths, island guards, fences and overhead frames make direct visual comparison possible. The OSM canopy footprint is 63.37 m wide and 11.48 m deep. Eave height and curvature, booth and ordinary-lane locations/counts, marks and frame sections are model values. **This is a photo- and footprint-informed exterior approximation, not a measured plan or a 100% replica.** The original road-agency photos are not redistributed.

![Blender review of Gyeongju Tollgate](../renders/toll-exterior.jpg)

## Distinct outlines at the other three sites

| Tollgate | Mapped canopy | Model width × depth | Unverified |
|---|---|---|---|
| West Gyeongju | [OSM way 915302454](https://www.openstreetmap.org/way/915302454), long rectangle | 32.76 × 12.63 m | Height, booth/sign/stop-line positions and cladding |
| East Gyeongju | [OSM way 862107433](https://www.openstreetmap.org/way/862107433), offset compound plan | 29.45 × 15.82 m | Height, booth/sign/marking positions and cladding |
| South Gyeongju | [OSM way 1531903380](https://www.openstreetmap.org/way/1531903380), stepped plan | 32.46 × 15.96 m | Height, booth/sign/marking positions and cladding |

OSM roof vectors are maps, not survey data. These three follow OSM roof plans but were not checked against same-period photos or blueprints. We label them ‘publicly mapped roof outline, approximate exterior and lanes’. Confirmed outline ways take precedence where a toll node is missing or does not describe the whole roof. No traditional tiled canopy was copied from another site to fill guessed details.

![West Gyeongju outline-based Blender review](../renders/seo-toll-exterior.jpg)
![East Gyeongju outline-based Blender review](../renders/dong-toll-exterior.jpg)
![South Gyeongju outline-based Blender review](../renders/nam-toll-exterior.jpg)

## Map and Blender integration

- Coordinates and original OSM hash are in `data/gyeongju-toll-footprints.json`; OSM © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright). View centers and sizes are in `data/gyeongju-toll-metrics.json`.
- Plaza and lane-mark heights sample actual rendered base-terrain triangles. Values are for display, not surveyed elevations or construction sections. Expressway integration removes duplicate plaza faces and an old hanok test mesh per site instead of cutting off general roads.
- The `toll-focus-…` nodes locate each asset. Web uses separate lightweight GLBs; assembled Blender retains editable groups and forms. Do not use for driving, lane choice or toll prices.
- Three.js decoded four assets and checked OSM IDs, locations, named camera anchors and mesh heights/counts. Blender images are project renders, not the agency photographs. Citywide and deployment checks are separate.

## Reproduction

```bash
node scripts/unpack-world-glbs.mts out/world-editable
blender -b --python-exit-code 1 -P scripts/build-gyeongju-tolls.py -- \
  --input data/gyeongju-toll-footprints.json --terrain out/world-editable/gyeongju.glb \
  --out out/tolls --font /usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc
for asset in out/tolls/*.glb; do
  npx --no-install gltfpack -i "$asset" -o "assets/${asset##*/}" -c -kn -km -ke -vpf -vp 20
done
node --test tests/gyeongju-tolls.test.mts
blender -b out/tolls/gyeongju-toll-gates.blend -P scripts/render-gyeongju-tolls.py -- \
  --metrics data/gyeongju-toll-metrics.json --terrain out/world-editable/gyeongju.glb --out docs/renders
```

## Web integration

The regional Gyeongju gate proxy is hidden only after the detailed Gyeongju GLB loads. West, East and South have individually anchored GLBs and default views. Existing ramps and approaches reuse the common Gyeongju coordinates. The four web GLBs total 415,828 bytes. The [editable Blender](../../models/gyeongju-toll-gates.blend) contains all four exteriors.

![Actual Chromium render of Gyeongju Tollgate](../renders/gyeongju-toll-web.jpg)

The [additional evidence check for West, East and South](TOLL-REFERENCE-CHECK.ko.md) cross-checked names and agency photographs. The photographs did not establish the current fronts well enough to change those three map-based exteriors, roads or signs.
