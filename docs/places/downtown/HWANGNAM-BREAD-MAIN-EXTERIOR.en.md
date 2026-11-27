# Gyeongju Hwangnam Bread flagship exterior

[Source](HWANGNAM-BREAD-MAIN-EXTERIOR.ko.md) · English · [日本語](HWANGNAM-BREAD-MAIN-EXTERIOR.ja.md)

We modeled only the south-facing exterior of the **Hwangnam Bread flagship, 783 Taejong-ro (Hwango-dong)**, Gyeongju. Hwangnam-dong, the origin of the name, is distinct from the flagship's current address. This is not Hwangnam Jjonddeugi, glutinous barley bread or Ten-Won Bread. We matched the light stone panels, asymmetrical roof, right-hand glazing and sign seen from Taejong-ro.

## Sources and scope

- Verified shop name and address in the [official Hwangnam Bread store guide](https://hwangnam.com/shopinfo/store.html). Cross-checked a [front photo published in 2023](https://www.ohmynews.com/NWS_Web/View/img_pg.aspx?CNTN_CD=IE003111813) and a [2025 Kyongbuk Maeil photo](https://www.kbmaeil.com/article/20251103500187). We modeled the visible inscriptions `황남빵`, `경주시 지정 전통음식`, `천년약속 경주의 맛`, and `千年約束 慶州神味` as meshes. Letterforms approximate the signs using Noto Sans CJK outlines; no official logo files or photos were reused.
- Compared [OSM Hwangnam Bread point](https://www.openstreetmap.org/node/4297810997), [west outline](https://www.openstreetmap.org/way/1414185327), [east front outline](https://www.openstreetmap.org/way/1414185329), [rear outline](https://www.openstreetmap.org/way/1414185328) and [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9). The OSM point represents the shop, but the model focus was moved to the center of the south frontage visible in photos instead of using that point. [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
- Low street-level frames and gold vertical louvers, white stone joints, right-hand reflective glazing and horizontal frames, and projecting orange letters are separate meshes. The glass is opaque, represented only by color and reflection. Shop interiors, display, production and sales information, parking stalls, crosswalks, vehicles and neighboring shops were not created.
- The roughly 29.2m wall width and 9.19m maximum height are model values estimated from public aerial and photo proportions. They are not measured. The two sides toward the rear, unseen from the front, are plain closed envelopes following OSM. The existing rear main building is retained.

## Scene integration and preservation

- WGS84 façade anchor `129.2137068267619, 35.840765687692894`. Project origin offset east `244.02m`, north `974.70m`. Three.js uses km, with north at `-Z`.
- Actual urban DSM anchor `Y=83.880859375m`, place elevation `41.9404296875` (displayed height is doubled under existing settings). Individual DSM rays determine the differences in plinth grounding. Default recommended front direction `[.025,.18,.9997]`, place `hwangnam-bread-main`, GLB focus `hwangnam-bread-main-focus`.
- Re-derive **8 wall faces + 2 roof faces** for each of the two front OSM buildings `1414185327` and `1414185329` in `city-detail.glb`. Replace only when footprint vertices from the same source, exact original elevations, material types, face count and non-duplication with existing ownership all match. Recalculate if the file changes. If ambiguous or only partly verified, keep the existing skin and do not display the new façade. The registered rear building `1414185328` was found as a distinct neighbor in the derivation and left unchanged.
- Hwangridan-gil shops, terrain, trees and Taejong-ro layers remain untouched. The whole group's footprint box for existing Hwangridan-gil façades spans this area, but individual façade meshes do not overlap the actual model extent. There is no broad spatial clipping, road mask or ground/flight collider replacement. Continuous urban terrain and building cells are preserved.

## Verification and reproduction

Three.js checked Meshopt decoding, both front shells, actual letter meshes, vertical reading order for Korean and Chinese characters, opaque glazing and grounding. Rays at six plinth points in the actual packed city model verified ground error below 2.5cm; five horizontal lines beneath the face showed no overlap with road meshes. Dynamic masking was tested against originals and independent repacking, with fallback preservation for already-owned faces and invalid GLBs. Both images are Blender Cycles renders on actual urban DSM samples. The neutral surrounding ground is a preview material and not shipped to runtime.

![Taejong-ro frontal Cycles view](../../renders/hwangnam-bread-public-front.jpg)

![Cycles view of the façade from the right](../../renders/hwangnam-bread-public-oblique.jpg)

```sh
python scripts/derive-hwangnam-bread-proxy-source.py data/city-detail.json.gz data/gyeongju-scene.json.gz data/hwangnam-bread-proxy-source.json
blender -b -t 3 --python-exit-code 1 --python scripts/build-hwangnam-bread-main-exterior.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --font "$NOTO_CJK_BOLD" --out out/native
gltfpack -i out/native/hwangnam-bread-main-exterior.glb -o assets/hwangnam-bread-main-exterior.glb -c -kn -km -ke -vpf -vp 20
cp out/native/hwangnam-bread-main-exterior-metrics.json data/
HWANGNAM_BREAD_PROJECT_CITY=assets/city-detail.glb node --test tests/hwangnam-bread-main-exterior.test.mjs
blender -b out/native/hwangnam-bread-main-exterior.blend -t 5 --python-exit-code 1 --python scripts/render-hwangnam-bread-main-exterior.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --metrics data/hwangnam-bread-main-exterior-metrics.json --out docs/renders
```

[Editable Blender source, iteration 18](../../../models/gyeongju-night-facilities-18.blend). The actual app selects Taejong-ro frontage and east/west shells. Only 20 faces from the two front buildings in the checked-out city model replace the original envelope, and only after full ownership validation.

![Actual Chromium view of current Taejong-ro frontage and existing nearby roads](../../renders/hwangnam-bread-browser.jpg)
