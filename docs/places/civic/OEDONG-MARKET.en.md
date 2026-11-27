# Oedong Public Market · round roof cap and white fabric canopy

[Source](OEDONG-MARKET.ko.md) · English · [日本語](OEDONG-MARKET.ja.md)

At Oedong Public Market, **8-6 Ipsilsijang-gil, Oedong-eup, Gyeongju**, the Blender meshes model the central white fabric roof visible since completion in 2023, the irregular eave, exposed trusses and round columns seen from the south street, and the round roof layered above. This is distinct from Bulguksa Shopping Market, Gampo Public Market, Gimhae Oedong Market, and the adjacent community center. The model is a **partial exterior of one landmark roof**, not the whole market.

## Verified features and modeling estimates

- The Oedong Market row in the [National Traditional Market Standard Dataset](https://www.data.go.kr/data/15012894/standard.do) confirms the address and representative coordinates (35.71460009, 129.3257078). This is an address point, not the canopy’s center or corner.
- The site photos in the [city completion announcement](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1336&parm_bod_uid=255464&step=258) confirm the white canopy, rising round cap, stepped front edge with projections and recesses, and relationship between repeated triangular frontal trusses and round columns. The [city pre-completion announcement](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1336&parm_bod_uid=255037&step=258) image is a **design aerial rendering**. It was only used to locate the cluster, not as proof of installation.
- Roof placement is an approximation from the high-contrast outline and adjacent buildings in Esri World Imagery z18 [center tile](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103196/225244). The round arrangement and southern bend are visible from above. [OSM 240074098](https://www.openstreetmap.org/way/240074098) and [OSM 240074095](https://www.openstreetmap.org/way/240074095) align the model to public streets including Ipsilsijang-gil. No reliable OSM building way was found for this roof in the snapshot, so `osmWay` is empty in the documentation and metadata.
- Heights, eave sections, repeated-member spacing, joints, and interior support counts are visual approximations from public photos and existing terrain, not technical drawings, survey values, construction specifications, or access routes. Only visible underside structure is modeled; no passages, stalls, ventilation, utilities, adjacent community center or parking shell, event people, banners, vehicles, logos, or source photo pixels are included.

## Modeling and placement

- The western point of the front eave is the origin, with local x following the observed eave. Maximum roof-plan spans of 42.07 m in x and about 32.67 m in y are visual approximations fitted to aerial control points. The placement JSON records the world origin, rotation, and two camera positions.
- The 0.18 m thick upper and lower curves, opaque front truss, round cap, bands, and exposed columns are independent meshes. Materials provide color without textures. The photographed cap height is not surveyed; its top vertices in the GLB sit about 2.1 m above the membrane immediately underneath.
- Only the original regional Copernicus DSM from gyeongju.glb is used; eight column footings extend 0.16 m below it. This is a **regional DSM height in the project**, not sea-level elevation. Existing ground, roads, and canopy were not cut, and no passages or walking surfaces were added. The editable world .blend and GLB contain no duplicate context terrain. Only the studio .blend uses a piece of DSM for review. Both JPEGs are actual Cycles renders of the partial roof model.

## Verification

Three decodes the final packed GLB for checks of footing vertices against the DSM, column cap contact at the lower plate, seven upper/lower membrane samples, four points on the raised cap, eight points along the open recessed eave, and overlap with existing ground and road surfaces. ESA virtual forest instances are checked separately in the same place. Reopening Blender verifies editable transforms, actual mesh content, and the absence of lamps, cameras, and duplicated terrain. If newer deployment road tiles extend beyond the snapshot, the same tests can be run against them.

[Actual Cycles membrane view](../../renders/oedong-market-canopy.jpg) · [Actual Cycles round cap view](../../renders/oedong-market-lantern.jpg) · [Editable world-coordinate Blender](../../../models/oedong-market-exterior-city.blend).
