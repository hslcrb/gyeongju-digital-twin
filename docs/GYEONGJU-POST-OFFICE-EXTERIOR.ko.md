# 경주우체국 황오동 청사 외관

2026년 11월에 확인된 **화랑로 136(황오동 188)** 사옥의 외피와 정면에 직접 맞닿은 좁은 포장만 재현했다. 황성동 신청사와 주변 부속 거점은 이 모델이 아니다. 정면의 붉은 벽돌과 둥근 양끝, 회색 패널과 금속 창살, 얕은 어두운 캐노피 및 외부 현판이 주된 인식 요소다. 내부, 업무, 소포·직원 동선, 시설·경비, 안내물, 대기 시설·차량·사람은 모델링하지 않았다. 창은 바깥에서 보이는 어두운 차폐 재질면이다.

## 근거

- [우정사업본부 경주우체국 공식 위치·주소](https://www.koreapost.go.kr/780/subIndex/3556.do), [우정사업본부 연혁](https://www.koreapost.go.kr/780/subIndex/4586.do): 대상 현존 청사를 구별한다.
- [경주신문 2026-11-13 공개 보도 정면 사진](https://www.gjnews.com/news/view.php?idx=86089): 최신 확인한 공개 전경. 회색 석재 패널과 짙은 창 및 붉은 상부 이름 띠 등을 사진에서 읽었다. 기사 이미지 원본·기관 로고·통신 설비 등은 싣지 않는다. 기관 명칭은 별도 제작한 일반 한글 메시이며 로고 복제가 아니다.
- [OpenStreetMap 우체국 점 N1780100950](https://www.openstreetmap.org/node/1780100950) v3에는 이름과 위치가 있으나, 공개 조회 영역에 대응되는 건물 윤곽 Way가 없다. [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)의 북향 z18 타일에서 정면의 양쪽 둥근 부분과 상·하부 실루엣을 대조하여 외피의 근사 WGS84 윤곽을 만들었다. 타일과 보도 사진 자체는 GLB/Blender에 없다. 사진에서 단면을 볼 수 없는 후면·측면은 단순 폐쇄 외벽으로 남겼다. 외피 높이, 후면 덩어리, 줄눈·계단 치수와 실제 현장 표고는 실측치가 아니다.
- 중심은 대략 북위 35.844206°, 동경 129.215748°. 배포와 같은 지역 `gyeongju.glb`(Git blob `936fec0a7e2bb40502693912f4f647e30812f7dd`) 코페르니쿠스 DSM의 삼각형 두 면으로 직접 보간했다. 중심 표시 지면 92.80674m에 대해 근접 포장은 +0.054m. 도시 상세 로컬 확인 삼각형 12면의 중심 표고는 92.80166m(차이 약 5.1mm). 이 수치는 가상 월드에 접합하는 높이이지 현장 실측 표고가 아니다.
- 도시 상세 **로컬 비교**에서 현존 건물·포장 윤곽과 기존 건물 및 도로 삼각형 겹침 0. 기존 도시 OSM 소스에서도 보수적 확장 범위의 건물 후보 0. 지역 모델, 중앙 도로·가로 자산, 인근 구 경주역 GLB를 따로 확인했다. 원본 도시 상세나 도로는 수정하지 않았고 현재 패키지는 프록시 마스크를 추가하지 않는다. 향후 지도나 도시 GLB가 바뀌면 `inspect-post-office-context.mjs`가 실제 대상 교차 삼각형 index ordinal 및 그 영역의 전체 후보 source ring을 다시 내보낸다.

## 자산과 재현

Blender는 외피와 표지, 정면·지붕, 렌더 스튜디오를 분리한 편집 가능한 미터 단위 자산이다. GLB는 지형용 스튜디오, 사진, 텍스처를 싣지 않으며 Meshopt 무양자화 인코딩으로 원형 형태를 유지한다. 웹에서는 근처 또는 직접 선택할 때 기존 연속 월드 스트리머로 마운트한다. 웹 선택 주소 `?place=gyeongju-post-office`.

```sh
python scripts/derive-gyeongju-post-office.py post-public-map.osm data/gyeongju-post-office-exterior.json
node scripts/inspect-post-office-context.mjs assets data/gyeongju-post-office-context.json
python scripts/prepare-post-office-place.py src/gyeongju-post-office-exterior-place.json
blender -b -t 8 --python-exit-code 1 --python scripts/build-gyeongju-post-office.py -- build-post-office --render
gltfpack -i build-post-office/gyeongju-post-office-exterior.glb -o assets/gyeongju-post-office-exterior.glb -cc -noq -kn -km
node --test tests/gyeongju-post-office-exterior.test.mjs
npm run build
CHROMIUM=chromium SHOT_DIR=build-post-office node tests/browser-gyeongju-post-office-exterior.mjs
```

한글 글꼴은 Noto CJK 설치 또는 Blender 생성기 `--font`로 지정한다. Blender Cycles 전체와 정면 두 장, 실제 Chromium에서 연결한 한 장을 함께 검증했다.

최종 웹 전송 GLB 420,732바이트, 25,217삼각형, 재질별 45드로우, 이미지 0장. 원본 Blender 457,435바이트의 25개 편집 가능 메시(렌더 지면 1개 포함)를 재개방했다. 배포용 빌드와 위치·접합 Node 테스트 2개를 통과했다.
