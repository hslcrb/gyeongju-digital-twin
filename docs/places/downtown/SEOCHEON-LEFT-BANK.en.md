# Development log: Seocheon’s left bank in front of Heungmu Park

[Source](SEOCHEON-LEFT-BANK.ko.md) · English · [日本語](SEOCHEON-LEFT-BANK.ja.md)

The web viewer now uses the [follow-up scene that actually connects 159 m to the south](SEOCHEON-SOUTH-CORRIDOR.ko.md). This page preserves the initial work, renders, and scope.
We modeled one public landscape on the Hyeongsan River in front of Heungmu Park with editable Blender meshes. The model distinguishes river surface, sandbars exposed in aerial imagery, floodplain surfaces joined to existing terrain, autumn silvergrass and reeds, and trees trailing toward the water. It does not model the entire Seocheon, measured depth or level, flooding, gate and weir operations, new paths, or current season and vegetation. The sandbars also represent one moment in the reference imagery.

## Sources and scope

- The city’s [Seocheon silvergrass photo](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&parm_bod_uid=86616&parm_mnu_uid=1334&step=258), [public left-bank material](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&parm_bod_uid=86547&parm_mnu_uid=1334&step=258), and [2020 site photo](https://www.ohmynews.com/NWS_Web/View/at_pg.aspx?CNTN_CD=A0002681815) informed natural stand shape and color. No photos are in the distribution.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Minimal extracts and source SHA from [Heungmu Park 1334116510](https://www.openstreetmap.org/way/1334116510), [visible Hyeongsan water 42432304](https://www.openstreetmap.org/way/42432304), and [waterway relation 18648119](https://www.openstreetmap.org/relation/18648119) are in `data/seocheon-left-bank.odbl.json`. Opposite-bank public walking lines were cross-checks only; no new walking line was generated.
- [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 corroborated exposed sandbars and plant stands. Individual species, positions, and crown detail are not surveyed. No map tiles are included.
- Project x −1,305.345 to −940.784 m, north y 1,401.683 to 1,587.733 m. Left floodplain 16,853 m², visible water polygon about 29,707 m², exposed sandbars 5,821 m², and four natural stands about 8,498 m². Terrain beyond the narrow 7.70 m left-bank and 4.15 m right-bank seams stays unchanged. The 30 m color and height fades at each end are visual transitions only, not upstream/downstream water levels or embankments.

## Implementation and compatibility

- Triangles and interpolated vertex colors came from the actual Copernicus DSM, so the visible bank meets terrain outside the patch. The original regional GLB was not edited. 56.48 m is a display height, not measured water elevation. This is not a watershed, low-water, or flood model.
- The existing regional ground rectangle is excluded only after the new GLB loads successfully. Failure, initial loading, or a closed detail layer leaves the original terrain visible. Woljeonggyo, Namcheon, roads, and existing walking lines are unchanged. A separate `flight-only.patch` gives three surfaces, bank, visual water, and sandbar, priority over the regional DSM so free flight does not follow the old ground into them.
- Stems, branches, leaves, and seed heads of 1,912 reed-like plants and five willow-like crowns are meshes. The 63 GPU-instance groups keep the same positions, rotations, and roots across near and far LOD. Planting strips are not erased at either distance; the original ground color remains. Leaf-level detail is used only close up. No image billboards.
- Visitor selections: “Gyeongju Seocheon · Floodplain at Heungmu Park” and “Gyeongju Seocheon · Autumn silvergrass floodplain.” These are not dates or operating information.

## Reproduction and verification

`extract-seocheon.py` (OSM and verification extent) → `extract-seocheon-terrain.ts` (actual regional GLB) → `build-seocheon-left-bank.py` (Blender scene, raw GLB, Cycles) → `pack-seocheon.mts` (web GLB, Meshopt, instance LOD). Blender source and web GLB are kept separately.

`node --test tests/seocheon-left-bank.test.mts` casts vertical rays in the actual regional and new GLBs to check for no seam overlap, no projected overlap between internal water and sandbars, and agreement across 63 pairs. Chromium integrates the model into actual site code and checks desktop and 390px, near and far, and return to regional view. Except when the request is deliberately blocked, water and vegetation load from the real GLB.

Results: 396 points on the regional rectangle perimeter showed zero intrusion and zero missing terrain just inside. Against the original DSM, 293 land pairs differ by up to 0.001199 m and 103 end-transition pairs up to 0.055749 m; these are mathematical scene comparisons, not map accuracy. Interior samples including 749 central water and 231 sand points had zero projected overlap. Chromium showed 15/48 near/far close up; assets loaded on desktop and 390px, with 0/0 after returning to regional view. Deliberate GLB failure at 390px left regional terrain visible. Instead of field photos, the evidence is three direct Cycles renders and browser captures.

[Full Blender Cycles view](../../renders/seocheon-cycles-overview.jpg) · [Autumn vegetation detail](../../renders/seocheon-reeds.jpg) · [Actual Chromium](../../renders/seocheon-browser-desktop.jpg) · [390px](../../renders/seocheon-browser-mobile.jpg) · [Original terrain if the layer fails](../../renders/seocheon-browser-failed.jpg). The ends of the small model can be visible when looking down at all of Seocheon from afar. Beyond both sides of the modeled water, the same detail has not yet been extended.

In the editable city Blender, distant vegetation placements and prototypes remain but are disabled for rendering. We reopened the combined regional, downtown, and Seocheon layers to confirm that the 1,917 far objects sharing roots and four prototypes do not render a second layer.
