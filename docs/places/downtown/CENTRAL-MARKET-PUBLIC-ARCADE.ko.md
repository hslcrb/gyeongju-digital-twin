# 경주 중앙시장 · 화랑로 북편 입면과 공개 야시장 아케이드

금성로 295 중앙시장의 **화랑로 북편**에서 보이는 부채꼴 녹색 지붕과 청회색 루버는 그대로 두고, 이전에 바깥 장식형 가판 세 개로 표현한 지붕 아래 공개 구간을 보강했다. 넓게 보는 북편 전경과 낮은 눈높이에서 차양 안쪽을 따라 보는 **야시장 아케이드**를 같은 월드·같은 GLB에서 선택할 수 있다. 동편 금성로 비가림 사업, 점포별 영업 현황이나 내부 전체가 구현되었다는 뜻은 아니다.

| 이전과 수정 후 (실제 Chromium) | 390px | 1,280px |
| --- | --- | --- |
| 북편 전경 이전 | [낮](../../renders/central-market-day-base-390.jpg) | [낮](../../renders/central-market-day-base-1280.jpg) |
| 북편 전경 수정 후 | [낮](../../renders/central-market-day-candidate-390.jpg) | [낮](../../renders/central-market-day-candidate-1280.jpg) |
| 같은 자산의 새 아케이드 시점 | [밤](../../renders/central-market-arcade-night-candidate-390.jpg) | [밤](../../renders/central-market-arcade-night-candidate-1280.jpg) |

[Blender 독립 렌더](../../renders/central-market-arcade-blender.jpg)도 제공한다. 브라우저 전경 비교는 기존과 새 장소의 **기본 구도**를 각각 사용했다. 로컬 Vite 결과물의 실제 앱에 검증 범위인 경주 지형·도심 상세·시장 GLB 세 개만 응답시켜 장소 선택, 단일 월드 및 캔버스와 지오메트리를 확인했다. 외부 운영 서비스나 기기 GPU의 실측은 아니다.

## 근거와 범위

- [경주시 정식 관광 안내](https://www.gyeongju.go.kr/tour/page.do?area_uid=61&cmd=2&code_uid=1012&mnu_uid=4716)는 북편 가로의 아케이드, 20개 내외 한옥형 판매대와 평상형 좌판의 설치를 설명한다. 여기서는 화면 공개 구간에 대표 판매대 8개와 낮은 평상 4개만 만들었다. 개수와 X/Y는 가시 범위를 따라 구성한 값이지 공식 배치 자료가 아니다.
- [경주시 북편 자료 사진](https://www.gyeongju.go.kr/upload/content/thumb/20200629/FE34D730E5024104B59B30C670B7032E.jpg), [중앙야시장 시 매거진](https://www.gyeongju.go.kr/webzine/GJstory/vol149/html/sub3-2.html), [한국관광공사 열린관광 자료](https://access.visitkorea.or.kr/ms/detail.do?cotId=cc6715a7-13dc-4ea2-9ec7-f8be5600993b)에 근거했다. 날짜에 따라 간판과 마감이 달라질 수 있으므로 녹색 전면은 경주시 공개 사진 시기 기준이다. ‘중앙야시장’, ‘Welcome to’, ‘Gyeongju Jungang Night Market’은 원본 사진을 적용하지 않고 별도 입체 문자로 제작했다. 작은 밤 표식은 자작 표식이다. 실제 개별 상호, 사람, 광고 이미지 및 실시간 운영 시간은 넣지 않았다.
- [OSM 북편 건물 외곽](https://www.openstreetmap.org/way/1414187048)과 기존 프로젝트의 도심 DSM을 유지했다. 새 판매대와 평상은 기존 차양 아래에 있으며 도로, 횡단보도, 지형의 바깥 삭제나 확장은 없다. 기존 근사 프록시 컷도 늘리지 않았다. © OpenStreetMap contributors, ODbL.

## 구현과 검수

1. 얇은 덮개 천장과 접힌 조명선, 천장 보강 채널, 지붕 타일과 레일, 금속 조리 선반, 지면 높이가 다른 평상 다리를 원본 메시로 구성했다. 도로에서 접근하는 중앙 구간(X −13~+1.8m, Y 2~5.75m)을 새 판매대·평상이 막지 않는지 레이캐스트했다.
2. 두 장소가 동일 건물 GLB를 공유한다. 낮에는 기존 태양과 대기 조명을 유지하고, 어두워질 때 두 장소에서만 거리 제한이 있는 비그림자 점광원 두 개를 켜며 모델이 올라오기 전 또는 다른 장소에는 켜지지 않는다. 운영 스케줄과는 무관한 시각화다.
3. 첫 추가 시도는 작은 영어와 문양에 큰 글자와 같은 베벨 분할을 사용해 52,417개 삼각형이 되었고 기존 38,000개 한도의 검수에서 실패했다. 작은 글자에는 불필요한 베벨과 곡선 분할을 제거했다. 최종 28,169개(기존 34,139개, −17.5%), GLB **568,912→333,128 B(−41.4%)**로 새 디테일을 추가하고도 배포 전송량을 줄였다. GLB는 위치와 노멀 정밀도를 따로 지정해서 압축했다. 감포처럼 큰 월드 값에 지역 정점을 굽지 않고 Blender 노드의 지역 미터 정점과 기존 월드 변환을 분리했다. 프레임 속도 향상 수치로 해석하지 않는다.
4. Blender를 다시 열어 원본 74개 메시와 지표 414곳을 확인했다. 포장 높이는 중심 지표보다 33.64~34.35mm로 기존 목표 +34mm를 유지한다. GLB Meshopt를 실제로 풀어 건물 범위, 판매대 8곳, 입구 간섭 0, 야간 재질, 기존 도시 가림 없는 카메라 광선 27개, 조명 범위·시각·장소 조건을 확인했다. 원본 사진이나 외부 이미지가 모델에 저장되지 않는다.

## 재현

```sh
blender -b --python-exit-code 1 --python scripts/build-central-market.py -- out/city/city-detail.blend out/central-market --mesh-only
npx gltfpack -i out/central-market/gyeongju-central-market-city-raw.glb -o assets/gyeongju-central-market-city.glb -cc -kn -ke -vpf -vp 16 -vn 12
blender -b --python-exit-code 1 --python scripts/verify-central-market.py -- out/city/city-detail.blend out/central-market/gyeongju-central-market-city.blend
node --test tests/gyeongju-central-market.test.mts tests/central-market-arcade.test.mts tests/central-market-lighting.test.mts
```
