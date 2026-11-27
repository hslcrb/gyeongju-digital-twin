# Jeonchon’s Yonggul caves: exterior rock based on public photos

[Source](GAMPO-YONGGUL.ko.md) · English · [日本語](GAMPO-YONGGUL.ja.md)

At Gampo’s Jeonchon caves, two simple semicircles were replaced by distinct fractures and erosion-shaped openings. Saryonggul has an irregular modeled opening about 7.7 m wide, steep diagonal joints, an outer rock wedge, and wet gravel. Danyonggul has a lower asymmetrical opening about 5.8 m wide and a low ridge on the north. **Widths, heights, curvature, and entrance orientation are photo-based model dimensions**, not measurements. Only the openings and the short extent visible from outside were meshed. No surveyed interior, separate nearby facilities, walking routes, admission, or safety information was included.

## Observations and approximations

- [Gyeongju Tourism’s sunrise guide](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4862) distinguishes Saryonggul and Danyonggul near Jeonchon Harbor and places Danyonggul to the north. Asymmetrical entrances, rock silhouettes, and seawater in public sunrise imagery were visual references only.
- The [2024 public exterior photo](https://gyeongju.go.kr/design/tour2019/img/sub/tMonth_2024/240627-10.jpg) from [Gyeongju Tourism’s Saryonggul overview](https://gyeongju.go.kr/tour/page.do?mnu_uid=4689) shows gray-brown fractures, diagonal scoring, steep slopes, and shadow beneath the rock. The [city’s public social photo](https://www.welfarehello.com/community/hometownNews/8f292dba-61ea-48ff-8f63-6d6c7d994dcc) is a secondary reference for the asymmetrical opening and exposed reef. Photos are neither projected onto the model nor redistributed. References are not shown as real access directions.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright): Saryonggul [13763695160](https://www.openstreetmap.org/node/13763695160) (35.7920788, 129.4976747), Danyonggul [13763695163](https://www.openstreetmap.org/node/13763695163) (35.7921328, 129.4978475). The pins are about 16.7 m apart in the same world projection. [OSM public coastline 576373406](https://www.openstreetmap.org/way/576373406) anchors regional context and is not large-scale imagery or a surveyed cave elevation.
- The model shows only water color and wet rock effects. It does not represent tides, depth, wave height, or safe walking windows and routes. Existing Jeonchon pinewood and Najeong beach masks and materials are untouched.

## Placement and coastline seam

- The placed `gampo-yonggul-exterior-city.blend` and packed `gampo-yonggul-exterior-city.glb` use 1 world unit = 1 km, x east, y up, −z north. The meter-scale authoring source is `gampo-yonggul-exterior.blend`. Its lighting, distant water, and surroundings are not shipped in the web model.
- It accompanies `gampo-nature-coast.glb`. The old shells `RockGrotto_Saryong` and `RockGrotto_Danyong` are hidden only if the replacement is render-ready and the underlying layer is present. Only `Terrain_GampoNature_암벽` receives the local clip window `[25.8447476630, 4.4035227984, 25.9527476630, 4.4825227984]`. The previous heightfield covered the entrances with a smooth slope, so only this opening is cut and joined. Existing roads, beaches, sea, and Songdaemal rocks are not hidden or replaced.
- The inset is about 108×79 m. Its seam matches boundary triangles and intersections decoded from the actually shipped base binary. The interior rock is reconstructed and uses new heights. Local water fills only the cut area not covered by the old sea for visual purposes. Surrounding existing water remains.
- See `gampo-yonggul-exterior-placement.json` for viewpoints. `동해_수평면_전촌용굴_입구경관` is an optional surface following the East Sea renderer’s naming rule.
- Reproduction: run `node extract-baseline-terrain.ts assets/gampo-nature-coast.glb packed-rim.json`, then `blender -b --python-exit-code 1 --python build-yonggul.py -- models/gampo-nature-coast.blend out packed-rim.json`. Pack with `gltfpack -i out/gampo-yonggul-exterior-city-raw.glb -o out/gampo-yonggul-exterior-city.glb -cc -kn -ke -noq` to preserve coordinates. JavaScript uses the project’s Three dependency. Load old and new with the same GLTFLoader/Meshopt combination to check the seam alongside Blender.

Verification measures **the seam between two digital meshes**, not field survey error. Three.js opened both deployed GLBs; all 63 matched land boundary rays met, with a maximum height difference of about 0.41 mm. Blender rechecked 258 common boundary points and confirmed that rays through both entrance centers passed while higher rays hit rock. The distributed asset contains 10 meshes and no background or source photos.

[Jeonchon Yonggul in the original editable Blender file](../../../models/gyeongju-night-facilities-04.blend)

![Cycles view of the Saryonggul entrance and layered rocks](../../renders/gampo-yonggul-saryong.jpg)
![Cycles view of Danyonggul’s distinct rock profiles and seaward opening](../../renders/gampo-yonggul-danyong.jpg)
![Cycles overview: both openings and the existing continuous coast](../../renders/gampo-yonggul-coast-context.jpg)
