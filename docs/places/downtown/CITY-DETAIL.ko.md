# 황리단길에서 경주 구도심까지 · 확대 레이어

## 어디를 왜 새로 만들었나

기존 250m 간격 시 전역 지형과 서남쪽 역사 도심의 외곽은 유지한다. 별도 Blender 확대 자산은 같은 원점(129.211°E, 35.832°N)과 수직 강조(2배)를 쓰며, 가로 1.97km·세로 2.72km의 창을 잘라 포석로와 주변 골목, 대릉원 인근, 봉황대·중심상가, 성동시장·황오동의 읽을 수 있는 도시 조직을 제공한다. 경주시의 [황리단길 안내](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4722)는 포석로·황남동·사정동 골목·대릉원 서쪽 돌담길을 함께 설명한다. [황오동 소개](https://www.gyeongju.go.kr/webzine/GJstory/vol168/html/post/5765.html)는 봉황대와 노동·노서 고분, 금리단길과 도심 상권의 관계를 확인하는 데 사용했다. 공식 사진·안내도는 배포 자산으로 복제하지 않았다.

두 공개 OSM Map XML 영역의 도형을 ID로 중복 제거하고 공통 좌표에 등록했다. 편집자 이름, 주소 태그, 연락처, 상호·거주자나 학생 정보는 스냅샷에 담지 않는다. 포장과 도로 폭은 지도 태그(미터로 읽히는 값) 또는 분류별 근사, 지붕의 경사·색과 층당 높이는 명시 입력을 제외하고 모델 가정이다. 태그 없는 하부 구조, 지하 유적, 집 안, 일반 사진에서 확인할 수 없는 실제 재료, 실제 차선, 높이·통행 정보는 새로 발명하지 않았다. 현재 확대의 적용 범위 아래 학교 외관과 감포항은 독립 자산으로 유지한다.

## 데이터와 표면

| 구분 | 최종 Blender 생성 집계 | 형상·실측 여부 |
|---|---:|---|
| 건물 | 4,000개 도형 | 공개 지도 외곽 잘라내기·유효성 적용. 층수 태그가 없으면 규모별 근사 |
| 경사 지붕 | 508개 | 지도에 있는 gabled/hipped나 포석로 인근 낮은 정형 후보. 평균 장축·용마루와 처마는 추정 |
| 도로와 길 | 1,116개 way | 공개 선형 사용. 길 종류에 따라 시각화 폭/색을 구분하며 교량·터널인 경우 확대 표면에서 제외 |
| 지도에 있는 담장 | 34 way | 선형만 위치 근거. 석벽 색과 간략한 상단 덮개는 표현상 근사 |
| 고분 윤곽 | 59개 | `historic=tomb`인 공개 윤곽에서 둥근 외형을 시각화. 봉분 높이와 매장 특징은 실측하지 않음 |
| 녹지·나무 | 62개 영역, 나무 43점 | 녹지 경계와 기록된 나무 지점. 종·수관 형상과 높이는 근사 |
| 렌더 비용 | 27 재질·용도 묶음, 82,828면 | 원형 188,100면에서 좌표 중복 제거 및 방향이 꺾이는 지점에만 접합 팬 적용 |

기존 지도 지형의 삼각형 보간을 그대로 썼고, 30m 격자는 기존 250m 표고를 더 잘 따라 그리기 위해 보간한 것이지 새로 취득한 DEM 해상도가 아니다. 길 면을 길게 두면 지형이 도로를 삼키는 문제가 있어 10m 이하 선분으로 나눴다. 첫 시도는 직선 분할점에도 팔각 접합면을 깔아 면을 낭비했다. 최종판은 접합점 양쪽 벡터로 실제 굴절을 판별하고, 동일 재질·용도 안에서 같은 정점을 한 번만 보관한다. 이 덕에 Blender 원본과 GLB가 작아졌고 도로를 볼 때 불필요한 겹침도 줄었다. 재활용 가능한 방식이지만 일부 복잡한 도로 연결·지면 투영은 더 정밀한 데이터 없이는 한계가 있다.

| 포석로·대릉원 | 봉황대·황오동 블록 |
|---|---|
| ![Blender에서 실제 생성한 황리단길과 고분 주변](../../renders/hwangridan-nightfall.jpg) | ![Blender에서 실제 생성한 북쪽 도심 블록과 녹지](../../renders/gyeongju-north-blocks.jpg) |

## 재생성

기존 `data/gyeongju-scene.json.gz`와 아래 도심 스냅샷이 있으면 인터넷 없이 재생성할 수 있다. Shapely 2.1.2의 휠은 설치한 Blender 내장 Python ABI와 반드시 맞춰야 한다. 작업 환경의 Blender 4.3.2는 3.13이어서 기존 3.12 휠을 쓸 수 없었다. GLB에는 편집기 카메라나 조명을 넣지 않는다.

```sh
# 원자료를 다시 취득할 때에만:
curl -fsSL 'https://api.openstreetmap.org/api/0.6/map?bbox=129.201,35.827,129.226,35.840' -o /tmp/citysouth.osm
curl -fsSL 'https://api.openstreetmap.org/api/0.6/map?bbox=129.201,35.839,129.226,35.854' -o /tmp/citynorth.osm
python scripts/city-source.py data/city-detail.json.gz /tmp/citysouth.osm /tmp/citynorth.osm
# 기준 환경 Blender 4.3.2 / Python 3.13 / Shapely 2.1.2:
BLENDER_VENDOR=/absolute/path blender -b --factory-startup --python-exit-code 1 \
  --python scripts/city-model.py -- data/gyeongju-scene.json.gz data/city-detail.json.gz out/city --render
cp out/city/city-detail.blend models/
npx --no-install gltfpack -i out/city/city-detail.glb -o assets/city-detail.glb -cc -vpf -vn 12 -kn -km
```

원본 수신 범위와 SHA-256은 압축 JSON의 `inputs`에 넣었다. OSM © OpenStreetMap contributors, [ODbL 및 저작권](https://www.openstreetmap.org/copyright). Copernicus 월드 DEM 출처와 고지는 [기존 출처 문서](../../data/SOURCES.ko.md)에 있다. 지명은 장면 이동을 위한 카메라 관심점이지 항법이나 시설 현황 지시가 아니다. 성동시장은 공개 지도 polygon의 점 평균을 카메라 기준으로, 봉황대는 공개 봉분 윤곽의 점 평균을 중심상가 쪽 카메라 기준으로 사용했다. 3D 모델과 관측 화면은 배포·검증 시점의 보호된 프로젝트 산출물이며, 사이트 공개 설정을 변경하지 않는다.
