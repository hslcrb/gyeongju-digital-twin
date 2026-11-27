# Gyeongju Tongiljeon: today’s main hall front and forecourt

[Source](TONGILJEON-EXTERIOR.ko.md) · English · [日本語](TONGILJEON-EXTERIOR.ja.md)

This commemorative hall was built in 1977 at 6 Chilburam-gil on the slopes of Namsan. It does not reconstruct a Silla-era building, academy, or temple. The city’s public front photos show the dark tiled hip-and-gable roof, six light ochre round pillars and five bays, dark central bay and light outer bays, low granite base and central steps, and stone paving between lawns. The galleries at either side are limited to the visible portions that frame the hall and extend toward the edges. No exhibition rooms, portraits, historical murals, rooms, rear circulation, operable doors, access-control structures, pond, or surrounding gardens are included.

| Source | Verified features | Model approximations |
|---|---|---|
| [City tourism overview](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4865), [public front photo](https://search.gyeongju.go.kr/tour/page.do?mnu_uid=3408), [Academy of Korean Studies](https://dh.aks.ac.kr/Encyves/wiki/index.php/%EA%B2%BD%EC%A3%BC_%ED%86%B5%EC%9D%BC%EC%A0%84) | History of the surviving hall; visible front base, galleries, lawn, and plaque | Height, tile channel curvature, timber tone, paving divisions, base stonework, and joints are visual approximations. The plaque lettering was extruded from a font, not copied from a photo. |
| [OSM main hall 712571649](https://www.openstreetmap.org/way/712571649), [gallery 712571654](https://www.openstreetmap.org/way/712571654), [central paved axis 712571648](https://www.openstreetmap.org/way/712571648), [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) | Center, orientation, rectangular hall, galleries, and short frontal paving compared with aerial imagery at z18 | The roughly 21×17 m OSM outline is not a survey measurement. Photos informed the eave overhang and edges of the visible area. © OpenStreetMap contributors. |

Source photos and aerial images were references for rotation, width, and color only. Neither photos nor maps are embedded as textures. Unseen depths and current site conditions are not assumed.

## City terrain, verification, and integration

- Center WGS84 latitude **35.79849180**, longitude **129.23878745**. Relative to the Gyeongju origin it is 2505.03 m east and -3725.94 m north (3725.94 m south). The original DSM visual height is 212.9297 m; the visual ground under the main-hall base is 212.0297 m. Both use the project’s 2× terrain scale, not measured altitude.
- The existing regional DSM slopes enough to hide one side of a hall placed directly on it. The editable `Tongiljeon_DSM_PhysicalInset` approximates the low terrace and narrow forecourt visible in photos and rejoins original DSM sample heights on all four outer edges. It is not a legal boundary, and Namsan outside it is retained. The regional DSM hides the metrics `terrainCutKm` rectangle only while the replacement terrain mesh is loaded. Flight terrain samples also prioritize this Tongiljeon mesh over the default DSM.
- Place key `tongiljeon`, focus node `tongiljeon-focus`, viewer asset `assets/tongiljeon-exterior.glb`, editable Blender source `out/native/tongiljeon-exterior.blend`. The object can be merged into the consolidated city Blender file. Source name searches found no existing hall-specific proxy overlapping the public facade or court.
- `node --test tests/tongiljeon-exterior.test.mts` checks Three.js Meshopt loading, coordinates, nodes, all four boundary heights against the shipped regional DSM, terrace and court heights, main meshes, and tiled roof width. For a separate workspace, point `TONGILJEON_PROJECT_TERRAIN` to the deployed `gyeongju.glb`.
- To rebuild the plaque lettering, subset the system Noto Serif CJK Bold (not shipped in the asset) with `pyftsubset /usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc --font-number=1 --text=統一殿 --output-file=plaque.otf` and pass the result as `--plaque-font` to the Blender builder. Only converted letter meshes appear in the distributed model.

| Main hall front | Forecourt and galleries |
|---|---|
| ![Tongiljeon front work render](../../renders/tongiljeon-facade.jpg) | ![Tongiljeon elevated side work render](../../renders/tongiljeon-courtyard.jpg) |
