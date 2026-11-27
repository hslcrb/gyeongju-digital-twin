# Three shopfronts on Poseok-ro, Hwangridan-gil: first development record

[Source](HWANGRIDAN-STREETFRONTS.ko.md) · English · [日本語](HWANGRIDAN-STREETFRONTS.ja.md)

> For current façades, day/night rendering and new build commands, see the [second record](HWANGRIDAN-DAY-NIGHT.ko.md).

## Scope and map placement

Three storefronts sit over anonymous building shells in the Hwangridan downtown model, not at a separate display origin. Existing OSM building footprints are selected, and Blender meshes and GLBs use the same origin, projection and height function. Comparison with original Poseok-ro centerline OSM [1000945164](https://www.openstreetmap.org/way/1000945164) places Hwangnam Jjondeugi east of the road facing west, and Gyeongju Golden Ten-Won Bread at 1083 and Gabae Hyangju west of the road facing east. Address points do not replace polygons. If a pin lies in a walkway or behind the building, compare the parcel and nearby outline and place the façade on the long street edge, still marked as an estimate.

| Model | Address and evidence | Geometry |
| --- | --- | --- |
| Hwangnam Jjondeugi | 1078 Poseok-ro, 283-2 Hwangnam-dong. [Korea Tourism Organization shop photo](https://korean.visitkorea.or.kr/detail/ms_detail.do?cotid=a8264a27-3b43-4d3a-9f9b-d1312b293148), [road address and building number copy](https://findby.co.kr/details/38166-471303305063-st-652b3d998c641f9e389cc302), [June 2026 site photo](https://gosary.tistory.com/449), [OSM 1480931697](https://www.openstreetmap.org/way/1480931697) | Left wooden boarding, serving window, red lower front, blue-gray tile channels and round rafter tips, separate order-window lettering and horizontal sign. Photos of other branches were not mixed in. |
| Gyeongju Golden Ten-Won Bread | 1083 Poseok-ro, 278-1 Hwangnam-dong. [2024 photo at the same address](https://www.diningcode.com/profile.php?rid=6gSqby0EyG05), [address and public ground-floor summary](https://www.zimssa.com/real-estate/4713011000102780001009702), [OSM 1480372693](https://www.openstreetmap.org/way/1480372693) | Yellow frontage, two serving bays and central post, boarded gable and blue-gray roofline. Another Poseok-ro outlet referred to as a flagship was not used. A round 10 badge is a motif, not a currency design reproduction. |
| Gabae Hyangju | 1063 Poseok-ro, 303-9 Hwangnam-dong. [City guide and public photos](https://search.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=6866&mnu_uid=2287), [official front photo](https://gyeongju.go.kr/upload/content/thumb/20211230/C584E454C7244DC7BE5291A400B16032.jpg), [OSM 1483599815](https://www.openstreetmap.org/way/1483599815) | Photo-confirmed gray-beige brick, metal frames, left entry, broad right glazing and central address plate. |

## Building-register facts versus estimates

- The [national building register cover data](https://www.data.go.kr/data/15044720/fileData.do), [BuildingHUB API](https://www.data.go.kr/data/15134735/openapi.do), and [building spatial data](https://www.data.go.kr/data/15029175/standard.do) were considered. The API requires a service key, and original cover records or plans for the three parcels could not be checked. No official surveyed heights, areas or wall lengths are claimed.
- For 1083 Poseok-ro the republished summary indicates one aboveground story. The shop pin and central building address differ by about 16 m. The nearest footprint is about 1.38 m from the building address and its road-west side was selected. Parcel records and field survey have not confirmed placement. The numbers for 1078 and 1083 are public **building management numbers**, not register cover-record IDs. A third-party Gabae Hyangju summary shows one story and roughly 21 m², but could refer to another unit or shop at the address; area was not used for mesh calculation.
- Outlines come from the repository OSM extract and ground elevations from regional DSM samples. Road width, sidewalk steps, rear surfaces, structure, height and interiors cannot be read directly from photos and are approximate. Photos are not textures. Lettering, glass, tiles, bricks and sign panels are separate meshes. The photographs have different dates, so this does not represent current ads, menus or hours.
- Mesh anchors share world X/Z; Blender source uses kilometer coordinates. Elevation is doubled only at the base. The replacement cut is [minX,minZ,maxX,maxZ] with 0.30 m margin. The root node frames one shop at a time.
- Only **three sites** were photo-verified here. Not all shops and cafés on Hwangridan-gil have modeled façades. Keep all other city shells.

## Production stills

These stills were generated from the models. A paving card for verification appears only in renders, not in Blender or GLB source. Reference photos are not republished.

| Hwangnam Jjondeugi | Gyeongju Golden Ten-Won Bread | Gabae Hyangju |
| --- | --- | --- |
| ![Timber opening and red lower front](../../renders/hwangnam-jjondeugi-streetfront.jpg) | ![Gable and yellow sign](../../renders/gyeongju-sipwonppang-streetfront.jpg) | ![Left entry and wide right window](../../renders/gabae-hyangju-streetfront.jpg) |

## Regeneration and verification

```sh
blender -b --python scripts/hwangridan-streetfronts.py -- /tmp/hwang-shops --batang /path/to/GowunBatang-Bold.ttf --dodum /path/to/GowunDodum-Regular.ttf --places src/hwangridan-streetfronts-places.json --render
npx --no-install gltfpack -i /tmp/hwang-shops/hwangridan-streetfronts-raw.glb -o assets/hwangridan-streetfronts.glb -cc -vpf -vn 12 -kn -km
cp /tmp/hwang-shops/hwangridan-streetfronts.blend models/
node --test tests/hwangridan-streetfronts.test.mts
```

If Noto Sans CJK Bold is not in the default path, supply --font to Blender. Text converts to mesh and needs no separate web font request. Tests read the actual final asset with Three.js GLTFLoader and Meshopt and check all three models, unique source ways, valid terrain placement and height, sign and glazing meshes, and regional position and size bounds.
