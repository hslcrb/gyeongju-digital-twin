# 보문호 서쪽 호반길 · 개발기


![보문호 서쪽 호반과 가느다란 숲길의 실제 Cycles](../../renders/bomun-woodland-cycles-overview.jpg)

[나무 가까이](../../renders/bomun-woodland-pines.jpg) · [390px 브라우저](../../renders/bomun-woodland-browser-mobile.jpg) · [원거리](../../renders/bomun-woodland-browser-far.jpg) · [13회차 편집 원본](../../../models/gyeongju-night-facilities-13.blend).

경주 보문호의 서쪽 공개 산책로 한 구간 203.227m와 항공에서 식별되는 호숫가 수관 일부를 편집 가능한 Blender 장면으로 만들었다. 물너울교, 보문정, 동궁원, 수상공연장, 물향내쉼터 쪽의 기존 자산을 복제하지 않았다. 호수 수면·높이, 제방·차도·교량, 기존 운영은 그대로다.

## 근거와 범위

- [경주문화관광 보문호반길](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=205&mnu_uid=4715)과 [경주시 시정 사업 위치도](https://www.gyeongju.go.kr/design/mayor2022/file/8th_promise_02-240122.pdf)의 ‘보문 호반산책로 조명보강사업’에서 서·남측 호안 순환로와 주변 녹지를 확인했다. 계획서의 조명, 쉼터, 보행교 시설을 본 구간에 추가하지 않았다.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. 기존 [보문호반길 441854115](https://www.openstreetmap.org/way/441854115), [보문호 수역 28419792](https://www.openstreetmap.org/way/28419792)과 주변 차도 중심선으로 범위를 확인. [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 타일 225202–225204/103078–103080에서 실제 길의 방향과 수관 그룹을 교차 확인했다. 사진·항공 타일은 파일에 포함하지 않는다.
- 프로젝트 x 5217.062–5417.014m, 북쪽 y 1439.860–1531.677m. 직선 최단거리로 길 중심과 기존 차도 중심선 약 20.38m, 길 중심과 OSM 수역 3.83m 이상. 실제 보행 폭·표면 재질·경사 측정 또는 경로 접근 안내가 아니다. 영상에서는 수목 모양과 숲의 부분 분포만 볼 수 있어 개별 수종·나무 위치를 단정하지 않았다.

## 메시와 호환성

- 지도에 이미 있는 보행선의 폭을 2.38m 화면 근사로 좁게 모델링했다. 기존 DSM 삼각형과 직접 교차시킨 산책로의 상단·바닥·옆면이 닫힌 실제 메시이다. 지역 GLB 수면 또는 기존 보행선에 닿지 않는 육지 구간만 표면을 얹고, 원 지형을 지우거나 수역 모델을 다시 만들지 않았다. 높이 경사는 기존 장면 DSM 그대로로, 현장 경사나 교통 안내에서 사용하면 안 된다.
- 항공영상의 약 1,806m² 네 수관 그룹에 대표 나무 22개를 적용했다. 16개의 공간 묶음에 근거리 바늘잎형·넓은잎형 편집 가능한 개별 잎을 두고, 원거리에는 같은 뿌리·가지 중심의 가벼운 수관 실루엣을 사용한다. 실제 소나무나 벚나무 개체 목록이 아니다. 수관 없던 곳과 차도·수역·보행선 위에는 식재하지 않는다.
- 전역 ESA와 겹칠 가능성에 대비해 성공적으로 불러온 경우만 네 수관 폴리곤을 지역 대체 범위로 지정한다. 실패하면 원래 레이어 그대로다. 기존 호수 GLB·물높이·도로·보행교는 수정하지 않았다. 원래 뷰와 신규 “보문호 서쪽 · 호반길”, “보문호 서쪽 · 호반 숲”은 별개다.

## 재현 및 검수

`extract-bomun-woodland.py`(지도와 좁은 경관 GeoJSON) → `extract-bomun-woodland-terrain.ts`(원본 GLB에서 실제 DSM/비배포용 수면 추출) → `build-bomun-woodland.py`(Blender 및 Cycles) → `pack-bomun-woodland.mts`(원근 GPU 인스턴스 별칭과 Meshopt 웹 GLB). Blender에서 보이는 원본 DSM·수면은 비배포 검수 컬렉션이다.

`BOMUN_REGIONAL_GLB=assets/gyeongju.glb node --test tests/bomun-woodland.test.mjs`로 원본과 새 GLB의 광선을 쏴 접지, 기존 보행선/수역 중복 0, 좁은 폭, 원근 뿌리·행렬 일치, 스코프를 검사했다. 실제 Cycles와 Chromium 캡처를 별도로 남긴다.

최종 시험: 실제 육지 광선 203곳에 결손이나 기존 수면·보행 메시와의 중복 0, 지역 DSM 위 최댓값 +0.1052m, 측면 표본은 폭과 바깥 범위 보존. 엔진의 지역 뷰 기준이지 실측 정확도가 아니다. 데스크톱, 390px, 호반길 1/15, 호반 숲 근경 6/10, 원경 0/16, 전역 복귀 0/0(near/far)을 확인했다.
