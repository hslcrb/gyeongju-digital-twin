# 개발기 · 서천 좌안 남쪽 연결

기존 흥무공원 앞 서천 장면에서 강이 남쪽 직선으로 멈춰 보이는 부분을 고쳤다. 같은 물길 안에서 항공영상으로 연결을 확인한 인접 **159.474m / 22,349.87m²**만 이어 붙였다. 이 절의 물 면적은 3D 장면의 소스 폴리곤이다. 실제 수면의 정량 측정이 아니다.

## 확인한 자료와 적용 범위

- 경주시 [흥무공원과 서천 억새숲](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4656)의 공개 사진과 [서천교~동대교 둔치 사진 및 공식 설명](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1331&parm_bod_uid=87769&step=258)을 주변 경관의 교차 확인에 썼다. 시가 소개한 전 구간 전체를 제작한 것이 아니다.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. [형산강 수면 외곽 42432304](https://www.openstreetmap.org/way/42432304), [수계 관계 18648119](https://www.openstreetmap.org/relation/18648119), 우안 공개 보행선 [277271945](https://www.openstreetmap.org/way/277271945), [361265511](https://www.openstreetmap.org/way/361265511). [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 x225150–225152, y103079–103081 가시 수면에 맞춰 OSM 경계 안쪽으로 좁혔다. 모형에 자료 사진이나 지도 타일을 붙이지 않았다.
- 남측 새 경계 북방향 1,242.2088m, 기존 접합선 1,401.6830m 및 북측 정지선 1,587.7327m(프로젝트 원점 기준). 북쪽의 횡단 구조물과 남쪽 교량은 이번 범위에서 제외했다. 표시 수면에서 우안 보행선까지 최소 6.37m와 12.91m이며, 우안 지면 완충 최대 폭 4.15m다. 기존 교량·차도·보행로 파일과 월정교·남천·보문호는 수정하지 않았다.
- 실제 물 높이·단면·수심·흐름·홍수·수문을 추정하지 않았다. 두 조각의 같은 표시 기준값 56.48m와 약한 정점 잔물결 함수는 그대로다. 기존 남단 시각 감쇠만 없앤 뒤, 새 실제 정지선부터 30m만 기존 지형 높이와 색으로 시각적으로 이어진다. 이 부드러운 끝은 관측된 물리적인 상·하류 조건이 아니다.

## 유지한 동작

한 개의 `assets/seocheon-left-bank.glb` 안에 기존과 남쪽 물 메시 두 개와 공통 접합 둔치를 담았다. 별도 레이어를 중간에 끼워 넣지 않으므로, 한 쪽만 로드되어 틈이 생기지 않는다. 기존 두 장소 ID, 식생의 개수·뿌리, 자유비행 높이 샘플러 옵션을 유지했다. `src/seocheon-left-bank-cut.json`만 넓혔으며, 기존 조건부 로더가 새 GLB를 성공적으로 호출한 경우만 기존 지역 지표의 해당 범위를 대체한다. 실패·언마운트·전역 뷰는 원 지역으로 돌아간다.

## 검증 및 재현

- 원본 DSM과 외곽 396쌍: 외부 침범과 내부 표면 누락 0. 303개 육지쌍 최대 Δ0.002295m, 외곽 시각 전이 93개 최대 Δ0.055749m. 두 물 메시 사이 145.2m 내 363 쌍(양쪽 1cm)에서 이중 면·빈 점 0, 최대 Δ0.000030m. 물/모래/육지의 내부 샘플 중첩 0. 이는 디지털 정합 값이고 실세계 측량 정확도가 아니다.
- 식생은 이전과 같은 63개의 근경/원경 위치 행렬, 억새·갈대형 1,912개와 버드나무형 5개. 길을 신설하지 않았다.
- `scripts/extract-seocheon-extension.py`는 B10 `data/seocheon-left-bank.odbl.json`과 같은 OSM 원본에서 확장 GeoJSON의 입력 `data/seocheon-corridor.odbl.json`을 만든다. 이어 기존 지역 GLB를 추출한 지표로 `build-seocheon-left-bank.py`와 `pack-seocheon.mts`를 실행한다. `node --test tests/seocheon-corridor.test.mts` (기본 지역 GLB 경로를 운영에서는 `SEOCHEON_REGIONAL_GLB=assets/gyeongju.glb`로 지정).
- Cycles 및 브라우저 같은 카메라 전후 이미지를 따로 남겼다. 운영의 모든 계절, 강 평균 유량, 공개 접근을 증명하는 시뮬레이션은 아니다.
- 실제 브라우저: 데스크톱·390px, 두 장소, 근경 식생 15/48, 전역 0/0, 390px 강제 GLB 실패시 원래 지역 지표 표시 확인. 전후 거리·방향이 같은 원경에서 기존과 신규 둘 다 5개의 먼 수관을 유지하고, 물만 이전 단절선 이후에도 이어진다.

![같은 1280px 브라우저 카메라에서 남쪽 연결 전후](../../renders/seocheon-corridor-comparison.jpg)

[원본 장면 접합 단면](../../renders/seocheon-corridor-transect.jpg) · [확장 구역에 가까운 식생](../../renders/seocheon-corridor-willows.jpg).
