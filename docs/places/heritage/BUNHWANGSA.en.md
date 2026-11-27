# Bunhwangsa, Gyeongju: exterior of the surviving brick-style stone pagoda

[Source](BUNHWANGSA.ko.md) · English · [日本語](BUNHWANGSA.ja.md)

The place link now points to the center of the surviving pagoda’s base instead of a representative point for the whole temple. It opens a 3D exterior based on photos and public maps. We modeled **only the three surviving stories**. The greenish and dark-gray andesite bricks, natural stone base, progressively smaller stepped eaves, stone frames and guardian figures on the four niche faces, corner lions, and lotus finial are distinct Blender meshes. The model approximates the exterior outline and proportions visible in photos. It is not an internal reconstruction, exhaustive stone survey, or sculpture scan. No upper stories known only from records or ancient temple layout were reconstructed or presented as fact.

## Sources and coordinates

| Source | Use |
| --- | --- |
| [Korea Heritage Service designation](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1113700300000) and [Gyeongju tourism entry and photos](https://gyeongju.go.kr/tour/page.do?chaNo=330&cmd=2&mnu_uid=2515) | Three surviving stories, natural stone base, dark-gray andesite, four niche frames and guardian figures, corner lions, upper lotus, and eaves |
| [Encyclopedia of Korean Culture](https://encykorea.aks.ac.kr/Article/E0024896), [Jeonju National Museum](https://jeonju.museum.go.kr/download.es?bid=0001&f_path=board&filename=79869582908463699998.pdf&list_no=1547780&seq=7436&type=board) | Used 9.3 m height and an approximately 13 m base. Story widths, individual bricks, and sculptures are approximate. |
| [BAEK SEOK BUN’s published exterior photo](https://commons.wikimedia.org/wiki/File:%EA%B2%BD%EC%A3%BC%EB%B6%84%ED%99%A9%EC%82%AC_%EB%AA%A8%EC%A0%84%EC%84%9D%ED%83%91.jpg) | Extra frontal reference. No original photo, visitors, events, temporary lighting, or other transient elements were embedded. |
| [OSM base outline](https://www.openstreetmap.org/way/1421237327), [public temple grounds](https://www.openstreetmap.org/way/479216009), [neighboring temple buildings](https://www.openstreetmap.org/way/1421237326) | Latitude/longitude projected to Gyeongju coordinates and the Copernicus DSM. © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. Grounds follow the original slope without cutting regional terrain. Ancillary roofs use generic footprint-based shapes rather than survey data. |

## Deliverables and verification

- [Bunhwangsa scene in the editable Blender bundle](../../../models/gyeongju-night-facilities-02.blend) · [Full Cycles still](../../renders/bunhwangsa.jpg) · [Niche and base detail in Cycles](../../renders/bunhwangsa-detail.jpg) · [Actual browser capture](../../renders/bunhwangsa-browser.jpg).
- `assets/bunhwangsa.glb` is 2,170,056 B after Meshopt compression, down from 6,172,484 B raw without coordinate quantization or polygon simplification. Web color and geometry are preserved. Procedural fine-scale Cycles relief is available only in the Blender source.
- Actual Chromium confirmed that `?place=bunhwangsa` loads the dedicated GLB and opens centered on the surviving pagoda rather than the old pin. Geo/GLB unit tests verify exterior parts, position, height, and the deep link.

```sh
# OSM API의 해당 경주 구간 공개 XML을 준비한 뒤:
python scripts/extract-bunhwangsa-georef.py --osm /path/to/local.osm
blender -b --python-exit-code 1 --python scripts/bunhwangsa.blender.py -- /tmp/bunhwangsa --render
node_modules/.bin/gltfpack -i /tmp/bunhwangsa/bunhwangsa.glb -o assets/bunhwangsa.glb -cc -noq -kn -km
node --test tests/bunhwangsa.test.mts
npm run build
CHROMIUM=/path/to/chromium SHOT_DIR=/tmp/bunhwangsa node tests/browser-bunhwangsa.ts
```
