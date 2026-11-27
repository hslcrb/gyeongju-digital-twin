# Wolseong’s Gyeongju Seokbinggo icehouse · surviving public exterior

[Source](WOLSEONG-SEOKBINGGO.ko.md) · English · [日本語](WOLSEONG-SEOKBINGGO.ja.md)

The model of Gyeongju Seokbinggo, Treasure No. 66 at Wolseong, covers only the **south-facing outer stonework, visible bars and lintel, wall that drops to the right, and grass-covered mound**. The short section visible from outside ends at a dark opaque surface. It does not reproduce operable doors, interiors, steps or routes, the vanished palace, the full east rampart, or admission conditions. The small outer earthen yard is a decorative layer fitted to the app’s terrain, not a surveyed walking surface.

![Cycles render of the surviving icehouse’s closed facade](../../renders/wolseong-seokbinggo-frontage.jpg)

## Verified features and approximations

- The [Korea Heritage digital listing for Gyeongju Seokbinggo](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1123700660000&ctptUid=13898859667359200139), [heritage knowledge archive](https://portal.nrich.go.kr/kor/archeologyUsrView.do?idx=22047&menuIdx=567), and [city tourism photos and description](https://search.gyeongju.go.kr/tour/page.do?mnu_uid=4730) verify its designation and construction history on the north rampart of Wolseong. No measured interior source was imported.
- The [2025 public front photo](https://www.ohmynews.com/NWS_Web/View/img_pg.aspx?CNTN_CD=IE003488141) and city exterior photos informed the large rectangular granite courses, low masonry running outward from the right of the gate, asymmetric mound, visible wooden bars, and front title. Only the front title visible on the lintel was modeled, not the separate historical inscription recording its relocation. No photographs are used as textures.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [heritage point 4164260490](https://www.openstreetmap.org/node/4164260490) (35.8330832, 129.2238452) and [Wolseong site 42437237](https://www.openstreetmap.org/way/42437237). The point lies near the left front, not at the center of the doorway. Comparison with [public Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) at zoom 19 yielded about 9.3 m east and 2.4 m south for the model center and about 8.6° rotation. This is a visual placement estimate, not a survey.
- The **2.04×1.74 m** door frame and roughly **29 m** mound length are model dimensions, not field measurements. Paving and fence fragments are likewise simplified from photos. Colors and wood vary across dated photos and do not establish present condition, operation, or access.

## Files and terrain seam

- [Editable Wolseong Seokbinggo scene](../../../models/gyeongju-night-facilities-07.blend), world-space [GLB](../../../assets/wolseong-seokbinggo-exterior-city.glb), and actual Blender Cycles facade and mound renders. The local-meter source includes separate render trees, lighting, and background not distributed in the viewer.
- One world unit = 1 km; GLTF x = east, y = elevation, −z = north. The exact anchor is in the [coordinate JSON](../../../data/wolseong-seokbinggo-placement.json). Model ground height is the viewer’s regional DSM render height, not real elevation.
- The ground contact at the foot of the mound and the short front earthen apron follow the DSM extracted from the deployed regional `gyeongju.glb`. **No cutout or mask is applied to existing Wolseong terrain, landscaping, paths, or proxies.** The site lies beyond the eastern extent of existing detailed urban terrain.
- Reproduction: `node scripts/extract-wolseong-dsm.ts assets/gyeongju.glb packed-terrain.json`, `blender -b --python-exit-code 1 --python scripts/build-wolseong-seokbinggo.py -- packed-terrain.json out`, `npx --no-install gltfpack -i out/wolseong-seokbinggo-exterior-city-raw.glb -o out/wolseong-seokbinggo-exterior-city.glb -cc -kn -ke -noq`. Set `SEOK_FONT` to a local path to the same CJK font. Local Noto CJK is converted to mesh outlines for the front title.
- Verification reloads both Blender and shipped GLB to inspect the mound, the difference between the earthen apron and existing DSM, and the opaque front cross-section. The ray test verifies closure in the visual model, not real admission rules.

![Cycles render of the grass-covered rear mound and low stone walls](../../renders/wolseong-seokbinggo-mound.jpg)
