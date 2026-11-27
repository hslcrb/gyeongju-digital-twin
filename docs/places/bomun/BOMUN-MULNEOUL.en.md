# Mulneoul Bridge, Bomun Lake · Curved deck and moon-shaped arch

[Source](BOMUN-MULNEOUL.ko.md) · English · [日本語](BOMUN-MULNEOUL.ja.md)

We compared the [Gyeongju city guide and bridge photos](https://www.gyeongju.go.kr/tour/page.do?area_uid=34&cmd=2&code_uid=1011&listType=&mnu_uid=4715&pageNo=4&sortKwd=&srchKwd=), [city day and night exterior views](https://www.gyeongju.go.kr/tour_bak/page.do?mnu_uid=4090), and [public Bomun lakeside trail materials](https://gyeongju.go.kr/tour/page.do?mnu_uid=4740). This scenic footbridge behind Gyeongju Donggungwon is distinct from the vehicular Bomungyo Bridge. The curve passes all eight points of [OSM way 441854112](https://www.openstreetmap.org/way/441854112). The mapped polyline totals 124.21 m; we do not claim this is the as-built engineering length.

![Cycles exterior showing the Mulneoul Bridge white arch on Bomun terrain](../../renders/bomun-mulneoul-overview.jpg)
![Cycles close view of the timber deck and blue glass rail](../../renders/bomun-mulneoul-deck.jpg)

- The single white steel arch seen by day is an open mesh. Diagonal cables, blue glass rails, seams aligned with the timber grain, and the outside of the concrete supports are physical geometry. The 4.1 m width, arch height, base and cable placement are estimated from public photographs and screen proportions, not structural calculations or measurements. Current operating lights, flashes and media façade playback are not implemented.
- A portion of the exposed lower concrete in [Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) is lightly placed over the existing regional terrain. Facilities outside the visible source crop are not reconstructed. Bomun Lake, existing embankments, roads and nearby facilities are not removed and no water flow is controlled.
- The actual GLB was opened to check the deck’s eight route and six interior center points, separate arch and cables, two transparent materials, and no textures (source photos are not redistributed). The Blender source has two verification cameras for a wide view and the railing close-up.

Coordinates and tags © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright). Regional contours and heights follow the existing visualization convention, not engineering or safety survey data.

```sh
python scripts/prepare-bomun-mulneoul.py out/bomun.osm data/gyeongju-scene.json.gz data/bomun-mulneoul.odbl.json
node scripts/unpack-world-glbs.mts out/world-editable
blender -b --python-exit-code 1 -P scripts/build-bomun-mulneoul.py -- data/bomun-mulneoul.odbl.json out/mulneoul out/world-editable/gyeongju.glb
npx --no-install gltfpack -i out/mulneoul/bomun-mulneoul.raw.glb -o assets/bomun-mulneoul.glb -cc -kn -km -ke -noq
node --test tests/bomun-mulneoul.test.mts
```

Blender Python requires Shapely 2.1. Reference video and photos are not redistributed.
