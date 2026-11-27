# 황리단길 스컹크웍스 · 포석로 1058-3 외관과 한옥 마당

포석로에서 보이는 스컹크웍스 황리단길점의 세 동과 그 사이 마당을 재현했다. 초록 지붕이나 멀리서 보이는 한옥 모형이 아니라, 도로에서 다가갈 때 보이는 마당 쪽 처마, 목재 창호, 판석과 야외 의자가 각각 실제 Blender 메시다. 서쪽 인접 점포인 료미(포석로 1058-1)와 기존 도로, 황남시장 주변은 그대로 둔다.

## 현장 사진으로 확인한 것

- [경주시 문화관광의 점포 소개](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=27&mnu_uid=4812)와 [경주시 공개 외관 사진](https://www.gyeongju.go.kr/upload/ckuploads/2020/20200204/5444BAAFDB6E4B26AAB82023F77A2023.jpg)에서 주소, 3개 동, 차도에서 열린 앞마당, 나무 주위 돌밭, 연한 등받이 의자, 흰 기단 담과 회흑색 기와, 목재 창호의 대비를 읽었다. 2020년은 사진 경로의 게시 자료 연도이지 촬영일 확정이 아니다.
- [스컹크웍스 업체 프로필](https://www.daangn.com/kr/local-profile/%EC%8A%A4%EC%BB%B9%ED%81%AC%EC%9B%8D%EC%8A%A4-9thbhgt2udvz/)에 표시된 해당 지점의 주소와 [매장 공식 채널](https://www.instagram.com/skunkworks_official/)을 확인하고, [2025-05-04 방문 후기](https://gosary.tistory.com/260)의 실제 바깥 사진에서 길가의 흰 낮은 담, 바닥 디딤석, 우측 나무 창호의 격자와 긴 처마 밑을 교차 확인했다. 조명 모습이 나온 후기는 창과 담의 형태를 판독하는 데만 썼다. 현재 영업 여부나 조명 명세를 확인한 것은 아니다.
- 정확한 점포 식별은 [OSM 상점 노드 11539409273](https://www.openstreetmap.org/node/11539409273), [오른쪽 동 1481128744](https://www.openstreetmap.org/way/1481128744), [왼쪽 동 1481128745](https://www.openstreetmap.org/way/1481128745), [뒤쪽 동 1481128746](https://www.openstreetmap.org/way/1481128746)을 대조했다. [료미 1481128754](https://www.openstreetmap.org/way/1481128754)는 다른 외곽이다. OSM 지도는 평면 위치와 범위의 근거다. 지붕 높이, 곡률, 의자 배치, 표면 재질, 수종, 실내 구조는 측량 자료가 아니므로 모델의 근사 또는 의도적인 생략이다. © OpenStreetMap contributors, ODbL.

## Blender에서 만든 부분

1. **세 외관과 지면:** 높이는 기존 `terrainland`의 삼각형에서 읽었다. 각 동별 지붕을 한 덩어리 박스로 덮지 않고 길이·방향·높이·경계를 별도로 맞췄다. 마당을 향한 면에는 유리 반사, 하단 목재 판, 지지 기둥과 깊이가 있는 창호 격자를 따로 만들었다. 사진으로 해석하지 못한 뒤쪽 면은 단순한 외벽이다. 주문 구역이나 좌석 공간의 실내 모형은 없다.
2. **처마와 지붕:** 추녀 쪽 높이를 점진적으로 바꾸고, 골을 만드는 암키와 판과 이를 덮는 반원형 수키와를 분리했다. 가까이서 보이는 노출 표면, 물끊기 끝, 용마루, 둥근 서까래 단면은 실제 메시다. 기와 아래에 가려진 반복 밑면은 만들지 않아 웹 모델에서 삼각형을 줄였다.
3. **마당:** 판석 가장자리를 잘라 생기는 선과 판석 두께를 모델링했다. 줄눈 아래는 지형에 맞는 별도 받침이다. 중심 나무는 지주를 두고 가지 말단에 작은 잎을 개별 메시로 만들었다. 주변은 목재·석재 질감, 돌 경계, 조금씩 돌아간 원탁과 등받이 의자로 나눴다. 수목은 사진에서 읽히는 줄기와 수관을 반영한 것이며 종까지 식별하지 않았다. 사람, 메뉴판, 홍보물, 사진 텍스처는 넣지 않았다.
4. **표면:** Poly Haven의 CC0 [Granite Tile 04](https://polyhaven.com/a/granite_tile_04), [Rock Boulder Dry](https://polyhaven.com/a/rock_boulder_dry), [Dark Wooden Planks](https://polyhaven.com/a/dark_wooden_planks)를 작은 알베도·노멀 텍스처로 가공했다. 기와용 어두운 알베도는 별도 보정 텍스처다. 텍스처는 .blend와 GLB 안에 있다. 실제 이 매장의 목재나 기와를 현장에서 스캔했다는 뜻은 아니다.

## 기존 거리와의 합성 검증

- 도시 모델의 벽·지붕에서 각 삼각형의 좌표와 해당 면 재질을 원래 OSM 외곽으로 계산했다. 모델이 준비될 때만 해당 점포의 벽 36장과 지붕 16장, 총 52개 삼각형을 가릴 수 있다. 원본 `city-detail.glb` 내용을 변경하지 않는다. 뒤 지붕과 앞 동의 지붕이 같은 이름으로 뭉쳐 있어도 각 삼각형을 주소·좌표로 구분한다. 검산에 잡힌 인접 건물 22개 외곽(료미 포함)은 바뀌지 않는다. 중복 소유권 주장이 있으면 장애를 숨기지 않고 해당 대체 레이어 준비를 거부한다.
- 최종 패킹한 모델을 Three.js와 Meshopt로 해제하고, 원도심 도로, 남겨 둔 인접 건물 면, 상세 료미 GLB에 수평 투영을 대조했다. 1,339개 원본 후보에서 양의 면적 겹침은 0개였다. 실제 아스팔트 삼각형을 자기 자신과 비교하여 충돌이 검출되는 대조 검사를 함께 한다. 단, 원본 도로와 공개 지도 좌표가 현장에서 항상 센티미터 단위로 동일하다는 뜻은 아니다.
- 아래 두 Cycles 렌더는 실제 기존 도시·도로·료미 자산에서 꺼낸 같은 공간을 같은 렌즈로 찍었다. 다른 것은 대상 52개 기존 면과 새 외관을 교체한 여부뿐이다. 재질이 있는 단독 GLB도 디코딩을 검사했다. 여기 보이는 스틸은 실제 운영 웹 화면이나 야간 현장 사진이 아니다.

| 기존 단순 외곽 | 외관과 마당 추가 |
| --- | --- |
| ![포석로에서 본 원래 건물 외곽](../../renders/skunkworks-before.jpg) | ![동일 렌즈로 본 세 한옥 동과 마당](../../renders/skunkworks-after.jpg) |

![마당 가까이에서 본 개별 판석과 조립한 지붕·목재 창틀](../../renders/skunkworks-courtyard.jpg)

## 다음 카페 후보

| 후보 | 실제 자료 | 추가하기 전 남은 확인 |
| --- | --- | --- |
| **카페 능**, 포석로1068번길 3 | [경주시 자료](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=26&listType=list&mnu_uid=2501&pageNo=29&sortKwd=name&srchKwd=), [주소가 일치하는 실제 사진 후기](https://k-sein.tistory.com/158) | ‘황남탕’ 옛 간판과 옥상 난간이 핵심. 시대가 다른 사진에서 같은 외관을 짝지은 뒤 점포와 인접 가게의 외곽을 확정해야 한다. |
| **가배향주**, 포석로 1063 | [경주시 로스터리 소개와 외관](https://search.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=6866&mnu_uid=2287) | 현행 전면 모델을 유지한다. 후속은 회색 벽돌·깊은 유리 프레임의 치수와 보도 출입구 정합. 스컹크웍스처럼 일괄 기와 형태로 바꾸면 안 된다. |
| **올리브**, 사정로57번길 7-6 | [경주시 정원 사진](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=7295&listType=list&mnu_uid=2287&pageNo=1&sortKwd=&srchKwd=), [정원과 입구가 보이는 방문 후기](https://jamb0ng.tistory.com/entry/%EA%B2%BD%EC%A3%BC%ED%99%A9%EB%A6%AC%EB%8B%A8%EA%B8%B8-%EC%B9%B4%ED%8E%98-%EC%98%AC%EB%A6%AC) | 기존 점포 모델을 바꾸지 않았다. 후속은 입구 돌담에서 본관과 별채 정원 경계·큰 나무 위치. |
| **비화커피**, 사정로50번길 6 | [경주시 상점 목록](https://www.gyeongju.go.kr/hwangridan/user/storeList.nm?tpbizNm=%EC%B9%B4%ED%8E%98), [업체 측 시설 사진과 글](https://www.daangn.com/kr/local-profile/%EB%B9%84%ED%99%94-wnp41jdtqn2m/) | 자개 인테리어보다 경계와 현판 먼저. 반대편 골목 사진 확보 후 위치가 불확실한 뒷마당·후면은 생략한다. |

## 다시 만들기

```sh
node scripts/extract-skunkworks-host.ts assets /tmp/skunkworks-host.json
blender -b -t 6 --python-exit-code 1 --python scripts/build-skunkworks-exterior.py -- \
  --plan data/skunkworks-facade-source.json --host /tmp/skunkworks-host.json \
  --materials assets/materials/skunkworks --out /tmp/skunkworks
npx --no-install gltfpack -i /tmp/skunkworks/skunkworks-raw.glb \
  -o assets/skunkworks-hanok-exterior.glb -cc -vp 13 -vt 12 -vn 9 -kn -km
node --test tests/skunkworks-hanok-exterior.test.mjs
```
