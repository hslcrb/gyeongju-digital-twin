# Gampo beaches and natural shoreline

## Location and data

We distinguished three beaches in Gampo-eup, **Najeong Fine Sand Beach, Jeonchon Pine Grove Beach, and Oryu Goara Beach**, using the locations and characteristics given in the [Gyeongju Maritime Affairs and Fisheries beach guide](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=202&parm_bod_uid=80129&step=258), [Gyeongju City News beach guide](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1336&parm_bod_uid=192548&step=258), and [Gyeongju tourism’s Haeparang Trail guide](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4742). Separate terrain meshes mark the Songdaemal shore rocks and the Saryonggul and Danyonggul caves in Jeonchon at their actual locations.

The public shoreline and beaches use three coastline ways and three beach ways (Najeong `564995118`, Jeonchon `564995119`, Oryu `569372453`) © OpenStreetMap contributors / [ODbL 1.0](https://www.openstreetmap.org/copyright). The extraction covers 129.48–129.53°E and 35.779–35.844°N, with the same 129.211°E/35.832°N origin as the city model. Heights are interpolated from a [public Copernicus DEM GLO-30 tile](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N35_00_E129_00_DEM/Copernicus_DSM_COG_10_N35_00_E129_00_DEM.tif) and retain the project’s ×2 vertical scale. Clipping the OSM polygons produced working areas of 16,144 m² for Najeong, 20,153 m² for Jeonchon and 33,685 m² for Oryu. These are not official facility areas, surveyed depths, tide levels, geology, or precise cave sections.

## Meshes and rendering

- The physical OSM coastline separates land, beach and sea in each of the three detailed sectors. The western, northern and southern seams transition back to elevations from the existing 250 m overview DSM to meet surrounding terrain.
- A low beach profile is represented by separate triangle meshes for dry sand and wet sand by the water. The shallow strip used for wave effects and bright turquoise color stores distance to the mapped coast in a color attribute, while the sea stays a single mesh. Dune location and elevation or underwater structures were not observed. We do not claim to represent surveyed dunes or underwater rocks.
- Songdaemal has individual shore rocks and low exposed stone; Jeonchon has separate entrances to Saryonggul and Danyonggul and surrounding rock geometry. Only the cave entrances are approximated; there are no interior survey data.
- The Blender authoring scene uses the branch, bark and alpha-masked leaf meshes from the CC0 [Tevy Scots Pine](https://tevy.dev/models/scots-pine). It is a visual stand-in, not the exact species of Korean black pine or an inventory of individual trees. The web GLB omits these trees to avoid loading them twice and retains the existing citywide forest with leaf meshes.
- The final web GLB is 203,508 bytes, with 15 meshes and no external images. The Blender source separates the coast, water, pines, rocks and verification cameras into collections.

## Reproduction

```bash
curl -fL 'https://api.openstreetmap.org/api/0.6/map?bbox=129.48,35.779,129.53,35.844' -o raw/map-35.779.osm
curl -fL 'https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N35_00_E129_00_DEM/Copernicus_DSM_COG_10_N35_00_E129_00_DEM.tif' -o raw/dem.tif
python scripts/prepare-gampo-nature.py raw/map-35.779.osm raw/dem.tif data/gyeongju-scene.json.gz data/gampo-nature-shore.json.gz
node scripts/prepare-forest-blender-stock.mts raw/blender-stock
blender -b --python-exit-code 1 -P scripts/build-gampo-nature.py -- data/gampo-nature-shore.json.gz out/gampo-nature --pine-stock raw/blender-stock/pine.gltf --render
npx --no-install gltfpack -i out/gampo-nature/gampo-nature-coast.glb -o assets/gampo-nature-coast.glb -cc -vpf -vn 12 -kn -km -ke
node --test tests/gampo-nature.test.mts
```

OSM API source data can change with edits. The compressed derivative file reproduces the placement relative to the existing overview data. By decoding the actual GLB we confirmed that the boundaries, three locations, shallow-water colors, and rock meshes are present, the sea normals face up, and the web layer neither duplicates trees nor requests external assets.

## Verification renders

![Oryu Goara Beach ground and sunlight verified in an actual Blender render](../../renders/gampo-nature-oryu.jpg)

![Jeonchon Pine Grove Beach coastline and trees verified in an actual Blender render](../../renders/gampo-nature-jeonchon.jpg)

![Najeong Fine Sand Beach coastline verified in an actual Blender render](../../renders/gampo-nature-najeong.jpg)
