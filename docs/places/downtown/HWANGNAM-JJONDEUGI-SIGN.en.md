# Hwangnam Jjondeugi at 1078 Poseok-ro: only the sign above the right window

[Source](HWANGNAM-JJONDEUGI-SIGN.ko.md) · English · [日本語](HWANGNAM-JJONDEUGI-SIGN.ja.md)

Only the sign above the right window of the west-facing front at **1078 Poseok-ro, 283-2 Hwangnam-dong** changed. Hwangnam Sand, Hwangnam Bread on Taejong-ro, Golden 10-Won Bread and separate Daereungwon, Ulsan or other branches are unrelated. The hanok, tiles, side round plaque, windows, red base, threshold, roads, buildings and other shops stay unchanged.

## Differences visible in the photos

- The [Korea Tourism Organization listing](https://korean.visitkorea.or.kr/detail/ms_detail.do?cotid=a8264a27-3b43-4d3a-9f9b-d1312b293148) and its [frontal photo](https://cdn.visitkorea.or.kr/img/call?cmd=VIEW&id=e1ee7f09-08cb-478d-a40e-eb4fc10f7f61) confirm right-side placement, width and relative height.
- A [February 2026 close-up at the same address](https://d12zq4w4guyljn.cloudfront.net/750_750_20260201071904332_photo_acaebb7723d3.webp) shows white faces and dark dimensional letter bodies. A shallow channel supports the lower letters rather than a full-height panel. A [June 2026 exterior photo](https://gosary.tistory.com/449) confirms this layout and warm light under the eaves. The left marker differed by photo date; it was not traced. No original photos, brand vectors, menus, products, people or interiors are distributed.
- [Current OSM way 1480931697](https://www.openstreetmap.org/way/1480931697) and [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) zoom 19 corroborate the building east of Poseok-ro and original front. © OpenStreetMap contributors, ODbL. The footprint’s length is not the sign width. Original packed shop position and rotation remain.

The previous sign was about 3.02 m wide but only 22 cm high, stretching all five characters. It is now 1.8–2.1 m wide with an approximately 32 cm body above the right window. Each 황남쫀드기 character was typeset in black casing with a white face. Shallow channel and trim relief, multiple metal mounts and a narrow yellow exterior strip are separate meshes. Character size, depth and lighting intensity are approximate, not measured in the photos. There is no actual electrical or wiring model.

## Why the original asset stays untouched

Position key and camera remain hwangnam-jjondeugi. The world-space replacement is hwangnam-jjondeugi-sign.glb. The original hwangridan-streetfronts.glb is untouched. Only successful replacement mounting hides StoreSign / SignBacking_Steel / Icon_Chili under shop_hwangnam-jjondeugi. Checks cover the three direct child meshes’ names, materials, point counts, local bounds and the shop’s transform. Duplicate nodes, shifted coordinates, changed bounds, a missing GLB or a load failure retain the original. Disabling or unmounting restores it. The round red SideSign and other shops’ same-named StoreSign are unaffected.

Integration calls updateJjondeugiSignOwnership in src/jjondeugi-sign-ownership.ts after world composition, checking actual city-detail.glb, original storefront and replacement load state. There is no new place or terrain/road cut. The reference pack SHA-256 is 4b5856d7d8d491efa4d19da7d1cb08867726421c2cd8afec313b501ff69bc2b8. Runtime uses loaded geometry and placement instead of comparing a hash string.

## Verification and reproduction

- Everything lies under the original continuous eaves and no point projects forward beyond them. Original city paving and detailed road triangles touching in plan are beneath the eaves and conservatively separated by at least 2.13 m in 3D. No road mesh changed or was hidden. This is visual intersection testing, not real access measurement or a safety decision.
- Five Node tests check real Meshopt lettering, unchanged visibility except for the three nodes, restoration on load or size mismatch, clearance from paving and no eave obstruction at pedestrian height. Standalone Chromium at 1280 × 768 and 390 × 844 composed the same GLBs and verified switching back restores the original sign.
- Run scripts/build-hwangnam-jjondeugi-sign.py in headless Blender 4.3.2, with --font NotoSansCJK-Bold.ttc and --out out/native. Compress using node_modules/.bin/gltfpack and -c -kn -km -ke -vpf -vp 20.
- Recheck against the actual surrounding pack with JJONDEUGI_PROJECT_ASSETS=assets node --test tests/hwangnam-jjondeugi-sign.test.mjs. For renders pass the unpacked storefront and city DSM to scripts/render-hwangnam-jjondeugi-sign.py as --base and --terrain; use existing road-ground.py as --ground-script. Two actual Cycles CPU views, 46 samples, 1310 × 780. Only three old sign parts were disabled for previews; original windows and hanok parts remained.

![New sign composited onto the existing front](../../renders/hwangnam-jjondeugi-sign-front.jpg)

![Oblique close-up of white letters and black dimensional housings](../../renders/hwangnam-jjondeugi-sign-oblique.jpg)
