# Tomb of Kim Yusin, Gyeongju: mound and zodiac reliefs on the retaining stones

[Source](KIM-YUSIN-TOMB-EXTERIOR.ko.md) · English · [日本語](KIM-YUSIN-TOMB-EXTERIOR.ja.md)

We modeled **the one burial mound visible today** on the foothills of Songhwasan in Chunghyo-dong. Facing and support stones lie beneath the grass dome. Shallow zodiac figures, paving slabs, and double stone railings are visible at different depths. The existing Tomb of King Taejong Muyeol and Bae-dong Samneung models were neither moved nor copied. Grave markers, offering tables, other facilities, and earlier appearances were not added. No interiors, burial structures, underground areas, or access routes are in the file.

## Sources and reconstruction scope

| Item | Evidence | Application |
|---|---|---|
| Designation, circular mound, and external stonework | [Korea Heritage Service designation](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1333700210000&pageNo=1_1_1_0), [Digital Heritage](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1333700210000&ctptUid=13898859673697200668), [Gyeongju Tourism](https://www.gyeongju.go.kr/tour/page.do?chaNo=3239&cmd=2&mnu_uid=4798) | Public photos and descriptions show the grassy mound, repeating carved and uncarved retaining stones, and separate railings. |
| Dimensions and stone repetition | [NRICH Korean archaeology encyclopedia](https://portal.nrich.go.kr/kor/archeologyUsrView.do?idx=4920&menuIdx=797) | The model adopts 15.80 m diameter, 5.32 m height, 24 facing and 24 support stones, and 38 rail posts. [Korea Tourism Organization English guide](https://english.visitkorea.or.kr/svc/contents/contentsView.do?vcontsId=92241) gives a different boundary-post count; this is not an on-site count. |
| Outline and relief | [Local Culture photos and text](https://ncms.nculture.org/stonecraft/story/5041), [Korea Heritage Agency public photos](https://kh.or.kr/brd/board/741/L/menu/740?bbIdx=111408&brdType=R&searchField=&searchText=&thisPage=1) | References show horizontal courses, two rails, and the dragon relief’s right-side animal head, garment folds, rod-like object, and shallow relief. No original images, rubbings, or scans included. |
| Location | [OSM mound node](https://www.openstreetmap.org/node/4706090139), [OSM precinct](https://www.openstreetmap.org/way/525069070), [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) | Cross-checked the node against the center of the circular form in imagery. Precinct polygon was for approximate bounds only. Photos were review-only. [OSM attribution](https://www.openstreetmap.org/copyright). |

The Korea Heritage Service and city give about **30 m**, whereas NRICH gives **15.80 m**. The sources do not explain which diameter each measures. Rather than force 30 m onto the mound, we separated the distinct grassy body and railings. Grass base diameter is about 15.8 m, retaining-stone outer radius about 8.41 m, and rail center radius 9.69 m. Grass curvature, individual cross-sections, stone color, zodiac heads, and folds are approximate. Except for the dragon reference, individual damage and orientation errors were not matched. The zodiac arrangement uses public descriptions and common compass order, not individual surveys of all 12 stones.

## Placement and contact

- WGS84 anchor `129.1909762 E, 35.8457494 N`; relative to project origin `(129.211, 35.832)`, east `-1805.1423699589m`, north `1528.8635244069m`. Three.js scene units are km and north is `-Z`.
- A ray against actual packed terrain yields center ground `Y=134.008544921875m`. Place elevation `67.0042724609375` accounts for 2× vertical scaling. New mound and stones use meters above that surface.
- Unlike public photos, the regional DSM drops meters on both sides of the railing and would hide the retaining stones. `Yusin_DSM_PhysicalInset` replaces only the **22.70 m square** immediately below the mound, leveling the center and matching existing height at the perimeter. We compared 16 real grid boundary points.
- Replacement bounds `[-1.8164923699588973,-1.5402135244068995,-1.7937923699588973,-1.5175135244068998]`. Only the DSM in `gyeongju.glb` is masked after the new GLB loads successfully; failure preserves original ground. The area is inside the OSM precinct and does not intersect neighboring mapped path centerlines. Roads, canopy, forest, and city models are not masked.
- No runtime vegetation exclusions were added. The center 24 m ESA cell has no canopy classification; the nearest procedural trunk sample is about 10.74 m outside. This is not a real tree location. Preview only adds forest silhouettes based on the same ESA canopy. The world GLB excludes surrounding trees.
- Place `kim-yusin-tomb`, GLB root `kim-yusin-tomb-focus`, recommended Three camera vector `[.366,.11,.931]`. Flight ground priorities: `Yusin_DSM_PhysicalInset` 2, `Yusin_GrassMound_Exterior` 5. Stonework is not included in flight-ground input.

## Verification

Three.js checked anchor, heights, rail posts, and rails after Meshopt packing. We tested external rays on all 12 reliefs, 30° spacing, and shallow surface relief. Against actual packed project terrain, all 16 boundary heights differ by under 4 cm and no upper collider proxy was present. Rebuilt raw GLB and metrics JSON matched byte for byte in a separate directory. Two Cycles shots share the editable source: mound with railing, and the dragon relief. Close-up is model review, not a guide to viewing positions.

![Mound and stone railings in Cycles](../../renders/kim-yusin-tomb-precinct.jpg)

![Shallow dragon relief in Cycles](../../renders/kim-yusin-tomb-hoseok.jpg)

Regeneration requires the decoded terrain GLB and `scripts/road-ground.py`. Web verification uses the packed terrain unchanged.

```sh
blender -b -t 3 --python-exit-code 1 --python scripts/build-kim-yusin-tomb-exterior.py -- --terrain "$DECODED_TERRAIN" --ground-script scripts/road-ground.py --out out/native
gltfpack -i out/native/kim-yusin-tomb-exterior.glb -o assets/kim-yusin-tomb-exterior.glb -c -kn -km -ke -vpf -vp 20
cp out/native/kim-yusin-tomb-exterior-metrics.json data/
YUSIN_PROJECT_TERRAIN=assets/gyeongju.glb node --test tests/kim-yusin-tomb-exterior.test.mjs
blender -b out/native/kim-yusin-tomb-exterior.blend -t 5 --python-exit-code 1 --python scripts/render-kim-yusin-tomb-exterior.py -- --metrics data/kim-yusin-tomb-exterior-metrics.json --terrain "$DECODED_TERRAIN" --ground-script scripts/road-ground.py --forest assets/gyeongju-forest.bin --out docs/renders
```

[Editable Blender source, installment 16](../../../models/gyeongju-night-facilities-16.blend). A square patch can look wrong even with continuous height if grass color differs. The new mesh blends the actual linear RGB of the same regional GLB triangles over about 2.45 m at the boundary. We checked 16 original heights and inner edge colors independently. Maximum regression RGB vector difference fell from about 0.189 to 0.0025. Mound, retaining stones, trees, and roads were unaffected.

![Exterior mound joined to surrounding terrain, actual app](../../renders/kim-yusin-tomb-browser.jpg)

After matching color, steep pieces still received light differently from the original ground, leaving a visible seam. Surface directions now blend gradually from the same source triangles. Maximum angle difference fell from 59.16° to 1.04°. We reopened the final source to verify custom surface directions and captured Cycles and web once more.
