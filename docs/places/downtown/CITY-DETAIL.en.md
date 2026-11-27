# Hwangridan-gil to old downtown Gyeongju · close-up layer

[Source](CITY-DETAIL.ko.md) · English · [日本語](CITY-DETAIL.ja.md)

## Where we rebuilt and why

The existing 250m-spaced citywide terrain and southwest historic center footprint remain. A separate Blender detail asset shares the origin (129.211°E, 35.832°N) and vertical exaggeration (2×), clipping a 1.97km by 2.72km window to show readable urban fabric along Poseok-ro and its alleys, near Daereungwon, Bonghwangdae and the central shopping area, Seongdong Market and Hwango-dong. [Gyeongju City's Hwangridan-gil guide](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4722) describes Poseok-ro, the alleys in Hwangnam-dong and Sajeong-dong and Daereungwon's west stonewall path together. The [Hwango-dong introduction](https://www.gyeongju.go.kr/webzine/GJstory/vol168/html/post/5765.html) was used to check how Bonghwangdae, the Nodong and Noseo tombs, Geumnidan-gil and the downtown shopping area relate. Official photos and guide maps were not copied into distributed assets.

Shapes from two public OSM Map XML areas were deduplicated by ID and registered in shared coordinates. The snapshot excludes editor names, address tags, contact details, business names and resident or student information. Pavement and widths use tags readable in meters or road-class approximations. Roof pitch and color and story height are model assumptions unless explicitly provided. We did not invent untagged foundations, underground remains, interiors, real materials unseen in public photos, actual lanes, elevations or traffic information. School exteriors and Gampo Port outside the current close-up scope remain independent assets.

## Data and surfaces

| Category | Final Blender generation count | Geometry and survey status |
|---|---:|---|
| Buildings | 4,000 footprints | Public outlines clipped and validated; estimated by size if floor count untagged |
| Pitched roofs | 508 | Mapped gabled/hipped roofs or low regular candidates near Poseok-ro; major axis, ridges and eaves are estimates |
| Roads and paths | 1,116 ways | Public alignments; display widths and colors vary by class, and bridges/tunnels are excluded from close-up surface |
| Mapped walls | 34 ways | Alignment determines position only; stone color and simple caps are visual approximations |
| Tomb outlines | 59 | Rounded shapes from public `historic=tomb` outlines; mound heights and burial features not surveyed |
| Green space and trees | 62 areas, 43 tree points | Mapped green boundaries and tree points; species, crowns and heights approximate |
| Rendering cost | 27 material/use batches, 82,828 faces | Down from 188,100 source faces by deduplicating coordinates and using join fans only at bends |

We reused triangle interpolation from the existing map terrain. The 30m grid interpolates the existing 250m elevation more smoothly; it is not a newly acquired DEM resolution. Long road surfaces sank under terrain, so segments were divided to 10m or less. Our first attempt wasted faces by adding octagonal joins even at collinear subdivisions. The final version uses vectors on both sides of each join to detect real bends and stores identical vertices only once per material/use. This reduced both Blender and GLB sizes and unnecessary road overlaps. The approach is reusable, but complex intersections and some projections onto terrain need more precise data.

| Poseok-ro and Daereungwon | Bonghwangdae and Hwango-dong blocks |
|---|---|
| ![Hwangridan-gil and the tombs generated in Blender](../../renders/hwangridan-nightfall.jpg) | ![Northern downtown blocks and greenery generated in Blender](../../renders/gyeongju-north-blocks.jpg) |

## Regeneration

With the existing `data/gyeongju-scene.json.gz` and the downtown snapshot below, regeneration works offline. The Shapely 2.1.2 wheel must match the installed Blender Python ABI. Blender 4.3.2 in the work environment uses 3.13, so the existing 3.12 wheel could not be used. The GLB has no editor cameras or lights.

```sh
# 원자료를 다시 취득할 때에만:
curl -fsSL 'https://api.openstreetmap.org/api/0.6/map?bbox=129.201,35.827,129.226,35.840' -o /tmp/citysouth.osm
curl -fsSL 'https://api.openstreetmap.org/api/0.6/map?bbox=129.201,35.839,129.226,35.854' -o /tmp/citynorth.osm
python scripts/city-source.py data/city-detail.json.gz /tmp/citysouth.osm /tmp/citynorth.osm
# 기준 환경 Blender 4.3.2 / Python 3.13 / Shapely 2.1.2:
BLENDER_VENDOR=/absolute/path blender -b --factory-startup --python-exit-code 1 \
  --python scripts/city-model.py -- data/gyeongju-scene.json.gz data/city-detail.json.gz out/city --render
cp out/city/city-detail.blend models/
npx --no-install gltfpack -i out/city/city-detail.glb -o assets/city-detail.glb -cc -vpf -vn 12 -kn -km
```

Acquisition bounds and SHA-256 are in `inputs` in the compressed JSON. OSM © OpenStreetMap contributors, [ODbL and copyright](https://www.openstreetmap.org/copyright). Copernicus World DEM source and attribution are in the [existing sources document](../../data/SOURCES.ko.md). Place names are camera points of interest for scene navigation, not directions or facility status. Seongdong Market's camera target uses the public map polygon's mean vertex point; Bonghwangdae uses the mean vertex point of the public mound outline for the central shopping area camera. The 3D models and observed screen captures are protected project outputs as of distribution and verification; they do not change site visibility settings.
