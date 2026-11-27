# Gyeongju Baedong Samneung devlog · Three mounds and the Namsan pine grove

[Source](SAMNEUNG-EXTERIOR.ko.md) · English · [日本語](SAMNEUNG-EXTERIOR.ja.md)

![Actual Blender Cycles render of Baedong Samneung and the adjoining grove](../../renders/samneung-cycles-overview.jpg)

[Close-up in the grove](../../renders/samneung-pines.jpg) · [Actual mobile view](../../renders/samneung-browser-mobile.jpg) · [Distant view](../../renders/samneung-browser-far.jpg) · [Editable Blender source](../../../models/gyeongju-night-facilities-12.blend).

Three surviving circular mounds west of Gyeongju Namsan, three low granite offering tables visible in official front photos and part of the adjacent pine grove are editable Blender meshes. Adalla, Sindeok and Gyeongmyeong are traditional attributions, not confirmed occupants. Adjacent King Gyeongae's tomb, Samneung Valley statues, mound interiors, stone chambers, excavation marks, access operations and new paths are not included.

## Geography and sources

- The [Korea Heritage digital Baedong Samneung entry](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1333702190000&ctptUid=13898859675637300837) supplies the national designation description and surviving front and overview photos. [Gyeongju tourism's Samneung page](https://www.gyeongju.go.kr/tour/page.do?chaNo=3300&cmd=2&mnu_uid=4798) and [the city's grove and valley photos](https://www.gyeongju.go.kr/tour_bak/page.do?mnu_uid=2551) informed the public terrain shape and character of the grove.
- The [Korea Tourism Organization](https://english.visitkorea.or.kr/svc/contents/contentsView.do?vcontsId=78399) lists diameter and outer height from west to east as 18/5.4 m, 18/5.8 m and 16/4.5 m. These dimensions were used; centers inferred from aerial images, roundness and color are visual approximations rather than surveyed values.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. The model lies inside [Baedong Samneung 793392343](https://www.openstreetmap.org/way/793392343). [King Gyeongae's tomb 793392344](https://www.openstreetmap.org/way/793392344) is over 70 m beyond the work area and excluded. Existing public OSM paths were used only to avoid overlap with trees and mounds; no new route was added.
- Photos were compared with [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 (x225158–225160/y103121–103123). Neither photos nor tiles are embedded. The modeled grove covers roughly 5,475 m², x around -245 to -97 m and north-axis y -3884 to -3795 m. This is not the entire grove.

## Mesh and display

- Actual raycasts against the existing Copernicus DSM attach each mound's outer ring to the ground. Grass blends gradually and the underside is closed. Documented heights are relative to each mound's scene base; the regional DSM elevation system is unchanged. No general terrain removal or changes to other heritage models.
- There are 54 pine-like trees with trunks, curved branches and actual 3D needles, with 33 groups for distance handling. Species, positions and heights of individual trees were not surveyed. The distant bodies reuse the same root matrices and branch centers with persistent low-cost crowns, rather than replacing needles with opaque spheres or photo billboards.
- Only a successful Samneung GLB load excludes overlapping ESA vegetation within the small grove and clearing. Mask holes and the forest beyond are preserved. Failure applies no mask. Daereungwon, Oreung and King Gyeongae's tomb retain their separate original data.
- Quick travel: “Gyeongju Baedong Samneung · Exterior mounds” and “Gyeongju Baedong Samneung · Pine grove”.

## Reproduction and verification

`extract-samneung.py` (geography), `extract-samneung-terrain.ts` (decodes real project terrain GLB including Meshopt), `build-samneung-exterior.py` (Blender source and Cycles), `pack-samneung-keep-instances.mts` (web GLB). Placement data: `data/samneung-exterior.odbl.json`.

`SAMNEUNG_REGIONAL_GLB=assets/gyeongju.glb node --test tests/samneung-exterior.test.mjs` verifies 126 ground rays at the three actual GLB mound perimeters, enclosed undersides, root matching and ground contact for 54 plants, and ESA extents. Native Cycles produced overview, mound and canopy images. The browser checked the actual local release build on desktop and 390px, near and distant grove views, and return to the wide view. This was not a public web server or site-access validation.

The real 390px enabled and forced-block tests both showed 38,293 regional ESA instances. The sparse regional sample at that scale had no duplicates inside the mask; the screen confirmed mask readiness only after success. No ESA edits or over-broad exclusions. No new bright trail-like surface was added, preserving the original terrain.
