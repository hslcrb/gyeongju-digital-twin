# 경주 도로 · Blender 원자료와 시각화

Geofabrik 대한민국 OSM 추출의 **복제 순번 4503**, **2026-11-24 21:21:23 UTC**, SHA-256 `5f698b9eecb45ca2365d8112f57e48939447c1fa4fb8d543a90845ccded03de8`에 해당한다. 구축 과정은 전국 원본을 웹에서 호출하지 않는다. 선형은 경주시 경계 코드 `47130`의 두 폴리곤과 그 구멍을 포함한 교차 연산으로 잘랐다. 모델 시각화를 위한 지역 스냅샷 `data/road-detail.osm.odbl.json.gz`에는 계산 결과를 검증할 수 있도록 도로 ID와 순서 있는 선형, 허용한 민생 도로 태그만 보존했다.

## 범위와 근거

| 수치 | 기준 |
| --- | --- |
| 21,152 | 도시 경계와 교차하는 추출 도로·보행로 way의 고유 ID. `access=private/no` 제외. |
| 21,494 | 지상과 지하를 포함해 Blender에서 도로 면을 생성한 조각. 모든 입력 ID와 조각을 검산했다. |
| 21,116 | 현재 직접 표시하는 지상 노면 조각. 이 중 8개는 같은 지표 높이의 건물 통과로다. |
| 378 | 터널 또는 지하차도 노면 조각. Blender 별도 레이어에 있으며 기본 웹 화면에서는 요청하지 않는다. |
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

![경주 도심 건물군 사이에 있는 왕복 도로, 백색 점선과 황색 중앙선, 옆 보행로의 가로등 시각화](../renders/gyeongju-roads-check.jpg)

기존 도심 Blender의 지형·건물과 새 도로 원본을 한 장면에 불러 촬영했다. 렌더의 가로등은 OSM 위치 실측이 아니라 표시된 길의 조명을 보여 주기 위한 근사다. 이번 촬영은 첫 멀리서 본 전역 이미지로 판단하지 않고 도색의 깊이와 폴의 위치를 축척에 맞춰 가까이 교차 확인하기 위한 것이다. 사용한 Blender 배포판에는 OpenImageDenoise가 없어 그 기능을 끈 뒤 Cycles CPU 렌더를 검증했다.

## 재현

```sh
# Python: osmium, shapely 필요. 원본 PBF 헤더 복제 순번 및 SHA-256 확인
python scripts/prepare-road-detail.py south-korea.osm.pbf data/gyeongju-scene.json.gz data/road-detail.osm.odbl.json.gz
node scripts/unpack-world-glbs.mts out/world-editable

blender -b --python-exit-code 1 --python scripts/road-detail.py -- \
  --input data/road-detail.osm.odbl.json.gz --region data/gyeongju-scene.json.gz \
  --gampo data/gampo-dsm.json.gz --terrain-assets out/world-editable --out out/roads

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

[연속 장면](../engineering/CONTINUOUS-WORLD.ko.md)에서는 노면 다섯 타일이 모두 준비되기 전까지 이전 도로를 유지한다. 이후 외곽에만 도로가 있던 구역까지 새 노면이 동시에 교체되며, 철도·요금소·방파제는 기존 장면에 남는다. 차선과 조명 위치는 표와 같은 분류를 따른다.


## 후속 작업: 빠진 도로까지 전부 메시화

초기 버전은 도로의 지표면을 안전하게 그리기 위해 터널과 음수 레이어 386개를 건너뛰었다. 그러면 목록의 21,152개 ID를 실제 메시와 일대일로 대응시킬 수 없다. 같은 원본 스냅샷으로 되돌아가 각 ID의 경계 절단 조각을 하나씩 검사했다. 길이가 너무 짧거나 점이 겹쳐 채울 수 없는 조각을 조용히 넘기는 대신, 오류에 OSM ID와 조각 번호를 남기고 전체 생성을 실패시키도록 했다. 아래 수치는 2026-11-24 Geofabrik 공개 추출 중 적용 대상인 **21개 도로·보행로 분류**와 기존 접근 태그 제외 조건을 유지한 결과다. OSM에 없는 길, `access=private/no`, 행정 경계 밖, 공사 예정 선형까지 모두 포착했다는 뜻은 아니다.

`tunnel=building_passage`이면서 음수층이 아닌 8개는 지표 높이의 건물 통과로로, 그 외 터널 및 음수층 378개는 지하 노면으로 분리했다. [OSM 터널 태그](https://wiki.openstreetmap.org/wiki/Key:tunnel) 및 [레이어 태그](https://wiki.openstreetmap.org/wiki/Key:layer)에서 높이 관계를 읽되 이를 실측 깊이로 해석하지 않았다. 지하 노면 표고는 같은 지표 보간에서 층당 3.2m를 빼는 단순 검토용 근사다. 터널 단면·포털·경사·내벽을 측량한 모델이나 주행 시뮬레이션이 아니다. 확인 근거 없이 지하 도색·가로등을 추가하지 않았다.

`road-mesh-coverage.json`은 원본 PBF 해시와 각 way ID의 원본 순서별 `[분류, 면 수]`를 남긴다. 전체 21,152개 ID와 21,494개 조각이 대응하고, 모든 조각이 적어도 한 면을 생성했다. 378개 지하 조각의 `road-below-grade.glb`는 원본과 같은 좌표로 따로 내보냈다. 통합 Blender에서는 같은 도시 파일의 `City · road-below-grade` 컬렉션에 있으며 기본적으로 숨겨져 있다. 지하 노면만 볼 때 Blender Outliner에서 이 컬렉션을 켜고 지형을 숨긴다. 옛 지상 대체 도로 메시도 삭제하지 않고, 새 타일이 모두 있을 때 기본 표시에서 숨겼다. 웹은 지하 GLB를 기본 도로망 목록에 넣지 않아 지표가 비거나 카메라가 아래를 돌아도 불필요하게 내려받거나 표면에 드러나지 않는다.

![Blender 도로망 전수검사 렌더. 청색은 지상, 주황은 일부러 위로 띄워 표시한 지하 노면](../renders/gyeongju-road-coverage.jpg)

검토 렌더만 지하 노면을 위로 띄운 평면도다. 실제 원본이나 운영 뷰어에는 높이 보정이 적용되지 않는다. 압축 뒤 지상 다섯 타일 중 중앙·남동 타일만 달라졌고, 차선·가로등 GLB와 나머지 세 타일은 바이트까지 동일하다. 도로 Blender 이진 조각은 6개, SHA-256 `9941874110fe104da33265067aa07cc06d7ecddffe02c050c8bd214fd0484e5c`로 복원된다.

```sh
node scripts/unpack-world-glbs.mts out/world-editable
blender -b --python-exit-code 1 --python scripts/assemble-world.blender.py -- out/world-editable out/gyeongju-world.blend
blender -b --python-exit-code 1 --python scripts/render-road-coverage.py -- out/roads/road-detail.blend docs/renders/gyeongju-road-coverage.jpg
```

## 지형에 묻히는 노면 수정

기존 노면은 중심선의 표고를 양쪽 가장자리에 복사했다. 경사면에서는 높은 쪽 가장자리가 땅을 파고들었고, 지표가 꺾이는 곳에서는 최대 36m 길이의 면이 중간 언덕을 가로질렀다. 또 Blender 통합본에서는 광역 지형과 감포 상세 지형이 겹쳤다. 기존 통합본에서 각 타일의 도로 면을 9개당 하나씩 검사했을 때 렌더될 지표보다 4cm 이상 낮은 점이 3,364/73,445개였다. 감포의 겹침 구간에서 최대 관측 깊이는 72.29m였다.

새 내보내기는 실제 웹 GLB의 지형 삼각형과 월정교·학교 접합부를 조회한다. 차도 양 가장자리와 넓은 차도의 중앙을 따로 드레이프하고, 노면이 지형을 가르는 구간만 더 잘게 나눈다. 삼각형 가운데와 모서리 중점도 검사해 필요하면 같은 단면의 높이를 보정한다. 차선은 새 노면의 삼각형에서 높이를 가져오며, 교량에는 얇은 측면을 넣는다. 터널은 별도 레이어이며 수면 위 지하도를 표시하지 않는다. Blender 본편에서도 웹처럼 도심·감포·두 접합부를 광역 지형에서 잘라 중복을 제거한다. 이 높이는 시각화용 모델이며 실측 차도 표고가 아니다.

```sh
node scripts/unpack-world-glbs.mts out/world-editable
blender -b --python-exit-code 1 --python scripts/road-detail.py -- \
  --input data/road-detail.osm.odbl.json.gz --region data/gyeongju-scene.json.gz \
  --gampo data/gampo-dsm.json.gz --terrain-assets out/world-editable --out out/roads
# 위 재현 절차의 gltfpack 명령으로 새 GLB를 제작한 후 통합본도 다시 만든다.
node scripts/unpack-world-glbs.mts out/world-editable
blender -b --python-exit-code 1 --python scripts/assemble-world.blender.py -- out/world-editable out/gyeongju-world.blend
blender -b --python-exit-code 1 --python scripts/check-road-ground-fit.py -- out/gyeongju-world.blend
```

최종 샘플 검사에서 106,565개 가운데 154개(0.15%)가 지표보다 4cm 이상 낮았다. 이전 통합본은 73,445개 가운데 3,364개(4.58%)였다. 분할로 전체 표본 수가 달라 비율과 최악값을 비교했다. 최악값은 72.29m → 0.63m였으며, 감포 경계와 지형이 급변하는 곳에는 작은 겹침이 남을 수 있다.
