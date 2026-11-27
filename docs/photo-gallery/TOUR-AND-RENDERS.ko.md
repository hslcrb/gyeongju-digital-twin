# 장면 기록과 Blender 렌더

[처음이라면 README](../../README.md) · [문서 전체 길잡이](../README.md). 아래는 이전 README에 있던 주제별 설명과 렌더를 보존한 아카이브입니다.

| 경주시 전역 | 황리단길 · 대릉원 | 경주 요금소 |
| --- | --- | --- |
| ![경주시 전역 Blender 조감](../renders/gyeongju-overview.jpg) | ![황리단길 Blender 조감](../renders/gyeongju-hwangridan.jpg) | ![경주 요금소 Blender 조감](../renders/gyeongju-toll.jpg) |

- [야간에 추가하거나 보강한 101곳·구간](NIGHT-LOCATION-INDEX-20261127.ko.md)
- [상세 개발기](../devlog/DEVLOG.ko.md) · [GPU 인스턴싱 검증·전후 렌더](../engineering/GPU-INSTANCING-PAIRED-FOREST.ko.md) · [작업 계획](../devlog/milestones/PLAN.ko.md) · [출처와 재생성](../data/SOURCES.ko.md)
- [시설 낮·밤 렌더 갤러리: 127개 모델·구간, 254컷](FACILITY-DAY-NIGHT-GALLERY.ko.md) · [건물/공동주택 대조 자료](../data/GYEONGJU-BUILDINGS-COVERAGE.ko.md)
- 최신 최적화 검수: [숲 인스턴스·건물 간섭](../engineering/FOREST-GPU-CLEARANCE.ko.md) · [자유비행 외벽·급경사](../engineering/FLIGHT-CLEARANCE.ko.md) · [장소 로딩·Rust 검토](../engineering/WORLD-STREAM-AND-RUST.ko.md)
- 고속국도 1·20·65: [입체 노면·도색·가드레일 검수](../transport/EXPRESSWAY-FURNITURE.ko.md) · 경주시청: [공영주차장·마당·붓글씨](../places/civic/GYEONGJU-CITYHALL-PUBLIC-SURROUNDINGS.ko.md)
- **보행 G / 자유비행 F**: [PC·모바일 조작과 보행 제외 조건](../guide/WALK-AND-FLIGHT.ko.md) · [Blender 풀 메시와 발걸음 반응](../engineering/WALK-GRASS.ko.md)
- [월드 아키텍처·알고리즘·건물 후보 검수](../engineering/WORLD-ARCHITECTURE-AND-REVIEW.ko.md) · [구역별 건물 대조 목록](../data/building-review-by-district.json)
- 최신 전후 렌더와 Blender: [동궁과 월지 기와](../places/heritage/DONGGUNG-WOLJI.ko.md) · [추억의 달동네](../places/downtown/DALDONGNAE-EXTERIOR.ko.md) · [현 경주역·경주요금소](../transport/GYEONGJU-TRANSPORT-PUBLIC-FRONTAGE.ko.md) · [동해선 노곡교](../transport/NOGOK-RAIL-BRIDGE.ko.md) · [보문호 수면·카메라](../places/bomun/BOMUN-WATER.ko.md)
- 황리단길·외동 새 외관: [스컹크웍스](../places/downtown/SKUNKWORKS-HANOK-CAFE.ko.md) · [카페 능·황남탕](../places/downtown/CAFE-NEUNG-FRONTAGE.ko.md) · [외동 데이터 기반 건물 외곽](../places/civic/OEDONG-SEONGU-ENVELOPE.ko.md)
- [장소 구현 요청·의견 / Issues](https://github.com/hslcrb/gyeongju-digital-twin/issues/new/choose) · 기여 안내: [한국어](../../CONTRIBUTING.md) / [English](../../CONTRIBUTING.en.md) · 개발기: [한국어](../devlog/DEVLOG.ko.md) / [English](../devlog/DEVLOG.en.md)

[![경주 버드파크 외관의 야간 모델 렌더](../renders/facility-portraits/gyeongju-birdpark-exterior-city-night.jpg)](FACILITY-DAY-NIGHT-GALLERY.ko.md)

| 경주시청 신관·별관 | 보문 두 타워 | 황리단길 조경 |
| --- | --- | --- |
| [청사군 전후 렌더](../places/civic/GYEONGJU-CITYHALL-CAMPUS.ko.md) | [음각·양각 두 타워](../places/bomun/BOMUN-TWO-TOWER-EXTERIORS.ko.md) | [포석로1050번길 쌈지공원](../places/downtown/HWANGRIDAN-POCKET-STREETSCAPE.ko.md) |

- [근화여중 지형 전후](../places/civic/GEUNHWA-GRADE.ko.md) · [자유비행 충돌 검증](../engineering/FREE-FLIGHT-SOLID-COLLISION.ko.md) · [선택형 AA 설계도·실측](../engineering/SPATIAL-AA.ko.md), 기본 MSAA, 에지 보강은 주소의 ?aa=edge.
- [우선 시설 6곳 편집 Blender 한 파일](../../models/gyeongju-priority-landmarks.blend) · [재개봉 검사 및 씬 색인](../engineering/PRIORITY-LANDMARKS-BLENDER.ko.md)
- 광역 기준 편집 원본: [경주시 단일 월드](../../models/gyeongju-world.blend). 최신 개별 패치는 개별 모델·개발기에서 확인한다.
- `npm ci && npm test && npm run build` 후 `npm run dev`로 로컬에서 볼 수 있다. 별도의 런타임 지도 서버나 외부 폰트·지도 API는 없다.
- 운영 주소는 `twin.gyeongju.rhee.life`. 공개 배포가 아닌 Cloudflare Access 제한 운영을 기준으로 한다.

범위: 시 전체의 표고와 경계, 공개 OSM 스냅샷의 적용 대상 도로 전부와 주요 철도, 황리단길 주변 외곽, 일부 대표 시설의 개념 모델 및 위치. 실제 건물 및 실내 전수 재현, 측량, 교통 안내, 시설 운영 정보, 실제 지붕·표지·도로 폭의 실측을 뜻하지 않는다.

- 교육시설 외관: [근화여중 본관 Blender 원본·스틸·검증 기록](../places/civic/GEUNHWA-MIDDLE-EXTERIOR.ko.md).

- 한 좌표계에서 탐색: [연속 장면의 합성, 재생성 및 편집용 Blender 명령](../engineering/CONTINUOUS-WORLD.ko.md).

- 추가 자료: [경주시 OSM 도로·차선·조명과 Blender 원본](../transport/ROADS.ko.md) · [황리단길 외관·프리미엄댄스학원](../places/downtown/HWANGRIDAN-DAY-NIGHT.ko.md) · [경주 예보·매직아워·96종 Blender 하늘](../engineering/GYEONGJU-SKY-ATLAS.ko.md) · [도로명판·신호등·포장 메시](../transport/ROAD-STREETSCAPE.ko.md) · [경주시 위성 산림·204개 봉우리](../engineering/GYEONGJU-FORESTS.ko.md) · [경주월드·드라켄과 무궁화호 탑승](../places/bomun/GYEONGJU-WORLD.ko.md).

- 드라켄 승강장에서는 **무궁화호 / KTX-산천**을 선택할 수 있다. [산천 편성과 Blender 장면 추가 방법](../devlog/DEVLOG.ko.md#2026-11-26--드라켄에-ktx-산천-편성-추가).


## Blender 렌더

| 황리단길 올리브 · 낮 | 황남 두꺼비식당 · 밤 |
| --- | --- |
| [![올리브 골목문의 실제 Blender 렌더](../renders/street-olivee.jpg)](../places/downtown/HWANGRIDAN-DAY-NIGHT.ko.md#렌더-갤러리) | [![붉은 전구 입구의 실제 Blender 야간 렌더](../renders/street-hwangnam-toad-night.jpg)](../places/downtown/HWANGRIDAN-DAY-NIGHT.ko.md#렌더-갤러리) |

[![맑은 하늘과 매직아워 각 12종의 실제 Blender 비교표](../renders/sky-atlas-clear-golden.jpg)](../engineering/GYEONGJU-SKY-ATLAS.ko.md#보고용-렌더-모아보기)

[포석로·첨성로 교차로와 도로명판 렌더](../transport/ROAD-STREETSCAPE.ko.md) · [전체 개발기](../devlog/DEVLOG.ko.md)

[![숲이 이어지는 토함산 서사면을 기존 DSM에서 렌더링한 Blender 검수 이미지](../renders/gyeongju-woodland-v2-cycles.jpg)](../engineering/GYEONGJU-WOODLAND-AND-FLIGHT.ko.md)

[숲 연속성·차선·감포 파도·자유비행 2차 렌더와 설명](../engineering/GYEONGJU-WOODLAND-AND-FLIGHT.ko.md)

[![불국사 전면 석축, 대웅전·극락전과 상단 전각의 Blender 조감](../renders/bulguksa-overview.jpg)](../places/heritage/BULGUKSA.ko.md)

[불국사 조감 열기](https://twin.gyeongju.rhee.life/?place=bulguksa) · [대웅전과 두 석탑](https://twin.gyeongju.rhee.life/?place=bulguksa-court) · [불국사 자료·검수 렌더](../places/heritage/BULGUKSA.ko.md) · [편집용 불국사 Blender](../../models/bulguksa.blend)

[![토함산의 성목 수관과 작은 식생을 구분한 Blender 검수 렌더](../renders/gyeongju-forest-tall-toham.jpg)](../engineering/GYEONGJU-FORESTS.ko.md)
[![감포의 지도 기호 제거와 실제 도로를 비교한 Chromium 검수 장면](../renders/gampo-road-mesh-compare.jpg)](../transport/GAMPO-ROAD-MESH.ko.md)


### 감포 자연과 2차 불국사, 잎 기반 숲

[행정 경계 켜서 보기](https://twin.gyeongju.rhee.life/?boundary=1&light=day) · [오류고아라해변](https://twin.gyeongju.rhee.life/?place=gampo-oryu-beach&light=day) · [전촌솔밭](https://twin.gyeongju.rhee.life/?place=gampo-jeonchon-beach&light=day) · [나정고운모래](https://twin.gyeongju.rhee.life/?place=gampo-najeong-beach&light=day) · [이번 회차의 편집용 Blender 한 파일](../../models/gyeongju-nature-edition.blend)

[![겹침과 재질을 다시 검수한 불국사](../renders/bulguksa-twin-pagodas-v2.jpg)](../places/heritage/BULGUKSA.ko.md)
[![Blender에서 검수한 감포 전촌 솔밭과 해변](../renders/gampo-nature-jeonchon.jpg)](../places/coast/GAMPO-NATURE.ko.md)
[![실제 잎 실루엣 검사](../renders/gyeongju-forest-leaf-sheet.jpg)](../engineering/GYEONGJU-FORESTS.ko.md)

### 경주시 고속도로와 요금소

[경부고속도로 경주 나들목](https://twin.gyeongju.rhee.life/?place=expressway-gyeongju&light=day) · [동해고속도로 동경주 나들목](https://twin.gyeongju.rhee.life/?place=expressway-donggyeongju&light=day) · [북부 대구포항고속도로](https://twin.gyeongju.rhee.life/?place=expressway-daegupo-north&light=day) · [경주 요금소](https://twin.gyeongju.rhee.life/?place=toll&light=day)

[고속도로의 지도 근거와 렌더](../transport/GYEONGJU-EXPRESSWAYS.ko.md) · [네 요금소의 사진·지도·Blender 원본](../transport/GYEONGJU-TOLLS.ko.md) · [같은 화면의 최적화 비교](../engineering/STATIC-GLB-OPTIMIZATION.ko.md)

[![네 나들목의 Blender 실제 메시 비교](../renders/gyeongju-express-interchanges.jpg)](../transport/GYEONGJU-EXPRESSWAYS.ko.md)
[![경주 요금소 개통 자료 기반 외관의 Blender 렌더](../renders/toll-exterior.jpg)](../transport/GYEONGJU-TOLLS.ko.md)

### 주요 시설 야간 보강

[야간 Blender 저작 묶음을 한 파일로 여는 방법](../engineering/NIGHT-BLENDER-MASTER.ko.md)

[황성초 본관](../places/civic/HWANGSEONG-ELEMENTARY-EXTERIOR.ko.md) · [불국유치원](../places/civic/BULGUK-KINDERGARTEN-EXTERIOR.ko.md) · [프리미엄댄스학원 건물](../places/civic/PREMIUM-DANCE-BUILDING.ko.md) · [국립경주박물관](../places/civic/GYEONGJU-MUSEUM-EXTERIOR.ko.md) · [신라대종 종각](../places/heritage/SILLA-GREAT-BELL.ko.md) · [감포 쇄파 개선](../places/coast/GAMPO-BREAKERS.ko.md)

[야간 진행표와 검증](../devlog/milestones/NIGHT-PROGRESS-20261127.ko.md) · [첫 회차 편집용 Blender](../../models/gyeongju-night-facilities-01.blend)

[![신라대종 종각 Blender 외관](../renders/silla-great-bell-exterior.jpg)](../places/heritage/SILLA-GREAT-BELL.ko.md)
[![Blender에서 본 국립경주박물관 외부](../renders/gyeongju-museum-campus.jpg)](../places/civic/GYEONGJU-MUSEUM-EXTERIOR.ko.md)

[현 경주역 외관](../transport/GYEONGJU-STATION-EXTERIOR.ko.md) · [동궁과 월지](../places/heritage/DONGGUNG-WOLJI.ko.md) · [분황사 모전석탑](../places/heritage/BUNHWANGSA.ko.md) · [경주 중앙시장 북편](../places/downtown/GYEONGJU-CENTRAL-MARKET.ko.md) · [계림 숲길](../places/downtown/GYERIM-WOODLAND.ko.md) · [두 번째 편집용 Blender 묶음](../../models/gyeongju-night-facilities-02.blend)

| 동궁과 월지 · Blender Cycles | 현 경주역 · Blender Cycles |
| --- | --- |
| [![월지 수면에서 본 복원 누각](../renders/donggung-wolji-across-pond.jpg)](../places/heritage/DONGGUNG-WOLJI.ko.md) | [![경주역 유리 전면과 파형 지붕](../renders/gyeongju-station-exterior.jpg)](../transport/GYEONGJU-STATION-EXTERIOR.ko.md) |

[대릉원 봉분과 탐방로](../places/downtown/DAEREUNGWON-EXTERIOR.ko.md) · [석굴암 보호각](../places/heritage/SEOKGURAM-EXTERIOR.ko.md) · [양동마을 관가정](../places/heritage/YANGDONG-GWANGAJEONG.ko.md) · [감포항 남방파제등대](../places/coast/GAMPO-SOUTH-BREAKWATER.ko.md) · [문무대왕릉 대왕암](../places/coast/MUNMU-DAEWANGAM.ko.md) · [세 번째 편집용 Blender 묶음](../../models/gyeongju-night-facilities-03.blend)

| 대릉원 · Blender Cycles | 문무대왕릉 대왕암 · Blender Cycles |
| --- | --- |
| [![대릉원 산책로와 봉분](../renders/daereungwon-exterior.jpg)](../places/downtown/DAEREUNGWON-EXTERIOR.ko.md) | [![대왕암 주변의 암초와 파도](../renders/munmu-daewangam.jpg)](../places/coast/MUNMU-DAEWANGAM.ko.md) |

[경주예술의전당](../places/civic/GYEONGJU-ARTS-CENTER-EXTERIOR.ko.md) · [경주시청 본관](../places/civic/GYEONGJU-CITYHALL-EXTERIOR.ko.md) · [화랑마을 화랑전시관](../places/civic/HWARANG-VILLAGE-HALL.ko.md) · [감은사지 두 석탑](../places/coast/GAMEUNSA-PAGODAS.ko.md) · [전촌 용굴](../places/coast/GAMPO-YONGGUL.ko.md) · [네 번째 편집용 Blender 묶음](../../models/gyeongju-night-facilities-04.blend)

| 경주예술의전당 · Blender Cycles | 전촌 사룡굴 · Blender Cycles |
| --- | --- |
| [![곡선 지붕과 분수 앞마당](../renders/gyeongju-arts-center-exterior.jpg)](../places/civic/GYEONGJU-ARTS-CENTER-EXTERIOR.ko.md) | [![바다에서 보이는 사룡굴의 공개 외부 암반](../renders/gampo-yonggul-saryong.jpg)](../places/coast/GAMPO-YONGGUL.ko.md) |

[경주문화관1918 · 옛 도심역](../transport/OLD-GYEONGJU-STATION-EXTERIOR.ko.md) · [경주시민운동장](../places/civic/GYEONGJU-CIVIC-STADIUM-EXTERIOR.ko.md) · [노동리 봉황대](../places/downtown/BONGHWANGDAE-EXTERIOR.ko.md) · [양남 부채꼴 주상절리](../places/coast/YANGNAM-COLUMNAR-FAN.ko.md) · [다섯 번째 Blender 원본](../../models/gyeongju-night-facilities-05.blend) · [지형 합성 CPU 검수](../engineering/WORLD-COMPOSITION-PERF.ko.md)

| 옛 도심 경주역 · Blender Cycles | 양남 주상절리 · Blender Cycles |
| --- | --- |
| [![공개 문화관으로 쓰는 옛 역사와 잔디광장](../renders/old-gyeongju-station-exterior.jpg)](../transport/OLD-GYEONGJU-STATION-EXTERIOR.ko.md) | [![다각 노출암이 만나는 양남 해안](../renders/yangnam-columnar-fan-cross-sections.jpg)](../places/coast/YANGNAM-COLUMNAR-FAN.ko.md) |

[물너울교](../places/bomun/BOMUN-MULNEOUL.ko.md) · [경주동궁원 식물원](../places/bomun/BOMUN-DONGGUNGWON-EXTERIOR.ko.md) · [보문호수상공연장](../places/bomun/BOMUN-STAGE-EXTERIOR.ko.md) · [보문정](../places/bomun/BOMUN-PAVILION-EXTERIOR.ko.md) · [경주타워](../places/bomun/GYEONGJU-TOWER.ko.md) · [여섯 번째 Blender 편집 원본](../../models/gyeongju-night-facilities-06.blend) · [보문정 가을까지 포함한 전체 편집본](../../models/night06-full/README.md)

| 보문정 봄 · Blender Cycles | 물너울교 데크 · Blender Cycles |
| --- | --- |
| [![보문정 연못에 닿는 벚나무 가지와 팔각 정자](../renders/bomun-pavilion-exterior-spring.jpg)](../places/bomun/BOMUN-PAVILION-EXTERIOR.ko.md) | [![곡선 나무 데크, 하얀 아치와 청록 유리 난간](../renders/bomun-mulneoul-deck.jpg)](../places/bomun/BOMUN-MULNEOUL.ko.md) |

[솔거미술관](../places/bomun/SOLGEO-MUSEUM-EXTERIOR.ko.md) · [황룡사 역사문화관](../places/heritage/HWANGNYONG-HISTORY-CENTER.ko.md) · [동부사적지 꽃단지](../places/downtown/EAST-HISTORIC-GARDEN.ko.md) · [월성 석빙고](../places/heritage/WOLSEONG-SEOKBINGGO.ko.md) · [일곱 번째 Blender 원본](../../models/gyeongju-night-facilities-07.blend) · [밤사이 작업을 한 파일로 열기](../engineering/NIGHT-BLENDER-MASTER.ko.md)

| 황룡사 역사문화관 · Blender Cycles | 동부사적지 봄꽃 · Blender Cycles |
| --- | --- |
| [![낮은 한옥 처마와 청록 유리 외장](../renders/hwangnyong-history-center-overview.jpg)](../places/heritage/HWANGNYONG-HISTORY-CENTER.ko.md) | [![메시 꽃잎과 곡선 산책로의 봄 정원](../renders/east-historic-garden-north.jpg)](../places/downtown/EAST-HISTORIC-GARDEN.ko.md) |

[송대말 구·신등대](../places/coast/SONGDAEMAL-LIGHTHOUSE-EXTERIOR.ko.md) · [오류고아라해변 해송](../places/coast/ORYU-PINE-STRIPS.ko.md) · [교촌 최부자댁](../places/downtown/GYOCHON-CHOI-EXTERIOR.ko.md) · [경주 오릉](../places/heritage/OREUNG-EXTERIOR.ko.md) · [8회차 Blender 원본](../../models/night08-full/README.md) · [텍스처가 있는 도시 편집본](../engineering/BLENDER-TEXTURED-WORLD.ko.md)

| 송대말 두 등대 · Blender Cycles | 오류고아라해변 해송 · Blender Cycles |
| --- | --- |
| [![송대말의 백색 원통 및 삼층석탑형 등대](../renders/songdaemal-lighthouse-towers.jpg)](../places/coast/SONGDAEMAL-LIGHTHOUSE-EXTERIOR.ko.md) | [![오류고아라해변 뒤 두 비정렬 해송 숲](../renders/oryu-pine-canopy.jpg)](../places/coast/ORYU-PINE-STRIPS.ko.md) |

[황룡사지 현존 초석](../places/heritage/HWANGNYONG-RUINS-EXTERIOR.ko.md) · [나정의 마른 모래와 잔풀](../places/coast/NAJEONG-SAND-FRINGE.ko.md) · [황성공원 솔숲과 갈림길](../places/civic/HWANGSEONG-PARK-WOODLAND.ko.md) · [경주 고속·시외버스터미널](../transport/GYEONGJU-BUS-TERMINALS-EXTERIOR.ko.md) · [9회차 Blender 원본](../../models/gyeongju-night-facilities-09.blend)

| 황룡사지 · 낮게 남은 초석 | 황성공원 · 기존 솔숲 |
| --- | --- |
| [![현존 목탑지와 중금당지 외부의 Cycles 렌더](../renders/hwangnyong-ruins-layout.jpg)](../places/heritage/HWANGNYONG-RUINS-EXTERIOR.ko.md) | [![황성공원 숲과 길의 Cycles 렌더](../renders/hwangseong-park-overview.jpg)](../places/civic/HWANGSEONG-PARK-WOODLAND.ko.md) |

[경주 통일전](../places/heritage/TONGILJEON-EXTERIOR.ko.md) · [경주화백컨벤션센터](../places/bomun/GYEONGJU-HICO-EXTERIOR.ko.md) · [감포공설시장](../places/coast/GAMPO-PUBLIC-MARKET.ko.md) · [서천 흥무공원 전면](../places/downtown/SEOCHEON-LEFT-BANK.ko.md) · [10회차 Blender 원본](../../models/gyeongju-night-facilities-10.blend)

| 통일전 · 중앙 계단과 회랑 | HICO · 비대칭 지붕과 정면 금속 핀 |
| --- | --- |
| [![통일전 실제 Cycles 정면](../renders/tongiljeon-facade.jpg)](../places/heritage/TONGILJEON-EXTERIOR.ko.md) | [![경주화백컨벤션센터 실제 Cycles](../renders/gyeongju-hico-exterior-overview.jpg)](../places/bomun/GYEONGJU-HICO-EXTERIOR.ko.md) |

[경주읍성 향일문·동성벽](../places/downtown/GYEONGJU-EUPSEONG-EXTERIOR.ko.md) · [경주시립도서관 본관](../places/civic/GYEONGJU-CITY-LIBRARY-EXTERIOR.ko.md) · [전촌솔밭해변의 해송](../places/coast/JEONCHON-PINE-GROVE.ko.md) · [서천 남쪽 실제 연결](../places/downtown/SEOCHEON-SOUTH-CORRIDOR.ko.md) · [11회차 Blender 원본](../../models/night11-full/README.md)

| 향일문 · 외부 Cycles | 경주시립도서관 · 본관 Cycles |
| --- | --- |
| [![복원 향일문과 돌담](../renders/gyeongju-eupseong-hyangilmun.jpg)](../places/downtown/GYEONGJU-EUPSEONG-EXTERIOR.ko.md) | [![현존 도서관의 세 기와지붕과 돌기단](../renders/gyeongju-city-library-exterior-facade.jpg)](../places/civic/GYEONGJU-CITY-LIBRARY-EXTERIOR.ko.md) |

[나원리 오층석탑](../places/heritage/NAWON-FIVE-STORY-PAGODA.ko.md) · [현 경주우체국 외관](../places/civic/GYEONGJU-POST-OFFICE-EXTERIOR.ko.md) · [배동 삼릉과 솔숲](../places/heritage/SAMNEUNG-EXTERIOR.ko.md) · [이견정과 대왕암 조망](../places/coast/IGYEONDAE-PAVILION.ko.md) · [12회차 Blender 원본](../../models/gyeongju-night-facilities-12.blend)

| 나원리 오층석탑 · 실제 Cycles | 이견정 너머 대왕암 · 실제 Cycles |
| --- | --- |
| [![나원리 오층석탑 이중 기단과 다섯 층 지붕돌](../renders/nawon-five-story-pagoda-face.jpg)](../places/heritage/NAWON-FIVE-STORY-PAGODA.ko.md) | [![이견정 기둥 사이로 보는 대왕암](../renders/igyeondae-pavilion-vista.jpg)](../places/coast/IGYEONDAE-PAVILION.ko.md) |

### 야간 13회차 · 왕릉, 보문호 서쪽, 황룡원과 금장대

[태종무열왕릉과 비각](../places/heritage/MUYEOL-ROYAL-TOMB-EXTERIOR.ko.md) · [보문호 서쪽 호반길과 숲](../places/bomun/BOMUN-WEST-LAKESIDE.ko.md) · [황룡원 중도타워](../places/bomun/GYEONGJU-JUNGDO-TOWER-EXTERIOR.ko.md) · [금장대 외관과 조망](../places/heritage/GEUMJANGDAE-PAVILION.ko.md) · [13회차 Blender 원본](../../models/gyeongju-night-facilities-13.blend)

| 중도타워 · Blender Cycles | 보문호 서쪽 · 실제 Chromium |
| --- | --- |
| ![황룡원 중도타워](../renders/gyeongju-jungdo-tower-exterior-public-angle.jpg) | ![실제 WebGL로 본 보문호 서쪽 길](../renders/bomun-woodland-browser-desktop.jpg) |

### 야간 14회차 · 봉길대왕암해변, 숭덕전, 신라역사과학관과 서라벌문화회관

[봉길 마른 모래와 자갈](../places/coast/BONGGIL-LANDWARD-SANDSCAPE.ko.md) · [오릉 옆 숭덕전 본전](../places/heritage/GYEONGJU-SUNGDEOKJEON-EXTERIOR.ko.md) · [신라역사과학관 정면](../places/civic/SILLA-SCIENCE-MUSEUM.ko.md) · [서라벌문화회관 외관](../places/civic/SORABOL-CULTURAL-HALL-EXTERIOR.ko.md) · [14회차 Blender 원본](../../models/gyeongju-night-facilities-14.blend) · [장면만 보기](../guide/QUIET-VIEW.ko.md)

| 숭덕전 본전 · Blender Cycles | 신라역사과학관 석조 입면 · Blender Cycles |
| --- | --- |
| ![숭덕전 본전 전경](../renders/gyeongju-sungdeokjeon-exterior-overview.jpg) | ![신라역사과학관 공개 정면](../renders/silla-science-museum-facade.jpg) |

### 야간 15회차 · 경주향교, 관성솔밭해변, 옥산서원과 황남동 청사

[경주향교 대성전](../places/heritage/HYANGGYO-DAESEONGJEON-EXTERIOR.ko.md) · [관성솔밭해변 모래·해송](../places/coast/GWANSEONG-PINE-EDGE.ko.md) · [옥산서원 역락문·무변루](../places/heritage/GYEONGJU-OKSAN-SEOWON-EXTERIOR.ko.md) · [황남동행정복지센터](../places/downtown/HWANGNAM-CIVIC.ko.md) · [15회차 Blender 원본](../../models/gyeongju-night-facilities-15.blend)

| 관성솔밭해변 · Blender Cycles | 경주향교 대성전 · 실제 뷰어 |
| --- | --- |
| ![관성솔밭해변 모래와 해송](../renders/gwanseong-cycles-overview.jpg) | ![대성전과 현존 도시](../renders/hyanggyo-daeseongjeon-browser.jpg) |

### 야간 16회차 · 하서 진리해변, 북성로 학습가족관, 장항리와 김유신묘

[하서 진리해변의 마른 몽돌 띠](../places/coast/HASEO-JINRI-SHINGLE.ko.md) · [경주시평생학습가족관 본관](../places/civic/LIFELONG-FAMILY-CENTER.ko.md) · [장항리사지 서 오층석탑](../places/coast/JANGHANG-WEST-PAGODA.ko.md) · [김유신묘 외부와 호석](../places/heritage/KIM-YUSIN-TOMB-EXTERIOR.ko.md) · [16회차 Blender 원본](../../models/gyeongju-night-facilities-16.blend) · [경주시 월드와 편집 원본을 한 파일로](../engineering/NIGHT-BLENDER-MASTER.ko.md)

| 마른 몽돌 상세 · Blender Cycles | 북성로 본관 · 실제 뷰어 |
| --- | --- |
| ![하서 진리해변의 두 렌더](../renders/haseo-jinri-cycles-overview.jpg) | ![경주시평생학습가족관 본관](../renders/gyeongju-lifelong-family-browser.jpg) |

### 야간 17회차 · 천군동 석탑, 성동시장, 버드파크, 전촌항 바깥

[천군동 동·서 삼층석탑](../places/bomun/CHEONGUN-PAGODAS.ko.md) · [성동시장 서편 북향 입구](../places/downtown/SEONGDONG-MARKET-ENTRANCE.ko.md) · [버드파크 공개 외피](../places/bomun/BIRD-PARK-EXTERIOR.ko.md) · [전촌항 바깥 암반](../places/coast/JEONCHON-OUTER-ROCK.ko.md) · [17회차 Blender 원본](../../models/gyeongju-night-facilities-17.blend)

| 동·서 삼층석탑 · Cycles | 성동시장 서편 북향 아치 · Cycles |
| --- | --- |
| ![천군동 동서 석탑 둘](../renders/cheongun-pagodas-pair.jpg) | ![성동시장 실물 표지를 맞춘 아치](../renders/seongdong-market-front.jpg) |

### 야간 18회차 · 용장사곡, 황남빵 본점, 동국대 WISE와 보문호 북안

[남산 용장사곡 삼층석탑](../places/heritage/YONGJANG-PAGODA.ko.md) · [태종로 황남빵 본점](../places/downtown/HWANGNAM-BREAD-MAIN-EXTERIOR.ko.md) · [동국대 WISE 100주년기념관](../places/civic/WISE-CENTENNIAL.ko.md) · [보문호 북안 식생](../places/bomun/BOMUN-NORTH-VERGE.ko.md) · [18회차 Blender 편집 원본](../../models/gyeongju-night-facilities-18.blend)

| 용장사곡 암반 위의 서 있는 탑 · Cycles | 황남빵 본점의 현재 앞동 · Cycles |
| --- | --- |
| ![용장사곡 지방 외부](../renders/yongjang-pagoda-outcrop.jpg) | ![황남빵 현존 외피와 간판](../renders/hwangnam-bread-public-front.jpg) |

### 야간 19회차 · 향단 대문, 황남샌드, 국민체육센터, 보문호 북안

[양동 향단 바깥대문](../places/heritage/HYANGDAN-GATE.ko.md) · [황남샌드 공개 정면](../places/downtown/HWANGNAM-SAND-STOREFRONT.ko.md) · [경주국민체육센터](../places/civic/SPORTS-CENTER-EXTERIOR.ko.md) · [보문호 원 수면 정합 전후](../places/bomun/BOMUN-NORTH-SHORE.ko.md) · [Three 캐시 비교](../engineering/VIEWER-CHUNK-CACHE.ko.md) · [19회차 Blender 원본](../../models/gyeongju-night-facilities-19.blend)

| 보문호 북안 원 수면 · 실제 WebGL 전후 비교 | 황남샌드 현재 정면 · Blender Cycles |
| --- | --- |
| ![기존 수면의 지역 DEM 가림과 접합 보정](../renders/bomun-north-shore-browser-comparison.jpg) | ![포석로 1074-2 붉은 벽돌 정면](../renders/hwangnam-sand-public-front.jpg) |

[원성왕릉](../places/heritage/WONSEONG-TOMB.ko.md) · [충효 송화도서관](../places/civic/SONGHWA-LIBRARY.ko.md) · [포석로 료미](../places/downtown/RYOMI-HANOK-FRONT.ko.md) · [척사 북쪽 암반](../places/coast/CHEOKSA-NORTH-ROCK.ko.md) · [20회차 Blender 원본](../../models/gyeongju-night-facilities-20.blend)

[산내면행정복지센터](../places/civic/SANNAE-OFFICE.ko.md) · [외동공설시장](../places/civic/OEDONG-MARKET.ko.md) · [황리단길 카페 미실](../places/downtown/MISIL-CAFE-FRONTAGE.ko.md) · [감포항 용오름광장](../places/coast/GAMPO-YONGOREUM-PLAZA.ko.md) · [21회차 Blender 원본](../../models/gyeongju-night-facilities-21.blend)

[안강 북경주행정복지센터](../places/civic/ANGANG-OFFICE.ko.md) · [하서리 양남면주민회관](../places/coast/YANGNAM-RESIDENTS-HALL.ko.md) · [대릉원 옆 문화문구 골목](../places/downtown/MUNHWA-STATIONERY-FRONTAGE.ko.md) · [화랑의 언덕 실제 수관](../places/civic/DANSEOK-HILL-WOOD.ko.md) · [22회차 Blender 원본](../../models/gyeongju-night-facilities-22.blend)

[감포읍행정복지센터](../places/coast/GAMPO-OFFICE.ko.md) · [나정 캠핑장 안내실](../places/coast/NAJEONG-CAMP-INFO.ko.md) · [바라다 공개 외관](../places/coast/GAMPO-BARADA-FRONTAGE.ko.md) · [북천 초여름 비탈](../places/downtown/BUKCHEON-FLOWER-VERGE.ko.md) · [23회차 Blender 원본](../../models/gyeongju-night-facilities-23.blend)

[근화여중의 확인한 흰 V자 부재](../places/civic/GEUNHWA-MIDDLE-EXTERIOR.ko.md) · [불국사 지표 이음 비교](../places/heritage/BULGUKSA-TERRAIN-SEAM.ko.md) · [황남쫀드기 입체 현판](../places/downtown/HWANGNAM-JJONDEUGI-SIGN.ko.md) · [강변로 실제 항공 도색](../transport/TERMINAL-GANGBYEON-CROSSING.ko.md) · [24회차 Blender 원본](../../models/gyeongju-night-facilities-24.blend)

### 불국유치원 서남쪽 창, 우양미술관, 조항산 수목경관숲

![보문의 우양미술관 공개 외피](../renders/wooyang-museum-front-cycles.jpg)

[불국유치원 서남쪽 원본](../places/civic/BULGUK-KINDERGARTEN-EXTERIOR.ko.md) · [천북커뮤니티센터 도로 대조](../places/civic/CHEONBUK-COMMUNITY.ko.md) · [우양미술관의 돌과 금속 지붕](../places/bomun/WOOYANG-MUSEUM-EXTERIOR.ko.md) · [조항산의 같은 뿌리와 낱잎](../places/heritage/TOHAM-WOODY-SLOPE.ko.md) · [25회차 Blender](../../models/gyeongju-night-facilities-25.blend)

[경주 예보에 따라 달라지는 같은 밤의 하늘](../engineering/GYEONGJU-SKY-ATLAS.ko.md#같은-밤의-안개비눈을-구분하기) · [실제 비교 Blender](../../models/gyeongju-night-optical-lab.blend)

**학교·학원·감포를 한 번에:** [황성초·불국유치원·프리미엄댄스학원·감포 Blender](../../models/gyeongju-schools-gampo.blend) · [도시와 전체 저작 원본 한 파일 조립](../engineering/NIGHT-BLENDER-MASTER.ko.md)
