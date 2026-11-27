# 도심 도로명판·신호등·포장 메시

경주는 도로가 보이는 원거리 지도만이 아니라 가까이에서 서로 다른 차도와 보도의 층을 읽을 수 있는 장면을 목표로 한다. 기존 경주시 도로 타일은 그대로 두고, 도심의 확인 가능한 구간을 별도 지리 참조 레이어로 보강했다.

## 근거와 구현 방식

- [OpenStreetMap 지도 공개 API](https://api.openstreetmap.org/api/0.6/map?bbox=129.198%2C35.827%2C129.226%2C35.845), 2026-11-26 작업 시 내려받은 도심 사각형. [ODbL 저작권·라이선스](https://www.openstreetmap.org/copyright)와 재생성 가능한 축약 데이터를 함께 제공한다. 원본의 SHA-256은 [로컬 데이터](../../data/road-streetscape.osm.odbl.json.gz) 메타데이터에 있다. 저장한 내용은 도로 선형·노드 ID, 공개 도로명과 로마자 이름, 도로 종별·표면 태그, 신호 노드에 한정한다. 브라우저나 Blender는 운영 중 OSM API를 호출하지 않는다.
- [주소정보시설규칙 별표 2](https://www.law.go.kr/LSW/flDownload.do?bylClsCd=110201&flSeq=142695775&gubun=)의 파란 바탕, 둥근 모서리, 흰 테두리, 가장 큰 한글과 보조 로마자 비율을 참조했다. .80 × .20m, 두께 3mm 표지판은 이 프로젝트의 편집 가능한 근사 템플릿이다. 원자료에 없는 기초번호와 방향표시는 넣지 않았다. [별표 6](https://www.law.go.kr/LSW/flDownload.do?bylClsCd=110201&flSeq=142695833&gubun=)의 가로 배치 유형이 참고점이며, 현장의 부착 위치와 정확한 치수를 측량한 것은 아니다.
- [도로교통법 시행규칙 별표 3](https://www.law.go.kr/flDownload.do?bylClsCd=110201&flSeq=161794255&gubun=) 가로형 삼색등의 1,065 × 355mm 외함과 지름 300mm 렌즈를 모델 기준으로 삼았다. 세 렌즈, 깊이가 있는 차광 후드, 보강암, 지주, 기단을 각각 두께가 있는 기하로 만들었다. 도로 가장자리를 찾은 뒤 지주를 배치하고 도로를 향해 팔을 뻗는다. 각 교차로의 실제 기둥 수, 배선, 화살표 종류, 신호 주기는 확인되지 않았다. 붉은 렌즈는 모델을 읽기 위한 고정 예시이며 실시간 신호·운전 안내가 아니다.
- 노면은 원자료 `surface`가 있는 44개 도심 표본 구간에 추가했다. 기존 표고와 도로 껍질의 실제 삼각형에 맞춘 두께 있는 아스팔트 갓길·골재, 석재·자갈·콘크리트 구간, 맞물린 개별 포장 블록, 분절 콘크리트 경계석이 있다. 기존 차선과 겹치지 않도록 아스팔트 보강은 가장자리 띠로 제한했다. 연석 설치 자체가 OSM으로 실측된 것은 아니다. 도시 전체의 모든 도로가 근접 상세화되었다고 보지 않는다.
- 노면은 `Asphalt`, `AsphaltAggregate`, `Paving`, `Stone`, `Gravel`, `Concrete`, `GraniteCurb` 등의 재질로 구분된다. 노면 단면은 윗면뿐 아니라 양 옆, 바닥, 양 끝이 닫힌 볼륨을 가진다. 표지판, 테두리, 글자, 렌즈, 후드, 포장과 골재가 모두 메시다. 글씨는 설치된 공개 Noto Sans CJK 벡터를 기하로 변환하여 GLB에서 텍스처나 외부 글꼴을 요청하지 않는다.

## 확인 범위

| 항목 | 개수 |
| --- | ---: |
| 도심 공개 도로·보행로 way | 916 |
| 매핑 신호 노드 | 38 |
| 합친 후보 교차로 | 19 |
| 도로 밖 어깨를 찾은 신호기 모델 | 16 |
| 재사용 도로명판 | 16 |
| OSM 표면 태그의 물리 단면 보강 | 44 |
| 경계석 / 독립 포장 블록 / 골재 | 990 / 4,838 / 13,546 |

지주를 세울 도로 옆 영역을 안정적으로 찾지 못한 세 군집에는 억지로 신호등을 놓지 않았다. 샘플 GLB에는 판·신호등 공용 메시를 복제 배치했고, 같은 도로명의 글자 역시 공유한다. `road-streetscape.glb`는 기존 월드 좌표계의 km 단위다. 미터 편집본은 같은 장면을 분리하기 쉽게 컬렉션으로 저장한다. [상세 인덱스](../../data/road-streetscape-metrics.json)에 원본 노드/way ID와 위치가 기록되어 있다.

![경주 포석로와 첨성로 교차부의 메시 표현](../renders/gyeongju-road-streetscape.jpg)
![포석로의 양각 메시 글자와 흰 테두리](../renders/gyeongju-road-streetscape-plaque.jpg)

## 편집·재현

지도 메뉴의 **포석로·첨성로 교차로**를 누르면 신호등·명판을, **포석로1050번길 · 포장 골목**을 누르면 각각의 3D 포장 블록을 거리에서 확인할 수 있다. [재사용 Blender 라이브러리](../../models/road-streetscape-kit.blend)의 판·글자·등기구는 공유 메시이며, 다른 지점에 배치하거나 전역 조립에 가져올 수 있다. 기존 전역 Blender 원본은 덮어쓰지 않는다.

저장소 루트에서 Vite 의존성을 설치하고 Blender 4.3 이상, 해제된 원본 GLB, 한글 글꼴이 필요하다. 로컬 파일 경로는 시스템에 맞게 바꾼다.

```sh
node scripts/unpack-world-glbs.mjs out/world-editable
blender -b --python-exit-code 1 --python scripts/build-road-streetscape.py -- \
  --repo . --terrain out/world-editable --snapshot data/road-streetscape.osm.odbl.json.gz \
  --font /usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc \
  --blend out/gyeongju-road-streetscape.blend --glb out/road-streetscape-raw.glb \
  --stats data/road-streetscape-metrics.json
gltfpack -i out/road-streetscape-raw.glb -o assets/road-streetscape.glb -c -kn -km -ke -vpf -vp 20
node --test tests/road-streetscape.test.mts
```

최종 웹 GLB에서 두 공용 틀이 다른 기둥과 위치에 같은 메시 ID로 배치되는지, GLB가 경계와 각 재질을 기대대로 읽는지, 텍스처 항목이 없는지 Node의 Three.js 파서에서 확인했다. 표지·신호·포장 3D를 Blender에서 도심 데이터와 겹쳐 시각 검토했다. 렌더에 들어간 주변 건물은 기존 공개 지도 기반 근사다.

[포석로·첨성로 차선 2차: 지표면에 붙는 가장자리선·중앙선·정지선](POSEOK-LANE-MARKINGS.ko.md)
