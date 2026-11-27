# Gyeongju City Hall: public parking forecourt and main building calligraphy

[Source](GYEONGJU-CITYHALL-PUBLIC-SURROUNDINGS.ko.md) · English · [日本語](GYEONGJU-CITYHALL-PUBLIC-SURROUNDINGS.ja.md)

The main, new, extension and annex buildings were not remodeled. We added the raised **A city that embraces history, Gyeongju that holds the future** lettering and gold ornaments on the upper facade, low forecourt bollards, and surfaces, walk strips, parking markings, blue paint and south curb on the public-lot side to the same campus GLB. This is not a guide to availability, operation, vehicle circulation or actual parking standards.

## Sources and decisions

- The provided front photo shows irregular black brush lettering and ornaments on the pale stone band, with low metal bollards on the forecourt. The [city's slogan announcement](https://gyeongju.go.kr/mayor/page.do?mnu_uid=1393&parm_bod_uid=135759&parm_mnu_uid=1334&step=258) and [official magazine](https://www.gyeongju.go.kr/webzine/GJstory/vol162/html/post/3893.html) confirm wording and spacing. We do not assume current installation matches the capture date.
- [City campus aerial photo](https://www.gyeongju.go.kr/design/ko2019/img/sub03/sf.jpg), [public parking guide](https://search.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=3863), and [public aerial map](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) locate the public lot before the main building and show the walking width between rows and the bright curb. This appearance is not a dataset of current capacity, numbers or use. Outside roads including Yangjeong-ro and nearby buildings remain as mapped.
- The lettering uses [Nanum Brush Script (SIL OFL 1.1)](https://github.com/google/fonts/blob/main/ofl/nanumbrushscript/OFL.txt) independently as shallow solid text. We neither traced each original stroke nor copied city design files. Gold leaf ornaments are independently interpreted shapes. The provided photo, official photos and aerial map, and font binary are not embedded in Blender or GLB.
- Temporary banners, people, vehicles, license plates, cameras and operational equipment from the source photo were not copied. The additions cover only outward-visible spaces.

## Mesh, seams and performance

- The parking block uses an approximately 70 m × 34 m footprint in regional coordinates, set apart from the existing front paving edge. Forecourt surfaces, parking lines, walking strips and curb are separate Blender meshes fitted to the existing Copernicus DSM per-point elevations instead of a floating flat plane with no drainage slope.
- The first draft put a slab over the whole area based only on imagery. Some existing world road triangles crossed the lot at roughly 0.39 m above the DSM. We neither raised new paving arbitrarily nor deleted roads. 28 triangles extracted from the central and northeast road assets clip parking markings, crossings and curb to avoid covering original road. The base asphalt continues below the original roads so green ground does not split parking surfaces before road tiles load.
- World-coordinate triangle fingerprints of all 87 existing meshes matched. The 84 vertical paving samples sit about 32 mm above DSM. At 28 samples with original road, the base is at least 345 mm below it, and zero old road samples overlap new markings. These compare project meshes, not longitudinal survey or centerline setbacks.
- The first GLB beveled open font curves too broadly and was 3.04 MB. Removing bevels barely visible at eye height and reducing subdivisions retained black stroke forms and thickness in the final **1,588,352 B** Meshopt GLB. This adds 205,712 B without simplifying the original campus surfaces.

## Render comparison

The same Blender camera, lens and lighting were used, toggling only the new collection. These are actual Blender renders rather than photos, with terrain and asphalt samples for comparison.

| Camera | Before | With additions |
| --- | --- | --- |
| Public forecourt from Yangjeong-ro | [Before](../../renders/cityhall-public-parking-before.jpg) | [Forecourt and lot](../../renders/cityhall-public-parking-after.jpg) |
| Main building upper stone band | [Before](../../renders/cityhall-public-brush-before.jpg) | [Raised calligraphy](../../renders/cityhall-public-brush-after.jpg) |

The actual Vite viewer loaded the regional layer with only this GLB replaced by candidate bytes. [390 px web](../../renders/cityhall-public-390-browser.jpg) · [1280 px web](../../renders/cityhall-public-1280-browser.jpg). The parking view complements existing main building and campus views. This was local playback verification, not completed production deployment.

## Rebuild

    node scripts/extract-cityhall-public-ground.ts assets/gyeongju.glb data/gyeongju-cityhall-public-ground.json
    node scripts/extract-cityhall-public-roads.mts data/gyeongju-cityhall-public-roads.json assets/road-network-central.glb assets/road-network-northeast.glb
    blender -b --python-exit-code 1 --python scripts/build-cityhall-public-surroundings.py -- models/gyeongju-cityhall-campus.blend build-cityhall --brush-font /path/to/NanumBrushScript-Regular.ttf --render
    gltfpack -i build-cityhall/gyeongju-cityhall-public-surroundings-raw.glb -o assets/gyeongju-cityhall-exterior.glb -cc -noq -kn -km
    node --test tests/gyeongju-cityhall-exterior.test.mts tests/gyeongju-cityhall-public-surroundings.test.mjs

Set CITYHALL_BASELINE to the former official GLB for compatibility comparison. Regardless of file location, editing coordinates are meters; only the web export uses 1 km project units.
