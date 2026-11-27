# Cafe Misil's public hanok frontage in Hwangnidan-gil

[Source](MISIL-CAFE-FRONTAGE.ko.md) · English · [日本語](MISIL-CAFE-FRONTAGE.ja.md)

Only the east-facing facade of the western hanok wing, facing the courtyard at **Cafe Misil, 19 Sajeong-ro 57beon-gil, Sajeong-dong, Gyeongju**, was made. Existing Hwangnam Jjondeugi and Golden Sipwonppang are already registered at their own addresses. This is separate from Ryomi, Hwangnam Sand and the Hwangnam Bread main shop on Taejong-ro.

## Sources and reconstruction

- The [city’s Hwangnidan-gil article](https://www.gyeongju.go.kr/hwangridan/article/view.nm?article_id=598&bbsId=6) gives the same address, and its [public facade photo](https://gyeongju.go.kr/hwangridan/images/monthly/20250430031231115.jpg) shows the long veranda frame, the joint between two hanok wings, wood windows on the left, and light entrance glass and a vertical sign on the right. A [different public 2024 front photo at the same address](https://www.diningcode.com/profile.php?rid=Bqia5MqJwlYJ) confirms the two vertical characters **미실**, diamond lattice, brass-colored doorframe and **MISIL CAFE** on the glass.
- We compared the [OSM café point](https://www.openstreetmap.org/node/11513435022), the [L-shaped footprint](https://www.openstreetmap.org/way/1480372764) and [public Esri aerial imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9). The north wing only helped establish relative locations. The eastern corner of the western wing was matched to the photo; the café pin and the actual facade placement were kept distinct. [OSM contributors](https://www.openstreetmap.org/copyright).
- Aged dark wood and thin lattice, brass-colored glass trim, low granite base, 378 layered tiles and separate rounded tiles and end caps are meshes. The two characters and glass lettering visible in the photographs were modeled as raised lettering, without duplicating business photos, logo files or actual handwriting. The shell's roughly 7.3 m width and the proportions of eaves, slopes, doors and windows are estimates from maps and photographs.
- Only the glass surface was built and the interior is opaque. The courtyard, rooftop, furniture, people, business or operational wording, the north wing, neighboring property and roads are not included.

## World placement and preservation

- The exterior wall is centered at easting `-163.84m`, northing `685.795m` relative to the existing world. Reported WGS84 `129.2091856737273, 35.83816773775572`, asset `misil-cafe-frontage.glb`, focus `misil-cafe-frontage` / `misil-cafe-frontage-focus`. In Three.js kilometers north is `-Z`; frontal camera direction is `[.99563024,.16,-.09338325]`.
- The original city DSM scene Y is `78.69287109375m`; the place elevation for the legacy height scale is `39.346435546875`. The shallow base was matched to six city ground samples.
- The original L-shaped building, side and rear roofs and other wing are preserved. New front woodwork and doors sit just outside the old wall. Only the front roof slope verified in public photos is layered against the retained original city roof. The projection of the eaves was narrowed against the original road mesh to avoid pavement overlaps. Terrain, traffic and shop GLBs receive no mask.
- We compared the exact extents of the existing Hwangnidan-gil bundle, Ryomi, Hwangnam Bread and Hwangnam Sand meshes. No existing shop or road needs hiding or replacement.

## Verification and regeneration

Three.js checked the packed GLB's vertical name, glass lettering, lattice, opaque surfaces and tile count. Tests sampled rays before and behind the front, 20 roof heights across the new and original roofs, the original rear and other wing, existing roads and base contact. Planar projection of actual paving triangles and all asset triangles also verified no overlap. Both images are Cycles renders of the editable Blender model grounded on samples from the same city DSM. Studio ground color and lights are review aids and do not change the viewer's ground or other storefronts.

![Cafe Misil front](../../renders/misil-cafe-public-front.jpg)

![Tiles, brass-colored glass doorframe and wood lattice from an oblique view](../../renders/misil-cafe-public-oblique.jpg)

```sh
blender -b -t 3 --python-exit-code 1 --python scripts/build-misil-cafe-frontage.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --font "$NOTO_CJK_BOLD" --out out/native
gltfpack -i out/native/misil-cafe-frontage.glb -o assets/misil-cafe-frontage.glb -c -kn -km -ke -vpf -vp 20
cp out/native/misil-cafe-frontage-metrics.json data/
MISIL_PROJECT_ASSETS=assets node --test tests/misil-cafe-frontage.test.mjs
blender -b out/native/misil-cafe-frontage.blend -t 5 --python-exit-code 1 --python scripts/render-misil-cafe-frontage.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --metrics data/misil-cafe-frontage-metrics.json --out docs/renders
```
