# Development notes · Seocheon left-bank connection to the south

[Source](SEOCHEON-SOUTH-CORRIDOR.ko.md) · English · [日本語](SEOCHEON-SOUTH-CORRIDOR.ja.md)

We fixed the apparent straight southern end of the existing Seocheon scene by Heungmu Park. Only the adjacent **159.474 m / 22,349.87 m²** in the same channel, verified connected by aerial imagery, was added. Water area here is the scene’s source polygon, not a measured surface.

## Evidence and scope

- Gyeongju’s [Heungmu Park and Seocheon silver-grass photographs](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4656) and [official Seocheongyo–Dongdaegyo floodplain photographs and explanation](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1331&parm_bod_uid=87769&step=258) corroborated the surroundings. The whole city-described route was not modeled.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. [Hyeongsangang water way 42432304](https://www.openstreetmap.org/way/42432304), [water relation 18648119](https://www.openstreetmap.org/relation/18648119), and right-bank public footways [277271945](https://www.openstreetmap.org/way/277271945) and [361265511](https://www.openstreetmap.org/way/361265511). The outline was narrowed inside OSM to visible water in [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9), z18 x225150–225152, y103079–103081. Photos and tiles were not attached to the model.
- New southern edge northing 1,242.2088 m, existing seam 1,401.6830 m, north stop line 1,587.7327 m from the project origin. The northern crossing structure and southern bridge are out of scope. The visible water is at least 6.37 m and 12.91 m from the right-bank footways, with terrain buffer up to 4.15 m. Existing bridges, roads, footpaths, Woljeonggyo, Namcheon and Bomun Lake remain unchanged.
- Actual water level, section, depth, flow, floods and gates were not inferred. Both meshes retain their display level of 56.48 m and subtle vertex ripples. We remove only the old south fade; the first 30 m from the new stop line visually blend into existing terrain height and color. This is not observed upstream or downstream behavior.

## Behavior retained

One `assets/seocheon-left-bank.glb` holds both water meshes and their common seam floodplain. No layer in between can load by itself and leave a gap. Both place IDs, vegetation counts and roots, and free-flight height options remain. Only `src/seocheon-left-bank-cut.json` was expanded. The conditional loader replaces the corresponding region only when the GLB loads; failure, unmount and overview restore the original.

## Verification and reproduction

- 396 DSM/boundary pairs: zero external encroachment and internal gaps. 303 land pairs max Δ0.002295 m; 93 boundary-transition pairs max Δ0.055749 m. Within 145.2 m of the water seam, 363 pairs 1 cm to either side had zero double faces or missing points, max Δ0.000030 m. Interior water/sand/land samples never overlapped. These are digital alignment values, not survey accuracy.
- Same 63 near/far transform pairs, 1,912 silver-grass/reed instances and five willow instances. No new path.
- `scripts/extract-seocheon-extension.py` derives input `data/seocheon-corridor.odbl.json` from the same OSM source as B10 `data/seocheon-left-bank.odbl.json`. Run `build-seocheon-left-bank.py` and `pack-seocheon.mts` against terrain extracted from the existing regional GLB. Test with `node --test tests/seocheon-corridor.test.mts` (`SEOCHEON_REGIONAL_GLB=assets/gyeongju.glb` in production).
- Same-camera before/after images were saved separately in Cycles and the browser. This does not simulate all seasons, average flow or public access.
- Actual browser checks: desktop and 390 px at two places; near vegetation 15/48, overview 0/0, original terrain restored when GLB failure forced at 390 px. At matched distant views both versions keep five far crowns, while only water now continues past the former cut.

![Southern connection before and after in the same 1280 px browser view](../../renders/seocheon-corridor-comparison.jpg)

[Original seam section](../../renders/seocheon-corridor-transect.jpg) · [Vegetation beside the extension](../../renders/seocheon-corridor-willows.jpg).
