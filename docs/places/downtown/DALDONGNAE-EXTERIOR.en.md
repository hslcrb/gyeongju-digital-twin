# Daldongnae of Memories · Public exhibition exterior on Bobul-ro

[Source](DALDONGNAE-EXTERIOR.ko.md) · English · [日本語](DALDONGNAE-EXTERIOR.ja.md)

This is a modern-history **themed exhibition** beside the Folk Craft Village at 216-8 Bobul-ro, Ha-dong, Gyeongju. It is not an inferred reconstruction of an actual former shantytown or its residents. The model depicts the red-gabled courtyard building and two flags shown in public materials, pottery props, Jangsu Pharmacy's exterior, and the short stone wall and utility pole opposite. Ticketing circulation, opening hours, exhibits, store floor plans, parking and the craft village are not modeled.

## Site evidence and placement

- The address and source directions coordinates **35.8036219726°N, 129.3122600492°E** come from the [city's Bulguksa-area visitor guide](https://www.gyeongju.go.kr/tour/page.do?area_uid=82&cmd=2&code_uid=1015&listType=&mnu_uid=4717&pageNo=2&sortKwd=&srchKwd=). [Public aerial imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) confirms buildings east of Bobul-ro at these coordinates. The [same-name OSM point](https://www.openstreetmap.org/node/312232380) is about 135 m away and was not used. The +7° orientation and model width/length are interpretations, not survey values.
- [City bus-tour overview](https://www.gyeongju.go.kr/design/tour2019/img/sub/bustago1-13.jpg) and [courtyard photo](https://www.gyeongju.go.kr/upload/content/thumb/20200626/F50D1274E39A4C8497134DF39C136D7E.jpg) confirm the red triangular gable, black tiles and shaped eaves, Korean and green Saemaul flags, and pottery in front. License plates, people and original poster text were not reproduced.
- The [city exhibition alley photo](https://www.gyeongju.go.kr/upload/content/thumb/20200326/75C3339F8DD64BF5B3744D69F8D01EC8.jpg) shows the ochre two-story pharmacy, timber lattice, low canopy, slate-colored roof, vertical herbal dispensing lettering and utility pole. The [Korea Tourism Organization's 1970s/1980s exhibition guide](https://korean.visitkorea.or.kr/detail/rem_detail.do?cotid=824a2e2c-ee35-4d54-a2fe-c55ec8152a28) corroborates that this is a visitor exhibition set rather than historic housing. No plan confirms the exact distance between the façades or their appearance at the same date. A layout showing both yard and alley together is a project approximation.
- Official photos were not overlaid as textures. Flag designs, tiles, roof, jars and text are meshes. Installed Noto Sans CJK outlines were converted to geometry; no font file is exported.

## Meshes and hillside fit

Roof tiles use curved rising eave sections, slope, ridge and individual tile channels, not a single triangle. The taegeuk and four trigrams, and the leaves on the green marker, are separate faces; type sits slightly ahead of the wall to avoid depth overlap. Outer and inner rings give the jars recessed openings.

An early placement based on the highest point of the steep rear slope left a high wall blocking the courtyard. The model was lowered to the midpoint grade of the front exterior; the hillside was not flattened. Gravel and the sloped alley pavement follow rays against the original Copernicus DSM. Duplicate tiles are omitted where yard and alley meet to avoid coplanar overlaps. No deletion masks were added for base terrain, Bobul-ro or building proxies. The placement report's +350.29 m is a **project height**, not surveyed elevation.

## Validation and renders

- Meshopt GLB: 168,968 bytes, 49 meshes, 13,333 triangles and 23 materials. Editable Blender uses meters; the distributed layer aligns to the existing city coordinate system. The place camera doubles stored height, so metadata stores half the value, verified at two widths.
- Checks cover coordinates, segment meshes, size, no photos or cameras and terrain fit. Sixty-two vertical alley/courtyard samples sit about 35 mm above grade; zero touch the southeast road meshes.
- The previous build got only a place marker to match the camera, not the model. “Before” is a composite comparison of original terrain at the same angle, not a screenshot preserving the old menu. “After” uses an actual Vite build and GLB load.
- Cycles uses the Blender source and terrain sampled from the production map. Staged lighting and solid-color terrain support comparison; these are not site photos.

| View | Existing terrain | Added exterior |
| --- | --- | --- |
| 390px | [Same view](../../renders/daldongnae-base-390.jpg) | [Same view](../../renders/daldongnae-candidate-390.jpg) |
| 1280px | [Same view](../../renders/daldongnae-base-1280.jpg) | [Same view](../../renders/daldongnae-candidate-1280.jpg) |

![Blender render of the public yard, red gable and two flags](../../renders/daldongnae-arrival-blender.jpg)

![Blender render of the sloping alley to Jangsu Pharmacy](../../renders/daldongnae-alley-blender.jpg)

## Regenerate

    node scripts/extract-daldongnae-ground.ts assets/gyeongju.glb data/daldongnae-ground.json
    blender -b --python-exit-code 1 --python scripts/build-daldongnae-exterior.py -- build-daldongnae
    gltfpack -i build-daldongnae/daldongnae-exterior-raw.glb -o assets/daldongnae-exterior.glb -cc -kn -ke -vpf -vp 16 -vn 12
    blender -b --python-exit-code 1 --python scripts/render-daldongnae-exterior.py -- build-daldongnae/daldongnae-exterior.blend data/daldongnae-ground.json docs/renders
    node --test tests/daldongnae-exterior.test.mts
