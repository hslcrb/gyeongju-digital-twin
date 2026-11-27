# Gyeongju overnight work progress, November 27★

[Source](NIGHT-PROGRESS-20261127.ko.md) · English · [日本語](NIGHT-PROGRESS-20261127.ja.md)

[Jump to the names and sources for the 101 sites and sections actually implemented](../../photo-gallery/NIGHT-LOCATION-INDEX-20261127.ko.md).

The scheduled window was 00:10–08:00 Korea time. These tables record actual work committed in order after verification. We distinguish building heights, materials and measured dimensions at the site from what public sources verify. Production status is based on Cloudflare Pages checks for the SHA merged into main.

| Design unit | Confirmed location and sources | First iteration result |
| --- | --- | --- |
| Hwangseong Elementary School | Public school photos, official location and OSM outline of main building | Three-floor window rows, glass tower, brick and roof. [Exterior and review](../../places/civic/HWANGSEONG-ELEMENTARY-EXTERIOR.ko.md) |
| Bulguk Kindergarten | 379-25 Dabul-ro, official address, 2018 public city photo and aerial roof outline | Red brick, vertical windows and sloped inner terrain in one scene. No current business, operational or interior information. [Exterior and review](../../places/civic/BULGUK-KINDERGARTEN-EXTERIOR.ko.md) |
| Premium Dance Academy | 4 Jungang-ro 29beon-gil; second floor per official channel and OSM outline | Actual address footprint, split by floor. Actual signs and windows beyond the 2F directory mesh unverified. [Scope and original](../../places/civic/PREMIUM-DANCE-BUILDING.ko.md) |
| Gyeongju National Museum | 186 Iljeong-ro; official facility map, public overview and four OSM outlines | Silla History Gallery, Special Exhibition Gallery, Silla Art Gallery and Wolji Gallery, with terrain fit. [Four galleries](../../places/civic/GYEONGJU-MUSEUM-EXTERIOR.ko.md) |
| Silla Great Bell pavilion | 767 Taejong-ro; public city photos, OSM position and outline | Three-bay pavilion, eaves, approximate dancheong and a modern cast bell modeled at 3.66m high. Distinct from the National Treasure original at the museum. [Exterior and review](../../places/heritage/SILLA-GREAT-BELL.ko.md) |
| Gampo waves | Existing OSM shore and shallow-water color exported from Blender | Short wave groups and lingering foam instead of repeated parallel lines; coastal mesh retained. [Frames and verification](../../places/coast/GAMPO-BREAKERS.ko.md) |

The [six editable Blender scenes](../../../models/gyeongju-night-facilities-01.blend) combine these building originals and Gampo coastal original, not replacing the earlier citywide integration file. Waves animate on the existing water surface in the web viewer.

### Integration verification

Reopened six originals in Blender 4.3.2, ran 61 related Node checks and a TypeScript/Vite build, and used actual Chromium at 1280px and 390px to select the two schools, academy, museum, bell pavilion and Gampo on one canvas with one request per GLB. Gampo breakers have video at two time points and reduced-motion verification. Some original large optional assets were not substituted in local tests; this is distinct from operation behind an authorized account and physical-device performance. First review found educational fallback markers missing from the background list and flight collisions missed when an actual mesh underneath a named parent in multi-material terrain had a different name. Those were fixed in separate commits.

## Second work batch · transport, heritage and forest

| Facility | Location and evidence | Blender/web scene |
| --- | --- | --- |
| Current Gyeongju Station, Geoncheon-eup | Korail public exterior, POSCO A&C design, OSM station outline 175745978 | Corrugated steel, trusses, glazed frontage, stairs and new station nameplate. [Rebuild and renders](../../transport/GYEONGJU-STATION-EXTERIOR.ko.md) |
| Donggung Palace and Wolji Pond | Korea Heritage Service and city restoration materials and OSM water relation 10997588 | Pond, two islands and three restored pavilions. New ground blends its height and color into the existing DEM. [Source and renders](../../places/heritage/DONGGUNG-WOLJI.ko.md) |
| Bunhwangsa | Official description and OSM pagoda plinth 1421237327 | Masonry joints, niches, guardian figures and lions on the surviving three stories. [Source and renders](../../places/heritage/BUNHWANGSA.ko.md) |
| Gyeongju Central Market | 295 Geumseong-ro; city photo of Hwarang-ro and OSM 1414187048 | 62.4m north frontage and public night-market entry, with terrain-fitted pavement. [Source and renders](../../places/downtown/GYEONGJU-CENTRAL-MARKET.ko.md) |
| Gyerim Forest | Tourism department, Academy of Korean Studies and OSM woodland boundary 382133881 | Six trails totaling about 692m, 91 dimensional trees with visible space between leaves. Tree positions and species are not surveyed. [Source and renders](../../places/downtown/GYERIM-WOODLAND.ko.md) |

The [five editable Blender scenes](../../../models/gyeongju-night-facilities-02.blend) were reopened, confirming five scenes and five embedded images. Mesh counts: station 28, Donggung and Wolji 21, Bunhwangsa 64, Central Market 60, Gyerim 200. Existing source and area visibility scope was not changed. Merge and deployment status are determined by actual PR and production checks.

### Next priorities

Avoid duplicating added sites. First look at remaining position-only markers or unintegrated meshes. Candidates include major public scenes at Seokguram, Yangdong and Daereungwon; terrain-based, non-surveyed waves and foam beyond Gampo fishing harbor; and urban public facility exteriors. Mark each complete only after securing evidence and finishing browser review.

### Browser verification for the second batch

Ran `GYEONGJU_HERITAGE_ONLY=1 node tests/browser-smoke.ts` in Chromium at 1280×850 and 390×844. Five GLBs loaded first in one canvas, with one download each. This is not physical mobile performance. Of 110 Node tests, 100 passed; 10 require existing large assets or road data absent from the local QA copy and were not counted as passed. All 37 checks of new models and TypeScript/Vite passed.

![Actual Chromium review: desktop Wolji and Gyerim left, mobile station and Central Market right](../../renders/night-heritage-browser.jpg)

## Third work batch · mounds, protective pavilion, village and coast

| Site | Verified public evidence | Result |
| --- | --- | --- |
| Daereungwon | OSM park boundary and National Research Institute of Cultural Heritage records on Cheonmachong and Hwangnamdaechong | 16 burial mounds, 17 public sections totaling about 2.53km, and pond. Not all 23 in the city guide. [Cross-sections and renders](../../places/downtown/DAEREUNGWON-EXTERIOR.ko.md) |
| Seokguram | Official photos and protective pavilion OSM way 372401044 | Wooden protective building exterior, dancheong and opaque lattice. Unverified steps and terrace, grotto interior and main Buddha excluded. [Exterior and renders](../../places/heritage/SEOKGURAM-EXTERIOR.ko.md) |
| Yangdong Village Gwangajeong | UNESCO, public heritage drawings and OSM relation 10961795 | Public exterior, empty courtyard and mapped approach; terrain adjusted only near the front. Inhabited houses and private spaces excluded. [Sources and renders](../../places/heritage/YANGDONG-GWANGAJEONG.ko.md) |
| Gampo South Breakwater Lighthouse | Fisheries ministry's public elevation and OSM 13739109729 | White 16m lighthouse with actual openings fitted to existing breakwater. Distinct from Songdaemal Lighthouse. No navigational operation or light. [Exterior and renders](../../places/coast/GAMPO-SOUTH-BREAKWATER.ko.md) |
| Daewangam, King Munmu's Tomb, Bonggil-ri | City dimensions above water 35×36m and 5.3m, photographs, public aerial imagery and OSM point | Exposed rocks, approximate bedding, water channels in four directions and foam. No underwater burial structures or depths. [Reef and wave renders](../../places/coast/MUNMU-DAEWANGAM.ko.md) |

The [third editable Blender bundle](../../../models/gyeongju-night-facilities-03.blend) contains five independent scenes. Harbor and rock additions do not replace the entire existing coastline. The lighthouse appears only when the actual breakwater mesh is ready.

### Third batch integration verification

Reopened five editable scenes in Blender 4.3.2; focused Node checks for placement, water and flight ground, and the TypeScript/Vite build, passed. Chromium at 1280×850 and 390×844 loaded all five in one canvas, one request per GLB and no shader errors. On first test, new foam was hidden below the remote terrain's 0m water surface. We moved it just above and faded its edges. Actual motion was toggled at Daewangam in both viewports. Over 0.9 seconds, 44,047 and 15,888 pixels respectively differed by more than 3 in RGB. These are not GPU or current measurements.

![Desktop Daereungwon and Gwangajeong; mobile Seokguram and Gampo Lighthouse in actual Chromium](../../renders/night-coast-heritage-browser.jpg)

## Fourth work batch · community facilities and two coastal sites

| Facility | Verified evidence | New mesh |
| --- | --- | --- |
| Gyeongju Arts Center | Operator and architectural plans, OSM site and fountain | Curved white façade, glazed wing and fountain plaza. [Exterior and renders](../../places/civic/GYEONGJU-ARTS-CENTER-EXTERIOR.ko.md) |
| Gyeongju City Hall | Public city aerial image, exterior photos from 2022/24/25, OSM main-building section | About 53.58m of public main frontage, windows, pillars, solar panels and canopy; no interiors or operations. [Exterior and renders](../../places/civic/GYEONGJU-CITYHALL-EXTERIOR.ko.md) |
| Hwarang Village Exhibition Hall | Official guide and exterior, orthophoto outline and public OSM approach | Round east stone wall, tiled canopy and red columns, forecourt, public approach and terrain. [Exterior and renders](../../places/civic/HWARANG-VILLAGE-HALL.ko.md) |
| Gameunsa Temple Site | Heritage Service and west pagoda research, OSM east/west tower points and path | Bases, body stones and eaves of two pagodas and local terrain. West tower 13.4m reference; east tower and steps approximate. [Exterior and renders](../../places/coast/GAMEUNSA-PAGODAS.ko.md) |
| Jeonchon Yonggul | Gyeongju public photos, two OSM entrance locations and existing GLB terrain | Solid cliff walls and real openings for Saryonggul and Danyonggul instead of two simple semicircles. Existing beach, sea and roads outside 108×79m join retained. [Exterior and renders](../../places/coast/GAMPO-YONGGUL.ko.md) |

Reopened five scenes in the [fourth editable source bundle](../../../models/gyeongju-night-facilities-04.blend), passed 38 relevant Node tests and TypeScript/Vite. Sixty-three paired rays at both edges of Yonggul against deployed terrain confirmed no gaps and at most about 0.41mm difference. This measures two digital seams, not surveying accuracy.

Separate Chromium processes at 390×844 and 1280×850 showed six views, including both Yonggul cameras, on one canvas. We fixed a regression where the default coast was registered last for Yonggul's shared place ID, hiding detail. Each new GLB was requested once and there were no page shader errors. Software GPU integrated captures can be slow; images distinguish Blender Cycles from separate localized-background web captures.

![Desktop Chromium at Hwarang Exhibition Hall with the same viewer and actual regional terrain; unrelated layers omitted from test](../../renders/hwarang-browser-desktop.jpg)

## Fifth work batch · public downtown sites, burial mounds and Yangnam coast

- **Gyeongju Culture Center 1918 (old Gyeongju Station):** 266 Wonhwa-ro; operator and city photos and OSM 560878472. Existing old station exterior and plaza, distinct from the current Geoncheon-eup station. [Exterior and renders](../../transport/OLD-GYEONGJU-STATION-EXTERIOR.ko.md)
- **Gyeongju Civic Stadium:** Hwangseong Park, city aerial photos and OSM 640767501. Oval concrete exterior, grandstand cladding, canopy and lighting towers. [Exterior and renders](../../places/civic/GYEONGJU-CIVIC-STADIUM-EXTERIOR.ko.md)
- **Bonghwangdae in Nodong-ri:** Heritage and research descriptions and OSM 382249600; shallow summit depression and old tree, public plaza and paths. Separate from Daereungwon's 16-mound layer. [Mound and renders](../../places/downtown/BONGHWANGDAE-EXTERIOR.ko.md)
- **Yangnam fan-shaped columnar joints:** Public photos, geology material and OSM 1210815300. Exposed rock and 331 solid columns, including 142 in the central fan. Verified no gaps with 196 pairs along the terrain seam. Existing sea and roads retained. [Sections and renders](../../places/coast/YANGNAM-COLUMNAR-FAN.ko.md)
- **Composition optimization:** Baseline mock node processing for the same 53 loads dropped from 87,300 to 5,220 (about 94%). This verifies CPU composition rules, not actual FPS. [Before and after](../../engineering/WORLD-COMPOSITION-PERF.ko.md)

The four scenes in the [fifth editable original](../../../models/gyeongju-night-facilities-05.blend) were reopened and nodes inspected in Blender 4.3.2. Verified 41 focused Node checks for new locations, seams, terrain travel and waves, plus Vite and 390px/1280px Chromium one-canvas loading with one request per GLB.

![Actual Chromium at Bonghwangdae, with only unrelated detail layers excluded from capture](../../renders/bonghwangdae-browser-desktop.jpg)

## Sixth work batch · Bomun lakeside and Expo

- **Mulneoul Bridge:** Eight OSM footbridge points (124.21m mapped polyline) and city photos informed actual open steel arches and diagonal cables, a curved wooden deck and blue glass railings. Concrete visible below is limited to the exterior seen in aerial imagery and does not replace lake, road or embankment infrastructure. [Bridge and renders](../../places/bomun/BOMUN-MULNEOUL.ko.md)
- **Gyeongju Donggungwon:** Current botanical garden main and second building exteriors on Bomun-ro, with distinct glasshouses and roofs separated using OSM 1005942369 and 1005942367 and photos. Not the historic Donggung and Wolji, Bird Park or interiors. [Both botanical exteriors](../../places/bomun/BOMUN-DONGGUNGWON-EXTERIOR.ko.md)
- **Bomun Lake floating stage:** White canopy, stepped seating, a small spire and public round plaza directly behind. The guide pin and orthophoto center were about 66m apart, so it was placed on the actual shape. The existing GLB supplies lake water. [Stage and two views](../../places/bomun/BOMUN-STAGE-EXTERIOR.ko.md)
- **Bomunjeong:** Octagonal pavilion, main pond immediately adjacent and spring and autumn leaf meshes. Blender has two seasons; the web shows spring. Not actual bloom information. No pond depth or routes were built; only limited ground and vegetation overlap were refined. [Octagonal pavilion and pond](../../places/bomun/BOMUN-PAVILION-EXTERIOR.ko.md)
- **Gyeongju Tower:** The nine-story wooden pagoda motif hollowed out of the 82m exterior is an opening through both sides, not a flat black shape. Checked nine eaves and terrain connection in the actual GLB. No indoor facilities or operation. [Through-opening and renders](../../places/bomun/GYEONGJU-TOWER.ko.md)
- **Terrain shader:** Rather than retaining a fixed 16 clip windows, expand in groups of four when needed. Small layers do not get a fixed oversized loop; wave and forest shader keys follow the capacity change. [Optimization verification](../../engineering/WORLD-COMPOSITION-PERF.ko.md)

Reopened the [directly openable five-scene Blender source](../../../models/gyeongju-night-facilities-06.blend) and [full archive including autumn](../../../models/night06-full/README.md). Passed 49 related Node checks and TypeScript/Vite. Actual Chromium at 390×844 and 1280×850 loaded five Bomun/Expo GLBs into one canvas, with both stage cameras sharing one file.

![Actual Chromium frame at Bomunjeong, isolated site verification](../../renders/bomun-pavilion-exterior-browser.jpg)

## Seventh work batch · Eastern Historic Site and Apyeongji Pond

- **Solgeo Art Museum and Apyeongji:** Traced nine actual roof sections west of Apyeongji in aerial imagery. Included varying exposed-concrete heights, the pond outline and three outdoor public walking segments. Artworks and interiors excluded. [Exterior and renders from two directions](../../places/bomun/SOLGEO-MUSEUM-EXTERIOR.ko.md)
- **Hwangnyongsa History and Culture Center:** L-shaped mapped outline of the existing Imhae-ro exhibition hall, teal glazing, entrance paving and low timber eaves, with height changes confirmed in photos and maps. Distinct from the lost ancient temple and wooden pagoda. [Exterior and actual WebGL](../../places/heritage/HWANGNYONG-HISTORY-CENTER.ko.md)
- **Eastern Historic Site flower field:** Northern wildflower garden and two public paths toward the Wolseong moat. Interpreted planting area about 7,118m² with 10,557 mesh flowers. Positions stay constant close up and use simplified silhouettes with the same matrices at distance; the same planting surface remains regionally. Not live bloom information. [Petal closeups and actual distance views](../../places/downtown/EAST-HISTORIC-GARDEN.ko.md)
- **Wolseong Gyeongju Seokbinggo:** Granite front wall and keystone on the south side shown closed in photos, plus grassy mound. Existing regional ground was not cut and fortress walls were not rebuilt. Six frontal GLB rays hit an opaque façade and 20 earthen-yard points were about 24mm above existing DSM. [Front, mound and regeneration](../../places/heritage/WOLSEONG-SEOKBINGGO.ko.md)
- **Administrative boundaries and flight:** Do not recalculate ground height when an added GLB has no ground. Update correctly when new ground loads or boundaries are toggled; 22 existing districts and their positions remain unchanged.

[Seventh Blender original](../../../models/gyeongju-night-facilities-07.blend) · [Open the editable originals in one file](../../engineering/NIGHT-BLENDER-MASTER.ko.md). Four scenes reopened unchanged. We reopened the combined .blend for iterations 1–7 and verified 34 scenes, 11,994 mesh objects and nine embedded images. The editable master does not depend on links back to input bundles.

![Actual distant Chromium view of the flowers east of Cheomseongdae as detailed meshes become simplified silhouettes at identical positions](../../renders/east-historic-garden-browser-far.jpg)

Fifty relevant Node checks and TypeScript/Vite passed. Local Chromium at 390px and 1280px kept five locations in one canvas, requested four GLBs once each, and verified detailed/silhouette flower transitions and a toggle for 22 administrative boundaries. This is separate from an authorized live browser session or physical mobile performance.

## Eighth work batch · Gampo coast, Gyochon and Tap-dong

- **Songdaemal:** Cylindrical former lighthouse, pagoda-shaped current lighthouse on a hanok base, and four exposed-rock areas directly below. Replace ten pieces of the old approximate lighthouse and one applicable reef proxy only after actual Gampo detail terrain loads. South Breakwater Lighthouse, seawater and Jeonchon remain. [Two existing lighthouses and renders](../../places/coast/SONGDAEMAL-LIGHTHOUSE-EXTERIOR.ko.md)
- **Oryu Goara Beach:** Two broken coastal pine strips visible behind the beach in aerial photos, 43 pines and actual needle surfaces. No overlap with regional ESA forest, beach, road or parking. Verified 43 roots about 11cm below coastal DSM; shoreline, water and foam unchanged. [Two groves and needles](../../places/coast/ORYU-PINE-STRIPS.ko.md)
- **Gyochon Choi family house:** Public exteriors including guest quarters, raised gate and storehouse on four matching mapped footprints, plus an earthen courtyard. Exclude exactly 82 overlapping triangles in the original material batches only when original hashes and indices match. Neighbors, roads, Woljeonggyo and terrain retained. [Index verification and courtyard render](../../places/downtown/GYOCHON-CHOI-EXTERIOR.ko.md)
- **Oreung:** Five mounds interpreted from references, not surveyed, including two peaks in one gourd-shaped mound; about 912.6m of public paths and 336 pines at constant coordinates. If detail GLB fails retain the regional forest; if loaded remove regional substitute canopy only inside verified polygons. [Mounds, paths and distant canopy](../../places/heritage/OREUNG-EXTERIOR.ko.md)
- **Blender editing flow:** Decode only compressed buffers to preserve Gyerim's 512×384 embedded foliage and Eastern Historic Site instances. The editable Blender city does not render close and distant duplicate layers simultaneously. [Texture and source verification](../../engineering/BLENDER-TEXTURED-WORLD.ko.md)

[Restore four source scenes from iteration 8](../../../models/night08-full/README.md). Below are individual location checks in actual Blender and actual software WebGL.

| Gyochon Choi family house · Cycles render | Oreung · actual Chromium |
| --- | --- |
| ![Public courtyard and hanok exterior of the Choi family house](../../renders/gyochon-choi-exterior-yard.jpg) | ![Oreung path and pine canopies](../../renders/oreung-browser-trail.jpg) |

Iteration 8 was assembled and reopened with four scenes; the joined two parts are byte-identical to the original. Opening iterations 1–8 in one file verified 38 scenes, 12,615 mesh objects and nine embedded images. Sixty related Node checks and TypeScript/Vite passed. Chromium at 390px and 1280px retained five views from four GLBs in one canvas and verified exact replacement of 82 Gyochon faces and distance transitions in the Oreung pine forest. Separate from approved production login or physical-device FPS.

## Round 9 · Hwangnyongsa ruins, Najeong, Hwangseong Park, and bus terminals

- **Hwangnyongsa Temple Site:** exposed foundation stones at the wooden pagoda and central hall sites, low foundation outlines, and a narrow grass seam. Separate from the modern history center on Imhae-ro. No lost buildings, interiors, or burial depths were recreated. [Site evidence and renders](../../places/heritage/HWANGNYONG-RUINS-EXTERIOR.ko.md)
- **Najeong Fine Sand Beach:** about 80 m of low dry sand and grass behind the beach. Ground contact at 1,033 points, interpolating seven nearby points without original triangles. Water, wet sand and waves remain; unverified natural rock pools and high dunes were not made. [Surface heights and actual renders](../../places/coast/NAJEONG-SAND-FRINGE.ko.md)
- **Hwangseong Park:** 422.5 m of mapped public paths and actual forks follow the existing pine grove without overlapping the stadium or Arts Center. The scene has 359 representative trees of varied shapes and 507 seasonal herbs. Roots stay fixed between distance tiers, and the original global forest remains if the model fails. [Near and far views and trail forks](../../places/civic/HWANGSEONG-PARK-WOODLAND.ko.md)
- **Gyeongju express and intercity bus terminals:** two separate current facilities on Taejong-ro and Gangbyeon-ro. The express link remains; the intercity terminal has its own address and view. No interiors, service schedules or operating guidance. The 47 terminal faces and 82 Gyochon faces matched to current city data are masked together from the original indices so both can open without overlap. [Both exteriors and city-fit checks](../../transport/GYEONGJU-BUS-TERMINALS-EXTERIOR.ko.md)

The [four-scene Blender source](../../../models/gyeongju-night-facilities-09.blend) reopened, and the combined Rounds 1–9 file verified **42 scenes, 13,544 mesh objects, and 9 packed images**. Relevant Node 69 tests, TypeScript/Vite and local Chromium at 390 px/1280 px passed. Four GLBs, six views, and simultaneous Gyochon/terminal replacement retain one canvas. Round 8’s moving waves and reduced motion were rechecked in a separate 390 px local run with real GLBs and unrelated models omitted.

![Actual WebGL QA at the Hwangseong Park trail fork](../../renders/hwangseong-park-browser-trail.jpg)

## Round 10 · Namsan, Bomun, Gampo, and Seocheon

- **Tongiljeon:** current main hall built in 1977, nearby galleries visible in photos, central stairs and front stone paving. Terrain changes only within 104×84 m to keep the hall grounded on the slope, and all four edges match the actual DSM. Roads, other facilities and the area outside the courtyard remain. [Exterior, retaining walls and ground contact](../../places/heritage/TONGILJEON-EXTERIOR.ko.md)
- **Gyeongju Hwabaek International Convention Center:** actual outline at 507 Bomun-ro, with photo-based asymmetric metal fins, glass front, main roof and public paving. Events and interior equipment are excluded. A separate nonoverlapping file from Gyeongju Tower, Gyeongju World and Bomun Pavilion. [Shell and actual renders](../../places/bomun/GYEONGJU-HICO-EXTERIOR.ko.md)
- **Gampo Public Market:** existing blue arched sign, left and right roofs, outside canopy and roadside front paving. The market name is also a mesh. It loads only with detailed Gampo terrain and does not cover the road. No interiors, stall or operational data. [Front and roof renders](../../places/coast/GAMPO-PUBLIC-MARKET.ko.md)
- **Seocheon frontage at Heungmu Park:** a photo- and map-verified left-bank segment. Checked 293 nearby dry-ground pairs, 396 points beyond the boundary and 103 pairs at the ends. Only aerially visible sandbars and the optical water surface for this segment were modeled, not measured water level or depth. The 1,917 autumn vegetation roots do not shift with distance. The rest of Seocheon is not yet at this level. [Production terrain reference and two views](../../places/downtown/SEOCHEON-LEFT-BANK.ko.md)

Reopened the four scenes in the [Round 10 Blender source](../../../models/gyeongju-night-facilities-10.blend) and checked the combined **46 scenes, 15,552 mesh objects, and 9 packed images**. Local regional DSM and Gampo detail/natural coast GLB checksums matched GitHub main at the time. The Seocheon city edition keeps the far geometry without rendering twice in the same place.

![Seocheon floodplain in front of Heungmu Park, Cycles render](../../renders/seocheon-cycles-overview.jpg)

68 relevant Node tests and TypeScript/Vite passed. At 390 px five new places were tested on the same city canvas. The full 1280 px local setup hit software WebGL/CDP response limits. An isolated check with actual regional, city and Gampo assets plus the four new GLBs verified five positions, view reset, and Seocheon vegetation visibility. This was not comprehensive production sign-in or real-device FPS testing.

## Round 11 · Seocheon waterway, Hyangilmun, city library and Jeonchon pines

- **Southern Seocheon link:** extended only the far-view break by 159.474 m south in the same GLB, where imagery confirms continuity. Along the 145.2 m seam, 363 ray pairs did not overlap or leave gaps; maximum height difference 0.000030 m. These are model numbers, not surveyed water level, velocity or depth. Northern buildings and roads, Woljeonggyo and Namcheon were unchanged. [Same-camera comparison](../../places/downtown/SEOCHEON-SOUTH-CORRIDOR.ko.md)
- **Gyeongju Eupseong:** current public exterior of Hyangilmun, restored in 2018, and part of the adjoining east and outer walls. Actual city triangles confirmed 24 ground contacts. The exact replacement indexes 22 gate wall/roof faces, 82 at Gyochon and 47 at the bus terminals, 151 total. No rectangular removal of nearby buildings. [Hyangilmun and east wall](../../places/downtown/GYEONGJU-EUPSEONG-EXTERIOR.ko.md)
- **Gyeongju City Library:** existing main building at 431-12 Wonhwa-ro only. Granite plinth, glazing and rails, three tile roofs with bracket sets, and the library name are meshes. Existing park and sports ground layers remain. [Actual exterior and map](../../places/civic/GYEONGJU-CITY-LIBRARY-EXTERIOR.ko.md)
- **Jeonchon Pine Grove Beach:** among 93 old forest samples, overview-ground trees sank or floated relative to actual coast terrain. Only 58 old places within the two photographed polygons are replaced with real trunks, branches and needles of 39 grounded pines. The 35 outside remain. If either required asset fails to load, existing canopy is not masked. Zero cuts to beach, water, roads or foam. [Contact and fallback verification](../../places/coast/JEONCHON-PINE-GROVE.ko.md)
- **Sequential load optimization:** repeat attachment of the same forest/water shaders was confined to new groups or changed material objects. Same 60-load mock brought forest group calls from 1,890 to 62 and water from 294 to 6, not actual FPS. [Comparison and reproduction](../../engineering/WORLD-COMPOSITION-PERF.ko.md)

![Same actual web camera, southern Seocheon link before and after](../../renders/seocheon-corridor-comparison.jpg)

[Round 11’s four scenes](../../../models/night11-full/README.md) were restored as one SHA-256-verified file and reopened. The Rounds 1–11 source contains **50 scenes, 17,611 mesh objects, and 9 packed images**. Relevant Node 77 tests, TypeScript/Vite and actual Chromium at 390 px and 1280 px with new assets and actual reference terrain checked five views, one canvas across three city overlays, and Jeonchon forest’s coast dependency. These are not production authentication or GPU FPS checks.

## Round 12 · Namsan, Hyeongok, Hwango-dong and the East Sea

- **Nawon-ri Five-story Stone Pagoda:** two surviving exterior plinths, five roofs and tiers, and surviving top. Even official sources give different heights, so this is not a survey. The photo-based grass opening uses only a 35×29 m matched terrain patch and a narrow canopy exclusion. [Two pagoda views](../../places/heritage/NAWON-FIVE-STORY-PAGODA.ko.md)
- **Gyeongju Post Office:** exterior of the existing Hwango-dong building at 136 Hwarang-ro. Public front photos informed the brick wings, central windows and name mesh; visible roof imagery informed the approximate footprint. Existing roads, operating details and other offices were not modeled. [Exterior, evidence and viewer](../../places/civic/GYEONGJU-POST-OFFICE-EXTERIOR.ko.md)
- **Baedong Samneung and pine grove:** three exposed burial mounds and part of the pine forest visible in photos and imagery. 54 representative pines are not individually surveyed, and roots match between distance tiers. Only the three mound surfaces join flight collision. A color strip that looked like a new path was removed; existing terrain, King Gyeongae’s tomb and hiking route were preserved. [Mounds and grove renders](../../places/heritage/SAMNEUNG-EXTERIOR.ko.md)
- **Igyeondae:** external hipped-and-gabled roof, ten posts, open exterior and stone plinth of the restored Igyeonjeong pavilion. Separate from Gameunsa and Daewangam. A 0.22 m near clip keeps nearby posts intact in a fixed view toward Daewangam about 735 m away. Waves, coast, roads and other cameras are unchanged. [Pavilion and actual views](../../places/coast/IGYEONDAE-PAVILION.ko.md)

All four scenes in the [Round 12 Blender source](../../../models/gyeongju-night-facilities-12.blend) reopened. The combined file verified **54 scenes, 17,750 mesh objects, and 9 packed images**. Relevant Node 74 tests, TypeScript/Vite and six actual Chromium views at 390 px and with relevant assets at 1280 px passed. Selecting Igyeondae and then returning to the post office restores the original clipping range.

![Actual Cycles render of Igyeondae pavilion exterior](../../renders/igyeondae-pavilion-exterior.jpg)

## Round 13 · King Muyeol’s Tomb, western Bomun, Hwangnyongwon and Geumjangdae

| Site | Work grounded in evidence | Notes |
| --- | --- | --- |
| King Taejong Muyeol’s Tomb and stele pavilion | Mound, separate pavilion, surviving outside of turtle base and carved cap, and two fixed views. No lost tablet, writing or interiors. | [Mound and pavilion contact and renders](../../places/heritage/MUYEOL-ROYAL-TOMB-EXTERIOR.ko.md) |
| Western Bomun Lake | 203.227 m dry lakeside path, 22 common roots in four groves across 16 spatial groups. Lake level, roads and footbridges remain. | [Path contact and near/far views](../../places/bomun/BOMUN-WEST-LAKESIDE.ko.md) |
| Hwangnyongwon Jungdo Tower | Nine eaves levels and gold rails, finial and granite plinth of the existing building. 3.03 MB web GLB retains shapes and material distinctions without cuts in other facilities or ground. | [Distinction from Gyeongju Tower and two renders](../../places/bomun/GYEONGJU-JUNGDO-TOWER-EXTERIOR.ko.md) |
| Geumjangdae | Exterior of pavilion restored in 2012, ground checked at 132 points. Existing view toward Hyeongsan River, no new water surface. | [Five front bays and public view](../../places/heritage/GEUMJANGDAE-PAVILION.ko.md) |

The [Round 13 Blender source](../../../models/gyeongju-night-facilities-13.blend) reopened four independent scenes; the Rounds 1–13 Blender file reopened 58 scenes, 17,869 meshes and 9 packed images. Relevant Node 87 tests and TypeScript/Vite passed. Actual Chromium at 390 px with the full local build and 1280 px with targeted assets opened seven views in one canvas, requested four GLBs once each, restored near clipping after Geumjangdae, and verified the Bomun forest replacement at 390 px. The 390 px full screenshot was omitted due to software WebGL limits; a real 1280 px screenshot was saved.

![Jungdo Tower’s nine levels of eaves and finial, Blender Cycles](../../renders/gyeongju-jungdo-tower-exterior-public-angle.jpg)

![Existing ground toward Hyeongsan River through Geumjangdae’s open posts, Blender Cycles](../../renders/geumjangdae-pavilion-vista.jpg)

## Round 14 · Bonggil, Oreung, Hadong and Sajeong-dong

| Site | Mesh changes and limits | Details |
| --- | --- | --- |
| Bonggil Daewangam Beach | 2,308.78 m² of dry sand and 16.04 m² of narrow grass on about 83 m south of Daejongcheon. No terrain, coast or East Sea waves were duplicated. | [1,115 paired rays and the existing view](../../places/coast/BONGGIL-LANDWARD-SANDSCAPE.ko.md) |
| Sungdeokjeon by Oreung | Only the actual public exterior of the western main hall. 375 KB web asset; Oreung’s representative canopy and mounds remain. | [Placement and distinction from the three-part gate](../../places/heritage/GYEONGJU-SUNGDEOKJEON-EXTERIOR.ko.md) |
| Silla History and Science Museum | Current public stone front, stone arch, sign, stone lanterns and front paving. Closed geometry, no underground areas or interiors. | [44 plinth samples and 329 paired paving checks](../../places/civic/SILLA-SCIENCE-MUSEUM.ko.md) |
| Sorabol Cultural Hall | Brick, public sign and glazed canopy at 236 Geumseong-ro. Conditional composition of only 16 wall and 6 roof faces of the target building. | [Preserving city and roads across four owners](../../places/civic/SORABOL-CULTURAL-HALL-EXTERIOR.ko.md) |

Reopened the [four-scene Round 14 Blender file](../../../models/gyeongju-night-facilities-14.blend) and the combined Rounds 1–14 file in Blender 4.3.2: **62 scenes, 17,946 meshes, and 9 packed images**. The 173 exact composition faces across four heritage/transit and other city overlays are disjoint in the actual local triangle order. Production indices are not assumed to match.

![Two Blender views checking the new Bonggil land patch](../../renders/bonggil-cycles-overview.jpg)

Relevant Node 119 tests and TypeScript/Vite passed. We selected six places in actual Chromium at 390 px with the full local build and 1280 px with the four new assets. Each GLB was requested just once, including ones shared by two places. One canvas was retained, along with existing Oreung and Igyeondae views. At 1280 px we confirmed the corrected Sorabol front rather than an empty node. [Scene-only view](../../guide/QUIET-VIEW.ko.md) was verified separately at 390 px and 1280 px.

![Sorabol Cultural Hall and the existing city, actual Chromium](../../renders/sorabol-cultural-hall-browser.jpg)

## Fifteenth batch: Gyochon, Yangnam, Angang, and Hwangnam-dong

| Place | Actual change to model and view | Evidence and limits |
| --- | --- | --- |
| Gyeongju Hyanggyo Daeseongjeon | Front and side views of the surviving designated hall. Only six gable-roof faces and ten wall faces were matched to the original city. | [Public exterior](../../places/heritage/HYANGGYO-DAESEONGJEON-EXTERIOR.ko.md) |
| Gwanseong Pine Beach | Inset sand fitted to original terrain, 35 representative coastal pines, and 16 same-position near/far pairs. No spill into water or roads. | [Sand, 35 coastal pines, and 993 ground rays](../../places/coast/GWANSEONG-PINE-EDGE.ko.md) |
| Oksan Seowon | Public shells for Yeollangmun and Mubyeollu placed at their respective locations, with roofs, painted woodwork, and separate bases. Existing views retained. | [Two public exteriors and actual terrain](../../places/heritage/GYEONGJU-OKSAN-SEOWON-EXTERIOR.ko.md) |
| Hwangnam-dong Administrative Welfare Center | Tiles, lateral wing, and red forecourt of the new building. Checked 250 footing points and 293 forecourt pairs. No changes to regional or city roads or shops. | [Present-day public front and forecourt](../../places/downtown/HWANGNAM-CIVIC.ko.md) |

![Two real Blender Cycles views of Gwanseong Pine Beach](../../renders/gwanseong-cycles-overview.jpg)

![Chromium showing the new Daeseongjeon shell within the existing city](../../renders/hyanggyo-daeseongjeon-browser.jpg)

We reopened the [four editable batch-15 scenes](../../../models/gyeongju-night-facilities-15.blend) and the single file for batches 1–15, with **66 scenes, 18,085 meshes, and nine embedded images**, in Blender 4.3.2. Checks included 129 related Node tests, TypeScript/Vite, and eight views with one load of each of four GLBs in actual Chromium: full local at 390 px and selected terrain/assets at 1280 px. We verified the 390 px Gwanseong pine ready signal, 16 Hyanggyo faces, and regressions for 22 faces each at Seorabeol and Hyangilmun. The five building owners’ 189 faces were compared with the exact reference city, not selected with a broad cut. Authenticated production and physical-device FPS are separate.

## Sixteenth batch: Haseo, Bukseong-ro, Janghang-ri, and Songhwasan

| Place | Actual implementation | Record |
| --- | --- | --- |
| Haseo Jinri Beach | Dry pebble and sand strip, 514 pebbles and 166 low grasses. No new waves, port, road, or water surface. | [1,831 ground-contact pairs and comparison](../../places/coast/HASEO-JINRI-SHINGLE.ko.md) |
| Gyeongju Lifelong Learning Family Center, Bukseong-ro main building | Public signage, eaves, canopy, facing brick and forecourt. Conditional replacement only for the source city's 16 walls and six roof faces. | [Current main building and verification](../../places/civic/LIFELONG-FAMILY-CENTER.ko.md) |
| West Five-story Stone Pagoda at Janghang-ri Temple Site | Aerially verified base, stonework and reliefs of the existing five-story west pagoda. East pagoda, temple site and forest unchanged. | [Difference between the OSM pin and the pagoda](../../places/coast/JANGHANG-WEST-PAGODA.ko.md) |
| Tomb of Kim Yusin | Existing exterior mound, zodiac relief retaining stones, and visible stone rails. Sixteen ground contacts and terrain RGB checked separately. | [Narrow terrain patch and actual ground color](../../places/heritage/KIM-YUSIN-TOMB-EXTERIOR.ko.md) |

![Actual Blender render of pebbles and dry grasses at Haseo Jinri Beach](../../renders/haseo-jinri-cycles-overview.jpg)

![WebGL showing the exterior mound, railings and existing terrain](../../renders/kim-yusin-tomb-browser.jpg)

All 144 relevant Node tests and TypeScript/Vite passed. Actual Chromium, full local at 390 px and batch-focused at 1280 px, verified six views, one request for each of four GLBs, preservation of Hyanggyo and Gwanseong woodland, and exactly 22 faces for the new Bukseong-ro building. The six city owners’ 211 faces do not overlap in the actual checkout. We reopened the new Kim Yusin source to check all four borders and verified terrain direction mismatch fell from 59.16° to 1.04°.

The four [editable batch-16 scenes](../../../models/gyeongju-night-facilities-16.blend) retained the new edge color and surface directions after reopening. We separately checked 70 scenes in the complete night source and the [option to open the continuous city as the first scene in the same file](../../engineering/NIGHT-BLENDER-MASTER.ko.md).

## Seventeenth batch: Cheongun-dong, Seongdong Market, Bird Park, and Jeonchon Port

| Place | New mesh | Details |
| --- | --- | --- |
| East and West Three-story Stone Pagodas in Cheongun-dong | Separate bases, surviving roof stones and west-pagoda summit elements. 112 KB web GLB. | [Distinguishing and grounding the surviving pair](../../places/bomun/CHEONGUN-PAGODAS.ko.md) |
| Northern entrance on Seongdong Market’s west side | Two attachment columns, blue steel arch, six Hangul characters, yellow greeting panel and clock. No interiors or shops. | [Address and photo distinguishing the market](../../places/downtown/SEONGDONG-MARKET-ENTRANCE.ko.md) |
| Gyeongju Bird Park | Curved glazing, roof and public white sculpture separate from Donggung Botanical Garden. No operations, animals, or interiors. | [No overlap with terrain or the two botanical buildings](../../places/bomun/BIRD-PARK-EXTERIOR.ko.md) |
| Outer Jeonchon Port | Three inland rock exposures visible in photos, with subtle bedding. Offshore coast, water, breakwaters and roads retained. | [Existing terrain and beach verification](../../places/coast/JEONCHON-OUTER-ROCK.ko.md) |

![Low outcrops outside Jeonchon in actual Cycles](../../renders/jeonchon-rock-cycles-overview.jpg)

![Actual Blender Cycles view of the public Bird Park exterior](../../renders/gyeongju-birdpark-facade.jpg)

We opened the [four batch-17 scenes](../../../models/gyeongju-night-facilities-17.blend) and integrated batches 1–17 with **74 scenes, 18,299 meshes, and nine embedded images** in Blender 4.3.2. Checks covered 153 relevant Node tests and TypeScript/Vite. Chromium at 390 px full local and 1280 px with new assets verified six views on the same canvas, one request for each of four GLBs, and retention of the botanical garden, Jeonchon Yonggul and two grounded coastal-pine groves. Software Chromium CDP capture limits affected the big integrated screenshot; integrated checks used view selection and render status, with actual Cycles for the individual sites and individual WebGL captures for some.

## Eighteenth batch: Yongjangsagok, Taejong-ro, Seokjang-dong, and Sinpyeong-dong

| Place | New reference-based mesh | Verification |
| --- | --- | --- |
| Yongjangsagok Three-story Stone Pagoda | Extant pagoda on Namsan rock and a narrow surrounding surface. No new routes or temple-site reconstruction. | [62 KB GLB, source, and renders](../../places/heritage/YONGJANG-PAGODA.ko.md) |
| Hwangnam Bread main shop | Two public-facing buildings and raised sign at 783 Taejong-ro. Rear, roads, and existing Hwangnidan-gil shops retained. | [20 current city-owned faces and frontage](../../places/downtown/HWANGNAM-BREAD-MAIN-EXTERIOR.ko.md) |
| Dongguk University WISE Centennial Hall | Two existing public gables and stone/glass exterior; narrow terrain adjustment sharing original ground color, height and normals. | [46 seam and 708 foundation samples](../../places/civic/WISE-CENTENNIAL.ko.md) |
| North shore of Bomun Lake | Thirteen representative trees and three dry grass patches in Sinpyeong-dong. Distant canopy remains, same near/far positions, existing water, paths and bridges unchanged. | [3,349 regional ground pairs](../../places/bomun/BOMUN-NORTH-VERGE.ko.md) |

![Public WISE facade and reference-based forecourt, Blender Cycles](../../renders/wise-centennial-facade.jpg)

![New vegetation on the north shore of Bomun Lake in actual Chromium](../../renders/bomun-north-browser-desktop.jpg)

We reopened the [four batch-18 scenes](../../../models/gyeongju-night-facilities-18.blend) and complete authoring file with **78 scenes, 18,420 mesh objects, and nine embedded images** in Blender. Actual Chromium full local at 390 px and relevant assets at 1280 px verified seven views, one load of each of four GLBs, reselection of the existing west shore and Bukseong-ro main building, the 20 original Hwangnam Bread front-building faces, and readiness of the north-shore forest replacement. The seven building overlay owners’ 231 faces did not overlap in the actual original city checkout.

![Actual web view of Hwangnam Bread’s Taejong-ro public frontage](../../renders/hwangnam-bread-browser.jpg)

All 166 relevant Node tests and TypeScript/Vite passed. For 46 checkable boundary samples around WISE, the maximum height delta was 0.00050 m, linear RGB vector difference 0.000331, and direction difference 0.0534°. The greatest local height adjustment was 3.30 m. These quantify the existing-terrain seam, not site measurements or vehicle access.

## Nineteenth batch: Yangdong, Hwangnidan-gil, Hwangseong-dong, and northern Bomun Lake

| Place | New exterior | Record |
| --- | --- | --- |
| Outer gate of Hyangdan, Yangdong | Surviving single raised bay, stone base and tiles. Separate from Gwangajeong, without residences or interiors. | [Address, shell, and renders](../../places/heritage/HYANGDAN-GATE.ko.md) |
| Hwangnam Sand | Public brick front, lettering, window frames and canopy at 1074-2 Poseok-ro. Original host and road retained. | [Compositing evidence and tests](../../places/downtown/HWANGNAM-SAND-STOREFRONT.ko.md) |
| Gyeongju National Sports Center | Existing public corrugated cladding, base and raised sign. Only three existing simulated canopy clusters below the roof are suppressed on success. | [418 foundation checks and 37 canopy points](../../places/civic/SPORTS-CENTER-EXTERIOR.ko.md) |
| Original water at northern Bomun Lake | Only the DSM obscuring existing water was joined within a narrow area confirmed by maps, aerial imagery and original GLB. 17,325 original water samples exposed; zero isolated pools. | [Matched actual Cycles and WebGL comparisons](../../places/bomun/BOMUN-NORTH-SHORE.ko.md) |

![Actual Blender Cycles comparison of northern Bomun Lake](../../renders/bomun-north-shore-cycles-comparison.jpg)

The [startup JS cache transfer comparison](../../engineering/VIEWER-CHUNK-CACHE.ko.md) changed one explanatory line in a Vite build and measured an estimated 273,728→137,645 B of gzip JS needing retransmission. It compares update payload when the same renderer file stays cached; it is not a measured browser network or physical-device response-time change.

We opened the [four batch-19 scenes](../../../models/gyeongju-night-facilities-19.blend) and integrated source with **82 scenes, 18,502 mesh objects, and nine embedded images** in Blender. Checks included 177 relevant Node tests, TypeScript/Vite, actual Chromium at 390 px full local and 1280 px with relevant assets, five new views, one load each of four GLBs, and a single request for the separate renderer file. North-shore canopy, Mulneoul Bridge, and the water stage remain selectable in the same city. This is not on-site rendering, hardware, or authenticated production performance verification.

## Twentieth work batch · Oedong, Chunghyo, Hwangridan-gil and Cheoksa

| Site | Added editable meshes and relationship to originals | Record |
| --- | --- | --- |
| Tomb of King Wonseong (Gwaereung), Oedong | 23m-diameter mound, reliefs on the supporting stones, 25 balustrade posts and nearby rectangular stone figures. Hides only nine virtual trees that overlapped the actual mound. | [Recorded dimensions and aerial center](../../places/heritage/WONSEONG-TOMB.ko.md) |
| Songhwa Library, Chunghyo | Exterior after its reopening, curved glazing and brick paving. Existing roads, forest and the Bukseong-ro main library are unaffected. | [364 plinth and 122 pavement samples](../../places/civic/SONGHWA-LIBRARY.ko.md) |
| Ryomi, Hwangridan-gil | Timber windows and doors, and 816 front roof tiles at 1058-1 Poseok-ro. The back of the roof, walls and road remain. | [Existing public frontage and roof skin](../../places/downtown/RYOMI-HANOK-FRONT.ko.md) |
| Northern Cheoksa | Three rock masses exposed above the actual Gampo DSM and a narrow joining surface. Existing sea, roads, breakwater and other beaches remain. | [Boundary color and orientation at 70 points](../../places/coast/CHEOKSA-NORTH-ROCK.ko.md) |

![Actual Cycles render of King Wonseong's mound and surviving balustrade](../../renders/wonseong-tomb-mound.jpg)

![Public Songhwa Library exterior in Blender Cycles](../../renders/songhwa-library-facade.jpg)

![Actual WebGL of northern Cheoksa fitted to original Gampo terrain](../../renders/cheoksa-north-rock-browser-desktop.jpg)

Reopened [four scenes from iteration 20](../../../models/gyeongju-night-facilities-20.blend) and the complete assembly with **86 scenes, 18,580 mesh objects and nine embedded images** in Blender 4.3.2. Passed 191 related Node checks and TypeScript/Vite. At two widths in actual Chromium, six views shared one canvas, each new GLB was fetched once, and existing city and Gampo terrain loaded alongside them. We verified the photo-based forms and the joins to the app's DSM, not interiors, regional surveys, physical-device performance or an authenticated production browser.

## Twenty-first work batch · Sannae in the west, Oedong market pavilion, Hwangridan-gil and Gampo Port

| Site | Verified scope and existing context | Work record |
| --- | --- | --- |
| Sannae-myeon Administrative Welfare Center | Current two-story administrative building at 1822 Munbok-ro, stone frontage and glass canopy. Distinct from the old office location and neighboring welfare building. | [Official photos, aerial imagery and actual Cycles](../../places/civic/SANNAE-OFFICE.ko.md) |
| Oedong Public Market | Existing public market pavilion at 8-6 Ipsilsijang-gil. Two white curved membranes, eight columns and a round cap. No intersections with existing roads or canopy. | [Terrain raycasts and roof](../../places/civic/OEDONG-MARKET.ko.md) |
| Café Misil | Timber sign, gold door and 378 roof tiles at 19 Sajeong-ro 57beon-gil. Original L-shaped building and road remain. | [Two Cycles views and road triangle overlap checks](../../places/downtown/MISIL-CAFE-FRONTAGE.ko.md) |
| Gampo Port Yongoreum Plaza | Five pavement colors over 3,726m² of land and about 60.87m of railing visible in current photos. Original channel, sea and roads remain. | [3,257 actual terrain pairs and detail view](../../places/coast/GAMPO-YONGOREUM-PLAZA.ko.md) |

![Current Sannae administrative building in actual Blender Cycles](../../renders/sannae-office-front.jpg)

![Oedong Public Market pavilion in actual Blender Cycles](../../renders/oedong-market-lantern.jpg)

![Wave-pattern paving at Yongoreum Plaza in actual Chromium](../../renders/gampo-yongoreum-plaza-browser-desktop.jpg)

The [four new Blender scenes from iteration 21](../../../models/gyeongju-night-facilities-21.blend) are distributed with the rules for preserving original assets. Actual Chromium at two widths verified six views in one canvas and one load per GLB. The 206 related Node checks and TypeScript/Vite passed. In Blender, we reopened 480 urban meshes from 13 GLBs without the host and 651 from 19 GLBs with it, verifying that the three school and academy base models switch only when their downtown and Gampo base collections are compatible.

[Free-flight ground](../../guide/FREE-FLIGHT.ko.md) checks the actual grass mound from the optimized King Wonseong source, and rock tops at Cheoksa and Jeonchon. At the mound center, the camera remains 3.2 display meters above the new grass surface, which is about 6m above the original DSM. Without the detailed Cheoksa terrain, flight altitude remains unchanged.

## Twenty-second work batch · North Gyeongju, Yangnam, Daereungwon alley and Hwarang Hill

| Site | Exterior and composition changes | Record |
| --- | --- | --- |
| North Gyeongju Administrative Welfare Center, Angang | Current main building at the official address, ten-point roof outline, 1.13m recessed frontage and blue glazing. | [Public stone frontage and actual Cycles](../../places/civic/ANGANG-OFFICE.ko.md) |
| Yangnam-myeon Residents' Hall, Haseo-ri | 347-29 Yangnam-ro; masonry, wood-colored exterior, Chinese-character sign and actual stair shell. | [Road and canopy preservation](../../places/coast/YANGNAM-RESIDENTS-HALL.ko.md) |
| Munhwa Stationery | Two public signs, lattice, raised veranda and 403 roof tiles at 62-4 Poseok-ro 1092beon-gil. Adjacent alley and original building retained. | [Alley sightline and actual WebGL](../../places/downtown/MUNHWA-STATIONERY-FRONTAGE.ko.md) |
| Grassland south of Hwarang Hill | Separate from Danseoksan summit. Nine mature trees, six young crowns and seven shrubs stay in place at every distance. | [Photo evidence for pine needles and distance levels](../../places/civic/DANSEOK-HILL-WOOD.ko.md) |

![Actual Cycles of the hill, with the same tree crowns through detail transitions](../../renders/danseok-wood-hill.jpg)

![Pine needles and a curved trunk close up in Blender Cycles](../../renders/danseok-wood-pine.jpg)

![Actual Chromium inside Munhwa Stationery's alley](../../renders/munhwa-stationery-browser-desktop.jpg)

[Editable Blender for iteration 22](../../../models/gyeongju-night-facilities-22.blend). Comparing the distant East Sea and still frames at King Munmu's tomb with identical cameras and GLBs, the [actual 1280×850 before/after PNGs](../../places/coast/GAMPO-BREAKERS.ko.md) differ by zero pixels in both cases. Only swell computations invisible at distance were reduced; near-shore foam animation and reduced motion were rechecked at 390px and 1280px. [Open the quiet scene directly](../../guide/QUIET-VIEW.ko.md) was also checked at both widths.

Passed 220 related Node checks and TypeScript/Vite. In actual 390px and 1280px Chromium, verified six views in one canvas, one request per GLB, 22 distant positions and the same near tree groups, and a separate summit view. The Blender continuous world retains 22 distant replacement models but hides them for rendering so they do not duplicate near meshes. After incremental assembly, reopened **95 scenes, 19,416 meshes and nine embedded images**. The first city scene has the 19 geographic layers and 651 meshes used for review.

## Twenty-third work batch · Gampo office and shop, Najeong kiosk, Bukcheon

| Site | Actual scope | Work record |
| --- | --- | --- |
| Gampo-eup Administrative Welfare Center | Blue arched windows and stone-panel main building. Replace only eight existing wall faces and two roof faces in the exact Gampo app original, and only after verification succeeds. | [Original fallback, Blender and browser verification](../../places/coast/GAMPO-OFFICE.ko.md) |
| Najeong Auto Campground | One public kiosk exterior. Beach, coastal management center and operational spaces are separate. 46,452B Meshopt. | [About 0.17m terrain difference, actual photos and two scenes](../../places/coast/NAJEONG-CAMP-INFO.ko.md) |
| Barada, Gampo Port | Public end wall, blue glazing and cover at 158-2 Gampo-ro. Existing terrain, roads and neighboring stores unchanged. | [Conditional fit and render](../../places/coast/GAMPO-BARADA-FRONTAGE.ko.md) |
| Alcheonbuk-ro on Bukcheon | 4,885 flowers and grasses on 1,056.28m² of dry slope verified in June 2025. Existing water, riverbed and paths unchanged. | [Location, seasons and consistent roots](../../places/downtown/BUKCHEON-FLOWER-VERGE.ko.md) |

![Actual Cycles outside the current Gampo Administrative Welfare Center](../../renders/gampo-office-facade.jpg)

![Actual Cycles of the Najeong kiosk's outer corner](../../renders/najeong-camp-info-corner.jpg)

![Actual WebGL close-up of flowers on the Bukcheon bank](../../renders/bukcheon-verge-web-detail.jpg)

[Four Blender scenes for iteration 23](../../../models/gyeongju-night-facilities-23.blend), 234 related Node checks and TypeScript/Vite passed. On one canvas in actual Chromium at 390px and 1280px, verified six views, one load per GLB, conditions for Gampo terrain and Najeong detail terrain, exact replacement of ten office faces, and persistence of 107 flower groups. Separate Chromium and Blender checks verified that the previous exterior stays when the original does not match.

Reopened the city scene and new authored originals together in Blender 4.3.2 with **99 scenes, 24,378 mesh objects and nine embedded images**. The first city scene is QA input retaining the existing 19 geographic layers and 651 meshes. The new Blender originals are integrated, but this does not test every web layer in the first scene.

### Iteration 23 production comparison and Najeong kiosk publication hold

A later full-road check found the candidate Najeong kiosk overlapping existing rendered roads at 43 planar samples. The six-view records above at 390px and 1280px are local previews lacking some tiles. Both kiosk views and the download are intentionally omitted in the production world; default Blender assembly hides only this model. Existing beach, roads and waves stay unchanged. The editable kiosk source and renders remain [for review only](../../places/coast/NAJEONG-CAMP-INFO.ko.md). Four views of Gampo office, Barada and Bukcheon remain on the same canvas.

## Round 24 · Geunhwa Girls’ Middle School, Bulguksa, Hwangnam Jjondeugi, and Gangbyeon-ro

| Location | Output compared with the existing source | Record |
| --- | --- | --- |
| Geunhwa Girls’ Middle School | One white V-shaped detail in the right window; just 24 new triangles. The geometry fingerprints of all 69 existing meshes are unchanged. | [Photos and Blender and web close-ups](../../places/civic/GEUNHWA-MIDDLE-EXTERIOR.ko.md) |
| Bulguksa grounds | Changed vertex colors and normals only within 9 m. Compared boundary luminance in actual Cycles renders and checked source bytes. | [Unchanged terrain heights and remaining limitations](../../places/heritage/BULGUKSA-TERRAIN-SEAM.ko.md) |
| Hwangnam Jjondeugi | White dimensional lettering and shallow channels at 1078 Poseok-ro. Only the three exact legacy sign components are conditionally removed. | [2026 evidence for the same address and sign](../../places/downtown/HWANGNAM-JJONDEUGI-SIGN.ko.md) |
| Intercity terminal on Gangbyeon-ro | Sixteen white markings on the existing road, visible in 2024 aerial imagery. Shown only on the verified original road. | [452 pavement rays and actual WebGL](../../transport/TERMINAL-GANGBYEON-CROSSING.ko.md) |

![Actual Cycles render of the school exterior detail confirmed in an official photo](../../renders/geunhwa-public-chevron-detail.jpg)

![Updated Cycles render checking the existing seam between Bulguksa’s grounds and surrounding terrain](../../renders/bulguksa-seam-after.jpg)

![Chromium view with only five new letters composited onto the original hanok](../../renders/hwangnam-jjondeugi-sign-browser-desktop.jpg)

![White Gangbyeon-ro markings fitted to the actual original asphalt](../../renders/terminal-crossing-web-network.jpg)

We checked the [four Round 24 Blender scenes](../../../models/gyeongju-night-facilities-24.blend), 248 related Node tests, TypeScript and Vite, and five views on the same canvas in real Chromium at 390px and 1280px. The [markings document](../../transport/TERMINAL-GANGBYEON-CROSSING.ko.md) distinguishes the two local viewport examples checked against on-disk road files from the browser test that rejected a nonmatching response in the all-roads mode. Reopening the new individual sources with the previous verification city in Blender 4.3.2 confirmed **103 scenes, 25,027 mesh objects, and 14 embedded images**.

The same authored file still opens all 103 scenes in one file when the selected city is replaced with the latest 36 geographic GLBs. Of the expanded verification file’s 39,556 meshes, 15,180 are in its first scene. A separate Blender check confirmed the school, sign, road markings, and withheld Najeong asset in the active city itself to distinguish it from earlier builds.

## Round 25 · Bulguk Kindergarten, Cheonbuk, Wooyang, and Johangsan

| Location | Verified change | Evidence |
| --- | --- | --- |
| Bulguk Kindergarten | Preserved the 2018 street-facing side and added five editable meshes for the curved teal southwest windows shown in the official photo. Recent aerial imagery confirms only the roof shape. | [Photo scope and actual renders](../../places/civic/BULGUK-KINDERGARTEN-EXTERIOR.ko.md) |
| Cheonbuk Community Center | Added red brick and teal diamond panels to the public north exterior at 414 Cheonbuk-ro. The web exterior appears only after seven actual roads show no collision and the original SHA hashes match in the browser. | [Separate editable source and road checks](../../places/civic/CHEONBUK-COMMUNITY.ko.md) |
| Wooyang Museum of Contemporary Art | Pale stone, rounded black stone wall, and metal skylight roof at 484-7 Bomun-ro. Public exterior only, with no artworks or interior. | [References and Blender render](../../places/bomun/WOOYANG-MUSEUM-EXTERIOR.ko.md) |
| Johangsan woodland landscape | Forty representative crowns and 2,326 grass meshes follow actual terrain contours. Forty-nine near/far pairs share roots; existing mountains and paths are unchanged. | [Aerial evidence, Blender, and actual WebGL](../../places/heritage/TOHAM-WOODY-SLOPE.ko.md) |

![Cycles render of the curved southwest windows in the kindergarten’s official representative photo](../../renders/bulguk-kindergarten-southwest-detail.jpg)

![Contrasting stone and metal skylight roof in the actual Wooyang model](../../renders/wooyang-museum-front-cycles.jpg)

![Cycles approximation of Cheonbuk Community Center’s facade from a city photo](../../renders/cheonbuk-community-facade.jpg)

![Actual WebGL view at Johangsan, showing leaves and branches sharing the same roots](../../renders/toham-woody-web-close.jpg)

[Four Round 25 Blender scenes](../../../models/gyeongju-night-facilities-25.blend). Chromium at 390px and 1280px opened the kindergarten, Wooyang, and near and far Johangsan views on the same canvas. A local build with selected roads only neither downloads Cheonbuk’s facade nor lists it in the menu. Full road validation and build results are recorded separately under production.

The single file with Round 25 incrementally assembled into the first city scene was reopened in Blender 4.3.2. It contained **107 scenes, 41,970 mesh objects, and 14 embedded images**; 15,180 meshes are in the first city itself. New authoring scenes stay separate, and the first city retains the 36 geographic GLBs checked in Round 24. This is not a count of every web tile.

The [2025–2026 public evidence for Hwangseong Elementary](../../places/civic/HWANGSEONG-2025-2026-EVIDENCE.ko.md) does not justify inventing a new front paint scheme. The [Sipwonppang check at 1083 Poseok-ro](../../places/downtown/GYEONGJU-SIPWONPPANG-FRONTAGE-AUDIT.ko.md) found that the sign photo and existing building coordinates did not match, so no new frontage was added.

### Round 25 production build comparison

At [production commit 46b79dd](https://github.com/hslcrb/gyeongju-digital-twin/commit/46b79ddceface81f158767713fc1e06ea2d1ca65), all **390/390 Cloudflare Pages checks passed, with zero skipped**. Cheonbuk passed **72,404 checks, with zero projected boundary collisions and zero missing inputs** on the full road set, so both views were registered. The browser shows the model only after all seven source SHA-256 checks pass. That is separate from withholding it in a partial local build. Existing authentication policy was not changed.

## Round 26 · Forecasts now affect night brightness and visibility

[Actual Chromium and Blender Cycles comparisons on the same date and camera](../../engineering/GYEONGJU-SKY-ATLAS.ko.md#같은-밤의-안개비눈을-구분하기). Clear skies, dense fog, heavy rain, and snow show different starlight and skies within the same night state 11. The 900px clear-night control is pixel-identical; astronomical star calculations and all 96 original editable skies remain. The four separate Blender weather optics scenes do not count toward the integrated geographic city scene total.

## Round 27 · Requested facilities in one file and an updated first Blender city

- [Hwangseong Elementary, Bulguk Kindergarten, Premium Dance Academy, and Gampo in one Blender file](../../../models/gyeongju-schools-gampo.blend): five separate scenes for the full kindergarten with curved windows, the school, the academy, and Gampo’s surface and harbor plaza. Blender reconfirmed 89 meshes and no external file links.
- [Selected city with 39 layers](../../engineering/NIGHT-BLENDER-MASTER.ko.md#39개-지리-레이어를-넣은-첫-편집-도시): the editable city does not draw the same Johangsan roots twice. All 49 matching near objects and 49 far objects are editable and have distinct display states. We opened the active Blender scene and verified Wooyang, five curved window meshes, and the withheld Cheonbuk and Najeong assets.

## Round 28 · Actual Chromium transfer and loading differences

[Raw data and graphs from 48 trials before and after chunk splitting](../../engineering/VIEWER-CHUNK-CACHE.ko.md#실제-chromium-전송과-표시-시간-비교). After a text-only change, Chromium used the previously downloaded renderer from its cache in 12/12 trials. Startup JS transfer dropped **from 291,217 to 156,425 B**, a 46.3% decrease. That does not imply initial downloads were halved or that all models appeared faster. On a 1280px revisit to Bonggil-ri, the separately measured scene-ready time was slower and is included in the results.

## Round 29 · Rebuilding the 107-scene file from scratch

[Assemble verified sources and geographic GLBs with one command](../../engineering/NIGHT-BLENDER-MASTER.ko.md#저장소에서-한-명령으로-선택-도시와-저작-장면을-새-파일로-만들기). Actual Blender reopened 107 scenes, 46,749 meshes, and 14 embedded images. Unlike the previous round, the first editable city now has 39 geographic layers (19,959 meshes), including the updated Bulguk Kindergarten, Wooyang, and Johangsan. A smaller direct download and full project regeneration with the selected city are documented separately.
