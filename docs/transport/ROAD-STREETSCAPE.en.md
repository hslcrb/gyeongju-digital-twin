# Downtown street-name signs, traffic lights and pavement meshes

[Source](ROAD-STREETSCAPE.ko.md) · English · [日本語](ROAD-STREETSCAPE.ja.md)

Gyeongju aims to be more than a distant road map: carriageway and sidewalk layers should read separately up close. Existing city road tiles stay in place; a separately georeferenced layer supplements verifiable downtown segments.

## Sources and implementation

- [OpenStreetMap public map API](https://api.openstreetmap.org/api/0.6/map?bbox=129.198%2C35.827%2C129.226%2C35.845), downtown rectangle downloaded on 2026-11-26. Reproducible reduced data is supplied with [ODbL attribution and license](https://www.openstreetmap.org/copyright); the source SHA-256 is in the [local dataset](../../data/road-streetscape.osm.odbl.json.gz). Stored fields are limited to road alignments and node IDs, public road and romanized names, class and surface tags, and signal nodes. Neither browser nor Blender calls the OSM API during operation.
- [Address Information Facilities Rules, Annex 2](https://www.law.go.kr/LSW/flDownload.do?bylClsCd=110201&flSeq=142695775&gubun=) informs blue backgrounds, rounded corners, white borders and large Hangul with secondary romanization. The .80 × .20 m, 3 mm-thick sign is an editable approximate template. No building-number ranges or arrows absent from source were added. The horizontal type follows [Annex 6](https://www.law.go.kr/LSW/flDownload.do?bylClsCd=110201&flSeq=142695833&gubun=); actual mount locations and dimensions were not surveyed.
- [Road Traffic Act Enforcement Rule, Annex 3](https://www.law.go.kr/flDownload.do?bylClsCd=110201&flSeq=161794255&gubun=) gives the horizontal three-color housing of 1,065 × 355 mm and 300 mm lenses. The three lenses, deep hoods, brace arms, poles and bases have physical thickness. Poles are placed at road edges with arms extending over the roadway. Real intersection pole counts, wiring, arrow variants and timing are unverified. Red is a fixed visual example, not live signal data or driving guidance.
- Surfaces were added to 44 downtown samples with source `surface` tags. Thick asphalt shoulders and aggregate, stone, gravel, concrete, interlocking paving blocks and segmented concrete curbs follow real triangles and existing elevations. Asphalt stays on edge bands clear of existing lane lines. Curb installations are not OSM survey measurements. This is not citywide close-detail coverage.
- Materials include `Asphalt`, `AsphaltAggregate`, `Paving`, `Stone`, `Gravel`, `Concrete` and `GraniteCurb`. Cross sections are closed volumes with tops, both sides, bottoms and ends. Signs, borders, letters, lenses, hoods, paving and aggregates are all meshes. Installed public Noto Sans CJK vectors become geometry; the GLB does not request textures or fonts.

## Verified coverage

| Item | Count |
| --- | ---: |
| Public downtown road and footway ways | 916 |
| Mapped signal nodes | 38 |
| Merged intersection candidates | 19 |
| Modeled signals with an off-road shoulder | 16 |
| Reusable street-name signs | 16 |
| Physical surface sections based on OSM tags | 44 |
| Curbs / distinct paving blocks / aggregate particles | 990 / 4,838 / 13,546 |

Three groups lacking a confidently identified roadside pole location received no signals. Sign and signal templates are shared in the sample GLB, as are glyph meshes for the same road name. `road-streetscape.glb` uses existing world kilometers. The meter-based editable edition is organized in collections. The [detail index](../../data/road-streetscape-metrics.json) stores source node and way IDs and positions.

![Meshes at the Poseok-ro and Cheomseong-ro junction](../renders/gyeongju-road-streetscape.jpg)
![Embossed Poseok-ro mesh lettering and white border](../renders/gyeongju-road-streetscape-plaque.jpg)

## Editing and reproduction

Choose **Poseok-ro / Cheomseong-ro junction** for signals and signs, or **Poseok-ro 1050beon-gil · Paved alley** to see individual 3D paving blocks from the street. Sign, type and light fixtures from the [reusable Blender library](../../models/road-streetscape-kit.blend) are shared meshes that can be placed elsewhere or imported to the world assembly. The original world Blender is not overwritten.

Install Vite dependencies at repository root; Blender 4.3 or later, unpacked source GLBs and a Hangul font are required. Adjust local paths to your system.

```sh
node scripts/unpack-world-glbs.mjs out/world-editable
blender -b --python-exit-code 1 --python scripts/build-road-streetscape.py -- \
  --repo . --terrain out/world-editable --snapshot data/road-streetscape.osm.odbl.json.gz \
  --font /usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc \
  --blend out/gyeongju-road-streetscape.blend --glb out/road-streetscape-raw.glb \
  --stats data/road-streetscape-metrics.json
gltfpack -i out/road-streetscape-raw.glb -o assets/road-streetscape.glb -c -kn -km -ke -vpf -vp 20
node --test tests/road-streetscape.test.mts
```

Node's Three.js parser confirmed the two shared templates use the same mesh IDs on different poles and positions, bounds and materials decode as expected and no textures are present. Signs, signals and pavement were visually reviewed over city data in Blender. Buildings visible in renders are the existing map approximations.

[Poseok-ro and Cheomseong-ro lanes, part two: Surface-fitted edge, center and stop lines](POSEOK-LANE-MARKINGS.ko.md)
