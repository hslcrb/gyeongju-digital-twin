# Barada’s bright end wall across from Gampo Harbor

[Source](GAMPO-BARADA-FRONTAGE.ko.md) · English · [日本語](GAMPO-BARADA-FRONTAGE.ja.md)

To extend the depiction of everyday streets beyond Hwangridan-gil, we added one public storefront elevation at **158-2 Gampo-ro, Gampo-eup**, by Gampo Harbor. It is a different address from Gampo Public Market, Yongoreum Plaza, and the breakwater lighthouse. From Gampo-ro, its main features are the clean concrete outline, asymmetrical end wall, blue multipane window and narrow vertical windows, low glass door and short blue canopy, and two deep rectangular recesses above the right-hand corner. Rather than recreating the whole building as a white volume, we modeled only the photographed northwest end wall and its short return, about 2.82 m deep. The harbor-facing opposite side, rooftop, interior layout and furnishings, staff and customers, original logo and photos, and the circular artwork next to the sign are not included.

## What was matched

- The large blue window’s metal subdivisions, joints and offsets in the bright concrete, deep corner sills, and door handles are separate meshes, not flat color applied to a plane. The windows use several tones of opaque blue-gray reflective material rather than revealing the sea or the interior.
- “BARADA” on the front and “Coffee & Bakery” on the return reproduce only words legible in public photos. They are 3D mesh lettering typeset again with an ordinary font. The company’s original lettering artwork, graphics, and logo were neither extracted nor copied.
- The city’s 2023 photo shows no cover above the entrance. A September 2024 front photo at the same address shows a blue-gray gabled canopy and dark aluminum trim, which were added. Pale concrete paving and ochre gravel at the base follow the existing DSM in a short strip roughly 1.4 m wide and a small footing. Its 472 fixed stone motifs are meshes that convey texture, not a count or survey of actual stones or steps. The surrounding parking lot, carriageway, signs, and streetlights were not reproduced.

## Sources and accuracy

- The [Gyeongju travel listing for Barada](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=7265&mnu_uid=4812) provides the address and map coordinates (129.50314326655 E, 35.80772348149 N). The [city exterior photo](https://www.gyeongju.go.kr/upload/content/thumb/20231206/727BBFC0B7C1465C93D2460B75A2E470.jpg) confirms the asymmetrical end wall, windows, signs, and two square recesses. The [city Gampo travel guide](https://gyeongju.go.kr/tour/page.do?mnu_uid=4672) and [September 17, 2024 exterior photo at the same address](https://k-sein.tistory.com/586) helped compare location, the newly visible canopy, and the building shell. Unverified later changes were not added. The model makes no claim about opening hours or current operation.
- The map positions of [OSM Gampo-ro 1499253493](https://www.openstreetmap.org/way/1499253493), [wharf connector 1160838181](https://www.openstreetmap.org/way/1160838181), and [Gampo Hanggu-gil 1080695320](https://www.openstreetmap.org/way/1080695320) were compared with the roof and street orientation in [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) at zoom 18. © OpenStreetMap contributors, ODbL. **We did not find a confirmed OSM building polygon for this shop.** Orientation, width of about 8.73 m, exterior height of 15.37 m, and window dimensions are estimates from photo proportions and orthophotography, not drawings or surveys.
- Source photos, aerial tiles, murals, and original brand files are not in the repository. Only newly made generic lettering and meshes identify the place.

## Why this location

The initial Gampo Kkakji-gil candidate, 1925 Gampo, had enough public photo and location evidence, but the current regional DSM dropped 5.0 m over about 8.2 m. It would bury half the photographed frontage or require a large terrain and road cut, so it was not integrated. At Barada, front footing samples run from about 13.74 to 13.11 m; the low stucco edge and steps meet the modeled ground without intersecting the road. The regional DSM’s 25 m grid cannot establish the real threshold to the centimeter, but this site could preserve the observed exterior without changing the ground in front.

## Placement and verification

| Item | Value |
| --- | --- |
| Place / GLB focus | gampo-barada-frontage / gampo-barada-frontage-focus |
| WGS84 facade target | 129.50308373579 E, 35.80779048322 N |
| Facade center (east/north m), display Y | 26331.43379149 / −2692.09069505 / 13.40307617 |
| Place height input | 10.476538085938 (target 7.55 m above ground, allowing for existing 2× conversion) |
| Authored eye | [−17.2, 1.05, −10.8]m / default FOV 49°, mobile minimum horizontal FOV 53° / near 0.18m |
| Placement coordinates | Gyeongju origin [129.211 E, 35.832 N], x east, y up, −z north, units km |

We raycast the original packed Gampo DEM at nine front footings, eight short return footings, and four aggregate points. Triangle separating-axis tests against actual Gampo and national-route connector asphalt and original building roofs checked that the new elevation occupies none of those surfaces. Roads, coast, and greenery are neither cut nor hidden. Gampo Market, Yongoreum, Jeonchon Yonggul, Gampo South Breakwater, and Songdaemal Lighthouse layers are unchanged. The world-space overlay shows only once gampo.glb loads and needs no separate mask. Real model data confirmed no terrain or building obscures the door, short canopy, windows, or store name from the place camera.

### Reproduction

1. Run scripts/build-gampo-barada-frontage.py in headless Blender. Pass the decompressed original gampo.glb to --terrain, repository scripts/road-ground.py to --ground-script, NotoSansCJK-Bold.ttc to --font, and out/native to --out.
2. Build assets/gampo-barada-frontage.glb with Node gltfpack options -c -kn -km -ke -vpf -vp 20 and copy the metrics JSON from out/native to data/.
3. With actual packed Gampo-area assets in place, run GAMPO_PROJECT_ASSETS=assets node --test tests/gampo-barada-frontage.test.mjs.
4. Open the editable .blend and run scripts/render-gampo-barada-frontage.py. Use the same inputs in the order --terrain, --ground-script, --metrics, and --out. This is actual Cycles CPU at 45 samples and 1300×780; Gampo terrain and nearby road fragments were loaded only for review. The preview camera, lights, and existing roads themselves are not in the new GLB.

![White Gampo-ro end wall, blue windows, and aggregate apron](../../renders/gampo-barada-public-end.jpg)

![Two deep rectangular recesses and vertical lettering on the short return](../../renders/gampo-barada-public-oblique.jpg)
