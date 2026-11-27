# Four public galleries at Gyeongju National Museum

[Source](GYEONGJU-MUSEUM-EXTERIOR.ko.md) · English · [日本語](GYEONGJU-MUSEUM-EXTERIOR.ja.md)

The existing marker at 186 Iljeong-ro now has four public exteriors: the **Silla History Gallery, Special Exhibition Gallery, Silla Art Gallery and Wolji Gallery**. The [museum's official facilities guide and public photos](https://gyeongju.museum.go.kr/kor/html/sub01/010401.html) were the reference for siting and comparing each building. The library, children's museum, collection storage, bell pavilion and Sumukdang are separate and outside this release.

| Scene | Public evidence and modeled components |
| --- | --- |
| Silla History Gallery | [OSM 477216516](https://www.openstreetmap.org/way/477216516). Broad shallow roof, pale plinth and colonnade, setback upper windows, stairs and railing meshes. |
| Special Exhibition Gallery | [OSM 477216519](https://www.openstreetmap.org/way/477216519). Low stone façade, roof frame and tile channels, columns and entry. |
| Silla Art Gallery | [OSM 477216515](https://www.openstreetmap.org/way/477216515). Stone walls, regular rectangular windows, tiled roof and adjacent flat-roofed volume. |
| Wolji Gallery | [OSM 477216518](https://www.openstreetmap.org/way/477216518). Dark masonry cladding, long bright eaves and low roof. |

The mapped footprint versions, source extent and SHA-256 are in the [reproduction data](../../../data/gyeongju-museum-footprints.odbl.json) (© OpenStreetMap contributors, ODbL 1.0). Photos served as shape references only; none were copied as photogrammetry or color textures. Placement, axes and widths came from map outlines; roof pitches, building and stair heights, walls, windows and rear elevations are unsurveyed visual approximations. This is a public-exterior release with no exhibition routes or interior equipment.

A flat plate on top of the coarse DSM would bury parts of the galleries or leave gaps at the plaza edge. The exact 258 × 199 m patch therefore uses the existing DSM elevations at its outer edge and one triangular mesh that smoothly joins the four foundations inside. The dirt-to-grass ratio is a visualization parameter. The patch is substituted only when the detailed model loads, leaving other roads and terrain in place. The [editable Blender source](../../../models/gyeongju-museum-exterior.blend) and production GLB are separate; geolocation stays at the root so small column or railing coordinates are not quantized at world scale.

![Blender aerial view of the four galleries, laid out against the official facilities map](../../renders/gyeongju-museum-campus.jpg)

![Actual Blender close-up of the Silla History Gallery's columns and steps](../../renders/gyeongju-museum-historic.jpg)

![Gyeongju National Museum loaded with the city's terrain](../../renders/gyeongju-museum-browser.jpg)
