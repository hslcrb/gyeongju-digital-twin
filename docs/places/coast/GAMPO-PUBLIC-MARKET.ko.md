# 감포공설시장 · 해안 쪽 공개 외관

경주시 감포읍 감포로 115의 **감포공설시장**을 감포항 활어직판장·방파제·등대와 구분했다. 푸른 아치형 공용 현판, 가운데 절곡한 흰 지붕 날개와 붉은 꼭대기, 청록색 차양과 낮은 양쪽 입면을 만들었다. 해안 쪽 현판 앞의 작은 포장만 기존 감포 아스팔트에 맞췄다. 시장 내부, 개별 점포·상인 정보 및 영업현황, 내부 통로와 접근 안내는 포함하지 않는다.

![공개 입면의 Blender Cycles 렌더](../../renders/gampo-public-market-facade.jpg)

## 근거 / 근사

- [경주시 문화관광, 전통시장](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4826), [경주시 공개 정면 사진](https://www.gyeongju.go.kr/design/tour2019/img/sub/tradiMarket5.jpg), [한국관광공사 대한민국 구석구석](https://korean.visitkorea.or.kr/detail/ms_detail.do?cotid=bf7b91bc-7048-4db7-8e74-3c95acb324b2) 및 [공개 사진](https://tong.visitkorea.or.kr/cms/resource/28/2757128_image2_1.jpg). 공용 현판 한국어·영어·한자 표기, 아치, 양쪽으로 치켜올라간 외부 날개와 차양을 확인했다. 개별 점포 광고 대신 이름 없는 불투명 창호와 새로 그린 물결 무늬를 썼다. 사진을 텍스처로 포함하지 않았다.
- [경주시정뉴스 2024년 시장 창호 정비](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1335&parm_bod_uid=284110&step=258)는 정비 이력을 확인하는 근거로만 참고했다. 시장 내부 사진을 복제하지 않았다.
- [OSM 1500640493 공개 시장 범위](https://www.openstreetmap.org/way/1500640493)와 [Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) 18단계 외관 지붕 및 앞쪽 여유 공간을 대조했다. OSM 지역 범위는 건축 도면이 아니다. 위치 방향·지붕 분할·색·높이·포장 범위는 시각용 근사다. 공식 사진 촬영일과 항공 취득일이 다를 수 있고 현재 현장 상태나 실제 출입 안내가 아니다. © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL.
- 약 38m 폭·62m 깊이·약 8.5m 높이는 모델 치수다. 차양 뒤에는 짧은 차폐판 및 완전히 불투명한 외피만 놓았다. 현판 문자 메시는 Noto Sans CJK를 변환한 것이며 글꼴 로딩 없이 작동한다.

## 접합과 재현

- 월드 1단위는 1km, x=동·y=높이·−z=북. 앵커 [26.2817432533, .0135390103, 3.0888610849], 높이는 배포형 감포 gampo.glb의 지역 DSM 기준. 같은 자리 개요 DSM은 더 높으므로 **기존 감포 상세 지형을 먼저 마운트**해야 하며, 추가 지형컷·도로교체·건물 제거가 필요하지 않다. 기존 상세 지형의 원래 교체 규칙을 유지한다.
- 시장 하단 띠를 기존 지표에 묻어 붙였다. 외부 포장은 도로 옆의 국소 지표에 맞춘다. 비교용 기존 감포 지표 및 도로, 조명은 로컬 Blender 렌더 장면에만 있고 배포 GLB는 추가 메시만 담는다.
- 재현: node sample.mjs로 배포 감포 지형을 추출, Blender에서 build.py 실행, gltfpack -cc -kn -ke -vpf -vn 12로 압축. verify.py에서 Blender 재열기 및 외피·차양·문자 메시, verify.mjs에서 Three.js Meshopt 압축 재로딩 및 기존 지형·도로 접합과 불투명 차폐를 본다.

![외피와 지붕, 두 번째 Cycles 렌더](../../renders/gampo-public-market-roof.jpg)

현재 뷰어는 배포용 감포 상세 DSM이 올라왔을 때 시장을 같은 위치에 합친다. 재현 시 `node scripts/sample-gampo-public-market.ts out/gampo-market-terrain.json`으로 실제 지표를 확인하고, `scripts/build-gampo-public-market.py` 입력으로 사용한다. `node --test tests/gampo-public-market.test.mjs`에서 현장 표고 대신 실제 GLB 지표와 포장 면 비접촉을 다시 검사한다.
