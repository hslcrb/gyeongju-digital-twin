# Hwangridan-gil and Nodong-dong · Storefronts, second pass, day and night

## What changed on the map

| Model | Evidence and scope | Day render |
| --- | --- | --- |
| Olivee | [City address listing](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=7295&mnu_uid=2287) and [façade and courtyard photographs](https://kr.trip.com/moments/detail/gyeongju-431-119446416/). Light-green alley gate, address plate 7-6, wood-and-glass door, low bench and plant pots are separate meshes. | [View](../../renders/street-olivee.jpg) |
| No Words | [City listing: second floor at 744 Taejong-ro](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=22&mnu_uid=2287) and [entrance photograph](https://kr.trip.com/moments/detail/gyeongju-431-144822344/). Green frames, square white tiles and joints, and a small red sign are modeled on the building. Floor height is approximate. | [View](../../renders/street-no-words.jpg) |
| Hwangnam Jutaek | [City address listing](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=379&mnu_uid=4812) and [contractor’s photographs](https://www.coteacote.co.kr/INNERCIRCLE/?bmode=view&idx=6681657). Pale plaster, wooden lattice, vertical sign, gravel courtyard, tables and chairs are included. One verified front building was the reference. | [View](../../renders/street-hwangnam-jutaek.jpg) |
| Hwangnam Toad Restaurant | [City address listing](https://www.gyeongju.go.kr/tour_bak/page.do?cmd=2&con_uid=7482&mnu_uid=2287) and [Korea Tourism Organization’s entrance photograph](https://korean.visitkorea.or.kr/detail/ms_detail.do?cotid=fe89168c-6d2f-44c1-8236-9e7ebbe070e0). Individual bulbs in the red portal, a recessed entrance, stone treads and bamboo are separate geometry. | [View](../../renders/street-hwangnam-toad.jpg) |
| Premium Dance Studio | The [official channel](https://www.youtube.com/channel/UCBatunD4YgAwzy8Xrd1ucOw) gives **4 Jungang-ro 29beon-gil, second floor**, lot 104-2 Nodong-dong. Coordinates and the near OSM footprint were checked, but without a verified front photograph the second-floor windows and sign are conceptual. No other businesses or interiors were added. | [View](../../renders/street-premium-dance-studio.jpg) |
| Hwangnam Jjondeugi, Gyeongju Golden 10-Won Bread, and Gabae Hyangju | The previous addresses and models remain. Building on the [first pass evidence](HWANGRIDAN-STREETFRONTS.ko.md), blue-gray eaves and a red lower front, a yellow sign and wooden gable, and brick and glass respectively received distinct gloss and finer surface finishes. | [Jjondeugi](../../renders/street-hwangnam-jjondeugi.jpg) · [10-Won Bread](../../renders/street-gyeongju-sipwonppang.jpg) |

Selecting a place on the map moves the viewer to its front. Building outlines come from the existing OpenStreetMap urban snapshot. The [place ledger](../../../src/hwangridan-streetfronts-places.json) records address, elevation, photo links, OSM way and scope. Up to **11** areas can remove overlap (eight shops or the studio, plus three existing areas); they do not cut roads or terrain. An address point is not assumed to be the threshold or parcel center. This is not a surveyed reconstruction of every shop on the street.

## Photographed sky, star directions, and shadows

The times below apply to the original comparison renders. The live viewer later adopted [automatic forecasts and a 96-sky library](../../engineering/GYEONGJU-SKY-ATLAS.ko.md).

- **Day, 14:30 KST:** Poly Haven’s [Kloofendal 48d Partly Cloudy Pure Sky](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky) (Greg Zaal and Jarod Guest, CC0). The HDR panorama was converted to a 1,024 × 512 JPEG for the web background and the editable source. These are photographed clouds from elsewhere, not a weather record for that date in Gyeongju. The sun direction is calculated separately from an approximation for the local date and time.
- **Night, 22:00 KST:** The zenith area of [Moonless Golf](https://polyhaven.com/a/moonless_golf) (Greg Zaal, CC0) is softly blended for color and a sense of scattering only. The photographer’s horizon, lights and star coordinates are not carried over. Directions are calculated for 1,838 bright stars from the [d3-celestial catalog](https://github.com/ofrohn/d3-celestial/blob/master/data/stars.6.json) at Gyeongju’s latitude and longitude on 2026-11-26 at 22:00 KST, using the [U.S. Naval Observatory method](https://aa.usno.navy.mil/faq/alt_az). Stars below the horizon are excluded, and terrain meshes occlude those behind them. Proper motion, precession, atmospheric refraction, the Moon and live night weather are not reproduced. The catalog is under the [project’s BSD 3-Clause license](../../../assets/licenses/d3-celestial-stars.txt).
- Buildings cast shadows in the web viewer. By day, a directional light is centered around the selected place. At night a warm spotlight illuminates the façade and street. Meter-scale shaders give tiles, timber, plaster, brick and painted metal distinct roughness and variation. Using the original UI, open **Data and model scope → Sky preview → Switch to night → Look up at the night sky** to see it.
- Blender Cycles [Hwangnam Jutaek at night](../../renders/street-hwangnam-jutaek-night.jpg) and [Hwangnam Toad at night](../../renders/street-hwangnam-toad-night.jpg) include catalog stars and area lighting. In the first review, the city model’s kilometer scale was applied to the lamp twice, overexposing the plaster. Correcting the conversion separated tile, plaster and lamp tones. The render’s background floor is for façade review; the web uses roads and terrain at their real-world coordinates.

## Noonnu fonts and reproduction

We reviewed [Gowun Batang on Noonnu](https://noonnu.cc/font_page/733) and [Gowun Dodum on Noonnu](https://noonnu.cc/font_page/734). Both creators’ licenses, [Gowun Batang](https://github.com/yangheeryu/Gowun-Batang/blob/master/OFL.txt) and [Gowun Dodum](https://github.com/yangheeryu/Gowun-Dodum/blob/master/OFL.txt), are SIL OFL 1.1. Bold Batang is used for hanok storefront names, and Dodum for floor numbers, freestanding signs and the studio label. Trademark logos were not copied. Blender converts the letters to meshes, so the browser makes no font request. The source fonts are not in the repository.

```sh
blender -b --python-exit-code 1 -P scripts/hwangridan-streetfronts.py -- out/street \
  --batang /path/to/GowunBatang-Bold.ttf --dodum /path/to/GowunDodum-Regular.ttf \
  --places src/hwangridan-streetfronts-places.json --render --new-renders --night
npx --no-install gltfpack -i out/street/hwangridan-streetfronts-raw.glb \
  -o assets/hwangridan-streetfronts.glb -cc -vpf -vn 12 -kn -km
```

The [editable Blender file for the shops and studio](../../../models/hwangridan-streetfronts.blend) contains eight places, separate window and sign meshes, materials and a day sky. The citywide `models/gyeongju-world.blend` is unchanged.

## Render gallery

| Olivee · alley gate and glazing | No Words · green windows and tile |
| --- | --- |
| ![Light-green alley gate and tiled roof in a daytime Blender render](../../renders/street-olivee.jpg) | ![No Words on Taejong-ro: green frames and white tile by day in Blender](../../renders/street-no-words.jpg) |

| Hwangnam Jutaek · plaster and courtyard | Hwangnam Toad · red portal and bulbs |
| --- | --- |
| ![White plaster, vertical sign and gravel yard in a daytime Blender render](../../renders/street-hwangnam-jutaek.jpg) | ![Red entrance and individual bulb meshes in a daytime Blender render](../../renders/street-hwangnam-toad.jpg) |
| ![Eaves, seating and calculated stars in the Hwangnam Jutaek night Blender render](../../renders/street-hwangnam-jutaek-night.jpg) | ![Warm lights and shadows behind the restaurant entrance in a night Blender render](../../renders/street-hwangnam-toad-night.jpg) |

| Hwangnam Jjondeugi · red lower façade and wood | Gyeongju Golden 10-Won Bread · yellow sign and gable |
| --- | --- |
| ![Approximate model based on photographs of Jjondeugi on Poseok-ro](../../renders/street-hwangnam-jjondeugi.jpg) | ![Day render with separately modeled lettering and coin ornament](../../renders/street-gyeongju-sipwonppang.jpg) |

![Premium Dance Studio Blender render: anchored to the official address and OSM footprint; the second-floor windows and sign are conceptual](../../renders/street-premium-dance-studio.jpg)
