# 원화로 도로 시설: 길로 기록된 횡단보도와 보행로 볼라드

## 어떤 누락을 고쳤는가

기존 광역 도로 굽기는 `highway=crossing` **노드**와 도색 태그를 읽는다. 그러나 OSM에서는 길과 길을 연결하는 **way** 자체를 횡단보도로 기록할 수도 있다. 그 way에 분명히 제브라가 기록되어 있어도, 대응하는 노드에 태그가 붙지 않은 경우에는 도색에서 빠졌다. 단순히 도로의 종류, 폭 또는 `lanes=4`만 보고 흰 선을 더 그리는 대신, 이 빠지는 유형을 따로 읽고 실제 Blender 노면과 대조했다.

2026년 11월 27일★의 [OSM 지도 API 도심 범위](https://api.openstreetmap.org/api/0.6/map?bbox=129.1980000,35.8270000,129.2260000,35.8450000)에는 관련 way 13개, 횡단 노드 20개, 볼라드 노드 9개가 있다. `crossing:markings=yes` 6개는 모양이 불명확하므로 제브라로 만들지 않았다. `footway=crossing` 및 `crossing:markings=zebra`가 함께 있는 나머지 7개 중, 아래 3개가 실제 도로 포장 검수도 통과했다.

| 공개 근거 | 연결한 차량 도로 | 그린 줄 |
| --- | --- | ---: |
| [way 539994236](https://www.openstreetmap.org/way/539994236) | 원화로의 양쪽 연결 구간 | 11 |
| [way 539994237](https://www.openstreetmap.org/way/539994237) | 원화로 한 구간 | 7 |
| [way 539994240](https://www.openstreetmap.org/way/539994240) | 원화로의 4차로 표기 구간 | 14 |
| [node 903876985](https://www.openstreetmap.org/node/903876985) | [보행 전용 자갈길 42437238](https://www.openstreetmap.org/way/42437238) | 고정 볼라드 1개 |

횡단보도의 **위치/유형** 및 보행로 볼라드의 **위치/고정 여부**는 공개 지도에 근거한다. 길에 실제로 칠한 줄의 개수·너비·간격 또는 금속 시설의 색·재질·치수는 현장 도면이나 측량으로 확인하지 않았다. 굽기 치수는 줄 0.40m·피치 0.86m·직교 방향 약 3.05m의 편집용 표현이고, 시설의 몸통이 0.77m 높이인 것도 근사다. 표지와 도색을 실제 교통안전 판단·차량 주행의 기준으로 사용하지 않는다.

## 원본과 실제 노면의 대조

1. **원본 추출.** 같은 위도·경도 원점으로 환산했다. 원본 XML SHA-256은 `265d6e5d4dd4e99d42014e8948a59e7e0148a1d9d8b134288b8a10111f33f370`이다. 필요한 way·node 번호, 링크와 태그를 [공개 근거 JSON](../../data/tagged-road-features.osm.odbl.json)에 보존했다. 새 앱과 Blender는 실시간 API 조회를 하지 않는다.
2. **현재 Blender 도로에 붙임.** 현행 [중앙 도로 GLB](../../assets/road-network-central.glb) `7f6e98440fdeb6695ec8efd99f39da890936935a577ddef39116c8ea410aec4c`를 GLTFLoader로 해독한다. 차도와 횡단 way가 공유하는 원본 노드를 찾고, 도로 중심선의 접선과 실제 횡단 way의 꺾임으로 각 줄을 배향한다. 차량 노면과 결과 표면을 각각 레이로 검사해 떠 있는 줄, 섬을 가로지르는 줄, 지형 또는 보도가 접점보다 튀어나오는 줄을 만들지 않는다. 실제 교통 상태가 아니라 두 공개 자료의 모델상 교차를 확인한 것이다.
3. **중복과 모호함 거절.** [539994242](https://www.openstreetmap.org/way/539994242), [539994243](https://www.openstreetmap.org/way/539994243)은 근접 명시적 도색 노드 때문에 새로 그리지 않았다. [539994238](https://www.openstreetmap.org/way/539994238)은 여러 방향의 중앙 안전지대를 꺾어 지나가는 것으로 단순 스트립 논리를 적용하지 않았고, [539994241](https://www.openstreetmap.org/way/539994241)은 계획한 줄 21개 중 전체 접점이 실제 아스팔트에 일치한 것이 14개뿐이라 전체를 보류했다. 볼라드 8개는 고정 근거, 공개 보행로 대응, 또는 차도 밖 받침 중 하나가 부족해 넣지 않았다.
4. **형상과 배치.** 흰 줄을 길게 쌓은 판 대신 현재 노면 위의 얇은 폐쇄 입체 메시로 낸다. 첫 비교 렌더에서 노면에서 0.02m 떠 있는 줄이 그늘을 만들었기에 기하를 다시 굽고, 밑면을 원래 포장 안으로 0.004m 묻히며 윗면을 0.010m만 띄웠다. 노면, 차선, 포장 재질, 타일, 지형, 가로 시설 기존 파일은 덮어쓰지 않는다. 별개 보행로 위 고정 볼라드는 받침·몸통·띠를 나눠 제작했다. 시설의 낮은 받침도 기존 보행로 메시에 묻어 둔다.
5. **운영 배치 조건.** 실제 다섯 도로 타일과 기존 도색 `road-detail.glb`가 모두 준비되고, 현재 중앙 타일 바이트 SHA와 새 Blender 메타데이터가 맞아야 공개한다. 활성 기존 횡단보도 삼각형의 투영과 0.75m 확장한 신규 범위를 대조한다. 겹치는 신규 횡단보도는 그 하나만 숨기고, 기존 도색과 노면은 그대로 둔다. 누락이나 해시 변경에선 신설 레이어를 전체 숨긴다. 이 수정은 다른 타일의 미확인 노면 보강, 다른 차선 수정, 도로 조명 대거 설치가 아니다.

## 검수

- 원본 제브라 7곳 → 3곳·32줄, 위치를 확인한 고정 볼라드 1개. 총 768개 적합 표본에서 같은 포장 지지 여부를 확인해 대응에 현행 타일의 삼각형 번호를 남겼다.
- Meshopt 실출력에서 실제 정점 3,216개를 다시 포장에 쏴 비교했다. 파일은 23,088 B이며 사진, 외부 글꼴·텍스처 요청이 없다. Blender 재개봉에서 닫힌 메시 6개·삼각형 3,220개를 확인했다.
- 모델 생성·원본 누락·교체 및 중복에서 선택적 원복을 시험했다. 이 환경에는 실제 도색 전체 및 세 광역 타일 원본이 없어서 **운영 자산 전부를 불러오는 중복 검수는 로컬 완료가 아니다.** 기존 전체 파일이 있는 곳에서 아래 테스트가 실제 GLB에 같은 조건을 적용한다. 로컬 Vite 빌드는 통과했지만 파일이 없어 해당 웹 레이어는 비공개 상태로 유지하는 설정이다.
- 아래 두 장은 동일한 원화로 호스트의 실제 아스팔트·보행로 조각 위에서 신설 기하만 켜고 끈 **Blender Cycles 비교 렌더**다. 색상 제시용 배경과 조명은 같은 중립 조건이다. 기존 전체 도색 파일이 없는 조건이므로 운영 장면·실제 길거리 사진·도로 설계도가 아니다.

| 전 | 후 |
| --- | --- |
| ![기존 원화로 노면과 횡단 경로](../renders/wonhwa-tagged-road-before.jpg) | ![같은 노면에 명시적 제브라 태그의 모델 도색](../renders/wonhwa-tagged-road-after.jpg) |

## 파일과 재생성

[Blender 편집 원본](../../models/tagged-road-features.blend) · [웹 GLB](../../assets/tagged-road-features.glb) · [포장 접점 및 보류 근거](../../data/tagged-road-features.fit.json)

    # 새 OSM XML을 snapshot에 쓰면 소스 변경 검토와 원본 해시 갱신이 필요하다.
    python scripts/extract-wonhwa-tagged-road-features.py source.osm data/tagged-road-features.osm.odbl.json
    node scripts/fit-wonhwa-tagged-road-features.mjs data/tagged-road-features.osm.odbl.json assets/road-network-central.glb data/tagged-road-features.fit.json
    blender -b --python-exit-code 1 --python scripts/build-wonhwa-tagged-road-features.py -- data/tagged-road-features.fit.json out/tagged-roads
    node_modules/.bin/gltfpack -i out/tagged-roads/tagged-road-features-raw.glb -o assets/tagged-road-features.glb -c -kn -km -ke -vpf -vp 20
    blender -b --python-exit-code 1 --python scripts/verify-wonhwa-tagged-road-features.blender.py -- out/tagged-roads/tagged-road-features.blend
    node --test tests/tagged-road-features.test.mjs
    # all five road-network tiles + road-detail present only:
    TAGGED_ROAD_REQUIRE_FULL=1 node --test tests/tagged-road-features.test.mjs

지도 정보: [© OpenStreetMap contributors / ODbL](https://www.openstreetmap.org/copyright).
