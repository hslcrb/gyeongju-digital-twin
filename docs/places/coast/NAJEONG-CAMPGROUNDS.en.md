# Najeong Gounmorae Beach auto campground: pitches

[Source](NAJEONG-CAMPGROUNDS.ko.md) · English · [日本語](NAJEONG-CAMPGROUNDS.ja.md)

This model depicts about 192 × 20 m of campsite paving immediately inland of Najeong beach at 1976 Donghaean-ro, Gampo-eup. The northern auxiliary row and the two southern rows, entrance blocks, whale graphic, circles and stripes on the paving are editable Blender meshes. The existing beach, water, tree and road files were unchanged.

![Blender Cycles render of the campsite paving and pitches looking toward the coast](../../renders/najeong-campgrounds-overview.jpg)
![Blender Cycles render of the southern campsite paving](../../renders/najeong-campgrounds-arrival.jpg)

- The [operator’s site plan](https://njcamping.or.kr/camping_facility/facility_map.php) established that rows A and B lie within the paved campground and are distinct from the beach walk, parking and information kiosk. Several georeferenced [public aerial-view](https://www.google.com/maps/@35.78331088283695,129.49072390794754,18z/data=!3m1!1e3) points aligned the pavement outline and the southern whale marking. Colored markings were simplified as new meshes based on visible features. Neither site-plan nor aerial imagery or textures are included in the repository or GLB.
- Pavement and paint vertices were grounded separately by sampling the same `Terrain_GampoNature_남부` triangles used in the deployed build. The model was fitted inside the pavement visible in the imagery to avoid trees and the western access road. It is not a substitute for a survey, the operator’s reservation map or exact finish materials. Vehicles, campers, interiors, electrical equipment and barriers are absent.
- The information kiosk is a separate asset assembled from public photos without a site visit. The pitches do not validate the kiosk’s road clearance. Kiosk/road collision is checked separately.

## Reproduction

```bash
WORLD_ASSETS="$(pwd)/assets/" node scripts/sample-najeong-campgrounds.ts scripts/najeong-camp-plan.json /tmp/najeong-campgrounds-context.json
blender -b --python scripts/build-najeong-campgrounds.py -- /tmp/najeong-campgrounds-context.json /tmp/najeong-campgrounds
npx --no-install gltfpack -i /tmp/najeong-campgrounds/najeong-campgrounds-raw.glb -o /tmp/najeong-campgrounds/najeong-campgrounds-city.glb -cc -kn -ke -vpf -vn 12
node scripts/verify-najeong-campgrounds.mts "$(pwd)/assets" assets/najeong-campgrounds-city.glb data/najeong-campgrounds-metrics.json --require-complete-roads
```

Four local road assets matched the main Git blobs. There were zero overlaps against 24,000 road triangles; 4,391 vertices of the actual compressed GLB were about 4.2–8.2 cm above the existing terrain, with zero overlaps at the sand and grass edges. A local run without the remaining road assets does not stand in for the production check. The complete check fails under `--require-complete-roads` if assets are missing or an intersection is detected.
