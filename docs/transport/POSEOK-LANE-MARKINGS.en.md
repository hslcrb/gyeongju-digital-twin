# Approach lanes on Poseok-ro and Cheomseong-ro

[Source](POSEOK-LANE-MARKINGS.ko.md) · English · [日本語](POSEOK-LANE-MARKINGS.ja.md)

The Poseok-ro–Cheomseong-ro intersection is a representative site examined separately within Gyeongju’s citywide road model. The existing output counts 21,152 roads, 781 visible segments with lane-count tags, and 30 locations with evidence of crossing markings (`data/road-detail-metrics.json`). This work does not replace the citywide model; it adds lane markings up to about 60 m along the four approaches.

![Poseok-ro–Cheomseong-ro intersection inspected in Blender](../renders/poseok-lane-markings.jpg)

- The inputs were [OpenStreetMap traffic signal node 436597965](https://www.openstreetmap.org/node/436597965) and four road centerlines with publicly available pavement and lane tags. Poseok-ro is marked as two lanes south of the junction and one-way, one lane toward the junction to the north. Both Cheomseong-ro approaches only have an asphalt tag, so their centerlines for opposing traffic are approximations, not field observations.
- There are eight white edge lines, three yellow centerlines, and four stop lines. All markings are estimates rather than field measurements of layout or style. No undocumented crosswalks or directional arrows were added.
- The paint is an editable solid mesh 1 cm thick, not an image or single plane. Each vertex was draped by sampling the finished road GLB. The asphalt center height of 76.020 m is a **project visualization coordinate**, not real-world elevation.
- Evidence and model cross-sections: `data/poseok-lane-markings.json`. © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright).

## Reproduction
```sh
node scripts/unpack-world-glbs.mjs out/world-editable
blender -b -P scripts/build-poseok-lanes.py -- \
  --survey data/road-streetscape.osm.odbl.json.gz \
  --base out/world-editable/road-network-central.glb \
  --out assets/poseok-lane-markings.glb --metrics data/poseok-lane-markings.json
node --test tests/poseok-lane-markings.test.mts
blender -b -P scripts/render-poseok-lanes.py -- \
  --editable out/world-editable --paint assets/poseok-lane-markings.glb \
  --metrics data/poseok-lane-markings.json --output docs/renders/poseok-lane-markings.jpg
```
