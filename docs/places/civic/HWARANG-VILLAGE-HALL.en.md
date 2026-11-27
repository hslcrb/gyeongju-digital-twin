# Hwarang Village · Hwarang Exhibition Hall exterior

[Source](HWARANG-VILLAGE-HALL.ko.md) · English · [日本語](HWARANG-VILLAGE-HALL.ja.md)

This models only **No. 5, the Hwarang Exhibition Hall**, on the city's [site plan](https://www.gyeongju.go.kr/hwarang/page.do?mnu_uid=2010), using features confirmed in [municipal exterior photos](https://www.gyeongju.go.kr/hwarang/page.do?mnu_uid=1946) and a [public Korea Tourism Organization photo](https://tong.visitkorea.or.kr/cms/resource/86/3501286_image2_1.jpg). Rooms beyond the door, galleries, performance venue, accommodation, visitors and nearby homes were not modeled. Visible doors do not provide actual or virtual access.

## Siting and dimensions

- © OpenStreetMap contributors / [ODbL 1.0](https://www.openstreetmap.org/copyright). The hall marker [8198918389](https://www.openstreetmap.org/node/8198918389), Hwarang Village area 1167349086 and visitor approach [971088526](https://www.openstreetmap.org/way/971088526) were cross-checked. OSM had no building outline. No polygon was found in the small target area of the 2026-11-18 Overture building layer either.
- Georeferenced zoom-18 [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) was used to digitize the visible rectangular rear section, curved east roof, rooftop walking pattern and eastern paved plaza perimeter near the OSM marker. Imagery and photos were downloaded for review only, not included on the web or in Blender. Calculated projected roof area is 3,170.85 m², not measured area, height or construction drawings. The rooftop hanok and exterior wall heights and thicknesses are photo-based approximations.
- [Copernicus DEM GLO-30](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N35_00_E129_00_DEM/Copernicus_DSM_COG_10_N35_00_E129_00_DEM.tif) was aligned to the project origin and height scale. The nearly level public plaza is a constrained visual approximation because the 30 m DEM cannot resolve it. The web-coordinate terrain replacement is **[-2.981,-3.248,-2.863,-3.143]** and meets the regional DSM along its outer edge. No existing roads or facilities are hidden.

## Authored meshes

The circular masonry wall is made of volumetric stones with offset joints rather than a flat surface or image. Upper crenellations, small dark wall openings, red round columns, timber beams and rafters, curved tiled canopy, opaque glass and signs, rooftop walking slabs, and two pavilion roofs are separately editable. Openings show only the photographed exterior and do not lead to interiors. In the first review a camera went under the regional terrain and lost its view. Checking the actual public plaza elevation in the same scene gave the corrected camera height.

## Reproduction and validation

Saved reduced data includes pixel coordinates, tile origins and imagery hashes to recover the boundary. The building outline and plaza do not use dimensions from the pictorial site guide.

```bash
curl -fL 'https://api.openstreetmap.org/api/0.6/map?bbox=129.172,35.854,129.185,35.867' -o raw/hwarang.osm
curl -fL 'https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N35_00_E129_00_DEM/Copernicus_DSM_COG_10_N35_00_E129_00_DEM.tif' -o raw/copernicus-N35.tif
python scripts/reference-ortho.py
python scripts/prepare-hwarang-village.py raw/hwarang.osm raw/copernicus-N35.tif data/gyeongju-scene.json.gz raw/esri-18.jpg data/hwarang-village-layout.odbl.json
blender -b --python-exit-code 1 -P scripts/build-hwarang-village-hall.py -- data/hwarang-village-layout.odbl.json data/gyeongju-scene.json.gz out/hwarang --render
npx --no-install gltfpack -i out/hwarang/hwarang-village-hall-raw.glb -o assets/hwarang-village-hall.glb -cc -vpf -vp 22 -vn 12 -kn -km -ke
node --test tests/hwarang-village.test.mts
```

Uses Shapely 2.1 and Pillow. Set BLENDER_VENDOR to locate Shapely from Blender's Python. With Noto Sans CJK installed, exterior lettering converts to meshes; the font file is not transferred. The actual Meshopt GLB verified detailed terrain bounds, separate plaza and upper covering, and distinct columns, tiles and walls. Cycles rendered the entrance, building/terrain context and tiled canopy.

[Hwarang Exhibition Hall in the editable source](../../../models/gyeongju-night-facilities-04.blend)

![Blender Cycles exterior of the public entrance](../../renders/hwarang-hall-entrance.jpg)
![Blender Cycles view of the hall with surrounding terrain](../../renders/hwarang-hall-context.jpg)
![Blender Cycles detail of the tiled canopy and front columns](../../renders/hwarang-hall-canopy.jpg)

The [separate mobile Chromium check](../../renders/hwarang-browser-mobile.jpg) compared the scene in the real viewer with the regional DSM. Other background facilities were restricted; the screenshot does not measure real device performance.
