# Main building exterior of Gyeongju Hwangseong Elementary School

[Source](HWANGSEONG-ELEMENTARY-EXTERIOR.ko.md) · English · [日本語](HWANGSEONG-ELEMENTARY-EXTERIOR.ja.md)

The existing school diagram is replaced with the **main building's exterior** as documented in public photos and maps. Separate Blender meshes represent pale ochre brick, bands of light-framed windows, two verdigris vertical glazed surfaces, the deep-red gabled roof and shallow curved entry canopy. An opaque shell behind the glass keeps interiors out. This is neither a building survey nor a projection of the proposed restructuring.

## Sources and interpretation

- [SchoolInfo's Hwangseong Elementary School listing](https://www.schoolinfo.go.kr/ei/ss/Pneiss_b01_s0.do?SHL_IDF_CD=8264b788-fb7d-45d9-819a-f6e5b2b91255) identifies the school in Gyeongju and its official website.
- The front shown in the [school's public hero image](https://school.gyo6.net/hwangsung/main.do?sysId=hwangsung) was cross-checked with a [2013 public exterior photo in Gyeongju News](https://www.gjnews.com/news/view.php?idx=35218). The official image's capture date is unconfirmed. The photos, people, banners, school logo and temporary event items were not replicated. Some window spacing, glazing colors, gable and canopy curvature are approximate from photos.
- The [North Gyeongsang Provincial Council restructuring review](https://council.gb.go.kr/standing/bill/download?acode_sch=&bill_sch=&edate=&flag=&keyword=&page=1&pcode_proposal=&page=1&uid=656C0937BA06D56747A1AE27706858B0) distinguishes the existing main and rear buildings. Only the main building, whose frontage was confirmed, is modeled; the unverified rear exterior, facility layout and planned work were not inferred.
- The [OSM building outline, Way 1333352583](https://www.openstreetmap.org/way/1333352583), and [school grounds, Way 471355156](https://www.openstreetmap.org/way/471355156), were verified against the [Geofabrik South Korea PBF](https://download.geofabrik.de/asia/south-korea.html) snapshot at 2026-11-24T21:21:23Z. [© OSM contributors, ODbL](https://www.openstreetmap.org/copyright). Only the main building outline was extracted; the map-derived frontage is roughly 118.7 m. The existing Gyeongju Copernicus surface and projection were used to align the GLB origin. Site interiors, circulation, entry or access controls, security and operations are outside scope.

## Deliverables and validation

- [Editable Blender source](../../../models/hwangseong-elementary-exterior.blend) · [Whole-building Cycles still](../../renders/hwangseong-elementary-exterior.jpg) · [Brick and glazing Cycles detail](../../renders/hwangseong-elementary-exterior-detail.jpg) · [Browser capture using the official entry point](../../renders/hwangseong-elementary-browser.jpg).
- `assets/hwangseong-elementary-exterior.glb`: compact web asset (357,796 B), Meshopt-compressed from 1,064,128 B with no coordinate re-quantization or polygon simplification. The Blender source uses meters for viewing and editing; the GLB uses world coordinates for integration on the web.
- A real Chromium run with `?place=hwangseong-elementary` confirmed the dedicated GLB loads once and shows the exterior on the map. Only a successful new-model load hides the original school diagram. No other school cards or geometry were changed.

```sh
python scripts/extract-hwangseong-georef.py --pbf /path/to/south-korea-snapshot.osm.pbf
blender -b --python-exit-code 1 --python scripts/hwangseong-elementary-exterior.py -- /tmp/hwangseong --render
node_modules/.bin/gltfpack -i /tmp/hwangseong/hwangseong-elementary-exterior.glb -o assets/hwangseong-elementary-exterior.glb -c -noq -kn -km
node --test tests/hwangseong-exterior.test.mts
npm run build
CHROMIUM=/path/to/chromium SHOT_DIR=/tmp/hwangseong node tests/browser-hwangseong.ts
```
