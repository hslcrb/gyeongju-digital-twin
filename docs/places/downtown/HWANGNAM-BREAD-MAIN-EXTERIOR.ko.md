# 경주 황남빵 본점 외관

경주 **황남빵 본점, 태종로 783(황오동)**의 남향 외관만 제작했다. 이름 유래의 황남동과 현재 본점 주소를 구분한다. 황남쫀드기·찰보리빵·십원빵과 다른 장소다. 태종로 쪽에서 보이는 밝은 석재판, 비대칭 지붕, 오른쪽 유리면과 간판을 맞췄다.

## 자료와 모델 범위

- [황남빵 공식 매장 안내](https://hwangnam.com/shopinfo/store.html)에서 본점 주소와 상호를 확인했다. [2023년에 공개된 본점 정면 사진](https://www.ohmynews.com/NWS_Web/View/img_pg.aspx?CNTN_CD=IE003111813) 및 [2025년 경북매일 사진](https://www.kbmaeil.com/article/20251103500187)을 교차 비교했다. 사진에서 읽히는 `황남빵`, `경주시 지정 전통음식`, `천년약속 경주의 맛`, `千年約束 慶州神味`를 메시로 제작했다. Noto Sans CJK 윤곽으로 만든 근사 글꼴이며 공식 로고 파일이나 사진을 재사용하지 않았다.
- [OSM 황남빵 점](https://www.openstreetmap.org/node/4297810997), [서쪽 외곽](https://www.openstreetmap.org/way/1414185327), [전면 동쪽 외곽](https://www.openstreetmap.org/way/1414185329), [후면 외곽](https://www.openstreetmap.org/way/1414185328), [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)를 대조했다. OSM 점은 매장의 대표 위치이며, 모델 포커스는 그 점을 그대로 쓰지 않고 사진에 보이는 남향 정면 중앙으로 옮겼다. [OpenStreetMap 저작자](https://www.openstreetmap.org/copyright).
- 지상에서 보이는 낮은 프레임과 금색 수직루버, 흰 석재 줄눈, 우측 반사 유리와 가로 프레임, 앞에 돌출된 주황 글자를 개별 메시로 했다. 유리는 불투명 재질이며 색과 반사로만 표현한다. 매장 내부, 진열·생산·판매 정보, 주차면·횡단보도·차량·인접 점포를 새로 만들지 않았다.
- 외벽 폭 약 29.2m와 최고 높이 약 9.19m는 공개 항공과 사진의 비례로 잡은 모델값이다. 실측 수치가 아니며, 정면에서 보이지 않는 두 측후면은 OSM 외곽을 따른 장식 없는 닫힌 외피다. 기존 후면 본관은 보존한다.

## 씬 통합과 보존

- WGS84 정면 앵커 `129.2137068267619, 35.840765687692894`. 프로젝트 원점 동 `244.02m`, 북 `974.70m`. Three.js는 km 단위, 북쪽 `-Z`다.
- 실제 도시 DSM 앵커 `Y=83.880859375m`, 장소 고도 `41.9404296875`(기존 설정의 2배 시각 높이 적용). 건물 기단의 접지 차는 각 실제 DSM ray를 이용한다. 기본 경관 추천 정면 방향 `[.025,.18,.9997]`, 장소 `hwangnam-bread-main`, GLB 내부 포커스 `hwangnam-bread-main-focus`.
- `city-detail.glb`에서 정면 두 OSM 건물 `1414185327`, `1414185329`만 각각 **벽 8 + 지붕 2면**을 재도출한다. 동일 자료의 외곽 꼭짓점, 정확한 원래 고도, 재질 종류, 면 수, 기존 소유자와의 중복 여부를 모두 만족할 때만 교체한다. 파일이 바뀌면 다시 계산하며, 애매하거나 일부만 확인되면 기존 스킨을 그대로 두고 새 외관은 표시하지 않는다. 등록된 후면 건물 `1414185328`은 도출 결과에서 고유 이웃으로 확인한 뒤 변경하지 않는다.
- 황리단길 상가·지형·나무·태종로 레이어를 건드리지 않는다. 기존 황리단길 입면 GLB의 그룹 전체 바운딩 박스는 이 일대를 포함하지만 개별 입면 메시와 새 모형의 실제 범위는 겹치지 않았다. 광범위한 공간 컷, 도로 마스크, 지면/비행 콜라이더 교체가 없다. 기존 도시 지표와 건물 셀 등의 연속성을 유지한다.

## 검증과 재현

Three.js에서 Meshopt 디코딩, 두 전면 외피, 실제 문자 메시, 한글·한자 수직 읽기 순서와 불투명 유리, 접지를 검사했다. 실제 패킹된 도시 모델에서 기단 6개 위치를 쏴 바닥 오차 2.5cm 미만을 확인했고, 정면 아래 5개 가로선의 도로 메시 비중첩을 검사했다. 동적 가림은 원본 및 독립 재패킹 검증, 이미 소유된 면과 잘못된 GLB의 실패 보존을 시험했다. 두 그림은 Blender 원본을 실제 도시 DSM 표본 위에 얹어 Cycles로 렌더링했다. 주변에 보이는 무채색 지표는 프리뷰 재질이며 런타임에 들어가지 않는다.

![태종로 방향 정면 Cycles](../../renders/hwangnam-bread-public-front.jpg)

![오른쪽에서 본 정면 외피 Cycles](../../renders/hwangnam-bread-public-oblique.jpg)

```sh
python scripts/derive-hwangnam-bread-proxy-source.py data/city-detail.json.gz data/gyeongju-scene.json.gz data/hwangnam-bread-proxy-source.json
blender -b -t 3 --python-exit-code 1 --python scripts/build-hwangnam-bread-main-exterior.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --font "$NOTO_CJK_BOLD" --out out/native
gltfpack -i out/native/hwangnam-bread-main-exterior.glb -o assets/hwangnam-bread-main-exterior.glb -c -kn -km -ke -vpf -vp 20
cp out/native/hwangnam-bread-main-exterior-metrics.json data/
HWANGNAM_BREAD_PROJECT_CITY=assets/city-detail.glb node --test tests/hwangnam-bread-main-exterior.test.mjs
blender -b out/native/hwangnam-bread-main-exterior.blend -t 5 --python-exit-code 1 --python scripts/render-hwangnam-bread-main-exterior.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --metrics data/hwangnam-bread-main-exterior-metrics.json --out docs/renders
```

[18회차 Blender 편집 원본](../../../models/gyeongju-night-facilities-18.blend). 실제 앱에서는 태종로 정면·동서 외피를 선택한다. 체크아웃 도시의 두 앞동 20면만 전체 소유권 검증을 통과한 경우에만 원래 외피와 바뀐다.

![현재 태종로 정면과 기존 주변 도로의 실제 Chromium 화면](../../renders/hwangnam-bread-browser.jpg)
