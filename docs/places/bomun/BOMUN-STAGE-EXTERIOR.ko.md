# 개발기: 보문호수상공연장과 인접 원형 포장광장

경주시 신평동 485-1의 호수 공연장 외관을 모델링했다. 실내는 만들지 않았고, 공연을 열거나 관객을 배치하지 않았다. 주요 방문 장소 두 개, 수변에서 보는 공연장과 바로 뒤 원형 포장광장을 제공한다. 두 시점 모두 같은 GLB를 사용한다.

## 자료 확인과 구현 범위

- [경주시 보문호반길](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=205&mnu_uid=4715), [경상북도문화관광공사 안내](https://www.gtc.co.kr/page/10105/10024.tc), [경주시 공식 호반길 지도](https://www.gyeongju.go.kr/design/tour2019/file/dullegil/dullegil_leaflet.pdf)의 지명·주소·지리 관계를 교차 확인했다. 공연장과 **이름이 같은 것처럼 보이는 별도의 ‘보문호반광장’은 다른 장소**이므로 이번 자산에 포함하지 않았다.
- [OSM 공연장 노드 4166641691](https://www.openstreetmap.org/node/4166641691)은 공연장 항공영상 중심에서 약 66m 동쪽에 있다. 안내 핀을 건축 중심으로 쓰지 않고, [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) 레벨 18에서 해안선·[보문호 수역 28419792](https://www.openstreetmap.org/way/28419792)·[호반길 441854114](https://www.openstreetmap.org/way/441854114)·[접근 보도 1556789223](https://www.openstreetmap.org/way/1556789223)를 맞춰 실제 플랫폼을 판독했다. 항공 자료 해상도에서 선택한 윤곽 면적은 플랫폼 약 3,838m² 및 원형 포장광장 약 2,096m²다. © OpenStreetMap 기여자, ODbL 1.0. 원본 사진·항공 타일은 모델과 배포물에 저장하지 않는다.
- [공연장 사선 현장사진](https://www.imaeil.com/photos/2020/10/27/2020102713315822819_l.jpg)과 [경주시의 색상 객석 안내](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4864)를 바탕으로 하얀 지붕의 분절막, 인장선과 리브, 물가에 뻗은 밝은 무대·옆 원형 전망 구조, 물을 향한 낮은 계단식 관람 단과 여러 색 좌석, 서편 흰 첨탑을 별도 입체 메시로 만들었다. 사진에서 보이는 고정 외관만 표현했다. 수평 외형은 항공 판독, 높이·난간·좌석 수와 색 블록은 시각 근사다. 출입 제어, 구조·조명 설계, 안전 동선의 실측 자료를 뜻하지 않는다.
- [경주시의 2026년 상설 미디어월 보도](https://gyeongju.go.kr/mayor/page.do?mnu_uid=1393&parm_bod_uid=339309&parm_mnu_uid=1334&step=258)에서 인근 설치 사실을 확인했다. 보도 사진으로 정확한 설치 위치를 정사영상에 고정할 수 없고 상영은 이번 범위가 아니므로 포함하지 않았다. APEC 행사 임시 무대·음향 및 프로젝션도 제외했다.

## 호수 및 지형 접합

프로젝트 월드 좌표 중심은 X 5,698.786m, 북향 2,062.262m. 기존 보문호 렌더 수면 Y 195.4956m(경주 디지털 트윈의 표시 좌표이지 실측 수위가 아님), 계단 하부의 플랫폼 상부 약 197.18m다. 기존 DSM과 보문호는 **잘라내거나 변경하지 않았다**. Blender의 검사 카메라에는 이 기존 제작 수역·DSM을 비배포 컨텍스트로 불러왔고, 3D 모델은 구조와 포장만 내보냈다.

Native GLB 메쉬 12개(31개 머티리얼 프리미티브), 76,637 삼각형, 외부 텍스처 없음, 최종 633,740 B. 보기 기반 레이캐스트와 수면 보존 검사 3개, TypeScript 및 Vite 빌드와 실제 Chromium(데스크톱 900px / 모바일 390px) WebGL 프레임을 검수했다. Chromium에서는 동일 지역 모델을 사용하고 무관한 상세 레이어만 QA 목적으로 생략했다. 기기 현장 속도나 배포가 아니라 로컬 확인이다.

## 재현

```sh
node scripts/extract-bomun-stage-terrain.ts /path/to/gyeongju.glb raw/base.json
PYTHONPATH=/path/to/shapely python scripts/extract-bomun-stage.py /path/to/site.osm raw/base.json data/bomun-stage-exterior.odbl.json
BLENDER_VENDOR=/path/to/blender-compatible-shapely blender -b -t 14 --python-exit-code 1 --python scripts/build-bomun-stage-exterior.py -- data/bomun-stage-exterior.odbl.json raw/base.json models --render
node_modules/.bin/gltfpack -i models/bomun-stage-exterior.raw.glb -o assets/bomun-stage-exterior.glb -kn -ke -cc
node --test tests/bomun-stage-exterior.test.mjs
```

scripts/reference-bomun-stage-ortho.py의 원본 항공자료는 외곽 비교를 위한 로컬 참고용이다.

[편집 원본의 보문 수상공연장 장면](../../../models/gyeongju-night-facilities-06.blend)

![보문호수면을 그대로 사용한 공연장 Cycles 조망](../../renders/bomun-stage-lake.jpg)
![객석과 캐노피 외부의 실제 Cycles 렌더](../../renders/bomun-stage-seats.jpg)
