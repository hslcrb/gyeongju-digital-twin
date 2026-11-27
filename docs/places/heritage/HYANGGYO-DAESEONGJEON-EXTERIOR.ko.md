# 경주향교 대성전: 남쪽에서 보이는 1동

교동 교촌안길 27-20의 **경주향교 대성전(보물)**을 만들었다. 전남의 나주향교나 교촌의 다른 건물과 다르다. 사진에 보이는 정면과 맞배지붕의 옆면을 중심으로, 붉은 기둥·닫힌 세 칸, 흰 벽, 낮은 기단 석재와 중앙 양쪽 계단, 가까운 짧은 석재 포장·외부 석주 두 개를 구현했다. 실제 문을 열거나 내부로 들어가지 않는다. 위패와 실내, 외삼문·신삼문·동무·서무·명륜당, 경내 나머지 길과 담은 별개의 것으로 남겼다.

## 근거: 지붕과 좌표를 먼저 분리

- [국가유산 디지털 서비스](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1123717270000&ctptUid=13898859672646200579), [경주시 대성전 소개](https://www.gyeongju.go.kr/tour/page.do?chaNo=2513&cmd=2&mnu_uid=4797), [한국학중앙연구원 정면 사진](https://encykorea.aks.ac.kr/Article/E0070939) 및 [공개 정면 촬영](https://www.ohmynews.com/NWS_Web/View/img_pg.aspx?CNTN_CD=IE002951203): 남쪽 앞면, 3칸과 적갈색·흰색 구성, 양면짜리 맞배, 기와, 초석을 확인했다. 도장, 계절별 잔디 상태, 나무 가구와 쇠부속, 기와 갯수와 치수는 실측 근거로 단정하지 않는다.
- [OSM 향교 경내 면 1157435574](https://www.openstreetmap.org/way/1157435574)와 [대성전 해당 건물 1157435580](https://www.openstreetmap.org/way/1157435580), [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)에서 비교한 중앙 본동 지붕. OSM 원문 오기 ‘대상전’은 데이터 재현용으로만 기록하고 사용자 화면에는 공식 명칭 경주향교 대성전을 사용한다. 전면 각도는 공식 기록의 일반적인 남쪽 방향을 기본으로 OSM 건물 장변에 맞췄다. 약 17.4°의 모델 추정 방향은 현장 측정값이나 기록상의 각도와 같다고 주장하지 않는다. © OpenStreetMap contributors.
- 사진과 항공영상을 텍스처·번들·문서에 넣지 않았다. 사진 속 현판 문자 순서는 왼쪽부터 殿成大, 전통 표기 읽기 방향은 오른쪽부터 대성전이다. 글자는 Noto Serif CJK의 작은 글자 집합으로 새 메시를 만들었고 원 사진 필체와 원본 글꼴을 포함하지 않았다.

## 기술 개발기

- 중심 WGS84 위도 35.8312562, 경도 129.216942375. 경주 원점에서 동쪽 535.7042m, 북쪽 −82.7068m, 도시 시각 고도 88.3904m(2배 고도 모델의 장소 값 44.1952m). 근처 실제 DSM을 사용했고 지형, 산림, 차도를 교체하지 않는다. 중앙 석재를 도시 도로 메시와 겹치는 곳에 넣지 않았다. 수목 격자를 중심 주변 25점에서 확인했고 이 외관 구역은 나무 항목이 아니어서 수목 가리기도 사용하지 않는다.
- 실제 기존 GLB 각 메시의 보수적인 경계 상자와 비교하면 지점에서 교촌 최부자 뜰 자산까지 최소 약 38m, 동부 공개 정원까지 약 341m, 박물관까지 약 868m다. 월정교 프로젝트의 기존 지형/교문 가림 사각형은 이 자리를 포함하지 않는다. 주변 동·서무와 신삼문은 OSM 번호가 각각 다르며 손대지 않는다.
- 도심 원자료의 같은 건물로 만든 기존 프록시는 5개 외곽 꼭짓점에서 생긴 벽 10개와 기와 경사 6개 삼각형이다. AABB로 주변 건물을 자르지 않는다. 원래 모델의 외벽 좌표와 장방형 외곽, 용마루까지의 좌표를 재계산해 **실제 빌드 파일**에서 유일하게 귀속되는 면만 찾는다. 생성 단계 `scripts/derive-hyanggyo-proxy-source.py`, 실행 단계 `scripts/derive-hyanggyo-current-proxy.ts`; 정확한 좌표·재질·면수나 다른 에셋 소유와 충돌 시 오버레이를 건너뛰며 원 지형·프록시는 보존한다. 테스트는 현 작업용 city-detail과 별도로 다시 압축한 파일 둘 다로 동적 재도출을 확인했다.
- 노드 `hyanggyo-daeseongjeon-focus`, 장소 `hyanggyo-daeseongjeon`, 웹 `assets/hyanggyo-daeseongjeon-exterior.glb`, Blender [15회차 편집 원본](../../../models/gyeongju-night-facilities-15.blend). 다른 경로의 대상 DSM을 검사할 경우 `HYANGGYO_PROJECT_CITY`를 지정한 후 `node --test tests/hyanggyo-daeseongjeon-exterior.test.mjs` 실행. 실제 배포 지형과 같은 지역 GLB에서 석판 4점, 모델 위치·경계·지붕, 16면의 소유권, 타 SHA/겹침/유실 시 자동 비활성화를 확인했다. 이 문서의 Cycles 검증 컷은 작업 모델을 도시 DSM 위에 배치한 것으로, 주변 시설은 렌더하지 않았다.

| 남쪽 정면 | 맞배 옆면 |
|---|---|
| ![대성전 정면 렌더](../../renders/hyanggyo-daeseongjeon-front.jpg) | ![대성전 맞배지붕 렌더](../../renders/hyanggyo-daeseongjeon-gable.jpg) |

[15회차 Blender 원본의 대성전 장면](../../../models/gyeongju-night-facilities-15.blend). 대한민국의 공식 지정 이름을 장소명에 쓰고, 자료에 있는 OSM 명칭의 오타는 모델 명판에 반영하지 않는다. [정면의 실제 WebGL 화면](../../renders/hyanggyo-daeseongjeon-browser.jpg).
