# 감포항과 송대말 해안 확대

시 전체 모델은 바꾸지 않았다. 기존 감포항 선택 지점 주변 약 2.38 km × 2.25 km를 별도 Blender 원본과 GLB로 만들었다. 이 브랜치는 자산만 제안하며 뷰어 연결과 운영 배포는 하지 않는다.

## 반영한 범위

| 항목 | 구현 | 한계 |
| --- | --- | --- |
| 땅과 바다 | 공개 OSM 해안선 약 4.29 km와 항만 만을 따라 실제 지도 선형으로 지형을 절단 | 조석·수심·해도 데이터 아님 |
| 표고 | 시 전체 250m 격자 대신 Copernicus DSM을 25m 간격으로 재표본화. 격자 위에서는 실제 렌더 삼각형과 도로가 일치 | 원자료 약 30m. 표본 간격이 원자료 정확도를 개선하는 것은 아님. 수관·건물 포함 가능 |
| 방파제 | 감포와 인접 척사 일대의 지도 면형 7개 | 높이·재질 근사. 운영 정보 없음 |
| 도로 | 간선·지역도로·서비스도로 등 247개 클립 구간을 표고에 맞춰 배치 | 폭·간선 중심선은 시각화용이며 실제 차선 표지와 통행 방향을 뜻하지 않음 |
| 건물 | 지도에 기록된 외곽 63개. 층수가 있는 것은 층수 사용 | 높이·지붕·재질 근사, 내부 구현 없음. 지도에 없는 외곽은 추정해서 만들지 않음 |
| 송대말등대 | 공개 위치와 맞배지붕·석탑형 실루엣 | 항구 방파제 등대와 별개. 높이·정확한 방향·외장 근사. 등질·운영·내부 재현 아님 |

지도 사진, 영상, 상용 지도 타일, 시설 운영 데이터는 포함하지 않았다. 검증 렌더는 편집 가능한 Blender 모델에서 생성했으며 실제 현장 사진이 아니다.

## 출처와 권리

- [OpenStreetMap contributors / ODbL 1.0](https://www.openstreetmap.org/copyright). 2026-11-26 KST에 [지도 API 범위](https://api.openstreetmap.org/api/0.6/map?bbox=129.487,35.794,129.516,35.817)를 취득. 관심 피처와 원자료 URL·SHA-256을 별도 ODbL 스냅샷 data/gampo-osm.odbl.json.gz에 보존했다. 외부 제공 시 지도 attribution 링크를 함께 표시하고 ODbL에 따라 스냅샷에도 접근할 수 있어야 한다.
- [Copernicus DEM GLO-30 배포](https://registry.opendata.aws/copernicus-dem/) · [이용 허가](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf). E129/N35 타일의 표본, 원자료 URL·SHA-256은 data/gampo-dsm.json.gz. 지도 데이터와 라이선스를 혼합하지 않도록 별도 보존했다.
- [경주시 감포항·송대말 안내](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4742) · [경주시 송대말등대](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4862) · [해양교육포털 외형 설명](https://www.ilovesea.or.kr/culture/culturemap/detail.do?ca01code=160417200049). 지도 명칭·입지·등대 실루엣 검산에 사용했다. 원문 사진이나 안내도는 재배포하지 않았다.

produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

## 재생성

```sh
npm ci
python -m pip install shapely==2.1.2
# 원본 XML과 GeoTIFF를 다시 구한 경우만 numpy, Pillow와 함께 실행:
# python scripts/prepare-gampo.py ../gampo-osm.xml ../gampo-dem.tif data
mkdir -p out/gampo
python scripts/geometry-gampo.py data out/gampo/geometry.json.gz
blender -b --factory-startup --python-exit-code 1 --python scripts/build-gampo.py -- out/gampo/geometry.json.gz out/gampo --render
cp out/gampo/gampo.blend models/
npx --no-install gltfpack -i out/gampo/gampo.glb -o assets/gampo.glb -cc -vpf -vn 12 -kn -km
npm test
```

이미 구한 스냅샷을 사용하면 모델 재생성 자체에는 외부 서버가 필요 없다. 편집본은 Blender 4.3.2에서 생성했고, 웹 자산은 기존 Meshopt 로딩 경로를 사용한다. Draco는 필요 없다.

## 뷰어 연동 계약

- 전역 모델과 동일한 원점 경도 129.211°, 위도 35.832°. MX=111320×cos(35.832°), MY=111132. Blender 동쪽 +X·북쪽 +Y·위 +Z, 1단위=1 km. Three.js 동쪽 +X·북쪽 −Z·위 +Y, 표고 2배 강조.
- 상세 GLB 범위 x 25..27.375 및 z 1.75..4.0. 기존 감포항 버튼의 x=26.3714, z=2.9117 포함. 확대 장면 가장자리는 지리적 경계가 아니다.
- 전역 지형의 거친 표고가 상세 지형을 가리지 않도록 두 장면을 겹쳐 그리지 않는다. 해당 장소 선택에서만 상세 GLB를 같은 origin·인증 경로에서 지연 로드하고, 나머지 장소나 전역 보기에서는 원래 장면을 표시한다.
- 인증 만료·다운로드 실패 시 원래 장면을 유지한다. 선택이 바뀌면 늦게 도착한 모델이 다른 장소를 덮지 않게 한다. 브라우저 전환·Access는 통합 브랜치에서 별도 확인한다.

## 검증 기록

초기 렌더에서는 도로를 보간된 DSM 표면에 따로 얹어 경사진 구역에서 몇몇 선이 끊겼다. 25m 격자에서 실제로 생성된 각 토지 삼각형과 도로를 교차한 후 삼각형 바닥의 좌표로 높이를 계산하도록 바꿨다. 같은 카메라에서 다시 렌더하여 간선과 해안도로의 이음이 이어지는 것을 확인했다. 단순 높이 오프셋을 계속 키우지 않았다.

- [Blender 검증 렌더](../../renders/previews/gampo-preview.jpg): 1400 × 1050, 낮 장면. 인접 척사 방파제 일부까지 범위 내에서 보인다.
- GLB: gltfpack 0.25.0, 263,024 B, 18 메시, 32,653 삼각형, 외부 텍스처 0. SHA-256: 1237486e589131797c4772a4414dcada024904501498e5b1ae3bebf23d688933.
- Three.js GLTFLoader와 MeshoptDecoder로 전달 파일을 실제 디코딩하고 모델 축과 범위를 검산했다. 빌드 및 운영 브라우저 경로는 컨트롤러 결합 뒤에 따로 검증한다.
