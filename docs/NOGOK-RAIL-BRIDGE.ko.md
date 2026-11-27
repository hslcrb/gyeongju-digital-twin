# 노곡교: 지형 선로 띠를 실제로 떠 있는 철도교 메시로 교체

## 위치와 확인한 근거

- 경주시 내남면 노곡리에서 국도 35호선 반구대로를 넘는 동해선 노곡교다. 같은 이름의 도로교가 있으므로 혼동하지 않았다. [국가철도공단 당시 자료](https://www.kr.or.kr/boardCnts/view.do?boardID=52&boardSeq=1103440)는 철도교 전체 178m, 국도 35호선 위 강합성 경간 55m와 양쪽 PSC 지간을 명시한다. [첨부 시공 사진](https://www.kr.or.kr/boardCnts/fileDown.do?fileSeq=dcd2dbf842cd62f61c8c93f36a2ca27d)의 녹색 강재 외형과 콘크리트 부재를 모델의 시각 기준으로 사용했다. 녹색은 당시 설치 사진의 색상이며 현재 유지보수 도장은 미확인이다.
- [OSM 654466308](https://www.openstreetmap.org/way/654466308)과 [OSM 692532464](https://www.openstreetmap.org/way/692532464)는 여기에서 국도 35호선을 넘는 별도 복선이다. 양쪽 각각 (x2) 기존 접속 way와 노드가 공유되므로 교량을 시작/끝의 다른 노선에 붙이지 않았다. OSM의 구조 태그 구간은 약 190m로 공식 구조 길이보다 길다. 178m만 상부 구조로 두고 남는 짧은 부분은 기존 높이에 맞춘 접속 노반으로 처리했다. [한국철도공사 운영 노선](https://info.korail.com/info/contents.do?key=1612)의 동해선도 대조했다.
- 기존 지역 파일에는 도시 전역의 `rail`이라는 하나의 15,450면 띠가 들어 있다. 이 구간에서는 선로가 지형에 따라 오르며 도로 위를 평면 띠로 넘었다. 도로 본체에는 손대지 않고, 현장 창에서 실제 포장을 소유하는 기존 남서 도로 타일과 교량을 독립 레이어로 둔다.

## 모델과 소유권

1. 두 OSM 중심선의 위치와 분리를 지킨다. 네 개의 실제 입체 레일, 각 선로 안쪽 게이지 1.435m, 침목, 자갈도상, 난간, 콘크리트 상판, 받침, 교각/교대, 연결 노반을 Blender 메시로 저작했다. 55m 중앙 상부를 별도의 강재 거더로 두고 양쪽을 PSC 재질/형상으로 구성했다. 외곽 경간의 세분, 교각 치수, 절대 표고, 접근 기울기는 공개 위치·사진·디지털 지형을 맞춘 시각 근사다. 운행이나 구조 안전 설계 모델은 아니다.
2. 가장 낮은 거더 높이가 도로와 겹치지 않도록 실제 남서 도로 포장 표고를 미리 확인했다. 교각 6곳의 기둥 바닥은 원본 도로 표면 경계를 피하도록 검사했다. 포장의 차선, 램프, 좌표, 높이, 면 번호는 바꾸지 않았다.
3. 배포 전 지역 원본, 남서 도로 원본, 교량 GLB 세 파일 해시를 확인한다. 뷰어에서도 원본 `rail` 기하의 정점/인덱스 개수와 삭제 대상 38면의 정확한 인덱스 튜플을 재대조한다. 어느 한쪽이 다르면 교량은 표시하지 않고 기존 철도 띠를 보존한다. 성공할 때만 15,450면 중 38면을 가역적으로 걸러내고 모든 다른 면을 같은 순서로 유지한다. 원본 다른 곳의 교량, 터널, 철도는 건드리지 않았다.
4. Blender 작업 창에서도 원본 소유권과 맞춘다. 단일 도시 조립에 포함할 때는 같은 원본 해시와 인덱스 검증을 통과한 버전만 적용하며, 새 교량과 원본 띠를 같은 자리에 중복 표시하지 않는다.

## 검증

| 항목 | 결과 |
|---|---:|
| 원본 남서 도로의 적용 구간 높이 검사 | 2,952점 |
| 거더와 원본 도로의 가장 작은 모델상 여유 | 5.55 가상 m |
| 압축 실제 배포 GLB에서 독립 재검사 | 40점, 최저 5.556 가상 m |
| 기존 선로 띠 접속 위치의 모델 높이 오차 | 최대 0.070 가상 m |
| 교체 국소 철도 면 | 38 / 15,450 |
| 편집용 지형/구조 분리 | 22개 메시 그룹 |
| 테스트와 실제 브라우저 | Node 4건, Chromium 3시점 × 전·후 / 오류 0건 |

높이는 수직 과장 좌표에서 읽은 디지털 모델 값이다. 실제 국도 통과높이와 혼동하지 않는다. 캡처는 원본 지역 지형·철도와 남서 도로 및 이번 교량만 같은 카메라에 놓은 비교이며, 운영 전체 레이어나 주변 숲을 전부 구동한 장면이 아니다.

| 기존 도로 시점 | 수정 도로 시점 |
|---|---|
| ![지형과 같은 띠](renders/nogok-rail-bridge-web-980-road-before.jpg) | ![도로와 물리적으로 분리](renders/nogok-rail-bridge-web-980-road-after.jpg) |
| [기존 상공 시점](renders/nogok-rail-bridge-web-980-track-before.jpg) | [수정 상공 시점](renders/nogok-rail-bridge-web-980-track-after.jpg) |
| [기존 모바일](renders/nogok-rail-bridge-web-390-road-before.jpg) | [수정 모바일](renders/nogok-rail-bridge-web-390-road-after.jpg) |
| [기존 Blender](renders/nogok-rail-bridge-blender-before.jpg) | [수정 Blender](renders/nogok-rail-bridge-blender-after.jpg) |

## 재현

```sh
# data/nogok-rail-bridge.odbl.json = OSM 입력 Way와 노드 위치 (원본 반환 해시 포함)
node scripts/extract-nogok-rendered-faces.mjs assets/gyeongju.glb assets/road-network-southwest.glb data/nogok-rail-bridge.odbl.json /tmp/nogok-rendered.json
blender -b --python-exit-code 1 --python scripts/build-nogok-rail-bridge.py -- data/nogok-rail-bridge.odbl.json /tmp/nogok-rendered.json /tmp/nogok-model
# 프로젝트 Meshopt 빌드 도구
npx gltfpack -i /tmp/nogok-model/nogok-rail-bridge.glb -o assets/nogok-rail-bridge.glb -cc -kn -km -ke
node scripts/finalize-nogok-proof.mjs /tmp/nogok-model/nogok-rail-bridge-metrics.json assets/gyeongju.glb assets/nogok-rail-bridge.glb data/nogok-rail-bridge-metrics.json
NOGOK_FIXTURE_ASSETS=assets node --test tests/nogok-rail-bridge.test.mjs
```

Blender Python에는 Shapely 2.1 이상이 필요하다. 브라우저 비교는 `scripts/nogok-web-proof`를 Vite로 실행하고 위 세 GLB와 검증 JSON, `src/nogok-rail-ownership.ts`를 같은 디렉터리에 둔다. `CHROMIUM_BIN=... PROOF_URL=http://localhost:5203/ node scripts/nogok-web-proof/run-browser.cjs`. Blender 비교는 `scripts/render-nogok-rail-proof.py`에 `before|after /tmp/nogok-rendered.json data/nogok-rail-bridge-metrics.json out.jpg`를 순서대로 넘긴다(수정 시 작성한 .blend를 먼저 열기).

입력 지도 © OpenStreetMap contributors, ODbL 1.0. [원 데이터](../data/nogok-rail-bridge.odbl.json) · [교량/원본 검증값](../data/nogok-rail-bridge-metrics.json) · [Blender 원본](../models/nogok-rail-bridge.blend)
