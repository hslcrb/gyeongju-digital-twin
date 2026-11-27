# 포석로·첨성로의 접근 차선

포석로·첨성로 교차로는 경주시 전역의 도로 모델에서 따로 검토한 대표 지점이다. 기존 산출 지표는 도로 21,152개, 차선 수 태그가 있는 가시 구간 781개, 횡단 표시 근거가 있는 지점 30개다(`data/road-detail-metrics.json`). 이 작업은 전역 모델을 대체하지 않고 교차로의 네 접근로에서 약 60 m까지 포장 위 차선을 보강한다.

![Blender에서 확인한 포석로·첨성로 교차로](../renders/poseok-lane-markings.jpg)

- [OpenStreetMap 신호 노드 436597965](https://www.openstreetmap.org/node/436597965)와 공개 포장·차로 태그가 있는 네 도로 중심선을 썼다. 남쪽 포석로는 2차로, 북쪽 포석로는 교차로 방향의 1차로 일방통행으로 표시되어 있다. 첨성로의 두 접근로는 아스팔트 태그만 있으므로 교행 중앙선은 현장 확인이 아닌 근사다.
- 흰색 가장자리선 8개, 황색 중앙선 3개, 정지선 4개. 모든 도색의 실제 배치와 형식은 추정이며, 현장 측량을 뜻하지 않는다. 측량 근거가 없는 횡단보도·방향 화살표는 추가하지 않았다.
- 도색은 이미지나 단일 평면이 아니라 1 cm 두께의 편집 가능한 고체 메시다. 최종 도로 GLB 표면을 탐색해 각 정점 높이를 붙였으며, 아스팔트 중앙 모델 높이 76.020 m는 **프로젝트상의 시각화 좌표**이지 실제 표고가 아니다.
- 근거 및 모델 단면: `data/poseok-lane-markings.json`. © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright).

## 재현
```sh
node scripts/unpack-world-glbs.mjs out/world-editable
blender -b -P scripts/build-poseok-lanes.py -- \
  --survey data/road-streetscape.osm.odbl.json.gz \
  --base out/world-editable/road-network-central.glb \
  --out assets/poseok-lane-markings.glb --metrics data/poseok-lane-markings.json
node --test tests/poseok-lane-markings.test.mts
blender -b -P scripts/render-poseok-lanes.py -- \
  --editable out/world-editable --paint assets/poseok-lane-markings.glb \
  --metrics data/poseok-lane-markings.json --output docs/renders/poseok-lane-markings.jpg
```
