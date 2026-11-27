# 경주예술의전당 외관 | 한옥 처마선을 현대 건물로

황성공원 서쪽, 알천북로 1의 공연장·전시장 단지를 별도의 외관 자산으로 작성했다. 실내 공연 시설도, 같은 황성공원의 경기장도 아니다. [경주문화재단 시설 안내](https://www.garts.kr/index.do?menuId=00000580)에서 공식 주소와 공개 배치 그림을 확인하고, [경주시 개관 기록](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1334&pageNo=480&pageOrder=0&pagePrvNxt=1&parm_bod_uid=87842)에서 분수대 광장을 확인했다.

![도로와 만나는 주 건물 남쪽 정면의 검수 렌더](../../renders/gyeongju-arts-center-facade.jpg)

## 현장에서 읽히는 실루엣

- [AURUM 건축 기록과 현황 사진](https://www.aurum.re.kr/Bits/BuildingDoc.aspx?mm=4&num=1898&ss=1)은 삼우의 설계와 파쇄 모자이크 타일·알루미늄 지붕·복층유리 외장을 기록한다. 한옥의 처마와 능원에서 가져온 부드러운 선을 지금의 형태로 해석했다는 설명을, 바깥 끝이 올라가는 큰 지붕, 남쪽 유리 입면 안쪽의 흰 곡면, 위쪽 녹청색 띠의 관계로 옮겼다. 지붕의 윗면·아랫면·가장자리, 곡면의 흰 외장과 유리 띠, 프레임과 광장 계단은 따로 편집할 수 있는 메시다.
- [OSM 본 건물 535888372](https://www.openstreetmap.org/way/535888372)와 [동쪽 별동 535888373](https://www.openstreetmap.org/way/535888373)의 지도 외곽을 바닥부에 사용했다. 주 건물의 모델 축 방향 바닥 상자는 약 54.19 × 137.14m다. 이 값은 공개 지도 외곽에서 계산한 값이지 공식 건축 치수가 아니다. 동쪽의 낮은 흰 곡면 별동은 본체와 분리하고 남쪽 면에 비스듬한 유리 외피를 표현했다. [공개 항공영상](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)과 배치 그림으로 두 건물의 상대 위치와 남쪽 광장 방향을 교차 확인했다.
- 분수는 [OSM 위치점 5192889488](https://www.openstreetmap.org/node/5192889488)을 썼다. 원형 띠에 깊이와 명암 차를 넣되, 분수의 개수·기계 배치·실제 수조 치수와 작동 일정은 확인하지 않았으므로 표현하지 않거나 정적인 근사로만 남겼다. 배치도의 시설 이름을 근거로 임의의 층을 쌓지 않았다.

![주 건물 지붕과 낮은 동쪽 별동을 함께 본 검수 렌더](../../renders/gyeongju-arts-center-exterior.jpg)

공개 외관의 특징을 구별할 수 있도록 만들었지만, 지붕 높이·곡률, 커튼월 분할, 흰 곡면과 후면 형태, 포장과 수변의 물성은 사진에 따른 근사다. 빙열 문양 하나하나를 복제하거나 원본 이미지·위성 사진을 텍스처로 포함하지 않았다. 내부, 공연장 좌석, 무대, 시설 운영 정보는 모델 범위 밖이다.

## 결합·검수

- 건천읍 경주역과 좌표·소스·텍스처를 공유하지 않는 독립 모델이다. 전체 도시의 기본 지형에서 바닥 높이를 읽고, `gyeongju-arts-center-focus`를 지도 뷰 기준점으로 쓴다. 기준점은 `[129.2061285, 35.8625373]`, 프로젝트 동·북 좌표 `[-439.659, 3393.671]` m다.
- Cycles에서 남쪽 정면과 남동쪽에서 바라본 조감 각도의 외관 메시를 확인했다. Three.js에서 실제 GLB를 디코딩해 기준점·지형 단위·두 건물과 광장의 원본 지물 ID·텍스처 미포함을 검증했다. 기존 전역 건물에 대한 중복 숨김과 최종 도시 배포는 통합 단계에서 검수한다.
- OSM 좌표 © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright). 원본 범위와 해시는 `data/gyeongju-arts-center-exterior.json`에 적었다.

```sh
node scripts/unpack-world-glbs.mjs out/world-editable
blender -b --python-exit-code 1 -P scripts/build-gyeongju-arts-center-exterior.py -- \
  --repo . --source data/gyeongju-arts-center-exterior.json --terrain out/world-editable/gyeongju.glb --out out
npx --no-install gltfpack -i out/gyeongju-arts-center-exterior.glb -o assets/gyeongju-arts-center-exterior.glb -c -kn -km -ke -vpf -vp 20
cp out/gyeongju-arts-center-exterior-metrics.json data/
node --test tests/gyeongju-arts-center-exterior.test.mts
blender -b out/gyeongju-arts-center-exterior.blend -P scripts/render-gyeongju-arts-center-exterior.py -- \
  --terrain out/world-editable/gyeongju.glb --metrics data/gyeongju-arts-center-exterior-metrics.json --out docs/renders
```
