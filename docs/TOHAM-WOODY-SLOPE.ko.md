# 토함산 수목경관숲: 조항산 능선의 관목과 어린 수관

이번 모델은 토함산 본봉이나 불국사 경내가 아니다. 토함산 능선과 이어진 조항산 쪽, 장항리 실제 **수목경관숲** 중 위쪽 굽은 기존 길 안편의 849.64㎡만 보강했다. 장면 중심은 35.7524724°N, 129.3639976°E. 기존 토함산·조항산 정상, 불국사·석굴암, 전망 또는 발전 시설, 주변 원 도로·보행로·지형은 이 작업으로 바꾸지 않았다.

## 확인 근거

| 자료 | 확인한 범위 |
|---|---|
| [경주시 문화관광 수목경관숲 안내](https://www.gyeongju.go.kr/tour_bak/page.do?mnu_uid=3755) / [경주시 조성 기록](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&pageNo=217&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=172148&parm_mnu_uid=1334&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&srchVoteType=-1&step=258) | 장항리와 조항산의 연결, 전체 경관숲과 낮은 관목·어린 수목의 조성 맥락. 당시 식재 수량·예정 수종을 이번 부분의 정확한 개체 조사로 쓰지 않았다. |
| [경주시 공식 블로그 경주애 SNS알리미 강 현의 2023년 6월 사진](https://blog.naver.com/gyeongju_e/223123265999) ([동일 기록의 보존본](https://www.welfarehello.com/community/hometownNews/%EA%B2%BD%EC%A3%BC-%EC%88%98%EB%AA%A9%EA%B2%BD%EA%B4%80%EC%88%B2-%EB%B6%88%EB%A6%AC%EB%8B%A8%EA%B8%B8-SNS-%EC%95%8C%EB%A6%AC%EB%AF%B8-%EA%B0%95-%ED%98%84--e412daaa-b6c9-4011-9654-a7640cc1b872)) | 초여름 풀, 정연하되 불규칙한 낮은 관목 주머니 및 그 사이 어린 수관의 상대적 크기. 시설·사람·표지판과 사진 자체는 모델에 포함하지 않았다. |
| [Esri 항공의 날짜·정확도](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/10/query?f=pjson&geometry=129.3639976,35.7524724&geometryType=esriGeometryPoint&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=OBJECTID,SRC_DATE,SRC_RES,SRC_ACC,SRC_DESC,NICE_DESC&returnGeometry=false) | z18, x225271–225273·y103162–103164. 메타데이터 5008155, 2025-05-13, LG01, 원해상도 0.34m와 위치정확도 5m. 포기별 수관의 근사 중심과 기존 길 경계 확인. 원영상은 웹 자산·원본 모델에 넣지 않았다. |
| [OSM 보행웨이 1381067547](https://www.openstreetmap.org/way/1381067547), [인근 경계 1381067534](https://www.openstreetmap.org/way/1381067534), [인근 경계 1381067535](https://www.openstreetmap.org/way/1381067535) | 3개 실제 선형은 겹침을 막는 거리 검사에만 사용했다. 현재 허용 통행이나 개방·등산 정보를 추정하지 않았다. © OpenStreetMap contributors ODbL 발췌는 `data/toham-woody-slope.odbl.json`. |

2023년 초여름 경관을 참고하되 항공에서 확인된 조성/배치 범위만 사용했다. 수종·수령·정확한 줄기 위치와 현재 잎 상태는 실측하지 않았다. 노출 바위, 성목 위치, 정상의 새 탐방로는 근거 없이 추가하지 않았다.

## 메시와 원본 보존

- 항공에 식별된 41개 수관 중심 후보 중 기존 길과 겹치지 않는 **40개**를 대표 묘사했다. 낮은 형태 13개, 중간 관목 22개, 어린 높이의 수관 5개이며 현장의 개체 수 전수조사가 아니다. 밑에는 2,326개 얇은 풀잎 묶음이 있다. 가지·줄기의 고리 단면, 각 낱잎과 잎 중륵의 작은 접힘을 실제 기하로 만들었다.
- 동일 뿌리·같은 월드 변환으로 49개 근원 쌍을 만들었다. 원경에서도 잎과 가지의 실제 간략 메시가 같은 위치에 남는다. 간략화 시 낱잎·가지 수만 줄이고, 거리 전환을 분산하고 좁은 히스테리시스를 두었다. 풀과 관목을 가리는 판, 광역 단색식생 폴리곤, 식생 사진 텍스처는 쓰지 않았다.
- 원 `gyeongju.glb`의 Copernicus DSM 삼각형에 각 뿌리를 배치했다. 219개의 독립 ray에서 22mm 침입 설계의 오차 최대 0.502mm. 기존 보행선의 2.15m 검사 띠에 더해 실제 수관 가장자리가 최소 0.591m 떨어지며, ESA 중복 마스크도 그 띠와 최소 0.526m 떨어져 있다. 기존 길의 실제 폭을 2.15m라고 추정한 것은 아니며, 넉넉한 안전 검사 띠다.
- 기존 ESA 숲은 장면에 그대로 있다. 새 GLB가 실제로 올라온 경우만 40개 작은 수관 윤곽 안의 겹치는 기존 뿌리를 피한다. 초지 전체 마스크나 원래 지형 교체는 없다. 새 GLB가 실패하면 기존 지역과 숲이 그대로 남는다.

## 파일과 검수

- `assets/toham-woody-slope.glb`: 905,604바이트, Meshopt + GPU 인스턴스. `models/toham-woody-slope.blend`: 수관·풀 개별 편집, 원형의 원거리 변형, 원 DSM과 두 QA 카메라. 검수용 DSM에는 원색과 형상만 참조했으며 GLB에 내보내지 않았다.
- 실제 Blender Cycles 1120×720 `docs/renders/toham-woody-{slope,leaves}.jpg`. 실제 로컬 생산 Chromium WebGL `docs/renders/toham-woody-web-{desktop,mobile,close}.jpg`. 이 이미지는 사진 자체나 합성 미리보기가 아니다.
- 생성 도구: `scripts/extract-toham-ridge.py`(OSM 방어 경계·항공 판독), `scripts/extract-toham-terrain.mjs`(원 GLB), Blender `scripts/build-toham-wood.py`(Python Shapely는 `BLENDER_VENDOR` 경로), `scripts/pack-toham-wood.mjs`, `scripts/meta-toham-wood.py`, 선택적 `scripts/prepare-toham-wood.py` 통합 패치. 시험은 `tests/toham-woody-slope.test.mjs`와 공용 `tests/browser-smoke.mjs`.
- 생산 TypeScript 및 Vite 빌드, Node 3/3. Chromium 7/7: 770px·390px 원경 16/33, 낱잎 근경 44/5, 휠로 멀어졌을 때 같은 49개 쌍이 0/49로 남음, 전역 복귀, 2개 기존 정상과 불국사 원래 장면 유지, 새 GLB 실패 시 원래 지역/숲 유지.
