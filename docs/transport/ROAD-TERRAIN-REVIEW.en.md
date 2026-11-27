# Road and tree overlap and hillside review

[Source](ROAD-TERRAIN-REVIEW.ko.md) · English · [日本語](ROAD-TERRAIN-REVIEW.ja.md)

- Earlier road generation projected some flat outlines and both pavement edges onto the DSM independently. That can produce excessively steep crossfalls. The regional DSM, five local-road tiles, separate road details, expressways, continuous Gampo roads, tunnels, and bridges use different sources and ownership rules. We therefore do not ship arbitrary citywide height corrections or simple rectangular road cuts.
- This change first filters **procedurally generated forest roots** that grow in the roadway. After confirming city boundary ID 47130, the same PBF hash, matching source way IDs, and all five tiles, it exposes only 1.5 m cells inside source-mapped surface carriageways. Roadside space beyond the carriageway, explicitly tagged bridges and tunnels, and routes at separate levels remain untouched. If an asset is missing or a tile fails to load, the original forest stays in place. Trees planted directly in individual Blender scenes are not filtered.
- Matching actual slopes, side drains, and cut-and-fill profiles calls for separate inspection of cross-sections and adjacent ground at verified locations. This change does not establish the exact road in the photo or field-measured agreement across all roads.

## Reproduced hillside case

The likely match near the white bird sculpture and glass greenhouse in the photo is the southwestern approach to [Donggungwon and Bird Park](https://www.gyeongju.go.kr/epg/portal/page.do?menuId=410). The exact camera coordinates remain unconfirmed. The study area includes Gyeonggam-ro, National Route 4, [OSM way 1200047854](https://www.openstreetmap.org/way/1200047854). Both the regional fallback road and the Gampo connector model contain a potential carriageway, so overlapping faces warrant a separate check.

- The [complete road layer inventory and local comparison](measurements/road-catalogue-local.json) checked loading and outer bounds for 15 layers and noted four missing GLBs. `node scripts/audit-road-catalogue.mts --require-complete` fails if any layer is missing.
- [Cross-sections from the actual source stretch](measurements/birdpark-road-crossfall-local.json) found a maximum crossfall of 43.739% in 82 sections against the existing 250 m DSM with 2× vertical exaggeration. Reducing the example crossfall to 4% alone would require about 1.37 m of cut and 1.97 m of fill; the low side did not meet the existing terrain within 10 m. These are not survey values and do not establish actual boundaries or retaining walls.
- Changing cross-sections alone could leave roads floating or buried, so the analysis profile was not deployed.
