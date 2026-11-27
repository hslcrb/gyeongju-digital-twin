# 경주시청 · 본관에 이어 신관·증축관·별관 외관

기존 경주시청은 돌기둥과 태양광 지붕이 있는 **본관 정면**, 그리고 서쪽 낮은 날개까지 표현했다. 사진에서 정면 오른쪽으로 크게 꺾이는 건물과 본관 뒤의 낮은 건물, 더 높게 보이는 후면 건물은 빠져 있었다. 이번에 본관을 다시 그리지 않고, 공개 사진에서 서로 구분되는 세 외피를 **같은 청사 GLB**에 추가해 건물 사이의 높이와 배치가 보이게 했다.

## 사진과 지도가 말해 주는 것

- 경주시 공식 [본관](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=1582), [신관](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=1583), [별관](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=1584)의 공개 공중 외관도를 사용했다. 사진에서 본관 오른쪽에 **동쪽으로 이어지는 신관**, 뒤쪽 낮은 **별관**, 그 오른쪽 뒤에 더 높고 태양광 배열이 있는 **증축관**이 각각 보인다. 시작 자료의 공공누리 제1유형을 따르며 원본 사진은 모델·렌더·저장소에 내장하지 않았다.
- [2025년 10월 공개 정면 사진](https://v.daum.net/v/20251015175513831)과 [2025년 7월 정면 사진](https://www.seoul.co.kr/news/society/health-welfare/2025/07/09/20250709500166)은 이전 본관 정면과 동쪽 접합부의 높이 차를 비교하는 데 썼다. 촬영·게시 연도가 다른 사진이므로 일시 홍보물, 차량, 사람, 표지 내용은 옮기지 않았다. 공중 사진의 실제 촬영 날짜나 이후 도색 변경은 단정하지 않았다.
- [OSM 청사 연결 외곽 1138401440](https://www.openstreetmap.org/way/1138401440), [별관 외곽 1333352590](https://www.openstreetmap.org/way/1333352590)에서 미터 지도를 만들었다. 본관 정면의 기존 기준 좌표와 53.58m 길이를 그대로 유지했다. 연결 외곽에서는 원 지도에 있는 14점을 사용해 신관·증축관 부분을 따로 자르고, 낮은 별관은 독립된 4점 외곽을 그대로 사용했다. 사진에 보이는 지붕 구분선을 참고한 분할과 높이는 근사다. [© OpenStreetMap contributors, ODbL 1.0](https://www.openstreetmap.org/copyright).
- 공개 외관만 다룬다. 부서도·실측 평면도·보호 시설·운영·통행 동선·실내 소품·주차 배치 등은 구현하지 않았다.

## 편집과 기술 선택

| 외관 | 모델에서 추가한 범위 |
|---|---|
| 신관의 남쪽 돌출부 | 밝은 석재 외피, 전면 창 띠, 하늘색 지붕 상단과 얕은 가장자리 |
| 신관 가운데 | 어두운 곡면 지붕의 정점 변형과 지붕 이음, 처마 경계 폐합, 공중 사진에 열린 옥상 바닥·녹지 부분 근사 |
| 뒤의 증축관 | 더 높고 밝은 외피, 보이는 방향의 짙은 녹청색 격자, 기준 지표와 뚜렷이 분리되는 태양광 행 |
| 뒤의 낮은 별관 | 독립된 긴 흰 외관, 저층과 긴 청록색 유리 띠의 리듬 |

초기 곡면 지붕은 위에서 보면 모양이 맞았지만 아래쪽 단면이 비어 있었다. 임의 내부를 채우는 대신 사진의 외피 폭에서 끝나는 마감 띠를 추가했다. 증축관의 태양광 행은 평평한 바닥 위에 떠 보이지 않도록 사선 경사를 받치는 지붕면과 외장 측면을 만들었다. 외피를 따라 작은 부재·창호 면을 붙이고 반사는 불투명 재질로 유지했다.

청사 뒤쪽을 보여 주는 기존 구도가 신관 가까운 끝을 잘라 두었다. 캠퍼스 기본 시점은 조금 더 위·뒤로 물리고 좁은 화면에서도 가로 시야를 확보했다. 이전 본관의 낮은 각도는 같은 청사 GLB를 쓰는 **경주시청 · 본관 정면** 시점으로 남겼다. 주변 지형, 광역 도로, 본관 앞면과 차양은 교체하지 않았다.

## 검증과 한계

- 기존 배포용 GLB의 **45개 메시**에 대해 월드 변환을 적용한 삼각형 좌표 지문을 비교했다. 하나도 바뀌지 않았고 **42개 메시**를 추가해 GLB는 **87개**가 됐다. Meshopt 압축 파일은 **1,382,640B**이며, 사진 텍스처·투과 실내·프리뷰 지면은 없다. 테스트는 위치 경계와 기존 면 전체 지문을 함께 검사한다.
- 실제 새 [Blender 파일](../../../models/gyeongju-cityhall-campus.blend)을 다시 열었다. 편집용 프리뷰 지면까지 **88개 메시**, 외부 링크 **0**을 확인했다. 아래 Cycles 전후는 같은 카메라·렌즈·조명을 썼다.
- 공개 OSM 도로 가까운 것 12개의 선분을 확인했다. 새 외곽이 도로 **중심선**을 가로지르지 않았고 가장 좁게 확인된 중심선 거리는 **4.538m**이다. 보도 경계 거리나 도로 실측 폭은 아니다. 전체 운영 도로 타일 검증을 대신하지 않는다.
- 청사 상세 링크를 통해 실제 로컬 Chromium **1280px / 390px**에서 한 번만 요청된 청사 GLB가 같은 장면에 들어가는 것을 확인했다. 비교에서는 청사 주변 레이어만 응답했다. 이 검수는 운영 배포나 모든 사각지대 모델링을 뜻하지 않는다.

| 같은 Cycles 카메라 | 본관·서쪽만 있던 상태 | 청사 외장 추가 |
|---|---|---|
| 양정로 쪽 위에서 본 청사 | ![변경 전, 본관과 낮은 서쪽 날개](../../renders/gyeongju-cityhall-campus-before.jpg) | ![변경 후, 본관·신관·증축관·별관이 연결되거나 분리된 배치](../../renders/gyeongju-cityhall-campus-after.jpg) |

- [1280px 실제 웹](../../renders/gyeongju-cityhall-campus-1280-browser.jpg) · [390px 실제 웹](../../renders/gyeongju-cityhall-campus-390-browser.jpg).

## 재실행

    python scripts/extract-cityhall-exterior.py --osm /path/to/public-osm-area.xml
    blender -b --python-exit-code 19 --python scripts/gyeongju-cityhall-exterior.blender.py -- /tmp/cityhall-before --scope main --proof --render
    blender -b --python-exit-code 19 --python scripts/gyeongju-cityhall-exterior.blender.py -- /tmp/cityhall-after --scope campus --proof --render
    node_modules/.bin/gltfpack -i /tmp/cityhall-after/gyeongju-cityhall-exterior.glb -o assets/gyeongju-cityhall-exterior.glb -cc -noq -kn -km
    node --test tests/gyeongju-cityhall-exterior.test.mts
    npm run build
    CITYHALL_ONLY=1 WIDTH=1280 CHROMIUM=/path/to/chromium SHOT_DIR=/tmp/cityhall-web node tests/browser-gyeongju-cityhall-exterior.ts
    CITYHALL_ONLY=1 WIDTH=390 CHROMIUM=/path/to/chromium SHOT_DIR=/tmp/cityhall-web node tests/browser-gyeongju-cityhall-exterior.ts
