# 경주 서라벌문화회관: 금성로에서 보이는 정면

사정동 **금성로 236의 서라벌문화회관**이 대상이다. 동부동 관광 안내에 남은 옛 경주문화원·향토사료관은 2022년부터의 경주문화원 원사와 다르다. 현재 문화원은 공식 자료에 사정동 첨성로 29로 게시되지만, 새 청사 등과 섞여 현재 정면 사진을 확실히 귀속하기 어려워, 도시 안내에서 확인되는 별도의 시민 문화시설로 범위를 바꿨다. 금성로의 서라벌문화회관은 경주예술의전당이나 경주교육지원청도 아니다.

## 근거

- [경주시 평생학습가족관 시설 안내](https://www.gyeongju.go.kr/gjlll/sorabol/html.do?menu_idx=1), [경주시 2025-11-20 포토뉴스·사진](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1331&pageNo=42&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=308819&parm_mnu_uid=0&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchSDate=1960-01-01&step=258), [경주시 제공 사진이 실린 보도](https://v.daum.net/v/20251120163324190), [공개 정면 사진](https://www.jungto.org/pomnyun/view/85719): 1977년 개관한 시설의 본동, 길고 얕은 어두운 지붕의 들린 모서리, 밝은 길쭉한 처마, 적갈색 상부 패널, 줄지어 있는 경사 유리와 글자판 확인. 야간 밝기는 당시 사진으로 확인하되 설치 위치·운영 방식·행사 투사 도안은 옮기지 않았다.
- [경주시정 문화원 이전 기록](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1336&parm_bod_uid=276660&step=258), [경주문화원 공식 사이트 주소](https://www.gjucc.or.kr/web/user.php?xque=terms): 동부동·사정동 문화원 위치 혼동을 피했다.
- [OSM 본동 1167498411](https://www.openstreetmap.org/way/1167498411), [OSM 시설점 368874490](https://www.openstreetmap.org/node/368874490), [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)의 z18 영상에서 건물의 긴 축과 포장·별동을 비교했다. © OpenStreetMap contributors. 건물 모델은 본동의 보이는 면에 한정되며 지붕 포함 높이, 재질 색·벽돌 줄눈, 처마와 입면 높이·비율은 사진 기반 작업값이다. 사진을 GLB 텍스처로 쓰거나 원본을 배포하지 않았다.

## 만들고 확인한 것

본동 정면의 구조 기둥, 벽돌과 줄눈, 불투명한 유리 및 외부 프레임, 경사 유리 차양, 입구 짧은 돌출 차양·한글 명판을 메시로 만들었다. 기계로 기능하는 출입문이나 내부, 낮은 인접 별동, 개인 동선, 기존 차량면이나 주차장은 만들지 않았다. 앞의 짧은 석판은 실제 도시 DSM에 둔 뒤 도로·초지 면과 겹치는 석판은 제거했다. 작은 샘플의 수목 격자를 조회했을 때 본동 영역은 나무로 분류되지 않아 기존 산림에는 손대지 않았다.

- 중심 WGS84 위도 35.838806175, 경도 129.20777595. 월드 좌표 동쪽 −290.6476m, 북쪽 756.8121m, 시각 높이 77.4160m. 높이에 2배 배율이 걸린 Places 저장값은 38.7080m다. 현장 표고가 아니다.
- 장소 키 `sorabol-cultural-hall`, 문자 그대로의 초점 `sorabol-cultural-hall-focus`, 파일 `assets/sorabol-cultural-hall-exterior.glb`, 원본 [14회차 편집 원본](../../../models/gyeongju-night-facilities-14.blend). 빌더는 Noto Sans CJK의 이름 글자만 잘라 제공할 수 있고 변환한 메시만 내보낸다. 원래 글꼴 파일은 포함하지 않는다.
- **겹치는 기존 도시 프록시:** 월드의 원본 OSM 건물 1167498411에 해당하는 지붕 6면과 벽 16면만 후보로 삼았다. 주변 건물을 네모로 일괄 지우지 않는다. `data/sorabol-proxy-source.json`은 외곽 정점·표고와 주변 귀속 후보이며, `deriveSorabolCurrentProxy`는 매 빌드 실제 `city-detail.glb`로부터 새 SHA·기준 및 새 인덱스 순번을 계산한다. 알려진 다른 3개 소유자와 겹치는지 검사한다. 파일이 달라졌거나 정확한 면 판별에 실패하면 새 오버레이를 적용하지 않고 기존 도시를 유지한다. 주변 외곽을 오리지널로부터 재추출하는 도구 `scripts/derive-sorabol-proxy-candidates.py`도 포함했다.
- Node 4건으로 Meshopt, 포장 접지, 타 소유자 대조 및 변형 바이너리에서 재도출, 잘못된 소유자/중복/손상/누락에서 기능이 중단되는 것을 확인했다. Chromium 실제 WebGL 검증용 별도 HTML에서 대응하는 실제 도시 파일과 오버레이를 읽고 미리 만든 고정 번호가 아닌 실행 시점 검증 마스크로 1280×768, 390×844를 검사했다. 이는 독립 검증 뷰이며 운영 배포 성공 여부와 다르다. 테스트할 때 `SORABOL_PROJECT_CITY`에 대상 도시 GLB를 지정할 수 있다.
- 아래 Cycles 렌더는 도심 전체 복원이 아니라 모델과 도심 DSM의 표면 정합을 보는 컷이다. 야간의 황색은 자료에서 볼 수 있는 인상을 표현했을 뿐 시설의 실제 조명 설정이나 투사를 재현하지 않았다.

| 주간 정면 | 조도와 처마가 보이는 측상방 |
|---|---|
| ![서라벌문화회관 정면 작업 렌더](../../renders/sorabol-cultural-hall-front.jpg) | ![서라벌문화회관 야간 작업 렌더](../../renders/sorabol-cultural-hall-dusk.jpg) |

메인 뷰어의 첫 렌더에서는 빈 배치 노드를 확대해 주변 도로만 보였다. 기준 높이를 2배로 표시하는 규칙을 거꾸로 변환하고, 사진을 검사한 공용 앞뜰 방향의 카메라를 고정해 본동 전체가 프레임에 들어오는 것을 확인했다.

![실제 기본 뷰어의 금성로 외관 WebGL 화면, 1280px](../../renders/sorabol-cultural-hall-browser.jpg)
