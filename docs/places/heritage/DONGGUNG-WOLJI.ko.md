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
node scripts/prepare-forest-blender-stock.mts raw/blender-stock
blender -b --python-exit-code 1 -P scripts/build-donggung-wolji.py -- data/donggung-wolji-layout.odbl.json data/gyeongju-scene.json.gz out/wolji --pine-stock raw/blender-stock/pine.gltf --render
npx --no-install gltfpack -i out/wolji/donggung-wolji-raw.glb -o assets/donggung-wolji.glb -cc -vpf -vn 12 -kn -km -ke
node --test tests/donggung-wolji.test.mts
```

Shapely 2.1이 Blender 내장 Python에도 필요하다. 기사나 지도는 시간이 지나면 바뀔 수 있으므로 처음 모델과 같은 모양은 저장한 축소 지도에서 재현한다. 실제 GLB를 열어 육지와 물의 경계, 두 섬 위치의 수면 구멍, 세 누각에서 각각 분리된 메시를 확인했다. Blender Cycles로 호수 맞은편 시점과 전체 조감도를 검수했다.

![월지 맞은편에서 본 세 누각 Cycles 렌더](../../renders/donggung-wolji-across-pond.jpg)

![월지 수면과 섬의 Cycles 조감도](../../renders/donggung-wolji-overview.jpg)

## 접근 시 기와지붕의 방사형 줄무늬 수정

제보 화면의 높은 회녹색 지붕, 용마루의 네모난 끝, 옆쪽 물빛과 붉은 목부재를 월지 누각 메시와 대조했다. 제보의 원래 카메라 위치는 알 수 없지만, 월지 가운데 누각을 가까이서 렌더하니 같은 방사형 벌어짐을 재현했다. 기와 폭까지 함께 좁혀 모든 줄을 용마루 한 점에 모았던 지붕 끝면 모델링이 원인이었다. FXAA·TAA·해상도를 높여도 메시가 그리는 부채꼴 자체는 바뀌지 않는다.

- 세 누각의 네 지붕 면이 공유하는 모서리 좌표를 사용하고, 끝면 기와는 평행하게 내려오다가 각 모서리에서 잘리도록 변경했다.
- 네모난 끝에 몰리던 기존 용마루 대신, 완만하게 올라가며 끝이 막힌 둥근 용마루와 모서리 기와를 Blender 메시로 제작했다.
- 처마 범위·누각 배치·목재·지형·산책로와 수면은 유지했다. 옛 GLB 782,944바이트 → 새 GLB 804,240바이트로 약 2.7% 증가했다. 별도 면 분할을 써 기와의 모양은 유지하면서 바탕 지붕의 과잉 분할을 줄였다.
- 기와가 지역 좌표 오프셋을 포함한 큰 숫자로 압축되지 않도록 지붕 메시의 원점을 누각마다 옮겼다. 웹 배치와 사용한 Meshopt 압축 설정은 같다.
- 세 누각 모서리 양쪽을 수직 광선 144개로 검사해 접합부 바로 옆에서 지붕이 사라지거나 두 면으로 겹치지 않음을 확인했다. 압축 후에도 끝면 삼각형에서 일정한 너비 방향이 남는지 검사했고, 같은 검사에서 옛 GLB는 실패했다. 측량 치수나 현장 기와 한 장 한 장을 복제했다는 뜻은 아니다.

동일 카메라의 가운데 누각 Cycles 검수:

![수정 전: 모든 기와가 용마루 끝에 한 점으로 모였던 월지 누각](../../renders/wolji-middle-roof-before.jpg)

![수정 후: 평행한 끝면 기와, 정돈된 모서리와 둥근 용마루](../../renders/wolji-middle-roof-after.jpg)

`blender -b out/wolji/donggung-wolji.blend --python-exit-code 1 -P scripts/render-wolji-roof-close.py -- data/donggung-wolji-layout.odbl.json docs/renders/wolji-middle-roof-after.jpg` 로 가까운 시점 검수를 재현할 수 있다.

Chromium 실제 WebGL에서 Meshopt 압축 GLB를 같은 카메라로 다시 열었다. 4× 기본 MSAA, 1,062×452에서 광원과 주변 레이어를 고정했다. 이 시점에서 30 → 31 draw call, 71,037 → 71,647 삼각형이었다. 이 수치는 장면 하나의 검수 결과이며 장치의 FPS 개선을 뜻하지 않는다. 먼 기와에 일부 모아레가 보이지만, 이전의 큰 검은 부채꼴은 제거됐다. 화면 필터 옵션은 기존대로 기본 MSAA, `?aa=edge` 선택 적용으로 유지했다.

![웹 GLB 수정 전](../../renders/wolji-web-roof-before.jpg)
![웹 GLB 수정 후](../../renders/wolji-web-roof-after.jpg)

이전 GLB를 `before/production.glb`에 놓고 `CHROMIUM=/path/to/chromium node tests/measure-wolji-roof-web.ts`로 재현할 수 있다. `WOLJI_BASELINE_URL`에 다른 테스트 서버 경로도 설정할 수 있다.
