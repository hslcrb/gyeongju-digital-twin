# 원자료와 빌드 재현

| 자료 | 쓰임과 제한 |
| --- | --- |
| [국가공간정보포털 원자료 기반 시군구 GeoJSON](https://github.com/KnellBalm/kr-admin-geojson) | `SIG_CD=47130`. 2023-07-29 배포 원자료의 WGS84 가공본, 0.0005° 일반화. 해상 관할의 경계를 새로 추정하지 않았다. |
| [Copernicus DEM GLO-30](https://doi.org/10.5270/ESA-c5d3d65) · [공개 배포](https://registry.opendata.aws/copernicus-dem/) | 북위 35°/36°와 동경 128°/129°의 1° 타일 4장. 약 30m 원자료를 화면용 250m 간격으로 다시 표본화. DSM이라 수관·건물이 포함될 수 있다. 표고는 시각화에만 2배 강조. |
| [Geofabrik 한국 OSM](https://download.geofabrik.de/asia/south-korea.html) · [OpenStreetMap 저작권](https://www.openstreetmap.org/copyright) | 2026-11-23 21:21:17 UTC, 복제 순번 4502. 경주 광역 도로·철도, 황리단길 건물 외곽과 골목, 보문호 수역, 장소 위치. © OpenStreetMap contributors; 기반 데이터 ODbL. 원본 PBF는 포함하지 않는다. |
| [경주시 황리단길 안내도](https://www.gyeongju.go.kr/hwangridan/images/gj_map_kor.pdf) · [경주시 역사유적 해설](https://gyeongju.go.kr/tour/page.do?mnu_uid=4729) | 동선, 유적 사이의 관계와 외관 특징을 검산. 사진과 PDF를 모델 텍스처로 재게시하지 않았다. |
| [한국도로공사 영업소](https://ex.co.kr/portal/biz/bbs/layout8/selectBoardList.do?bbsId=BBSMSTR_000000000691) · [영업소 이미지 자료](https://www.data.go.kr/data/15108338/fileData.do) · [외관 보도 사진](https://www.kukinews.com/article/view/kuk202510280041) | 경주 영업소와 경주IC를 구분. OSM 요금소 노드와 연결로를 사용하고 기와 관문 윤곽을 확인했다. 현황 사진에서 읽을 수 없는 치수·통행 차로 표지는 복제하지 않았다. |

produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

## 같은 입력으로 원본과 웹 자산 다시 만들기

`data/gyeongju-scene.json.gz`는 지형 표본, 도로 선형, 건물 외곽, 시 경계, 위치표를 한 좌표계로 옮긴 작업 스냅샷이다. 앱은 이 데이터를 직접 읽지 않고 패킹된 GLB만 읽는다. 장소 자료의 링크 및 선택은 `scripts/places-source.json`에 있다. 작업 스냅샷을 사용할 경우 전국 DEM/PBF를 다시 내려받지 않는다.

```sh
npm ci
# Blender 4.3.2가 쓰는 Python ABI와 맞는 Shapely 2.1.2로 실행.
# 시스템 이외 경로에 설치했다면 BLENDER_VENDOR에 해당 경로를 지정.
blender -b --factory-startup --python-exit-code 1 --python scripts/model.py -- data/gyeongju-scene.json.gz out --render
mkdir -p models
cp out/gyeongju.blend models/
npx --no-install gltfpack -i out/gyeongju.glb -o assets/gyeongju.glb -cc -vpf -vn 12 -kn -km
npm test
npm run build
```

원자료를 다시 취득할 때는 `scripts/extract-osm.py`에 PBF와 입력 폴더를 전달한다. `scripts/prepare.py 입력폴더 작업장면.json`에는 `boundary.json`(선택한 시군구 Feature), `128.tif`, `129.tif`, `n128.tif`, `n129.tif`, `places.json`, 그리고 추출한 `transport.json`을 공급한다. 상세 OSM 지도 API 결과에서 건물·도로의 좌표를 덧붙인 `details.json`이 있으면 추가 사용한다. 수집이 실패한 서버의 결과를 정상 입력인 것처럼 처리하지 않는다. 원자료 검증 지문은 별도 목록에 둔다.
