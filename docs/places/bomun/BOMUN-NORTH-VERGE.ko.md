# 보문호 북쪽 호안 · 좁은 육지 식생 보강 (B18)

## 범위와 근거

경주시 신평동 보문호 북안의 기존 포장 산책로 도상에서 **육지 방향인 북동쪽의 식생만** 모델링했다. 기준점은 35.848569°, 129.278832° 전후다(정확한 수치는 `src/bomun-north-places.json`). 호수·길 양쪽 전체를 조성하지 않았다. 보문호 서쪽 B13 호반 숲이나 물너울교, 수상공연장, 보문정, 동궁원 모델과 공간이 겹치지 않는다.

- [경주시 보문호반길 상세 안내](https://gyeongju.go.kr/tour/page.do?mnu_uid=4740) 및 [경주시 공개 둘레길 지도](https://www.gyeongju.go.kr/design/tour2019/file/dullegil/dullegil_leaflet.pdf): 수상공연장~보문호반광장을 연결하는 공개 산책 구간임을 대조했다. [경주시 코스 사진 11](https://gyeongju.go.kr/design/tour2019/img/sub/bomun2Course11.jpg)은 넓은 코스의 호반 맥락 자료다. 후보 잔풀과 개별 나무가 정확히 이 사진에 있다고 간주하지 않았다.
- © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright): [호수 28419792](https://www.openstreetmap.org/way/28419792), [기존 보행선 441854114](https://www.openstreetmap.org/way/441854114), [육지 수관 1501239476](https://www.openstreetmap.org/way/1501239476). [추출 API](https://api.openstreetmap.org/api/0.6/map?bbox=129.2765,35.841,129.293,35.85)를 사용한다. 공개 지도의 도로·건물·장벽 조사점도 제외 마스크일 뿐 운영 여부를 추정하지 않았다. 수관 경계가 산책로 양쪽에 있는 곳에서도 이번 추가는 육지 쪽만 대상으로 삼았다.
- [Esri World Imagery 검수 타일](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103076/225210), z18 x225209–225211 / y103075–103077. OSM 포장선과 나무 그늘·빛이 드는 세 작은 빈터를 서로 대조해 불일치하는 경계나 정비된 화단·빈 포장지는 제외했다. 항공·경주시 원본 사진은 웹 자산, 원본 Blender의 표면 텍스처에 내장하지 않았다.
- 실제 스캔된 개체 위치와 수종별 조사는 없다. 폭과 높이, 개별 뿌리와 잎의 크기는 항공에서 읽은 수관 피복을 설명하기 위한 대표 근사다. 특정 계절 개화, 수심, 수위 또는 제방 높이의 실측을 주장하지 않는다.

## 구현

- 기존 `assets/gyeongju.glb`의 실제 `Copernicus_DSM` 정점과 삼각형을 기준으로 좌표를 맞췄다. 기존 World 기준에서 부가 잔풀 바닥은 세 포켓(합계 63.10 m²)의 원 삼각형 경계 그대로 메시로 세분하고, 원 정점색과 부가 색을 포켓 끝에서 부드럽게 섞었다. 독립 장면에는 원 지형과 기존 호수 복사본이 Cycles 검수 전용 collection에 남지만 **웹에는 내보내지 않는다**. 실시간 물과 지형 고도를 바꾸지 않았다.
- 423.06 m² 항공 수관 2포켓의 대표 나무 13그루. 각 위치에서 줄기, 굵은 가지와 가는 가지, 겹접기 잎을 독립 기하로 제작했다. 잎은 표면에 찍은 점이나 사진 알파 합성이 아니다. 아래 잔풀 194포기도 각 잎에 뿌리와 여러 폭의 접힌 메시를 만들어 산책로 쪽으로 넘기지 않는다.
- Meshopt GLB에는 공간 배치 4조의 상세형과 경량형이 동일 뿌리 좌표, 회전, 크기를 공유한다. 상세 잎은 배치 중심 약 48–83 m(추가 ±6 m 히스테리시스), 먼 곳에는 공통 골격·잎의 외곽과 색을 유지한다. 글로벌 복귀 시 훑어서 전부 끄지 않는다. 글로브에 표시된 `bomunNorthCanopy`는 실제 GPU 프레임의 표시 조 수이지 나무 수가 아니다.
- 기존 ESA 수목 중 겹치는 두 포켓만 새 GLB 로드가 먼저 완료된 경우 `setLocalPlantingPolygons`로 제외한다. 새 GLB 로드 실패·중단 시 로컬 제외는 적용하지 않는다. 도로·다리·울타리·출입·분수·호수 메시를 지우거나 바꾸는 코드는 없다.

## 검수

- Node 4개 시험: 원 GLB에서 좁은 좌표 안의 삼각형만 복사해 **3,349개** 지점을 원 지형 및 기존 호수·보행 mesh에 다시 레이캐스트. 잔풀 메쉬 바닥의 최대 띄움 0.05273m, 기존 호수 표현 수면으로부터 최소 표시 높이 7.57167m, 기존 지물 제외 마스크에서 최소 0.11992m로 건조면 확인. 해당 높이는 모델 표시 높이다. 수관 전체를 감싸는 보수적 반지름 역시 제외 마스크와 0.35m 이상 분리.
- 기존 모델과 새 공간 AABB 최단 분리: 서호반 숲 755.9m, 물너울교 1,104.2m, 수상공연장 381.8m, 보문정 1,167.5m, 동궁원 1,278.7m. 이 단계는 실제 GLB 검사다.
- 두 검수 컷은 Blender Cycles 결과물. 원래 지역 DSM의 호안 단차와 250m급 지형 단순화 때문에 시점에 따라 원 호수 도형 가장자리가 지표 뒤에 일부 가려진다. 새 물조각, 가짜 반사, 가짜 전망을 넣어 감추지 않았다. 낮은 두 번째 컷은 잔풀과 접지를 판단하는 데 사용한다.
- 브라우저 검수는 저장소 복사본의 Vite production build를 Chromium으로 열어 수행했다. 관련 기존 장면과 데이터만 허용하고 검수와 무관한 대형 지역 자산은 취소하여 영향범위를 분리했다. 데스크톱과 390px 모바일 원경에서 각 경량형 4조, 상세 시점의 정밀형 4조, 전역 복귀 후 원경 수관 유지가 확인됐다. 기존 B13·물너울교·수상공연장이 계속 열렸으며 새 GLB 요청을 막은 경우 기존 지역 GLB와 ESA 숲은 유지됐다. 실제 사이트 배포 결과가 아니다.

## 재생성

```sh
python scripts/extract-bomun-north.py path/to/osm.xml data/bomun-north.odbl.json
node scripts/extract-bomun-north-terrain.ts assets/gyeongju.glb data/terrain.json
blender -b -t 4 --python scripts/build-bomun-north.py -- data/bomun-north.odbl.json data/terrain.json models --render
node scripts/pack-bomun-north.mts models/bomun-north-verge.raw.glb assets/bomun-north-verge.glb
BOMUN_REGIONAL_GLB="$PWD/assets/gyeongju.glb" BOMUN_ASSETS_DIR="$PWD/assets" node --test tests/bomun-north.test.mjs
```

Python Shapely 2.1+를 사용한다. Blender 자체 Python 버전에 호환되는 설치 디렉터리는 `BLENDER_VENDOR`로 지정한다. `scripts/prepare-bomun-north-integration.py`는 적용할 대상 소스에서 패치를 생성한다. 벤치마크 스크립트는 실제 실행할 preview URL과 로컬 Chromium 위치를 바꿔 사용할 수 있다.

[18회차 Blender 편집 원본](../../../models/gyeongju-night-facilities-18.blend) · [390px 브라우저](../../renders/bomun-north-browser-mobile.jpg) · [근거리 잎](../../renders/bomun-north-browser-near.jpg). 원의 범위가 가려져 보이는 보문호 수면은 이 식생 변경으로 이동하거나 넓히지 않았다.
