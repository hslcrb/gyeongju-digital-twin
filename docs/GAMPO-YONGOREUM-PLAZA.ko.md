# 감포항 용오름광장 · 육지 포장과 난간 (B21)

## 현존 시설 확인

감포항 남방파제 입구 육지 쪽의 **현존 용오름광장** 일부다. 태풍 전 감포해상공원의 일반 사진(바람개비밭과 과거 상징물)을 섞지 않았다. [경주시 공식 안내 4701](https://gyeongju.go.kr/tour/page.do?mnu_uid=4701)의 용오름광장 항목은 기존 공원이 태풍 피해 후 재단장된 것임을 알려준다. [경주시 2025 행사 공지](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=416&parm_bod_uid=292491&step=258)에서 같은 공개 시설을 감포리 505-66으로 확인했다.

- [경주시 최근 용오름광장 사진 18](https://www.gyeongju.go.kr/design/tour2019/img/sub/tMonth_2025/202507-18.jpg), [19](https://www.gyeongju.go.kr/design/tour2019/img/sub/tMonth_2025/202507-19.jpg), [20](https://www.gyeongju.go.kr/design/tour2019/img/sub/tMonth_2025/202507-20.jpg): 수변 경계와 육지 난간의 형태를 비교했다. 실제 시간의 터널·다리·징검다리·카페·기념조형물·건물·해안시설 전체를 새로 만들지 않았다. 원 사진 텍스처를 배포하지 않는다.
- [Esri World Imagery 타일 예](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103117/225374) z18 x225373–225375 / y103115–103117: 새 광장 특유의 창백한 회색·물빛 띠와 바다 쪽 황갈색 포장선을 읽었다. 수로 쪽 가는 난간 자취에 근거해 확인되는 길이만 골랐다. 이 색들은 **마른 광장 포장 재질**이지 물이 아니다.
- © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright): [해안선 576373406](https://www.openstreetmap.org/way/576373406), [근처 자전거길 1499891732](https://www.openstreetmap.org/way/1499891732), [감포로2길 182033519](https://www.openstreetmap.org/way/182033519), [남방파제 1500640502](https://www.openstreetmap.org/way/1500640502). 광장 이름·구역은 공식 자료와 항공 근거이며 OSM에서 그린 별도의 광장 폴리곤이라고 하지 않는다.

## 제작 범위와 한계

- 약 **3,726.25㎡**, 다섯 색 조각의 물결 포장과 육지 쪽 고정 난간 약 **60.87m**만 실제 메시로 작성했다. 길 개설, 접근 경로, 수위·파랑·운영 재현은 하지 않았다. 색과 난간 간격, 수직 치수는 자료에 보이는 형태의 근사이며 시공도 또는 측량이 아니다. 좁은 난간은 항공상 보이는 수로 경계보다 안쪽의 마른 표면에 배치했다.
- 광장 포장면을 기존 `gampo.glb`의 해안 절단 DSM 삼각형과 교차한 뒤 1.05m 단위로 세분화했다. 정점색이 기존 지표색과 가까운 가장자리에서 자연스럽게 섞이며, 법선은 기존 지형의 실제 값을 보간한다. 단면에 정점색으로 구운 요철은 표시용이다. 원 지표의 실제 높이를 교체하지 않았다. 저해상도 원 자료에 없는 운하 상세·석축·실제 높이까지 복원하지 않았다.
- 감포 GLB의 원 지형이 정상 적재된 경우만 새 광장을 표시한다. 둘 중 하나가 없을 때 엉뚱한 높이로 보여 주거나 원래 해안·도로를 가리지 않는다. 별도 수면·물결·클립 윈도우·수심·구조물 운영 스크립트는 없다.
- 조사 과정에서 나정항 등 다른 포구는 원 지역 DEM이 기존 수면을 가리는 문제가 있었다. 방파제를 7~14m 높이 올리거나 주변 수면을 새로 만들지 않고 아예 제외했다. 나정고운모래해변 및 기존 척사·송대말·전촌과 별도다.

## 실제 검수

- 실제 원 감포 지형과 3,257개 마른 표본의 쌍을 비교했다. 최대 띄움 **0.02562 표시 m**, 기존 동해 표시 평면 위 원 지표 최소 0.27353 표시 m, OSM 해안선까지 15.928m 이상, 최악 법선 편차 0.000498rad. 기존 감포 방파제·아스팔트와 교차 0, 기존 자연해안부 GLB와 교차 0. 160개 경계에서 근접 선형 RGB 차이 최대 0.03135를 확인했다.
- 난간의 지면 근처 정점 300개, 원 지표에서 최대 1.166m, OSM 해안선 41.109m 이상. 실제 렌더에 표시된 광장·난간과 실제 수로는 아래 원 감포의 주간 장면에서 검수했다. 기존 남방파제 등대·감포시장·척사·나정 자산의 바운딩 박스와도 겹치지 않는다.
- Blender Cycles 2컷과 실제 Vite production build를 Chromium으로 열어 검수했다. 두 Cycles 컷의 기존 감포 지형·바다·도로·방파제는 QA 전용이며 인도물 GLB에서 제외했다. 발판·해양 활동의 안전성이나 운영 상태를 안내하는 모델이 아니다.

## 재생성

```sh
python scripts/extract-plaza.py path/to/park.osm data/gampo-yongoreum-plaza.odbl.json
node scripts/extract-plaza-terrain.mjs assets/gampo.glb data/plaza-gampo-terrain.json
blender -b -t 4 --python scripts/build-plaza.py -- data/gampo-yongoreum-plaza.odbl.json data/plaza-gampo-terrain.json build --render
node scripts/pack-plaza.mjs build/gampo-yongoreum-plaza.raw.glb assets/gampo-yongoreum-plaza.glb
GAMPO_ASSETS="$PWD/assets" node --test tests/gampo-yongoreum-plaza.test.mjs
npm run build
```

`BLENDER_VENDOR`는 Blender 내장 Python과 호환하는 Shapely 2.1+ 디렉터리다. 참고 좌표상 광고나 행사 개설, 검색 장소 공개를 수행한 것은 아니다.
