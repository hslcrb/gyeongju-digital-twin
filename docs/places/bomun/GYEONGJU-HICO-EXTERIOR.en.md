# Gyeongju Hwabaek International Convention Center: current exterior on Bomun-ro

[Source](GYEONGJU-HICO-EXTERIOR.ko.md) · English · [日本語](GYEONGJU-HICO-EXTERIOR.ja.md)

This is the main HICO building at **507 Bomun-ro, Gyeongju**, in the Bomun Tourist Complex. We built only the asymmetric blue glass curve, silver facade fins, copper and off-white upper strips, striped roof and the paving immediately in front that public photographs and maps show. Interiors, service areas, security, event layouts, vehicle and pedestrian circulation, access information and actual operations are outside scope. Nearby buildings such as Gyeongju Tower and Gyeongju World are not part of the asset.

## Evidence and model scope

- The [HICO website](https://www.hico.or.kr/) and the [Gyeongju convention district facility directory](https://www.ggcl.or.kr/web/facility.do?fid=2) verify the facility name and street address. Event information and seating layouts were not used.
- We compared the [Korea Tourism Organization’s public exterior view](https://access.visitkorea.or.kr/ms/detail.do?cotId=8a983a9b-f580-4a89-95b3-9e62777d08aa), the [representative city photograph](https://gyeongju.go.kr/programs/apecweb/file.do?section_cd=FIELD_MAJOR&mnu_uid=4920&file_sn=967&size=view) and [public map imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103085/225216). Only structures visible across both views were modeled. Conference decorations, equipment and proposed redesigns were not included.
- The map includes [main building way 639680027 v5](https://www.openstreetmap.org/way/639680027/history), [southwest small roof way 1394158960](https://www.openstreetmap.org/way/1394158960) and [upper roof way 1394158961](https://www.openstreetmap.org/way/1394158961). We recorded the main outline’s 16 corners and roof outlines. The map and model use public locations only. Height, metal panels, decorative patterns, paving extent and materials are estimates from photo proportions, not cadastral boundaries or certified dimensions.
- Original photographs and map images are not bundled. Logo vectors, images and event text were not copied. The Korean building name is original lettering converted to mesh from a general-purpose font. OpenStreetMap contributors / [ODbL 1.0](https://www.openstreetmap.org/copyright).

## Grounding and neighboring assets

We read eight actual Copernicus DSM triangles from the local baseline `gyeongju.glb`. The ground at the footprint corners and the paving vertices was matched per triangle, with only visual paving set 6.5 cm above it. Existing ground, roads and colliders are unchanged. The baseline binary SHA-256 is in the [verification metadata](../../../data/gyeongju-hico-context.json); different bytes served in production are outside this test.

In the same local coordinates the asset is at least 674 m from the Gyeongju Tower model bounds, 172 m from Bomunjeong and 150 m from the georeferenced Gyeongju World footprint. It is outside the downtown proxy layer, and no proxy by the same name was found in the baseline regional model. No new hiding or proxy clipping for other world facilities was added.

## Outputs and verification

- [Editable Blender file](../../../models/gyeongju-night-facilities-10.blend). Standalone editing uses meters and a local rotation. Placement parameters are retained in `coordinate_origin_world_metres` and `world_rotation_degrees`. A GLB already exported in world coordinates is not rotated again or given another offset. Render-only ground and lighting are not exported to the web.
- [Blender Cycles overview](../../renders/gyeongju-hico-exterior-overview.jpg) · [Blender Cycles front](../../renders/gyeongju-hico-exterior-front.jpg) · [Actual Chromium production build](../../renders/gyeongju-hico-exterior-browser.jpg).
- Vite conditionally registers the detailed GLB for `hico`, and the viewer loads it independently of the existing scene when the file is present. The Chromium image verifies a visit to `?place=hico` in an actual local build, not a public deployment.

```sh
node scripts/inspect-hico-context.ts assets data/gyeongju-hico-context.json
blender -b --python-exit-code 1 --python scripts/build-gyeongju-hico-exterior.py -- /tmp/hico --render
npx --no-install gltfpack -i /tmp/hico/gyeongju-hico-exterior.glb -o assets/gyeongju-hico-exterior.glb -cc -noq -kn -km
node --test tests/gyeongju-hico-exterior.test.mts
npm run build
CHROMIUM=chromium SHOT_DIR=/tmp/hico-web node tests/browser-gyeongju-hico-exterior.ts
```
