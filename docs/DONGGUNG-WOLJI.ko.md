# 동궁과 월지 외관 · 3차원 수변 레이어

[국가유산청 국가유산포털](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaAsno=00180000&ccbaCtcd=37&ccbaKdcd=13&pageNo=1_1_1_0), [경주문화관광의 현장 사진](https://search.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=165&mnu_uid=4715), [경주시 복원·정비 기록](https://gyeongju.go.kr/news/page.do?mnu_uid=1334&pageNo=306&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=126230&srchBgpUid=-1&step=258)에 확인되는 오늘날의 세 복원 누각을 외부 시각화했다. 검은 기와, 붉은 목기둥, 녹색·황색 단청, 물가 석축은 사진을 보며 직접 모델링했다. 사진 자체를 텍스처로 사용하지 않았다.

© OpenStreetMap contributors / [ODbL 1.0](https://www.openstreetmap.org/copyright). [월지 수면 relation 10997588](https://www.openstreetmap.org/relation/10997588) 외곽 76732842 및 닫힌 두 섬 791968769·915306216의 링을 사용했다. 누각 세 동은 way 477417217·477417218·477417219의 중심, 회전, 외곽 폭을 기준으로 놓았다. 지도에 확인된 접근 탐방로 6개를 분리했고, 폴리곤 계산상의 수면 면적은 12,990.35m²다. 시설이 발표한 측량값은 아니며, 역사 복원 기록의 섬 개수를 현재 웹 수면에 임의 추가하지 않았다.

## 무엇을 만들었나

- 직사각형 물판으로 덮지 않고, 섬의 구멍을 실제로 뚫은 3차원 수면 메시와 섬 지형을 만들었다. 물의 표면 높이는 지역 시각에 맞춘 근사이며 실측 수심·준설 정보가 아니다.
- 3단 수변 석축과 입체 석재 기단, 둥근 기둥, 난간, 포작·단청색 외장, 처마가 올라오는 기와지붕과 기와 골을 분리된 메시로 구성했다. 이름은 지도상의 상대 위치인 North/Middle/South를 사용했다. 공식 건축 도면이 확인되지 않은 상세 치수·공포 문양과 실내는 재현했다고 주장하지 않는다.
- 기존 개요 개념 누각만 제외하며, 다른 물과 월정교는 그대로다. 지형 교체 범위는 `[1.225, -0.455, 1.556, -0.162]` 웹 월드 단위로 제한하고 테두리는 부모 DSM의 고도로 맞췄다.
- 편집용 Blender에는 [Tevy Scots Pine](https://tevy.dev/models/scots-pine)의 CC0 원본 가지·니들 메시를 장면용으로 복제했다. 지금의 실제 개별 나무 위치·수종은 아니며, 웹 GLB에는 중복 나무를 넣지 않았다.

## 재현과 검사

```bash
curl -fL 'https://api.openstreetmap.org/api/0.6/map?bbox=129.224,35.831,129.230,35.838' -o raw/wolji.osm
python scripts/prepare-wolji.py raw/wolji.osm data/gyeongju-scene.json.gz data/donggung-wolji-layout.odbl.json
node scripts/prepare-forest-blender-stock.mjs raw/blender-stock
blender -b --python-exit-code 1 -P scripts/build-donggung-wolji.py -- data/donggung-wolji-layout.odbl.json data/gyeongju-scene.json.gz out/wolji --pine-stock raw/blender-stock/pine.gltf --render
npx --no-install gltfpack -i out/wolji/donggung-wolji-raw.glb -o assets/donggung-wolji.glb -cc -vpf -vn 12 -kn -km -ke
node --test tests/donggung-wolji.test.mjs
```

Shapely 2.1이 Blender 내장 Python에도 필요하다. 기사나 지도는 시간이 지나면 바뀔 수 있으므로 처음 모델과 같은 모양은 저장한 축소 지도에서 재현한다. 실제 GLB를 열어 육지와 물의 경계, 두 섬 위치의 수면 구멍, 세 누각에서 각각 분리된 메시를 확인했다. Blender Cycles로 호수 맞은편 시점과 전체 조감도를 검수했다.

![월지 맞은편에서 본 세 누각 Cycles 렌더](renders/donggung-wolji-across-pond.jpg)

![월지 수면과 섬의 Cycles 조감도](renders/donggung-wolji-overview.jpg)
