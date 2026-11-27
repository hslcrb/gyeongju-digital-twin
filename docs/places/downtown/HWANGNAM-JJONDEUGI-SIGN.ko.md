# 포석로 1078 황남쫀드기: 오른쪽 창 위 간판만 다시 만들기

황남쫀드기 **포석로 1078, 황남동 283-2**의 서향 정면 가운데 오른쪽 창 위 간판만 수정했다. 황남샌드나 태종로 황남빵, 황금십원빵, 대릉원·울산 등의 별도 매장은 이번 작업과 관계없다. 한옥과 기와, 옆의 둥근 현판, 창호·붉은 하부, 문턱, 기존 도로·건물·다른 상점은 그대로다.

## 사진에서 확인한 차이

- [한국관광공사 상세 페이지](https://korean.visitkorea.or.kr/detail/ms_detail.do?cotid=a8264a27-3b43-4d3a-9f9b-d1312b293148)의 [정면 사진](https://cdn.visitkorea.or.kr/img/call?cmd=VIEW&id=e1ee7f09-08cb-478d-a40e-eb4fc10f7f61)에서 간판 오른쪽 배치, 폭과 상대 높이를 확인했다.
- [2026년 2월 같은 주소의 간판 근접 사진](https://d12zq4w4guyljn.cloudfront.net/750_750_20260201071904332_photo_acaebb7723d3.webp)에서는 하얀 글자 표면과 뒤의 짙은 입체 몸체가 달라 보인다. 받침은 글자 전체 높이만한 판이 아니라 글자 아랫부분을 받치는 낮은 채널이다. [2026년 6월 외관 사진](https://gosary.tistory.com/449)에서 이 배치와 따뜻한 처마 아래 빛을 대조했다. 표찰 좌측 마크는 사진 시점마다 다르므로 추적·복제하지 않았다. 원본 사진·브랜드 벡터·메뉴·상품·사람·실내도 배포물에 없다.
- [OSM 현행 way 1480931697](https://www.openstreetmap.org/way/1480931697)과 [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) 19단계에서 포석로 동쪽 건물과 원래 정면을 대조했다. © OpenStreetMap contributors, ODbL. 건축 외곽의 길이와 점포 간판 너비는 다른 값이다. 매장은 원래 패킹된 좌표와 각도를 그대로 썼다.

이전 Pack의 글자는 약 3.02m 폭이나 높이 약 22cm여서 다섯 글자가 가로로 늘어져 있었다. 오른쪽 창 위의 크기를 맞춰 1.8–2.1m 폭과 약 32cm 몸체 높이로 조정했다. ‘황남쫀드기’ 이름의 각 글자를 검은 케이스와 흰 앞면으로 분리해 직접 조판했다. 채널과 마감의 얕은 단차, 여러 금속 고정점과 좁은 노란빛 외장 띠도 별도 메시다. 사진 속 실측값은 없으므로 글자 크기·튀어나온 깊이·조명 세기는 근사다. 실제 전기나 배선을 모델링한 것이 아니다.

## 기존 자산을 통째로 수정하지 않는 이유

위치 키와 카메라는 기존 hwangnam-jjondeugi를 유지한다. 새 world-space GLB의 이름은 hwangnam-jjondeugi-sign.glb이다. 기존 hwangridan-streetfronts.glb 파일은 수정하지 않고, 새 GLB가 정상적으로 설치되었을 때만 원래 shop_hwangnam-jjondeugi 아래의 StoreSign / SignBacking_Steel / Icon_Chili를 표시하지 않는다. 원래 shop의 바로 아래인 세 메시의 이름·재질·점 개수·로컬 경계와 원래 상점의 위치·회전·배율까지 확인한다. 중복 노드, 좌표 변경, 다른 바운딩 박스, 교체 GLB 부재, 로드 실패에는 원래 표시가 유지된다. 교체 표시를 끄거나 제거하면 기존 표시 그대로 돌아간다. 붉은 원형 SideSign과 다른 점포의 동일 이름 StoreSign은 바뀌지 않는다.

통합에서는 city-detail.glb와 기존 상점, 새 GLB의 실제 로드 상태를 기준으로 src/jjondeugi-sign-ownership.ts의 updateJjondeugiSignOwnership을 기존 세계 합성 뒤에 호출한다. 새 Place나 자리를 추가하거나 도로·지형을 재단하는 마스크는 필요 없다. 기준 자료로 사용한 기존 팩 SHA-256은 4b5856d7d8d491efa4d19da7d1cb08867726421c2cd8afec313b501ff69bc2b8이다. 런타임 동작은 해시 문자열 대신 현재 로드한 해당 메시의 기하와 위치를 판별한다.

## 검증과 재현

- 기존 포장 투영과 동일한 처마 아래에만 있으며, 한 점도 기존 연속 처마 메시의 범위를 앞으로 벗어나지 않는다. 기존 도시 포장과 상세 도로의 실제 삼각형이 위에서 본 투영에 닿는 곳은 원래 처마 아래이며, 3차원으로는 보수적으로 2.13m 이상 분리된다. 도로 메시를 수정하거나 숨기지 않았다. 이 수치는 시각적 교차 검사로, 실제 통행시설 측정이나 안전기준 판정은 아니다.
- Node 테스트 다섯 가지로 실제 Meshopt 글자 눌림, 원래 상점 전체 중 3개 이외 표시 불변, 로드 실패/치수 어긋남 복원, 포장과의 간섭, 보행자 높이에서 글자가 기존 처마에 가려지지 않는지를 검사했다. 독립 Chromium 1280×768, 390×844에서 같은 GLB를 합성했고, 교체 배열을 껐다 다시 켜도 원래 간판으로 복귀하는지 확인했다.
- scripts/build-hwangnam-jjondeugi-sign.py를 Blender 4.3.2 headless로 실행하고 --font로 NotoSansCJK-Bold.ttc, --out으로 out/native를 지정한다. node_modules/.bin/gltfpack의 -c -kn -km -ke -vpf -vp 20으로 압축한다.
- JJONDEUGI_PROJECT_ASSETS=assets node --test tests/hwangnam-jjondeugi-sign.test.mjs 로 실제 주변 팩과 함께 재검증한다. 렌더는 압축 해제한 원 상점 GLB와 도시 DSM을 scripts/render-hwangnam-jjondeugi-sign.py의 --base, --terrain에 전달하고, --ground-script로 기존 road-ground.py를 사용한다. 실제 Cycles CPU 46 samples, 1310×780 두 시점이다. 원본 간판의 세 부품만 미리보기에서 끄고, 원래 창·한옥 부품을 그대로 합성했다.

![기존 외관에 합성한 간판 정면](../../renders/hwangnam-jjondeugi-sign-front.jpg)

![별도 흰색 글자와 검은 입체 몸체의 사선 근접 컷](../../renders/hwangnam-jjondeugi-sign-oblique.jpg)
