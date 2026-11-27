# 근화여중 본관 후면의 직사각형 지형 경계

## 화면 위치를 확인한 근거
두 번째 신고 이미지와 실제 배포 본관 메시를 대조했다. 크림색의 길고 평평한 면, 양 끝의 적벽돌, 흰색 이중 지붕, 전면 벽기둥이 지붕 너머로 보이는 배열, 두 옥상 돌출부가 일치한다. 장면은 황성초가 아니라 **근화여중 본관의 후면**이다. 이 모델은 공개 사진을 바탕으로 만든 전면 중심 모델이므로, 창호를 포함한 후면 실물 전체를 검증한 것으로 해석하지 않는다. 이번 작업에서 건물과 돌출부는 변경하지 않았다.

기준은 `7ffe39132eff3176be2b6512c3a65c0fce721d4b`이다. 기존 지형 컷은 E 1,333~1,517m/N 4,295~4,424m인데, 근화여중 GLB에 들어 있는 지면은 100×28m의 작은 평판과 전면 테라스뿐이다. 실제 배포 광역 DSM에서 E 1,384와 1,470m (N 4,393m)의 고도는 76.67m와 103.51m였다. 기존 전면 평판 표면은 약 91.61m다. 절개 안 N 4,400m, 4,410m, 4,423m, 4,296m에서 본관 모델에 지면이 아예 없다. 일부 다른 레이어가 뒤에서 보이더라도 광역 지면과 제대로 이어지지 않는다. 수치는 프로젝트의 가상 높이이며 측량값이 아니다.

## 지면 보수 모델
- 건물 메시와 배치, 기존 전면 평판을 그대로 두었다. 광역 지형을 잘라내는 곳에는 E 1,310~1,530m/N 4,265~4,450m를 채우는 새로운 Blender 메시 하나만 추가한다. 좌표는 월드의 E/N, 앱 X/Z 지형 범위는 `[1.310,-4.450,1.530,-4.265]`이며, 셰이더 컷은 서브픽셀 틈을 막기 위해 네 변 안쪽으로 각각 0.25m 물린다.
- 실제 배포 지형의 삼각형으로부터 새 절개부의 경계 높이, 정점색, 광역 정점 법선을 맞췄다. 건물에 닿는 지형은 기존 91.61m 전면 평판 바로 아래로 이어 붙이고, 건물과 보호 도로에서 멀어질수록 광역 지형과 단계적으로 섞는다. 지형 메시 4,799정점/9,320면. 포장, 도색, 시설물 또는 건물은 한 개도 새로 덧씌우지 않는다.
- OSM의 [근화여자중학교·근화여자고등학교 진입로 1238003411](https://www.openstreetmap.org/way/1238003411), [원화로 1165014312](https://www.openstreetmap.org/way/1165014312), [근화여고육교 958368684](https://www.openstreetmap.org/way/958368684)를 별도로 분류했다. 진입로와 간선, 입체 보행로의 보호 폭은 각각 7m, 15m, 8m다. 이 값은 지형 수정 금지 폭이지 실제 차도 폭이 아니다.
- 광역 접합부 80점 및 OSM 진입로 중심선 160점 모두 종전 광역 지형과 최대 0.000036 가상 m 편차였다. 기존 사각 절개에서 빈 점들도 지형에 닿는 것을 확인했다. 학교·지역 입력의 정확한 GLB를 브라우저에서 수치·시각으로 검증했다.

## 배포 결정
**수정본은 지형 후보이며 도로를 포함한 전체 운영 환경에서 아직 승인되지 않았다.** 기준 버전 동북 도로 타일의 Git blob은 `af62a8815646c45190eaf9b4d9ba340e48c6d905`인데, 이 체크아웃에는 실제 바이너리가 없다. 중앙·남서 타일을 개별 확인했으나 해당 접근로의 진짜 삼각형은 없었다. 대체 테스트 타일과 OSM 중심선은 실제 동북 도로 포장의 대체 근거로 사용하지 않았다. 런타임 적용 전 `scripts/geunhwa-grade-road-readiness.mjs`로 정확한 동북 타일을 대조한다. 실제 포장 표본이 최소 20점이고, 검증 불가 점과 신규 피복이 없고, 기존 광역 지형과의 차가 0.20 가상 m 이하여야 적용한다. 입력 누락, 파일 변경 또는 포장 충돌은 자동 실패다. 가까운 다른 위치의 도로/지형에는 적용하지 않는다.

| 수정 전 | 검증용 수정안 |
|---|---|
| ![근화여중 후면 기존](renders/geunhwa-grade-web-980-before.jpg) | ![지면 수정 후](renders/geunhwa-grade-web-980-after.jpg) |
| [모바일 기존](renders/geunhwa-grade-web-390-before.jpg) | [모바일 수정안](renders/geunhwa-grade-web-390-after.jpg) |
| [Blender 기존](renders/geunhwa-grade-blender-before.jpg) | [Blender 수정안](renders/geunhwa-grade-blender-after.jpg) |

같은 검토 카메라에서 학교와 실제 광역 지형을 격리한 렌더다. 기존 사진과 같은 학교의 후면을 볼 수 있다. 기존 렌더의 밝은 하늘색은 지형이 없어 배경이 드러난 부분이며, 숲과 주변 개별 레이어를 전부 불러오는 사이트에서는 주변 표면이 배경을 일부 가린다. 수정 후 렌더 역시 정확한 실제 동북 도로 타일이나 전체 숲을 포함한 배포 결과가 아니다.

## 재현
1. `node scripts/audit-geunhwa-ground.mjs /path/to/baseline-repo`로 실제 기준 지형과 근화여중 원본을 대조한다.
2. [OSM 입력](../data/geunhwa-grade-context.odbl.json)을 사용한다. 원본이 필요하면 파일 안의 OSM API 주소로 지도를 내려받고 `python scripts/collect-geunhwa-grade-context.py original.osm context.json`으로 준비한다. © OpenStreetMap contributors, ODbL 1.0.
3. `node scripts/extract-geunhwa-published-terrain.mjs <기준-gyeongju.glb> /tmp/renderer.json`을 실행한다. 이어 `blender -b --python scripts/regrade-geunhwa-ground.py -- data/geunhwa-grade-context.odbl.json /tmp/renderer.json /tmp/geunhwa-grade`로 Blender와 GLB를 만들 수 있다. Blender Python의 Shapely 2.1 이상이 필요하다.
4. `GEUNHWA_FIXTURE_ASSETS=/path/to/baseline-assets node --test tests/geunhwa-road-grade.test.mjs`. 브라우저 확인은 `scripts/geunhwa-web-proof` 폴더에서 지역·학교 원본 및 수정 지형 GLB를 제공하는 Vite 서버를 실행하고, `CHROMIUM_BIN=/path/to/chromium PROOF_URL=http://localhost:5192/ node scripts/geunhwa-web-proof/run-browser.cjs`로 캡처한다.
5. `node scripts/unpack-proof-meshopt.mjs <기존 근화여중 GLB> /tmp/school.glb`는 Blender 검토용 무압축 복제본만 만든다. `blender -b --python scripts/render-geunhwa-grade-proof.py -- after /tmp/school.glb assets/geunhwa-continuous-grade.glb /tmp/renderer.json after.jpg` 또는 `before`로 비교 렌더를 만든다.
