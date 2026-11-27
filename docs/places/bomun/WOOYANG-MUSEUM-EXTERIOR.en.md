# Wooyang Museum public frontage · 484-7 Bomun-ro

[Source](WOOYANG-MUSEUM-EXTERIOR.ko.md) · English · [日本語](WOOYANG-MUSEUM-EXTERIOR.ja.md)

The public approach of the Bomun resort museum is recognizable by pale stone wall, alternating low and high metal skylight roofs, and curved dark stone entry volume with glass. Only the entrance area where the beige frontage, dark stone, wide low entry and different-height silver roofs read together is included. Operations areas, interiors, art or sculpture, café signage and logos, the Hilton and other buildings are excluded.

## Public evidence and identification

| Source | What was used |
|---|---|
| [Museum’s official introduction](https://wooyangmuseum.org/introduction), [official overview photograph](https://cdn.imweb.me/thumbnail/20250812/f1d5602a1585d.jpg) | **484-7 Bomun-ro, Gyeongju (370 Sinpyeong-dong)**; pale stone expanse, staggered metal roof rows, light flat cap, dark curved section and entry paving. Not used as textures. |
| [Federation of Korean Cultural Centers, frontal view](https://ncms.nculture.org/exotic-museums/story/8753) | Dark stone panels under the curve, lower glass, pale vertical columns and flat canopy. Temporary posters and artwork were excluded. |
| [Gyeongju Cultural Tourism](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4723) | Confirms name and publicly listed address. |
| [OSM way 639679245](https://www.openstreetmap.org/way/639679245), [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) | Roof directions, recessed entry and curve checked against z18 aerial and outline. Roof dimensions are not measurements derived from image pixel spacing. Separation from representative nearby OSM service-road alignment was checked. |

Some same-address POIs appear about 190 m south; they do not match the main building in aerial images. We prioritized the OSM building and aerial imagery matching the official overview. The new WGS84 target is **129.2858428440 E, 35.8414299478 N**. OSM does not replace survey or cadastre.

## Reconstruction criteria

* Four low and four high asymmetric roof rows are separate closed meshes. Long seams use continuous strips rather than subdividing each into wall-like segments. Zinc-colored metal, gray-brown stone, charcoal panels and teal glazing have different roughness and reflection, without colored light or photo textures.
* Stone joints, caps, vertical frames and columns, pale flat canopy, door glazing and handles, and a low polygonal skylight are modeled only as visible from outside. Joint counts, door divisions, reflection color and roof heights are proportional estimates. Only the two roofs linked to the frontage have simple closed shells, avoiding clipped appearance or apparent merging from high views. Rear interiors, equipment and circulation are absent. Glass is opaque to the interior.
* Only narrow entry paving was added. We extracted the triangles actually rendered from the regional DSM and placed each corner about 7.5 cm above its interpolated surface. No roadway or public water was covered and no sculptures were removed.
* The GLB uses standard origin **129.211 E / 35.832 N**, X east, Y up, Z south, km. It follows display coordinates from the regional DSM (editable Z=0 at world display Y 208.64 m), not real elevation or threshold heights. The source keeps meter coordinates along the museum axes.
* Roads, lake, trees and regional GLB remain. The project has no existing museum proxy, so none is masked. The separate wooyang-museum-exterior.glb is not another resort attraction. The shortcut in src/wooyang-museum-places.json appears once regional and detailed GLBs load.

## Files and verification

* models/wooyang-museum-exterior.blend is editable in meters; assets/wooyang-museum-exterior.glb is world-positioned Meshopt. No source photos or photo-derived textures are stored.
* GYEONGJU_PROJECT_ASSETS=/path/to/gyeongju/assets node --test tests/wooyang-museum-exterior.test.mjs compares actual GLTFLoader/Meshopt decoding, ground samples, road and water separation, OSM service-road minimum distance, nearby public facilities, trees, Bomun Lake edge and entry camera rays. Retest when the operational regional assets change. Actual source GLBs were tested in a development copy; Cloudflare production was not changed or checked.

    node scripts/extract-wooyang-museum-ground.ts assets/gyeongju.glb data/wooyang-museum-ground.json
    blender -b --python-exit-code 1 -P scripts/build-wooyang-museum-exterior.py
    gltfpack -i out/wooyang-museum-exterior.raw.glb -o assets/wooyang-museum-exterior.glb -c -kn -km -ke -vpf -vp 20
    blender -b out/wooyang-museum-exterior.blend --python-exit-code 1 -P scripts/render-wooyang-museum-exterior.py

* [Public frontage Cycles](../../renders/wooyang-museum-front-cycles.jpg) · [Metal roofs and curved entry Cycles](../../renders/wooyang-museum-roof-cycles.jpg). Both use the original DSM. A neutral auxiliary road from OSM is for review only, not a photo backdrop. Chromium mobile and desktop separately loaded actual regional and new GLBs together.

Map geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. Aerial and frontage photography was consulted, not redistributed.
