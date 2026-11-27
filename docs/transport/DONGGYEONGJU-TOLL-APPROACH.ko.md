# 동경주 요금소: 비탈에 갈라져 보이던 노면과 차선

사용자가 촬영한 장소(동경주 요금소)를 동일 위치의 실제 운영 빌드에서 다시 열었다. 정면 아래에는 광장과 다른 사면으로 이어지는 아스팔트, 중앙에는 차선처럼 보이는 여러 갈래 선, 옆에는 바닥 위아래를 오가는 진입로가 동시에 보였다. 폴리곤을 위로 띄우거나 AA를 바꿔서 덮을 문제가 아니었다.

| 기존 운영 기하 | 접지·단일 노면 합성 후 |
| --- | --- |
| ![동경주 기존 진입로, 광장 겹침과 찢어지는 도색](../renders/dong-toll-approach-before.jpg) | ![동경주 새 진입로, 연결된 광장과 일관된 양쪽 진입 경계](../renders/dong-toll-approach-after.jpg) |

## 무엇이 겹쳤나

- 기존 동경주 요금소의 폭이 일정한 요금광장이 250m 표시용 DSM을 그대로 샘플링했다. 기존 지붕과 부스는 같은 OSM 위치였지만 바닥은 경사와 측면 폭을 별도로 정리하지 않았다.
- 전역 도로 남동 타일의 포장, 고속국도 65호선 램프·도색, 요금광장 바닥이 같은 위치에 렌더됐다. 세 메시의 높이나 폭, 차선이 반드시 같지는 않다. 멀리서 여러 포장 가장자리와 도색이 같은 줄처럼 교대로 보였다.
- 첫 수정에서도 기존 광장이 보였다. GLTFLoader가 공백을 밑줄로 변경했고, 다중 재질 램프의 실제 렌더 노드는 이름이 없는 자식이었다. 디코딩 결과에서 부모 램프와 자식 노드를 추적해 기존 포장과 도색을 정확히 선택했다. 요금소 캐노피와 부스 배치, 동해고속도로 본선·교량에는 손대지 않았다. 다만 기존 포장 표고에 맞춰져 떠 있거나 묻히던 기둥·부스 기초는 새 광장에 맞췄다.
- 첫 지형 합성은 생성 수식으로만 경계를 검사했다. 원본 압축 GLB를 광선으로 찍어 보니 실제 DSM 접합에 최대 약 10cm 차가 있었고 수목 표면의 음영도 달랐다. 두 번째부터는 원본 GLB의 실제 삼각형과 정점색을 읽어 접합했다. 새 DSM에도 기존 숲 셰이더를 적용하고 포장 주변 흙의 나무 뿌리 높이는 수정된 메시를 샘플링한다. 멀고 가까운 나무의 ID와 위치는 바꾸지 않는다.

## 제작과 안전 조건

동경주 OSM 두 방향 램프 [389527422](https://www.openstreetmap.org/way/389527422)와 [550097604](https://www.openstreetmap.org/way/550097604), [짧은 연결로](https://www.openstreetmap.org/way/1010955825), [업무용 지상로 두 갈래](https://www.openstreetmap.org/way/1010955826)를 한 좌표계에 맞췄다. [업무용 지하 접속](https://www.openstreetmap.org/way/1010955828)은 지상 도로로 만들지 않았다. 도로 선형은 © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright). 지형은 기존 경주 DSM과 [Copernicus DEM GLO-30](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM)의 상대 기복을 사용했다.

Blender에서 두 램프와 광장을 실제 표면 하나로 합치고, 측벽·바닥을 더해 입체 아스팔트로 내보냈다. 기존 직사각형 광장과 추정 차선은 교체했다. 양쪽 가장자리 백색 표시는 실제 차선 수나 통행 방식이 아닌 시각적 경계다. 지붕의 지도를 보존하고 지붕 아래 기존 부스의 평면 위치와 형태를 유지했다. 네 받침의 윗끝은 보존하고 밑면만 새 광장에 닿게 했다. 길어깨 옆 흙은 같은 높이 함수에서 절·성토로 연결한 후 기존 DSM으로 점진적으로 넘긴다. 보정 범위는 **325 × 330m**다. 웹과 자유비행은 흙·노면을 같은 안정화 조건으로 사용하는 방식이다.

보정 자산, 정확한 지역 모델, 남동 도로, 외곽 도로·고속도로, 기존 요금소 바이트를 모두 검증한다. 원본 일부가 없거나 다르면 접근로 교체를 하지 않으므로, 받을 수 있는 기존 도로는 그대로 표시된다. 파일 지문은 위치나 도로 높이의 현장 실측 증명이 아니다.

## 실제 배포 모형 재검수

- 압축 GLB의 실제 삼각형과 원래 월드 지형과의 접합점 6곳은 최대 **0.0032m**, 두 램프 좌우 네 곳은 실제 기존 남동 도로 포장 삼각면과 최대 **0.067m** 차이였다. 보정 광장 네 곳의 높이차는 약 **0.20m**다. 이 값은 디지털 모형 좌표계의 수치이며 측량오차나 고속도로 시공기준을 뜻하지 않는다.
- 실제 웹 화면에서 지붕과 연결로는 보존했다. 기존 포장·도색·펜스 5개를 끄고 부스·받침 조합 7개는 위치와 상부를 보존하여 새 노면에 연결했다. 남동 파일을 일부러 누락하면 교체 지형과 포장이 꺼지는 실패 경로도 확인한다.
- [편집용 Blender](../../models/dong-toll-approach.blend)는 지형·폐합 노면·가장자리 도색과 위치를 맞춘 기존 구조물의 편집 메시를 담았다. [Cycles 확인 컷](../renders/dong-toll-approach-blender.jpg)은 원래 캐노피 씬을 참고용으로 링크해 촬영했다.
- [네 요금소 중복 사전 감사](measurements/toll-road-overlap-baseline.json)는 원래 GLB를 ±56m 창에서 2m 간격으로 읽는다. 세 레이어가 만난 표본은 경주 288, 서경주 196, 동경주 198, 남경주 197이다. 1m 초과 높이차를 보이는 동시 투영은 동경주 30점, 나머지 세 곳 0점이었다. 나머지 곳의 중복 후보는 별도 검수 대상으로 남긴다. 입체교차도 평면에서 겹치므로 이 숫자만으로 다른 구간을 자동으로 잘라내지 않는다.

## 재생성

1. 외부 TIFF가 있다면 **scripts/prepare-dong-toll-approach.py**에 GLO-30 TIFF, 공개 OSM 도로 데이터, 출력 JSON을 차례로 넘긴다. 입력을 다시 구하지 않아도 저장소에 파생 표본과 로컬 지도 선형이 있다.
2. **node scripts/sample-dong-toll-approach.ts assets/gyeongju.glb assets/road-network-southeast.glb**로 실제 지형·노면 삼각형의 JSON을 추출한다.
3. **scripts/build-dong-toll-approach.py**는 Blender 배치 모드에서 context JSON, 경주 DSM 요약, 실제 원본 표본 JSON, 기존 models/gyeongju-toll-gates.blend, 출력 디렉터리를 순서대로 받는다. Blender Python 환경에 Shapely 2.1을 두고 **BLENDER_VENDOR**로 경로를 지정한다. 생성 GLB를 **gltfpack -cc -vpf -vp 20 -vn 10 -kn -km -ke**로 패킹한다.
4. **node --test tests/dong-toll-approach.test.mjs**로 패킹된 삼각면과 원본의 경계·마스크·오류 상태를 점검한다. 별도 기준 재감사는 **node scripts/audit-toll-road-overlap.mts**로 실행한다.
