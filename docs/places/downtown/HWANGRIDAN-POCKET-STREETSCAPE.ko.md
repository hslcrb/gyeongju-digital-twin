# 황리단길 포석로1050번길 쌈지공원 · 거리 조경 개발기

황리단길 전역을 새로 포장하는 대신, 경주시가 2024년 사진을 남긴 작은 쉼터를 먼저 복원했다. 시 사진에서 확인한 회색 석재 판석과 낮은 길가 경계, 나무 원형 벤치, 철망에 채운 돌, 독립 벤치, 기와담과 검은 조명기구를 실제 두께가 있는 Blender 메시로 만들었다. 차량 통행로와 인근 점포 입면은 기존 데이터를 유지한다. 포석로 1083 십원빵, 기존 황리단길 상점 파일, 대릉원 서쪽 돌담 등은 수정하지 않았다.

## 어느 곳인지 확인한 근거

| 근거 | 이 모델에 쓴 정보 | 쓰지 않은 정보 |
| --- | --- | --- |
| [경주시 2024-03-25 조성 보도](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1335&parm_bod_uid=273854&step=258) 및 [시청 제공 원본 사진](https://www.gyeongju.go.kr/upload/board/board_1335/bod_273854/1CD78B616A1E48B889C73C3AFBB2CBDF.jpeg) | 포석로1050번길, 전통담과 쉼터의 형태, 녹색 잎이 없는 계절의 수형, 밝은 돌과 대비되는 목재·철제 디테일 | 원본 사진은 텍스처로 쓰지 않았다. 조성 시점보다 최근 시설 상태나 수종은 단정하지 않았다. |
| [포석로1050번길 OSM 42433932](https://www.openstreetmap.org/way/42433932), [왼쪽 접근로 42433933](https://www.openstreetmap.org/way/42433933), [오른쪽 골목 1576330987](https://www.openstreetmap.org/way/1576330987), [사진 배경에 나온 황남갈비 33번 OSM 14305745501](https://www.openstreetmap.org/node/14305745501) | 실제 도로와 주변 건물의 식별·방향. 33번 사진은 표석 대용으로만 사용 | 가게 주소 핀을 공원 중심으로 쓰지 않았다. © OpenStreetMap contributors, ODbL. |
| [Esri World Imagery 레벨 19 타일](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206177/450323)과 주변 3개 타일 | 항공사진에 보이는 공원 모서리와 원형 시설 네 곳. 근방 변환 해상도 약 0.247m/픽셀 | 항공 영상의 픽셀·지도 자료를 GLB 또는 개발기에 재배포하지 않았다. 사진 자체로 고도와 절대 실측치를 알아낼 수 없다. |

먼저 시청 사진의 간판과 공개 지도상 33번 점포를 접점으로 찾고 항공사진 위에 주변 도로와 OSM 외곽선을 포갰다. 동쪽 샛길의 사거리 코너와는 다른 곳이다. 쉼터의 바닥은 황남갈비 건물의 바로 서남쪽이면서 포석로1050번길의 북쪽, 즉 경주 월드 X 161.02~173.94m, 북향 270.19~279.04m 안에 있다. 테두리는 항공사진과 현행 도로 GLB 외곽 사이에서 보수적으로 잘랐다. 치수·수형은 모형용 근사이며, 측량이나 구조·접근성 검사를 대체하지 않는다.

## 모델을 만드는 방식

- **판석과 도로 접합:** 회색 바닥은 한 장의 평면이나 반복 사진이 아니다. 판석 258장을 엇갈린 배열로 깔고 줄눈 8mm, 판석 두께 약 23mm와 그 아래의 별도 바탕을 모델링했다. 모서리 판석은 부지 경계에서 잘랐다. 띠석은 앞쪽과 서쪽에서만 분절된 메시로 만들었다. 차도쪽에 확인하지 못한 배수관이나 연석 연장을 그려 넣지 않았다. 도로 메시가 시작하기 전 남는 원래 지형 부분은 별개로 유지한다.
- **돌담:** 기초의 밝은 돌, 흙·황토색 띠, 회색 알돌과 검은 기와 마감은 서로 다른 메시와 재질이다. 기와 골 사이를 한 장의 검은 면으로 바꾸지 않았다. 장거리 대릉원 돌담이 아닌 쌈지공원 경계에만 추가했다.
- **원형 좌석과 수목:** 항공사진에 보이는 원형 네 곳에 구간별 실제 배치를 따랐다. 철제 격자는 어두운 돌 무늬가 아니라 세로·가로 메시다. 어긋난 줄눈의 석재, 목재 앉음면의 짧은 개별 조각, 연한 광물성 바닥과 독립 벤치를 구분했다. 시청 사진에서 식별 가능한 나무 세 그루는 굵기가 달라지는 줄기, 잔가지, 나무 지지대와 매듭으로 모델링했다. 네 번째 원형 시설에 확인되지 않은 나무 또는 지지대는 두지 않았다.
- **조명:** 사진과 비슷한 낮은 사각 기구 두 개를 넣되, 반대편 보도에 시청이 설치했다는 고보 투영기 8대의 정확한 위치·광량·그림은 확인되지 않았다. 따라서 이 모델이 그 반대편 투영이나 실제 야간 조명을 구현했다고 표시하지 않는다.
- **표면:** 바닥 입자는 Amal Kumar의 [Granite Tile 04](https://polyhaven.com/a/granite_tile_04)에서 줄눈 없는 칸을 잘랐고 채도를 회색 사진에 맞추었다. 돌은 [Rock Boulder Dry](https://polyhaven.com/a/rock_boulder_dry), 목재는 [Dark Wooden Planks](https://polyhaven.com/a/dark_wooden_planks)의 CC0 재질을 바탕으로 했다. 일부 알베도를 어두운 기와·흙·지지목에 맞춰 보정했고 노멀 맵은 재사용한다. 현지 석재를 직접 스캔했다고 주장하지 않는다. 사진·지도 타일은 배치 검증용이다.

## 검산

- Blender 원본은 월드와 동일한 변환을 쓰며 재질 이미지를 내부에 넣었다. 원본 .blend와 최종 웹 GLB는 둘 다 독립 파일이며, 웹 파일은 Meshopt로 묶었다. 빌드 시 사진 원본이나 외부 텍스처 서버에 접속하지 않는다.
- 최종 GLB를 Three.js GLTFLoader와 Meshopt에서 직접 디코딩해 이름, 경계, 높이, UV, 텍스처, 삼각형 수를 확인했다. 원도심 도로·건물·기존 시설 7개 GLB에서 현지 후보 투영 삼각형 537개를 대조했고, 실제 외곽이 가까운 정밀 검사 22건에서 양의 면적 중첩이 0건이었다. 음성 검증이 비어 통과하지 않도록 실제 아스팔트 삼각형 자체를 비교하면 충돌하는 대조군을 포함했다. 보도 형상의 기반 높이는 기존 `terrainland`를 읽었다. 현행 호스트가 바뀌어도 준비 검사에서 다시 읽어 교차를 검사한다.
- 동일 렌즈 Cycles 렌더는 기존 경관 메시를 실제 원본 GLB에서 추출하고 그 재질의 기본색을 쓴다. Chromium은 패킹된 최종 GLB를 현재 기준판의 모델들과 내려받아 읽는 오프라인 WebGL 테스트다. 이는 사이트의 운영 배포나 후처리 시스템 확인과는 별개다. 반복해서 비교할 수 있도록 동일한 카메라, 빛, 배경을 사용했다.

| Blender/Cycles 이전 | Blender/Cycles 이후 |
| --- | --- |
| ![같은 위치와 카메라에서 쉼터 메시를 제외한 원도심](../../renders/hwangridan-pocket-before.jpg) | ![기와담, 화강석과 좌석 네 곳이 추가된 이후](../../renders/hwangridan-pocket-after.jpg) |

![멀리서는 판석, 가까이서는 돌의 금속망과 목제 앉음면의 실제 접합이 보이는 쉼터](../../renders/hwangridan-pocket-material-detail.jpg)

| Chromium 이전 | Chromium 이후 |
| --- | --- |
| ![정확 합성용 WebGL, 이전](../../renders/hwangridan-pocket-chromium-before.jpg) | ![패킹된 메시와 텍스처를 읽은 WebGL, 이후](../../renders/hwangridan-pocket-chromium-after.jpg) |

## 재생성

```sh
node scripts/extract-hwangridan-pocket-host.ts assets /tmp/hwangridan-pocket-host.json
blender -b -t 6 --python-exit-code 1 --python scripts/build-hwangridan-pocket.py -- \
  --plan data/hwangridan-pocket-plan.json --host /tmp/hwangridan-pocket-host.json \
  --materials assets/materials/hwangridan-pocket --out /tmp/hwangridan-pocket
npx --no-install gltfpack -i /tmp/hwangridan-pocket/hwangridan-pocket-raw.glb \
  -o assets/hwangridan-pocket-streetscape.glb -cc -vp 13 -vt 12 -vn 9 -kn -km
node --test tests/hwangridan-pocket.test.mjs
blender -b -t 6 models/hwangridan-pocket-streetscape.blend --python-exit-code 1 \
  --python scripts/render-hwangridan-pocket.py -- /tmp/hwangridan-pocket-host.json docs/renders
```

원본을 재제작할 때는 기록된 해시와 비교해 동일한 지형에서 다시 굽는다. 이 지역의 호스트 버전이 달라진 경우에는 먼저 충돌 검사와 새 지형 높이를 검산하고 나서 계획의 입력 해시를 갱신해야 한다.
