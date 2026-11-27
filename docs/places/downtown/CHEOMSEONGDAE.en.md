# Cheomseongdae Observatory, Gyeongju: exterior

[Oblique front render](../../renders/cheomseongdae-exterior.jpg) · A close-up exterior model replacing the conceptual silhouette in the Gyeongju digital twin. It is not a 3D scan or a model for conservation or structural assessment.

## Verified references

- The [Academy of Korean Studies’ Encyclopedia of Korean Culture](https://encykorea.aks.ac.kr/Article/E0002925) provides the dimensions used here: a two-tier platform with lower and upper side lengths of 5.36 m and 5.18 m (combined height 0.79 m); a 27-course body (8.08 m); circumferences of 16 m, 11.7 m, and 9.2 m at courses 1, 14, and 27; an opening of about 0.95 m across courses 13–15; and an overall height of 9.51 m. The platform’s orientation of 19° east of south, the opening’s 16° east of south, and the summit’s 8° west of south are modeled separately. The two tiers of 井-shaped stone frames and exposed long blocks at courses 19, 20, 25, and 26 are separate volumes.
- The [Korea Heritage Service digital heritage service](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1113700310000&ctptUid=13898859665995200028) corroborates the platform, bottle-shaped cylinder and summit, the 27 courses, and the structure filled below the opening and hollow above it. Its overview says about 9 m; the model uses the encyclopedia’s more specific dimensions.
- The [encyclopedia’s right-side photograph](https://devin.aks.ac.kr/image/e75c22d0-8f0a-42e7-a60c-993a6bea888d?preset=page), [2006 summit view](https://devin.aks.ac.kr/image/c72d5384-1e3b-4f1d-acd4-31bc1a029641?preset=page), and [close frontal photograph](https://www.trip.com/moments/detail/gyeongju-431-137087610/) show the wide base of the body, gradual taper, granite surface, irregular joints, sill and 井-shaped stones. No pixels or textures from these photographs were reused.

## Reconstruction scope

The reference circles above and below each course were interpolated. A deterministic seed creates wedge-shaped stones with gaps and minor wear. A real opening spans three courses, exposing inner surfaces. Individual outlines, colors and wear, small variations in course radius, projections of long stones, summit joints and platform divisions are photo-informed estimates. A simple light-blocking surface inside prevents bright gaps from shining through. The east slab on the summit is an approximation for exterior depth; the full interior and approaches are not modeled. No settlement or tilt was added without survey evidence.

The Blender authoring scene uses **meters** and includes render-only grounds. The GLB uses the existing Cheomseongdae place anchor: 720.5 m east, 300.3 m north, at display elevation 88.4 m, or viewer XYZ `[0.7205, 0.0884, -0.3003]` km. The existing twofold terrain elevation applies only to placement; the structure itself is not doubled. The buff sand, grass, lighting and sky are illustrative and not included in the web GLB. Blender’s procedural grain and fine relief remain in the editable source; the web uses per-stone color, closed geometry, and joints without textures.

## Reproduction and checks

Run from the repository root. The build used Blender 4.3.2 and the repository-pinned gltfpack.

```sh
blender -b --factory-startup -t 4 --python-exit-code 1 --python scripts/cheomseongdae.py -- .
npx --no-install gltfpack -i assets/cheomseongdae.raw.glb -o assets/cheomseongdae.glb -cc -vpf -vn 12 -km
node --test tests/cheomseongdae-exterior.test.mts
```

We decoded the GLB with Three.js GLTFLoader and MeshoptDecoder and checked file size, position, and the dimensions of the platform and the complete structure. A ray through the middle of the square opening should pass the first surface and hit the back wall; a ray beside it should hit the front stones first. That asset check is separate from regional viewer integration or production deployment.
