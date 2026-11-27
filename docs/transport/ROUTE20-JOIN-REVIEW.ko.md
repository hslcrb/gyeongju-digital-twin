# 20호선 경주 북부 교량 접속: 검토용 지형 후보, 미적용

이 문서는 고속도로 표식/가드레일 작업 중 발견한 **1곳의 정확한 접속**을 기록한다. 지형 보수 후보는 연구 렌더일 뿐이며, 현재 운영 씬에는 넣지 않는다.

## 같은 위치에 무엇이 겹치는가

[1000658310 ↔ 1000658311](https://www.openstreetmap.org/node/9236627249), [1000658312 ↔ 1000658313](https://www.openstreetmap.org/node/9236627251): OSM에서 주행 방향별 교량과 본선 Way가 같은 끝 노드를 공유한다. 도로 데이터와 상세 고속도로 정보에도 동일 ID가 있다. 이 위치에서 서로 다른 세 원본이 동시에 걸친다.

1. 고속도로 레이어의 실제 본선·교량 포장.
2. 광역 Copernicus DSM. 근사 높이가 좁은 교량 표면을 가려 녹색의 삼각 조각이 보인다.
3. 동북 일반도로 타일의 `Surface_Public_Asphalt_1_6`. 이 재질 그룹은 해당 고속도로만이 아니라 인접한 실제 길을 포함한다. 세부 도로 타일 다섯 개를 직접 검사한 범위 안에서, 동북 타일만 이곳에 실제 포장 면이 있었다.

예를 들어 E 4,288.2/N 24,118.94m에서 원 고속도로 표고 164.451m, 동북 타일 166.688m, 광역 지면 164.267m였다. 단순히 지형을 낮춰도 동북 타일이 도로 위에 남는다. 모두 프로젝트의 가상 높이이며 현지 측량값이 아니다.

## 연구용 지형 후보 결과

E 4,238~4,311m/N 24,083~24,146m 안의 실제 고속도로 포장 삼각형을 참고해, 덮은 부분의 지면만 낮춘 후보를 만들었다. 도로·지형 원본은 수정하지 않았다. 새 지면의 주변은 기존 삼각형 경계, 정점색, 표면 법선에 연결했다.

| 경주 북부 접속 검증 | 결과 |
|---|---:|
| 실제 고속도로 포장 수치 검토 | 682점 |
| 광역 지형에 가려진 점 | 293 → 후보에서 0 |
| 지형 접합 80점 최대 차이 | 0.000745 가상 m |
| 동북 타일 중첩 / 그중 고속도로를 덮는 점 | 682 / 567 |
| 동북 원본과 상세 고속도로 높이차 | −4.25~+7.52 가상 m |

아래 두 장면은 고속도로 원본·표식 보완과 광역 지형만 나란히 본다. **실제 동북 도로까지 활성화한 운영 화면이 아니다.** 그 타일은 활성화 여부에 관계없이 연구 후보에서 삭제하지 않았다. 나들목 혹은 터널의 실제 구조를 별도로 판단하지 않았다.

| 지역 지형 원본 | 연구용 지형 후보 |
|---|---|
| ![기존 지형이 덮인 자세](../renders/route20-fallback-before.jpg) | ![지면 교정만 격리](../renders/route20-fallback-after.jpg) |

## 다음 승인 요건

일반도로 제작 단계에서 위 네 Way의 원본 ID를 `Surface`·`DeckEdge`·`Marking` 면별로 기록해야 한다. 정확히 공유된 고속도로 면만 선택적으로 제외하고, 주변 실제 접근로·교량 및 양방향 면은 원본 보존 여부를 숫자로 다시 확인한다. 그 뒤 두 도로 타일이 모두 활성인 실제 씬에서 교량과 본선의 끝 노드, 폭과 표고의 연속성을 재검토한다. **공유 아스팔트 그룹을 통째로 숨기거나 바운딩 박스로 자르는 방식은 승인하지 않는다.**

```bash
node scripts/audit-route20-join.mjs assets /tmp/route20-context.json
blender -b --python-exit-code 1 --python scripts/build-route20-ground-candidate.py -- /tmp/route20-context.json /tmp/route20-research
node scripts/check-route20-ground-candidate.mjs /tmp/route20-context.json /tmp/route20-research/route20-ground-candidate.glb
```

Blender Python: Shapely 2.1 이상. [도형 소유권+해시·샘플 결과](../../data/route20-fallback-audit.json). 위치 출처 © OpenStreetMap contributors / ODbL 1.0.

[편집 가능한 연구용 Blender](../../models/research/route20-ground-candidate.blend). 기본 뷰어에서 읽는 assets 폴더에는 이 모델을 넣지 않았다. 연구 파일을 열었을 때 보이는 보정 상태를 운영 씬의 도로 수정으로 보지 않는다.
