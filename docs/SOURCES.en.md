# Source data and build reproduction

| Source | Use and limitations |
| --- | --- |
| [Municipal GeoJSON derived from National Spatial Data Infrastructure Portal data](https://github.com/KnellBalm/kr-admin-geojson) | `SIG_CD=47130`. WGS84 derivative of the 2023-07-29 source release, generalized at 0.0005°. Maritime jurisdiction boundaries were not newly inferred. |
| [Copernicus DEM GLO-30](https://doi.org/10.5270/ESA-c5d3d65) · [Public distribution](https://registry.opendata.aws/copernicus-dem/) | Four 1° tiles at 35°/36°N and 128°/129°E. Source data at approximately 30m was resampled to 250m intervals for display. A DSM can include tree canopies and buildings. Elevation is exaggerated 2× for visualization only. |
| [Geofabrik South Korea OSM](https://download.geofabrik.de/asia/south-korea.html) · [OpenStreetMap copyright](https://www.openstreetmap.org/copyright) | 2026-11-23 21:21:17 UTC, replication sequence 4502. Regional roads and railways, building footprints and alleys in Hwangridan-gil, the Bomun Lake water polygon, and place locations. © OpenStreetMap contributors; underlying data under ODbL. The original PBF is not included. |
| [Gyeongju City Hwangridan-gil map](https://www.gyeongju.go.kr/hwangridan/images/gj_map_kor.pdf) · [Gyeongju City historic site descriptions](https://gyeongju.go.kr/tour/page.do?mnu_uid=4729) | Cross-checked routes, relationships between historic sites, and exterior features. Photos and PDFs were not republished as model textures. |
| [Korea Expressway Corporation toll plazas](https://ex.co.kr/portal/biz/bbs/layout8/selectBoardList.do?bbsId=BBSMSTR_000000000691) · [Toll plaza image data](https://www.data.go.kr/data/15108338/fileData.do) · [Press photo of exterior](https://www.kukinews.com/article/view/kuk202510280041) | Distinguished the Gyeongju toll plaza from Gyeongju IC. Used OSM toll plaza nodes and ramps and verified the tiled gateway outline. Did not reproduce dimensions or lane signs that could not be read from current photos. |

produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

## Rebuilding the source model and web assets from the same inputs

`data/gyeongju-scene.json.gz` is a working snapshot containing terrain samples, road alignments, building footprints, the city boundary, and a location list in one coordinate system. The app reads only the packed GLB, not this data directly. Place reference links and selections are listed in `scripts/places-source.json`. Using the working snapshot avoids downloading nationwide DEM/PBF files again.

```sh
npm ci
# Use Shapely 2.1.2 with the Python ABI used by Blender 4.3.2.
# Set BLENDER_VENDOR to the install path if it is outside the system path.
blender -b --factory-startup --python-exit-code 1 --python scripts/model.py -- data/gyeongju-scene.json.gz out --render
mkdir -p models
cp out/gyeongju.blend models/
npx --no-install gltfpack -i out/gyeongju.glb -o assets/gyeongju.glb -cc -vpf -vn 12 -kn -km
npm test
npm run build
```

To reacquire source data, pass the PBF and input directory to `scripts/extract-osm.py`. For `scripts/prepare.py <input-directory> <working-scene.json>`, provide `boundary.json` (the selected city/county/district Feature), `128.tif`, `129.tif`, `n128.tif`, `n129.tif`, `places.json`, and the extracted `transport.json`. If `details.json` is available with building and road coordinates from detailed OSM map API results, it is also used. Failed server responses are not treated as valid inputs. Source verification fingerprints are kept in a separate list.
