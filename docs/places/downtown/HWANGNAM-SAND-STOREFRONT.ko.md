# 황리단길 황남샌드 공개 정면

황리단길의 **황남샌드, 경주시 포석로 1074-2(황남동)**에서 도로 쪽으로 보이는 서향 입면 한 면만 제작했다. 태종로 783 황남빵 본점, 황남쫀드기·십원빵·올리브·노워즈·가배향주와 다른 지점이다.

## 자료와 모형 범위

- [운영사 DDJ Project 매장 페이지](https://www.ddjproject.co.kr/brand/%ED%99%A9%EB%82%A8%EC%83%8C%EB%93%9C)의 동일 주소와 옥외 사진에서 상호, 길고 얇은 적벽돌, 왼쪽 통유리, 어두운 차양 아래 오른쪽 입구, 오렌지색 돌출 간판, 유리 하단의 문구를 확인했다. [별도 정면 공개 사진](https://hand-over.tistory.com/240)으로 같은 입면의 색과 개구부 배치를 다시 비교했다.
- [한국관광공사 관광 콘텐츠 2989012의 공개 지도 사본](https://www.ktourmap.com/spotDetails.jsp?contentId=2989012), [OSM 접한 건물](https://www.openstreetmap.org/way/1480931698), [Esri 정사영상 레이어](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)를 비교했다. 관광 점의 좌표는 서쪽 도로에 인접하고, 실제 포커스는 도로 쪽 벽의 중앙에 맞췄다. [OSM 저작자](https://www.openstreetmap.org/copyright).
- 적벽돌을 줄마다 엇갈리게 놓고 얕은 모따기와 줄눈을 메시로 구현했다. 청회색 차양, 창틀, 문틀, 작은 외부 조명, 투명하지 않은 반사 유리와 문턱도 각각 만들었다. 한글 `황남샌드` 및 유리에 반복된 `THE SPECIALITY OF KYUNGJU`는 읽히는 내용만 입체 글자로 옮겼다. 폰트는 실제 로고를 파일로 복제하지 않고 Noto Sans CJK 윤곽으로 가깝게 만들었다.
- 폭 약 7.36m, 최고 높이 약 3.58m의 추정치다. 상세 치수·가로등 색·유리 반사 표현은 공개 사진 기반 근사이며, 카메라에 보이는 원본 사진·사람·상품·포스터·매장 내부·운영 정보는 자산에 넣지 않았다. 외벽을 뚫어 실내를 보이게 하지 않는다.

## 도시 씬 좌표와 연결

- OSM 기준 호스트 서쪽 벽의 중심은 원점 기준 동 `-107.375m`, 북 `550.47m`. 새 정면 피부의 중앙은 동 `-107.5595094775m`, 북 `550.4834630121m`, WGS84 `129.2098068807526, 35.836950616719875`다.
- Three.js는 km 단위이며 북쪽은 `-Z`. 도시 지표 시각 Y `79.18212890625m`, 장소 입력 고도 `39.591064453125`. 장소 ID `hwangnam-sand-storefront`, 루트 `hwangnam-sand-storefront-focus`, 카메라 방향 `[-.99734853,.13,-.07277304]` 권장.
- 적용은 기존 벽 앞에 얇은 독립 메시를 추가하는 방식이다. 기존 OSM 건물 전체와 추정 지붕, 인접 상가·도로·보도·수관은 그대로 남긴다. 호스트 메시나 지표를 가리거나 교체할 필요가 없다. 광역 비행 지면 메시에 넣지 않는다. 도로 반대편 포즈도 렌더 검증용이며 실제 통행 안내를 제공하지 않는다.

## 확인

실제 Meshopt GLB를 Three.js에서 읽어 간판 한글·유리 글씨를 메시로 확인했다. 기존 패킹 city-detail에서 가로와 높이를 조합한 20개 레이가 새 입면과 기존 벽·지붕을 차례로 맞혀 가림 없이 보존하도록 했다. 실제 포장 메시와 이전 황리단길 입면의 비중첩, DSM에서 문턱 접지를 검사했다. 두 컷은 Blender 원본의 실물 메시를 같은 시가지 DSM에 얹어 Cycles로 렌더링했다. 배경 지표의 색과 조명만 검토용이며, 실제 비교 사진이나 타 상점의 내부를 렌더에 보이지 않았다.

![황남샌드 정면 Cycles](../../renders/hwangnam-sand-public-front.jpg)

![차양·벽돌·유리를 확인하는 사선 Cycles](../../renders/hwangnam-sand-public-oblique.jpg)

```sh
blender -b -t 3 --python-exit-code 1 --python scripts/build-hwangnam-sand-storefront.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --font "$NOTO_CJK_BOLD" --out out/native
gltfpack -i out/native/hwangnam-sand-storefront.glb -o assets/hwangnam-sand-storefront.glb -c -kn -km -ke -vpf -vp 20
cp out/native/hwangnam-sand-storefront-metrics.json data/
HWANGNAM_SAND_PROJECT_ASSETS=assets node --test tests/hwangnam-sand-storefront.test.mjs
blender -b out/native/hwangnam-sand-storefront.blend -t 5 --python-exit-code 1 --python scripts/render-hwangnam-sand-storefront.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --metrics data/hwangnam-sand-storefront-metrics.json --out docs/renders
```

[19회차 Blender 편집 원본](../../../models/gyeongju-night-facilities-19.blend). 원 도심 상세 지면이 준비된 상태에서만 앞면을 표시하며 별도 겹침 마스크는 적용하지 않는다.
