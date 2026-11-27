# Hwangnam Sand public storefront on Hwangridan-gil

[Source](HWANGNAM-SAND-STOREFRONT.ko.md) · English · [日本語](HWANGNAM-SAND-STOREFRONT.ja.md)

This model reproduces only the west-facing street elevation at **Hwangnam Sand, 1074-2 Poseok-ro, Hwangnam-dong, Gyeongju**. It is distinct from the Hwangnam Bread flagship at 783 Taejong-ro and from Hwangnam Jjonddeugi, Sipwonppang, Olive, No Words, and Gabaehyangju.

## Sources and scope

- The same address and outdoor photos on [operator DDJ Project’s store page](https://www.ddjproject.co.kr/brand/%ED%99%A9%EB%82%A8%EC%83%8C%EB%93%9C) verify the name, long thin red bricks, large glazing on the left, entrance to the right under a dark canopy, projecting orange sign, and the words on the lower glass. A [separate public frontal photo](https://hand-over.tistory.com/240) corroborates the colors and opening placement.
- We compared the [public map copy of Korea Tourism Organization entry 2989012](https://www.ktourmap.com/spotDetails.jsp?contentId=2989012), the [OSM building along the storefront](https://www.openstreetmap.org/way/1480931698), and the [Esri orthophoto layer](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9). The tourism pin sits next to the road to the west; the actual focus is centered on the street-facing wall. [OSM attribution](https://www.openstreetmap.org/copyright).
- Red bricks are staggered by row, with shallow bevels and joints modeled in mesh. The blue-gray canopy, frames, small outdoor lights, opaque reflective glass, and threshold are separate. Only readable content, `황남샌드` and the repeated `THE SPECIALITY OF KYUNGJU` on the glass, was converted to 3D lettering. Noto Sans CJK outlines approximate the type without copying the original logo file.
- Dimensions are estimated at about 7.36 m wide and 3.58 m at the highest point. Details, streetlight colors, and reflections are photo approximations. No source photos, people, products, posters, store interior, or operational information are in the asset. The exterior is closed.

## City coordinates and integration

- The host OSM west wall is centered at east `-107.375m`, north `550.47m` relative to the origin. The new frontage center is east `-107.5595094775m`, north `550.4834630121m`, WGS84 `129.2098068807526, 35.836950616719875`.
- Three.js units are kilometers; north is `-Z`. Display ground Y is `79.18212890625m`, with location input altitude `39.591064453125`. Place ID `hwangnam-sand-storefront`, root `hwangnam-sand-storefront-focus`, recommended camera direction `[-.99734853,.13,-.07277304]`.
- A thin separate shell sits in front of the existing wall. The OSM building and inferred roof, adjacent stores, roads, sidewalks, and canopy remain. No host or terrain mask or replacement is needed, and the frontage is not a regional flight terrain mesh. The pose from across the street is only for render verification, not directions.

## Verification

Three.js decoded the actual Meshopt GLB and confirmed the Hangul sign and glass text are meshes. Twenty rays testing a grid of widths and heights hit the new face and existing wall or roof in sequence, confirming that both are retained without visual occlusion. We checked against the actual pavement mesh, earlier Hwangridan-gil fronts, and DSM contact at the threshold. Both actual Blender mesh Cycles renders used the same city DSM. Background ground colors and lighting are for review; no source photos or other stores' interiors appear in the render.

![Hwangnam Sand front in Cycles](../../renders/hwangnam-sand-public-front.jpg)

![Oblique Cycles view of canopy, brickwork, and glazing](../../renders/hwangnam-sand-public-oblique.jpg)

```sh
blender -b -t 3 --python-exit-code 1 --python scripts/build-hwangnam-sand-storefront.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --font "$NOTO_CJK_BOLD" --out out/native
gltfpack -i out/native/hwangnam-sand-storefront.glb -o assets/hwangnam-sand-storefront.glb -c -kn -km -ke -vpf -vp 20
cp out/native/hwangnam-sand-storefront-metrics.json data/
HWANGNAM_SAND_PROJECT_ASSETS=assets node --test tests/hwangnam-sand-storefront.test.mjs
blender -b out/native/hwangnam-sand-storefront.blend -t 5 --python-exit-code 1 --python scripts/render-hwangnam-sand-storefront.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --metrics data/hwangnam-sand-storefront-metrics.json --out docs/renders
```

[Round 19 editable Blender source](../../../models/gyeongju-night-facilities-19.blend). The front only displays when the original downtown detail terrain is ready; no separate overlap mask is applied.
