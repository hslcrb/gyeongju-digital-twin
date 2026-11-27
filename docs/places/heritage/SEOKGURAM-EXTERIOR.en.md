# Seokguram, Gyeongju · Public exterior of the modern wooden shelter

[Source](SEOKGURAM-EXTERIOR.ko.md) · English · [日本語](SEOKGURAM-EXTERIOR.ja.md)

This model depicts the **outside of the wooden protective pavilion** visible on Tohamsan, not the grotto interior. Curved tiled roof and tile ends, red columns, jade-green dancheong and bracket sets, pale walls and teal lattices are separately editable meshes. Front and sides are opaque; door operation, sightlines and passage routes are not represented.

## Public sources and scope

- The [Korea Heritage Service portal](https://www.heritage.go.kr/heri/html/HtmlPage.do?pageNo=1_2_2_0&pg=%2Funesco%2FHeritage%2FHeritage_01.jsp) and [official Seokguram page](https://www.seokguram.org/) identify the site. [Dongguk University’s Buddhist heritage research](https://buddhaland.dongguk.edu/article?dataId=KBA0008714) distinguishes the exterior wooden cover from the Silla-period grotto itself.
- We referenced visible roof curves, colors and lattice in [rinux’s public view](https://commons.wikimedia.org/wiki/File:Rinux1.jpg) and [Julien Ambrosiano’s exterior view](https://commons.wikimedia.org/wiki/File:Korea-Gyeongju-Seokguram_grotto-Outside_view-01.jpg). No photos were embedded in materials. Tile counts and painted ornament proportions are not established by temple records or survey.
- Only the public exterior building in [OpenStreetMap way 372401044](https://www.openstreetmap.org/way/372401044), last edited 2023-11-19, was used. [© OSM contributors, ODbL 1.0](https://www.openstreetmap.org/copyright). The computed footprint is about 11.30 × 7.64 m, not surveyed dimensions. The anchor follows Gyeongju’s projection and Copernicus DSM with existing doubled display elevation. There is about 3.13 scene meters of variation across the terrain grid, so the stone footing is an approximation fitted within the building outline only. It is not the real terrace height.
- Public visitor photographs show exterior stairs, but sources were insufficient to confirm individual treads or the terrace outline. **Exterior stairs, separate raised terrace and access routes, the grotto shape behind the mountain, passageways, the principal and other Buddha figures, and protective facilities/equipment** are therefore excluded. The model uses the existing ground without cutting broad terrain.

## Deliverables and verification

- [Editable Blender](../../../models/gyeongju-night-facilities-03.blend) · [Cycles exterior still](../../renders/seokguram-exterior.jpg) · [Cycles tile and dancheong close-up](../../renders/seokguram-exterior-detail.jpg) · [Chromium capture of the real web GLB](../../renders/seokguram-exterior-browser.jpg). The capture is standalone asset review, not proof of live deployment or working deep links.
- `assets/seokguram-exterior.glb`: 2,390,168 raw bytes, 1,047,880 bytes with Meshopt. No position quantization or triangle simplification. Cycles micro-relief remains only in the Blender source. No photo textures.
- Integration keeps place ID `seokguram` and adds `src/seokguram-exterior-place.json` to the extra places only when the asset is available. Use `seokguram-exterior.glb`, frontal `frameDirection: [0.88,.26,.46]`, `frameAsset: false`, and place `eyeOffsetMetres` together. GLB coordinates already fit the world, so no additional translation, terrain cut or flight collision layer is needed.

```sh
python scripts/extract-seokguram-exterior.py --osm /path/to/public-osm-area.xml
blender -b --python-exit-code 1 --python scripts/seokguram-exterior.blender.py -- /tmp/seokguram --render
node_modules/.bin/gltfpack -i /tmp/seokguram/seokguram-exterior.glb -o assets/seokguram-exterior.glb -cc -noq -kn -km
node --test tests/seokguram-exterior.test.mts
CHROMIUM=/path/to/chromium SHOT_DIR=/tmp/seokguram node tests/browser-seokguram-exterior.ts
```
