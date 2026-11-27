# 대릉원 개발기 · 서남 돌담의 석재와 기와

## 왜 봉분만으로는 부족했나

첫 외부 작업은 [봉분·탐방로·연못](DAEREUNGWON-EXTERIOR.ko.md)을 같은 지도에 놓았다. 멀리서는 구역이 읽히지만, 황리단길에서 대릉원 안쪽을 바라보면 봉분과 길 사이를 잇는 대표적인 돌담이 없었다. 봉분과 산책로를 다시 크게 만드는 대신, 공원 밖에서 실제처럼 돌담을 끼고 봉분을 바라보는 경험을 보강했다.

![돌담 작업 전, 같은 시점에서 보이는 기존 도로와 봉분](../../renders/daereungwon-stonewall-before.jpg)
![같은 카메라에서 돌담과 기와를 추가한 후](../../renders/daereungwon-stonewall-after.jpg)

경주시 공식 [대릉원 돌담길 소개](https://search.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=349&mnu_uid=4715)는 후문 인근부터 정문까지 이어지는 약 550m 경관과, 기와를 올린 돌담 위로 드러나는 봉분의 모습을 설명한다. [경주시 상상황리단길 사진](https://xn--wk0bx2gp2g1p7a.kr/article/view.nm?article_id=385&bbsId=6), [한국관광공사 돌담길 축제 페이지](https://korean.visitkorea.or.kr/kfes/detail/fstvlDetail.do?fstvlCntntsId=82795fb1-3ab3-47f8-81d3-09251001b3e1)에서 회갈색 석재, 옅은 줄눈, 처진 면과 솟은 줄의 기와 배열을 대조했다. [OSM way 42435919](https://www.openstreetmap.org/way/42435919)는 barrier=wall로 기록된 대릉원 외곽선이다. 그중 서남 방향 세 구간의 네 점을 골랐다. 원본 사진과 지도는 텍스처에 복제하지 않았다.

## 구현한 범위

- 367.85m를 모델링했다. 안내 코스 전체를 담장이 이어진다고 가정해 모두 덮지 않았다. 문·통로 위치를 확인하지 못한 양 끝에서는 12m씩 남기고, 가운데 두 절점은 안전 대조에 통과한 짧은 연결부로 이었다.
- 공원 경계선에서 공원 쪽으로 1.35m 들어간 위치에 놓았다. 담 폭 약 0.82m, 높이 1.57–1.67m, 이 후퇴값은 사진의 비례를 유지하며 기존 도시 메시와 충돌하지 않도록 정한 작업값이다. 현장의 실측 높이나 개별 석재의 고고학 정보가 아니다.
- 받침돌과 연회색 모르타르, 너비와 높이가 조금씩 다른 네 열의 돌, 기와 받침, 얕게 처지는 지붕 면과 솟은 기와를 분리했다. 돌 외판 5,801개와 기와 반복 단위 984개는 Blender 메시다. 반복 재료는 색 계열에 맞춰 묶되 눌린 줄눈과 기와 경사는 형상으로 남겼다.
- 문, 개별 가로수의 종과 위치, 유물, 관람 제한 및 고분 내부는 가정하지 않았다. 기존 16개 봉분, 탐방로 17개, 연못, 도로와 도시 지형을 수정하지 않았다. 새 GLB는 돌담 외부만 담고, 비교 렌더의 배경은 이미 있던 메시다.

![돌담 가까이에서 보이는 돌과 기와 이음 및 기존 봉분](../../renders/daereungwon-stonewall-context.jpg)

## 접지와 도로를 그대로 두는 방법

벽을 수평 판에 만들어 한꺼번에 낮추면 완만한 돌담길의 높이 변화가 사라지거나 일부 지형에서 공중에 뜬다. 그래서 배포용 기존 city-detail.glb 지형의 삼각형을 읽어서 받침돌과 벽의 각 좌우·모서리를 개별 투영했다. 받침돌 하부는 기존 지면에 약 13cm 들어가고 윗면은 기존 경사를 따른다. 지형 마스크나 차로, 통로 차단 메시를 새로 추가하지 않았다.

대릉원, 도심, 중앙 도로망, 가로 시설 자산의 투영 삼각형 221,369개를 확인했다. 담 최고 폭에 31cm를 더한 검사용 통로는 기존 도로·봉분·탐방로·연못과 겹치지 않았다. 최종 압축 GLB에서 읽은 가장 바깥쪽 점도 이 검사용 통로 안에 있다. 이 수치는 지도 메시 대조이며 현장 안전 이격거리나 지금의 보행 환경을 보증하지 않는다. 네 원본 자산의 Git blob과 OSM 스냅샷 SHA는 [계획 데이터](../../../data/daereungwon-stonewall-plan.json)에 고정했다. 바뀐 자산이 들어오면 그대로 통과하지 않는다.

## 렌더와 최적화 기록

같은 기존 지형·봉분·도로, 같은 조명·렌즈·카메라에서 돌담만 끈 전후 렌더를 저장했다. 처음 고른 보행 높이 카메라는 도시 구조물에 가려 검은 화면을 만들었다. 원래 배경을 없애지 않고, Blender 광선 검사로 실제 담장이 보이는 눈높이와 방향을 고른 뒤 렌더했다. 세 번째 렌더는 돌 접합부와 기와의 반복이 실제 공간에 입체적으로 배치됐는지 확인하는 더 낮은 시점이다.

16비트 위치 양자화는 이 모델에서 압축 크기를 줄이지 못했다. 경계 잠금 단순화의 경우 삼각형 1,528개가 줄었지만 약 5KB만 절감돼 작은 돌 면과 줄눈을 보존하는 내보내기를 선택했다. 최종 Meshopt GLB는 1,947,056바이트다. 이 비교는 웹 전체 FPS를 측정한 결과가 아니다. 별도 돌담 자산은 기본 도시 배경과 분리했다. Blender 원본에는 외부 라이브러리 링크나 사진 파일이 없다.

검사는 실제 압축 모델을 열어 정점 11,704개가 등록 통로 안에 드는지, 기와 윗면 327곳의 기존 지면 대비 높이가 1.564–1.666m인지 확인한다. 원본 위치와 지형을 둔 상태에서 입체 높이와 형상이 보존되는지 확인하는 검사다.

## 다시 만들기

```sh
node scripts/unpack-world-glbs.mts /tmp/daereungwon-wall-input city-detail.glb daereungwon-exterior.glb road-network-central.glb
node scripts/derive-daereungwon-wall-spans.ts "$PWD/assets" data/daereungwon-stonewall-plan.json /tmp/daereungwon-wall-plan.json
blender -b --python-exit-code 1 -P scripts/build-daereungwon-stonewall.py -- --plan /tmp/daereungwon-wall-plan.json --terrain /tmp/daereungwon-wall-input/city-detail.glb --repo "$PWD" --out /tmp/daereungwon-wall-output
npx --no-install gltfpack -i /tmp/daereungwon-wall-output/daereungwon-stonewall-raw.glb -o /tmp/daereungwon-wall-output/daereungwon-stonewall-city.glb -cc -kn -ke -vpf -vn 12
blender -b /tmp/daereungwon-wall-output/daereungwon-stonewall.blend --python-exit-code 1 -P scripts/render-daereungwon-stonewall.py -- /tmp/daereungwon-wall-input /tmp/daereungwon-wall-output
node --test tests/daereungwon-stonewall.test.mts
```

위치·외곽선 © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright). 사진은 형태와 재료를 확인하는 출처이며 결과물에 복제하지 않았다.
