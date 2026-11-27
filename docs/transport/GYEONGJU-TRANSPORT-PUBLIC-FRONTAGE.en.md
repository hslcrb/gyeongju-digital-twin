# Gyeongju Station and Gyeongju Tollgate: Roof ends and ground-fitted forecourt

[Source](GYEONGJU-TRANSPORT-PUBLIC-FRONTAGE.ko.md) · English · [日本語](GYEONGJU-TRANSPORT-PUBLIC-FRONTAGE.ja.md)

The **current KTX Gyeongju Station** in Geoncheon-eup and the **Gyeongju Tollgate** on the Gyeongbu Expressway were refined separately. Gyeongju Culture Center 1918 (the former station in Seongdong-dong) and the West, East and South Gyeongju tollgates were not changed. Remote road and rail alignments, pavement, markings and operational equipment were outside scope. The visual model has closed entrances and is not walking or driving guidance.

## Current Gyeongju Station: Restoring the layers of the entrance

The [current KORAIL station guide](https://www.korail.com/ticket/train/stationGuide/station/view?stationSeq=10281790) explains that the station, renamed from Singyeongju in 2023, draws on hanok roof tiles and the curves of Bulguksa's galleries. The [KORAIL front photograph](https://korailstory.com/page/vol10/15.html) and [oblique photo near the renaming](https://www.fnnews.com/news/202312270740166808) show the plaza façade. The high steel roof ends differ from the low curved entry canopy. Pale steel outlines pointed tips at the top; a long pale stone band lies under the name board, and a dark canopy, columns of differing thickness and doorframes sit below. Temporary APEC lettering, printed wayfinding colors and landscaping displays were not included.

The old GLB had a recognizable flowing roof, but its ridges ended in round shapes and the pale masonry band was visually inseparable from the canopy tip. Close renders showed a dark opening beneath a forecourt deck whose rear did not meet the actual terrain mesh. Only photo-supported exterior details were refined:

- The roof wave and truss arrangement stay; dark triangular plates, pale edging and braces were added to 20 **modeled** front ends. Counts, lengths and parts are not surveyed. The [OSM station outline 175745978](https://www.openstreetmap.org/way/175745978), existing anchor and base remain in place.
- Stone bands between glazed faces are individually cut meshes, and “경주역 / Gyeongju Station” was enlarged slightly on the slatted board. The entry has a stone threshold tied to the floor, a separate curved tiled canopy with rolled ends and slim supports, plus glass doorframes and handles. The interior remains opaque.
- Stair edges and stainless-steel rails are separate. The thin red landing now has brick surfacing and supports within the old footprint. Stair-side and frontal skirts attach via 43 tests against the actual regional DSM and embed about 0.37 m. No terrain outside the skirt was cut or road added. Coarse DSM and the station local reference differ by 9–21 m in the model, so **the descending forecourt plinth closes a floating mesh; it is not a measured retaining wall or plaza slope**. Accurate plaza edges and connecting roads require separate terrain and road evidence.

| Prior production GLB / same view | Revised / same view |
| --- | --- |
| ![Previous station frontage](../renders/gyeongju-station-public-before.jpg) | ![Revised station frontage](../renders/gyeongju-station-public-after.jpg) |

## Gyeongju Tollgate: Distinguishing the 2025 opening photos from the current layer

The [Korea Expressway Corporation opening notice](https://www.ex.co.kr/portal/biz/bbs/layout1/selectBoardArticle.do?authFlag=Y&bbsAttrbCode=BBSA06&bbsId=BBSMSTR_000000000183&bbsTyCode=BBST01&nttId=29050&pageIndex=1) and [post-completion aerial image at top of appendix page 3](https://itskorea.kr/downloadFile.do?fileId=FILE_000000000106189&fileSn=1) show the central and side roof tiers, upturned ends and raised white ridges, repeating teal fascia pieces and orange window trim on the staffed booths at left. Tents, temporary ads and concealed rear equipment were not copied.

- Previously the white bands appeared flat and tile ends closed at nearly one height. White main and hip ridges now use thick folded meshes. Roof curvature increases toward the outer corners rather than lifting every tile uniformly. The black ridge-end details and teal fascia panels are separate.
- Orange trim and dark recessed glass were added only outside the three existing staffed booths whose colors could be verified. No new payment booth or unconfirmed color on the other side.
- OSM roof geometry 244635138 and the existing central anchor with its 63.37×11.48 m reference remain. Lane divisions, 2+2 multi-lane Hi-Pass markings, fences and gantries, and nine groups of actual decoded asphalt positions/triangle indices match the previous deployed GLB. This does not verify that current operating lanes correspond exactly to the old model. Only selected eaves, tiles and booths were read from one photo series, not surveyed or built dimensions.

| Prior production GLB / same view | Revised / same view |
| --- | --- |
| ![Previous tollgate exterior](../renders/gyeongju-toll-public-before.jpg) | ![Revised tollgate exterior](../renders/gyeongju-toll-public-after.jpg) |

## Blender, web and validation

| Asset | Editable Blender meshes / triangles | Meshopt GLB |
| --- | ---: | ---: |
| Gyeongju Station | 47 / 52,460 | 691,236 B (was 535,172 B) |
| Gyeongju Tollgate alone | 37 / 34,162 | 396,040 B (was 246,456 B) |
| Combined four-tollgate .blend | 85 / 48,390 | Not applicable |

- [Station Blender](../../models/gyeongju-station-exterior.blend) · [Standalone tollgate Blender](../../models/gyeongju-toll-exterior.blend) · [Combined four-tollgate Blender](../../models/gyeongju-toll-gates.blend). All reopened in Blender 4.3.2, confirming valid meshes and no external fonts, photos or libraries.
- Frontage images are matched 1120×780 Cycles renders with **fixed positions, camera, lens and light**. The actual old production GLBs were decoded for before images, not substitutes that hide foreground geometry. Both use the same regional terrain. Source photos were not copied to deliverables.
- Node checks using the real Three.js Meshopt decoder and source terrain passed 4/4. Nine asphalt/road array groups match; rebuilding West, East and South toll GLBs with the same builder produced byte-identical matches to production. Blender camera tests do not verify outdoor drawings or production access.
- OSM coordinate evidence © OpenStreetMap contributors, [ODbL](https://openstreetmap.org/copyright). Vertices and components are new Blender meshes.

Follow the latest scripts in the [existing station procedure](GYEONGJU-STATION-EXTERIOR.ko.md) and [existing tollgate procedure](GYEONGJU-TOLLS.ko.md). For matched frames, give `scripts/render-gyeongju-transport-matched.py` the unpacked previous GLB, new `.blend`, applicable metrics and same regional terrain. Checks: `node --test tests/gyeongju-station-exterior.test.mts tests/gyeongju-tolls.test.mts tests/gyeongju-transport-public-frontage.test.mjs` and `blender -b FILE.blend --python-exit-code 2 -P scripts/verify-gyeongju-transport-native.py`.
