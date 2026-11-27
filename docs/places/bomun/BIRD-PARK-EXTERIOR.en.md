# Gyeongju Bird Park exterior · B17

[Source](BIRD-PARK-EXTERIOR.ko.md) · English · [日本語](BIRD-PARK-EXTERIOR.ja.md)

The model covers the public front elevation and roof of **Gyeongju Bird Park** at 74-14 Bomun-ro, Bukgun-dong, Gyeongju, North Gyeongsang Province. It leaves the Donggung Botanical Garden’s main and second halls at the same address unchanged, along with the separate historic site Donggung Palace and Wolji Pond.

## Implementation and references

- We compared the [city tourism front photo](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4728), [front view in a second city tourism article](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4671), and the [official Donggungwon introduction](https://gyeongju.go.kr/epg/portal/page.do?menuId=520). Visible features include the rounded teal glass-like facade, silver frame, low gray canopy with sloping orange supports, and sculptural white quills. Only the public name appears in lettering; official marks, animals, animal statues, and event displays were not reproduced.
- The model uses the northeast facade’s rounded cap, broad pale roof, and curved teal band common to the [OSM 1005942361](https://www.openstreetmap.org/way/1005942361) outline and Esri World Imagery z18. OSM data © OpenStreetMap contributors. No source photos or aerial imagery are included. Building quantities, precise vertical dimensions, and the separate quill members are approximations from visible outlines, not physical survey measurements.
- Roof, windows, and closed entrance areas are opaque surfaces. The rear elevation, remaining building arrangement, interiors, animals, husbandry areas, operations, and access routes were not modeled. The forecourt adds only the small photographed red paving patch immediately in front of the facade, draped on the terrain; no neighboring paths or facilities were generated.

## Placement and verification

- Reference near the public front: WGS84 [35.849722029449, 129.262010604143], world origin in km [4.603770368060, .157207681604, −1.969484576685]; projected heading 119.111°. Reference y comes from the project’s Gyeongju GLB Copernicus DSM, not a measured site elevation. The existing coordinate system and regional DSM were retained.
- The Bird Park OSM outline is about 126.51 m from the garden's second hall (1005942367) and 189.62 m from its main hall (1005942369). There were zero sampled overlaps with other facilities in the current regional mesh. No new proxy mask, terrain or road cut, or clipping was added.
- Three.js GLTFLoader and MeshoptDecoder loaded 37 meshes, 40,937 triangles, and zero source image resources. Against the existing terrain, 185 base, quill, and support samples measured −.160 to −.125 m; 270 photographed forecourt samples measured −.022 to +.045 m. Six roof samples and eight frontal rays hitting the opaque exterior were checked separately.
- Includes a world-placement .blend, separate studio .blend, optimized GLB (469,972 B), two actual Cycles renders (1450×960), placement JSON, and test logs. Only the studio file includes existing regional terrain for render context.

[Round 17 editable Blender source](../../../models/gyeongju-night-facilities-17.blend). The regular web view sits slightly higher than the low reference photo so both the glass and roof can be seen. The white sculpture has its own viewpoint.

![Blender Cycles exterior render of Bird Park, distinct from the Donggung Botanical Garden](../../renders/gyeongju-birdpark-facade.jpg)
