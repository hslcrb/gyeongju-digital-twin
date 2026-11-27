# Songhwa Library public exterior · B20

[Source](SONGHWA-LIBRARY.ko.md) · English · [日本語](SONGHWA-LIBRARY.ja.md)

**Songhwa Library**, at 472-9 Taejong-ro, Chunghyo-dong, Gyeongju, is the Chunghyo branch of the Gyeongju municipal library system. It is not the central library in Hwangseong-dong. Oedong Library was considered first, but its verified front photo predates the 2026 facade improvement notice and was not used as evidence of the current exterior.

## Public references and modeling

- The [official city public library list](https://gyeongju.go.kr/area/page.do?mnu_uid=4403), [Songhwa Library address in the municipal library site](https://library.gyeongju.go.kr/?page_id=intro_05_04), and [official report on the 2025 reopening](https://gyeongju.go.kr/news/page.do?mnu_uid=1336&parm_bod_uid=296699&step=258) confirm the official name and location.
- We compared the [2025 overview photo supplied by Gyeongju](https://www.nocutnews.co.kr/news/6338071) with public reopening photos. Those show pale cladding with a teal grid, a low ochre projection, curved glazing with a yellow horizontal band opposite it, and cylindrical columns, a short canopy, and a low name wall. Windows and doors are opaque exterior-only meshes. Heights, member thickness, and precise detail placement are photo-derived approximations, not measurements.
- [OSM way 892643377](https://www.openstreetmap.org/way/892643377) and Esri World Imagery z18 corroborated the irregular footprint and front orientation. © OpenStreetMap contributors. No source photos or aerial tiles are included.
- No rooms or routes beyond the entrance, library-user or operational information, event decoration, sculptures, institutional logos, or neighboring buildings were modeled. Only the Korean name ‘송화도서관’ appears as editable mesh lettering.

## Relationship to the existing world

The facade reference is WGS84 [35.8420322, 129.1815251], in the Gyeongju world x/z plane at (-2.660146326456, –1.114898450400). The y value was raycast directly against the Copernicus DSM in gyeongju.glb; it is a project height and not real-world elevation. Both exterior shells meet the existing ground. Photo-like shallow paving is limited to 13.42×5.99 m directly in front of the entrance. No terrain replacement inset or cut, new road or plaza link, or path through the forest was added. Checks against the central library, Seocheon layer, and existing roads showed no overlap here. The current 24 m ESA canopy pack has no virtual roots on this compact exterior or its attached paving, so it needs no forest mask.

The repository includes an editable world Blender file, optimized Meshopt GLB, two actual 1450×960 Cycles renders, placement JSON, and verification scripts. Existing regional ground is present in renders solely for visual context.

Verification: 169,616-byte GLB, 47 editable meshes, 14,443 triangles. The base sits about 0.160 m below existing ground at 364 points. The 122 paving samples range from −0.022 to +.042 m. Checks included six roof rays, eight closed-facade rays, and seven rays on the curved glazing. Zero of 125 nearby virtual canopy roots intersect the exterior or paving.

[Front Cycles view](../../renders/songhwa-library-facade.jpg) · [Curved shell Cycles view](../../renders/songhwa-library-curve.jpg) · [Editable Blender](../../../models/songhwa-library-exterior-city.blend)

Run `node tests/verify-songhwa.mjs` and `node tests/verify-songhwa-forest.mts` to recheck bases, material boundaries, surrounding roads, and existing tree samples.
