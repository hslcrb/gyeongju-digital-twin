# Yangnam fan-shaped columnar joints, Gyeongju: exposed rock

[Source](YANGNAM-COLUMNAR-FAN.ko.md) · English · [日本語](YANGNAM-COLUMNAR-FAN.ja.md)

This landscape model depicts the exposed fan at Eupcheon National Geopark. Seaward columns are real solids at varied inclinations, not lines on a flat surface or identical angled hexagonal rods. Cross-sections at both ends vary from four to eight sides, with pentagons and hexagons prevalent. Small fractures and a low base are included. Gray-brown weathering and dark wave-wet zones are distinct. Water depth, tides, routes and access conditions, and observatory or facility interiors and operations are not modeled.

## Evidence and limitations

- [Korea Heritage Service, Natural Monument 536, Yangnam Columnar Joint Cluster](https://heritage.go.kr/heri/cul/culSelectDetail.do?ccbaAsno=0005360000000&ccbaCpno=1363705360000&ccbaCtcd=37&ccbaKdcd=16&pageNo=1_1_1_0) and [Gyeongju heritage profile](https://www.gyeongju.go.kr/tour/page.do?chaNo=3889&cmd=2&mnu_uid=4799): nearly horizontal columns occur alongside fan-shaped exposure. Only the representative outcrop seen in photos was modeled, not an inventory of the full 1.7 km.
- The [city's observation-deck page](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=265&mnu_uid=4715), [Korea Tourism Organization aerial image](https://tong.visitkorea.or.kr/cms/resource/05/3083105_image2_1.png), and [National Geopark public video](https://www.youtube.com/watch?v=4sDuWBGi0xY) informed the outer fan curve, dark waterline of the outcrop, and column directions only. Original images and captures are not embedded in the uploads or materials.
- [Choi Jong-mun et al., 2011 fall joint geoscience conference, p. 235, public KIGAM document](https://data.kigam.re.kr/ieg/cmmn/downloadFile.do?fileName=Z1113230.PDF) reports the radial arrangement and prevalence of pentagonal and hexagonal sections at EC-2. The published EC-2 reference coordinate is 35.686088889, 129.475302778, a study point rather than an OSM polygon vertex, model edge or anchor.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright); [main outcrop 1210815300](https://www.openstreetmap.org/way/1210815300), [adjacent north outcrop 1210831785](https://www.openstreetmap.org/way/1210831785), [public coastline 1322778692](https://www.openstreetmap.org/way/1322778692), [public overlook node 2478562998](https://www.openstreetmap.org/node/2478562998). The anchor is inside the outcrop polygon. Angles, column lengths and widths, elevations and scope are visual approximations. The neighboring northern rocks are kept low using the OSM outline. No per-column field survey was applied.

## Placement

- Georeferenced placement: `yangnam-columnar-fan-city.blend` / `yangnam-columnar-fan-city.glb`, 1 world unit = 1 km, x east, y up, −z north, anchor `[23.8182403429,.001,16.2302603792]`; see `yangnam-columnar-fan-placement.json`. Local editable `yangnam-columnar-fan.blend` has a separate Cycles collection for static foam, visual water and lighting excluded from export.
- The coarse DSM in `gyeongju.glb` covers what photographs show as water and exposed rock with a smooth slope roughly 8.5 m high. Only when the new GLB loads, apply `[23.6812403429,16.0665603792,24.0452403429,16.3585603792]` to `경주시_전역_·_Copernicus_DSM` in the outcrop area. The outer seam matches actual deployed regional GLB triangles; inland terrain remains unchanged. No cuts were made to the original sea or roads. Original water visible below the model is a visual cut, not bathymetry.
- Rebuild with `python extract-yangnam-yard.py public-osm.xml outcrop.json`, `node extract-yangnam-regional-dsm.ts assets/gyeongju.glb packed-terrain.json`, `blender -b --python-exit-code 1 --python build-yangnam-fan.py -- outcrop.json packed-terrain.json out`, and `gltfpack -i out/yangnam-columnar-fan-city-raw.glb -o out/yangnam-columnar-fan-city.glb -cc -kn -ke -noq`. If needed, set `YANGNAM_REPO` to the project directory containing Three.js for the Node script.
- Native Blender QA checks closed cross-sections, actual radial direction and inclination, land preservation, and the visual cut below sea level. Three.js GLTFLoader + MeshoptDecoder reopen the final asset and base to recheck seam heights and the terrain/water relationship. Mesh seam error is not field shape error.

[Yangnam scene in the editable Blender bundle](../../../models/gyeongju-night-facilities-05.blend)

![Cycles render of the fan from the Yangnam shore](../../renders/yangnam-columnar-fan-oblique.jpg)
![Blender render showing polygonal sections and radial columns](../../renders/yangnam-columnar-fan-cross-sections.jpg)

The input geometry and visual terrain are documented in the [public OSM outcrop extract](../../../data/yangnam-outcrop.odbl.json), [regional DSM seam extract](../../../data/yangnam-reference-dsm.json), and [axis and section verification data](../../../data/yangnam-columnar-fan-axes.json.gz). This is neither a full rock survey nor an underwater model.
