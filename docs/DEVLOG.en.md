# Gyeongju Digital Twin development log

[한국어 전체 개발기](DEVLOG.ko.md) · [Contribution guide](../CONTRIBUTING.en.md)

The Korean log preserves the dated working history from November 24, 2026. This companion describes the major construction decisions, failed attempts, and release evidence in English through the November 27 Donggyeongju Toll Plaza rollout. It is not a line-by-line translation of the historic entries.

## November 24: establish a world before detailing the city

Early work began with the Gyeongju administrative boundary, a Copernicus elevation grid and OpenStreetMap linework rather than making the Hwangnidan-gil blocks stand in for the entire municipality. Boundary selection uses city code 47130 and includes the source's separate polygon. The first two elevation tiles missed the northern edge of the city. Two additional tiles were needed before the regional grid included that edge. The regional view exaggerates the vertical dimension for readability. Model heights and road-clearance checks are therefore expressed in model coordinates unless explicitly stated otherwise.

The initial Overpass request timed out. The road and rail extraction moved to the Geofabrik source for Korea, with additional public map geometry used in the city center. Extracted way and building counts measure inputs, not completed structures. Several district meshes can occupy the same world without sharing one source file. This separation is necessary for keeping the regional asset stable when a small place changes.

Bomun Lake exposed the difference between collecting data and publishing it. The collection step had obtained a water body, but the export used an earlier snapshot. The check was changed to look for the water body in both the saved input and the resulting GLB. With the two checks in place, an upstream collection success could no longer stand in for a correct export.

## From source data to editable meshes

The general route is **source and date → stable coordinates → editable Blender scene → compressed GLB → mounted scene → verification**. Blender authoring preserves collections and practical material groups. The web export can batch static materials and use Meshopt without obliging maintainers to edit a flattened mesh. Fine road paint, kanji and Korean signage, small stones, and thin eaves are sensitive to coordinate and position precision. The large world, regional assets, and individual models do not all need the same precision or the same export settings. See [world composition](CONTINUOUS-WORLD.ko.md), [source register](SOURCES.ko.md) and [architecture](WORLD-ARCHITECTURE-AND-REVIEW.ko.md).

The [regional Blender model](../models/gyeongju-world.blend) is a broad editable baseline. More recent landmarks have local Blender sources and GLBs, which can be reviewed without rebuilding every earlier scene. The maintained [facility gallery](FACILITY-DAY-NIGHT-GALLERY.ko.md) has 127 models or locations and 254 matched day/night images. Those are controlled stills, not a measurement of live rendering speed or an assertion that all locations have been modeled.

For building coverage, 7,814 public building outlines were compared against three baseline scenes. The audit grouped 3,756 unmatched candidates by administrative area and 500 m cell; another 38 records need footprint review. An unmatched candidate is not proof that a facility is absent, because separate detailed assets may already represent part of it. The Oedong test building uses only the public outline, height and floor tags rather than inventing a facade. Its scope and limits are in the [building audit and architecture](WORLD-ARCHITECTURE-AND-REVIEW.ko.md) and [Oedong envelope report](OEDONG-SEONGU-ENVELOPE.ko.md). The government bulk download for the province returned HTTP 503 during this work. Citywide cadastral matching and building-by-building visual reconstruction remain incomplete.

## November 27: replace the surface that actually owns the road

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
