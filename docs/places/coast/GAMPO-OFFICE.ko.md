# 감포읍행정복지센터 본동의 공개 외관

## 범위와 근거

- **경주시 감포읍 감포로8길 14-8**, 감포읍행정복지센터의 현재 주소와 명칭은 [경주시 공식 찾아오시는 길](https://www.gyeongju.go.kr/village/gampo/page.do?mnu_uid=352)에서 확인했다. 위치는 읍 이름이 같은 다른 시설이나 학교가 아니라, 감포항에서 북서쪽으로 육지에 들어간 현 청사 본동이다.
- [공개 정면 사진: 경주포커스, 2021년 3월](https://www.gjfocus.co.kr/news/photo/202103/15489_26243_5421.jpg)의 건축 외피만 참조했다. 푸른 중앙 아치창의 방사형 분할, 두 날개의 2단 띠창과 돌 판재·세로기둥, 둥근 유리 모서리, 어두운 네모 캐노피와 두 원기둥이 구분된다. 공식 주소와 현재 공개 지도/위성 자료로 동일 건물인지 대조했으나 외관 재료나 출입구의 최근 변동까지 확인한 것은 아니다. 사진·사람·홍보 현수막·기관 로고는 자산에 포함하지 않는다. 시설 이름은 별도로 조형한 한글 메시다.
- [OSM way 1499891752](https://www.openstreetmap.org/way/1499891752), © OpenStreetMap contributors [ODbL 1.0](https://www.openstreetmap.org/copyright). 프로젝트 내 OSM 스냅샷의 본동 네 모서리를 사용하고, [Esri World Imagery 공개 항공 타일 z18/103113/225372](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103113/225372)로 장축, 정면 덧지붕과 남동 별동을 대조했다. 본동과 별동은 분리해 별동을 제외했다. 항공 영상은 재배포하지 않는다.
- OSM 레벨 1은 기본값과 같고 정면의 두 창 띠를 설명하지 못한다. 지붕·창 크기, 약 1.48m 모서리 반경, 11.65m 최고 높이, 유리색·시공 분할은 사진 비례 근사로, 실측이나 인허가 도면이 아니다. 측·뒷벽은 단순 석재 외피로 닫았다.
- 주변 대지·주차·계단·출입 및 운영 동선·설비·실내·경비·개인을 모델링하지 않는다. 감포초는 최신 공개 정면 사진을 확인하기 어려웠고 2026년 외벽 공사 기록이 있어 이 묶음에서 제외했다.

## 접지, 분리 렌더와 검증

- 상세 감포 assets/gampo.glb만 접지 참조로 사용했다. Git blob 1caaa25126985f1cd417d6427d67c86032983f56, 583,040 B, SHA256 b629580951fd27e6f53b6b5b71df00e354e7f5f2272655dc3fc74e1e55f75226. DSM 중심 39.341123 m, 발밑 네 점 39.515–41.860 m, 외피 기준점 40.94 m는 앱 표시 높이이며 현장 해발과 다르다. 단절 방지용 낮은 받침은 지형 안쪽까지만 뻗고, 바닥판을 넓게 덧대거나 도로를 바꾸지 않는다.
- 43.83×13.24m OSM 기준, 중심 [26228.6425,-2728.825], 회전 -0.41648677225 rad. glTF는 기존 앱 축 (easting,height,-northing) / 1000, Blender 원본은 편집용 로컬 m다. Blender 별도 콜렉션에는 기존 자산에서 추출한 지표·도로 삼각형이 프리뷰용으로만 있고, 본동 GLB 내보내기에서 제외한다.
- 기존 감포 OSM 프록시에서는 해당 면만 선택적으로 숨긴다. 네 꼭짓점과 같은 높이의 지붕을 대조해 벽 8면 768..775(860면/1666정점)과 지붕 2면 280..281(304면/430정점)을 찾았다. 원래 packed mesh는 이 자리 OSM 점과 최대 0.85m 차이가 있어 0.89m 반경의 서로 교차하지 않는 네 꼭짓점을 고른다. 동일 옛 지붕 고도 및 원본 SHA, mesh index/정점 수도 검증한다. 원본이 다르거나 로드되지 않으면 프록시를 보존하고 외피는 숨긴다. 지형·도로·물·시장·용굴·용오름·방파제 GLB는 그대로다. 감포의 기존 4개 상세물과의 바운딩박스 비중첩을 검증했다.
- 편집용 models/gampo-office.blend 257,447 B / 17개 명명된 외피 메시. Meshopt assets/gampo-office.glb 92,360 B, 9,088 삼각형, 최적화 전 50→13 primitives와 13 재질. 방사형 창틀, 석재 줄눈과 둥근 모서리는 이미지 평면이 아닌 메시이고 반사색은 불투명판이다. 렌더는 [전면](../../renders/gampo-office-facade.jpg), [아치창](../../renders/gampo-office-arch.jpg) 실제 Blender Cycles, [브라우저](../../renders/gampo-office-browser.jpg)는 실제 앱의 Chromium이다.

### 실행

    node scripts/inspect-gampo-office.ts
    blender -b --python-exit-code 1 --python scripts/build-gampo-office.py -- out/gampo-office --render
    node_modules/.bin/gltfpack -i out/gampo-office/gampo-office.glb -o assets/gampo-office.glb -cc -vp 16 -vn 10 -km
    node --test tests/gampo-office.test.mjs
    npm run build
    CHROMIUM=/path/to/chromium node tests/browser-gampo-office.ts
    CHECK_PROXY_FALLBACK=1 CHROMIUM=/path/to/chromium node tests/browser-gampo-office.ts

브라우저 검사는 상세 링크의 단일 모델 요청, 감포 원본 활성 여부, 일치한 프록시 10면 대체와 원본 해시가 바뀌었을 때의 상세 비활성화를 확인한다.

웹과 Blender 양쪽에서 원 감포 파일을 그대로 남긴다. 원본 감포의 바깥 삼각형 인덱스를 모두 대조하고 해당 10면만 조건부로 제외한다. 두 외피에 동일한 인덱스가 지정되는 실수는 합성 전에 막는다. Chromium에 유효하지만 해시만 다른 원본을 제공하면 이전 감포와 원 본동 프록시가 남고 상세 외피는 숨겨졌다. 실제 Blender에서 원래 지형과, 확인된 10면이 제외된 입력을 각각 열어 이와 같은 두 표시 상태를 확인했다. 장소 근거는 공개 사진이며 기관이 촬영한 공식 사진이라고 주장하지 않는다.
