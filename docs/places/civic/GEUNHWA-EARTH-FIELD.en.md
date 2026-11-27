# Geunhwa Girls’ Middle School: verified part of the dirt athletic field

[Source](GEUNHWA-EARTH-FIELD.ko.md) · English · [日本語](GEUNHWA-EARTH-FIELD.ja.md)

[Gyeongju’s public disaster and safety list](https://www.gyeongju.go.kr/rainfall/page.do?mnu_uid=2232) confirms the school’s athletic field at 55 Seungsam 2-gil. We stitched adjacent [public Esri aerial tiles](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206111/450344) in the same coordinate system and sampled the interior of the brown field visible to the north. Its color is consistent with exposed earth, but its measured material and construction date are unknown. Pixel positions and map projection are documented in the data. Neither the source imagery nor school operations data are distributed.

The existing main building follows a shared site anchor based on the public-facing frontage; its real orientation and dimensions are approximate. Showing the entire apparent field would overlap the current building and forecourt by **about 1,458 m²**. We therefore added only the non-overlapping northern dirt-colored interior, **about 914 m²**, as a separate Blender mesh. No full field, outline, running track, goals, basketball court, or access routes were added.

We checked nine actual compressed GLBs, including regional and local terrain, the school, and northeast roads. The nearest existing building mesh is **7.72 m** away and the nearest road is **46.35 m** away, with 0 m² of overlap in either case. These are measurements in the simulation, not actual boundaries or access distances.

The surface follows the existing continuous terrain triangles with a 17 mm offset, blending into the existing terrain color at the edges. Terrain, school, and roads were unchanged. The displayed terrain spans roughly 8.33 m of elevation here; this does not reproduce actual field flatness or surveyed grades. The overlay is not shown if a source hash changes or if the matching continuous terrain is not displayed.

![Existing school and terrain](../../renders/geunhwa-earth-field-before.jpg)
![Verified portion of northern dirt surface from the same view](../../renders/geunhwa-earth-field-after.jpg)

The Cycles review compares identical camera views made with actual original triangles. The actual compressed GLB is a single mesh with 297 triangles and no texture. Over 3,200 GLB ray samples verified a 13–21 mm separation above the existing continuous terrain.

    python scripts/derive-geunhwa-earth-field.py data/geunhwa-earth-field.json
    node scripts/inspect-geunhwa-earth-field.ts assets out/geunhwa-yard-context.json
    BLENDER_VENDOR=/path/to/shapely blender -b --python-exit-code 1 -P scripts/build-geunhwa-earth-field.py -- data/geunhwa-earth-field.json out/geunhwa-yard-context.json out
    npx --no-install gltfpack -i out/geunhwa-earth-field-raw.glb -o assets/geunhwa-earth-field.glb -cc -kn -km -ke -vpf -vp 16 -vn 12 -vc 12
    node --test tests/geunhwa-earth-field.test.mts
