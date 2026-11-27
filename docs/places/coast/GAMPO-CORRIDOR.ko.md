# 경주 도심에서 감포항까지: 중간 연결축

[Blender 포괄 조감](../../renders/previews/gampo-corridor-preview.jpg)은 황리단길 인근에서 출발해 도심 도로, 산지와 그 사이 마을, 동해안과 감포항 인근까지 이어지는 하나의 **지도 시각화**다. 이 데이터는 기존 전역 지형 위에 얹으며, 별도의 감포항 근접 모델을 대체하지 않는다. 이 브랜치 자체는 뷰어·도메인을 바꾸지 않는다.

## 무엇을 확인했나

- 115개 OSM 도로 연결 구간이 정해진 출발점과 도착점 사이에서 직접 이어진다. 경로 구간 길이 합계는 지도 좌표에서 38,245 m, 이 중 34,280 m는 [OSM 국도 4호선 관계 10727386](https://www.openstreetmap.org/relation/10727386) 버전 225의 way 멤버로 확인했다. 태그가 국도와 유사하거나 간선이라서 추정한 것이 아니다.
- 동쪽 접근부는 시 전역 입력의 지도 데이터만으로는 항구 기준점과 741 m 떨어졌다. [동쪽 도로 한정 지도 추출](https://api.openstreetmap.org/api/0.6/map?bbox=129.475,35.777,129.516,35.807)을 보완하고 같은 출처의 way 태그 및 노드를 검산했다. 접속 구간은 국도 관계 멤버와 별도의 색이다. 국도 번호가 같아도 관계에 없는 구간은 국도 증명으로 사용하지 않았다.
- 먼저 부모 스냅샷의 선형과 새 지도 추출의 좌표점으로 연결 후보를 찾고, 현행 OSM API에서 선택 way의 노드 배열을 취득했다. 모든 이음새에서 좌표가 같고 실제 OSM 노드 ID도 같은지 확인한다. 교차해 보이는 두 선을 임의로 이어 붙이거나 말단을 직선으로 연결하지 않는다. 기존 명소 위치와 실제 연결축의 두 끝은 각각 32.8m, 38.2m 떨어져 있다. 아래 좌표표는 끝점을 명소 위치로 잘못 읽는 것을 방지한다.
- *도시/항구 접속(청록), 관계로 확인한 국도 표면(주황), 지도 bridge 태그(황색)*를 분리했다. 교량 20은 *지도 way 구간* 수이며 물리 구조물 20개라는 뜻이 아니다. 폭과 높이도 도로/교량 실측이 아닌 가독성을 위한 표현이다.
- 토함산터널은 OSM way 794806129의 지도상 한 방향 구간이다. 현행 지표를 밟는 도로처럼 표시하지 않고 시작·끝에 보라색 고리만 둔다. 조감에서 고리 사이가 비어 있는 것은 의도한 것으로, 지도 노드 체인은 그 안에서도 연결된다. 터널 단면·내부·지하 표고·진입로 운영은 모델링하지 않았다.
- 신계리·범곡리·장항리·어일리·문무대왕면·팔조리·전촌리·감포읍의 8개 지도 지명점을 별도 고리로 놓았다. 행정경계·건물 또는 시설 위치 표시는 아니다.

| 지도상 끝 | OSM way·node | 경도·위도(OSM 지도 노드) | 경주 장면 X / 북방향 m |
| --- | --- | --- | --- |
| 도심 · 황리단길 인근 | [1481128761](https://www.openstreetmap.org/way/1481128761) / [13584911878](https://www.openstreetmap.org/node/13584911878) | 129.210011°E, 35.8361113°N | −89.3 / 456.9 |
| 감포항 인근 | [1160838188](https://www.openstreetmap.org/way/1160838188) / [10796841922](https://www.openstreetmap.org/node/10796841922) | 129.5027833°E, 35.8058594°N | 26333.8 / −2905.1 |

**이 결과는 길찾기, 통행방향, 소요시간, 현재 접근성, 공사/재난 중 우회, 도로 치수·표지, 제한속도 또는 안전 안내가 아니다.** 그래프는 지도 연결을 골라 표시할 뿐 일방통행·회전 제한을 풀지 않는다. 현장 이동에는 최신 공식 안내를 사용해야 한다. 중간 모든 건물·마을·토지의 복원도 아니다.

## 출처와 라이선스

- [OpenStreetMap / ODbL 1.0](https://www.openstreetmap.org/copyright): 부모의 Geofabrik 2026-11-23 스냅샷, 2026-11-26 KST에 취득한 OSM 국도 4호선 관계와 동쪽 지도/way 응답, [Overpass 조회](https://overpass.kumi.systems/api/interpreter)의 지명점을 사용했다. Overpass 서버가 준 데이터 시각 **2026-06-01 08:52:28 UTC**는 지명점에만 적용되며 11월 현황으로 해석하지 않는다. 가공 지도는 data/gampo-corridor-osm.odbl.json.gz에 ODbL 1.0 및 원자료 체크섬과 함께 있다. 사용자에게 결과를 제공할 때 OSM 출처 링크와 ODbL 가공 데이터 접근 경로를 함께 둔다.
- [Copernicus DEM GLO-30](https://registry.opendata.aws/copernicus-dem/)은 전역 모델의 250m 표본을 재사용해 시야 내 지형 높이에 맞췄다. 별도 표고·수심 자료나 교량 데크 실측은 없다. DEM 스냅샷과 ODbL 지도 스냅샷은 섞어 배포하지 않는다.
- [경주시 국도 4호선 경주–감포 구간 공용 관련 공고](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=423&pageNo=832&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=74167&parm_mnu_uid=0&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchSDate=1960-01-01&srchKeyword=&srchOrder=&srchVoteType=1&step=258)와 [경주시 문무대왕면](https://gyeongju.go.kr/village/yangbuk/page.do?mnu_uid=447)으로 지역 관계를 교차 확인하였다. 시청 지도·사진 원본과 제3자 자료를 재게시하지 않았다.

produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

## 재현과 검증

```sh
# 이미 저장된 두 입력 스냅샷을 사용. Blender 4.3.2와 저장소 lockfile 기준.
npm ci
mkdir -p out/corridor
blender -b --factory-startup --python-exit-code 1 --python scripts/build-gampo-corridor.py -- data out/corridor --render
cp out/corridor/gampo-corridor.blend models/
npx --no-install gltfpack -i out/corridor/gampo-corridor.glb -o assets/gampo-corridor.glb -cc -vpf -vn 12 -kn -km
npm test
```

새로 원자료를 취득할 때는 OSM relation/10727386.json, 위 범위의 동쪽 OSM map XML, scripts/gampo-corridor-places.overpass 쿼리 결과와 기준 data/gyeongju-scene.json.gz가 필요하다. prepare-gampo-corridor.py에 기준 장면·관계 JSON·동쪽 XML만 주면 아직 메타데이터가 필요한 way ID의 CSV를 반환한다. [OSM ways.json](https://wiki.openstreetmap.org/wiki/API_v0.6#Multi_fetch:_GET_/api/0.6/[nodes%7Cways%7Crelations]?#multi_fetch)에서 해당 ID를 취득한 다음, 같은 3개 경로 뒤에 출력 폴더·Overpass JSON·ways JSON을 추가해 스냅샷을 만들 수 있다. 관계·노드 정합 검사가 실패하면 임의 연결을 채우지 않고 멈춘다.

- Blender 조감 1600×900 눈검증: 동쪽으로 이어지는 실제 표면 도로, 기존 DSM 산지 지형 및 터널 공백과 두 보라색 끝을 확인.
- 실물 파일: gltfpack 0.25.0 / 48,848 B / 15 메시·4,138 삼각형 / SHA-256 e573c07aacd256617551eb223649ddbbb1c2bb4a8d8e00aee23f5d9dccef29ee.
- Three.js 0.180.0의 GLTFLoader+MeshoptDecoder로 직접 디코딩하고, 입력 체인의 모든 노드와 좌표가 이어지는지 검산하였다. 초기 로딩과 선택 동작은 뷰어 통합에서 확인한다.

## 뷰어 조립 계약

Blender/GLB의 좌표, 수평 스케일, 표고 2×는 전역 모델과 동일하다. Three.js에서 동쪽 +X, 북쪽 −Z, 위 +Y이며 1단위=1km. 기존 전역 지형의 높이 보간 공식과 같은 식을 쓴다. GLB는 **전역 모델 위에 추가**하는 방식이며 이미 바닥이 있는 모델을 갈아끼우지 않는다. GLB에는 렌더용 지형이 없다. 활성화 시에만 같은 origin과 Access가 걸린 주소에서 추가 자산을 불러오며 다른 장소로 전환하면 숨긴다. 그림에 보이는 절단된 지형은 Blender 조감 전용이다.
