# 경주 신라역사과학관 · 공개 석조 정면

경주시 하동공예촌길 33의 신라역사과학관에서 공개 사진으로 확인되는 **석재 아치, 층을 쌓은 양쪽 석벽과 회청색 입면 구획, 상부의 사각 격자, 공용 한자 현판, 앞의 낮은 계단·두 석상과 석등, 원호형 돌 포장의 일부**만 재현했다. 불국사·석굴암 본체, 같은 민속공예촌의 다른 건물, 화랑교육원·화랑마을과 별개다. 문은 보이는 정도만 얕게 들어가며 불투명하게 막혀 있다. 전시·후면·지하·비공개 시설과 새 동선은 만들지 않았다.

![석조 외관 정면 Blender Cycles](../../renders/silla-science-museum-facade.jpg)

## 공개 근거와 한계

- 위치와 건물 대조: [경주시 문화관광, 유네스코와 인근 박물관](https://search.gyeongju.go.kr/tour/page.do?mnu_uid=4729), [대한민국 구석구석 한국관광공사](https://english.visitkorea.or.kr/svc/contents/contentsView.do?vcontsId=78381). 한국관광공사의 공개 정면이 표시된 [외관 사진](https://img.trippose.com/thum/1048953/800/533), [정면 석조 세부 사진](https://travellingwheels.com/_images/asia/korea/gyeongju-12.jpg), [외부 재질과 광장 사진](https://media.triple.guide/triple-cms/c_limit%2Cf_auto%2Ch_1024%2Cw_1024/b2683549-28ba-469f-8d16-d2b425f6b331.jpeg)에 보이는 부분만 대조했다. 사진·폰트 파일·지도 타일은 모델에 넣지 않았다.
- [OSM 현 위치 표지 12265454207](https://www.openstreetmap.org/node/12265454207), [다른 좌표 표지 368632971](https://www.openstreetmap.org/node/368632971). 두 핀 위치가 다르고 지붕 실측선이 아니므로 [Esri 공개 항공영상](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) 18단계에서 사진에 찍힌 실제 앞 돌 포장과 뒤 석조 전면부를 비교해 약 [35.80713341,129.31123585] 지점의 약 −36.83° 방향을 잡았다. © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. 배치와 폭·석재 크기·표고는 다양한 공개 영상에 맞춘 시각 근사이며 측량 결과가 아니다.
- 현판 新羅歷史科學館을 공개 사진의 영구 표기로만 넣었다. 임시 현수막·광고·전화번호·입장 정보는 생략했고, 사진에 없는 문양이나 관람객·운영 상태를 추가하지 않았다. 석상·석등은 사진의 바깥 실루엣만 재조형했다. 후면이나 내부·지하가 존재하는 형태는 구현하지 않고 정면 뒤쪽 최대 약 1.6m의 얕은 받침에서 끝난다. 공개 박물관과 세계유산 석굴암은 다른 시설이다.

## 접합과 검증

- 월드 1단위=1km, x=동·y=높이·−z=북. 월드 앵커 [9.0464094905,.3797198006,2.7634736043]. 실제 앱 지역 Copernicus DSM을 레이캐스트해서 받침 위치를 정했다. 기존 자세에서는 언덕 쪽 석축 높이가 차이 나며, 모델 속 접점 높이가 현장의 측량값은 아니다. 원호형 앞돌을 기존 지형에 소폭 겹쳐 붙이고 바깥 끝을 묻었다. 기존 지형 절개나 길 교체는 없다.
- 월드 편집형 Blender와 최적화 GLB에는 공개 외관과 조금의 앞돌만 들어 있다. 렌더용 로컬 원본은 기존 지역 지면, 카메라·조명 따로 보관. Blender 실제 재열기와 Three.js Meshopt 실제 런타임으로 기단·앞돌 접점, 아치가 열린 듯 보이되 뒤막음을 통과하지 않는지, 불국사·석굴암의 기존 자산과 자리 중복이 없는지 확인한다.
- 재현: `scripts/derive-silla-science-museum.py`(사진·항공·좌표 비교), `scripts/sample-silla-science-museum.ts`(배포 지표), Blender의 `scripts/build-silla-science-museum.py`, gltfpack -cc -kn -ke -vpf -vn 12, `scripts/verify-silla-science-museum.blender.py` 및 `tests/silla-science-museum.test.mjs`.

![조형과 앞 석상에 가까운 사선 Cycles 렌더](../../renders/silla-science-museum-stone.jpg)

[14회차 Blender의 석조 입면 장면](../../../models/gyeongju-night-facilities-14.blend). 웹에서는 공개 정면과 석조 아치 두 지점을 선택할 수 있으며 Blender 카메라 높이를 기존 지역 표시 규칙으로 정확히 환산했다.

![기본 뷰어에서 선택한 공개 정면과 기존 지형, 실제 Chromium 1280px](../../renders/silla-science-museum-browser.jpg)
