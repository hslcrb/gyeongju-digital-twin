# Gyeongju City Hall · public main-building façade

[Source](GYEONGJU-CITYHALL-EXTERIOR.ko.md) · English · [日本語](GYEONGJU-CITYHALL-EXTERIOR.ja.md)

This is the first record for the main façade. The [campus exterior follow-up log](GYEONGJU-CITYHALL-CAMPUS.ko.md) shows the latest model with the new building, extension and annex.

The previous city hall location marker is enhanced with the three-dimensional main façade and low western link seen in public photographs. Tall light-colored stone pillars, dark gridded glazing behind them, the narrow upper window row and light band, rooftop solar-panel rows and shallow stone entrance canopy are separable Blender meshes. The forecourt is thin visualization-only paving and planting based on photos and existing terrain, not data for real parking bays or vehicle movements.

## Comparative references and scope

- The [official Gyeongju City aerial view of the campus](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=1584) helped distinguish the main building from its surroundings. We followed the material's Korea Open Government License Type 1 label, used the image only to distinguish buildings, and did not embed the original. We did not use the departmental map or any actual interior layouts or operations.
- Compared the [2022 Pohang CBS exterior photo](https://ph.nocutnews.co.kr/news/5691175), [2024 Gyeongbuk Newspaper exterior photo](https://www.kbsm.net/news/view.php?idx=438956) and [public October 2025 front photo](https://v.daum.net/v/20251015175513831) to identify enduring architectural outlines. Temporary banners, display-board contents, vehicles and their arrangements, people and flags are not modeled. Glass is opaque, with no interior.
- [OpenStreetMap Way 1138401440](https://www.openstreetmap.org/way/1138401440) includes several campus connections. The official aerial image guided separation of the principal frontage and low western wing. Mapped length of the main frontage is about 53.58m and rear depth about 18.56m. The dividing lines, component heights and dimensions, and forecourt paving and planting positions are visual estimates rather than surveys. [© OpenStreetMap contributors, ODbL 1.0](https://www.openstreetmap.org/copyright). Yangjeong-ro and the regional terrain were not clipped.
- Other campus buildings, departments, internal operations, access management and protective equipment are excluded. The permanent exterior nameplate displays only the public institution name.

## Outputs and verification

- [Editable Blender file](../../../models/gyeongju-night-facilities-04.blend) · [Wide Cycles still](../../renders/gyeongju-cityhall-exterior.jpg) · [Front detail Cycles still](../../renders/gyeongju-cityhall-exterior-detail.jpg) · [Actual map in Chromium](../../renders/gyeongju-cityhall-exterior-browser.jpg).
- Web `assets/gyeongju-cityhall-exterior.glb` was compressed from 2,526,700 B raw to 1,007,624 B with Meshopt, without coordinate quantization or triangle simplification. The Blender original is editable in meters; the GLB fits the Gyeongju map's existing coordinates and Copernicus DSM surface directly. Neither the Blender procedural wall/stone microrelief nor reference photos are embedded in the web asset.
- In actual Chromium we opened the local build at `?place=cityhall` and verified that it loads the dedicated model. This does not mean deployment is complete.

```sh
python scripts/extract-cityhall-exterior.py --osm /path/to/public-osm-area.xml
blender -b --python-exit-code 1 --python scripts/gyeongju-cityhall-exterior.blender.py -- /tmp/cityhall --render
node_modules/.bin/gltfpack -i /tmp/cityhall/gyeongju-cityhall-exterior.glb -o assets/gyeongju-cityhall-exterior.glb -cc -noq -kn -km
node --test tests/gyeongju-cityhall-exterior.test.mts
npm run build
CHROMIUM=/path/to/chromium SHOT_DIR=/tmp/cityhall node tests/browser-gyeongju-cityhall-exterior.ts
```

The nameplate lettering was converted to meshes using local Noto Sans CJK (OFL 1.1). The font binary is not included in the results. To supply another installation of the same family, specify its path with `--font`.
