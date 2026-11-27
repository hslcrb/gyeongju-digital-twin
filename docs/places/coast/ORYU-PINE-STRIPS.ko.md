# 감포 오류고아라해변 · 백사장 뒤 두 솔숲 조각

기존 gampo-nature-coast가 백사장·젖은 모래·기존 물 경계를 처리한다. 이번에는 오류고아라해변 **중부 육지 쪽, 사이가 트인 두 개의 좁은 솔숲 조각**만 별도 자산으로 만들었다. 기존 소나무 샘플은 편집 원본의 렌더용이었고 웹에는 내보내지 않았다. 웹 전역 숲의 24m 피복 셀을 조회해 기존 숲과의 중복도 피했다. 다른 감포 해변, 시설, 토지 접근 정보, 기존 지형과 해안선·파도·포말은 수정하지 않았다.

![백사장에서 본 솔숲의 Cycles 렌더](../../renders/oryu-pine-edge.jpg)

## 근거와 범위

- [경주시 문화관광](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=260&mnu_uid=4715) 및 [한국관광공사 열린관광](https://access.visitkorea.or.kr/ms/detail.do?cotId=8421f6a9-0d35-452b-8287-b7b28c0c7ec1)은 오류고아라해변의 모래 뒤 솔숲 존재를 확인하는 공개 원천이다. [경주시의 공개 현장 사진](https://www.gyeongju.go.kr/gyeongjuimage/page.do?cmd=2&con_uid=655&mnu_uid=2435&pageNo=4)과 [Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) 18단계에서 해변에 맞닿은 가늘고 비정렬된 두 수관 구획과 사이 공백을 비교했다. 원본 사진·타일은 배포물이나 재질에 포함하지 않는다.
- 지도 [OSM 569372453 백사장](https://www.openstreetmap.org/way/569372453), [1499100794 공영주차장](https://www.openstreetmap.org/way/1499100794), [1499100796 서비스 길](https://www.openstreetmap.org/way/1499100796)을 공개 자료와 겹쳐 나무 **중심**을 피했다. © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. ESA WorldCover 기반 전역 숲의 기존 셀은 각 후보 중심에서 5m 여유까지 제외했다.
- 두 항공윤곽은 약 **1,462m² / 1,229m²**다. 이는 수관의 화면상 근사 범위이지 공식 숲 경계·면적이나 현장 측량 결과가 아니다. 두 숲 사이 공백을 가로지르는 수목 줄을 넣지 않았다. 개별 수목의 개수, 나이·높이, 정확한 수종이나 현재 바람은 확인값이 아니다. 해안 바람에 비대칭으로 자라는 소나무의 인상만 냈다.
- 43개(북쪽 23, 남쪽 20)의 서로 다른 뿌리 중심과 몸통에 굽은 가지를 붙였다. 뿌리와 잎은 동일한 고정 좌표를 쓴다. 알파 카드·빌보드·거리마다 다른 나무로 바꾸지 않고 색이 다른 **실제 바늘 잎 리본**을 사용한다. 화면에서 판독할 수 있도록 낱 잎 폭은 과장했다. 대조 렌더의 바다는 고정 주변 면이며 앱의 파도·포말을 재현하거나 파고·조석·수심을 주장하지 않는다. 바람에 의한 모래 사구의 정확한 지형을 신설하지 않았다.

## 접합 및 재현

- 월드 1단위=1km, x=동, y=높이, −z=북. 기준 [26.918, 0, 1.215]. 실제 배포된 앱의 Terrain_GampoNature_북부를 대상으로 아래 방향 광선을 쏴 각 나무의 지면을 맞췄다. 실측 표고 자료가 아니다.
- 기존 지형·물·셰이더에는 마스크 추가 0, 변경 0. 조립용 웹 GLB에는 43개 수피/43개 잎 묶음이 있고, 편집용 Blender에는 대조 지형·카메라·조명도 들어 있다. 배포 GLB에는 기존 해변이나 물이 중복되지 않는다.
- 저장소의 [두 솔숲 대표 위치](../../../data/oryu-pine-stand.json)와 기존 해안 GLB를 `node scripts/sample-oryu-pine-ground.ts out/oryu-pine-ground.json`으로 샘플링한 뒤, `blender -b --python-exit-code 1 -P scripts/build-oryu-pines.py -- out/oryu-pine-ground.json out/oryu`로 만든다. `scripts/export-oryu-pines-web.py`는 같은 나무·뿌리·가지와 잎 다발의 중심을 유지한 채 가까운 바늘 다발을 일부 줄인다. gltfpack은 `-cc -kn -km -ke -vpf -vn 8` 옵션. `node --test tests/oryu-pine-strips.test.mts`는 실제 Three.js/Meshopt 로딩, 좌표·접지·투명판 미사용을 검사한다.
- 웹 전역 숲 교체는 불필요하다. 포커스는 위치 JSON의 lookWorld와 cameraWorld를 사용한다.

![솔숲 두 조각과 사이 공백의 Cycles 렌더](../../renders/oryu-pine-canopy.jpg)
