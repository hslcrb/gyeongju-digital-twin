# Najeong Fine Sand Beach Auto Campground · information kiosk

[Source](NAJEONG-CAMP-INFO.ko.md) · English · [日本語](NAJEONG-CAMP-INFO.ja.md)

This small red information kiosk sits at the entrance to the auto campground at **1976 Donghaean-ro**, Gampo-eup, Gyeongju. The red canopy and vertical panels, charcoal panels, turquoise glazing and silver-gray frames visible in exterior photos are editable Blender meshes. The separate beachside management center and the southern amenities building are not modeled here.

![Blender Cycles front render of the repositioned kiosk](../../renders/najeong-camp-info-facade.jpg)
![Oblique Cycles render of the red canopy and aluminum window frames](../../renders/najeong-camp-info-corner.jpg)

## Sources and model

- Checked the address against the [Gyeongju opening notice](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=416&parm_bod_uid=230561&step=258) and [GoCamping listing](https://www.gocamping.or.kr/bsite/camp/info/read.do?c_no=100274), and confirmed the kiosk and management center are separate in the [official facility plan](https://njcamping.or.kr/camping_facility/facility_map.php).
- Compared windows, canopies and the entrance layout in the [GoCamping exterior photo](https://gocamping.or.kr/upload/camp/100274/3077uVyqjb8O7uHzS7h4vrys.jpg) and the [oblique image from Gyeongju City's magazine](https://www.gyeongju.go.kr/webzine/GJstory/vol151/html/images/sub1-6_img03.jpg). The [public aerial view](https://www.google.com/maps/@35.78243986545237,129.4906630218029,20z/data=!3m1!1e3) aligned four roof points with the road to the west. The [OSM campground boundary](https://www.openstreetmap.org/way/1507441182) and [access road](https://www.openstreetmap.org/way/1505970033) are supporting evidence for the site and road.
- The approximately 5.76 × 4.60m roof and its orientation are aerial approximations. Operating numbers, institutional logos, temporary notices, the interior, vehicles and gates were not recreated. No photographs or original satellite imagery are in the GLB. The terrain in both renders is context for comparing angles and is not exported with the kiosk.

## Why it overlapped the road and how it was fixed

Initially the kiosk was fitted against only a few local roads. Verification with the full Pages data put 43 downward roof and canopy samples on a road, so the kiosk remained editing-only. The later complete road projection isolated interference to triangles 6321–6323 of `Surface_Public_Asphalt_6_-2` in `road-network-southeast.glb`, which draws the western road. Without shrinking the fixed roof and canopy, we moved it only about **0.36m** east of its aerial origin (−0.36m in the roof’s local X direction). Existing pavement, beach, coastline and camping areas were not changed. This is a correction aligning public imagery and map meshes, not a surveyed position or construction setback.

- Replay of the [confirmed road triangles](../../../data/najeong-camp-kiosk-road-control.json) changed five intersections between the previous roof/canopy and road triangles to **zero**. The conservative test region covering both roof and canopy is about **9.4cm** from the confirmed triangles. This is a projected map-mesh distance, distinct from the publishing requirement that re-reads all deployed roads.
- Minimum planar separation between the kiosk/canopy envelope and the [campground](NAJEONG-CAMPGROUNDS.ko.md)'s **8,510** actual compressed GLB triangles was about **1.05m**. There was no overlap at **1,287** comparison samples of the existing coast, sand and short-grass edges, including the regrounded kiosk.
- All **88** grounding vertices remain about 13.5cm below existing Gampo DSM. Terrain was not changed. We checked nine opaque wall/window sites, ten curved-canopy sites and six roof sites from outside. There was no collision with 1,438 OSM road and path samples, with minimum 2.128m to the kiosk outline from the alignments. That is also a map comparison, not a measured lane width.
- To prevent activation in an incomplete road environment, register the web place only after all available roads are read and found not to overlap. Missing road files and verification errors block publication.

## Reproduction

```bash
WORLD_ASSETS="$(pwd)/assets/" node scripts/sample-najeong-camp-context.ts scripts/najeong-camp-plan.json /tmp/najeong-camp-info-context.json
blender -b --python scripts/build-najeong-camp-info.py -- /tmp/najeong-camp-info-context.json /tmp/najeong-camp-info
npx --no-install gltfpack -i /tmp/najeong-camp-info/najeong-camp-info-exterior-raw.glb -o /tmp/najeong-camp-info/najeong-camp-info-exterior-city.glb -cc -kn -ke -vpf -vn 12
node scripts/verify-najeong-kiosk-registration.mts
node scripts/najeong-camp-road-projection.ts "$(pwd)/assets" data/najeong-camp-info-placement.json
```

The final web asset is 46,420 bytes, with 32 meshes and 3,432 triangles. Existing coast, road and tree assets are unchanged.
