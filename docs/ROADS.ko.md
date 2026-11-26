# 경주 도로 · Blender 원자료와 시각화

Geofabrik 대한민국 OSM 추출의 **복제 순번 4503**, **2026-11-24 21:21:23 UTC**, SHA-256 `5f698b9eecb45ca2365d8112f57e48939447c1fa4fb8d543a90845ccded03de8`에 해당한다. 구축 과정은 전국 원본을 웹에서 호출하지 않는다. 선형은 경주시 경계 코드 `47130`의 두 폴리곤과 그 구멍을 포함한 교차 연산으로 잘랐다. 모델 시각화를 위한 지역 스냅샷 `data/road-detail.osm.odbl.json.gz`에는 계산 결과를 검증할 수 있도록 도로 ID와 순서 있는 선형, 허용한 민생 도로 태그만 보존했다.

## 범위와 근거

| 수치 | 기준 |
| --- | --- |
| 21,152 | 도시 경계와 교차하는 추출 도로·보행로 way의 고유 ID. `access=private/no` 제외. |
| 21,108 | 실제 Blender에서 도로 표면 메시로 그려진 조각. 여러 조각으로 잘라진 way가 있다. |
| 386 | 터널·음수층으로 분류해 지상 도색을 피한 원자료 way. 원자료에는 보존했다. |
| 1,371 | 교량/양수층으로 분류한 way. 표고는 설계도나 실측이 아닌 지형 위 높이 근사다. |
| 885 | 원자료에 `lanes`가 있는 way. 이 중 길이·방식 조건을 통과한 781조각만 도색했다. |
| 162 / 30 | 공개 횡단보도 노드 / 도색 태그 근거가 있고 도로에 안정적으로 붙인 횡단보도. |
| 29 / 24 | 원자료 `lit=yes` 도로 way / 지상·도로 종류 조건을 통과한 조각. |
| 0 / 546 | OSM의 개별 매핑 가로등 노드 / `lit=yes` 구간의 시각적 추정 가로등. |

- `lanes`는 차도 수량 근거가 되지만, 정확한 도색 위치·폭·색·점선 길이는 제공하지 않는다. 등록된 `width`를 우선하고 미등록은 도로 등급별 폭과 차로 폭으로 근사했다. 방향을 알 수 있으면 양방향 구분을 황색으로, 같은 방향의 분리는 백색으로 나타냈다. 차로 수가 없는 도로에는 도색하지 않았다.
- `crossing:markings=zebra`류만 줄무늬로 정해 놓는다. `yes` 등 세부 모양을 알 수 없는 날것의 태그는 서로 구분되는 중성색으로 그렸다. 횡단보도 표지·도색이 없는 노드는 제브라로 만들어 내지 않았다.
- OSM에서 가로등 하나를 직접 찍은 `highway=street_lamp`와 길이 밝다고 알려진 `lit=yes`를 구분한다. 이 스냅샷에는 가로등 직접 매핑이 **0개**였다. 따라서 지상 `lit=yes` 선형 위 약 35m 간격으로 놓인 폴의 위치, 형태와 배치는 모두 근사다. 이들 폴이 실제 그 자리에 있다는 뜻은 아니다. `lit=no` 또는 미기재 도로에 일괄 배치하지 않았다.
- 광역 지형의 원거리 계산에는 250m DSM 격자의 같은 두 삼각형 보간을 적용했다. 도심 상세 지형도 같은 격자 함수로부터 유도했다. 감포 확대 창에는 기존 25m DSM 격자를 적용했다. 경계에서는 두 격자의 표고 차이로 도로의 높이 이음새가 남을 수 있다. 교량 높이, 중앙분리대, 신호 주기, 출입 제한, 정밀 교통 안내를 주장하지 않는다.
- 토지 이용, 송전 시설, 사유지 내부, 모든 OSM 객체·관계를 전수 재현한 작업은 아니다. 이번 범위는 공개 도로와 보행로 선형, 관련 시각 도색 및 조명이다.

## 편집과 웹 출력

한 Blender 원본(저장소 내 복원 방법은 아래 참고)에 노면·차선/횡단 표시·가로등 컬렉션을 분리했다. 4 km 배치를 공간별로 묶고 같은 배치의 맞닿은 점을 공유한다. 경주 통합 전역과 원점 및 축척이 같으므로 화면 좌표에서 추가 변환 없이 위치한다. 아스팔트·보도 포장·콘크리트·비포장은 별도 재질이다. 노면은 중부·북서·북동·남서·남동으로 나눈 `road-network-*.glb`, 도색과 등은 `road-detail.glb`로 따로 내보냈다. 배치의 메시를 두 GLB에 중복 삽입하지 않았다. 개별 폴에는 실시간 조명을 여러 개 만들지 않고 약한 발광 렌즈 재질만 부여했다.

## Blender 시각 점검

![경주 도심 건물군 사이에 있는 왕복 도로, 백색 점선과 황색 중앙선, 옆 보행로의 가로등 시각화](renders/gyeongju-roads-check.jpg)

기존 도심 Blender의 지형·건물과 새 도로 원본을 한 장면에 불러 촬영했다. 렌더의 가로등은 OSM 위치 실측이 아니라 표시된 길의 조명을 보여 주기 위한 근사다. 이번 촬영은 첫 멀리서 본 전역 이미지로 판단하지 않고 도색의 깊이와 폴의 위치를 축척에 맞춰 가까이 교차 확인하기 위한 것이다. 사용한 Blender 배포판에는 OpenImageDenoise가 없어 그 기능을 끈 뒤 Cycles CPU 렌더를 검증했다.

## 재현

```sh
# Python: osmium, shapely 필요. 원본 PBF 헤더 복제 순번 및 SHA-256 확인
python scripts/prepare-road-detail.py south-korea.osm.pbf data/gyeongju-scene.json.gz data/road-detail.osm.odbl.json.gz

blender -b --python-exit-code 1 --python scripts/road-detail.py -- \
  --input data/road-detail.osm.odbl.json.gz --region data/gyeongju-scene.json.gz \
  --gampo data/gampo-dsm.json.gz --out out/roads

for f in out/roads/*-raw.glb; do
  n=$(basename "$f" -raw.glb)
  npx --no-install gltfpack -i "$f" -o "assets/$n.glb" -cc -vpf -vn 12 -kn -km
done
node --test tests/road-detail.test.mjs
blender -b --python-exit-code 1 --python scripts/render-road-check.py -- out/roads/check.jpg
```

출처: [Geofabrik South Korea](https://download.geofabrik.de/asia/south-korea.html), [© OpenStreetMap contributors 및 ODbL](https://www.openstreetmap.org/copyright), [lanes](https://wiki.openstreetmap.org/wiki/Key:lanes), [lit](https://wiki.openstreetmap.org/wiki/Key:lit), [street_lamp](https://wiki.openstreetmap.org/wiki/Tag:highway%3Dstreet_lamp).

### 저장소의 Blender 원본을 열기

한 개의 편집 원본은 저장소 전송 한도 때문에 이진 블록 여섯 개로 나누어 보관한다. 아래 명령은 순서대로 복원하고 원본의 SHA-256이 일치하지 않으면 결과 파일로 내보내지 않는다.

```sh
python scripts/reassemble-road-blend.py out/road-detail.blend
blender out/road-detail.blend
```

[연속 장면](CONTINUOUS-WORLD.ko.md)에서는 노면 다섯 타일이 모두 준비되기 전까지 이전 도로를 유지한다. 이후 외곽에만 도로가 있던 구역까지 새 노면이 동시에 교체되며, 철도·요금소·방파제는 기존 장면에 남는다. 차선과 조명 위치는 표와 같은 분류를 따른다.
