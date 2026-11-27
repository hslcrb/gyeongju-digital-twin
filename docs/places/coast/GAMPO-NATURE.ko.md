# 감포 해변과 자연 해안

## 위치와 데이터

[경주시 해양수산과 해수욕장 안내](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=202&parm_bod_uid=80129&step=258), [경주시정뉴스 해변 안내](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1336&parm_bod_uid=192548&step=258), [경주문화관광 해파랑길](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4742)의 위치와 해변 특성을 바탕으로 감포읍에 있는 **나정고운모래해변·전촌솔밭해변·오류고아라해변**을 나누었다. 송대말 갯바위, 전촌의 사룡굴·단용굴도 실제 장소에 별도 지형 메시로 추가했다.

공개 해안과 모래사장은 © OpenStreetMap contributors / [ODbL 1.0](https://www.openstreetmap.org/copyright)의 3개 해안선 way와 3개 beach way(나정 `564995118`, 전촌 `564995119`, 오류 `569372453`)를 이용했다. 추출 범위는 경도 129.48~129.53, 위도 35.779~35.844, 원점은 기존 시가지와 동일한 129.211°E/35.832°N이다. 높이는 [Copernicus DEM GLO-30 공개 타일](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N35_00_E129_00_DEM/Copernicus_DSM_COG_10_N35_00_E129_00_DEM.tif)에서 보간하고 프로젝트 높이 배율 ×2를 유지했다. OSM 폴리곤을 자른 작업상 면적은 나정 16,144m², 전촌 20,153m², 오류 33,685m²다. 시설이 운영하는 측정 면적, 실측 수심·조위·지질 또는 정확한 동굴 단면은 아니다.

## 메시와 렌더

- 세 정밀 섹터에서 육지·해변·바다의 경계는 실제 OSM 해안선으로 분리했다. 정밀 지형의 서쪽·남북 연결 가장자리는 기존 250m 개요 DSM의 높이로 되돌려 주변 지형과 연결한다.
- 낮은 해빈 프로파일을 만들고 마른 모래와 해수 쪽 젖은 모래를 각각 삼각 메시로 배치했다. 파도와 밝은 청록을 줄 얕은 띠는 실제 해안까지의 거리를 색 속성에 담았으며, 단일 물 메시가 유지된다. 사구의 위치 및 표고·수중 시설을 관측한 것이 아니므로, 별도의 실측 사구나 수중 암반을 단정하지 않는다.
- 송대말에는 개별 갯바위와 수면 가까운 암반을, 전촌에는 서로 구분되는 사룡굴·단용굴 입구와 주위 암석을 저작했다. 동굴 내부 탐사 데이터가 없어 입구만 근사했다.
- 편집용 Blender에는 [Tevy Scots Pine](https://tevy.dev/models/scots-pine) CC0 원본의 가지·수피·알파 잎 메시를 심었다. 국내 해송의 정확한 수종이나 실제 개별 나무 위치가 아닌 시각 대체물이다. 중복 로딩을 막기 위해 웹 해안 GLB에는 이 나무를 넣지 않고, 기존 전역 실잎 메시 숲을 유지한다.
- 최종 웹 GLB는 203,508B, 15개 메시, 외부 이미지 0개다. Blender 원본에서 해안·물·소나무·암석·검증 카메라는 컬렉션으로 나눴다.

## 재현

```bash
curl -fL 'https://api.openstreetmap.org/api/0.6/map?bbox=129.48,35.779,129.53,35.844' -o raw/map-35.779.osm
curl -fL 'https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N35_00_E129_00_DEM/Copernicus_DSM_COG_10_N35_00_E129_00_DEM.tif' -o raw/dem.tif
python scripts/prepare-gampo-nature.py raw/map-35.779.osm raw/dem.tif data/gyeongju-scene.json.gz data/gampo-nature-shore.json.gz
node scripts/prepare-forest-blender-stock.mts raw/blender-stock
blender -b --python-exit-code 1 -P scripts/build-gampo-nature.py -- data/gampo-nature-shore.json.gz out/gampo-nature --pine-stock raw/blender-stock/pine.gltf --render
npx --no-install gltfpack -i out/gampo-nature/gampo-nature-coast.glb -o assets/gampo-nature-coast.glb -cc -vpf -vn 12 -kn -km -ke
node --test tests/gampo-nature.test.mts
```

OSM API 원본은 편집에 따라 달라질 수 있다. 배치한 파생 데이터는 압축 파일에 포함해 기존 개요 데이터와 맞춘 상태를 재현할 수 있다. 실제 GLB 복호화 검사에서 경계와 세 위치·얕은 물의 색·암석 메시가 유지되고, 바다 면의 법선이 위쪽을 향하며, 웹에 나무 복제나 외부 자산 요청이 없음을 확인했다.

## 검수 렌더

![실제 Blender 렌더로 확인한 오류고아라해변의 바닥과 햇빛](../../renders/gampo-nature-oryu.jpg)

![실제 Blender 렌더로 확인한 전촌솔밭해변의 해안선과 솔밭](../../renders/gampo-nature-jeonchon.jpg)

![실제 Blender 렌더로 확인한 나정고운모래해변의 해안선](../../renders/gampo-nature-najeong.jpg)
