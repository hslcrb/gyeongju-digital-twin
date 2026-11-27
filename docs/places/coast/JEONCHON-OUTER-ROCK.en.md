# Outside the entrance to Jeonchon Port · Low exposed bedrock devlog

[Source](JEONCHON-OUTER-ROCK.ko.md) · English · [日本語](JEONCHON-OUTER-ROCK.ja.md)

Only three low natural rock masses and the lighter surface of their shared substrate are Blender meshes on the mainland cape outside Jeonchon Port's northern breakwater. “Jeonchon Port exterior · Exposed bedrock” is a descriptive label, not an officially named spot or accessible path. Jeonchon Yonggul, Jeonchon Pine Grove, port facilities, navigation channels, breakwaters, waves and water level are unchanged.

## Sources and siting

- The city's [Gampo Kkakjigil / Jeonchon Port guide](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4742), [photo from the sea cave toward Jeonchon Port](https://www.gyeongju.go.kr/design/tour2019/img/sub/gampoCourse22.jpg) and [view of the port from the lookout](https://www.gyeongju.go.kr/design/tour2019/img/sub/gampoCourse23.jpg) show the opposite port and surrounding low rock and terrain. The [separate municipal port guide](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4731) was used for geography only. The cave photo miscaptioned as an aerial view of the port was not used as shape evidence for this small rock patch.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. The [mainland coastline 576373406](https://www.openstreetmap.org/way/576373406), [port 5796008690](https://www.openstreetmap.org/node/5796008690), [existing footway 1504026473](https://www.openstreetmap.org/way/1504026473), [north breakwater 1504026474](https://www.openstreetmap.org/way/1504026474) and [opposite breakwater 1504026476](https://www.openstreetmap.org/way/1504026476) were kept distinct.
- The outline and three light patches were compared in [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 x225367–225369 / y103126–103128. The model does not replicate the photos or nearby tourist facilities. Local footprints are about 68.11 m², 101.52 m² and 71.77 m², with about 453.73 m² of surrounding mineral surface. The asset overlaps neither the southern end of the detailed cave model nor the northern end of pine grove terrain.
- This visual treatment uses exterior references from the 2020s. It is not a survey of cracks or heights, a geological classification, a report on reefs or navigation, or guidance on safety or access.

## Implementation and preservation

- Actual raycasts against the regional Copernicus DSM placed the top surfaces, recessed grooves, ground-fitting sides and closed bases of the three outcrops. Only the light substrate visible in aerial imagery is a separate thin, roughly 2 cm edge mesh, joining original vertex colors at the perimeter. No cut removes original terrain or water.
- Blender's surroundings and original East Sea plane are comparison-only and not in the web GLB. Volume, fissures and subtly irregular colors come from indexed physical meshes and vertex colors rather than a new overlay shader. Photos are not repository assets.
- The existing `gampo-yonggul-exterior-city.glb`, `jeonchon-pine-grove-city.glb`, Gampo natural shoreline and East Sea wave code still run. New viewer selections are “Jeonchon Port exterior · Exposed bedrock” and “Jeonchon Port exterior · Rock texture close-up”. Marine movement, approaches and port rules are unchanged.

## Reproduction and validation

`extract-jeonchon-rock.py` → `extract-jeonchon-rock-terrain.ts` → `build-jeonchon-rock.py` → `pack-jeonchon-rock.mts`. Minimal geometry: `data/jeonchon-outer-rock.odbl.json`; places: `src/jeonchon-outer-rock-places.json`.

`JEONCHON_REGIONAL_ASSETS=assets node --test tests/jeonchon-outer-rock.test.mjs`: real regional GLBs, 1,142 rock rays and 667 edge rays. Sampled maxima or minima: rock rises at most 1.105 m above grade (not surveyed), at least 7.696 m vertically above the existing display water, 2.165 m horizontally from the coastline and 3.645 m from the existing Gampo cliff cut. The edge rises up to +0.02312 m and stays at least 0.747 m outside facility exclusion boundaries. Tests verify no new sea, breakwater, road or access nodes, three closed triangulated volumes and no overlap with nearby assets.

The real Chromium production build checked desktop, 390px, close-up and global return. The cave and grove still load their own GLBs. Deliberately omitting only the new GLB preserves the regional city and sea. Original teal terrain vertex colors and the existing detailed terrain boundary remain, so this is not a new rock floating above real seawater. Terrain rays confirm the ground above the existing water plane. Evidence: two actual Blender Cycles frames and WebGL captures.

[Batch 17 editable Blender source](../../../models/gyeongju-night-facilities-17.blend) · [Real Chromium at two widths](../../renders/jeonchon-rock-web-overview.jpg). Existing terrain may look teal, but contact for these three masses was verified at least 7.696 m above the existing water plane.
