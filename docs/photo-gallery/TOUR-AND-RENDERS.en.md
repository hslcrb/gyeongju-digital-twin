# Scene archive and Blender renders

[Source](TOUR-AND-RENDERS.ko.md) · English · [日本語](TOUR-AND-RENDERS.ja.md)

[Start with the README](../../README.md) · [Documentation index](../README.md). This archive preserves the topic notes and renders from the earlier README.

| All of Gyeongju | Hwangridan-gil and Daereungwon | Gyeongju Toll Plaza |
| --- | --- | --- |
| ![Blender aerial view of Gyeongju](../renders/gyeongju-overview.jpg) | ![Blender aerial view of Hwangridan-gil](../renders/gyeongju-hwangridan.jpg) | ![Blender aerial view of Gyeongju Toll Plaza](../renders/gyeongju-toll.jpg) |

- [101 sites and segments added or refined in the overnight work](NIGHT-LOCATION-INDEX-20261127.ko.md)
- [Detailed development log](../devlog/DEVLOG.ko.md) · [GPU instancing verification and before/after renders](../engineering/GPU-INSTANCING-PAIRED-FOREST.ko.md) · [Work plan](../devlog/milestones/PLAN.ko.md) · [Sources and regeneration](../data/SOURCES.ko.md)
- [Day/night facility gallery: 127 models or segments, 254 stills](FACILITY-DAY-NIGHT-GALLERY.ko.md) · [Building and apartment comparison data](../data/GYEONGJU-BUILDINGS-COVERAGE.ko.md)
- Latest optimization checks: [Forest instances and building intersections](../engineering/FOREST-GPU-CLEARANCE.ko.md) · [Free-flight wall and steep-slope clearance](../engineering/FLIGHT-CLEARANCE.ko.md) · [Place loading and Rust review](../engineering/WORLD-STREAM-AND-RUST.ko.md)
- Expressways 1, 20 and 65: [3D road surfaces, paint and guardrails](../transport/EXPRESSWAY-FURNITURE.ko.md) · Gyeongju City Hall: [Public parking, courtyard and brush lettering](../places/civic/GYEONGJU-CITYHALL-PUBLIC-SURROUNDINGS.ko.md)
- **Walk G / free flight F**: [Desktop and mobile controls and where walking is disabled](../guide/WALK-AND-FLIGHT.ko.md) · [Blender grass mesh and footstep response](../engineering/WALK-GRASS.ko.md)
- [World architecture, algorithms and building candidate review](../engineering/WORLD-ARCHITECTURE-AND-REVIEW.ko.md) · [Building comparison list by district](../data/building-review-by-district.json)
- Latest before/after renders and Blender projects: [Roof tiles at Donggung Palace and Wolji Pond](../places/heritage/DONGGUNG-WOLJI.ko.md) · [Daldongnae of Memories](../places/downtown/DALDONGNAE-EXTERIOR.ko.md) · [Current Gyeongju Station and Gyeongju Toll Plaza](../transport/GYEONGJU-TRANSPORT-PUBLIC-FRONTAGE.ko.md) · [Nogok Bridge on the Donghae Line](../transport/NOGOK-RAIL-BRIDGE.ko.md) · [Bomun Lake water and cameras](../places/bomun/BOMUN-WATER.ko.md)
- New exteriors in Hwangridan-gil and Oedong: [SkunkWorks](../places/downtown/SKUNKWORKS-HANOK-CAFE.ko.md) · [Café Neung and Hwangnam Tang](../places/downtown/CAFE-NEUNG-FRONTAGE.ko.md) · [Oedong building envelopes based on data](../places/civic/OEDONG-SEONGU-ENVELOPE.ko.md)
- [Place requests and feedback / Issues](https://github.com/hslcrb/gyeongju-digital-twin/issues/new/choose) · Contributing: [Korean](../../CONTRIBUTING.md) / [English](../../CONTRIBUTING.en.md) · Development log: [Korean](../devlog/DEVLOG.ko.md) / [English](../devlog/DEVLOG.en.md)

[![Night render of the Gyeongju Bird Park exterior](../renders/facility-portraits/gyeongju-birdpark-exterior-city-night.jpg)](FACILITY-DAY-NIGHT-GALLERY.ko.md)

| Gyeongju City Hall new wing and annex | Two Bomun towers | Hwangridan-gil streetscape |
| --- | --- | --- |
| [City Hall campus before/after renders](../places/civic/GYEONGJU-CITYHALL-CAMPUS.ko.md) | [Two towers: recessed and raised profiles](../places/bomun/BOMUN-TWO-TOWER-EXTERIORS.ko.md) | [Pocket park on Poseok-ro 1050beon-gil](../places/downtown/HWANGRIDAN-POCKET-STREETSCAPE.ko.md) |

- [Geunhwa Girls’ Middle School terrain before and after](../places/civic/GEUNHWA-GRADE.ko.md) · [Free-flight collision checks](../engineering/FREE-FLIGHT-SOLID-COLLISION.ko.md) · [Optional AA design and measurements](../engineering/SPATIAL-AA.ko.md). MSAA is the default; add ?aa=edge to the URL for edge enhancement.
- [One editable Blender file for six priority facilities](../../models/gyeongju-priority-landmarks.blend) · [Reopening check and scene index](../engineering/PRIORITY-LANDMARKS-BLENDER.ko.md)
- Regional master for editing: [One Gyeongju world](../../models/gyeongju-world.blend). See individual models and development logs for the latest local patches.
- Run `npm ci && npm test && npm run build`, then `npm run dev` to view locally. There is no separate runtime map server or external font or map API.
- The live address is `twin.gyeongju.rhee.life`. It is restricted by Cloudflare Access rather than publicly deployed.

Scope: citywide elevations and boundaries, all applicable roads and major rail lines in the public OSM snapshot, building outlines around Hwangridan-gil, and conceptual models and locations of selected landmarks. This is not a comprehensive reconstruction of existing buildings or interiors, a survey, traffic guidance, facility operating information, or a measurement of real roofs, signs or road widths.

- School exteriors: [Geunhwa Girls’ Middle School main building, Blender source, stills and verification](../places/civic/GEUNHWA-MIDDLE-EXTERIOR.ko.md).

- Explore in one coordinate system: [Blender commands to compose, regenerate and edit the continuous scene](../engineering/CONTINUOUS-WORLD.ko.md).

- More: [Gyeongju OSM roads, lane markings, lights and Blender source](../transport/ROADS.ko.md) · [Hwangridan-gil exteriors and Premium Dance Academy](../places/downtown/HWANGRIDAN-DAY-NIGHT.ko.md) · [Gyeongju forecasts, magic hour and 96 Blender skies](../engineering/GYEONGJU-SKY-ATLAS.ko.md) · [Street signs, signals and paving meshes](../transport/ROAD-STREETSCAPE.ko.md) · [Gyeongju satellite-derived forests and 204 peaks](../engineering/GYEONGJU-FORESTS.ko.md) · [Gyeongju World, Draken and boarding the Mugunghwa-ho](../places/bomun/GYEONGJU-WORLD.ko.md).

- At the Draken platform, choose **Mugunghwa-ho / KTX-Sancheon**. [How to add the Sancheon consist and Blender scene](../devlog/DEVLOG.ko.md#2026-11-26--드라켄에-ktx-산천-편성-추가).


## Blender renders

| Olive on Hwangridan-gil · daytime | Hwangnam Toad Restaurant · nighttime |
| --- | --- |
| [![Actual Blender render of Olive’s alley gate](../renders/street-olivee.jpg)](../places/downtown/HWANGRIDAN-DAY-NIGHT.ko.md#렌더-갤러리) | [![Actual Blender night render of the entrance with red bulbs](../renders/street-hwangnam-toad-night.jpg)](../places/downtown/HWANGRIDAN-DAY-NIGHT.ko.md#렌더-갤러리) |

[![Actual Blender comparison of 12 clear skies and 12 magic-hour skies](../renders/sky-atlas-clear-golden.jpg)](../engineering/GYEONGJU-SKY-ATLAS.ko.md#보고용-렌더-모아보기)

[Poseok-ro and Cheomseong-ro junction and street-sign render](../transport/ROAD-STREETSCAPE.ko.md) · [Full development log](../devlog/DEVLOG.ko.md)

[![Blender review render from the existing DSM showing continuous forest on Tohamsan’s west slope](../renders/gyeongju-woodland-v2-cycles.jpg)](../engineering/GYEONGJU-WOODLAND-AND-FLIGHT.ko.md)

[Second render and notes on forest continuity, lanes, Gampo waves and free flight](../engineering/GYEONGJU-WOODLAND-AND-FLIGHT.ko.md)

[![Blender aerial view of Bulguksa’s front stone terraces, Daeungjeon, Geungnakjeon and upper halls](../renders/bulguksa-overview.jpg)](../places/heritage/BULGUKSA.ko.md)

[Open the Bulguksa aerial view](https://twin.gyeongju.rhee.life/?place=bulguksa) · [Daeungjeon and two stone pagodas](https://twin.gyeongju.rhee.life/?place=bulguksa-court) · [Bulguksa references and verification renders](../places/heritage/BULGUKSA.ko.md) · [Editable Bulguksa Blender](../../models/bulguksa.blend)

[![Blender review render distinguishing mature crowns from low vegetation on Tohamsan](../renders/gyeongju-forest-tall-toham.jpg)](../engineering/GYEONGJU-FORESTS.ko.md)
[![Chromium verification comparing map-symbol removal and actual road geometry in Gampo](../renders/gampo-road-mesh-compare.jpg)](../transport/GAMPO-ROAD-MESH.ko.md)


### Gampo nature, Bulguksa revision 2 and leaf-mesh forests

[Show administrative boundaries](https://twin.gyeongju.rhee.life/?boundary=1&light=day) · [Oryu Goara Beach](https://twin.gyeongju.rhee.life/?place=gampo-oryu-beach&light=day) · [Jeonchon Pine Grove](https://twin.gyeongju.rhee.life/?place=gampo-jeonchon-beach&light=day) · [Najeong Fine Sand Beach](https://twin.gyeongju.rhee.life/?place=gampo-najeong-beach&light=day) · [One editable Blender file for this round](../../models/gyeongju-nature-edition.blend)

[![Bulguksa after a second pass on overlaps and materials](../renders/bulguksa-twin-pagodas-v2.jpg)](../places/heritage/BULGUKSA.ko.md)
[![Gampo’s Jeonchon pine grove and beach checked in Blender](../renders/gampo-nature-jeonchon.jpg)](../places/coast/GAMPO-NATURE.ko.md)
[![Actual leaf silhouette check](../renders/gyeongju-forest-leaf-sheet.jpg)](../engineering/GYEONGJU-FORESTS.ko.md)

### Gyeongju expressways and toll plazas

[Gyeongju Interchange on the Gyeongbu Expressway](https://twin.gyeongju.rhee.life/?place=expressway-gyeongju&light=day) · [East Gyeongju Interchange on the Donghae Expressway](https://twin.gyeongju.rhee.life/?place=expressway-donggyeongju&light=day) · [Northern Daegu–Pohang Expressway](https://twin.gyeongju.rhee.life/?place=expressway-daegupo-north&light=day) · [Gyeongju Toll Plaza](https://twin.gyeongju.rhee.life/?place=toll&light=day)

[Expressway map evidence and renders](../transport/GYEONGJU-EXPRESSWAYS.ko.md) · [Photos, maps and Blender sources for four toll plazas](../transport/GYEONGJU-TOLLS.ko.md) · [Optimization comparison in the same view](../engineering/STATIC-GLB-OPTIMIZATION.ko.md)

[![Actual Blender mesh comparison of four interchanges](../renders/gyeongju-express-interchanges.jpg)](../transport/GYEONGJU-EXPRESSWAYS.ko.md)
[![Blender exterior render based on the Gyeongju Toll Plaza opening materials](../renders/toll-exterior.jpg)](../transport/GYEONGJU-TOLLS.ko.md)

### Landmark improvements from the overnight work

[How to open the overnight Blender collections in one file](../engineering/NIGHT-BLENDER-MASTER.ko.md)

[Hwangseong Elementary School main building](../places/civic/HWANGSEONG-ELEMENTARY-EXTERIOR.ko.md) · [Bulguk Kindergarten](../places/civic/BULGUK-KINDERGARTEN-EXTERIOR.ko.md) · [Premium Dance Academy building](../places/civic/PREMIUM-DANCE-BUILDING.ko.md) · [Gyeongju National Museum](../places/civic/GYEONGJU-MUSEUM-EXTERIOR.ko.md) · [Silla Great Bell pavilion](../places/heritage/SILLA-GREAT-BELL.ko.md) · [Improved Gampo breakers](../places/coast/GAMPO-BREAKERS.ko.md)

[Overnight progress and verification](../devlog/milestones/NIGHT-PROGRESS-20261127.ko.md) · [First editable Blender collection](../../models/gyeongju-night-facilities-01.blend)

[![Blender exterior of the Silla Great Bell pavilion](../renders/silla-great-bell-exterior.jpg)](../places/heritage/SILLA-GREAT-BELL.ko.md)
[![Gyeongju National Museum exterior in Blender](../renders/gyeongju-museum-campus.jpg)](../places/civic/GYEONGJU-MUSEUM-EXTERIOR.ko.md)

[Current Gyeongju Station exterior](../transport/GYEONGJU-STATION-EXTERIOR.ko.md) · [Donggung Palace and Wolji Pond](../places/heritage/DONGGUNG-WOLJI.ko.md) · [Bunhwangsa brick-shaped stone pagoda](../places/heritage/BUNHWANGSA.ko.md) · [North side of Gyeongju Central Market](../places/downtown/GYEONGJU-CENTRAL-MARKET.ko.md) · [Gyerim woodland path](../places/downtown/GYERIM-WOODLAND.ko.md) · [Second editable Blender collection](../../models/gyeongju-night-facilities-02.blend)

| Donggung Palace and Wolji Pond · Blender Cycles | Current Gyeongju Station · Blender Cycles |
| --- | --- |
| [![Restored pavilion from Wolji’s water level](../renders/donggung-wolji-across-pond.jpg)](../places/heritage/DONGGUNG-WOLJI.ko.md) | [![Gyeongju Station’s glazed front and wave roof](../renders/gyeongju-station-exterior.jpg)](../transport/GYEONGJU-STATION-EXTERIOR.ko.md) |

[Daereungwon mounds and paths](../places/downtown/DAEREUNGWON-EXTERIOR.ko.md) · [Seokguram shelter](../places/heritage/SEOKGURAM-EXTERIOR.ko.md) · [Gwangajeong in Yangdong Village](../places/heritage/YANGDONG-GWANGAJEONG.ko.md) · [Gampo Port south breakwater lighthouse](../places/coast/GAMPO-SOUTH-BREAKWATER.ko.md) · [Daewangam, the Tomb of King Munmu](../places/coast/MUNMU-DAEWANGAM.ko.md) · [Third editable Blender collection](../../models/gyeongju-night-facilities-03.blend)

| Daereungwon · Blender Cycles | Daewangam, the Tomb of King Munmu · Blender Cycles |
| --- | --- |
| [![Daereungwon paths and mounds](../renders/daereungwon-exterior.jpg)](../places/downtown/DAEREUNGWON-EXTERIOR.ko.md) | [![Reefs and waves around Daewangam](../renders/munmu-daewangam.jpg)](../places/coast/MUNMU-DAEWANGAM.ko.md) |

[Gyeongju Arts Center](../places/civic/GYEONGJU-ARTS-CENTER-EXTERIOR.ko.md) · [Gyeongju City Hall main building](../places/civic/GYEONGJU-CITYHALL-EXTERIOR.ko.md) · [Hwarang Village exhibition hall](../places/civic/HWARANG-VILLAGE-HALL.ko.md) · [Two stone pagodas at Gameunsa Temple Site](../places/coast/GAMEUNSA-PAGODAS.ko.md) · [Jeonchon dragon caves](../places/coast/GAMPO-YONGGUL.ko.md) · [Fourth editable Blender collection](../../models/gyeongju-night-facilities-04.blend)

| Gyeongju Arts Center · Blender Cycles | Jeonchon Saryong Cave · Blender Cycles |
| --- | --- |
| [![Curved roof and fountain forecourt](../renders/gyeongju-arts-center-exterior.jpg)](../places/civic/GYEONGJU-ARTS-CENTER-EXTERIOR.ko.md) | [![Public exterior rock around Saryong Cave as seen from the sea](../renders/gampo-yonggul-saryong.jpg)](../places/coast/GAMPO-YONGGUL.ko.md) |

[Gyeongju Culture Hall 1918, the former downtown station](../transport/OLD-GYEONGJU-STATION-EXTERIOR.ko.md) · [Gyeongju Civic Stadium](../places/civic/GYEONGJU-CIVIC-STADIUM-EXTERIOR.ko.md) · [Bonghwangdae in Nodong-ri](../places/downtown/BONGHWANGDAE-EXTERIOR.ko.md) · [Yangnam fan-shaped columnar joints](../places/coast/YANGNAM-COLUMNAR-FAN.ko.md) · [Fifth Blender source](../../models/gyeongju-night-facilities-05.blend) · [Terrain composition CPU review](../engineering/WORLD-COMPOSITION-PERF.ko.md)

| Former downtown Gyeongju Station · Blender Cycles | Yangnam columnar joints · Blender Cycles |
| --- | --- |
| [![Former station used as a public cultural venue and its lawn plaza](../renders/old-gyeongju-station-exterior.jpg)](../transport/OLD-GYEONGJU-STATION-EXTERIOR.ko.md) | [![Yangnam shore where polygonal exposed rocks meet](../renders/yangnam-columnar-fan-cross-sections.jpg)](../places/coast/YANGNAM-COLUMNAR-FAN.ko.md) |

[Mulneoul Bridge](../places/bomun/BOMUN-MULNEOUL.ko.md) · [Gyeongju Donggungwon botanical garden](../places/bomun/BOMUN-DONGGUNGWON-EXTERIOR.ko.md) · [Bomun Lake floating stage](../places/bomun/BOMUN-STAGE-EXTERIOR.ko.md) · [Bomun Pavilion](../places/bomun/BOMUN-PAVILION-EXTERIOR.ko.md) · [Gyeongju Tower](../places/bomun/GYEONGJU-TOWER.ko.md) · [Sixth editable Blender source](../../models/gyeongju-night-facilities-06.blend) · [Full editable version including autumn at Bomun Pavilion](../../models/night06-full/README.md)

| Bomun Pavilion in spring · Blender Cycles | Mulneoul Bridge deck · Blender Cycles |
| --- | --- |
| [![Cherry branches reaching over the pond and Bomun Pavilion’s octagonal gazebo](../renders/bomun-pavilion-exterior-spring.jpg)](../places/bomun/BOMUN-PAVILION-EXTERIOR.ko.md) | [![Curved wood deck, white arches and teal glass railing](../renders/bomun-mulneoul-deck.jpg)](../places/bomun/BOMUN-MULNEOUL.ko.md) |

[Solgeo Art Museum](../places/bomun/SOLGEO-MUSEUM-EXTERIOR.ko.md) · [Hwangnyongsa History and Culture Center](../places/heritage/HWANGNYONG-HISTORY-CENTER.ko.md) · [Eastern Historic Area flower garden](../places/downtown/EAST-HISTORIC-GARDEN.ko.md) · [Wolseong Seokbinggo icehouse](../places/heritage/WOLSEONG-SEOKBINGGO.ko.md) · [Seventh Blender source](../../models/gyeongju-night-facilities-07.blend) · [Open the overnight work in one file](../engineering/NIGHT-BLENDER-MASTER.ko.md)

| Hwangnyongsa History and Culture Center · Blender Cycles | Spring flowers in the Eastern Historic Area · Blender Cycles |
| --- | --- |
| [![Low hanok eaves and teal glazing](../renders/hwangnyong-history-center-overview.jpg)](../places/heritage/HWANGNYONG-HISTORY-CENTER.ko.md) | [![Spring garden with mesh petals and curved paths](../renders/east-historic-garden-north.jpg)](../places/downtown/EAST-HISTORIC-GARDEN.ko.md) |

[Old and new Songdaemal lighthouses](../places/coast/SONGDAEMAL-LIGHTHOUSE-EXTERIOR.ko.md) · [Oryu Goara Beach coastal pines](../places/coast/ORYU-PINE-STRIPS.ko.md) · [Choi family house in Gyochon](../places/downtown/GYOCHON-CHOI-EXTERIOR.ko.md) · [Five Royal Tombs, Gyeongju](../places/heritage/OREUNG-EXTERIOR.ko.md) · [Round 8 Blender source](../../models/night08-full/README.md) · [Textured editable city](../engineering/BLENDER-TEXTURED-WORLD.ko.md)

| Two Songdaemal lighthouses · Blender Cycles | Coastal pines at Oryu Goara Beach · Blender Cycles |
| --- | --- |
| [![White cylindrical lighthouse and three-story pagoda-shaped lighthouse at Songdaemal](../renders/songdaemal-lighthouse-towers.jpg)](../places/coast/SONGDAEMAL-LIGHTHOUSE-EXTERIOR.ko.md) | [![Two staggered coastal pine stands behind Oryu Goara Beach](../renders/oryu-pine-canopy.jpg)](../places/coast/ORYU-PINE-STRIPS.ko.md) |

[Surviving foundation stones at Hwangnyongsa Temple Site](../places/heritage/HWANGNYONG-RUINS-EXTERIOR.ko.md) · [Dry sand and short grass at Najeong](../places/coast/NAJEONG-SAND-FRINGE.ko.md) · [Hwangseong Park pines and forked paths](../places/civic/HWANGSEONG-PARK-WOODLAND.ko.md) · [Gyeongju Express and Intercity Bus Terminals](../transport/GYEONGJU-BUS-TERMINALS-EXTERIOR.ko.md) · [Round 9 Blender source](../../models/gyeongju-night-facilities-09.blend)

| Hwangnyongsa Temple Site · Low surviving foundation stones | Hwangseong Park · Existing pine grove |
| --- | --- |
| [![Cycles exterior render of the surviving wooden pagoda and central hall sites](../renders/hwangnyong-ruins-layout.jpg)](../places/heritage/HWANGNYONG-RUINS-EXTERIOR.ko.md) | [![Cycles render of Hwangseong Park woods and paths](../renders/hwangseong-park-overview.jpg)](../places/civic/HWANGSEONG-PARK-WOODLAND.ko.md) |

[Gyeongju Tongiljeon](../places/heritage/TONGILJEON-EXTERIOR.ko.md) · [Hwabaek International Convention Center](../places/bomun/GYEONGJU-HICO-EXTERIOR.ko.md) · [Gampo Public Market](../places/coast/GAMPO-PUBLIC-MARKET.ko.md) · [Seocheon frontage at Heungmu Park](../places/downtown/SEOCHEON-LEFT-BANK.ko.md) · [Round 10 Blender source](../../models/gyeongju-night-facilities-10.blend)

| Tongiljeon · Central staircase and cloisters | HICO · Asymmetric roof and front metal fins |
| --- | --- |
| [![Actual Cycles render of Tongiljeon’s front](../renders/tongiljeon-facade.jpg)](../places/heritage/TONGILJEON-EXTERIOR.ko.md) | [![Actual Cycles render of HICO](../renders/gyeongju-hico-exterior-overview.jpg)](../places/bomun/GYEONGJU-HICO-EXTERIOR.ko.md) |

[Gyeongju Eupseong: Hyangilmun Gate and east wall](../places/downtown/GYEONGJU-EUPSEONG-EXTERIOR.ko.md) · [Gyeongju City Library main building](../places/civic/GYEONGJU-CITY-LIBRARY-EXTERIOR.ko.md) · [Coastal pines at Jeonchon Pine Grove Beach](../places/coast/JEONCHON-PINE-GROVE.ko.md) · [Real connection on southern Seocheon](../places/downtown/SEOCHEON-SOUTH-CORRIDOR.ko.md) · [Round 11 Blender source](../../models/night11-full/README.md)

| Hyangilmun Gate · Exterior Cycles | Gyeongju City Library · Main building Cycles |
| --- | --- |
| [![Restored Hyangilmun Gate and stone wall](../renders/gyeongju-eupseong-hyangilmun.jpg)](../places/downtown/GYEONGJU-EUPSEONG-EXTERIOR.ko.md) | [![Three tiled roofs and stone base of the existing library](../renders/gyeongju-city-library-exterior-facade.jpg)](../places/civic/GYEONGJU-CITY-LIBRARY-EXTERIOR.ko.md) |

[Five-story Stone Pagoda in Nawon-ri](../places/heritage/NAWON-FIVE-STORY-PAGODA.ko.md) · [Current Gyeongju Post Office exterior](../places/civic/GYEONGJU-POST-OFFICE-EXTERIOR.ko.md) · [Bae-dong Three Tombs and pines](../places/heritage/SAMNEUNG-EXTERIOR.ko.md) · [Igyeonjeong Pavilion and views of Daewangam](../places/coast/IGYEONDAE-PAVILION.ko.md) · [Round 12 Blender source](../../models/gyeongju-night-facilities-12.blend)

| Nawon-ri five-story stone pagoda · Actual Cycles | Daewangam beyond Igyeonjeong · Actual Cycles |
| --- | --- |
| [![Double base and five roof stones of the Nawon-ri pagoda](../renders/nawon-five-story-pagoda-face.jpg)](../places/heritage/NAWON-FIVE-STORY-PAGODA.ko.md) | [![Daewangam between Igyeonjeong’s pillars](../renders/igyeondae-pavilion-vista.jpg)](../places/coast/IGYEONDAE-PAVILION.ko.md) |

### Overnight round 13 · Royal tomb, west Bomun Lake, Hwangnyongwon and Geumjangdae

[Royal Tomb of King Taejong Muyeol and stele shelter](../places/heritage/MUYEOL-ROYAL-TOMB-EXTERIOR.ko.md) · [West Bomun Lake paths and woodland](../places/bomun/BOMUN-WEST-LAKESIDE.ko.md) · [Hwangnyongwon Jungdo Tower](../places/bomun/GYEONGJU-JUNGDO-TOWER-EXTERIOR.ko.md) · [Geumjangdae exterior and views](../places/heritage/GEUMJANGDAE-PAVILION.ko.md) · [Round 13 Blender source](../../models/gyeongju-night-facilities-13.blend)

| Jungdo Tower · Blender Cycles | West Bomun Lake · Actual Chromium |
| --- | --- |
| ![Hwangnyongwon Jungdo Tower](../renders/gyeongju-jungdo-tower-exterior-public-angle.jpg) | ![West Bomun Lake path in actual WebGL](../renders/bomun-woodland-browser-desktop.jpg) |

### Overnight round 14 · Bonggil Daewangam Beach, Sungdeokjeon, Silla History and Science Museum and Sorabol Cultural Hall

[Dry sand and gravel at Bonggil](../places/coast/BONGGIL-LANDWARD-SANDSCAPE.ko.md) · [Sungdeokjeon main hall next to the Five Tombs](../places/heritage/GYEONGJU-SUNGDEOKJEON-EXTERIOR.ko.md) · [Silla History and Science Museum front](../places/civic/SILLA-SCIENCE-MUSEUM.ko.md) · [Sorabol Cultural Hall exterior](../places/civic/SORABOL-CULTURAL-HALL-EXTERIOR.ko.md) · [Round 14 Blender source](../../models/gyeongju-night-facilities-14.blend) · [Scene-only view](../guide/QUIET-VIEW.ko.md)

| Sungdeokjeon main hall · Blender Cycles | Silla History and Science Museum stone façade · Blender Cycles |
| --- | --- |
| ![Overview of Sungdeokjeon main hall](../renders/gyeongju-sungdeokjeon-exterior-overview.jpg) | ![Public front of the Silla History and Science Museum](../renders/silla-science-museum-facade.jpg) |

### Overnight round 15 · Gyeongju Hyanggyo, Gwanseong Pine Grove Beach, Oksan Seowon and Hwangnam-dong offices

[Daeseongjeon at Gyeongju Hyanggyo](../places/heritage/HYANGGYO-DAESEONGJEON-EXTERIOR.ko.md) · [Gwanseong Pine Grove Beach sand and coastal pines](../places/coast/GWANSEONG-PINE-EDGE.ko.md) · [Oksan Seowon Yeollangmun and Mubyeollu](../places/heritage/GYEONGJU-OKSAN-SEOWON-EXTERIOR.ko.md) · [Hwangnam-dong Administrative Welfare Center](../places/downtown/HWANGNAM-CIVIC.ko.md) · [Round 15 Blender source](../../models/gyeongju-night-facilities-15.blend)

| Gwanseong Pine Grove Beach · Blender Cycles | Gyeongju Hyanggyo Daeseongjeon · Actual viewer |
| --- | --- |
| ![Gwanseong Pine Grove Beach sand and coastal pines](../renders/gwanseong-cycles-overview.jpg) | ![Daeseongjeon and the existing city](../renders/hyanggyo-daeseongjeon-browser.jpg) |

### Overnight round 16 · Haseo Jinri Beach, Bukseong-ro Learning and Family Center, Janghang-ri and Kim Yu-sin’s Tomb

[Dry shingle strip at Haseo Jinri Beach](../places/coast/HASEO-JINRI-SHINGLE.ko.md) · [Gyeongju Lifelong Learning and Family Center main building](../places/civic/LIFELONG-FAMILY-CENTER.ko.md) · [Western five-story stone pagoda at the Janghang-ri temple site](../places/coast/JANGHANG-WEST-PAGODA.ko.md) · [Kim Yu-sin’s Tomb exterior and guardian stones](../places/heritage/KIM-YUSIN-TOMB-EXTERIOR.ko.md) · [Round 16 Blender source](../../models/gyeongju-night-facilities-16.blend) · [Gyeongju world and editable sources in one file](../engineering/NIGHT-BLENDER-MASTER.ko.md)

| Dry shingle detail · Blender Cycles | Main building on Bukseong-ro · Actual viewer |
| --- | --- |
| ![Two renders of Haseo Jinri Beach](../renders/haseo-jinri-cycles-overview.jpg) | ![Gyeongju Lifelong Learning and Family Center main building](../renders/gyeongju-lifelong-family-browser.jpg) |

### Overnight round 17 · Cheongun-dong pagodas, Seongdong Market, Bird Park and outer Jeonchon Port

[East and west three-story stone pagodas in Cheongun-dong](../places/bomun/CHEONGUN-PAGODAS.ko.md) · [North-facing entrance on the west side of Seongdong Market](../places/downtown/SEONGDONG-MARKET-ENTRANCE.ko.md) · [Bird Park public exterior shell](../places/bomun/BIRD-PARK-EXTERIOR.ko.md) · [Rock outside Jeonchon Port](../places/coast/JEONCHON-OUTER-ROCK.ko.md) · [Round 17 Blender source](../../models/gyeongju-night-facilities-17.blend)

| East and west three-story stone pagodas · Cycles | North-facing arch on the west of Seongdong Market · Cycles |
| --- | --- |
| ![The two east and west Cheongun-dong stone pagodas](../renders/cheongun-pagodas-pair.jpg) | ![Arch matching the real signage at Seongdong Market](../renders/seongdong-market-front.jpg) |

### Overnight round 18 · Yongjangsagok, Hwangnam Bread, Dongguk WISE and the north shore of Bomun Lake

[Namsan Yongjangsagok three-story stone pagoda](../places/heritage/YONGJANG-PAGODA.ko.md) · [Hwangnam Bread flagship on Taejong-ro](../places/downtown/HWANGNAM-BREAD-MAIN-EXTERIOR.ko.md) · [Dongguk University WISE Centennial Hall](../places/civic/WISE-CENTENNIAL.ko.md) · [Bomun Lake north shore vegetation](../places/bomun/BOMUN-NORTH-VERGE.ko.md) · [Round 18 editable Blender source](../../models/gyeongju-night-facilities-18.blend)

| Yongjangsagok pagoda standing on bedrock · Cycles | Current front building of Hwangnam Bread’s flagship · Cycles |
| --- | --- |
| ![Exterior at Yongjangsagok](../renders/yongjang-pagoda-outcrop.jpg) | ![Existing storefront and signs of Hwangnam Bread](../renders/hwangnam-bread-public-front.jpg) |

### Overnight round 19 · Hyangdan gate, Hwangnam Sand, National Sports Center and Bomun Lake’s north shore

[Yangdong Hyangdan outer gate](../places/heritage/HYANGDAN-GATE.ko.md) · [Hwangnam Sand public frontage](../places/downtown/HWANGNAM-SAND-STOREFRONT.ko.md) · [Gyeongju National Sports Center](../places/civic/SPORTS-CENTER-EXTERIOR.ko.md) · [Original Bomun Lake surface registration before and after](../places/bomun/BOMUN-NORTH-SHORE.ko.md) · [Three cache comparison](../engineering/VIEWER-CHUNK-CACHE.ko.md) · [Round 19 Blender source](../../models/gyeongju-night-facilities-19.blend)

| Original water surface at north Bomun Lake · Actual WebGL comparison | Current Hwangnam Sand frontage · Blender Cycles |
| --- | --- |
| ![Existing water obscured by the local DEM and corrected seam](../renders/bomun-north-shore-browser-comparison.jpg) | ![Red brick frontage at 1074-2 Poseok-ro](../renders/hwangnam-sand-public-front.jpg) |

[Royal Tomb of King Wonseong](../places/heritage/WONSEONG-TOMB.ko.md) · [Songhwa Library in Chunghyo](../places/civic/SONGHWA-LIBRARY.ko.md) · [Ryomi on Poseok-ro](../places/downtown/RYOMI-HANOK-FRONT.ko.md) · [North Cheoksa rock](../places/coast/CHEOKSA-NORTH-ROCK.ko.md) · [Round 20 Blender source](../../models/gyeongju-night-facilities-20.blend)

[Sannae-myeon Administrative Welfare Center](../places/civic/SANNAE-OFFICE.ko.md) · [Oedong Public Market](../places/civic/OEDONG-MARKET.ko.md) · [Café Misil on Hwangridan-gil](../places/downtown/MISIL-CAFE-FRONTAGE.ko.md) · [Gampo Port Yongoreum Plaza](../places/coast/GAMPO-YONGOREUM-PLAZA.ko.md) · [Round 21 Blender source](../../models/gyeongju-night-facilities-21.blend)

[North Gyeongju Administrative Welfare Center in Angang](../places/civic/ANGANG-OFFICE.ko.md) · [Yangnam-myeon residents’ hall in Haseo-ri](../places/coast/YANGNAM-RESIDENTS-HALL.ko.md) · [Munhwa Stationery alley by Daereungwon](../places/downtown/MUNHWA-STATIONERY-FRONTAGE.ko.md) · [Actual tree crowns at Hwarang’s Hill](../places/civic/DANSEOK-HILL-WOOD.ko.md) · [Round 22 Blender source](../../models/gyeongju-night-facilities-22.blend)

[Gampo-eup Administrative Welfare Center](../places/coast/GAMPO-OFFICE.ko.md) · [Najeong campground information office](../places/coast/NAJEONG-CAMP-INFO.ko.md) · [Barada public exterior](../places/coast/GAMPO-BARADA-FRONTAGE.ko.md) · [Early summer Bukcheon slope](../places/downtown/BUKCHEON-FLOWER-VERGE.ko.md) · [Round 23 Blender source](../../models/gyeongju-night-facilities-23.blend)

[Verified white V-shaped members at Geunhwa Girls’ Middle School](../places/civic/GEUNHWA-MIDDLE-EXTERIOR.ko.md) · [Bulguksa terrain seam comparison](../places/heritage/BULGUKSA-TERRAIN-SEAM.ko.md) · [Hwangnam Jjondeugi relief sign](../places/downtown/HWANGNAM-JJONDEUGI-SIGN.ko.md) · [Actual Gangbyeon-ro road markings from imagery](../transport/TERMINAL-GANGBYEON-CROSSING.ko.md) · [Round 24 Blender source](../../models/gyeongju-night-facilities-24.blend)

### Bulguk Kindergarten southwest windows, Wooyang Museum and Johangsan scenic woodland

![Public exterior shell of the Wooyang Museum in Bomun](../renders/wooyang-museum-front-cycles.jpg)

[Bulguk Kindergarten southwest source](../places/civic/BULGUK-KINDERGARTEN-EXTERIOR.ko.md) · [Cheonbuk Community Center road comparison](../places/civic/CHEONBUK-COMMUNITY.ko.md) · [Stone and metal roofing at Wooyang Museum](../places/bomun/WOOYANG-MUSEUM-EXTERIOR.ko.md) · [Same roots and individual leaves on Johangsan](../places/heritage/TOHAM-WOODY-SLOPE.ko.md) · [Round 25 Blender](../../models/gyeongju-night-facilities-25.blend)

[The same night’s sky changing with the Gyeongju forecast](../engineering/GYEONGJU-SKY-ATLAS.ko.md#같은-밤의-안개비눈을-구분하기) · [Actual Blender comparison](../../models/gyeongju-night-optical-lab.blend)

**Schools, academy and Gampo together:** [Blender for Hwangseong Elementary, Bulguk Kindergarten, Premium Dance Academy and Gampo](../../models/gyeongju-schools-gampo.blend) · [City and all authoring originals assembled in one file](../engineering/NIGHT-BLENDER-MASTER.ko.md)
