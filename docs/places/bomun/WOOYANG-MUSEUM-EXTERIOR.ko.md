# 우양미술관 공개 정면 · 보문로 484-7

보문관광단지에서 실제 우양미술관 정면을 인식할 수 있도록, 공개 진입 쪽 밝은 돌벽, 낮고 높은 금속 채광 지붕, 검은 돌로 마감한 곡면 출입 볼륨과 유리 외피를 메시로 만들었다. 베이지색 입면, 어두운 석재, 낮고 넓은 진입부, 높이가 다른 은회색 지붕을 함께 읽을 수 있는 구간이다. 미술관의 운영 공간, 유리 안쪽, 전시 작품·조각, 카페 간판과 로고, 힐튼호텔 및 주변 다른 건물은 포함하지 않았다.

## 공개 근거와 동일 건물 확인

| 확인 자료 | 반영한 근거 |
|---|---|
| [우양미술관 공식 소개](https://wooyangmuseum.org/introduction), [공식 게시 전경](https://cdn.imweb.me/thumbnail/20250812/f1d5602a1585d.jpg) | 주소 **경주시 보문로 484-7 (신평동 370)**. 넓은 옅은 석재 면, 높이를 달리한 금속 지붕 열, 밝은 평캡과 어두운 곡면, 출입 쪽 포장. 직접 텍스처로 사용하지 않았다. |
| [한국문화원연합회 지역N문화: 현장 정면](https://ncms.nculture.org/exotic-museums/story/8753) | 곡면부 아래의 어두운 돌 판재, 입면 하부 유리와 밝은 세로 기둥, 평평한 출입 캐노피. 사진 속 단기 전시 포스터·전시 작품은 제외. |
| [경주시 경주문화관광](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4723) | 시설명과 현재 공개 안내 주소를 재확인. |
| [OpenStreetMap way 639679245](https://www.openstreetmap.org/way/639679245), [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) | 양쪽 지붕의 방향, 전면 후퇴부와 곡면을 항공(z18)·지물 외곽과 대조. 지붕 입면 규격은 항공의 화소 간격에서 역산한 측량값이 아니다. 인접 OSM 서비스 도로의 대표 선형과 상호 충돌을 검사했다. |

일부 공개 시설 목록의 같은 주소 POI가 남쪽 약 190m 부근에 찍혀 있다. 그것을 입면 위치로 쓰면 항공 속 본관과 일치하지 않는다. 공식 전경의 형태가 들어맞는 OSM 건물과 항공을 우선했고, 새 카메라 목표 WGS84는 **129.2858428440 E, 35.8414299478 N**이다. OSM 위치는 현장 측량 및 지적의 대체가 아니다.

## 재현 기준

* 낮은 지붕 4열과 높은 지붕 4열의 비대칭 곡선을 각각 폐합 메시로 만들었다. 긴 이음선은 연속 띠로 닫아 모든 띠가 구간별 벽체로 나뉘지 않도록 했다. 유색 조명·사진 텍스처 없이 밝은 아연색 금속, 회갈색 석재, 숯빛 돌과 녹청색 외피 유리의 서로 다른 반사와 거칠기를 적용했다.
* 석재 줄눈, 수평 캡, 세로 프레임·기둥, 옅은 평캐노피, 입구 유리·문짝·손잡이, 곡면부 낮은 다각형 채광 덮개까지 외부에서 보이는 정도만 구현했다. 줄눈 개수·문 분할·반사색과 지붕 높이는 사진 비례를 활용한 근사다. 고지대에서 보는 지붕 모습이 잘리거나 다른 건물과 이어져 보이지 않도록, 정면과 연결된 두 지붕에만 닫힌 단순 외피를 넣었다. 뒷면 인테리어·설비·통행은 재현하지 않았다. 유리는 실제 안이 보이지 않는 표면이다.
* 출입부의 좁은 포장 바닥만 만들었다. 실제 프로젝트 지역 DSM에서 렌더러가 사용하는 삼각형을 추출했고, 각 귀퉁이는 원 삼각형을 보간한 표면에서 약 7.5cm 높게 배치했다. 차량 도로나 공개 수면을 덮거나 조형물을 제거하지 않는다.
* GLB 좌표는 프로젝트 표준 원점 **129.211 E / 35.832 N**, X 동쪽, Y 높이, Z 남쪽, km 단위다. 누적된 지역 DSM의 시각 좌표계를 사용(편집 원본의 Z=0은 세계 시각 Y 208.64m), 실제 해발·실제 입출구 임계값은 아니다. 원본은 편집 편의를 위해 미술관 축 기준 미터를 유지했다.
* 기존 도로·호수·수목·지역 GLB는 변경하지 않는다. 기존 우양미술관 전용 프록시가 없는 현 프로젝트에서 마스킹·숨김도 추가하지 않는다. 관광단지의 다른 명소와 별도 wooyang-museum-exterior.glb에 있다. src/wooyang-museum-places.json의 공개 외관 바로가기는 지역 GLB와 신규 상세를 불러온 뒤 노출한다.

## 파일과 검증

* models/wooyang-museum-exterior.blend: 미터 단위 편집 원본. assets/wooyang-museum-exterior.glb: 월드 위치의 Meshopt 런타임 자산. 원본 사진과 원본 사진에서 가져온 텍스처는 저장소 자산에 없다.
* GYEONGJU_PROJECT_ASSETS=/path/to/gyeongju/assets node --test tests/wooyang-museum-exterior.test.mjs: 실제 GLTFLoader/Meshopt, 지표 샘플, 기존 지역 도로·수역 삼각형 분리, OSM 서비스 도로와의 최소거리, 인접 공개 시설 및 수목·보문호 변 레이어의 충돌 여부, 진입부 카메라 광선을 비교한다. 지역 운용 자산이 달라지면 먼저 이 테스트를 다시 실행한다. 개발 사본에서 실제 소스 GLB를 테스트했으며 Cloudflare 운영 서버는 변경·검증하지 않았다.

    node scripts/extract-wooyang-museum-ground.ts assets/gyeongju.glb data/wooyang-museum-ground.json
    blender -b --python-exit-code 1 -P scripts/build-wooyang-museum-exterior.py
    gltfpack -i out/wooyang-museum-exterior.raw.glb -o assets/wooyang-museum-exterior.glb -c -kn -km -ke -vpf -vp 20
    blender -b out/wooyang-museum-exterior.blend --python-exit-code 1 -P scripts/render-wooyang-museum-exterior.py

* [공개 입면 Cycles](../../renders/wooyang-museum-front-cycles.jpg) · [금속 지붕과 곡면 입구 Cycles](../../renders/wooyang-museum-roof-cycles.jpg). 두 렌더의 바닥은 원 DSM을 사용하며 보조 차도는 OSM 선형을 중성으로 표현한 검토 전용이다. 실사 배경 합성은 하지 않았다. Chromium 모바일·데스크톱은 실제 지역 GLB와 신규 GLB를 동시에 로드해 별도로 확인했다.

지도 지오메트리 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. 외부 항공·정면 사진은 대조용으로만 확인했고 재배포하지 않는다.
