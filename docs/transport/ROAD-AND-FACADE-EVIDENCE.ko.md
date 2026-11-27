# 도로와 정면 전용 시설: 재검수 시작점

## 운영 메시가 실제로 가진 범위

`75938120d0971bf2f8abb30f76019b58d6e84f1e`의 도로 카탈로그 본문과 GLB 19개를 Git blob ID로 대조하고 `node scripts/audit-road-catalogue.mts --require-complete`를 실행했다. 카탈로그 내 파일 누락은 없었다. [원시 결과 및 식별값](../engineering/measurements/road-catalogue-pre-mesh-20261127.json)에는 지역·보조 도로, 5개 시 전역 타일, 우회·지하·고속도로, 톨게이트 4곳, 가로시설과 노면표시를 포함한다. 이 합계는 서로 다른 층과 로딩 단계의 삼각형까지 포함한다. 경주 전체 실제 도로의 개수나 완성률이 아니다.

| 타일 묶음 | 위쪽을 향하는 검수 대상 삼각형 |
| --- | ---: |
| 중심 | 104,196 |
| 북서 · 북동 | 168,040 · 190,898 |
| 남서 · 남동 | 130,546 · 336,515 |

경사 30% 표시는 삼각형 평면의 최대 경사이며 도로 중심선 종단 기울기가 아니다. 경계 면과 노면 시설이 섞이므로 값만 보고 파손으로 판정할 수 없다. 도로가 지형에 붙어 보이면 먼저 주행면, 가장자리, 지형 접점을 따로 비교한다. 평면을 그대로 띄우거나, 고가·교량·터널까지 동일한 경사로 덮지 않는다.

## 현장 기준과 우선순위

| 분야 | 확인한 자료 | 판단 |
| --- | --- | --- |
| 포석로 및 황리단길 | [경주시 관광 안내도](https://www.gyeongju.go.kr/design/tour2019/file/HroadMap.pdf), [골목 보행·일방통행 조정](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&parm_bod_uid=239731&step=258) | 포석로 본선과 지선의 보행 공간을 구분한다. 안내도는 포장 단면 치수의 근거가 아니다. |
| 감포 중심 | [경주시 준공 사진 및 전 구간 발표](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&parm_bod_uid=310160&step=258), [사업 당시 계획·현장 사진](https://www.gyeongju.go.kr/mayor_new/open_content/download/6th/6_01.pdf) | 예전 좁은 도로 사진을 준공 단면으로 사용하지 않는다. 발표 구간 3.97 km의 폭과 차로·보도를 하위 구간별 검증한다. |
| 알천북로–보문 | [왕복 4차로 구간 준공](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&parm_bod_uid=211427&step=258), [보문–손곡 개량 착수](https://gyeongju.go.kr/mayor/page.do?mnu_uid=1393&parm_bod_uid=337380&step=258) | 준공된 2.4 km와 공사 예정 선형을 구분한다. 계획을 현행 지형처럼 올리지 않는다. |
| 동천동 | [동천지하차도 평면화 현장](https://search.gyeongju.go.kr/mayor/page.do?mnu_uid=1393&parm_bod_uid=336230&step=258) | 철거 이전 영상과 개통 이후의 차선을 분리한다. 기존 GLB에서 해당 객체의 동일성을 아직 입증하지 않았으므로 지금은 삭제하지 않는다. |
| 도로 측량 | [국토지리정보원 정밀도로지도](https://www.data.go.kr/data/15059912/fileData.do) | 경계선·차로·교량·터널을 대조할 수 있는 자료이지만 경주시 모든 노선의 파일을 획득하거나 사용한 것은 아니다. |

## 정면과 전체 외피의 차이

- [미실](../places/downtown/MISIL-CAFE-FRONTAGE.ko.md)은 서쪽 날개의 정면만 맞춤 제작했고 기존 도시 메시가 북쪽 날개와 뒷면을 담당한다. [경주시의 두 시점 사진](https://www.gyeongju.go.kr/hwangridan/article/view.nm?article_id=598&bbsId=6)으로 확인되지 않는 뒤쪽 창과 출입구는 추측하지 않는다.
- [성동시장](../places/downtown/SEONGDONG-MARKET-ENTRANCE.ko.md)은 입구와 아케이드 지붕 가장자리만 맞춤 제작했다. [경주시의회 기록](https://gyeongju.go.kr/council/viewer/minutes.do?uid=3790)은 덮인 통로 존재를 확인하지만 폭, 전체 지붕 고도, 점포 배치를 제공하지 않는다.
- [황성초 본관](../places/civic/HWANGSEONG-ELEMENTARY-EXTERIOR.ko.md)과 [경주시청](../places/civic/GYEONGJU-CITYHALL-EXTERIOR.ko.md)은 외피가 있고 실내를 모델링하지 않았다. 외관 검수와 공개 내부 재현은 별개이며 한 방향의 사진으로 다른 면을 완료하지 않는다.

## 다음 배치 통과 기준

1. 같은 장소의 정면·측후면 또는 항공 자료와 도로 폭·등급·교량/터널 정보를 대응한다. 근거가 부족한 쪽은 추정·미확인으로 표시한다.
2. Blender에서 단면 형상과 기존 지형 사이 간격, 교차로 중복, 경계면을 확인한다. GLB에서 전후 삼각형 수·높이·오버랩을 검사한다.
3. 같은 카메라에서 정면뿐 아니라 사선·측면·위쪽 렌더를 남긴다. 외부 사진은 참조 링크만 남기고, 보고에는 프로젝트에서 생성한 스틸을 사용한다.
