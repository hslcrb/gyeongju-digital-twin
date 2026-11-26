# 안강읍 북경주행정복지센터: 비화원로 47 본동의 공개 외관

경주시 안강읍 비화원로 47의 **북경주행정복지센터 본동**만 제작했다. 안현로 1476의 안강청소년문화의집·안강문화회관 표기, 또는 구부랑두림길의 북경주체육문화센터와 다른 건물이다. 행정동 내부, 지하, 운영 정보, 부속동, 사유지, 차로·주차장·접근 동선, 계단·램프, 보안 장치와 경주시 로고는 포함하지 않았다. 중앙 유리와 창은 불투명 닫힌 외피다.

## 근거와 지오리퍼런스

- [경주시 안강읍 공식 주소/위치](https://www.gyeongju.go.kr/village/angang/page.do?mnu_uid=372)에서 비화원로 47과 현재 본동을 확인했다. 위치 페이지의 지도 표식(35.9902260, 129.2270880)은 단지 확인에만 사용한다.
- 경주시 [안강읍 본동 공개 사진 게시물](https://gyeongju.go.kr/village/angang/page.do?mnu_uid=379&pageNo=26&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=261743&parm_mnu_uid=1341&srchBgpUid=1014&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&step=258)의 [2023 실제 정면 전경](https://www.gyeongju.go.kr/upload/board/board_1341/bod_261743/69A8D7E85BED472887BC4A00066F5834.jpg)을 확인했다. 사진에 명확한 오목한 전면, 얇은 백색 틀의 불균일한 청색 세로창, 중간의 깊게 들어간 다분할 유리, 석재를 따라가는 어두운 넓은 처마와 캐노피의 기둥 두 개를 분리했다. 사진 속 전광판 문구, 경주 슬로건과 인쇄물은 복제하지 않고 검은 외부 캐노피에는 시설 이름을 일반 문자 메시로만 넣었다.
- [OSM way 1354179559(v2)](https://www.openstreetmap.org/way/1354179559)에 같은 도로명 주소와 본동 이름이 달려 있으며 닫힌 본동의 10개 외곽점을 제공한다. [북쪽 항공 z18](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/102948/225172)과 [남쪽 항공 z18](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/102949/225172)에서 지붕과 굽은 광장 쪽 입면을 대조했다. 지붕 외곽은 OSM의 정확한 10개 좌표를 쓴다. 외벽의 굽은 회전부는 사진대로 음각을 부드럽게 이어 같은 외곽선 안에서 근사했다. 창 폭, 답사 사진 너머의 외피 세부, 높이 약 14.2m 및 1.13m 유리 단차는 모델 비례이며 현장 측량이 아니다.
- 배포 동일 assets/gyeongju.glb Git blob 936fec0a7e2bb40502693912f4f647e30812f7dd의 Copernicus DSM을 실제 Three/Meshopt로 풀어 삼각형을 보간했다. 건물 중심 24.728, 둘레 지면 24.268–24.991, 구조 상면 기준 25.200은 뷰어 표시 m이다. 외벽 밑 기단만 접점으로 조정했고 별도 녹지·광장·대규모 지면 대체·절단은 없다.
- 실제 비교 메시 기준 재현 범위는 관가정에서 최소 2,387.90m, 옥산서원에서 6,203.45m, 황성공원에서 14,338.22m 떨어졌고 비교 대상 삼각형 중첩과 도시 소스 마스크 후보는 0이다. 로컬 도시 레이어 검토이며 지역 DSM과는 달리 운영 도시 GLB의 전역 비트 일치를 주장하지 않는다. 주변 건물·도로·토지·숲은 그대로 둔다.

## 편집·검수

- models/angang-office.blend: 진짜 둥근 외벽, 돌 패널, 불투명 창, 오목한 중앙 유리, 단순 현판, 본동 윤곽 메시 18개를 수정할 수 있다. 카메라·미리보기 DSM과 자연광은 별도 컬렉션이며 GLB에서 제외한다.
- assets/angang-office.glb: world-space Meshopt, 203,060B, 28,532개 삼각형, 14개 재료, draw call 35 → 14. 사진·카메라·외부 URI·독립 지면 없음. 실제 Cycles 두 컷 및 Chromium 캡처는 docs/renders/angang-office-{facade,glazing,browser}.jpg. Node가 원본 10개 지붕 꼭짓점, 기단 접지, 중앙 창의 1.13m 단차·불투명 표면, 실제 창 높이를 버퍼에서 검증한다.

```sh
python scripts/derive-angang-office.py /path/osm.xml /path/official-site.html data/angang-office.json
node scripts/inspect-angang-context.mjs assets data/angang-context.json
blender -b -t 8 --python-exit-code 1 --python scripts/build-angang-office.py -- out/angang --render
python scripts/prepare-angang-place.py out/angang/grade.json src/angang-office-place.json
node_modules/.bin/gltfpack -i out/angang/angang-office.glb -o assets/angang-office.glb -cc -vp 16 -vn 10 -km
node --test tests/angang-office.test.mjs
npm run build
CHROMIUM=/path/to/chromium SHOT_DIR=docs/renders node tests/browser-angang-office.mjs
```
