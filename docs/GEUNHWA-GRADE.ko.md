# 근화여중 본관 후면의 직사각형 지형 경계

## 화면 위치를 확인한 근거
두 번째 신고 이미지와 실제 배포 본관 메시를 대조했다. 크림색의 길고 평평한 면, 양 끝의 적벽돌, 흰색 이중 지붕, 전면 벽기둥이 지붕 너머로 보이는 배열, 두 옥상 돌출부가 일치한다. 장면은 황성초가 아니라 **근화여중 본관의 후면**이다. 이 모델은 공개 사진을 바탕으로 만든 전면 중심 모델이므로, 창호를 포함한 후면 실물 전체를 검증한 것으로 해석하지 않는다. 이번 작업에서 건물과 돌출부는 변경하지 않았다.

기준은 `7ffe39132eff3176be2b6512c3a65c0fce721d4b`이다. 기존 지형 컷은 E 1,333~1,517m/N 4,295~4,424m인데, 근화여중 GLB에 들어 있는 지면은 100×28m의 작은 평판과 전면 테라스뿐이다. 실제 배포 광역 DSM에서 E 1,384와 1,470m (N 4,393m)의 고도는 76.67m와 103.51m였다. 기존 전면 평판 표면은 약 91.61m다. 절개 안 N 4,400m, 4,410m, 4,423m, 4,296m에서 본관 모델에 지면이 아예 없다. 일부 다른 레이어가 뒤에서 보이더라도 광역 지면과 제대로 이어지지 않는다. 수치는 프로젝트의 가상 높이이며 측량값이 아니다.

## 지면 보수 모델
- 건물 메시와 배치, 기존 전면 평판을 그대로 두었다. 광역 지형을 잘라내는 곳에는 E 1,310~1,530m/N 4,265~4,450m를 채우는 새로운 Blender 메시 하나만 추가한다. 좌표는 월드의 E/N, 앱 X/Z 지형 범위는 `[1.310,-4.450,1.530,-4.265]`이며, 셰이더 컷은 서브픽셀 틈을 막기 위해 네 변 안쪽으로 각각 0.25m 물린다.
- 실제 배포 지형의 삼각형으로부터 새 절개부의 경계 높이, 정점색, 광역 정점 법선을 맞췄다. 건물에 닿는 지형은 기존 91.61m 전면 평판 바로 아래로 이어 붙이고, 건물과 보호 도로에서 멀어질수록 광역 지형과 단계적으로 섞는다. 지형 메시 4,799정점/9,320면. 포장, 도색, 시설물 또는 건물은 한 개도 새로 덧씌우지 않는다.
- OSM의 [근화여자중학교·근화여자고등학교 진입로 1238003411](https://www.openstreetmap.org/way/1238003411), [원화로 1165014312](https://www.openstreetmap.org/way/1165014312), [근화여고육교 958368684](https://www.openstreetmap.org/way/958368684)를 별도로 분류했다. 진입로와 간선, 입체 보행로의 보호 폭은 각각 7m, 15m, 8m다. 이 값은 지형 수정 금지 폭이지 실제 차도 폭이 아니다.
- 광역 접합부 80점과, 가려진 도로 끝부분을 제외한 OSM 진입로 중심선에서 종전 광역 지형의 편차는 최대 0.000036 가상 m였다. 기존 사각 절개에서 빈 점들도 지형에 닿는 것을 확인했다.
- 원본 동북 타일을 실제로 같은 장면에 놓자, 이전 절개로 공중에 노출됐던 진입로의 끝에서 68개 표본이 원래 광역 지형 아래 최대 1.881m에 있었음이 확인됐다. 우측 간선이나 본관 전체를 내리지 않았다. 해당 진입로의 종점 E 1,377.62~1,393.55m/N 4,305.66~4,314.82m 근처에서 정확한 기존 아스팔트 두 삼각형을 기준으로 국소 지면을 낮추고 옆 영역으로 완만하게 이어 붙였다. 실제 포장의 정점, 면, 도색 파일은 그대로다.

## 원본 도로를 포함한 검증과 배포 조건
동북 원본 Git blob `af62a8815646c45190eaf9b4d9ba340e48c6d905` (SHA-256: `9663e1fa14e3753f79ddcd7f87b9f9ad77d6d199f97d0bf2f627c9e0e8e5830a`)를 실제로 해독했다. 정확한 원본 도로 타일 다섯 개의 주변 표면 범위를 비교해 해당 지형 범위의 포장은 동북 타일 소유임을 확인했다. 북서·남서·남동·중앙은 해당 창에 포장 표면이 없었다.

| 검증 항목 | 결과 |
|---|---:|
| 실제 동북 아스팔트·자갈·포장돌의 검사 표본 | 2,309점 |
| 수정 후 매몰, 신규 피복, 검사 실패 | 각각 0점 |
| 정확한 도로 위 최소 여유 | 0.3451 가상 m |
| 진입로 끝 주변 국소 절토의 최대값 | 2.2258 가상 m |
| 진입로 끝 주변을 벗어난 도로 아래 지면의 최대 변화 | 0.000036 가상 m |

`scripts/geunhwa-grade-road-readiness.mjs`는 원본 SHA와 실제 도로 표본을 확인한 경우에만 보수 지형을 승인한다. 실제 포장 표본 최소 2,000점, 신규 피복이나 매몰 및 확인 불가 표본 0점, 종료부 밖 변화 및 전체 상승량 0.20 가상 m 이하가 조건이다. 타일 누락, 파일 변경, 포장 충돌은 자동 실패다. 브라우저는 완전한 도로 타일 레이어와 학교 객체가 실제로 로드된 후에만 기존 절개를 새로운 절개로 바꾼다.

| 수정 전 | 검증용 수정안 |
|---|---|
| ![근화여중 후면 기존](renders/geunhwa-grade-web-980-before.jpg) | ![지면 수정 후](renders/geunhwa-grade-web-980-after.jpg) |
| [모바일 기존](renders/geunhwa-grade-web-390-before.jpg) | [모바일 수정안](renders/geunhwa-grade-web-390-after.jpg) |
| [Blender 기존](renders/geunhwa-grade-blender-before.jpg) | [Blender 수정안](renders/geunhwa-grade-blender-after.jpg) |

같은 검토 카메라에서 실제 학교, 광역 지형, 동북 도로 타일을 비교한 렌더다. 기존 렌더의 밝은 하늘색은 잘린 지형 너머 배경이며, 전체 사이트에서는 흙이나 다른 레이어가 이를 일부 가린다. Blender는 같은 원본 도로에서 검토 창에 걸친 삼각형만 가져왔다. 이 검토용 이미지는 전체 숲이나 모든 주변 레이어를 전부 표시한 시내 뷰가 아니다.

## 재현
1. `node scripts/audit-geunhwa-ground.mjs /path/to/baseline-repo`로 실제 기준 지형과 근화여중 원본을 대조한다.
2. [OSM 입력](../data/geunhwa-grade-context.odbl.json)을 사용한다. 원본이 필요하면 파일 안의 OSM API 주소로 지도를 내려받고 `python scripts/collect-geunhwa-grade-context.py original.osm context.json`으로 준비한다. © OpenStreetMap contributors, ODbL 1.0.
3. `node scripts/extract-geunhwa-published-terrain.mjs <기준-gyeongju.glb> /tmp/renderer.json <원본-road-network-northeast.glb>`을 실행한다. 이어 `blender -b --python scripts/regrade-geunhwa-ground.py -- data/geunhwa-grade-context.odbl.json /tmp/renderer.json /tmp/geunhwa-grade`로 Blender와 GLB를 만들 수 있다. Blender Python의 Shapely 2.1 이상이 필요하다.
4. `GEUNHWA_FIXTURE_ASSETS=/path/to/baseline-assets GEUNHWA_EXACT_NE=/path/to/road-network-northeast.glb node --test tests/geunhwa-road-grade.test.mjs`. 브라우저 확인은 `scripts/geunhwa-web-proof` 폴더에서 지역·학교·동북 도로 원본 및 수정 지형 GLB를 제공하는 Vite 서버를 실행하고, `CHROMIUM_BIN=/path/to/chromium PROOF_URL=http://localhost:5192/ node scripts/geunhwa-web-proof/run-browser.cjs`로 캡처한다.
5. `node scripts/unpack-proof-meshopt.mjs <기존 근화여중 GLB> /tmp/school.glb`는 Blender 검토용 무압축 복제본만 만든다. `blender -b --python scripts/render-geunhwa-grade-proof.py -- after /tmp/school.glb assets/geunhwa-continuous-grade.glb /tmp/renderer.json after.jpg` 또는 `before`로 비교 렌더를 만든다.
