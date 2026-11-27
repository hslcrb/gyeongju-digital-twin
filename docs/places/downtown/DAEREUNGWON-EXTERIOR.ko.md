# 대릉원 외부: 봉분과 산책로를 같은 지도에

이전의 대릉원은 장소 한 점 주위에 임의의 봉분 다섯 개를 배치한 개념 표시였다. 새 장면은 [OSM 대릉원 경계 way 42435919](https://www.openstreetmap.org/way/42435919) 안에서 확인되는 봉분과 옥외 보행로를 찾아 같은 도시 좌표에 놓는다. [경주시 역사유적 소개](https://gyeongju.go.kr/tour/page.do?mnu_uid=4729)가 소개하는 대릉원은 23기다. 이 레이어는 지도에서 선형과 외곽을 확인한 일부만 다루므로 23기의 전수 측량 모델은 아니다.

![대릉원 지도 외곽의 봉분과 탐방로 Blender 렌더](../../renders/daereungwon-exterior.jpg)

## 반원 복제 대신 기록이 있는 단면을 구별

| 대상 | 확인 근거와 모델에 쓴 값 |
| --- | --- |
| 천마총 | [OSM way 382249601](https://www.openstreetmap.org/way/382249601)의 위치와 [국립문화유산연구원 천마총 해설](https://portal.nrich.go.kr/kor/archeologyUsrView.do?idx=11258)의 봉분 지름 47m·높이 12.7m. OSM 외곽보다 47m 수치를 우선했으며, 기슭에서 이어지는 경사는 매끄러운 추정 곡선이다. 내부 전시·갱도나 입구 단면은 구현하지 않았다. |
| 황남대총 | [OSM way 382249596](https://www.openstreetmap.org/way/382249596)의 지표 외곽을 1m 간격으로 자르고 [국립문화유산연구원 황남대총 해설](https://portal.nrich.go.kr/kor/archeologyUsrView.do?idx=5506&menuIdx=567)의 남분 22.24m와 북분 22.93m를 두 봉우리 높이로 참조했다. 기록상의 전체 120×80m와 현재 모델의 OSM 바깥 상자 약 97×97m는 같은 경계값이 아니다. 모델은 지도 배치와 주변 산책로의 관계를 위해 OSM 외곽을 택했으며, 120×80m 고고 실측 재현을 주장하지 않는다. 능선의 연결부와 경사 곡선은 근사다. |
| 미추왕릉·검총과 다른 봉분 | [미추왕릉 way 382249593](https://www.openstreetmap.org/way/382249593), [검총 way 382249575](https://www.openstreetmap.org/way/382249575) 등 16개 전체 모델링 대상 중 나머지는 개별 OSM 바닥 윤곽을 따랐다. 이름 태그가 없는 봉분에는 지명을 새로 붙이지 않았고, 고도 자료가 없는 봉분 높이는 바닥면적에 따른 범위 추정이다. |

외곽 확인에는 [경주시 종합 관광 안내지도](https://gyeongju.go.kr/design/tour2019/file/tourMap/01/tourMap1_front.pdf)·[공개 항공영상](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)을 교차 참고했다. 원본 지도·사진을 결과물의 텍스처로 복제하지 않았다.

![황남대총 두 마루가 이어지는 외부 단면을 확인하는 Blender 렌더](../../renders/daereungwon-mounds.jpg)

## 산책로와 수변 표현

옛 고분 모델처럼 지름이나 길이만 맞춘 선을 긋지 않았다. OSM의 보행 way를 공원 경계로 자르고 봉분에 걸친 부분은 제외했다. 생성한 17개 야외 구간의 중심선 합계는 약 2.53 km이며, 이는 중복 제거한 하나의 방문 코스 또는 실제 걸음 거리가 아니다. 연결이 끊긴 곳에 임의의 선을 추가하지 않았으며 내부, 계단, 실시간 접근 제한을 추정하지 않는다. `paving_stones` 태그는 석재색, 미확인 구간은 중립색으로 구분했다. 개별 폭·재질·통행 가능 여부는 현장 조사나 운영 공지가 아니다. [연못 way 1301227262](https://www.openstreetmap.org/way/1301227262)의 수변 윤곽에는 지표 메시에 맞춘 가시화 표면만 더했고, 수심과 수면 표고는 모델에 없다.

## 검수와 다시 만들기

Blender에서는 도심 3D 지형에 맞춰 공간 배치를 렌더링했다. Three.js에서는 압축 GLB를 실제로 열어 지리 앵커, 47m 천마총 폭, 서로 다른 고분과 산책로 메시의 수, 텍스처 무의존을 검사했다. 웹은 자산 로드 성공에 한해 ‘대릉원 고분 개념’ 노드만 숨기고, 전체 Blender 원본에 상세 에셋을 병합할 수 있다.

OSM 좌표·태그 © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright). 스냅샷 bbox, 원본 해시, 지명별 way, 참조 고도를 `data/daereungwon-exterior.json`에 담았다.

```sh
node scripts/unpack-world-glbs.mjs out/world-editable
blender -b --python-exit-code 1 -P scripts/build-daereungwon-exterior.py -- \
  --repo . --source data/daereungwon-exterior.json --terrain out/world-editable/city-detail.glb --out out
npx --no-install gltfpack -i out/daereungwon-exterior.glb -o assets/daereungwon-exterior.glb -c -kn -km -ke -vpf -vp 20
cp out/daereungwon-exterior-metrics.json data/
node --test tests/daereungwon-exterior.test.mts
blender -b out/daereungwon-exterior.blend -P scripts/render-daereungwon-exterior.py -- \
  --city out/world-editable/city-detail.glb --out docs/renders
```
