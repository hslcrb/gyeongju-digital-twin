# Bulguksa detailed terrain and the Tohamsan forest edge · color and normal review

[Source](BULGUKSA-TERRAIN-SEAM.ko.md) · English · [日本語](BULGUKSA-TERRAIN-SEAM.ja.md)

This was not a redesign of the temple walls, buildings, masonry, two courtyards or paths. It investigated only the **existing seam** where Bulguksa's detailed surface meets Gyeongju's regional terrain in the current web viewer. [Official hall descriptions and photographs](https://bulguksa.or.kr/bbs/content.php?co_id=palace), [an official Bulguksa landscape photo](https://bulguksa.or.kr/bbs/board.php?bo_table=forest_gallery&wr_id=195) and [Korea Heritage Service information](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1333705020000&pageNo=1_1_1_1) show that the open yards and stone naturally differ in materials and light from the trees behind them. That difference was retained. No RGB was sampled from photos taken in different seasons or lighting, and the whole area was not uniformly darkened.

## Actual cause and targeted fix

- Both current compressed GLBs were decoded to inspect actual packed surface vertices, colors and normals. The existing cut rectangle and detailed surface extent match within about 8.3 mm. Linear RGB at 5 cm inside the edge nearly matches, but the shading normals used to calculate reflected light differ by up to roughly 8°. The packed seam therefore had a **direction discontinuity rather than a major color discontinuity**.
- Barycentric interpolation on the regional mesh supplied the surface color and direction at matching positions. Only vertices less than 9 m inside the detailed Bulguksa mesh seam received a smoothstep blend toward regional normals and an RGB correction based on the nearest actual seam. The regional terrain itself is unchanged. This is not a whole-surface color blend that erases natural soil and grass differences.
- Only NORMAL and COLOR_0 of Terrain_Bulguksa_apron changed. The full original GLB BIN block stayed at its initial offset; only two new Meshopt-compressed attributes were added. Positions, indices, nodes, transforms, materials and structure, roads and canopy data did not change. Outside the border band, the format conversion moves normals by at most 4.11×10⁻⁸ and RGB is identical.
- The existing elevation mismatch between the detailed and regional surfaces at 5 cm inside the seam (up to 0.134 m) was not addressed. No original terrain shape changed, so a very fine elevation line remains in the comparison render. Resolving it requires separate, accurate geometric evidence and validation.

## Validation

For each of the four sides, decoded source and candidate were compared at 81 points each at distances of 0.05, 0.25, 1, 3, 6, 8.6 and 12 m inside the edge.

| Measurement | Before | Candidate |
| --- | ---: | ---: |
| Largest normal-angle difference over four sides, 5 cm inside | 8.041° | about 0.018° |
| Largest linear RGB difference at same points | .00543 | about .000171 |
| Cycles comparison, median JPEG luminance difference over 25 pairs at ±0.62 m north (8-bit) | 9.190 | 0.118 |
| Detailed terrain vertices / triangles | 36,839 / 72,912 | unchanged |

Seam attributes were adjusted at 5,888 vertices, and original colors preserved at 30,951 outside vertices. The candidate Blender source retains 647 objects, transforms and geometry. The two JPGs use the same review camera and 36-sample Cycles and are diagnostic images of the actual decoded models with trees and buildings hidden to isolate terrain normals. They are not production screens or photographs of an intact restored site; both retain the original small grade break.

## What to check separately in the live viewer

The current shadow configuration lets detailed Bulguksa terrain receive shadows, whereas regional Copernicus terrain enables shadow reception separately only for the Danseoksan view. Depending on weather, camera and shadows cast by trees or buildings, the impression of a white rectangle may remain independently of this color/normal seam. Lighting, vegetation and runtime settings were not changed, and this candidate makes no claim of eliminating brightness differences across the full view.
