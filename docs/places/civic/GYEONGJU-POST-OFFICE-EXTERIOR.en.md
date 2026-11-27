# Gyeongju Post Office exterior in Hwango-dong

[Source](GYEONGJU-POST-OFFICE-EXTERIOR.ko.md) · English · [日本語](GYEONGJU-POST-OFFICE-EXTERIOR.ja.md)

This model covers the exterior and narrow pavement directly in front of the building at **136 Hwarang-ro (188 Hwango-dong)**, as verified in November 2026. It does not show the newer Hwangseong-dong building or nearby auxiliary sites. Recognition features are the red brick front and rounded ends, gray panels, metal window bars, shallow dark canopy and external sign. Interiors, operations, parcels and staff circulation, equipment and security, notices, waiting facilities, vehicles and people were not modeled. Windows are dark, opaque surfaces seen from outside.

## Evidence

- [Korea Post's official address](https://www.koreapost.go.kr/780/subIndex/3556.do) and [Korea Post's history](https://www.koreapost.go.kr/780/subIndex/4586.do) distinguish the existing building covered here.
- The [Gyeongju Newspaper's public front photograph of November 13, 2026](https://www.gjnews.com/news/view.php?idx=86089) is the latest public exterior we checked. It shows gray stone panels, dark windows and the upper red name strip. The original image, institution logo and communications equipment are not included; the name is separate generic Hangul mesh lettering, not a copy of the logo.
- [OpenStreetMap post office node N1780100950](https://www.openstreetmap.org/node/1780100950) v3 has a name and location, but no matching building-outline way was available in the public query area. We compared the two rounded front ends and top and bottom silhouettes on a north-up z18 [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) tile to create an approximate WGS84 shell outline. Neither the tile nor the press photograph is embedded in GLB or Blender. Unseen sides and rear are simple closed walls. This is not a measurement of shell height, the rear massing, joints, steps or actual site elevation.
- The approximate center is 35.844206°N, 129.215748°E. We interpolated two Copernicus DSM triangles from the deployed-equivalent regional `gyeongju.glb` (Git blob `936fec0a7e2bb40502693912f4f647e30812f7dd`). The reference ground is shown at 92.80674 m; the near paving is +0.054 m. The center from 12 locally checked detailed city triangles was 92.80166 m (about 5.1 mm difference). These are virtual-world placement elevations, not field surveys.
- The **local detailed-city comparison** found zero overlap of the existing building/pavement outline with existing building or road triangles, and zero building candidates in a conservatively expanded area of the original city OSM data. The regional model, central roads/street assets and neighboring former Gyeongju Station GLB were checked separately. The city detail and road originals were not modified, and this package adds no proxy mask. If the map or city GLB changes, `inspect-post-office-context.ts` again exports the intersecting triangle index ordinals and all candidate source rings in the area.

## Assets and reproduction

The Blender asset is editable in meters, with shell and sign, facade and roof, and render studio separated. The GLB excludes the terrain studio, photographs and textures and retains the model shape using unquantized Meshopt encoding. The existing continuous-world streamer mounts it when nearby or selected directly. Viewer selection: `?place=gyeongju-post-office`.

```sh
python scripts/derive-gyeongju-post-office.py post-public-map.osm data/gyeongju-post-office-exterior.json
node scripts/inspect-post-office-context.ts assets data/gyeongju-post-office-context.json
python scripts/prepare-post-office-place.py src/gyeongju-post-office-exterior-place.json
blender -b -t 8 --python-exit-code 1 --python scripts/build-gyeongju-post-office.py -- build-post-office --render
gltfpack -i build-post-office/gyeongju-post-office-exterior.glb -o assets/gyeongju-post-office-exterior.glb -cc -noq -kn -km
node --test tests/gyeongju-post-office-exterior.test.mts
npm run build
CHROMIUM=chromium SHOT_DIR=build-post-office node tests/browser-gyeongju-post-office-exterior.ts
```

Use Noto CJK for Hangul or pass a font with the Blender generator’s `--font` option. We verified the Blender Cycles overview and front shot and a third image from the real Chromium viewer.

The final GLB weighs 420,732 bytes and contains 25,217 triangles, 45 draws grouped by material, and no images. We reopened the 457,435-byte Blender source with 25 editable meshes, including one render ground. The production build and the two Node tests for placement and integration passed.
