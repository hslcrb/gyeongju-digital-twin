# 나정고운모래해변 · 백사장 뒤쪽 마른 모래와 잔풀 경계

나정고운모래해변의 **중부 서쪽, 기존 솔밭과 백사장이 만나는 낮은 모래·잔풀 경계 한 구간**만 보강했다. 현장에서 수면과 만나는 해안선, 마른 모래 전체, 포말·파도, 해변 셰이더, 기존 솔밭/경관로, 주변 시설은 수정하지 않았다.

![백사장에서 바라본 기존 솔밭 방향의 낮은 경계, Cycles](../../renders/najeong-sand-fringe-sand.jpg)

## 확인한 것

- 위치와 잔잔한 모래, 해변 뒤 공개 송림: [경주시 문화관광](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=262&mnu_uid=4715), [한국관광공사 열린관광](https://access.visitkorea.or.kr/ms/detail.do?cotId=6f1b1345-7a1f-4d98-8f5f-b6b5c6681bef). [경상북도 해변 안내](https://www.gb.go.kr/Main/open_contents/section/gboti/page.do?LARGE_CODE=1090&MEDIUM_CODE=10&SMALL_CODE=50&mnu_order=2&mnu_uid=15703)를 대조해 북쪽 전촌과 구분했다.
- [2026년 현장 사진이 있는 나정리 기사](https://www.yeongnam.com/web/view.php?key=20260501026381323)의 해변·송림 두 컷에서 낮은 마른 모래에 잔풀이 불규칙하게 섞인 모습과, 해변 남쪽 별도 항구의 호안이 인공 구조물인 점을 확인했다. [Esri World Imagery 공개 지도](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) 18단계에서 서쪽의 가느다란 경계를 추적하고 [OSM 564995118](https://www.openstreetmap.org/way/564995118) 백사장 및 길을 대조했다. © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. 사진·지도 타일은 모델 재질이나 배포 파일에 넣지 않았다.
- 남단의 회백색 직선형 호안과 돌·콘크리트는 자연 갯바위로 판정할 충분한 근거가 없어 생성하지 않았다. 전촌·오류고아라와 작업 범위는 겹치지 않으며, 해안 GLB에 기존 RockShelf 노드는 송대말에만 존재한다. 나정 백사장 뒤 접점은 바람이 조성한 자연 사구라고 단정하지 않는다. 시설·길·노출 위험·해수 수심·조위·실시간 파고를 재현하지 않았다.

## 구현과 검증

- 모델상의 폭은 약 7.8m, 길이 약 80m. 실제 폭·표고를 실측한 것이 아니다. 활성 기존 지형에서 읽힌 마른 모래 및 육지 높이에 중앙부 약 4~15cm 이내의 낮은 시각용 캡을 더하고, 기존 메시 삼각형이 닿지 않던 점 7개는 바로 옆 높이를 보간했다. 경계는 약 2.4cm 아래로 자연스럽게 묻었고, 새 표면과 작은 잔풀만 들어 있어 기존 리소스의 해안선 수정, 물 교체, 절개가 없다.
- 바늘형 잔풀은 삼각형이며 이미지 투명판은 사용하지 않는다. 구간은 지도에서 확인되는 기존 경관로 바다 쪽에만 두었다. OSM 보행로 중심선과 가장 가까운 지점 2.67m, OSM 해안선과 최소 57.57m, 전촌 백사장 경계와 약 244m 떨어진다(프로젝트 평면 환산). 보행 시설로 해석하지 않는다. 렌더에는 비교용 기존 해안 표면이 보이지만 배포 바이너리에는 새 표면·잔풀 두 메시만 있다. 배경은 물의 정지 표현이며 앱의 실시간 물과 별개다.
- 월드 x=동, y=높이, −z=북이며 1단위는 1km. 앵커 [25.275, 0, 5.469]는 공개 자료 기반 기술 기준점이지 현장 경관·접근 좌표 안내가 아니다. 시점과 QA 샘플은 위치 JSON에 있다.
- 재현: [식재 배치](../../../data/najeong-sand-fringe-layout.json)로 `node scripts/sample-najeong-sand-fringe.ts out/najeong-base-sampling.json`을 실행한다. Blender의 `scripts/build-najeong-sand-fringe.py`로 생성한 뒤 gltfpack `-cc -kn -km -ke -vpf -vn 12`로 압축한다. `node --test tests/najeong-sand-fringe.test.mts`에서 실제 GLB의 접지·비접촉을 확인할 수 있다.

![잔풀 경계와 기존 백사장을 나란히 보는 Cycles](../../renders/najeong-sand-fringe-fringe.jpg)
