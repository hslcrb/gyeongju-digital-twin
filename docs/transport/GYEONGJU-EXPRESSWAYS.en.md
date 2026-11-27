# Gyeongju expressways and interchanges

[Source](GYEONGJU-EXPRESSWAYS.ko.md) · English · [日本語](GYEONGJU-EXPRESSWAYS.ja.md)

Independent Blender meshes cover each direction of the main lanes and ramps of the **Gyeongbu Expressway (Route 1), Busan–Pohang stretch of the Donghae Expressway (Route 65), and northern Daegu–Pohang expressway stretch (Route 20)** within Gyeongju’s administrative boundary. Approaches to Gyeongju, West Gyeongju, East Gyeongju, and South Gyeongju interchanges, and the northern mainline, can be registered as camera locations. We use **West Gyeongju IC**, the current name for Geoncheon IC approved by Korea Expressway Corporation in 2025 according to the city notice. This is the pavement asset for mainlines, ramps, and bridges; toll plazas and offices are separate.

## Public sources and modeling scope

- Source: © OpenStreetMap contributors / [ODbL 1.0](https://www.openstreetmap.org/copyright). Project alignment way IDs were matched to current OSM API versions, node IDs, and lane, bridge, and tunnel tags. New cut points were inserted only at city boundary crossings. Different interchange route types were joined only through actual shared OSM coordinates, not proximity. Opposing carriageways were not merged into a single wider road.
- References: [City notice renaming West Gyeongju IC](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1336&parm_bod_uid=296372&step=258), [National Traffic Information Center expressway CCTV routes](https://www.utic.go.kr/guide/cctvOpenData.do?key=5ZkrPBAt9seZyfWiqj13dCD6C5G0cBvhTZhr1SGQ), [Korean Law Information Center road structure and facility standards](https://www.law.go.kr/LSW/lsInfoP.do?lsiSeq=286673).
- `width` takes precedence when present; otherwise tagged lane counts and minimum national design widths are visual references. Links lacking lane counts keep the data unfilled rather than guessing counts or lane demarcations, and only receive default pavement widths by road type. Lane-marking positions and patterns are not surveyed.
- Asphalt, shoulders, sidewalls, and bottom form a closed solid cross-section. Confirmed bridge links are separate thick decks. Heights follow the same triangular interpolation surface as the existing 250 m Copernicus DSM; ordinary road segments get extra samples at slope changes. Bridge elevations are approximated between connections without drawing piers or exact structures.
- The 22 OSM tunnel links remain in source data; **no fake roads are drawn above them**. Unverified tunnel interiors, portals, actual pavement widths, superelevation, and toll equipment are not claimed to match 100%. This is terrain visualization, not a driving or operational model.

## Verification

The actual project boundary yields 257 links (92 surface mainlines, 57 surface ramps, 86 bridge-tagged links, 22 tunnels) and 194 lane tags. Directional centerline totals are 87.940 km mainline, 19.891 km ramp, 13.000 km bridge, and 30.435 km of data-only tunnel. These sum both directions and differ from official route lengths through the city. Two checks of actual Meshopt GLB bends and segment geometry and source data passed. Blender Cycles rendered actual routes near the four interchanges.

Once loaded, this asset replaces only `motorway` and `motorway_link` in the regional overview GLB. Legacy detailed road tiles are grouped by material rather than road class; hiding the full mesh would remove other roads. If the complete detailed tile set is enabled together later, split it by class during generation and check for duplication.

```bash
# raw/wayids-*.json은 기존 gyeongju-scene.json.gz의 OSM ID를
# https://api.openstreetmap.org/api/0.6/ways.json?ways=... 에 묶음으로 요청한 응답.
# raw/repair.json은 타일 경계에서 분할된 추적용 원래 ID 확인 응답(시 내 우회 ID 없음).
python scripts/prepare-gyeongju-expressways.py data/gyeongju-scene.json.gz raw data/gyeongju-expressways.odbl.json.gz
blender -b --python-exit-code 1 -P scripts/build-gyeongju-expressways.py -- data/gyeongju-expressways.odbl.json.gz data/gyeongju-scene.json.gz out/expressways --render
npx --no-install gltfpack -i out/expressways/gyeongju-expressways.glb -o assets/gyeongju-expressways.glb -cc -vpf -vp 16 -vn 10 -kn -km -ke
node --test tests/gyeongju-expressways.test.mjs
```

## Production GLB and scene quality

The raw expressway GLB is 13,917,960 bytes. The production Meshopt GLB is 1,790,376 bytes, about 87.1% smaller. Higher positional precision than the previous compression settings reduces error along thin markings and edges in citywide coordinates. No original meshes were deleted and the mainline and interchanges retain their alignments. Only after the new file loads are the two legacy overview expressway surfaces hidden; rail and ordinary roads remain. Regional road tiles unified by pavement material cannot remove expressways one by one, so we do not clip all asphalt.

![Actual Blender aerial comparison of four Gyeongju interchanges](../renders/gyeongju-express-interchanges.jpg)

![Actual Chromium view of East Gyeongju IC](../renders/gyeongju-expressway-web.jpg)
