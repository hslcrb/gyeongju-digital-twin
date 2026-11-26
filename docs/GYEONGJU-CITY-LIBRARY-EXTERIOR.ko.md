# 경주시립도서관 현존 본관 외관

황성동 **원화로 431-12**의 현존 본관이다. 송화·중앙 등 분관, 건립 계획의 별도 복합문화도서관, 지도에 분리된 서쪽 건물은 포함하지 않았다. 근접 공개 사진에 보이는 건물 외피와 남쪽 바로 앞 포장만 보강했다. 실내, 이용자·업무, 사물함·경비, 이동 경로, 인근 주차장·접근 도로는 만들지 않았다. 창은 외피 뒤를 볼 수 없는 폐쇄형 면이다.

## 근거와 구분

- [경주시립도서관 공식 홈페이지](https://library.gyeongju.go.kr/), [경주시 공공도서관 안내](https://gyeongju.go.kr/area/page.do?mnu_uid=4403): 원화로 431-12와 분관 구분.
- [경주시 2026년 1월 7일 사진이 포함된 공식 공개 전경](https://search.gyeongju.go.kr/news/page.do?mnu_uid=1335&parm_bod_uid=311730&step=258): 전통 곡선 겹처마, 짙은 회색 기와, 크림색 기둥·공포 및 2층 밝은 난간, 창틀, 화강석과 정면 바닥의 주된 재료 해석. 공개 사진 이미지 자체, 로고, 텍스처는 포함하지 않았다. 한국어 건물 이름은 기성 한글 글꼴로 별도 제작한 편집 가능 메시다.
- [OpenStreetMap 본관 W535902973](https://www.openstreetmap.org/way/535902973), [생략한 별도 W535902974](https://www.openstreetmap.org/way/535902974): 지도 등재 본관의 4개 평면 지점과 방위각을 보존했다. [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) 북향 항공 참조로 3개 지붕 덩어리와 정면 포장 위치를 교차 확인했다. 항공 타일은 배포하지 않는다. 원형처마 곡률·세부 기와 간격·공포 단수·현관 석재 계단 수·높이와 색은 사진 해석 및 모델 표현이며 실측이 아니다. 후면은 확인되지 않은 상세를 보태지 않았다.
- 지역 지면은 배포 원본과 동일한 `assets/gyeongju.glb`(main의 Git blob `936fec0a7e2bb40502693912f4f647e30812f7dd`, 1,551,732바이트)에서 **실제 렌더 삼각형 4면**을 읽었다. 중심의 표시용 높이는 79.91984m, 포장은 각 삼각형을 따라 +6cm로 접합한다. 바닥 윗면이 관통되지 않도록 세운 수평 석재 기단은 실제 현장 표고와는 별개다. 장면의 DSM 해상도 때문에 가상 기단 일부가 사진보다 높다. 지형 절개나 충돌 규칙을 바꾸지 않는다.
- 로컬 주변 GLB의 경계 상자에서 넉넉한 보수적 영역으로 비교한 이격 하한은 황성공원 별도 목림 102m, 시민운동장 505m, 황성초 264m, 도시 프록시 653m. 도시 주소 지도 소스는 북위 35.854°에서 끝나고 이 본관은 북위 35.8597°여서 프록시 가리기나 타 자산 변경이 필요 없다. 웹 주변의 지역 숲·도로는 기존 월드 그대로이며 현장 디테일을 새로 주장하지 않는다.

## 조형과 실행

Blender 원본은 기단, 외벽, 세 독립 지붕과 국부 메시, 목재 서까래·공포, 난간·창틀과 별도 렌더 스튜디오를 나눠 편집할 수 있다. 웹 GLB는 같은 조형을 재질별 메시로 합치고 Meshopt 인코딩한다. 사진·래스터 텍스처·렌더 스튜디오, 별도 실시간 조명은 웹에 싣지 않는다. 모든 거리에서 신규 구조의 형상을 동일하게 유지하며 별도의 기와 박스형 LOD 구형은 없다. 선택 시만 가까이 불러오는 현재 앱 등록 방식을 활용해 원거리 초기 페이로드를 유지한다.

```sh
# 승인된 공개 OSM bbox XML을 먼저 준비한다.
python scripts/derive-gyeongju-city-library.py library.osm data/gyeongju-city-library-exterior.json
node scripts/inspect-city-library-context.mjs assets data/gyeongju-city-library-ground.json
python scripts/derive-gyeongju-city-library.py library.osm data/gyeongju-city-library-exterior.json --ground data/gyeongju-city-library-ground.json
blender -b -t 8 --python-exit-code 1 --python scripts/build-gyeongju-city-library.py -- build-library --render
gltfpack -i build-library/gyeongju-city-library-exterior.glb -o assets/gyeongju-city-library-exterior.glb -cc -vp 16 -vn 10 -kn -km
node --test tests/gyeongju-city-library-exterior.test.mjs
npm run build
CHROMIUM=chromium SHOT_DIR=build-library node tests/browser-gyeongju-city-library-exterior.mjs
```

재현 시 Blender 실행 환경에 Noto Sans CJK를 준비하거나 `--font`로 해당 폰트 경로를 지정한다. 배포 로더 기준 `?place=gyeongju-city-library`. Chromium 검증은 이 장소의 단독 GLB 한 번 로드와 실제 기존 앱 드로잉을 확인한다. Cycles 렌더는 외관 전체와 정면 사선의 두 각도다.
