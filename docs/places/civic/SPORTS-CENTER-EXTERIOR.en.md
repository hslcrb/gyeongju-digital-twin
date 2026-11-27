# Gyeongju National Sports Center public exterior · B19

[Source](SPORTS-CENTER-EXTERIOR.ko.md) · English · [日本語](SPORTS-CENTER-EXTERIOR.ja.md)

This is the public street façade of the **Gyeongju National Sports Center** at 85-15 Yurim-ro 5beon-gil, Hwangseong-dong, Gyeongju, North Gyeongsang Province. It is not the indoor gymnasium in Hwangseong Park, Gyeongju Civic Stadium, the Bukgyeongju Sports and Culture Center or any of the facilities near the Wolseong nuclear plant.

## Evidence and modeling scope

- The [registered address in Gyeongju's public reservations system](https://www.gyeongju.go.kr/reserve/rental_facilities/rental_view.jsp?item_id=T0000033&mem_id=B0000012) and [official facility name from the city facilities corporation](https://www.gjfmc.or.kr/gjsiseol/facility/facilityTab1.do?classId=HEALTH&itemId=T0000002&menuNo=161) were used only to identify the name and address.
- [Public project photos from a contractor](https://citauto.kr/notable-projects-kr) confirm the large blue Hangul sign, horizontally ribbed metal volume, small intermediate windows, round columns and stairs, ochre band on the low glass building at left, and white modules at right. Repainting and temporary items since those photos were not modeled. Noticeboards, vehicles, municipal or event logos, people, operations, interiors and interior routes were excluded.
- The low blue roof, gray/green front volumes and building site were cross-checked against Esri World Imagery at z18. [OSM area marker 13173458300](https://www.openstreetmap.org/node/13173458300) was treated only as a nearby public-place marker. There is no approved OSM footprint for the target building, so no OSM facility ID or surveyed dimensions were assumed. The WGS84 front point is [35.879127532785, 129.217388033867]. OSM data © OpenStreetMap contributors. No source photos or aerial imagery are embedded in the GLB.

## Ground contact and trees

- Only the base, stairs and small red paved surface immediately outside the entrance were added, following the Copernicus DSM in the actual gyeongju.glb. No new paths or parking, terrain cuts, proxy replacement or changes to other buildings. The frontage is at world coordinates [0.576527989042, 0.052259963560, -5.237376973440] km, at 65.247861°. The y value is the simulation height, not a surveyed elevation.
- The existing runtime seed for virtual crowns from ESA 24 m tree cover was queried unchanged. Three virtual roots sat inside a conservative envelope **limited to the existing low blue roof**. They are hidden only while the low-roof GLB is loaded, so the three representations do not poke through the roof. This is not a tree survey or actual removal. Of 37 nearby samples, the outside 34 stay visible; all 37 remain if the GLB fails to load.
- Zero sampled conflicts between the new exterior and nearby Hwangseong Park or Civic Stadium. Exposure of the actual existing roads remains unchanged. All exterior windows and doors are opaque.

## Deliverables

The release includes a world-space Meshopt GLB, editable Blender source, separate Blender render studio, two actual Blender Cycles frames (each 1450 × 960), placement coordinates and a Korean devlog. Tests and logs cover the foundation relative to local terrain, exterior stairs and red frontage, six roof points, opaque exterior doors from eight directions, virtual-crown filtering and fallback restoration.

[Batch 19 editable Blender source](../../../models/gyeongju-night-facilities-19.blend). Three existing representative crowns from the 24 m ESA data are hidden inside the roof only after a successful GLB load. All remain visible on failure and before the model is retried. This neither removes actual trees nor changes the surrounding forest.
