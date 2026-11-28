# Gyeongju Digital Twin development log

[한국어](DEVLOG.ko.md) · English · [日本語](DEVLOG.ja.md) · [Contribution guide](../../CONTRIBUTING.md)

The record starts with the first model on November 24, 2026. Early passages describe the project as it stood at the time. For the latest city-model verification, see the November 27★ entries; for the current public deployment policy, see the November 28 entry at the end.

## What we fixed first

At first this was a private repository with only notes about access. Starting with the Hwangnidan-gil references makes it easy to mistake a few blocks for all of Gyeongju. We selected municipal code 47130, loaded both source polygons and their 770 boundary coordinates together, and used Hwangnidan-gil as the origin of an approximate meter-based coordinate system. A gold boundary and brighter ground mark the municipal area; the outside is muted. The presence of surrounding landscapes and the East Sea in the view does not mean the two sides of the boundary have equal detail.

## The citywide extent and urban structure

The first two DEM files covered only the 35° north band. After extracting the city boundary, we found its northernmost point at 36.079427° and acquired two more tiles. We sampled the whole area on a 212 by 209 grid (44,308 samples). The grid’s highest value was 1,116.9 m, a working-grid maximum rather than the surveyed elevation of a summit. A city-boundary test checks the second source polygon as well as the first land ring. Only the vertical axis was exaggerated, by a factor of two, for readability. The sea was flat; depth and tides were not simulated.

The first attempt to retrieve roads directly from Overpass timed out and left no usable sample. We did not record it as a success or substitute arbitrary straight lines. Instead, we downloaded Geofabrik's South Korea PBF and extracted public major roads and railways within Gyeongju. We supplemented the outskirts of Hwangnidan-gil with public OSM Map API data. The projected working inputs contain 4,698 linear features and 2,189 candidate building outlines. The Blender generation clips lines to the city boundary, and outlines must meet separate geometry validity and area checks. Neither number counts output meshes or all facilities. We gave road surfaces a display width and conformed them to ground triangles. Actual heights and crossing level differences for bridges, tunnels and retaining walls were not verified.

Bomun Lake was given a separate surface mesh from the public map outline. Its first verification showed no water. The collection tool had been improved, but Blender had been regenerated from an older snapshot. Instead of treating successful collection as enough, we tested for the same water body in both the saved snapshot and the final GLB, then rebuilt the source and web asset from the new collection.

## From Hwangnidan-gil to the Gyeongju toll plaza

The lanes and building outlines around Poseok-ro follow the actual map layout. Tiled roof silhouettes sit only on near-rectangular buildings. More complex outlines retain walls and flat roofs when forcing them into a rectangle would distort the shape. The small roof surfaces looked like patches in Blender's first output, so hanok candidates were rebuilt around four roof faces and a continuous ridge. Interiors and guessed business names or signs were not added. Daereungwon was a burial-mound concept, Cheomseongdae an exterior study of its bottle shape and square capstones, and Woljeonggyo, Donggung Palace and Wolji Pond, and Bulguksa used conceptual models distinguishing their main rooflines.

Gyeongju IC and the toll plaza are not at the same point. We cross-checked the Korea Expressway Corporation facility information with two OSM toll nodes and placed the plaza between them. Early views showed the roof up close without clearly separating the forecourt or lane widths. We made the paving a separate surface and gave the lane markings the same slope so they would be less likely to disappear below it. Columns and booths, the side eaves and the tiled center roof have distinct colors, heights and curvature. We moved Blender's near clip plane closer so the bottom of the near render no longer cut away the ground. Booth count, roof dimensions and lane width are not field measurements. Do not use the model for real lane guidance or driving.

## Blender and the static web

The editable source retains individual building objects and collections grouped by area. Only after saving the source, during web export, did we group static exterior walls, roofs and toll-plaza signs by material. From the same camera, the viewer draws a batch rather than issuing one draw per building. The GLB was compressed with gltfpack, but positions were kept as floating-point values so small structures would not be rounded into a city-scale integer grid.

```mermaid
flowchart LR
  A["City boundary, elevations and open maps"] --> B["Working snapshot in Gyeongju local coordinates"]
  B --> C["One editable Blender scene"]
  C --> D["Verification stills"]
  C --> E["Static material batches and Meshopt GLB"]
  E --> F["Three.js: move between 22 locations in one scene"]
  classDef src fill:#244552,color:#fff,stroke:#8fbac6
  classDef asset fill:#3e4a31,color:#fff,stroke:#acba81
  classDef view fill:#523c26,color:#fff,stroke:#d5b97c
  class A,B src
  class C,D,E asset
  class F view
```

The viewer does not fetch an external map or GIS JSON; it requests a single same-origin GLB. Switching between the regional view, Hwangridan-gil and the toll plaza moves the camera without rebuilding the canvas or model. It renders in response to input and caps the pixel ratio on high-resolution displays. Selecting a place shows whether it is a location marker, a conceptual model or based on mapped footprints, so the existence of a button is not mistaken for verified exterior fidelity.

## Remaining gaps and accuracy limits

Providing citywide coverage means having a terrain and transport base with no gaps at the municipal boundary. Buildings and landscaping across every eup and myeon, 3D marine and harbor facilities, major heritage exteriors and interiors, lane markings and civil-engineering grade changes are incomplete. You can navigate to Yangdong Village, Gampo Port and Seokguram, but they do not have detailed landmark models at this stage. Adding Hwangridan-gil signs, roof tiles and nighttime lighting or photograph-derived toll plaza dimensions requires rechecking the angles, dates and survey status of each source. The repository's existing private status was retained.

## Verified results and deployment preparation

- The same source scene was opened in Blender 4.3.2 and rendered at the whole-city, Hwangridan-gil and toll plaza views. [Overview](../renders/gyeongju-overview.jpg), [historic downtown](../renders/gyeongju-hwangridan.jpg), and [toll plaza](../renders/gyeongju-toll.jpg) are actual model renders.
- The exported GLB shrank from 8,564,028 to 1,551,732 bytes (81.9% smaller). gltfpack reported 48 meshes, 222,009 triangles and zero textures. Tool counts do not measure real phone FPS or LCP.
- Four Node checks passed for elevation coverage across both boundary polygons, roads/railway/water/outline input, final GLB and size budget, and real Three.js Meshopt decoding. TypeScript and Vite production builds passed. Local socket restrictions on temporary Chromium prevented completing automated interaction tests.
- Expired requests redirected to login HTML or another host are not decoded. GLBs are requested only at the same address, with no alternate host bypassing browser credentials.
- The candidate production address is `twin.gyeongju.rhee.life`. Verify Access policy before wiring production content. Deployment and DNS findings are recorded separately below.

## Production deployment verification · November 24, 2026 KST

- DNS for the [production URL](https://twin.gyeongju.rhee.life/) now uses a new proxied CNAME pointing to this project’s Pages host. Other domains and policies were unchanged. We retested after Cloudflare marked both domain ownership and HTTPS active.
- Access was applied first to the production custom URL, the default Pages URL, and hash-specific subdomains. All three use the same two per-account sign-in rules and 10-minute sessions. Email codes follow the provider’s 10-minute expiry. We checked the site and GLB separately on every host so the new origin did not leave an unauthenticated model URL.
- Production builds only from `main` in the private GitHub repository. Preview builds and PR comments were disabled. Production runs `npm test && npm run build` to create `dist`. The first automatic request did not start immediately, so the same `main` SHA was explicitly requested once as production. [Production revision `8162b04`](https://github.com/hslcrb/gyeongju-digital-twin/commit/8162b0451a8608e8e1fc005598a82ecb0cd284d3) succeeded at 14:19:38 KST, was selected for production, and received the custom domain.
- Afterward we requested HTML and a versioned GLB over unauthenticated HTTPS from each of the three hosts. All six requests returned HTTP 302 and an Access authentication URL. Seeing a login screen does not prove rendering after approved sign-in; we did not log in as the user.
- A local overlap remains between the toll plaza and arterial road. A trial cut made the seam visibly wider and was not deployed. No exact road elevation transition is claimed without a survey.

## November 26, 2026: expand the old center, Gampo and school sites

The first version jumped to isolated landmarks on a citywide boundary and a coarse continuous elevation model. Instead of rebuilding the entire regional GLB, we made three separate detailed scenes from their respective sources. The [old-city model](../places/downtown/CITY-DETAIL.ko.md) expanded map coverage from Hwangnidan-gil and Daereungwon toward the northern shopping center and Hwango-dong. Two public map inputs supplied a newer scene with 4,000 building outlines, 1,116 road ways, approximate tiled roofs and identifiable green space, walls and burial mounds in a separate Blender file. Reducing the octagonal joins created at each straight road break took the count from 188,100 to 82,828 faces. That does not mean every building in the wider city is detailed.

For Gampo Harbor we used public coastline and breakwater mapping plus separate elevation samples to reveal a harbor previously buried in the regional surface. The school assets use public locations and verified floor counts for main and rear buildings without including students or facility interiors. A stale response no longer replaces a newly selected place when visitors switch rapidly; the viewer returns to the world layer if authentication expires or a model fails. The private access rules in effect then were unchanged. [Viewer integration and tests](../engineering/LAYER-INTEGRATION.ko.md) logs the load sequence, local build missteps and fixes, the two-layout regression and limits of regenerating the existing citywide layer.

## 2026-11-26 · Main building exterior at Geunhwa Girls’ Middle School

The fact that the girls’ middle and high schools share a campus was not enough to identify the middle school building. An archived article showed separate views of the two schools below its text; opening the photo labelled **girls’ middle school** resolved the identification. We modeled the pale bands and glazing, projecting brick columns, clock feature and teal vertical windows as actual mesh geometry, leaving out campus facilities and interiors not confirmed in photographs. The existing button requests a separate GLB only when clicked; builds without the detail file fall back to an education-site marker. [Photo selection, renders, regeneration and checks](../places/civic/GEUNHWA-MIDDLE-EXTERIOR.ko.md).

## November 26, 2026: one scene for all locations in world coordinates

Opening a place exterior no longer hides the world terrain or the previous exterior. We resolved duplicate terrain in downtown and Gampo, duplicate walls in front of the Poseok-ro facades, coarse terrain cutting across the area in front of Geunhwa Girls’ Middle School, and a black seam behind Woljeonggyo separately. [Composition, the shared Blender scene and verification](../engineering/CONTINUOUS-WORLD.ko.md).

## 2026-11-26 · Public road network and Hwangnidan-gil storefronts

The regional model covered only major roads, leaving gaps in local streets around outlying towns and townships. Adding lights and markings to Poseok-ro alone would not fix that. We pinned the exact regional South Korea OSM source and reclipped public roads and paths to Gyeongju. We did not scatter decorative lamps arbitrarily: with no individual locations, only roads tagged as lit received 546 estimated lamps. Five pavement files and the paint/light files all export from one Blender road source. Replacement happens only after all new surfaces load, so partial request failures do not remove existing roads. [Road coordinates, tags, dimensions, and source reconstruction](../transport/ROADS.ko.md).

We prioritized Hwangnam Jjondeugi (1078), Gyeongju Hwanggeum Sipwonppang (1083), and Gabaehyangju (1063), matching addresses and photos. Map pins may fall beside the road rather than at building centers, so we identified street-facing edges from OSM outlines and rebuilt those facades. Public addresses and facility descriptions checked locations; photos and map outlines checked appearance and direction. We did not claim to inspect individual building-register records. Only the approximate walls and roof of each matching footprint were replaced; neighboring buildings and roofs remained. [Storefront sources, renders, and individual accuracy](../places/downtown/HWANGRIDAN-STREETFRONTS.ko.md).

The first continuous scene backed the camera away from the full building, putting it inside the wall opposite narrow Poseok-ro. Large graphic markers from an existing city link also covered the sky. We used wider lenses at short range from street-facing edges and hid only exaggerated nonphysical departure and arrival markers in the default scene, not neighboring buildings. Actual desktop and mobile WebGL confirmed the three buttons, retained assets after returning to the global view, and one request per road tile.

## 2026-11-26 · Restoring 386 missing Blender road-network meshes

The 21,108 aboveground pieces could not be compared directly with 21,152 unique input IDs. A way crossing the boundary can become several pieces, and the old generator deliberately skipped 386 pieces it classified as underground. First we wrote a failing test that matched all pieces to meshes in the same snapshot. Then we exported eight surface passages as normal surface routes and 378 tunnels and underpasses as a separate lower layer. To avoid reporting success even when a piece ends up in the wrong place, we counted the faces each batch produced at their actual positions. All 21,494 pieces from 21,152 IDs within the municipal boundary now have Blender faces.

Rather than adding the underground GLB to automatic streaming, we linked it exclusively to the combined edit source, in a collection hidden by default. We avoided showing underground roads through terrain gaps from high cameras or forcing phones to request an unnecessary model. For the same reason, the existing regional, downtown and Gampo fallback roads are kept in the Blender data and hidden only when all new tiles are available, to prevent overlap. The road document records limitations, input tags, checks of individual faces and the [citywide Blender road-network render](../transport/ROADS.ko.md#후속-작업-빠진-도로까지-전부-메시화).

## November 26, 2026 · Gyeongju World layout, front gate, Draken, and moving the Mugunghwa train

Gyeongju World is not a separate scene the camera teleports into. Boundary data and detail models share the same location by Bomun Lake. The official guide helps check facility coverage; map data locates buildings, water, and paths. Draken was not a single named public map line, so we pieced together segments and checked the station and direction. Public figures such as 63 m and the vertical drop were references, not surveyed heights in the map.

Regeneration alone was not enough: we obtained the user’s actual Korail Blender binary and SVG from the same pinned commit and verified both Git hashes. The original vehicle meshes stayed; the separate web vector logo was re-exported as opaque navy mesh. We reviewed the Everland ride’s closed curve and same-screen camera approach without reusing its return track or coordinates. The points and directions that build rails in Blender feed the web and integrated file too, so all three use the same coaster path. [Facility and terrain sources, limits, boarding, and source recovery](../places/bomun/GYEONGJU-WORLD.ko.md).

An initial mapped building block at the gate blocked the open ticketing route shown in photos, and the plaza floated. We kept its outline to retain the map location and remodeled the gate and passage. Draken’s first high-camera render obscured its profile, with supports and rails too similar in saturation. We rendered from lower down, separated orange rails and brown posts, and verified the web GLB reproduced the same points and contained rail meshes.

Separate exterior and ride data protect static startup. Embedding distance-sample JSON in main JS yielded 197.38kB gzip; exporting the same JSON as a separate station-only request yielded 174.79kB. Train and route are not downloaded before selection. Both use the existing protected origin and failures leave the city unchanged. The time-sampled bogie layout from Everland was retained, with coaster banking added. At the closed seam, orientation stays continuous as the rear bogie crosses the first point.

## 2026-11-26 · Six Draken reference photos and a second exterior mesh pass

The previous model focused on the track layout and overall height silhouette. Comparing views from the parking lot, Ferris wheel, Krake side, and entrance showed differences in close-range connections, steps, stone entrance, and dragon. We kept the platform and existing rail centers, added a separate entrance portal, and built cross-members, bolts, flanges, and railings.

The first close render looked behind the arch, hiding the sign and dragon. We compared the public camera angle and model transform, rotated the gate by 180°, and moved the camera back. Widely spaced neck cross-sections made the dragon angular, so we interpolated rings along the curve and set overlapping scales. [Draken mesh refinement](../places/bomun/DRAKEN-EXTERIOR.ko.md) records sources, residual errors, face checks, and renders. It is not a model of real operations or safety structures; the Mugunghwa-ho animation was unchanged.

## November 26, 2026 · Refining Geunhwa Girls’ Middle School and fixing buried roads

### What we found first

The school had a recognizable silhouette, but at close range the windows appeared as one strip and the brick columns and clock tower seemed stuck to the wall. Roads had a larger problem: terrain hid parts of the pavement in town and in the hills, and in Gampo a broad overlapping Blender terrain covered the detailed terrain. Changing the pavement color or draw order would not keep geometrically buried roads visible in the editable file. We fixed how the heights were generated instead.

### 1. Geunhwa Girls’ Middle School: rebuilding the facade from the photos and location

- We compared the existing model with public photos in the [exterior record](../places/civic/GEUNHWA-MIDDLE-EXTERIOR.ko.md). Layout, overall height, and web camera anchor stayed the same; visible front elements received distinct depths and materials.
- Sills, vertical frames, glass panes, and light wall panels are separate along the window bands. Brick columns have projections and joints that cast shadows. The central clock and teal vertical windows are divided by height. The canopy has a sloped surface and frame.
- Front stone borders and planting evoke public photos rather than measured features. The unphotographed interior and rear elevation are not presented as verified. School position and other education facilities’ names and models are unchanged.
- Reviewed the [front render](../renders/geunhwa-middle-exterior.jpg) and [close-up](../renders/geunhwa-middle-exterior-detail.jpg). The web GLB grew from 289,448 to 371,896 bytes, meshes from 55 to 69, and triangles from 24,419 to 30,423. It stays a separate detail layer, avoiding a first-visit download.

### 2. Roads: following the actual terrain instead of a single center height

1. **Find the correct terrain first.** Query the actual regional, downtown, and Gampo terrain triangles shown on the web instead of the regional elevation grid. Woljeonggyo and the school use their own seam terrain. Blender clips regional terrain to the same window bounds as the web, preventing it from returning above Gampo detail.
2. **Sample the left and right sides separately.** Wide roads also have center samples. Even when both ends are above ground, the middle can cut through a hill, so only segments with mismatched intermediate height are subdivided at finer spacing. Face centers and edge midpoints are checked and required heights applied to the same cross-section.
3. **Lane paint follows the same road height.** To keep markings from sinking by independently following terrain, we use finished pavement triangles. Surface bridges have thin sides. The existing 378 tunnel and underground-road fragments remain in a hidden collection rather than being lifted. The mapping from 21,152 OSM roads to 21,494 fragments is unchanged.

### 3. Web and Blender verification

| Check | Reference file | Road face samples >4 cm below ground | Maximum depth |
| --- | --- | ---: | ---: |
| Earlier editable file | Before school and road fixes | 3,364 / 73,445 (4.58%) | 72.29m |
| Final GitHub editable file | `models/gyeongju-world.blend` | 158 / 104,996 (0.15%) | 0.66m |

Subdivision increased samples, so we compared ratios and worst cases as well as counts. The extreme appeared where the two Gampo terrains overlapped. Some shallow steep-slope or boundary overlap can remain; visual DSM fitting does not measure actual pavement.

- All 39 tests, TypeScript, and Vite passed. Chromium at 1280px and 390px verified Geunhwa, Hwangridan-gil, Gampo Harbor, five road tiles, and no request for underground roads. This is separate from protected production deployment.
- The consolidated source retains the grass collection in one file. Unseen fallback meshes, overlapping vertices, and duplicate nearly coplanar triangles were cleaned up. The compressed file is 25,236,614 bytes and opens in Blender 4.3.2 without external libraries or textures. We verified 1,526 objects, 21 top-level collections, and frames 1–1,075 of the Mugunghwa train returning to the platform. The original train repository and animation were not touched.

Web GLBs and height calculation are in [PR #17](https://github.com/hslcrb/gyeongju-digital-twin/pull/17). Open the [single integrated Blender source](../../models/gyeongju-world.blend) directly.

## 2026-11-26 · Adding KTX-Sancheon to Draken

### Scope and decisions

The two trains share the existing Draken platform without overwriting Mugunghwa-ho. Only regional models are requested on initial load, and Mugunghwa-ho remains the first platform choice. Explicitly selecting KTX-Sancheon loads two GLBs, for the power cars and intermediate passenger cars. If either is missing in a release build, the selector hides and the original Mugunghwa-ho educational scene still works.

The vehicles come from the [canonical source and exports in Korail Digital Twin](https://github.com/hslcrb/Korail-digital-twin_Mugunghwaho/commit/e2e8e8c64a04e2866dd17d24e633d7e58d301701). The short power-car nose has glazing, headlights, and exterior paint; intermediate cars are separate objects. Mugunghwa-ho source and model were unchanged. Transfer sizes are **461,860 bytes** for the power car and **447,112 bytes** for the passenger car. We do not claim to use Korail engineering drawings or match actual vehicle specifications.

### Track and camera

- The path keeps Draken’s existing 3D samples and banking normals. The fictional short consist is power car → two passenger cars → reversed rear power car. Body lengths 22.7/19.15 m and scale 0.38 come from the same settings. The spacing between each car’s bogies determines tangent and tilt. The bottom of the wheel is at GLB datum, so no extra body height is added.
- Short fictional connectors between vehicle ends keep the train visually joined on banks and steep slopes. The connectors, braking, acceleration, and four-second wait are scene effects, not rail or ride compatibility.
- Changing trains is locked while running or awaiting departure. After stopping, a cached different train can be selected. On transfer failure, only the failed cache is cleared for retry and the old train remains visible until replacement is ready. The chase camera is wider to fit four vehicles; Sancheon’s camera is labeled **nose view** since it has no actual cab interior.

### Blender and verification

![Power car and passenger cars of KTX-Sancheon on orange Draken rails in the first drop, Blender render of the source park mesh](../renders/gyeongju-ktx-draken.jpg)

`scripts/assemble-draken-ktx.py` adds a separate Blender scene sharing existing city terrain and park collections in one file. Mugunghwa-ho scenes, objects, and animation are untouched. Regional Gyeongju and park GLBs were regenerated from versioned sources, both matching deployed Git blob SHAs. Testing in Blender used actual Draken park data and verified the 1,075-frame run, with all four vehicles matching initial and final location and orientation. This PR does not change `models/gyeongju-world.blend`.

Where the original can be opened, save **one file** with the new scene at a separate path as below. The script refuses to overwrite the original. Public web builds include derived GLBs, not the editable Blender file.

```sh
blender -b models/gyeongju-world.blend --python-exit-code 1 \
  --python scripts/assemble-draken-ktx.py -- out/gyeongju-world-ktx.blend
```

- Tests cover route blob, station ride selection, requests before departure, Mugunghwa-ho return and cache, Sancheon wheel height and body lengths, and unlocking selection after arrival. Chromium at 1,280/390 px used a local production build, not an authenticated production session.
- Unauthenticated HTTP requests to the live root and new GLBs both redirected to existing Cloudflare Access login. Access policy and Pages configuration were unchanged.

## KTX-Sancheon follow-up: first drop and preserving the source

### Why four cars?

The [Korail twin](https://github.com/hslcrb/Korail-digital-twin_Mugunghwaho/blob/e2e8e8c64a04e2866dd17d24e633d7e58d301701/docs/DEVLOG.ko.md) shows ten cars (201 m) based on published specifications. Draken is a **fictional scene** fitted to a short platform and continuous banks, at 38% scale with front power car → two passenger cars → reversed rear power car. [T Express](https://github.com/hslcrb/everland-resort-digital-twin/blob/955a71ebd4301314c77622aa96a2d606d703fb91/docs/DEVLOG.md) uses 44% and two cars for its wooden loop. The routes share body proportions and materials, but manage consist length, cameras, and stopping separately. Both Git blobs match in all three repositories: power car **461,860 bytes** (`509e57e…`), passenger car **447,112 bytes** (`a96dbff…`), total **908,972 bytes**. This is just file size, not gzip transfer or the entire scene.

| Check | Expected result | Evidence |
| --- | --- | --- |
| Switching while stopped | Keep Mugunghwa-ho visible while requesting Sancheon, switch after load | Local Chromium desktop and 390 px; asset and state checks |
| Climb and first drop | Cars bank individually, without visible gaps at the couplers | [First-drop Blender render](../renders/gyeongju-ktx-draken.jpg), first-drop still |
| Stop after completion | Start/end positions and headings match, then train selection unlocks | Blender 1,075-frame start/end transforms and separate web ride check |

### Editable file and production are separate

- The [full Gyeongju source](../../models/gyeongju-world.blend) is untouched. The [assembly script](../../scripts/assemble-draken-ktx.py) saves a **separate file** with Sancheon and preserves source camera and collection visibility and Mugunghwa-ho. This release does not ship a new unified `.blend` overriding the source.
- Feature revision `fe454201829fabfea1176458ee77fca9286484a9` of [PR #19](https://github.com/hslcrb/gyeongju-digital-twin/pull/19) passed the [Cloudflare Pages check](https://github.com/hslcrb/gyeongju-digital-twin/commit/fe454201829fabfea1176458ee77fca9286484a9/checks) at **2026-11-26 20:43:21 KST**. Controls were tested in the local production build. In production, unauthenticated root and model URLs redirected to existing Access. A complete authenticated run and device performance are separate checks.

## November 26, 2026 · Hwangnidan-gil façades, second pass, and Gyeongju by day and night

We kept Hwangnam Jjondeugi, Golden Ten-Won Bread and Gabaehyangju, and added distinct façades for Olive, No Words, Hwangnam House and Hwangnam Toad Restaurant. Premium Dance Academy in Nodong-dong became a separate place after checking the official address, second floor and OSM outline. Its exterior remained marked approximate because no site photo had been verified. New browser façades share one GLB; roads, city models and Access settings are unchanged.

First, white joints hid the green window frame at No Words; the glazing and frame moved forward. At Toad Restaurant, lower sides and the recessed passage were separated so the timber wall no longer appeared to seal the door. Kilometer conversion was applied twice to Blender night lighting and overexposed the first pass. We rerendered after correcting it to check the eaves, materials and light spill on pavement separately.

Day uses a CC0 cloud panorama, and night uses the dark upper-sky tones in photos and catalog stars repositioned to Gyeongju time. Directional and local nighttime lights cast real-time shadows; signs in Gowun Batang and Gowun Dodum were baked to meshes. Times were fixed for comparison, not live weather or a survey. [Site evidence, Noonnu, actual Blender renders and reproduction](../places/downtown/HWANGRIDAN-DAY-NIGHT.ko.md).

### Forecast integration and expanded magic hour

Fixed day/night controls were removed from the default view. Gyeongju local time and hourly forecast now select sky automatically, with old controls only in the sources preview. Eight categories × 12 scenes have node-based worlds and reference sheets from real Blender renders. Open-Meteo uses fixed coordinates and caching, so 3D and place selection survive provider outages. The sunset calculations, seasons, star directions, WMO branches and asset ledger were cross-checked. [Illustrations, all 96 Blender sources, renders and limits](../engineering/GYEONGJU-SKY-ATLAS.ko.md).

Validation covered 28 related Node tests, Vite types/build and Chromium at desktop 1280px and mobile 390px: eight place selections, day/night and sunsets on two dates. Stable browser runs used local forecasts and the actual upstream Gyeongju response was confirmed separately over HTTP. Regional GLB matched the production Git blob, and downtown was regenerated from existing sources. Restricted road tiles and some large optional layers were omitted locally. Existing city and road assets were not replaced.

## November 26, 2026 · Map-verified downtown intersections and road surfaces

We grouped 38 downtown OSM signals into 19 clusters. To avoid invented poles in traffic lanes, poles, horizontal three-light signals, and hoods were installed only at 16 clusters with verified roadside placements. Sixteen blue signs use real street names including Poseok-ro and Cheomseong-ro. Hangul and Roman text are raised meshes, not textures. Pole positions and fixed indications are approximate, not live signal data.

Forty-four tagged samples of asphalt, blocks, gravel, concrete, and stone were fitted to existing surfaces. Asphalt detail is concentrated at edges to avoid hiding lane marks; closed geometry includes 990 curbs, 4,838 blocks, and 13,546 aggregate pieces. This neither replaces all city roads with one surface nor claims a citywide survey. [Reusable parts, sources, and Blender renders](../transport/ROAD-STREETSCAPE.ko.md).

### Blender report renders

![Actual night Blender render of Hwangnam Toad with bulbs, stone pavement, and stars](../renders/street-hwangnam-toad-night.jpg)

![Comparison sheets for 12 clear and 12 golden-hour skies](../renders/sky-atlas-clear-golden.jpg)

![Actual Blender close-up of the raised letters and thickness of a Korean road sign on Poseok-ro](../renders/gyeongju-road-streetscape-plaque.jpg)

[Full day and night shops and academy set](../places/downtown/HWANGRIDAN-DAY-NIGHT.ko.md#렌더-갤러리) · [All 96 sky comparisons](../engineering/GYEONGJU-SKY-ATLAS.ko.md#보고용-렌더-모아보기) · [Intersection renders and mesh reproduction](../transport/ROAD-STREETSCAPE.ko.md).

## 2026-11-26 · Gyeongju-wide forest and trees on Tohamsan

ESA WorldCover 2021 canopy was overlaid on the existing Copernicus DSM. We inspected the full administrative boundary and used classified 24 m cells, not arbitrary forest in seas or fields. About 936.22 km² is the dataset total, not official forest statistics. Viewers can visit 204 named Gyeongju peaks in OSM. Peak names, listed elevations and rendered terrain heights come from different data.

Close views load CC0 pines, oaks, cherries, and ginkgos. Distant views use canopy density and light batched meshes, not individual tree records or current bloom. Distance fog originally made mountains disappear in the overview. We reduced overview fog and kept forecast-driven fog near ground. Detailed forms also populate in front of the camera rather than just beneath it, extending visible trees when zooming in.

![Actual Blender render using Tohamsan DSM and ESA canopy](../renders/gyeongju-forest-cycles-toham.jpg)

The [96-hour forecast handler](../engineering/GYEONGJU-SKY-ATLAS.ko.md) was separately checked with an actual local response: HTTP 200, Asia/Seoul, and 96 times. [Forest sources, editable files, actual Cycles and WebGL](../engineering/GYEONGJU-FORESTS.ko.md).

## November 26, 2026 · Stable trees across distance and free flight

Different trees in near, middle and distant views made their positions and sizes change on zoom. Trees now share an identity, with surrounding crown or actual species meshes added by distance. Slope, ridges, land-cover edges and variation by grove replace regular spacing. Existing crown-data bounds and visualization DEM height remain.

Approach-lane vertices at Poseok-ro and Cheomseong-ro follow actual road mesh heights. Gampo Port's original water mesh mixes six wave groups and foam, moving only while sea is visible. The large harbor name disc is hidden in the detail model. Free flight uses WASD and mouse look with rendered terrain-triangle collision. Holding descent at Tohamsan stopped at least 3.2 m above modeled ground.

![Actual Blender render of Tohamsan's western slope](../renders/gyeongju-woodland-v2-cycles.jpg)

![Actual Blender render of Poseok-ro and Cheomseong-ro lane markings](../renders/poseok-lane-markings.jpg)

[Forest, road, Gampo and flight renders and implementation boundaries](../engineering/GYEONGJU-WOODLAND-AND-FLIGHT.ko.md).

## Late November 26, 2026 · Bulguksa, mature Tohamsan trees, and solid Gampo roads

### Bulguksa: from a single hanok roof to a temple precinct

The initial regional Bulguksa was a conceptual roof. We compared the temple’s official guide, heritage photos and drawings, and OSM outlines and pagoda locations. From the lower court, Jahamun, Daeungjeon, and the western Geungnakjeon appear at different elevations. Cheongungyo and Baegungyo are separate from Yeonhwagyo and Chilbogyo; the east Dabotap and west Seokgatap use different models. Beomyeongnu, Jwagyeongnu, Museoljeon, and the direction toward Birojeon, Gwaneumjeon, and Nahanjeon continue within the same precinct. Similar tiled roofs differ in ridge length, bay spacing, and platform. Wood, stone, and tiles are 3D parts instead of full photographs pasted on planes.

In the first web check glTF could not interpret Blender procedural materials, so roofs and land were white. The editable source is preserved and explicit base colors are applied only to web conversion. The camera now looks into the court from above the eaves instead of passing through Jahamun’s roof. Load failure keeps the original region; success replaces terrain only immediately below Bulguksa. Interiors, survey-quality reproduction of all ornaments or statues, usable routes, and Seokguram detail are outside scope. [Detailed Bulguksa development log](../places/heritage/BULGUKSA.ko.md)

![Blender review overview of Daeungjeon, Geungnakjeon, stone terraces, and rear halls](../renders/bulguksa-overview.jpg)

![Blender render of Bulguksa’s wide front stone terraces](../renders/bulguksa-stone-gates.jpg)

![Both pagodas in the Daeungjeon court in one Blender frame](../renders/bulguksa-twin-pagodas.jpg)

![Actual WebGL verification of the Bulguksa courtyard location](../renders/bulguksa-web-court.jpg)

### Tohamsan: low shrubs and tall trees

Existing satellite coverage and same-tree LOD rules stay. Uniform crown height made the mountain look like shrubs, so mature trees, young trees, and shrubs are distinct, with trunks visible nearby and tall crowns rising at a distance. Typical profiles are 17–29 m for mature pines and 16–27 m for mature oaks. Density still varies with terrain and stands rather than repeating tall trees densely everywhere. These are not measurements of individual Tohamsan trees. [Detailed forest development log](../engineering/GYEONGJU-FORESTS.ko.md)

![Blender Cycles render of tall crowns and low vegetation on Tohamsan’s slope](../renders/gyeongju-forest-tall-toham.jpg)

![Actual size comparison of mature trees, young trees, and shrubs](../renders/gyeongju-forest-tall-species.jpg)

![Tree trunks and low vegetation during low-altitude free flight at Tohamsan](../renders/gyeongju-forest-tall-flight.jpg)

### Gampo: removing map symbols and giving real roads thickness

The reported broad yellow band was not a Gampo Harbor road. Three band pixels over land and water at the same Chromium camera all traced to a 46 m-wide administrative boundary symbol. We hid only the band in the scenic view rather than adding nonexistent roads or bridges. The National Route 4 guide and detailed harbor paving were replaced with meshes having asphalt tops, sides, and bottoms only where public data confirms roads or bridges. Existing shoreline, sea, and waves are unchanged. [Detailed Gampo development log](../transport/GAMPO-ROAD-MESH.ko.md)

![Browser comparison of the gold boundary before and after, same Gampo Harbor camera](../renders/gampo-road-mesh-compare.jpg)

![Blender close-up verifying map-aligned Gampo asphalt and cross-section](../renders/gampo-road-mesh-close.jpg)

**Verification:** TypeScript/Vite production build, 28 affected Node checks, reopened Blender source, and an actual Chromium render of Bulguksa. Some existing large optional layers were absent from the local test copy, so regional data and production deployment checks were verified separately. [Bulguksa detail](../places/heritage/BULGUKSA.ko.md) documents reproducing the terrain seam and coordinate/calculation basis.

## November 26, 2026, evening: boundaries, Gampo scenery, foliage and another Bulguksa review

- **Boundaries:** A recognizable map symbol replaces the gold surface that visitors mistook for a road. It starts off; turning it on in the sidebar shows the municipal outline and 22 administrative units (4 eup, 8 myeon and 10 dong). Small existing coastal components are retained. Jungbu-dong is not displayed separately after the 2025 merger. The map and camera persist when visitors toggle rapidly or retry a download. [Boundary sources and Blender](../data/ADMIN-BOUNDARIES.ko.md)
- **Gampo coast:** Public mapping and a 30 m class DSM informed separate dry sand, wet sand, shallows and foam at Oryu Goara, Jeonchon Solbat and Najeong Gounmorae. The regional DSM buried Yonggul at Jeonchon. We added one rock-face window alongside the two sandy coast windows and aligned only water and terrain. Songdaemal rocks and the Yonggul entrance are generalized. Three windows for terrain, sand and sea are retained in GLB and Blender form. This provides neither actual tides, waves, depths, cave interiors nor a comprehensive coastal survey. [Gampo evidence and renders](../places/coast/GAMPO-NATURE.ko.md)
- **Forest:** Spherical canopies were removed. Blender meshes showing leaves and branch silhouettes remain before you approach, and trees have staggered far, middle and near transition thresholds. A distant tree’s root coordinates, scale and species do not change. Near oaks pair their existing trunks with transparent leaf canopies. This does not render every tree at maximum quality at every distance, and representative placement and upper limits remain. [Leaf mesh and actual renders](../engineering/GYEONGJU-FORESTS.ko.md)
- **Bulguksa:** Five ground pieces became one terrain, and the site boundary now follows the same color and elevation rules as the surrounding mountain DSM. Overlapping roof and stone walkway surfaces were separated by actual height and material to reduce striping. The editable file uses CC0 trees with real leaf meshes instead of primitives, without duplicating the trees in the viewer. [Bulguksa second review](../places/heritage/BULGUKSA.ko.md)
- **Source:** The four changes are stored as four editable scenes in [one Blender source](../../models/gyeongju-nature-edition.blend). Existing local sources and the prior whole-city assembly remain unchanged. The viewer receives the same spatial models as Blender-exported GLBs and handles the map controls and foam animation.
- **Checks:** TypeScript and Vite, 39 related Node checks, reopening the four Blender scenes, and Chromium at 1280px and 390px for foliage transitions and fixed coastal, boundary and Bulguksa views. Physical-device performance and end-to-end operation with an authorized account are separate from these local checks.

![Municipal area and administrative subdivisions](../renders/gyeongju-administrative-boundaries.jpg)

![Oryu Goara Beach in the real Blender scene](../renders/gampo-nature-oryu.jpg)

![Far, mid and near canopies with branches and leaves checked in Blender](../renders/gyeongju-forest-leaf-sheet.jpg)

![New Bulguksa review render after reducing overlap and an overly bright site](../renders/bulguksa-twin-pagodas-v2.jpg)

## 2026-11-26 overnight · Gyeongju expressways and toll plazas, with GLB optimization that preserves appearance

### Expressways and ramps

We again compared the routes actually crossing Gyeongju’s municipal boundary on open maps with interchange names in Korea Expressway Corporation and municipal materials. Considering only the Gyeongbu Expressway (1) and Donghae Expressway (65) would miss the Daegu–Pohang Expressway (20) across Gyeongju’s far north. The three routes and their links to Gyeongju, West Gyeongju, East Gyeongju and South Gyeongju interchanges are included. West Gyeongju is the official name after renaming.

Of 257 original OSM links, we placed 92 surface mainline links, 57 surface ramps and 86 bridge-tagged links at their original coordinates. The 22 tunnel links remain in the evidence data; no fictional pavement was added above them. Road thickness, lane and edge markings, and bridge decks are Blender meshes. Lane tags were used to derive widths only where present; this is not a complete survey of road sections, curved structures or lane paint. [Sources and levels of fidelity](../transport/GYEONGJU-EXPRESSWAYS.ko.md)

![Actual Blender aerial comparison of the Gyeongju, West Gyeongju, South Gyeongju and East Gyeongju interchanges](../renders/gyeongju-express-interchanges.jpg)

### Four toll plazas

We compared the Gyeongju Toll Plaza’s tiled canopies at different heights, two Hi-Pass lanes on each side, gantry, plaque and booths separately using Korea Expressway Corporation materials. The exterior follows documented official photos and the OSM plan, but the pillars, roof tiles, colors and exact circulation were not surveyed. For West, East and South Gyeongju, the distinct roof outlines come from OSM; cladding, booths, signs and lane details are marked as approximate. The four sites are not copies of one model. [Sources and Blender files for each toll plaza](../transport/GYEONGJU-TOLLS.ko.md)

| Gyeongju | West Gyeongju |
| --- | --- |
| ![Gyeongju Toll Plaza tiled roof source inspection](../renders/toll-exterior.jpg) | ![West Gyeongju Toll Plaza Blender render](../renders/seo-toll-exterior.jpg) |

| East Gyeongju | South Gyeongju |
| --- | --- |
| ![East Gyeongju Toll Plaza Blender render](../renders/dong-toll-exterior.jpg) | ![South Gyeongju Toll Plaza Blender render](../renders/nam-toll-exterior.jpg) |

### Optimization without changing appearance

The renderer recalculated child matrices each frame even though static GLB local and world transforms were unchanged. Only static assets reuse their transforms; they update if a parent node or the asset’s anchor moves. Draken, the sea, camera and forest animations are not frozen.

On the same Chromium setup, 23 GLBs and all three respective PNG pairs for regional Gyeongju, Tohamsan and Cheomseongdae were byte-identical. The comparison changed zero pixels, and matrix multiplications alone dropped 97.3–98.6% over the same 80 updates. This is not a gain in overall FPS or file downloads. Separately, the new expressway GLB fell from about 13.9 MB uncompressed to 1.79 MB packed, and the four plazas total about 416 KB. WebGL assets are fetched once and reused for regional links and camera movement. [Before/after measurements and PNG hashes](../engineering/STATIC-GLB-OPTIMIZATION.ko.md)

![Optimized Gyeongju map rendered using the same appearance and triangles](../renders/static-glb-optimized-overview.png)

**Integration checks for this round:** The regional assets and new roads and plazas coexisted while 49 related Node tests and the Vite production build passed. At Chromium widths of 1280 and 390 px, all four plazas and three routes could be selected in the same canvas and each GLB was loaded once. Local checks used a copy lacking several large existing road tiles, so the live build and Access are verified separately.

## November 27★, 2026 overnight · Gampo breakers over time

Uniformly repeating wave lines were replaced by breakers of different lengths and broken residual foam. Dry and wet sand, the actual OSM coastline and bytes of the Blender vertex-colored water mesh are unchanged. Motion and reduced motion were checked at desktop Oryu Goara and mobile-width Najeong. Continuous rendering stops in the overview. [Before/after frames and verification](../places/coast/GAMPO-BREAKERS.ko.md)

## November 27★, 2026 overnight · Hwangseong Elementary main building

We replaced the diagrammatic school with an exterior main-building model based on public photos and the OSM footprint. Three window bands, two vertical verdigris glass features, ochre brick, and a red gabled roof are separate meshes. It includes no surveyed details, interiors, or circulation infrastructure. If the detailed model cannot load, the existing location marker remains. [Source, credits, and web verification](../places/civic/HWANGSEONG-ELEMENTARY-EXTERIOR.ko.md)

![Actual Blender review render of Hwangseong Elementary School’s main building](../renders/hwangseong-elementary-exterior.jpg)

## November 27★, 2026, night: exterior of Bulguk Kindergarten

We compared the Ministry of Education's and the kindergarten's official location with a 2018 public exterior photograph from the city. The aerial roof outline, red brick, vertical glazing and bright bands are separate Blender meshes. Current operation, present appearance and unverified ground elevations are not stated as facts. The old place marker is hidden only after the new exterior loads successfully. [Sources, scope and source assets](../places/civic/BULGUK-KINDERGARTEN-EXTERIOR.ko.md)

![Blender verification render of Bulguk Kindergarten on Dabul-ro](../renders/bulguk-kindergarten-exterior.jpg)

## November 27★, 2026, night · Gyeongju National Museum

Instead of location markers, we used official roof and exterior references and public map outlines to distinguish the Silla History Gallery, Special Exhibition Gallery, Silla Art Gallery, and Wolji Gallery. Around the four galleries alone, we joined existing DSM and foundations into one terrain surface. Public photos were references and are not reproduced. [Sources and Blender review](../places/civic/GYEONGJU-MUSEUM-EXTERIOR.ko.md)

![Blender exterior review of the four galleries](../renders/gyeongju-museum-campus.jpg)

## November 27★, 2026 overnight · the Premium Dance Academy address

The official channel’s second-floor record was matched to a fresh OSM polygon extract. The first-floor shell has no assigned tenant and the second-floor marker is a separate mesh. Without a verified public frontage photo, signs, height and windows are not claimed as exact. The new GLB hides only the original academy sketch after loading, leaving other shops. [Evidence and Blender](../places/civic/PREMIUM-DANCE-BUILDING.ko.md)

## November 27★, 2026, night · Silla Great Bell pavilion

We distinguished the modern bell in the park at 767 Taejong-ro from the National Treasure original in the Gyeongju National Museum. Public photos guided the three-bay pavilion and updated paint. Editable meshes include the pavilion, 3.66 m bell with simplified diameter and relief, eaves, rails, and tiles. Only a 24 × 26 m window of existing city terrain and temporary building is replaced. [Sources, terrain fit, and Blender](../places/heritage/SILLA-GREAT-BELL.ko.md)

### First integrated batch and native files

The [progress log](milestones/NIGHT-PROGRESS-20261127.ko.md) records inputs, coordinates and reproduction limits by site. We packed and reopened six editable Blender scenes and verified 61 Node checks, Vite, and two browser widths. A separate fix restored flight ground heights missing in fallback education layers and nested ground GLB nodes.

## November 27★, 2026, overnight · Current Gyeongju Station, Wolji, Bunhwangsa, Central Market and Gyerim

We replaced the old ‘Gyeongju Station’ concept box using photos and published plans of the current high-speed rail station in Geoncheon-eup. Wave-shaped steel sits above the glazed grid, and the truss triangles can be made out from the front. We used the current station name and documented the distinction from the former Seongdong-dong station in a [separate build record](../transport/GYEONGJU-STATION-EXTERIOR.ko.md). The two old roof and station-building meshes change visibility when the new asset arrives.

At [Donggung Palace and Wolji Pond](../places/heritage/DONGGUNG-WOLJI.ko.md), we cut two island holes in the water geometry itself, rather than overlaying green islands. The three restored pavilions’ eaves, stone terraces, tile channels and painted timber frames were split into meshes. The yard stood out as a bright rectangle in the first browser preview, so it now starts with the same vertex color as the downtown ground and transitions to a soil tone over 35 m inward. The new framing is applied only once the detailed asset has loaded, instead of the broad location marker. Pre-existing regional snapshots and fallback behavior are unchanged.

![Actual Blender Cycles aerial view of Wolji](../renders/donggung-wolji-overview.jpg)

[Bunhwangsa](../places/heritage/BUNHWANGSA.ko.md) looks at the confirmed stone pagoda base instead of the old representative point. We modeled the rough stone base, masonry courses, niches and lion statues without broadly cutting the ground. At [Central Market](../places/downtown/GYEONGJU-CENTRAL-MARKET.ko.md), we removed only the overlapping parts of the north façade wall and roof, not the whole road. Red lettering, mint arches, blue louvers and pedestrian paving are separate meshes.

At [Gyerim](../places/downtown/GYERIM-WOODLAND.ko.md), six paths mapped inside the woodland boundary were draped onto the terrain. We placed 91 trees away from the paths and clearing. Treelines looked polygonal in the first render with solid crowns, so we retained trunks and branches but moved to transparent leaf meshes. Blender keeps positions and individual trees editable; the web uses five instance batches for the same trees. The global sample forest remains if loading fails.

![Actual Blender Cycles exterior of Central Market](../renders/gyeongju-central-market-exterior.jpg)

The [five editable scenes](../../models/gyeongju-night-facilities-02.blend) and their individual GLBs are preserved separately. Integration details and the scope of current checks are in the [overnight progress log](milestones/NIGHT-PROGRESS-20261127.ko.md).

## November 27★, 2026, overnight · Daereungwon, Seokguram, Yangdong Village and East Sea heritage

At Daereungwon we removed five arbitrarily placed mounds and located 16 map-supported mounds in the shared city coordinates. Cheonmachong uses the recorded 47 m and 12.7 m; the two Hwangnamdaechong peaks use their individual heights. For the remaining profiles derived from outlines, we do not claim nonexistent survey measurements. Instead of recreating all 23 tombs, we connected the 17 publicly mapped paths and the pond inside the park boundary with Blender meshes. [Daereungwon exterior build record](../places/downtown/DAEREUNGWON-EXTERIOR.ko.md).

At Seokguram we modeled the curves of the wooden shelter roof, red members and teal lattice within the verified outline of the shelter visible today. To deal with exaggerated local DSM heights, we adjusted only the stone foundations directly beneath the shelter rather than masking the area with a large slab. At Gwangajeong in Yangdong Village, a GLB ray check confirmed that light could pass into the open courtyard between its square-plan roofs. We fit the public-facing front grounds seen in photos to the terrain, without making scenarios to open the shrine, nearby occupied houses or private interiors. [Seokguram exterior](../places/heritage/SEOKGURAM-EXTERIOR.ko.md) · [Gwangajeong exterior](../places/heritage/YANGDONG-GWANGAJEONG.ko.md).

The Gampo Port south breakwater lighthouse is not a copy of Songdaemal Lighthouse or of one model scattered around harbors. We checked the actual breakwater height with rays at seven points and adjusted the tower to sit slightly into the concrete. The openings in the three-story pagoda-shaped structure were cut through the walls, not painted black. [Gampo lighthouse exterior](../places/coast/GAMPO-SOUTH-BREAKWATER.ko.md).

For Daewangam off Bonggil-ri we modeled only the rocks confirmed above the water. In the first Cycles render the rocks looked rounded and regular, so we varied the triangular grid and added intersecting strata, ledges and a dark waterline. Foam uses broken strips and wash areas close to the rock rather than photographs. Water channels in all four directions remain open in the actual GLB. The visible features above water are kept separate from recorded underwater structures. [Daewangam scope and verification](../places/coast/MUNMU-DAEWANGAM.ko.md).

![Rock faces and foam, Blender Cycles](../renders/munmu-daewangam.jpg)

## November 27★, 2026, overnight · Civic exteriors, Jeonchon dragon caves and Gameunsa Temple Site

Gyeongju Arts Center’s curved white surfaces, long lobby glazing, separate wing and fountain plaza follow forms confirmed in operating and architectural records and maps. For the [Gyeongju City Hall main building](../places/civic/GYEONGJU-CITYHALL-EXTERIOR.ko.md), we first distinguished the buildings in aerial imagery to avoid mistaking the entire campus polygon for the main building, and separated approximately 53.58 m of frontage to model. The authored mesh contains windows and doors, solar panels, a canopy and the public-facing façade only.

We did not make up a rectangular [Hwarang Exhibition Hall](../places/civic/HWARANG-VILLAGE-HALL.ko.md) because the map lacked a footprint. Its curved outline was verified with official plans and photos and aerial imagery of the same position. The first camera was blocked by a DSM hill to the south, so we framed it from the east where the real public forecourt is visible. The terrain correction applies only around the hall.

For the two pagodas at [Gameunsa Temple Site](../places/coast/GAMEUNSA-PAGODAS.ko.md), we used a roughly 30 m DEM in a limited patch. A corner of the west pagoda’s base floated in the first render, so we added a small visual footing correction immediately underneath and blended its outside edges back into the terrain. We did not reconstruct the entire site or lost buildings.

For the [Jeonchon dragon caves](../places/coast/GAMPO-YONGGUL.ko.md) we retrieved the two locations from OSM again. The existing smooth DSM covered the mapped entrances, so we made only the smallest needed opening in one cliff node. The new rock forms distinguish Saryong Cave, tall and narrowing, from Danyong Cave, with its low opening. Rays checked both entrances for obstruction. All 63 pairs of boundary rays on the distributed file found no gaps. Underwater survey and actual access advice are entirely out of scope.

![Actual Cycles render: layered rock at Jeonchon Saryong Cave](../renders/gampo-yonggul-saryong.jpg)

## November 27★, 2026, overnight · Former Gyeongju Station, Civic Stadium, Bonghwangdae and Yangnam columnar joints

We did not overwrite the two Gyeongju stations with the same name. The current KTX station remains in Geoncheon-eup; the former railway station in Seongdong-dong was added separately as [Gyeongju Culture Hall 1918](../transport/OLD-GYEONGJU-STATION-EXTERIOR.ko.md), the current use published by its operator. Only red brick, roof tiles, the old plaque and the public lawn square are represented. We excluded only the wall and roof within the section exactly overlapping a generic building in the existing city GLB.

At the [Gyeongju Civic Stadium in Hwangseong Park](../places/civic/GYEONGJU-CIVIC-STADIUM-EXTERIOR.ko.md) we aligned the oval outer wall, west stand, green canopy and light towers to public aerial imagery and the actual mapped outline. We did not pretend to verify the track, seats or passageways on site. For [Bonghwangdae](../places/downtown/BONGHWANGDAE-EXTERIOR.ko.md) we selected Nodong-ri east of Bonghwang-ro, not Noseo-ri. More than 140 m from the 16 Daereungwon mounds, the model includes a shallow depression at the summit and individual leaves and twigs on four representative old trees.

At [Yangnam’s columnar joints](../places/coast/YANGNAM-COLUMNAR-FAN.ko.md), polygonal columns with distinct sections radiate near the shoreline. Of the 331 columns, 142 form the central fan; this is not a reconstruction of the full 1.7 km. Where the local DSM covered the exposed rock, we cut only the ground and fitted the new outer boundary within the same file. Existing sea and roads were retained.

When loading the world in batches, each arriving facility used to trigger a traversal of all surrounding terrain. We now store only the asset states that the composition rules read and recalculate the relevant terrain. The [model CPU experiment and regression tests](../engineering/WORLD-COMPOSITION-PERF.ko.md) reduced recurring node visits from 87,300 to 5,220. These numbers do not describe device FPS or network effects.

## November 27★, 2026 overnight · Five connected views of the Bomun lakeshore

Mulneoul Bridge connects the mapped endpoints, with a curved timber deck and white moon-shaped arch made as separate physical meshes from public photos. Blue rails and diagonal cables are not painted planes. Existing lake water and roads stay unchanged, and only the concrete underside visible in photos meets the ground. [Bridge research](../places/bomun/BOMUN-MULNEOUL.ko.md).

[Gyeongju Donggungwon](../places/bomun/BOMUN-DONGGUNGWON-EXTERIOR.ko.md) distinguishes the botanical garden’s main and second halls using public photos and footprints. It is not the Silla historic site Donggung Palace and Wolji Pond. The [Bomun Lake floating stage](../places/bomun/BOMUN-STAGE-EXTERIOR.ko.md) is centered on the actual platform and circular paved plaza in aerial imagery, not the map pin. It sits at the existing lake height; two viewpoints check the public stage and plaza.

[Bomunjeong](../places/bomun/BOMUN-PAVILION-EXTERIOR.ko.md) retains editable spring and autumn scenes featuring the octagonal pavilion, main pond, and real leaf faces. The web shows spring, not current bloom. Only when the landmark opens are overlapping regional trees removed so none float in the pond. [Gyeongju Tower](../places/bomun/GYEONGJU-TOWER.ko.md) is a real mesh with the nine-eaved void open front-to-back, not a flat sign. The 82 m model interprets the public exterior, not interiors or operations.

With more facilities, the old fixed 16 cutout windows could miss ground behind them. [Dynamic slots and water and forest cache fixes](../engineering/WORLD-COMPOSITION-PERF.ko.md) use fewer slots for simpler scenes and expand only to the valid extent when needed.

## November 27★, 02:00 · From the Eastern Historic Site to Expo Park

The Hwangnyongsa temple site and the present Hwangnyongsa History and Culture Center remain separate subjects. We kept the modern exhibition hall's L-shaped outline verified in public maps, and added only the six distinct tiled roofs, low wooden entrance eaves, stone and teal glass cladding, and immediately adjacent pavement visible in photos. The plaque lettering is a Blender mesh rather than a browser font or photographic backdrop. We did not erect a substitute ancient wooden pagoda or add a fictional exhibition interior to the current building. [Mapped outline and two Cycles viewpoints](../places/heritage/HWANGNYONG-HISTORY-CENTER.ko.md).

At the Solgeo Art Museum by Apyeongji, a key detail from the path is the changing levels of its low roof. Since OSM did not record the entire building outline, we traced nine roof sections separately from aerial imagery, not nine buildings. Height differences and wall joints are photo-based approximations. We used only the mapped pond outline and observed sections of public paths. Actual artworks and interiors are excluded. [Views from Apyeongji and the west](../places/bomun/SOLGEO-MUSEUM-EXTERIOR.ko.md).

With boundaries enabled while city assets loaded in sequence, the app used to recalculate boundary heights even when the new asset contained only buildings or sculpture. It now schedules boundary recalculation and free-flight camera synchronization only when new nonvertical triangles enter the flight-ground index. Turning boundaries back on still refreshes them immediately. Tests covered terrain named only on a parent in a multi-material GLB and verified that vertical walls and already registered meshes do not count as new ground. Administrative coordinates, unit count, ground elevation and minimum flight height are unchanged. We did not measure a multifold gain in FPS or overall page time.

The [Eastern Historic Site flower field](../places/downtown/EAST-HISTORIC-GARDEN.ko.md) is a reference spring scene based on photos, not a report of flowers on a given day. Selecting the view east of Cheomseongdae or toward the Wolseong moat shows petals and folded leaves on the same original ground and paths. Near and far forms share each plant's transform, so positions do not change as the camera approaches. Where the near model is unnecessary, each flower uses a 6–14-triangle silhouette; the regional view retains only the color-matched planting surface. Existing Cheomseongdae, Gyerim, Daereungwon and the moat itself were not changed.

The [Gyeongju Seokbinggo ice storehouse at Wolseong](../places/heritage/WOLSEONG-SEOKBINGGO.ko.md) aligns the front door seen in public photos rather than assuming it coincides with the map pin. Only the closed lattice door, masonry, descending stonework and asymmetrical grass mound were modeled. Render and GLB checks confirmed the frontage has no pass-through opening. The mound was placed without clipping the original ground. Its grass surface enters the flight-ground index, but the vertical stone walls do not. Indoor terrain and visitor paths were not created.

## November 27★, around 02:30 · two Songdaemal lighthouses, pines, Gyochon and Oreung

The two lights on Songdaemal headland have different exteriors. We built the white cylindrical old light and new three-story pagoda-like light separately, with a small band of exposed layered rock below. Wait for both detail terrain and lighthouse layers before hiding the old lighthouse and rock stand-ins; otherwise the new lights could briefly float. [Coast and lighthouses](../places/coast/SONGDAEMAL-LIGHTHOUSE-EXTERIOR.ko.md).

Instead of planting a line along all of Oryu Goara, we modeled only two narrow aerial canopy outlines behind the beach and the gap. Each of 43 roots fits an actual distributed coast triangle. Curved black-pine branches carry differently colored needle geometry. Existing waves, beach, depth and foam are unchanged. [Pines and seams](../places/coast/ORYU-PINE-STRIPS.ko.md).

The Choe family residence at Gyochon shares old city asset materials with its neighbors. Rather than use a broad rectangular cut, we checked four OSM roof owners against triangles in the existing GLB and masked only 82 triangle indices across five material nodes. If source byte verification fails, the overlay stays hidden and the old city remains. [Exterior, indices, and QA](../places/downtown/GYOCHON-CHOI-EXTERIOR.ko.md).

Oreung has five burial mounds. We did not split the southeast mound with two peaks into two independent tombs. Mounds meet actual terrain without replacing it; their outer surfaces enter flight ground indexing. Existing trees are excluded only in the exact overlap and only after verifying the new asset. Near and far pines share matrices, so placement and height do not jump. [Oreung and grove](../places/heritage/OREUNG-EXTERIOR.ko.md).

The earlier Blender assembly stopped on Gyerim textures. It now decodes only required compressed GLB buffers and preserves packed images, materials and instances. Far flowers in the eastern heritage district are retained but hidden in editing so both tiers do not overlap. [Recreating the editable city](../engineering/BLENDER-TEXTURED-WORLD.ko.md).

### Round 8 Pages validation: production versus fixture files

Production `city-detail.glb` had a different hash than the validation mirror, blocking the fixed-file proof for 82 replacement faces. Instead of overwriting the hash or skipping checks, the build now decodes its current GLB and recalculates ownership using four recorded public roof/wall geometries and materials. Corner-sharing neighbors are excluded, and face count and remaining indices are revalidated. Tests cover same geometry with a different hash and an incorrect GLB from another area. The browser replaces old faces only when fetched bytes match that build’s evidence.

## November 27★, around 02:50 · Surviving foundation stones, existing woodland and two terminals

After making the Hwangnyongsa History and Culture Center, we fitted the surviving [Hwangnyongsa foundation stones](../places/heritage/HWANGNYONG-RUINS-EXTERIOR.ko.md) as a separate scene. Rather than turn the guide map into an imagined 3D reconstruction, we handled only two low outdoor areas confirmed in photos and aerial imagery. At Najeong we made a narrow model of the conspicuous low boundary between dry sand and short grass in public photos. We left the southern harbor revetment, which could not be verified as natural reef, along with sand heights and seawater, unchanged. [Najeong and ground verification](../places/coast/NAJEONG-SAND-FRINGE.ko.md).

In Hwangseong Park, we modeled the [pine grove and mapped path junctions](../places/civic/HWANGSEONG-PARK-WOODLAND.ko.md), away from the existing stadium and arts center. We consolidated the near/far canopy logic introduced at Oreung. Widths and group extents vary by site, but the two canopies neither overlap nor flicker out together when the camera moves slightly around the threshold. The lilyturf is a seasonal interpretation from photos, not a statement that it is blooming now.

The [Gyeongju express and intercity bus terminals](../transport/GYEONGJU-BUS-TERMINALS-EXTERIOR.ko.md) have different official addresses and footprints. Each has its own exterior camera and the existing express terminal link is retained. Gyochon and the terminals share a city material mesh, so we do not cut terminal faces from indices already shifted by Gyochon. Their exact owned faces are combined against the untouched original. The browser and editable Blender file follow the same rule.

## November 27★, 03:00 · Tongiljeon, HICO, Gampo Public Market and Seocheon

Tongiljeon depicts the buildings now standing on Namsan. Rather than cover the surrounding DSM wholesale, we fitted only one area of the main hall's stone platform and forecourt that appears level in official photos. If the new asset is absent, the old terrain remains; when present, only local ground and flight height change. [Tongiljeon exterior and four edges](../places/heritage/TONGILJEON-EXTERIOR.ko.md).

At Bomun HICO, we replaced the rectangular proxy with the asymmetrical glazing, metal fins and broad roof prominent in photos. Separate from [HICO](../places/bomun/GYEONGJU-HICO-EXTERIOR.ko.md), the public-photo blue arched signboard and canopy were made for [Gampo Public Market](../places/coast/GAMPO-PUBLIC-MARKET.ko.md). Actual Gampo ground was sampled so new paving would not cover roads. Neither model provides interior or operating information.

[Seocheon and the floodplain in front of Heungmu Park](../places/downtown/SEOCHEON-LEFT-BANK.ko.md) do not newly simulate the river. Water, sandbars and dry floodplain confirmed in aerial imagery and public maps were modeled within a narrow site context. The original DSM remains at the outer edges. We checked the visual transitions at both ends separately. Distant vegetation uses light silhouettes with the same roots. Falling back to original ground on new-model load failure does not affect existing urban roads, Woljeonggyo or Namcheon.

## November 27★, around 03:20 · interrupted water and coastal pine roots

The [earlier Seocheon riverbank](../places/downtown/SEOCHEON-LEFT-BANK.ko.md) looked abruptly cut off at the edge. We continued only the aerially verified [159 m southern reach](../places/downtown/SEOCHEON-SOUTH-CORRIDOR.ko.md) in the same file, at the same visual height and ripple settings. It cannot gap because separate assets arrived at different times. This makes no depth or flow claims; original roads and bridges remain separate.

For Hyangilmun, which uses old city materials, we reused the Gyochon and terminal approach. Only the restored public east gate verified in photos and maps is masked with [22 checked faces](../places/downtown/GYEONGJU-EUPSEONG-EXTERIOR.ko.md). We did not invent the whole Gyeongju fortress. The [city library main building](../places/civic/GYEONGJU-CITY-LIBRARY-EXTERIOR.ko.md) adds only a low exterior tied to actual terrain, retaining nearby woodland and boundaries.

The [Jeonchon pine grove](../places/coast/JEONCHON-PINE-GROVE.ko.md) problem was not missing trees but mismatch between overview height and the finer coast GLB. Two patches replace trees only when both new forest and coast load. On failure the old forest remains. Near and far views use the same ground and canopy; approximations are not surveys.

A separate [optimization](../engineering/WORLD-COMPOSITION-PERF.ko.md) avoids reinstalling forest/coast shaders on unchanged materials. Traversal occurs only on first installation or actual material replacement. Terrain clips, waves and canopy transitions remain.

## November 27★, around 03:30 · Surviving pagoda and mounds, a post office, and an open vista

In Nawon-ri we built only the [surviving five-story pagoda exterior](../places/heritage/NAWON-FIVE-STORY-PAGODA.ko.md). We distinguished source heights from modeled proportions rather than quietly reconciling differing figures. The narrow lawn in front follows existing terrain, excluding only trees that overlap stonework.

The [post office shell and name](../places/civic/GYEONGJU-POST-OFFICE-EXTERIOR.ko.md) came from matching Korea Post’s Hwango-dong address to photos and aerial outlines, not placing a different building on the map pin. We fitted only the base to the ground, with no actual operation or internal structure.

Bae-dong Samneung is a separate Namsan site from Oreung and Daereungwon. The [three mounds and pine woods](../places/heritage/SAMNEUNG-EXTERIOR.ko.md) keep the existing Copernicus surface; only the mounds above it add free-flight ground. Near and far use the same roots. We removed a decorative ground element that looked like a path, rather than inventing a route.

[Igyeondae](../places/coast/IGYEONDAE-PAVILION.ko.md) has separate exterior and vista views toward distant Daewangam between columns. Distance-scaled near clipping removed columns in front of the camera when the target was distant. Only that vista stores its own value, restoring normal rules on return. No duplicate Daewangam, coast or wave layer.

## November 27★, around 03:40 · Royal tomb and stele pavilion, lakefront, a standing nine-story tower and pavilion

The [Tomb of King Taejong Muyeol](../places/heritage/MUYEOL-ROYAL-TOMB-EXTERIOR.ko.md) mound and stele pavilion cannot be represented by one coordinate or large ornament. The surviving tortoise base and stele cap are separate editable meshes; no unverified body or inscription was added. Canopy exclusion covers only the narrow visible pavilion. New mound height contributes to flight ground; no broad cut to lawns or roads.

The [western Bomun Lake trail](../places/bomun/BOMUN-WEST-LAKESIDE.ko.md) adds a closed 203.227 m mesh for dry mapped ground. At 203 rays we checked existing ground contact and zero overlap with paths or water. Four aerially identified clusters contain 22 representative trees with two distance stages and the same roots. The regional ESA duplicates are excluded only after actual asset mount. Missing or rejected GLB leaves canopy unchanged.

[Jungdo Tower at Hwangnyongwon](../places/bomun/GYEONGJU-JUNGDO-TOWER-EXTERIOR.ko.md) is the existing nine-story exterior in Bomun, distinct from Expo Gyeongju Tower, the lost Hwangnyongsa pagoda, and the history center showing restoration research. The web transfer shrank from 13.00 MB to 3.03 MB while preserving roof lines, rails and finial. Blender floor meshes stay editable separately.

[Geumjangdae](../places/heritage/GEUMJANGDAE-PAVILION.ko.md) separates the 2012 restored pavilion’s five bays, 16 red posts, hip-and-gable tiles, rails and public plaque. We checked 132 ground contacts around the base and 15 open rays. The Hyeongsan River view uses existing terrain; no water or trail was invented there. As at Igyeondae, a special near clip resets to the original setting on return.

## November 27★, around 04:00 · Dry beach, two historic exteriors, and a city cultural hall

At Bonggil Beach we fitted a [small inland sand patch](../places/coast/BONGGIL-LANDWARD-SANDSCAPE.ko.md) from public map and aerial evidence rather than covering the area with new water. It has 155 small pebbles and 47 folded grass clumps. In 1,115 sample pairs against actual terrain/coast, it did not cross water meshes or shoreline bounds. Daewangam and the Igyeondae vista remain. This is not a resurfacing of the entire beach.

The Oreung name pin falls at a gate, not the main hall. Photos, official descriptions and the separate west footprint identify the [existing Sungdeokjeon main hall](../places/heritage/GYEONGJU-SUNGDEOKJEON-EXTERIOR.ko.md), with three front bays, two side bays and a gable exterior. No overlay on Oreung's mounds, vegetation or nearby triple gate.

The [Silla History and Science Museum front](../places/civic/SILLA-SCIENCE-MUSEUM.ko.md) uses geometry for the stone arch, masonry gaps and backing, without hiding its surroundings or inventing interiors or underground spaces. We distinguished [Sorabol Cultural Hall](../places/civic/SORABOL-CULTURAL-HALL-EXTERIOR.ko.md) from the Gyeongju Cultural Center relocated in 2022 via city addresses and public photos. Only 16 wall and six roof faces with verified ownership are removed. Changed deployment files require an exact checkout to verify; with insufficient evidence only this building falls back to its old appearance.

[Scene-only view](../guide/QUIET-VIEW.ko.md) folds guidance in the same 3D scene, retaining place, canvas, active flight and Draken controls. It is another display mode, not a separate site or still image.

## November 27★, around 04:10 · Civic office, coastal pines, Confucian school and academy

[Gyeongju Hyanggyo's Daeseongjeon](../places/heritage/HYANGGYO-DAESEONGJEON-EXTERIOR.ko.md) has its own three front bays, red columns and gable. Rather than bulk deletion from the city, the base stays and only six roof and ten wall faces were resolved from exact OSM building coordinates. Including four prior owners such as [Seorabeol Cultural Center](../places/civic/SORABOL-CULTURAL-HALL-EXTERIOR.ko.md), we rechecked 189 unique faces. Neighboring roofs with the same material are unchanged.

The narrow dry sand and coastal pines at [Gwanseong Pine Beach](../places/coast/GWANSEONG-PINE-EDGE.ko.md) are not new sea. Roughly 1,606 m² of sand was checked with 993 rays on original terrain. The 35 representative leafy pines were narrowed to avoid roads and facilities, with 16 same-root near/far groups. If the detailed GLB fails, original forest remains.

[Oksan Seowon](../places/heritage/GYEONGJU-OKSAN-SEOWON-EXTERIOR.ko.md) is distinct from Gwan-gajeong and Hwangnyongsa. Only Yeongnakmun and Mubyeonru, supported by official photos and public elevations and sections, are modeled. No new road, whole courtyard, ceremonies or interiors. The two views share a 541 KB GLB.

[Hwangnam-dong Administrative Welfare Center](../places/downtown/HWANGNAM-CIVIC.ko.md) follows the existing new building documented in municipal photos and its address. OSM lacked the new main footprint, so the frontage and roof dimensions are approximated from imagery and photos. It is not City Hall or another office. The public roof, forecourt and façade base fit the active downtown DSM without covering existing storefronts, traffic or foundations.

The previous Bonggil deployment regression failed in Pages because it used a developer's absolute path. [Recovery PR #42](https://github.com/hslcrb/gyeongju-digital-twin/pull/42) finds real current assets relative to the repository without disabling tests or Access, and the two ground checks passed in another checkout. The production pipeline succeeded at 04:13:15.

## November 27★, around 04:30 · Bukseong-ro offices, shingle, two heritage sites, and one Blender file

[Haseo Jinri Beach](../places/coast/HASEO-JINRI-SHINGLE.ko.md) matches part of the shore-parallel sand and shingle seen in city photos. 1,831 paired samples checked original ground and water over about 7,111 m² of land. The 514 pebbles and 166 grass tufts are low details, not a replacement water surface. Coast, stream, port and waves are unchanged.

The [Bukseong-ro Lifelong Learning and Family Center](../places/civic/LIFELONG-FAMILY-CENTER.ko.md) is not another site with the same name or Sorabol Hall. Main building eaves, brick and actual name are separate meshes. We checked 592 plinth and 340 paving locations against the old city. Only 22 faces of the sixth verified owner are replaced; regenerated cities do not reuse fixed indices.

The [west five-story pagoda at Janghang-ri](../places/coast/JANGHANG-WEST-PAGODA.ko.md) sits on the plinth visible in imagery, not the OSM pin for the old temple. We model the national-treasure west pagoda’s five stories, low first-story carvings and surviving ground only. The east pagoda, reconstructed temple, forest and path layouts were not invented.

For [Kim Yusin’s tomb and retaining stones](../places/heritage/KIM-YUSIN-TOMB-EXTERIOR.ko.md), imagery, official photos and differing public dimensions separated ground from visible boundaries. Only the visible ground window changed to prevent flight through the mound and original slope. A bright rectangular grass patch in the first web render was fixed by taking actual regional vertex colors into both source and GLB.

The [single Blender procedure for city and authored sources](../engineering/NIGHT-BLENDER-MASTER.ko.md) can now open the actual city as the first scene. Edit scenes are selectable within one file rather than layered over one another. Previous usage remains.

## November 27★, around 04:40 · Cheongun's twin pagodas, Seongdong Market, Bird Park and Jeonchon

The [Cheongun-dong east and west pagodas](../places/bomun/CHEONGUN-PAGODAS.ko.md) are not identical copies at one point. Korea Heritage photos and aerial imagery support separate bases, each story's steps and the remaining west-only finial piece. Gyeongju Tower and Draken bounds stay unchanged; the result is not survey data.

[Seongdong Market's west entrance](../places/downtown/SEONGDONG-MARKET-ENTRANCE.ko.md) models one named north-facing entry: blue arch, public Hangul sign and clock. No path into the market was added, and Jungang Market, Gyeongju Culture Center 1918 and shops were not changed. Column positions were measured against the original downtown mesh to avoid roads and buildings.

[Bird Park](../places/bomun/BIRD-PARK-EXTERIOR.ko.md), separate from Donggung Botanical Garden, has the rounded teal-glass shell and white feather shape visible in public photos. Only the visible front and roof were modeled, not the rear, interior or animals. We checked 185 ground contacts and 270 public front-paving points and load the two facilities independently in the same world.

[Bedrock outside Jeonchon Port](../places/coast/JEONCHON-OUTER-ROCK.ko.md) models three photographed outcrops distinct from the sea cave and pine grove. Nothing covers public port facilities, routes or water. Separate raycasts for the original terrain height and shallow substrate avoid coastline overlap; failure preserves the old ground and East Sea.

## November 27★, around 04:50 · Namsan rock, Hwangnam Bread, the Seokjang-dong campus and Bomun Lake's north shore

The [three-story stone pagoda and exposed bedrock in Yongjangsagok](../places/heritage/YONGJANG-PAGODA.ko.md) depict only the present roof stones and components consistent with public photos and official descriptions. Aerial imagery confirms the exposed rock but cannot measure the exact pagoda body position, so we retained the mapped point rather than inventing one. Only a small irregular base was fitted to the original DSM. No trails or complete temple grounds were added.

The [Hwangnam Bread flagship](../places/downtown/HWANGNAM-BREAD-MAIN-EXTERIOR.ko.md) is at 783 Taejong-ro, so we modeled only its two actual front buildings rather than assuming that its name determines its current address. It is not the existing Hwangnam Jjonddeugi, Ten-Won Bread or another branch. The actual signs became letter meshes and the third rear building remains. We re-identify ownership of only the two front buildings' 16 wall and four roof faces in the current city asset.

For [Dongguk University WISE Campus's Centennial Memorial Hall](../places/civic/WISE-CENTENNIAL.ko.md), instead of a fake tall wall hiding the mismatch between the level plinth in official photos and coarse map terrain, we blended only the supported inner ground by up to 3.3m. The building and ground are in one GLB, replacing a small regional terrain window only when both are loaded. Height, color and normals were checked at 46 boundary points, and mapped roadway and existing crowns were preserved.

The [north shore canopy and grass of Bomun Lake](../places/bomun/BOMUN-NORTH-VERGE.ko.md) are at a different site from the previously modeled west-side trail. Thirteen representative trees keep the same roots and positions, and their distant forms remain visible rather than disappearing entirely at a threshold. Only three short-grass outlines confirmed in photos are included; lake, roads and bridges were not redrawn.

## November 27★, around 05:10 · Hyangdan gate, Hwangnam Sand, the sports center and Bomun Lake

The [existing outer gate of Hyangdan in Yangdong](../places/heritage/HYANGDAN-GATE.ko.md) is neither Gwangajeong nor the inner gate of the main house. Following features corroborated by public gate photos, records and aerial imagery, we modeled only the single tall, closed bay, its rafters and tiles, and the stone plinth. We did not create living spaces, roads or walls, or clip the existing Gwangajeong site.

[Hwangnam Sand](../places/downtown/HWANGNAM-SAND-STOREFRONT.ko.md) is a shallow shell at the verified public frontage of 1074-2 Poseok-ro, matching the brickwork, orange sign and dark window frames. It includes dimensional lettering from the actual sign and preserves the original building walls and roof. This is a different address from Hwangnam Bread, Hwangnam Jjonddeugi and Ten-Won Bread.

The [Gyeongju National Sports Center](../places/civic/SPORTS-CENTER-EXTERIOR.ko.md) is the current building shell on Yurim-ro 5beon-gil, not the Civic Stadium or Hwangseong Park itself. Corrugated metal cladding and signage are actual meshes. Only the three existing representative trees that penetrate the low roof are hidden, and only when the building loads successfully. Original ground, roadway and park surfaces remain.

At [Bomun Lake's north shore](../places/bomun/BOMUN-NORTH-SHORE.ko.md), we fixed a limited stretch where the regional DSM hid the existing lake surface, rather than creating new water. We lowered only the area where photos, maps and the original water mesh agreed to slightly below the existing water level. Comparing 33,640 samples revealed 17,325 previously obscured water samples. All connect to already open water; the existing surface elevation, material, waves, trail and bridge remain. This does not reconstruct the full shoreline elevations, actual storage volume or depths.

We also [split the renderer into separately cacheable files](../engineering/VIEWER-CHUNK-CACHE.ko.md). With identical place code and only the description changed, startup JavaScript was 273,728B versus 272,967B, a small cold-visit difference. Because the Three core chunk's name and 135,322B gzipped contents stayed unchanged across the description deployment, a browser with that file cached would only need 137,645B of changed startup JavaScript, about 49.7% less. This does not halve real-world browser FPS or LCP.

## November 27★, 2026 · Round 20: Oedong and Chunghyo, Poseok-ro, and Gampo rocks

[King Wonseong’s Tomb in Oedong](../places/heritage/WONSEONG-TOMB.ko.md) is centered on the mound in official aerial imagery rather than the named map point. Code generated only the 23 m diameter, 6 m mound, shallow retaining-stone reliefs, 25 posts and two rails, and nearby rectangular sculpture, saved as Blender meshes. No access facilities outside that scope. Nine original virtual understory crowns overlapping the bare mound are hidden only while this mesh is present. Original forest data and outside trees are unchanged.

[Songhwa Library in Chunghyo](../places/civic/SONGHWA-LIBRARY.ko.md) shows the exterior after its 2025 reopening, separate from the Bukseong-ro main library. The two shells’ central base, curved glass, and low narrow brick paving follow the existing DSM. No imagined interiors or routes. On narrow phones the same camera position uses a wider horizontal view to crop the front and wing less.

[Ryomi at 1058-1 Poseok-ro](../places/downtown/RYOMI-HANOK-FRONT.ko.md) reproduces the public-photo hanok front and preserves the original rear roof and neighbors. The 816 overlapping tiles, wood lattice, and base are editable meshes. We did not create unseen interiors, a gate on another road, or unverified signs.

[Exposed rock north of Cheoksa](../places/coast/CHEOKSA-NORTH-ROCK.ko.md) appears only when actual Gampo terrain loads. Three exposed land rocks are closed meshes joined to existing ground. Checks covered 562 ground contacts, 339 thin-base points, and original colors and normals at 70 boundary points. East Sea water and foam, roads, Jeonchon, and Songdaemal are unchanged.

After Round 19’s build comparison we retested actual two-frame render differences and reduced-motion switching at King Munmu’s Tomb in 390px and 1280px. The early parallel run intermittently flagged pauses while waiting for GPU frames. Independent production-configuration retests at both widths showed movement and stopped when the setting was re-enabled. Fitting viewports does not reproduce measured wave heights.

## November 27★, 2026 · Iteration 21: keeping the original school and sea while connecting the west to the market

The [Sannae-myeon Administrative Welfare Center](../places/civic/SANNAE-OFFICE.ko.md) model is the public stone frontage and glass canopy of the current two-story administrative building at 1822 Munbok-ro. The old office's OSM building differs from the present official photos and aerial position, so we did not reuse its location. The three-story welfare building, interiors and new routes are excluded.

[Oedong Public Market](../places/civic/OEDONG-MARKET.ko.md) has a different market pavilion from Gampo. The membrane roof's curves and recessed ends, open trusses and columns and circular roof caps all became visible exterior meshes based on public completion photos. The original Ipsilsijang-gil road and surrounding trees remain. No shops or footpaths were added.

[Café Misil](../places/downtown/MISIL-CAFE-FRONTAGE.ko.md) is one hanok wall at 19 Sajeong-ro 57beon-gil, with a timber sign, gold doorframe and 378 overlapping tiles confirmed in photos. The back, rest of the L-shaped building, nearby stores and actual roads remain in place.

[Gampo Port Yongoreum Plaza](../places/coast/GAMPO-YONGOREUM-PLAZA.ko.md) is the five-color wave paving and about 60.87m of public railing on land visible in photos after the 2025 redevelopment. We inspected 3,257 terrain pairs and left the original channel, sea, waves, Time Tunnel and café alone. The northern Najeong Port revetment was investigated first, but actual regional DEM placed it 7–14m above water; we did not forcibly lift the structure so it would appear to float.

[Flight ground](../guide/FREE-FLIGHT.ko.md) recognizes the actual grass top of King Wonseong's mound and the exposed rocks at Cheoksa and Jeonchon as ground. If detailed Cheoksa terrain is missing, no invisible obstruction appears. Blender world assembly likewise retains related exteriors as editable but hidden collections in partial installations without downtown or Gampo base files, and hides previous school and academy substitutes only when their current exteriors are imported.

## November 27★, 2026 · Iteration 22: Angang, Yangnam, the alley behind Daereungwon and Danseoksan's southern spur

The [North Gyeongju Administrative Welfare Center](../places/civic/ANGANG-OFFICE.ko.md) is the public main building whose shape was cross-checked at 47 Bihwawon-ro. Rather than flattening the facade into one line, we recessed its center by 1.13m. Beige stone, vertical blue glazing and dark eaves are separate. We did not invent entrances, adjacent auxiliary buildings or interiors.

The [Yangnam-myeon Residents' Hall](../places/coast/YANGNAM-RESIDENTS-HALL.ko.md) is at 347-29 Yangnam-ro in Haseo-ri, not the Administrative Welfare Center on Darae-gil. The model includes the visible gray masonry, wood-colored fins, Chinese-character sign and short steps. The plinth and rear ground follow the original DSM without new retaining walls or routes.

[Munhwa Stationery](../places/downtown/MUNHWA-STATIONERY-FRONTAGE.ko.md) recreates two signs appearing together in photos, its beam and white wall, timber door and shallow veranda in the alley at 62-4 Poseok-ro 1092beon-gil. Rather than hide the buildings across the alley for a clear view, we used a short focal distance and small near clip that work inside the actual narrow alley.

[Hwarang Hill](../places/civic/DANSEOK-HILL-WOOD.ko.md) is grassland on a southern spur separate from Danseoksan's summit. We distinguished mature trees, young trees and shrubs at 22 canopy positions verified from photos and aerial imagery. Needles and bark are legible in the close meshes, and low-detail models stay at **the same root positions** at a distance. If detailed forest meshes fail to load, the existing forest and ground remain visible. The summit point, existing paths and broad ridge are unchanged.

[Far-off East Sea swell calculations](../places/coast/GAMPO-BREAKERS.ko.md) are skipped only when all visible water is more than 5.8km away. The distant view and the close view of King Munmu's tomb produced still PNGs byte-identical to those of the previous build. Turning reduced motion off animates actual foam in the same canvas; turning it back on stops it. This verifies the app's depiction, not measured weather. Adding quiet=1 to the address starts [the same city in scene-only mode](../guide/QUIET-VIEW.ko.md).

We [checked the official evidence again](../transport/TOLL-REFERENCE-CHECK.ko.md) for the current fronts and canopies of the west, east and south Gyeongju toll plazas. Without photos establishing the entire canopy, we left the existing map-derived meshes untouched and did not call them exact replicas.

## November 27★, 2026 · Batch 23: Gampo's everyday places and early summer along Bukcheon

[Gampo Township Administrative Welfare Center](../places/coast/GAMPO-OFFICE.ko.md) models blue arched windows, stone cladding, a rounded corner and dark canopy at 14-8 Gampo-ro 8-gil. Rather than overlaying a complete building, it replaces eight walls and two roof faces belonging to the main building in the same Gampo GLB. If bytes or ownership differ, old positioning and geometry remain. Roads, breakwaters, water and other buildings are untouched.

[Najeong Auto Campground's public information hut](../places/coast/NAJEONG-CAMP-INFO.ko.md) is not the coastal management center or another amenity block. Photo-based red and gray panels appear only on successful grounding to Najeong's detailed shore terrain. Operations, access, paths, beach and waves are unchanged. Gampo Library was held instead of inventing a retaining wall for the large terrain/photo height mismatch.

[Barada](../places/coast/GAMPO-BARADA-FRONTAGE.ko.md) uses the white end wall, blue windows and blue gable confirmed after 2024 on the port side of 158-2 Gampo-ro. Only the frontage clear of actual roads and existing buildings is shown. Because the narrow Gampoan-gil 1925 frontage had substantial DSM differences, this evidenced frontage was used instead.

[Bukcheon's Alcheonbuk-ro bank](../places/downtown/BUKCHEON-FLOWER-VERGE.ko.md) is opposite Alcheon Soccer Field No. 2, with both place and season confirmed by municipal June 2025 photographs. The existing dry ground now has 4,885 large-flowered tickseed and grass clumps sharing root identity across LODs. No river, riverbed or footpath was redrawn; this does not establish current bloom or water level.

## November 27★, 2026 · Round 24: fix only the incorrect details in existing models

At [Geunhwa Girls’ Middle School](../places/civic/GEUNHWA-MIDDLE-EXTERIOR.ko.md), the only addition is one white V in the right bay clearly visible in the official photo. World vertices, index counts and names of all 69 existing meshes are identical. We did not invent the obscured lower floor, interiors or paths. If an assembly already contains the school, add only the [standalone editable V](../../models/geunhwa-public-chevron.blend).

At [Bulguksa](../places/heritage/BULGUKSA-TERRAIN-SEAM.ko.md), only color and lighting normals of 5,888 seam-related terrain vertices within 9 m inside the precinct were adjusted. Across four boundaries the maximum normal error fell from about 8.04° to 0.018°, and linear RGB from 0.00543 to 0.00017. A matched Cycles comparison was retained. Heights, temple, roads, woods and unrelated shaded areas were not recolored wholesale. An extra web shadow-receive experiment produced pixel-identical output and was not kept.

At [Hwangnam Jjondeugi, 1078 Poseok-ro](../places/downtown/HWANGNAM-JJONDEUGI-SIGN.ko.md), only five white characters and a shallow metal base supported by tourism-board and same-address 2026 photos were added. Three precisely identified old sign elements are hidden; eaves, round sign and building remain. If the GLB or original building cannot be verified, the old state remains.

On [Gangbyeon-ro south of the intercity terminal](../transport/TERMINAL-GANGBYEON-CROSSING.ko.md), 16 actual mesh markings were placed only where 2024 aerial white stripes and original asphalt agreed on both sides. It is not a new road or a street guide. They appear at that height only on an SHA-confirmed loaded original surface; a mismatch hides only the new paint.

Najeong’s information booth overlapped existing pavement at 43 projected samples in the full road check, unlike the narrow development setup. Original road and coast were preserved; the candidate is editing-only with default loading disabled. Rather than skip full testing, we made deployment logs readable and found the cause. [Recovery #53](https://github.com/hslcrb/gyeongju-digital-twin/pull/53) passed 358 tests and Pages deployment was verified at 06:30:24 KST.

## November 27★, 2026, early morning · School photos by date, Bomun's roof daylighting and individual leaves on Johangsan

We did not cover the Bulguk Kindergarten façade visible from the old road with the curved windows from the representative photo. Only the southwest window shell was added, editable separately from the original front. Publication dates, aerial capture dates and unverified photo capture times are distinguished. The previous Hwangseong Elementary model was retained because no recent close frontal photo was available. For Ten-Won Bread in Hwangridan-gil, we found a public sign at the same street number, but the mapped point and existing footprint were about 13m apart, so the exact façade ownership remained unconfirmed. In both cases, we recorded the evidence rather than add a new speculative mesh to the production world.

We first established that the shell at 414 Cheonbuk-ro was a different building from the Administrative Welfare Center. Even if the source model is present, the viewer does not display it until all roads have been checked. The build registers it only when all seven road files can be read and the shell does not intersect a road. The browser shows it only when all hash-matched roads have loaded. At Bomun's Wooyang Museum of Contemporary Art, a bright stone frontage alone would lose the building's character, so we modeled the black rounded stone band and stepped roof heights as separate meshes.

On Johangsan, rather than replacing the entire mountain with mature trees, we enhanced only 849.64m² corroborated by aerial imagery and city photos. Existing paths and woodland remain. Overlapping old roots are excluded only within the small footprint after the new asset loads. The same 49 groups keep their roots and silhouettes at a distance. [Iteration 25 renders, editing and verification](milestones/NIGHT-PROGRESS-20261127.ko.md#스물다섯-번째-작업-묶음--불국유치원-천북-우양-조항산).

## November 27★, 2026, before dawn · Stars appear or disappear in the same night depending on the forecast

Using nighttime presets after dark is separate from the issue of fog, rain and snow still looking like clear nights. Instead of adding more preset families or UI, we applied optical effects for visibility and precipitation to existing nighttime sky and color presets. We verified at two actual screen widths that fog hid stars at the same 4% cloud cover. The clear image had no changed pixels. Passing did not require dimming the clear sky or drawing stars in different positions. [Comparison renders and standalone Blender optics file](../engineering/GYEONGJU-SKY-ATLAS.ko.md#같은-밤의-안개비눈을-구분하기).

The Cheonbuk exterior was held back locally because road files were missing, but the exact production asset check examined 72,404 triangles with zero overlaps. The exterior therefore appears only when all seven exact source assets reach the browser. [Round 25 production verification](milestones/NIGHT-PROGRESS-20261127.ko.md#25회차-실제-운영-빌드-대조).

## Before dawn on November 27★, 2026 · Fixing duplicate Blender foliage on the same roots

The browser alternates near/far groups, but assembling the editable city from GLBs showed distant foliage alongside detailed leaves. Five original GLBs sufficed to reproduce it. We now find groups with multiple child meshes, hide the far nodes, and retain near ones. Reopening the five-input version confirmed 49/49 groups; rebuilding from 39 inputs confirmed 19,959 city meshes and the same roles. The selected city lacks the full production roads, so Cheonbuk’s editing collection stays hidden. Direct downloads of the school, academy, and Gampo are in the [five-scene source](../../models/gyeongju-schools-gampo.blend).

## November 27★, 2026, before dawn · Less cache traffic does not mean a faster scene

Only chunking changed in the same app. Two places at 390px and 1280px were compared three times each. After a copy-only update, actual startup JS transfer fell 46.3%; all 12 renderer loads reused the cache. In contrast, the 1280px Bonggil-ri revisit took longer to settle the layer in this experiment. The initial mixed test timed out waiting for document navigation and was excluded. [48 raw observations, TTFB, LCP, load, comparison graph and unverified scope](../engineering/VIEWER-CHUNK-CACHE.ko.md#실제-chromium-전송과-표시-시간-비교).

## November 27★, 2026, before dawn · Updated geographic inputs in one verified Blender world

The first 107-scene file contained new authored scenes but its active city still used 36 older inputs. Without changing the edit originals, we unpacked a new 39-input test set. The first city now includes the new school windows, Wooyang Museum and Johangsan, and a command assembles that city and all authored Batches 1–25 from scratch. An actual run reopened **107 scenes / 46,749 mesh objects / 14 packed images**, with 19,959 meshes in the first city. Rerunning to the same output preserved the file and stopped. [Reproduction and validation scope](../engineering/NIGHT-BLENDER-MASTER.ko.md#저장소에서-한-명령으로-선택-도시와-저작-장면을-새-파일로-만들기).

### November 27★, 2026, morning · Najeong, 1083 Poseok-ro, Gampo Public Market and rendering follow-up

- [Najeong Auto Campground](../places/coast/NAJEONG-CAMPGROUNDS.ko.md) uses a public site plan and imagery for actual Blender meshes of camping plots, approach paving and a whale illustration. We checked 4,391 ground contacts and zero beach overlap; the web layer needs complete production roads and usable Gampo terrain. The information hut requires separate road overlap validation.
- [Ten-Won Bread at 1083 Poseok-ro](../places/downtown/GYEONGJU-SIPWONPPANG-FRONTAGE.ko.md) recreates one shop and its wooden sign just south of the alley. Only the old substitute about 15 m south is hidden after both the exterior and city load. Other shops and roads remain. Position and dimensions are observation-based approximations.
- [Gampo Public Market](../places/coast/GAMPO-MARKET-MESH-PRECISION.ko.md) regained centimeter precision lost during compression 26 km east of the origin; the folded roof no longer obscures lettering in the photo-based view.
- [Gampo waves](../places/coast/GAMPO-WATER-GEOMETRY.ko.md) use GPU vertex displacement, not color-only ripples. Shore interlocks and reduced motion remain.
- [Static GPU instancing](../engineering/STATIC-WORLD-GPU-BATCHES.ko.md) begins with repeated meshes that share exact geometry, material and behavior. Measurements improved at Cheomseongdae and Hwangnam Sand; street fixtures lost draw calls but took more software time and are not enabled by default.
- [Combined Blender for three fixes](../../models/gyeongju-night-facilities-30.blend) packs Najeong including its edit-only hut, Ten-Won Bread and Gampo Public Market into three scenes and 98 meshes; it reopened without external libraries. The world rebuild reads this package.
- [Forest distance transitions](../engineering/FOREST-RENDER-CONTINUITY.ko.md) retain crown and root identity and avoid rebuilding CPU buffers merely when turning. Close views submit about 8% fewer triangles; at 850 m elevation the count increases because more crowns are retained.
- [Road and tree checks](../transport/ROAD-TERRAIN-REVIEW.ko.md) exclude only procedural roots inside at-grade carriageways, with the complete road graph and five real tiles present. Road grades and bridge/tunnel elevations are not globally changed.

### Follow-up validation · Najeong hut adjustment and road duplication

- The first production build verified no overlap between campground and **35,052** road triangles. The same data isolated three southeast pavement triangles overlapping only by the hut. Without changing canopy or hut shape, the approximate anchor moved 36 cm toward the campground and DSM was resampled. Exact checks against the three triangles went from five overlap pairs to zero, with about 9.4 cm minimum clearance and 1.05 m to camp paving. This is reflected in the [hut evidence and renders](../places/coast/NAJEONG-CAMP-INFO.ko.md) and [reopened combined Blender](../../models/gyeongju-night-facilities-30.blend). The hut is still hidden on the web without all roads.
- The first production at-grade tree mask used 13,971 road alignments and 128,861 segments. Fixed gzip and streaming decompression avoid sending the 6,097,772-byte original uncompressed. Corrupt compression does not activate the mask.
- [Road ownership recheck](../transport/ROAD-TERRAIN-OWNERSHIP.ko.md) tests whether the same actual road surface is drawn twice near Donggungwon. Only individual faces whose two binaries, primitive, detail tile and complete horizontal overlap match are excluded. Mismatches leave everything intact. No road relocation or blanket slope flattening.

## Morning of November 27★, 2026 · Citywide forest GPU instancing, distance transitions, and frustum checks

We counted separately the previous uses, which were limited to static Cheomseongdae parts, Hwangnam Sand lettering, forests baked into GLBs, and regional forest. We inspected 130 byte-matching GLBs of 139 in the baseline Git tree and found 875 instance nodes with 42,102 placement rows. Similar mesh names and moving objects did not count as instancing results.

The first Danseoksan experiment failed by submitting 95,567 triangles from a baseline of 89,477, including offscreen trees. Visibility now uses each original tree’s bounds rather than only a fixed group sphere. Batching requires at least two visible trees. Near/far masks and roots are preserved; offscreen shadow casters keep the regular path.

Ten actual GLBs were compared at two sizes and three distances. Far Tohamsan went from 49 to 35 draws; far Samneung at width 900 went from 43 to 34. Triangle submissions matched across all 60 pairs. Local Bomun Lake and Samneung views also opened at 390/1280 widths. This does not mean all devices gain FPS or every unique mesh is instanced. [Detailed log, experiments, renders, and raw measurements](../engineering/GPU-INSTANCING-PAIRED-FOREST.ko.md).

## November 27★, 2026 morning · Central Market, free-flight collisions and boundaries

- [Gyeongju Central Market](../places/downtown/CENTRAL-MARKET-PUBLIC-ARCADE.ko.md): real Blender meshes for hanok stalls, platforms, wedge paving and night lights under the long northern canopy. Replaced the initially obstructed camera. The new same-location GLB is about 41% smaller. Unverified interiors and stall lists are not assumed.
- [Free flight](../engineering/FREE-FLIGHT-SOLID-COLLISION.ko.md): checks short, sharp ridges and visible outer walls or roofs along the whole motion segment, not broad blocking columns or hidden old meshes. Actual Chromium verified wall stop, retreat and roof clearance at 1083 Poseok-ro and ground clearance at Tohamsan.
- [Administrative boundaries](../data/ADMIN-BOUNDARY-RESILIENCE.ko.md): injecting HTML into lazy boundary JS reproduced the error at both sizes. Data and renderer are now in the entry bundle, but construction stays deferred. At 390 and 1280 px all 22 boundaries appeared with zero separate requests.

## November 27★, 2026 morning · Hwarang exhibition hall terrain, Bird Park and nighttime facilities

- [Hwarang Exhibition Hall](../transport/HWARANG-ROAD-GRADE.ko.md): reproduced a rectangular depression where nearby elevation changes from 22 to 34 m over a short distance. Verified SHA for terrain, central road and new asset, 80 seam points and 31 original pavement points. Joined forecourt and regional ground without changing roads. Real WebGL at 390 and 980 px and Blender before/after retained.
- [Bird Park](../places/bomun/BIRD-PARK-PUBLIC-FRONTAGE.ko.md): distinguished the entrance and exit in the formerly monolithic front, adding the pictured raised sign, white feathers, beds and missing sides and rear. The report excludes interiors, animals and unverified measured dimensions.
- [Building night lighting](../engineering/BUILDING-NIGHT-LIGHTING.ko.md): blue diffuse light reveals wall/roof silhouettes at night; daytime reuses old materials. Ten-won bread, Gyeongju National Museum and Bulguksa daytime renders show zero changed channel pixels. No duplication of emissive windows or signs and no invented indoor lighting.
- [Building and apartment sources](../data/GYEONGJU-BUILDINGS-COVERAGE.ko.md): obtained 7,814 OSM footprints and 246 city apartment rows. Separated 3,756 without a match in the three current bases, with original IDs and comparison evidence. They will not be loaded in bulk as newly depicted buildings until overlaps and official national SHP are checked.

## November 27★, 2026, morning · 244 facility images, coverage and missing assets

A studio renderer compares shapes separately from the browser's natural time. Actual GLBs were Meshopt-decoded and photographed in Two-view day and night with matching cameras. The 122 models or sections produced 244 frames, 43 boards and selected individual images. Four locations, including Woljeonggyo, lacked exact local bytes and are marked as unshot offline rather than represented by blank images. When a later devlog has a newer model, use the gallery's SHA to distinguish the editions. [All render categories and reproduction commands](../photo-gallery/FACILITY-DAY-NIGHT-GALLERY.ko.md).

## Morning of November 27★, 2026 · Daereungwon walls, Hwangseong Hyundai Phase 1, Premium Dance Academy, and Wonhwa-ro

- [Southwest Daereungwon stone wall](../places/downtown/DAEREUNGWON-STONEWALL.ko.md): modeled about 368 m of irregular masonry and curved tiles on the public west and south sides. Existing mounds, pond, and paths stay. Road, park, and building geometry from four original GLBs revalidates registration eligibility.
- [Hwangseong Hyundai Phase 1](../places/civic/HWANGSEONG-HYUNDAI1-HOUSING.ko.md): first housing model, with new roof and footing meshes for 15-story Buildings 101 and 102 based on the city apartment inventory, two OSM outlines, and aerial photos. Per-floor windows, unit numbers, and interiors were not invented. Heights are estimates rather than survey values.
- [Premium Dance Academy](../places/civic/PREMIUM-DANCE-BUILDING.ko.md): Blender meshes for the third-floor east facade, Hangul sign, and glass entrance visible in the 2024-10-31 street photo. The test camera was compared against actual web bounds and the old threshold below the roadway was corrected. The file does not verify business interior or condition in 2026.
- [Tagged Wonhwa-ro crosswalks](../transport/WONHWA-TAGGED-ROAD-FEATURES.ko.md): examined three directly mapped crossing lines instead of guessing lanes. Added 32 zebra-marking meshes and one fixed public-path bollard. Four candidates were excluded due to duplicate nodes, curvature, or lack of support. The assets display only with the verified full road and existing markings.

## November 27★, 2026, morning · Exact large GLBs, priority sites, 254 stills and rendering design

- The [City Hall campus](../places/civic/GYEONGJU-CITYHALL-CAMPUS.ko.md) retains the main building and 45 meshes to its west, adding the new building, extension and annex from official photos. The [two Bomun towers](../places/bomun/BOMUN-TWO-TOWER-EXTERIORS.ko.md) are opposite negative and positive forms of the same wooden pagoda motif. At the 82m Gyeongju Tower, we refined cut surfaces and upper glazing without blocking the nine through-cut tiers; the Jungdo Tower separates tile tones from railings. Reopened [six scenes in one Blender file](../engineering/PRIORITY-LANDMARKS-BLENDER.ko.md) with 295 meshes.
- For [Geunhwa Girls' Middle School](../places/civic/GEUNHWA-GRADE.ko.md), we adjusted only the area where the original pavement was buried near the approach end and confirmed zero burial, new obstruction or missing samples across 2,309 points of the original northeast tile. In [Bird Park's](../places/bomun/BIRD-PARK-PUBLIC-FRONTAGE.ko.md) first production review, two overlaps with existing pedestrian faces stopped deployment. We reproduced it with exact tiles, trimmed only the paving's left edge and found zero overlap against 554 neighboring faces. The check stayed enabled.
- The [Hwangridan-gil pocket park](../places/downtown/HWANGRIDAN-POCKET-STREETSCAPE.ko.md) has 258 granite slabs, tiled walls, trees, planting frames and original realistic materials. Existing shops and roadway were preserved. On Wonhwa-ro, only the three crossings tagged as zebra crossings in OSM were added. The [southwestern Daereungwon stonewall](../places/downtown/DAEREUNGWON-STONEWALL.ko.md) also preserves its burial mounds and paths.
- [AA comparison and design](../engineering/SPATIAL-AA.ko.md): default MSAA remains. An optional edge filter using only the current frame reduced reference error by 14.7%/6.5% at sample DPR 1/2. Different preceding frame sequences gave zero pixel difference for the same current scene. No claim about overall FPS or an implementation of TAA, FSR or DLSS.
- The [facility gallery, 127 views and 254 stills](../photo-gallery/FACILITY-DAY-NIGHT-GALLERY.ko.md) fills the four initial omissions and resurveys City Hall, the academy, both towers, an apartment and Bird Park with new renders. Studio light is separate from operating hours. The [complete audit of 139 GLBs for instancing](../engineering/measurements/gpu-instancing-all-139-baseline.json) was also updated.
- [Implementation requests and feedback](../../CONTRIBUTING.md) remain open without a closing date through two GitHub issue types. Maintenance is kept in small feature-specific PRs with tests, before/after renders and sources. Existing private access scope was unchanged.

## November 27★, 2026 · Daldongnae, Poseok-ro cafés, Gyeongju Station and tollgate, Nogok Bridge, and Bomun Lake

Rather than blur the display or move the camera away from the issue, we checked displaced meshes and their replacement rules first. The documents below give public sources, unverified faces, editable Blender sources, and matched before/after renders. We did not overwrite the regional authoring file or the existing 254-shot collection.

### Donggung and Wolji: replacing the endpoint that bunched up the tiles

The gray fan in the screenshot could not be fixed with distance filtering; several side tile courses converged at one coordinate. In the [roof comparison](../places/heritage/DONGGUNG-WOLJI.ko.md), we rebuilt the ends of three pavilions with parallel courses and checked 144 ray samples. The same WebGL shot went from 30 to 31 draw calls and from 71,037 to 71,647 triangles. Default MSAA and optional edge filtering remain. Very fine distant patterns and TAA/FSR/DLSS were out of scope.

### Exteriors fitted to public photos and terrain

- [Daldongnae of Memories](../places/downtown/DALDONGNAE-EXTERIOR.ko.md): the matching OSM pin and city directions differed by about 135 m. After matching the public entrance road, we built the red gable roof, banner, Jangsu Pharmacy and bottle display. We converted source heights to display units so the camera would not overshoot. Checked 62 terrain points and 390/1280 px views. The complete attraction and nonpublic interiors are out of scope.
- [Skunkworks](../places/downtown/SKUNKWORKS-HANOK-CAFE.ko.md): three alley-facing exteriors and a courtyard use 28 Blender meshes with seven textures in the source. Only 52 low-detail faces across three mapped footprints are replaced. We narrowed the comparisons between original faces and the new asset so neighboring shops and roads would not be hidden.
- [Cafe Neung and former Hwangnam Bathhouse](../places/downtown/CAFE-NEUNG-FRONTAGE.ko.md): the white café door and teal bathhouse plaque to the right are separate entries on one frontage. Only the public-photo frontage was added to the existing building. The first comparison camera sat behind the opposite building; we moved it into the alley without hiding either building. No interior.
- [Current Gyeongju Station and Gyeongju Tollgate](../transport/GYEONGJU-TRANSPORT-PUBLIC-FRONTAGE.ko.md): added the wave roof, trusses, and entrance pedestrian level of the KTX station in Geoncheon-eup, not the old city station. Checked the gap under the forecourt platform at 43 DSM samples. Model elevation differences are not measured retaining-wall heights. At Gyeongju TG only the white roof, teal bands, and booths changed; paving, lanes and the other three tollgates remain.

### Railway and water distinct from road surfaces

[Donghae Line Nogok Bridge](../transport/NOGOK-RAIL-BRIDGE.ko.md) has two tracks on abutments, piers and a steel-composite central span. We used published 178 m overall and 55 m central span, and compared bridge-to-road relationships at 2,952 points. Only with the exact regional GLB and all five road tiles are 38 old rail faces replaced. Minimum clearance of 5.55 m is modeled, not posted or surveyed, and was not copied to other bridges.

[Bomun Lake](../places/bomun/BOMUN-WATER.ko.md) uses 25,017 triangles inside the shore with different colors and waves near shore and out in the lake. Initial up/down displacement fought the existing DSM water elevation and caused depth mosaics. We left the DSM and depth testing enabled, fixed the shore, and applied small positive displacement only inward. Browser flight passed below the water once at the west shore without going below the bottom. Neither actual depth nor lake-wide diving was verified.

### Building-data comparisons and acceptance rules

[Architecture and algorithms](../engineering/WORLD-ARCHITECTURE-AND-REVIEW.ko.md) records coordinates, scene structure, loading, existing-face ownership, collision, AA, and build decision diagrams. [District data](../data/building-review-by-district.json) compares 7,814 public footprints with three base layers. We grouped 3,756 unmatched candidates by district and 500 m cells, highlighting 71 tagged residential in towns and townships. Standalone facility files may overlap candidates, so they are not all confirmed omissions. The official North Gyeongsang bulk download returned HTTP 503 and exhaustive comparisons with registers, continuous maps, and institutional originals remain unfinished.

The [Oedong-eup Seongu model](../places/civic/OEDONG-SEONGU-ENVELOPE.ko.md) is an 84-triangle shell from an actual 22-point outline and four-story and height tags. No facade evidence means no invented windows or doors. It loads only on visiting the place, within the area verified for zero road overlap, nearest road about 4.83 m away, 143 DSM samples and 912 footing points. The viewer and weather functions use strict TypeScript, with two browser test entry points and the comparison tool moved. No .js, .mjs, or .cjs files remain in src and functions build inputs. Bulk legacy migration of separate utilities (138) and tests (234) was unfinished.

Integrated local checks ran with mandatory physical and tagged road regressions enabled. TypeScript/Vite and 493 Node tests passed. Browser coordinates and exteriors were reviewed separately at the places listed in the linked guides.

## November 27★, 2026 · Split pavement and duplicate markings at East Gyeongju Tollgate

[East Gyeongju approach devlog](../transport/DONGGYEONGJU-TOLL-APPROACH.ko.md). We reproduced the view at the exact location and separated overlapping toll plaza, Route 65 ramp and southeast pavement. New pavement and width transitions are one closed Blender model; only old plaza and markings were removed. Actual files replace spaces in Korean names with underscores, and the mesh owning the multi-material ramp omitted the road name. Regression tests now check the exact parent and normalized name.

The boundary follows actual production DSM triangles and vertex colors rather than flattening the mountain. Initial formula-derived heights differed from original compressed terrain by about 10 cm at worst. Final compressed asset checks were within 0.067 m at four southeast road points and 0.0032 m at six terrain points. Existing forest shading, root heights and flight ground follow the same replacement state. A Blender close-up revealed floating columns and booth foundations; ground contact was fixed while retaining the canopy and seven parts' plan coordinates. The other three tollgates received an [original overlap diagnosis](../transport/measurements/toll-road-overlap-baseline.json), not automatic replacements without verified elevation and connections.

## November 27★, 2026 · Checks repeated after release, and observed failure cases

This section covers up through the production checks for [East Gyeongju Toll Plaza PR #85](https://github.com/hslcrb/gyeongju-digital-twin/pull/85). It records what was reproduced and the conditions under which issues return, so findings from one site are not generalized to all other districts.

### 1. When several road surfaces occupy one world

The white marks at East Gyeongju did not look jagged merely because of low resolution. Production assets contained the old toll forecourt, Route 65 ramps and paint, and the southeastern tile roads as three active surfaces. Some surfaces lay at nearly the same elevation and overlapped; elsewhere the vertical separation made the road edges look split. We loaded the three source GLBs in the same window, then separately read the triangles the old models actually drew. The reference window contained 198 samples where all three layers were detected together and 30 where the vertical separation of overlapping layers exceeded 1 m. These are measurements at 2 m intervals on the reference model, not screen pixels.

We limited the correction window to 325 × 330 m. The ramps and surface roads recorded on the same map were reconnected, and asphalt tops, sides and undersides were built in Blender. Instead of covering the pavement with a rectangle, we shaped the forecourt along the existing canopy and where the ramps merge from either side. We did not use signs to assert the lane counts or directions that could not be confirmed in photos. We did not surface the underground service connection, and preserved the existing booths’ plan positions and the roof form.

There was also a composition-order error. We expected exact Blender names; the web loader converted spaces to underscores, and the existing multi-material ramps were split into unnamed pieces under a parent node. Initially, old forecourt and ramp fragments remained above the new pavement. After targeting the actual loader-generated names and parents, we added a check that precisely identifies five existing pavement, marking and fence pieces. Unrelated expressway mainline and bridge structures were untouched. In the final close-up render, we also corrected existing booths and supports that appeared to float. The column bases and island foundations were fitted to the new surface without altering the canopy height or the booth plan.

### 2. Correct equations can still miss the already deployed mesh

The first terrain model used only the input DSM interpolation equation to check seam boundaries. Probing the original compressed GLB left a difference of about 10 cm. After directly sampling the production triangles and vertex colors and rebuilding the terrain seams, the maximum differences we found were about 0.0032 m at six terrain checks and 0.067 m at four road checks. Both are maximums within the verification samples, not real-world terrain accuracy or a guarantee for the whole segment. Rather than blending into the road interior, we retained the existing terrain outside it so that small elevation adjustments did not extend beyond the correction limits.

Pavement and terrain are replaced together only when all source files match. When we deliberately omitted one southeastern road file in the browser, the new layer did not take ownership and the old scene returned. When active, the same surface determines rendered terrain, surrounding tree root heights and the camera’s ground. An image that merely looks right while ignoring building and ground geometry is not a pass. The [actual before/after renders and editable Blender](../transport/DONGGYEONGJU-TOLL-APPROACH.ko.md) and the [four-plaza source audit](../transport/measurements/toll-road-overlap-baseline.json) are available. The other three sites also have overlapping candidates at similar heights, but we did not apply the East Gyeongju cut to all of them.

### 3. Which evidence became modeled geometry

The [world architecture document](../engineering/WORLD-ARCHITECTURE-AND-REVIEW.ko.md) links public footprints, earlier models, new meshes, render priority and verification on one page. We compared 7,814 mapped outlines against the three previous base layers and grouped 3,756 unmatched candidates by district and 500 m cell. The 38 records with differing values remain for shape review. One building in Oedong-eup uses only verifiable outlines, floor-count and height tags; no unverified front was drawn. The HTTP 503 for the official Gyeongsangbuk-do download was recorded as failed acquisition, not counted as a completed citywide register comparison.

Reference criteria vary depending on what is being modeled. At [Donggung Palace and Wolji Pond](../places/heritage/DONGGUNG-WOLJI.ko.md), we changed the convergence points on the sides of the three pavilions; at [Bomun Lake](../places/bomun/BOMUN-WATER.ko.md), the water surface physically moves with less depth interference from existing ground. We checked an underwater viewpoint at one shoreline point, but did not obtain full lake depths. For [Nogok Bridge](../transport/NOGOK-RAIL-BRIDGE.ko.md), we realized the two verified rails and spans in 3D without arbitrarily changing the elevation of the rest of the railway. The ground contact at the [Gyeongju Station and Gyeongju Toll Plaza exteriors](../transport/GYEONGJU-TRANSPORT-PUBLIC-FRONTAGE.ko.md) was rechecked against public photos and model terrain rather than on-site design drawings. We authored only publicly accessible parts of the two Hwangridan-gil cafés and the hillside village in Hadong.

### 4. Read production, performance and source claims separately

PR #85 was reviewed and merged to `main`. On the exact production commit, 498 checks passed with zero failures or skips. We separately verified the 1536 px and 390 px views, the missing southeastern file behavior, and reopening the editable Blender file. The previous static [gallery of 254 day/night stills](../photo-gallery/FACILITY-DAY-NIGHT-GALLERY.ko.md) is maintained separately as facility comparisons with fixed lighting and viewpoints. The number of gallery images does not measure the live scene’s overall real-time quality or speed.

The forest retains the existing GPU instancing structure by species, distance tier and material. Rendering call count, initial download size, CPU loading and camera-motion frame times are separate measurements. Adopting Rust or WebAssembly is a question for measurement. Rewriting the code that decodes already compressed GLBs or draws on the GPU does not by itself reduce transfer or graphics work. This section makes no claims for unverified performance gains or citywide integrity on its date. The sources are split between the [regional Blender](../../models/gyeongju-world.blend) and individual Blender files; check each facility’s documentation for the modeling scope.

### 5. Receive the same verification reports in two languages

The [Korean](../../CONTRIBUTING.md) and [English](../../CONTRIBUTING.en.md) guides lead to the same two issue forms. Suggestions for public places provide a name, location and scope; bug reports provide actual and expected behavior. When screen problems are hard to reproduce, users can include the `?place=` location and camera direction. Issues have no submission deadline, but submission and acceptance, and merging and production deployment, remain distinct. The repository’s private status and code contribution scope were not changed. The references were [GitHub issue form syntax](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms) and the existing repository folder structure.

## November 27★, 2026 · Forest GPU buffers, exact collision and place-first loading

This is not an optimization that simply omits terrain or buildings. We separated time spent on **request order**, **regional forest updates** and **camera collision**. Each number lists its method, representative area and omitted costs. This does not establish that lag is gone in all of Gyeongju or on every device.

### Keep the tree parts and stop rebuilding them repeatedly

Forest trees sharing species and distance state already use GPU instancing. Crossing movement thresholds previously recreated near/middle and undergrowth objects and buffers. The same mesh/material combinations now retain buffers and upload only active matrix/color ranges. In eight controlled repetitions, new batch allocations after warmup fell from 138 to zero; draw calls stayed at 20. Buildings and terrain checks are CPU work, so differing test timings are not a new FPS result. Leaves and trunks need different material behavior and were not forced into one draw.

To remedy buried trees, each root contact now samples the actual DSM. Small roots may meet an edge naturally, but unstable placements spanning steep ground are dropped. Conservative crowns are checked against displayed wall and roof triangles. We consult the active mask and actual loaded triangles rather than blocking a whole building box for one placement. Hidden proxies are not obstacles. An initial pass runs after the base world is inserted, then only nearby candidates are reconsidered when new assets appear. These timings and activation checks do not generalize directly to PCs or phones. The actual public compressed Wolji roof also has a separate regression. [Test scene and raw figures](../engineering/FOREST-GPU-CLEARANCE.ko.md).

### Free flight checks the traveled segment, not just its endpoint

The visible back wall at Geunhwa Girls' Middle School was dropped from collision by its file name. The same wall was included in a 25 m path and compared both ways. Only the missing actual surface was restored, not a bounding box around the whole school. Tests saw descent stop +3.20 m above Tohamsan, the Ten-Won Bread frontage block the camera while allowing flight above, and a stop at the school's rear. On slopes, climb and forward checks are separate, so the camera cannot pass under a ridge and only rise at the endpoint. Near bridges and ceilings, the camera is not forced inside to follow the ground. An ultrawide near-plane visual slice is also prevented even when the camera itself has already stopped. [Before/after flight renders and reproduction route](../engineering/FLIGHT-CLEARANCE.ko.md).

### Get the required roads first on arrival at East Gyeongju

The East Gyeongju replacement needs five matching physical road tiles plus its ramp, approach and regional model. In the old global queue, remote facilities pushed the last selected road request to No. 139. After prioritizing only the opening requests, the last essential file came at No. 12 and the preceding optional GLBs fell from 128 to one. Local A/B runs at 390 and 1280 used the same 11 required assets. Remote assets returned intentional 404s on the test server, so neither position nor bytes estimate real 5G transfer or world FPS. Production continues loading other areas, and selection-only assets stay outside the default queue. [Loading comparison and Rust experiment](../engineering/WORLD-STREAM-AND-RUST.ko.md).

Before adding Rust, we compared two settings of the existing WebAssembly Meshopt decoder. Median of 12 parse runs on five real GLBs was 52.95 ms by default and 61.20 ms with two workers. Despite shared-CPU variance and startup cost, there was no evidence for a rewrite or changing the worker default. Next, real devices should measure main-thread long tasks, GPU frame time and the first useful view separately. Existing Blender and GLB bytes, release authentication and contribution scope were not changed.

The combined local build passed TypeScript/Vite and 510 Node tests. Regional terrain, standard road and tree Blender/GLB sources were not modified. The individual technical documents distinguish mount-state checks from terrain and buildings not reproduced in this run.

## November 27★, 2026 · markings and structures on three expressways, City Hall forecourt and ground walking

Rather than update ordinary roads in bulk, we separately inspected **Expressways 1, 20 and 65**. City Hall used the supplied frontal photo and city public materials. Movement was checked against actual pavement geometry and regional heights. Broad source assets remain, with small independent adjustments so failure at one location cannot cascade into another.

### Thin markings did not disappear simply because of color or sampling

The regional surface already had solid asphalt top, shoulders, sides and base. But quantizing position across the whole region merged multiple corners of narrow markings in plan. The earlier GLB retained 32,627 valid triangles from the original markings compared; the separate new mesh retains 68,379 of 68,390. This checks projected triangle area directly, unlike FXAA or shadow checks that vary with image blur.

To avoid rebuilding the asphalt, we aligned marking coordinates with the original pre-download stage and fitted them to the pavement actually shipped. Paint is a thin closed mesh. Small local origins retain narrow edges without increasing compression size. The original road profile and exact East Gyeongju Toll Plaza asset are preserved. The detailed viewer activates only the new markings if source positions match; absent or changed hashes retain existing marks. The East Gyeongju correction window does not overwrite toll plaza marks again.

Guardrails were not arbitrarily copied to every crossing and ramp. We preserved bridge rails and built solid new barriers on verified shoulders and terrain that needed protection. We did not obtain exact public positions for every barrier. The documented 22 tunnels are not rendered like surface roads. Visually similar grades, bridge heights and formerly imprecise widths are not presented as surveyed.

The asphalt distinguishes close aggregate from broad mottling. At distances where grain would be smaller than screen pixels, detail is reduced to limit moiré. Looking like a fresh surface is distinct from correcting actual slopes or fill. Candidate joins whose locations could not be separately verified remain documented. [Cycles and Chromium comparisons for all three routes](../transport/EXPRESSWAY-FURNITURE.ko.md).

### Keeping the City Hall parking forecourt off the existing roadway

The supplied photo shows the upper-band slogan, black brush strokes and gold ornaments. City sources confirm the phrase “A city that embraces history, Gyeongju that holds the future.” Instead of using the photo as a texture or tracing the original lettering, we converted an open brush font to thin solid triangles. The words read from afar; the tilt and shadow are visible close up. The over-detailed first version exceeded 3 MB. Removing nearly invisible bevels and subdivisions brought the GLB to 1,588,352 bytes. World triangle fingerprints for all 87 original meshes of the main building, newer building, extension and annex matched.

Public aerial sources established the approximate forecourt and parking area. Rows, curbs, support pavement and access use existing elevations rather than a floating plane. In the first version, existing modeled road sat about 0.39 m above the DSM and could overlap the markings. We clipped markings against the exact 28 triangles and joined unmarked pavement below original road to close holes that showed green before it loaded. Compared 84 samples and two road tiles; zero sampled original road triangles overlapped new marks. Pavement counts as walking ground and bollards participate in collision. This is not a survey of stairs or parking spaces or current operations. [City Hall comparison and editable Blender](../places/civic/GYEONGJU-CITYHALL-PUBLIC-SURROUNDINGS.ko.md).

### Walking follows the ground without a separate allow-list map

Hose asked for default walking, not operation restricted to sample routes. Continuous dry ground is walkable by default. The barriers are rendered water, missing coverage and drops, slopes too steep to climb, protected mounds, and actual collision geometry. Start on visible ground near the camera’s aim, never through a roof into a hidden room. Pavement and bridges act as support only near foot height, so a ground walker does not snap onto a distant deck above. Small movement steps check the feet, torso and head, with an extra attempt to slide sideways along an edge.

In the actual 1083 Poseok-ro web scene, we checked a 1.62 m eye height, keyboard and touch walking and switching back to free flight. Flight ascent, descent, collision and ride cameras remain. The same default rules apply across the map, not proof of all interior spaces or empty areas lacking terrain. [Controls and exclusions](../guide/WALK-AND-FLIGHT.ko.md).

Grass does not obstruct movement. A Blender-authored nine-leaf, 126-triangle mesh uses one GPU instance batch and bends along the walking direction only on verified vegetated surfaces. Samples limit blade sweep to keep it off roads and water. The checked scene added one draw while active, showed nothing on the carriageway and was pixel-identical to baseline after about 0.93 seconds. This is not a reproduction of all regional lawn density or a hardware FPS measurement. [Editable grass and verification renders](../engineering/WALK-GRASS.ko.md).

### Why the Route 20 join was tested but held back from production

In northern Gyeongju, bridge and mainline ways in both directions share map nodes. The research terrain uncovered all 293 sample points where regional DSM obscured modeled pavement. The maximum seam height difference over 80 nearby points was about 0.000745 m in model space. Production also shows the northeast ordinary road tile, however. That tile independently obscures the detailed expressway at 567 of 682 samples. The sign of the height difference also changes, so pushing all triangles to one level or removing the overlapping rectangle would erase actual approaches.

We kept the research comparison but did not deploy the new terrain. Next, retain source IDs for those four ways in generated pavement, sides and paint so verification can address **exact faces**, not same-named asphalt groups. This is not a citywide rebuild or a field survey. [Route 20 coordinates, shadow checks and research Blender](../transport/ROUTE20-JOIN-REVIEW.ko.md).

TypeScript/Vite and **528 tests** passed in the integrated local run. Chromium showed expressway markings with the East Gyeongju Toll Plaza correction active, and walking could start from the new City Hall public-lot view at 390 px. Production is verified separately from local results.

## November 27★, 2026 · Reorganizing the docs, from the first walk to verification records

The README now leads directly to setup and controls. Detailed locations, guides and models moved to the [documentation index](../README.md), and the old README's scene descriptions and actual Blender renders moved to the [scene record](../photo-gallery/TOUR-AND-RENDERS.ko.md). We suggest a starting route for ReMINE and distinguish the fan project from official operators. The reorganization does not change access permissions.

Both Korean and English contribution guides now say that external pull requests are not accepted and that reports go through Issues. They include examples and optional evidence so a report can be as simple as “where + what you see now or want changed.” Mermaid diagrams cover Blender → GLB → GPU → verification on the landing page, duplicate checking → submission in the contribution guide, and coast/lake branching and edge enhancement in the technical docs. The download guide distinguishes the world source, new site-specific models, review candidates and what the browser actually displays.

## November 27★, 2026 · Songdaemal rock, freshwater roots, Daereungwon and a school field

Gampo's **Songdaemal** was distinguished from the sandy shores of Oryu, Jeonchon and Najeong. Two municipal photos informed layered rock and water channels across four intertidal patches. The East Sea's existing time and swell phase are reused, with only surfaces in rock crevices cut into the old sea polygon. Ripples, wet rock and foam move with the same wave. Lighthouse and coastline originals remain; missing or mismatched assets keep the former rock. [Official references, shared tool and five renders](../places/coast/SONGDAEMAL-INTERTIDAL.ko.md).

At Bomun Lake and Wolji, candidate trees rooted in water are excluded while island trees remain. All LODs need the same water decision at each root so trees do not vanish on approach or when water loads late. [Actual GLB vertical rays and Seocheon scope](../engineering/FOREST-FRESHWATER.ko.md).

Daereungwon gained Cheonmachong's stone exterior posts, threshold and Chinese-character sign. The Cycles render looked right, but an older approximate downtown mound blocked it in the viewer. The first front-only cut left a rectangular cross-section. Connected components of the hash-matched original let us remove only one duplicate mound while preserving the detailed Daereungwon mound. [Render, closed exterior and overlap check](../places/downtown/CHEONMACHONG-PORTAL.ko.md).

Geunhwa Girls' Middle School's field was confirmed by the city list and imagery. The entire candidate overlaps the school exterior by about 1,458 m², so only roughly 914 m² of the northern earthy surface was added. It follows the old terrain without imagining the whole field, levelness, lines or facilities. [Clearance to existing school and roads, and matched renders](../places/civic/GEUNHWA-EARTH-FIELD.ko.md).

## November 27★, 2026 · Mobile bottom navigation, landscape mode and pixel optimization

Previously a tall vertical list occupied much of the map's bottom on mobile, and landscape phones could be mistaken for desktop. Place buttons now sit in a single horizontally scrollable row at the bottom. Tools open separately, and notch insets, map area and movement pad are laid out without overlap. We used actual touch at 390×844 portrait and 844×390 landscape in Chromium to verify gestures, place selection, walking and climbing in flight. [Before-and-after designs and captures](../guide/MOBILE-PLACE-DOCK.ko.md).

On high-density mobile screens, the render buffer drops to 1.20× only while rotating the map. It returns to the default cap of 1.65× after 250ms of stillness. An actual browser comparison during rotation measured 554,266 → 293,436 pixels (47.1% fewer), with 4× MSAA samples and CSS dimensions unchanged. The software renderer did not show consistent frame-time differences, so we do not claim improved physical-device FPS. [Raw measurements and comparison renders](../engineering/MOBILE-MOTION-RESOLUTION.ko.md).

The optional edge pass now separately recognizes diagonal edges with strong color contrast even at similar luminance. In small fixed test scenes, color-edge error against an ultra-high-resolution reference dropped by 15.0–15.5%. The default still uses the previous MSAA, and the optional pass disables itself when the resolution budget is exceeded. [Test scenes, pixel metrics and motion verification](../engineering/SPATIAL-AA-CHROMA.ko.md).

## November 27★, 2026 · v0.2.0: wider type checks, unchanged results

Type checking expanded from the viewer to Vite, tools, browser and Node tests. Remaining JavaScript tests are discovered alongside TypeScript, not skipped. We moved **281 tool, test and QA scene sources** and extracted inline modules from seven HTML files. Node type stripping is not static type checking; runtime checks included production’s v22 family. [Migration scope](../engineering/TYPESCRIPT-MIGRATION.ko.md) lists 22 remaining offline tools and 108 tests/helpers.

The riskiest change was Vite input logic deciding road and terrain ownership. With only that logic converted, all 196 common outputs matched byte for byte. The 28 later terrain extractors and 37 real GLB inspectors/samplers had to produce the same outputs too. Meshopt was pinned instead of relying on an incidental local install. Packing and audits expose actual fields and error paths as types without changing outputs. No terrain or model with changed numerical results was merged.

Vegetation can continue frustum checks without recalculating distance when the camera is stationary. In 48 matched frames from four real GLBs, **pixels, triangles and draws matched**. Tile distance lookups in rotation fell from 1,020 to zero, and square roots during movement from 1,872 to 306. The place menu retains its buttons but combines click handlers, from 210 to two. These count work, not FPS, power or device temperature. [Vegetation LOD renders](../engineering/PAIRED-LOD-DISTANCES.ko.md) · [Menu tests](../engineering/PLACE-MENU-PERFORMANCE.ko.md).

## November 27★, 2026 · Scope of original data and the still-image gallery

A list of public source names alone did not distinguish what we actually acquired, what informed modeling and what was still on hold. The [data provenance guide](../data/DATA-PROVENANCE.ko.md) and [file-by-file inventory](../data/gyeongju-data-provenance-7184082.json) link 253 existing data files to the reference commit, file hashes and roles. We verified public metadata for the Ministry of Land, Infrastructure and Transport's integrated GIS but did not acquire the Gyeongsangbuk-do source data. The 246 rows in Gyeongju's apartment inventory and 7,814 OSM footprints are separate; we do not claim that individual building registers have been incorporated. The new gallery index is internal metadata for locating images, not another public dataset.

The [still-image gallery](../photo-gallery/STILL-PHOTO-GALLERY.ko.md) separates image records from the development log. It links 676 original still images from the reference commit by area and makes the existing 254 day/night facility images available through a separate studio index. Each page initially shows only one small cover; clicking opens the original. We compared image paths and hashes without recompressing or overwriting earlier renders. The new performance comparison images for this release are available with the [individual measurement document](../engineering/PAIRED-LOD-DISTANCES.ko.md).

## November 27★, 2026 · Public viewer and GitHub repository link

Added a **View the open-source repository** link to the desktop sidebar and mobile **Tools** panel. It does not put a badge over the scene or displace the 3D controls. The link opens the repository in a new tab, shows a visible keyboard focus state and preserves the original 3D tab. The [official white Invertocat SVG documented by GitHub Primer](https://primer.github.io/design/foundations/icons/octovisuals/) was saved unchanged. Assistive technology does not read the graphic in addition to the link text.

Removed only the three Cloudflare Access apps specific to Gyeongju: the production address, the default Pages address and the wildcard for Gyeongju Pages deployment addresses. Other project policies and Gyeongju DNS and deployment integration were not changed. The owner made the GitHub repository public directly.

## November 27★, 2026: a shorter README, with images and evidence kept separate

Trying to explain all the models on the first page left newcomers unsure where to begin. All three README editions now lead with one Woljeonggyo image, a route and an issue link, with supporting pages in the [documentation map](../README.md). The FAQ distinguishes the author and ChatGPT Dots' role, the project's unofficial status and the official building register data still unavailable.

The [stills archive](../photo-gallery/STILL-PHOTO-GALLERY.ko.md) preserves all 676 earlier images at the pinned baseline and adds **five actual WebGL viewer frames** from Bulguksa, Bomunjeong, Songdaemal, Woljeonggyo and Gyeongju Central Market. Early default views were too far away and too dark, so we moved the camera lower toward the shore and courtyard and captured them again. The controls are hidden and the files are 1600×1000. The [capture record](../../data/photo-essay-provenance.json) has the display date and time, camera, bundle and file hashes. They are not on-site photos, records of measured weather or generated images.

We standardized the intake wording to “Feedback is currently accepted through GitHub Issues only.” English and Japanese were edited for natural reading without changing place names, units, commands or sources. At this stage, the Japanese devlog translated the shorter English companion rather than the complete Korean history. The [language coverage](../community/LANGUAGE-COVERAGE.ko.md) lists completed and pending files; the [editorial guide](../community/EDITORIAL-GUIDE.ko.md) records wording choices.

The [branch cleanup](../community/BRANCH-POLICY.ko.md) verified that every tip appeared in the baseline main history rather than assuming a closed or merged PR was enough. We removed 113 of 118 references, keeping four branches with unique commits as well as main. This step did not change site access, models or GLBs.

## November 27★, 15:30 KST: 53 more English and Japanese editions

These editions preserve the baseline paragraphs, tables, dates, measurements and reproduction commands while translating the place, terrain, rendering and operations notes. Readers can switch between editions and the source. Executable code is unchanged; only explanatory comments and diagram wording may be translated. The [language inventory](../community/LANGUAGE-COVERAGE.en.md) lists 94 paired editions, one companion-only devlog, and 138 pending baseline topics. The app, models and hosting settings did not change.

## November 27★, 15:34 KST: 39 more English and Japanese editions

These editions preserve the baseline paragraphs, tables, dates, measurements and reproduction commands while translating the place, terrain, rendering and operations notes. Readers can switch between editions and the source. Executable code is unchanged; only explanatory comments and diagram wording may be translated. The [language inventory](../community/LANGUAGE-COVERAGE.en.md) lists 133 paired editions, one companion-only devlog, and 99 pending baseline topics. The app, models and hosting settings did not change.

## November 27★, 15:38 KST: 33 more English and Japanese editions

These editions preserve the baseline paragraphs, tables, dates, measurements and reproduction commands while translating the place, terrain, rendering and operations notes. Readers can switch between editions and the source. Executable code is unchanged; only explanatory comments and diagram wording may be translated. The [language inventory](../community/LANGUAGE-COVERAGE.en.md) lists 166 paired editions, one companion-only devlog, and 66 pending baseline topics. The app, models and hosting settings did not change.

## November 27★, 15:42 KST: 33 more English and Japanese editions

These editions preserve the baseline paragraphs, tables, dates, measurements and reproduction commands while translating the place, terrain, rendering and operations notes. Readers can switch between editions and the source. Executable code is unchanged; only explanatory comments and diagram wording may be translated. The [language inventory](../community/LANGUAGE-COVERAGE.en.md) lists 199 paired editions, one companion-only devlog, and 33 pending baseline topics. The app, models and hosting settings did not change.

The three README editions now separate the three reasons for making it—a fan birthday tribute, sharing Gyeongju, and the fun of building it—from what visitors can see and how the project was built. Each retains one lead image and the independent-project note.

## November 27★, 2026: separate licensing from source provenance

Public access is not the same as permission for reuse outside GitHub. The [licensing and reuse notice](../../LICENSE.en.md) separates project-authored files, third-party assets and reference imagery. It links the 253-file baseline inventory and the new WebGL capture evidence. Official building-register originals remain unavailable. No new blanket grant was made.

## November 27★, 15:52 KST: 33 more English and Japanese editions

These editions preserve the baseline paragraphs, tables, dates, measurements and reproduction commands while translating the place, terrain, rendering and operations notes. Readers can switch between editions and the source. Executable code is unchanged; only explanatory comments and diagram wording may be translated. The [language inventory](../community/LANGUAGE-COVERAGE.en.md) lists 232 paired editions, one companion-only devlog, and 0 pending baseline topics. The app, models and hosting settings did not change.

The [build guide](../guide/BUILD-HOWTO.en.md) separates rebuilding the original world from a 40 m exercise for first-time builders. Blender 4.3.2, Vite 7.2.2 and Chromium exercised the actual GLB HTTP 200 response, 40 × 4 × 40 m bounds and viewport resize. This does not measure physical-device FPS or a full regional rebuild.

## November 27★, 2026: translating and checking the entire development history

We did not solve this by lengthening the brief companion. We extracted the exact baseline Git objects and checked their SHAs. We kept the 41 existing English and Japanese pairs and translated all 191 remaining ordinary documents in full in both languages. The three README editions distinguish why it was made—a birthday tribute, an invitation to discover Gyeongju and the fun of building it—from what it shows and how it was built.

We split long sources at section boundaries. We joined five contiguous ranges of the 434-line night progress report and translated all 77 sections of the Korean devlog, including the introduction. We also preserved the subsequent entries already published in three languages. We did not strip paragraphs, tables, exact quantities, commands, images, sources or historical limitations into headings. The date badge 11.27★ is a display convention only; URLs, filenames, executable commands and capture metadata retain their original strings.

Link validation caught an image address for Draken on Wikimedia that lost its `.jpg` suffix and closing parenthesis. We restored the exact source destination. We distinguished localized shell comments and Mermaid labels from executable changes. We reviewed and merged the batches in order so the language inventory never had to count work that was still unfinished.

The [reuse notice](../../LICENSE.en.md) separates original work from third-party terms and distinguishes the pinned 253-file data inventory from the camera and hashes for the new stills. We checked the [one-block guide](../guide/BUILD-HOWTO.en.md) by exporting a real 40 m example from Blender, building it with Vite, and verifying an HTTP 200 GLB, bounds of 40.00 × 4.00 × 40.00 m and a viewport resize in Chromium. This was not a full regional rebuild or a physical-device performance test.

[Section verification inventory](audits/devlog-full-translation-audit.json) · [Language coverage for all documents](../community/LANGUAGE-COVERAGE.en.md)

Review and merge sequence: [#117](https://github.com/hslcrb/gyeongju-digital-twin/pull/117) · [#118](https://github.com/hslcrb/gyeongju-digital-twin/pull/118) · [#119](https://github.com/hslcrb/gyeongju-digital-twin/pull/119) · [#120](https://github.com/hslcrb/gyeongju-digital-twin/pull/120) · [#121](https://github.com/hslcrb/gyeongju-digital-twin/pull/121) · [#122](https://github.com/hslcrb/gyeongju-digital-twin/pull/122) · [#123](https://github.com/hslcrb/gyeongju-digital-twin/pull/123).

## 2026-11-27★ · Redesigning the documentation paths

### What stopped working
Once the three-language translation was complete, the problem was no longer a shortage of material. Frequently asked questions, railway bridges, public data sources, and night-render measurements all competed for attention in the same directory. A reader who did not know a filename could not easily decide where to start. The change was about **finding the right page**. None of the photographs, measurements, references, or accounts of failed attempts needed to go.

### The structure we kept
- The project README introduces the project with one model still, Why / What / How, a first walk, and the way to report issues. The [documentation navigator](../README.md) replaces the repeated lists of individual pages with one way into the full documentation.
- The navigator starts with direct links to FAQ, controls, the one-block tutorial, stills, and the development log. The expandable sections display real titles in each language. Korean, English, and Japanese editions of a topic share one row, so readers do not have to look through three parallel directory trees.
- Place documentation is grouped into the old town, Bomun, the East Coast, heritage sites, and civic places. There is some overlap with technical topics. A Bomun Lake site report belongs with Bomun, a common fix for forest meshes in freshwater belongs with engineering, and road cross-sections and joins belong with transportation. Links connect the related reports rather than duplicating their bodies.
- All three full devlogs live in this directory. Initial deployments go under `deployments/`, plans and night-scene progress under `milestones/`, and evidence from the translation audit under `audits/`. The [devlog index](README.md) links to each of them. This entry extends the full chronology without rewriting earlier failures or observations in light of later work.

### What we discovered during the move
Renaming files alone would change the base of every relative link. A still may need `../../renders/` rather than `renders/` from a new location. Language switches and links into sections also move. For each link, we resolved the original target relative to the original file, then calculated the path from the moved document to the same target at its new location. Query strings and heading fragments were carried over separately.

The first check caught a common Korean and Japanese pattern: grammatical particles and punctuation sat directly after the closing parenthesis. Reading until the next space could swallow the prose into the link. An image nested inside the photo-essay link in the README exposed the same weakness. The rebasing distinguishes balanced parentheses inside URLs from the final closing delimiter, and covers language switches, HTML images, and reference-style links.

Some paths are tool defaults rather than page links. The day-and-night gallery generator now writes its index to the new directory. In contrast, the pinned provenance evidence list and the translation hashes record older snapshots; replacing historical paths with current paths would misrepresent that evidence. The existing still image directory also stays in place, avoiding unnecessary changes to generation and older evidence references.

### For the next reader and editor
- The README is the front door, the navigator is the complete contents list, topical pages explain and reproduce details, and the devlog preserves the sequence and the trial and error. Keep the three editions of new topical pages together and link them all in the navigator.
- The [old-to-new path table](../community/document-paths.tsv) records what moved. Old `main` path URLs do not redirect themselves. The [tree immediately before the reorganization](https://github.com/hslcrb/gyeongju-digital-twin/tree/8b362a3507ca1403b97856d3ea9bbaa466536ea0/docs) still exposes the original paths and versions.
- Verification checked that every original Markdown document had a destination, the navigator covered the existing detail pages, and rewritten links still led to the same files. No new scene or production viewer performance measurement was part of this change.

### What we checked after merging

After [PR #125](https://github.com/hslcrb/gyeongju-digital-twin/pull/125) [merged](https://github.com/hslcrb/gyeongju-digital-twin/commit/5c4926ee2b2b7cac35878e98c060ea43dd937241) into `main`, we read back the documentation entry point and the devlog directory from the remote repository. The number of files directly under `docs/` went from 676 to one: the navigator. We moved 654 Markdown files and 22 supporting files. Across the repository, we accounted for all 723 existing Markdown files and checked that 8,718 relative links still led to the same targets with the same query strings and fragments.

If your bookmark still points to `docs/DEVLOG.en.md`, the new path is `docs/devlog/DEVLOG.en.md`. If an old link does not open, choose “Full devlog” near the top of the [documentation navigator](../README.md). For other pages, use the [old-to-new path table](../community/document-paths.tsv).

## 2026-11-27★ · Keep the scene, reduce the work that prepares it

### Five small performance changes
Changing forest refresh, streaming, boundaries, coastal geometry and composition together would make visible differences hard to isolate. Each change removes work repeated on the same inputs. It does not edit the models or change the controls.

| Stage | Work removed | Equivalence checked |
| --- | --- | --- |
| [Forest refresh #127](https://github.com/hslcrb/gyeongju-digital-twin/pull/127) | Reuse the same 2×2 stand anchor within a refresh. Terrain-height reads 507,522 → 22,696 | Identical selected objects and order for 18,468 shipped forest samples. Five fixed Chromium poses matched PNG pixels, draw calls and triangle counts |
| [Asset request order #129](https://github.com/hslcrb/gyeongju-digital-twin/pull/129) | Rank assets once rather than recomputing rank during comparisons. Distance calculations 42,845 → 1,100 | Identical requests and object order for 212 inputs. Local median for 3,500 queue builds: 387.35 → 155.98 ms |
| [Administrative boundaries #130](https://github.com/hslcrb/gyeongju-digital-twin/pull/130) | Reuse fixed horizontal interpolation. Horizontal segment-distance calls per redraw 2,120 → 0 | The 10,732 default-spacing vertices and terrain-read sequence matched. Heights still update each time. Local median for 400 redraws: 1,506.34 → 251.21 ms |
| [Gampo shore #131](https://github.com/hslcrb/gyeongju-digital-twin/pull/131) | Reuse shoreline segment constants and candidate ranges, keeping the direct scan for unusually wide input | Identical attribute and index bytes for 15,888 vertices and 31,277 triangles generated from the real GLB. Local refinement median: 28.92 → 14.30 ms |
| [World composition #132](https://github.com/hslcrb/gyeongju-digital-twin/pull/132) | Look up mounted layer state once per synchronous pass. Lookups across 45 changes 427,699 → 1,603 | Identical visibility, clipping and material updates for 1,180 meshes. Local median for 45 passes: 62.61 → 32.94 ms |

Cached data is limited to the lifetime of its inputs. Forest anchors are not retained beyond one refresh; composition reads mounted state on each new pass; the boundary overlay never caches heights. Oversize shoreline inputs fall back to the direct search. These are local measurements of the named stages, not end-to-end load times, physical-phone FPS, or proof of identical pixels for every camera path.

### TypeScript and regression checks
The conversion covered 40 files: seven Blender reconstruction and mesh tools, nine benchmark and proof tools, and 24 terrain, exterior and rolling-stock checks. ESM stays ESM with `.mts`; CommonJS stays CommonJS with `.cts`. GLB, coordinates, Node HTTP and browser result types are checked instead of suppressing errors. All **561/561** tests and strict type checks passed, and the production Vite configuration built **107 modules and seven outputs** in memory. Night-optics JSON and a representative repacked Meshopt proof GLB matched the old tools byte for byte.

The full suite also found that some tests and the still-gallery generator still opened old paths after the docs migration. [#128](https://github.com/hslcrb/gyeongju-digital-twin/pull/128) corrected the consumers and added checks that relative image paths are actually exercised. Existing stills, inventories and viewer data were left unchanged.

## 11.27★ · Verifying v0.2.1: first scene, terrain and walking

- Terrain ([#137](https://github.com/hslcrb/gyeongju-digital-twin/pull/137)): replaced string addresses for the 125 m grid with numeric rows and columns. Face order, visibility rules, priorities and intersection math are unchanged. All 24,000 positions, 3,600 paths and the maximum height agreed exactly on the published regional GLB. Repeated index construction was sensitive to GC, so this is not a site-wide speed claim.
- Walking while streaming ([#138](https://github.com/hslcrb/gyeongju-digital-twin/pull/138)): append new surface entries without rebuilding existing cells. Across 64 stages, 8,192 meshes and 768 samples, output matched. The median across 13 alternated trials for this stage was 61.30→27.62 ms. Water, protection zones, pavement and invisible geometry retain their previous behavior.
- Startup ([#139](https://github.com/hslcrb/gyeongju-digital-twin/pull/139)): at widths of 691 px or more with a fine pointer, preload one revisioned GLB at low priority. The cache key and validation are unchanged. One Chromium lab pair (40 ms latency, 3 MB/s) moved the start from 651.3 to 49.8 ms and regional readiness from 1715.3 to 1283.2 ms. In a separate three-pair run, median readiness was 1925.5→1856.5 ms. Each method fetched one 1,552,032-byte GLB.
- Rejected options: unconditional mobile preload hurt median LCP (612→888 ms) in a trial even though first-scene readiness improved. Verified the original fetch path in 390 px portrait and 844 px landscape touch profiles. Inlining the CSS did not show a sufficiently repeatable mobile LCP improvement and was omitted.
- Measurement: `scripts/measure-viewer-live.mts` reports cold-context LCP, TTFB, base-model timing and frames with actual WebGL draw calls. Text or button LCP is not the same thing as first 3D readiness. Public tests through a network proxy and software WebGL are not physical-device results. Scenes, original Blender files, textures and controls were not changed.

### Direct public-site measurements

Cloudflare deployed the v0.2.1 commit at 17:20:43 KST. The [raw public samples](../engineering/measurements/viewer-live-v0.2.1.json) are cold Chromium 158 runs through a network proxy and SwiftShader (software WebGL), dragging the regional map while initial streaming was still in progress. Two valid desktop observations before the preload were 5.06–5.99 s LCP and 4.4–6.9 FPS; the updated deployment recorded **5.32 s / 6.8 FPS**. Mobile recorded 5.46–6.63 s and 10.4–13.8 FPS before, and **5.40 s / 6.7 FPS** afterward. One browser crash was excluded. These small samples do not establish an overall FPS or LCP improvement, and the slower observed mobile FPS is included. On desktop, the base-model request began about **12 ms** after the first HTML response byte, versus 269–688 ms in the earlier observations. Mobile still used the original fetch.

## November 27★ evening: flight collision and device observation

[Flight collision PR #143](https://github.com/hslcrb/gyeongju-digital-twin/pull/143) · [Observer PR #144](https://github.com/hslcrb/gyeongju-digital-twin/pull/144) · [Observer guide](../engineering/CHROME-PERF-OBSERVER.en.md)

Instead of ignoring collision geometry, we made identical decisions less expensive. The inner triangle loop no longer allocates vertex arrays, edge lists, or a callback, and reuses the squared movement length. Single-cell sweeps skip duplicate bookkeeping without changing cross-cell de-duplication or ordering. The original and candidate agreed on collision ratios and traces for 510 sweeps through the shipped urban GLB: 486 hits and 3,149 checked triangles. Two interleaved runs of 4,080 sweeps per sample measured median 74.13 → 55.34 ms and 64.27 → 53.73 ms. These are isolated collision timings, not site-wide FPS or LCP gains.

Earlier smoke tests showed why browser callbacks and submitted scene frames must be measured separately. The observer records navigation timings and LCP, regional scene submission after the GLB is mounted, and separate five-second browser and viewer cadence. Viewer FPS counts render submissions, not frames physically presented by the GPU; the app may deliberately skip idle draws. Compare identical motion. We kept telemetry out of the viewer, limited the local measurement window, and let the reporter review the public GitHub form instead of trying to reuse its session directly.

The DPR 3 Chromium fixture verified independent scene and browser readings and that no share token appears in the GitHub URL. In signed-in GitHub, a test draft prefilled its intended measurement field with sample LCP 1,880 ms and TTFB 280 ms; nothing was submitted. The 568 tests, strict types, Vite build and ZIP integrity checks passed. Normal mobile Chrome cannot install the extension; physical Android profiling remains separate from the emulated DPR run.

## November 27★ evening: observer 1.1.0 and public reporting

[Observer release](https://github.com/hslcrb/gyeongju-digital-twin/releases/tag/chrome-observer-v1.1.0) · [Issue forms #146](https://github.com/hslcrb/gyeongju-digital-twin/pull/146) · [Capture and updater #147](https://github.com/hslcrb/gyeongju-digital-twin/pull/147)

A local PNG capture helps document rendering faults. It uses the existing active-tab permission, checks the active viewer before and after the capture, and discards the result on intervening navigation or tab changes. Reports still prefill numeric measurements only; reporters review their PNGs before optionally attaching them. The three issue forms retain their existing field IDs and add examples and privacy guidance. The public contribution channel remains issue-only.

Rather than adding remote execution to an unpacked extension, the update runs in a separate local tool. It accepts stable releases from the fixed repository, validates the same-channel checksum, paths, version and permission declarations, and replaces the files at the same install path while preserving the old directory. We tested file locks, interruption and rejected permission changes. Chrome must reload the unpacked extension after replacement. An isolated upgrade using the public release verified 1.0.0 → 1.1.0, a preserved backup, and no change on rerun. Strict types, 571 JavaScript/TypeScript tests and 11 updater tests passed. The site's latest release remains v0.2.1.

## November 27★ evening: returning to a performance issue after sign-in

One action opens the designated GitHub issue form. GitHub handles session checks and authentication; a real signed-out redirect preserved the form and its metrics in `return_to`. The extension does not read credentials, codes or sessions. An optional reproducible activity and numeric-only draft can be reopened for 30 minutes if the sign-in tab closes. Attachments and public posting still use GitHub’s own controls. We tested the Chromium popup transition, expiration, explicit deletion and the field allowlist.

## November 27★ evening: grounded road sections and the rest of a roof

[Evidence baseline](../transport/ROAD-AND-FACADE-EVIDENCE.en.md) · [Ryomi roof and stills](../places/downtown/RYOMI-ROOF-COMPLETION.en.md) · [Road sections and Blender](../transport/ROAD-GROUND-EDGES.en.md)

We verified the 19 road catalogue GLBs against Git, checked official photographs and dates for Poseok-ro, Gampo, Bomun and Dongcheon, and listed NGII survey availability without claiming to have ingested its full city data. Some surfaces followed the terrain but ended as open ribbons. Of 67,461 edge pairs, only 4,566 matched a route and 168 met the clearance and overlap constraints. The southeast Blender pass adds 3.695 km of separate pavement-edge segments on routes 945, 14 and 904, not centerline mileage. The 16 cm gravel shoulder and sloping mesh connect to the DSM. The old running surfaces, markings, grades, tunnels and bridges stay intact. The 12-source integrity gate, 23,736 outward samples, targeted Chromium fallback and six original Cycles stills document the limited intervention.

At Ryomi, city photography, an OSM footprint and aerial imagery support the north roof and both hips. The new faces extend the detailed roof without changing the front, city proxy walls or anchor. The existing 64 front samples stayed identical; 35 rear samples showed 0.082–0.380 m clearance and eight side samples hit. Detailed rear windows and other unverified areas remain in the [exterior coverage ledger](../engineering/EXISTING-EXTERIOR-COVERAGE.en.md).

[Observer 1.3.0](https://github.com/hslcrb/gyeongju-digital-twin/releases/tag/chrome-observer-v1.3.0) uses an hourly Chrome alarm for an anonymous metadata check, not an OS scheduler. It does not automatically download ZIPs or install code. Live GitHub CORS and official asset selection were verified; a one-time ZIP migration is needed from earlier releases.

## November 27★ evening: Gampo opening evidence, orphaned road faces, and the Misil courtyard

[Source timeline](../transport/GAMPO-CENTRAL-ROAD-EVIDENCE.en.md) · [Gampo diagrams and comparison](../transport/GAMPO-CENTRAL-EDGE.en.md) · [Misil courtyard comparison](../places/downtown/MISIL-NORTH-WING.en.md)

We reopened the originals and checked their posted dates and photographic contents: the 2020 agreement, January 2023 progress update, and December 2025 completion cover different construction scopes. The ceremony photo contains a stage and an aerial backdrop of uncertain date, not a surveyed section. The 15 m project width and the older 38.245 km approach corridor were not used as the current carriageway.

We used 380 ray samples across five road layers. The local closed pavement and previously clipped regional top were correctly separate, but 12 regional side triangles remained 1.723–2.183 model metres above the active surface. The runtime removes precisely 12 of 586 when the two source hashes and 36 original indices match and the required layers are visible. Otherwise it restores the original. Paint, asphalt and terrain remain unchanged; the Blender proof, prior/after views, two original diagrams, and raw samples expose the decision. This is not a reconstructed survey bridge.

The city courtyard photo and independently mapped L footprint supported Misil's photographed second wing. Five Blender meshes add the visible roof, eaves, opaque facade and threshold. Sixty old front samples were unchanged; 35 new roof samples and zero asphalt overlap were checked. The 388,468-byte GLB remains below its 390,000-byte cap. Unseen rear walls and interiors remain outside scope.

Cloudflare’s previous builds had two stale assertions, not a deployment policy change: acceptance now pins exactly the new alarm worker and the road test verifies checked-in assets by default. Combined default suite: 585 passed, 2 optional historical comparisons skipped, 0 failed; both historical proofs were also run separately.

## November 28: Ending the dedication, separating public deployment, and preserving city assets

### Decision and scope
This was a change in the purpose of the project, not a decision to discard its engineering work. The maintainer withdrew support for RESCENE and ended the dedication-based public operation after disappointment with public discussion around performances and the conduct of some participants. The available comments do not establish the prevalence of such views across the fandom, individual artist responsibility, or a causal impact on market performance. The decision concerns personal preference and voluntary dedication. A future independent city-modelling release is intended, with no confirmed date or implementation scope.

### Deployment without overwriting the viewer
The original Vite entry point, `index.html`, remains intact. A separate `root.html` contains the notice. The new `closure/build.mjs` uses Node.js filesystem APIs to create its output directory, copy the notice to both `index.html` and `404.html`, and emit `_headers` with `Cache-Control: no-store` and `X-Robots-Tag: noindex` for all paths. The viewer, meshes, textures, Blender sources, data and tests are not included in this closure build. Noindex is a search indexing directive, not authentication or deletion of prior deployments.

| Cloudflare Pages setting | Before | After |
| --- | --- | --- |
| Root directory | `/` | `/closure` |
| Build command | `npm test && npm run build` | `node build.mjs` |
| Output directory | `dist` | `dist` relative to closure |
| Public entry | Vite city viewer | Notice HTML |
| GitHub visibility | Public | Private, changed by maintainer |

The existing custom domain and Git integration were retained. Repository privacy and deployed website accessibility are separate boundaries; privatizing a repository does not prove that historical deployment URLs or previously cloned copies are inaccessible.

```mermaid
flowchart TD
  A["GitHub main (private)"] --> B["closure/build.mjs"]
  C["root.html"] --> B
  B --> D["closure/dist/index.html"]
  B --> E["closure/dist/404.html"]
  B --> F["closure/dist/_headers"]
  D --> G["Cloudflare Pages"]
  E --> G
  F --> G
  G --> H["twin.gyeongju.rhee.life"]
  A --> I["index.html / src / models / assets / data"]
  I --> J["Preserved; excluded from closure build"]
```

### Notice design and editorial revisions
The notice uses pure black (#000000), white (#FFFFFF), Google Fonts Nanum Myeongjo 700/800, centered typography, responsive clamp sizing and mobile wrapping. The heading is approximately 30–64 px and body text 18–25 px. The statement expanded to 23 paragraphs and distinguishes population prevalence from exposure impact, and individual responsibility from overall personal preference. The loach and greenhouse metaphors illustrate possible effects, not empirical causal findings. The Korean text was revised into declarative prose and proofread. Finally, `::selection` and `::-moz-selection` use a transparent background and red (#FF0000) text.

### Commit ledger and verification
| KST (UTC+9) | Commit | Change |
| --- | --- | --- |
| 13:59:33 | [e8be680](https://github.com/hslcrb/gyeongju-digital-twin/commit/e8be6804837c0944b41c1d80c7aca12bf2eb414b) | Closure-only build and notice |
| 14:03:31 | [53d8640](https://github.com/hslcrb/gyeongju-digital-twin/commit/53d86403fda864ca2d5de337f69226ee4e009536) | Monochrome typography |
| 14:04:19 | [61ffbeb](https://github.com/hslcrb/gyeongju-digital-twin/commit/61ffbeb3be7118e6acbde06c01b688290723d2b4) | Expanded statement |
| 14:05:37 | [c1f28f5](https://github.com/hslcrb/gyeongju-digital-twin/commit/c1f28f55cf83749557f79451914579f8ceba7ba6) | Explicit withdrawal of support |
| 14:06:58 | [d2431ac](https://github.com/hslcrb/gyeongju-digital-twin/commit/d2431acefa2633616d241a9745ea0234c615c306) | Argumentation and qualifications |
| 14:08:20 | [d9161f5](https://github.com/hslcrb/gyeongju-digital-twin/commit/d9161f5222031f01b1a02fa5d2f6a29743adb24c) | Prevalence vs. exposure impact |
| 14:10:42 | [98d7332](https://github.com/hslcrb/gyeongju-digital-twin/commit/98d7332e6948c28e6c7ca69d79907ed5755869a0) | Declarative prose |
| 14:10:48 | [474e853](https://github.com/hslcrb/gyeongju-digital-twin/commit/474e8539a77015ee5189feb93ef41df5c54c5107) | Proofreading |
| 14:12:42 | [ef5e29e](https://github.com/hslcrb/gyeongju-digital-twin/commit/ef5e29ef3fbed5871044628b8e9ddb8973a1eb45) | Red text selection |

[Compare against the November 27 closeout](https://github.com/hslcrb/gyeongju-digital-twin/compare/43daaf2b8bbf08380624a8647b4729e75af7a09c...ef5e29ef3fbed5871044628b8e9ddb8973a1eb45): nine main commits add only `root.html` and `closure/build.mjs`. The original `index.html` blob remains `65e542ab954c727b5061bfbe129bd94e7e43bded`. Cloudflare's API confirmed the initial notice deployment `6af459f1-5fc4-4a14-843b-32213205815c` at 14:00:15 KST and the final production deployment `46e757c4-1036-4271-862e-ce3b11c48550` at 14:13:44 KST, both successful. GitHub visibility was verified as private. This documentation pass did not retest real-device rendering, historical deployment URL access, or the full model regression suite. The original test suite remains in the repository; the isolated notice build simply does not invoke it.

### Preparation for an independent release
Before reopening, review dedication references, UI links, contribution guidance, public releases and observer update paths, and access policy. Preserve provenance and engineering history, then restore the viewer deployment only after Vite build, test and device checks. These are planned tasks, not a completed relaunch.


<a id="20261128-reopening"></a>

## November 28 afternoon: Once again, with a warmer heart — withdrawing closure and restoring the viewer

### 1. The original purpose and the abrupt change

On November 27, the personal fan project was published to celebrate Jena's birthday and introduce more people to Gyeongju. The [November 27 closeout](milestones/CLOSEOUT-20261127.en.md) records the city, terrain, roads, coast, lighting, walking and mobile improvements; the successful 20:30:09 KST deployment; and 596 passing default tests, zero failures and two optional comparisons excluded. A fan-community post introduced the project. A shared screenshot showed a 14:52 publication time and, around 21:48, 50 views, four reactions and three comments. These are time-specific post counters, not unique visitors, viewer sessions or evidence that any artist read the post.

On November 28, disappointment with public discussion of performance mistakes and some participants' responses led the maintainer to withdraw support and the dedication and replace public operation with a closure notice. The preceding entry documents that decision and technical state as they existed at the time. The maintainer intended to preserve the city assets and reopen as an independent urban-modelling project. That decision did not establish the prevalence of such conduct across the fandom or responsibility of any individual artist.

### 2. Localising the closure notice, 14:18–14:21 KST

After recording the closure in the three development logs, the black-and-white serif notice was separated into an HTML template and three plain-text sources, `closure/notice/{ko,en,ja}.txt`, each containing one heading and 23 paragraphs. `root.html` supported browser-language detection and the `#ko`, `#en`, `#ja` hashes, initially rendering static Korean content and fetching the selected language. A version counter discarded stale asynchronous responses; original text links remained available if loading failed. HTML special characters were escaped during static generation. The historical statements remain available at the pinned commit: [KO](https://github.com/hslcrb/gyeongju-digital-twin/blob/af7e8e379c924496b0b79c005356b9fa80bee2bd/closure/notice/ko.txt) · [EN](https://github.com/hslcrb/gyeongju-digital-twin/blob/af7e8e379c924496b0b79c005356b9fa80bee2bd/closure/notice/en.txt) · [JA](https://github.com/hslcrb/gyeongju-digital-twin/blob/af7e8e379c924496b0b79c005356b9fa80bee2bd/closure/notice/ja.txt). [Historical HTML](https://github.com/hslcrb/gyeongju-digital-twin/blob/af7e8e379c924496b0b79c005356b9fa80bee2bd/root.html).

Cloudflare's API confirms that closure deployment `98e1be89-781b-4ff3-8bd4-cf99caca5992` succeeded at 14:21:47 KST. The notice still replaced the viewer at the public entry point.

### 3. Change of heart and reconsideration

The maintainer subsequently described the abrupt transformation as painful and expressed a desire to return. The original joy of anticipating the birthday, modelling the hometown and sharing something beautiful was not something to deny. Recognising and analysing a problem is different from giving up warmth itself. The maintainer decided to return to a supportive stance.

The revised position does not deny the earlier concerns. Constructive criticism and support can coexist. Neither the motives of critics nor the intentions of those who defend an artist should be categorically inferred. Sharp words may sometimes conceal worries or pain unknown to others; that possibility invites understanding without justifying personal attacks. The maintainer also recognises that their own sharp expression and abrupt closure may have caused confusion or hurt, and apologises for this. The new message wishes Jena and every RESCENE member health, happiness and growth at their own pace, and encourages fans to create a kinder space together. This account is based on the maintainer's own request and the revised public message; it does not infer the private feelings or reactions of any artist or fan.

The closure decision was withdrawn. The original birthday dedication is acknowledged, while the independent technical value and continuity of Gyeongju and other city-modelling plans remain intact. Past decisions and statements are preserved in Git, not retroactively erased. A decision can be reconsidered; support must remain voluntary.

### 4. Pink notice and three language versions

- `root.html`: replaced the black closure screen with a light-pink `#fff2f7` background, soft gradients, a translucent white card, rose-coloured heading and heart, rounded language controls, a maximum card width of 820px, responsive padding/type, mobile adjustments below 480px, visible keyboard focus and generous line spacing. Selection colours became `#f7c7dd` / `#4b2639`. The heading reads “Once again, with a warmer heart.”
- `closure/notice/ko.txt`, `en.txt`, `ja.txt`: replaced the 23-paragraph closure statements with one heading and seven paragraphs each: the original joy, disappointment and reflection, coexistence of constructive criticism and support, understanding others, goodwill toward fans and artists, reopening with historical preservation, and thanks. Current texts: [KO](https://github.com/hslcrb/gyeongju-digital-twin/blob/11284ead8a08b15d14cb50d75e24aa945f9fbc73/closure/notice/ko.txt) · [EN](https://github.com/hslcrb/gyeongju-digital-twin/blob/11284ead8a08b15d14cb50d75e24aa945f9fbc73/closure/notice/en.txt) · [JA](https://github.com/hslcrb/gyeongju-digital-twin/blob/11284ead8a08b15d14cb50d75e24aa945f9fbc73/closure/notice/ja.txt).
- Browser-language and hash routing, plain-text links, loading errors, safe textContent and stale-response checks remain. The heading, document language, date, selected language indicator and viewer CTA are localised; the CTA returns to `/`. The notice retains noindex, which is not an authentication setting.

### 5. Restoring the viewer deployment

| Setting | Closure-only deployment | Reopening configuration |
| --- | --- | --- |
| Pages root directory | `/closure` | `/` |
| Build command | `node build.mjs` | `npm test && npm run build` |
| Destination | `dist` under closure | `dist` under repository root |
| Public entry | Closure index | Existing Vite viewer index |
| Separate notice | Notice replaces entry | `/root.html`, `/notice/{ko,en,ja}.txt` |
| Domain | twin.gyeongju.rhee.life | Unchanged |
| GitHub visibility | Private | Not changed in this work |

The package build is now `npm run typecheck && vite build && node closure/build.mjs --viewer`. The notice builder validates matching paragraph counts and template markers and generates escaped static Korean content. In viewer mode it first checks that `dist/index.html` exists, then adds only `dist/root.html` and the three plain-text files. It neither deletes Vite output nor overwrites the index. The isolated notice mode remains available, without newly emitting its site-wide noindex headers into the viewer build.

The existing `index.html` gains a single link to the warm reopening note. The models, textures, Blender sources, geographic data, renderer and test sources were untouched; version 0.2.1 remains. [Reopening diff](https://github.com/hslcrb/gyeongju-digital-twin/compare/af7e8e379c924496b0b79c005356b9fa80bee2bd...11284ead8a08b15d14cb50d75e24aa945f9fbc73).

```mermaid
flowchart TD
  A["main / npm test"] --> B["TypeScript + Vite build"]
  B --> C["dist/index.html · existing viewer"]
  B --> D["closure/build.mjs --viewer"]
  E["root.html + three TXT files"] --> D
  D --> F["dist/root.html + dist/notice/*"]
  C --> G["Cloudflare Pages /"]
  F --> H["/root.html · multilingual notice"]
  G --> H
  H --> G
```

### 6. Commit ledger and verification

The following four commits follow the nine entries from 13:59:33 through 14:12:42 in the preceding section. The main history from midnight KST on November 28 through the reopening integration contains 13 commits. The old decision remains in its historical entry; the new state is appended.

| KST (UTC+9) | Commit | Change |
| --- | --- | --- |
| 14:18:15 | [b1c7893](https://github.com/hslcrb/gyeongju-digital-twin/commit/b1c789349e11c5142379e6de6439c8c0c195ca5f) | Closure history documented in three languages |
| 14:21:09 | [af7e8e3](https://github.com/hslcrb/gyeongju-digital-twin/commit/af7e8e379c924496b0b79c005356b9fa80bee2bd) | Three plain-text statements and hash-based language routing |
| 15:28:22 | [95a5c17](https://github.com/hslcrb/gyeongju-digital-twin/commit/95a5c171a2a9dcc2ffb651a61b87aafdf792f62d) | Warm reopening notice and viewer build restoration |
| 15:29:33 | [11284ea](https://github.com/hslcrb/gyeongju-digital-twin/commit/11284ead8a08b15d14cb50d75e24aa945f9fbc73) | Two-parent integration on main |

Seven files changed on `chatgpt/20261128-warm-reopening`, then a two-parent merge integrated them into main without force-pushing or rewriting history. Re-reading the sources confirmed one heading and seven paragraphs in each language.

A subsequent Cloudflare API read confirmed the restored build settings and production deployment `ecff6946-80d7-4750-84ce-ba0c8b4a1038` for `11284ead8a08b15d14cb50d75e24aa945f9fbc73`. At the observation, its build stage had begun at 15:30:09 KST and remained active; the canonical deployment was still the previous closure commit `af7e8e379c924496b0b79c005356b9fa80bee2bd`. This records the restored configuration and build initiation, not a successful live viewer load or a new passing regression suite. Historical deployment access, real-device rendering and live HTTP language switching were not independently verified.

Remaining checks include deployment success and canonical SHA, Vite viewer at `/`, all three languages and text resources at `/root.html`, existing places, controls and GLB loading, access policy and contribution guidance. Only observed results are marked complete.

### 7. Follow-up confirmation — successful production deployment

A subsequent Cloudflare Pages API read confirmed that reopening commit `11284ead8a08b15d14cb50d75e24aa945f9fbc73`, deployment `ecff6946-80d7-4750-84ce-ba0c8b4a1038`, entered the deploy stage at 15:35:08 KST on November 28, 2026, completed with success at 15:35:15 KST (06:35:15 UTC), and became the canonical deployment. The earlier active status is retained as a historical observation, with this successful production deployment appended as a subsequent fact. The documentation-only main integration for the three logs and index is [`6affa5a`](https://github.com/hslcrb/gyeongju-digital-twin/commit/6affa5aea907dda2f2bd0cda8dfb633458b50f1e). Actual browser interaction, GLB rendering and language switching remain separate verification tasks.

### 8. Follow-up record — restoring public GitHub repository visibility

On November 28, 2026, the maintainer personally changed the GitHub repository from private back to public. Immediately after the maintainer reported the change, a GitHub API metadata lookup confirmed `visibility: public` and the default branch `main`. The exact time of the visibility change was not independently established. The earlier private state remains a historical record of the reopening work; repository visibility has now been restored following the viewer's production reopening. Existing code, models and commit history have not been deleted or rewritten. Code and development records can again be read in the [public repository](https://github.com/hslcrb/gyeongju-digital-twin). Public visibility is not a new blanket licence or a change to external pull-request acceptance; existing material-specific terms and contribution guidance still apply. This follow-up updates the development logs only and does not change deployment settings or constitute a new real-device test.
