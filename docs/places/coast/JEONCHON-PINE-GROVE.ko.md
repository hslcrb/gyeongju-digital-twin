# 전촌솔밭해변 · 지면에 맞춘 공개 해송 수관

해변 중부 뒤쪽 기존 동해안로 양옆에서 **공개 사진과 항공 영상으로 교차 확인한 두 수관 구획**만 보강했다. 두 구획에서 기존 일반 숲의 250m 개요 높이와 해변 전용 DSM 높이가 달라 공중에 뜨거나 묻히던 나무를 접지한 실제 메시로 바꿨다. 지역 해변 상세와 새 수관이 실제로 로딩된 뒤에만 같은 두 구획에서 기존 나무를 제외한다. 실패하거나 파일이 없는 경우 기존 숲을 유지한다. 이미 제작한 전촌 백사장·포말, 송대말, 전촌용굴, 나정 해변·오류고아라 배치는 변경하지 않았다.

![두 송림 구획의 Blender Cycles 렌더](../../renders/jeonchon-pine-edge.jpg)

## 공개 근거

- [경주시 여름경주 힐링스팟](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4863), [경주시의 공개 송림 사진](https://www.gyeongju.go.kr/design/tour2019/img/sub/pick6_img8.jpg), [경주시 감포 바다 느리게 걷기](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4742), [한국관광공사 열린관광 전촌솔밭해변](https://access.visitkorea.or.kr/ms/detail.do?cotId=eabc5f15-afbc-4b9a-a460-0f628fe36092). 공개 사진의 꺾이거나 기울어진 중·대형 소나무 줄기와 좁게 열린 앞부분을 참고했다. 사진을 재질에 넣거나 원본을 패키지에 포함하지 않는다.
- [Esri World Imagery 18단계](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)의 실제 녹색 수관 윤곽과 [OSM 564995119 백사장](https://www.openstreetmap.org/way/564995119), [569372452 동해안로](https://www.openstreetmap.org/way/569372452)를 대조했다. 길·자전거길·모래 위에 새 나무 중심을 놓지 않았고 도로와 포장은 내보내지 않는다. © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL.
- 두 구획의 범위는 약 1,686m² 및 2,468m²로, 실제 공원 행정 경계가 아닌 영상으로 좁힌 작업 면적이다. 17+22그루의 수관 뿌리·나무 간격·높이·세부 종은 조형용 근사다. 도로 상태, 지반·수심, 바람 변화, 파고·조위를 실측한 것이 아니다. 시점의 비교 지면에는 현 프로젝트 렌더의 높이가 반영되며 현장 고도라고 볼 수 없다.

## 접합, 교체, 검증

- 월드 1단위=1km, x=동, y=높이, −z=북. 기준 [25.220, 0, 4.951]. 기존 배포 gampo-nature-coast의 Terrain_GampoNature_남부 위에 수직 광선으로 39개 뿌리 접점을 잡았다. 바늘 리본과 끝가지·줄기 모두 실제 메시이고, 재생 거리에 따라 수관 중심이나 대체 빌보드를 바꾸지 않는다. 원거리 시인성을 위해 낱 바늘의 폭은 시각용으로 확대했다. 웹 압축 전에는 같은 가지 끝의 바늘만 규칙적으로 줄여 삼각형을 덜어냈다. 지형에 차지하는 범위는 기존 해변 상세 지형 안에만 있다.
- 기존 실제 전역 숲의 생성 규칙으로 93개 나무를 검사했다. 앱의 실제 해안 지면 대비 −12.84m~+13.92m 차이가 있었고, 새 구획 안 58개는 −12.84m~+7.56m였다. 이 구획의 일반 나무만 빼고 범위 밖 35개 비교 표본은 좌표와 기본 높이까지 그대로다. 요건을 충족하지 못한 모의 경로에서는 기존 93개 모두 그대로다.
- 지형·해안·물 재질 마스크는 추가하지 않는다. 새 GLB와 상세 해변의 실제 Mesh가 둘 다 있으면 해당 GLB를 노출하고 숲 교체 폴리곤만 활성화한다. 폴리곤은 forestReplacementPolygons/별도 footprints JSON에 있다. 오류와 호출 순서는 readiness.test.mjs에, 해변 DSM·뿌리·압축본 검사는 verify.mjs/verify.py에 있다. 모델을 내보낼 때 기존 해변 맥락·카메라·조명은 제외한다.

![송림 줄기와 바늘 메시, 두 번째 Cycles 렌더](../../renders/jeonchon-pine-canopy.jpg)

[Blender 편집 원본](../../../models/night11-full/README.md). 현재 뷰어는 두 지정 메시가 동시에 올라왔을 때만 숲을 교체한다. 재현할 때 `scripts/sample-jeonchon-pine-ground.ts`와 `scripts/build-jeonchon-pine-grove.py`를 사용한다. `node --test tests/jeonchon-pine-grove.test.mts tests/jeonchon-readiness.test.mts`에서 실제 지역판정과 실패·순서·원복을 검사한다.
