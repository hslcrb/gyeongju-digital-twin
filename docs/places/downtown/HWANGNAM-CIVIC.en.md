# Hwangnam-dong Administrative Welfare Center exterior · B15

[Source](HWANGNAM-CIVIC.ko.md) · English · [日本語](HWANGNAM-CIVIC.ja.md)

The **new civic office completed in 2024** at 47 Cheomseong-ro, Gyeongju (172-1 Sajeong-dong), is modeled as a public exterior seen from the road to the south. It is separate from City Hall, Seorabeol Cultural Center, the post office and Hwangnidan-gil storefronts.

## Scope

- The long, tall L-shaped main wing, lower right wing, curved gray tiled roofs, pale wood columns on the second floor, white railings, glazing and door frames, lilac-gray stone panels and low red forecourt are distinct.
- Roof tiles and ridge caps are volumetric meshes. Doors and windows are opaque surfaces, and the building is closed. Ornament not confirmed in public photos, temporary banners and official sign lettering, offices, circulation, operations and parking stripes are not reproduced. Roof height, width and tile spacing are inferred from photo proportions, not surveyed.

## Evidence and ground contact

- [City announcement of construction completion](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1336&parm_bod_uid=281709&step=258): new 2024 office, two stories, total area of 715 m² per the city's release, and lot number. This area was not used as the modeled footprint.
- [Gyeongju's 2024 city magazine and official aerial photo](https://www.gyeongju.go.kr/webzine/GJstory/vol161/html/post/3749.html): L-shaped main wing, lower right wing, tile and framing, public forecourt. Original pixels and textures were not included.
- [City directions](https://www.gyeongju.go.kr/village/hwangnam/page.do?mnu_uid=725): WGS84 pin [35.8332749, 129.205427]. [OSM road](https://www.openstreetmap.org/way/42433943), [north alley](https://www.openstreetmap.org/way/42433945) and [west alley](https://www.openstreetmap.org/way/912631934): surrounding network. OSM has no footprint for the new office, so no OSM ID was invented. Esri World Imagery z19 was used only for surrounding blocks and boundaries, with no assumption it was taken at the same time as the official photo. OSM data © OpenStreetMap contributors.
- Node origin WGS84 [35.83328645375593, 129.20540124177933], Gyeongju world coordinates in km [-0.5052948818642329, 0.06868326077885145, -0.14296617880332866]. The y value comes from a raycast against the terrainland mesh in city-detail.glb, not a site survey. The hierarchy separates local meter geometry from the world-kilometer transform to preserve small roof tiles.
- Vertical comparison of 4,087 samples against current city-detail façades/roofs and stores, City Hall, the cultural center and post office found no overlaps. The two road GLBs also have zero intersections with the forecourt. No new cut, proxy mask or terrain adjustment is required. The app displays the detailed office only when city-detail is active, matching the ground-contact check, and preserves the old scene if the city layer fails.

## Validation and artifacts

- Three.js GLTFLoader/MeshoptDecoder: 48 meshes, 113,186 triangles, zero external images. The 250 foundation samples sit 0.160 m below active terrain; 293 forecourt samples were checked at roughly 0.041 m above it. Separate rays verified ridges on all four roofs. All eight south façade rays hit opaque surfaces.
- The world-coordinate GLB and editable .blend include only the new building envelope. Road, neighboring city and existing terrain are render backgrounds only in the studio .blend. Both 1450 × 960 stills are actual Blender Cycles renders of the same new geometry.
- Reproduction: use sample.mjs to raycast against the current city-detail.glb and road surfaces, then Blender build.py, then gltfpack with -cc -kn -ke -vpf -vn 12. verify.mjs validates the GLB and placement JSON; verify.py validates the world .blend.

[Batch 15 editable source](../../../models/gyeongju-night-facilities-15.blend). The web viewer only shows the detailed new office once the existing city detail terrain is loaded. No non-public site information, City Hall main building or operational details were added.

![New Hwangnam-dong civic office in the actual viewer](../../renders/hwangnam-civic-browser.jpg)
