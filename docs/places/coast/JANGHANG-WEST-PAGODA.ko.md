# 경주 장항리사지 서 오층석탑 공개 외관

경주시 문무대왕면 **장항리 1083**의 국보인 현존 서 오층석탑 한 기를 모델링했다. 나원리 오층석탑·감은사지 삼층석탑·불국사·석굴암과 다른 장소다. 다른 쪽의 잔존 동탑, 금당·불상대좌·전체 사찰의 원형·지하, 소장품, 계단과 보행 길, 현장 시설, 숲은 묘사하거나 추정 복원하지 않았다.

## 근거와 한계

- [국가유산청 국가유산포털](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?VdkVgwKey=11%2C02360000%2C37&pageNo=1_1_1_1) 및 [국가유산 디지털 서비스](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1113702360000&ctptUid=13898859666601200077)의 공식 지정과 [국가유산청 공개 다방향 기록사진](https://digital.khs.go.kr/buis/buisDetail.do?bizUid=13898748261807900015&ctptNo=1113702360000&ctptUid=13898859666601200077&nation=&stakeholdersSes=) 남·남동·서·북 촬영분을 확인했다. 사진 원본, 3D 원본 스캔, 무단 이미지 텍스처는 포함하지 않는다.
- [한국학중앙연구원의 구조 설명](https://encykorea.aks.ac.kr/Article/E0041017)에 근거해 이중 기단, 높은 초층과 낮아지는 상부 4층, 옥개 하부 5단·모서리 반전, 현재 남은 상부 노반을 구분했다. 초층 네 면의 문비와 양쪽 여덟 외부 부조는 원래 위치와 낮은 요철만 표현한 사진 근사다. 부조의 개별 세부를 단정하지 않았으며, 결실된 상륜부를 되살리지 않았다. 지중 구조나 내부 구성이 없다.
- 전체 지상 높이는 [학술 자료의 현고 9.1m](https://journal.kci.go.kr/munmul/archive/articlePdf?artiId=ART001864051)를 모델 기준으로 삼았다. 디지털 서비스의 크기 항목은 세로 `5500`, 높이 `10000`으로 표시되나 노출 항목만으로 측정 범위·단위를 확정하지 않았다. 넓은 기단 폭 약 5.50m와 각 부재의 폭·높이·날씨에 따른 색 차이는 이 자료와 공개 사진의 비례를 읽은 모델 값이며 현장 실측과 다르다.
- [OSM N10689844429](https://www.openstreetmap.org/node/10689844429)은 유적 식별용이다. 그 점은 공개 [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18에서 확인되는 서탑 기단보다 약 **27.65m 남동쪽**에 놓인다. 북향 영상에서 잔디 공터의 남서쪽 밝은 기단을 읽고, 별개 북동쪽 유구는 배제했다. 지도에 점이 있는 위치를 그대로 사용하지 않았다. 기단 중심의 공개 항공 판독값은 약 북위 35.7749093°, 동경 129.3730039°다. 밝은 돌 경계와 그늘이 겹치는 영상 해상도 때문에 수 미터 오차와 방향 근사가 가능하다. 확정된 지적·발굴 위치는 아니다.
- 실제 배포 지역 모델과 동일한 `gyeongju.glb` Git blob `936fec0a7e2bb40502693912f4f647e30812f7dd`의 Copernicus DSM 렌더 삼각형을 사용했다. 기준 중심 장면 표고 약 397.24317m. 같은 5.5m 기단에서도 250m 단위 월드 표시 지표가 약 1.95m 달라 낮은 쪽 지형 틈을 기단 바로 아래 지표 접촉면으로만 덮었다. 이 부분의 노출 높이는 가상 지면 기준이고 사진의 실제 고고학 석축이 아니다. 다른 영역 지형·물·길·숲·충돌을 변경하지 않았다. 로컬 비교 대상 GLB 및 OSM 프록시 후보와 골격 투영 교차 0.

## 만들고 확인한 것

각 층의 옥개와 탑신, 이중 기단, 초층 외부 저부조 4면, 노반을 분리해서 편집할 수 있는 Blender 미터 단위 원본을 만들었다. Meshopt 웹 GLB는 이미지를 배포하지 않고 재질별로 합쳐 원형 실루엣을 유지한다. 웹에도 화강석 기본 팔레트를 명시하고, Cycles 전용 절차적 재질과 미리보기 지형·조명은 웹 파일에서 제외한다. 선택과 근접 로딩은 기존 월드 스트리머를 쓴다.

```sh
python scripts/derive-janghang-west-pagoda.py janghang.osm data/janghang-west-pagoda.json
node scripts/inspect-janghang-west-context.ts assets data/janghang-west-context.json
python scripts/prepare-janghang-west-place.py src/janghang-west-pagoda-place.json
blender -b -t 8 --python-exit-code 1 --python scripts/build-janghang-west-pagoda.py -- build-janghang --render
gltfpack -i build-janghang/janghang-west-pagoda.glb -o assets/janghang-west-pagoda.glb -cc -vp 16 -vn 10 -km
node --test tests/janghang-west-pagoda.test.mjs
npm run build
CHROMIUM=chromium SHOT_DIR=build-janghang node tests/browser-janghang-west-pagoda.ts
```

위치 지오리퍼런싱·기단 접점·높이·5층 실루엣·네 면 외부 부조 확인, 최종 Blender 재실행과 Cycles 전경·초층 외부 두 장, 실제 Chromium `?place=janghang-west-pagoda`로 검수했다. 배포를 따로 실행한 기록은 아니다.

최종 웹 자산 401,392바이트 / 35,896삼각형 / 재질별 79→9 드로우. 원본 Blender는 국부 미리보기 지형 1개를 포함해 25개 편집 가능 메시와 층별 컬렉션 5개를 실제로 다시 열어 확인했다.

[16회차 Blender 편집 원본](../../../models/gyeongju-night-facilities-16.blend) · [서탑을 선택한 Chromium 화면](../../renders/janghang-west-pagoda-browser.jpg).
