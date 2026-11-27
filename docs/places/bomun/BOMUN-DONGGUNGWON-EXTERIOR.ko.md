# 보문 경주동궁원 외관 | 유리로 옮긴 신라식 지붕선

보문관광단지 입구 북군동, 보문로 74-14의 **현대 관광시설 경주동궁원** 중 두 온실의 공개 외관을 표현했다. [경주시 동궁원 소개](https://www.gyeongju.go.kr/epg/portal/page.do?menuId=520)에서 밝히듯 이 시설은 역사 유적 **동궁과 월지**를 모티프로 삼았지만 같은 장소가 아니다. 유적·별도 관광시설 라원·버드파크나 동물 시설은 이번 모델에 포함하지 않았다.

![본관 앞에서 본 두 단 유리 지붕과 진입 아치](../../renders/bomun-donggungwon-main.jpg)

## 본관과 2관을 서로 다른 방향·구조로

- **본관.** [경주시의 2025년 12월 사진](https://www.gyeongju.go.kr/open_content/english/page.do?mnu_uid=1371&parm_bod_uid=310361&step=258)에서 서북서 방향 정면의 두 단 지붕, 낮은 돌 기단, 주된 유리 격자, 차양과 앞의 여러 아치를 확인했다. 지붕 양끝의 따뜻한 색 장식, 정면 석등 두 기와 바깥쪽 디딤돌은 사진을 바탕으로 직접 만든 메시다. 작은 세부나 조형물 위치를 사진에서 모조리 추정해 넣지는 않았다.
- **2관.** [경주시의 2016년 2관 개관 안내](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&pageNo=338&pageOrder=0&parm_bod_uid=101257)로 건물 구분을 확인했다. [공개 정면 사진](https://commons.wikimedia.org/wiki/File:Gyeongju_Donggungwon_20191111_05.jpg)에 보이는 더 낮고 넓은 단층형 외관, 낮은 출입 차양, 정면의 유리살과 석재 포장을 별도로 구성했다. 이 사진의 촬영 시점은 2019년이며 최신 현장 전수 실측이 아니다. 표지 이름은 현재 공간을 구별하는 용도이지 과거 카페·행사 안내를 재현한 것이 아니다.
- **배치.** [본관 OSM way 1005942369](https://www.openstreetmap.org/way/1005942369), [2관 OSM way 1005942367](https://www.openstreetmap.org/way/1005942367)의 바닥 외곽을 기단에 반영했다. 축에 맞춘 지도상의 모델 상자는 각각 72.19 × 41.58m와 37.96 × 32.00m다. 정면 방향을 [World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)와 사진의 앞마당 배치로 교차 확인했다. 이 값은 유리 제작 치수나 공식 연면적이 아니며, 세부 높이·지붕 곡률·격자 간격·외부 접근 광장의 상세 폭은 추정값이다.

![식물원 2관의 낮은 광장 측 외관](../../renders/bomun-donggungwon-second.jpg)

![두 건물의 위치와 외관을 비교하는 Blender 조감 렌더](../../renders/bomun-donggungwon-overview.jpg)

## 3D 결합과 한계

본관 기준점은 `[129.26426612, 35.85054925]`, 프로젝트 동·북 좌표는 `[4807.333, 2061.415]` m다. 두 건물은 `bomun-donggungwon-focus` 아래 서로 다른 지도 ID를 보존한다. 시 전역 지형 메시에서 접지 높이를 읽었고, 본관 정면은 렌더상 기단이 높은 곳에 뜨지 않도록 접근면의 기울기를 함께 반영했다. 이는 지형 시각화 좌표이지 해발 측량치가 아니다.

유리빛은 렌더에서 외벽의 격자를 읽기 위한 불투명 재질이다. 원본 사진을 텍스처로 사용하지 않았고, 실내 식재·동물·내부 동선이나 운영 정보를 만들지 않았다. Cycles로 두 정면과 조감 렌더를 만들고, 실제 GLB를 Three.js에서 디코딩해 좌표, 독립 개체 ID, 건물 크기 및 텍스처 무의존을 검수했다. 웹 앱 전체 배포와 운영 페이지는 별도 검수다.

© OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright). 지도 원자료 범위, 해시, 참조 사진은 `data/bomun-donggungwon-exterior.json`을 참고한다.

```sh
node scripts/unpack-world-glbs.mjs out/world-editable
blender -b --python-exit-code 1 -P scripts/build-bomun-donggungwon-exterior.py -- \
  --repo . --source data/bomun-donggungwon-exterior.json --terrain out/world-editable/gyeongju.glb \
  --out out --font /usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc
npx --no-install gltfpack -i out/bomun-donggungwon-exterior.glb -o assets/bomun-donggungwon-exterior.glb -c -kn -km -ke -vpf -vp 20
cp out/bomun-donggungwon-exterior-metrics.json data/
node --test tests/bomun-donggungwon-exterior.test.mts
blender -b out/bomun-donggungwon-exterior.blend -P scripts/render-bomun-donggungwon-exterior.py -- \
  --metrics data/bomun-donggungwon-exterior-metrics.json --terrain out/world-editable/gyeongju.glb --out docs/renders
```
