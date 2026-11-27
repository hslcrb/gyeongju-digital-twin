# Gyeongju Digital Twin development log

[한국어 전체 개발기](DEVLOG.ko.md) · [Contribution guide](../CONTRIBUTING.en.md)

The Korean log preserves the dated working history from November 24, 2026. This companion describes the major construction decisions, failed attempts, and release evidence in English through the November 27★ Donggyeongju Toll Plaza rollout. It is not a line-by-line translation of the historic entries.

## November 24: establish a world before detailing the city

Early work began with the Gyeongju administrative boundary, a Copernicus elevation grid and OpenStreetMap linework rather than making the Hwangnidan-gil blocks stand in for the entire municipality. Boundary selection uses city code 47130 and includes the source's separate polygon. The first two elevation tiles missed the northern edge of the city. Two additional tiles were needed before the regional grid included that edge. The regional view exaggerates the vertical dimension for readability. Model heights and road-clearance checks are therefore expressed in model coordinates unless explicitly stated otherwise.

The initial Overpass request timed out. The road and rail extraction moved to the Geofabrik source for Korea, with additional public map geometry used in the city center. Extracted way and building counts measure inputs, not completed structures. Several district meshes can occupy the same world without sharing one source file. This separation is necessary for keeping the regional asset stable when a small place changes.

Bomun Lake exposed the difference between collecting data and publishing it. The collection step had obtained a water body, but the export used an earlier snapshot. The check was changed to look for the water body in both the saved input and the resulting GLB. With the two checks in place, an upstream collection success could no longer stand in for a correct export.

## From source data to editable meshes

The general route is **source and date → stable coordinates → editable Blender scene → compressed GLB → mounted scene → verification**. Blender authoring preserves collections and practical material groups. The web export can batch static materials and use Meshopt without obliging maintainers to edit a flattened mesh. Fine road paint, Korean signage, small stones, and thin eaves are sensitive to coordinate and position precision. The large world, regional assets, and individual models do not all need the same precision or the same export settings. See [world composition](CONTINUOUS-WORLD.ko.md), [source register](SOURCES.ko.md) and [architecture](WORLD-ARCHITECTURE-AND-REVIEW.ko.md).

The [regional Blender model](../models/gyeongju-world.blend) is a broad editable baseline. More recent landmarks have local Blender sources and GLBs, which can be reviewed without rebuilding every earlier scene. The maintained [facility gallery](FACILITY-DAY-NIGHT-GALLERY.ko.md) has 127 models or locations and 254 matched day/night images. Those are controlled stills, not a measurement of live rendering speed or an assertion that all locations have been modeled.

For building coverage, 7,814 public building outlines were compared against three baseline scenes. The audit grouped 3,756 unmatched candidates by administrative area and 500 m cell; another 38 records need footprint review. An unmatched candidate is not proof that a facility is absent, because separate detailed assets may already represent part of it. The Oedong test building uses only the public outline, height and floor tags rather than inventing a facade. Its scope and limits are in the [building audit and architecture](WORLD-ARCHITECTURE-AND-REVIEW.ko.md) and [Oedong envelope report](OEDONG-SEONGU-ENVELOPE.ko.md). The government bulk download for the province returned HTTP 503 during this work. Citywide cadastral matching and building-by-building visual reconstruction remain incomplete.

## November 27★: replace the surface that actually owns the road

Several location fixes looked similar in a screenshot but had different causes. The [Hwarang exhibition approach](HWARANG-ROAD-GRADE.ko.md) had a shallow rectangular depression tied to a terrain patch. The [Geunhwa approach](GEUNHWA-GRADE.ko.md) instead needed the terrain fitted to the original northeast road tile, with the road left where it was. The final check sampled 2,309 points without finding a newly covered, missing or buried road at those checks. The [Bird Park frontage](BIRD-PARK-PUBLIC-FRONTAGE.ko.md) initially failed against the actual deployment road rather than a smaller local substitute. The overlapping porch pavement was reduced instead of disabling the check; it cleared the 554 surrounding road faces in the checked set.

The [Nogok railway bridge](NOGOK-RAIL-BRIDGE.ko.md) is a different case: the track must not drape onto the hill or road below it. The editable model has two tracks, girders, abutments and approaches. Adoption removes only the 38 legacy regional rail faces identified by the checked input. The original road layers stay intact. The cited span measurements document the available reference; the modeled minimum clearance is not a field survey or driving guidance.

At [Donggyeongju Toll Plaza](DONGGYEONGJU-TOLL-APPROACH.ko.md), a screenshot showed torn markings and several competing roads. Three sources owned the same area: the old plaza slab, expressway ramps and paint, and the southeast road tile. Before changes, the modeled 2 m sample grid in the local audit found 198 witnesses with all three layers and 30 overlapping witnesses with a height difference greater than 1 m. Since bridges can also overlap in plan, the count was used to find the problem, not to justify cutting every overlap in the city.

The repair combines the mapped ramps and public surface ways with the plaza in a 325 × 330 m area. The replacement is an editable closed asphalt mesh and a terrain inset with a separately authored edge marking. The existing canopy shape and booth positions in plan are retained. Column feet and booth islands needed adjustment after a close Blender view showed that merely replacing the ground left some original attachment heights wrong. The mapped below-grade connection was not turned into a visible surface road. Lane counts and navigation directions were not guessed.

Two failed attempts were important:

1. The first ownership rule matched Blender names. Three.js had converted spaces to underscores, and a multi-material ramp had generated mesh names beneath its named parent. Some old paint and pavement remained visible. The regression now inspects decoded mesh names and distinguishes ramps from the unrelated mainline and bridge groups.
2. The first terrain seam matched the mathematical source surface but was still about 10 cm off the compressed regional GLB at a checked point. The final authoring step samples actual decoded regional vertices and colors instead. At six checked terrain points the maximum difference was about 0.0032 m, and at four asphalt witnesses it was about 0.067 m. These are observed seam differences in displayed world coordinates, not surveyed site accuracy.

The new surface takes ownership only if its exact inputs are available. When the southeast road file was deliberately withheld, the viewer kept the original surface. The same replacement terrain supplies the local forest root heights and the free-flight ground test. The [four-toll baseline audit](toll-road-overlap-baseline.json) found other close overlaps but no greater-than-1 m overlap in the three other sampled toll windows. Those candidates warrant separate inspection, not a general mask copied from Donggyeongju.

## Living scenes: roofs, lighting, water and place boundaries

At [Donggung and Wolji](DONGGUNG-WOLJI.ko.md), several tile courses converged on one point and produced a fan-shaped artifact. Filtering did not fix the shape. The three pavilion meshes were rebuilt at the ends of their hip seams; the matching browser crops showed the geometric repair with standard MSAA still enabled. A separate [optional spatial edge pass](SPATIAL-AA.ko.md) can be selected without using previous frames. This release did not add TAA, FSR or DLSS. Day and night examples in the still gallery have fixed cameras and lighting so the scene geometry can be compared.

At [Bomun Lake](BOMUN-WATER.ko.md), the first animated water stretched above and below a surface already sampled by the old DSM. The two depths competed and made broad patches shimmer. The final mesh is triangulated within the known shore, with wave amplitude falling toward the edge and remaining slightly positive farther inside. A real browser flight demonstrated going below water at one western pocket and stopping above the modeled terrain. That does not establish the lake's bathymetry or guarantee the same access at all points.

Reference photographs form the limit of the public facade work: the current [Gyeongju KTX station and Gyeongju Toll Plaza](GYEONGJU-TRANSPORT-PUBLIC-FRONTAGE.ko.md), the public entrance of [Daldongnae](DALDONGNAE-EXTERIOR.ko.md), and the Poseok-ro facades of [Skunkworks](SKUNKWORKS-HANOK-CAFE.ko.md) and [Café Neung / Hwangnam Bath](CAFE-NEUNG-FRONTAGE.ko.md) were checked or extended. Private interiors, a full rail station model, and every building in that district were outside the verified change.

The boundary overlay failure was a different class of problem: a late module request could be served an HTML sign-in response rather than data. The [boundary correction](ADMIN-BOUNDARY-RESILIENCE.ko.md) placed the boundary data with the entry code but kept expensive scene generation lazy. It was checked at 390 and 1280 pixels with no dedicated boundary request. The release did not weaken access protection.

## How to interpret a release result

[PR #85](https://github.com/hslcrb/gyeongju-digital-twin/pull/85) carried the Donggyeongju change. Its exact merged commit was published to Cloudflare production. The logs report **498 passed, 0 failed, and 0 skipped**. Separate browser checks used 1536 px and 390 px viewports and a deliberately missing road tile. The editable Blender asset was reopened and rendered. A passing suite measures those checks, not a citywide field inspection.

Regional vegetation already uses GPU instancing grouped by species, distance tier and material. Transfer bytes, parsing time, draw calls and frame time must be measured separately. Replacing one JavaScript routine with Rust or WebAssembly would not by itself make the GLBs smaller or change the rendering work submitted to the GPU. Adoption depends on a demonstrated bottleneck, a fair before-and-after test, and a measurable benefit. The app and weather function use TypeScript; migration of every legacy script and test has not been completed.

## Reporting the next issue

Use the [Korean](../CONTRIBUTING.md) or [English](../CONTRIBUTING.en.md) guide. Both lead to the same two issue forms. A clear location or safe `?place=` parameter, viewing direction, current and expected behavior, and the device or viewport make a screenshot far more useful. The repository remains private. Issue intake, an internal PR, and a verified production release should remain distinct in the record.

## November 27★ follow-up: forest buffers, collision paths and startup order

The performance request covered three different problems. Loading a distant asset early delays the selected view, rebuilding instance objects can interrupt a camera move, and a visible wall can be missing from the collision index. These changes preserve the editable Blender sources and existing GLB bytes. They do not establish a citywide frame-rate guarantee.

- **Forest.** The regional procedural forest already used GPU instancing by species, tier, mesh and material. The updated pool reuses instance buffers across camera moves and updates only the live matrix and color ranges. In a controlled WebGL run, eight repeated moves generated 138 new batch allocations on the baseline and none after warm-up on the candidate, with 20 draw calls in either case. The same experiment found two overlapping tree instances at a controlled building on the baseline and none after applying the clearance rules. The building in that experiment is a test fixture; a separate check uses a compressed Wolji pavilion roof. Grounding uses the visible surface and rechecks nearby trees as local terrain and buildings arrive. It does not reposition every hand-authored tree in every Blender file. See [forest evidence](FOREST-GPU-CLEARANCE.ko.md).
- **Free flight.** A visible rear wall at Geunhwa Middle School was omitted by the collision classifier. The corrected implementation uses the measured shell, rather than a box enclosing the whole school. On a steep path the camera checks the required ascent and forward motion, rather than correcting only the endpoint after it has already crossed a ridge. Low ceilings still block movement, retreat is possible, and flight above the roof still works. Chromium reproduced storefront collision, overflight, and descent stopping 3.20 displayed metres above the modeled ground at Tohamsan. See [the collision report and renders](FLIGHT-CLEARANCE.ko.md).
- **Startup and Rust.** On a Donggyeongju deep link the last required asset moved from 139th to 12th in the request order. Non-essential GLBs initiated before it dropped from 128 to one in the two local viewport runs. Distant files were intentionally answered with 404 in that fixture, so this is evidence about request scheduling, not actual production transfer volume or all-route latency. The browser continues loading distant assets in the ordinary app. Three r180's Meshopt decoder already uses WebAssembly. Twelve loads per setting of five pre-fetched GLBs yielded median parsing times of 52.95 ms with no workers and 61.20 ms with two workers. This does not measure GPU time. We kept the existing decoder and did not add Rust or enable the worker pool by default. See [startup and Rust evaluation](WORLD-STREAM-AND-RUST.ko.md).

The combined camera, streaming and forest revision passed TypeScript/Vite and all 510 local Node checks. This set did not modify any source Blender file or GLB. The individual reports distinguish observed failures and verification witnesses from terrain and buildings that were not inspected in this pass.

## November 27★ follow-up: expressway surfaces, City Hall, and walking

This pass treats expressways separately from the ordinary road network. The regional source already contains closed volume for the asphalt deck and shoulders. Fine paint lost much of its projected width when packed in the original large coordinate frame. The original packed file retained 32,627 nondegenerate paint faces in the comparison; the replacement retained 68,379 of 68,390. Thin paint is now a closed mesh registered against the actual emitted surface, with local tile origins to retain fine positions. Guardrails are fitted to checked shoulders and selected bridge, slope, and ramp segments. Their placement is an interpretation of eligible geometry, not a census of installed barriers. The 22 mapped tunnel links are not drawn as above-ground road strips. The asphalt retains broad aggregate and roughness variation, with small detail reduced at distance to avoid added aliasing. The existing expressway geometry and exact Donggyeongju boundary inputs remain intact. [Expressway geometry, scope and rendered comparisons](EXPRESSWAY-FURNITURE.ko.md).

The original City Hall campus remains intact: all 87 existing geometry fingerprints match. The supplied photograph and the City's published references establish the front fascia slogan and visible public forecourt details. The new brush letters are original vector-to-mesh work based on an OFL typeface, not a photo or a redistribution of the City's lettering asset. The public parking surface follows the model terrain. Parking paint and other details were cut around the actual published road triangles, and a continuous unmarked substrate prevents holes while the permanent road is still loading. Tests compare 84 paved sample points and 28 existing road witnesses; none of the sampled original roads acquired new overlapping paint. No exact parking capacity or current operating layout is claimed. [City Hall Blender source and paired renders](GYEONGJU-CITYHALL-PUBLIC-SURROUNDINGS.ko.md).

Walking defaults to available dry, continuous ground rather than relying on a list of named paths. The mode blocks visible water, unmapped ground, selected protected terrain, steep rises and drops, and modeled structural obstructions. The camera starts at 1.62 displayed metres above its support, tests the route in short steps, and checks body volume against solid surfaces. Keyboard and mobile touch controls were checked in a real local Poseok-ro scene. Flight is still a separate mode; readers can switch without giving the walk mode the ability to pass through a wall or under the terrain. These are simulator rules rather than a map of facilities legally open to pedestrians. [Walking and flight controls](WALK-AND-FLIGHT.ko.md).

The grass effect uses a reusable GPU instance pool of a Blender-authored nine-blade mesh. A short displacement and settling response is only shown on verified vegetation surfaces; roots and moving blade envelopes are checked against wet and paved boundaries. It adds one draw only while visible in the controlled WebGL test, and expiry restores the original image. [Grass source, comparisons and limits](WALK-GRASS.ko.md).

One Route 20 bridge-to-mainline join was tested separately and was **not enabled**. The experimental local terrain exposed all 293 samples previously hidden by the regional DSM, but the exact northeast road tile still overlaid the dedicated expressway at 567 of the 682 tested points. Removing the whole material group would also remove neighboring roads. The needed next step is source-way ownership for paving, edge and marking faces, followed by testing both route directions with every production tile present. [Route 20 evidence and research-only Blender model](ROUTE20-JOIN-REVIEW.ko.md).

The combined local build passed TypeScript/Vite and all **528 tests**. The browser check showed the three-route furniture and the existing Donggyeongju fix together. A separate 390-pixel check entered the City Hall public parking view and started walking. Deployment verification is tracked separately from these local checks.

## 2026-11-27★ · Start with the walk, then find the evidence

The project home now points visitors to a first walk, browser controls, Blender sources, and a [documentation index](README.md). Prior descriptions and actual Blender renders were retained in the [scene archive](TOUR-AND-RENDERS.ko.md). A welcome for REMINE identifies this as an unofficial fan-made project and does not change viewer or repository access.

Both contribution guides explain how to file place requests and feedback without writing code, and explicitly say we do not accept external pull requests for now. Mermaid diagrams trace the mesh-to-frame pipeline, issue intake, the freshwater/coast split, and optional current-frame edge pass. The download guide distinguishes the baseline Blender world, subsequent place-level source files, research-only candidates, and the assembled browser view.

## 2026-11-27★ · Rocky shoreline, freshwater trees and public landmarks

The [Songdaemal rock shore](SONGDAEMAL-INTERTIDAL.ko.md) was modeled from official public photos as four rock patches and a wash surface clipped to the existing sea footprint. It shares swell timing rather than simulating a second, unrelated sea. Sand beaches were not converted to rock. Verified [freshwater masks](FOREST-FRESHWATER.ko.md) suppress submerged roots at all LODs while keeping the islands and dry shore.

The [Cheonmachong public exterior](CHEONMACHONG-PORTAL.ko.md) adds a stone portal and mesh lettering. The original city proxy mound obscured the feature only after the browser composed all layers, so we exclude just that sealed connected proxy when its newer counterparts are present. At [Geunhwa Middle School](GEUNHWA-EARTH-FIELD.ko.md), only about 914 m² of source-checked northern earth surface is represented; no full field or surveyed grade is claimed.

## 2026-11-27★ · Mobile layout, real touch checks and pixel budget

The [mobile place dock](MOBILE-PLACE-DOCK.ko.md) scrolls horizontally and sits below the map; tools do not overlap the walking or flight pad. Portrait, landscape and desktop paths were tested in Chromium. Moving the camera on high-density touch displays used [47.1% fewer drawing-buffer pixels](MOBILE-MOTION-RESOLUTION.ko.md) in the measured case, restoring native resolution when still, with the same MSAA sample count. Physical-device FPS was not measured. The optional [spatial chroma pass](SPATIAL-AA-CHROMA.ko.md) reduced error on the equal-luminance color-edge fixture, without changing the native default.

## 2026-11-27★ · v0.2.0: typed tooling, repeatable optimization and evidence

We moved 281 first-party JavaScript sources to strict TypeScript across build tooling, browser proofs and Node tests, and separated seven inline HTML modules. The 22 legacy tools and 108 test-side scripts that remain are documented; legacy Node test files still run alongside the typed ones. The isolated Vite migration produced 196 common outputs byte-for-byte unchanged. Standalone geometry tools were compared with the old implementations, and the mesh optimizer is pinned rather than taken from a shared local installation. [Migration and verification](TYPESCRIPT-MIGRATION.ko.md).

For vegetation, unchanged camera position now avoids repeated distance math while preserving frustum updates. In 48 real GLB WebGL comparisons, pixels, draw calls and triangle counts matched. Rotation distance queries fell from 1,020 to zero, and translation square-root calls fell from 1,872 to 306. The place menu retained 209 controls but reduced its click listeners from 210 to two. These are specific operation counts, not whole-application FPS gains. [Vegetation](PAIRED-LOD-DISTANCES.ko.md) · [Place menu](PLACE-MENU-PERFORMANCE.ko.md).

The [provenance guide](DATA-PROVENANCE.ko.md) indexes 253 source/data files together with the limits of official building-register access. The [still gallery](STILL-PHOTO-GALLERY.ko.md) links 676 baseline still assets by place; 254 day/night shots have their own index. No official parcel-level building register or national integrated SHP was added.


## November 27★: public viewer and repository navigation

The desktop sidebar and mobile **Tools** panel now link to this GitHub repository in a new tab. The link preserves the scene, has visible keyboard focus, and uses the unchanged white Invertocat SVG from [GitHub Primer](https://primer.github.io/design/foundations/icons/octovisuals/). It adds no overlay to the 3D viewport.

Only the three Cloudflare Access applications for this project were removed: the production hostname, the Pages origin and the project's Pages deployment-hostname wildcard. Other projects' access policies, DNS and deployment integration were not changed. The repository owner made the GitHub repository public.

## November 27★: one lead image, a deeper gallery, and clearer docs

The old README tried to explain all the models on the landing page. The Korean, English and Japanese editions now show one lead image, a short first route and the issue-reporting channel. The new FAQ distinguishes the role of ChatGPT Dots from official endorsement and states what is missing from the building-register data.

The [stills archive](STILL-PHOTO-GALLERY.en.md) retains 676 pinned historic assets and gains five new, actual WebGL frames: Bulguksa, Bomunjeong, Songdaemal, Woljeonggyo and Gyeongju Central Market. Early default views were too distant or dark. We reframed from the courtyard and shore and recorded the 1600×1000 output, display time, camera, bundle and image hashes in the [capture record](../data/photo-essay-provenance.json). They are renders, not local photographs, measured weather or generated illustrations.

The wording now says that feedback is accepted through GitHub Issues only. The [editorial guide](EDITORIAL-GUIDE.en.md) records the choice of terms and the [language inventory](LANGUAGE-COVERAGE.en.md) marks missing translations and companion editions. The [branch review](BRANCH-POLICY.en.md) removed 113 of 118 remote references after checking ancestry and retained main and four branches with unique commits. No access controls or model data changed in this step.

## November 27★, 15:30 KST: 53 more English and Japanese editions

These editions preserve the baseline paragraphs, tables, dates, measurements and reproduction commands while translating the place, terrain, rendering and operations notes. Readers can switch between editions and the source. Executable code is unchanged; only explanatory comments and diagram wording may be translated. The [language inventory](LANGUAGE-COVERAGE.en.md) lists 94 paired editions, one companion-only devlog, and 138 pending baseline topics. The app, models and hosting settings did not change.

## November 27★, 15:34 KST: 39 more English and Japanese editions

These editions preserve the baseline paragraphs, tables, dates, measurements and reproduction commands while translating the place, terrain, rendering and operations notes. Readers can switch between editions and the source. Executable code is unchanged; only explanatory comments and diagram wording may be translated. The [language inventory](LANGUAGE-COVERAGE.en.md) lists 133 paired editions, one companion-only devlog, and 99 pending baseline topics. The app, models and hosting settings did not change.

## November 27★, 15:38 KST: 33 more English and Japanese editions

These editions preserve the baseline paragraphs, tables, dates, measurements and reproduction commands while translating the place, terrain, rendering and operations notes. Readers can switch between editions and the source. Executable code is unchanged; only explanatory comments and diagram wording may be translated. The [language inventory](LANGUAGE-COVERAGE.en.md) lists 166 paired editions, one companion-only devlog, and 66 pending baseline topics. The app, models and hosting settings did not change.

## November 27★, 15:42 KST: 33 more English and Japanese editions

These editions preserve the baseline paragraphs, tables, dates, measurements and reproduction commands while translating the place, terrain, rendering and operations notes. Readers can switch between editions and the source. Executable code is unchanged; only explanatory comments and diagram wording may be translated. The [language inventory](LANGUAGE-COVERAGE.en.md) lists 199 paired editions, one companion-only devlog, and 33 pending baseline topics. The app, models and hosting settings did not change.

The three README editions now separate the three reasons for making it—a fan birthday tribute, sharing Gyeongju, and the fun of building it—from what visitors can see and how the project was built. Each retains one lead image and the independent-project note.

## November 27★, 2026: separate licensing from source provenance

Public access is not the same as permission for reuse outside GitHub. The [licensing and reuse notice](../LICENSE.en.md) separates project-authored files, third-party assets and reference imagery. It links the 253-file baseline inventory and the new WebGL capture evidence. Official building-register originals remain unavailable. No new blanket grant was made.

## November 27★, 15:52 KST: 33 more English and Japanese editions

These editions preserve the baseline paragraphs, tables, dates, measurements and reproduction commands while translating the place, terrain, rendering and operations notes. Readers can switch between editions and the source. Executable code is unchanged; only explanatory comments and diagram wording may be translated. The [language inventory](LANGUAGE-COVERAGE.en.md) lists 232 paired editions, one companion-only devlog, and 0 pending baseline topics. The app, models and hosting settings did not change.

The [build guide](BUILD-HOWTO.en.md) separates rebuilding the original world from a 40 m exercise for first-time builders. Blender 4.3.2, Vite 7.2.2 and Chromium exercised the actual GLB HTTP 200 response, 40 × 4 × 40 m bounds and viewport resize. This does not measure physical-device FPS or a full regional rebuild.
