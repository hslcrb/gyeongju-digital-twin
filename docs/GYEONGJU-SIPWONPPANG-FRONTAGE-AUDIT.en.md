# Ten-won bread at 1083 Poseok-ro: sign verified, storefront integration on hold

[Source](GYEONGJU-SIPWONPPANG-FRONTAGE-AUDIT.ko.md) · English · [日本語](GYEONGJU-SIPWONPPANG-FRONTAGE-AUDIT.ja.md)

The site is the **ground floor at 1083 Poseok-ro, 278-1 Hwangnam-dong, Gyeongju**. [KBS’s official program listing](https://iaudience.kbs.co.kr/broadcast/10652) records “Hwanggeum Sipwonppang” there. A [visitor photo at the same address on July 22, 2026](https://m.blog.naver.com/lovim_/224351088737) shows small white “경주” and large white “십원빵” raised lettering on horizontal wooden boards. There are round end ornaments, a separate dark red sign to the left, and a narrow alley to the right. A [public close-up from October 2025](https://d12zq4w4guyljn.cloudfront.net/750_750_20251017014323060_photo_118a3f3506f8.webp) also shows white lettering and a low black mount. It is secondary to the 2026 address-confirmed photo.

We did not identify the shop by “main branch” wording or search photos alone. The similarly named address **1076-1 Poseok-ro** was excluded as [a separate listing](https://82rg.com/nearby/restaurant/774000). Other ten-won bread shops, including 1044 Poseok-ro, and similar business names were not counted as evidence. The city lists [a different shop at the same 1083 address](https://www.gyeongju.go.kr/hwangridan/user/storeList.nm?tpbizNm=%EC%82%AC%EC%A7%84%EA%B4%80%C2%B7%EC%84%9C%EC%A0%90), so a street number alone cannot identify this storefront’s position along the frontage.

## Coordinate discrepancy

| Source | Observed value |
| --- | --- |
| Current repository shop node | shop_gyeongju-sipwonppang in hwangridan-streetfronts.glb; visual position −0.118898481 / +0.0788827613 / −0.636252046 km |
| Existing shop center | 129.2096825835 E / 35.8377251918 N |
| Current [business map pin at the address](https://map.naver.com/p/entry/place/1591589616), also in map data for the 2026 photo post | 129.209681 E / 35.8378436 N |
| Northern tip of [OSM way 1480372693](https://www.openstreetmap.org/way/1480372693) | 35.8377941 N |
| Difference | Business pin is about 13.16 m north of the visual center and 5.50 m north of the OSM outline’s northern tip |
| Real alley to the right in the photo | [OSM route 1480372812](https://www.openstreetmap.org/way/1480372812), [Poseok-ro 1000945164](https://www.openstreetmap.org/way/1000945164), and [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) at z19. A thin roof- or awning-like strip appears north of the existing outline, but neither imagery nor OSM records the ends of the façade that actually holds the sign. |

The map pin is not a survey point for the façade. The building address point in [a public summary for the same address](https://www.zimssa.com/real-estate/4713011000102780001009702) appears at yet another location. The 13.16 m discrepancy therefore cannot simply become a move command. **The existing building, windows, tiles, sign, real paving, and neighboring shops were left untouched.** We did not paste the new sign onto either existing window area or float it at the map pin.

## Review asset and conditions for resuming

The new 2026 sign was authored separately as an **unlocated editable prop**. It reproduces seven horizontal boards, a thin black mount, white raised lettering with dark sides, and round ornaments retaining only the number “10.” It includes no copied photos, original coin motif, brand imagery, advertising, photographed payment details, shop interior, or real persons. The printed decoration on the right was left blank rather than copied. The prop is not registered in the city scene, Vite layer, or Place list.

A new Node test loads the actual existing GLB and compares distances between its original node, OSM, and the business pin. The standalone prop was produced as Meshopt and editable Blender, with two real Cycles angles and standalone desktop/mobile Chromium previews. These previews do not reconstruct the building or Poseok-ro and **do not verify city integration or deployment**.

Resume only once both ends of the exact façade are confirmed, for example with current close orthophotos or street imagery showing both corners and the neighboring geometry. If a narrow sign zone on the same existing shop is confirmed, only that surface should receive the new sign. Otherwise, first establish the real shell location without disrupting the address, sidewalk, or neighbors. Recorded distances are not approval data.

OSM © OpenStreetMap contributors, ODbL. No pixels from the source photos, aerial, or street imagery were added.
