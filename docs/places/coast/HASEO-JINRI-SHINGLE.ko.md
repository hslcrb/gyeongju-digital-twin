# 하서 진리해변 · 마른 몽돌과 모래 띠 개발기

양남 하서항과 하서천 사이에 있는 공개 진리해변 안쪽 표면 한 조각에 모래·둥근 몽돌·낮은 풀을 Blender 메시로 만들었다. 부채꼴 주상절리 암반, 관성솔밭, 봉길, 오류·전촌과는 별개의 위치다. 항구, 방파제, 물빛사랑교, 캠핑·상가·차도, 새 탐방로·물 진입, 해안선과 파도는 이번 재현 대상에서 제외했다.

## 근거와 범위

- [경주시 물빛사랑길·진리해변 설명](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4677)과 그 페이지의 [실제 진리해변 사진](https://www.gyeongju.go.kr/design/tour2019/img/sub/tMonth_2023/20230629_6.jpg)에서 마른 모래에 자갈과 낮은 녹색 띠가 섞이는 모습, 항구와 하서천의 사이 위치를 확인했다. [한국관광공사 하서항 안내](https://korean.visitkorea.or.kr/detail/ms_detail.do?cotid=a2fcf3e3-39c7-44c8-ab24-d10ef0b5ea94)에도 인근 해변의 몽돌과 모래 혼합이 설명돼 있다. 사진 속 텐트, 사람, 시설물을 재현하지 않는다.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. 지역 [본토 해안선 1322778692](https://www.openstreetmap.org/way/1322778692), [하서천 40049034](https://www.openstreetmap.org/way/40049034) 및 [접근로 1513549846](https://www.openstreetmap.org/way/1513549846)·[1513549849](https://www.openstreetmap.org/way/1513549849)는 관련 밖 경계다. [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 x225346–225348/y103227–103229에서 건조 구간 외곽과 저초지 위치를 지오핏했다. OSM에 없는 해변 폴리곤을 OSM 수치라고 하지 않으며, 색과 개체 배치는 사진과 항공에 따른 근사다.
- 약 7,111.10m²의 좁은 선택 범위, 그 안의 사진 기반 낮은 풀 흔적 3곳 약 937.14m². 작업 상자 x 23,012.31–23,127.05m, 북쪽 y -17,054.58~-16,931.09m. 기존 지도 해안선에서 선정 모래 외곽까지 최솟값 24.48m, 하서천 지도 선에서 148.76m. 현재 조석·젖은 경계·현장 입자 분포 또는 시설 이용은 측정하지 않았고, 사진과 타일은 배포하지 않는다.

## 구현과 보존

- 원 지역 Copernicus DSM의 실제 삼각형을 잘게 나눠 그 위에 모래 표면을 놓았다. 가장자리는 원 정점색으로 감쇠한다. 살아 있는 저초지는 같은 지면에 정점색으로 연결하고 별도 겹치는 바닥 없이 낮은 잎 166포기가 놓인다. 잎은 사진을 참고한 높이/분포 연출이며 수종 표본이 아니다.
- 기존 몽돌 모래띠의 한 물리 형태를 위해 구슬처럼 동일한 메시를 뿌리는 대신, 규모와 편평도가 다른 닫힌 작은 돌 셸 514개를 만들었다. 항공의 띠 방향을 따라 작은 입자가 가까이 모이는 부분만 밀도를 높이고, 나머지 표면은 개별 위치를 특정하지 않는 대표 자갈 수준을 유지한다.
- 기존 원 지역 지형, 물평면, 재생 파도·셰이더, 항구, 주상절리 및 다른 해안 GLB는 변경하지 않았다. Blender에만 보이는 실제 DSM/원래 물은 비교용이며 웹 GLB에서 제외한다. 사이트에는 지점 메타데이터와 Meshopt 지상 모형을 추가했다. 새 모델을 받지 못해도 기존 도시·바다는 유지된다.

## 재현 및 실검증

`extract-haseo.py`(최소 OSM·항공 경계) → `extract-haseo-terrain.ts`(원 GLB에서 DSM·동해) → `build-haseo-jinri.py`(Blender 편집본 및 두 Cycles 컷) → `pack-haseo-jinri.mts`(정점 Meshopt와 양자화). 원본 사진·지도 타일은 배포하지 않는다.

`HASEO_REGIONAL_ASSETS=assets node --test tests/haseo-jinri-shingle.test.mjs`로 원 DSM/기존 물과 새 지표에 1,831개 대응 광선을 쐈다. 가장 큰 시각 표면 변화 +0.03854m, 원래 동해 평면과 최소 수직 간격 4.575m, 해안선과 검사점 최소 25.249m, 하서천과 최소 150.034m. 지형 수치의 단위는 장면 수치이며 실제 조위나 지표 실측이 아니다. 몽돌 겉껍질 514개의 보존 및 다른 해안 GLB 7개와 비겹침을 확인한다. 2개 실제 Cycles와 모바일 포함 실제 브라우저 캡처를 남긴다.

[16회차 편집 원본](../../../models/gyeongju-night-facilities-16.blend) · [실제 Chromium 데스크톱과 390px](../../renders/haseo-jinri-web-overview.jpg). 현재 양남 부채꼴 주상절리, 관성솔밭의 뷰는 별도 모델을 유지하며, 새 GLB 요청을 거부해도 원래 지역 지표와 동해가 남는다.
