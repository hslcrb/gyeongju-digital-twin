# 경주 금장대 · 2012년 복원 누각 외관

경주시 석장동 산38-9의 현재 누각을 공개 외관에 맞춰 별도 자산으로 만들었다. **정면 5칸, 다섯 열린 사이를 받치는 붉은 기둥, 검회색 팔작기와와 꺾여 올라가는 추녀, 청록빛 격자 난간, 金藏臺 현판, 바로 아래 석축**을 실제 메시로 구분했다. 현장에서 보이는 입면과 형산강 방향을 보는 고정 시점만 만들었으며 새 보행 경로나 수변 시설을 만들지 않았다.

![복원 금장대의 외부 자산, Blender Cycles](../../renders/geumjangdae-pavilion-exterior.jpg)

## 자료와 근사

- [경주시 2012년 복원 준공 기록](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1336&parm_bod_uid=89968&step=258), [경주시 문화관광 금장대](https://search.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=187&mnu_uid=4715), [경주 전망 포인트와 공개 시선](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4865). 현재 건물은 2012년 복원이다. 시의 약 18×10m 기단 참고값을 적용했으며, 옛 터나 보고서에 나온 추정 건물 전체를 재현하지 않는다.
- [한국관광공사 공개 정면](https://tong.visitkorea.or.kr/cms/resource/28/2757028_image2_1.jpg), [2024년 공개 사선 외관](https://ojsfile.ohmynews.com/STD_IMG_FILE/2024/0422/IE003291555_STD.jpg), [경주시 공개 시야 사진](https://www.gyeongju.go.kr/design/tour2019/img/sub/course/view29.jpg)에서 오른쪽부터 金藏臺 현판과 난간, 기둥과 처마 형태를 대조했다. 참고 사진·지도 타일·폰트 바이너리는 포함하지 않았다. 현대 누각의 기와 크기·단청 세부·옆면 비율은 시각용 근사다.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. [고고학 구역 1196816764](https://www.openstreetmap.org/way/1196816764) 및 [역사 표지 11104980876](https://www.openstreetmap.org/node/11104980876)는 현대 지붕 윤곽이 아니어서 직접 좌표로 쓰지 않았다. 시 관광 중심 핀도 참고 위치만 기록하고, [Esri World Imagery 공개 19단계](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) 지붕 중심에서 약 [35.86074385,129.20101047]과 장축 약 53.41°를 사용했다. 21.25×14.8m는 화면용 지붕 외곽의 디자인 근사다.
- 강 방향의 고정 시점은 [형산강 OSM 수계 353253952](https://www.openstreetmap.org/way/353253952) 방향만 사용한다. 기존 서천 좌안 상세는 흥무공원 남쪽에서 다른 범위를 담당하며, 금장대 바로 아래 수면을 모델링한 것이 아니다. 가까운 합류부 물·수위·남천·공공 교통·여객 시설·경로·조명 운영은 추가하지 않는다. 참고 렌더에서 강 방향의 지세는 표시되지만 별도의 가까운 수면을 넣지 않았다.

## 구현과 검증

- 월드 1단위 1km, x=동, y=높이, −z=북. 앵커 [−.9015678825,.0732588426,−3.1943615813]. 실제 gyeongju.glb 지역 DSM에 직접 레이캐스트해 기단 하단을 맞췄다. 현장의 단차를 측량하지 않았고, 렌더의 프로젝트 DSM 경사로 보이는 기단 노출이 실제 높이와 같다고 단정할 수 없다.
- 월드 편집용 Blender 및 GLB에는 누각 외부 자산만 있다. 지역 DSM, 형산강, 서천, 길, 보행선, 수면을 변경하거나 자르지 않는다. 강 방향과 외부 보는 고정 시점은 위치 JSON에 기록했다. 별도의 경내·수변 동선으로 이어지지 않는다.
- 재현: `scripts/derive-geumjangdae-pavilion.py`로 공개 항공·OSM 도형을 바탕으로 앵커 배치, `scripts/sample-geumjangdae-pavilion.ts`로 실제 기존 지표 접점을 추출, Blender의 `scripts/build-geumjangdae-pavilion.py`가 editable .blend와 Cycles 2컷을 만든다. 웹 GLB는 gltfpack -cc -kn -ke -vpf -vn 12로 압축한다. `scripts/verify-geumjangdae-pavilion.blender.py`와 `tests/geumjangdae-pavilion.test.mts`는 Blender 재열기 및 Meshopt 재로딩에서 열린 기둥·지붕·앵커·기단 접지를 확인한다.

![공개 누각 기둥 사이에서 형산강 방향을 바라본 고정 시점, Blender Cycles](../../renders/geumjangdae-pavilion-vista.jpg)

[13회차 Blender 편집 원본의 누각과 고정 카메라](../../../models/gyeongju-night-facilities-13.blend). 지역 높이를 두 배 표시하는 웹의 장소 메타데이터와 이미 표시된 높이를 담는 Blender 카메라를 분리했다. 실제 브라우저에서 기둥·난간이 사진 시점에 보이는 것을 확인하고 회귀 검사에 두 카메라의 원래 눈높이와 표적을 포함했다.

![고정 시점 WebGL 검수, 1280px Chromium](../../renders/geumjangdae-vista-browser.jpg)
