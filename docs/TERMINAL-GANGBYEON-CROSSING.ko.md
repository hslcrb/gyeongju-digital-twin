# 시외터미널 남쪽 강변로: 기존 노면에 붙는 흰색 도색

## 확인 범위

경주시외버스터미널 정문에서 조금 남쪽에 있는 **강변로 횡단 위치 한 곳**(WGS84 35.8392691°N, 129.2021248°E)의 일부 흰 줄을 보강했다. 서천교·태종로 사거리 전체를 새로 놓지 않았고, 고속터미널과 시외터미널의 두 기존 외관을 수정하지 않았다. 횡단 위치나 접근을 새로 만들거나 교통 방향·차로·신호·안전 조건을 판단하는 데이터가 아니다.

| 확인 자료 | 사용 근거 |
|---|---|
| [OSM 횡단 노드 10831436517의 전체 이력](https://www.openstreetmap.org/node/10831436517/history)와 [횡단 보행 웨이 1164614198](https://www.openstreetmap.org/way/1164614198) | 2023년에 표시된 현 위치, 횡단 연결, 웨이의 `crossing:markings=yes`. 정확한 도색 패턴은 이 태그만으로 가정하지 않았다. © OpenStreetMap contributors, ODbL. |
| [Esri World Imagery z19 실제 영상](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206169/450308) 및 [동일 위치 z19 촬영 정보](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/9/query?f=pjson&geometry=129.202125,35.839273&geometryType=esriGeometryPoint&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=OBJECTID,SRC_DATE,SRC_RES,SRC_ACC,SRC_DESC,NICE_DESC,MinMapLevel,MaxMapLevel&returnGeometry=false) | 메타데이터 5395182, 원촬영 2024-02-10, GE01 원해상도 0.46m 및 명시 정확도 5m. 줄의 상대 위치·폭과 각도는 항공 판독 근사이며 오늘의 재도색을 반영한다는 뜻이 아니다. 원영상은 배포 모델·텍스처에 포함하지 않았다. |
| [경주시 2022년 시외버스터미널 주변 공공디자인 기록](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&parm_bod_uid=243716&step=258) | 터미널 및 주변 보행로의 위치와 정비 맥락. 이 사진만으로 이 횡단의 도색 수나 치수를 추정하지 않았다. |
| 기존 지역 DSM, `city-detail.glb`, 실제 중앙도로 타일, 도로 스트리트스케이프·포석로 도색·두 터미널 외관 | 정확한 호스트 표면과 충돌을 독립 GLB raycast로 측정했다. `road-detail` 생성기는 **노드 자체**에 횡단 도색 태그가 있을 때만 횡단 표시를 만들며 이 노드 이력에는 해당 태그가 없다. 전체 배포 도로 네트워크에서 이 위치는 4km 구역 중앙 타일 `-1,0` 내부다. |

## 지오메트리와 예외

1. 2024년 항공에서 줄의 양 끝과 방향을 읽은 흰 띠 후보 28개를 독립적으로 표시했다. 아래가 차량·그늘로 가려진 곳은 유추해서 완성하지 않았다. 실제 중앙 아스팔트와 도심 대체 아스팔트 양쪽에 완전히 닿는 후보를 고른 뒤, 각 상단의 기존 보도가 덮을 1개를 더 제외했다. 최종 **흰 띠 16개, 29.4716㎡**만 추가했다. 중앙부의 원래 빈틈을 새 아스팔트나 보행로로 메우지 않았다.
2. 각 흰 띠를 원 도로의 삼각형과 교차 분할하고, 접합면에서 더 높은 실제 표면이 있을 경우 이를 제거했다. 좌표는 원 아스팔트 바로 위 10mm의 렌더용 간격이다. 452개 실제 레이에서 설계 간격 오차 최대 0.0044mm, 기타 기존 표면 포함 겹침 간격 7.50–10.00mm. 수치는 모델의 재현성 검수이지 도로 실측 정밀도가 아니다. 페인트 외에는 새 메시를 내보내지 않는다.
3. 다섯 기존 도로 타일이 모두 적재되고 실제 중앙 GLB 바이트 해시가 `7f6e98440fdeb6695ec8efd99f39da890936935a577ddef39116c8ea410aec4c`일 때만 네트워크 버전을 표시한다. 원래 앱이 도심 대체 도로를 쓰는 경우도 **실제로 읽은** `city-detail.glb`가 검수 해시 `d845fc685b6bf06a3ec2df9a5eab2fa169f8995ec5c7f8da2d2ee12883a16486`와 완전히 같은 경우에만 대체 버전을 표시한다. 둘이 섞여 보이지 않는다. 불일치나 바이트 확인 실패 시 새 도색만 숨긴다. 배포 브랜치의 city-detail가 위 해시와 다르면 해당 대체 상태에서는 새 도색이 나타나지 않는 것이 정상이다.
4. 기존 길의 위치·포장·단면·차로 수·터미널·서천·차량·신호·횡단 동선은 유지된다. 여전히 영상과 원 노면 양쪽에서 확인하지 못한 일부 표시의 공백이 남으며, 빠진 부분을 새로 채워 만든 검증 없는 횡단보도는 포함하지 않았다.

## 파일과 재현

- `assets/terminal-crossing-paint.glb`: 두 대체 높이의 흰 띠만 담은 Meshopt. `models/terminal-crossing-paint.blend`: 띠마다 분리된 편집 객체와 기존 표면 검수 컬렉션. 검수용 도로·지형·건물은 Blender 문맥에만 있으며 GLB에 포함되지 않는다.
- 실제 Cycles 1120×720 `models/terminal-crossing-{overview,surface}.jpg`. 실제 Chromium WebGL `models/terminal-crossing-web-{network,mobile,close,city}.jpg`. Node 3/3, TypeScript·Vite 성공. Chromium 10/10에는 770px/390px, 근접, 정확 대체 도심, 원 도로 없이 숨김, 두 기존 터미널, 페인트 실패, **바이트가 달라진 중앙/도심 각 로드시 도색만 숨김** 및 전역 복귀가 포함된다. 로컬 미러에 없는 먼 세 도로 타일은 QA의 활성 상태를 재현하는 빈 파일이며 실제 중앙 도로는 원본을 썼다. 빈 타일을 납품하지 않는다. `TERMINAL_ORIGINALS`으로 확인한 정확 도심 원본도 지정해 452개 테스트를 재현할 수 있다. 개발 중 도로 바이트가 변경되면 원 도로·부속 표시를 먼저 검증하고 지형을 바꾸지 말고 이 산출물을 재생성한다.
- `data/terminal-crossing-paint.odbl.json`은 OSM 교차 확인 및 항공에서 읽은 위치·지원/제외 후보를 기록한다. 생성 도구 순서: `scripts/extract-terminal-surfaces.mjs`(원 GLB), `scripts/select-terminal-paint.py`(현재 도로·도심 실제 파일 SHA 포함), Blender `scripts/build-terminal-paint.py`, `scripts/pack-terminal-paint.mjs`, `scripts/meta-terminal-paint.py`. Shapely를 쓸 수 있는 Blender Python 경로를 `BLENDER_VENDOR`로 지정한다.
