# North bank of Bukcheon: June wildflower slope by Alcheonbuk-ro

[Source](BUKCHEON-FLOWER-VERGE.ko.md) · English · [日本語](BUKCHEON-FLOWER-VERGE.ja.md)

## Location and sources

We represented **only one dry slope of 1,056.28 m²** on the public floodplain below 405 Alcheonbuk-ro, across from the north side of Alcheon Soccer Field 2. The center is approximately 35.841430°N, 129.241329°E, WGS84. It does not overlap the Eastern Historic Site flower garden or Seocheon floodplain. This seasonal scene references **the city’s June 2025 photos** and does not guarantee plant condition, bloom density, or tree locations on any visit date.

- [Gyeongju Tourism’s June 2025 large-flowered tickseed page](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4700) identifies the spot below 405 Alcheonbuk-ro across from Alcheon Soccer Field 2. The [distant slope photo](https://www.gyeongju.go.kr/design/tour2019/img/sub/tMonth_2025/202506-16.jpg) and [flower close-up](https://www.gyeongju.go.kr/design/tour2019/img/sub/tMonth_2025/202506-22.jpg) guide its appearance. Original photos and local people, signs, cafés, and sports facilities are not included.
- [OSM Bukcheon water 361265541](https://www.openstreetmap.org/way/361265541), [north-bank cycleway 556933606](https://www.openstreetmap.org/way/556933606), and [Alcheonbuk-ro 1353619522](https://www.openstreetmap.org/way/1353619522) were used only for placement and protected boundaries. [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 x225181–225183, y103081–103083 distinguished existing dry grass and ground marks. No original aerial imagery is included. ODbL extracts and provider credits: `data/bukcheon-flower-verge.odbl.json` © OpenStreetMap contributors.
- The water polygon is used **only as a vegetation exclusion check**. The existing regional GLB has no Bukcheon water mesh here, and daily levels, depths, and bed sections were unavailable, so no water was added. Existing terrain, river, paths, lakes, and cycling conditions are unchanged. The Blender review loads existing DSM and nearby road/paving meshes as references only.

## Modeling and checks

- Along about 104 m, we placed 3D stems, individual leaves, fine basal blades, round flower centers, and eight toothed petals. Counts are a representative arrangement, not measured natural plants: 4,132 flowering plants in three meshes, 753 mostly green plants, **4,885 roots** total. No photos or flat yellow cards.
- 107 near/far pairs use identical transforms. Distances vary slightly by batch with hysteresis in a narrow transition band. Low branches and the same petal shapes remain at the original root at distance. Meshopt stores actual render vertices and instance positions losslessly. Of 4,885 roots, 4,880 are in 102 GPU instance batches, leaving five individual edge objects. The standalone GLB is 370,656 bytes and contains no replacement water, road, or terrain patch.
- Planting sites are at least 21.39 m from the water. Actual roots are at least 21.965 m away with 0.872 m extra clearance beyond the protected line. The dry boundary is clear of existing asphalt by 14.33 m and paving by 1.65 m. Across 376 planted samples, maximum design error against original DSM contact is 0.861 mm, without collision with original road meshes. These are virtual coordinates, not field survey precision.

## Editing, renders, and integration

- `models/bukcheon-flower-verge.blend`: individually editable roots, four variant masters, 107 spatial batches, and shared near/far master geometry. Original terrain and road review collections are excluded from the GLB.
- `models/bukcheon-verge-slope.jpg` and `models/bukcheon-verge-petals.jpg`: coordinate-based Blender Cycles renders at 1120×720, respectively a low slope view and camera centered on a flower.
- `assets/bukcheon-flower-verge.glb`, `src/bukcheon-flower-{places.json,lod.ts}`: early-summer tickseed slope and petal close-up viewpoints distinct from two previous locations. Failed loads retain the city and Bukcheon surroundings. No unconditional preload or forced June date.
- Actual local production Chromium WebGL (SwiftShader), `models/bukcheon-verge-web-{desktop,mobile,detail}.jpg`: grass at 770 px and 390 px, 17 near/90 far; flower close-up 25/82; PC wheel distant view 0/107 and return to global. Tested separate travel to Seocheon and regional fallback after load failure. Three Node tests for geography, ground contact, and near/far behavior and `npm run build` (TypeScript/Vite) passed.
- `scripts/extract-buk.py` records aerial dry geometry against OSM hints; `scripts/extract-buk-terrain.ts` extracts GLB ground/roads; `scripts/build-buk.py` builds in Blender; `scripts/pack-buk.mts` packs Meshopt; `scripts/meta-buk.py` creates app cameras. Blender Python Shapely path: `BLENDER_VENDOR`. `scripts/prepare-buk.py` generates a standard patch to integrate with modules in the current checkout.
