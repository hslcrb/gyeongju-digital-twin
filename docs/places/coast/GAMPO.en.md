# Gampo Harbor and Songdaemal coast detail

[Source](GAMPO.ko.md) · English · [日本語](GAMPO.ja.md)

The citywide model is unchanged. A separate Blender source and GLB cover about 2.38 km × 2.25 km around the existing Gampo Harbor location. This branch proposes assets only; it does not integrate the viewer or deploy to production.

## Coverage

| Feature | Implementation | Limit |
| --- | --- | --- |
| Land and water | Terrain cut to the actual map alignment along about 4.29 km of public OSM coastline and the harbor bay | Not tide, bathymetry, or nautical chart data |
| Elevation | Copernicus DSM resampled at 25 m instead of the citywide 250 m grid; road and render triangles coincide on that grid | Source resolution about 30 m; denser sampling does not improve source accuracy. May contain canopy and buildings |
| Breakwaters | Seven mapped polygons around Gampo and adjacent Cheoksa | Approximate heights and materials; no operations data |
| Roads | 247 clipped arterial, local, and service segments follow terrain | Widths and centerlines are visual aids, not actual lane marks or travel directions |
| Buildings | 63 mapped footprints, using floor counts when present | Approximate height, roof, and materials; no interiors or guessed unmapped footprints |
| Songdaemal Lighthouse | Public location, gabled roof and pagoda-like silhouette | Separate from harbor breakwater lights; approximate height, orientation, and cladding; no light characteristic, operations, or interior |

Map photos, videos, commercial map tiles, and operational data are not included. The verification render is from editable Blender geometry, not an on-site photo.

## Sources and rights

- [OpenStreetMap contributors / ODbL 1.0](https://www.openstreetmap.org/copyright). The [map API window](https://api.openstreetmap.org/api/0.6/map?bbox=129.487,35.794,129.516,35.817) was retrieved on 2026-11-26 KST. Selected features, source URL, and SHA-256 are in the separate ODbL snapshot data/gampo-osm.odbl.json.gz. External distribution needs map attribution and access to the snapshot under ODbL.
- [Copernicus DEM GLO-30 distribution](https://registry.opendata.aws/copernicus-dem/) · [license](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf). Samples from the E129/N35 tile plus source URL and SHA-256 are in data/gampo-dsm.json.gz. Kept separately to avoid mixing map data and licenses.
- [Gyeongju’s Gampo Harbor and Songdaemal guide](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4742) · [Songdaemal Lighthouse](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4862) · [Marine Education Portal exterior description](https://www.ilovesea.or.kr/culture/culturemap/detail.do?ca01code=160417200049). Used to cross-check names, location, and silhouette. Source photos and guide maps were not redistributed.

produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

## Rebuilding

```sh
npm ci
python -m pip install shapely==2.1.2
# 원본 XML과 GeoTIFF를 다시 구한 경우만 numpy, Pillow와 함께 실행:
# python scripts/prepare-gampo.py ../gampo-osm.xml ../gampo-dem.tif data
mkdir -p out/gampo
python scripts/geometry-gampo.py data out/gampo/geometry.json.gz
blender -b --factory-startup --python-exit-code 1 --python scripts/build-gampo.py -- out/gampo/geometry.json.gz out/gampo --render
cp out/gampo/gampo.blend models/
npx --no-install gltfpack -i out/gampo/gampo.glb -o assets/gampo.glb -cc -vpf -vn 12 -kn -km
npm test
```

With the existing snapshots, rebuilding the model itself requires no external server. The editable model was created in Blender 4.3.2. The web asset uses the existing Meshopt loading path, with no Draco dependency.

## Viewer integration contract

- Same origin as the global model: longitude 129.211°, latitude 35.832°. MX=111320×cos(35.832°), MY=111132. Blender: east +X, north +Y, up +Z, one unit per km. Three.js: east +X, north −Z, up +Y, 2× vertical exaggeration.
- Detail GLB bounds x 25..27.375 and z 1.75..4.0, including the existing Harbor button x=26.3714 z=2.9117. The detail scene edge is not a geographic boundary.
- Do not overlap the scenes, since rough regional elevations could hide the detail. Lazy-load detail only for this selected place through the same origin and authentication path; show the original elsewhere and in global view.
- Keep the original on authentication expiration or download failure. Prevent a late asset from covering another location after selection changes. Browser switching and Access are verified in the integration branch separately.

## Verification notes

An early render independently placed roads on interpolated DSM and some lines broke on slopes. Roads are now intersected with actual terrain triangles in the 25 m grid, and their heights calculated in that triangle plane. Rerendering from the same camera verified that main-road and coastal-road seams are continuous. We did not keep increasing a height offset.

- [Blender verification render](../../renders/previews/gampo-preview.jpg): 1400 × 1050 daylight, including part of the nearby Cheoksa breakwater.
- GLB: gltfpack 0.25.0, 263,024 B, 18 meshes, 32,653 triangles, zero external textures. SHA-256: 1237486e589131797c4772a4414dcada024904501498e5b1ae3bebf23d688933.
- Three.js GLTFLoader and MeshoptDecoder decoded the actual file and checked axes and bounds. Build and production browser paths are checked separately once the controller is integrated.
